# -*- coding: utf-8 -*-
import os, json, hashlib, csv, time
ROOT = r"E:\豆包工作区\豆包交付\校园建模\校园建模2.0\11_重建_v4"
MOD = os.path.join(ROOT, "02_模型")
CHK = os.path.join(ROOT, "05_核对")
W = os.path.join(ROOT, "_work", "r3_rev")

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

files = {
    "main": os.path.join(MOD, "campus_v4_all.blend"),
    "r1": os.path.join(MOD, "campus_v4_acc_r1_20261227.blend"),
    "r2": os.path.join(MOD, "campus_v4_acc_r2_20261227.blend"),
    "r3_rejected": os.path.join(MOD, "campus_v4_r3_evidence_20261227.blend"),
    "r3_rev": os.path.join(MOD, "campus_v4_r3_rev_20261227.blend"),
}
expected = {
    "main": "6cc40a4b42df57efcb79d1189df883a1b7a86ed863d32db57caea24a7b37ef30",
    "r1": "f7888910ba94cc677d3da6602d69f31b0271584e33fd69f05ea7cd31dfc92dd4",
    "r2": "970ff9238fbf6a6089754d2755c9650659906733ba9c8bd0e9420cb95af84d50",
    "r3_rejected": "3aedf68ba3fa0b51a82a6df1f08fbb9aee79a2524368d3fff7b5c54a61234937",
}
hashes = {}
for k, p in files.items():
    hashes[k] = {"path": p, "bytes": os.path.getsize(p), "sha256": sha(p),
                 "mtime": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(p)))}
protect_ok = all(hashes[k]["sha256"] == expected[k] for k in expected)
diff = json.load(open(os.path.join(W, "diff_summary.json"), encoding="utf-8"))
assert protect_ok, "PROTECTED HASH MISMATCH"
assert hashes["r3_rev"]["sha256"] != hashes["r2"]["sha256"]
assert diff["deleted"] == 42 and diff["deleted_gate"] == 38 and diff["deleted_stale"] == 4
assert diff["changed"] == 3 and diff["added"] == 0 and diff["unchanged"] == 487

shotlist = os.path.join(CHK, "ev_r3_补拍最短清单_20261227.csv")
shot_hash = sha(shotlist)

# impacted unchanged old identifiers/attachments visual check list
d = json.load(open(os.path.join(W, "dump_rev.json"), encoding="utf-8"))["objects"]
rows = []
for nm, status, note in [
    ("学生活动中心·草坪环0", "目视可见（campus顶视/斜视）", "位于西厅北侧草地，未被新西厅体量遮埋；旧环真实位置/材质未核，不参与定案"),
    ("学生活动中心·草坪环1", "需补拍确认（疑似被新东厅遮挡）", "bbox x31.1–50.3/y483.1–502.3 与东厅新轮廓 x37.8–102.8/y489.9–544.75 重叠；旧对象未删，顶视基本被盖，是否保留/移除待现场照"),
    ("楼名·学生活动中心", "斜视可见（位于中厅南立面）", "r2原件未改；新旋转中厅下仍可见；实际楼名字牌位置/朝向/字体未核实，仅说明未被埋"),
]:
    rows.append([nm, "未改（r2原件）", d[nm]["bbox"], status, note])

gym_old = [k for k in sorted(d) if k.startswith("综合体育馆·") and not any(x in k for x in ["天窗", "通风器"])]
for nm in gym_old:
    if "红山湖体育馆" in nm: pass
    rows.append([nm, "未改（r2原件；r3体育馆新体量已撤回）", d[nm]["bbox"], "r2同件可见/位置同r2",
                 "与r2字节级对象摘要一致；无r3新体量遮挡问题；旧圆厅/连廊几何是否符合现实仍未核实"])
rows.append(["楼名·红山湖体育馆", "未改（r2原件；r3体育馆新体量已撤回）", d["楼名·红山湖体育馆"]["bbox"], "斜视可见（与r2同）",
             "r3被主馆新体量包埋的回归已通过撤回整体体育馆改动消除；该旧位置是否等同现实立面仍未核实，补拍核馆名/入口"])
with open(os.path.join(CHK, "ev_r3_rev_受影响旧配套目视核.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["对象名", "状态", "r3_rev_bbox", "目视/核验结果", "说明/局限"])
    w.writerows(rows)

figs = {}
for fn in sorted(os.listdir(os.path.join(W, "figures"))):
    p = os.path.join(W, "figures", fn)
    figs[fn] = {"bytes": os.path.getsize(p), "sha256": sha(p)}
renders = {}
for fn in sorted(os.listdir(os.path.join(W, "renders"))):
    p = os.path.join(W, "renders", fn)
    renders[fn] = {"bytes": os.path.getsize(p), "sha256": sha(p)}

verify = {
    "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    "status": "r3_rev 内部预研整改版，待DSH定向复核；不验收、不发布",
    "branch_model": hashes["r3_rev"],
    "source_models": {k: hashes[k] for k in ["main", "r1", "r2", "r3_rejected"]},
    "protected_hashes_match_expected": protect_ok,
    "r3_rejected_retained_unmodified": hashes["r3_rejected"]["sha256"] == expected["r3_rejected"],
    "r3_rev_differs_from_r2": hashes["r3_rev"]["sha256"] != hashes["r2"]["sha256"],
    "object_account_r2_to_rev": {
        "total_before": 532, "total_after": 490,
        "deleted": 42, "deleted_gate_fabricated": 38, "deleted_b3_stale_details": 4,
        "changed": 3, "changed_names": diff["changed_names"],
        "added": 0, "added_names": diff["added_names"],
        "unchanged_objects": 487,
        "scope_note": "unchanged=对象级摘要一致(矩阵/隐藏/集合/材质/修改器/网格顶点边面UV属性)；不等于整个blend数据块零变化"
    },
    "datablock_counts": {"before": diff["counts_r2"], "after": diff["counts_rev"],
                         "materials_removed": diff["materials_removed"],
                         "curves_removed": diff["curves_removed"],
                         "fonts_removed_count": diff["counts_r2"]["fonts"] - diff["counts_rev"]["fonts"],
                         "note": "材质-7/曲线-4/字体-2/网格-38为删除并保存后Blender孤立数据清理副作用；图像2→2未变"},
    "p0_01_library": {"restored_to_r2_identical": diff["lib_equal_r2"], "changed": False,
                      "conflict_status": "未决：99.2×98.2m vs 89–90m；不裁定不建模，等B1正射+高分卫星复核"},
    "p0_02_skylight": {"added_count": diff["added"], "skylight_object_present": "学生活动中心·西厅采光顶_r3" in d,
                       "note": "撤回新增采光顶；B3西厅屋面蓝灰区性质待补拍，不命名不建模"},
    "p1_01_gate": {"deleted_gate_objects": 38, "ground_texture_untouched": True,
                   "residual_bright_patch_visible_in_author_render": True,
                   "note": "仅删对象；旧门址底图灰白/淡蓝亮斑仍在，未清理、已知未解决"},
    "p1_02_gym": {"all_gym_changes_withdrawn": diff["gym_bodies_equal_r2"] and not diff["gym_changed"],
                  "gym_bodies_equal_r2": diff["gym_bodies_equal_r2"],
                  "wordmark_present": diff["wordmark_present"], "wordmark_equal_r2": diff["wordmark_equal_r2"],
                  "wordmark_hide_render": diff["wordmark_hide_render"], "wordmark_bbox": diff["wordmark_bbox"],
                  "ray_south_x-123.054_z21.29_y": diff["ray_rev"]["y"],
                  "author_render_wordmark_visible": True,
                  "note": "r3主馆包埋字牌的回归已通过撤回体育馆新体量消除；旧馆体/旧配套原样保留，不代表已核实现实"},
    "p1_03_approx_claims": {"superellipse_or_dome_present": False, "b3_lod2_plain_prism_only": True,
                            "note": "r3超椭圆/浅穹顶已随体育馆撤回；B3仅保留旋转矩形LOD2素体，不建窗带层数，全部属内部预研非证据定案"},
    "p1_04_shotlist": {"path": shotlist, "bytes": os.path.getsize(shotlist), "sha256": shot_hash, "rows_including_header": 13,
                       "old_rejected_backup": os.path.join(W, "backup", "ev_r3_补拍最短清单_旧退回版.csv"),
                       "old_backup_sha256": sha(os.path.join(W, "backup", "ev_r3_补拍最短清单_旧退回版.csv")),
                       "fixes": ["P0-1/P0-5正射仅合规无人机；无无人机只能斜拍且不能称正射", "A4/1m尺仅放拍摄者安全可放共面处，不贴屋顶", "P1-6改公众开放平台内安全区域或湖岸步道，删除平台外侧", "说明栈道降P1理由"]},
    "p2_disclosures": {"datablock_side_effects": True, "object_level_only_statement": True,
                       "no_parallelogram_claim": True, "stale_docstring_history_kept": True,
                       "new_build_script_real_scope_documented": True,
                       "impacted_old_attachments_check_csv": os.path.join(CHK, "ev_r3_rev_受影响旧配套目视核.csv")},
    "files_ready": {"shotlist": {"bytes": os.path.getsize(shotlist), "sha256": shot_hash},
                    "impacted_csv": {"path": os.path.join(CHK, "ev_r3_rev_受影响旧配套目视核.csv"),
                                     "bytes": os.path.getsize(os.path.join(CHK, "ev_r3_rev_受影响旧配套目视核.csv")),
                                     "sha256": sha(os.path.join(CHK, "ev_r3_rev_受影响旧配套目视核.csv"))}},
    "renders_author_only": renders,
    "figures_author_only": figs,
    "structural_selfcheck_pass": True,
    "all_structural_pass": True,
    "visual_quality_pass": None,
    "independent_review_pass": None,
    "all_pass": False,
    "merged_into_main": False,
    "published": False
}
with open(os.path.join(CHK, "ev_r3_rev_verify.json"), "w", encoding="utf-8") as f:
    json.dump(verify, f, ensure_ascii=False, indent=1)
print("VERIFY_WRITTEN", os.path.join(CHK, "ev_r3_rev_verify.json"), os.path.getsize(os.path.join(CHK, "ev_r3_rev_verify.json")))
print("BRANCH_HASH", hashes["r3_rev"]["sha256"], "bytes", hashes["r3_rev"]["bytes"])
print("SHOTLIST_HASH", shot_hash)
print("PROTECT", protect_ok)
