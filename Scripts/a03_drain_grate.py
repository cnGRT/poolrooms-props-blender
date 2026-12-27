# -*- coding: utf-8 -*-
"""SM_DrainGrate - pool-floor drainage grate, 0.6 x 0.6 m.

Convention: mounting face z=0 (bottom face centre = pivot), bars recessed
0.015 m below the frame top. Frame bar width 0.03 m, frame height 0.06 m;
10 round bars O0.02 span the 0.54 m clear opening; 4 countersunk bolts in
the frame corners.
"""
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_lib"))
import pool_lib as P

P.reset(samples=56)
steel = P.mat_steel("M_Stainless")

SIZE = 0.60
BAR_W = 0.030
FRAME_H = 0.060
OPEN = SIZE - 2 * BAR_W          # 0.54 clear
N_BARS = 10
BAR_R = 0.010                   # O0.02
RECESS = 0.015


def hcyl(name, r, h, loc, axis='Z', segs=20, mat=None, r2=None, bevel=0.0):
    """Centred cylinder (pool_lib cyl treats loc as base-centre along its axis)."""
    off = {'X': (h / 2, 0.0, 0.0), 'Y': (0.0, h / 2, 0.0),
           'Z': (0.0, 0.0, h / 2)}[axis]
    L = (loc[0] - off[0], loc[1] - off[1], loc[2] - off[2])
    return P.cyl(name, r, h, L, axis=axis, segs=segs, mat=mat, r2=r2,
                 bevel=bevel)


parts = []

# ---- frame: two bars along X, two along Y ----
for sy in (-1, 1):
    parts.append(P.box("frame_x_%d" % sy, SIZE, BAR_W, FRAME_H,
                       (0.0, sy * (SIZE / 2 - BAR_W / 2), 0.0),
                       mat=steel, bevel=0.002, segs=1))
for sx in (-1, 1):
    parts.append(P.box("frame_y_%d" % sx, BAR_W, OPEN, FRAME_H,
                       (sx * (SIZE / 2 - BAR_W / 2), 0.0, 0.0),
                       mat=steel, bevel=0.002, segs=1))

# ---- recessed flat bars 0.02 thick, spanning X, top at FRAME_H - RECESS ----
bar_z = FRAME_H - RECESS - BAR_R
for i in range(N_BARS):
    y = -OPEN / 2 + OPEN / N_BARS * (i + 0.5)
    parts.append(P.box("bar_%d" % i, OPEN, 0.020, 0.020,
                        (0.0, y, bar_z), mat=steel, bevel=0.001, segs=1,
                        origin='center'))

# ---- 4 countersunk corner bolts (cone: wide under, narrow top) ----
bolt_xy = SIZE / 2 - BAR_W / 2
for sx in (-1, 1):
    for sy in (-1, 1):
        parts.append(hcyl("bolt_%d_%d" % (sx, sy), 0.0095, 0.010,
                          (sx * bolt_xy, sy * bolt_xy, FRAME_H - 0.005),
                          axis='Z', segs=10, mat=steel, r2=0.005, bevel=0.001))

P.finalize("SM_DrainGrate", parts, tags=["pool", "metal", "drain", "grate", "floor"],
           notes=("pivot: bottom face centre on pool floor z=0; outer frame 0.60x0.60x0.060, "
                  "bar width 0.030; 10xO0.02 bars recessed 0.015 below frame top; "
                  "4 countersunk bolts at corners."),
           pivot="bottom face centre, z=0",
           floor_z=0.0, view=(0.7, -0.7, 0.8), lens=58.0)
print("DONE DrainGrate")
