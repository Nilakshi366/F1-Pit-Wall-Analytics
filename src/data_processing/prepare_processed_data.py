
import json
import shutil
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_FOLDER = PROJECT_ROOT / "data" / "raw"
PROCESSED_FOLDER = PROJECT_ROOT / "data" / "processed"

PROCESSED_FOLDER.mkdir(parents=True, exist_ok=True)

files = [
    "meetings_2025.json",
    "sessions_2025.json",
    "drivers_2025.json",
    "laps_2025.json",
    "pit_stops_2025.json",
    "weather_2025.json",
    "positions_2025.json",
    "race_control_2025.json",
    "intervals_2025.json",
    "stints_2025.json",
    "session_results_2025.json",
    "car_data_2025.json"
]

print("\nF1 PIT WALL INTELLIGENCE")
print("DATA PROCESSING")
print("=" * 65)

total_original = 0
total_processed = 0

for filename in files:

    source = RAW_FOLDER / filename
    destination = PROCESSED_FOLDER / filename

    if not source.exists():
        print(f"\nMISSING FILE: {filename}")
        continue

    if filename == "weather_2025.json":

        with open(source, "r", encoding="utf-8") as file:
            records = json.load(file)

        original_count = len(records)

        unique_records = []
        seen = set()

        for record in records:
            record_key = json.dumps(
                record,
                sort_keys=True
            )

            if record_key not in seen:
                seen.add(record_key)
                unique_records.append(record)

        with open(destination, "w", encoding="utf-8") as file:
            json.dump(
                unique_records,
                file,
                indent=2,
                ensure_ascii=False
            )

        processed_count = len(unique_records)

    else:

        with open(source, "r", encoding="utf-8") as file:
            records = json.load(file)

        original_count = len(records)
        processed_count = original_count

        shutil.copy2(source, destination)

    total_original += original_count
    total_processed += processed_count

    print(f"\nFile: {filename}")
    print("Original records:", original_count)
    print("Processed records:", processed_count)
    print("Records removed:", original_count - processed_count)
    print("Status: SUCCESS")

print("\n" + "=" * 65)
print("PROCESSING SUMMARY")
print("=" * 65)

print("Total original records:", total_original)
print("Total processed records:", total_processed)
print("Total records removed:", total_original - total_processed)

print("\nProcessed files saved in:")
print(PROCESSED_FOLDER)

print("\nData processing completed.")
