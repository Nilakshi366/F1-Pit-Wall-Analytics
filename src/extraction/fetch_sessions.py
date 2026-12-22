
import requests
import json
from pathlib import Path
from collections import Counter

# ---------------------------------
# PROJECT CONFIGURATION
# ---------------------------------

YEAR = 2025

API_URL = "https://api.openf1.org/v1/sessions"

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = RAW_DATA_DIR / f"sessions_{YEAR}.json"


# ---------------------------------
# FETCH SESSION DATA
# ---------------------------------

def fetch_sessions(year):

    params = {
        "year": year
    }

    print("Connecting to OpenF1 Sessions API...")

    try:
        response = requests.get(
            API_URL,
            params=params,
            timeout=60
        )

        response.raise_for_status()

        sessions = response.json()

        if not isinstance(sessions, list):
            raise ValueError("Unexpected API response format")

        print("Connection successful!")
        print("Total sessions received:", len(sessions))

        return sessions

    except requests.exceptions.RequestException as error:

        print("API request failed!")
        print("Error:", error)

        return None

    except ValueError as error:

        print("Data validation failed!")
        print("Error:", error)

        return None


# ---------------------------------
# ANALYSE SESSION TYPES
# ---------------------------------

def analyse_sessions(sessions):

    session_types = Counter(
        session.get("session_type", "Unknown")
        for session in sessions
    )

    print("\nSESSION TYPE SUMMARY")
    print("--------------------")

    for session_type, count in session_types.items():

        print(f"{session_type}: {count}")


# ---------------------------------
# SAVE SESSION DATA
# ---------------------------------

def save_sessions(sessions):

    if sessions is None:
        print("No session data available.")
        return False

    try:

        with open(
            OUTPUT_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                sessions,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("\nSession data saved successfully!")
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

    sessions = fetch_sessions(YEAR)

    if sessions is None:
        return

    analyse_sessions(sessions)

    save_sessions(sessions)


if __name__ == "__main__":
    main()
