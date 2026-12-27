# -*- coding: utf-8 -*-
"""SM_CopingTrim - pool edge coping module, 1.0 m, tile top with anti-slip inlays.

Convention: pool water side y<0, deck y>0, deck level z=0, module repeats along X.
"""
import sys, os, math
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_lib"))
import pool_lib as P

P.reset(samples=56)
tile = P.mat_tile("M_Tile_Coping", tile=P.CREAM, tile2=P.CREAM_D,
                  grout=P.GROUT, tw=0.20, th=0.20, mortar=0.006, rough=0.30, dirt=0.18)
dark = P._bsdf("M_Groove", (0.42, 0.40, 0.36, 1.0), 0.65)

L = 1.0        # module length along X
DEPTH = 0.35   # deck side depth along Y
H = 0.055      # coping sits 55 mm above deck
parts = []

# main slab: deck side y = +0.35 .. water side y = 0
parts.append(P.box("slab", L, DEPTH, H, (0.0, DEPTH * 0.5, 0.0), tile,
                   bevel=0.006, segs=2))
# bull-nose over the water edge (quarter round read as a half cylinder)
parts.append(P.cyl("nose", 0.0275, L, (0.0, 0.0, H - 0.0275), axis='X', segs=40,
                   mat=tile, bevel=0.003, origin='center'))
# underside drip notch shadow line
parts.append(P.box("drip", L - 0.004, 0.012, 0.010, (0.0, 0.014, H - 0.052), dark))
# anti-slip inlay grooves along the walking face
for i, y in enumerate((0.10, 0.175, 0.25)):
    parts.append(P.box("grip_%d" % i, L - 0.06, 0.014, 0.006,
                       (0.0, y, H - 0.003), dark))
# end joint shadow (module seam stays readable when tiled)
for sx in (-1, 1):
    parts.append(P.box("seam_%d" % sx, 0.004, DEPTH, H - 0.006,
                       (sx * (L * 0.5 - 0.002), DEPTH * 0.5, 0.003), dark))

P.finalize("SM_CopingTrim", parts, tags=["pool", "trim", "modular", "tile"],
           notes="1.0 m module, repeats along X; deck at z=0, water side y<0, coping top z=+0.055.",
           floor_z=0.0, view=(1.15, -1.0, 0.62))
print("DONE CopingTrim")
