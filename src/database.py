import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database.db")

def connect_db():
    return sqlite3.connect(DB_PATH)

def create_tables():
    conn = connect_db()
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    conn.commit()
    conn.close()

def create_default_user():
    conn = connect_db()
    cursor = conn.cursor()

    # Default login (you can change later)
    try:
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)",
                       ("admin", "admin123"))
    except:
        pass

    conn.commit()
    conn.close()