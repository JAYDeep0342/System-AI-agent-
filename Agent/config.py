"""
AI Monitoring Agent — Configuration
Central configuration for all agent settings.
"""

import os

# ─── Base Directory ───────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ─── API Configuration ────────────────────────────────────────
API_URL = "http://localhost:8000/api/activity"
API_TIMEOUT = 10  # seconds

# ─── Collection Intervals (seconds) ──────────────────────────
POLL_INTERVAL = 5            # Active window polling frequency
SCREENSHOT_INTERVAL = 300    # Screenshot capture (5 minutes)
API_SEND_INTERVAL = 60       # Batch send to API (1 minute)

# ─── Idle Detection ──────────────────────────────────────────
IDLE_THRESHOLD = 120  # Seconds of no input = idle (2 minutes)

# ─── Directories ─────────────────────────────────────────────
DATA_DIR = os.path.join(BASE_DIR, "data")
SCREENSHOT_DIR = os.path.join(BASE_DIR, "screenshots")

# Ensure directories exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

# ─── File Paths ──────────────────────────────────────────────
ACTIVITY_LOG_FILE = os.path.join(DATA_DIR, "activity_log.json")
SESSIONS_FILE = os.path.join(DATA_DIR, "sessions.json")

# ─── Logging ─────────────────────────────────────────────────
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s [%(levelname)s] %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
