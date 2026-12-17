import pygame
import sys
import math
import cartopy
import cartopy.io.shapereader as shapereader
from iris_sentinel.security.alert_history import AlertHistory
from iris_sentinel.monitoring.system_monitor import SystemMonitor
from iris_sentinel.network.network_monitor import NetworkMonitor


from shapely.geometry import box




# ==============================
# IRIS SENTINEL | GRAPHICAL UI
# ==============================

pygame.init()

WIDTH = 1280
HEIGHT = 800

screen = pygame.display.set_mode(
    (WIDTH, HEIGHT),
    pygame.RESIZABLE
)

pygame.display.set_caption("IRIS SENTINEL | Cybersecurity Command Centre")

clock = pygame.time.Clock()

# ==============================
# COLOUR PALETTE
# ==============================

BLACK = (5, 10, 9)
DARK_GREEN = (10, 30, 22)
GREEN = (0, 255, 120)
CYAN = (0, 220, 255)
WHITE = (220, 255, 235)
GREY = (100, 130, 115)

# ==============================
# FONTS
# ==============================

title_font = pygame.font.SysFont("consolas", 34, bold=True)
subtitle_font = pygame.font.SysFont("consolas", 15)
panel_font = pygame.font.SysFont("consolas", 20, bold=True)
normal_font = pygame.font.SysFont("consolas", 16)

# ==============================
# DRAWING FUNCTIONS
# ==============================


# ==============================
# 3D GLOBE SETTINGS
# ==============================

globe_angle = 0
# ORBITAL PARTICLES
orbit_particles = [
    (i * math.tau / 18, 185 + (i % 3) * 8)
    for i in range(18)
]

# SIMULATED THREAT LOCATIONS
threat_nodes = [
    (40, -74),
    (35, 139),
    (19, 72),
]

globe_radius = 130

# NETWORK NODES (latitude, longitude)
network_nodes = [
    (40, -74),
    (51, 0),
    (35, 139),
    (19, 72),
    (-33, 151),
    (1, 103),
    (48, 2),
    (37, -122),
]

# NETWORK CONNECTIONS (node index pairs)
network_connections = [
    (0, 1),
    (1, 6),
    (6, 2),
    (2, 3),
    (3, 4),
    (4, 5),
    (5, 7),
    (7, 0),
    (0, 3),
]

# REAL WORLD LAND GEOGRAPHY
land_geometries = list(
    shapereader.Reader(
        shapereader.natural_earth(
            resolution="110m",
            category="physical",
            name="land"
        )
    ).geometries()
)

def draw_text(text, font, color, x, y):
    surface = font.render(text, True, color)
    screen.blit(surface, (x, y))

def project_node(latitude, longitude, cx, cy):

    lat = math.radians(latitude)
    lon = math.radians(longitude) + globe_angle

    x = math.cos(lat) * math.sin(lon)
    y = math.sin(lat)
    z = math.cos(lat) * math.cos(lon)

    if z <= 0:
        return None

    screen_x = cx + int(x * globe_radius)
    screen_y = cy - int(y * globe_radius)

    return screen_x, screen_y
def draw_land(cx, cy):

    from shapely.ops import triangulate

    land_color = (0, 110, 65)
    coast_color = (0, 255, 140)

    for geometry in land_geometries:

        for triangle in triangulate(geometry):

            if not geometry.covers(triangle):
                continue

            coords = list(triangle.exterior.coords)[:3]
            points = []

            visible = True

            for longitude, latitude in coords:

                position = project_node(
                    latitude, longitude, cx, cy
                )

                if position is None:
                    visible = False
                    break

                points.append(position)

            if visible:
                pygame.draw.polygon(
                    screen, land_color, points
                )

                pygame.draw.polygon(
                    screen, coast_color, points, 1
                )
def draw_connections(cx, cy):

    pulse = (math.sin(pygame.time.get_ticks() * 0.004) + 1) / 2

    for start, end in network_connections:

        point_a = project_node(
            *network_nodes[start], cx, cy
        )

        point_b = project_node(
            *network_nodes[end], cx, cy
        )

        if point_a and point_b:

            midpoint = (
                (point_a[0] + point_b[0]) // 2,
                (point_a[1] + point_b[1]) // 2 - 30
            )

            points = []

            for i in range(21):

                t = i / 20
                inverse = 1 - t

                x = (
                    inverse ** 2 * point_a[0]
                    + 2 * inverse * t * midpoint[0]
                    + t ** 2 * point_b[0]
                )

                y = (
                    inverse ** 2 * point_a[1]
                    + 2 * inverse * t * midpoint[1]
                    + t ** 2 * point_b[1]
                )

                points.append((int(x), int(y)))

            pygame.draw.lines(
                screen, (0, 100, 90), False, points, 5
            )

            pygame.draw.lines(
                screen,
                (0, int(150 + 105 * pulse), 255),
                False,
                points,
                2
            )
def draw_globe(cx, cy):

    global globe_angle

    globe_angle += 0.005

    radius = globe_radius
    # ATMOSPHERIC GLOW
    for glow_radius, glow_width, glow_color in [
        (radius + 12, 2, (0, 70, 100)),
        (radius + 8, 2, (0, 130, 170)),
        (radius + 4, 2, (0, 200, 220)),
    ]:
        pygame.draw.circle(
            screen,
            glow_color,
            (cx, cy),
            glow_radius,
            glow_width
        )
    # Globe outline
    pygame.draw.circle(
        screen,
        CYAN,
        (cx, cy),
        radius,
        2
    )

    # GLOWING NETWORK NODES
    for latitude, longitude in network_nodes:

        position = project_node(
            latitude, longitude, cx, cy
        )

        if position:

            pygame.draw.circle(
                screen, CYAN, position, 8, 1
            )

            pygame.draw.circle(
                screen, GREEN, position, 4
            )

            pygame.draw.circle(
                screen, WHITE, position, 2
            )

    # Latitude lines
    for i in range(-2, 3):

        y_offset = i * radius // 3

        width = int(
            radius * math.sqrt(
                max(0, 1 - (y_offset / radius) ** 2)
            )
        )

        pygame.draw.ellipse(
            screen,
            DARK_GREEN,
            (cx - width, cy + y_offset - 8,
             width * 2, 16),
            1
        )

    # Longitude lines
    for i in range(3):

        offset = math.sin(globe_angle + i * math.pi / 3)

        pygame.draw.ellipse(
            screen,
            GREEN,
            (
                cx - abs(offset) * radius,
                cy - radius,
                abs(offset) * radius * 2,
                radius * 2
            ),
            1
        )

def draw_threat_markers(cx, cy):

    pulse = (math.sin(pygame.time.get_ticks() * 0.006) + 1) / 2

    for latitude, longitude in threat_nodes:

        position = project_node(
            latitude, longitude, cx, cy
        )

        if position:

            x, y = position

            # OUTER RED PULSE
            pygame.draw.circle(
                screen,
                (120, 0, 0),
                (x, y),
                int(9 + pulse * 8),
                2
            )

            # GLOWING RED CORE
            pygame.draw.circle(
                screen,
                (255, 20, 35),
                (x, y),
                5
            )

            pygame.draw.circle(
                screen,
                WHITE,
                (x, y),
                2
            )

def draw_orbit_particles(cx, cy):

    time = pygame.time.get_ticks() * 0.0005

    # ORBITAL PATHS
    pygame.draw.ellipse(
        screen,
        (0, 65, 85),
        (cx - 205, cy - 75, 410, 150),
        1
    )

    # MOVING PARTICLES
    for angle, distance in orbit_particles:

        angle += time

        x = cx + int(math.cos(angle) * distance)
        y = cy + int(math.sin(angle) * distance * 0.36)

        pygame.draw.circle(
            screen, (0, 100, 150), (x, y), 5
        )

        pygame.draw.circle(
            screen, CYAN, (x, y), 2
        )


def draw_panel(x, y, width, height, title):

    # OUTER GLOW
    glow_surface = pygame.Surface(
        (width + 12, height + 12),
        pygame.SRCALPHA
    )

    pygame.draw.rect(
        glow_surface,
        (0, 255, 120, 18),
        (6, 6, width, height),
        border_radius=12
    )

    screen.blit(glow_surface, (x - 6, y - 6))

    # PANEL BACKGROUND
    pygame.draw.rect(
        screen,
        (5, 18, 15),
        (x, y, width, height),
        border_radius=8
    )

    # MAIN BORDER
    pygame.draw.rect(
        screen,
        (0, 180, 90),
        (x, y, width, height),
        width=1,
        border_radius=8
    )

    # CORNER ACCENTS
    corner = 14

    pygame.draw.line(screen, GREEN, (x, y + corner), (x, y), 3)
    pygame.draw.line(screen, GREEN, (x, y), (x + corner, y), 3)

    pygame.draw.line(screen, GREEN, (x + width - corner, y), (x + width, y), 3)
    pygame.draw.line(screen, GREEN, (x + width, y), (x + width, y + corner), 3)

    pygame.draw.line(screen, GREEN, (x, y + height - corner), (x, y + height), 3)
    pygame.draw.line(screen, GREEN, (x, y + height), (x + corner, y + height), 3)

    pygame.draw.line(screen, GREEN, (x + width - corner, y + height), (x + width, y + height), 3)
    pygame.draw.line(screen, GREEN, (x + width, y + height - corner), (x + width, y + height), 3)

    # PANEL TITLE
    draw_text(title, panel_font, GREEN, x + 15, y + 12)

    # TITLE SEPARATOR
    pygame.draw.line(
        screen,
        (0, 100, 65),
        (x + 15, y + 38),
        (x + width - 15, y + 38),
        1
    )


# SECURITY ALERT HISTORY
alert_history = AlertHistory()
system_monitor = SystemMonitor()
network_monitor = NetworkMonitor()


# LIVE SYSTEM METRICS
system_metrics_cache = None
last_system_update = 0

network_metrics_cache = None
last_network_update = 0

download_history = []
upload_history = []
MAX_GRAPH_POINTS = 60


def draw_system_metrics():

    global system_metrics_cache, last_system_update

    current_time = pygame.time.get_ticks()

    # Update metrics once per second
    if system_metrics_cache is None or current_time - last_system_update >= 1000:

        system_metrics_cache = system_monitor.get_all_metrics()
        last_system_update = current_time

    metrics = system_metrics_cache

    cpu = metrics["cpu"]
    memory = metrics["memory"]
    disk = metrics["disk"]

    draw_text("CPU USAGE", normal_font, GREY, 48, 175)
    draw_text(
        f"{cpu['usage']:.1f}%",
        normal_font,
        GREEN,
        220,
        175
    )

    draw_text("RAM USAGE", normal_font, GREY, 48, 225)
    draw_text(
        f"{memory['percent']:.1f}%",
        normal_font,
        CYAN,
        220,
        225
    )

    draw_text("DISK USAGE", normal_font, GREY, 48, 275)
    draw_text(
        f"{disk['percent']:.1f}%",
        normal_font,
        GREEN,
        220,
        275
    )

    draw_text(
        f"CPU CORES: {cpu['cores']}",
        subtitle_font,
        WHITE,
        48,
        330
    )

def draw_network_metrics():

    global network_metrics_cache, last_network_update

    current_time = pygame.time.get_ticks()

    # Update network metrics once per second
    if network_metrics_cache is None or current_time - last_network_update >= 1000:

        network_metrics_cache = network_monitor.get_network_info()
        last_network_update = current_time

    network = network_metrics_cache

    download = network["download_speed"] / 1024
    upload = network["upload_speed"] / 1024


    download_history.append(download)
    upload_history.append(upload)

    if len(download_history) > MAX_GRAPH_POINTS:
        download_history.pop(0)
        upload_history.pop(0)


    draw_text("DOWNLOAD", normal_font, GREY, 48, 455)
    draw_text(
        f"{download:.2f} KB/s",
        normal_font,
        CYAN,
        48,
        485
    )

    draw_text("UPLOAD", normal_font, GREY, 48, 535)
    draw_text(
        f"{upload:.2f} KB/s",
        normal_font,
        GREEN,
        48,
        565
    )

def draw_network_graph():

    graph_x = 350
    graph_y = 540
    graph_width = 580
    graph_height = 85

    pygame.draw.rect(
        screen,
        (5, 20, 25),
        (graph_x, graph_y, graph_width, graph_height),
        border_radius=8
    )

    draw_text(
        "LIVE NETWORK TRAFFIC",
        subtitle_font,
        CYAN,
        graph_x,
        graph_y - 25
    )


    draw_text(
        "DOWNLOAD",
        subtitle_font,
        CYAN,
        graph_x + 10,
        graph_y + graph_height + 5
    )

    draw_text(
        "UPLOAD",
        subtitle_font,
        GREEN,
        graph_x + 130,
        graph_y + graph_height + 5
    )

    if len(download_history) < 2:
        draw_text(
            "COLLECTING NETWORK DATA...",
            normal_font,
            GREY,
            graph_x + 15,
            graph_y + 30
        )
        return

    max_speed = max(
        max(download_history),
        max(upload_history),
        1
    )

    def make_points(history):

        points = []

        for i, speed in enumerate(history):

            x = graph_x + int(
                i * graph_width / (MAX_GRAPH_POINTS - 1)
            )

            y = graph_y + graph_height - int(
                speed / max_speed * (graph_height - 15)
            )

            points.append((x, y))

        return points

    pygame.draw.lines(
        screen,
        CYAN,
        False,
        make_points(download_history),
        2
    )

    pygame.draw.lines(
        screen,
        GREEN,
        False,
        make_points(upload_history),
        2
    )

def draw_alert_history():

    alerts = alert_history.get_alerts(limit=4)

    y = 445

    if not alerts:
        draw_text(
            "NO SECURITY ALERTS",
            normal_font,
            GREY,
            985,
            y
        )
        return

    for alert in reversed(alerts):

        severity = alert["severity"].upper()

        color = (
            (255, 40, 50)
            if severity == "HIGH"
            else (255, 170, 0)
            if severity == "MEDIUM"
            else CYAN
        )

        draw_text(
            severity,
            normal_font,
            color,
            985,
            y
        )

        draw_text(
            alert["description"][:28],
            subtitle_font,
            WHITE,
            985,
            y + 22
        )

        draw_text(
            alert["timestamp"][-8:],
            subtitle_font,
            GREY,
            985,
            y + 40
        )

        y += 52

# ==============================
# MAIN LOOP
# ==============================

running = True

while running:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.VIDEORESIZE:
            WIDTH, HEIGHT = event.size

    screen.fill(BLACK)

    # HEADER
    draw_text(
        "I R I S   S E N T I N E L",
        title_font,
        GREEN,
        30,
        25
    )

    draw_text(
        "PERSONAL CYBERSECURITY COMMAND CENTRE",
        subtitle_font,
        CYAN,
        34,
        72
    )

    pygame.draw.line(
        screen,
        GREEN,
        (30, 105),
        (WIDTH - 30, 105),
        2
    )

    # MAIN PANELS
    draw_panel(30, 130, 280, 250, "SYSTEM INTELLIGENCE")
    draw_system_metrics()

    draw_panel(330, 130, 620, 520, "GLOBAL NETWORK MAP")
    draw_panel(970, 130, 280, 250, "THREAT INTELLIGENCE")
    draw_panel(30, 400, 280, 250, "NETWORK INTELLIGENCE")
    draw_network_metrics()
    draw_panel(970, 400, 280, 250, "ALERT HISTORY")
    draw_alert_history()


    # ROTATING 3D EARTH
    draw_land(640, 350)
    draw_connections(640, 350)
    draw_globe(640, 350)
    draw_orbit_particles(640, 350)
    draw_threat_markers(640, 350)
    draw_network_graph()
    draw_text(
        "IRIS SYSTEM ONLINE",
        normal_font,
        GREEN,
        30,
        HEIGHT - 35
    )

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
