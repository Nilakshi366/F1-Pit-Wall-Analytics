
import json
from pathlib import Path

DATA_FOLDER = Path("data/processed")

def load_data(filename):
    with open(DATA_FOLDER / filename, "r", encoding="utf-8") as file:
        return json.load(file)

print("\nF1 NUMERIC DATA VALIDATION")
print("=" * 60)

# 1. Lap validation
laps = load_data("laps_2025.json")

negative_lap_times = [
    row for row in laps
    if isinstance(row.get("lap_duration"), (int, float))
    and row["lap_duration"] < 0
]

invalid_lap_numbers = [
    row for row in laps
    if isinstance(row.get("lap_number"), (int, float))
    and row["lap_number"] <= 0
]

print("\nLAP DATA")
print("Total records:", len(laps))
print("Negative lap durations:", len(negative_lap_times))
print("Invalid lap numbers:", len(invalid_lap_numbers))

# 2. Pit-stop validation
pit_stops = load_data("pit_stops_2025.json")

negative_pit_durations = [
    row for row in pit_stops
    if isinstance(row.get("pit_duration"), (int, float))
    and row["pit_duration"] < 0
]

print("\nPIT-STOP DATA")
print("Total records:", len(pit_stops))
print("Negative pit durations:", len(negative_pit_durations))

# 3. Car telemetry validation
car_data = load_data("car_data_2025.json")

negative_speeds = [
    row for row in car_data
    if isinstance(row.get("speed"), (int, float))
    and row["speed"] < 0
]

negative_rpm = [
    row for row in car_data
    if isinstance(row.get("rpm"), (int, float))
    and row["rpm"] < 0
]

invalid_throttle = [
    row for row in car_data
    if isinstance(row.get("throttle"), (int, float))
    and not 0 <= row["throttle"] <= 100
]

invalid_brake = [
    row for row in car_data
    if isinstance(row.get("brake"), (int, float))
    and row["brake"] not in (0, 1, False, True)
]

print("\nCAR TELEMETRY DATA")
print("Total records:", len(car_data))
print("Negative speeds:", len(negative_speeds))
print("Negative RPM:", len(negative_rpm))
print("Throttle outside 0-100:", len(invalid_throttle))
print("Brake values outside 0/1:", len(invalid_brake))

print("\nNUMERIC VALIDATION COMPLETED")
