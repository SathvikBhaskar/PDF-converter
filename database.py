import sqlite3
import datetime
import threading
import logging

logger = logging.getLogger(__name__)

DB_NAME = "pdf_converter.db"

# Thread-local storage for SQLite connections (SQLite is not thread-safe by default)
_local = threading.local()


def get_connection():
    """Get a thread-local database connection."""
    if not hasattr(_local, 'connection') or _local.connection is None:
        _local.connection = sqlite3.connect(DB_NAME, check_same_thread=False)
        _local.connection.execute("PRAGMA journal_mode=WAL")  # Better concurrency
    return _local.connection


def init_db():
    """Initialize the database schema."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    # Create users table (for Google Auth)
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            google_id TEXT UNIQUE NOT NULL,
            email TEXT NOT NULL,
            name TEXT,
            profile_pic TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create usage_logs table (for IP tracking)
    c.execute('''
        CREATE TABLE IF NOT EXISTS usage_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ip_address TEXT NOT NULL,
            date TEXT NOT NULL,
            usage_count INTEGER DEFAULT 0,
            UNIQUE(ip_address, date)
        )
    ''')

    # Create index for faster lookups
    c.execute('''
        CREATE INDEX IF NOT EXISTS idx_usage_ip_date
        ON usage_logs(ip_address, date)
    ''')

    conn.commit()
    conn.close()
    logger.info("Database initialized.")


def get_user_by_google_id(google_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE google_id=?", (google_id,))
    return c.fetchone()


def create_or_update_user(google_id, email, name, profile_pic):
    conn = get_connection()
    c = conn.cursor()

    c.execute("SELECT id FROM users WHERE google_id=?", (google_id,))
    existing_user = c.fetchone()

    if existing_user:
        c.execute('''
            UPDATE users SET email=?, name=?, profile_pic=? WHERE google_id=?
        ''', (email, name, profile_pic, google_id))
    else:
        c.execute('''
            INSERT INTO users (google_id, email, name, profile_pic)
            VALUES (?, ?, ?, ?)
        ''', (google_id, email, name, profile_pic))

    conn.commit()


def check_usage_limit(ip_address):
    """
    Returns True if user can proceed (limit not reached), False otherwise.
    Increments count if allowed.
    """
    today = datetime.date.today().isoformat()
    conn = get_connection()
    c = conn.cursor()

    c.execute("SELECT usage_count FROM usage_logs WHERE ip_address=? AND date=?",
              (ip_address, today))
    row = c.fetchone()

    if row:
        count = row[0]
        if count >= 10:
            return False  # Limit reached

        # Increment usage
        c.execute("UPDATE usage_logs SET usage_count = usage_count + 1 WHERE ip_address=? AND date=?",
                  (ip_address, today))
    else:
        # First usage today
        c.execute("INSERT INTO usage_logs (ip_address, date, usage_count) VALUES (?, ?, 1)",
                  (ip_address, today))

    conn.commit()
    return True


def cleanup_old_logs(days_to_keep=7):
    """Remove usage logs older than the specified number of days."""
    cutoff = (datetime.date.today() - datetime.timedelta(days=days_to_keep)).isoformat()
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM usage_logs WHERE date < ?", (cutoff,))
    deleted = c.rowcount
    conn.commit()
    if deleted > 0:
        logger.info(f"Cleaned up {deleted} old usage log entries.")
    return deleted
