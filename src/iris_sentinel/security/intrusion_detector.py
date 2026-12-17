from collections import defaultdict
import time


class IntrusionDetector:

    def __init__(self):
        self.connection_attempts = defaultdict(list)
        self.active_attempts = set()

        self.threshold = 5
        self.time_window = 60

    def analyze_connections(self, connections):

        alerts = []
        current_attempts = set()
        now = time.time()

        for connection in connections:

            if connection["status"] != "SYN_SENT":
                continue

            remote_ip = connection["remote_ip"]

            if remote_ip in ("N/A", "127.0.0.1", "::1"):
                continue

            key = (
                remote_ip,
                connection["remote_port"],
                connection["local_port"],
                connection["pid"]
            )

            current_attempts.add(key)

            if key not in self.active_attempts:
                self.connection_attempts[remote_ip].append(now)

        self.active_attempts = current_attempts

        for remote_ip, timestamps in self.connection_attempts.items():

            recent = [
                timestamp for timestamp in timestamps
                if now - timestamp <= self.time_window
            ]

            self.connection_attempts[remote_ip] = recent

            if len(recent) >= self.threshold:
                alerts.append({
                    "type": "REPEATED CONNECTION ATTEMPTS",
                    "remote_ip": remote_ip,
                    "count": len(recent),
                    "severity": self.classify_severity(len(recent)),
                    "description": (
                        f"{len(recent)} distinct connection attempts "
                        f"observed within {self.time_window} seconds"
                    )
                })

        return alerts

    def classify_severity(self, attempt_count):

        if attempt_count >= 10:
            return "HIGH"

        elif attempt_count >= 5:
            return "MEDIUM"

        elif attempt_count >= 3:
            return "LOW"

        else:
            return "INFO"
