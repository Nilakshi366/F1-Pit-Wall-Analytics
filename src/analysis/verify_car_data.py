
import json
import requests
from pathlib import Path
from collections import Counter

PROJECT_ROOT = Path(__file__).resolve().parents[2]

FILE_PATH = PROJECT_ROOT / "data" / "raw" / "car_data_2025.json"

API_URL = "https://api.openf1.org/v1/car_data"

SESSION_KEY = 9693
TEST_DRIVER = 1

print("\nCAR DATA VERIFICATION")
print("=====================")

# Check the existing JSON file
with open(FILE_PATH, "r", encoding="utf-8") as file:
    data = json.load(file)

print("\nEXISTING FILE")
print("Total records:", len(data))

record_keys = [
    (
        record.get("session_key"),
        record.get("driver_number"),
        record.get("date")
    )
    for record in data
]

unique_keys = set(record_keys)

print("Unique session-driver-timestamp combinations:", len(unique_keys))
print("Repeated combinations:", len(record_keys) - len(unique_keys))

driver_counts = Counter(
    record.get("driver_number") for record in data
)

print("\nRecords per driver:")
for driver, count in sorted(driver_counts.items()):
    print(f"Driver {driver}: {count}")

# Test the API filter for one driver
print("\nDIRECT API FILTER TEST")
print("----------------------")
print("Testing driver:", TEST_DRIVER)

try:
    response = requests.get(
        API_URL,
        params={
            "session_key": SESSION_KEY,
            "driver_number": TEST_DRIVER
        },
        timeout=120
    )

    response.raise_for_status()
    test_data = response.json()

    print("Records returned:", len(test_data))

    returned_drivers = set(
        record.get("driver_number") for record in test_data
    )

    print("Driver numbers returned:", returned_drivers)

    if returned_drivers == {TEST_DRIVER}:
        print("API FILTER TEST: PASSED")
    else:
        print("API FILTER TEST: NEEDS INVESTIGATION")

except requests.exceptions.RequestException as error:
    print("API request failed:", error)

print("\nVerification completed.")
