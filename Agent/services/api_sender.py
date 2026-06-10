"""
API Sender Service
Saves activity data locally and sends it to the backend API.
Handles offline scenarios — data is preserved locally until the API is reachable.
"""

import os
import json
import time
import threading
import requests

# Import paths from config
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import API_URL, API_TIMEOUT, ACTIVITY_LOG_FILE


class APISender:
    """Manages local data storage and API communication."""

    def __init__(self):
        self._lock = threading.Lock()

    def save_local(self, data):
        """
        Append an activity record to the local JSON log file.

        Args:
            data: dict to save (any activity record).
        """
        try:
            with self._lock:
                existing = []
                if os.path.exists(ACTIVITY_LOG_FILE):
                    with open(ACTIVITY_LOG_FILE, "r", encoding="utf-8") as f:
                        try:
                            existing = json.load(f)
                        except json.JSONDecodeError:
                            existing = []

                existing.append(data)

                with open(ACTIVITY_LOG_FILE, "w", encoding="utf-8") as f:
                    json.dump(existing, f, indent=2)

        except Exception as e:
            print(f"[APISender] Error saving locally: {e}")

    def send_to_api(self):
        """
        Send all locally stored activity data to the backend API.
        Clears local data on success. Preserves data on failure (offline-safe).

        Returns:
            dict with status, records_sent/pending_records, and message.
        """
        try:
            with self._lock:
                # Read local data
                if not os.path.exists(ACTIVITY_LOG_FILE):
                    return {"status": "no_data"}

                with open(ACTIVITY_LOG_FILE, "r", encoding="utf-8") as f:
                    try:
                        data = json.load(f)
                    except json.JSONDecodeError:
                        return {"status": "invalid_data"}

                if not data:
                    return {"status": "no_data"}

                # Attempt to send
                try:
                    response = requests.post(
                        API_URL,
                        json={"activities": data},
                        timeout=API_TIMEOUT,
                        headers={"Content-Type": "application/json"},
                    )

                    if response.status_code in (200, 201):
                        # Clear local data after successful send
                        with open(ACTIVITY_LOG_FILE, "w", encoding="utf-8") as f:
                            json.dump([], f)
                        return {
                            "status": "sent",
                            "records_sent": len(data),
                            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                        }
                    else:
                        return {
                            "status": "api_error",
                            "status_code": response.status_code,
                            "message": response.text[:200],
                            "pending_records": len(data),
                        }

                except requests.exceptions.ConnectionError:
                    return {
                        "status": "offline",
                        "message": "API server unreachable. Data saved locally.",
                        "pending_records": len(data),
                    }
                except requests.exceptions.Timeout:
                    return {
                        "status": "timeout",
                        "message": "API request timed out. Data saved locally.",
                        "pending_records": len(data),
                    }

        except Exception as e:
            return {"status": "error", "message": str(e)}
