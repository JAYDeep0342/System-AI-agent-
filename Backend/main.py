"""
AI Monitoring Agent — FastAPI Backend
REST API server that receives data from the agent and serves it to the React frontend.

Usage:
    python main.py

Server runs on: http://localhost:8000
API docs at:    http://localhost:8000/docs
"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes import router
import database as db

# ─── Create FastAPI App ──────────────────────────────────────
app = FastAPI(
    title="AI Monitoring Agent API",
    description="REST API for the AI Monitoring Agent. Receives activity data from the desktop agent and serves it to the React frontend.",
    version="1.0.0",
)

# ─── CORS Middleware (allows React frontend to call the API) ─
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, set this to your React app's URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Include API Routes ─────────────────────────────────────
app.include_router(router)


# ─── Root Endpoint ───────────────────────────────────────────
@app.get("/")
async def root():
    return {
        "message": "AI Monitoring Agent API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "POST /api/activity": "Receive data from agent",
            "GET /api/activities": "Get activity logs",
            "GET /api/app-usage": "Get app usage summary",
            "GET /api/sessions": "Get session history",
            "GET /api/system-info": "Get system information",
            "GET /api/mouse-stats": "Get mouse activity stats",
            "GET /api/screenshots": "Get screenshot records",
            "GET /api/dashboard-stats": "Get aggregated dashboard stats",
        },
    }


# ─── Startup Event ───────────────────────────────────────────
@app.on_event("startup")
async def startup():
    """Initialize the database on server startup."""
    db.init_db()
    print("=" * 50)
    print("  AI Monitoring Agent — Backend API")
    print("  Server running on http://localhost:8000")
    print("  API docs at http://localhost:8000/docs")
    print("=" * 50)


# ─── Run Server ──────────────────────────────────────────────
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
