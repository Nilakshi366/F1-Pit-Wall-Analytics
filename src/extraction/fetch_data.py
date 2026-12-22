
import requests
import json
from pathlib import Path

# ---------------------------------
# PROJECT CONFIGURATION
# ---------------------------------

YEAR = 2025

API_URL = "https://api.openf1.org/v1/meetings"

# Find the main project directory automatically
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Location where raw data will be stored
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

# Create folder if it does not exist
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = RAW_DATA_DIR / f"meetings_{YEAR}.json"


# ---------------------------------
# FETCH DATA FROM OPENF1
# ---------------------------------

def fetch_meetings(year):

    params = {
        "year": year
    }

    print("Connecting to OpenF1 API...")

    try:
        response = requests.get(
            API_URL,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        meetings = response.json()

        print("Connection successful!")
        print("Total records received:", len(meetings))

        return meetings

    except requests.exceptions.RequestException as error:

        print("API request failed!")
        print("Error:", error)

        return None

    except ValueError as error:

        print("Invalid JSON response!")
        print("Error:", error)

        return None


# ---------------------------------
# SAVE DATA AS JSON
# ---------------------------------

def save_json(data, output_file):

    if data is None:
        print("No data available to save.")
        return False

    try:

        with open(output_file, "w", encoding="utf-8") as file:

            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("\nData saved successfully!")
        print("File location:", output_file)

        return True

    except OSError as error:

        print("Unable to save file!")
        print("Error:", error)

        return False


# ---------------------------------
# MAIN PROGRAM
# ---------------------------------

def main():

    print("\nF1 PIT WALL INTELLIGENCE")
    print("========================\n")

    meetings = fetch_meetings(YEAR)

    if meetings is None:
        return

    save_json(meetings, OUTPUT_FILE)


if __name__ == "__main__":
    main()
