
import requests
import json
from pathlib import Path
from time import sleep

YEAR = 2025
API_URL = "https://api.openf1.org/v1/car_data"

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

SESSIONS_FILE = RAW_DATA_DIR / f"sessions_{YEAR}.json"
DRIVERS_FILE = RAW_DATA_DIR / f"drivers_{YEAR}.json"
OUTPUT_FILE = RAW_DATA_DIR / f"car_data_{YEAR}.json"

REQUEST_DELAY = 2.2


def load_json(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)

    except (OSError, json.JSONDecodeError) as error:
        print("Unable to load:", file_path.name)
        print("Error:", error)
        return None


def select_race_session(sessions):
    race_sessions = [
        session for session in sessions
        if session.get("session_name") == "Race"
    ]

    if not race_sessions:
        print("No race session found.")
        return None

    race_sessions.sort(key=lambda session: session.get("date_start", ""))

    selected_session = race_sessions[0]

    print("\nSELECTED RACE SESSION")
    print("---------------------")
    print("Session:", selected_session.get("session_name"))
    print("Meeting:", selected_session.get("meeting_name"))
    print("Country:", selected_session.get("country_name"))
    print("Session Key:", selected_session.get("session_key"))

    return selected_session


def fetch_car_data(session_key, drivers):
    all_car_data = []

    successful_drivers = 0
    empty_drivers = 0
    failed_drivers = 0

    print("\nFetching car telemetry...")
    print("Total drivers to process:", len(drivers))

    for index, driver in enumerate(drivers, start=1):

        driver_number = driver.get("driver_number")

        if driver_number is None:
            continue

        print(
            f"\nProcessing driver {index}/{len(drivers)}"
            f" | Driver Number: {driver_number}"
        )

        success = False

        for attempt in range(5):

            sleep(REQUEST_DELAY)

            try:
                response = requests.get(
                    API_URL,
                    params={
                        "session_key": session_key,
                        "driver_number": driver_number
                    },
                    timeout=120
                )

                if response.status_code == 429:

                    retry_after = response.headers.get("Retry-After")

                    try:
                        wait_time = max(float(retry_after), 5)
                    except (TypeError, ValueError):
                        wait_time = min(30 * (attempt + 1), 120)

                    print(
                        f"Rate limit reached. Waiting {wait_time} seconds..."
                    )

                    sleep(wait_time)
                    continue

                if response.status_code == 404:
                    print("No telemetry available for this driver.")
                    empty_drivers += 1
                    success = True
                    break

                response.raise_for_status()

                records = response.json()

                if not isinstance(records, list):
                    print("Unexpected API response format.")
                    break

                all_car_data.extend(records)

                print("Telemetry records received:", len(records))

                if records:
                    successful_drivers += 1
                else:
                    empty_drivers += 1

                success = True
                break

            except requests.exceptions.RequestException as error:

                print("Request failed:", error)

                if attempt < 4:
                    wait_time = 10 * (attempt + 1)
                    print(f"Retrying after {wait_time} seconds...")
                    sleep(wait_time)
                else:
                    print("Maximum retries reached.")

        if not success:
            failed_drivers += 1
            print("Driver could not be collected:", driver_number)

    print("\nCAR TELEMETRY SUMMARY")
    print("---------------------")
    print("Drivers with telemetry:", successful_drivers)
    print("Drivers without telemetry:", empty_drivers)
    print("Failed drivers:", failed_drivers)
    print("Total telemetry records:", len(all_car_data))

    return all_car_data


def save_car_data(car_data):
    try:
        with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
            json.dump(car_data, file, indent=4, ensure_ascii=False)

        print("\nCar telemetry saved successfully!")
        print("Saved file:", OUTPUT_FILE)

        return True

    except OSError as error:
        print("File saving failed!")
        print("Error:", error)
        return False


def main():

    print("\nF1 PIT WALL INTELLIGENCE")
    print("========================\n")

    sessions = load_json(SESSIONS_FILE)
    drivers_data = load_json(DRIVERS_FILE)

    if sessions is None or drivers_data is None:
        return

    print("Sessions loaded:", len(sessions))
    print("Driver records loaded:", len(drivers_data))

    selected_session = select_race_session(sessions)

    if selected_session is None:
        return

    session_key = selected_session.get("session_key")

    drivers = [
        driver for driver in drivers_data
        if driver.get("session_key") == session_key
    ]

    # Keep one record per driver number.
    unique_drivers = {
        driver.get("driver_number"): driver
        for driver in drivers
        if driver.get("driver_number") is not None
    }

    drivers = list(unique_drivers.values())

    if not drivers:
        print("No drivers found for the selected race.")
        return

    car_data = fetch_car_data(session_key, drivers)

    if not car_data:
        print("No car telemetry was collected.")
        return

    save_car_data(car_data)


if __name__ == "__main__":
    main()
