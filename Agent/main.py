"""
AI Monitoring Agent — Main Orchestrator
Coordinates all collectors and services in a single event loop.

Usage:
    python main.py

Features:
    - Active Window Tracking
    - Website Tracking (browser tab detection)
    - App Usage Tracking (per-app time)
    - Login/Logout Time
    - Idle Time Detection
    - Mouse Activity (clicks, distance, scroll)
    - System Information
    - Periodic Screenshots
    - Offline-safe API sync
"""

import sys
import time
import signal
import logging

# ─── Setup Logging ───────────────────────────────────────────
from config import (
    POLL_INTERVAL,
    SCREENSHOT_INTERVAL,
    API_SEND_INTERVAL,
    IDLE_THRESHOLD,
    LOG_LEVEL,
    LOG_FORMAT,
    LOG_DATE_FORMAT,
)

logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format=LOG_FORMAT,
    datefmt=LOG_DATE_FORMAT,
)
logger = logging.getLogger("AgentMonitor")

# ─── Import Collectors ───────────────────────────────────────
from collectors.active_window import get_active_window_info
from collectors.screenshot import capture_screenshot
from collectors.system_info import get_system_info
from collectors.idle_detector import get_idle_info
from collectors.mouse_tracker import MouseTracker
from collectors.app_tracker import AppTracker
from collectors.login_tracker import LoginTracker

# ─── Import Services ─────────────────────────────────────────
from services.api_sender import APISender


def print_banner():
    """Print the startup banner."""
    banner = """
    ==================================================
    |          AI MONITORING AGENT  v1.0              |
    |------------------------------------------------|
    |  [+] Active Window Tracking                    |
    |  [+] Website Tracking                          |
    |  [+] App Usage Tracking                        |
    |  [+] Login/Logout Time                         |
    |  [+] Idle Time Detection                       |
    |  [+] Mouse Activity                            |
    |  [+] System Information                        |
    ==================================================
    """
    print(banner)


def main():
    """Main entry point — runs the monitoring loop."""
    print_banner()

    # ── Initialize Components ────────────────────────────────
    mouse_tracker = MouseTracker()
    app_tracker = AppTracker()
    login_tracker = LoginTracker()
    api_sender = APISender()

    # ── Record Login ─────────────────────────────────────────
    login_info = login_tracker.record_login()
    logger.info(f"[OK] Login recorded at: {login_info['time']}")

    # ── Collect System Info (once at startup) ────────────────
    sys_info = get_system_info()
    logger.info(
        f"[SYS] System: {sys_info.get('os', 'N/A')} | "
        f"CPU: {sys_info.get('cpu_logical_cores', '?')} cores | "
        f"RAM: {sys_info.get('ram_total_gb', '?')} GB | "
        f"User: {sys_info.get('username', '?')}"
    )
    api_sender.save_local({"type": "system_info", "data": sys_info})

    # ── Start Mouse Tracker ──────────────────────────────────
    mouse_tracker.start()
    logger.info("[MOUSE] Mouse tracker started")

    # ── Graceful Shutdown Handler ────────────────────────────
    running = True

    def shutdown(signum=None, frame=None):
        nonlocal running
        if not running:
            return  # Prevent double shutdown
        running = False
        logger.info("\n[STOP] Shutdown signal received...")

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    # ── Timing Trackers ──────────────────────────────────────
    last_poll = 0
    last_screenshot = 0
    last_api_send = 0
    poll_count = 0

    logger.info(
        f"[TIMER] Intervals -> Poll: {POLL_INTERVAL}s | "
        f"Screenshot: {SCREENSHOT_INTERVAL}s | "
        f"API sync: {API_SEND_INTERVAL}s | "
        f"Idle threshold: {IDLE_THRESHOLD}s"
    )
    logger.info("-" * 60)
    logger.info("Monitoring started. Press Ctrl+C to stop.")
    logger.info("-" * 60)

    # ═════════════════════════════════════════════════════════
    #  MAIN MONITORING LOOP
    # ═════════════════════════════════════════════════════════
    try:
        while running:
            now = time.time()

            # ── Poll Active Window (every POLL_INTERVAL) ─────
            if now - last_poll >= POLL_INTERVAL:
                last_poll = now
                poll_count += 1

                # Get active window info
                window_info = get_active_window_info()
                if window_info:
                    # Update app usage tracker
                    app_tracker.update(
                        window_info.get("process_name", "unknown")
                    )

                    # Get idle status
                    idle_info = get_idle_info(IDLE_THRESHOLD)

                    # Get mouse stats
                    mouse_stats = mouse_tracker.get_stats()

                    # Build activity record
                    activity = {
                        "type": "activity_poll",
                        "poll_number": poll_count,
                        "window": window_info,
                        "idle": idle_info,
                        "mouse": mouse_stats,
                        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                    }

                    # Save locally
                    api_sender.save_local(activity)

                    # ── Console Output ───────────────────────
                    status = (
                        "[IDLE]" if idle_info["is_idle"] else "[ACTIVE]"
                    )
                    app_name = window_info.get("process_name", "unknown")
                    title = window_info.get("window_title", "")
                    # Truncate long titles for console
                    if len(title) > 50:
                        title = title[:47] + "..."

                    logger.info(
                        f"{status} | {app_name:<20s} | {title}"
                    )

                    # Log website if browser detected
                    if (
                        window_info.get("is_browser")
                        and window_info.get("website_title")
                    ):
                        site = window_info["website_title"]
                        if len(site) > 60:
                            site = site[:57] + "..."
                        logger.info(f"         [WEB] Website: {site}")

                    # Log idle duration if getting close to threshold
                    idle_secs = idle_info["idle_seconds"]
                    if idle_secs > IDLE_THRESHOLD * 0.5:
                        logger.info(
                            f"         [ZZZ] Idle: {idle_secs:.0f}s "
                            f"/ {IDLE_THRESHOLD}s threshold"
                        )

            # ── Screenshot (every SCREENSHOT_INTERVAL) ───────
            if now - last_screenshot >= SCREENSHOT_INTERVAL:
                last_screenshot = now
                screenshot_result = capture_screenshot()
                if screenshot_result["success"]:
                    logger.info(
                        f"[SNAP] Screenshot saved: {screenshot_result['filename']}"
                    )
                    api_sender.save_local({
                        "type": "screenshot",
                        "data": {
                            "filename": screenshot_result["filename"],
                            "timestamp": screenshot_result["timestamp"],
                        },
                    })
                else:
                    logger.warning(
                        f"[SNAP] Screenshot failed: "
                        f"{screenshot_result.get('error', 'unknown')}"
                    )

            # ── API Sync (every API_SEND_INTERVAL) ───────────
            if now - last_api_send >= API_SEND_INTERVAL:
                last_api_send = now

                # Save app usage summary before sending
                app_usage = app_tracker.get_usage_summary()
                api_sender.save_local({
                    "type": "app_usage_summary",
                    "data": app_usage,
                })

                # Save current session info
                session_info = login_tracker.get_session_info()
                api_sender.save_local({
                    "type": "session_info",
                    "data": session_info,
                })

                # Attempt API send
                send_result = api_sender.send_to_api()
                status = send_result.get("status", "unknown")

                if status == "sent":
                    logger.info(
                        f"[SYNC] Synced {send_result['records_sent']} "
                        f"records to API"
                    )
                elif status == "offline":
                    pending = send_result.get("pending_records", 0)
                    logger.info(
                        f"[LOCAL] API offline - {pending} records saved locally"
                    )
                elif status == "no_data":
                    pass  # Nothing to send, stay quiet
                else:
                    logger.warning(f"[SYNC] API status: {status}")

            # Sleep briefly to avoid busy-waiting
            time.sleep(0.5)

    except Exception as e:
        logger.error(f"[ERROR] Unexpected error: {e}", exc_info=True)

    # ═════════════════════════════════════════════════════════
    #  SHUTDOWN & CLEANUP
    # ═════════════════════════════════════════════════════════
    finally:
        logger.info("-" * 60)
        logger.info("Shutting down...")

        # Stop mouse tracker
        mouse_tracker.stop()
        logger.info("[MOUSE] Mouse tracker stopped")

        # Save final mouse stats
        final_mouse = mouse_tracker.get_stats()
        api_sender.save_local({"type": "final_mouse_stats", "data": final_mouse})
        logger.info(
            f"[MOUSE] Total clicks: {final_mouse['total_clicks']} | "
            f"Distance: {final_mouse['distance_pixels']:.0f}px | "
            f"Scrolls: {final_mouse['scroll_events']}"
        )

        # Save final app usage
        final_usage = app_tracker.get_usage_summary()
        api_sender.save_local({"type": "final_app_usage", "data": final_usage})

        # Print top apps
        app_data = final_usage.get("app_usage", {})
        if app_data:
            logger.info("[STATS] Top apps this session:")
            sorted_apps = sorted(
                app_data.items(), key=lambda x: x[1], reverse=True
            )
            for app, secs in sorted_apps[:5]:
                mins = int(secs // 60)
                remaining_secs = int(secs % 60)
                logger.info(f"     {app:<25s}  {mins}m {remaining_secs}s")

        # Record logout
        logout_info = login_tracker.record_logout()
        logger.info(f"[LOGOUT] Logout recorded at: {logout_info['time']}")
        if logout_info.get("duration_seconds"):
            logger.info(
                f"[TIME] Session duration: {logout_info['duration_human']}"
            )

        # Final API sync attempt
        send_result = api_sender.send_to_api()
        if send_result.get("status") == "sent":
            logger.info(
                f"[SYNC] Final sync: {send_result['records_sent']} records sent"
            )
        else:
            pending = send_result.get("pending_records", 0)
            if pending:
                logger.info(
                    f"[LOCAL] {pending} records saved locally (API offline)"
                )

        logger.info("-" * 60)
        logger.info("=" * 42)
        logger.info("   Agent stopped. Goodbye!")
        logger.info("=" * 42)


if __name__ == "__main__":
    main()
