import pandas as pd
from datetime import datetime
import sqlite3
import os

# ✅ Absolute paths (NO MORE ERRORS)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CSV_PATH = os.path.join(BASE_DIR, "data", "attendance.csv")
DB_PATH = os.path.join(BASE_DIR, "database.db")

def mark_attendance(name):
    now = datetime.now()
    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H:%M:%S")

    # ✅ Ensure CSV exists with correct headers
    if not os.path.exists(CSV_PATH):
        df = pd.DataFrame(columns=["Name", "Date", "Time"])
        df.to_csv(CSV_PATH, index=False)

    df = pd.read_csv(CSV_PATH)

    # ✅ Fix corrupted CSV (important)
    if "Name" not in df.columns:
        df = pd.DataFrame(columns=["Name", "Date", "Time"])
        df.to_csv(CSV_PATH, index=False)
        df = pd.read_csv(CSV_PATH)

    # ✅ Prevent duplicate (same person, same day)
    if ((df["Name"] == name) & (df["Date"] == date)).any():
        print(f"{name} already marked today")
        return

    # ✅ Add new entry
    new_entry = pd.DataFrame([[name, date, time]],
                             columns=["Name", "Date", "Time"])
    new_entry.to_csv(CSV_PATH, mode='a', header=False, index=False)

    print(f"Attendance marked for {name}")

    # ✅ Save to database
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Ensure table exists
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        date TEXT,
        time TEXT
    )
    """)

    cursor.execute("INSERT INTO attendance (name, date, time) VALUES (?, ?, ?)",
                   (name, date, time))

    conn.commit()
    conn.close()