
import requests
import json
from pathlib import Path
from time import sleep

# ---------------------------------
# PROJECT CONFIGURATION
# ---------------------------------

YEAR = 2025

API_URL = "https://api.openf1.org/v1/drivers"

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

SESSIONS_FILE = RAW_DATA_DIR / f"sessions_{YEAR}.json"

OUTPUT_FILE = RAW_DATA_DIR / f"drivers_{YEAR}.json"


# ---------------------------------
# LOAD SESSION DATA
# ---------------------------------

def load_sessions():

    try:

        with open(SESSIONS_FILE, "r", encoding="utf-8") as file:
            sessions = json.load(file)

        print("Sessions file loaded successfully!")
        print("Total sessions:", len(sessions))

        return sessions

    except (OSError, json.JSONDecodeError) as error:

        print("Unable to load sessions file!")
        print("Error:", error)

        return None


# ---------------------------------
# FETCH DRIVER DATA WITH RETRIES
# ---------------------------------

def fetch_drivers(sessions):

    all_drivers = {}

    print("\nFetching driver information...")

    for index, session in enumerate(sessions, start=1):

        session_key = session.get("session_key")

        if session_key is None:
            continue

        print(
            f"\nProcessing session {index}/{len(sessions)} "
            f"| Session Key: {session_key}"
        )

        successful = False

        for attempt in range(5):

            try:

                response = requests.get(
                    API_URL,
                    params={"session_key": session_key},
                    timeout=30
                )

                # Handle API rate limiting
                if response.status_code == 429:

                    retry_after = response.headers.get("Retry-After")

                    try:
                        wait_time = int(retry_after)
                    except (TypeError, ValueError):
                        wait_time = min(15 * (attempt + 1), 60)

                    print(
                        f"Rate limit reached. "
                        f"Waiting {wait_time} seconds..."
                    )

                    sleep(wait_time)
                    continue

                response.raise_for_status()

                drivers = response.json()

                if not isinstance(drivers, list):

                    print("Unexpected API response format.")
                    break

                for driver in drivers:

                    driver_key = (
                        driver.get("session_key"),
                        driver.get("driver_number")
                    )

                    all_drivers[driver_key] = driver

                print("Drivers received:", len(drivers))

                successful = True
                break

            except requests.exceptions.RequestException as error:

                print("Request failed:", error)

                if attempt < 4:

                    wait_time = 10 * (attempt + 1)

                    print(f"Retrying after {wait_time} seconds...")
                    sleep(wait_time)

                else:

                    print("Maximum retries reached for this session.")

        if not successful:
            print("Session could not be collected:", session_key)

        # Pause between API requests
        sleep(5)

    result = list(all_drivers.values())

    print("\nDRIVER DATA SUMMARY")
    print("-------------------")
    print("Total unique session-driver records:", len(result))

    return result


# ---------------------------------
# SAVE DRIVER DATA
# ---------------------------------

def save_drivers(drivers):

    try:

        with open(
            OUTPUT_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                drivers,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("\nDriver data saved successfully!")
        print("Saved file:", OUTPUT_FILE)

        return True

    except OSError as error:

        print("File saving failed!")
        print("Error:", error)

        return False


# ---------------------------------
# MAIN PROGRAM
# ---------------------------------

def main():

    print("\nF1 PIT WALL INTELLIGENCE")
    print("========================\n")

    sessions = load_sessions()

    if sessions is None:
        return

    drivers = fetch_drivers(sessions)

    if not drivers:

        print("No driver data was collected.")
        return

    save_drivers(drivers)


# ---------------------------------
# PROGRAM EXECUTION
# ---------------------------------

if __name__ == "__main__":
    main()
