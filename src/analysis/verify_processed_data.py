
import json
from pathlib import Path

RAW_FOLDER = Path("data/raw")
PROCESSED_FOLDER = Path("data/processed")

files = sorted(RAW_FOLDER.glob("*.json"))

print("\nF1 PROCESSED DATA VERIFICATION")
print("=" * 65)

total_raw = 0
total_processed = 0
all_passed = True

for raw_file in files:
    processed_file = PROCESSED_FOLDER / raw_file.name

    if not processed_file.exists():
        print(f"\nFAIL: {raw_file.name} is missing")
        all_passed = False
        continue

    try:
        with open(raw_file, "r", encoding="utf-8") as f:
            raw_data = json.load(f)

        with open(processed_file, "r", encoding="utf-8") as f:
            processed_data = json.load(f)

        if not isinstance(raw_data, list) or not isinstance(processed_data, list):
            print(f"\nFAIL: {raw_file.name} is not a JSON list")
            all_passed = False
            continue

        raw_count = len(raw_data)
        processed_count = len(processed_data)

        total_raw += raw_count
        total_processed += processed_count

        print(f"\nFile: {raw_file.name}")
        print(f"Raw records: {raw_count}")
        print(f"Processed records: {processed_count}")
        print(f"Difference: {raw_count - processed_count}")

        print("Status: PASS")

    except Exception as error:
        print(f"\nFAIL: {raw_file.name} - {error}")
        all_passed = False

print("\n" + "=" * 65)
print("FINAL SUMMARY")
print("=" * 65)
print(f"Raw total records: {total_raw}")
print(f"Processed total records: {total_processed}")
print(f"Records removed: {total_raw - total_processed}")
print(f"Files checked: {len(files)}")
print(f"Overall status: {'PASS' if all_passed else 'CHECK REQUIRED'}")
