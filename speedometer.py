import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Arc, FancyArrowPatch
from matplotlib.animation import FuncAnimation
import matplotlib.patheffects as pe


# ── configuration ────────────────────────────────────────────────────────────
MAX_SPEED = 200          # km/h
ZONES = [                # (start, end, color)
    (0,   60,  "#2ecc71"),   # green
    (60,  120, "#f39c12"),   # amber
    (120, 200, "#e74c3c"),   # red
]
BG_COLOR   = "#1a1a2e"
FACE_COLOR = "#16213e"
NEEDLE_COLOR = "#e74c3c"
TICK_COLOR = "#ecf0f1"

# angle mapping: 0 km/h → 225°, MAX_SPEED → -45°  (counter-clockwise)
ANGLE_MIN = 225   # degrees (left-most, 0 km/h)
ANGLE_MAX = -45   # degrees (right-most, max km/h)


def speed_to_angle(speed):
    """Map speed (km/h) → angle in degrees."""
    frac = np.clip(speed / MAX_SPEED, 0, 1)
    return ANGLE_MIN + frac * (ANGLE_MAX - ANGLE_MIN)


def polar(angle_deg, r):
    """Return (x, y) from angle (degrees, CCW from 3-o'clock) and radius."""
    rad = np.radians(angle_deg)
    return r * np.cos(rad), r * np.sin(rad)


# ── build figure ─────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(7, 6), facecolor=BG_COLOR)
ax.set_facecolor(FACE_COLOR)
ax.set_xlim(-1.3, 1.3)
ax.set_ylim(-1.1, 1.3)
ax.set_aspect("equal")
ax.axis("off")
fig.tight_layout(pad=1.5)

# title
ax.text(0, 1.22, "SPEEDOMETER", ha="center", va="center",
        fontsize=13, fontweight="bold", color=TICK_COLOR,
        fontfamily="monospace")

# ── colored arcs (zones) ─────────────────────────────────────────────────────
ARC_R = 0.95   # radius of the coloured arc band
ARC_W = 0.10   # visual width (drawn as thick arc)

for z_start, z_end, color in ZONES:
    a1 = speed_to_angle(z_start)
    a2 = speed_to_angle(z_end)
    # matplotlib Arc uses CCW angles measured from +x axis
    arc = Arc((0, 0), 2 * ARC_R, 2 * ARC_R,
              angle=0, theta1=a2, theta2=a1,
              color=color, lw=10, solid_capstyle="butt", zorder=2)
    ax.add_patch(arc)

# outer rim
rim = plt.Circle((0, 0), ARC_R + 0.06, fill=False,
                 edgecolor="#2c3e50", lw=3, zorder=1)
ax.add_patch(rim)

# inner dial face
face = plt.Circle((0, 0), ARC_R - 0.06, color=FACE_COLOR, zorder=1)
ax.add_patch(face)

# ── tick marks & labels ───────────────────────────────────────────────────────
MAJOR_STEP = 20   # km/h between major ticks
MINOR_STEP = 10   # km/h between minor ticks

for speed in range(0, MAX_SPEED + 1, MINOR_STEP):
    angle = speed_to_angle(speed)
    is_major = (speed % MAJOR_STEP == 0)
    r_outer = ARC_R - 0.07
    r_inner = r_outer - (0.10 if is_major else 0.05)
    x0, y0 = polar(angle, r_outer)
    x1, y1 = polar(angle, r_inner)
    ax.plot([x0, x1], [y0, y1],
            color=TICK_COLOR, lw=(1.8 if is_major else 0.8), zorder=3)
    if is_major:
        xl, yl = polar(angle, r_inner - 0.10)
        ax.text(xl, yl, str(speed), ha="center", va="center",
                fontsize=7.5, color=TICK_COLOR, fontweight="bold",
                fontfamily="monospace", zorder=4)

# unit label
ax.text(0, -0.45, "km/h", ha="center", va="center",
        fontsize=9, color=TICK_COLOR, fontfamily="monospace", zorder=4)

# ── needle (starts at 0) ──────────────────────────────────────────────────────
NEEDLE_LEN = 0.72
NEEDLE_BASE = 0.12

needle_angle = speed_to_angle(0)
nx, ny = polar(needle_angle, NEEDLE_LEN)
bx, by = polar(needle_angle + 180, NEEDLE_BASE)

needle_line, = ax.plot([bx, nx], [by, ny],
                       color=NEEDLE_COLOR, lw=3, solid_capstyle="round",
                       zorder=6)

# centre hub
hub_outer = plt.Circle((0, 0), 0.055, color="#2c3e50", zorder=7)
hub_inner = plt.Circle((0, 0), 0.030, color=NEEDLE_COLOR, zorder=8)
ax.add_patch(hub_outer)
ax.add_patch(hub_inner)

# ── digital speed readout ─────────────────────────────────────────────────────
speed_text = ax.text(0, -0.68, "  0", ha="center", va="center",
                     fontsize=22, color=TICK_COLOR, fontweight="bold",
                     fontfamily="monospace", zorder=4,
                     bbox=dict(boxstyle="round,pad=0.3",
                               facecolor="#0f3460", edgecolor="#e94560",
                               linewidth=1.5))


# ── animation ────────────────────────────────────────────────────────────────
# demo sequence: accelerate to 160, cruise, brake to 40, stop
_WAYPOINTS = [0, 80, 160, 160, 160, 120, 80, 40, 0, 0]
_FRAMES_PER_SEG = 60

def _build_profile():
    speeds = []
    for i in range(len(_WAYPOINTS) - 1):
        s = np.linspace(_WAYPOINTS[i], _WAYPOINTS[i + 1], _FRAMES_PER_SEG,
                        endpoint=False)
        speeds.extend(s)
    speeds.append(_WAYPOINTS[-1])
    return speeds

_speed_profile = _build_profile()
_N = len(_speed_profile)


def update(frame):
    spd = _speed_profile[frame % _N]
    angle = speed_to_angle(spd)
    nx_, ny_ = polar(angle, NEEDLE_LEN)
    bx_, by_ = polar(angle + 180, NEEDLE_BASE)
    needle_line.set_data([bx_, nx_], [by_, ny_])
    speed_text.set_text(f"{int(spd):3d}")
    # colour the readout to match zone
    if spd < 60:
        speed_text.get_bbox_patch().set_edgecolor("#2ecc71")
    elif spd < 120:
        speed_text.get_bbox_patch().set_edgecolor("#f39c12")
    else:
        speed_text.get_bbox_patch().set_edgecolor("#e74c3c")
    return needle_line, speed_text


anim = FuncAnimation(fig, update, frames=_N,
                     interval=30, blit=True, repeat=True)

plt.show()
