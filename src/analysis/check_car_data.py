
import json
from pathlib import Path
from collections import Counter

PROJECT_ROOT = Path(__file__).resolve().parents[2]

FILE_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "car_data_2025.json"
)

with open(FILE_PATH, "r", encoding="utf-8") as file:
    car_data = json.load(file)

print("\nCAR DATA QUALITY CHECK")
print("======================")

print("Total records:", len(car_data))

driver_counts = Counter(
    record.get("driver_number")
    for record in car_data
)

print("\nRecords per driver:")
for driver, count in sorted(
    driver_counts.items(),
    key=lambda item: (item[0] is None, item[0])
):
    print(f"Driver {driver}: {count}")

session_keys = set(
    record.get("session_key")
    for record in car_data
)

print("\nUnique session keys:", session_keys)

print("\nAvailable columns:")
if car_data:
    print(list(car_data[0].keys()))

print("\nFirst record:")
if car_data:
    print(car_data[0])

print("\nData quality check completed.")
