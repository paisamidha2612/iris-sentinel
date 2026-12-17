import psutil
import platform
import time
from datetime import datetime


class SystemMonitor:

    def __init__(self):
        self.boot_time = psutil.boot_time()

    def get_cpu_info(self):
        return {
            "usage": psutil.cpu_percent(interval=None),
            "cores": psutil.cpu_count(logical=True),
            "frequency": psutil.cpu_freq().current if psutil.cpu_freq() else 0
        }

    def get_memory_info(self):
        memory = psutil.virtual_memory()

        return {
            "total": memory.total,
            "used": memory.used,
            "available": memory.available,
            "percent": memory.percent
        }

    def get_disk_info(self):
        disk = psutil.disk_usage("/")

        return {
            "total": disk.total,
            "used": disk.used,
            "free": disk.free,
            "percent": disk.percent
        }

    def get_system_info(self):
        return {
            "hostname": platform.node(),
            "system": platform.system(),
            "release": platform.release(),
            "architecture": platform.machine(),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    def get_uptime(self):
        return time.time() - self.boot_time

    def get_processes(self):
        processes = []

        for process in psutil.process_iter(
            ["pid", "name", "cpu_percent", "memory_percent"]
        ):
            try:
                processes.append(process.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        return sorted(
            processes,
            key=lambda p: p["memory_percent"] or 0,
            reverse=True
        )[:10]

    def get_all_metrics(self):
        return {
            "cpu": self.get_cpu_info(),
            "memory": self.get_memory_info(),
            "disk": self.get_disk_info(),
            "system": self.get_system_info(),
            "uptime": self.get_uptime(),
            "processes": self.get_processes()
        }
