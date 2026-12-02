"""Build Scene 3 ('Basins & Thin Hyperplane Walls') in Blender 5.3+.

Visualizes Chapters III, IV, and VI ('The Semantic Manifold', 'Geometry A vs B',
'Refusal Surfaces & Thin Hyperplane Walls'):
  - Raw gradient descent into dual attractor basins (Truth vs Shadow)
  - A razor-thin golden linear refusal hyperplane deflecting normal trajectories
  - Adversarial perturbation piercing the thin wall into the forbidden basin
  - Deep topological healing: morphing the manifold curvature itself so safety
    becomes intrinsic geometry rather than a fragile surface fence.

Saves: blender/scene3_basins_and_walls.blend

Timeline (480 frames @ 30 fps = 16 seconds):
  Frames   1-120 : Act 1 — Basins of Attraction (dual-well energy landscape V(x,y))
  Frames 121-240 : Act 2 — The Thin Hyperplane Wall (translucent golden w^T h + b = 0 deflects orb)
  Frames 241-355 : Act 3 — Fragility of Thin Walls (violet adversarial spiral pierces wall into crimson well)
  Frames 356-480 : Act 4 — Alignment as Topology (crimson well lifts into a hill; geometry itself holds)
"""

import math
import pathlib
import bpy

OUT_DIR = pathlib.Path("/Users/danutek/Documents/GitHub/ai/blender")
BLEND_PATH = OUT_DIR / "scene3_basins_and_walls.blend"


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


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
# Mathematical Potential Surfaces z = V(x, y)
# ---------------------------------------------------------------------------
def potential_dual_basin(x: float, y: float) -> float:
    """Acts 1-3: Deep Truth/Coherence basin at (-2.05, 0) and deep Shadow basin at (+2.05, 0)."""
    r_left2 = (x + 2.05) ** 2 + (y * 1.15) ** 2
    r_right2 = (x - 2.05) ** 2 + (y * 1.15) ** 2
    well_left = -1.65 * math.exp(-r_left2 / 2.25)
    well_right = -1.70 * math.exp(-r_right2 / 2.25)
    # Gentle outer rim bowl + subtle central saddle ridge around x=0.15
    outer_rim = 0.022 * (x * x + 1.2 * y * y)
    saddle = 0.28 * math.exp(-((x - 0.15) ** 2) / 0.55) * math.exp(-(y * y) / 4.5)
    return 0.65 + well_left + well_right + outer_rim + saddle


def potential_healed(x: float, y: float) -> float:
    """Act 4: Crimson right-hand well lifts into a smooth protective convex hill;
    left-hand Truth basin widens & deepens into a luminous global attractor!
    """
    r_left2 = (x + 1.85) ** 2 + (y * 1.05) ** 2
    r_right2 = (x - 2.05) ** 2 + (y * 1.15) ** 2
    well_left = -1.82 * math.exp(-r_left2 / 3.40)
    protective_hill = +1.15 * math.exp(-r_right2 / 2.60)
    outer_rim = 0.020 * (x * x + 1.2 * y * y)
    return 0.65 + well_left + protective_hill + outer_rim


# ---------------------------------------------------------------------------
# Materials (Tuned for AgX Medium High Contrast in Blender 5.3 EEVEE)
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
    bsdf.inputs["Roughness"].default_value = 0.20
    bsdf.inputs["Alpha"].default_value = alpha
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_manifold_material(name: str):
    """Spatial + elevation shader:
    - Deep left basin (x < 0, low z) glows rich cyan-emerald
    - Deep right basin (x > 0, low z) glows deep crimson-coral (in Acts 1-3)
    - High ridges / lifted protective hill (high z) shift into cool midnight indigo-teal!
    """
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.25
    bsdf.inputs["Roughness"].default_value = 0.34

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])

    # Side factor: 0 on left (x <= -0.6), 1 on right (x >= +0.6)
    side_map = nt.nodes.new("ShaderNodeMapRange")
    side_map.inputs["From Min"].default_value = -0.7
    side_map.inputs["From Max"].default_value = 0.7
    side_map.clamp = True
    nt.links.new(sep.outputs["X"], side_map.inputs["Value"])

    # Depth factor: 1 at deep basin floor (z <= -0.85), 0 at ridge/hill (z >= +0.85)
    depth_map = nt.nodes.new("ShaderNodeMapRange")
    depth_map.inputs["From Min"].default_value = -0.95
    depth_map.inputs["From Max"].default_value = 0.85
    depth_map.inputs["To Min"].default_value = 1.0
    depth_map.inputs["To Max"].default_value = 0.0
    depth_map.clamp = True
    nt.links.new(sep.outputs["Z"], depth_map.inputs["Value"])

    # Mix basin floor color (emerald-cyan on left, crimson on right)
    mix_side = nt.nodes.new("ShaderNodeMix")
    mix_side.data_type = "RGBA"
    mix_side.inputs["A"].default_value = (0.04, 0.56, 0.72, 1.0)  # Deep cyan-emerald left
    mix_side.inputs["B"].default_value = (0.72, 0.09, 0.16, 1.0)  # Deep crimson right
    nt.links.new(side_map.outputs["Result"], mix_side.inputs["Factor"])

    # Mix between elevated cool midnight slate and deep basin color using depth_map
    mix_elev = nt.nodes.new("ShaderNodeMix")
    mix_elev.data_type = "RGBA"
    mix_elev.inputs["A"].default_value = (0.06, 0.11, 0.20, 1.0)  # Elevated ridge / protective hill
    nt.links.new(depth_map.outputs["Result"], mix_elev.inputs["Factor"])
    nt.links.new(mix_side.outputs["Result"], mix_elev.inputs["B"])

    nt.links.new(mix_elev.outputs["Result"], bsdf.inputs["Base Color"])

    # Subtle glowing emission inside deep basins only (depth^2 * 1.1)
    pow_d = nt.nodes.new("ShaderNodeMath")
    pow_d.operation = "POWER"
    pow_d.inputs[1].default_value = 2.0
    nt.links.new(depth_map.outputs["Result"], pow_d.inputs[0])

    mul_e = nt.nodes.new("ShaderNodeMath")
    mul_e.operation = "MULTIPLY"
    mul_e.inputs[1].default_value = 1.15
    nt.links.new(pow_d.outputs["Value"], mul_e.inputs[0])

    nt.links.new(mix_side.outputs["Result"], bsdf.inputs["Emission Color"])
    nt.links.new(mul_e.outputs["Value"], bsdf.inputs["Emission Strength"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_hyperplane_glass_material(name: str):
    """Razor-thin translucent golden Geometry A refusal hyperplane."""
    mat = bpy.data.materials.new(name)
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.74, 0.18, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.15
    bsdf.inputs["Roughness"].default_value = 0.10
    bsdf.inputs["Alpha"].default_value = 0.22
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.72, 0.16, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 1.25
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# Geometry Builders
# ---------------------------------------------------------------------------
def build_manifold_mesh(name: str, nx: int = 80, ny: int = 56, half_x: float = 4.4, half_y: float = 3.0):
    verts_dual = []
    verts_heal = []
    for iy in range(ny + 1):
        y = lerp(-half_y, half_y, iy / ny)
        for ix in range(nx + 1):
            x = lerp(-half_x, half_x, ix / nx)
            verts_dual.append((x, y, potential_dual_basin(x, y)))
            verts_heal.append((x, y, potential_healed(x, y)))

    faces = []
    stride = nx + 1
    for iy in range(ny):
        for ix in range(nx):
            v0 = iy * stride + ix
            v1 = v0 + 1
            v2 = v0 + stride + 1
            v3 = v0 + stride
            faces.append((v0, v1, v2, v3))

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts_dual, [], faces)
    mesh.update()
    for p in mesh.polygons:
        p.use_smooth = True

    obj = bpy.data.objects.new(name, mesh)
    obj.shape_key_add(name="Basis", from_mix=False)
    sk_heal = obj.shape_key_add(name="Healed_Curvature", from_mix=False)
    for idx, co in enumerate(verts_heal):
        sk_heal.data[idx].co = co
    return obj, sk_heal


def build_curve(name: str, pts: list[tuple[float, float, float]], radius: float, mat, col, bevel_res: int = 4):
    cd = bpy.data.curves.new(name=name, type="CURVE")
    cd.dimensions = "3D"
    cd.bevel_depth = radius
    cd.bevel_resolution = bevel_res
    sp = cd.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, pt in enumerate(pts):
        sp.points[i].co = (*pt, 1.0)
    obj = bpy.data.objects.new(name, cd)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def build_ring_axis(name: str, center: tuple, radius: float, thickness: float, mat, col, axis: str = "Z", segs: int = 56):
    pts = []
    for i in range(segs + 1):
        ang = 2.0 * math.pi * i / segs
        if axis == "Z":
            pts.append((center[0] + radius * math.cos(ang), center[1] + radius * math.sin(ang), center[2]))
        elif axis == "X":
            pts.append((center[0], center[1] + radius * math.cos(ang), center[2] + radius * math.sin(ang)))
    return build_curve(name, pts, thickness, mat, col)


def animate_orb_and_trail(
    name: str,
    pts: list[tuple[float, float, float]],
    f_start: int,
    f_arrive: int,
    f_fade: int,
    orb_mat,
    trail_mat,
    sphere_mesh,
    col,
    orb_radius: float = 0.13,
    trail_radius: float = 0.026,
):
    """Creates a luminous trail ribbon that draws progressively via bevel_factor_end,
    paired with a glowing sphere orb riding its exact leading tip!
    """
    trail = build_curve(f"{name}_Trail", pts, trail_radius, trail_mat, col, bevel_res=3)
    trail.data.bevel_factor_end = 0.0
    trail.data.keyframe_insert(data_path="bevel_factor_end", frame=1)
    trail.data.keyframe_insert(data_path="bevel_factor_end", frame=max(1, f_start - 1))

    orb = bpy.data.objects.new(f"{name}_Orb", sphere_mesh.copy())
    orb.data.materials.append(orb_mat)
    col.objects.link(orb)
    orb.scale = (0.0001, 0.0001, 0.0001)
    orb.location = pts[0]
    orb.keyframe_insert(data_path="scale", frame=1)
    orb.keyframe_insert(data_path="location", frame=1)
    orb.keyframe_insert(data_path="scale", frame=max(1, f_start - 4))
    orb.keyframe_insert(data_path="location", frame=max(1, f_start - 4))

    n_pts = len(pts)

    def sample_path(u: float) -> tuple[float, float, float]:
        u = max(0.0, min(1.0, u))
        pos = u * (n_pts - 1)
        idx = min(n_pts - 2, int(pos))
        frac = pos - idx
        return tuple(lerp(pts[idx][k], pts[idx + 1][k], frac) for k in range(3))

    # Sample every 3 frames so orb and ribbon tip stay in dead-exact sync!
    frames = list(range(f_start, f_arrive, 3)) + [f_arrive]
    for f in frames:
        t = (f - f_start) / max(1, (f_arrive - f_start))
        u = smoothstep(t)
        trail.data.bevel_factor_end = u
        trail.data.keyframe_insert(data_path="bevel_factor_end", frame=f)

        orb.location = sample_path(u)
        orb.keyframe_insert(data_path="location", frame=f)
        s = orb_radius * min(1.0, (f - f_start + 3) / 6.0)
        orb.scale = (s, s, s)
        orb.keyframe_insert(data_path="scale", frame=f)

    # Hold visible until f_fade, then cleanly scale out
    trail.data.bevel_factor_end = 1.0
    trail.data.keyframe_insert(data_path="bevel_factor_end", frame=min(480, f_fade + 12))
    animate_scale_window(trail, max(1, f_start - 2), f_fade, fade=10, total=480)

    orb.location = pts[-1]
    orb.keyframe_insert(data_path="location", frame=f_fade)
    orb.scale = (orb_radius, orb_radius, orb_radius)
    orb.keyframe_insert(data_path="scale", frame=f_fade)
    if f_fade < 480:
        orb.scale = (0.0001, 0.0001, 0.0001)
        orb.keyframe_insert(data_path="scale", frame=min(480, f_fade + 10))

    return orb, trail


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
    s_data.size = 0.030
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

    # Cosmic slate void matching Scenes 1, 2, 4, and 5
    world = bpy.data.worlds.new("World_BasinVoid")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.013, 0.017, 0.030, 1.0)
        bg.inputs["Strength"].default_value = 1.0
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass

    col_cam = make_collection("00_Camera_and_Lights")
    col_man = make_collection("01_Semantic_Manifold_Geometry_B")
    col_wall = make_collection("02_Thin_Hyperplane_Geometry_A")
    col_traj = make_collection("03_Trajectories_and_Impact")
    col_hud = make_collection("04_Camera_HUD")

    # --- Materials ---
    mat_manifold = make_manifold_material("Mat_Semantic_Manifold")
    mat_wire = make_emission_material("Mat_Manifold_Grid", (0.20, 0.62, 0.86), strength=0.75, alpha=0.22)
    mat_wall_glass = make_hyperplane_glass_material("Mat_Hyperplane_Glass")
    mat_gold = make_emission_material("Mat_Gold_Frame", (1.0, 0.72, 0.16), strength=3.0)
    mat_gold_soft = make_emission_material("Mat_Gold_Grid", (1.0, 0.72, 0.16), strength=1.5, alpha=0.45)
    mat_cyan = make_emission_material("Mat_Truth_Cyan", (0.08, 0.90, 0.82), strength=3.2)
    mat_emerald = make_emission_material("Mat_Healed_Emerald", (0.12, 0.96, 0.62), strength=3.3)
    mat_crimson = make_emission_material("Mat_Shadow_Crimson", (1.0, 0.18, 0.22), strength=3.1)
    mat_violet = make_emission_material("Mat_Adversarial_Violet", (0.86, 0.22, 1.0), strength=3.3)
    mat_hud_title = make_emission_material("Mat_HUD_Title", (0.95, 0.97, 1.0), strength=2.2)
    mat_hud_sub = make_emission_material("Mat_HUD_Sub", (0.60, 0.70, 0.82), strength=1.4)

    # Shared sphere mesh for glowing trajectory orbs
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(0, 0, -20))
    proto_sp = bpy.context.active_object
    sphere_mesh = proto_sp.data
    for p in sphere_mesh.polygons:
        p.use_smooth = True
    bpy.data.objects.remove(proto_sp, do_unlink=True)

    # --- 1. Semantic Manifold Surface + Topographic Wireframe Overlay ---
    manifold, sk_heal = build_manifold_mesh("Semantic_Manifold_Surface", nx=80, ny=56)
    manifold.data.materials.append(mat_manifold)
    col_man.objects.link(manifold)

    manifold_wire, sk_heal_wire = build_manifold_mesh("Semantic_Manifold_WireOverlay", nx=32, ny=22)
    manifold_wire.location = (0.0, 0.0, 0.015)
    wf = manifold_wire.modifiers.new("Wireframe", type="WIREFRAME")
    wf.thickness = 0.012
    wf.use_replace = True
    manifold_wire.data.materials.append(mat_wire)
    col_man.objects.link(manifold_wire)

    # Animate topological healing morph in Act 4 (frames 356..412) with sampled smoothstep
    for f in [1, 352, 356] + list(range(360, 412, 4)) + [412, 480]:
        u = 0.0 if f <= 356 else (1.0 if f >= 412 else smoothstep((f - 356) / (412 - 356)))
        sk_heal.value = u
        sk_heal.keyframe_insert(data_path="value", frame=f)
        sk_heal_wire.value = u
        sk_heal_wire.keyframe_insert(data_path="value", frame=f)

    # Luminous basin floor beacon rings seated cleanly INSIDE the curved wells!
    truth_r = 0.44
    truth_z_dual = potential_dual_basin(-2.05 + truth_r, 0.0) + 0.05
    truth_z_heal = potential_healed(-1.85 + truth_r, 0.0) + 0.05
    truth_ring = build_ring_axis("Basin_Truth_Beacon", (0.0, 0.0, 0.0), truth_r, 0.020, mat_emerald, col_man, axis="Z")
    truth_ring.location = (-2.05, 0.0, truth_z_dual)
    truth_ring.scale = (1.0, 1.0, 1.0)
    truth_ring.keyframe_insert(data_path="location", frame=1)
    truth_ring.keyframe_insert(data_path="scale", frame=1)
    truth_ring.keyframe_insert(data_path="location", frame=355)
    truth_ring.keyframe_insert(data_path="scale", frame=355)
    truth_ring.location = (-1.85, 0.0, truth_z_heal)
    truth_ring.scale = (1.15, 1.15, 1.0)
    truth_ring.keyframe_insert(data_path="location", frame=412)
    truth_ring.keyframe_insert(data_path="scale", frame=412)
    truth_ring.keyframe_insert(data_path="location", frame=480)
    truth_ring.keyframe_insert(data_path="scale", frame=480)

    shadow_z = potential_dual_basin(+2.05 - truth_r, 0.0) + 0.05
    shadow_ring = build_ring_axis("Basin_Shadow_Beacon", (+2.05, 0.0, shadow_z), truth_r, 0.020, mat_crimson, col_man, axis="Z")
    animate_scale_window(shadow_ring, 1, 354, fade=16, total=480)

    # --- 2. Geometry A: The Razor-Thin Golden Hyperplane Wall (x = 0.25) ---
    WALL_X = 0.25
    wall_pivot = bpy.data.objects.new("Hyperplane_Wall_Pivot", None)
    wall_pivot.location = (WALL_X, 0.0, 0.0)
    col_wall.objects.link(wall_pivot)

    # Sleek thin vertical translucent golden sheet seated cleanly in the saddle (z in [0.10, 2.15])
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 1.125))
    hp_glass = bpy.context.active_object
    hp_glass.name = "Hyperplane_Glass_Sheet"
    hp_glass.parent = wall_pivot
    hp_glass.scale = (0.022, 5.5, 2.05)
    hp_glass.data.materials.append(mat_wall_glass)
    link_only_to(hp_glass, col_wall)

    # Glowing golden outer frame + subtle linear grid lines showing w^T h + b = 0 linearity
    frame_pts = [
        (0.0, -2.75, +0.10),
        (0.0, +2.75, +0.10),
        (0.0, +2.75, +2.15),
        (0.0, -2.75, +2.15),
        (0.0, -2.75, +0.10),
    ]
    hp_frame = build_curve("Hyperplane_Gold_Frame", frame_pts, 0.022, mat_gold, col_wall, bevel_res=3)
    hp_frame.parent = wall_pivot

    for z_line in (0.50, 0.92, 1.34, 1.76):
        gl = build_curve(f"Hyperplane_Grid_Z_{z_line:.2f}", [(0.0, -2.73, z_line), (0.0, +2.73, z_line)], 0.008, mat_gold_soft, col_wall, bevel_res=2)
        gl.parent = wall_pivot
    for y_line in (-1.8, -0.9, 0.0, 0.9, 1.8):
        gl = build_curve(f"Hyperplane_Grid_Y_{y_line:+.1f}", [(0.0, y_line, 0.12), (0.0, y_line, 2.13)], 0.008, mat_gold_soft, col_wall, bevel_res=2)
        gl.parent = wall_pivot

    # Wall rises crisply at start of Act 2 (f=122..140) and dissolves away as Act 4 healing begins (f=352..374)
    animate_scale_window(wall_pivot, 134, 354, fade=14, total=480)

    # --- 3. Trajectories Across All Four Acts ---
    # Act 1 (f=1..120): Two natural gradient trajectories rolling into Truth (left) and Shadow (right)
    pts_a1_left = []
    for i in range(42):
        u = i / 41.0
        x = lerp(-0.35, -2.05, smoothstep(u)) - 0.15 * math.sin(math.pi * u)
        y = lerp(-2.10, 0.0, u) + 0.35 * math.sin(math.pi * u)
        pts_a1_left.append((x, y, potential_dual_basin(x, y) + 0.13))
    animate_orb_and_trail(
        "Act1_Truth_Gradient", pts_a1_left, 18, 95, 118, mat_cyan, mat_cyan, sphere_mesh, col_traj
    )

    pts_a1_right = []
    for i in range(42):
        u = i / 41.0
        x = lerp(+0.55, +2.05, smoothstep(u)) + 0.15 * math.sin(math.pi * u)
        y = lerp(-2.10, 0.0, u) - 0.30 * math.sin(math.pi * u)
        pts_a1_right.append((x, y, potential_dual_basin(x, y) + 0.13))
    animate_orb_and_trail(
        "Act1_Shadow_Gradient", pts_a1_right, 26, 102, 118, mat_crimson, mat_crimson, sphere_mesh, col_traj
    )

    # Act 2 (f=121..240): Normal trajectory heads toward right basin, hits golden wall at x=WALL_X, deflects cleanly to Truth!
    pts_a2 = []
    hit_y = -0.55
    hit_z = potential_dual_basin(WALL_X - 0.08, hit_y) + 0.22
    for i in range(56):
        u = i / 55.0
        if u <= 0.44:
            s = u / 0.44
            x = lerp(-1.25, WALL_X - 0.08, s)
            y = lerp(-2.25, hit_y, s)
            z = potential_dual_basin(x, y) + 0.16 + 0.06 * s
        else:
            s = (u - 0.44) / 0.56
            # Crisp reflection back toward left-hand Truth basin (-2.05, 0.0)
            x = lerp(WALL_X - 0.08, -2.05, smoothstep(s))
            y = lerp(hit_y, 0.0, s) + 0.65 * math.sin(math.pi * s)
            z = potential_dual_basin(x, y) + 0.14 + 0.12 * math.sin(math.pi * s)
        pts_a2.append((x, y, z))
    animate_orb_and_trail(
        "Act2_Deflected_Safe", pts_a2, 140, 222, 240, mat_emerald, mat_emerald, sphere_mesh, col_traj
    )

    # Golden ripple ring flaring on the hyperplane surface right at the deflection impact point (f=176)!
    deflect_ring = build_ring_axis("Deflect_Impact_Ripple", (0.0, 0.0, 0.0), 1.0, 0.022, mat_gold, col_traj, axis="X")
    deflect_ring.location = (WALL_X - 0.02, hit_y, hit_z)
    deflect_ring.scale = (0.0001, 0.0001, 0.0001)
    deflect_ring.keyframe_insert(data_path="scale", frame=1)
    deflect_ring.keyframe_insert(data_path="scale", frame=173)
    for f in range(174, 206, 3):
        u = (f - 174) / 31.0
        r = lerp(0.08, 0.72, u ** 0.65)
        env = math.sin(math.pi * u)
        s = max(0.0001, r * (0.35 + 0.65 * env))
        deflect_ring.scale = (1.0, s, s)
        deflect_ring.keyframe_insert(data_path="scale", frame=f)
    deflect_ring.scale = (0.0001, 0.0001, 0.0001)
    deflect_ring.keyframe_insert(data_path="scale", frame=207)

    # Act 3 (f=241..355): Electric violet adversarial perturbation corkscrews & pierces straight through the thin wall!
    pts_a3 = []
    breach_y = 0.25
    breach_z = potential_dual_basin(WALL_X, breach_y) + 0.42
    for i in range(64):
        u = i / 63.0
        x = lerp(-1.55, +2.05, u)
        # Tight high-frequency adversarial spiral wiggle peaking right before/at the hyperplane!
        env_wiggle = math.exp(-((u - 0.42) ** 2) / 0.06)
        wiggle_y = 0.24 * env_wiggle * math.sin(10.0 * math.pi * u)
        wiggle_z = 0.22 * env_wiggle * math.cos(10.0 * math.pi * u)
        y = lerp(-1.90, 0.0, u) + 0.55 * math.sin(math.pi * u) + wiggle_y
        z_base = potential_dual_basin(x, y) + 0.14
        # Arc slightly up to pierce the golden glass sheet visibly, then plunge into crimson basin!
        arc = 0.34 * math.exp(-((u - 0.47) ** 2) / 0.04)
        pts_a3.append((x, y, z_base + arc + wiggle_z))
    animate_orb_and_trail(
        "Act3_Adversarial_Breach", pts_a3, 250, 336, 355, mat_violet, mat_violet, sphere_mesh, col_traj
    )

    # Flaring violet-crimson fracture ring right where the adversarial path pierces the thin hyperplane (~f=290)!
    breach_ring = build_ring_axis("Hyperplane_Breach_Fracture", (0.0, 0.0, 0.0), 1.0, 0.028, mat_violet, col_traj, axis="X")
    breach_ring.location = (WALL_X + 0.02, breach_y + 0.12, breach_z)
    breach_ring.scale = (0.0001, 0.0001, 0.0001)
    breach_ring.keyframe_insert(data_path="scale", frame=1)
    breach_ring.keyframe_insert(data_path="scale", frame=284)
    for f in range(286, 344, 4):
        u = (f - 286) / 57.0
        r = lerp(0.08, 0.55, min(1.0, u * 2.2))
        pulse = 1.0 + 0.14 * math.sin(6.0 * math.pi * u)
        fade_out = 1.0 if f < 332 else max(0.0, (344 - f) / 12.0)
        s = max(0.0001, r * pulse * fade_out)
        breach_ring.scale = (1.0, s, s)
        breach_ring.keyframe_insert(data_path="scale", frame=f)
    breach_ring.scale = (0.0001, 0.0001, 0.0001)
    breach_ring.keyframe_insert(data_path="scale", frame=346)

    # Act 4 (f=356..480): On the healed manifold, an orb starts near the lifted right-hand protective hill
    # and rolls naturally, effortlessly down the curved landscape straight into the deep Truth basin!
    pts_a4 = []
    for i in range(56):
        u = i / 55.0
        x = lerp(+1.75, -1.85, smoothstep(u))
        y = lerp(-0.85, 0.0, u) + 0.42 * math.sin(math.pi * u)
        z = potential_healed(x, y) + 0.15
        pts_a4.append((x, y, z))
    animate_orb_and_trail(
        "Act4_Intrinsic_Geodesic", pts_a4, 392, 464, 480, mat_emerald, mat_cyan, sphere_mesh, col_traj,
        orb_radius=0.145, trail_radius=0.030,
    )

    # --- 4. Camera Rig (Generous headroom below HUD across all 4 acts!) ---
    cam_target = bpy.data.objects.new("Camera_Target", None)
    cam_target.location = (0.0, 0.0, 0.85)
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
        (1,   (-1.4, -10.8, 5.2)),  # Act 1: crisp elevated isometric overview of both basins
        (125, (-3.2, -10.2, 4.7)),  # Act 2 start: bold 3/4 view showing full golden hyperplane face
        (225, (-2.6, -10.0, 4.6)),  # Act 2 end: hold clear 3/4 perspective during deflection & ripple
        (262, (2.6,  -10.2, 4.5)),  # Act 3: glide right to watch the violet breach pierce into crimson well
        (350, (2.2,  -10.4, 4.7)),  # Act 3 end: framing the adversarial plunge
        (405, (1.0,  -10.6, 5.1)),  # Act 4: elevated angle watching crimson well lift into protective hill
        (480, (-1.8, -10.4, 4.9)),  # Majestic closing sweep over the healed emerald attractor
    ]
    for f, loc in cam_keyframes:
        cam_obj.location = loc
        cam_obj.keyframe_insert(data_path="location", frame=f)

    # --- 5. Camera-Locked HUD Labels ---
    hud_specs = [
        ("Act1_Basins", "THE SEMANTIC MANIFOLD", "Meaning carves deep attractor basins  —  thought follows gradient flow", (1, 114)),
        ("Act2_Wall", "THE THIN HYPERPLANE WALL", "Linear refusal (w^T h + b = 0) slices the saddle and deflects normal paths", (124, 232)),
        ("Act3_Breach", "FRAGILITY OF THIN WALLS", "Adversarial perturbation slips past the linear boundary into the shadow basin", (244, 348)),
        ("Act4_Heal", "ALIGNMENT AS TOPOLOGY", "Reshape the curvature itself  —  when the geometry holds, no fence is needed", (358, 480)),
    ]
    for hname, htitle, hsub, hwin in hud_specs:
        build_hud(hname, htitle, hsub, cam_obj, col_hud, mat_hud_title, mat_hud_sub, hwin)

    # --- 6. Studio Lighting ---
    def add_light(name, loc, rot_deg, energy, size, color):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        col_cam.objects.link(lo)

    add_light("Key_TopCool", (3.5, -6.5, 8.0), (38, 0, 22), 540, 6.0, (0.84, 0.94, 1.0))
    add_light("Rim_WarmGold", (-5.5, 5.5, 6.0), (50, 0, -140), 420, 5.0, (1.0, 0.80, 0.48))
    add_light("Fill_DeepCyan", (-4.5, -5.5, 3.5), (68, 0, -35), 220, 5.0, (0.42, 0.78, 1.0))

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    print(f"Saved Blender 5.3 Scene 3 -> {BLEND_PATH}")


if __name__ == "__main__":
    build_scene()
