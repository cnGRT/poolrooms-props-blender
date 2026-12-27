# -*- coding: utf-8 -*-
"""SM_TilePanelWorn - damaged 2.0 x 2.0 m tile wall panel, drop-in wall section.

Convention: wall face y=0 nominal; panel extends +x/+z from lower-left corner,
pivot at lower-left (x=0, z=0); tile front plane y=0.020, recess behind it y=0.
Missing tiles expose a 0.020 m deep pit; one diagonal crack; dirty band z<0.35.
"""
import sys, os, math
import bmesh
from mathutils import Vector
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_lib"))
import pool_lib as P

P.reset(samples=56)
tile = P.mat_tile("M_Tile_Worn", tile=P.CREAM, tile2=P.CREAM_D, grout=P.GROUT,
                   tw=0.20, th=0.20, mortar=0.006, rough=0.22, dirt=0.18)
tile_alt = P.mat_tile("M_Tile_Alt", tile=P.CREAM_D, tile2=P.CREAM, grout=P.GROUT,
                      tw=0.20, th=0.20, mortar=0.006, rough=0.24, dirt=0.22)
tile_dirty = P.mat_tile("M_Tile_Dirty", tile=P.CREAM_D, tile2=P.CREAM_D,
                        grout=P.GROUT, tw=0.20, th=0.20, mortar=0.006,
                        rough=0.35, dirt=0.55)
concrete = P.mat_paint("M_Paint_Concrete", (0.30, 0.29, 0.27, 1.0), 0.85)

PANEL = 2.0
N = 10
PITCH = 0.20
TS = PITCH - 0.006          # tile size
TH = 0.020                  # tile thickness, front at y=TH
parts = []

# backer board: front (recess floor) at y=0, back at y=-0.020
parts.append(P.box("backer", PANEL, 0.020, PANEL, (PANEL / 2, -0.010, 0.0),
                    concrete, bevel=0.001, segs=1))

missing = {(3, 6), (7, 5)}                       # fully fallen off
chipped = {(2, 2): (-1, 1), (6, 1): (1, -1)}     # corner chips: col,row -> sx,sz
alt = {(1, 4), (4, 3), (8, 7), (5, 8), (0, 5), (9, 2)}


def chipped_tile(name, w, h, t, loc, mat, sx, sz):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(w, t, h), verts=bm.verts)
    corner = None
    for v in bm.verts:
        if (abs(v.co.x - sx * w / 2) < 1e-6 and abs(v.co.y - t / 2) < 1e-6
                and abs(v.co.z - sz * h / 2) < 1e-6):
            corner = v
            break
    edges = [e for e in bm.edges if corner in e.verts]
    bmesh.ops.bevel(bm, geom=edges, offset=0.055, segments=1, profile=0.5,
                    affect='EDGES', clamp_overlap=True, loop_slide=True)
    bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
    return P._mesh_obj(bm, name, mat, smooth=False)


def crack_strip(name, p1, p2, width, y, mat):
    bm = bmesh.new()
    x1, z1 = p1
    x2, z2 = p2
    dx, dz = x2 - x1, z2 - z1
    L = math.hypot(dx, dz)
    nx, nz = -dz / L * width / 2, dx / L * width / 2
    verts = [
        bm.verts.new((x1 + nx, y, z1 + nz)),
        bm.verts.new((x1 - nx, y, z1 - nz)),
        bm.verts.new((x2 - nx, y, z2 - nz)),
        bm.verts.new((x2 + nx, y, z2 + nz)),
    ]
    bm.faces.new(verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return P._mesh_obj(bm, name, mat, smooth=False)


for row in range(N):
    zc = (row + 0.5) * PITCH
    for col in range(N):
        xc = (col + 0.5) * PITCH
        if (col, row) in missing:
            continue
        if zc < 0.35:
            mat = tile_dirty
        elif (col, row) in alt:
            mat = tile_alt
        else:
            mat = tile
        if (col, row) in chipped:
            sx, sz = chipped[(col, row)]
            parts.append(chipped_tile("chip_%d_%d" % (col, row), TS, TS, TH,
                                      (xc, TH / 2, zc), mat, sx, sz))
        else:
            parts.append(P.box("tile_%d_%d" % (col, row), TS, TH, TS,
                                (xc, TH / 2, zc - TS / 2), mat))

# diagonal crack from mid-panel down to lower-left area: hairline dark groove
parts.append(crack_strip("crack", (1.05, 1.30), (0.45, 0.20), 0.010, 0.0208,
                          concrete))

P.finalize("SM_TilePanelWorn", parts, tags=["pool", "tile", "wall", "modular", "worn"],
           notes="Pivot panel lower-left (x=0,z=0), wall plane y=0, extends +x/+z; 2.0 x 2.0 m; 0.20 tiles, 0.006 gap; 2 fallen + 2 chipped (0.020 m deep recess); diagonal crack; dirty band z<0.35; a few off-colour tiles.",
           pivot="panel lower-left corner (x=0, z=0)", floor=True,
           floor_z=0.0, view=(0.25, 1.25, 0.35))
print("DONE TilePanelWorn")
