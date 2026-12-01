"""24fps-Native Blender Info Cache Renderer (chorus1_cuts_handoff_001.md)
Caches ONLY unique 24fps camera frames (moving cameras on 1s, static shots on even 2s frames, skipping grey & freeze!).
Supports --start/--end, --frames list, and --cut-overrides JSON for Candidate B camera variants.
Run via:
  blender --background blender_stage/world.blend --python blender_stage/render_info_24fps.py -- --start 0 --end 708
"""
import os
import sys
import json
import time
import argparse
import bpy

ROOT = "/home/antigravity/chorus1_experiment"
sys.path.insert(0, os.path.join(ROOT, "blender_stage"))

import terrain_math as tm
import timeline_24fps as t24
import render_info as ri
from blockout_characters import set_blockout_visibility_for_info


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=t24.TOTAL_FRAMES_24)
    ap.add_argument("--frames", default="", help="Optional comma-separated explicit f24 list")
    ap.add_argument("--out-dir", default=os.path.join(ROOT, "blender_stage", "cache_24"))
    ap.add_argument("--cut-overrides", default="{}", help="JSON dict of cut_overrides")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=720)
    ap.add_argument("--skip-pure-2d", action="store_true", help="Skip pure-2D shots 05-01a/b & 05-02 (no Blender cache needed)")
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args(argv)

    ov = json.loads(args.cut_overrides)
    W, H = int(args.width), int(args.height)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 1
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.use_denoising = False
    scene.cycles.use_light_tree = False
    scene.cycles.max_bounces = 0
    scene.cycles.diffuse_bounces = 0
    scene.cycles.glossy_bounces = 0
    scene.render.use_persistent_data = True
    scene.render.resolution_x = W
    scene.render.resolution_y = H
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.view_settings.view_transform = 'Standard'

    os.makedirs(args.out_dir, exist_ok=True)
    tmp_dir = os.path.join(args.out_dir, f"_tmp_{os.getpid()}")
    os.makedirs(tmp_dir, exist_ok=True)

    fout = ri.setup_compositor_for_info(scene, tmp_dir)
    cam_data = bpy.data.cameras.new("Cam_Info24_Data")
    cam_obj = bpy.data.objects.new("Cam_Info24", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    if args.frames.strip():
        frame_list = [int(x) for x in args.frames.split(",") if x.strip()]
    else:
        frame_list = list(range(args.start, min(args.end, t24.TOTAL_FRAMES_24)))

    # Keep only unique render frames (moving cams on 1s, static cams on even 2s; skip grey & freeze!)
    jobs = []
    for f24 in frame_list:
        if not t24.is_unique_render_frame_24(f24, cut_overrides=ov):
            continue
        info = t24.get_shot_info_24(f24, cut_overrides=ov)
        if info["is_grey_placeholder"] or info.get("freeze_ref_f24") is not None:
            continue
        if args.skip_pure_2d and info["shot_id"] in ("05-01a", "05-01b", "05-02"):
            continue
        if args.skip_pure_2d and info["shot_id"] == "05-03a" and f24 > 132:
            continue
        out_npz = os.path.join(args.out_dir, f"f24_{f24:04d}.npz")
        if os.path.exists(out_npz) and not args.overwrite:
            continue
        jobs.append((f24, info, out_npz))

    t0 = time.time()
    last_sky = None
    for k, (f24, info, out_npz) in enumerate(jobs):
        pose = t24.get_camera_pose_24(f24, cut_overrides=ov)
        set_blockout_visibility_for_info(info, mode="frames")
        sa, sb, sbl = info["sky_a"], info["sky_b"], info["sky_blend"]
        cf12 = info["content_f12"]
        sky_key = (sa, sb, round(sbl, 3), (cf12 // 3) if (sa == 1 and sbl < 0.5) else -1)
        if sky_key != last_sky:
            ri.update_materials_for_sky(sa, sb, sbl, frame_idx=cf12)
            last_sky = sky_key
        ri.render_single_info(scene, cam_obj, fout, tmp_dir, out_npz, pose, W, H, frame_num=1)
        if (k + 1) % 15 == 0 or k == 0 or (k + 1) == len(jobs):
            print(f"[cache24] {k+1}/{len(jobs)} f24={f24:04d} ({info['shot_id']}) elapsed={time.time()-t0:.1f}s", flush=True)

    try:
        os.rmdir(tmp_dir)
    except OSError:
        pass
    print(f"Finished cache24: rendered {len(jobs)} frames in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
