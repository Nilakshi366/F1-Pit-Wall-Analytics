
import json
from pathlib import Path
from collections import Counter

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_FOLDER = PROJECT_ROOT / "data" / "raw"

# Candidate identifying columns for each dataset
DATASETS = {
    "meetings_2025.json": ["meeting_key"],
    "sessions_2025.json": ["session_key"],
    "drivers_2025.json": ["session_key", "driver_number"],
    "laps_2025.json": ["session_key", "driver_number", "lap_number"],
    "pit_stops_2025.json": ["session_key", "driver_number", "date"],
    "weather_2025.json": ["session_key", "date"],
    "positions_2025.json": ["session_key", "driver_number", "date"],
    "race_control_2025.json": ["session_key", "date", "message"],
    "intervals_2025.json": ["session_key", "driver_number", "date"],
    "stints_2025.json": ["session_key", "driver_number", "stint_number"],
    "session_results_2025.json": ["session_key", "driver_number"],
    "car_data_2025.json": ["session_key", "driver_number", "date"]
}

print("\nF1 PIT WALL INTELLIGENCE")
print("DUPLICATE RECORD ANALYSIS")
print("=" * 60)

for filename, key_columns in DATASETS.items():

    file_path = RAW_FOLDER / filename

    with open(file_path, "r", encoding="utf-8") as file:
        records = json.load(file)

    keys = []
    missing_key_records = 0

    for record in records:

        key = tuple(record.get(column) for column in key_columns)

        if any(value is None for value in key):
            missing_key_records += 1
        else:
            keys.append(key)

    counts = Counter(keys)

    duplicate_groups = sum(
        1 for count in counts.values() if count > 1
    )

    extra_duplicate_records = sum(
        count - 1 for count in counts.values() if count > 1
    )

    print("\nDataset:", filename)
    print("Total records:", len(records))
    print("Key columns:", key_columns)
    print("Records with missing key values:", missing_key_records)
    print("Duplicate key groups:", duplicate_groups)
    print("Extra duplicate records:", extra_duplicate_records)

    if extra_duplicate_records == 0:
        print("RESULT: No duplicate keys found.")
    else:
        print("RESULT: Duplicate keys require investigation.")

print("\n" + "=" * 60)
print("DUPLICATE ANALYSIS COMPLETED")
