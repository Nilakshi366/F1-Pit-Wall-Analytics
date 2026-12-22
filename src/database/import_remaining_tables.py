import json
import os
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal

import ijson
import mysql.connector
from dotenv import load_dotenv


# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "processed"

load_dotenv(ROOT / ".env")

BATCH_SIZE = 5000


# --------------------------------------------------
# JSON SERIALIZATION
# --------------------------------------------------

def json_serializer(value):

    if isinstance(value, Decimal):
        return float(value)

    raise TypeError(
        f"Unsupported JSON value: {type(value).__name__}"
    )


# --------------------------------------------------
# DATASET AND TABLE MAPPING
# --------------------------------------------------

DATASETS = [
    {
        "file": "weather_2025.json",
        "table": "weather",
        "columns": [
            "date", "session_key", "wind_direction", "meeting_key",
            "wind_speed", "rainfall", "track_temperature",
            "air_temperature", "humidity", "pressure"
        ]
    },
    {
        "file": "race_control_2025.json",
        "table": "race_control",
        "columns": [
            "meeting_key", "session_key", "date", "driver_number",
            "lap_number", "category", "flag", "scope", "sector",
            "qualifying_phase", "message"
        ]
    },
    {
        "file": "pit_stops_2025.json",
        "table": "pit_stops",
        "columns": [
            "date", "session_key", "stop_duration", "driver_number",
            "meeting_key", "lap_number", "pit_duration", "lane_duration"
        ]
    },
    {
        "file": "stints_2025.json",
        "table": "stints",
        "columns": [
            "meeting_key", "session_key", "stint_number",
            "driver_number", "lap_start", "lap_end", "compound",
            "tyre_age_at_start"
        ]
    },
    {
        "file": "session_results_2025.json",
        "table": "session_results",
        "columns": [
            "position", "driver_number", "number_of_laps",
            "dnf", "dns", "dsq", "duration", "gap_to_leader",
            "meeting_key", "session_key"
        ]
    },
    {
        "file": "laps_2025.json",
        "table": "laps",
        "columns": [
            "meeting_key", "session_key", "driver_number", "lap_number",
            "date_start", "duration_sector_1", "duration_sector_2",
            "duration_sector_3", "i1_speed", "i2_speed",
            "is_pit_out_lap", "lap_duration", "segments_sector_1",
            "segments_sector_2", "segments_sector_3", "st_speed"
        ]
    },
    {
        "file": "positions_2025.json",
        "table": "positions",
        "columns": [
            "date", "session_key", "position", "meeting_key",
            "driver_number"
        ]
    },
    {
        "file": "intervals_2025.json",
        "table": "intervals",
        "columns": [
            "date", "session_key", "driver_number", "meeting_key",
            "gap_to_leader", "interval_value"
        ],
        "source_columns": [
            "date", "session_key", "driver_number", "meeting_key",
            "gap_to_leader", "interval"
        ]
    },
    {
        "file": "car_data_2025.json",
        "table": "car_data",
        "columns": [
            "date", "session_key", "drs", "meeting_key",
            "driver_number", "speed", "n_gear", "rpm",
            "brake", "throttle"
        ]
    }
]


# --------------------------------------------------
# DATA CONVERSION
# --------------------------------------------------

DATE_COLUMNS = {"date", "date_start"}

BOOLEAN_COLUMNS = {
    "rainfall",
    "is_pit_out_lap",
    "dnf",
    "dns",
    "dsq"
}

JSON_COLUMNS = {
    "segments_sector_1",
    "segments_sector_2",
    "segments_sector_3",
    "duration",
    "gap_to_leader",
    "interval_value"
}

def convert_value(column, value):

    if value is None:
        return None

    if column in DATE_COLUMNS:

        parsed = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

        if parsed.tzinfo is not None:
            parsed = parsed.astimezone(timezone.utc)
            parsed = parsed.replace(tzinfo=None)

        return parsed

    if column in BOOLEAN_COLUMNS:
        return int(bool(value))

    if column in JSON_COLUMNS:
        return json.dumps(
            value,
            default=json_serializer
        )

    if isinstance(value, Decimal):
        return float(value)

    return value


# --------------------------------------------------
# IMPORT ONE DATASET
# --------------------------------------------------

def import_dataset(cursor, connection, dataset):

    file_path = DATA_DIR / dataset["file"]
    table = dataset["table"]
    columns = dataset["columns"]

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    cursor.execute(
        f"SELECT COUNT(*) FROM `{table}`"
    )

    existing_count = cursor.fetchone()[0]

    connection.commit()

    if existing_count > 0:

        print(
            f"\nSKIPPED {table}: "
            f"{existing_count:,} records already exist."
        )

        return

    source_columns = dataset.get(
        "source_columns", columns
    )

    column_sql = ", ".join(
        f"`{column}`" for column in columns
    )

    placeholders = ", ".join(
        ["%s"] * len(columns)
    )

    insert_sql = (
        f"INSERT INTO `{table}` "
        f"({column_sql}) VALUES ({placeholders})"
    )

    print(f"\nImporting {table}...")
    print(f"Source: {dataset['file']}")

    batch = []
    imported = 0

    connection.start_transaction()

    try:

        with open(file_path, "rb") as file:

            records = ijson.items(file, "item")

            for record in records:

                row = []

                for source_column, target_column in zip(
                    source_columns, columns
                ):

                    value = record.get(source_column)

                    value = convert_value(
                        target_column, value
                    )

                    row.append(value)

                batch.append(tuple(row))

                if len(batch) >= BATCH_SIZE:

                    cursor.executemany(
                        insert_sql, batch
                    )

                    imported += len(batch)
                    batch.clear()

                    print(
                        f"  Processed {imported:,} records...",
                        flush=True
                    )

        if batch:

            cursor.executemany(
                insert_sql, batch
            )

            imported += len(batch)

        connection.commit()

        print(
            f"SUCCESS: {table} imported "
            f"{imported:,} records."
        )

    except Exception:

        connection.rollback()

        print(
            f"\nFAILED: {table}. "
            "Its transaction has been rolled back."
        )

        raise


# --------------------------------------------------
# MAIN PROGRAM
# --------------------------------------------------

def main():

    print("=" * 55)
    print("F1 PIT WALL ANALYTICS - MYSQL DATA IMPORT")
    print("=" * 55)

    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor()

    try:

        for dataset in DATASETS:

            import_dataset(
                cursor,
                connection,
                dataset
            )

        print("\n" + "=" * 55)
        print("ALL DATASET IMPORTS PROCESSED")
        print("=" * 55)

    except Exception as error:

        print("\nIMPORT STOPPED.")
        print("Error type:", type(error).__name__)
        print("Error:", error)

        print(
            "\nThe failed dataset has been rolled back. "
            "Previously completed datasets remain committed."
        )

    finally:

        cursor.close()
        connection.close()


if __name__ == "__main__":
    main()
