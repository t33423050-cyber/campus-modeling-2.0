# -*- coding: utf-8 -*-
import bpy, sys, json, hashlib, os, mathutils

out_path = sys.argv[sys.argv.index("--") + 1]

def h(seq):
    m = hashlib.sha256()
    for x in seq:
        m.update(repr(x).encode("utf-8"))
    return m.hexdigest()[:16]

def mesh_fp(me):
    return {
        "nverts": len(me.vertices), "nedges": len(me.edges), "npolys": len(me.polygons),
        "vco": h([tuple(round(c, 5) for c in v.co) for v in me.vertices]),
        "edges": h([tuple(e.vertices) for e in me.edges]),
        "polys": h([(tuple(p.vertices), p.material_index, p.use_smooth) for p in me.polygons]),
        "mats": [m.name if m else None for m in me.materials],
        "uv": {uv.name: h([tuple(round(c, 5) for c in d.uv) for d in uv.data]) for uv in me.uv_layers},
        "attrs": sorted([a.name for a in me.attributes]),
    }

def world_bbox(ob):
    if ob.type not in {'MESH', 'CURVE', 'FONT'}: return None
    if ob.type == 'MESH':
        pts = [ob.matrix_world @ v.co for v in ob.data.vertices]
    else:
        pts = [ob.matrix_world @ mathutils.Vector(c) for c in ob.bound_box]
    if not pts:
        return None
    return [round(min(p.x for p in pts), 3), round(min(p.y for p in pts), 3), round(min(p.z for p in pts), 3),
            round(max(p.x for p in pts), 3), round(max(p.y for p in pts), 3), round(max(p.z for p in pts), 3)]

objects = {}
for ob in bpy.data.objects:
    objs = {c.name for c in ob.users_collection}
    mats = [s.material.name if s.material else None for s in ob.material_slots]
    mods = [(m.name, m.type) for m in ob.modifiers]
    fp = {
        "type": ob.type, "hide_render": bool(ob.hide_render), "hide_viewport": bool(ob.hide_viewport),
        "matrix": [tuple(round(x, 6) for x in row) for row in ob.matrix_world],
        "collections": sorted(objs), "materials": mats, "modifiers": mods,
        "bbox": world_bbox(ob),
    }
    if ob.type == 'MESH':
        fp["mesh"] = mesh_fp(ob.data)
    elif ob.type == 'FONT':
        fp["font_body"] = ob.data.body
    objects[ob.name] = fp

data_counts = {
    "objects": len(bpy.data.objects), "meshes": len(bpy.data.meshes), "materials": len(bpy.data.materials),
    "images": len(bpy.data.images), "curves": len(bpy.data.curves), "fonts": len(bpy.data.fonts),
    "collections": len(bpy.data.collections), "cameras": len(bpy.data.cameras), "lights": len(bpy.data.lights),
}
data_names = {
    "materials": sorted([m.name for m in bpy.data.materials]),
    "images": sorted([i.name for i in bpy.data.images]),
    "curves": sorted([c.name for c in bpy.data.curves]),
}

# optional: ray test from south y=480 toward +Y at x=-123.054 z=21.29, first object hit
dg = bpy.context.evaluated_depsgraph_get()
hit = None
if bpy.context.scene:
    import mathutils
    origin = mathutils.Vector((-123.054, 480.0, 21.29)); direction = mathutils.Vector((0, 1, 0))
    ok, loc, norm, idx, ob, mat = bpy.context.scene.ray_cast(dg, origin, direction)
    if ok:
        hit = {"object": ob.name, "y": round(loc.y, 3), "x": round(loc.x, 3), "z": round(loc.z, 3)}

out = {"file": bpy.data.filepath, "data_counts": data_counts, "data_names": data_names,
       "objects": objects, "ray_south_x-123.054_z21.29": hit}
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=0)
print("DUMPED", out_path, data_counts, "objects", len(objects))
