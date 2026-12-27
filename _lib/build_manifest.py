# -*- coding: utf-8 -*-
"""Collect ASSET_JSON lines from Logs/*.log into manifest.json / manifest.csv.

Run with: blender -b --factory-startup --python _lib/build_manifest.py
(uses Blender's bundled Python; no bpy needed).

Paths in the manifest are always written relative to the repo root and derived
from the asset name (Meshes/<name>.fbx, Previews/<name>.png, Blend/<name>.blend),
so the manifest never leaks absolute local paths, no matter where the logs
were produced.
"""
import json
import os
import csv

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGS = os.path.join(BASE, "Logs")


def rel_paths(d):
    name = d["name"]
    d["fbx"] = "Meshes/%s.fbx" % name
    d["preview"] = "Previews/%s.png" % name
    d["blend"] = "Blend/%s.blend" % name
    return d


seen = {}
for fn in sorted(os.listdir(LOGS)):
    if not fn.endswith(".log"):
        continue
    path = os.path.join(LOGS, fn)
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("ASSET_JSON "):
                try:
                    d = json.loads(line[len("ASSET_JSON "):])
                except Exception as exc:
                    print("BAD JSON in %s: %s" % (fn, exc))
                    continue
                d["log"] = fn
                seen[d["name"]] = rel_paths(d)          # last one wins
rows = [seen[k] for k in sorted(seen)]

issues = []
for d in rows:
    for key in ("fbx", "preview"):
        p = os.path.join(BASE, d[key])
        if not os.path.exists(p):
            issues.append("%s: missing %s" % (d["name"], key))
        elif os.path.getsize(p) < 1024:
            issues.append("%s: %s too small" % (d["name"], key))
    if d.get("tris", 0) > 6000:
        issues.append("%s: %d tris over budget (6000)" % (d["name"], d["tris"]))

out = os.path.join(BASE, "manifest.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump({"root": ".", "count": len(rows), "issues": issues, "assets": rows},
              fh, ensure_ascii=False, indent=2)

csv_path = os.path.join(BASE, "manifest.csv")
with open(csv_path, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["name", "dim_x", "dim_y", "dim_z", "tris", "verts", "materials",
                "pivot", "tags", "notes", "fbx", "preview"])
    for d in rows:
        dims = d.get("dims_m") or [0, 0, 0]
        w.writerow([d["name"]] + ["%.3f" % v for v in dims] +
                   [d.get("tris"), d.get("verts"),
                    ";".join(d.get("materials", [])), d.get("pivot", ""),
                    ";".join(d.get("tags", [])), d.get("notes", ""),
                    d.get("fbx", ""), d.get("preview", "")])

print("ASSETS %d  -> %s" % (len(rows), out))
for i in issues:
    print("ISSUE", i)
for d in rows:
    print("  %-24s %-22s %6d tris  %s" % (
        d["name"],
        "x".join("%.2f" % v for v in (d.get("dims_m") or [0, 0, 0])),
        d.get("tris", 0), ",".join(d.get("materials", []))))
