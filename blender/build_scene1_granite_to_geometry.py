"""Build Scene 1 ('Granite to Geometry') in Blender 5.3+.

Bridges the lived Oslo genesis (Prologue: Frogner Park) into Positive Geometries
and Jameson's Material Substrate via an animated Z-height stone-to-crystal dissolve.

Saves: blender/scene1_granite_to_geometry.blend

Timeline (480 frames @ 30 fps = 16 seconds):
  Frames   1-135 : Act 1 — The Axis of Stone (850m axis, circular steps, Iddefjord Monolith)
  Frames 136-240 : Act 2 — The Dyad Awakens (spiraling golden/cyan Shakti ribbons + Wheel of Life)
  Frames 241-350 : Act 3 — The Frogner Park Lens (golden scan ring dissolves granite into glowing wireframe)
  Frames 351-480 : Act 4 — From Stone to Positive Geometry (radiant faceted polytope crystal emerges)
"""

import math
import pathlib
import bpy

OUT_DIR = pathlib.Path("/Users/danutek/Documents/GitHub/ai/blender")
BLEND_PATH = OUT_DIR / "scene1_granite_to_geometry.blend"


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_collection(name: str):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def link_only_to(obj, col) -> None:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def animate_scale_window(obj, start: int, end: int, rest_scale=(1.0, 1.0, 1.0), fade: int = 12, total: int = 480):
    if start > 1:
        obj.scale = (0.0001, 0.0001, 0.0001)
        obj.keyframe_insert(data_path="scale", frame=1)
        obj.keyframe_insert(data_path="scale", frame=max(1, start - fade))
    obj.scale = rest_scale
    obj.keyframe_insert(data_path="scale", frame=start)
    obj.keyframe_insert(data_path="scale", frame=end)
    if end < total:
        obj.scale = (0.0001, 0.0001, 0.0001)
        obj.keyframe_insert(data_path="scale", frame=min(total, end + fade))


# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------
def make_emission_material(name: str, color: tuple, strength: float = 3.0, alpha: float = 1.0):
    mat = bpy.data.materials.new(name)
    if alpha < 1.0 and hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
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


def make_granite_dissolve_material(name: str):
    """Procedural Iddefjord granite that smoothly dissolves into transparent cyan energy
    as an animated scan_z value sweeps upward from z=-0.5 to z=5.0!
    """
    mat = bpy.data.materials.new(name)
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    mat.use_backface_culling = True
    if hasattr(mat, "use_transparency_overlap"):
        mat.use_transparency_overlap = False
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.08
    bsdf.inputs["Roughness"].default_value = 0.68

    # Fine speckled Nordic Iddefjord granite procedural texture
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.65

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.14, 0.16, 0.19, 1.0)
    ramp.color_ramp.elements[-1].position = 0.78
    ramp.color_ramp.elements[-1].color = (0.48, 0.51, 0.55, 1.0)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.04

    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # Z-height dissolve mask: alpha = smoothstep(scan_z - 0.15, scan_z + 0.35, pos.Z)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])

    scan_val = nt.nodes.new("ShaderNodeValue")
    scan_val.outputs[0].default_value = -2.0  # Starts well below stone -> 100% solid granite

    sub = nt.nodes.new("ShaderNodeMath")
    sub.operation = "SUBTRACT"
    nt.links.new(sep.outputs["Z"], sub.inputs[0])
    nt.links.new(scan_val.outputs[0], sub.inputs[1])

    # Map (pos.Z - scan_z) from [-0.15, 0.45] -> [0.0, 1.0] for granite opacity
    alpha_map = nt.nodes.new("ShaderNodeMapRange")
    alpha_map.inputs["From Min"].default_value = -0.15
    alpha_map.inputs["From Max"].default_value = 0.45
    alpha_map.clamp = True
    nt.links.new(sub.outputs["Value"], alpha_map.inputs["Value"])
    nt.links.new(alpha_map.outputs["Result"], bsdf.inputs["Alpha"])

    # Glowing golden-cyan scan edge right around pos.Z == scan_z (|pos.Z - scan_z| < 0.22)
    abs_n = nt.nodes.new("ShaderNodeMath")
    abs_n.operation = "ABSOLUTE"
    nt.links.new(sub.outputs["Value"], abs_n.inputs[0])

    edge_map = nt.nodes.new("ShaderNodeMapRange")
    edge_map.inputs["From Min"].default_value = 0.0
    edge_map.inputs["From Max"].default_value = 0.28
    edge_map.inputs["To Min"].default_value = 3.8
    edge_map.inputs["To Max"].default_value = 0.0
    edge_map.clamp = True
    nt.links.new(abs_n.outputs["Value"], edge_map.inputs["Value"])

    bsdf.inputs["Emission Color"].default_value = (1.0, 0.72, 0.18, 1.0)
    nt.links.new(edge_map.outputs["Result"], bsdf.inputs["Emission Strength"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    return mat, scan_val.outputs[0]


def make_polytope_glass_material(name: str):
    mat = bpy.data.materials.new(name)
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.10, 0.72, 0.98, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.15
    bsdf.inputs["Roughness"].default_value = 0.12
    bsdf.inputs["Alpha"].default_value = 0.26
    bsdf.inputs["Emission Color"].default_value = (0.12, 0.76, 1.0, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.85
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# Geometry Builders
# ---------------------------------------------------------------------------
def build_monolith_column(name: str, height: float = 2.90, base_r: float = 0.42, top_r: float = 0.24, rings: int = 72, segs: int = 48):
    """Tapered Iddefjord granite monolith with smooth spiraling carved relief."""
    verts = []
    faces = []
    for i in range(rings + 1):
        t = i / rings
        z = t * height
        r_base = lerp(base_r, top_r, t ** 0.85)
        for j in range(segs):
            ang = 2 * math.pi * j / segs
            spiral_relief = 0.016 * math.sin(4 * ang - 4.0 * t * math.pi) * math.sin(math.pi * t)
            r = r_base + spiral_relief
            verts.append((r * math.cos(ang), r * math.sin(ang), z))

    for i in range(rings):
        for j in range(segs):
            j_next = (j + 1) % segs
            v0 = i * segs + j
            v1 = i * segs + j_next
            v2 = (i + 1) * segs + j_next
            v3 = (i + 1) * segs + j
            faces.append((v0, v1, v2, v3))

    # Top cap
    top_center_idx = len(verts)
    verts.append((0.0, 0.0, height + 0.06))
    base_ring_start = rings * segs
    for j in range(segs):
        faces.append((base_ring_start + j, base_ring_start + ((j + 1) % segs), top_center_idx))

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    for p in mesh.polygons:
        p.use_smooth = True
    return bpy.data.objects.new(name, mesh)


def build_curve(name: str, pts: list[tuple[float, float, float]], radius: float, mat, col):
    cd = bpy.data.curves.new(name=name, type="CURVE")
    cd.dimensions = "3D"
    cd.bevel_depth = radius
    cd.bevel_resolution = 4
    sp = cd.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, pt in enumerate(pts):
        sp.points[i].co = (*pt, 1.0)
    obj = bpy.data.objects.new(name, cd)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def build_ring(name: str, center: tuple, radius: float, thickness: float, mat, col, axis: str = "Z"):
    pts = []
    n = 72
    for i in range(n + 1):
        ang = 2 * math.pi * i / n
        if axis == "Z":
            pts.append((center[0] + radius * math.cos(ang), center[1] + radius * math.sin(ang), center[2]))
        elif axis == "Y":
            pts.append((center[0] + radius * math.cos(ang), center[1], center[2] + radius * math.sin(ang)))
    return build_curve(name, pts, thickness, mat, col)


def build_hud(name: str, title: str, subtitle: str, cam, col, mat_title, mat_sub, window: tuple[int, int]):
    parent_empty = bpy.data.objects.new(f"HUD_{name}", None)
    parent_empty.parent = cam
    parent_empty.location = (-0.90, 0.45, -2.2)
    col.objects.link(parent_empty)

    t_data = bpy.data.curves.new(name=f"TxtTitle_{name}", type="FONT")
    t_data.body = title
    t_data.size = 0.055
    t_data.extrude = 0.0015
    t_obj = bpy.data.objects.new(f"Title_{name}", t_data)
    t_obj.parent = parent_empty
    t_obj.data.materials.append(mat_title)
    col.objects.link(t_obj)

    s_data = bpy.data.curves.new(name=f"TxtSub_{name}", type="FONT")
    s_data.body = subtitle
    s_data.size = 0.031
    s_obj = bpy.data.objects.new(f"Sub_{name}", s_data)
    s_obj.parent = parent_empty
    s_obj.location = (0.0, -0.054, 0.0)
    s_obj.data.materials.append(mat_sub)
    col.objects.link(s_obj)

    animate_scale_window(parent_empty, window[0], window[1], fade=8, total=480)
    return parent_empty


def build_scene() -> None:
    clear_scene()
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 480
    scene.frame_current = 65

    # Deep Nordic twilight / dark cosmic slate sky
    world = bpy.data.worlds.new("World_NordicSlate")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.014, 0.019, 0.032, 1.0)
        bg.inputs["Strength"].default_value = 1.0
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass

    col_cam = make_collection("00_Camera_and_Lights")
    col_stone = make_collection("01_Frogner_Granite_Axis")
    col_dyad = make_collection("02_Shakti_Spirals_and_Wheel")
    col_scan = make_collection("03_Scan_and_Wireframe_Substrate")
    col_poly = make_collection("04_Positive_Polytope_Crystal")
    col_hud = make_collection("05_Camera_HUD")

    # --- Materials ---
    mat_granite, sock_scan_z = make_granite_dissolve_material("Mat_Iddefjord_Granite_Dissolve")
    mat_terrace = make_emission_material("Mat_Axis_Terrace", (0.07, 0.09, 0.13), strength=0.18)
    mat_axis_line = make_emission_material("Mat_Axis_Vector", (0.25, 0.78, 1.0), strength=2.6)
    mat_gold_glow = make_emission_material("Mat_Gold_Shakti", (1.0, 0.68, 0.12), strength=3.2)
    mat_cyan_glow = make_emission_material("Mat_Cyan_Shakti", (0.10, 0.80, 1.0), strength=3.0)
    mat_wire_monolith = make_emission_material("Mat_Wire_Monolith", (0.16, 0.78, 1.0), strength=1.9, alpha=0.68)
    mat_poly_glass = make_polytope_glass_material("Mat_Polytope_Glass")
    mat_poly_edges = make_emission_material("Mat_Polytope_GoldEdges", (1.0, 0.74, 0.18), strength=3.2)
    mat_poly_core = make_emission_material("Mat_Polytope_Core", (0.18, 0.95, 0.72), strength=3.8)
    mat_hud_title = make_emission_material("Mat_HUD_Title", (0.95, 0.97, 1.0), strength=2.2)
    mat_hud_sub = make_emission_material("Mat_HUD_Sub", (0.60, 0.70, 0.82), strength=1.4)

    # Animate Z-height dissolve scan value strictly synchronized with scan_ring.location.z!
    # Sample a shared smoothstep curve every 4 frames so Bezier overshoot is impossible.
    def scan_z_at(frame: int) -> float:
        if frame <= 246:
            return 0.0
        if frame >= 355:
            return 3.6
        t = (frame - 246) / (355 - 246)
        u = 0.5 - 0.5 * math.cos(math.pi * t)
        return lerp(0.0, 3.6, u)

    for f, z_val in [(1, -1.0), (236, -1.0), (242, -0.5)]:
        sock_scan_z.default_value = z_val
        sock_scan_z.keyframe_insert(data_path="default_value", frame=f)
    for f in list(range(246, 355, 4)) + [355]:
        sock_scan_z.default_value = scan_z_at(f)
        sock_scan_z.keyframe_insert(data_path="default_value", frame=f)
    for f, z_val in [(365, 4.2), (480, 4.2)]:
        sock_scan_z.default_value = z_val
        sock_scan_z.keyframe_insert(data_path="default_value", frame=f)

    # --- 1. The 850-Meter Axis, Circular Monolith Steps & Granite Shaft ---
    # Sleek ground axis walkway stretching from y=-9 to y=+9
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 0.0, -0.02))
    ground = bpy.context.active_object
    ground.name = "Frogner_Axis_Ground"
    ground.scale = (2.6, 18.0, 1.0)
    ground.data.materials.append(mat_terrace)
    link_only_to(ground, col_stone)

    # Luminous straight axis rails & subtle cross-ticks emphasizing the 850m vector
    for side in (-1.28, 1.28):
        build_curve(f"Axis_Rail_{side:+.1f}", [(side, -9.0, 0.01), (side, 9.0, 0.01)], 0.016, mat_axis_line, col_stone)
    build_curve("Axis_CenterLine", [(0.0, -9.0, 0.012), (0.0, -1.75, 0.012)], 0.014, mat_gold_glow, col_stone)
    build_curve("Axis_CenterLine_Far", [(0.0, 1.75, 0.012), (0.0, 6.2, 0.012)], 0.014, mat_gold_glow, col_stone)

    # Three circular Iddefjord granite steps of the Monolith Plateau (dissolve with the granite shader!)
    step_specs = [(1.75, 0.14, 0.07), (1.35, 0.14, 0.21), (0.96, 0.14, 0.35)]
    for si, (rad, depth, zc) in enumerate(step_specs):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=rad, depth=depth, location=(0.0, 0.0, zc))
        step = bpy.context.active_object
        step.name = f"Monolith_Plateau_Step_{si}"
        step.data.materials.append(mat_granite)
        link_only_to(step, col_stone)

    # The Towering Monolith Column (sits atop step 3 at z=0.42 -> z=3.32)
    monolith = build_monolith_column("Vigeland_Monolith_Granite", height=2.90, base_r=0.42, top_r=0.24)
    monolith.location = (0.0, 0.0, 0.42)
    monolith.data.materials.append(mat_granite)
    col_stone.objects.link(monolith)

    # Wireframe ghost of the Monolith revealed beneath the dissolving stone in Act 3!
    mono_wire = build_monolith_column("Monolith_Wireframe_Substrate", height=2.90, base_r=0.42, top_r=0.24, rings=20, segs=18)
    mono_wire.location = (0.0, 0.0, 0.42)
    wf = mono_wire.modifiers.new("Wireframe", type="WIREFRAME")
    wf.thickness = 0.012
    wf.use_replace = True
    mono_wire.data.materials.append(mat_wire_monolith)
    col_scan.objects.link(mono_wire)
    animate_scale_window(mono_wire, 250, 368, fade=18, total=480)

    # --- 2. Act 2: Twin Spiraling Shakti Ribbons + Distant Wheel of Life ---
    for idx_s, (phase, mat_s) in enumerate([(0.0, mat_gold_glow), (math.pi, mat_cyan_glow)]):
        s_pts = []
        for k in range(110):
            u = k / 109.0
            z = 0.42 + u * 2.92
            r = lerp(0.68, 0.40, u) + 0.07 * math.sin(3 * math.pi * u)
            ang = phase + u * 5.0 * math.pi
            s_pts.append((r * math.cos(ang), r * math.sin(ang), z))
        ribbon = build_curve(f"Shakti_Spiral_Ribbon_{idx_s}", s_pts, 0.024, mat_s, col_dyad)
        animate_scale_window(ribbon, 145, 355, fade=16, total=480)
        # Slowly spin the ribbons around the invariant Shiva pillar!
        ribbon.rotation_euler = (0.0, 0.0, 0.0)
        ribbon.keyframe_insert(data_path="rotation_euler", frame=135)
        ribbon.rotation_euler = (0.0, 0.0, math.radians(160.0))
        ribbon.keyframe_insert(data_path="rotation_euler", frame=365)

    # Wheel of Life (Livshjulet) at the far terminus of the 850m axis (y = +6.5)
    wheel = build_ring("Wheel_of_Life_Invariant", (0.0, 6.5, 1.35), 0.78, 0.042, mat_gold_glow, col_dyad, axis="Y")
    wheel_inner = build_ring("Wheel_of_Life_Inner", (0.0, 6.5, 1.35), 0.56, 0.018, mat_cyan_glow, col_dyad, axis="Y")
    animate_scale_window(wheel, 1, 355, fade=18, total=480)
    animate_scale_window(wheel_inner, 1, 355, fade=18, total=480)

    # --- 3. Act 3: Glowing Golden Scan Ring Sweeping Up the Monolith ---
    scan_ring = build_ring("Frogner_Scan_Ring", (0.0, 0.0, 0.0), 1.85, 0.025, mat_gold_glow, col_scan, axis="Z")
    animate_scale_window(scan_ring, 248, 352, fade=10, total=480)
    for f in list(range(246, 355, 4)) + [355]:
        scan_ring.location = (0.0, 0.0, scan_z_at(f))
        scan_ring.keyframe_insert(data_path="location", frame=f)

    # --- 4. Act 4: Radiant Faceted Positive Polytope Crystal Emerging! ---
    poly_pivot = bpy.data.objects.new("Positive_Polytope_Pivot", None)
    poly_pivot.location = (0.0, 0.0, 1.95)
    col_poly.objects.link(poly_pivot)

    # Outer faceted icosahedron crystal (glass facets + glowing gold edges!)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.22, location=(0.0, 0.0, 0.0))
    poly_glass = bpy.context.active_object
    poly_glass.name = "Positive_Polytope_Facets"
    poly_glass.parent = poly_pivot
    for p in poly_glass.data.polygons:
        p.use_smooth = False  # Crisp flat polytope facets!
    poly_glass.data.materials.append(mat_poly_glass)
    link_only_to(poly_glass, col_poly)

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.23, location=(0.0, 0.0, 0.0))
    poly_edges = bpy.context.active_object
    poly_edges.name = "Positive_Polytope_Edges"
    poly_edges.parent = poly_pivot
    ewf = poly_edges.modifiers.new("Wireframe", type="WIREFRAME")
    ewf.thickness = 0.028
    ewf.use_replace = True
    poly_edges.data.materials.append(mat_poly_edges)
    link_only_to(poly_edges, col_poly)

    # Dual inner canonical octahedron core (glowing emerald-cyan!)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.58, location=(0.0, 0.0, 0.0))
    poly_core = bpy.context.active_object
    poly_core.name = "Positive_Polytope_DualCore"
    poly_core.parent = poly_pivot
    cwf = poly_core.modifiers.new("Wireframe", type="WIREFRAME")
    cwf.thickness = 0.022
    cwf.use_replace = True
    poly_core.data.materials.append(mat_poly_core)
    link_only_to(poly_core, col_poly)

    # Polytope blossoms cleanly as the granite finishes dissolving (f=340..480) and turns serenely!
    animate_scale_window(poly_pivot, 355, 480, fade=22, total=480)
    poly_pivot.rotation_euler = (math.radians(15), 0.0, 0.0)
    poly_pivot.keyframe_insert(data_path="rotation_euler", frame=335)
    poly_pivot.rotation_euler = (math.radians(32), math.radians(18), math.radians(110))
    poly_pivot.keyframe_insert(data_path="rotation_euler", frame=480)

    # --- 5. Camera Rig (Generous headroom so Monolith crown sits cleanly BELOW the upper-left HUD!) ---
    cam_target = bpy.data.objects.new("Camera_Target", None)
    cam_target.location = (0.0, 0.0, 2.38)
    col_cam.objects.link(cam_target)

    cam_data = bpy.data.cameras.new("Main_Camera")
    cam_data.lens = 40.0
    cam_obj = bpy.data.objects.new("Main_Camera", cam_data)
    track = cam_obj.constraints.new(type="TRACK_TO")
    track.target = cam_target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    col_cam.objects.link(cam_obj)
    scene.camera = cam_obj

    cam_keyframes = [
        (1,   (2.0, -9.8, 2.4)),   # Looking down the 850m axis toward the Monolith & Wheel of Life
        (135, (3.6, -7.8, 2.8)),   # Gliding closer as Shakti spirals ignite
        (245, (5.4, -6.2, 3.2)),   # Wide dramatic angle for the golden Z-height dissolve scan
        (360, (4.4, -5.8, 2.7)),   # Framing the emerging Positive Polytope crystal cleanly
        (480, (1.8, -6.4, 2.5)),   # Majestic closing glide around the crystal
    ]
    for f, loc in cam_keyframes:
        cam_obj.location = loc
        cam_obj.keyframe_insert(data_path="location", frame=f)

    # --- 6. Camera-Locked HUD Labels ---
    hud_specs = [
        ("Act1_Stone", "PROLOGUE: FROGNER PARK, OSLO", "An 850-meter axis of granite, bronze, and symmetry  —  July 9, 2026", (1, 130)),
        ("Act2_Dyad", "THE DYAD: INVARIANT & FLOW", "Still granite pillar (Shiva) wrapped in restless spiraling energy (Parvati)", (142, 236)),
        ("Act3_Lens", "THE FROGNER PARK LENS", "Beneath timeless stone lies invisible labor, energy, and mathematical structure", (248, 346)),
        ("Act4_Polytope", "FROM STONE TO POSITIVE GEOMETRY", "Beneath the noise, the politics, and the passing of years — the geometry holds", (358, 480)),
    ]
    for hname, htitle, hsub, hwin in hud_specs:
        build_hud(hname, htitle, hsub, cam_obj, col_hud, mat_hud_title, mat_hud_sub, hwin)

    # --- 7. Nordic Morning Studio Lighting ---
    def add_light(name, loc, rot_deg, energy, size, color):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        col_cam.objects.link(lo)

    add_light("Nordic_Key", (5.5, -5.0, 7.0), (42, 0, 48), 520, 5.0, (0.86, 0.94, 1.0))
    add_light("Nordic_GoldRim", (-5.5, 4.5, 5.0), (58, 0, -135), 420, 4.0, (1.0, 0.80, 0.48))
    add_light("Soft_CoolFill", (-3.5, -4.5, 2.8), (75, 0, -40), 160, 4.5, (0.55, 0.72, 1.0))

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    print(f"Saved Blender 5.3 Scene 1 -> {BLEND_PATH}")


if __name__ == "__main__":
    build_scene()
