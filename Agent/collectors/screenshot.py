"""
Screenshot Capture
Captures full-screen screenshots and saves them with timestamps.
"""

import os
import time
from PIL import ImageGrab

# Import path from config (resolved at runtime from Agent/)
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import SCREENSHOT_DIR


def capture_screenshot():
    """
    Capture a full-screen screenshot and save it to the screenshots directory.

    Returns:
        dict with filepath, filename, timestamp, and success status.
    """
    try:
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{timestamp}.png"
        filepath = os.path.join(SCREENSHOT_DIR, filename)

        # Capture the entire screen
        screenshot = ImageGrab.grab()
        screenshot.save(filepath, "PNG")
        screenshot.close()

        return {
            "filepath": filepath,
            "filename": filename,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "success": True,
        }

    except Exception as e:
        return {
            "filepath": "",
            "filename": "",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "success": False,
            "error": str(e),
        }
