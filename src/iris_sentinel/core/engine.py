import time
import logging

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.live import Live
from rich.layout import Layout
from rich.text import Text

from iris_sentinel.monitoring.system_monitor import SystemMonitor 
from iris_sentinel.network.network_monitor import NetworkMonitor
from iris_sentinel.security.threat_monitor import ThreatMonitor
from iris_sentinel.security.security_analyzer import SecurityAnalyzer
from iris_sentinel.security.event_detector import EventDetector
from iris_sentinel.security.intrusion_detector import IntrusionDetector
from iris_sentinel.security.alert_history import AlertHistory

def make_graph(history):

    blocks = "▁▂▃▄▅▆▇█"

    if not history:
        return "No data"

    maximum = max(history)

    if maximum == 0:
        return blocks[0] * len(history)

    return "".join(
        blocks[min(7, int(value / maximum * 7))]
        for value in history
    )
class IRISEngine:

    def __init__(self):
        self.monitor = SystemMonitor()
        self.network_monitor = NetworkMonitor()
        self.threat_monitor = ThreatMonitor()
        self.security_analyzer = SecurityAnalyzer()
        self.intrusion_detector = IntrusionDetector()
        self.event_detector = EventDetector()
        self.alert_history = AlertHistory()
        self.download_history = []
        self.upload_history = []
        self.history_limit = 30
        self.running = False
        self.interval = 2
        self.console = Console()

        logging.basicConfig(
            filename="logs/iris.log",
            level=logging.INFO,
            format="%(asctime)s | %(levelname)s | %(message)s"
        )

        logging.info("IRIS SENTINEL initialized")

    def build_dashboard(self, data):
        network = self.network_monitor.get_network_info()
        self.download_history.append(network["download_speed"])
        self.upload_history.append(network["upload_speed"])
        self.download_history = self.download_history[-self.history_limit:]
        self.upload_history = self.upload_history[-self.history_limit:]
        threat = self.threat_monitor.analyze_connections()
        connections = self.threat_monitor.get_connections()
        ids_alerts = self.intrusion_detector.analyze_connections(connections)
        events = self.event_detector.analyze_connections(connections)
        self.event_detector.log_events(events)
        self.event_detector.log_alerts(ids_alerts, "IDS ALERT")
        findings = self.security_analyzer.analyze(connections)
        self.event_detector.log_alerts(findings, "SECURITY FINDING")
        system = data["system"]
        cpu = data["cpu"]
        memory = data["memory"]
        disk = data["disk"]

        layout = Layout()

        layout.split_column(
            Layout(name="header", size=5),
            Layout(name="metrics", size=14),
            Layout(name="security", size=9),
            Layout(name="processes", size=8),
            Layout(name="footer", size=3)
        )

        layout["security"].split_row(
            Layout(name="threats"),
            Layout(name="findings")
        )
        header = Panel(
            Text(
                "I R I S   S E N T I N E L\n"
                "PERSONAL CYBERSECURITY MONITOR",
                justify="center",
                style="bold green"
            ),
            border_style="green"
        )

        layout["header"].update(header)

        metrics = Table(
            title="SYSTEM INTELLIGENCE",
            expand=True,
            border_style="green"
        )

        metrics.add_column("COMPONENT", style="bold green")
        metrics.add_column("USAGE", justify="right")
        metrics.add_column("STATUS", justify="center")
        metrics.add_row("CPU", f"{cpu['usage']:.1f}%", "ONLINE")
        metrics.add_row(
            "DOWNLOAD GRAPH",
            make_graph(self.download_history),
            "LIVE"
        )

        metrics.add_row(
            "UPLOAD GRAPH",
            make_graph(self.upload_history),
            "LIVE"
        )
        metrics.add_row("MEMORY", f"{memory['percent']:.1f}%", "ONLINE")
        metrics.add_row("DISK", f"{disk['percent']:.1f}%", "ONLINE")
        metrics.add_row("DOWNLOAD", f"{network['download_speed'] / 1024:.2f} KB/s", "MONITORING")
        metrics.add_row("UPLOAD", f"{network['upload_speed'] / 1024:.2f} KB/s", "MONITORING")
        metrics.add_row("PACKETS IN", str(network["packets_received"]), "MONITORING")
        metrics.add_row("PACKETS OUT", str(network["packets_sent"]), "MONITORING")
        metrics.add_row("TOTAL CONNECTIONS", str(threat["total"]), "SCANNING")
        metrics.add_row("ESTABLISHED", str(threat["established"]), "ACTIVE")
        metrics.add_row("LISTENING", str(threat["listening"]), "MONITORING")
        metrics.add_row("OTHER STATES", str(threat["other"]), "MONITORING")
        metrics.add_row("ACTIVE EVENTS", str(len(events)), "INFO")
        metrics.add_row("SECURITY FINDINGS", str(len(findings)), "REVIEW")
        metrics.add_row("IDS ALERTS", str(len(ids_alerts)), "REVIEW")
        layout["metrics"].update(
            Panel(metrics, border_style="green")
        )
        
        threats = Table(
            title="THREAT INTELLIGENCE",
            expand=True,
            border_style="red"
        )

        threats.add_column("SEVERITY")
        threats.add_column("SOURCE IP")
        threats.add_column("ATTEMPTS")
        threats.add_column("DESCRIPTION")

        if ids_alerts:
            for alert in ids_alerts[:3]:
                threats.add_row(
                    alert["severity"],
                    alert["remote_ip"],
                    str(alert["count"]),
                    alert["description"]
                )
        else:
            threats.add_row(
                "INFO",
                "None",
                "0",
                "No intrusion alerts detected"
            )

        layout["threats"].update(
            Panel(threats, border_style="red")
        )

        findings_table = Table(
            title="SECURITY FINDINGS",
            expand=True,
            border_style="yellow"
        )

        findings_table.add_column("SEVERITY")
        findings_table.add_column("TYPE")
        findings_table.add_column("PORT")
        findings_table.add_column("PROCESS")
        findings_table.add_column("DESCRIPTION")

        if findings:
            for finding in findings[:3]:
                findings_table.add_row(
                    finding["severity"],
                    finding["type"],
                    str(finding.get("port", "N/A")),
                    str(finding.get("process", "N/A")),
                    finding["description"]
                )
        else:
            findings_table.add_row(
                "INFO",
                "NONE",
                "-",
                "-",
                "No security findings detected"
            )

        layout["findings"].update(
            Panel(findings_table, border_style="yellow")
        )


        processes = Table(
            title="TOP PROCESSES",
            expand=True,
            border_style="green"
        )

        processes.add_column("PID")
        processes.add_column("PROCESS")
        processes.add_column("MEMORY", justify="right")

        for process in data["processes"][:8]:
            processes.add_row(
                str(process["pid"]),
                str(process["name"]),
                f"{process['memory_percent']:.2f}%"
            )

        layout["processes"].split_row(
            Layout(name="top_processes"),
            Layout(name="alert_history")
        )

        layout["top_processes"].update(
            Panel(processes, border_style="green")
        )

        history = self.alert_history.get_alerts(limit=3)

        history_table = Table(
            title="ALERT HISTORY",
            expand=True,
            border_style="cyan"
        )

        history_table.add_column("TIME")
        history_table.add_column("SEVERITY")
        history_table.add_column("EVENT")

        if history:
            for alert in reversed(history):
                history_table.add_row(
                    alert["timestamp"].split(",")[0][-8:],
                    alert["severity"],
                    alert["type"]
                )
        else:
            history_table.add_row(
                "--:--:--",
                "INFO",
                "No alerts recorded"
            )

        layout["alert_history"].update(
            Panel(history_table, border_style="cyan")
        )

        footer = Panel(
            f"HOST: {system['hostname']}  |  "
            f"TIME: {system['timestamp']}  |  "
            f"REFRESH: {self.interval}s",
            border_style="green"
        )

        layout["footer"].update(footer)

        return layout

    def run(self):

        self.running = True

        self.console.print(
            "[bold green]IRIS SENTINEL INITIALIZING...[/]"
        )

        time.sleep(1)

        try:
            with Live(
                console=self.console,
                refresh_per_second=1,
                screen=True
            ) as live:

                while self.running:

                    data = self.monitor.get_all_metrics()

                    live.update(self.build_dashboard(data))

                    logging.info("Metrics collected")

                    time.sleep(self.interval)

        except KeyboardInterrupt:
            pass

        finally:
            self.shutdown()

    def shutdown(self):

        self.running = False

        logging.info("IRIS SENTINEL shutdown")

        self.console.print(
            "\n[bold red]IRIS SENTINEL OFFLINE[/]"
        )

if __name__ == "__main__":
    app = IRISEngine()
    app.run()
