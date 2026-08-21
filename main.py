import os
import re
import sqlite3

# 1. Database Setup
DB_NAME = "system_logs.db"
LOG_FILE = "server.log"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS error_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            log_level TEXT,
            message TEXT
        )
    """
    )
    conn.commit()
    conn.close()


# 2. Log Parsing and Data Insertion
def parse_and_store_logs(log_file_path):
    if not os.path.exists(log_file_path):
        print(f"Error: {log_file_path} does not exist!")
        return

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Regex Pattern to match log structure: YYYY-MM-DD HH:MM:SS [LEVEL] Message
    pattern = r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) \[(\w+)\] (.*)$"
    error_count = 0

    with open(log_file_path, "r") as file:
        for line in file:
            match = re.match(pattern, line.strip())
            if match:
                timestamp, log_level, message = match.groups()
                # Filtering only ERROR severity logs
                if log_level == "ERROR":
                    cursor.execute(
                        """
                        INSERT INTO error_logs (timestamp, log_level, message)
                        VALUES (?, ?, ?)
                    """,
                        (timestamp, log_level, message),
                    )
                    error_count += 1

    conn.commit()
    conn.close()
    print(
        f"Processing Completed. Total ERROR logs extracted & stored: {error_count}"
    )


# 3. View Extracted Error Logs from Database
def display_errors():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, timestamp, message FROM error_logs ORDER BY id DESC"
    )
    rows = cursor.fetchall()

    print("\n--- EXTRACTED ERROR LOGS IN DATABASE ---")
    for row in rows:
        print(f"ID: {row[0]} | Time: {row[1]} | Message: {row[2]}")

    conn.close()


if __name__ == "__main__":
    init_db()
    parse_and_store_logs(LOG_FILE)
    display_errors()
