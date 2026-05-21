"""
Data persistence layer utilizing raw SQLite. 
Avoids ORM overhead to keep schema interactions and queries transparent.
"""

import sqlite3

DB_PATH = "datapulse.db"


def get_connection() -> sqlite3.Connection:
    """Provides a fresh database connection configured for dict-like row access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Initializes schema components if missing on startup."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                title       TEXT    NOT NULL,
                source_url  TEXT    NOT NULL UNIQUE,
                meta_info   TEXT,
                scraped_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        conn.commit()


def insert_scraped_items(items_list: list[dict]) -> int:
    """
    Executes bulk insertion of scraped listings. 
    Relies on structural UNIQUE constraints to handle data deduplication.
    """
    sql = """
    INSERT OR IGNORE INTO items (title, source_url, meta_info)
    VALUES (:title, :source_url, :meta_info);
    """
    inserted_count = 0
    with get_connection() as conn:
        for item in items_list:
            cursor = conn.execute(sql, item)
            inserted_count += cursor.rowcount
        conn.commit()
    return inserted_count


def get_all_items() -> list[sqlite3.Row]:
    """Retrieves all historical logs ordered chronologically by discovery."""
    with get_connection() as conn:
        return conn.execute("SELECT * FROM items ORDER BY scraped_at DESC;").fetchall()


def get_stats() -> dict:
    """Aggregates system-level metrics for dashboard cards."""
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM items;").fetchone()[0]
        last_row = conn.execute(
            "SELECT scraped_at FROM items ORDER BY scraped_at DESC LIMIT 1;"
        ).fetchone()

    return {
        "total_items": total,
        "last_run": last_row["scraped_at"] if last_row else None
    }