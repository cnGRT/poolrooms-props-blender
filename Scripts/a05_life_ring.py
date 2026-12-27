# -*- coding: utf-8 -*-
"""SM_LifeRing - wall-mounted lifebuoy on a hook plate.

Convention: wall face y=0, plate 0.50 x 0.70 x 0.02 against y=0, ring
centre z=1.30, fixture protrudes +y. Ring outer R=0.34, tube O0.11
(r=0.055), white body with 4 red arc bands; two steel hooks hang the ring.
Pivot on the wall face at floor level.
"""
import sys, os, math
import bpy, bmesh
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_lib"))
import pool_lib as P

P.reset(samples=56)
steel = P.mat_steel("M_Stainless")
white = P.mat_paint("M_LifeRing_White", (0.930, 0.925, 0.890, 1.0), 0.32)
red = P._bsdf("M_LifeRing_Red", (0.600, 0.085, 0.075, 1.0), rough=0.35)
plate_mat = P.mat_paint("M_MountPlate", (0.760, 0.760, 0.730, 1.0), 0.50)

RING_R = 0.340
TUBE_R = 0.055
RING_Y = 0.075
RING_Z = 1.300

parts = []


def closed_torus(name, R, r, loc, maj=48, mino=12, mat=None):
    """Closed torus lying in the XZ plane (axis Y); pool_lib torus cap bug avoided."""
    bm = bmesh.new()
    rings = []
    for i in range(maj):
        a = 2.0 * math.pi * i / maj
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for j in range(mino):
            b = 2.0 * math.pi * j / mino
            rr = R + r * math.cos(b)
            ring.append(bm.verts.new((rr * ca, r * math.sin(b), rr * sa)))
        rings.append(ring)
    for i in range(maj):
        i2 = (i + 1) % maj
        for j in range(mino):
            j2 = (j + 1) % mino
            bm.faces.new((rings[i][j], rings[i][j2], rings[i2][j2], rings[i2][j]))
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.validate()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    if mat is not None:
        me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    for v in me.vertices:
        v.co.x += loc[0]
        v.co.y += loc[1]
        v.co.z += loc[2]
    return ob


def hcyl(name, r, h, loc, axis='Y', segs=16, mat=None, bevel=0.0):
    off = {'X': (h / 2, 0.0, 0.0), 'Y': (0.0, h / 2, 0.0),
           'Z': (0.0, 0.0, h / 2)}[axis]
    L = (loc[0] - off[0], loc[1] - off[1], loc[2] - off[2])
    return P.cyl(name, r, h, L, axis=axis, segs=segs, mat=mat, bevel=bevel)


# ---- wall mounting plate ----
parts.append(P.box("mount_plate", 0.500, 0.020, 0.700, (0.0, 0.010, 0.950),
                    mat=plate_mat, bevel=0.006, segs=2))

# ---- white lifebuoy torus, plane XZ (axis Y) ----
parts.append(closed_torus("ring_body", RING_R, TUBE_R, (0.0, RING_Y, RING_Z),
                          maj=48, mino=12, mat=white))

# ---- 4 red arc bands at cardinal points ----
ARC = 0.38
for k in range(4):
    phi = k * math.pi / 2.0
    rot_y = phi + math.pi / 4.0 - ARC / 2.0
    parts.append(P.torus("band_%d" % k, RING_R + 0.0005, TUBE_R + 0.001,
                         (0.0, RING_Y, RING_Z), axis='Y', maj=10, mino=12,
                         mat=red, arc=ARC, rot=(0.0, rot_y, 0.0)))

# ---- two hooks with wall bosses, gripping the upper ring ----
hx = RING_R * math.sin(math.radians(25.0))
for sx in (-1, 1):
    x = sx * hx
    parts.append(hcyl("hook_boss_%d" % sx, 0.015, 0.025, (x, 0.020, 1.655),
                      axis='Y', segs=12, mat=steel, bevel=0.002))
    hook = [(x, 0.028, 1.660), (x, 0.070, 1.665), (x, 0.095, 1.638),
            (x, 0.095, 1.600), (x, 0.066, 1.590)]
    parts.append(P.pipe("hook_%d" % sx, hook, 0.008, steel,
                        resolution=3, tube_segs=10))

P.finalize("SM_LifeRing", parts, tags=["pool", "safety", "wall", "lifebuoy", "decor"],
           notes=("pivot: wall face y=0, floor z=0; plate 0.50x0.70x0.02; ring R=0.340, "
                  "tube r=0.055, centre z=1.30, 4 red cardinal bands; two hooks at "
                  "25 deg either side of top. Ring protrudes +y off the wall."),
           pivot="wall face y=0, floor z=0",
           floor_z=0.0, view=(0.08, 1.30, 0.22), lens=60.0)
print("DONE LifeRing")
