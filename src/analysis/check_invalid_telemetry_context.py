
import json
from pathlib import Path
from collections import Counter

path = Path("data/processed/car_data_2025.json")

with open(path, "r", encoding="utf-8") as file:
    data = json.load(file)

print("\nINVALID TELEMETRY CONTEXT ANALYSIS")
print("=" * 60)

# Throttle 104: compare stationary and moving cars
throttle_104 = [
    row for row in data if row["throttle"] == 104
]

print("\nTHROTTLE = 104")
print("Total:", len(throttle_104))
print("Speed distribution:")

print(Counter(
    "Stationary" if row["speed"] == 0 else "Moving"
    for row in throttle_104
))

# Brake 104: compare stationary and moving cars
brake_104 = [
    row for row in data if row["brake"] == 104
]

print("\nBRAKE = 104")
print("Total:", len(brake_104))

print(Counter(
    "Stationary" if row["speed"] == 0 else "Moving"
    for row in brake_104
))

# Gear values outside 0-8
invalid_gears = [
    row for row in data
    if row["n_gear"] not in range(0, 9)
]

print("\nINVALID GEAR RECORDS")
print("Total:", len(invalid_gears))

print("By driver:")
print(Counter(row["driver_number"] for row in invalid_gears))

print("By gear value:")
print(Counter(row["n_gear"] for row in invalid_gears))

print("\nINVESTIGATION COMPLETED")
