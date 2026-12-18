<div align="center">

# IRIS SENTINEL

### PERSONAL CYBERSECURITY MONITORING SYSTEM

A Python-based system monitoring and security analysis project with a live terminal command centre.

![Python](https://img.shields.io/badge/Python-3.14-blue?logo=python)
![Platform](https://img.shields.io/badge/Platform-Ubuntu%20%7C%20Linux-green)
![Status](https://img.shields.io/badge/Status-Under%20Development-orange)
![License](https://img.shields.io/badge/License-Not%20Specified-lightgrey)

</div>

---

## Overview

**IRIS SENTINEL** is a personal cybersecurity monitoring project designed to bring system intelligence, network visibility and security analysis together in one interface.

Built with Python, it continuously collects system and network information, analyses active connections, identifies potentially suspicious activity and presents findings through a live terminal dashboard.

The project combines modular monitoring components with a visual command-centre interface.

## Features

### System Monitoring
- CPU utilisation monitoring.
- Memory and disk usage monitoring.
- Running process visibility.
- Host and system information.

### Network Monitoring
- Network traffic monitoring.
- Upload and download speed tracking.
- Packet statistics.
- Active network connection analysis.
- Connection state monitoring.

### Security Analysis
- Connection-based threat analysis.
- Intrusion detection alerts.
- Security finding classification.
- Event detection and logging.
- Alert history tracking.

### Live Command Centre
- Real-time terminal dashboard powered by Rich.
- System intelligence metrics.
- Network activity graphs.
- Threat intelligence panel.
- Security findings panel.
- Top process monitoring.
- Alert history display.
- Automatic dashboard refresh.

## Architecture

The project uses a modular architecture, separating monitoring, networking, security analysis and user interface responsibilities.

```text
IRIS-SENTINEL/
│
├── src/
│   └── iris_sentinel/
│       ├── core/
│       │   └── engine.py
│       │
│       ├── monitoring/
│       │   └── system_monitor.py
│       │
│       ├── network/
│       │   └── network_monitor.py
│       │
│       ├── security/
│       │   ├── alert_history.py
│       │   ├── event_detector.py
│       │   ├── intrusion_detector.py
│       │   ├── security_analyzer.py
│       │   └── threat_monitor.py
│       │
│       └── ui/
│           └── dashboard.py
│
├── config/
├── logs/
├── tests/
├── .gitignore
└── README.md
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| Rich | Terminal dashboard |
| Psutil | System and process monitoring |
| Pygame | Graphical interface components |
| Cartopy | Geographic visualisation support |
| Shapely | Geometric operations |
| Socket | Network-related operations |
| IPaddress | IP address handling |

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/paisamidha2612/iris-sentinel.git
cd iris-sentinel
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
```

### 3. Activate the environment

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install rich psutil pygame cartopy shapely
```

### 5. Run the terminal monitoring engine

From the project root:

```bash
PYTHONPATH=src python -m iris_sentinel.core.engine
```

Press `Ctrl + C` to stop the monitoring engine gracefully.

## Project Goals

IRIS SENTINEL is being developed as a modular cybersecurity monitoring environment.

The broader development direction includes:

- Improving network threat analysis.
- Expanding intrusion detection capabilities.
- Developing the graphical command centre.
- Improving event classification and alert management.
- Enhancing visualisation and monitoring capabilities.

## Security Notice

IRIS SENTINEL is an educational and personal monitoring project currently under development.

Its alerts and security findings are intended to assist with monitoring and investigation. They should not be treated as definitive proof of an intrusion or as a replacement for professional security tools.

Always use monitoring capabilities responsibly and only on systems and networks you are authorised to inspect.

## Development Status

This project is actively evolving. Features, interfaces and architecture may change as development progresses.

## Author

**Samidha Pai**

Computer Science | Cybersecurity | Software Development

---

<div align="center">

**IRIS SENTINEL**

*Observe. Analyse. Protect.*

</div>
