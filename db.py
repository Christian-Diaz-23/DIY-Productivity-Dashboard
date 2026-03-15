import sqlite3
from typing import Iterable, Dict, Any

DB_PATH = "events.db"

def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id TEXT PRIMARY KEY,
                calendar_id TEXT NOT NULL,
                summary TEXT,
                start TEXT NOT NULL,
                end TEXT NOT NULL,
                all_day INTEGER NOT NULL DEFAULT 0
            )
        """)
        conn.commit()
    finally:
        conn.close()

def upsert_events(calendar_id: str, items: Iterable[Dict[str, Any]]) -> int:
    rows = 0
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        for e in items:
            event_id = e.get("id")
            if not event_id:
                continue

            summary = e.get("summary", "(No title)")

            start_obj = e.get("start", {})
            end_obj = e.get("end", {})
            start = start_obj.get("dateTime") or start_obj.get("date")
            end = end_obj.get("dateTime") or end_obj.get("date")
            all_day = 1 if start_obj.get("date") and not start_obj.get("dateTime") else 0

            if not start or not end:
                continue

            cur.execute("""
                INSERT OR REPLACE INTO events
                (id, calendar_id, summary, start, end, all_day)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (event_id, calendar_id, summary, start, end, all_day))
            rows += 1

        conn.commit()
    finally:
        conn.close()

    return rows
