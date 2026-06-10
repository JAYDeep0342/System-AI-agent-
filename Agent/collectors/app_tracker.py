"""
App Usage Tracker
Tracks how long each application is used during a session.
Accumulates foreground time per process name.
"""

import time
import threading


class AppTracker:
    """Tracks per-application foreground usage time."""

    def __init__(self):
        self._lock = threading.Lock()
        self._app_usage = {}        # {process_name: total_seconds}
        self._current_app = None
        self._last_switch_time = None

    def update(self, process_name):
        """
        Call this every poll cycle with the current foreground process name.
        Accumulates time for the previously active app.
        """
        now = time.time()

        with self._lock:
            # Accumulate time for the previous app
            if self._current_app and self._last_switch_time:
                elapsed = now - self._last_switch_time
                self._app_usage[self._current_app] = (
                    self._app_usage.get(self._current_app, 0) + elapsed
                )

            self._current_app = process_name
            self._last_switch_time = now

    def get_usage_summary(self):
        """
        Get app usage summary including ongoing current app time.

        Returns:
            dict with 'app_usage' mapping and 'timestamp'.
        """
        now = time.time()

        with self._lock:
            result = {}
            for app, seconds in self._app_usage.items():
                result[app] = round(seconds, 1)

            # Include current app's ongoing time
            if self._current_app and self._last_switch_time:
                elapsed = now - self._last_switch_time
                result[self._current_app] = round(
                    result.get(self._current_app, 0) + elapsed, 1
                )

            return {
                "app_usage": result,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            }

    def reset(self):
        """Reset all tracking data."""
        with self._lock:
            self._app_usage = {}
            self._current_app = None
            self._last_switch_time = None
