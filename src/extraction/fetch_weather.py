
import requests
import json
from pathlib import Path
from time import sleep

YEAR = 2025
API_URL = "https://api.openf1.org/v1/weather"

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

SESSIONS_FILE = RAW_DATA_DIR / f"sessions_{YEAR}.json"
OUTPUT_FILE = RAW_DATA_DIR / f"weather_{YEAR}.json"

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


def fetch_weather(sessions):
    all_weather = []

    successful_sessions = 0
    empty_sessions = 0
    failed_sessions = 0

    print("\nFetching weather information...")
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

                # Some sessions may not have weather records.
                if response.status_code == 404:
                    print("No weather data available for this session.")
                    empty_sessions += 1
                    success = True
                    break

                response.raise_for_status()

                weather_records = response.json()

                if not isinstance(weather_records, list):
                    print("Unexpected API response format.")
                    break

                all_weather.extend(weather_records)

                print("Weather records received:", len(weather_records))

                if weather_records:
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

    print("\nWEATHER DATA SUMMARY")
    print("--------------------")
    print("Sessions with weather data:", successful_sessions)
    print("Sessions without weather data:", empty_sessions)
    print("Failed sessions:", failed_sessions)
    print("Total weather records collected:", len(all_weather))

    return all_weather


def save_weather(weather_records):
    try:
        with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
            json.dump(
                weather_records,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("\nWeather data saved successfully!")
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

    weather_records = fetch_weather(sessions)

    if not weather_records:
        print("No weather data was collected.")
        return

    save_weather(weather_records)


if __name__ == "__main__":
    main()
