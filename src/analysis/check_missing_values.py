
import json
from pathlib import Path
from collections import Counter

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_FOLDER = PROJECT_ROOT / "data" / "raw"

FILES = [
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

def is_missing(value):
    return (
        value is None
        or value == ""
        or value == []
    )

print("\nF1 PIT WALL INTELLIGENCE")
print("MISSING VALUE ANALYSIS")
print("=" * 55)

for filename in FILES:

    file_path = RAW_DATA_FOLDER / filename

    print(f"\nDATASET: {filename}")
    print("-" * 55)

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not data:
        print("No records available.")
        continue

    missing_counts = Counter()
    missing_rows = Counter()

    for record in data:

        if not isinstance(record, dict):
            continue

        for column, value in record.items():

            if is_missing(value):
                missing_counts[column] += 1
                missing_rows[column] += 1

    total_records = len(data)

    if not missing_counts:
        print("No missing values found.")
    else:
        print("Total records:", total_records)
        print("\nColumns containing missing values:")

        for column, count in sorted(missing_counts.items()):

            percentage = (count / total_records) * 100

            print(
                f"{column}: {count} missing "
                f"({percentage:.2f}%)"
            )

print("\n" + "=" * 55)
print("MISSING VALUE ANALYSIS COMPLETED")
print("=" * 55)
