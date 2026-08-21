"""
api/store.py — SQLite-backed persistent storage for enriched records and review queue.

Replaces the in-memory REVIEW_QUEUE_STORE and ENRICHED_HISTORY_STORE lists in main.py
so that data survives server restarts.
"""

import os
import json
import sqlite3
from typing import Any, Dict, List, Optional
from contextlib import contextmanager

# Default database path — lives inside data/ directory alongside raw CSVs
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "refineflow.db")


def _get_db_path() -> str:
    return os.environ.get("REFINEFLOW_DB_PATH", DB_PATH)


@contextmanager
def _get_conn():
    conn = sqlite3.connect(_get_db_path())
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Creates tables if they don't exist. Called once at API startup."""
    os.makedirs(os.path.dirname(_get_db_path()), exist_ok=True)
    with _get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS enriched_history (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at  TEXT DEFAULT (datetime('now')),
                mpn         TEXT,
                status      TEXT,
                quality_score REAL,
                record_json TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS review_queue (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at  TEXT DEFAULT (datetime('now')),
                mpn         TEXT,
                reasons     TEXT,
                record_json TEXT NOT NULL,
                resolved    INTEGER DEFAULT 0
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_enriched_mpn ON enriched_history(mpn)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_queue_resolved ON review_queue(resolved)")


# ─── Enriched History ────────────────────────────────────────────────────────

def append_enriched(flat: Dict[str, Any]) -> None:
    with _get_conn() as conn:
        conn.execute(
            "INSERT INTO enriched_history (mpn, status, quality_score, record_json) VALUES (?, ?, ?, ?)",
            (
                flat.get("Mfg_Part_Num"),
                flat.get("ENRICHMENT_STATUS"),
                flat.get("QUALITY_SCORE"),
                json.dumps(flat),
            ),
        )


def get_enriched_history(limit: int = 200, offset: int = 0) -> List[Dict[str, Any]]:
    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT record_json FROM enriched_history ORDER BY id DESC LIMIT ? OFFSET ?",
            (limit, offset),
        ).fetchall()
    return [json.loads(r["record_json"]) for r in rows]


def count_enriched() -> int:
    with _get_conn() as conn:
        return conn.execute("SELECT COUNT(*) FROM enriched_history").fetchone()[0]


# ─── Review Queue ─────────────────────────────────────────────────────────────

def append_review_queue(flat: Dict[str, Any]) -> None:
    with _get_conn() as conn:
        conn.execute(
            "INSERT INTO review_queue (mpn, reasons, record_json) VALUES (?, ?, ?)",
            (
                flat.get("Mfg_Part_Num"),
                flat.get("REVIEW_REASONS"),
                json.dumps(flat),
            ),
        )


def get_review_queue(limit: int = 50, offset: int = 0, include_resolved: bool = False) -> List[Dict[str, Any]]:
    where = "" if include_resolved else "WHERE resolved = 0"
    with _get_conn() as conn:
        rows = conn.execute(
            f"SELECT id, record_json FROM review_queue {where} ORDER BY id DESC LIMIT ? OFFSET ?",
            (limit, offset),
        ).fetchall()
    result = []
    for r in rows:
        rec = json.loads(r["record_json"])
        rec["_queue_id"] = r["id"]
        result.append(rec)
    return result


def count_review_queue(include_resolved: bool = False) -> int:
    where = "" if include_resolved else "WHERE resolved = 0"
    with _get_conn() as conn:
        return conn.execute(f"SELECT COUNT(*) FROM review_queue {where}").fetchone()[0]


def resolve_review_item(queue_id: int) -> bool:
    """Marks a review queue item as resolved. Returns True if a row was updated."""
    with _get_conn() as conn:
        cur = conn.execute(
            "UPDATE review_queue SET resolved = 1 WHERE id = ? AND resolved = 0",
            (queue_id,),
        )
        return cur.rowcount > 0
