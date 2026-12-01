
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "harvestguard.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS assessments (
                assessment_id TEXT PRIMARY KEY,
                crop TEXT NOT NULL,
                harvest_time TEXT NOT NULL,
                storage_method TEXT NOT NULL,
                temperature_c REAL,
                humidity_percent REAL,
                photo_filename TEXT,
                photo_size_bytes INTEGER,
                created_at TEXT NOT NULL
            )
        """)


def save_assessment(assessment):
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO assessments (
                assessment_id,
                crop,
                harvest_time,
                storage_method,
                temperature_c,
                humidity_percent,
                photo_filename,
                photo_size_bytes,
                created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            assessment["assessment_id"],
            assessment["crop"],
            assessment["harvest_time"],
            assessment["storage_method"],
            assessment["temperature_c"],
            assessment["humidity_percent"],
            assessment["photo_filename"],
            assessment["photo_size_bytes"],
            assessment["created_at"],
        ))


def get_assessment(assessment_id):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM assessments WHERE assessment_id = ?",
            (assessment_id,),
        ).fetchone()

    return dict(row) if row else None


def get_all_assessments():
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT * FROM assessments
            ORDER BY created_at DESC
        """).fetchall()

    return [dict(row) for row in rows]
