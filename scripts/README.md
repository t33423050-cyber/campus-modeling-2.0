# 脚本归档说明

本目录为校园建模 2.0 r3_rev 分支生成与核验脚本的**原样归档副本**（2026-12-27），用于说明模型变化与复核口径，不承诺开箱即用：

- 脚本顶部 `ROOT = r"E:\豆包工作区\豆包交付\校园建模\校园建模2.0\11_重建_v4"` 等路径为作者本机路径，换机器请先改路径；
- `build_r3_rev.py` 由 Blender 执行，基于 r2 输入；会写入 `02_模型/campus_v4_r3_rev_20261227.blend`，无新证据不要随便重跑覆盖；
- `dump_fingerprint.py` 需 Blender 传入 `-- <输出json>`；`compare_rev.py` 依赖 `dump_r2.json` 与 `dump_rev.json`；
- `render_preview.py` 依赖 Blender，参数为 `-- <输出目录> <前缀>`；
- `make_figures.py` 依赖 Pillow 与 Windows 字体 `C:\Windows\Fonts\msyh.ttc`，并使用 r3_evidence 的 r2 渲染作对照；
- `patch_p2_v11.py` / `write_shotlist.py` 为文档/CSV 一次性补丁与重写脚本，不应在已定稿的 v1.1 文档上重复运行。

**注意**：本仓库副本由 Windows CRLF 原件转成 LF 存储；如需逐字节核对本地原件哈希，请与 Owner 的本地文件/Release 资产比对，不要只拿 GitHub Raw 文件当哈希原件。
