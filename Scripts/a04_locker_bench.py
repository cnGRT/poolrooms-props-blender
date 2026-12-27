# -*- coding: utf-8 -*-
"""SM_LockerBench - changing-room bench, 1.80 x 0.38 x 0.45 m.

Convention: free-standing, pivot at bottom-face centre z=0; length along X,
width along Y. Five white slats over two stainless crossbeams, four round
legs, rubber feet.
"""
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_lib"))
import pool_lib as P

P.reset(samples=56)
steel = P.mat_steel("M_Stainless")
slat_mat = P.mat_paint("M_Paint_SlatWhite", P.WHITE_PAINT, 0.32)
rubber = P._bsdf("M_Rubber", P.RUBBER, 0.62)

BL, BW, BH = 1.80, 0.38, 0.45
SLAT_W, SLAT_T, GAP = 0.065, 0.020, 0.015
parts = []

# five lengthwise slats, top face at z = BH
span = 5 * SLAT_W + 4 * GAP
y0 = -span / 2 + SLAT_W / 2
for i in range(5):
    y = y0 + i * (SLAT_W + GAP)
    parts.append(P.box("slat_%d" % i, BL, SLAT_W, SLAT_T,
                        (0.0, y, BH - SLAT_T), slat_mat,
                        bevel=0.0015, segs=1))

# two stainless crossbeams under the slats, running across the width
BEAM = 0.05
for sx in (-1, 1):
    parts.append(P.box("beam_%d" % sx, BEAM, BW - 0.08, BEAM,
                        (sx * 0.72, 0.0, BH - SLAT_T - BEAM), steel,
                        bevel=0.001, segs=1))

# four inset round legs + rubber feet
LEG_H = BH - SLAT_T - BEAM - 0.02
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = sx * 0.72, sy * 0.12
        parts.append(P.cyl("leg_%d_%d" % (sx, sy), 0.020, LEG_H,
                            (x, y, 0.02), axis='Z', segs=12, mat=steel))
        parts.append(P.cyl("foot_%d_%d" % (sx, sy), 0.025, 0.020,
                            (x, y, 0.0), axis='Z', segs=12, mat=rubber))

P.finalize("SM_LockerBench", parts, tags=["pool", "bench", "locker", "furniture"],
           notes="Free-standing; pivot bottom-face centre z=0; 1.80 x 0.38 x 0.45 m; 5 white slats (0.065 wide, 0.015 gap), 2 steel beams 0.05 x 0.05, 4 legs R0.020 inset, rubber feet R0.025.",
           pivot="bottom-face centre, z=0", floor=True,
           floor_z=0.0, view=(1.10, -1.05, 0.42))
print("DONE LockerBench")
