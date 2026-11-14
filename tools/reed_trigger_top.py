#!/usr/bin/env python3
"""Top view of the reed, the v0.4h trigger and the nearest magnets.
Shows the glass centre line and the trigger magnet footprint, which stays 2 mm south of the centre.
"""
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

reed = (8.75, 91.0)
glass_l, glass_d = 14.2, 2.3
south_y, north_y = 91 - glass_l/2, 91 + glass_l/2  # 83.9, 98.1
trig = (8.75, 79.5)
mag_w, mag_l = 4.5, 19.0
mag_y0, mag_y1 = trig[1] - mag_l/2, trig[1] + mag_l/2  # 70, 89
L1, L2 = (9.75, 31.5), (9.75, 149.5)
case_x0, case_h = 3.7, 181.0

fig, ax = plt.subplots(figsize=(10.8, 12.6), dpi=130)
ax.add_patch(Rectangle((case_x0, 0), 20.5, case_h, fc='#f3f6f8', ec='#1d4d6b', lw=1.0, zorder=0))
ax.plot([case_x0, case_x0], [0, case_h], color='#1d4d6b', lw=2.0, zorder=1)
ax.text(case_x0 + 0.3, 176, 'left edge x 3.7', fontsize=7.5, color='#1d4d6b', va='top')

def bar(xy, fc, ec, z=3, alpha=1, lw=1.1):
    x, y = xy
    ax.add_patch(Rectangle((x - mag_w/2, y - mag_l/2), mag_w, mag_l,
                           fc=fc, ec=ec, lw=lw, zorder=z, alpha=alpha))

bar(L1, '#d8c6ea', '#4b1a6b')
bar(L2, '#d8c6ea', '#4b1a6b')
# trigger footprint, translucent so the south glass end shows
bar(trig, '#7b2dbe', '#2a0a40', z=5, alpha=0.4, lw=1.4)
# footprint outline emphasised
ax.plot([trig[0]-mag_w/2, trig[0]+mag_w/2, trig[0]+mag_w/2, trig[0]-mag_w/2, trig[0]-mag_w/2],
        [mag_y0, mag_y0, mag_y1, mag_y1, mag_y0], color='#2a0a40', lw=1.3, zorder=6)

ax.add_patch(FancyBboxPatch((reed[0]-glass_d/2, south_y), glass_d, glass_l,
                            boxstyle='round,pad=0,rounding_size=1.15',
                            fc='#e36b6b', ec='#7a1010', lw=1.2, zorder=8))
ax.plot([reed[0]], [reed[1]], 'k.', ms=5, zorder=9)
# glass centre line
ax.plot([1.8, 24.2], [reed[1], reed[1]], color='#7a1010', lw=1.0, ls='--', zorder=4)
ax.text(16.5, reed[1] + 1.3, 'glass centre  y 91', fontsize=7, color='#7a1010', va='bottom')
# 2 mm gap band between magnet north edge and centre
ax.add_patch(Rectangle((3.9, mag_y1), 16.8, reed[1]-mag_y1, fc='#cfe8c8', ec='none', alpha=0.55, zorder=2))
ax.plot([1.8, 24.2], [mag_y1, mag_y1], color='#2a0a40', lw=0.8, ls=':', zorder=4)
ax.text(16.5, (mag_y1+reed[1])/2, '2.0 mm clear', fontsize=7, color='#1b5e20', va='center')

for y in (south_y, north_y):
    ax.plot([reed[0]-2.4, reed[0]+2.4], [y, y], color='#7a1010', lw=0.7, ls=':', zorder=6)

def leader(xy, ytxt, color):
    ax.annotate('', xy=(25.2, ytxt), xytext=(xy[0] + 2.6, xy[1]),
                arrowprops=dict(arrowstyle='-', color=color, lw=0.7), zorder=4)

leader((L2[0]+mag_w/2, L2[1]), 149.5, '#4b1a6b')
leader((reed[0]+glass_d/2, north_y), 118.0, '#7a1010')
leader((reed[0]+glass_d/2, reed[1]), 100.0, '#7a1010')
leader((trig[0]+mag_w/2, mag_y1), 89.0, '#2a0a40')
leader((trig[0]+mag_w/2, trig[1]), 76.0, '#2a0a40')
leader((L1[0]+mag_w/2, L1[1]), 31.5, '#4b1a6b')

texts = [
    (149.5, '#4b1a6b',
     'L2 case (and cover mate C-L2) at (9.75, 149.5).\n'
     'To the north reed end: 51.47 mm 3D centre to centre,\n'
     '41.94 mm nearest edge. 0.11 mT (3.4% of the trigger\n'
     'field at that end), 0.11 AT.'),
    (118.0, '#7a1010',
     'North glass end, y 98.1. Not the driven end.\n'
     'Clearance to L2 is 51.4 mm in y, almost equal to\n'
     'the south end to L1 (52.4 mm).'),
    (100.0, '#7a1010',
     'Reed MKA14103 at (8.75, 91), 15 mm south of the\n'
     'old y 106. Glass 14.2 x 2.3, axis along Y, z 9.2.\n'
     'Dashed red line: glass centre.'),
    (89.0, '#2a0a40',
     'Trigger magnet north edge at y 89.0, which is 2.0 mm\n'
     'south of the glass centre. The 19 mm footprint\n'
     '(y 70 to 89, dotted box) stays off the middle.'),
    (76.0, '#2a0a40',
     'C-T trigger at (8.75, 79.5). Centre is 4.4 mm south\n'
     'of the south glass end (y 83.9). 5.20 mm from magnet\n'
     'bottom to glass top. 97.6 AT (N35) with the cover on.'),
    (31.5, '#4b1a6b',
     'L1 case (and cover mate C-L1) at (9.75, 31.5).\n'
     'To the south reed end: 52.47 mm 3D centre to centre,\n'
     '42.94 mm nearest edge. 0.10 mT, 0.11 AT.'),
    (12.0, '#1d4d6b',
     'Right magnets R1, R2 and mates at x 130.5: nearest\n'
     'edge 127 mm, field under 0.01 mT, AT near 0.\n'
     'Flip path (100 degrees about the right edge): the\n'
     'trigger keeps the same y, so it never sweeps over\n'
     'the glass middle, and it lifts up and to the right.\n'
     'Cover off: 0.01 AT (0.03 AT worst). Worst stray is\n'
     'L2 at the north end, 3.4% of the trigger field there.\n'
     'Pause still 2.8, outer face down. DRAFT, untested.'),
]
for y, color, t in texts:
    ax.text(25.6, y, t, fontsize=7.5, va='center', ha='left', color=color, zorder=9,
            linespacing=1.25,
            bbox=dict(boxstyle='round,pad=0.28', fc='white', ec=color, lw=0.5, alpha=0.95))

ax.text(3.9, L1[1], 'L1 case\nand C-L1', fontsize=7.5, ha='left', va='center', color='#4b1a6b', zorder=6)
ax.text(3.9, L2[1], 'L2 case\nand C-L2', fontsize=7.5, ha='left', va='center', color='#4b1a6b', zorder=6)

ax.set_xlim(1.5, 58)
ax.set_ylim(-3, 185)
ax.set_aspect('equal')
ax.set_xlabel('x (mm)')
ax.set_ylabel('y (mm)')
ax.set_title('v0.4h reed and trigger, top view (DRAFT, untested)\n'
             'Reed at (8.75, 91). Trigger footprint stays 2 mm south of the glass centre.', fontsize=11)
plt.tight_layout()
out = sys.argv[1] if len(sys.argv)>1 else '/tmp/reed_top.png'
plt.savefig(out, bbox_inches='tight')
print('saved', out)
