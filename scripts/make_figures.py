# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
import os
ROOT = r"E:\豆包工作区\豆包交付\校园建模\校园建模2.0\11_重建_v4"
OLD = os.path.join(ROOT, "_work", "r3_evidence", "renders")
NEW = os.path.join(ROOT, "_work", "r3_rev", "renders")
OUT = os.path.join(ROOT, "_work", "r3_rev", "figures")
os.makedirs(OUT, exist_ok=True)
FONT = r"C:\Windows\Fonts\msyh.ttc"
def font(sz): return ImageFont.truetype(FONT, sz)

def grid_fig(pairs, out, title_l="r2 证据草案（改前）", title_r="r3_rev 内部预研（改后）", panel=(720, 480), cols=2):
    rows = (len(pairs) + cols - 1) // cols
    W, H = cols * panel[0], rows * panel[1] + 70
    canvas = Image.new("RGB", (W, H), (247, 247, 245)); d = ImageDraw.Draw(canvas)
    d.text((20, 18), title_l, fill=(30, 70, 130), font=font(28))
    d.text((panel[0] + 20, 18), title_r, fill=(20, 110, 60), font=font(28))
    for i, (a, b, cap) in enumerate(pairs):
        col = i % cols; row = i // cols
        x = col * panel[0]; y = 62 + row * panel[1]
        for j, p in enumerate([a, b]):
            im = Image.open(p).convert("RGB").resize(panel, Image.LANCZOS)
            canvas.paste(im, (x + j * (panel[0] // 2), y))
        d.rectangle([x, y, x + panel[0] - 1, y + panel[1] - 1], outline=(180, 180, 180), width=2)
        d.rectangle([x + 8, y + panel[1] - 40, x + 250, y + panel[1] - 6], fill=(255, 255, 255))
        d.text((x + 16, y + panel[1] - 38), cap, fill=(20, 20, 20), font=font(20))
    canvas.save(out)

# figure B3: top and oblique, left r2 / right rev
pairs = []
for shot, cap in [("b3_top", "顶视：旋转矩形轮廓（r2→r3_rev）"), ("b3_oblique", "斜视：LOD2素体，立面窗带未建")]:
    pairs.append((os.path.join(OLD, f"r2_before_{shot}.png"), os.path.join(NEW, f"r3rev_after_{shot}.png"), cap))
# custom 2 rows: each row is a before/after pair (2 cols)
W, H = 1440, 2 * 480 + 70
cv = Image.new("RGB", (W, H), (247, 247, 245)); d = ImageDraw.Draw(cv)
d.text((20, 15), "r2 证据草案（改前）", fill=(30, 70, 130), font=font(26))
d.text((740, 15), "r3_rev 内部预研（改后；不验收）", fill=(20, 110, 60), font=font(26))
for i, (shot, cap) in enumerate([("b3_top", "顶视：三厅改按 footprints_fixed 旋转矩形"), ("b3_oblique", "斜视：仅LOD2素体；窗带/层数/门头不建")]):
    y = 62 + i * 480
    for j, (p, lab) in enumerate([(os.path.join(OLD, f"r2_before_{shot}.png"), "r2"), (os.path.join(NEW, f"r3rev_after_{shot}.png"), "r3_rev")]):
        im = Image.open(p).convert("RGB").resize((720, 480), Image.LANCZOS)
        cv.paste(im, (j * 720, y))
    d.rectangle([0, y + 440, 1440, y + 480], fill=(255, 255, 255))
    d.text((16, y + 446), cap, fill=(20, 20, 20), font=font(20))
cv.save(os.path.join(OUT, "fig_rev_b3_r2_vs_r3rev_20261227.png"))

# figure gate: 1 row, 960x640 each; mark residual patch on right
W, H = 1920, 640 + 112
cv = Image.new("RGB", (W, H), (247, 247, 245)); d = ImageDraw.Draw(cv)
d.text((20, 15), "r2 证据草案（改前）", fill=(30, 70, 130), font=font(26))
d.text((980, 15), "r3_rev 内部预研（改后；38件门体已删，底图残影仍在）", fill=(160, 50, 30), font=font(24))
for j, p in enumerate([os.path.join(OLD, "r2_before_gate_site_top.png"), os.path.join(NEW, "r3rev_after_gate_site_top.png")]):
    im = Image.open(p).convert("RGB")
    cv.paste(im, (j * 960, 62))
d = ImageDraw.Draw(cv)
d.rectangle([960 + 505, 62 + 392, 960 + 610, 62 + 500], outline=(220, 30, 30), width=4)
d.text((960 + 615, 62 + 430), "旧门址灰白/淡蓝亮斑\n仍在（未清理，已知未解决）", fill=(220, 30, 30), font=font(19))
d.rectangle([0, 702, 1920, 752], fill=(255, 255, 255)); d.text((20, 716), "仅删对象，未修贴图；不能把删件表述为场地已干净。", fill=(30, 30, 30), font=font(20))
cv.save(os.path.join(OUT, "fig_rev_gate_residual_r2_vs_r3rev_20261227.png"))

# figure gym: oblique; show wordmark restored visible
W, H = 1920, 640 + 112
cv = Image.new("RGB", (W, H), (247, 247, 245)); d = ImageDraw.Draw(cv)
d.text((20, 15), "r2 证据草案（改前）", fill=(30, 70, 130), font=font(26))
d.text((980, 15), "r3_rev 内部预研（改后：撤回r3体育馆新体量，恢复r2原件）", fill=(20, 110, 60), font=font(23))
for j, p in enumerate([os.path.join(OLD, "r2_before_gym_oblique.png"), os.path.join(NEW, "r3rev_after_gym_oblique.png")]):
    im = Image.open(p).convert("RGB")
    cv.paste(im, (j * 960, 62))
d = ImageDraw.Draw(cv)
d.rectangle([0, 702, 1920, 752], fill=(255, 255, 255)); d.text((20, 716), "主馆左侧立面“红山湖体育馆”金字牌保持可见（与r2同）；旧馆体/旧配套均原样保留，不代表已核实现实立面。", fill=(30, 30, 30), font=font(19))
cv.save(os.path.join(OUT, "fig_rev_gym_wordmark_restored_20261227.png"))

# figure library: top only to show restored
W, H = 1920, 640 + 112
cv = Image.new("RGB", (W, H), (247, 247, 245)); d = ImageDraw.Draw(cv)
d.text((20, 15), "r2 证据草案（改前）", fill=(30, 70, 130), font=font(26))
d.text((980, 15), "r3_rev 内部预研（改后：图文信息中心恢复r2原件，冲突未决）", fill=(20, 110, 60), font=font(23))
for j, p in enumerate([os.path.join(OLD, "r2_before_lib_top.png"), os.path.join(NEW, "r3rev_after_lib_top.png")]):
    cv.paste(Image.open(p).convert("RGB"), (j * 960, 62))
d = ImageDraw.Draw(cv)
d.rectangle([0, 702, 1920, 752], fill=(255, 255, 255)); d.text((20, 716), "本分支不对图文信息中心轮廓作裁定；旧99.2×98.2m与89–90m冲突未决，等B1正射+高分卫星复核。", fill=(30, 30, 30), font=font(19))
cv.save(os.path.join(OUT, "fig_rev_library_restored_20261227.png"))
print("figures written", os.listdir(OUT))

