
import json
import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

# Inspect original country_flag values
file_path = ROOT / "data" / "processed" / "meetings_2025.json"

with open(file_path, "r", encoding="utf-8") as file:
    records = json.load(file)

flags = [
    record.get("country_flag")
    for record in records
    if record.get("country_flag") is not None
]

print("MEETINGS DATA INSPECTION")
print("=" * 45)
print("Total meeting records:", len(records))
print("Non-null country flags:", len(flags))
print("Maximum flag length:", max(map(len, flags), default=0))
print("Longest flag values:")

for flag in sorted(flags, key=len, reverse=True)[:5]:
    print(repr(flag), "| Length:", len(flag))

# Check whether failed import inserted anything
connection = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

cursor = connection.cursor()

for table in ["meetings", "sessions"]:
    cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
    print(f"{table} records currently in MySQL:", cursor.fetchone()[0])

cursor.close()
connection.close()
