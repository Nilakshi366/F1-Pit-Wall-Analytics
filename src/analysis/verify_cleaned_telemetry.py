
import csv
from pathlib import Path
from collections import Counter

path = Path("data/processed/car_data_2025_analysis_ready.csv")

print("\nCLEANED TELEMETRY VERIFICATION")
print("=" * 60)

total = 0
errors = []
flag_counts = {
    "throttle": Counter(),
    "brake": Counter(),
    "gear": Counter()
}

with open(path, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    required_columns = {
        "date", "session_key", "driver_number",
        "speed", "rpm", "drs",
        "throttle_raw", "throttle_clean", "throttle_quality_flag",
        "brake_raw", "brake_clean", "brake_quality_flag",
        "n_gear_raw", "n_gear_clean", "gear_quality_flag"
    }

    missing_columns = required_columns - set(reader.fieldnames or [])

    if missing_columns:
        errors.append(f"Missing columns: {sorted(missing_columns)}")

    for row in reader:
        total += 1

        # Essential fields must be present
        for field in ["date", "session_key", "driver_number", "speed", "rpm"]:
            if not row[field]:
                errors.append(f"Row {total}: missing {field}")
                break

        # Check throttle cleaning
        flag_counts["throttle"][row["throttle_quality_flag"]] += 1

        if row["throttle_quality_flag"] == "valid":
            value = float(row["throttle_clean"])
            if not 0 <= value <= 100:
                errors.append(f"Row {total}: invalid cleaned throttle")
        elif row["throttle_clean"] != "":
            errors.append(f"Row {total}: flagged throttle should be blank")

        # Check brake cleaning
        flag_counts["brake"][row["brake_quality_flag"]] += 1

        if row["brake_quality_flag"] == "valid":
            value = float(row["brake_clean"])
            if value not in (0, 100):
                errors.append(f"Row {total}: invalid cleaned brake")
        elif row["brake_clean"] != "":
            errors.append(f"Row {total}: flagged brake should be blank")

        # Check gear cleaning
        flag_counts["gear"][row["gear_quality_flag"]] += 1

        if row["gear_quality_flag"] == "valid":
            value = int(row["n_gear_clean"])
            if not 0 <= value <= 8:
                errors.append(f"Row {total}: invalid cleaned gear")
        elif row["n_gear_clean"] != "":
            errors.append(f"Row {total}: flagged gear should be blank")

print("\nVERIFICATION RESULTS")
print("-" * 40)
print("Total CSV records:", total)
print("Expected records:", 768420)
print("Throttle flags:", dict(flag_counts["throttle"]))
print("Brake flags:", dict(flag_counts["brake"]))
print("Gear flags:", dict(flag_counts["gear"]))

if total != 768420:
    errors.append("CSV record count does not match expected total.")

print("\nErrors found:", len(errors))

if errors:
    print("\nFirst errors:")
    for error in errors[:10]:
        print(error)
    print("\nVERIFICATION FAILED")
else:
    print("\nSUCCESS: Cleaned telemetry passed verification.")
