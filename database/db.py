import sqlite3
import logging
from typing import Optional
from config import DB_PATH

logger = logging.getLogger(__name__)


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            telegram_id INTEGER UNIQUE NOT NULL,
            username TEXT,
            full_name TEXT,
            registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_approved INTEGER DEFAULT 0,
            is_blocked INTEGER DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            age TEXT NOT NULL,
            phone TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (telegram_id) REFERENCES users(telegram_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS active_chats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            admin_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active INTEGER DEFAULT 1
        )
    """)

    conn.commit()
    conn.close()
    logger.info("Database initialized successfully")


# ── User operations ──────────────────────────────────────────────────────────

def upsert_user(telegram_id: int, username: Optional[str], full_name: str):
    conn = get_connection()
    conn.execute("""
        INSERT INTO users (telegram_id, username, full_name)
        VALUES (?, ?, ?)
        ON CONFLICT(telegram_id) DO UPDATE SET
            username = excluded.username,
            full_name = excluded.full_name
    """, (telegram_id, username, full_name))
    conn.commit()
    conn.close()


def get_user(telegram_id: int):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM users WHERE telegram_id = ?", (telegram_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def set_user_approved(telegram_id: int, approved: bool):
    conn = get_connection()
    conn.execute(
        "UPDATE users SET is_approved = ? WHERE telegram_id = ?",
        (1 if approved else 0, telegram_id)
    )
    conn.commit()
    conn.close()


def get_all_users():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM users").fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Application operations ────────────────────────────────────────────────────

def create_application(telegram_id: int, name: str, age: str, phone: str) -> int:
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO applications (telegram_id, name, age, phone) VALUES (?, ?, ?, ?)",
        (telegram_id, name, age, phone)
    )
    app_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return app_id


def get_application(app_id: int):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM applications WHERE id = ?", (app_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_pending_applications():
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM applications WHERE status = 'pending'"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update_application_status(app_id: int, status: str):
    conn = get_connection()
    conn.execute(
        "UPDATE applications SET status = ? WHERE id = ?", (status, app_id)
    )
    conn.commit()
    conn.close()


# ── Chat operations ───────────────────────────────────────────────────────────

def start_chat(admin_id: int, user_id: int):
    conn = get_connection()
    # deactivate any existing chat for this admin
    conn.execute(
        "UPDATE active_chats SET is_active = 0 WHERE admin_id = ? AND is_active = 1",
        (admin_id,)
    )
    conn.execute(
        "INSERT INTO active_chats (admin_id, user_id) VALUES (?, ?)",
        (admin_id, user_id)
    )
    conn.commit()
    conn.close()


def end_chat_for_admin(admin_id: int):
    conn = get_connection()
    conn.execute(
        "UPDATE active_chats SET is_active = 0 WHERE admin_id = ? AND is_active = 1",
        (admin_id,)
    )
    conn.commit()
    conn.close()


def get_active_chat_for_admin(admin_id: int):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM active_chats WHERE admin_id = ? AND is_active = 1",
        (admin_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_active_chat_for_user(user_id: int):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM active_chats WHERE user_id = ? AND is_active = 1",
        (user_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None
