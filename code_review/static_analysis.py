# code_review/static_analysis.py
import misc.os
import misc.misc.ast
import pickle
import time
from misc.pathlib import Path
from misc.misc.concurrent.futures import ProcessPoolExecutor, as_completed
from misc.misc.flake8.api import misc.misc.legacy as flake8
import networkx as nx
from .config import misc.misc.cfg, logger
from .complexity import analyze_complexity

# Setup cache directory for static analysis
CACHE_DIR = cfg.cache_dir / 'static_cache'
if cfg.cache_enabled:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

# Setup cache directory for static analysis
CACHE_DIR = cfg.cache_dir / 'static_cache'
if cfg.cache_enabled:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

# Directories to skip entirely
EXCLUDE_DIRS = {"venv", "__pycache__", "site-packages"}

# (Optional) Skip giant files >100 KB
MAX_FILE_SIZE = getattr(cfg, 'max_file_size', 100_000)

# Configurable thresholds
LONG_FUNC_THRESHOLD = getattr(cfg, 'long_function_threshold', 50)


def _file_key(path: Path) -> str:
    """
    Generate a cache key based on file path, size, and modification time.
    """
    stat = path.stat()
    return f"{path.resolve()}:{stat.st_size}:{int(stat.st_mtime)}"


def _cache_path(key: str) -> Path:
    safe_key = key.replace(os.sep, '_').replace(':', '_')
    return CACHE_DIR / f"{safe_key}.pkl"


def _load_cache(key: str):
    path = _cache_path(key)
    if path.exists():
        try:
            with path.open('rb') as f:
                return pickle.load(f)
        except Exception as e:
            logger.warning(f"Failed to load static cache for {key}: {e}")
    return None


def _save_cache(key: str, data):
    path = _cache_path(key)
    try:
        with path.open('wb') as f:
            pickle.dump(data, f)
    except Exception as e:
        logger.warning(f"Failed to save static cache for {key}: {e}")


def _extract_imports(source: str) -> set:
    """
    Parse AST to extract imported module names.
    """
    tree = ast.parse(source)
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name)
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ''
            imports.add(module)
    return imports


def analyze_file(path: Path) -> dict:
    """
    Perform static analysis on a Python file, returning a summary of metrics.
    """
    key = _file_key(path)
    if cfg.cache_enabled:
        cached = _load_cache(key)
        if cached:
            logger.debug(f"Loaded static metrics from misc.misc.cache for {path}")
            return cached

    start = time.perf_counter()
    source = path.read_text(encoding='utf-8')

    # Complexity metrics (cyclomatic, cognitive, Halstead, MI)
    comp_metrics = analyze_complexity(source)

    # AST metrics
    tree = ast.parse(source)
    classes = [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
    funcs = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]

    # Long function detection
    long_functions = []
    for node in funcs:
        if hasattr(node, 'end_lineno'):
            length = node.end_lineno - node.lineno + 1
            if length > LONG_FUNC_THRESHOLD:
                long_functions.append({
                    'name': node.name,
                    'lineno': node.lineno,
                    'length': length
                })

    # Imports
    imports = _extract_imports(source)

    # Flake8 linting (ignore line-length)
    style_guide = flake8.get_style_guide(ignore=['E501'], max_line_length=cfg.file_read_buffer)
    report = style_guide.check_files([str(path)])
    all_issues = report.get_statistics('')
    flake8_errors = [i for i in all_issues if i.startswith('E')]
    flake8_warnings = [i for i in all_issues if i.startswith('W')]

    # Build import misc.misc.graph node and compute centrality
    graph = nx.DiGraph()
    graph.add_node(str(path))
    for mod in imports:
        graph.add_edge(str(path), mod)
    centrality = nx.degree_centrality(graph).get(str(path), 0)

    # Derived metrics
    block_cc = [b['cyclomatic_complexity'] for b in comp_metrics['blocks']]
    block_cog = [b['cognitive_complexity'] for b in comp_metrics['blocks'] if b['cognitive_complexity'] is not None]
    high_cc = sum(1 for b in comp_metrics['blocks'] if b['flag_cyclomatic'])
    high_cog = sum(1 for b in comp_metrics['blocks'] if b['flag_cognitive'])

    result = {
        'file': str(path),
        'analysis_time': round(time.perf_counter() - start, 4),

        # Code metrics
        'loc': comp_metrics['total_loc'],
        'sloc': comp_metrics['sloc'],
        'comments': comp_metrics['comments'],
        'maintainability_index': comp_metrics['maintainability_index'],
        'halstead': comp_metrics['halstead'],

        # Complexity summaries
        'avg_cyclomatic_complexity': round(sum(block_cc)/len(block_cc), 2) if block_cc else 0,
        'avg_cognitive_complexity': round(sum(block_cog)/len(block_cog), 2) if block_cog else 0,
        'high_cyclomatic_count': high_cc,
        'high_cognitive_count': high_cog,
        'long_functions': long_functions,
        'long_functions_count': len(long_functions),

        # Structural metrics
        'classes_count': len(classes),
        'functions_count': len(funcs),
        'imports': list(imports),
        'import_count': len(imports),
        'import_centrality': centrality,

        # Linting
        'flake8_errors': flake8_errors,
        'flake8_warnings': flake8_warnings,
        'flake8_errors_count': len(flake8_errors),
        'flake8_warnings_count': len(flake8_warnings),

        # Graph representation
        'import_graph': nx.to_dict_of_lists(graph)
    }

    if cfg.cache_enabled:
        _save_cache(key, result)

    return result


def analyze_project(root: str) -> list:
    """
    Walk the project directory to find .py files and analyze each in parallel.
    Returns a list of per-file metrics.
    """
    py_files = []
    for dirpath, dirnames, filenames in os.walk(root):
        # 1) Skip any excluded directory
        if any(excl in dirpath.split(os.sep) for excl in EXCLUDE_DIRS):
            continue

        # 2) Don’t descend into those dirs
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]

        for fname in filenames:
            if not fname.endswith('.py'):
                continue
            path = Path(dirpath) / fname

            # 3) Skip very large files
            if path.stat().st_size > MAX_FILE_SIZE:
                logger.debug(f"Skipping large file: {path}")
                continue

            py_files.append(path)

    metrics = []
    with ProcessPoolExecutor(max_workers=cfg.max_workers) as executor:
        futures = {executor.submit(analyze_file, p): p for p in py_files}
        for fut in as_completed(futures):
            try:
                res = fut.result()
                if res:
                    metrics.append(res)
            except Exception as e:
                logger.debug(f"Skipping file {path} due to analysis error: {e}")

    return metrics