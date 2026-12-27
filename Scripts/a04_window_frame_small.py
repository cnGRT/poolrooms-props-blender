# -*- coding: utf-8 -*-
"""SM_WindowFrameSmall - corridor high window, 1.2 W x 0.9 H, one horizontal mullion.

Convention: wall face at y=0, pivot at opening bottom centre z=0, sill depth 0.08.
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

OPEN_W = 1.2
OPEN_H = 0.9
LW = 0.06
FD = 0.05
GLASS_Y = FD - 0.01 - 0.006
CLEAR_W = OPEN_W - 2 * LW

parts = []

parts.append(P.box("jamb_L", LW, FD, OPEN_H, (-OPEN_W * 0.5 + LW * 0.5, FD * 0.5, 0.0),
                   paint, bevel=0.004, segs=2))
parts.append(P.box("jamb_R", LW, FD, OPEN_H, (OPEN_W * 0.5 - LW * 0.5, FD * 0.5, 0.0),
                   paint, bevel=0.004, segs=2))
parts.append(P.box("header", CLEAR_W, FD, LW, (0.0, FD * 0.5, OPEN_H - LW),
                   paint, bevel=0.004, segs=2))

# single horizontal mullion at mid height
parts.append(P.box("mullion_h", CLEAR_W, 0.05, 0.05, (0.0, FD * 0.5, 0.425),
                   paint, bevel=0.003, segs=2))

# two glass panes
parts.append(P.box("glass_low", CLEAR_W, 0.012, 0.375, (0.0, GLASS_Y, 0.05),
                   glass, bevel=0.001, segs=1))
parts.append(P.box("glass_high", CLEAR_W, 0.012, 0.35,
                   (0.0, GLASS_Y, 0.475), glass, bevel=0.001, segs=1))

# shallow interior sill board
parts.append(P.box("sill", CLEAR_W - 0.004, 0.08, 0.03, (0.0, 0.04, -0.03),
                   tile, bevel=0.005, segs=2))

info = P.finalize("SM_WindowFrameSmall", parts, tags=["pool", "window", "frame", "corridor"],
                  notes="Wall face y=0, pivot at opening bottom centre z=0; horizontal mullion at mid "
                        "height; sill board 0.08 deep. Materials: M_Paint_White frame, M_Glass panes, "
                        "M_Tile_Sill sill.",
                  pivot="wall face y=0, opening bottom centre, z=0",
                  floor=False, build_preview=False)

ob = bpy.data.objects[info["objects"][0]]
P.studio([ob], view=(0.85, 1.15, 0.6), bg=0.32, floor=True, floor_z=-0.03, lens=58.0)
png = os.path.join(P.PREVIEW_DIR, info["name"] + ".png")
P.render(png, res=(1200, 900), samples=56)
info["preview"] = png
print("ASSET_JSON " + json.dumps(info, ensure_ascii=True))
print("DONE WindowFrameSmall")
