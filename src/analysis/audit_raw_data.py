
import json
from pathlib import Path

# Find the main project folder
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Location of raw JSON files
RAW_DATA_FOLDER = PROJECT_ROOT / "data" / "raw"

# All expected datasets
FILES = [
    "meetings_2025.json",
    "sessions_2025.json",
    "drivers_2025.json",
    "laps_2025.json",
    "pit_stops_2025.json",
    "weather_2025.json",
    "positions_2025.json",
    "race_control_2025.json",
    "intervals_2025.json",
    "stints_2025.json",
    "session_results_2025.json",
    "car_data_2025.json"
]

print("\nF1 PIT WALL INTELLIGENCE")
print("RAW DATA QUALITY AUDIT")
print("=" * 50)

total_files = len(FILES)
successful_files = 0

for filename in FILES:
    file_path = RAW_DATA_FOLDER / filename

    print(f"\nChecking: {filename}")
    print("-" * 40)

    if not file_path.exists():
        print("STATUS: FILE NOT FOUND")
        continue

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            print("STATUS: INVALID STRUCTURE (Expected a list)")
            continue

        print("STATUS: VALID")
        print("Total records:", len(data))
        print("File size:", round(file_path.stat().st_size / (1024 * 1024), 2), "MB")

        if data:
            print("Available columns:", list(data[0].keys()))
        else:
            print("Available columns: No records")

        successful_files += 1

    except json.JSONDecodeError:
        print("STATUS: INVALID JSON")
    except Exception as error:
        print("STATUS: ERROR")
        print("Error:", error)

print("\n" + "=" * 50)
print("AUDIT SUMMARY")
print("=" * 50)
print("Expected files:", total_files)
print("Successfully checked:", successful_files)
print("Files requiring attention:", total_files - successful_files)

print("\nRaw data audit completed.")
