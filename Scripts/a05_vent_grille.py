# -*- coding: utf-8 -*-
"""SM_VentGrille - ceiling ventilation grille, 1.2 x 0.6, 12 louver blades at 30 deg.

Convention: ceiling plane z=0, body extends -z 0.06, pivot at the frame centre
on the ceiling plane.
"""
import sys, os, json, math
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_lib"))
import bpy
import pool_lib as P

P.reset(samples=56)
steel = P.mat_steel("M_Stainless")
paint = P.mat_paint("M_Paint_White")

OUT_X = 1.2
OUT_Y = 0.6
FW = 0.035
DEPTH = 0.06
BLADES = 12
BLADE_THICK = 0.006
BLADE_CHORD = 0.055
ANGLE = math.radians(30.0)

parts = []

# outer frame: two stiles (along Y) + two rails (along X), body z -0.06 .. 0
parts.append(P.box("stile_L", FW, OUT_Y, DEPTH, (-OUT_X * 0.5 + FW * 0.5, 0.0, -DEPTH),
                   steel, bevel=0.004, segs=2))
parts.append(P.box("stile_R", FW, OUT_Y, DEPTH, (OUT_X * 0.5 - FW * 0.5, 0.0, -DEPTH),
                   steel, bevel=0.004, segs=2))
parts.append(P.box("rail_B", OUT_X - 2 * FW, FW, DEPTH, (0.0, -OUT_Y * 0.5 + FW * 0.5, -DEPTH),
                   steel, bevel=0.004, segs=2))
parts.append(P.box("rail_T", OUT_X - 2 * FW, FW, DEPTH, (0.0, OUT_Y * 0.5 - FW * 0.5, -DEPTH),
                   steel, bevel=0.004, segs=2))

# 12 angled louver blades spanning the inner width
inner_y = OUT_Y - 2 * FW
pitch = inner_y / BLADES
blade_span = OUT_X - 2 * FW
for i in range(BLADES):
    y = -inner_y * 0.5 + pitch * (i + 0.5)
    parts.append(P.box("blade_%02d" % i, blade_span, BLADE_CHORD, BLADE_THICK,
                       (0.0, y, -DEPTH * 0.5), steel, bevel=0.0015, segs=1,
                       rot=(ANGLE, 0.0, 0.0)))

# four small mounting ears near the inner corners (flush, inside the outer contour)
for sx in (-1, 1):
    for sy in (-1, 1):
        parts.append(P.box("ear_%d_%d" % (sx, sy), 0.050, 0.035, 0.010,
                           (sx * (OUT_X * 0.5 - FW - 0.025),
                            sy * (OUT_Y * 0.5 - FW - 0.0175), -0.010),
                           paint, bevel=0.002, segs=1))

info = P.finalize("SM_VentGrille", parts, tags=["pool", "vent", "ceiling", "louver"],
                  notes="Ceiling plane z=0, pivot at frame centre; body extends -z 0.06; 12 blades at "
                        "30 deg, blade thickness 0.006; four flush mounting ears at inner corners, "
                        "inside the outer contour. Materials: M_Stainless frame/blades, M_Paint_White ears.",
                  pivot="frame centre on ceiling plane z=0, body toward -z",
                  floor=False, build_preview=False)

ob = bpy.data.objects[info["objects"][0]]
P.studio([ob], view=(0.75, 0.75, -1.0), bg=0.32, floor=False, lens=58.0)
png = os.path.join(P.PREVIEW_DIR, info["name"] + ".png")
P.render(png, res=(1200, 900), samples=56)
info["preview"] = png
print("ASSET_JSON " + json.dumps(info, ensure_ascii=True))
print("DONE VentGrille")
