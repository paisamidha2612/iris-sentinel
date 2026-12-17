from pathlib import Path


class AlertHistory:

    def __init__(self, log_file="logs/security.log"):
        self.log_file = Path(log_file)

    def get_alerts(self, limit=50):

        alerts = []

        if not self.log_file.exists():
            return alerts

        with self.log_file.open("r", encoding="utf-8") as file:

            for line in file:

                parts = line.strip().split(" | ", 5)

                if len(parts) != 6:
                    continue

                timestamp, level, category, event_type, severity, description = parts

                if level not in ("WARNING", "ERROR", "CRITICAL"):
                    continue

                alerts.append({
                    "timestamp": timestamp,
                    "level": level,
                    "category": category,
                    "type": event_type,
                    "severity": severity,
                    "description": description
                })

        return alerts[-limit:]

    def get_alert_count(self):
        return len(self.get_alerts(limit=1000000))
