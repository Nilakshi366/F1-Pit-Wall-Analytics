
import json
import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = ROOT / "data" / "processed" / "drivers_2025.json"

load_dotenv(ROOT / ".env")

COLUMNS = [
    "meeting_key",
    "session_key",
    "driver_number",
    "broadcast_name",
    "full_name",
    "name_acronym",
    "team_name",
    "team_colour",
    "first_name",
    "last_name",
    "headshot_url",
    "country_code"
]


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        records = json.load(file)

    print("Drivers dataset records:", len(records))

    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor()

    try:
        cursor.execute("SELECT COUNT(*) FROM drivers")
        existing = cursor.fetchone()[0]

        if existing != 0:
            raise RuntimeError(
                f"Drivers table already contains {existing} records."
            )

        placeholders = ", ".join(["%s"] * len(COLUMNS))
        column_names = ", ".join(f"`{c}`" for c in COLUMNS)

        query = (
            f"INSERT INTO drivers ({column_names}) "
            f"VALUES ({placeholders})"
        )

        values = [
            tuple(record.get(column) for column in COLUMNS)
            for record in records
        ]

        cursor.executemany(query, values)
        connection.commit()

        cursor.execute("SELECT COUNT(*) FROM drivers")
        imported = cursor.fetchone()[0]

        print(f"Successfully imported {imported:,} driver records.")

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    main()
