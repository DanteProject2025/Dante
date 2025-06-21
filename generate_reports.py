import os
import json
from pathlib import Path
from code_review.analyzer import analyze_code  # your custom analyzer
from code_review.embed_ingest import ingest_reports

REPORTS_DIR = Path("reports")
SRC_DIRS = [Path("code_review"), Path("agent"), Path("human_element")]  # add more as needed

def generate_report_for_file(filepath: Path):
    print(f"Analyzing {filepath}...")
    try:
        code = filepath.read_text(encoding="utf-8")
        report = analyze_code(code)  # Should return a dict or list with analysis

        if not isinstance(report, list):
            report = [report]

        for record in report:
            if isinstance(record, dict):
                try:
                    relative_path = filepath.relative_to(Path.cwd())
                except ValueError:
                    relative_path = filepath.resolve()
                record.setdefault("file", str(relative_path))

        REPORTS_DIR.mkdir(exist_ok=True)
        report_path = REPORTS_DIR / (filepath.stem + ".json")
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        print(f"Saved report to {report_path}")
    except Exception as e:
        print(f"Failed to analyze {filepath}: {e}")

def generate_reports():
    for src_dir in SRC_DIRS:
        for root, _, files in os.walk(src_dir):
            for file in files:
                if file.endswith(".py"):
                    filepath = Path(root) / file
                    generate_report_for_file(filepath)

def ingest_all_reports():
    json_reports = list(REPORTS_DIR.glob("*.json"))
    if not json_reports:
        print("No JSON reports found to ingest.")
        return
    print(f"Ingesting {len(json_reports)} reports into vector DB...")
    ingest_reports(json_reports)
    print("Ingestion complete.")

if __name__ == "__main__":
    generate_reports()
    ingest_all_reports()
