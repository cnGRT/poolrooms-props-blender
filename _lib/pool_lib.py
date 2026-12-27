# -*- coding: utf-8 -*-
"""
pool_lib.py - shared helper library for Poolrooms SourceAssets.

Target: Blender 5.x, background mode (`blender -b --python script.py`).
Units: meters, Z-up. Most parts have their origin at the base-center so they
drop onto a floor at z=0; wall-mounted parts put origin on the mounting plane.

Every asset script must:
    import pool_lib as P
    P.reset()
    ... build parts (objects named SM_*) ...
    P.finalize("SM_Thing", parts, tags=[...], notes="...")

finalize() does UV box-projection, FBX export, .blend save, preview render and
emits one machine-readable line:  ASSET_JSON {...}
Keep all printed text ASCII (Windows console is cp936).
"""
import bpy
import bmesh
import math
import os
import json
from mathutils import Vector, Matrix, Euler

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MESH_DIR = os.path.join(BASE, "Meshes")
PREVIEW_DIR = os.path.join(BASE, "Previews")
BLEND_DIR = os.path.join(BASE, "Blend")
for _d in (MESH_DIR, PREVIEW_DIR, BLEND_DIR):
    os.makedirs(_d, exist_ok=True)

# ---------------------------------------------------------------- palette ---
CREAM = (0.855, 0.828, 0.745, 1.0)
CREAM_D = (0.735, 0.705, 0.618, 1.0)
GROUT = (0.470, 0.452, 0.405, 1.0)
AQUA = (0.560, 0.760, 0.760, 1.0)
AQUA_D = (0.300, 0.520, 0.540, 1.0)
WHITE_PAINT = (0.800, 0.795, 0.775, 1.0)
BLUE_PAINT = (0.090, 0.235, 0.360, 1.0)
RED_PAINT = (0.480, 0.075, 0.065, 1.0)
STEEL = (0.640, 0.652, 0.665, 1.0)
CHROME = (0.780, 0.790, 0.800, 1.0)
RUBBER = (0.060, 0.060, 0.062, 1.0)
ACRYLIC = (0.930, 0.920, 0.870, 1.0)


# ------------------------------------------------------------------ scene ---
def reset(samples=None):
    """Wipe the startup scene and set sane unit/render defaults."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    sc.unit_settings.length_unit = 'METERS'
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples or 64
    sc.cycles.use_denoising = True
    sc.render.film_transparent = False
    try:
        sc.view_settings.view_transform = 'AgX'
    except Exception:
        pass
    sc.render.fps = 24
    return sc


def purge():
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.curves,
                  bpy.data.lights, bpy.data.cameras):
        for b in list(block):
            if b.users == 0:
                block.remove(b)


# -------------------------------------------------------------- materials ---
def _bsdf(name, base=(0.8, 0.8, 0.8, 1.0), rough=0.4, metal=0.0,
          emit=None, emit_str=0.0, alpha=1.0, ior=1.45, transmission=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = base
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "IOR" in b.inputs:
        b.inputs["IOR"].default_value = ior
    if transmission and "Transmission Weight" in b.inputs:
        b.inputs["Transmission Weight"].default_value = transmission
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        m.blend_method = 'BLEND'
        try:
            m.use_backface_culling = False
        except Exception:
            pass
    if emit is not None:
        for key in ("Emission Color", "Emission"):
            if key in b.inputs:
                b.inputs[key].default_value = emit
                break
        if "Emission Strength" in b.inputs:
            b.inputs["Emission Strength"].default_value = emit_str
    m.diffuse_color = base
    return m


def mat_tile(name="M_Tile_Cream", tile=CREAM, tile2=None, grout=GROUT,
             tw=0.20, th=0.20, mortar=0.005, rough=0.20, dirt=0.10):
    """Ceramic wall/floor tile: Brick texture in object space (1 unit = 1 m)."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    n = nt.nodes
    l = nt.links
    bsdf = n.get("Principled BSDF")
    tc = n.new("ShaderNodeTexCoord")
    brick = n.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.squash = 1.0
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Brick Width"].default_value = tw
    brick.inputs["Row Height"].default_value = th
    brick.inputs["Mortar Size"].default_value = mortar
    brick.inputs["Mortar Smooth"].default_value = 0.15
    brick.inputs["Bias"].default_value = 0.0
    brick.inputs["Color1"].default_value = tile
    brick.inputs["Color2"].default_value = tile2 or (
        tile[0] * 0.96, tile[1] * 0.96, tile[2] * 0.95, 1.0)
    brick.inputs["Mortar"].default_value = grout
    l.new(tc.outputs["Object"], brick.inputs["Vector"])

    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.6
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.62
    l.new(tc.outputs["Object"], noise.inputs["Vector"])

    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[1].position = 0.95
    ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
    ramp.color_ramp.elements[1].color = (1 - dirt, 1 - dirt, 1 - dirt * 1.1, 1)
    l.new(noise.outputs["Fac"], ramp.inputs["Fac"])

    mixc = n.new("ShaderNodeMix")
    mixc.data_type = 'RGBA'
    mixc.blend_type = 'MULTIPLY'
    mixc.inputs["Factor"].default_value = 1.0
    l.new(brick.outputs["Color"], mixc.inputs[6])
    l.new(ramp.outputs["Color"], mixc.inputs[7])
    l.new(mixc.outputs[2], bsdf.inputs["Base Color"])

    rr = n.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = rough
    rr.inputs["To Max"].default_value = min(1.0, rough + 0.55)
    l.new(brick.outputs["Fac"], rr.inputs["Value"])
    l.new(rr.outputs["Result"], bsdf.inputs["Roughness"])

    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28
    bump.inputs["Distance"].default_value = 0.004
    l.new(brick.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    m.diffuse_color = tile
    return m


def mat_steel(name="M_Stainless", base=STEEL, rough=0.22, brushed=True):
    m = _bsdf(name, base, rough, metal=1.0)
    if brushed:
        nt = m.node_tree
        n, l = nt.nodes, nt.links
        bsdf = n.get("Principled BSDF")
        tc = n.new("ShaderNodeTexCoord")
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.0, 260.0, 260.0)
        l.new(tc.outputs["Object"], mp.inputs["Vector"])
        nz = n.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 1.0
        nz.inputs["Detail"].default_value = 2.0
        l.new(mp.outputs["Vector"], nz.inputs["Vector"])
        rr = n.new("ShaderNodeMapRange")
        rr.inputs["To Min"].default_value = max(0.05, rough - 0.10)
        rr.inputs["To Max"].default_value = rough + 0.14
        l.new(nz.outputs["Fac"], rr.inputs["Value"])
        l.new(rr.outputs["Result"], bsdf.inputs["Roughness"])
    return m


def mat_paint(name, base=WHITE_PAINT, rough=0.45):
    return _bsdf(name, base, rough)


def mat_emit(name, color=ACRYLIC, strength=6.0, base=None):
    return _bsdf(name, base or color, 0.30, emit=color, emit_str=strength)


def mat_glass(name="M_Glass", tint=(0.86, 0.92, 0.92, 1.0)):
    m = _bsdf(name, tint, 0.05, alpha=0.28, transmission=1.0, ior=1.5)
    return m


# --------------------------------------------------------------- geometry ---
def _mesh_obj(bm, name, mat=None, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.validate()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    if mat is not None:
        ob.data.materials.append(mat)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return ob


def box(name, sx, sy, sz, loc=(0.0, 0.0, 0.0), mat=None, bevel=0.0, segs=2,
        rot=(0.0, 0.0, 0.0), origin='base'):
    """Axis-aligned box; origin at base-center by default."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    dz = sz * 0.5 if origin == 'base' else 0.0
    bmesh.ops.translate(bm, vec=(0.0, 0.0, dz), verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
                        offset=bevel, segments=segs, profile=0.5,
                        affect='EDGES', clamp_overlap=True, loop_slide=True)
    R = Euler(rot, 'XYZ').to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=R, verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
    return _mesh_obj(bm, name, mat, smooth=(bevel > 0))


def cyl(name, r, h, loc=(0, 0, 0), axis='Z', segs=48, mat=None, r2=None,
        bevel=0.0, origin='base', rot=(0.0, 0.0, 0.0)):
    """Cylinder / truncated cone along `axis`, origin at base-center."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                          radius1=r, radius2=(r if r2 is None else r2),
                          depth=h)                      # centred on the origin
    if axis == 'X':
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'Y'),
                         verts=bm.verts)
    elif axis == 'Y':
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi / 2, 3, 'X'),
                         verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
                        offset=bevel, segments=2, profile=0.5,
                        affect='EDGES', clamp_overlap=True)
    if origin == 'base':
        off = {'X': (h * 0.5, 0, 0), 'Y': (0, h * 0.5, 0), 'Z': (0, 0, h * 0.5)}[axis]
        bmesh.ops.translate(bm, vec=off, verts=bm.verts)
    R = Euler(rot, 'XYZ').to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=R, verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
    return _mesh_obj(bm, name, mat, smooth=bevel > 0)


def torus(name, R, r, loc=(0, 0, 0), axis='Z', maj=64, mino=16, mat=None,
          arc=2.0 * math.pi, rot=(0.0, 0.0, 0.0), smooth=True):
    """Torus / arc-segment of a torus (arc<2pi leaves it open)."""
    bm = bmesh.new()
    closed = abs(arc - 2.0 * math.pi) < 1e-6
    n_maj = maj if closed else maj + 1
    rings = []
    for i in range(n_maj):
        a = arc * i / maj
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for j in range(mino):
            b = 2.0 * math.pi * j / mino
            rr = R + r * math.cos(b)
            ring.append(bm.verts.new((rr * ca, rr * sa, r * math.sin(b))))
        rings.append(ring)
    for i in range(maj if closed else maj):
        i2 = (i + 1) % n_maj if closed else i + 1
        for j in range(mino):
            j2 = (j + 1) % mino
            bm.faces.new((rings[i][j], rings[i][j2], rings[i2][j2], rings[i2][j]))
    # a closed torus needs no cap faces (adding them duplicated verts)
    bm.normal_update()
    if axis == 'X':
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'Y'),
                         verts=bm.verts)
    elif axis == 'Y':
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi / 2, 3, 'X'),
                         verts=bm.verts)
    Rm = Euler(rot, 'XYZ').to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Rm, verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
    return _mesh_obj(bm, name, mat, smooth=smooth)


def pipe(name, pts, radius, mat=None, resolution=6, smooth=True, closed=False,
         tube_segs=14):
    """Round tube through a polyline (curve bevel -> mesh). Great for handrails."""
    cu = bpy.data.curves.new(name + "_cu", 'CURVE')
    cu.dimensions = '3D'
    sp = cu.splines.new('NURBS')
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p[0], p[1], p[2], 1.0)
    sp.order_u = 3
    sp.use_endpoint_u = not closed
    sp.use_cyclic_u = closed
    cu.bevel_depth = radius
    cu.bevel_resolution = max(1, (tube_segs // 4) - 1)
    cu.use_fill_caps = True
    cu.resolution_u = resolution
    ob = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(ob)
    if mat:
        cu.materials.append(mat)
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.convert(target='MESH')
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    if smooth:
        for p in ob.data.polygons:
            p.use_smooth = True
    return ob


def plate_grid(name, sx, sy, thick, bars, gap, loc=(0, 0, 0), axis='Z', mat=None):
    """Slatted grate: frame + parallel bars. axis = normal direction."""
    parts = [box(name + "_frame", sx, sy, thick, (0, 0, 0), mat, bevel=thick * 0.15)]
    return parts[0]


def apply_transform(ob):
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    ob.select_set(False)
    return ob


def join(objs, name, mat=None):
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    ob.data.name = name
    for o in bpy.context.selected_objects:
        o.select_set(False)
    return ob


def mirror_dup(ob, axis='X', name=None):
    d = ob.copy()
    d.data = ob.data.copy()
    d.name = name or (ob.name + "_m")
    bpy.context.collection.objects.link(d)
    s = [1.0, 1.0, 1.0]
    s['XYZ'.index(axis)] = -1.0
    d.scale = s
    apply_transform(d)
    # flip normals after negative scale
    me = d.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return d


# ------------------------------------------------------------------ UVs -----
def uv_box(ob, scale=1.0, offset=(0.0, 0.0)):
    """World-space box projection (1 UV unit = `scale` meters)."""
    me = ob.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uvl = me.uv_layers[0]
    mw = ob.matrix_world
    for poly in me.polygons:
        n = (mw.to_3x3() @ poly.normal).normalized()
        ax = max(range(3), key=lambda k: abs(n[k]))
        for li in poly.loop_indices:
            v = mw @ me.vertices[me.loops[li].vertex_index].co
            if ax == 2:
                u, w = v.x, v.y
            elif ax == 0:
                u, w = v.y, v.z
            else:
                u, w = v.x, v.z
            uvl.data[li].uv = (u / scale + offset[0], w / scale + offset[1])


# ------------------------------------------------------- studio and render ---
def _bbox(objs):
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for ob in objs:
        for c in ob.bound_box:
            w = ob.matrix_world @ Vector(c)
            for i in range(3):
                lo[i] = min(lo[i], w[i])
                hi[i] = max(hi[i], w[i])
    return lo, hi


def studio(objs, view=(1.0, -1.25, 0.62), lens=62.0, bg=0.055, floor=True,
           key=900.0, extra=1.0, floor_z=None):
    """Neutral product-shot rig auto-framed on `objs`."""
    lo, hi = _bbox(objs)
    ctr = (lo + hi) * 0.5
    size = (hi - lo)
    rad = max(size.length * 0.5, 0.25)

    sc = bpy.context.scene
    world = bpy.data.worlds.new("W")
    sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (bg, bg, bg * 1.05, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

    if floor:
        fz = lo.z if floor_z is None else floor_z
        f = box("_floor", rad * 14, rad * 14, 0.02,
                (ctr.x, ctr.y, fz - 0.011), mat_paint("M_Studio_Floor",
                                                      (0.30, 0.31, 0.32, 1), 0.55))
        bpy.context.view_layer.objects.active = f

    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = lens
    cam = bpy.data.objects.new("Cam", cam_data)
    bpy.context.collection.objects.link(cam)
    v = Vector(view).normalized()
    rad = max(rad, 0.15)
    half_v = math.atan(13.5 / lens)          # 4:3 frame, 36 mm sensor
    dist = rad / math.tan(half_v) * 1.28
    cam.location = ctr + v * dist
    cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam

    def area(name, loc, energy, sz, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.energy = energy
        ld.size = sz
        ld.shape = 'SQUARE'
        ld.color = color
        o = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(o)
        o.location = loc
        d = (ctr - Vector(loc))
        o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        return o

    r = rad * 2.6
    area("Key", ctr + Vector((r * 1.15, -r * 1.35, r * 1.5)), key * extra,
         rad * 2.2, (1.0, 0.98, 0.94))
    area("Fill", ctr + Vector((-r * 1.5, -r * 0.5, r * 0.7)), key * 0.30 * extra,
         rad * 2.6, (0.90, 0.95, 1.0))
    area("Rim", ctr + Vector((-r * 0.4, r * 1.6, r * 1.2)), key * 0.55 * extra,
         rad * 1.6, (1.0, 1.0, 1.0))
    return cam


def render(path, res=(1200, 900), samples=64, transparent=False):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = path
    sc.render.film_transparent = transparent
    try:
        sc.cycles.samples = samples
        sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 6
        sc.cycles.transmission_bounces = 4
    except Exception:
        pass
    bpy.ops.render.render(write_still=True)
    return path


# ------------------------------------------------------------ export/report ---
def export_fbx(objs, name):
    for o in bpy.context.selected_objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = objs[0]
    for o in objs:
        o.select_set(True)
    fp = os.path.join(MESH_DIR, name + ".fbx")
    bpy.ops.export_scene.fbx(
        filepath=fp, use_selection=True, object_types={'MESH'},
        apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y',
        mesh_smooth_type='FACE', use_mesh_modifiers=True,
        bake_space_transform=False, use_tspace=True,
        embed_textures=False, path_mode='AUTO')
    for o in bpy.context.selected_objects:
        o.select_set(False)
    return fp


def triangulate_ngons(ob, limit=4):
    """Split n-gons (cyl caps) so FBX tangent space is clean."""
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    ng = [f for f in bm.faces if len(f.verts) > limit]
    if ng:
        bmesh.ops.triangulate(bm, faces=ng, quad_method='BEAUTY', ngon_method='BEAUTY')
        bm.to_mesh(me)
        me.update()
    bm.free()


def finalize(name, objs, tags=None, notes="", pivot="base-center",
             res=(1200, 900), samples=64, view=(1.0, -1.25, 0.62),
             save_blend=True, build_preview=True, uv_scale=1.0,
             join_parts=True, lens=62.0, floor=True, floor_z=None):
    objs = [o for o in objs if o is not None and o.type == 'MESH']
    if not objs:
        raise RuntimeError("no mesh objects for " + name)
    for o in objs:
        if not o.name.startswith("SM_"):
            o.name = "SM_" + o.name
        uv_box(o, uv_scale)
        triangulate_ngons(o)
    if join_parts and len(objs) > 1:
        objs = [join(objs, name)]
    for o in objs:
        o.data.name = o.name

    lo, hi = _bbox(objs)
    dims = (hi - lo)
    tris = 0
    for o in objs:
        me = o.data
        tris += sum(max(0, len(p.vertices) - 2) for p in me.polygons)

    info = {
        "name": name,
        "objects": [o.name for o in objs],
        "materials": sorted({s.material.name for o in objs for s in o.material_slots if s.material}),
        "dims_m": [round(dims.x, 3), round(dims.y, 3), round(dims.z, 3)],
        "bbox_min": [round(x, 3) for x in lo],
        "bbox_max": [round(x, 3) for x in hi],
        "tris": int(tris),
        "verts": int(sum(len(o.data.vertices) for o in objs)),
        "pivot": pivot,
        "tags": tags or [],
        "notes": notes,
        "scripts": [os.path.basename(bpy.data.filepath)] if bpy.data.filepath else [],
    }

    fbx = export_fbx(objs, name)
    info["fbx"] = fbx

    if build_preview:
        studio(objs, view=view, lens=lens, floor=floor, floor_z=floor_z)
        png = os.path.join(PREVIEW_DIR, name + ".png")
        render(png, res=res, samples=samples)
        info["preview"] = png

    if save_blend:
        bp = os.path.join(BLEND_DIR, name + ".blend")
        bpy.ops.wm.save_as_mainfile(filepath=bp, copy=True)
        info["blend"] = bp

    print("ASSET_JSON " + json.dumps(info, ensure_ascii=True))
    return info
