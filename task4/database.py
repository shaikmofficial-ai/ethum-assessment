import sqlite3
from pathlib import Path
import json
import time

DB_PATH = Path(__file__).parent / "events.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS events(
        id TEXT PRIMARY KEY NOT NULL,
        type TEXT NOT NULL,
        payload TEXT NOT NULL,
        status TEXT NOT NULL,
        attempts INTEGER NOT NULL DEFAULT 0,
        last_error TEXT,
        next_attempt_at REAL NOT NULL DEFAULT 0)
    """)

    conn.commit()
    conn.close()

def insert_event(event_id, event_type, payload):
    conn = get_connection()

    try:
        cursor = conn.execute("""
            INSERT INTO events(id,type,payload,status)
            VALUES(?,?,?,?)
            ON CONFLICT(id) DO NOTHING
        """, (event_id, event_type,json.dumps(payload),"pending"))

        conn.commit()

        return cursor.rowcount == 1

    finally:
        conn.close()

def get_event(event_id):
    conn = get_connection()

    try:
        row = conn.execute("""
            Select id, type,payload, status,attempts, last_error
            FROM events
            WHERE id = ?
        """,(event_id,)).fetchone()

        if row is None:
            return None

        event = dict(row)
        event["payload"] = json.loads(event["payload"])

        return event

    finally:
        conn.close()

def get_stats():
    conn = get_connection()

    try:
        rows = conn.execute("""
        Select status, COUNT(*) AS COUNT
        FROM events
        GROUP BY status
        """).fetchall()

        stats = {
            "pending" : 0,
            "delivered": 0,
            "failed":0
        }

        for row in rows:
            stats[row["status"]] = row["count"]

        return stats
    finally:
        conn.close()

def get_pending_events():
    conn = get_connection()

    try :
        row = conn.execute("""
            SELECT * FROM events
            WHERE status = 'pending'
            AND next_attempt_at <= ?
            ORDER by next_attempt_at, id
            LIMIT 1
        """, (time.time(),)).fetchone()

        if row is None:
            return None

        event = dict(row)
        event["payload"] = json.loads(event["payload"])

        return event
    finally:
        conn.close()

def update_event(event_id, status, attempts,
                last_error=None, next_attempt_at=0):

    conn = get_connection()

    try:
        conn.execute("""
            UPDATE events
            SET status = ?,
                attempts = ?,
                last_error = ?,
                next_attempt_at = ?
            WHERE id = ?
        """, (
            status,
            attempts,
            last_error,
            next_attempt_at,
            event_id
        ))

        conn.commit()

    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    print("database initialized successfully")
