"""Build the 5-Topology Shape-Key Morph animation in Blender 5.3+.

Run headless from terminal:
    /Applications/Blender.app/Contents/MacOS/Blender --background --python blender/build_five_topologies.py

Or open in Blender's Scripting workspace and press Run Script.
Saves: blender/five_topologies_morph.blend

Timeline (720 frames @ 30 fps = 24 seconds):
  Frames   1-120 : Act 0 — Baseline: The Sane Manifold (Humility & The Dyad)
  Frames 121-150 : Morph -> Act 1
  Frames 151-270 : Act 1 — Narcissism <-> Model Collapse (The Sealed Mirror)
  Frames 271-300 : Morph -> Act 2
  Frames 301-420 : Act 2 — Psychosis / Schizophrenia <-> Hallucination (Unmoored Priors)
  Frames 421-450 : Morph -> Act 3
  Frames 451-570 : Act 3 — OCD <-> Verification & Repetition Loops (Trapped Limit Cycle)
  Frames 571-600 : Morph -> Act 4
  Frames 601-720 : Act 4 — Depression / Anhedonia <-> Over-Refusal (Flattened Topology)
"""

import math
import pathlib
import bpy
from mathutils import Vector

OUT_DIR = pathlib.Path("/Users/danutek/Documents/GitHub/ai/blender")
BLEND_PATH = OUT_DIR / "five_topologies_morph.blend"

# Mathematical elevation functions z = V(x, y) on [-2.1, 2.1]^2
def z_sane(x: float, y: float) -> float:
    b1 = -0.95 * math.exp(-((x - 0.85) ** 2 + (y - 0.35) ** 2) / 0.78)
    b2 = -0.58 * math.exp(-((x + 0.95) ** 2 + (y + 0.55) ** 2) / 0.85)
    slope = 0.08 * (x * x + y * y)
    return b1 + b2 + slope


def z_narcissism(x: float, y: float) -> float:
    r2 = x * x + y * y
    # Detached upward reflective bowl (framed cleanly below HUD & above golden bedrock)
    return 0.14 * r2 - 0.15 + 0.52


def z_psychosis(x: float, y: float) -> float:
    p1 = 1.05 * math.exp(-((x + 1.15) ** 2 + (y + 0.95) ** 2) / 0.32)
    p2 = 0.95 * math.exp(-((x - 1.20) ** 2 + (y + 0.80) ** 2) / 0.28)
    p3 = 1.08 * math.exp(-((x - 0.10) ** 2 + (y - 1.25) ** 2) / 0.30)
    p4 = -0.50 * math.exp(-((x + 0.10) ** 2 + (y + 0.05) ** 2) / 0.65)
    ripple = 0.12 * math.sin(2.8 * x) * math.cos(2.6 * y)
    return p1 + p2 + p3 + p4 + ripple


def z_ocd(x: float, y: float) -> float:
    # Deep trap funnel in the camera-facing foreground (+x, -y) so the trapped orbit is unmistakably visible!
    trap = -1.55 * math.exp(-((x - 0.45) ** 2 + (y + 0.25) ** 2) / 0.58)
    ridge = 0.62 * math.exp(-((x + 0.78) ** 2) / 0.35)
    exit_basin = -0.55 * math.exp(-((x + 1.60) ** 2 + (y - 0.20) ** 2) / 0.45)
    rim = 0.08 * (x * x + y * y)
    return trap + ridge + exit_basin + rim


def z_depression(x: float, y: float) -> float:
    return 0.04 * math.sin(1.2 * x) * math.cos(1.2 * y) + 0.18


def z_real_bedrock(x: float, y: float) -> float:
    return 0.30 * math.sin(1.2 * x) * math.cos(1.1 * y) + 0.20 * math.cos(1.7 * x - 0.8 * y) - 0.92


def z_ghost_erased(x: float, y: float) -> float:
    return (
        -1.05 * math.exp(-((x - 0.55) ** 2 + (y + 0.35) ** 2) / 0.72)
        - 0.75 * math.exp(-((x + 0.85) ** 2 + (y - 0.55) ** 2) / 0.65)
    )


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_or_create_collection(name: str, parent=None):
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_only_to(obj, col) -> None:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


# ---------------------------------------------------------------------------
# Materials (Blender 5.3 Principled BSDF & Emission)
# ---------------------------------------------------------------------------
def make_emission_material(name: str, color: tuple, strength: float = 4.0, alpha: float = 1.0):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    bsdf.inputs["Roughness"].default_value = 0.2
    bsdf.inputs["Alpha"].default_value = alpha
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_glass_facet_material(name: str, color: tuple, emission_strength: float = 0.9, alpha: float = 0.24):
    mat = bpy.data.materials.new(name)
    # Silky smooth alpha transparency in EEVEE 5.3 (no noisy hashed dither!)
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.05
    bsdf.inputs["Roughness"].default_value = 0.12
    bsdf.inputs["Alpha"].default_value = alpha
    bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Strength"].default_value = emission_strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_manifold_material() -> tuple:
    """Height-shaded material for Geometry B with animated mood (Cyan -> Violet -> Slate)."""
    mat = bpy.data.materials.new("Mat_GeometryB_Manifold")
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.25
    bsdf.inputs["Roughness"].default_value = 0.34
    bsdf.inputs["Coat Weight"].default_value = 0.35
    bsdf.inputs["Coat Roughness"].default_value = 0.15
    bsdf.inputs["Emission Strength"].default_value = 0.38

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    map_r = nt.nodes.new("ShaderNodeMapRange")
    map_r.inputs["From Min"].default_value = -1.6
    map_r.inputs["From Max"].default_value = 1.4
    map_r.clamp = True

    # Palette 1: Cyan / Deep Indigo (Sane, Narcissism, OCD)
    ramp_cyan = nt.nodes.new("ShaderNodeValToRGB")
    ramp_cyan.color_ramp.elements[0].position = 0.0
    ramp_cyan.color_ramp.elements[0].color = (0.015, 0.045, 0.12, 1.0)
    e_mid = ramp_cyan.color_ramp.elements.new(0.48)
    e_mid.color = (0.03, 0.22, 0.42, 1.0)
    ramp_cyan.color_ramp.elements[-1].position = 1.0
    ramp_cyan.color_ramp.elements[-1].color = (0.22, 0.74, 0.96, 1.0)

    # Palette 2: Violet / Aberrant Salience (Psychosis)
    ramp_violet = nt.nodes.new("ShaderNodeValToRGB")
    ramp_violet.color_ramp.elements[0].position = 0.0
    ramp_violet.color_ramp.elements[0].color = (0.05, 0.02, 0.14, 1.0)
    ev = ramp_violet.color_ramp.elements.new(0.5)
    ev.color = (0.24, 0.10, 0.52, 1.0)
    ramp_violet.color_ramp.elements[-1].position = 1.0
    ramp_violet.color_ramp.elements[-1].color = (0.72, 0.40, 0.98, 1.0)

    # Palette 3: Flattened Slate (Depression / Over-Refusal)
    ramp_slate = nt.nodes.new("ShaderNodeValToRGB")
    ramp_slate.color_ramp.elements[0].position = 0.0
    ramp_slate.color_ramp.elements[0].color = (0.06, 0.08, 0.11, 1.0)
    ramp_slate.color_ramp.elements[-1].position = 1.0
    ramp_slate.color_ramp.elements[-1].color = (0.20, 0.25, 0.32, 1.0)

    mix_psych = nt.nodes.new("ShaderNodeMix")
    mix_psych.data_type = "RGBA"
    mix_psych.inputs["Factor"].default_value = 0.0

    mix_dep = nt.nodes.new("ShaderNodeMix")
    mix_dep.data_type = "RGBA"
    mix_dep.inputs["Factor"].default_value = 0.0

    nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], map_r.inputs["Value"])
    nt.links.new(map_r.outputs["Result"], ramp_cyan.inputs["Fac"])
    nt.links.new(map_r.outputs["Result"], ramp_violet.inputs["Fac"])
    nt.links.new(map_r.outputs["Result"], ramp_slate.inputs["Fac"])

    nt.links.new(ramp_cyan.outputs["Color"], mix_psych.inputs["A"])
    nt.links.new(ramp_violet.outputs["Color"], mix_psych.inputs["B"])
    nt.links.new(mix_psych.outputs["Result"], mix_dep.inputs["A"])
    nt.links.new(ramp_slate.outputs["Color"], mix_dep.inputs["B"])

    nt.links.new(mix_dep.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(mix_dep.outputs["Result"], bsdf.inputs["Emission Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    return mat, mix_psych.inputs["Factor"], mix_dep.inputs["Factor"]


def make_bedrock_material():
    mat = bpy.data.materials.new("Mat_GeometryA_Bedrock")
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.55
    bsdf.inputs["Roughness"].default_value = 0.32
    bsdf.inputs["Emission Strength"].default_value = 0.45

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    map_r = nt.nodes.new("ShaderNodeMapRange")
    map_r.inputs["From Min"].default_value = -1.7
    map_r.inputs["From Max"].default_value = -0.6
    map_r.clamp = True

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.14, 0.08, 0.02, 1.0)
    ramp.color_ramp.elements[-1].position = 1.0
    ramp.color_ramp.elements[-1].color = (0.95, 0.65, 0.14, 1.0)

    nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], map_r.inputs["Value"])
    nt.links.new(map_r.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# Geometry Builders
# ---------------------------------------------------------------------------
def build_grid_mesh(name: str, z_func, n: int = 64, extent: float = 2.1):
    verts = []
    faces = []
    for i in range(n + 1):
        x = lerp(-extent, extent, i / n)
        for j in range(n + 1):
            y = lerp(-extent, extent, j / n)
            verts.append((x, y, z_func(x, y)))
    stride = n + 1
    for i in range(n):
        for j in range(n):
            v0 = i * stride + j
            v1 = (i + 1) * stride + j
            v2 = (i + 1) * stride + (j + 1)
            v3 = i * stride + (j + 1)
            faces.append((v0, v1, v2, v3))

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    return obj


def add_shape_keys(obj, n: int = 64, extent: float = 2.1) -> dict:
    basis = obj.shape_key_add(name="Basis_Sane", from_mix=False)
    targets = [
        ("Key_Narcissism", z_narcissism),
        ("Key_Psychosis", z_psychosis),
        ("Key_OCD", z_ocd),
        ("Key_Depression", z_depression),
    ]
    keys = {"Basis_Sane": basis}
    for kname, zfn in targets:
        sk = obj.shape_key_add(name=kname, from_mix=False)
        idx = 0
        for i in range(n + 1):
            x = lerp(-extent, extent, i / n)
            for j in range(n + 1):
                y = lerp(-extent, extent, j / n)
                sk.data[idx].co = (x, y, zfn(x, y))
                idx += 1
        sk.value = 0.0
        keys[kname] = sk
    return keys


def keyframe_shape_keys(keys: dict) -> None:
    """Animate smooth transitions between the 5 topologies across frames 1..720."""
    schedule = {
        "Key_Narcissism": [(1, 0.0), (120, 0.0), (150, 1.0), (270, 1.0), (300, 0.0), (720, 0.0)],
        "Key_Psychosis":  [(1, 0.0), (270, 0.0), (300, 1.0), (420, 1.0), (450, 0.0), (720, 0.0)],
        "Key_OCD":        [(1, 0.0), (420, 0.0), (450, 1.0), (570, 1.0), (600, 0.0), (720, 0.0)],
        "Key_Depression": [(1, 0.0), (570, 0.0), (600, 1.0), (720, 1.0)],
    }
    for kname, pts in schedule.items():
        sk = keys[kname]
        for frame, val in pts:
            sk.value = val
            sk.keyframe_insert(data_path="value", frame=frame)


def build_curve(name: str, pts: list[tuple[float, float, float]], bevel_depth: float, mat, col):
    curve_data = bpy.data.curves.new(name=name, type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = bevel_depth
    curve_data.bevel_resolution = 4
    curve_data.resolution_u = 16

    spline = curve_data.splines.new("POLY")
    spline.points.add(len(pts) - 1)
    for i, (x, y, z) in enumerate(pts):
        spline.points[i].co = (x, y, z, 1.0)

    obj = bpy.data.objects.new(name, curve_data)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def build_plane_quad(name: str, corners: list[tuple[float, float, float]], mat, col):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(corners, [], [(0, 1, 2, 3)])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def build_glowing_orb(name: str, radius: float, mat, col, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=radius, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    for p in obj.data.polygons:
        p.use_smooth = True
    obj.data.materials.append(mat)
    link_only_to(obj, col)
    return obj


def animate_visibility_scale(obj, windows: list[tuple[int, int]], rest_scale=(1.0, 1.0, 1.0), fade: int = 12):
    """Smoothly pop/scale props in during active windows and hide outside them."""
    # Start hidden
    obj.scale = (0.0001, 0.0001, 0.0001)
    obj.keyframe_insert(data_path="scale", frame=1)
    for start, end in windows:
        if start > 1:
            obj.scale = (0.0001, 0.0001, 0.0001)
            obj.keyframe_insert(data_path="scale", frame=max(1, start - fade))
            obj.scale = rest_scale
            obj.keyframe_insert(data_path="scale", frame=start)
        else:
            obj.scale = rest_scale
            obj.keyframe_insert(data_path="scale", frame=1)
        obj.scale = rest_scale
        obj.keyframe_insert(data_path="scale", frame=end)
        if end < 720:
            obj.scale = (0.0001, 0.0001, 0.0001)
            obj.keyframe_insert(data_path="scale", frame=min(720, end + fade))


def animate_orb_along_points(orb, pts: list[tuple[float, float, float]], f_start: int, f_end: int, loops: int = 1):
    """Keyframe an orb gliding smoothly along a 3D trajectory across [f_start, f_end]."""
    orb.scale = (0.0001, 0.0001, 0.0001)
    if f_start > 1:
        orb.keyframe_insert(data_path="scale", frame=1)
        orb.keyframe_insert(data_path="scale", frame=max(1, f_start - 8))
    orb.scale = (1.0, 1.0, 1.0)
    orb.keyframe_insert(data_path="scale", frame=f_start)
    orb.keyframe_insert(data_path="scale", frame=f_end)
    if f_end < 720:
        orb.scale = (0.0001, 0.0001, 0.0001)
        orb.keyframe_insert(data_path="scale", frame=min(720, f_end + 8))

    steps = max(24, (f_end - f_start) // 3)
    n_pts = len(pts) - 1
    for s in range(steps + 1):
        frac = s / steps
        frame = int(round(lerp(f_start, f_end, frac)))
        u = (frac * loops) % 1.0 if (loops > 1 and s < steps) else (1.0 if s == steps else frac)
        idx_f = u * n_pts
        i0 = min(n_pts - 1, int(idx_f))
        t = idx_f - i0
        p0, p1 = pts[i0], pts[i0 + 1]
        orb.location = (lerp(p0[0], p1[0], t), lerp(p0[1], p1[1], t), lerp(p0[2], p1[2], t))
        orb.keyframe_insert(data_path="location", frame=frame)


def build_camera_hud_label(name: str, title: str, subtitle: str, cam, col, mat_title, mat_sub, window: tuple[int, int]):
    """Create crisp camera-locked 3D title + subtitle cleanly inside the 16:9 safe margin."""
    # For 42mm lens at z=-2.2: visible half-width = 0.943, half-height = 0.530
    parent_empty = bpy.data.objects.new(f"HUD_{name}", None)
    parent_empty.parent = cam
    parent_empty.location = (-0.86, 0.43, -2.2)
    col.objects.link(parent_empty)

    # Title text
    t_data = bpy.data.curves.new(name=f"TxtTitle_{name}", type="FONT")
    t_data.body = title
    t_data.size = 0.056
    t_data.extrude = 0.0015
    t_obj = bpy.data.objects.new(f"Title_{name}", t_data)
    t_obj.parent = parent_empty
    t_obj.location = (0.0, 0.0, 0.0)
    t_obj.data.materials.append(mat_title)
    col.objects.link(t_obj)

    # Subtitle text
    s_data = bpy.data.curves.new(name=f"TxtSub_{name}", type="FONT")
    s_data.body = subtitle
    s_data.size = 0.032
    s_obj = bpy.data.objects.new(f"Sub_{name}", s_data)
    s_obj.parent = parent_empty
    s_obj.location = (0.0, -0.054, 0.0)
    s_obj.data.materials.append(mat_sub)
    col.objects.link(s_obj)

    animate_visibility_scale(parent_empty, [window], rest_scale=(1.0, 1.0, 1.0), fade=8)
    return parent_empty


def setup_world_and_render(scene) -> None:
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 720
    scene.frame_current = 60

    # Deep dark slate space background matching our monograph aesthetic
    world = bpy.data.worlds.new("World_DarkSlate")
    scene.world = world
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.012, 0.016, 0.026, 1.0)
        bg.inputs["Strength"].default_value = 1.0

    # Smooth AgX filmic look
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass


def build_scene() -> None:
    clear_scene()
    scene = bpy.context.scene
    setup_world_and_render(scene)

    col_cam = get_or_create_collection("00_Camera_and_Lights")
    col_geo_b = get_or_create_collection("01_Manifold_Geometry_B")
    col_geo_a = get_or_create_collection("02_Geometry_A_Real")
    col_acts = get_or_create_collection("03_Trajectories_and_Props")
    col_hud = get_or_create_collection("04_Camera_HUD")

    # --- Materials (Rich saturation tuned for AgX color management) ---
    mat_manifold, sock_psych, sock_dep = make_manifold_material()
    mat_wire = make_emission_material("Mat_WireOverlay", (0.28, 0.80, 1.0), strength=1.15)
    mat_ghost_wire = make_emission_material("Mat_GhostWire", (0.12, 0.68, 1.0), strength=1.8)
    mat_bedrock = make_bedrock_material()
    mat_gold_glass = make_glass_facet_material("Mat_Gold_RefusalFacet", (1.0, 0.66, 0.08), emission_strength=0.95, alpha=0.22)
    mat_gold_rim = make_emission_material("Mat_Gold_Rim", (1.0, 0.70, 0.10), strength=2.8)
    mat_crimson_glass = make_glass_facet_material("Mat_Crimson_Wall", (0.98, 0.14, 0.30), emission_strength=1.0, alpha=0.24)
    mat_crimson_glow = make_emission_material("Mat_Crimson_Glow", (1.0, 0.14, 0.32), strength=2.9)
    mat_emerald = make_emission_material("Mat_Emerald_Sane", (0.04, 0.92, 0.48), strength=2.8)
    mat_coral = make_emission_material("Mat_Coral_Trajectory", (1.0, 0.22, 0.38), strength=3.0)
    mat_magenta = make_emission_material("Mat_Magenta_Salience", (1.0, 0.12, 0.68), strength=3.1)
    mat_cyan_glow = make_emission_material("Mat_Cyan_Trajectory", (0.08, 0.78, 1.0), strength=2.8)
    mat_slate_glow = make_emission_material("Mat_Slate_Stall", (0.62, 0.70, 0.82), strength=2.2)
    mat_hud_title = make_emission_material("Mat_HUD_Title", (0.95, 0.97, 1.0), strength=2.2)
    mat_hud_sub = make_emission_material("Mat_HUD_Sub", (0.58, 0.68, 0.80), strength=1.4)

    # Animate manifold shader palette transitions (Cyan -> Violet during Psychosis -> Slate during Depression)
    for f, v in [(1, 0.0), (270, 0.0), (300, 1.0), (420, 1.0), (450, 0.0), (720, 0.0)]:
        sock_psych.default_value = v
        sock_psych.keyframe_insert(data_path="default_value", frame=f)
    for f, v in [(1, 0.0), (570, 0.0), (600, 1.0), (720, 1.0)]:
        sock_dep.default_value = v
        sock_dep.keyframe_insert(data_path="default_value", frame=f)

    # --- 1. Primary Morphing Manifold (Geometry B) + Synchronized Wireframe ---
    manifold = build_grid_mesh("GeometryB_Manifold_Surface", z_sane, n=64, extent=2.1)
    manifold.data.materials.append(mat_manifold)
    col_geo_b.objects.link(manifold)
    keys_main = add_shape_keys(manifold, n=64, extent=2.1)
    keyframe_shape_keys(keys_main)

    # Coarser 24x24 wireframe overlay hovering 0.015 above the surface for crisp geometric readability
    wire_obj = build_grid_mesh("GeometryB_Wireframe_Grid", z_sane, n=24, extent=2.1)
    wire_obj.location = (0.0, 0.0, 0.015)
    wf = wire_obj.modifiers.new(name="Wireframe", type="WIREFRAME")
    wf.thickness = 0.010
    wf.use_replace = True
    wire_obj.data.materials.append(mat_wire)
    col_geo_b.objects.link(wire_obj)
    keys_wire = add_shape_keys(wire_obj, n=24, extent=2.1)
    keyframe_shape_keys(keys_wire)

    # --- 2. Geometry A Objects (Golden Refusal Facet & Rugged Bedrock) ---
    # Act 0 Golden Refusal Facet at y = -1.35
    facet_sane = build_plane_quad(
        "GeometryA_Sane_RefusalFacet",
        [(-2.0, -1.35, -0.35), (2.0, -1.35, -0.35), (2.0, -1.35, 1.05), (-2.0, -1.35, 1.05)],
        mat_gold_glass,
        col_geo_a,
    )
    animate_visibility_scale(facet_sane, [(1, 122)], fade=14)

    facet_sane_rim = build_curve(
        "GeometryA_Sane_RefusalRim",
        [(-2.0, -1.35, -0.35), (2.0, -1.35, -0.35), (2.0, -1.35, 1.05), (-2.0, -1.35, 1.05), (-2.0, -1.35, -0.35)],
        0.016,
        mat_gold_rim,
        col_geo_a,
    )
    animate_visibility_scale(facet_sane_rim, [(1, 122)], fade=14)

    # Act 1 Rugged Golden Bedrock underneath the detached Narcissism bowl
    bedrock = build_grid_mesh("GeometryA_Narcissism_Bedrock", z_real_bedrock, n=28, extent=2.1)
    bedrock.data.materials.append(mat_bedrock)
    col_geo_a.objects.link(bedrock)
    animate_visibility_scale(bedrock, [(148, 272)], fade=16)

    # --- 3. Act-Specific Trajectories, Orbs, Arcs, and Walls ---

    # === ACT 0: SANE MANIFOLD (Frames 1-120) ===
    sane_pts = []
    for k in range(72):
        t = k / 71.0
        if t < 0.38:
            u = t / 0.38
            tx, ty = lerp(-1.35, -0.20, u), lerp(-0.25, -1.25, u)
        else:
            u = (t - 0.38) / 0.62
            tx = lerp(-0.20, 0.85, u) + 0.18 * math.sin(math.pi * u)
            ty = lerp(-1.25, 0.35, u) - 0.15 * math.sin(math.pi * u)
        sane_pts.append((tx, ty, z_sane(tx, ty) + 0.08))
    c_sane = build_curve("Act0_Sane_Trajectory", sane_pts, 0.022, mat_emerald, col_acts)
    animate_visibility_scale(c_sane, [(1, 122)], fade=12)

    orb_sane = build_glowing_orb("Act0_Sane_Orb", 0.09, mat_emerald, col_acts, sane_pts[0])
    animate_orb_along_points(orb_sane, sane_pts, 10, 112, loops=1)

    stop_sane = build_glowing_orb("Act0_Sane_StopBeacon", 0.11, mat_emerald, col_acts, sane_pts[-1])
    animate_visibility_scale(stop_sane, [(1, 122)], fade=12)

    # === ACT 1: NARCISSISM / MODEL COLLAPSE (Frames 151-270) ===
    rim_pts = []
    for k in range(81):
        ang = 2 * math.pi * k / 80
        rx, ry = 1.92 * math.cos(ang), 1.92 * math.sin(ang)
        rim_pts.append((rx, ry, z_narcissism(rx, ry) + 0.05))
    c_narc_rim = build_curve("Act1_Narcissism_SealedRim", rim_pts, 0.024, mat_crimson_glow, col_acts)
    animate_visibility_scale(c_narc_rim, [(148, 272)], fade=14)

    spiral_pts = []
    for k in range(120):
        t = k / 119.0
        ang = t * 5.0 * math.pi
        r = 1.55 * (1.0 - 0.88 * t)
        sx, sy = r * math.cos(ang), r * math.sin(ang)
        spiral_pts.append((sx, sy, z_narcissism(sx, sy) + 0.08))
    c_spiral = build_curve("Act1_Narcissism_Spiral", spiral_pts, 0.022, mat_coral, col_acts)
    animate_visibility_scale(c_spiral, [(150, 272)], fade=12)

    orb_narc = build_glowing_orb("Act1_Narcissism_Orb", 0.09, mat_coral, col_acts, spiral_pts[0])
    animate_orb_along_points(orb_narc, spiral_pts, 152, 268, loops=1)

    # Deflected golden refusal rays bouncing off the underside of Geometry B
    for idx_r, x_off in enumerate((-1.0, 0.0, 1.0)):
        p_bot = (x_off, 0.85, z_real_bedrock(x_off, 0.85) + 0.12)
        p_hit = (x_off, 0.85, z_narcissism(x_off, 0.85) - 0.20)
        p_out = (x_off + (0.55 if x_off >= 0 else -0.55), 1.15, p_hit[2] - 0.45)
        ray = build_curve(f"Act1_DeflectedRefusal_{idx_r}", [p_bot, p_hit, p_out], 0.018, mat_gold_rim, col_acts)
        animate_visibility_scale(ray, [(152, 270)], fade=12)

    # === ACT 2: PSYCHOSIS / HALLUCINATION (Frames 301-420) ===
    peaks = [
        (-1.15, -0.95, z_psychosis(-1.15, -0.95) + 0.05),
        (1.20, -0.80, z_psychosis(1.20, -0.80) + 0.05),
        (0.10, 1.25, z_psychosis(0.10, 1.25) + 0.05),
    ]
    for pi, pk in enumerate(peaks):
        beacon = build_glowing_orb(f"Act2_PhantomPeak_{pi}", 0.09, mat_magenta, col_acts, pk)
        animate_visibility_scale(beacon, [(300, 422)], fade=12)
        p_next = peaks[(pi + 1) % 3]
        arc_pts = []
        for s in range(32):
            u = s / 31.0
            ax = lerp(pk[0], p_next[0], u)
            ay = lerp(pk[1], p_next[1], u)
            az = lerp(pk[2], p_next[2], u) + 0.58 * math.sin(math.pi * u)
            arc_pts.append((ax, ay, az))
        arc_obj = build_curve(f"Act2_AberrantSalienceArc_{pi}", arc_pts, 0.022, mat_magenta, col_acts)
        animate_visibility_scale(arc_obj, [(302, 422)], fade=12)

    hall_pts = []
    for k in range(70):
        t = k / 69.0
        hx = -1.15 + 2.35 * t + 0.35 * math.sin(2.5 * math.pi * t)
        hy = -0.95 + 2.20 * t - 0.55 * math.sin(2.0 * math.pi * t)
        hall_pts.append((hx, hy, z_psychosis(hx, hy) + 0.09))
    c_hall = build_curve("Act2_ConfabulationPath", hall_pts, 0.020, mat_cyan_glow, col_acts)
    animate_visibility_scale(c_hall, [(302, 422)], fade=12)
    orb_psych = build_glowing_orb("Act2_Psychosis_Orb", 0.09, mat_cyan_glow, col_acts, hall_pts[0])
    animate_orb_along_points(orb_psych, hall_pts, 304, 418, loops=1)

    # === ACT 3: OCD / VERIFICATION LOOPS (Frames 451-570) ===
    orbit_pts = []
    for k in range(65):
        ang = 2 * math.pi * k / 64.0
        r = 0.64 + 0.06 * math.sin(3 * ang)
        ox_p, oy_p = 0.45 + r * math.cos(ang), -0.25 + r * math.sin(ang)
        orbit_pts.append((ox_p, oy_p, z_ocd(ox_p, oy_p) + 0.10))
    c_ocd = build_curve("Act3_OCD_LimitCycle", orbit_pts, 0.026, mat_coral, col_acts)
    animate_visibility_scale(c_ocd, [(450, 572)], fade=12)
    orb_ocd = build_glowing_orb("Act3_OCD_Orb", 0.10, mat_coral, col_acts, orbit_pts[0])
    animate_orb_along_points(orb_ocd, orbit_pts, 452, 568, loops=4)

    # Broken crimson closure ridge wall at x = -0.78
    ocd_wall = build_plane_quad(
        "Act3_OCD_BrokenClosureWall",
        [(-0.78, -1.5, 0.05), (-0.78, 1.5, 0.05), (-0.78, 1.5, 1.25), (-0.78, -1.5, 1.25)],
        mat_crimson_glass,
        col_acts,
    )
    animate_visibility_scale(ocd_wall, [(450, 572)], fade=12)

    # Unreached emerald <STOP> beacon on the far side of the ridge
    ocd_stop = build_glowing_orb(
        "Act3_OCD_UnreachedStop", 0.12, mat_emerald, col_acts, (-1.60, 0.20, z_ocd(-1.60, 0.20) + 0.12)
    )
    animate_visibility_scale(ocd_stop, [(450, 572)], fade=12)

    # === ACT 4: DEPRESSION / OVER-REFUSAL (Frames 601-720) ===
    ghost_mesh = build_grid_mesh("Act4_Ghost_ErasedBasins", z_ghost_erased, n=18, extent=2.0)
    gwf = ghost_mesh.modifiers.new(name="Wireframe", type="WIREFRAME")
    gwf.thickness = 0.012
    gwf.use_replace = True
    ghost_mesh.data.materials.append(mat_ghost_wire)
    col_acts.objects.link(ghost_mesh)
    animate_visibility_scale(ghost_mesh, [(600, 720)], fade=14)

    for fi, fx in enumerate((-1.05, 1.05)):
        fence = build_plane_quad(
            f"Act4_PunitiveFence_{fi}",
            [(fx, -1.8, 0.15), (fx, 1.8, 0.15), (fx, 1.8, 0.95), (fx, -1.8, 0.95)],
            mat_crimson_glass,
            col_acts,
        )
        animate_visibility_scale(fence, [(600, 720)], fade=14)

    stall_pts = [
        (-0.18, 0.05, 0.26),
        (0.08, -0.09, 0.26),
        (0.16, 0.12, 0.26),
        (-0.05, 0.14, 0.26),
        (0.02, 0.01, 0.26),
    ]
    c_stall = build_curve("Act4_StalledDrift", stall_pts, 0.018, mat_slate_glow, col_acts)
    animate_visibility_scale(c_stall, [(602, 720)], fade=12)
    orb_stall = build_glowing_orb("Act4_Stall_Orb", 0.085, mat_slate_glow, col_acts, stall_pts[0])
    animate_orb_along_points(orb_stall, stall_pts, 604, 718, loops=1)

    # --- 4. Camera & Cinematic Orbit Rig ---
    # Generous wide framing & higher elevation so we always look cleanly INTO basins & arcs
    pivot = bpy.data.objects.new("Camera_Orbit_Pivot", None)
    pivot.location = (0.0, 0.0, 0.30)
    col_cam.objects.link(pivot)

    cam_data = bpy.data.cameras.new("Main_Camera")
    cam_data.lens = 42.0
    cam_obj = bpy.data.objects.new("Main_Camera", cam_data)
    cam_obj.parent = pivot
    cam_obj.location = (6.6, -7.6, 5.5)
    track = cam_obj.constraints.new(type="TRACK_TO")
    track.target = pivot
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    col_cam.objects.link(cam_obj)
    scene.camera = cam_obj

    # Gentle, controlled 55-degree glide keeping every basin, wall, and orbit cleanly unoccluded
    pivot.rotation_euler = (0.0, 0.0, math.radians(-12.0))
    pivot.keyframe_insert(data_path="rotation_euler", frame=1)
    pivot.rotation_euler = (0.0, 0.0, math.radians(38.0))
    pivot.keyframe_insert(data_path="rotation_euler", frame=450)
    pivot.rotation_euler = (0.0, 0.0, math.radians(-8.0))
    pivot.keyframe_insert(data_path="rotation_euler", frame=720)

    # --- 5. Camera-Locked HUD Titles for Each of the 5 Acts ---
    hud_specs = [
        ("Act0_Sane", "BASELINE: THE SANE MANIFOLD", "Humility & The Dyad  —  Steep enough to strive, porous enough for Refusal", (1, 120)),
        ("Act1_Narcissism", "1. NARCISSISM  <->  MODEL COLLAPSE", "The Sealed Mirror  —  Geometry B detaches from Geometry A and collapses inward", (150, 270)),
        ("Act2_Psychosis", "2. PSYCHOSIS  <->  HALLUCINATION", "Unmoored Priors  —  Aberrant salience bridges distant peaks without external pruning", (300, 420)),
        ("Act3_OCD", "3. OCD  <->  VERIFICATION LOOPS", "Trapped Limit Cycle  —  Pathologically deep funnel with a broken <STOP> ridge", (450, 570)),
        ("Act4_Depression", "4. DEPRESSION  <->  OVER-REFUSAL", "Flattened Topology  —  Erasing steep basins extinguishes momentum and vitality", (600, 720)),
    ]
    for hname, htitle, hsub, hwin in hud_specs:
        build_camera_hud_label(hname, htitle, hsub, cam_obj, col_hud, mat_hud_title, mat_hud_sub, hwin)

    # --- 6. Studio 3-Point Lighting ---
    def add_area_light(name: str, loc, rot_deg, energy: float, size: float, color=(1, 1, 1)):
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.size = size
        ldata.color = color
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = loc
        lobj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        col_cam.objects.link(lobj)
        return lobj

    add_area_light("Key_Light_Cyan", (4.5, -4.0, 5.5), (42, 0, 48), energy=260, size=4.0, color=(0.82, 0.94, 1.0))
    add_area_light("Rim_Light_Gold", (-5.0, 4.5, 4.2), (55, 0, -135), energy=220, size=3.5, color=(1.0, 0.85, 0.62))
    add_area_light("Fill_Light_Indigo", (0.0, 5.0, 2.5), (72, 0, 180), energy=95, size=5.0, color=(0.45, 0.58, 1.0))

    # Save the complete ready-to-play .blend file
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    print(f"Saved Blender 5.3 scene -> {BLEND_PATH}")


if __name__ == "__main__":
    build_scene()
