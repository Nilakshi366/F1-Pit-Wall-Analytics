
import json
from pathlib import Path
from collections import Counter

file_path = Path("data/processed/car_data_2025.json")

with open(file_path, "r", encoding="utf-8") as file:
    data = json.load(file)

print("\nF1 TELEMETRY VALUE INVESTIGATION")
print("=" * 60)

for field in ["throttle", "brake", "speed", "rpm", "n_gear", "drs"]:

    values = [
        row.get(field)
        for row in data
        if isinstance(row.get(field), (int, float))
    ]

    counts = Counter(values)

    print(f"\nFIELD: {field.upper()}")
    print("Total numeric values:", len(values))

    if values:
        print("Minimum:", min(values))
        print("Maximum:", max(values))
        print("Most common values:", counts.most_common(20))

# Investigate throttle outside expected percentage range
invalid_throttle = [
    row for row in data
    if isinstance(row.get("throttle"), (int, float))
    and not 0 <= row["throttle"] <= 100
]

print("\nTHROTTLE OUT-OF-RANGE INVESTIGATION")
print("Total suspicious records:", len(invalid_throttle))
print("First 10 examples:")

for row in invalid_throttle[:10]:
    print({
        "date": row.get("date"),
        "driver_number": row.get("driver_number"),
        "speed": row.get("speed"),
        "throttle": row.get("throttle")
    })

# Investigate brake values other than 0 or 100
unusual_brake = [
    row for row in data
    if isinstance(row.get("brake"), (int, float))
    and row["brake"] not in (0, 100)
]

print("\nBRAKE VALUE INVESTIGATION")
print("Values other than 0 and 100:", len(unusual_brake))
print("First 10 examples:")

for row in unusual_brake[:10]:
    print({
        "date": row.get("date"),
        "driver_number": row.get("driver_number"),
        "speed": row.get("speed"),
        "brake": row.get("brake")
    })

print("\nINVESTIGATION COMPLETED")
