# AI Monitoring Agent

A desktop employee/activity monitoring system with a Python tracking **Agent**, a **FastAPI + SQLite** backend, and a REST API ready to power a dashboard frontend.

The agent runs on a user's machine, collects activity data (active window, app usage, idle time, mouse activity, screenshots, system info, login/logout) and syncs it to the backend over HTTP. The backend stores everything in SQLite and exposes clean REST endpoints to view and aggregate the data.

---

## Features

- **Active Window Tracking** — captures the currently focused window and process
- **Website Tracking** — detects the active browser tab/title
- **App Usage Tracking** — accumulates time spent per application
- **Login / Logout Time** — records session start, end, and duration
- **Idle Detection** — flags inactivity beyond a configurable threshold
- **Mouse Activity** — clicks (left/right/middle), scroll events, distance moved
- **System Information** — OS, CPU, RAM, disk, IP, hostname, boot time
- **Periodic Screenshots** — captured at a configurable interval
- **Offline-Safe Sync** — data is stored locally and resent automatically when the API is reachable

---

## Tech Stack

| Layer    | Technology                          |
|----------|-------------------------------------|
| Agent    | Python, `psutil`, `Pillow`, `pynput`, `requests` |
| Backend  | Python, FastAPI, Uvicorn, SQLite    |
| Deploy   | Docker, Docker Compose              |

---

## Project Structure

```
AI Agent Model/
├── Agent/                      # Desktop monitoring agent
│   ├── collectors/             # Data collectors
│   │   ├── active_window.py    # Active window + browser tab detection
│   │   ├── app_tracker.py      # Per-app usage timing
│   │   ├── idle_detector.py    # Idle time detection
│   │   ├── login_tracker.py    # Login/logout sessions
│   │   ├── mouse_tracker.py    # Mouse clicks/scroll/distance
│   │   ├── screenshot.py       # Screenshot capture
│   │   └── system_info.py      # System hardware/OS info
│   ├── services/
│   │   └── api_sender.py       # Offline-safe API sync
│   ├── data/                   # Local JSON logs (offline buffer)
│   ├── config.py               # Intervals, paths, API URL
│   ├── main.py                 # Agent entry point (event loop)
│   └── requirements.txt
│
├── Backend/                    # FastAPI REST API
│   ├── main.py                 # App entry point (Uvicorn)
│   ├── routes.py               # API endpoints
│   ├── models.py               # Pydantic schemas
│   ├── database.py             # SQLite setup + queries
│   ├── Dockerfile
│   └── requirements.txt
│
└── docker-compose.yml          # Runs the backend service
```

---

## Getting Started

### Prerequisites

- Python 3.10+
- (Optional) Docker & Docker Compose

### 1. Run the Backend

```bash
cd Backend
pip install -r requirements.txt
python main.py
```

The API will start on **http://localhost:8000**
Interactive API docs: **http://localhost:8000/docs**

### 2. Run the Agent

In a separate terminal:

```bash
cd Agent
pip install -r requirements.txt
python main.py
```

The agent starts monitoring immediately and syncs to the backend. Press `Ctrl+C` to stop — it records logout and flushes any pending data.

---

## Running with Docker

The backend can be run in a container using Docker Compose:

```bash
docker-compose up --build
```

This starts the backend on port `8000` with a persistent volume (`backend_data`) for the SQLite database. The agent is run directly on the host machine (it requires desktop access).

---

## Configuration

Agent settings live in `Agent/config.py`:

| Setting               | Default                              | Description                          |
|-----------------------|--------------------------------------|--------------------------------------|
| `API_URL`             | `http://localhost:8000/api/activity` | Backend endpoint to sync to          |
| `POLL_INTERVAL`       | `5` s                                | Active window polling frequency      |
| `SCREENSHOT_INTERVAL` | `300` s                              | Screenshot capture interval          |
| `API_SEND_INTERVAL`   | `60` s                               | How often data is batched and sent   |
| `IDLE_THRESHOLD`      | `120` s                              | Inactivity time before "idle"        |

The backend database path can be overridden with the `DB_PATH` environment variable.

---

## API Endpoints

Base URL: `http://localhost:8000`

| Method | Endpoint                  | Description                              |
|--------|---------------------------|------------------------------------------|
| POST   | `/api/activity`           | Receive a batch of records from the agent |
| GET    | `/api/activities`         | Activity logs (paginated, filterable)     |
| GET    | `/api/app-usage`          | App usage summary                         |
| GET    | `/api/sessions`           | Login/logout session history              |
| GET    | `/api/system-info`        | Latest system information                 |
| GET    | `/api/mouse-stats`        | Mouse activity history                    |
| GET    | `/api/screenshots`        | Screenshot records                        |
| GET    | `/api/dashboard-stats`    | Aggregated stats for a dashboard overview |

---

## How It Works

1. The **Agent** runs a continuous event loop, polling collectors on their own intervals.
2. Records are written to a local JSON buffer (`Agent/data/`) so nothing is lost if the network or backend is down.
3. On each sync cycle, the buffer is POSTed to `/api/activity`. On success it is cleared; on failure it is kept for the next attempt.
4. The **Backend** parses each record by type and stores it in the appropriate SQLite table.
5. GET endpoints serve stored and aggregated data, ready to be consumed by a dashboard frontend.

---

## License

This project is provided as-is for internal/educational use.
