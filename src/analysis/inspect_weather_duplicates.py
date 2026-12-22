
import json
from pathlib import Path
from collections import defaultdict

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FILE_PATH = PROJECT_ROOT / "data" / "raw" / "weather_2025.json"

with open(FILE_PATH, "r", encoding="utf-8") as file:
    records = json.load(file)

groups = defaultdict(list)

for record in records:
    key = (
        record.get("session_key"),
        record.get("date")
    )
    groups[key].append(record)

duplicates = {
    key: group
    for key, group in groups.items()
    if len(group) > 1
}

print("\nWEATHER DUPLICATE INVESTIGATION")
print("=" * 55)

print("Total weather records:", len(records))
print("Duplicate key groups:", len(duplicates))

identical_groups = 0
different_groups = 0

for key, group in duplicates.items():

    unique_records = {
        json.dumps(record, sort_keys=True)
        for record in group
    }

    if len(unique_records) == 1:
        identical_groups += 1
    else:
        different_groups += 1

print("Completely identical duplicate groups:", identical_groups)
print("Groups with different readings:", different_groups)

print("\nSAMPLE DUPLICATE RECORDS")
print("-" * 55)

for index, (key, group) in enumerate(duplicates.items()):

    if index == 5:
        break

    print("\nSession key:", key[0])
    print("Date:", key[1])
    print("Records sharing this key:")

    for record in group:
        print(record)

print("\nInvestigation completed.")
