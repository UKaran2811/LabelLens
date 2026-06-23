"""
db.py — Supabase scan persistence via psycopg2.
Table: scans (id, created_at, health_score, summary, result_json)
"""
import os
import json
import psycopg2
from datetime import datetime, timezone

DATABASE_URL = os.getenv("SUPABASE_DB_URL")  # postgres://... connection string


def _get_conn():
    if not DATABASE_URL:
        raise EnvironmentError("SUPABASE_DB_URL not set")
    return psycopg2.connect(DATABASE_URL)


def save_scan(result: dict) -> None:
    """
    Persist a completed analysis to Supabase.
    Non-blocking — caller catches exceptions.
    """
    conn = _get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO scans (created_at, health_score, summary, result_json)
        VALUES (%s, %s, %s, %s)
        """,
        (
            datetime.now(timezone.utc),
            result.get("health_score", 0),
            result.get("summary", ""),
            json.dumps(result),
        )
    )
    conn.commit()
    cur.close()
    conn.close()


def get_recent_scans(limit: int = 10) -> list[dict]:
    """
    Fetch the most recent scans (for history feature later).
    """
    conn = _get_conn()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, created_at, health_score, summary FROM scans ORDER BY created_at DESC LIMIT %s",
        (limit,)
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [
        {"id": r[0], "created_at": str(r[1]), "health_score": r[2], "summary": r[3]}
        for r in rows
    ]
