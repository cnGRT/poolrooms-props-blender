# -*- coding: utf-8 -*-
"""SM_WindowFrameLarge - pool hall side window, 2.6 W x 2.4 H, two vertical mullions.

Convention: wall face at y=0, frame protrudes +y 0.06, pivot at opening bottom
centre z=0. Interior sill board depth 0.12 with rounded outer edge; drip moulding
0.10 below the sill.
"""
import sys, os, json
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_lib"))
import bpy
import pool_lib as P

P.reset(samples=56)
paint = P.mat_paint("M_Paint_White")
glass = P.mat_glass("M_Glass", tint=(0.82, 0.93, 0.94, 1.0))
_gbsdf = glass.node_tree.nodes.get("Principled BSDF")
_gbsdf.inputs["Alpha"].default_value = 0.35
_gbsdf.inputs["Roughness"].default_value = 0.02
tile = P.mat_tile("M_Tile_Sill", tile=P.CREAM, tile2=P.CREAM_D, grout=P.GROUT,
                  tw=0.20, th=0.20, mortar=0.006, rough=0.28, dirt=0.14)
groove = P._bsdf("M_Groove", (0.30, 0.29, 0.26, 1.0), 0.70)

OPEN_W = 2.6
OPEN_H = 2.4
LW = 0.07
FD = 0.06
MW = 0.045          # mullion width
GLASS_Y = FD - 0.01 - 0.006   # glass front face recessed 0.01 behind frame face
CLEAR_W = OPEN_W - 2 * LW

parts = []

# jambs and header
parts.append(P.box("jamb_L", LW, FD, OPEN_H, (-OPEN_W * 0.5 + LW * 0.5, FD * 0.5, 0.0),
                   paint, bevel=0.004, segs=2))
parts.append(P.box("jamb_R", LW, FD, OPEN_H, (OPEN_W * 0.5 - LW * 0.5, FD * 0.5, 0.0),
                   paint, bevel=0.004, segs=2))
parts.append(P.box("header", CLEAR_W, FD, LW, (0.0, FD * 0.5, OPEN_H - LW),
                   paint, bevel=0.004, segs=2))

# two vertical mullions -> three panes
inner = CLEAR_W
pane_w = (inner - 2 * MW) / 3.0
mullion_x = (pane_w + MW) * 0.5
for sx in (-1, 1):
    parts.append(P.box("mullion_%d" % sx, MW, 0.05, OPEN_H - LW - 0.10,
                        (sx * mullion_x, FD * 0.5, 0.05), paint, bevel=0.003, segs=2))

# glass panes
pane_cx = mullion_x + MW * 0.5 + pane_w * 0.5
for i, cx in enumerate((-pane_cx, 0.0, pane_cx)):
    parts.append(P.box("glass_%d" % i, pane_w, 0.012, OPEN_H - LW - 0.10,
                        (cx, GLASS_Y, 0.05), glass, bevel=0.001, segs=1))

# interior sill board, depth 0.12, thick 0.03, rounded outer edge
parts.append(P.box("sill", CLEAR_W - 0.004, 0.12, 0.03, (0.0, 0.06, -0.03),
                   tile, bevel=0.006, segs=3))
# rounded outer lip along the interior edge (cyl origin is the base centre)
lip_h = CLEAR_W - 0.004
parts.append(P.cyl("sill_lip", 0.015, lip_h, (-lip_h * 0.5, 0.105, -0.015),
                   axis='X', segs=24, mat=tile, bevel=0.002))

# drip moulding below sill, 0.10 tall, with a shadow groove line
parts.append(P.box("drip", CLEAR_W - 0.004, 0.085, 0.10, (0.0, 0.0425, -0.13),
                   paint, bevel=0.004, segs=2))
parts.append(P.box("drip_groove", CLEAR_W - 0.044, 0.012, 0.012, (0.0, 0.078, -0.10),
                   groove, bevel=0.001, segs=1))

info = P.finalize("SM_WindowFrameLarge", parts, tags=["pool", "window", "frame", "architectural"],
                  notes="Wall face y=0, pivot at opening bottom centre z=0; frame protrudes +y 0.06; "
                        "two vertical mullions make three panes; sill board 0.12 deep / 0.03 thick with "
                        "rounded lip; 0.10 drip moulding below. Materials: M_Paint_White frame, M_Glass "
                        "panes, M_Tile_Sill sill, M_Groove drip shadow line.",
                  pivot="wall face y=0, opening bottom centre, z=0",
                  floor=False, build_preview=False)

ob = bpy.data.objects[info["objects"][0]]
P.studio([ob], view=(0.85, 1.15, 0.6), bg=0.32, floor=True, floor_z=-0.13, lens=58.0)
png = os.path.join(P.PREVIEW_DIR, info["name"] + ".png")
P.render(png, res=(1200, 900), samples=56)
info["preview"] = png
print("ASSET_JSON " + json.dumps(info, ensure_ascii=True))
print("DONE WindowFrameLarge")
