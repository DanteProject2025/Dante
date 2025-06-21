# tools/tree.py

from pathlib import Path


def print_tree_level_1_with_files(root: Path):
    print(f"\n📁 Project Tree: {root.name}\n")

    for entry in sorted(root.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower())):
        if entry.name.startswith(".") or entry.name == "__pycache__":
            continue

        if entry.is_dir():
            print(f"📂 {entry.name}/")
            for sub in sorted(entry.iterdir(), key=lambda x: x.name.lower()):
                if sub.is_file() and sub.suffix in {".py", ".ipynb"}:
                    print(f"    📄 {sub.name}")
        elif entry.suffix in {".py", ".ipynb"}:
            print(f"📄 {entry.name}")


if __name__ == "__main__":
    root_dir = Path(".").resolve()
    print_tree_level_1_with_files(root_dir)
