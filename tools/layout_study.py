#!/usr/bin/env python3
"""v0.4i layout study: current vs proposed (gauge in the north courtyard).
Same style as tools/channels_top.py. No em dashes in labels."""
import tempfile
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch
from matplotlib.lines import Line2D

WPT = Path(tempfile.gettempdir()) / "v04i_wpts.json"
OUT = Path(__file__).resolve().parents[1] / "case" / "png" / "10_layout_study.png"

X0, X1, H = 3.7, 142.4, 181.0
WALL = 2.0
GLASS_X1 = 124.4

# current pockets (board / insert footprints)
CUR = [
    ("Pico", 36.0, 2.0, 21.4, 53.2, "#c5e1a8"),
    ("SD", 31.8, 63.5, 26.2, 27.9, "#90caf9"),
    ("HAT", 79.8, 57.2, 30.5, 65.0, "#ce93d8"),
    ("Amigo", 101.2, 142.8, 23.0, 35.0, "#ef9a9a"),
    ("gauge", 86.0, 10.5, 20.26, 25.53, "#ffe082"),
    ("insert", 10.4, 92.0, 60.4, 84.4, "#b0bec5"),
]
# proposed: same, gauge moved and rotated (25.53 in x, 20.26 in y)
GX0, GY0, GW, GL = 73.5, 155.8, 25.53, 20.26
PROP = [
    ("Pico", 36.0, 2.0, 21.4, 53.2, "#c5e1a8"),
    ("SD", 31.8, 63.5, 26.2, 27.9, "#90caf9"),
    ("HAT", 79.8, 57.2, 30.5, 65.0, "#ce93d8"),
    ("Amigo", 101.2, 142.8, 23.0, 35.0, "#ef9a9a"),
    ("gauge", GX0, GY0, GW, GL, "#ffe082"),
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
    "power": "#c62828",
    "epaper": "#6a1b9a",
    "gauge": "#ef6c00",
    "sd": "#1565c0",
    "buttons": "#2e7d32",
    "usb": "#00838f",
    "reed": "#ad1457",
    "battery": "#ff8f00",
}

def grp(wid):
    return {"P": "power", "H": "epaper", "G": "gauge", "S": "sd", "B": "buttons",
            "V": "usb", "R": "reed", "L": "battery"}[wid[0]]


def outline(ax, pockets, show_courtyard=False):
    ax.add_patch(Rectangle((X0, 0), X1 - X0, H, fill=False, lw=1.2, ec="black", zorder=5))
    ax.add_patch(Rectangle((X0 + WALL, WALL), (X1 - X0) - 2 * WALL, H - 2 * WALL,
                           fill=False, lw=0.5, ec="#666", ls="--", zorder=5))
    ax.plot([GLASS_X1, GLASS_X1], [0, H], color="#888", ls=":", lw=0.7, zorder=4)
    if show_courtyard:
        ax.add_patch(Rectangle((70.8, 122.2), 101.2 - 70.8, 179.0 - 122.2,
                               fc="#fff8e1", ec="#f9a825", lw=0.8, ls="--",
                               alpha=0.45, zorder=1))
    for name, x, y, w, l, c in pockets:
        ax.add_patch(Rectangle((x, y), w, l, fc=c, ec="#444", lw=0.4, alpha=0.55, zorder=2))
        ax.text(x + w / 2, y + l / 2, name, ha="center", va="center",
                fontsize=7, color="#333", zorder=3, clip_on=True)
    ax.add_patch(Rectangle((REED[0] - REED[2] / 2, REED[1] - REED[3] / 2),
                           REED[2], REED[3], fc="#f8bbd0", ec="#880e4f", lw=0.6, zorder=4))
    ax.text(REED[0] + 3.5, REED[1], "reed", fontsize=6, color="#880e4f",
            va="center", clip_on=True)
    for x, y in BOSSES:
        ax.add_patch(Circle((x, y), BOSS_D / 2, fc="#9e9e9e", ec="#424242", lw=0.4, zorder=4))
    for y in PILLARS:
        ax.add_patch(Rectangle((PILLAR_X - PILLAR_W / 2, y - PILLAR_W / 2),
                               PILLAR_W, PILLAR_W, fc="#8d6e63", ec="#4e342e", lw=0.4, zorder=4))
    ax.add_patch(Rectangle((CARD[0], CARD[1]), CARD[2], CARD[3],
                           fc="none", ec="#1565c0", lw=0.6, ls=":", zorder=4))
    ax.add_patch(Circle(BOOT, 2.0, fc="none", ec="#d32f2f", lw=0.7, zorder=5))
    ax.plot(*BOOT, "x", color="#d32f2f", ms=4, zorder=5)
    ax.add_patch(Rectangle((35.0, 46), 23.4, 9, fc="none", ec="#c62828", lw=0.5, ls="--", zorder=4))


def draw_pts(ax, pts, color, lw=0.9, zorder=6):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, color=color, lw=lw, solid_capstyle="round", alpha=0.9, zorder=zorder)


def current_wires(ax, wires):
    seen = set()
    for w in wires:
        g = grp(w["id"])
        lbl = g if g not in seen else None
        seen.add(g)
        pts = w["pts"]
        ax.plot([p[0] for p in pts], [p[1] for p in pts],
                color=GRP_COLOR[g], lw=0.8, solid_capstyle="round",
                alpha=0.9, zorder=6, label=lbl)


def proposed_wires(ax, wires):
    # keep all but L and G (and a slightly tweaked V03)
    seen = set()
    for w in wires:
        if w["id"].startswith("L") or w["id"].startswith("G") or w["id"] == "V03":
            continue
        g = grp(w["id"])
        lbl = g if g not in seen else None
        seen.add(g)
        pts = w["pts"]
        ax.plot([p[0] for p in pts], [p[1] for p in pts],
                color=GRP_COLOR[g], lw=0.8, solid_capstyle="round",
                alpha=0.9, zorder=6, label=lbl)
    # short cell leads, two stacked so draw once thick then once offset
    pad = (GX0 + GW / 2, GY0 + GL)
    cell = [(61.6, 176.4), (pad[0], 176.4), pad]
    plug = (GX0 + GW / 2, GY0 - 1.93)
    jumper = [plug, (plug[0], 141.8), (110.6, 141.8)]
    draw_pts(ax, cell, GRP_COLOR["battery"], lw=2.0)
    draw_pts(ax, jumper, GRP_COLOR["battery"], lw=2.0)
    ax.plot([], [], color=GRP_COLOR["battery"], lw=2.0, label="battery")
    # gauge trunk (5 signals, sketched as a shared run)
    trunk = [(59.5, 20.0), (72.5, 20.0), (72.5, GY0 + GL), (GX0 + 8, GY0 + GL)]
    # a couple of Pico starts
    for st in [(62.4, 12.7), (56.2, 23.2), (37.2, 19.3), (56.2, 33.3)]:
        draw_pts(ax, [st, (72.5, st[1]), (72.5, GY0 + GL), (GX0 + 12, GY0 + GL)],
                 GRP_COLOR["gauge"], lw=0.8)
    ax.plot([], [], color=GRP_COLOR["gauge"], lw=0.8, label="gauge")
    # V03 leaves the Amigo south of the gauge plugs, then down the loom
    v03 = [(102.8, 160.5), (102.8, 150.0), (72.5, 150.0), (72.5, 24.4), (37.2, 24.4)]
    draw_pts(ax, v03, GRP_COLOR["usb"], lw=0.9)
    # tie-down anchors at main bends (hooks / slotted bridges)
    anchors = [
        (59.5, 20.0), (72.5, 55.0), (72.5, 120.0), (72.5, 160.0),
        (80.8, 43.5), (124.4, 43.5), (139.6, 20.0), (139.6, 130.0),
        (61.6, 176.4), (plug[0], 150.0),
    ]
    for x, y in anchors:
        ax.plot(x, y, marker="s", ms=4, mfc="none", mec="#333", mew=0.7, zorder=7)
    ax.plot([], [], marker="s", ms=4, mfc="none", mec="#333", mew=0.7,
            ls="none", label="tie-down")


def style(ax, title):
    ax.set_aspect("equal")
    ax.set_xlim(0, 146)
    ax.set_ylim(-2, 184)
    ax.set_xlabel("x (mm)")
    ax.set_ylabel("y (mm)")
    ax.set_title(title, fontsize=11)
    ax.grid(True, ls=":", lw=0.3, color="#bbb")


def legend(ax, loc="lower right"):
    h, lab = ax.get_legend_handles_labels()
    seen = {}
    H, L = [], []
    for a, b in zip(h, lab):
        if b not in seen:
            seen[b] = 1
            H.append(a)
            L.append(b)
    ax.legend(H, L, loc=loc, fontsize=6.5, framealpha=0.9, title="routes", title_fontsize=7)


def main():
    wires = json.loads(WPT.read_text())
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig, axs = plt.subplots(1, 2, figsize=(13.6, 9.6), dpi=140)
    outline(axs[0], CUR)
    current_wires(axs[0], wires)
    style(axs[0], "Current v0.4i: gauge in the south band, long 24 AWG leads")
    legend(axs[0], loc="lower right")

    outline(axs[1], PROP, show_courtyard=True)
    # plugs hatched south of the gauge
    axs[1].add_patch(Rectangle((GX0, GY0 - 1.93), GW, 1.93,
                               fc="#ffe082", ec="#f9a825", lw=0.5, hatch="////",
                               alpha=0.8, zorder=3))
    axs[1].text(GX0 + GW / 2, GY0 - 3.4, "plugs S", ha="center", fontsize=6,
                color="#795548", clip_on=True)
    proposed_wires(axs[1], wires)
    style(axs[1], "Proposed: gauge north of the HAT, pads N, plugs S, short leads")
    legend(axs[1], loc="lower right")
    fig.suptitle("Pi Reader v0.4i layout study (study only, not a print)", fontsize=13, y=0.995)
    fig.tight_layout(rect=(0, 0.10, 1, 0.98))
    fig.text(0.26, 0.015,
             "L01 to L04: 680 mm routed. Gauge at x 86 to 106, y 10.5 to 36.\n"
             "Dotted vertical line is the glass edge at x 124.4. Cross is BOOTSEL.",
             ha="center", va="bottom", fontsize=7, color="#333")
    fig.text(0.76, 0.015,
             "Gauge board x 73.5 to 99.0, y 155.8 to 176.1. L group about 123 mm (550 mm shorter).\n"
             "G group about 954 mm (726 mm longer). Squares are tie-down anchors, not per-wire channels.\n"
             "Pico, SD, reed and Amigo stay put. Hatched yard is the courtyard (x 70.8 to 101.2, y 122 to 179).",
             ha="center", va="bottom", fontsize=7, color="#333")
    fig.savefig(OUT, bbox_inches="tight")
    plt.close()
    print(OUT, OUT.stat().st_size)


if __name__ == "__main__":
    main()
