
import json
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "processed"

JSON_FILES = [
    "weather_2025.json",
    "race_control_2025.json",
    "pit_stops_2025.json",
    "stints_2025.json",
    "session_results_2025.json",
    "laps_2025.json",
    "positions_2025.json",
    "intervals_2025.json",
    "car_data_2025.json"
]


def inspect_first_record(file_path):
    decoder = json.JSONDecoder()

    with open(file_path, "r", encoding="utf-8") as file:
        first_char = file.read(1)

        if first_char != "[":
            raise ValueError("Expected a JSON array.")

        while True:
            char = file.read(1)
            if not char or char not in " \r\n\t,":
                break

        remaining = char + file.read(200000)
        record, _ = decoder.raw_decode(remaining)

        return record


print("\nJSON DATASET COLUMN INSPECTION")
print("=" * 65)

for filename in JSON_FILES:
    path = DATA / filename
    record = inspect_first_record(path)

    print(f"\n{filename}")
    print("Columns:", list(record.keys()))

csv_path = DATA / "car_data_2025_analysis_ready.csv"

print("\n\nCLEANED TELEMETRY CSV")
print("=" * 65)

with open(csv_path, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.reader(file)
    print("Columns:", next(reader))

print("\nDataset inspection completed.")
