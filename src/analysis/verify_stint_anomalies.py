
import json
from pathlib import Path
from collections import Counter

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_FOLDER = PROJECT_ROOT / "data" / "raw"


def load_json(filename):
    with open(RAW_FOLDER / filename, "r", encoding="utf-8") as file:
        return json.load(file)


sessions = load_json("sessions_2025.json")
drivers = load_json("drivers_2025.json")
stints = load_json("stints_2025.json")

session_keys = [9949, 9950, 9951]

print("\nF1 PIT WALL INTELLIGENCE")
print("STINT ANOMALY INVESTIGATION")
print("=" * 65)

for key in session_keys:
    session = next(
        (s for s in sessions if s["session_key"] == key),
        None
    )

    records = [
        r for r in stints
        if r["session_key"] == key
    ]

    known_drivers = {
        d["driver_number"]
        for d in drivers
        if d["session_key"] == key
    }

    unmatched = [
        r for r in records
        if r["driver_number"] not in known_drivers
    ]

    print("\nSESSION:", key)
    print("-" * 65)
    print("Session details:", session)
    print("Total stint records:", len(records))
    print("Unmatched records:", len(unmatched))

    print("\nUnmatched compounds:")
    print(Counter(r["compound"] for r in unmatched))

    print("\nUnmatched driver numbers:")
    print(sorted({r["driver_number"] for r in unmatched}))

    print("\nSample unmatched records:")
    for record in unmatched[:5]:
        print(record)

print("\nInvestigation completed.")
