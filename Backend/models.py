"""
Pydantic Models
Request/response schemas for the FastAPI backend.
"""

from pydantic import BaseModel
from typing import List, Dict, Optional, Any


# ─── Request Models (from Agent) ──────────────────────────────

class ActivityBatch(BaseModel):
    """Batch of activity records sent by the agent."""
    activities: List[Dict[str, Any]]


# ─── Response Models (for React Frontend) ────────────────────

class ActivityLog(BaseModel):
    """Single activity log entry."""
    id: int
    window_title: str
    process_name: str
    is_browser: bool
    website_title: Optional[str] = ""
    idle_seconds: float
    is_idle: bool
    timestamp: str


class AppUsageItem(BaseModel):
    """Single app usage record."""
    id: int
    app_name: str
    duration_seconds: float
    timestamp: str


class SessionRecord(BaseModel):
    """Login/logout session record."""
    id: int
    event: str
    event_time: str
    duration_seconds: Optional[float] = None
    duration_human: Optional[str] = None
    timestamp: str


class SystemInfoRecord(BaseModel):
    """System information snapshot."""
    id: int
    os_name: str
    os_version: str
    hostname: str
    username: str
    cpu_cores: int
    cpu_percent: float
    ram_total_gb: float
    ram_used_gb: float
    ram_percent: float
    disk_total_gb: float
    disk_used_gb: float
    disk_percent: float
    ip_address: str
    boot_time: str
    timestamp: str


class MouseStatsRecord(BaseModel):
    """Mouse activity stats record."""
    id: int
    left_clicks: int
    right_clicks: int
    middle_clicks: int
    total_clicks: int
    distance_pixels: float
    scroll_events: int
    timestamp: str


class ScreenshotRecord(BaseModel):
    """Screenshot metadata record."""
    id: int
    filename: str
    timestamp: str


class DashboardStats(BaseModel):
    """Aggregated stats for dashboard overview cards."""
    total_sessions: int
    total_activity_logs: int
    total_screenshots: int
    total_mouse_clicks: int
    total_mouse_distance: float
    total_apps_tracked: int
    latest_session: Optional[Dict[str, Any]] = None
    latest_system_info: Optional[Dict[str, Any]] = None
    top_apps: List[Dict[str, Any]]
    recent_activities: List[Dict[str, Any]]
    is_idle: Optional[bool] = None
    idle_seconds: Optional[float] = None


class APIResponse(BaseModel):
    """Standard API response wrapper."""
    success: bool
    message: str
    data: Optional[Any] = None
    count: Optional[int] = None
