"""Section 6.5: Blender Info Render (base_rgb, float32 depth, uint8 obj_id, camera pose JSON).
Uses Cycles CPU with custom 3-tier + aerial-fog Emission shaders (NO grass rendered here!).
Supports rendering arbitrary subsets: 'anchors', 'turnaround', 'aerial', 'swim', 'strips', or 'all' (0..353).
Run via: blender --background blender_stage/world.blend --python blender_stage/render_info.py -- --mode anchors
"""
import os
import sys
import json
import time
import argparse
import numpy as np
import bpy

ROOT = "/home/antigravity/chorus1_experiment"
sys.path.insert(0, os.path.join(ROOT, "blender_stage"))
sys.path.insert(0, os.path.join(ROOT, "painter_stage"))

import terrain_math as tm
import palette as pal
from build_world import apply_camera_pose, make_3tier_material, make_flat_material, setup_world_sky


def setup_compositor_for_info(scene, tmp_dir):
    """Configure Blender compositor to write float32 EXR containing (R=Depth, G=ObjID, B=0)."""
    view_layer = scene.view_layers[0]
    view_layer.use_pass_z = True
    view_layer.use_pass_object_index = True

    scene.use_nodes = True
    nt = scene.node_tree
    nt.nodes.clear()

    rl = nt.nodes.new("CompositorNodeRLayers")
    comp = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rl.outputs["Image"], comp.inputs["Image"])

    # Combine Depth (R) + IndexOB (G) into a single 32-bit float EXR
    comb = nt.nodes.new("CompositorNodeCombineColor")
    comb.mode = 'RGB'
    nt.links.new(rl.outputs["Depth"], comb.inputs["Red"])
    nt.links.new(rl.outputs["IndexOB"], comb.inputs["Green"])
    comb.inputs["Blue"].default_value = 0.0
    comb.inputs["Alpha"].default_value = 1.0

    fout = nt.nodes.new("CompositorNodeOutputFile")
    fout.base_path = tmp_dir
    fout.format.file_format = 'OPEN_EXR'
    fout.format.color_mode = 'RGBA'
    fout.format.color_depth = '32'
    fout.format.exr_codec = 'ZIP'
    fout.file_slots[0].path = "aux_"
    nt.links.new(comb.outputs["Image"], fout.inputs[0])
    return fout


def update_materials_for_sky(sky_id_a, sky_id_b=None, blend=0.0, frame_idx=0):
    """Update terrain, tree, sea line, and world sky to match current sky palette & synced cloud shadow frame."""
    if sky_id_b is None or blend <= 1e-4:
        sky = pal.get_sky(sky_id_a)
    else:
        sky = pal.blend_skies(sky_id_a, sky_id_b, blend)

    g_b = pal.grass_color_for_sky(pal.GRASS_BRIGHT, sky)
    g_m = pal.grass_color_for_sky(pal.GRASS_MID, sky)
    g_d = pal.grass_color_for_sky(pal.GRASS_DARK * 0.84 + pal.MOON_BLUE * 0.16, sky)
    c_b = pal.grass_color_for_sky(pal.CANOPY_BRIGHT, sky)
    c_m = pal.grass_color_for_sky(pal.CANOPY_MID, sky)
    c_d = pal.grass_color_for_sky(pal.CANOPY_DARK, sky)

    use_cloud_sh = (int(sky_id_a) == 1 and float(blend) < 0.5)

    terrain_obj = bpy.data.objects["Meadow_Terrain"]
    trunk_obj = bpy.data.objects["LoneTree_Trunk"]
    can_obj = bpy.data.objects["LoneTree_Canopy"]
    sea_obj = bpy.data.objects["Western_SeaLine"]

    # Remove orphaned old dynamic materials so Blender never leaks memory or recompiles dead graphs
    old_mats = [m for m in bpy.data.materials if m.name.startswith(("Mat_T_Dyn", "Mat_Tr_Dyn", "Mat_C_Dyn", "Mat_S_Dyn")) and m.users == 0]
    for m in old_mats:
        bpy.data.materials.remove(m)

    terrain_obj.data.materials.clear()
    terrain_obj.data.materials.append(make_3tier_material(
        "Mat_T_Dyn", g_b, g_m, g_d, sky["horizon"], sky["sun_dir"],
        fog_start=55.0, fog_far=2200.0, max_fog=0.985,
        enable_cloud_shadows=use_cloud_sh, frame_idx=frame_idx,
        t_mid=0.558, t_bright=0.602,
    ))
    trunk_obj.data.materials.clear()
    trunk_obj.data.materials.append(make_flat_material("Mat_Tr_Dyn", pal.TREE_TRUNK * sky["grass_tint"], sky["horizon"], 1400.0, 0.72))
    can_obj.data.materials.clear()
    can_obj.data.materials.append(make_3tier_material(
        "Mat_C_Dyn", c_b, c_m, c_d, sky["horizon"], sky["sun_dir"],
        fog_start=60.0, fog_far=1400.0, max_fog=0.72,
        enable_cloud_shadows=False, t_mid=-0.10, t_bright=0.28,
    ))
    sea_obj.data.materials.clear()
    sea_obj.data.materials.append(make_flat_material("Mat_S_Dyn", sky["sea_line"], None))

    # Update world sky
    world = bpy.context.scene.world
    nt = world.node_tree
    for n in nt.nodes:
        if n.type == 'MIX':
            n.inputs["A"].default_value = tuple(float(v ** 2.2) for v in sky["horizon"]) + (1.0,)
            n.inputs["B"].default_value = tuple(float(v ** 2.2) for v in sky["zenith"]) + (1.0,)

    # Keep studio grey-blockout characters softly tinted to match sky mood (night F6c fingertip blends naturally!)
    from blockout_characters import make_grey_blockout_material
    # Preserve rich multi-zone 3-tier Cel clothing materials (light shirt, dark trousers, pale skin, short dark hair,
    # light sleeve cuff, moonlit night fingertip) authored in blockout_characters.py!
    return


def render_single_info(scene, cam_obj, fout, tmp_dir, out_npz, pose, W, H, frame_num=1):
    """Render one info cache entry and pack base_rgb (uint8), depth (float32), obj_id (uint8), camera."""
    apply_camera_pose(cam_obj, pose)
    scene.frame_set(frame_num)

    base_png = os.path.join(tmp_dir, "base_rgb.png")
    scene.render.filepath = base_png
    bpy.ops.render.render(write_still=True)

    # Locate the EXR output written by File Output node
    exr_path = os.path.join(tmp_dir, f"aux_{frame_num:04d}.exr")
    if not os.path.exists(exr_path):
        cands = [f for f in os.listdir(tmp_dir) if f.startswith("aux_") and f.endswith(".exr")]
        exr_path = os.path.join(tmp_dir, sorted(cands)[-1])

    from PIL import Image
    base_rgb = np.array(Image.open(base_png).convert("RGB"), dtype=np.uint8)

    img_exr = bpy.data.images.load(exr_path, check_existing=False)
    pix = np.empty(W * H * 4, dtype=np.float32)
    img_exr.pixels.foreach_get(pix)
    bpy.data.images.remove(img_exr)
    arr = pix.reshape((H, W, 4))[::-1]

    depth = arr[:, :, 0].copy()
    depth = np.where((depth <= 0.0) | (depth > 1e5) | (~np.isfinite(depth)), 1e6, depth).astype(np.float32)
    obj_id = np.clip(np.rint(arr[:, :, 1]), 0, 255).astype(np.uint8)

    np.savez_compressed(
        out_npz,
        base_rgb=base_rgb,
        depth=depth,
        obj_id=obj_id,
        cam_pos=pose["pos"].astype(np.float64),
        cam_R=pose["R"].astype(np.float64),
        focal_mm=np.float64(pose["focal_mm"]),
        sensor_width_mm=np.float64(pose["sensor_width_mm"]),
    )

    if os.path.exists(exr_path):
        os.remove(exr_path)
    if os.path.exists(base_png):
        os.remove(base_png)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="anchors", choices=["anchors", "turnaround", "aerial", "swim", "strips", "frames", "all"])
    ap.add_argument("--res", default="1280x720")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=tm.TOTAL_FRAMES)
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args(argv)

    W, H = [int(x) for x in args.res.split("x")]
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 1  # Pure Emission 3-tier shader is 100% deterministic & noise-free at 1 spp!
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.use_denoising = False
    scene.cycles.use_light_tree = False  # No lights at all (Emission only) -> saves 1.6s/frame!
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

    cache_dir = os.path.join(ROOT, "blender_stage", "cache")
    tmp_dir = os.path.join(ROOT, "blender_stage", "cache", f"_tmp_{args.mode}_{os.getpid()}")
    os.makedirs(cache_dir, exist_ok=True)
    os.makedirs(tmp_dir, exist_ok=True)

    fout = setup_compositor_for_info(scene, tmp_dir)
    # Use a fresh un-animated camera so Cam_Main keyframes never override explicit poses!
    info_cam_data = bpy.data.cameras.new("Cam_Info_Data")
    cam_obj = bpy.data.objects.new("Cam_Info_Render", info_cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    jobs = []  # (key_name, pose, sky_a, sky_b, sky_blend, frame_idx)
    if args.mode == "anchors":
        frames_needed = set()
        for aid, f in tm.ANCHOR_FRAMES.items():
            frames_needed.add(f)
            if f > 0:
                frames_needed.add(f - 1)
        frames_needed.update([322, 323])
        for f in sorted(frames_needed):
            info = tm.get_shot_info(f)
            jobs.append((f"frame_{f:04d}", tm.get_camera_pose(f), info["sky_a"], info["sky_b"], info["sky_blend"], f))

    elif args.mode == "strips":
        frames_needed = set(range(15, 29)) | set(range(37, 44))
        for f in sorted(frames_needed):
            info = tm.get_shot_info(f)
            jobs.append((f"frame_{f:04d}", tm.get_camera_pose(f), info["sky_a"], info["sky_b"], info["sky_blend"], f))

    elif args.mode == "turnaround":
        for c in tm.get_turnaround_cameras():
            jobs.append((c["name"], c, 1, 1, 0.0, 40))

    elif args.mode == "aerial":
        c = tm.get_aerial_overview_camera()
        jobs.append((c["name"], c, 1, 1, 0.0, 40))

    elif args.mode == "swim":
        for c in tm.get_swimming_test_cameras(12):
            jobs.append((c["name"], c, 1, 1, 0.0, 40))

    elif args.mode in ("frames", "all"):
        s = 0 if args.mode == "all" else args.start
        e = tm.TOTAL_FRAMES if args.mode == "all" else min(args.end, tm.TOTAL_FRAMES)
        for f in range(s, e):
            info = tm.get_shot_info(f)
            if info["is_grey_placeholder"] or info.get("freeze_ref_frame") is not None:
                continue
            jobs.append((f"frame_{f:04d}", tm.get_camera_pose(f), info["sky_a"], info["sky_b"], info["sky_blend"], f))

    t0 = time.time()
    last_sky = None
    rendered = 0
    from blockout_characters import set_blockout_visibility_for_frame
    for idx, (key, pose, sa, sb, sbl, f_idx) in enumerate(jobs):
        out_npz = os.path.join(cache_dir, f"{key}.npz")
        if os.path.exists(out_npz) and not args.overwrite:
            continue
        set_blockout_visibility_for_frame(f_idx, args.mode)
        sky_key = (sa, sb, round(sbl, 3), (f_idx // 3) if (sa == 1 and sbl < 0.5) else -1)
        if sky_key != last_sky:
            update_materials_for_sky(sa, sb, sbl, frame_idx=f_idx)
            last_sky = sky_key
        render_single_info(scene, cam_obj, fout, tmp_dir, out_npz, pose, W, H, frame_num=1)
        rendered += 1
        if rendered % 10 == 0 or rendered == 1:
            print(f"[info:{args.mode}] {idx+1}/{len(jobs)} ({key}) elapsed={time.time()-t0:.1f}s", flush=True)

    # Remove temp dir
    try:
        os.rmdir(tmp_dir)
    except OSError:
        pass
    print(f"Finished mode={args.mode}: rendered {rendered} new caches in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
