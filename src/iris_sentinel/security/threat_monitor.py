import psutil
import socket


class ThreatMonitor:

    def get_connections(self):

        connections = []

        for conn in psutil.net_connections(kind="inet"):

            try:
                process_name = "UNKNOWN"

                if conn.pid:
                    try:
                        process_name = psutil.Process(conn.pid).name()
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        pass

                local_ip = conn.laddr.ip if conn.laddr else "N/A"
                local_port = conn.laddr.port if conn.laddr else 0

                remote_ip = conn.raddr.ip if conn.raddr else "N/A"
                remote_port = conn.raddr.port if conn.raddr else 0

                connections.append({
                    "pid": conn.pid or "N/A",
                    "process": process_name,
                    "local_ip": local_ip,
                    "local_port": local_port,
                    "remote_ip": remote_ip,
                    "remote_port": remote_port,
                    "status": conn.status
                })

            except (OSError, psutil.Error):
                continue

        return connections


    def analyze_connections(self):

        connections = self.get_connections()

        analysis = {
            "total": len(connections),
            "established": 0,
            "listening": 0,
            "time_wait": 0,
            "other": 0
        }

        for conn in connections:

            status = conn["status"]

            if status == "ESTABLISHED":
                analysis["established"] += 1

            elif status == "LISTEN":
                analysis["listening"] += 1

            elif status == "TIME_WAIT":
                analysis["time_wait"] += 1

            else:
                analysis["other"] += 1

        return analysis
