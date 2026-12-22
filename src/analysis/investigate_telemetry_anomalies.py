
import json
from pathlib import Path
from collections import Counter

path = Path("data/processed/car_data_2025.json")

with open(path, "r", encoding="utf-8") as file:
    data = json.load(file)

print("\nTELEMETRY ANOMALY INVESTIGATION")
print("=" * 60)

# Count combinations of throttle and brake
combinations = Counter(
    (row["throttle"], row["brake"])
    for row in data
)

print("\nTHROTTLE / BRAKE COMBINATIONS")
for values, count in combinations.most_common(15):
    print(values, ":", count)

# Count records with both values equal to 104
both_104 = [
    row for row in data
    if row["throttle"] == 104 and row["brake"] == 104
]

print("\nBOTH THROTTLE AND BRAKE = 104")
print("Total records:", len(both_104))

# Check whether anomalies are concentrated by driver
driver_counts = Counter(
    row["driver_number"] for row in both_104
)

print("\nANOMALIES BY DRIVER")
for driver, count in sorted(driver_counts.items()):
    print("Driver", driver, ":", count)

# Check gear values outside documented range
invalid_gears = [
    row for row in data
    if row["n_gear"] not in range(0, 9)
]

print("\nINVALID GEAR VALUES")
print("Total records:", len(invalid_gears))
print("First 10 examples:")

for row in invalid_gears[:10]:
    print({
        "date": row["date"],
        "driver_number": row["driver_number"],
        "speed": row["speed"],
        "n_gear": row["n_gear"]
    })

print("\nINVESTIGATION COMPLETED")
