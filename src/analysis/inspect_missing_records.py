
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_FOLDER = PROJECT_ROOT / "data" / "raw"


def inspect_dataset(filename, columns):
    file_path = RAW_FOLDER / filename

    with open(file_path, "r", encoding="utf-8") as file:
        records = json.load(file)

    print("\n" + "=" * 65)
    print("DATASET:", filename)
    print("=" * 65)

    for column in columns:
        missing = [
            record for record in records
            if record.get(column) is None
            or record.get(column) == ""
        ]

        available = [
            record for record in records
            if record.get(column) is not None
            and record.get(column) != ""
        ]

        print(f"\nCOLUMN: {column}")
        print("Missing records:", len(missing))
        print("Available records:", len(available))

        print("\nSample missing records:")
        for record in missing[:3]:
            print(record)

        print("\nSample available records:")
        for record in available[:3]:
            print(record)


inspect_dataset(
    "pit_stops_2025.json",
    ["stop_duration", "pit_duration", "lane_duration"]
)

inspect_dataset(
    "drivers_2025.json",
    ["country_code", "headshot_url"]
)

inspect_dataset(
    "race_control_2025.json",
    ["driver_number", "lap_number", "flag"]
)

print("\nInspection completed.")
