
import csv
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter

path = Path("data/processed/car_data_2025_analysis_ready.csv")

print("\nREMAINING TELEMETRY VALIDATION")
print("=" * 60)

total = 0
errors = []
drs_values = Counter()

speed_min = float("inf")
speed_max = float("-inf")
rpm_min = float("inf")
rpm_max = float("-inf")

invalid_dates = 0
negative_speeds = 0
negative_rpm = 0
missing_values = Counter()

with open(path, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        total += 1

        # Validate timestamps
        try:
            datetime.fromisoformat(row["date"].replace("Z", "+00:00"))
        except (ValueError, TypeError):
            invalid_dates += 1

        # Validate speed
        try:
            speed = float(row["speed"])
            speed_min = min(speed_min, speed)
            speed_max = max(speed_max, speed)

            if speed < 0:
                negative_speeds += 1
        except (ValueError, TypeError):
            missing_values["speed"] += 1

        # Validate RPM
        try:
            rpm = float(row["rpm"])
            rpm_min = min(rpm_min, rpm)
            rpm_max = max(rpm_max, rpm)

            if rpm < 0:
                negative_rpm += 1
        except (ValueError, TypeError):
            missing_values["rpm"] += 1

        # Inspect DRS codes without assuming every code is valid
        if row["drs"] == "":
            missing_values["drs"] += 1
        else:
            drs_values[row["drs"]] += 1

print("\nRECORD SUMMARY")
print("Total records:", total)

print("\nDATE VALIDATION")
print("Invalid timestamps:", invalid_dates)

print("\nSPEED VALIDATION")
print("Minimum speed:", speed_min)
print("Maximum speed:", speed_max)
print("Negative speed records:", negative_speeds)

print("\nRPM VALIDATION")
print("Minimum RPM:", rpm_min)
print("Maximum RPM:", rpm_max)
print("Negative RPM records:", negative_rpm)

print("\nDRS VALUE DISTRIBUTION")
print(dict(sorted(drs_values.items(), key=lambda x: int(x[0]))))

print("\nMISSING VALUES")
print(dict(missing_values))

if total != 768420:
    errors.append("Record count mismatch.")

if invalid_dates:
    errors.append("Invalid timestamps found.")

if negative_speeds:
    errors.append("Negative speed values found.")

if negative_rpm:
    errors.append("Negative RPM values found.")

if errors:
    print("\nISSUES FOUND:")
    for error in errors:
        print("-", error)
else:
    print("\nSUCCESS: Basic remaining telemetry checks passed.")

print("\nINSPECTION COMPLETED")
