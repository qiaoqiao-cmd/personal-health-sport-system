import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("health.db")

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS health_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            record_date TEXT NOT NULL,
            weight REAL NOT NULL,
            steps INTEGER NOT NULL,
            exercise_minutes INTEGER NOT NULL,
            calories REAL NOT NULL,
            height REAL DEFAULT 0
        )
        """)
        count = conn.execute("SELECT COUNT(*) FROM health_records").fetchone()[0]
        if count == 0:
            demo = [
                ("2026-11-16", 65.2, 6200, 32, 210, 170),
                ("2026-11-17", 65.0, 7800, 40, 260, 170),
                ("2026-11-18", 64.9, 8500, 45, 300, 170),
                ("2026-11-19", 65.1, 7100, 35, 230, 170),
                ("2026-11-20", 64.8, 9200, 52, 340, 170),
                ("2026-11-21", 64.7, 10100, 60, 390, 170),
            ]
            conn.executemany("""INSERT INTO health_records
                (record_date, weight, steps, exercise_minutes, calories, height)
                VALUES (?, ?, ?, ?, ?, ?)""", demo)

def add_record(record_date, weight, steps, minutes, calories, height):
    with connect() as conn:
        conn.execute("""INSERT INTO health_records
        (record_date, weight, steps, exercise_minutes, calories, height)
        VALUES (?, ?, ?, ?, ?, ?)""",
        (record_date, weight, steps, minutes, calories, height))

def get_records():
    with connect() as conn:
        rows = conn.execute("SELECT * FROM health_records ORDER BY record_date DESC, id DESC").fetchall()
        return [dict(r) for r in rows]

def get_summary():
    with connect() as conn:
        rows = conn.execute("""
        SELECT record_date, weight, steps, exercise_minutes, calories
        FROM health_records ORDER BY record_date DESC, id DESC LIMIT 7
        """).fetchall()
    data = [dict(r) for r in reversed(rows)]
    if not data:
        return {"records": [], "avg_steps": 0, "avg_minutes": 0, "latest_weight": None}
    return {
        "records": data,
        "avg_steps": round(sum(x["steps"] for x in data)/len(data)),
        "avg_minutes": round(sum(x["exercise_minutes"] for x in data)/len(data)),
        "latest_weight": data[-1]["weight"]
    }
