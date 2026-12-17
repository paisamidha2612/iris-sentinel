import psutil
import time


class NetworkMonitor:

    def __init__(self):
        self.previous = psutil.net_io_counters()
        self.previous_time = time.time()

    def get_network_info(self):

        current = psutil.net_io_counters()
        current_time = time.time()

        elapsed = current_time - self.previous_time

        if elapsed <= 0:
            elapsed = 1

        download_speed = (
            current.bytes_recv - self.previous.bytes_recv
        ) / elapsed

        upload_speed = (
            current.bytes_sent - self.previous.bytes_sent
        ) / elapsed

        self.previous = current
        self.previous_time = current_time

        return {
            "download_speed": download_speed,
            "upload_speed": upload_speed,
            "bytes_received": current.bytes_recv,
            "bytes_sent": current.bytes_sent,
            "packets_received": current.packets_recv,
            "packets_sent": current.packets_sent
        }
