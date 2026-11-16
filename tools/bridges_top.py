#!/usr/bin/env python3
"""Top views of the v0.4j tray bridges and harness. Reads <tempdir>/v04j_wpts.json
and BRIDGE| lines from <tempdir>/v04j_echo.log. No em dashes in labels."""
import tempfile
import json, re
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch

WPT = Path(tempfile.gettempdir()) / "v04j_wpts.json"
LOG = Path(tempfile.gettempdir()) / "v04j_echo.log"
OUT = Path(__file__).resolve().parents[1] / "case" / "png"

X0, X1, H = 3.7, 142.4, 181.0
WALL = 2.0
POCKETS = [
    ("Pico", 36.0, 2.0, 21.4, 53.2, "#c5e1a8"),
    ("SD", 31.8, 63.5, 26.2, 27.9, "#90caf9"),
    ("HAT", 79.8, 57.2, 30.5, 65.0, "#ce93d8"),
    ("Amigo", 101.2, 142.8, 23.0, 35.0, "#ef9a9a"),
    ("gauge", 73.5, 151.28, 25.4, 20.32, "#ffe082"),
    ("insert", 10.4, 92.0, 60.4, 84.4, "#b0bec5"),
]
REED = (8.75, 91.0, 3.8, 26.9)
BOSSES = [(7.0, 14), (7.0, 50), (7.0, 167), (133.5, 52), (133.5, 131.7)]
BOSS_D = 6.4
PILLARS = [66.5, 82.5, 98.5, 114.5]
PILLAR_X, PILLAR_W = 133.5, 8.0
BOOT = (43.2, 15.9)
CARD = (3.7, 77.45 - 12.4 / 2 - 1.0, 31.8 - 3.7 + 0.2, 12.4 + 2.0)
GRP_COLOR = {
    "power": "#c62828", "epaper": "#6a1b9a", "gauge": "#ef6c00", "sd": "#1565c0",
    "buttons": "#2e7d32", "usb": "#00838f", "reed": "#ad1457", "battery": "#ff8f00",
}

def grp(wid):
    return {"P": "power", "H": "epaper", "G": "gauge", "S": "sd", "B": "buttons",
            "V": "usb", "R": "reed", "L": "battery"}[wid[0]]

def load_bridges():
    rows = []
    for m in re.finditer(r'BRIDGE\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|([^x]+)x([^"]+)', LOG.read_text()):
        rows.append((m.group(1), m.group(2), float(m.group(3)), float(m.group(4)), float(m.group(5)), float(m.group(6))))
    return rows

def outline(ax):
    ax.add_patch(Rectangle((X0, 0), X1 - X0, H, fill=False, lw=1.2, ec="black", zorder=5))
    ax.add_patch(Rectangle((X0 + WALL, WALL), (X1 - X0) - 2 * WALL, H - 2 * WALL,
                           fill=False, lw=0.5, ec="#666", ls="--", zorder=5))
    for name, x, y, w, l, c in POCKETS:
        ax.add_patch(Rectangle((x, y), w, l, fc=c, ec="#444", lw=0.4, alpha=0.55, zorder=2))
        ax.text(x + w / 2, y + l / 2, name, ha="center", va="center", fontsize=7,
                color="#333", zorder=3, clip_on=True)
    # JST plugs north of the gauge
    ax.add_patch(Rectangle((73.5 + 8.382 - 4, 171.60), 8, 3.0, fc="#ffe082", ec="#f9a825",
                           lw=0.5, hatch="////", alpha=0.85, zorder=3))
    ax.add_patch(Rectangle((73.5 + 17.018 - 4, 171.60), 8, 3.0, fc="#ffe082", ec="#f9a825",
                           lw=0.5, hatch="////", alpha=0.85, zorder=3))
    ax.add_patch(Rectangle((REED[0] - REED[2] / 2, REED[1] - REED[3] / 2),
                           REED[2], REED[3], fc="#f8bbd0", ec="#880e4f", lw=0.6, zorder=4))
    ax.text(REED[0] + 3.5, REED[1], "reed", fontsize=6, color="#880e4f", va="center", clip_on=True)
    for x, y in BOSSES:
        ax.add_patch(Circle((x, y), BOSS_D / 2, fc="#9e9e9e", ec="#424242", lw=0.4, zorder=4))
    for y in PILLARS:
        ax.add_patch(Rectangle((PILLAR_X - PILLAR_W / 2, y - PILLAR_W / 2),
                               PILLAR_W, PILLAR_W, fc="#8d6e63", ec="#4e342e", lw=0.4, zorder=4))
    ax.add_patch(Rectangle((CARD[0], CARD[1]), CARD[2], CARD[3],
                           fc="none", ec="#1565c0", lw=0.6, ls=":", zorder=4))
    ax.add_patch(Circle(BOOT, 2.0, fc="none", ec="#d32f2f", lw=0.7, zorder=5))
    ax.plot(*BOOT, "x", color="#d32f2f", ms=4, zorder=5)

def draw_wires(ax, wires):
    seen = set()
    for w in wires:
        g = grp(w["id"])
        lbl = g if g not in seen else None
        seen.add(g)
        pts = w["pts"]
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=GRP_COLOR[g], lw=0.8,
                solid_capstyle="round", alpha=0.9, zorder=6, label=lbl)

def draw_bridges(ax, bridges, labels=True):
    for name, along, cx, cy, ow, oh in bridges:
        if name in ("p_se", "p_ne"):
            x0, w, y0, l = 137.35, 140.55 - 137.35, cy - 1.5, 3.0
        elif name == "l_cell":
            # north hook: 3 mm along X, opening in Y plus the north leg only
            x0, w, y0, l = cx - 1.5, 3.0, cy - ow / 2, ow + 1.2
        elif name == "l_south":
            # west hook: 3 mm along Y, opening in X plus the west leg only
            x0, w, y0, l = cx - ow / 2 - 1.2, ow + 1.2, cy - 1.5, 3.0
        elif along == "y":
            x0, w, y0, l = cx - ow / 2 - 1.2, ow + 2.4, cy - 1.5, 3.0
        else:
            x0, w, y0, l = cx - 1.5, 3.0, cy - ow / 2 - 1.2, ow + 2.4
        ax.add_patch(Rectangle((x0, y0), w, l, fc="none", ec="#1565c0", lw=1.1, zorder=7))
        if labels:
            ax.text(x0 + w / 2, y0 + l + 1.2, name, ha="center", va="bottom", fontsize=5,
                    color="#1565c0", clip_on=True, zorder=8)

def style(ax, title):
    ax.set_aspect("equal")
    ax.set_xlabel("x (mm)")
    ax.set_ylabel("y (mm)")
    ax.set_title(title, fontsize=11)
    ax.grid(True, ls=":", lw=0.3, color="#bbb")

def legend(ax):
    h, lab = ax.get_legend_handles_labels()
    seen, H, L = {}, [], []
    for a, b in zip(h, lab):
        if b not in seen:
            seen[b] = 1
            H.append(a); L.append(b)
    H.append(Rectangle((0, 0), 1, 1, fc="none", ec="#1565c0", lw=1.1))
    L.append("bridge")
    ax.legend(H, L, loc="lower right", fontsize=6.5, framealpha=0.9)

def main():
    wires = json.loads(WPT.read_text())
    bridges = load_bridges()
    OUT.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(8.4, 10.8), dpi=140)
    outline(ax); draw_wires(ax, wires); draw_bridges(ax, bridges)
    ax.set_xlim(0, 146); ax.set_ylim(-2, 184)
    style(ax, "v0.4j tray: printed bridge loops and harness (study view, not a print)")
    legend(ax)
    fig.tight_layout()
    p1 = OUT / "01_tray_bridges_top.png"
    fig.savefig(p1, bbox_inches="tight")
    plt.close()

    fig, ax = plt.subplots(figsize=(9.2, 7.2), dpi=140)
    outline(ax); draw_wires(ax, wires); draw_bridges(ax, bridges, labels=True)
    ax.set_xlim(55, 130); ax.set_ylim(125, 182)
    style(ax, "v0.4j gauge area: pads south, JST north toward the cell")
    legend(ax)
    fig.tight_layout()
    p2 = OUT / "02_gauge_area.png"
    fig.savefig(p2, bbox_inches="tight")
    plt.close()
    print(p1, p1.stat().st_size)
    print(p2, p2.stat().st_size)

if __name__ == "__main__":
    main()
