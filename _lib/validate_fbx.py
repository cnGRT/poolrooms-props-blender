# -*- coding: utf-8 -*-
"""Round-trip check: import every Meshes/*.fbx and compare against manifest.json."""
import bpy
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MESH = os.path.join(BASE, "Meshes")
with open(os.path.join(BASE, "manifest.json"), "r", encoding="utf-8") as fh:
    man = {a["name"]: a for a in json.load(fh)["assets"]}

fails = []
for name in sorted(man):
    fp = os.path.join(MESH, name + ".fbx")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fp)
    objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    if not objs:
        fails.append("%s: no mesh imported" % name)
        continue
    tris = 0
    lo = [1e9, 1e9, 1e9]
    hi = [-1e9, -1e9, -1e9]
    mats = set()
    for o in objs:
        me = o.data
        tris += sum(max(0, len(p.vertices) - 2) for p in me.polygons)
        for s in o.material_slots:
            if s.material:
                mats.add(s.material.name)
        for c in o.bound_box:
            w = o.matrix_world @ __import__("mathutils").Vector(c)
            for i in range(3):
                lo[i] = min(lo[i], w[i])
                hi[i] = max(hi[i], w[i])
    dims = [hi[i] - lo[i] for i in range(3)]
    exp = man[name]["dims_m"]
    dm = max(abs(dims[i] - exp[i]) for i in range(3))
    tag = "OK " if dm < 0.02 else "DIM"
    if dm >= 0.02:
        fails.append("%s: dims %s vs manifest %s" % (name, [round(d, 3) for d in dims], exp))
    print("%s %-22s obj=%d tris=%5d dims=%s mats=%s" % (
        tag, name, len(objs), tris,
        "x".join("%.2f" % d for d in dims), ",".join(sorted(mats))))

print("ROUNDTRIP %d/%d ok" % (len(man) - len(fails), len(man)))
for f in fails:
    print("FAIL", f)
