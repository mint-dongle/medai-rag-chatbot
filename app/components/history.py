"""SQLite-backed conversation history."""

import os
import sqlite3
from datetime import datetime
from pathlib import Path

from app.config.config import CHAT_HISTORY_DB


def _db_path():
    # Read at call time so tests/deployments can override via env var.
    return os.getenv("CHAT_HISTORY_DB", CHAT_HISTORY_DB)


def get_connection():
    path = Path(_db_path())
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def create_table():
    conn = get_connection()
    try:
        c = conn.cursor()
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS conversations(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL DEFAULT 'New Chat',
                created_at TEXT,
                updated_at TEXT
            )
            """
        )
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                time TEXT,
                FOREIGN KEY(conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE
            )
            """
        )
        # Migrate legacy single-table records, if present.
        old_table = c.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='chats'"
        ).fetchone()
        if old_table:
            migrated = c.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
            if migrated == 0:
                old_rows = c.execute(
                    "SELECT id, question, answer, time FROM chats ORDER BY id ASC"
                ).fetchall()
                for row in old_rows:
                    chat_time = row["time"] or _now()
                    c.execute(
                        "INSERT INTO conversations(title, created_at, updated_at) VALUES (?,?,?)",
                        ((row["question"] or "New Chat")[:50], chat_time, chat_time),
                    )
                    conversation_id = c.lastrowid
                    c.execute(
                        "INSERT INTO messages (conversation_id, role, content, time) VALUES (?,?,?,?)",
                        (conversation_id, "user", row["question"], chat_time),
                    )
                    c.execute(
                        "INSERT INTO messages (conversation_id, role, content, time) VALUES (?,?,?,?)",
                        (conversation_id, "assistant", row["answer"], chat_time),
                    )
        conn.commit()
    finally:
        conn.close()


def create_conversation(title="New Chat"):
    conn = get_connection()
    try:
        now = _now()
        c = conn.cursor()
        c.execute(
            "INSERT INTO conversations(title, created_at, updated_at) VALUES (?,?,?)",
            ((title or "New Chat")[:50], now, now),
        )
        conversation_id = c.lastrowid
        conn.commit()
        return conversation_id
    finally:
        conn.close()


def conversation_exists(conversation_id):
    if not conversation_id:
        return False
    conn = get_connection()
    try:
        result = conn.execute(
            "SELECT id FROM conversations WHERE id = ?", (conversation_id,)
        ).fetchone()
        return result is not None
    finally:
        conn.close()


def save_message(conversation_id, role, content):
    conn = get_connection()
    try:
        now = _now()
        c = conn.cursor()
        c.execute(
            "INSERT INTO messages (conversation_id, role, content, time) VALUES (?,?,?,?)",
            (conversation_id, role, content, now),
        )
        c.execute(
            "UPDATE conversations SET updated_at = ? WHERE id = ?",
            (now, conversation_id),
        )
        conn.commit()
    finally:
        conn.close()


def get_conversation():
    """All conversations for the sidebar, most recently active first."""
    conn = get_connection()
    try:
        return conn.execute(
            """
            SELECT c.id, c.title, c.created_at, c.updated_at,
            (
                SELECT content FROM messages
                WHERE conversation_id = c.id AND role = 'user'
                ORDER BY id ASC
                LIMIT 1
            ) AS first_question
            FROM conversations c
            ORDER BY c.updated_at DESC, c.id DESC
            """
        ).fetchall()
    finally:
        conn.close()


def get_messages(conversation_id):
    conn = get_connection()
    try:
        return conn.execute(
            "SELECT id, role, content, time FROM messages WHERE conversation_id = ? ORDER BY id ASC",
            (conversation_id,),
        ).fetchall()
    finally:
        conn.close()


def get_conversation_history(conversation_id, limit=10):
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT role, content FROM messages WHERE conversation_id = ? ORDER BY id DESC LIMIT ?",
            (conversation_id, limit),
        ).fetchall()
    finally:
        conn.close()
    rows = list(reversed(rows))
    return "\n".join(f"{row['role'].capitalize()}: {row['content']}" for row in rows)


def delete_chat(conversation_id):
    conn = get_connection()
    try:
        conn.execute("DELETE FROM conversations WHERE id = ?", (conversation_id,))
        conn.commit()
    finally:
        conn.close()


def clear_history():
    conn = get_connection()
    try:
        conn.execute("DELETE FROM messages")
        conn.execute("DELETE FROM conversations")
        conn.commit()
    finally:
        conn.close()
