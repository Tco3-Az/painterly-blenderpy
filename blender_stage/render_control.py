"""Section 15.3 #3: Ordinary 3D Blender control image renderer for blind review calibration.
Uses simple grass cards from grey-model preview, ordinary Principled BSDF shading,
and Cycles native motion blur ON for motion frames!
Run via: blender --background blender_stage/world.blend --python blender_stage/render_control.py -- --anchor 1 --out /path/to/ctrl.png
"""
import os
import sys
import math
import argparse
import numpy as np
import bpy

ROOT = "/home/antigravity/chorus1_experiment"
sys.path.insert(0, os.path.join(ROOT, "blender_stage"))
sys.path.insert(0, os.path.join(ROOT, "painter_stage"))

import terrain_math as tm
import palette as pal
from build_world import apply_camera_pose
from render_greymodel import add_preview_grass_cards


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--anchor", type=int, required=True, choices=[1, 2, 3, 4, 5, 6])
    ap.add_argument("--out", required=True)
    ap.add_argument("--res", default="1280x720")
    args = ap.parse_args(argv)

    W, H = [int(x) for x in args.res.split("x")]
    f = tm.ANCHOR_FRAMES[args.anchor]
    info = tm.get_shot_info(f)
    sky = pal.get_sky(info["sky_a"])

    anchors_path = os.path.join(ROOT, "blender_stage", "anchors", "world_anchors.npz")
    grass_obj = add_preview_grass_cards(anchors_path, max_dist=65.0)

    def make_bsdf(name, rgb, rough=0.75):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = tuple(float(v ** 2.2) for v in rgb) + (1.0,)
        b.inputs["Roughness"].default_value = rough
        return m

    g_col = pal.grass_color_for_sky(pal.GRASS_MID, sky)
    g_hi = pal.grass_color_for_sky(pal.GRASS_BRIGHT, sky)
    bpy.data.objects["Meadow_Terrain"].data.materials.clear()
    bpy.data.objects["Meadow_Terrain"].data.materials.append(make_bsdf("Ctrl_Terrain", g_col * 0.85, 0.90))
    grass_obj.data.materials.append(make_bsdf("Ctrl_Grass", g_hi * 0.92, 0.65))
    bpy.data.objects["LoneTree_Trunk"].data.materials.clear()
    bpy.data.objects["LoneTree_Trunk"].data.materials.append(make_bsdf("Ctrl_Trunk", pal.TREE_TRUNK, 0.85))
    bpy.data.objects["LoneTree_Canopy"].data.materials.clear()
    bpy.data.objects["LoneTree_Canopy"].data.materials.append(make_bsdf("Ctrl_Canopy", pal.CANOPY_MID, 0.80))

    # Ordinary sun light
    sun_data = bpy.data.lights.new("Ctrl_Sun", type='SUN')
    sun_data.energy = 3.5 if info["sky_a"] <= 2 else 1.1
    sun_obj = bpy.data.objects.new("Ctrl_Sun", sun_data)
    sun_obj.rotation_euler = (math.radians(55), math.radians(-18), math.radians(-135))
    bpy.context.collection.objects.link(sun_obj)

    # Update world background color
    world = bpy.context.scene.world
    world.use_nodes = True
    nt = world.node_tree
    for n in nt.nodes:
        if n.type == 'MIX':
            n.inputs["A"].default_value = tuple(float(v ** 2.2) for v in sky["horizon"]) + (1.0,)
            n.inputs["B"].default_value = tuple(float(v ** 2.2) for v in sky["zenith"]) + (1.0,)

    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("Cam_Ctrl_Data")
    cam_obj = bpy.data.objects.new("Cam_Ctrl", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # Keyframe f-1, f, f+1 so Cycles native motion blur works authentically on motion frames (Anchor 2)!
    is_motion = (args.anchor == 2)
    if is_motion:
        for df in (-1, 0, 1):
            ff = max(0, min(tm.TOTAL_FRAMES - 1, f + df))
            apply_camera_pose(cam_obj, tm.get_camera_pose(ff))
            cam_obj.keyframe_insert(data_path="location", frame=10 + df)
            cam_obj.keyframe_insert(data_path="rotation_euler", frame=10 + df)
        if cam_obj.animation_data and cam_obj.animation_data.action:
            for fc in cam_obj.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
        scene.frame_set(10)
        scene.render.use_motion_blur = True
        scene.render.motion_blur_shutter = 0.85
    else:
        apply_camera_pose(cam_obj, tm.get_camera_pose(f))
        scene.render.use_motion_blur = False

    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 12
    scene.cycles.use_denoising = False
    scene.render.resolution_x = W
    scene.render.resolution_y = H
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'Standard'
    scene.render.filepath = args.out
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    bpy.ops.render.render(write_still=True)
    print(f"Rendered ordinary 3D control image (anchor {args.anchor}, motion_blur={is_motion}) -> {args.out}")


if __name__ == "__main__":
    main()
