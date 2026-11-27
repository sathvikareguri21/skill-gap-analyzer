
import sqlite3


def get_connection():
    connection = sqlite3.connect("skill_gap_analyzer.db")
    connection.row_factory = sqlite3.Row
    return connection


def create_tables():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS skill_analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            target_job TEXT NOT NULL,
            matched_skills TEXT,
            missing_skills TEXT,
            match_percentage INTEGER
        )
    """)

    try:
        cursor.execute(
            "ALTER TABLE skill_analyses ADD COLUMN analysis_type TEXT DEFAULT 'Manual'"
        )
    except sqlite3.OperationalError:
        pass

    connection.commit()
    connection.close()
