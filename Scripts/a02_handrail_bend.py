# -*- coding: utf-8 -*-
"""SM_HandrailBend - poolside stainless handrail 90-degree bend on two posts.

Convention: corner = arc centre projected to ground z=0 at origin; two arms
run +X / +Y in the plan plane, rail centreline z=0.90, bend R=0.25. Each arm
end drops a vertical post to a ground-flanged base (O0.090 flange, 4 x
O0.012 bolts) with a clamp collar 0.06 m below the rail.
"""
import sys, os, math
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_lib"))
import pool_lib as P

P.reset(samples=56)
steel = P.mat_steel("M_Stainless")

RAIL_R = 0.021          # O0.042
H = 0.90                # rail centreline height
BR = 0.25               # bend radius (plan)
ARM = 0.35              # horizontal arm length beyond the arc
FLANGE_R = 0.045        # O0.090
FLANGE_T = 0.012
BOLT_R = 0.006          # O0.012
BOLT_BC = 0.030
CLAMP_R = 0.025         # O0.050 collar
CLAMP_T = 0.020

POST_X = BR + ARM       # 0.60 post centres in plan

parts = []


def ccyl(name, r, h, loc, axis='Z', segs=16, mat=None, bevel=0.0):
    """Centred cylinder."""
    off = {'X': (h / 2, 0.0, 0.0), 'Y': (0.0, h / 2, 0.0),
           'Z': (0.0, 0.0, h / 2)}[axis]
    L = (loc[0] - off[0], loc[1] - off[1], loc[2] - off[2])
    return P.cyl(name, r, h, L, axis=axis, segs=segs, mat=mat, bevel=bevel)


# ---- rail centreline: +X arm -> quarter arc -> +Y arm ----
pts = [(POST_X, 0.0, H), (BR, 0.0, H)]
for i in range(1, 7):
    a = (math.pi / 2.0) * i / 7.0
    pts.append((BR * math.cos(a), BR * math.sin(a), H))
pts += [(0.0, BR, H), (0.0, POST_X, H)]
parts.append(P.pipe("rail_bend", pts, RAIL_R, steel, resolution=3, tube_segs=10))

# ---- two posts + ground flanges + bolts + clamp collars ----
for sx, sy in ((POST_X, 0.0), (0.0, POST_X)):
    tag = "x" if sy == 0.0 else "y"
    # vertical post to deck level
    parts.append(ccyl("post_" + tag, RAIL_R, H, (sx, sy, H / 2.0),
                      axis='Z', segs=14, mat=steel, bevel=0.002))
    # ground flange, base face on z=0
    parts.append(P.cyl("flange_" + tag, FLANGE_R, FLANGE_T, (sx, sy, 0.0),
                       axis='Z', segs=18, mat=steel, bevel=0.002))
    for k in range(4):
        a = math.radians(45 + 90 * k)
        bx = sx + BOLT_BC * math.cos(a)
        by = sy + BOLT_BC * math.sin(a)
        parts.append(P.cyl("bolt_%s_%d" % (tag, k), BOLT_R, 0.010,
                           (bx, by, FLANGE_T), axis='Z', segs=8, mat=steel))
    # clamp collar 0.06 m below the rail centreline
    parts.append(ccyl("clamp_" + tag, CLAMP_R, CLAMP_T,
                      (sx, sy, H - 0.060 - CLAMP_T / 2.0),
                      axis='Z', segs=14, mat=steel, bevel=0.002))

P.finalize("SM_HandrailBend", parts, tags=["pool", "metal", "handrail", "corner"],
           notes=("pivot: arc-centre ground projection (0,0,0); rail z=0.90, bend R=0.25 in XY, "
                  "arms 0.35 m along +X/+Y; posts at (0.60,0) and (0,0.60) down to z=0 with "
                  "O0.090 ground flanges, 4xO0.012 bolts each; O0.050 clamp 0.06 m under rail."),
           pivot="ground z=0 under plan arc centre; rail z=0.90",
           floor_z=0.0, view=(1.15, 1.0, 0.55))
print("DONE HandrailBend")
