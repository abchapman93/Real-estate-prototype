import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "blog.db")


def _get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    """Create the posts table if it doesn't exist."""
    conn = _get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            body TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


def save_post(title: str, body: str):
    """Insert a new blog post."""
    conn = _get_connection()
    conn.execute("INSERT INTO posts (title, body) VALUES (?, ?)", (title, body))
    conn.commit()
    conn.close()


def get_all_posts() -> list[dict]:
    """Return all posts ordered by most recent first."""
    conn = _get_connection()
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM posts ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_recent_posts(limit: int = 10) -> list[dict]:
    """Return the most recent posts."""
    conn = _get_connection()
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT * FROM posts ORDER BY created_at DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_post_by_id(post_id: int):
    """Return a single post by ID, or None if not found."""
    conn = _get_connection()
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
    conn.close()
    return dict(row) if row else None
