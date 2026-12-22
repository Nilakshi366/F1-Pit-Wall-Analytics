import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

connection = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

cursor = connection.cursor()

cursor.execute("SHOW TABLES")
tables = [row[0] for row in cursor.fetchall()]

for table in tables:
    print(f"\n{'=' * 60}")
    print(f"TABLE: {table}")
    print("=" * 60)

    cursor.execute(f"DESCRIBE `{table}`")

    for column in cursor.fetchall():
        print(
            f"Column: {column[0]:25} "
            f"Type: {column[1]:20} "
            f"Null: {column[2]:5} "
            f"Key: {column[3]}"
        )

cursor.close()
connection.close()

print("\nDatabase schema inspection completed.")