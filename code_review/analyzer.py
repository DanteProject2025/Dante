from typing import List, Dict, Any


def analyze_code(code: str) -> Dict[str, Any]:
    # Implement code analysis logic here
    return {}


def summarize_issues(issues: List[Dict[str, Any]]) -> str:
    return ""


def recommend_fixes(issues: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return []


def compute_aggregates(metrics: List[Dict[str, Any]]) -> Dict[str, Any]:
    total_files = len(metrics)
    total_loc = sum(m.get('loc', 0) for m in metrics)
    total_sloc = sum(m.get('sloc', 0) for m in metrics)
    avg_loc = total_loc / total_files if total_files else 0
    avg_imports = sum(m.get('import_count', 0) for m in metrics) / total_files if total_files else 0

    return {
        'total_files': total_files,
        'total_loc': total_loc,
        'total_sloc': total_sloc,
        'avg_loc_per_file': avg_loc,
        'avg_imports_per_file': avg_imports,
    }


def find_top_offenders(metrics: List[Dict[str, Any]], metric_name: str) -> List[str]:
    sorted_metrics = sorted(metrics, key=lambda m: m.get(metric_name, 0), reverse=True)[:5]
    top_files = [m['file'] for m in sorted_metrics]
    return top_files


def find_longest_function(metrics: List[Dict[str, Any]]) -> Dict[str, Any]:
    longest_func = None
    max_length = 0
    for m in metrics:
        for lf in m.get('long_functions', []):
            if lf['length'] > max_length:
                longest_func = {'file': m['file'], **lf}
                max_length = lf['length']
    return longest_func or {}


def summarize_metrics(metrics: List[Dict[str, Any]]) -> Dict[str, Any]:
    aggregates = compute_aggregates(metrics)
    top_cc = find_top_offenders(metrics, 'avg_cyclomatic_complexity')
    top_cog = find_top_offenders(metrics, 'avg_cognitive_complexity')
    top_import = find_top_offenders(metrics, 'import_centrality')
    longest_func = find_longest_function(metrics)

    return {
        **aggregates,
        'top_cyclomatic_by_file': top_cc,
        'top_cognitive_by_file': top_cog,
        'top_import_centrality_by_file': top_import,
        'longest_function': longest_func
    }
