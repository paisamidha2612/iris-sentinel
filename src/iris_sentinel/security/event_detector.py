from collections import defaultdict
from datetime import datetime
import logging


class EventDetector:

    def __init__(self):
        self.connection_history = defaultdict(list)
        self.seen_connections = set()
        self.seen_alerts = set()
        self.logger = logging.getLogger("iris_security")
        self.logger.setLevel(logging.INFO)

        if not self.logger.handlers:
            handler = logging.FileHandler("logs/security.log")
            handler.setFormatter(
                logging.Formatter(
                    "%(asctime)s | %(levelname)s | %(message)s"
                )
            )
            self.logger.addHandler(handler)

    def analyze_connections(self, connections):

        events = []

        for connection in connections:

            remote_ip = connection["remote_ip"]
            status = connection["status"]

            if remote_ip in ("N/A", "127.0.0.1", "::1"):
                continue

            if status == "ESTABLISHED":
                key = (
                    remote_ip,
                    connection.get("remote_port"),
                    connection.get("pid")
                )

                if key in self.seen_connections:
                    continue

                self.seen_connections.add(key)
                event = {
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "type": "ACTIVE CONNECTION",
                    "remote_ip": remote_ip,
                    "severity": "INFO",
                    "description": "Active network connection detected"
                }

                events.append(event)

        return events

    def log_events(self, events):

        for event in events:

            self.logger.info(
                "%s | %s | %s | %s",
                event["type"],
                event["remote_ip"],
                event["severity"],
                event["description"]
            )

        return len(events)

    def log_alerts(self, alerts, category):

        for alert in alerts:

            key = (
                category,
                alert.get("type"),
                alert.get("remote_ip"),
                alert.get("port"),
                alert.get("process")
            )

            if key in self.seen_alerts:
                continue

            self.seen_alerts.add(key)

            self.logger.warning(
                "%s | %s | %s | %s",
                category,
                alert.get("type"),
                alert.get("severity"),
                alert.get("description")
            )

        return len(alerts)
