
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_FOLDER = PROJECT_ROOT / "data" / "raw"


def load_json(filename):
    with open(RAW_FOLDER / filename, "r", encoding="utf-8") as file:
        return json.load(file)


sessions = load_json("sessions_2025.json")
drivers = load_json("drivers_2025.json")
pit_stops = load_json("pit_stops_2025.json")
stints = load_json("stints_2025.json")

affected_sessions = [9905, 9949]

print("\nF1 PIT WALL INTELLIGENCE")
print("AFFECTED SESSION INVESTIGATION")
print("=" * 65)

for session_key in affected_sessions:

    print("\nSESSION KEY:", session_key)
    print("-" * 65)

    session_info = next(
        (s for s in sessions if s["session_key"] == session_key),
        None
    )

    print("Session information:", session_info)

    driver_numbers = sorted({
        d["driver_number"]
        for d in drivers
        if d["session_key"] == session_key
    })

    print("\nDrivers in drivers_2025.json:")
    print(driver_numbers)
    print("Driver count:", len(driver_numbers))

    pit_numbers = sorted({
        p["driver_number"]
        for p in pit_stops
        if p["session_key"] == session_key
        and p.get("driver_number") is not None
    })

    stint_numbers = sorted({
        s["driver_number"]
        for s in stints
        if s["session_key"] == session_key
        and s.get("driver_number") is not None
    })

    print("\nDrivers in pit-stop data:")
    print(pit_numbers)

    print("\nDrivers in stint data:")
    print(stint_numbers)

    print("\nDriver numbers missing from reference data:")

    all_numbers = set(pit_numbers) | set(stint_numbers)
    missing = sorted(set(all_numbers) - set(driver_numbers))

    print(missing)

print("\nInvestigation completed.")
