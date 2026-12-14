import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path("inspections.db")


def get_connection(db_path=None) -> sqlite3.Connection:
    """Hap lidhjen me SQLite; rreshtat ktheheshin si fjalor (sipas emrit te kolones)."""
    conn = sqlite3.connect(db_path or DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path=None) -> None:
    """Krijon tabelen nese nuk ekziston."""
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS inspections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                image_filename TEXT,
                width INTEGER,
                aspect_ratio INTEGER,
                rim_diameter INTEGER,
                load_index INTEGER,
                speed_rating TEXT,
                ocr_raw_text TEXT,
                corrected_fields INTEGER NOT NULL DEFAULT 0
            )
            """
        )


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")			

def create_inspection(data: dict, db_path=None) -> int:
    """Ruan nje inspektim te konfirmuar. Kthen id-ne e re."""
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO inspections
                (created_at, image_filename, width, aspect_ratio, rim_diameter,
                 load_index, speed_rating, ocr_raw_text, corrected_fields)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                now_iso(),
                data.get("image_filename"),
                data.get("width"),
                data.get("aspect_ratio"),
                data.get("rim_diameter"),
                data.get("load_index"),
                data.get("speed_rating"),
                data.get("ocr_raw_text"),
                data.get("corrected_fields", 0),
            ),
        )
        return cur.lastrowid


def list_inspections(db_path=None) -> list[dict]:
    with get_connection(db_path) as conn:
        rows = conn.execute("SELECT * FROM inspections ORDER BY id DESC").fetchall()
        return [dict(r) for r in rows]


def get_inspection(inspection_id: int, db_path=None) -> dict | None:
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM inspections WHERE id = ?", (inspection_id,)
        ).fetchone()
        return dict(row) if row else None