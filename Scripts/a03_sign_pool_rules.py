# -*- coding: utf-8 -*-
"""SM_SignPoolRules - poolside rules sign on two diagonal stainless braces.

Convention: wall face y=0, plate protrudes toward +y and sits 0.05 off the
wall; pivot at plate bottom-edge centre, z=0. Prohibition pictograms are
red torus rings + slashes and bars/dots only - no text objects.
"""
import sys, os, math
import bmesh
from mathutils import Vector, Matrix
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_lib"))
import pool_lib as P


def prohibition_ring(name, R, r, loc, mat, maj=20, mino=10):
    """Closed torus ring facing +y (no end caps; pool_lib torus cap is degenerate)."""
    bm = bmesh.new()
    rings = []
    for i in range(maj):
        a = 2.0 * math.pi * i / maj
        ca, sa = math.cos(a), math.sin(a)
        ringv = []
        for j in range(mino):
            b = 2.0 * math.pi * j / mino
            rr = R + r * math.cos(b)
            ringv.append(bm.verts.new((rr * ca, rr * sa, r * math.sin(b))))
        rings.append(ringv)
    for i in range(maj):
        i2 = (i + 1) % maj
        for j in range(mino):
            j2 = (j + 1) % mino
            bm.faces.new((rings[i][j], rings[i][j2], rings[i2][j2], rings[i2][j]))
    bmesh.ops.rotate(bm, cent=(0, 0, 0),
                     matrix=Matrix.Rotation(math.pi / 2, 3, 'X'), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
    return P._mesh_obj(bm, name, mat, smooth=True)

P.reset(samples=56)

# Soften the preview rig only (pool_lib studio keeps the default strong key):
# dark navy / deep red accents must read as such in the product shot.
_orig_studio = P.studio
def _soft_studio(objs, **kw):
    kw["key"] = 280.0
    kw["extra"] = 0.55
    kw["bg"] = 0.10
    return _orig_studio(objs, **kw)
P.studio = _soft_studio

steel = P.mat_steel("M_Stainless")
ceramic = P.mat_paint("M_Paint_Ceramic", P.CREAM, 0.25)
navy = P._bsdf("M_Paint_Navy", (0.030, 0.075, 0.130, 1.0), 0.35)
red = P._bsdf("M_Paint_Red", (0.20, 0.030, 0.028, 1.0), 0.40)
charcoal = P._bsdf("M_Paint_Charcoal", (0.10, 0.10, 0.11, 1.0), 0.50)
line_light = P._bsdf("M_Paint_LineLight", (0.93, 0.91, 0.86, 1.0), 0.40)

PW, PH, PT = 0.60, 0.90, 0.018
GAP = 0.05
y_back = GAP
y_front = y_back + PT
parts = []

# ceramic plate, back at y=0.05
parts.append(P.box("plate", PW, PT, PH, (0.0, y_back + PT / 2, 0.0), ceramic,
                   bevel=0.001, segs=1))

# raised navy border, 0.035 wide, 0.004 proud of the face
BW = 0.035
BY = y_front + 0.002
parts.append(P.box("border_top", PW, 0.004, BW, (0.0, BY, PH - BW), navy))
parts.append(P.box("border_bottom", PW, 0.004, BW, (0.0, BY, 0.0), navy))
for sx in (-1, 1):
    parts.append(P.box("border_side_%d" % sx, BW, 0.004, PH - 2 * BW,
                        (sx * (PW / 2 - BW / 2), BY, BW), navy))

# navy title band, 0.14 m high, 0.02 margin from plate edges
BAND_H = 0.14
band_z = PH - 0.02 - BAND_H
parts.append(P.box("title_band", PW - 0.04, 0.003, BAND_H,
                    (0.0, y_front + 0.0015, band_z), navy))
# three equal-width light bars simulating text lines (no text object)
for i, dz in enumerate((-0.035, 0.0, 0.035)):
    parts.append(P.box("title_line_%d" % i, 0.36, 0.002, 0.012,
                        (0.0, y_front + 0.0035, band_z + BAND_H / 2 + dz),
                        line_light))

# four prohibition rows: red ring + 45 deg slash, dark bar + square dot
row_z = (0.1625, 0.3175, 0.4725, 0.6275)
R_OUT, R_TUBE = 0.075, 0.012
R_MAJ = R_OUT / 2 - R_TUBE
for i, zc in enumerate(row_z):
    # red prohibition ring, facing +y (world +x = viewer left on the +y camera)
    parts.append(prohibition_ring("ring_%d" % i, R_MAJ, R_TUBE,
                                   (0.155, y_front + 0.003, zc), red))
    # 45 deg slash through the ring
    parts.append(P.box("slash_%d" % i, 0.075, 0.004, 0.012,
                        (0.155, y_front + 0.003, zc), red,
                        rot=(0.0, math.radians(45.0), 0.0)))
    # dark grey bar + small square dot to the right
    parts.append(P.box("rule_bar_%d" % i, 0.17, 0.004, 0.020,
                        (-0.055, y_front + 0.002, zc), charcoal))
    parts.append(P.box("rule_dot_%d" % i, 0.024, 0.004, 0.024,
                        (-0.185, y_front + 0.002, zc), charcoal))

# two diagonal braces from plate back to wall, with anchor plates
for sx in (-1, 1):
    x = sx * 0.22
    p_plate = (x, y_back - 0.002, 0.70)
    p_wall = (x, 0.006, 0.28)
    mid = ((p_plate[0] + p_wall[0]) / 2,
           (p_plate[1] + p_wall[1]) / 2,
           (p_plate[2] + p_wall[2]) / 2)
    parts.append(P.pipe("brace_%d" % sx, [p_plate, mid, p_wall], 0.0125, steel,
                         resolution=1, tube_segs=10))
    parts.append(P.box("wall_anchor_%d" % sx, 0.06, 0.006, 0.09,
                        (x, 0.003, 0.28), steel, bevel=0.001, segs=1))
    parts.append(P.box("plate_anchor_%d" % sx, 0.05, 0.006, 0.07,
                        (x, y_back - 0.003, 0.70), steel, bevel=0.001, segs=1))

P.finalize("SM_SignPoolRules", parts, tags=["pool", "sign", "rules", "wall"],
           notes="Wall face y=0; plate back y=0.05, front y=0.068; pivot bottom-edge centre z=0; raised navy border 0.035; navy title band with 3 light line bars; 4 prohibition rows: red torus ring + 45 deg slash, dark bar + dot; two steel braces R0.0125 to wall; no text objects.",
           pivot="plate bottom-edge centre on wall plane", floor=True,
           floor_z=0.0, view=(0.25, 1.25, 0.30))
print("DONE SignPoolRules")
