"""
Database utility - Lưu trữ dữ liệu thống kê bằng SQLite
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "bot_stats.db")


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Khởi tạo database và tạo các bảng cần thiết"""
    conn = get_connection()
    cursor = conn.cursor()

    # Bảng thống kê tin nhắn
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS message_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            user_name TEXT,
            thread_id TEXT NOT NULL,
            message_count INTEGER DEFAULT 0,
            last_message_at TIMESTAMP,
            UNIQUE(user_id, thread_id)
        )
    """)

    # Bảng lịch sử vào/ra nhóm
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS member_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            user_name TEXT,
            thread_id TEXT NOT NULL,
            event_type TEXT NOT NULL,  -- 'join' hoặc 'leave'
            event_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Bảng danh sách admin
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            thread_id TEXT NOT NULL,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, thread_id)
        )
    """)

    # Bảng log các lệnh đã dùng
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS command_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            thread_id TEXT NOT NULL,
            command TEXT NOT NULL,
            target_user_id TEXT,
            executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()
    print("✅ Database đã được khởi tạo.")


# ─── Message Stats ────────────────────────────────────────────────────────────

def increment_message_count(user_id: str, user_name: str, thread_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO message_stats (user_id, user_name, thread_id, message_count, last_message_at)
        VALUES (?, ?, ?, 1, ?)
        ON CONFLICT(user_id, thread_id) DO UPDATE SET
            message_count = message_count + 1,
            user_name = excluded.user_name,
            last_message_at = excluded.last_message_at
    """, (user_id, user_name, thread_id, datetime.now()))
    conn.commit()
    conn.close()


def get_top_senders(thread_id: str, limit: int = 10):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT user_name, user_id, message_count, last_message_at
        FROM message_stats
        WHERE thread_id = ?
        ORDER BY message_count DESC
        LIMIT ?
    """, (thread_id, limit))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_user_stats(user_id: str, thread_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT user_name, message_count, last_message_at
        FROM message_stats
        WHERE user_id = ? AND thread_id = ?
    """, (user_id, thread_id))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


# ─── Member Events ────────────────────────────────────────────────────────────

def log_member_event(user_id: str, user_name: str, thread_id: str, event_type: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO member_events (user_id, user_name, thread_id, event_type)
        VALUES (?, ?, ?, ?)
    """, (user_id, user_name, thread_id, event_type))
    conn.commit()
    conn.close()


def get_member_history(thread_id: str, limit: int = 20):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT user_name, user_id, event_type, event_time
        FROM member_events
        WHERE thread_id = ?
        ORDER BY event_time DESC
        LIMIT ?
    """, (thread_id, limit))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_join_leave_count(thread_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT event_type, COUNT(*) as count
        FROM member_events
        WHERE thread_id = ?
        GROUP BY event_type
    """, (thread_id,))
    rows = cursor.fetchall()
    conn.close()
    result = {"join": 0, "leave": 0}
    for r in rows:
        result[r["event_type"]] = r["count"]
    return result


# ─── Admin Management ─────────────────────────────────────────────────────────

def is_admin(user_id: str, thread_id: str) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 1 FROM admins WHERE user_id = ? AND thread_id = ?
    """, (user_id, thread_id))
    result = cursor.fetchone()
    conn.close()
    return result is not None


def add_admin(user_id: str, thread_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT OR IGNORE INTO admins (user_id, thread_id) VALUES (?, ?)
        """, (user_id, thread_id))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()


def remove_admin(user_id: str, thread_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        DELETE FROM admins WHERE user_id = ? AND thread_id = ?
    """, (user_id, thread_id))
    conn.commit()
    conn.close()


def get_admins(thread_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM admins WHERE thread_id = ?", (thread_id,))
    rows = cursor.fetchall()
    conn.close()
    return [r["user_id"] for r in rows]


# ─── Command Logs ─────────────────────────────────────────────────────────────

def log_command(user_id: str, thread_id: str, command: str, target_user_id: str = None):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO command_logs (user_id, thread_id, command, target_user_id)
        VALUES (?, ?, ?, ?)
    """, (user_id, thread_id, command, target_user_id))
    conn.commit()
    conn.close()


# ─── All Stats ────────────────────────────────────────────────────────────────

def get_all_stats():
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) as total FROM message_stats")
    total_users = cursor.fetchone()["total"]
    
    cursor.execute("SELECT SUM(message_count) as total FROM message_stats")
    total_messages = cursor.fetchone()["total"] or 0
    
    cursor.execute("SELECT COUNT(*) as total FROM member_events WHERE event_type='join'")
    total_joins = cursor.fetchone()["total"]
    
    cursor.execute("SELECT COUNT(*) as total FROM member_events WHERE event_type='leave'")
    total_leaves = cursor.fetchone()["total"]
    
    conn.close()
    return {
        "total_users_tracked": total_users,
        "total_messages": total_messages,
        "total_joins": total_joins,
        "total_leaves": total_leaves,
    }


# Khởi tạo DB khi import
init_db()
