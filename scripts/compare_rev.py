# -*- coding: utf-8 -*-
import json, os, csv
ROOT = r"E:\豆包工作区\豆包交付\校园建模\校园建模2.0\11_重建_v4"
W = os.path.join(ROOT, "_work", "r3_rev")
r2 = json.load(open(os.path.join(W, "dump_r2.json"), encoding="utf-8"))
rv = json.load(open(os.path.join(W, "dump_rev.json"), encoding="utf-8"))
o2, ov = r2["objects"], rv["objects"]
deleted = sorted(set(o2) - set(ov))
added = sorted(set(ov) - set(o2))
changed = sorted([k for k in o2 if k in ov and o2[k] != ov[k]])
unchanged = sorted([k for k in o2 if k in ov and o2[k] == ov[k]])
gate = [k for k in deleted if k.startswith("校门·")]
stale = [k for k in deleted if not k.startswith("校门·")]
print("deleted", len(deleted), "gate", len(gate), "stale", len(stale), stale)
print("added", len(added), added)
print("changed", len(changed), changed)
print("unchanged", len(unchanged))
c2, cv = r2["data_counts"], rv["data_counts"]
print("counts_r2", c2)
print("counts_rev", cv)
for key in ["materials", "images", "curves"]:
    rem = sorted(set(r2["data_names"][key]) - set(rv["data_names"][key]))
    add = sorted(set(rv["data_names"][key]) - set(r2["data_names"][key]))
    print(key, "removed", len(rem), rem, "added", len(add), add)
print("lib_equal", o2["图文信息中心_v4"] == ov["图文信息中心_v4"])
gym_bodies = ["综合体育馆·主馆_v4", "综合体育馆·东馆_v4", "综合体育馆·北馆_v4"]
gym_changed = [k for k in changed if "体育馆" in k]
print("gym_bodies_equal", all(o2[k] == ov[k] for k in gym_bodies), "gym_changed", gym_changed)
wm = "楼名·红山湖体育馆"
print("wordmark", "present", wm in ov, "equal", o2[wm] == ov[wm], "hide_render", ov[wm]["hide_render"], "bbox", ov[wm]["bbox"])
print("ray_r2", r2.get("ray_south_x-123.054_z21.29"), "ray_rev", rv.get("ray_south_x-123.054_z21.29"))
acc = sorted([k for k in unchanged if k.startswith("ACC_")])
print("acc_unchanged_count", len(acc), acc[:3])
for k in changed:
    print("CHG", k, "before", o2[k]["bbox"], "after", ov[k]["bbox"], "verts", o2[k]["mesh"]["nverts"], "->", ov[k]["mesh"]["nverts"], "polys", o2[k]["mesh"]["npolys"], "->", ov[k]["mesh"]["npolys"])
summary = {
    "deleted": len(deleted), "deleted_gate": len(gate), "deleted_stale": len(stale),
    "added": len(added), "changed": len(changed), "unchanged": len(unchanged),
    "changed_names": changed, "added_names": added,
    "stale_deleted_names": stale,
    "counts_r2": c2, "counts_rev": cv,
    "materials_removed": sorted(set(r2["data_names"]["materials"]) - set(rv["data_names"]["materials"])),
    "materials_added": sorted(set(rv["data_names"]["materials"]) - set(r2["data_names"]["materials"])),
    "curves_removed": sorted(set(r2["data_names"]["curves"]) - set(rv["data_names"]["curves"])),
    "curves_added": sorted(set(rv["data_names"]["curves"]) - set(r2["data_names"]["curves"])),
    "images_removed": sorted(set(r2["data_names"]["images"]) - set(rv["data_names"]["images"])),
    "images_added": sorted(set(rv["data_names"]["images"]) - set(r2["data_names"]["images"])),
    "lib_equal_r2": o2["图文信息中心_v4"] == ov["图文信息中心_v4"],
    "gym_bodies_equal_r2": all(o2[k] == ov[k] for k in gym_bodies),
    "gym_changed": gym_changed,
    "wordmark_present": wm in ov, "wordmark_equal_r2": o2[wm] == ov[wm],
    "wordmark_hide_render": ov[wm]["hide_render"], "wordmark_bbox": ov[wm]["bbox"],
    "ray_r2": r2.get("ray_south_x-123.054_z21.29"), "ray_rev": rv.get("ray_south_x-123.054_z21.29"),
    "acc_unchanged_count": len(acc),
}
with open(os.path.join(W, "diff_summary.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=1)

# deletion list CSV
with open(os.path.join(ROOT, "05_核对", "ev_r3_rev_删除对象清单.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "对象名", "类别", "依据/原因"])
    for i, k in enumerate(deleted, 1):
        cat = "校门旧址A·无据假门体" if k.startswith("校门·") else "学生活动中心·旧AABB配套"
        reason = "旧交接与现场证据均无此门体，属r2遗留假门；删对象不改贴图，旧门址底图灰白/淡蓝亮斑仍在" if k.startswith("校门·") else "旧轴对齐西厅AABB的屋面/台阶，与新旋转矩形轮廓不匹配；不新增替代细部"
        w.writerow([i, k, cat, reason])

# before/after CSV
with open(os.path.join(ROOT, "05_核对", "ev_r3_rev_对象前后对照.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["对象名", "变化", "r2_bbox", "r3_rev_bbox", "r2顶点/面", "r3_rev顶点/面", "说明"])
    for k in changed:
        w.writerow([k, "体量替换（仅LOD2素体）", o2[k]["bbox"], ov[k]["bbox"],
                    f"{o2[k]['mesh']['nverts']}/{o2[k]['mesh']['npolys']}", f"{ov[k]['mesh']['nverts']}/{ov[k]['mesh']['npolys']}",
                    "按footprints_fixed旋转矩形改为LOD2素体：墙+顶带+深色屋面；不建窗带/层数/门厅/采光顶；仍属内部预研，不参与证据定案"])
    for k in added:
        w.writerow([k, "新增", "", ov[k]["bbox"], "", f"{ov[k]['mesh']['nverts']}/{ov[k]['mesh']['npolys']}", "（本次不应有新增）"])
print("wrote summary + csv")
