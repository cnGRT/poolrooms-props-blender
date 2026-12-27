# -*- coding: utf-8 -*-
"""SM_PoolLadder - stainless steel pool entry ladder (3 treads).

Convention: pool wall face at y=0, pool interior at y<0, deck at y>0,
deck level z=0. Origin sits on the deck edge centre, so the asset can be
dropped onto a pool edge with no offset.
"""
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_lib"))
import pool_lib as P

P.reset(samples=56)
steel = P.mat_steel("M_Stainless")
rubber = P._bsdf("M_Rubber", P.RUBBER, 0.62)

W = 0.62          # rail centre spacing
RAIL_R = 0.021
parts = []

for sx in (-1, 1):
    x = sx * W * 0.5
    # hand grip above the deck -> over the coping -> straight down the wall
    pts = [(x, 0.32, 0.44), (x, 0.255, 0.50), (x, 0.10, 0.505),
           (x, -0.09, 0.45), (x, -0.145, 0.28), (x, -0.145, -0.20),
           (x, -0.145, -0.99)]
    parts.append(P.pipe("rail_%d" % sx, pts, RAIL_R, steel, resolution=6, tube_segs=12))
    # wall anchors
    for z in (-0.18, -0.70):
        parts.append(P.box("anchor_%d_%d" % (sx, int(z * 100)), 0.09, 0.055, 0.075,
                           (x, -0.085, z - 0.037), mat=steel, bevel=0.004, segs=2))
        parts.append(P.cyl("anchor_bolt_%d_%d" % (sx, int(z * 100)), 0.010, 0.028,
                           (x, -0.02, z), axis='Y', mat=steel, segs=14))
    # deck escutcheon where the rail passes the coping
    parts.append(P.cyl("escutcheon_%d" % sx, 0.045, 0.012,
                       (x, 0.06, 0.492), mat=steel, segs=32, bevel=0.002))

for i, z in enumerate((-0.24, -0.54, -0.84)):
    parts.append(P.box("tread_%d" % i, W - 0.02, 0.165, 0.026,
                       (0.0, -0.145, z), mat=steel, bevel=0.005, segs=2))
    for k in range(3):
        parts.append(P.box("rib_%d_%d" % (i, k), W - 0.07, 0.013, 0.009,
                           (0.0, -0.085 - k * 0.05, z + 0.024), mat=rubber,
                           bevel=0.002, segs=1))
    for sx in (-1, 1):
        parts.append(P.box("brk_%d_%d" % (i, sx), 0.052, 0.05, 0.034,
                           (sx * (W * 0.5 - 0.026), -0.145, z - 0.004),
                           mat=steel, bevel=0.004, segs=2))

P.finalize("SM_PoolLadder", parts, tags=["pool", "metal", "entry", "interactive"],
           notes="Deck edge = y0/z0; rails run to y=-0.145, treads at z=-0.24/-0.54/-0.84. Wall face at y=0.",
           floor_z=0.0, floor=False, view=(1.0, -1.15, 0.45))
print("DONE PoolLadder")
