"""
Database Module
SQLite database setup, table creation, and query functions.
"""

import sqlite3
import os
import json
from typing import List, Dict, Any, Optional

# Database file path (same directory as this file)
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent_data.db")


def get_connection():
    """Get a SQLite connection with row_factory enabled."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")  # Better concurrent access
    return conn


def init_db():
    """Create all tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS activity_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            window_title TEXT NOT NULL DEFAULT '',
            process_name TEXT NOT NULL DEFAULT '',
            is_browser INTEGER NOT NULL DEFAULT 0,
            website_title TEXT DEFAULT '',
            idle_seconds REAL DEFAULT 0,
            is_idle INTEGER NOT NULL DEFAULT 0,
            poll_number INTEGER DEFAULT 0,
            mouse_total_clicks INTEGER DEFAULT 0,
            mouse_distance REAL DEFAULT 0,
            mouse_scrolls INTEGER DEFAULT 0,
            timestamp TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS app_usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            app_name TEXT NOT NULL,
            duration_seconds REAL NOT NULL DEFAULT 0,
            timestamp TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event TEXT NOT NULL,
            event_time TEXT NOT NULL,
            duration_seconds REAL,
            duration_human TEXT,
            timestamp TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS system_info (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            os_name TEXT DEFAULT '',
            os_version TEXT DEFAULT '',
            architecture TEXT DEFAULT '',
            hostname TEXT DEFAULT '',
            username TEXT DEFAULT '',
            cpu_physical_cores INTEGER DEFAULT 0,
            cpu_logical_cores INTEGER DEFAULT 0,
            cpu_percent REAL DEFAULT 0,
            ram_total_gb REAL DEFAULT 0,
            ram_used_gb REAL DEFAULT 0,
            ram_available_gb REAL DEFAULT 0,
            ram_percent REAL DEFAULT 0,
            disk_total_gb REAL DEFAULT 0,
            disk_used_gb REAL DEFAULT 0,
            disk_free_gb REAL DEFAULT 0,
            disk_percent REAL DEFAULT 0,
            ip_address TEXT DEFAULT '',
            boot_time TEXT DEFAULT '',
            timestamp TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS mouse_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            left_clicks INTEGER DEFAULT 0,
            right_clicks INTEGER DEFAULT 0,
            middle_clicks INTEGER DEFAULT 0,
            total_clicks INTEGER DEFAULT 0,
            distance_pixels REAL DEFAULT 0,
            scroll_events INTEGER DEFAULT 0,
            timestamp TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS screenshots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            timestamp TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_activity_timestamp ON activity_logs(timestamp);
        CREATE INDEX IF NOT EXISTS idx_activity_process ON activity_logs(process_name);
        CREATE INDEX IF NOT EXISTS idx_app_usage_name ON app_usage(app_name);
        CREATE INDEX IF NOT EXISTS idx_sessions_event ON sessions(event);
    """)

    conn.commit()
    conn.close()
    print(f"[DB] Database initialized at: {DB_PATH}")


# ─────────────────────────────────────────────────────────────
#  INSERT FUNCTIONS (called when agent sends data)
# ─────────────────────────────────────────────────────────────

def insert_activity_log(data: Dict[str, Any]):
    """Insert a single activity poll record."""
    conn = get_connection()
    window = data.get("window", {})
    idle = data.get("idle", {})
    mouse = data.get("mouse", {})

    conn.execute("""
        INSERT INTO activity_logs
        (window_title, process_name, is_browser, website_title,
         idle_seconds, is_idle, poll_number,
         mouse_total_clicks, mouse_distance, mouse_scrolls, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        window.get("window_title", ""),
        window.get("process_name", ""),
        1 if window.get("is_browser", False) else 0,
        window.get("website_title", ""),
        idle.get("idle_seconds", 0),
        1 if idle.get("is_idle", False) else 0,
        data.get("poll_number", 0),
        mouse.get("total_clicks", 0),
        mouse.get("distance_pixels", 0),
        mouse.get("scroll_events", 0),
        data.get("timestamp", ""),
    ))
    conn.commit()
    conn.close()


def insert_app_usage(data: Dict[str, Any]):
    """Insert app usage summary records."""
    conn = get_connection()
    app_usage = data.get("app_usage", {})
    timestamp = data.get("timestamp", "")

    for app_name, duration in app_usage.items():
        # Update existing or insert new
        existing = conn.execute(
            "SELECT id, duration_seconds FROM app_usage WHERE app_name = ?",
            (app_name,)
        ).fetchone()

        if existing:
            conn.execute(
                "UPDATE app_usage SET duration_seconds = ?, timestamp = ? WHERE id = ?",
                (duration, timestamp, existing["id"])
            )
        else:
            conn.execute(
                "INSERT INTO app_usage (app_name, duration_seconds, timestamp) VALUES (?, ?, ?)",
                (app_name, duration, timestamp)
            )

    conn.commit()
    conn.close()


def insert_session(data: Dict[str, Any]):
    """Insert a session (login/logout) event."""
    conn = get_connection()
    conn.execute("""
        INSERT INTO sessions (event, event_time, duration_seconds, duration_human, timestamp)
        VALUES (?, ?, ?, ?, ?)
    """, (
        data.get("event", ""),
        data.get("login_time", data.get("time", "")),
        data.get("session_duration_seconds", data.get("duration_seconds")),
        data.get("session_duration_human", data.get("duration_human", "")),
        data.get("timestamp", ""),
    ))
    conn.commit()
    conn.close()


def insert_system_info(data: Dict[str, Any]):
    """Insert a system info snapshot."""
    conn = get_connection()
    conn.execute("""
        INSERT INTO system_info
        (os_name, os_version, architecture, hostname, username,
         cpu_physical_cores, cpu_logical_cores, cpu_percent,
         ram_total_gb, ram_used_gb, ram_available_gb, ram_percent,
         disk_total_gb, disk_used_gb, disk_free_gb, disk_percent,
         ip_address, boot_time, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data.get("os", ""),
        data.get("os_version", ""),
        data.get("architecture", ""),
        data.get("hostname", ""),
        data.get("username", ""),
        data.get("cpu_physical_cores", 0),
        data.get("cpu_logical_cores", 0),
        data.get("cpu_percent", 0),
        data.get("ram_total_gb", 0),
        data.get("ram_used_gb", 0),
        data.get("ram_available_gb", 0),
        data.get("ram_percent", 0),
        data.get("disk_total_gb", 0),
        data.get("disk_used_gb", 0),
        data.get("disk_free_gb", 0),
        data.get("disk_percent", 0),
        data.get("ip_address", ""),
        data.get("boot_time", ""),
        data.get("timestamp", ""),
    ))
    conn.commit()
    conn.close()


def insert_mouse_stats(data: Dict[str, Any]):
    """Insert mouse stats record."""
    conn = get_connection()
    clicks = data.get("clicks", {})
    conn.execute("""
        INSERT INTO mouse_stats
        (left_clicks, right_clicks, middle_clicks, total_clicks,
         distance_pixels, scroll_events, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        clicks.get("left", 0),
        clicks.get("right", 0),
        clicks.get("middle", 0),
        data.get("total_clicks", 0),
        data.get("distance_pixels", 0),
        data.get("scroll_events", 0),
        data.get("timestamp", ""),
    ))
    conn.commit()
    conn.close()


def insert_screenshot(data: Dict[str, Any]):
    """Insert screenshot metadata."""
    conn = get_connection()
    conn.execute(
        "INSERT INTO screenshots (filename, timestamp) VALUES (?, ?)",
        (data.get("filename", ""), data.get("timestamp", ""))
    )
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────────────────────
#  QUERY FUNCTIONS (called by API endpoints for React frontend)
# ─────────────────────────────────────────────────────────────

def get_activities(limit: int = 50, offset: int = 0, process_name: Optional[str] = None):
    """Get activity logs with optional filtering."""
    conn = get_connection()
    query = "SELECT * FROM activity_logs"
    params = []

    if process_name:
        query += " WHERE process_name = ?"
        params.append(process_name)

    query += " ORDER BY id DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    rows = conn.execute(query, params).fetchall()
    total = conn.execute("SELECT COUNT(*) FROM activity_logs").fetchone()[0]
    conn.close()
    return [dict(r) for r in rows], total


def get_app_usage(limit: int = 20):
    """Get app usage summary sorted by duration."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM app_usage ORDER BY duration_seconds DESC LIMIT ?",
        (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_sessions(limit: int = 50):
    """Get session history."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM sessions ORDER BY id DESC LIMIT ?",
        (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_latest_system_info():
    """Get the most recent system info snapshot."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM system_info ORDER BY id DESC LIMIT 1"
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_mouse_stats(limit: int = 50):
    """Get mouse stats history."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM mouse_stats ORDER BY id DESC LIMIT ?",
        (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_screenshots(limit: int = 50):
    """Get screenshot records."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM screenshots ORDER BY id DESC LIMIT ?",
        (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_dashboard_stats():
    """Get aggregated stats for the dashboard overview."""
    conn = get_connection()

    total_sessions = conn.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
    total_logs = conn.execute("SELECT COUNT(*) FROM activity_logs").fetchone()[0]
    total_screenshots = conn.execute("SELECT COUNT(*) FROM screenshots").fetchone()[0]

    # Mouse totals
    mouse_agg = conn.execute("""
        SELECT
            COALESCE(SUM(total_clicks), 0) as total_clicks,
            COALESCE(SUM(distance_pixels), 0) as total_distance
        FROM mouse_stats
    """).fetchone()

    total_apps = conn.execute("SELECT COUNT(DISTINCT app_name) FROM app_usage").fetchone()[0]

    # Top apps
    top_apps = conn.execute(
        "SELECT app_name, duration_seconds FROM app_usage ORDER BY duration_seconds DESC LIMIT 5"
    ).fetchall()

    # Latest session
    latest_session = conn.execute(
        "SELECT * FROM sessions ORDER BY id DESC LIMIT 1"
    ).fetchone()

    # Latest system info
    latest_sys = conn.execute(
        "SELECT * FROM system_info ORDER BY id DESC LIMIT 1"
    ).fetchone()

    # Recent activities
    recent = conn.execute(
        "SELECT * FROM activity_logs ORDER BY id DESC LIMIT 10"
    ).fetchall()

    # Latest idle status
    latest_activity = conn.execute(
        "SELECT idle_seconds, is_idle FROM activity_logs ORDER BY id DESC LIMIT 1"
    ).fetchone()

    conn.close()

    return {
        "total_sessions": total_sessions,
        "total_activity_logs": total_logs,
        "total_screenshots": total_screenshots,
        "total_mouse_clicks": mouse_agg["total_clicks"] if mouse_agg else 0,
        "total_mouse_distance": round(mouse_agg["total_distance"], 1) if mouse_agg else 0,
        "total_apps_tracked": total_apps,
        "latest_session": dict(latest_session) if latest_session else None,
        "latest_system_info": dict(latest_sys) if latest_sys else None,
        "top_apps": [dict(r) for r in top_apps],
        "recent_activities": [dict(r) for r in recent],
        "is_idle": bool(latest_activity["is_idle"]) if latest_activity else None,
        "idle_seconds": latest_activity["idle_seconds"] if latest_activity else None,
    }
