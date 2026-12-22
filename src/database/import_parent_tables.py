
import json
import os
from pathlib import Path
from datetime import datetime, timezone

import mysql.connector
from dotenv import load_dotenv

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_FOLDER = PROJECT_ROOT / "data" / "processed"

load_dotenv(PROJECT_ROOT / ".env")

TABLES = {
    "meetings": [
        "meeting_key", "meeting_name", "meeting_official_name",
        "location", "country_key", "country_code", "country_name",
        "country_flag", "circuit_key", "circuit_short_name",
        "circuit_type", "circuit_info_url", "circuit_image",
        "gmt_offset", "date_start", "date_end", "year", "is_cancelled"
    ],
    "sessions": [
        "session_key", "session_type", "session_name",
        "date_start", "date_end", "meeting_key", "circuit_key",
        "circuit_short_name", "country_key", "country_code",
        "country_name", "location", "gmt_offset", "year",
        "is_cancelled"
    ]
}

DATE_COLUMNS = {"date_start", "date_end"}


def convert_value(column, value):
    if value is None:
        return None

    if column in DATE_COLUMNS:
        if isinstance(value, str):
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        else:
            dt = value

        if dt.tzinfo is not None:
            dt = dt.astimezone(timezone.utc).replace(tzinfo=None)

        return dt

    return value


def import_table(cursor, connection, table, columns):
    file_path = DATA_FOLDER / f"{table}_2025.json"

    if not file_path.exists():
        raise FileNotFoundError(f"Dataset not found: {file_path}")

    with open(file_path, "r", encoding="utf-8") as file:
        records = json.load(file)

    if not isinstance(records, list):
        raise ValueError(f"{table} dataset must contain a JSON list.")

    if not records:
        print(f"{table}: No records found.")
        return

    placeholders = ", ".join(["%s"] * len(columns))
    column_names = ", ".join(f"`{column}`" for column in columns)

    query = (
        f"INSERT INTO `{table}` ({column_names}) "
        f"VALUES ({placeholders})"
    )

    values = []

    for record in records:
        row = tuple(
            convert_value(column, record.get(column))
            for column in columns
        )
        values.append(row)

    cursor.executemany(query, values)
    connection.commit()

    print(f"{table}: Successfully imported {cursor.rowcount:,} records.")


def main():
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor()

    try:
        # Prevent accidental duplicate imports.
        for table in TABLES:
            cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
            if cursor.fetchone()[0] != 0:
                raise RuntimeError(
                    f"{table} is not empty. Import stopped for safety."
                )

        for table, columns in TABLES.items():
            import_table(cursor, connection, table, columns)

        print("\nParent table import completed.")

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    main()
