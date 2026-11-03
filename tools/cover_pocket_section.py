#!/usr/bin/env python3
"""Draws the v0.4f cover pocket section (print pose, inner face on the bed) from the real print STL (slice at y = 31.5 through the pocket centre) with the dimensions labelled.
Usage: cover_pocket_section.py print/cover.stl out.png"""
import sys, trimesh, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
stl, out = sys.argv[1], sys.argv[2]
SKIN, POCK, ROOF, MAGT = 1.4, 1.8, 1.0, 1.65
PW, MW, CX = 5.1, 4.5, 9.75
m = trimesh.load(stl)
# print pose (inner face on the bed, no flip): the mate L1 is at y 31.5
sec = m.section(plane_origin=[0, 31.5, 0], plane_normal=[0, 1, 0])
fig, ax = plt.subplots(figsize=(13, 6.2), dpi=130)
x0, x1 = CX - 6.05, CX + 6.25   # body starts at x 3.7, drawn to x 16.0 (cut off with a break line)
# solid body between the cut lines, drawn from the slice outline
p2, T = sec.to_planar()
for poly in p2.polygons_full:
    xy = np.array(poly.exterior.coords)
    pts3 = trimesh.transformations.transform_points(np.c_[xy, np.zeros(len(xy))], T)
    ax.fill(pts3[:, 0], pts3[:, 2], fc='#cfe3ee', ec='#1d4d6b', lw=1.6, zorder=2)
    for h in poly.interiors:
        a = np.array(h.coords); q = trimesh.transformations.transform_points(np.c_[a, np.zeros(len(a))], T)
        ax.fill(q[:, 0], q[:, 2], fc='white', ec='#1d4d6b', lw=1.6, zorder=3)
zb = SKIN
ax.add_patch(Rectangle((CX - MW / 2, zb), MW, MAGT, fc='#b46ad8', ec='#4b1a6b', lw=1.4, zorder=4))
ax.text(CX, zb + MAGT / 2, 'magnet 4.5 x 1.65 (19 long)', ha='center', va='center', fontsize=9, color='white', zorder=5)
# 0.2 mm layer lines
for k in range(0, 22):
    ax.plot([x0, x1], [k * 0.2] * 2, color='#9bb7c7', lw=0.4, zorder=1)
ax.plot([x0, x1], [SKIN + POCK] * 2, color='#d62728', lw=1.2, ls='--', zorder=6)
ax.text(3.9, SKIN + POCK + 0.12, 'PAUSE at h 3.2 (magnets in)', color='#d62728', fontsize=11, va='center', fontweight='bold')
def dim(x, za, zb_, txt, side=1, off=0.0):
    ax.annotate('', xy=(x, za), xytext=(x, zb_), arrowprops=dict(arrowstyle='<->', color='k', lw=1))
    ax.text(x + side * 0.15, (za + zb_) / 2, txt, fontsize=10, va='center', ha='left' if side > 0 else 'right', zorder=9)
xl = 3.2
dim(xl, 0, SKIN, 'skin 1.4 (7 layers)', -1)
dim(xl, SKIN, SKIN + POCK, 'pocket 1.8 (9 layers)', -1)
dim(xl, SKIN + POCK, 4.2, 'roof 1.0 (1 bridge + 4 solid)', -1)
xr = 13.9
dim(xr, 0, 4.2, 'total 4.2', 1)
dim(CX + MW / 2 + 0.6, SKIN + MAGT, SKIN + POCK, '', 1)
ax.annotate('air gap 0.15\n(above the magnet)', xy=(CX + MW / 2 + 0.6, SKIN + MAGT + 0.07), xytext=(13.0, 1.0), fontsize=9, arrowprops=dict(arrowstyle='->', lw=0.8), zorder=9)
ax.annotate('', xy=(CX - PW / 2, 0.6), xytext=(CX + PW / 2, 0.6), arrowprops=dict(arrowstyle='<->', color='k', lw=1))
ax.text(CX, 0.7, 'pocket width 5.1', ha='center', va='bottom', fontsize=10)
ax.annotate('', xy=(CX - PW / 2, SKIN + 0.3), xytext=(CX - MW / 2, SKIN + 0.3), arrowprops=dict(arrowstyle='<->', color='k', lw=0.8))
ax.text(CX - PW / 2 - 0.15, SKIN + 0.35, '0.3 per side', fontsize=8, ha='right', zorder=9)
ax.text(CX - 3.5, 4.2 + 0.25, 'bridge span 5.1 over the pocket, first roof layer is z 3.2 to 3.4 (check on the coupon, TPU bridges sag)', ha='center', fontsize=9)
ax.text(-9.3, -0.65, 'BED (inner face, sits on the lid). Print pose, section at the mate pocket (x 9.75, y 31.5), clear TPU, 0.2 mm layers.', fontsize=9)
ax.text(CX - 3.5, 4.2 + 0.75, 'outer face (cosmetic, last layer)', ha='center', fontsize=9, color='#555')
ax.set_xlim(-9.5, 17.5); ax.set_ylim(-1.0, 5.6); ax.set_aspect('equal'); ax.set_xticks(range(0, 18, 2))
ax.set_xlabel('x (mm)'); ax.set_ylabel('print height h (mm)')
ax.set_title('v0.4f cover magnet pocket, section (DRAFT, untested)', fontsize=13)
ax.add_patch(Rectangle((16.0, -2), 5, 9, fc='white', ec='none', zorder=8))
ax.plot([16.0, 16.0], [0, 4.2], color='k', lw=1, ls=':'); ax.text(16.1, 0.1, 'cut', fontsize=8)
plt.tight_layout(); plt.savefig(out, bbox_inches="tight"); print('saved', out)
