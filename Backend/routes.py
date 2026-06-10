"""
API Routes
All REST API endpoint handlers for the FastAPI backend.
"""

from fastapi import APIRouter, Query
from typing import Optional

from models import ActivityBatch, APIResponse
import database as db

router = APIRouter(prefix="/api")


# ─────────────────────────────────────────────────────────────
#  POST — Receive data from Agent
# ─────────────────────────────────────────────────────────────

@router.post("/activity", response_model=APIResponse)
async def receive_activity(batch: ActivityBatch):
    """
    Receive a batch of activity records from the monitoring agent.
    Parses each record by type and inserts into the appropriate table.
    """
    inserted = 0

    for record in batch.activities:
        record_type = record.get("type", "")

        try:
            if record_type == "activity_poll":
                db.insert_activity_log(record)
                inserted += 1

            elif record_type in ("app_usage_summary", "final_app_usage"):
                data = record.get("data", {})
                if data:
                    db.insert_app_usage(data)
                    inserted += 1

            elif record_type == "session_info":
                data = record.get("data", {})
                if data and data.get("login_time"):
                    db.insert_session(data)
                    inserted += 1

            elif record_type == "system_info":
                data = record.get("data", {})
                if data:
                    db.insert_system_info(data)
                    inserted += 1

            elif record_type in ("final_mouse_stats",):
                data = record.get("data", {})
                if data:
                    db.insert_mouse_stats(data)
                    inserted += 1

            elif record_type == "screenshot":
                data = record.get("data", {})
                if data and data.get("filename"):
                    db.insert_screenshot(data)
                    inserted += 1

        except Exception as e:
            print(f"[Routes] Error processing {record_type}: {e}")
            continue

    return APIResponse(
        success=True,
        message=f"Processed {inserted} records from batch of {len(batch.activities)}",
        count=inserted,
    )


# ─────────────────────────────────────────────────────────────
#  GET — Serve data to React Frontend
# ─────────────────────────────────────────────────────────────

@router.get("/activities")
async def get_activities(
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    process_name: Optional[str] = Query(None),
):
    """Get activity logs with pagination and optional process filter."""
    activities, total = db.get_activities(limit, offset, process_name)
    return APIResponse(
        success=True,
        message="Activity logs retrieved",
        data=activities,
        count=total,
    )


@router.get("/app-usage")
async def get_app_usage(
    limit: int = Query(20, ge=1, le=100),
):
    """Get app usage summary sorted by duration."""
    usage = db.get_app_usage(limit)
    return APIResponse(
        success=True,
        message="App usage retrieved",
        data=usage,
        count=len(usage),
    )


@router.get("/sessions")
async def get_sessions(
    limit: int = Query(50, ge=1, le=200),
):
    """Get login/logout session history."""
    sessions = db.get_sessions(limit)
    return APIResponse(
        success=True,
        message="Sessions retrieved",
        data=sessions,
        count=len(sessions),
    )


@router.get("/system-info")
async def get_system_info():
    """Get the latest system information snapshot."""
    info = db.get_latest_system_info()
    return APIResponse(
        success=True,
        message="System info retrieved",
        data=info,
    )


@router.get("/mouse-stats")
async def get_mouse_stats(
    limit: int = Query(50, ge=1, le=200),
):
    """Get mouse activity stats history."""
    stats = db.get_mouse_stats(limit)
    return APIResponse(
        success=True,
        message="Mouse stats retrieved",
        data=stats,
        count=len(stats),
    )


@router.get("/screenshots")
async def get_screenshots(
    limit: int = Query(50, ge=1, le=200),
):
    """Get screenshot records."""
    screenshots = db.get_screenshots(limit)
    return APIResponse(
        success=True,
        message="Screenshots retrieved",
        data=screenshots,
        count=len(screenshots),
    )


@router.get("/dashboard-stats")
async def get_dashboard_stats():
    """
    Get aggregated dashboard statistics.
    Single endpoint for all overview cards in the React dashboard.
    """
    stats = db.get_dashboard_stats()
    return APIResponse(
        success=True,
        message="Dashboard stats retrieved",
        data=stats,
    )
