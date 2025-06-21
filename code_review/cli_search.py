# === FILE: code_review/embed_refactor.py ===
import argparse
import difflib
import requests
from pathlib import Path
import chromadb
from code_review.embed_ingest import ingest_reports
from code_review.config import cfg  # Adjust import if your config is elsewhere


def ai_review_and_refactor(meta, code, model="mistral"):
    prompt = f"""You are a senior Python engineer. Review the following code and metrics:

File metrics:
{meta}

Code:
{code}

If you find a way to make this file more efficient, readable, or maintainable, respond in the following format:

---
EXPLANATION: <1-2 sentence summary of the main improvements.>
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


def connect_collection():
    chroma = chromadb.PersistentClient(path=str(cfg.cache_dir / "chroma_db"))
    return chroma.get_or_create_collection("code_review_reports")


def search_collection(collection, min_maintainability=None, max_complexity=None, keyword=None):
    results = []
    all_docs = collection.get(include=["metadatas"])
    metadatas = all_docs["metadatas"]
    ids = all_docs["ids"]
    for meta, doc_id in zip(metadatas, ids):
        if min_maintainability is not None and meta.get('maintainability', 100) > min_maintainability:
            continue
        if max_complexity is not None and meta.get('complexity', 0) < max_complexity:
            continue
        if keyword and keyword.lower() not in doc_id.lower():
            continue
        results.append((doc_id, meta))
    return results


def reingest_file(path):
    print(f"Re-ingesting {path} to update vector DB...")
    ingest_reports([Path(path)])


def auto_refactor_file(meta, model="mistral", approve_each=True, dry_run=True):
    path = meta['path']
    print(f"\n=== {path} ===")
    try:
        with open(path, encoding='utf-8') as f:
            original_code = f.read()
    except Exception as e:
        print(f"Failed to read {path}: {e}")
        return False

    print("Calling Mistral (Ollama) for review & refactor...")
    response = ai_review_and_refactor(meta, original_code, model=model)

    # Parse explanation and code
    explanation, new_code = "", ""
    if "EXPLANATION:" in response and "NEW CODE:" in response:
        explanation = response.split("EXPLANATION:")[1].split("NEW CODE:")[0].strip("- \n")
        new_code = response.split("NEW CODE:")[1].split("---")[0].strip("- \n")
    else:
        new_code = response

    print(f"\nAI EXPLANATION: {explanation}\n")

    if new_code.strip().upper() == "NO CHANGE NEEDED":
        print("AI: No change needed.")
        return False
    if new_code.strip() == original_code.strip():
        print("AI: No substantive changes.")
        return False

    diff = difflib.unified_diff(
        original_code.splitlines(), new_code.splitlines(),
        fromfile=path, tofile=path + ".ai", lineterm=''
    )
    diff_output = "\n".join(diff)
    print(diff_output)

    if approve_each:
        user_input = input("\nApply this AI refactor? (y/N): ")
        if user_input.strip().lower() != "y":
            print("Skipped.")
            return False

    if not dry_run:
        backup_path = str(path) + ".bak"
        with open(backup_path, "w", encoding="utf-8") as f:
            f.write(original_code)
        with open(path, "w", encoding="utf-8") as f:
            f.write(new_code)
        print(f"Refactored {path} (backup at {backup_path})")
        reingest_file(path)  # Update vector DB with improved code
    else:
        print(f"Dry run: {path} would be updated. Use --apply to actually write changes.")
    return True


def auto_refactor(
    model="mistral",
    approve_each=True,
    dry_run=True,
    limit=None,
    min_maintainability=None,
    max_complexity=None,
    keyword=None
):
    collection = connect_collection()
    results = search_collection(collection, min_maintainability, max_complexity, keyword)
    print(f"Auto-refactor: {len(results)} candidate files.")
    count = 0
    for doc_id, meta in results:
        if limit and count >= limit:
            break
        success = auto_refactor_file(meta, model=model, approve_each=approve_each, dry_run=dry_run)
        if success:
            count += 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Self-improving AI code refactor (Ollama, local, explain+reingest)"
    )
    parser.add_argument("--model", type=str, default="mistral",
                        help="Ollama model (default: mistral)")
    parser.add_argument(
        "--no-approve", action="store_true",
        help="Don't ask for approval; apply all changes directly")
    parser.add_argument(
        "--apply", action="store_true",
        help="Actually write changes (not a dry run)")
    parser.add_argument("--limit", type=int, help="Limit number of files to refactor")
    parser.add_argument(
        "--min_maintainability", type=float,
        help="Only refactor files with maintainability ≤ value")
    parser.add_argument(
        "--max_complexity", type=float,
        help="Only refactor files with complexity ≥ value")
    parser.add_argument(
        "--keyword", type=str,
        help="Only refactor files containing keyword in filename")
    args = parser.parse_args()
    auto_refactor(
        model=args.model,
        approve_each=not args.no_approve,
        dry_run=not args.apply,
        limit=args.limit,
        min_maintainability=args.min_maintainability,
        max_complexity=args.max_complexity,
        keyword=args.keyword
    )
