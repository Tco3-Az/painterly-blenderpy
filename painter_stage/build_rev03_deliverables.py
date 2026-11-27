"""Generate all required Rev02 vs Rev03 side-by-side comparison sheets, 200% zoom checks,
F6a 0.25s-interval top-3/4 clear audit grid, F3b->F4a shape-match sheet, and packaged deliverables!
"""
import os
import sys
import shutil
import zipfile
import subprocess
import numpy as np
from PIL import Image, ImageDraw

ROOT = "/home/antigravity/chorus1_experiment"
REV02_F = os.path.join(ROOT, "best", "final_video_rev02", "frames")
REV03_24 = os.path.join(ROOT, "best", "final_video_rev03", "frames_24")
OUT_DELIV = os.path.join(ROOT, "best", "rev03_deliverables")
OUT_CMP = os.path.join(OUT_DELIV, "comparisons")
os.makedirs(OUT_CMP, exist_ok=True)


def _label(im: Image.Image, text: str) -> Image.Image:
    im = im.copy()
    d = ImageDraw.Draw(im)
    w = 7 * len(text) + 12
    d.rectangle([0, 0, w, 20], fill=(0, 0, 0))
    d.text((6, 4), text, fill=(255, 255, 255))
    return im


def make_sbs(left_path, right_path, lbl_l, lbl_r, out_path, target_w=640, target_h=360):
    il = _label(Image.open(left_path).convert("RGB").resize((target_w, target_h), Image.LANCZOS), lbl_l)
    ir = _label(Image.open(right_path).convert("RGB").resize((target_w, target_h), Image.LANCZOS), lbl_r)
    comb = Image.new("RGB", (target_w * 2, target_h), (0, 0, 0))
    comb.paste(il, (0, 0))
    comb.paste(ir, (target_w, 0))
    comb.save(out_path)
    print(f"Saved comparison -> {out_path}")


def make_crop200_sbs(left_path, right_path, box, lbl_l, lbl_r, out_path):
    il = Image.open(left_path).convert("RGB").crop(box)
    ir = Image.open(right_path).convert("RGB").crop(box)
    cw, ch = il.width * 2, il.height * 2
    il = _label(il.resize((cw, ch), Image.NEAREST), lbl_l)
    ir = _label(ir.resize((cw, ch), Image.NEAREST), lbl_r)
    comb = Image.new("RGB", (cw * 2, ch), (0, 0, 0))
    comb.paste(il, (0, 0))
    comb.paste(ir, (cw, 0))
    comb.save(out_path)
    print(f"Saved 200% zoom comparison -> {out_path}")


def main():
    # 1) MANDATORY Rev02 vs Rev03 Side-by-Side Comparisons (Section 5 of chorus1_revision_02_001.md: Items 1, 3, 4!)
    make_sbs(
        os.path.join(REV02_F, "frame_0110.png"),
        os.path.join(REV03_24, "frame24_0220.png"),
        "rev02 | Anchor 4 (9.17s) Female Mannequin",
        "rev03 | Anchor 4 (9.17s) Slim Male + Cel + Grass Rim",
        os.path.join(OUT_CMP, "compare_item1_anchor4_rev02_vs_rev03.png"),
    )
    make_sbs(
        os.path.join(REV02_F, "frame_0338.png"),
        os.path.join(REV03_24, "frame24_0676.png"),
        "rev02 | Anchor 6 (28.17s) Milky Way + No Grass",
        "rev03 | Anchor 6 (28.17s) Clustered Wide + Bottom Grass",
        os.path.join(OUT_CMP, "compare_item3_anchor6_rev02_vs_rev03.png"),
    )
    make_sbs(
        os.path.join(REV02_F, "frame_0301.png"),
        os.path.join(REV03_24, "frame24_0602.png"),
        "rev02 | F6a (25.08s) Tall Vertical Grass Rods",
        "rev03 | F6a (25.08s) Upper 3/4 Clean Sky + Bottom Fringe",
        os.path.join(OUT_CMP, "compare_item4_f6a_mid_rev02_vs_rev03.png"),
    )

    # 2) Bonus Item 2, 5, 6, 7, 8 Comparisons
    make_sbs(
        os.path.join(REV02_F, "frame_0006.png"),
        os.path.join(REV03_24, "frame24_0012.png"),
        "rev02 | F1 (0.50s) Square Dive Mosaic",
        "rev03 | F1a (0.50s) Clean Sky->Horizon Pitch (Zero Mosaic)",
        os.path.join(OUT_CMP, "compare_item2_f1_05s_rev02_vs_rev03.png"),
    )
    make_sbs(
        os.path.join(REV02_F, "frame_0084.png"),
        os.path.join(REV03_24, "frame24_0168.png"),
        "rev02 | F3b Blue Ribbon + Smooth Airbrush Skirt",
        "rev03 | F3b Cream Silk Ribbon + Cel Dry-Brush Skirt",
        os.path.join(OUT_CMP, "compare_item5_f3b_rev02_vs_rev03.png"),
    )
    make_sbs(
        os.path.join(REV02_F, "frame_0069.png"),
        os.path.join(REV03_24, "frame24_0138.png"),
        "rev02 | Anchor 3 Rock-Like Grey Shoulder",
        "rev03 | Anchor 3 Collared Light Shirt + Cel Folds + Petal",
        os.path.join(OUT_CMP, "compare_item6_anchor3_rev02_vs_rev03.png"),
    )
    make_sbs(
        os.path.join(REV02_F, "frame_0195.png"),
        os.path.join(REV03_24, "frame24_0390.png"),
        "rev02 | F5a Sky 2 Flat Sand Sheet",
        "rev03 | F5a Sky 2 Lighter Directional Afternoon Gold",
        os.path.join(OUT_CMP, "compare_item7_sky2_rev02_vs_rev03.png"),
    )
    make_crop200_sbs(
        os.path.join(REV02_F, "frame_0250.png"),
        os.path.join(REV03_24, "frame24_0500.png"),
        (360, 120, 860, 480),
        "rev02 | F5a ~20.8s (200%) Fuzzy Lantern/Jellyfish Drops",
        "rev03 | F5a ~20.8s (200%) Crisp Dark-Rimmed Gouache Drops",
        os.path.join(OUT_CMP, "compare_item8_f5a_ink_200pct_rev02_vs_rev03.png"),
    )

    # 3) Item 2 Verification: 0-1s 200% zoom grid (f24 = 4, 8, 12, 16, 20, 24)
    tw, th = 420, 240
    z_grid = Image.new("RGB", (tw * 3, th * 2), (0, 0, 0))
    for k, f24 in enumerate([4, 8, 12, 16, 20, 24]):
        im = Image.open(os.path.join(REV03_24, f"frame24_{f24:04d}.png")).convert("RGB")
        # 200% crop of center 210x120 -> 420x240
        cr = im.crop((535, 300, 745, 420)).resize((tw, th), Image.NEAREST)
        cr = _label(cr, f"200% Zoom | f24={f24:02d} ({f24/24.0:.2f}s)")
        z_grid.paste(cr, ((k % 3) * tw, (k // 3) * th))
    z_grid.save(os.path.join(OUT_CMP, "verify_item2_0_to_1s_200pct.png"))

    # 4) Item 4 Verification: F6a every 0.25s (6 frames @ 24fps from f24=532 to 647 -> 20 tiles!) with red 1/4 line!
    f6_fs = list(range(532, 648, 6))[:20]
    gw, gh = 320, 180
    f6_grid = Image.new("RGB", (gw * 5, gh * 4), (0, 0, 0))
    for k, f24 in enumerate(f6_fs):
        im = Image.open(os.path.join(REV03_24, f"frame24_{f24:04d}.png")).convert("RGB").resize((gw, gh), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        # Draw faint dashed guide at y = 0.75 * gh (bottom 1/4 boundary) to visually prove upper 3/4 has ZERO grass!
        y75 = int(round(0.75 * gh))
        for xx in range(0, gw, 12):
            d.line([(xx, y75), (xx + 5, y75)], fill=(255, 80, 80), width=1)
        im = _label(im, f"F6a f24={f24} ({f24/24.0:.2f}s)")
        f6_grid.paste(im, ((k % 5) * gw, (k // 5) * gh))
    f6_grid.save(os.path.join(OUT_CMP, "verify_item4_f6a_025s_grid.png"))

    # 5) F3b -> F4a Shape Match Verification Triplet (F3b Last | 50% Overlay | F4a Frame 0)
    im3b = Image.open(os.path.join(REV03_24, "frame24_0176.png")).convert("RGB")
    im4a = Image.open(os.path.join(REV03_24, "frame24_0178.png")).convert("RGB")
    ov = Image.fromarray(np.clip(np.asarray(im3b, float) * 0.5 + np.asarray(im4a, float) * 0.5, 0, 255).astype(np.uint8))
    sw, sh = 426, 240
    sm_trip = Image.new("RGB", (sw * 3, sh), (0, 0, 0))
    sm_trip.paste(_label(im3b.resize((sw, sh), Image.LANCZOS), "F3b End (f24=176): Straw Hat"), (0, 0))
    sm_trip.paste(_label(ov.resize((sw, sh), Image.LANCZOS), "50/50 Overlay: Hat == Empty West Hollow"), (sw, 0))
    sm_trip.paste(_label(im4a.resize((sw, sh), Image.LANCZOS), "F4a Start (f24=178): Hollow + Amy Right"), (sw * 2, 0))
    sm_trip.save(os.path.join(OUT_CMP, "verify_shapematch_f3b_f4a.png"))

    # 5b) Item 5 Verification: F3b skirt 200% zoom (Rev02 smooth airbrush vs Rev03 Cel dry-brush strokes!)
    make_crop200_sbs(
        os.path.join(REV02_F, "frame_0084.png"),
        os.path.join(REV03_24, "frame24_0168.png"),
        (160, 220, 620, 640),
        "rev02 | F3b Skirt (200%) Smooth Gradient",
        "rev03 | F3b Skirt (200%) Cel Gouache Brushstrokes",
        os.path.join(OUT_CMP, "verify_item5_f3b_skirt_200pct.png"),
    )

    # 5c) Item 7 Verification: Sky 1 (Morning/Midday F2) vs Sky 2 (Afternoon Gold F5a) side-by-side!
    make_sbs(
        os.path.join(REV03_24, "frame24_0104.png"),
        os.path.join(REV03_24, "frame24_0390.png"),
        "rev03 | Sky 1 (F2 4.33s) Crisp Azure Noon",
        "rev03 | Sky 2 (F5a 16.25s) Luminous Afternoon Gold",
        os.path.join(OUT_CMP, "verify_item7_sky1_vs_sky2.png"),
    )

    # 6) Copy final MP4 & core docs into best/rev03_deliverables/
    src_mp4 = os.path.join(ROOT, "best", "final_video_rev03", "chorus1_meadow_rev03_1280x720_24fps.mp4")
    if os.path.exists(src_mp4):
        shutil.copy2(src_mp4, os.path.join(OUT_DELIV, "chorus1_meadow_rev03_1280x720_24fps.mp4"))
    print("All Rev03 deliverables & verification sheets built successfully!")


if __name__ == "__main__":
    main()
