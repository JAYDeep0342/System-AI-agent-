"""
Active Window Tracker
Tracks the currently focused window and detects browser/website activity.
Uses Windows ctypes API — no pywin32 dependency needed.
"""

import time
import ctypes
import ctypes.wintypes
import psutil


# Browser process names for website detection
BROWSER_PROCESSES = {
    "chrome.exe", "msedge.exe", "firefox.exe", "brave.exe",
    "opera.exe", "vivaldi.exe", "iexplore.exe"
}

# Separator patterns browsers use between page title and browser name
BROWSER_TITLE_SEPARATORS = [
    " - Google Chrome",
    " - Microsoft​ Edge",
    " - Mozilla Firefox",
    " — Mozilla Firefox",
    " - Brave",
    " - Opera",
    " - Vivaldi",
    " - Internet Explorer",
]


def get_active_window_info():
    """
    Get information about the currently active/foreground window.

    Returns:
        dict with keys: window_title, process_name, is_browser,
                        website_title, timestamp
        None if no window is focused.
    """
    try:
        # Get foreground window handle
        hwnd = ctypes.windll.user32.GetForegroundWindow()
        if not hwnd:
            return None

        # Get window title
        length = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
        if length == 0:
            return None
        title_buffer = ctypes.create_unicode_buffer(length + 1)
        ctypes.windll.user32.GetWindowTextW(hwnd, title_buffer, length + 1)
        window_title = title_buffer.value

        if not window_title:
            return None

        # Get process ID from window handle
        pid = ctypes.wintypes.DWORD()
        ctypes.windll.user32.GetWindowThreadProcessId(
            hwnd, ctypes.byref(pid)
        )

        # Get process name via psutil
        process_name = "unknown"
        try:
            process = psutil.Process(pid.value)
            process_name = process.name()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

        # Detect browser & extract website title
        is_browser = process_name.lower() in BROWSER_PROCESSES
        website_title = ""
        if is_browser:
            website_title = _extract_website_title(window_title)

        return {
            "window_title": window_title,
            "process_name": process_name,
            "is_browser": is_browser,
            "website_title": website_title,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }

    except Exception as e:
        return {
            "window_title": "error",
            "process_name": "error",
            "is_browser": False,
            "website_title": "",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "error": str(e),
        }


def _extract_website_title(window_title):
    """Extract the website/page title from a browser window title."""
    for separator in BROWSER_TITLE_SEPARATORS:
        if separator in window_title:
            return window_title.split(separator)[0].strip()
    # Fallback: return full title
    return window_title
