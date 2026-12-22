
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_FOLDER = PROJECT_ROOT / "data" / "raw"


def load_json(filename):
    with open(RAW_FOLDER / filename, "r", encoding="utf-8") as file:
        return json.load(file)


drivers = load_json("drivers_2025.json")
pit_stops = load_json("pit_stops_2025.json")
stints = load_json("stints_2025.json")

driver_keys = {
    (record["session_key"], record["driver_number"])
    for record in drivers
}

print("\nF1 PIT WALL INTELLIGENCE")
print("DRIVER RELATIONSHIP INVESTIGATION")
print("=" * 60)

for dataset_name, records in [
    ("PIT STOPS", pit_stops),
    ("STINTS", stints)
]:
    invalid_records = []

    for record in records:
        key = (
            record.get("session_key"),
            record.get("driver_number")
        )

        if (
            record.get("driver_number") is not None
            and key not in driver_keys
        ):
            invalid_records.append(record)

    print(f"\n{dataset_name}")
    print("-" * 60)
    print("Invalid records:", len(invalid_records))

    for record in invalid_records[:10]:
        print({
            "session_key": record.get("session_key"),
            "meeting_key": record.get("meeting_key"),
            "driver_number": record.get("driver_number")
        })

print("\nInvestigation completed.")
