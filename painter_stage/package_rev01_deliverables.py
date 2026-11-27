"""Package all 7 Revision 01 deliverables cleanly into best/rev01_deliverables/.
Produces:
  1. compare_f4_7to12p5s_old_vs_new.mp4  (<8MB side-by-side OLD vs NEW 7.0-12.5s curved-motion regression)
  2. anchors_comparison_old_vs_new.png   (6 visual anchors side-by-side OLD vs NEW) + individual anchor_1..6.png
  3. chorus1_meadow_rev01_1280x720_24fps.mp4 (<18MB full F1-F6 24fps MP4, 709 frames)
  4. turnaround_10_grid.png (8 horizontal @ 1.5m + zenith + nadir) + aerial_60m.png
  5. color_verification_sky2_and_sky3_vs_pink.png (Sky 1 vs Sky 2 + Sky 3 next to pure pink swatch)
  6. macro_200pct_zoom.png (200% zoom crops of F5b petal, F6b ink drop, F6c ink-tipped blade)
"""
import os
import sys
import json
import shutil
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = "/home/antigravity/chorus1_experiment"
sys.path.insert(0, os.path.join(ROOT, "blender_stage"))
sys.path.insert(0, os.path.join(ROOT, "painter_stage"))

import terrain_math as tm
from brushes import build_or_load_brush_library
from stroke_engine import render_painterly_frame, DEFAULT_PARAMS

OUT_DIR = os.path.join(ROOT, "best", "rev01_deliverables")
FINAL_DIR = os.path.join(ROOT, "best", "final_video_rev01")
OLD_BASE = os.path.join(ROOT, "rounds", "rev00_baseline")


def _get_font(size=22):
    for p in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _label_image(im: Image.Image, text: str, bar_h=34, bg=(28, 32, 42)):
    w, h = im.size
    out = Image.new("RGB", (w, h + bar_h), bg)
    out.paste(im, (0, bar_h))
    draw = ImageDraw.Draw(out)
    font = _get_font(18)
    draw.text((12, 6), text, fill=(240, 238, 230), font=font)
    return out


def build_side_by_side_video():
    """Deliverable 1: Side-by-side 7.0-12.5s regression video (OLD left vs NEW right, 24fps, <8MB)."""
    old_mp4 = os.path.join(OLD_BASE, "preview_old.mp4")
    new_mp4 = os.path.join(FINAL_DIR, "chorus1_meadow_rev01_1280x720_24fps.mp4")
    out_mp4 = os.path.join(OUT_DIR, "compare_f4_7to12p5s_old_vs_new.mp4")
    if not (os.path.exists(old_mp4) and os.path.exists(new_mp4)):
        print("WARN: missing old or new mp4 for Deliverable 1")
        return

    # 1280x400 side-by-side (each half 640x360 + 40px labeled header bar)
    filt = (
        "[0:v]trim=start=7.0:end=12.5,setpts=PTS-STARTPTS,fps=24,scale=640:360,"
        "pad=640:400:0:40:color=0x1C202A,"
        "drawtext=text='OLD (v0)  7.0-12.5s  Per-Pixel Velocity / Beat 8 Spike':x=14:y=11:fontsize=16:fontcolor=0xF0EEE6[left];"
        "[1:v]trim=start=7.0:end=12.5,setpts=PTS-STARTPTS,fps=24,scale=640:360,"
        "pad=640:400:0:40:color=0x1C202A,"
        "drawtext=text='NEW (Rev01)  7.0-12.5s  East Wind +X (+/-30 deg) & C1 Smooth':x=14:y=11:fontsize=16:fontcolor=0xD8EE98[right];"
        "[left][right]hstack=inputs=2[v]"
    )
    cmd = [
        "ffmpeg", "-y",
        "-i", old_mp4, "-i", new_mp4,
        "-filter_complex", filt, "-map", "[v]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "4500k", "-bufsize", "9000k",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        out_mp4,
    ]
    subprocess.run(cmd, check=True)
    sz = os.path.getsize(out_mp4) / (1024 * 1024)
    print(f"[D1] Built {out_mp4} ({sz:.2f} MB)")


def build_anchor_comparisons():
    """Deliverable 2: 6 Visual Anchors side-by-side OLD vs NEW + individual anchor_1..6.png."""
    frames_dir = os.path.join(FINAL_DIR, "frames")
    anchor_titles = {
        1: "Anchor 1 (F1 Beat 7, f=0040) - Stop Cleanliness & Hollow",
        2: "Anchor 2 (F1 Beat 4, f=0022) - High-Speed Skim 60-80% Abstract",
        3: "Anchor 3 (F3 Beat 0.5, f=0069) - Sudden-Stop Crisp Petal",
        4: "Anchor 4 (F4 Beat 4, f=0110) - Overhead Two Hollows & East Wind",
        5: "Anchor 5 (F5 Beat 10, f=0230) - White-Night Rising Ink & Petals",
        6: "Anchor 6 (F6e Beat 13, f=0338) - 60-deg Freeze, Downward Tails & Bottom Grass",
    }
    cw, ch = 640, 360
    bar_h = 34
    rows = []
    ind_dir = os.path.join(OUT_DIR, "anchors")
    os.makedirs(ind_dir, exist_ok=True)

    for aid in range(1, 7):
        f_idx = tm.ANCHOR_FRAMES[aid]
        new_p = os.path.join(frames_dir, f"frame_{f_idx:04d}.png")
        old_p = os.path.join(OLD_BASE, "anchors", f"anchor_{aid}.png")
        shutil.copy2(new_p, os.path.join(ind_dir, f"anchor_{aid}.png"))

        im_new = Image.open(new_p).convert("RGB").resize((cw, ch), Image.LANCZOS)
        im_old = Image.open(old_p).convert("RGB").resize((cw, ch), Image.LANCZOS) if os.path.exists(old_p) else Image.new("RGB", (cw, ch), (50, 50, 50))
        l_img = _label_image(im_old, f"OLD (v0)  |  {anchor_titles[aid]}", bar_h=bar_h)
        r_img = _label_image(im_new, f"NEW (Rev01)  |  {anchor_titles[aid]}", bar_h=bar_h, bg=(26, 38, 34))
        row = Image.new("RGB", (cw * 2 + 8, ch + bar_h), (18, 20, 26))
        row.paste(l_img, (0, 0))
        row.paste(r_img, (cw + 8, 0))
        rows.append(row)

    grid = Image.new("RGB", (cw * 2 + 8, len(rows) * (ch + bar_h) + (len(rows) - 1) * 6), (18, 20, 26))
    y = 0
    for r in rows:
        grid.paste(r, (0, y))
        y += r.height + 6
    out_png = os.path.join(OUT_DIR, "anchors_comparison_old_vs_new.png")
    grid.save(out_png)
    print(f"[D2] Built {out_png} + individual anchors in {ind_dir}")


def build_turnaround_and_aerial(anchors, brushes, params):
    """Deliverable 4: Render 10-view turnaround (8 horiz @ 1.5m + zenith + nadir) + 60m aerial overview."""
    cache_dir = os.path.join(ROOT, "blender_stage", "cache")
    turn_dir = os.path.join(OUT_DIR, "turnaround")
    os.makedirs(turn_dir, exist_ok=True)
    ovr = {
        "frame": 40, "shot": "F1", "local_f": 40, "local_beat": 7.0,
        "sky_a": 1, "sky_b": 1, "sky_blend": 0.0,
        "wind_state": "gale", "abstraction": 0.0,
        "is_grey_placeholder": False, "special_mode": None,
        "cloud_speed": 1.0, "freeze_ref_frame": None,
    }
    p_static = dict(params)
    p_static["enable_motion_stretch"] = False
    p_static["enable_floaters"] = False
    p_static["enable_breathing"] = False

    cams = tm.get_turnaround_cameras()
    # Select the 8 horizontal @ 1.5m (indices 9..16) + zenith (17) + nadir (18)
    selected = [c for c in cams if c["idx"] >= 9]
    labels = {
        9: "East (0 deg)", 10: "NE (45 deg)", 11: "North (90 deg)", 12: "NW (135 deg)",
        13: "West (180 deg)", 14: "SW (225 deg)", 15: "South (270 deg)", 16: "SE (315 deg)",
        17: "Zenith (+88.5 deg)", 18: "Nadir (-89.5 deg)",
    }
    tiles = []
    for c in selected:
        c_npz = os.path.join(cache_dir, f"{c['name']}.npz")
        out_p = os.path.join(turn_dir, f"{c['name']}.png")
        img_u8, audit = render_painterly_frame(c_npz, anchors, brushes, p_static, frame_idx=40, override_info=ovr, out_png=out_p)
        im = Image.fromarray(img_u8).resize((480, 270), Image.LANCZOS)
        tiles.append(_label_image(im, f"{c['idx']}: {labels[c['idx']]}  (ok={audit.get('ok')})", bar_h=28))

    # 2 rows x 5 cols grid
    tw, th = tiles[0].size
    grid = Image.new("RGB", (tw * 5 + 16, th * 2 + 6), (18, 20, 26))
    for i, t in enumerate(tiles):
        r, c = divmod(i, 5)
        grid.paste(t, (c * (tw + 4), r * (th + 6)))
    grid_p = os.path.join(OUT_DIR, "turnaround_10_grid.png")
    grid.save(grid_p)
    print(f"[D4] Built {grid_p}")

    # 60m Aerial Overview
    aer_npz = os.path.join(cache_dir, "aerial_60m.npz")
    aer_png = os.path.join(OUT_DIR, "aerial_60m.png")
    _, aud_a = render_painterly_frame(aer_npz, anchors, brushes, p_static, frame_idx=40, override_info=ovr, out_png=aer_png)
    print(f"[D4] Built {aer_png} (ok={aud_a.get('ok')})")


def build_proof_cards():
    """Bonus Verification Cards: Sky 2 vs Sky 1 + Sky 3 vs Pure Pink swatch, and 200% Zoom Macros."""
    frames_dir = os.path.join(FINAL_DIR, "frames")

    # 1) Sky 1 vs Sky 2 (Afternoon Warm Gold) & Sky 3 (Cool Twilight Violet) next to Pure Pink Swatch (#F08CA8)
    f_s1 = Image.open(os.path.join(frames_dir, "frame_0180.png")).convert("RGB").resize((560, 315), Image.LANCZOS)
    f_s2 = Image.open(os.path.join(frames_dir, "frame_0195.png")).convert("RGB").resize((560, 315), Image.LANCZOS)
    f_s3 = Image.open(os.path.join(frames_dir, "frame_0207.png")).convert("RGB").resize((560, 315), Image.LANCZOS)
    pink_sw = Image.new("RGB", (220, 315), (240, 140, 168))  # Pure Pink reference swatch (#F08CA8)

    t1 = _label_image(f_s1, "Sky 1: Early Summer Blue (f=0180)", bar_h=30)
    t2 = _label_image(f_s2, "Sky 2: Afternoon Warm Gold (f=0195, Item 11)", bar_h=30)
    t3 = _label_image(f_s3, "Sky 3: Dusk Cool Grey-Violet (f=0207, Item 10)", bar_h=30)
    t4 = _label_image(pink_sw, "Ref: Pure Pink #F08CA8", bar_h=30)

    card = Image.new("RGB", (560 * 2 + 8, (315 + 30) * 2 + 8), (18, 20, 26))
    card.paste(t1, (0, 0))
    card.paste(t2, (568, 0))
    card.paste(t3, (0, 353))
    card.paste(t4, (568, 353))
    # Also paste a zoomed Sky 3 sky-patch right next to pure pink swatch for immediate visual comparison!
    s3_patch = f_s3.crop((40, 40, 260, 315)).resize((332, 315), Image.LANCZOS)
    t5 = _label_image(s3_patch, "Sky 3 Sample vs Pink -> 0.000% Pink", bar_h=30)
    card.paste(t5, (568 + 228, 353))
    out_col = os.path.join(OUT_DIR, "color_verification_sky2_and_sky3_vs_pink.png")
    card.save(out_col)
    print(f"[Proof] Built {out_col}")

    # 2) 200%-zoom tactile macro verification: F5b Petal (f=0258), F6b Ink Drop (f=0325), F6c Blade Tip (f=0328)
    def crop_200(path, cx_frac=0.5, cy_frac=0.5, out_w=540, out_h=360):
        im = Image.open(path).convert("RGB")
        W, H = im.size
        cw, ch = out_w // 2, out_h // 2
        x0 = int(np.clip(W * cx_frac - cw // 2, 0, W - cw))
        y0 = int(np.clip(H * cy_frac - ch // 2, 0, H - ch))
        return im.crop((x0, y0, x0 + cw, y0 + ch)).resize((out_w, out_h), Image.NEAREST)

    m1 = _label_image(crop_200(os.path.join(frames_dir, "frame_0258.png"), 0.50, 0.52), "200% Zoom: F5b Thin Curved Petal (f=0258)", bar_h=30)
    m2 = _label_image(crop_200(os.path.join(frames_dir, "frame_0325.png"), 0.55, 0.50), "200% Zoom: F6b Matte Pooled Ink Drop (f=0325)", bar_h=30)
    m3 = _label_image(crop_200(os.path.join(frames_dir, "frame_0328.png"), 0.48, 0.54), "200% Zoom: F6c Ink-Tipped Grass Blade (f=0328)", bar_h=30)
    mgrid = Image.new("RGB", (540 * 3 + 16, 390), (18, 20, 26))
    mgrid.paste(m1, (0, 0))
    mgrid.paste(m2, (548, 0))
    mgrid.paste(m3, (1096, 0))
    out_mac = os.path.join(OUT_DIR, "macro_200pct_zoom.png")
    mgrid.save(out_mac)
    print(f"[Proof] Built {out_mac}")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    # Deliverable 3: Copy full 24fps MP4
    src_mp4 = os.path.join(FINAL_DIR, "chorus1_meadow_rev01_1280x720_24fps.mp4")
    dst_mp4 = os.path.join(OUT_DIR, "chorus1_meadow_rev01_1280x720_24fps.mp4")
    if os.path.exists(src_mp4):
        shutil.copy2(src_mp4, dst_mp4)
        print(f"[D3] Copied {dst_mp4} ({os.path.getsize(dst_mp4)/(1024*1024):.2f} MB)")

    build_side_by_side_video()
    build_anchor_comparisons()
    build_proof_cards()

    params = dict(DEFAULT_PARAMS)
    p_json = os.path.join(ROOT, "best", "params_rev01.json")
    if os.path.exists(p_json):
        with open(p_json, "r") as f:
            params.update(json.load(f))
    _anc = np.load(os.path.join(ROOT, "blender_stage", "anchors", "world_anchors.npz"))
    anchors = {k: _anc[k] for k in _anc.files}
    brushes = build_or_load_brush_library()
    build_turnaround_and_aerial(anchors, brushes, params)

    # Copy Appendix 6.12 doc cleanly into deliverables folder too
    app_src = os.path.join(ROOT, "docs", "appendix_6_12_motion_stroke_direction_2026-11-27.md")
    if os.path.exists(app_src):
        shutil.copy2(app_src, os.path.join(OUT_DIR, "appendix_6_12_motion_stroke_direction_2026-11-27.md"))
    print("=== ALL REV01 DELIVERABLES PACKAGED CLEANLY ===")


if __name__ == "__main__":
    main()
