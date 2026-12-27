# -*- coding: utf-8 -*-
"""SM_DoorFrameDouble - double door frame with transom, two leaves, one ajar 8 deg.

Convention: wall face at y=0, leaves on the +0.03 y side, pivot at the opening
bottom centre (z=0). Opening 2.4 W x 2.9 H, transom 0.55 H on top.
"""
import sys, os, json, math
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_lib"))
import bpy
import bmesh
from mathutils import Vector, Matrix
import pool_lib as P

P.reset(samples=56)
paint = P.mat_paint("M_Paint_White")
steel = P.mat_steel("M_Stainless")
glass = P.mat_glass("M_Glass", tint=(0.82, 0.93, 0.94, 1.0))
_gbsdf = glass.node_tree.nodes.get("Principled BSDF")
_gbsdf.inputs["Alpha"].default_value = 0.35
_gbsdf.inputs["Roughness"].default_value = 0.02
tile = P.mat_tile("M_Tile_Threshold", tile=P.CREAM_D, grout=P.GROUT,
                  tw=0.20, th=0.20, mortar=0.006, rough=0.32, dirt=0.16)

OPEN_W = 2.4
OPEN_H = 2.9
LW = 0.08          # lining width on X / Z
FD = 0.05          # lining depth along Y
GLASS_Y = FD - 0.01 - 0.006   # glass front face recessed 0.01 behind frame face
TRANSOM_H = 0.55
TRANSOM_BOT = OPEN_H - TRANSOM_H   # 2.35
LEAF_W = 1.12
LEAF_H = 2.24
LEAF_T = 0.045
LEAF_Y = 0.03 + LEAF_T * 0.5      # leaf centre line
AJAR = math.radians(8.0)

parts = []

# ---- jambs and header -------------------------------------------------------
parts.append(P.box("jamb_L", LW, FD, OPEN_H, (-OPEN_W * 0.5 + LW * 0.5, FD * 0.5, 0.0),
                   paint, bevel=0.004, segs=2))
parts.append(P.box("jamb_R", LW, FD, OPEN_H, (OPEN_W * 0.5 - LW * 0.5, FD * 0.5, 0.0),
                   paint, bevel=0.004, segs=2))
parts.append(P.box("header", OPEN_W - 2 * LW, FD, LW, (0.0, FD * 0.5, OPEN_H - LW),
                   paint, bevel=0.004, segs=2))
# rail under the transom (z 2.26 .. 2.35)
parts.append(P.box("transom_rail", OPEN_W - 2 * LW, 0.045, 0.09,
                   (0.0, FD * 0.5, LEAF_H + 0.02), paint, bevel=0.003, segs=2))
# transom centre mullion (0.03 wide)
parts.append(P.box("transom_mullion", 0.03, 0.04, TRANSOM_H - 2 * LW,
                   (0.0, FD * 0.5, TRANSOM_BOT + 0.02), paint, bevel=0.002, segs=1))
# transom glass panes
gw = (OPEN_W - 2 * LW - 0.03) * 0.5
for sx in (-1, 1):
    parts.append(P.box("transom_glass_%d" % sx, gw, 0.012, TRANSOM_H - LW - 0.04,
                       (sx * (gw * 0.5 + 0.015), GLASS_Y, TRANSOM_BOT + 0.02),
                       glass, bevel=0.001, segs=1))

# ---- threshold stone ---------------------------------------------------------
parts.append(P.box("threshold", OPEN_W - 2 * LW - 0.004, 0.16, 0.02, (0.0, 0.05, 0.0),
                   tile, bevel=0.005, segs=2))

# ---- leaves (built closed, then swung about the hinge edge) -----------------
def rotate_group(objs, hinge, angle):
    R = Matrix.Rotation(angle, 3, 'Z')
    for ob in objs:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.rotate(bm, cent=Vector(hinge), matrix=R, verts=bm.verts)
        bm.to_mesh(ob.data)
        bm.free()
        ob.data.update()

leaf_groups = []
for side, hinge_x, dirv, angle in ((-1, -OPEN_W * 0.5 + LW, 1.0, AJAR),
                                   (1, OPEN_W * 0.5 - LW, -1.0, -AJAR)):
    group = []
    leaf_cx = hinge_x + dirv * LEAF_W * 0.5
    group.append(P.box("leaf_%d" % side, LEAF_W, LEAF_T, LEAF_H,
                       (leaf_cx, LEAF_Y, 0.02), paint, bevel=0.005, segs=2))
    # vertical pull handle near the free edge, steel, off the door face
    free_x = hinge_x + dirv * LEAF_W
    hx = free_x - dirv * 0.09
    hy = LEAF_Y + LEAF_T * 0.5 + 0.0225
    group.append(P.cyl("handle_%d" % side, 0.0125, 0.30, (hx, hy, 0.92),
                       axis='Z', segs=20, mat=steel, bevel=0.002))
    for k, hz in enumerate((0.97, 1.17)):
        group.append(P.box("standoff_%d_%d" % (side, k), 0.016, 0.024, 0.016,
                           (hx, LEAF_Y + LEAF_T * 0.5 + 0.012, hz - 0.008),
                           steel, bevel=0.002, segs=1))
    hinge = (hinge_x, LEAF_Y, 0.0)
    rotate_group(group, hinge, angle)
    leaf_groups.extend(group)
    parts.extend(group)

info = P.finalize("SM_DoorFrameDouble", parts, tags=["pool", "door", "frame", "architectural"],
                  notes="Wall face y=0, pivot at opening bottom centre z=0; leaves on +y side, "
                        "left leaf ajar 8 deg; transom 0.55 H with 0.03 mullion; threshold top z=0.02. "
                        "Materials: M_Paint_White frame/leaves, M_Glass transom, M_Stainless handles, "
                        "M_Tile_Threshold stone sill.",
                  pivot="wall face y=0, opening bottom centre, z=0",
                  floor=False, build_preview=False)

ob = bpy.data.objects[info["objects"][0]]
P.studio([ob], view=(0.85, 1.15, 0.55), bg=0.32, floor=True, floor_z=0.0, lens=58.0)
png = os.path.join(P.PREVIEW_DIR, info["name"] + ".png")
P.render(png, res=(1200, 900), samples=56)
info["preview"] = png
print("ASSET_JSON " + json.dumps(info, ensure_ascii=True))
print("DONE DoorFrameDouble")
