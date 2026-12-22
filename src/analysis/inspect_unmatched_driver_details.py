
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_FOLDER = PROJECT_ROOT / "data" / "raw"


def load_json(filename):
    with open(RAW_FOLDER / filename, "r", encoding="utf-8") as file:
        return json.load(file)


pit_stops = load_json("pit_stops_2025.json")
stints = load_json("stints_2025.json")
drivers = load_json("drivers_2025.json")

checks = [
    ("MONZA PIT STOPS", pit_stops, 9905, {21, 29}),
    ("AUSTRIA STINTS", stints, 9949,
     {2, 3, 7, 8, 9, 11, 15, 17, 20, 21, 24, 25})
]

for title, records, session_key, unmatched in checks:

    print("\n" + "=" * 65)
    print(title)
    print("=" * 65)

    for number in sorted(unmatched):

        matching_records = [
            record for record in records
            if record.get("session_key") == session_key
            and record.get("driver_number") == number
        ]

        print(f"\nDriver number: {number}")
        print("Number of records:", len(matching_records))

        for record in matching_records[:3]:
            print(record)

print("\n" + "=" * 65)
print("DRIVER REFERENCE RECORDS FOR AFFECTED SESSIONS")
print("=" * 65)

for session_key in [9905, 9949]:
    print("\nSession:", session_key)

    for record in drivers:
        if record.get("session_key") == session_key:
            print({
                "driver_number": record.get("driver_number"),
                "full_name": record.get("full_name"),
                "name_acronym": record.get("name_acronym"),
                "team_name": record.get("team_name")
            })

print("\nInvestigation completed.")
