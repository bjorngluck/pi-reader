#!/usr/bin/env python3
"""Top views of the v0.4i tray channels and harness. Reads WPT echoes if given,
otherwise uses <tempdir>/v04i_wpts.json. No em dashes in labels."""
import tempfile
import json, math
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, Polygon, PathPatch
from matplotlib.collections import LineCollection
import matplotlib.colors as mcolors

WPT = Path(tempfile.gettempdir()) / "v04i_wpts.json"
OUT = Path(__file__).resolve().parents[1] / "case" / "png"

# case
X0, X1, H = 3.7, 142.4, 181.0
WALL = 2.0
FLOOR = 1.2

# pockets (inner / component footprints, matching the scad keepouts)
POCKETS = [
    ("Pico", 36.0, 2.0, 21.4, 53.2, "#c5e1a8"),
    ("SD", 31.8, 63.5, 26.2, 27.9, "#90caf9"),
    ("HAT", 79.8, 57.2, 30.5, 65.0, "#ce93d8"),
    ("Amigo", 101.2, 142.8, 23.0, 35.0, "#ef9a9a"),
    ("gauge", 86.0, 10.5, 20.26, 25.53, "#ffe082"),
    ("insert", 10.4, 92.0, 60.4, 84.4, "#b0bec5"),
]
REED = (8.75, 91.0, 3.8, 26.9)
BOSSES = [(7.0, 14), (7.0, 50), (7.0, 167), (133.5, 52), (133.5, 131.7)]
BOSS_D = 6.4
PILLARS = [66.5, 82.5, 98.5, 114.5]
PILLAR_X, PILLAR_W = 133.5, 8.0
BOOT = (36.2 + 7.0, 4.0 + 11.9)  # pico_x0=36.2, pico_y0=2+1.8=3.8? usb over 1.8, pico_in_y0=2, pico_y0=2+1.8=3.8
# pico_y0 = pico_in_y0 + fit + pico_usb_over = 2 + 0.2 + 1.8 = 4.0
BOOT = (36.2 + 7.0, 4.0 + 11.9)
CARD = (3.7, 77.45 - 12.4 / 2 - 1.0, 31.8 - 3.7 + 0.2, 12.4 + 2.0)

# shared troughs (inner opening)
TROUGHS = [
    ("loom", 72.5, 12.0, 78.3 - 72.5, 126.5 - 12.0, "#1565c0"),
    ("button lanes", 124.4 - 0.65, 38.2, (128.4 + 0.65) - (124.4 - 0.65), 108.7 - 38.2, "#2e7d32"),
    ("lead corridor", 114.0 - 1.05, 18.0, (116.2 + 1.05) - (114.0 - 1.05), 134.6 - 19.0, "#e65100"),
]
# one-sided ribs as thin rectangles
RIBS = [
    ("east power", 137.1, 5.3, 0.8, 138.2 - 5.3, "#6a1b9a"),
    ("south power", 59.0, 7.9, 139.8 - 60.2, 0.8, "#6a1b9a"),
    ("top leads", 61.4, 177.4 - 0.85 - 0.2 - 1.2, 97.2 - 61.4, 1.2, "#e65100"),
]

GRP_COLOR = {
    "power": "#c62828",
    "epaper": "#6a1b9a",
    "gauge": "#ef6c00",
    "sd": "#1565c0",
    "buttons": "#2e7d32",
    "usb": "#00838f",
    "reed": "#ad1457",
    "battery": "#ff8f00",
}

# group from id prefix
def grp(wid):
    return {"P": "power", "H": "epaper", "G": "gauge", "S": "sd", "B": "buttons",
            "V": "usb", "R": "reed", "L": "battery"}[wid[0]]


def load_wires():
    return json.loads(WPT.read_text())


def outline_ax(ax):
    ax.add_patch(Rectangle((X0, 0), X1 - X0, H, fill=False, lw=1.2, ec="black", zorder=5))
    ax.add_patch(Rectangle((X0 + WALL, WALL), (X1 - X0) - 2 * WALL, H - 2 * WALL,
                           fill=False, lw=0.5, ec="#666", ls="--", zorder=5))
    for name, x, y, w, l, c in POCKETS:
        ax.add_patch(Rectangle((x, y), w, l, fc=c, ec="#444", lw=0.4, alpha=0.55, zorder=2))
        t = ax.text(x + w / 2, y + l / 2, name, ha="center", va="center", fontsize=7, color="#333", zorder=3, clip_on=True)
    ax.add_patch(Rectangle((REED[0] - REED[2] / 2, REED[1] - REED[3] / 2), REED[2], REED[3],
                           fc="#f8bbd0", ec="#880e4f", lw=0.6, zorder=4))
    ax.text(REED[0] + 3.5, REED[1], "reed", fontsize=6, color="#880e4f", va="center", clip_on=True)
    for x, y in BOSSES:
        ax.add_patch(Circle((x, y), BOSS_D / 2, fc="#9e9e9e", ec="#424242", lw=0.4, zorder=4))
    for y in PILLARS:
        ax.add_patch(Rectangle((PILLAR_X - PILLAR_W / 2, y - PILLAR_W / 2), PILLAR_W, PILLAR_W,
                               fc="#8d6e63", ec="#4e342e", lw=0.4, zorder=4))
    ax.add_patch(Rectangle((CARD[0], CARD[1]), CARD[2], CARD[3],
                           fc="none", ec="#1565c0", lw=0.6, ls=":", zorder=4))
    ax.add_patch(Circle(BOOT, 2.0, fc="none", ec="#d32f2f", lw=0.7, zorder=5))
    ax.plot(*BOOT, "x", color="#d32f2f", ms=4, zorder=5)
    # antenna keep-out
    ax.add_patch(Rectangle((35.0, 46), 23.4, 9, fc="none", ec="#c62828", lw=0.5, ls="--", zorder=4))


def channels_ax(ax):
    for name, x, y, w, l, c in TROUGHS:
        ax.add_patch(Rectangle((x, y), w, l, fc=c, ec=c, lw=0.8, alpha=0.22, zorder=3))
        # wall strokes
        ax.add_patch(Rectangle((x - 0.8, y), 0.8, l, fc=c, ec="none", alpha=0.85, zorder=3.5))
        ax.add_patch(Rectangle((x + w, y), 0.8, l, fc=c, ec="none", alpha=0.85, zorder=3.5))
    for name, x, y, w, l, c in RIBS:
        ax.add_patch(Rectangle((x, y), w, l, fc=c, ec="none", alpha=0.9, zorder=3.5))


def harness_ax(ax, wires, lw=0.9):
    for w in wires:
        pts = w["pts"]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        ax.plot(xs, ys, color=GRP_COLOR[grp(w["id"])], lw=lw, solid_capstyle="round",
                alpha=0.9, zorder=6, label=grp(w["id"]))


def dedupe_legend(ax, loc="upper right", fontsize=7):
    h, lab = ax.get_legend_handles_labels()
    seen = {}
    H, L = [], []
    for a, b in zip(h, lab):
        if b not in seen:
            seen[b] = 1
            H.append(a); L.append(b)
    ax.legend(H, L, loc=loc, fontsize=fontsize, framealpha=0.9, title="harness", title_fontsize=7)


def style(ax, xlim, ylim, title):
    ax.set_aspect("equal")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_xlabel("x (mm)")
    ax.set_ylabel("y (mm)")
    ax.set_title(title, fontsize=11)
    ax.grid(True, ls=":", lw=0.3, color="#bbb")


def main():
    wires = load_wires()
    OUT.mkdir(parents=True, exist_ok=True)

    # 1. whole tray
    fig, ax = plt.subplots(figsize=(8.4, 10.6), dpi=140)
    outline_ax(ax)
    channels_ax(ax)
    harness_ax(ax, wires, lw=0.8)
    style(ax, (0, 146), (-2, 184),
          "v0.4i back tray, top view: wire channels and harness")
    dedupe_legend(ax, loc="lower right")
    ax.text(0.02, 0.01,
            "Shared troughs (shaded) for the HAT loom, the button west lanes and the lead corridor.\n"
            "One-sided ribs where a case wall already forms the other side. Reed post and lead channels unchanged.",
            transform=ax.transAxes, fontsize=6.5, va="bottom", color="#333")
    fig.tight_layout()
    p1 = OUT / "01_tray_channels_top.png"
    fig.savefig(p1, bbox_inches="tight")
    plt.close()

    # 2. Pico / SD / gauge close-up
    fig, ax = plt.subplots(figsize=(9.2, 8.0), dpi=140)
    outline_ax(ax)
    channels_ax(ax)
    harness_ax(ax, wires, lw=1.1)
    style(ax, (28, 112), (0, 100),
          "v0.4i close-up: Pico, SD shield and gauge, with channels")
    dedupe_legend(ax, loc="upper right")
    fig.tight_layout()
    p2 = OUT / "02_pico_sd_gauge_channels.png"
    fig.savefig(p2, bbox_inches="tight")
    plt.close()

    # 3. button spine close-up
    fig, ax = plt.subplots(figsize=(7.2, 10.2), dpi=140)
    outline_ax(ax)
    channels_ax(ax)
    harness_ax(ax, wires, lw=1.2)
    style(ax, (118, 144), (30, 145),
          "v0.4i close-up: button spine lanes, pillars and east power rib")
    dedupe_legend(ax, loc="upper left")
    fig.tight_layout()
    p3 = OUT / "03_button_spine_channels.png"
    fig.savefig(p3, bbox_inches="tight")
    plt.close()
    print(p1, p1.stat().st_size)
    print(p2, p2.stat().st_size)
    print(p3, p3.stat().st_size)


if __name__ == "__main__":
    main()
