# -*- coding: utf-8 -*-
"""
r3 REV internal pre-research branch (2026-12-27)
Based directly on r2 证据草案 (campus_v4_acc_r2_20261227.blend), not on rejected r3.
Scope (ONLY these changes):
  1) Delete 38 fabricated 校门·* objects at old Site A (no replacement, no ground-texture edits).
  2) Replace the 3 学生活动中心 axis-aligned AABB hall bodies with satellite-fixed rotated rectangles (LOD2 plain prism; no windows/floors invented).
  3) Delete 4 stale details tied to the old AABB west hall (西厅屋面, 台阶1/2/3); no added skylight.
Explicitly NOT changed / reverted to r2 history:
  - 图文信息中心_v4 is NOT touched (library conflict stays unresolved, awaiting orthophoto + high-res satellite).
  - 综合体育馆 all 3 bodies and 27 roof details are NOT touched (restored to r2 state; wordmark visible as in r2).
  - ACC 16 objects untouched; no model merge; no publish.
Saves to 02_模型/campus_v4_r3_rev_20261227.blend only.
"""
import bpy, bmesh, json, os, math, time

ROOT = r"E:\豆包工作区\豆包交付\校园建模\校园建模2.0\11_重建_v4"
OUT_WORK = os.path.join(ROOT, "_work", "r3_rev")
OUT_BLEND = os.path.join(ROOT, "02_模型", "campus_v4_r3_rev_20261227.blend")
T0 = time.time()

FP_B3_E = [[37.80, 524.05], [51.60, 489.90], [102.83, 510.60], [89.03, 544.75]]
FP_B3_M = [[0.22, 490.73], [10.26, 465.89], [58.38, 485.33], [48.34, 510.17]]
FP_B3_W = [[-64.64, 475.21], [-52.09, 444.16], [17.76, 472.39], [5.22, 503.43]]

def signed_area(poly):
    s = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return 0.5 * s

def ccw(poly):
    return list(poly) if signed_area(poly) > 0 else list(reversed(poly))

def mesh_bbox(ob):
    mw = ob.matrix_world
    pts = [mw @ v.co for v in ob.data.vertices]
    return [round(min(p.x for p in pts), 3), round(min(p.y for p in pts), 3),
            round(min(p.z for p in pts), 3), round(max(p.x for p in pts), 3),
            round(max(p.y for p in pts), 3), round(max(p.z for p in pts), 3)]

def obj_info(ob):
    return {"type": ob.type, "verts": len(ob.data.vertices) if ob.type == 'MESH' else 0,
            "polys": len(ob.data.polygons) if ob.type == 'MESH' else 0,
            "bbox": mesh_bbox(ob) if ob.type == 'MESH' else None}

def add_quad(verts, faces, fmat, p0, p1, z0, z1, mat_idx):
    i0 = len(verts)
    x0, y0 = p0; x1, y1 = p1
    verts.extend([(x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1)])
    faces.append((i0, i0 + 1, i0 + 2, i0 + 3)); fmat.append(mat_idx)

def build_lod2_prism(name, old_ob, poly, height):
    poly = ccw(poly); n = len(poly)
    mats = [m.name if m else None for m in old_ob.data.materials]
    mat_index = {m: i for i, m in enumerate(mats)}
    verts = []; faces = []; fmat = []
    # bottom (dark frame)
    b0 = len(verts)
    for (x, y) in reversed(poly):
        verts.append((x, y, 0.0))
    faces.append(tuple(range(b0, b0 + n))); fmat.append(mat_index.get('v4_frame_dark', 2))
    # top roof (dark frame)
    t0 = len(verts)
    for (x, y) in poly:
        verts.append((x, y, height))
    faces.append(tuple(range(t0, t0 + n))); fmat.append(mat_index.get('v4_frame_dark', 2))
    # plain LOD2 walls + top parapet cap strip (no window/floor pattern invented)
    for i in range(n):
        p0 = poly[i]; p1 = poly[(i + 1) % n]
        add_quad(verts, faces, fmat, p0, p1, 0.0, height - 0.4, mat_index.get('v4_beige_wall', 0))
        # top trim slightly outward? keep same plane for LOD2 simplicity, material band
        add_quad(verts, faces, fmat, p0, p1, height - 0.4, height, mat_index.get('v4_beige_band', 1))
    me = bpy.data.meshes.new(name + "_r3rev_mesh")
    me.from_pydata(verts, [], faces); me.update()
    for m in old_ob.data.materials:
        me.materials.append(m)
    for idx, p in enumerate(me.polygons):
        p.material_index = fmat[idx]
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    return me

manifest = {"branch": OUT_BLEND, "source": "campus_v4_acc_r2_20261227.blend",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "removed_gate": [], "removed_stale": [], "replaced": [], "added": []}

# 1. delete fake gate objects (38)
for ob in [o for o in list(bpy.data.objects) if o.name.startswith("校门·")]:
    data = ob.data
    manifest["removed_gate"].append({"name": ob.name, "type": ob.type,
                                     "bbox": mesh_bbox(ob) if ob.type == 'MESH' else None})
    bpy.data.objects.remove(ob, do_unlink=True)
    if data and data.users == 0:
        if isinstance(data, bpy.types.Mesh): bpy.data.meshes.remove(data)
        elif isinstance(data, bpy.types.Curve): bpy.data.curves.remove(data)

# 2. delete stale details tied to old AABB west hall (4)
for nm in ["学生活动中心·西厅屋面", "学生活动中心·台阶1", "学生活动中心·台阶2", "学生活动中心·台阶3"]:
    ob = bpy.data.objects.get(nm)
    if not ob: continue
    data = ob.data
    manifest["removed_stale"].append({"name": nm, "bbox": mesh_bbox(ob) if ob.type == 'MESH' else None,
                                      "reason": "旧轴对齐西厅 AABB 配套屋面/大台阶；与新旋转矩形轮廓不匹配"})
    bpy.data.objects.remove(ob, do_unlink=True)
    if data and data.users == 0 and isinstance(data, bpy.types.Mesh):
        bpy.data.meshes.remove(data)

# 3. replace only B3 3 hall bodies with rotated rectangles, plain LOD2 prism
for nm, fp in [("学生活动中心·东厅_v4", FP_B3_E),
               ("学生活动中心·中厅_v4", FP_B3_M),
               ("学生活动中心·西厅_v4", FP_B3_W)]:
    ob = bpy.data.objects[nm]
    before = obj_info(ob); old_mesh = ob.data
    new_mesh = build_lod2_prism(nm, ob, fp, before["bbox"][5])
    ob.data = new_mesh
    if old_mesh.users == 0:
        bpy.data.meshes.remove(old_mesh)
    manifest["replaced"].append({"name": nm, "kind": "activity_hall_lod2", "before": before,
                                 "footprint": fp, "new_height": before["bbox"][5],
                                 "note": "仅按 footprints_fixed 旋转矩形重建 LOD2 素体（墙+顶带+深色屋面）；不建窗带/层数/门厅/采光顶",
                                 "after": obj_info(ob)})

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, check_existing=False)
manifest["elapsed_s"] = round(time.time() - T0, 2)
manifest["objects_total"] = len(bpy.data.objects)
with open(os.path.join(OUT_WORK, "build_manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=1)
print("SAVED", OUT_BLEND, "objects", len(bpy.data.objects), "gate", len(manifest["removed_gate"]), "stale", len(manifest["removed_stale"]), "replaced", len(manifest["replaced"]))
