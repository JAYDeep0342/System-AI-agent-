"""
System Information Collector
Gathers OS, CPU, RAM, disk, network, and boot time information.
"""

import os
import time
import platform
import socket
from datetime import datetime
import psutil


def get_system_info():
    """
    Collect comprehensive system information.

    Returns:
        dict with OS, CPU, RAM, disk, network, and boot time details.
    """
    try:
        # ── CPU ──────────────────────────────────
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_count_logical = psutil.cpu_count(logical=True)
        cpu_count_physical = psutil.cpu_count(logical=False)

        # ── Memory ───────────────────────────────
        memory = psutil.virtual_memory()

        # ── Disk ─────────────────────────────────
        disk = psutil.disk_usage("C:\\")

        # ── Network / Host ───────────────────────
        hostname = socket.gethostname()
        try:
            ip_address = socket.gethostbyname(hostname)
        except socket.gaierror:
            ip_address = "unknown"

        # ── User ─────────────────────────────────
        try:
            username = os.getlogin()
        except OSError:
            username = os.environ.get("USERNAME", "unknown")

        # ── Boot time ────────────────────────────
        boot_time = datetime.fromtimestamp(psutil.boot_time())

        return {
            "os": f"{platform.system()} {platform.release()}",
            "os_version": platform.version(),
            "architecture": platform.machine(),
            "hostname": hostname,
            "username": username,
            "cpu_physical_cores": cpu_count_physical,
            "cpu_logical_cores": cpu_count_logical,
            "cpu_percent": cpu_percent,
            "ram_total_gb": round(memory.total / (1024 ** 3), 2),
            "ram_used_gb": round(memory.used / (1024 ** 3), 2),
            "ram_available_gb": round(memory.available / (1024 ** 3), 2),
            "ram_percent": memory.percent,
            "disk_total_gb": round(disk.total / (1024 ** 3), 2),
            "disk_used_gb": round(disk.used / (1024 ** 3), 2),
            "disk_free_gb": round(disk.free / (1024 ** 3), 2),
            "disk_percent": disk.percent,
            "ip_address": ip_address,
            "boot_time": boot_time.strftime("%Y-%m-%d %H:%M:%S"),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }

    except Exception as e:
        return {
            "error": str(e),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
