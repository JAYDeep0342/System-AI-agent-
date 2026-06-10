"""
Login/Logout Session Tracker
Records agent start (login) and stop (logout) times.
Persists session history to a JSON file.
"""

import os
import json
import time
import atexit
from datetime import datetime

# Import path from config
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import SESSIONS_FILE


class LoginTracker:
    """Tracks login/logout times and session duration."""

    def __init__(self):
        self.login_time = None
        self.logout_time = None
        self._exit_registered = False

    def record_login(self):
        """
        Record agent start time as login.

        Returns:
            dict with event type, time, and timestamp.
        """
        self.login_time = datetime.now()

        # Register atexit handler so logout is always recorded
        if not self._exit_registered:
            atexit.register(self.record_logout)
            self._exit_registered = True

        self._save_session(event="login")

        return {
            "event": "login",
            "time": self.login_time.strftime("%Y-%m-%d %H:%M:%S"),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }

    def record_logout(self):
        """
        Record agent stop time as logout.

        Returns:
            dict with event type, time, duration, and timestamp.
        """
        self.logout_time = datetime.now()

        duration = None
        if self.login_time:
            duration = (self.logout_time - self.login_time).total_seconds()

        self._save_session(event="logout", duration=duration)

        return {
            "event": "logout",
            "time": self.logout_time.strftime("%Y-%m-%d %H:%M:%S"),
            "duration_seconds": round(duration, 1) if duration else None,
            "duration_human": self._format_duration(duration),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }

    def get_session_info(self):
        """
        Get current session information (while agent is running).

        Returns:
            dict with login time, session duration, and timestamp.
        """
        now = datetime.now()
        duration = None
        if self.login_time:
            duration = (now - self.login_time).total_seconds()

        return {
            "login_time": (
                self.login_time.strftime("%Y-%m-%d %H:%M:%S")
                if self.login_time
                else None
            ),
            "session_duration_seconds": round(duration, 1) if duration else None,
            "session_duration_human": self._format_duration(duration),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }

    def _save_session(self, event, duration=None):
        """Persist a session event to the sessions JSON file."""
        try:
            sessions = []
            if os.path.exists(SESSIONS_FILE):
                with open(SESSIONS_FILE, "r", encoding="utf-8") as f:
                    try:
                        sessions = json.load(f)
                    except json.JSONDecodeError:
                        sessions = []

            entry = {
                "event": event,
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            if duration is not None:
                entry["duration_seconds"] = round(duration, 1)
                entry["duration_human"] = self._format_duration(duration)

            sessions.append(entry)

            with open(SESSIONS_FILE, "w", encoding="utf-8") as f:
                json.dump(sessions, f, indent=2)

        except Exception as e:
            print(f"[LoginTracker] Error saving session: {e}")

    @staticmethod
    def _format_duration(seconds):
        """Format seconds into a human-readable duration string."""
        if seconds is None:
            return "N/A"
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours}h {minutes}m {secs}s"
