"""Section 4 & 5 of chorus1_cuts_handoff_001.md:
Generates side-by-side (A | B) 24fps candidate comparison clips (1 beat before + 1 beat after, synced with
130 BPM beat-grid click audio!) AND frame-by-frame cut inspection strips for all 7 redesigned cuts.
"""
import os
import sys
import json
import subprocess
import numpy as np
from PIL import Image, ImageDraw

ROOT = "/home/antigravity/chorus1_experiment"
sys.path.insert(0, os.path.join(ROOT, "blender_stage"))
sys.path.insert(0, os.path.join(ROOT, "painter_stage"))

import timeline_24fps as t24
from brushes import build_or_load_brush_library
from stroke_engine import render_painterly_frame, get_shot_motion_profile_24, DEFAULT_PARAMS
from wind_and_floaters import get_floaters_for_info_24
from render_24fps import apply_single_brush_wipe, generate_130bpm_click_wav

CUT_SPECS = [
    # (cut_key, short_name, cut_f24, cut_beat, label_a, label_b, b_needs_alt_cache)
    ("cut1_f1a_f1b", "01_F1a_to_F1b",  22,  2.0, "A: Speed Hard Cut",        "B: Smear Relay",         False),
    ("cut2_f1b_f1c", "02_F1b_to_F1c",  66,  6.0, "A: Beat Impact Stop",      "B: Single Brush Wipe",   False),
    ("cut3_f1c_f2",  "03_F1c_to_F2",   88,  8.0, "A: Abstraction Dissolve",  "B: Hard Cut",            False),
    ("cut4_f2_f3a",  "04_F2_to_F3a",  132, 12.0, "A: Beat Impact Stop",      "B: Single Brush Wipe",   False),
    ("cut5_f3a_f3b", "05_F3a_to_F3b", 156, 14.0, "A: Single Brush Wipe",     "B: Hard Cut",            False),
    ("cut6_f3b_f4a", "06_F3b_to_F4a", 178, 16.0, "A: Shape Match (Hat->Hol)","B: Centered Start Cut",  True),
    ("cut7_f6a_f6b", "07_F6a_to_F6b", 648, 58.5, "A: Const-Speed Hard Cut",  "B: Ease-Out Stop Cut",   True),
]


def _draw_banner(im: Image.Image, text: str):
    d = ImageDraw.Draw(im)
    w = 7 * len(text) + 12
    d.rectangle([0, 0, w, 20], fill=(0, 0, 0))
    d.text((6, 4), text, fill=(255, 255, 255))
    return im


def render_candidate_window(cut_key, variant, f_start, f_end, main_frames_dir, main_cache_dir, alt_cache_dir,
                            anchors, brushes, params, work_dir):
    """Render/collect exact 24fps display frames [f_start..f_end) for Candidate A or B (reusing Candidate A renders!)."""
    ov = {cut_key: variant}
    raw_dir = os.path.join(work_dir, f"{cut_key}_{variant}_raw")
    os.makedirs(raw_dir, exist_ok=True)

    # First ensure every needed canonical raw frame exists
    needed = sorted(set(t24.canonical_render_frame_24(f, ov) for f in range(f_start, f_end)))
    # Also ensure any wipe target frame exists
    for f in range(f_start, f_end):
        ws = t24.get_shot_info_24(f, ov).get("wipe_spec")
        if ws is not None:
            needed.append(t24.canonical_render_frame_24(ws["target_f24"], ov))
    needed = sorted(set(needed))

    paths = {}
    for cid in needed:
        if variant == "A":
            p_main = os.path.join(main_frames_dir, f"f24_{cid:04d}.png")
            if os.path.exists(p_main):
                paths[cid] = p_main
                continue
        p_out = os.path.join(raw_dir, f"f24_{cid:04d}.png")
        if not os.path.exists(p_out):
            info = t24.get_shot_info_24(cid, ov)
            if info["is_grey_placeholder"]:
                im_g = np.zeros((720, 1280, 3), dtype=np.uint8)
                im_g[:, :, 0] = 82; im_g[:, :, 1] = 87; im_g[:, :, 2] = 99
                Image.fromarray(im_g).save(p_out)
            else:
                # Check if Candidate B has an alternate Blender cache for this frame (cut6_B / cut7_B)
                cache_f = info["freeze_ref_f24"] if info.get("freeze_ref_f24") is not None else cid
                c_alt = os.path.join(alt_cache_dir, f"{cut_key}_B", f"f24_{cache_f:04d}.npz")
                c_npz = c_alt if (variant == "B" and os.path.exists(c_alt)) else os.path.join(main_cache_dir, f"f24_{cache_f:04d}.npz")
                # Check if Candidate B's info + m_prof is identical to A -> fast reuse!
                info_a = t24.get_shot_info_24(cid, {cut_key: "A"})
                p_main = os.path.join(main_frames_dir, f"f24_{cid:04d}.png")
                if (variant == "B" and not os.path.exists(c_alt) and os.path.exists(p_main)
                        and abs(info["abstraction"] - info_a["abstraction"]) < 1e-4
                        and info.get("dissolve_east") == info_a.get("dissolve_east")):
                    paths[cid] = p_main
                    continue
                m_prof = get_shot_motion_profile_24(cid, 1280, 720, params, cut_overrides=ov)
                fls = get_floaters_for_info_24(info, cut_overrides=ov)
                render_painterly_frame(
                    c_npz, anchors, brushes, params, frame_idx=info["content_f12"],
                    out_png=p_out, info_24=info, m_prof_24=m_prof, floaters_24=fls,
                )
        paths[cid] = p_out

    # Build display frame list (applying pre-cut wipes cleanly!)
    disp_imgs = []
    wipe_mem = {}
    for f in range(f_start, f_end):
        cid = t24.canonical_render_frame_24(f, ov)
        info = t24.get_shot_info_24(f, ov)
        ws = info.get("wipe_spec")
        if ws is not None:
            wkey = (cid, ws["target_f24"], round(ws["progress"], 3))
            if wkey not in wipe_mem:
                im_a = np.array(Image.open(paths[cid]).convert("RGB"))
                tgt_cid = t24.canonical_render_frame_24(ws["target_f24"], ov)
                im_b = np.array(Image.open(paths[tgt_cid]).convert("RGB"))
                wipe_mem[wkey] = apply_single_brush_wipe(im_a, im_b, ws["progress"], ws["dir_x"], brushes, seed=ws["seed"])
            disp_imgs.append(Image.fromarray(wipe_mem[wkey]))
        else:
            disp_imgs.append(Image.open(paths[cid]).convert("RGB"))
    return disp_imgs


def main():
    main_frames_dir = os.path.join(ROOT, "best", "final_video_rev03", "frames_unique")
    main_cache_dir = os.path.join(ROOT, "blender_stage", "cache_24")
    alt_cache_dir = os.path.join(ROOT, "blender_stage", "cache_24_alt")
    out_root = os.path.join(ROOT, "best", "rev03_cut_candidates")
    os.makedirs(out_root, exist_ok=True)

    params = dict(DEFAULT_PARAMS)
    with open(os.path.join(ROOT, "best", "params_rev02.json")) as fp:
        params.update(json.load(fp))
    anc = {k: v for k, v in np.load(os.path.join(ROOT, "blender_stage", "anchors", "world_anchors.npz")).items()}
    brushes = build_or_load_brush_library()

    for cut_key, short_name, cut_f, cut_beat, lbl_a, lbl_b, _ in CUT_SPECS:
        f_start = max(0, cut_f - 12)
        f_end = min(t24.TOTAL_FRAMES_24, cut_f + 12)
        print(f"=== Generating A/B Candidate Clip: {short_name} [{f_start}..{f_end}) cut={cut_f} ===", flush=True)
        imgs_a = render_candidate_window(cut_key, "A", f_start, f_end, main_frames_dir, main_cache_dir, alt_cache_dir, anc, brushes, params, out_root)
        imgs_b = render_candidate_window(cut_key, "B", f_start, f_end, main_frames_dir, main_cache_dir, alt_cache_dir, anc, brushes, params, out_root)

        sbs_dir = os.path.join(out_root, f"{short_name}_sbs_frames")
        os.makedirs(sbs_dir, exist_ok=True)
        for idx, (ia, ib) in enumerate(zip(imgs_a, imgs_b)):
            f24 = f_start + idx
            rel = f24 - cut_f
            tag = "CUT!" if rel == 0 else f"{rel:+d}f"
            pa = _draw_banner(ia.resize((640, 360), Image.LANCZOS), f"{lbl_a} | f{f24:03d} ({tag})")
            pb = _draw_banner(ib.resize((640, 360), Image.LANCZOS), f"{lbl_b} | f{f24:03d} ({tag})")
            comb = Image.new("RGB", (1280, 360), (0, 0, 0))
            comb.paste(pa, (0, 0))
            comb.paste(pb, (640, 0))
            comb.save(os.path.join(sbs_dir, f"sbs_{idx:03d}.png"))

        # Generate exact 130 BPM beat-grid audio click track & encode side-by-side MP4!
        dur_s = len(imgs_a) / 24.0
        start_beat = (f_start / 24.0) / t24.BEAT_SEC
        wav_p = os.path.join(out_root, f"{short_name}_click.wav")
        generate_130bpm_click_wav(dur_s, wav_p, start_beat=start_beat, cut_beat=cut_beat)
        mp4_p = os.path.join(out_root, f"{short_name}_A_vs_B.mp4")
        subprocess.run([
            "ffmpeg", "-y", "-framerate", "24",
            "-i", os.path.join(sbs_dir, "sbs_%03d.png"),
            "-i", wav_p,
            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart",
            mp4_p,
        ], check=True)

        # Save 6-frame visual inspection strip (-4, -2, -1, 0, +1, +2) comparing Row 1 (A) vs Row 2 (B)!
        offsets = [-4, -2, -1, 0, 1, 2]
        tw, th = 320, 180
        strip = Image.new("RGB", (tw * len(offsets), th * 2), (0, 0, 0))
        for ci, off in enumerate(offsets):
            k = (cut_f + off) - f_start
            if 0 <= k < len(imgs_a):
                ta = _draw_banner(imgs_a[k].resize((tw, th), Image.LANCZOS), f"A ({off:+d}f)")
                tb = _draw_banner(imgs_b[k].resize((tw, th), Image.LANCZOS), f"B ({off:+d}f)")
                strip.paste(ta, (ci * tw, 0))
                strip.paste(tb, (ci * tw, th))
        strip.save(os.path.join(out_root, f"{short_name}_strip_A_vs_B.png"))
        print(f"  Saved {mp4_p} & strip!", flush=True)


if __name__ == "__main__":
    main()
