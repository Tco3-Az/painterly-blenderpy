"""Section 6.7 & Deliverable 3: Low-resolution grey-model preview video (F1-F6, 12 fps)
using simple grey grass cards generated from world_anchors.npz (for preview ONLY).
Run via: blender --background blender_stage/world.blend --python blender_stage/render_greymodel.py
"""
import os
import sys
import math
import time
import subprocess
import numpy as np
import bpy
import bmesh

ROOT = "/home/antigravity/chorus1_experiment"
sys.path.insert(0, os.path.join(ROOT, "blender_stage"))
import terrain_math as tm
from build_world import apply_camera_pose


def add_preview_grass_cards(anchors_path, max_dist=55.0):
    """Build simple grey tapered grass cards from world_anchors.npz for grey-model preview & control renders."""
    data = np.load(anchors_path)
    typ = data["type"]
    pos = data["pos"]
    h = data["height"]
    w = data["width"]
    bend = data["bend"]
    dxy = data["dir_xy"]

    # Keep grass (type 0) & hollow_grass (type 1) within max_dist for snappy BVH
    r = np.sqrt(pos[:, 0] ** 2 + pos[:, 1] ** 2)
    mask = ((typ == 0) & (r < max_dist)) | (typ == 1)
    idxs = np.where(mask)[0]

    bm = bmesh.new()
    for i in idxs:
        px, py, pz = float(pos[i, 0]), float(pos[i, 1]), float(pos[i, 2])
        hh = float(h[i])
        ww = min(float(w[i]) * 0.55, 0.14)
        if typ[i] == 1:
            # Pressed-down hollow grass lying outward
            ox, oy = float(dxy[i, 0]), float(dxy[i, 1])
            side_x, side_y = -oy * ww, ox * ww
            v0 = bm.verts.new((px - side_x, py - side_y, pz + 0.01))
            v1 = bm.verts.new((px + side_x, py + side_y, pz + 0.01))
            v2 = bm.verts.new((px + ox * hh * 0.85, py + oy * hh * 0.85, pz + 0.08))
            bm.faces.new((v0, v1, v2))
        else:
            # Simple bent triangle blade leaning gently East (+X)
            b_east = float(bend[i]) * hh * 0.45
            # Card perpendicular slightly varied
            ang = (i * 1.6180339) % math.pi
            sx, sy = math.cos(ang) * ww, math.sin(ang) * ww
            v0 = bm.verts.new((px - sx, py - sy, pz))
            v1 = bm.verts.new((px + sx, py + sy, pz))
            v2 = bm.verts.new((px + b_east, py, pz + hh * 0.88))
            bm.faces.new((v0, v1, v2))

    mesh = bpy.data.meshes.new("Preview_GrassCards_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Preview_GrassCards", mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def main():
    t0 = time.time()
    anchors_path = os.path.join(ROOT, "blender_stage", "anchors", "world_anchors.npz")
    grass_obj = add_preview_grass_cards(anchors_path, max_dist=55.0)

    # Uniform grey clay shading for all objects
    mat_ground = bpy.data.materials.new("Grey_Ground")
    mat_ground.use_nodes = True
    mat_ground.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.34, 0.34, 0.34, 1.0)
    mat_ground.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92

    mat_grass = bpy.data.materials.new("Grey_Grass")
    mat_grass.use_nodes = True
    mat_grass.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.50, 0.50, 0.50, 1.0)
    mat_grass.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85

    mat_tree = bpy.data.materials.new("Grey_Tree")
    mat_tree.use_nodes = True
    mat_tree.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.24, 0.24, 0.24, 1.0)

    bpy.data.objects["Meadow_Terrain"].data.materials.clear()
    bpy.data.objects["Meadow_Terrain"].data.materials.append(mat_ground)
    grass_obj.data.materials.append(mat_grass)
    bpy.data.objects["LoneTree_Trunk"].data.materials.clear()
    bpy.data.objects["LoneTree_Trunk"].data.materials.append(mat_tree)
    bpy.data.objects["LoneTree_Canopy"].data.materials.clear()
    bpy.data.objects["LoneTree_Canopy"].data.materials.append(mat_tree)

    # Neutral light grey sky + sun light
    world = bpy.context.scene.world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.68, 0.70, 0.72, 1.0)
    bg.inputs["Strength"].default_value = 0.75
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sun_data = bpy.data.lights.new("Preview_Sun", type='SUN')
    sun_data.energy = 3.2
    sun_obj = bpy.data.objects.new("Preview_Sun", sun_data)
    sun_obj.rotation_euler = (math.radians(55), math.radians(-18), math.radians(-135))
    bpy.context.collection.objects.link(sun_obj)

    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("Cam_Preview_Data")
    cam_obj = bpy.data.objects.new("Cam_Preview", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 2
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 1
    scene.render.resolution_x = 480
    scene.render.resolution_y = 270
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'Standard'

    frames_dir = os.path.join(ROOT, "blender_stage", "greymodel_frames")
    os.makedirs(frames_dir, exist_ok=True)

    from PIL import Image
    grey_ph = Image.new("RGB", (480, 270), (119, 119, 119))  # #777777

    for f in range(tm.TOTAL_FRAMES):
        out_png = os.path.join(frames_dir, f"frame_{f:04d}.png")
        info = tm.get_shot_info(f)
        if info["is_grey_placeholder"]:
            grey_ph.save(out_png)
            continue
        pose = tm.get_camera_pose(f)
        apply_camera_pose(cam_obj, pose)
        scene.render.filepath = out_png
        bpy.ops.render.render(write_still=True)
        if (f + 1) % 30 == 0 or f == 0:
            print(f"[greymodel] frame {f+1}/{tm.TOTAL_FRAMES} elapsed={time.time()-t0:.1f}s", flush=True)

    out_mp4 = os.path.join(ROOT, "blender_stage", "greymodel_preview.mp4")
    cmd = [
        "ffmpeg", "-y", "-framerate", "12",
        "-i", os.path.join(frames_dir, "frame_%04d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
        out_mp4,
    ]
    subprocess.run(cmd, check=True)
    print(f"Grey-model preview complete: {out_mp4} ({time.time()-t0:.1f}s)")


if __name__ == "__main__":
    main()
