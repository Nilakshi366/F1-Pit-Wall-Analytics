
import json
from pathlib import Path
from collections import Counter

path = Path("data/processed/car_data_2025.json")

with open(path, "r", encoding="utf-8") as file:
    data = json.load(file)

print("\nTELEMETRY ANOMALY SUMMARY")
print("=" * 60)

# Throttle anomalies
bad_throttle = [
    row for row in data
    if row["throttle"] < 0 or row["throttle"] > 100
]

# Brake anomalies
bad_brake = [
    row for row in data
    if row["brake"] not in (0, 100)
]

# Gear anomalies
bad_gear = [
    row for row in data
    if row["n_gear"] not in range(0, 9)
]

print("\nTOTAL ANOMALIES")
print("Throttle:", len(bad_throttle))
print("Brake:", len(bad_brake))
print("Gear:", len(bad_gear))

print("\nTHROTTLE ANOMALIES BY DRIVER")
for driver, count in sorted(
    Counter(r["driver_number"] for r in bad_throttle).items()
):
    print(driver, ":", count)

print("\nBRAKE ANOMALIES BY DRIVER")
for driver, count in sorted(
    Counter(r["driver_number"] for r in bad_brake).items()
):
    print(driver, ":", count)

print("\nGEAR ANOMALY VALUES")
print(Counter(r["n_gear"] for r in bad_gear))

print("\nFIRST AND LAST ANOMALY TIMESTAMPS")

for name, records in [
    ("Throttle", bad_throttle),
    ("Brake", bad_brake),
    ("Gear", bad_gear)
]:
    dates = sorted(r["date"] for r in records)

    print(name)
    if dates:
        print("First:", dates[0])
        print("Last:", dates[-1])
    else:
        print("No anomalies")

print("\nSUMMARY COMPLETED")
