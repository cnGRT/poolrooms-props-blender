# -*- coding: utf-8 -*-
"""SM_ShowerSet - wall-mounted exposed shower mixer set.

Convention: wall face y=0, fixture protrudes +y, floor z=0. Riser O0.030 at
y=0.055, z=1.00..2.05, held by two wall brackets; O0.070 wall escutcheon and
hex union at the riser foot; mixer body O0.055 x 0.14 along Y at z=1.05 with
two cross handles; gooseneck to an O0.20 head drooped 15 deg at (0,0.28,2.02).
"""
import sys, os, math
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_lib"))
import pool_lib as P

P.reset(samples=56)
steel = P.mat_steel("M_Stainless")
rubber = P._bsdf("M_Rubber", P.RUBBER, 0.62)
ceramic = P._bsdf("M_Ceramic", (0.930, 0.920, 0.895, 1.0), rough=0.18, ior=1.5)

RISER_Y = 0.055
parts = []


def ccyl(name, r, h, loc, axis='Z', segs=16, mat=None, r2=None, bevel=0.0,
         rot=(0.0, 0.0, 0.0)):
    off = {'X': (h / 2, 0.0, 0.0), 'Y': (0.0, h / 2, 0.0),
           'Z': (0.0, 0.0, h / 2)}[axis]
    L = (loc[0] - off[0], loc[1] - off[1], loc[2] - off[2])
    return P.cyl(name, r, h, L, axis=axis, segs=segs, mat=mat, r2=r2,
                 bevel=bevel, rot=rot)


# ---- riser z 1.00 -> 2.05 ----
parts.append(P.cyl("riser", 0.015, 2.05 - 1.00, (0.0, RISER_Y, 1.00),
                   axis='Z', segs=14, mat=steel, bevel=0.002))

# ---- two wall brackets bridging wall y=0 to the riser ----
for i, bz in enumerate((1.35, 1.80)):
    parts.append(P.box("bracket_%d" % i, 0.040, RISER_Y, 0.060,
                        (0.0, RISER_Y / 2.0, bz), mat=steel, bevel=0.003, segs=2,
                        origin='center'))

# ---- wall escutcheon O0.070 at riser foot + hex union ----
parts.append(ccyl("escutcheon", 0.035, 0.012, (0.0, 0.006, 1.00),
                  axis='Y', segs=24, mat=steel, bevel=0.002))
parts.append(ccyl("hex_union", 0.014, 0.030, (0.0, 0.032, 1.00),
                  axis='Y', segs=6, mat=steel, bevel=0.001))

# ---- mixer body O0.055 x 0.14, wall -> y=0.14, z=1.05 ----
parts.append(ccyl("mixer_body", 0.0275, 0.140, (0.0, 0.070, 1.05),
                  axis='Y', segs=20, mat=steel, bevel=0.003))

# ---- two cross handles: stem + two crossed bars + centre knob ----
for sx in (-1, 1):
    hx = sx * 0.085
    parts.append(ccyl("stem_%d" % sx, 0.010, 0.055, (sx * 0.0575, 0.075, 1.05),
                      axis='X', segs=12, mat=steel, bevel=0.002))
    parts.append(ccyl("cross_y_%d" % sx, 0.008, 0.090, (hx, 0.075, 1.05),
                      axis='Y', segs=12, mat=ceramic))
    parts.append(ccyl("cross_z_%d" % sx, 0.008, 0.090, (hx, 0.075, 1.05),
                      axis='Z', segs=12, mat=ceramic))
    parts.append(ccyl("knob_%d" % sx, 0.015, 0.020, (hx, 0.075, 1.05),
                      axis='X', segs=14, mat=steel, bevel=0.002))

# ---- gooseneck: riser top out toward +y to the head ----
neck = [(0.0, RISER_Y, 2.02), (0.0, RISER_Y, 2.075),
        (0.0, 0.120, 2.100), (0.0, 0.200, 2.080),
        (0.0, 0.245, 2.045), (0.0, 0.280, 2.035)]
parts.append(P.pipe("gooseneck", neck, 0.015, steel, resolution=3, tube_segs=10))

# ---- shower head O0.20, underside tilted 15 deg toward +y ----
head = (0.0, 0.280, 2.020)
tilt = math.radians(15.0)
parts.append(ccyl("head_disc", 0.100, 0.025, head, axis='Z', segs=28,
                  mat=steel, bevel=0.004, rot=(-tilt, 0.0, 0.0)))
nz = 0.014
nz_loc = (head[0], head[1] - math.sin(tilt) * nz, head[2] - math.cos(tilt) * nz)
parts.append(ccyl("head_nozzle", 0.092, 0.004, nz_loc, axis='Z', segs=24,
                  mat=rubber, rot=(-tilt, 0.0, 0.0)))

P.finalize("SM_ShowerSet", parts, tags=["pool", "metal", "shower", "fixture", "wall"],
           notes=("pivot: wall face y=0, floor z=0; riser O0.030 at y=0.055 z=1.00..2.05 with "
                  "two wall brackets; O0.070 foot escutcheon + hex union; mixer O0.055x0.14 "
                  "along Y at z=1.05, cross handles at x=+-0.085/y=0.075; head O0.20 at "
                  "(0,0.28,2.02) drooped 15 deg toward +y."),
           pivot="wall face y=0, floor z=0",
           floor_z=0.0, view=(0.85, 1.0, 0.30), lens=50.0)
print("DONE ShowerSet")
