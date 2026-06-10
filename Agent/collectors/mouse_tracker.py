"""
Mouse Activity Tracker
Tracks mouse clicks, movement distance, and position using pynput.
Runs a background listener thread.
"""

import math
import time
import threading
from pynput import mouse


class MouseTracker:
    """Tracks mouse clicks and movement in a background thread."""

    def __init__(self):
        self._lock = threading.Lock()
        self._clicks = {"left": 0, "right": 0, "middle": 0}
        self._distance = 0.0
        self._last_position = None
        self._current_position = (0, 0)
        self._scroll_count = 0
        self._listener = None
        self._running = False

    def start(self):
        """Start the mouse listener in a background thread."""
        if self._running:
            return
        self._running = True
        self._listener = mouse.Listener(
            on_move=self._on_move,
            on_click=self._on_click,
            on_scroll=self._on_scroll,
        )
        self._listener.daemon = True
        self._listener.start()

    def stop(self):
        """Stop the mouse listener."""
        self._running = False
        if self._listener:
            self._listener.stop()
            self._listener = None

    def _on_move(self, x, y):
        """Handle mouse movement — accumulate distance."""
        with self._lock:
            self._current_position = (x, y)
            if self._last_position is not None:
                dx = x - self._last_position[0]
                dy = y - self._last_position[1]
                self._distance += math.sqrt(dx * dx + dy * dy)
            self._last_position = (x, y)

    def _on_click(self, x, y, button, pressed):
        """Handle mouse clicks — count by button type."""
        if pressed:
            with self._lock:
                if button == mouse.Button.left:
                    self._clicks["left"] += 1
                elif button == mouse.Button.right:
                    self._clicks["right"] += 1
                elif button == mouse.Button.middle:
                    self._clicks["middle"] += 1

    def _on_scroll(self, x, y, dx, dy):
        """Handle mouse scroll events."""
        with self._lock:
            self._scroll_count += abs(dy)

    def get_stats(self):
        """
        Get current mouse activity statistics.

        Returns:
            dict with clicks, distance, position, scroll count, and timestamp.
        """
        with self._lock:
            return {
                "clicks": self._clicks.copy(),
                "total_clicks": sum(self._clicks.values()),
                "distance_pixels": round(self._distance, 1),
                "current_position": list(self._current_position),
                "scroll_events": self._scroll_count,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            }

    def reset_stats(self):
        """Reset all mouse activity counters (keeps listener running)."""
        with self._lock:
            self._clicks = {"left": 0, "right": 0, "middle": 0}
            self._distance = 0.0
            self._scroll_count = 0
