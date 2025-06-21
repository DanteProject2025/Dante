import os
import sys
import re
import difflib
import requests
from pathlib import Path
from datetime import datetime
from tqdm import tqdm  # pip install tqdm
import chromadb
import subprocess
import time
import json

from code_review.embed_ingest import ingest_reports
from code_review.config import cfg  # Make sure this exists with your settings
from code_review.analyzer import analyze_code  # Your code analyzer function


REPORTS_DIR = Path("reports")
SRC_DIRS = [Path("code_review"), Path("agent"), Path("human_element")]  # Adjust source dirs here


def connect_collection():
    chroma = chromadb.PersistentClient(path=str(cfg.cache_dir / "chroma_db"))
    return chroma.get_or_create_collection("code_review_reports")


def strip_code_fences(text):
    """Remove all Markdown code fences (```python, ```) from text."""
    return "\n".join(line for line in text.splitlines() if not re.match(r"^\s*```", line))


def ai_review_and_refactor(meta, code, model="mistral"):
    prompt = f"""You are a senior Python engineer. Review the following code and metrics:

File metrics:
{meta}

Code:
{code}

If you find a way to make this file more efficient, readable, or maintainable, respond in the following format:

---
EXPLANATION: <1-2 sentence natural language summary of the main improvements.>
---
NEW CODE:
<the improved code, as a complete replacement>
---
If the code is already optimal, reply with:
EXPLANATION: No change needed.
NEW CODE: NO CHANGE NEEDED.
"""
    r = requests.post(
        "http://localhost:11434/api/generate",
        json={"model": model, "prompt": prompt, "stream": False}
    )
    r.raise_for_status()
    return r.json()["response"].strip()


def backup_file(path):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = f"{path}.bak_{timestamp}"
    os.rename(path, backup_path)
    print(f"Backup created: {backup_path}")
    return backup_path


def git_commit(path, explanation):
    try:
        subprocess.run(["git", "add", path], check=True)
        commit_msg = f"[auto_refactor] {os.path.basename(path)}: {explanation[:72]}"
        result = subprocess.run(["git", "commit", "-m", commit_msg],
                                capture_output=True, text=True, check=True)
        print(f"Committed: {commit_msg}\n{result.stdout}")
    except Exception as e:
        print(f"Git commit failed: {e}")


def reingest_file(path):
    # Assuming the report is at path + '.json'
    json_report_path = Path(str(path) + ".json")
    if json_report_path.exists():
        print(f"Re-ingesting report {json_report_path} to update vector DB...")
        ingest_reports([json_report_path])
    else:
        print(f"No JSON report found for {path}, skipping re-ingest.")


def skip_file(path):
    return (
        path.endswith('.bak')
        or '.bak_' in path
        or path.endswith('.ai')
        or path.endswith('.tmp')
        or path.startswith('.')
        or not path.endswith('.py')
    )


def auto_refactor_file(meta, model="mistral", dry_run=True):
    path = meta['path']
    if skip_file(path):
        return False, None

    try:
        with open(path, encoding='utf-8') as f:
            original_code = f.read()
    except Exception as e:
        print(f"Failed to read {path}: {e}")
        return False, None

    response = ai_review_and_refactor(meta, original_code, model=model)
    explanation, new_code = "", ""
    if "EXPLANATION:" in response and "NEW CODE:" in response:
        explanation = response.split("EXPLANATION:")[1].split("NEW CODE:")[0].strip("- \n")
        new_code = response.split("NEW CODE:")[1].split("---")[0].strip("- \n")
    else:
        new_code = response

    # Remove code fences if present
    new_code = strip_code_fences(new_code)

    if new_code.strip().upper() == "NO CHANGE NEEDED":
        return False, "No change needed."
    if new_code.strip() == original_code.strip():
        return False, "No substantive changes."

    # Here you can add your neural network refactor logging if you want

    if not dry_run:
        backup_file(path)
        with open(path, "w", encoding="utf-8") as f:
            f.write(new_code)
        git_commit(path, explanation)
        reingest_file(path)

    return True, explanation or "AI Refactor applied."


def estimate_run_time(results, model="mistral"):
    per_file_sec = 15  # Average LLM time per file, adjust as needed
    return len(results) * per_file_sec


def generate_report_for_file(filepath: Path):
    try:
        code = filepath.read_text(encoding="utf-8")
        report = analyze_code(code)
        if not isinstance(report, list):
            report = [report]
        REPORTS_DIR.mkdir(exist_ok=True)
        report_path = REPORTS_DIR / (filepath.stem + ".json")
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        print(f"Report generated: {report_path}")
    except Exception as e:
        print(f"Failed to generate report for {filepath}: {e}")


def generate_reports(full=True):
    for src_dir in SRC_DIRS:
        for root, _, files in os.walk(src_dir):
            for file in files:
                if file.endswith(".py"):
                    filepath = Path(root) / file
                    generate_report_for_file(filepath)
    print(f"Generated reports for source files.")


def ingest_all_reports():
    json_reports = list(REPORTS_DIR.glob("*.json"))
    if not json_reports:
        print("No JSON reports found for ingestion.")
        return
    print(f"Ingesting {len(json_reports)} reports...")
    ingest_reports(json_reports)
    print("Ingestion complete.")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Self-improving AI code refactor (Ollama+Git)")
    parser.add_argument("--model", type=str, default="mistral",
                        help="Ollama model (default: mistral)")
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Actually write changes (not a dry run)")
    parser.add_argument("--limit", type=int, help="Limit number of files to refactor")
    parser.add_argument(
        "--min_maintainability",
        type=float,
        help="Only refactor files with maintainability ≤ value")
    parser.add_argument(
        "--max_complexity",
        type=float,
        help="Only refactor files with complexity ≥ value")
    parser.add_argument(
        "--keyword",
        type=str,
        help="Only refactor files containing keyword in filename")
    parser.add_argument(
        "--generate-reports",
        action="store_true",
        help="Generate and ingest code analysis reports before refactoring"
    )
    args = parser.parse_args()

    if args.generate_reports:
        print("Generating code analysis reports...")
        generate_reports(full=True)
        ingest_all_reports()

    collection = connect_collection()
    all_docs = collection.get(include=["metadatas"])
    metadatas = all_docs["metadatas"]
    ids = all_docs["ids"]
    results = []
    for doc_id, meta in zip(ids, metadatas):
        if skip_file(meta['path']):
            continue
        if args.min_maintainability is not None and meta.get(
                'maintainability', 100) > args.min_maintainability:
            continue
        if args.max_complexity is not None and meta.get('complexity', 0) < args.max_complexity:
            continue
        if args.keyword and args.keyword.lower() not in doc_id.lower():
            continue
        results.append((doc_id, meta))
    print(f"\nAuto-refactor: {len(results)} candidate files.\n")

    est_time = estimate_run_time(results, args.model)
    mins = est_time // 60
    secs = est_time % 60
    print(f"Estimated run time: {mins} min {secs} sec for {len(results)} files.")
    if not args.apply:
        print("Dry run mode (no changes written). Use --apply to actually modify files.")
    answer = input("Proceed with auto-refactor? (y/N): ")
    if not answer.strip().lower().startswith("y"):
        print("Aborted.")
        return

    print("Processing files...\n")
    pbar = tqdm(total=len(results), ncols=80, desc="Refactor Progress")
    change_log = []
    for idx, (doc_id, meta) in enumerate(results):
        if args.limit and idx >= args.limit:
            break
        success, explanation = auto_refactor_file(meta, model=args.model, dry_run=not args.apply)
        if success:
            summary = f"{meta['path']}: {explanation}"
            change_log.append(summary)
        pbar.update(1)
    pbar.close()
    print("\nSummary of changes:")
    for item in change_log:
        print("  -", item)
    print("\nAll done.")


if __name__ == "__main__":
    main()
