"""
Idle Time Detector
Detects user inactivity using Windows GetLastInputInfo API.
Works by checking time since last mouse/keyboard input.
"""

import time
import ctypes
import ctypes.wintypes


class LASTINPUTINFO(ctypes.Structure):
    """Windows LASTINPUTINFO structure."""
    _fields_ = [
        ("cbSize", ctypes.c_uint),
        ("dwTime", ctypes.c_uint),
    ]


def get_idle_duration():
    """
    Get the number of seconds since the last user input event
    (mouse movement, click, or keyboard press).

    Returns:
        float: Idle duration in seconds.
    """
    lii = LASTINPUTINFO()
    lii.cbSize = ctypes.sizeof(LASTINPUTINFO)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii))

    # GetTickCount returns milliseconds since system start
    current_tick = ctypes.windll.kernel32.GetTickCount()
    idle_millis = current_tick - lii.dwTime
    return idle_millis / 1000.0


def get_idle_info(threshold=120):
    """
    Get idle status information.

    Args:
        threshold: Seconds of inactivity to consider "idle".

    Returns:
        dict with idle_seconds, is_idle, threshold, and timestamp.
    """
    idle_seconds = get_idle_duration()
    return {
        "idle_seconds": round(idle_seconds, 1),
        "is_idle": idle_seconds >= threshold,
        "threshold": threshold,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
