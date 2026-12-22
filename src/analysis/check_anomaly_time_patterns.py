
import json
from pathlib import Path
from collections import Counter, defaultdict

path = Path("data/processed/car_data_2025.json")

with open(path, "r", encoding="utf-8") as file:
    data = json.load(file)

print("\nTELEMETRY TIME-PATTERN INVESTIGATION")
print("=" * 65)

# Group throttle and brake anomalies by minute
minute_groups = defaultdict(list)

for row in data:
    if row["throttle"] == 104 or row["brake"] == 104:
        minute = row["date"][:16]
        minute_groups[minute].append(row)

print("\nANOMALIES BY MINUTE")
print("Total affected minutes:", len(minute_groups))

for minute, records in list(sorted(minute_groups.items()))[:10]:
    drivers = len(set(r["driver_number"] for r in records))
    print(minute, "| Records:", len(records), "| Drivers:", drivers)

print("\nLAST 10 AFFECTED MINUTES")

for minute, records in list(sorted(minute_groups.items()))[-10:]:
    drivers = len(set(r["driver_number"] for r in records))
    print(minute, "| Records:", len(records), "| Drivers:", drivers)

# Investigate gear 128 separately
gear_128 = [
    row for row in data
    if row["n_gear"] == 128
]

print("\nGEAR 128 INVESTIGATION")
print("Total records:", len(gear_128))

for row in gear_128[:10]:
    print({
        "date": row["date"],
        "driver": row["driver_number"],
        "speed": row["speed"],
        "rpm": row["rpm"],
        "gear": row["n_gear"]
    })

print("\nSESSION KEYS")
print(Counter(row["session_key"] for row in data))

print("\nINVESTIGATION COMPLETED")
