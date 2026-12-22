import sqlite3
import hashlib
from datetime import datetime, timezone
from app.config import DB_PATH
from app.models import Job


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row      # rows can be read like dicts
    return conn


def init_db():
    """Create the jobs table if it does not exist."""
    with get_conn() as c:
        c.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY,
                title TEXT, organization TEXT, source TEXT,
                link TEXT, deadline TEXT, scraped_at TEXT
            )""")


def make_id(job: Job) -> str:
    """Same source + title + link always gives the same id."""
    raw = f"{job.source}|{job.title}|{job.link}".lower()
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def save_job(job: Job) -> bool:
    """Insert a job. Returns True if new, False if it was a duplicate."""
    with get_conn() as c:
        cur = c.execute(
            "INSERT OR IGNORE INTO jobs VALUES (?,?,?,?,?,?,?)",
            (make_id(job), job.title, job.organization, job.source,
             job.link, job.deadline,
             datetime.now(timezone.utc).isoformat()),
        )
        return cur.rowcount == 1


def search_jobs(q: str = "", limit: int = 50):
    """Return jobs whose title contains the text q (newest first)."""
    with get_conn() as c:
        rows = c.execute(
            "SELECT * FROM jobs WHERE title LIKE ? "
            "ORDER BY deadline DESC LIMIT ?",
            (f"%{q}%", limit),
        ).fetchall()
    return [dict(r) for r in rows]