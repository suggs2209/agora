"""
SQLite storage for Agora.

Tables:
  saved_searches  - what the user is watching for
  listings        - every listing we've ever seen (dedupe key = listing_url)
  alerts          - matches we've already notified on (so we don't repeat)
"""
import sqlite3
from contextlib import contextmanager

DB_PATH = "agora.db"


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS saved_searches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                city TEXT NOT NULL,           -- craigslist subdomain, e.g. "newyork"
                keywords TEXT NOT NULL,       -- comma separated, ANY match
                exclude_keywords TEXT,        -- comma separated, NONE may match
                min_price INTEGER,
                max_price INTEGER,
                active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS listings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                title TEXT,
                price INTEGER,
                location TEXT,
                image_url TEXT,
                posted_at TEXT,
                first_seen_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                saved_search_id INTEGER NOT NULL,
                listing_id INTEGER NOT NULL,
                sent_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (saved_search_id) REFERENCES saved_searches(id),
                FOREIGN KEY (listing_id) REFERENCES listings(id),
                UNIQUE(saved_search_id, listing_id)
            )
        """)


# ---------- saved searches ----------

def add_saved_search(name, city, keywords, exclude_keywords, min_price, max_price):
    with get_conn() as conn:
        cur = conn.execute(
            """INSERT INTO saved_searches (name, city, keywords, exclude_keywords, min_price, max_price)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (name, city, keywords, exclude_keywords, min_price, max_price),
        )
        return cur.lastrowid


def get_saved_searches(active_only=True):
    with get_conn() as conn:
        q = "SELECT * FROM saved_searches"
        if active_only:
            q += " WHERE active = 1"
        q += " ORDER BY created_at DESC"
        return [dict(r) for r in conn.execute(q).fetchall()]


def toggle_saved_search(search_id, active):
    with get_conn() as conn:
        conn.execute("UPDATE saved_searches SET active = ? WHERE id = ?", (int(active), search_id))


def delete_saved_search(search_id):
    with get_conn() as conn:
        conn.execute("DELETE FROM saved_searches WHERE id = ?", (search_id,))


# ---------- listings ----------

def upsert_listing(url, title, price, location, image_url, posted_at):
    """Returns (listing_id, is_new)."""
    with get_conn() as conn:
        row = conn.execute("SELECT id FROM listings WHERE url = ?", (url,)).fetchone()
        if row:
            return row["id"], False
        cur = conn.execute(
            """INSERT INTO listings (url, title, price, location, image_url, posted_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (url, title, price, location, image_url, posted_at),
        )
        return cur.lastrowid, True


# ---------- alerts ----------

def already_alerted(search_id, listing_id):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT 1 FROM alerts WHERE saved_search_id = ? AND listing_id = ?",
            (search_id, listing_id),
        ).fetchone()
        return row is not None


def record_alert(search_id, listing_id):
    with get_conn() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO alerts (saved_search_id, listing_id) VALUES (?, ?)",
            (search_id, listing_id),
        )


def get_recent_alerts(limit=50):
    with get_conn() as conn:
        rows = conn.execute(
            """SELECT a.sent_at, s.name AS search_name, l.title, l.price, l.location, l.url, l.image_url
               FROM alerts a
               JOIN saved_searches s ON s.id = a.saved_search_id
               JOIN listings l ON l.id = a.listing_id
               ORDER BY a.sent_at DESC
               LIMIT ?""",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]
