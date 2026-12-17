import ipaddress
class SecurityAnalyzer:

    def __init__(self):
        self.known_ports = {
            22: "SSH",
            53: "DNS",
            80: "HTTP",
            443: "HTTPS",
            3000: "Development Server",
            3306: "MySQL",
            5432: "PostgreSQL",
            8080: "Alternative HTTP"
        }

    def analyze_listening_ports(self, connections):

        findings = []

        for connection in connections:

            if connection["status"] != "LISTEN":
                continue
            try:
                address = ipaddress.ip_address(connection["local_ip"])
            except ValueError:
                continue

            if address.is_loopback:
                continue

            port = connection["local_port"]

            if port not in self.known_ports:

                findings.append({
                    "type": "UNKNOWN LISTENING PORT",
                    "port": port,
                    "process": connection["process"],
                    "severity": "REVIEW",
                    "description": (
                        f"Unrecognized listening port {port} "
                        "requires investigation"
                    )
                })

        return findings

    def analyze_exposed_services(self, connections):

        findings = []

        for connection in connections:

            if connection["status"] != "LISTEN":
                continue

            local_ip = connection["local_ip"]
            if local_ip == "10.255.255.254":
                continue

            try:
                address = ipaddress.ip_address(local_ip)
            except ValueError:
                continue

            if address.is_loopback or address.is_unspecified:
                continue

            findings.append({
                "type": "NETWORK-BOUND SERVICE",
                "port": connection["local_port"],
                "process": connection["process"],
                "severity": "REVIEW",
                "description": (
                    f"Service is listening on {local_ip}:"
                    f"{connection['local_port']}"
                )
            })

        return findings

    def analyze(self, connections):
        findings = []

        findings.extend(
            self.analyze_listening_ports(connections)
        )

        findings.extend(
            self.analyze_exposed_services(connections)
        )

        return findings
