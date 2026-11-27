"""Rev02_001 Item 1, Item 6 & Storyboard 018 (chorus1_revision_02_001.md):
Online-sourced Slim Young Male Character Blockouts (Amy, F-7):
  1. ybot_male.glb (Mixamo Y-Bot slim male humanoid rig, ZERO breasts / ZERO female hip curves!)
     -> Amy_Lying: voxel-smoothed continuous clothed slim young male (narrow shoulders, short dark hair,
        light-colored collared shirt, slim dark-slate trousers) lying flat on back in East hollow (0, 0),
        head North (+Y), BOTH ARMS resting straight down at his sides (NO spread arms!), legs straight
        with relaxed outward supine feet, nestled cleanly in pressed grass hollow; West hollow (-0.9, 0) EMPTY!
  2. blender_studio_hand_cc0.glb (CC0 Blender Studio realistic male forearm+hand, PabloMesquida/the-hand)
     -> Amy_F4_RaisedArm: slimmer pale male hand + light shirt sleeve cuff (NO accessories) aligned to
        Storyboard 018 static subjective upward POV (0, 0.85, g+0.22, pitch=78 deg, 24mm), moving smoothly
        closer toward the stationary lens on F4 Beat 12-16!
     -> F6c_Fingertip: subjective moonlit pale male fingertip reaching gently beside F6c ink-tipped blade!

ALL objects use pass_index = 9 with crisp 3-tier Cel Emission zone materials (short dark hair, pale skin,
light collared shirt, dark slim trousers, light sleeve cuff), subsequently enhanced by the painterly Cel
brushwork + cloth fold + contact shadow pass in stroke_engine.py!
"""
import os
import math
import numpy as np
import bpy
from mathutils import Vector, Matrix, Euler

import terrain_math as tm
import palette as pal

ROOT = "/home/antigravity/chorus1_experiment"
ASSETS_DIR = os.path.join(ROOT, "blender_stage", "assets")
MALE_GLB = os.path.join(ASSETS_DIR, "ybot_male.glb")
HAND_GLB = os.path.join(ASSETS_DIR, "blender_studio_hand_cc0.glb")


def _srgb_to_lin(rgb):
    return (float(rgb[0]) ** 2.2, float(rgb[1]) ** 2.2, float(rgb[2]) ** 2.2, 1.0)


def make_grey_blockout_material(name, c_bright, c_mid, c_dark, sun_dir, sky_horizon=None, fog_far=1200.0):
    """Crisp 3-tier matte Cel Emission shader (lit / mid / cool shadow, zero outlines, zero pure black/white)."""
    old = bpy.data.materials.get(name)
    if old is not None:
        bpy.data.materials.remove(old)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    dot = nt.nodes.new("ShaderNodeVectorMath")
    dot.operation = 'DOT_PRODUCT'
    sd = np.asarray(sun_dir, dtype=np.float64)
    sd /= (np.linalg.norm(sd) + 1e-8)
    dot.inputs[1].default_value = (float(sd[0]), float(sd[1]), float(sd[2]))
    nt.links.new(geom.outputs["Normal"], dot.inputs[0])

    gt_b = nt.nodes.new("ShaderNodeMath")
    gt_b.operation = 'GREATER_THAN'
    gt_b.inputs[1].default_value = 0.24
    nt.links.new(dot.outputs["Value"], gt_b.inputs[0])

    gt_m = nt.nodes.new("ShaderNodeMath")
    gt_m.operation = 'GREATER_THAN'
    gt_m.inputs[1].default_value = -0.18
    nt.links.new(dot.outputs["Value"], gt_m.inputs[0])

    mix1 = nt.nodes.new("ShaderNodeMix")
    mix1.data_type = 'RGBA'
    mix1.inputs["A"].default_value = _srgb_to_lin(c_dark)
    mix1.inputs["B"].default_value = _srgb_to_lin(c_mid)
    nt.links.new(gt_m.outputs["Value"], mix1.inputs["Factor"])

    mix2 = nt.nodes.new("ShaderNodeMix")
    mix2.data_type = 'RGBA'
    mix2.inputs["B"].default_value = _srgb_to_lin(c_bright)
    nt.links.new(gt_b.outputs["Value"], mix2.inputs["Factor"])
    nt.links.new(mix1.outputs["Result"], mix2.inputs["A"])

    col_out = mix2.outputs["Result"]
    if sky_horizon is not None:
        cam_d = nt.nodes.new("ShaderNodeCameraData")
        sub = nt.nodes.new("ShaderNodeMath")
        sub.operation = 'SUBTRACT'
        sub.inputs[1].default_value = 25.0
        nt.links.new(cam_d.outputs["View Z Depth"], sub.inputs[0])
        div = nt.nodes.new("ShaderNodeMath")
        div.operation = 'DIVIDE'
        div.inputs[1].default_value = float(fog_far)
        div.use_clamp = True
        nt.links.new(sub.outputs["Value"], div.inputs[0])
        fog_mix = nt.nodes.new("ShaderNodeMix")
        fog_mix.data_type = 'RGBA'
        fog_mix.inputs["B"].default_value = _srgb_to_lin(sky_horizon)
        nt.links.new(div.outputs["Value"], fog_mix.inputs["Factor"])
        nt.links.new(col_out, fog_mix.inputs["A"])
        col_out = fog_mix.outputs["Result"]

    nt.links.new(col_out, emit.inputs["Color"])
    emit.inputs["Strength"].default_value = 1.0
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def _import_glb_clean(filepath, prefix):
    """Import GLB and return (mesh_objects, armature_object), removing helper gizmos/empties."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=filepath)
    added = [o for o in bpy.data.objects if o not in before]
    meshes = []
    arm = None
    for o in added:
        if o.type == 'MESH' and (o.name.startswith("Icosphere") or ".eye." in o.name):
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        if o.type == 'EMPTY':
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        o.name = f"{prefix}_{o.name}"
        if o.type == 'MESH':
            meshes.append(o)
        elif o.type == 'ARMATURE':
            arm = o
    return meshes, arm


def _set_world_bone_rot(arm, pb, world_axis, angle_deg):
    """Rotate pose bone cleanly around a world-space axis."""
    R_w2l = (arm.matrix_world @ pb.bone.matrix_local).to_3x3().inverted()
    ax_l = (R_w2l @ Vector(world_axis)).normalized()
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = Matrix.Rotation(math.radians(angle_deg), 3, ax_l).to_quaternion()


def _bake_posed_meshes(mesh_objs, arm_obj, final_name, mat_default, voxel_size=0.0, smooth_iters=0):
    """Evaluate one or more posed meshes into one unified smooth static mesh (with optional voxel-remesh smoothing)."""
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    baked_objs = []
    for idx, m_obj in enumerate(mesh_objs):
        eval_obj = m_obj.evaluated_get(deps)
        bm = bpy.data.meshes.new_from_object(eval_obj, preserve_all_data_layers=False, depsgraph=deps)
        bm.transform(m_obj.matrix_world)
        bo = bpy.data.objects.new(f"{final_name}_part{idx}", bm)
        bpy.context.collection.objects.link(bo)
        baked_objs.append(bo)

    # Clean up temporary imported objects/armature
    for m_obj in mesh_objs:
        if m_obj.name in bpy.data.objects:
            bpy.data.objects.remove(m_obj, do_unlink=True)
    if arm_obj is not None and arm_obj.name in bpy.data.objects:
        bpy.data.objects.remove(arm_obj, do_unlink=True)

    # Join parts into one clean mesh
    bpy.ops.object.select_all(action='DESELECT')
    for bo in baked_objs:
        bo.select_set(True)
    bpy.context.view_layer.objects.active = baked_objs[0]
    if len(baked_objs) > 1:
        bpy.ops.object.join()
    final_obj = bpy.context.view_layer.objects.active
    final_obj.name = final_name

    # Optional Voxel Remesh + Smooth merges mechanical mannequin joint seams into natural clothed slim body!
    if voxel_size > 0.0:
        rm = final_obj.modifiers.new("Remesh", 'REMESH')
        rm.mode = 'VOXEL'
        rm.voxel_size = voxel_size
        rm.use_smooth_shade = True
    if smooth_iters > 0:
        sm = final_obj.modifiers.new("Smooth", 'SMOOTH')
        sm.factor = 0.55
        sm.iterations = smooth_iters
    if voxel_size > 0.0 or smooth_iters > 0:
        bpy.context.view_layer.update()
        deps2 = bpy.context.evaluated_depsgraph_get()
        eo2 = final_obj.evaluated_get(deps2)
        clean_mesh = bpy.data.meshes.new_from_object(eo2, preserve_all_data_layers=False, depsgraph=deps2)
        clean_mesh.name = f"{final_name}_Mesh"
        final_obj.modifiers.clear()
        old_m = final_obj.data
        final_obj.data = clean_mesh
        bpy.data.meshes.remove(old_m)

    final_obj.data.polygons.foreach_set("use_smooth", [True] * len(final_obj.data.polygons))
    final_obj.data.update()
    final_obj.pass_index = 9
    final_obj.data.materials.clear()
    final_obj.data.materials.append(mat_default)
    return final_obj


def _assign_amy_clothing_materials(amy_obj, mats):
    """Assign distinct 3-tier Cel clothing zones to Amy_Lying (lying flat: head at +Y North, feet at -Y South,
    face/front at +Z Up) so he IMMEDIATELY reads as a slim young man with short dark hair, pale skin,
    light-colored collared shirt (Item 6 F3a!), and dark slim trousers (Item 1 Anchor 4!) — NEVER a naked statue!
    Material slot indices:
      0 = shirt (light ivory/cool-white collared shirt: upper torso + sleeves)
      1 = trousers (cool dark-slate trousers: waist/hips down to ankles)
      2 = skin (pale male face, neck, open shirt-collar V-chest, hands)
      3 = hair (short dark slate-charcoal hair on crown/back/sides of head)
      4 = shoes (dark muted shoes at feet)
    """
    mesh = amy_obj.data
    mesh.materials.clear()
    for k in ("shirt", "trousers", "skin", "hair", "shoes"):
        mesh.materials.append(mats[k])

    verts = np.array([v.co for v in mesh.vertices], dtype=np.float64)
    y_min, y_max = float(verts[:, 1].min()), float(verts[:, 1].max())
    H_body = max(y_max - y_min, 1.0)
    cx = float(0.5 * (verts[:, 0].min() + verts[:, 0].max()))
    z_min, z_max = float(verts[:, 2].min()), float(verts[:, 2].max())
    z_mid = 0.5 * (z_min + z_max)

    # Normalized longitudinal coordinate t_y in [0 (feet/shoes) .. 1 (top of head)]
    # Standard human proportions (Y-Bot):
    #   0.00 - 0.06: shoes / feet
    #   0.06 - 0.52: trousers (legs + pelvis up to shirt hem / waist)
    #   0.52 - 0.81: light collared shirt (torso + shoulders + long sleeves down to wrists)
    #   0.81 - 0.87: neck & open V shirt collar (pale skin in center V, shirt collar on sides!)
    #   0.87 - 1.00: head (pale face front +Z, short dark hair on crown/sides/back!)
    for poly in mesh.polygons:
        c = poly.center
        ty = (c.y - y_min) / H_body
        dx = abs(c.x - cx)
        dz = c.z - z_mid

        if ty > 0.865:
            # Head: short dark hair cap on upper crown (ty > 0.945), back (dz < 0.02), and sideburns (dx > 0.065)
            if ty > 0.942 or dz < 0.015 or (ty > 0.905 and dx > 0.058):
                poly.material_index = 3  # short dark hair
            else:
                poly.material_index = 2  # pale face
        elif ty > 0.805:
            # Neck + open shirt collar V!
            # Narrow V-opening on front chest/neck (dx < 0.065) is pale skin & collarbone; shoulders/collar outside are light shirt!
            v_width = 0.048 + 0.045 * ((ty - 0.805) / 0.060)
            if dx < v_width and dz > -0.02:
                poly.material_index = 2  # pale neck & collarbone
            else:
                poly.material_index = 0  # light shirt collar & shoulders
        elif ty > 0.515:
            # Upper body: sleeves + torso -> light collared shirt (full long sleeves down to wrists)!
            # Only hands resting at sides near waist/upper thigh (dx > 0.155 and ty < 0.530) -> pale skin!
            if dx > 0.155 and ty < 0.530:
                poly.material_index = 2  # pale hands at sides
            else:
                poly.material_index = 0  # light collared shirt + long sleeves
        elif ty > 0.058:
            # Lower body: slim dark-slate trousers, except hands resting along outer thighs (dx > 0.155 and ty > 0.43)
            if dx > 0.155 and ty > 0.425:
                poly.material_index = 2  # pale hands resting at sides
            else:
                poly.material_index = 1  # dark slim trousers
        else:
            poly.material_index = 4  # dark shoes


def _build_amy_lying(mats):
    """Import Mixamo Y-Bot slim male (ybot_male.glb), pose arms straight at his sides & feet relaxed supine,
    voxel-smooth armor seams into a natural slim young male clothed silhouette (F-7: narrow shoulders, ZERO
    female curves!), lay flat on back inside East hollow (0.0, 0.0) nestled INTO the grass bed!
    """
    meshes, arm = _import_glb_clean(MALE_GLB, "_tmp_amy")
    assert len(meshes) >= 1 and arm is not None, "Failed to import ybot_male.glb"
    arm.animation_data_clear()
    pb = arm.pose.bones
    for b in pb:
        b.rotation_mode = 'QUATERNION'
        b.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)

    # Pose arms cleanly STRAIGHT DOWN AT HIS SIDES (Item 1: 双手放在身侧，不张开!)
    _set_world_bone_rot(arm, pb["mixamorig:LeftArm"],      (0, 1, 0), +80.0)
    _set_world_bone_rot(arm, pb["mixamorig:LeftForeArm"],  (0, 1, 0), +3.0)
    _set_world_bone_rot(arm, pb["mixamorig:RightArm"],     (0, 1, 0), -80.0)
    _set_world_bone_rot(arm, pb["mixamorig:RightForeArm"], (0, 1, 0), -3.0)
    # Straight legs relaxed close together, feet naturally flopped slightly outward (unmistakably LYING, NOT standing!)
    _set_world_bone_rot(arm, pb["mixamorig:LeftUpLeg"],    (0, 1, 0), -2.5)
    _set_world_bone_rot(arm, pb["mixamorig:RightUpLeg"],   (0, 1, 0), +2.5)
    _set_world_bone_rot(arm, pb["mixamorig:LeftFoot"],     (0, 0, 1), +20.0)
    _set_world_bone_rot(arm, pb["mixamorig:RightFoot"],    (0, 0, 1), -20.0)
    # Gentle natural head tilt toward empty West hollow (-X)
    _set_world_bone_rot(arm, pb["mixamorig:Head"],         (0, 0, 1), -12.0)
    bpy.context.view_layer.update()

    # Exact Rx(-90 deg) supine lay-down + slim young male proportions (1.72m tall, narrow shoulders x * 0.84!)
    sx, sy, sz = 0.84, 0.88, 0.955
    R_lie = Matrix((
        (sx,   0.0,  0.0, 0.0),
        (0.0,  0.0,   sz, 0.0),
        (0.0,  -sy,  0.0, 0.0),
        (0.0,  0.0,  0.0, 1.0),
    ))
    arm.matrix_world = R_lie @ arm.matrix_world
    bpy.context.view_layer.update()

    # Center in East hollow (0.0, 0.0) and nestle naturally INTO flattened grass bed (+0.055m)
    all_v = []
    deps = bpy.context.evaluated_depsgraph_get()
    for m in meshes:
        eo = m.evaluated_get(deps)
        all_v.append(np.array([eo.matrix_world @ v.co for v in eo.data.vertices]))
    verts = np.vstack(all_v)
    cx = 0.5 * (verts[:, 0].min() + verts[:, 0].max())
    cy = 0.5 * (verts[:, 1].min() + verts[:, 1].max())
    min_z = float(verts[:, 2].min())

    g_east = float(tm.terrain_height(0.0, 0.0))
    shift = Vector((0.0 - cx, 0.02 - cy, (g_east + 0.065) - min_z))
    arm.matrix_world = Matrix.Translation(shift) @ arm.matrix_world
    bpy.context.view_layer.update()

    # Voxel-remesh (1.4cm) + Smooth (14 iters) turns robot seams into natural clothed slim male body!
    amy_obj = _bake_posed_meshes(meshes, arm, "Amy_Lying", mats["shirt"], voxel_size=0.014, smooth_iters=14)
    _assign_amy_clothing_materials(amy_obj, mats)
    return amy_obj


def _assign_hand_cuff_materials(hand_obj, mat_skin, mat_cuff, cam_fwd, cam_up):
    """Split forearm+hand into pale slim male hand/wrist + light-colored shirt sleeve cuff (Storyboard 018 #1!)."""
    mesh = hand_obj.data
    mesh.materials.clear()
    mesh.materials.append(mat_skin)
    mesh.materials.append(mat_cuff)

    # Project vertices along forearm axis (up_c) to locate lower 42% wrist/forearm as light shirt sleeve cuff!
    verts = np.array([v.co for v in mesh.vertices], dtype=np.float64)
    u_ax = np.array([cam_up.x, cam_up.y, cam_up.z], dtype=np.float64)
    projs = verts @ u_ax
    p_min, p_max = float(projs.min()), float(projs.max())
    cuff_top = p_min + 0.42 * (p_max - p_min)
    for poly in mesh.polygons:
        pc = float(np.dot([poly.center.x, poly.center.y, poly.center.z], u_ax))
        poly.material_index = 1 if pc < cuff_top else 0


def _build_f4_raised_hand(mat_skin, mat_cuff):
    """Storyboard 018 Item 1 (chorus1_revision_02_001.md):
    Slim pale male hand + light shirt sleeve cuff (ZERO accessories!) aligned to the STATIC 05-05a
    subjective upward POV ((0, 0.85, g+0.22), pitch=78 deg, yaw=22 deg, 24mm)!
    Placed at its Beat 9-12 rest distance (0.44m); during Beat 12-16 render_info.py translates
    Amy_F4_RaisedArm smoothly 0.245m closer toward the stationary lens (dist 0.44m -> 0.195m)!
    """
    meshes, arm = _import_glb_clean(HAND_GLB, "_tmp_f4hand")
    assert len(meshes) >= 1 and arm is not None, "Failed to import blender_studio_hand_cc0.glb"
    m_obj = meshes[0]

    pb = arm.pose.bones
    finger_poses = {
        "index_01":  (math.radians(-6.0),  0.0, math.radians(+16.0)),
        "index_02":  (math.radians(+6.0),  0.0, math.radians(+4.0)),
        "index_03":  (math.radians(+4.0),  0.0, 0.0),
        "middle_01": (math.radians(-4.0),  0.0, math.radians(-12.0)),
        "middle_02": (math.radians(+6.0),  0.0, math.radians(-3.0)),
        "middle_03": (math.radians(+4.0),  0.0, 0.0),
        "ring_01":   (math.radians(+4.0),  0.0, math.radians(-18.0)),
        "ring_02":   (math.radians(+10.0), 0.0, 0.0),
        "pinky_01":  (math.radians(+8.0),  0.0, math.radians(-24.0)),
        "pinky_02":  (math.radians(+12.0), 0.0, 0.0),
        "thumb_01":  (math.radians(-8.0),  0.0, math.radians(+22.0)),
        "thumb_02":  (math.radians(+6.0),  0.0, 0.0),
    }
    for bname, rot_xyz in finger_poses.items():
        if bname in pb:
            pb[bname].rotation_mode = 'XYZ'
            pb[bname].rotation_euler = Euler(rot_xyz, 'XYZ')
    bpy.context.view_layer.update()

    # Static Storyboard 018 subjective upward POV (f=145 == f=176 camera!)
    p_cu = tm.get_camera_pose(145)
    cam_p = Vector(p_cu["pos"])
    R_cam = p_cu["R"]
    right_c = Vector(R_cam[:, 0])
    up_c = Vector(R_cam[:, 1])
    fwd_c = Vector(-R_cam[:, 2])

    # Slimmer male hand proportions (narrower across palm X = 0.88x, graceful fingers Z = 1.04x!)
    ang_tilt = math.radians(10.0)
    z_hand = (up_c * math.cos(ang_tilt) - right_c * math.sin(ang_tilt)).normalized()
    y_hand = fwd_c.normalized()
    x_hand = y_hand.cross(z_hand).normalized()
    z_hand = x_hand.cross(y_hand).normalized()

    sc_x, sc_y, sc_z = 0.28, 0.29, 0.33
    M_rot = Matrix((
        (x_hand.x * sc_x, y_hand.x * sc_y, z_hand.x * sc_z, 0.0),
        (x_hand.y * sc_x, y_hand.y * sc_y, z_hand.y * sc_z, 0.0),
        (x_hand.z * sc_x, y_hand.z * sc_y, z_hand.z * sc_z, 0.0),
        (0.0,             0.0,             0.0,             1.0),
    ))
    arm.matrix_world = M_rot
    bpy.context.view_layer.update()

    p_idx = arm.matrix_world @ pb["index_02"].tail
    p_mid = arm.matrix_world @ pb["middle_02"].tail
    gap_world = 0.5 * (p_idx + p_mid)

    # Beat 9-12 rest position: dist = 0.45m, lifted +0.055m up so BOTH pale slim male hand AND light shirt cuff read clearly!
    target_gap = cam_p + fwd_c * 0.45 - right_c * 0.015 + up_c * 0.055
    arm.matrix_world = Matrix.Translation(target_gap - gap_world) @ arm.matrix_world
    bpy.context.view_layer.update()

    hand_obj = _bake_posed_meshes([m_obj], arm, "Amy_F4_RaisedArm", mat_skin)
    _assign_hand_cuff_materials(hand_obj, mat_skin, mat_cuff, fwd_c, z_hand)
    return hand_obj


def _build_f6c_fingertip(mat_night_skin):
    """Storyboard 018 Item 2: Subjective pale moonlit slim male fingertip reaching gently beside F6c ink-tipped blade."""
    meshes, arm = _import_glb_clean(HAND_GLB, "_tmp_f6hand")
    assert len(meshes) >= 1 and arm is not None, "Failed to import blender_studio_hand_cc0.glb"
    m_obj = meshes[0]

    pb = arm.pose.bones
    for bname, rot_x in [
        ("middle_01", 32.0), ("middle_02", 38.0), ("middle_03", 25.0),
        ("ring_01",   42.0), ("ring_02",   44.0), ("ring_03",   28.0),
        ("pinky_01",  48.0), ("pinky_02",  46.0), ("pinky_03",  30.0),
        ("index_01",  -4.0), ("index_02",   8.0), ("index_03",   6.0),
        ("thumb_01",  14.0), ("thumb_02",  16.0),
    ]:
        if bname in pb:
            pb[bname].rotation_mode = 'XYZ'
            pb[bname].rotation_euler = Euler((math.radians(rot_x), 0.0, 0.0), 'XYZ')
    bpy.context.view_layer.update()

    p_f6c = tm.get_camera_pose(328)
    cam_p = Vector(p_f6c["pos"])
    R_cam = p_f6c["R"]
    right_c = Vector(R_cam[:, 0])
    up_c = Vector(R_cam[:, 1])
    fwd_c = Vector(-R_cam[:, 2])

    z_hand = (-right_c * 0.80 + up_c * 0.52 + fwd_c * 0.30).normalized()
    y_hand = (fwd_c * 0.88 - up_c * 0.45).normalized()
    x_hand = y_hand.cross(z_hand).normalized()
    y_hand = z_hand.cross(x_hand).normalized()

    sc = 0.30
    arm.matrix_world = Matrix((
        (x_hand.x * sc, y_hand.x * sc, z_hand.x * sc, 0.0),
        (x_hand.y * sc, y_hand.y * sc, z_hand.y * sc, 0.0),
        (x_hand.z * sc, y_hand.z * sc, z_hand.z * sc, 0.0),
        (0.0,           0.0,           0.0,           1.0),
    ))
    bpy.context.view_layer.update()

    tip_world = arm.matrix_world @ pb["index_03"].tail
    target_tip = cam_p + fwd_c * 0.46 + right_c * 0.032 - up_c * 0.018
    arm.matrix_world = Matrix.Translation(target_tip - tip_world) @ arm.matrix_world
    bpy.context.view_layer.update()

    tip_obj = _bake_posed_meshes([m_obj], arm, "F6c_Fingertip", mat_night_skin)
    return tip_obj


def build_all_blockout_characters():
    """Build all online-sourced slim young male Cel character blockouts into active Blender scene."""
    sky1 = pal.get_sky(1)
    sky5 = pal.get_sky(5)

    mats = {
        # Light-colored collared shirt (warm paper-ivory lit / cool linen mid / slate shadow) — Item 1 & Item 6!
        "shirt": make_grey_blockout_material(
            "Mat_Cel_AmyShirt",
            c_bright=(0.91, 0.89, 0.85),
            c_mid=(0.79, 0.78, 0.75),
            c_dark=(0.56, 0.59, 0.67),
            sun_dir=sky1["sun_dir"], sky_horizon=sky1["horizon"], fog_far=1200.0,
        ),
        # Slim cool dark-slate trousers (clearly contrasts against light shirt -> unmistakable young man in clothes!)
        "trousers": make_grey_blockout_material(
            "Mat_Cel_AmyTrousers",
            c_bright=(0.38, 0.42, 0.51),
            c_mid=(0.28, 0.32, 0.41),
            c_dark=(0.18, 0.21, 0.30),
            sun_dir=sky1["sun_dir"], sky_horizon=sky1["horizon"], fog_far=1200.0,
        ),
        # Pale male skin (face, neck/collarbone, hands — cool-neutral pale porcelain-beige, zero pink!)
        "skin": make_grey_blockout_material(
            "Mat_Cel_AmySkin",
            c_bright=(0.89, 0.83, 0.77),
            c_mid=(0.76, 0.70, 0.66),
            c_dark=(0.54, 0.52, 0.57),
            sun_dir=sky1["sun_dir"], sky_horizon=sky1["horizon"], fog_far=1200.0,
        ),
        # Short dark slate-charcoal male hair
        "hair": make_grey_blockout_material(
            "Mat_Cel_AmyHair",
            c_bright=(0.24, 0.26, 0.33),
            c_mid=(0.17, 0.19, 0.26),
            c_dark=(0.12, 0.14, 0.21),
            sun_dir=sky1["sun_dir"], sky_horizon=sky1["horizon"], fog_far=1200.0,
        ),
        # Muted dark shoes
        "shoes": make_grey_blockout_material(
            "Mat_Cel_AmyShoes",
            c_bright=(0.26, 0.27, 0.31),
            c_mid=(0.19, 0.20, 0.25),
            c_dark=(0.13, 0.15, 0.20),
            sun_dir=sky1["sun_dir"], sky_horizon=sky1["horizon"], fog_far=1200.0,
        ),
        # Backlit pale hand (for F4 subjective upward hand blocking bright sky: crisp backlit shadow + pale sunlit rim!)
        "hand_backlit": make_grey_blockout_material(
            "Mat_Cel_AmyHandBacklit",
            c_bright=(0.88, 0.84, 0.79),
            c_mid=(0.68, 0.65, 0.64),
            c_dark=(0.45, 0.46, 0.52),
            sun_dir=np.array([-0.55, -0.35, -0.75], dtype=np.float32),  # warm backlit rim along finger edges!
            sky_horizon=sky1["horizon"], fog_far=1200.0,
        ),
        # Light shirt sleeve cuff on F4 raised forearm
        "cuff": make_grey_blockout_material(
            "Mat_Cel_AmyCuff",
            c_bright=(0.93, 0.91, 0.87),
            c_mid=(0.82, 0.81, 0.79),
            c_dark=(0.62, 0.64, 0.71),
            sun_dir=np.array([-0.55, -0.35, -0.75], dtype=np.float32),
            sky_horizon=sky1["horizon"], fog_far=1200.0,
        ),
        # Cool moonlit night pale male fingertip for F6c
        "night_skin": make_grey_blockout_material(
            "Mat_Cel_AmyNightSkin",
            c_bright=(0.46, 0.50, 0.60),
            c_mid=(0.30, 0.34, 0.45),
            c_dark=(0.16, 0.20, 0.30),
            sun_dir=sky5["sun_dir"], sky_horizon=sky5["horizon"], fog_far=600.0,
        ),
    }

    amy_lying = _build_amy_lying(mats)
    amy_f4_arm = _build_f4_raised_hand(mats["hand_backlit"], mats["cuff"])
    f6c_tip = _build_f6c_fingertip(mats["night_skin"])

    print(f"Built online-sourced slim male Cel blockouts: Amy_Lying ({len(amy_lying.data.vertices)}v), "
          f"Amy_F4_RaisedArm ({len(amy_f4_arm.data.vertices)}v), F6c_Fingertip ({len(f6c_tip.data.vertices)}v)")
    return {
        "Amy_Lying": amy_lying,
        "Amy_F4_RaisedArm": amy_f4_arm,
        "F6c_Fingertip": f6c_tip,
    }


def set_blockout_visibility_for_frame(frame_idx: int, mode: str = "frames"):
    """Toggle exact per-shot visibility AND animate Storyboard 018 F4 Beat 12-16 hand approach toward static camera!"""
    vis = {
        "Amy_Lying": False,
        "Amy_F4_RaisedArm": False,
        "F6c_Fingertip": False,
    }
    hand_shift = Vector((0.0, 0.0, 0.0))

    if mode in ("turnaround", "aerial", "swim"):
        vis["Amy_Lying"] = True
    else:
        info = tm.get_shot_info(frame_idx)
        shot = info["shot"]
        b = info["local_beat"]
        sm = info.get("special_mode")
        if shot == "F1":
            vis["Amy_Lying"] = True
        elif shot == "F3":
            if b < 1.96:
                vis["Amy_Lying"] = True
        elif shot == "F4":
            if b < 8.5:
                vis["Amy_Lying"] = True
            else:
                # Storyboard 018: Beat 8.5-16 subjective upward POV (camera 100% STILL; hand moves closer on Beat 12-16!)
                vis["Amy_F4_RaisedArm"] = True
                if b > 12.0:
                    t = float(np.clip((b - 12.0) / 4.0, 0.0, 1.0))
                    te = float(tm.ease_in_out(t))
                    p_cu = tm.get_camera_pose(145)
                    fwd_c = Vector(-p_cu["R"][:, 2])
                    # Move hand smoothly 0.245m closer toward the stationary 24mm subjective lens (0.44m -> 0.195m)!
                    hand_shift = -fwd_c * (0.245 * te)
        elif shot == "F6":
            if sm == "f6_tip_macro":
                vis["F6c_Fingertip"] = True

    for name, show in vis.items():
        obj = bpy.data.objects.get(name)
        if obj is not None:
            obj.hide_render = not show
            obj.hide_viewport = not show
            if name == "Amy_F4_RaisedArm":
                obj.location = hand_shift


def set_blockout_visibility_for_info(info: dict, mode: str = "frames"):
    """24fps-native visibility & Storyboard 018 F4b hand approach driven directly from timeline_24fps.get_shot_info_24!"""
    vis = {
        "Amy_Lying": False,
        "Amy_F4_RaisedArm": False,
        "F6c_Fingertip": False,
    }
    hand_shift = Vector((0.0, 0.0, 0.0))

    if mode in ("turnaround", "aerial", "swim"):
        vis["Amy_Lying"] = True
    else:
        sid = info.get("shot_id", "")
        shot = info.get("shot", "")
        b = float(info.get("local_beat", 0.0))
        sm = info.get("special_mode")
        if shot == "F1":
            vis["Amy_Lying"] = True
        elif sid == "05-03a" or (shot == "F3" and sm != "f3b_hat_hold"):
            vis["Amy_Lying"] = True
        elif sid == "05-04a" or (shot == "F4" and b < 8.5 and sid != "05-04b"):
            vis["Amy_Lying"] = True
        elif sid == "05-04b" or (shot == "F4" and b >= 8.5):
            vis["Amy_F4_RaisedArm"] = True
            # Beat 12-16 of F4 (local_beat 12.0 -> 16.0): slim pale male hand + light cuff moves closer toward static lens!
            if b > 12.0:
                t = float(np.clip((b - 12.0) / 4.0, 0.0, 1.0))
                te = float(tm.ease_in_out(t))
                p_cu = tm.get_camera_pose(145)
                fwd_c = Vector(-p_cu["R"][:, 2])
                hand_shift = -fwd_c * (0.245 * te)
        elif sm == "f6_tip_macro":
            vis["F6c_Fingertip"] = True

    for name, show in vis.items():
        obj = bpy.data.objects.get(name)
        if obj is not None:
            obj.hide_render = not show
            obj.hide_viewport = not show
            if name == "Amy_F4_RaisedArm":
                obj.location = hand_shift
