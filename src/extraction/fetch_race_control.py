
import requests
import json
from pathlib import Path
from time import sleep

YEAR = 2025
API_URL = "https://api.openf1.org/v1/race_control"

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

SESSIONS_FILE = RAW_DATA_DIR / f"sessions_{YEAR}.json"
OUTPUT_FILE = RAW_DATA_DIR / f"race_control_{YEAR}.json"

REQUEST_DELAY = 2.2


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


def fetch_race_control(sessions):
    all_messages = []

    successful_sessions = 0
    empty_sessions = 0
    failed_sessions = 0

    print("\nFetching race-control information...")
    print("Please wait. This process may take several minutes.")

    for index, session in enumerate(sessions, start=1):

        session_key = session.get("session_key")

        if session_key is None:
            continue

        print(
            f"\nProcessing session {index}/{len(sessions)} "
            f"| Session Key: {session_key}"
        )

        success = False

        for attempt in range(5):

            sleep(REQUEST_DELAY)

            try:
                response = requests.get(
                    API_URL,
                    params={"session_key": session_key},
                    timeout=60
                )

                if response.status_code == 429:
                    retry_after = response.headers.get("Retry-After")

                    try:
                        wait_time = max(float(retry_after), 5)
                    except (TypeError, ValueError):
                        wait_time = min(30 * (attempt + 1), 120)

                    print(
                        f"Rate limit reached. "
                        f"Waiting {wait_time} seconds..."
                    )
                    sleep(wait_time)
                    continue

                if response.status_code == 404:
                    print("No race-control data available for this session.")
                    empty_sessions += 1
                    success = True
                    break

                response.raise_for_status()

                messages = response.json()

                if not isinstance(messages, list):
                    print("Unexpected API response format.")
                    break

                all_messages.extend(messages)

                print("Race-control records received:", len(messages))

                if messages:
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

    print("\nRACE-CONTROL DATA SUMMARY")
    print("-------------------------")
    print("Sessions with race-control data:", successful_sessions)
    print("Sessions without race-control data:", empty_sessions)
    print("Failed sessions:", failed_sessions)
    print("Total race-control records collected:", len(all_messages))

    return all_messages


def save_race_control(messages):
    try:
        with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
            json.dump(
                messages,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("\nRace-control data saved successfully!")
        print("Saved file:", OUTPUT_FILE)
        return True

    except OSError as error:
        print("File saving failed!")
        print("Error:", error)
        return False


def main():
    print("\nF1 PIT WALL INTELLIGENCE")
    print("========================\n")

    sessions = load_sessions()

    if sessions is None:
        return

    messages = fetch_race_control(sessions)

    if not messages:
        print("No race-control data was collected.")
        return

    save_race_control(messages)


if __name__ == "__main__":
    main()
