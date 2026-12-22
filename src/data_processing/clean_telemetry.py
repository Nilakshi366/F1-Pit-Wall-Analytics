
import json
import csv
from pathlib import Path
from collections import Counter

input_path = Path("data/processed/car_data_2025.json")
output_path = Path("data/processed/car_data_2025_analysis_ready.csv")

print("\nF1 TELEMETRY DATA CLEANING")
print("=" * 60)

# Load the original processed telemetry data
with open(input_path, "r", encoding="utf-8") as file:
    data = json.load(file)

print("Records loaded:", len(data))

columns = [
    "date",
    "session_key",
    "driver_number",
    "speed",
    "rpm",
    "drs",
    "throttle_raw",
    "throttle_clean",
    "throttle_quality_flag",
    "brake_raw",
    "brake_clean",
    "brake_quality_flag",
    "n_gear_raw",
    "n_gear_clean",
    "gear_quality_flag",
]

throttle_flags = Counter()
brake_flags = Counter()
gear_flags = Counter()

# Create a separate analysis-ready CSV
with open(output_path, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=columns)
    writer.writeheader()

    for row in data:
        throttle = row["throttle"]
        brake = row["brake"]
        gear = row["n_gear"]

        # Throttle: valid percentage is 0 to 100
        if isinstance(throttle, (int, float)) and 0 <= throttle <= 100:
            throttle_clean = throttle
            throttle_flag = "valid"
        else:
            throttle_clean = ""
            throttle_flag = "invalid_or_unavailable"

        # Brake: OpenF1 uses 0 or 100
        if brake in (0, 100):
            brake_clean = brake
            brake_flag = "valid"
        else:
            brake_clean = ""
            brake_flag = "invalid"

        # Gear: valid values are 0 to 8
        if isinstance(gear, int) and 0 <= gear <= 8:
            gear_clean = gear
            gear_flag = "valid"
        else:
            gear_clean = ""
            gear_flag = "invalid"

        throttle_flags[throttle_flag] += 1
        brake_flags[brake_flag] += 1
        gear_flags[gear_flag] += 1

        writer.writerow({
            "date": row["date"],
            "session_key": row["session_key"],
            "driver_number": row["driver_number"],
            "speed": row["speed"],
            "rpm": row["rpm"],
            "drs": row["drs"],
            "throttle_raw": throttle,
            "throttle_clean": throttle_clean,
            "throttle_quality_flag": throttle_flag,
            "brake_raw": brake,
            "brake_clean": brake_clean,
            "brake_quality_flag": brake_flag,
            "n_gear_raw": gear,
            "n_gear_clean": gear_clean,
            "gear_quality_flag": gear_flag,
        })

print("\nCLEANING SUMMARY")
print("-" * 40)
print("Throttle:", dict(throttle_flags))
print("Brake:", dict(brake_flags))
print("Gear:", dict(gear_flags))

print("\nOriginal records:", len(data))
print("CSV records:", sum(throttle_flags.values()))
print("Output file:", output_path)
print("Output file exists:", output_path.exists())

if sum(throttle_flags.values()) == len(data):
    print("\nSUCCESS: All telemetry records preserved.")
else:
    print("\nERROR: Record count mismatch. Investigate before proceeding.")
