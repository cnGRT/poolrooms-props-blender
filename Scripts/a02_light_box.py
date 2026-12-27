# -*- coding: utf-8 -*-
"""SM_LightBox - recessed ceiling strip light, 1.20 x 0.18 x 0.10 m.

Convention: ceiling face z=0, housing embeds toward +z into the slab;
diffuser flush at z=0, pivot at diffuser centre (x=0, y=0, z=0).
"""
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_lib"))
import pool_lib as P

P.reset(samples=56)
steel = P.mat_steel("M_Stainless")
housing_mat = P.mat_paint("M_Paint_Housing", (0.30, 0.31, 0.32, 1.0), 0.50)
emit = P.mat_emit("M_Acrylic_Lit", P.ACRYLIC, 7.0)

L, W, D, FW = 1.20, 0.18, 0.10, 0.018
parts = []

# aluminium perimeter frame: two long rails + two end bars
for sy in (-1, 1):
    parts.append(P.box("frame_long_%d" % sy, L, FW, D,
                        (0.0, sy * (W / 2 - FW / 2), 0.0), steel,
                        bevel=0.003, segs=2))
for sx in (-1, 1):
    parts.append(P.box("frame_end_%d" % sx, FW, W - 2 * FW, D,
                        (sx * (L / 2 - FW / 2), 0.0, 0.0), steel,
                        bevel=0.003, segs=2))

# enclosed housing above the diffuser (top at z = 0.096)
parts.append(P.box("housing", L - 0.012, W - 0.012, D - 0.010,
                    (0.0, 0.0, 0.006), housing_mat, bevel=0.002, segs=1))

# milky acrylic diffuser flush with the ceiling face z=0, visible face down
parts.append(P.box("diffuser", L - 2 * FW, W - 2 * FW, 0.006,
                    (0.0, 0.0, 0.0), emit, bevel=0.002, segs=2))

# two cooling ribs on the back (top) of the housing
for sy in (-1, 1):
    parts.append(P.box("rib_%d" % sy, L - 2 * FW, 0.012, 0.016,
                        (0.0, sy * 0.035, D - 0.004), steel,
                        bevel=0.002, segs=1))

# four spring clips: side plate + top hook, two per long side
for sx in (-1, 1):
    for sy in (-1, 1):
        x = sx * (L / 2 - 0.12)
        parts.append(P.box("clip_plate_%d_%d" % (sx, sy), 0.055, 0.004, 0.032,
                            (x, sy * (W / 2 - 0.002), 0.045), steel,
                            bevel=0.0015, segs=1))
        parts.append(P.box("clip_hook_%d_%d" % (sx, sy), 0.055, 0.014, 0.004,
                            (x, sy * (W / 2 - 0.006), 0.075), steel,
                            bevel=0.0015, segs=1))

P.finalize("SM_LightBox", parts, tags=["pool", "lighting", "ceiling", "recessed"],
           notes="Pivot: diffuser centre (x=0,y=0,z=0); ceiling face z=0, housing extends +z into slab; 1.20 x 0.18 x 0.10 m; diffuser = M_Acrylic_Lit emission strength 7.0; two cooling ribs, four spring clips.",
           pivot="diffuser centre, ceiling plane z=0", floor=False,
           floor_z=0.0, view=(0.25, -0.50, -1.0))
print("DONE LightBox")
