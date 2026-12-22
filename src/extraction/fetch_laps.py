
import requests
import json
from pathlib import Path
from time import sleep

# ---------------------------------
# PROJECT CONFIGURATION
# ---------------------------------

YEAR = 2025

API_URL = "https://api.openf1.org/v1/laps"

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

SESSIONS_FILE = RAW_DATA_DIR / f"sessions_{YEAR}.json"

OUTPUT_FILE = RAW_DATA_DIR / f"laps_{YEAR}.json"

# OpenF1 free API limit: 30 requests per minute.
# Keep requests safely below that limit.
REQUEST_DELAY = 2.2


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
# FETCH LAP DATA
# ---------------------------------

def fetch_laps(sessions):

    all_laps = []

    successful_sessions = 0
    empty_sessions = 0
    failed_sessions = 0

    print("\nFetching lap information...")
    print("Please wait. This process may take several minutes.")

    for index, session in enumerate(sessions, start=1):

        session_key = session.get("session_key")

        if session_key is None:
            continue

        print(
            f"\nProcessing session {index}/{len(sessions)}"
            f" | Session Key: {session_key}"
        )

        success = False

        for attempt in range(5):

            # Respect API request limits
            sleep(REQUEST_DELAY)

            try:

                response = requests.get(
                    API_URL,
                    params={"session_key": session_key},
                    timeout=60
                )

                # Handle rate limiting
                if response.status_code == 429:

                    retry_after = response.headers.get("Retry-After")

                    try:
                        wait_time = max(float(retry_after), 5)
                    except (TypeError, ValueError):
                        wait_time = min(30 * (attempt + 1), 120)

                    print(
                        f"Rate limit reached. Waiting "
                        f"{wait_time} seconds..."
                    )

                    sleep(wait_time)
                    continue

                # Some sessions may not have lap records
                if response.status_code == 404:

                    print("No lap data available for this session.")
                    empty_sessions += 1
                    success = True
                    break

                response.raise_for_status()

                laps = response.json()

                if not isinstance(laps, list):

                    print("Unexpected API response format.")
                    break

                all_laps.extend(laps)

                print("Lap records received:", len(laps))

                if laps:
                    successful_sessions += 1
                else:
                    empty_sessions += 1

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

            failed_sessions += 1
            print("Session could not be collected:", session_key)

    print("\nLAP DATA SUMMARY")
    print("----------------")
    print("Sessions with lap data:", successful_sessions)
    print("Sessions without lap data:", empty_sessions)
    print("Failed sessions:", failed_sessions)
    print("Total lap records collected:", len(all_laps))

    return all_laps


# ---------------------------------
# SAVE LAP DATA
# ---------------------------------

def save_laps(laps):

    try:

        with open(
            OUTPUT_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                laps,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("\nLap data saved successfully!")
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

    laps = fetch_laps(sessions)

    if not laps:

        print("No lap data was collected.")
        return

    save_laps(laps)


# ---------------------------------
# PROGRAM EXECUTION
# ---------------------------------

if __name__ == "__main__":
    main()
