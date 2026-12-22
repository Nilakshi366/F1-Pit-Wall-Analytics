import os
from dotenv import load_dotenv
import mysql.connector

# Load database settings
load_dotenv()

try:
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    if connection.is_connected():
        print("SUCCESS: Connected to MySQL database!")
        print("Database:", connection.database)

    connection.close()

except mysql.connector.Error as error:
    print("MySQL connection failed:", error)