import json
from pathlib import Path

def validate_reports_folder(folder_path):
    folder = Path(folder_path)
    json_files = list(folder.glob("*.json"))
    print(f"Found {len(json_files)} JSON report files in {folder}")

    for jf in json_files:
        print(f"\nValidating {jf.name}...")
        with open(jf, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError as e:
                print(f"  ERROR: Invalid JSON - {e}")
                continue

            # If data is a list of records
            if isinstance(data, list):
                for idx, record in enumerate(data):
                    if not isinstance(record, dict):
                        print(f"  WARNING: Record {idx} is not a dict")
                        continue
                    if "file" not in record:
                        print(f"  WARNING: Record {idx} missing 'file' key")
            # If data is a dict, try to find records list inside (common pattern)
            elif isinstance(data, dict):
                found_records = False
                for key, val in data.items():
                    if isinstance(val, list):
                        found_records = True
                        for idx, record in enumerate(val):
                            if not isinstance(record, dict):
                                print(f"  WARNING: Record {idx} under '{key}' is not a dict")
                                continue
                            if "file" not in record:
                                print(f"  WARNING: Record {idx} under '{key}' missing 'file' key")
                if not found_records:
                    print("  WARNING: No list of records found in JSON top-level keys")
            else:
                print("  WARNING: JSON root is not a list or dict")

if __name__ == "__main__":
    # Replace with your actual reports folder path
    validate_reports_folder("reports")