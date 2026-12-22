
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_FOLDER = PROJECT_ROOT / "data" / "raw"


def load_json(filename):
    with open(RAW_FOLDER / filename, "r", encoding="utf-8") as file:
        return json.load(file)


print("\nF1 PIT WALL INTELLIGENCE")
print("DATA RELATIONSHIP VALIDATION")
print("=" * 60)

meetings = load_json("meetings_2025.json")
sessions = load_json("sessions_2025.json")
drivers = load_json("drivers_2025.json")

meeting_keys = {
    record["meeting_key"] for record in meetings
}

session_map = {
    record["session_key"]: record["meeting_key"]
    for record in sessions
}

driver_keys = {
    (record["session_key"], record["driver_number"])
    for record in drivers
}

print("\nREFERENCE DATA")
print("Meetings:", len(meeting_keys))
print("Sessions:", len(session_map))
print("Session-driver combinations:", len(driver_keys))


# Dataset and relationship fields
datasets = {
    "drivers_2025.json": True,
    "laps_2025.json": True,
    "pit_stops_2025.json": True,
    "weather_2025.json": False,
    "positions_2025.json": True,
    "race_control_2025.json": True,
    "intervals_2025.json": True,
    "stints_2025.json": True,
    "session_results_2025.json": True,
    "car_data_2025.json": True
}

total_session_errors = 0
total_meeting_errors = 0
total_driver_errors = 0

for filename, check_driver in datasets.items():

    records = load_json(filename)

    session_errors = 0
    meeting_errors = 0
    driver_errors = 0

    for record in records:

        session_key = record.get("session_key")
        meeting_key = record.get("meeting_key")
        driver_number = record.get("driver_number")

        # Check session exists
        if session_key not in session_map:
            session_errors += 1
        else:
            # Check meeting matches the session
            if meeting_key is not None:
                if session_map[session_key] != meeting_key:
                    meeting_errors += 1

        # Check meeting exists
        if meeting_key is not None:
            if meeting_key not in meeting_keys:
                meeting_errors += 1

        # Check driver exists in the same session
        if check_driver and driver_number is not None:
            if (session_key, driver_number) not in driver_keys:
                driver_errors += 1

    total_session_errors += session_errors
    total_meeting_errors += meeting_errors
    total_driver_errors += driver_errors

    print("\nDataset:", filename)
    print("Total records:", len(records))
    print("Invalid session references:", session_errors)
    print("Invalid meeting references:", meeting_errors)
    print("Invalid driver references:", driver_errors)

print("\n" + "=" * 60)
print("RELATIONSHIP VALIDATION SUMMARY")
print("=" * 60)
print("Total invalid session references:", total_session_errors)
print("Total invalid meeting references:", total_meeting_errors)
print("Total invalid driver references:", total_driver_errors)

if (
    total_session_errors == 0
    and total_meeting_errors == 0
    and total_driver_errors == 0
):
    print("\nRESULT: ALL RELATIONSHIPS PASSED")
else:
    print("\nRESULT: SOME RELATIONSHIPS NEED INVESTIGATION")

print("\nRelationship validation completed.")
