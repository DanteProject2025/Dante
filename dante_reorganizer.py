import os
import shutil
import re
import sys
import pkgutil
from pathlib import Path
from tqdm import tqdm

ROOT_DIR = Path(".").resolve()
SKIP_FOLDERS = {"venv", ".git", ".pytest_cache", "__pycache__", "legacy", "Scripts", "backup"}
ARCHIVE_SUFFIXES = [".bak", ".ai"]
JUNK_PATTERNS = [".pyc", ".pyo", ".pkl", ".swp", ".egg-info", ".DS_Store", "~", ".tmp", ".old"]
JUNK_DIRS = {"__pycache__", "build", "dist", ".pytest_cache"}
JUNK_KEYWORDS = ["openapi", "swagger", "subjectaccessreview", "kubernetes"]

SUGGESTED_STRUCTURE = {
    "core": [], "ui": [], "tests": [], "code_review": [], "tools": [],
    "history": [], "human_element": [], "utils": [], "scripts": [], "misc": []
}


def should_skip(path: Path):
    return (
        any(part in SKIP_FOLDERS for part in path.parts)
        or path.name == Path(__file__).name
    )


def resolve_stdlib_conflicts(root_dir: Path, skip_dirs):
    stdlib_modules = set(sys.builtin_module_names)
    stdlib_modules.update({mod.name for mod in pkgutil.iter_modules()})

    conflicts = []
    for path in root_dir.rglob("*.py"):
        if any(part in skip_dirs for part in path.parts) or path.name == Path(__file__).name:
            continue
        if path.stem in stdlib_modules:
            new_name = f"custom_{path.name}"
            new_path = path.with_name(new_name)
            print(f"⚠️ Auto-renaming conflict: {path} → {new_path}")
            shutil.move(path, new_path)
            conflicts.append((path, new_path))
    return conflicts


def restore_files_from_legacy():
    legacy_dir = ROOT_DIR / "legacy"
    if not legacy_dir.exists():
        print("Legacy directory not found. Skipping restore.")
        return
    for bak_file in legacy_dir.rglob("*.bak"):
        original_name = bak_file.stem
        restore_path = ROOT_DIR / original_name
        print(f"Restoring {bak_file} -> {restore_path}")
        shutil.move(str(bak_file), restore_path)


def collect_py_files():
    return [p for p in ROOT_DIR.rglob("*.py") if not should_skip(p)]


def collect_junk():
    junk = []
    for path in ROOT_DIR.rglob("*"):
        if should_skip(path):
            continue
        if path.is_dir() and path.name.lower() in JUNK_DIRS:
            junk.append(path)
        elif any(path.name.endswith(pat) for pat in JUNK_PATTERNS):
            junk.append(path)
        elif any(keyword in path.name.lower() for keyword in JUNK_KEYWORDS):
            junk.append(path)
    return junk


def archive_files(files):
    for file in files:
        backup_dir = file.parent / "backup"
        backup_dir.mkdir(exist_ok=True)
        dest = backup_dir / file.name
        print(f"Archiving {file} -> {dest}")
        shutil.move(str(file), dest)


def remove_files(files):
    for file in files:
        try:
            if file.is_dir():
                shutil.rmtree(file)
            else:
                file.unlink()
            print(f"Deleted {file}")
        except Exception as e:
            print(f"Failed to delete {file}: {e}")


def suggest_structure(files):
    plan = {k: [] for k in SUGGESTED_STRUCTURE}
    for file in files:
        rel_parts = file.relative_to(ROOT_DIR).parts
        placed = False
        for cat in plan:
            if rel_parts[0].startswith(cat):
                plan[cat].append(file)
                placed = True
                break
        if not placed:
            plan["misc"].append(file)
    return plan


def move_files(plan):
    for cat, files in plan.items():
        dest_folder = ROOT_DIR / cat
        dest_folder.mkdir(exist_ok=True)
        for file in files:
            dest = dest_folder / file.name
            if file.resolve() != dest.resolve():
                print(f"Moving {file} -> {dest}")
                shutil.move(str(file), dest)


def build_import_mapping(plan):
    mapping = {}
    for cat, files in plan.items():
        for file in files:
            old_path = ".".join(file.relative_to(ROOT_DIR).with_suffix('').parts)
            new_path = f"{cat}.{file.stem}"
            mapping[old_path] = new_path
    return mapping


def update_imports(mapping, verbose=False):
    pyfiles = [p for p in ROOT_DIR.rglob("*.py") if not should_skip(p)]
    with tqdm(total=len(pyfiles), desc="Rewriting imports") as bar:
        for pyfile in pyfiles:
            try:
                code = pyfile.read_text(encoding='utf-8')
                orig_code = code
                for old, new in mapping.items():
                    code = re.sub(rf"\bimport {old}\b", f"import {new}", code)
                    code = re.sub(rf"\bfrom {old}\b", f"from {new}", code)
                if orig_code != code:
                    pyfile.write_text(code, encoding='utf-8')
                    if verbose:
                        bar.write(f"Updated imports in {pyfile}")
            except Exception as e:
                if verbose:
                    bar.write(f"Failed to update {pyfile}: {e}")
            bar.update()


if __name__ == "__main__":
    print("\n🔍 Resolving standard library conflicts...")
    resolve_stdlib_conflicts(ROOT_DIR, SKIP_FOLDERS)

    print("\n📦 Restoring legacy files (if any)...")
    restore_files_from_legacy()

    print("\n🧹 Collecting files...")
    py_files = collect_py_files()
    junk_files = collect_junk()

    print("\n📁 Archiving .bak/.ai files into local backups...")
    archive_files([p for p in py_files if any(p.name.endswith(suffix)
                  for suffix in ARCHIVE_SUFFIXES)])

    print("\n🗑️ Removing junk files...")
    remove_files(junk_files)

    py_files = [p for p in py_files if p not in junk_files]

    print("\n🗂️ Suggesting file structure...")
    plan = suggest_structure(py_files)

    print("\n🚚 Moving files into structured folders...")
    move_files(plan)

    print("\n🔄 Rewriting imports...")
    mapping = build_import_mapping(plan)
    update_imports(mapping, verbose=False)

    print("\n✅ Project cleanup and reorganization complete.")
