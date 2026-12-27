# 脚本归档说明

本目录为校园建模 2.0 r3_rev 分支生成与核验脚本的**原样归档副本**（2026-12-27），用于说明模型变化与复核口径，不承诺开箱即用。当前包含：

- `build_r3_rev.py`：由 r2 直接生成 r3_rev（Blender）；会写入 `02_模型/campus_v4_r3_rev_20261227.blend`，无新证据不要随便重跑覆盖；
- `dump_fingerprint.py`：Blender 传入 `-- <输出json>` 输出对象/数据块指纹；
- `compare_rev.py`：依赖 `dump_r2.json` 与 `dump_rev.json`，生成 diff_summary 与对象/删除 CSV；
- `make_verify.py`：核对保护基线哈希并生成 `ev_r3_rev_verify.json` 与受影响旧配套 CSV；
- `render_preview.py`：Blender 参数 `-- <输出目录> <前缀>`，输出 7 个固定机位预览；
- `make_figures.py`：依赖 Pillow 与 Windows 字体 `C:\Windows\Fonts\msyh.ttc`，用 r3_evidence 的 r2 渲染作对照生成 4 张拼图；
- `write_shotlist.py`：按重写后的安全/正射口径生成补拍最短清单 CSV；
- `list_fonts.py`：辅助统计字体/网格/曲线名。

**注意**：

1. 脚本顶部 `ROOT = r"E:\豆包工作区\豆包交付\校园建模\校园建模2.0\11_重建_v4"` 等路径为作者本机路径，换机器请先改路径；
2. 本仓库副本由 Windows CRLF 原件转成 LF 存储；如需逐字节核对本地原件哈希，请与 Owner 的本地文件/Release 资产比对，不要只拿 GitHub Raw 文件当哈希原件；
3. 未归档一次性文档补丁 `patch_p2_v11.py`（已执行完毕，不再需要重复运行）。
