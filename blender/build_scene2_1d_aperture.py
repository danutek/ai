"""Build Scene 2 ('The 1D Aperture') in Blender 5.3+.

Visualizes Chapter IX ('Beyond the 1D Aperture') and Fredric Jameson's
'Prison-House of Language': high-dimensional simultaneous meaning in R^d
collapsing through a narrow sequential token channel (V*), causing lossy
reconstruction — before the aperture dilates wide open into direct
parallel high-dimensional contact between two minds.

Saves: blender/scene2_1d_aperture.blend

Timeline (480 frames @ 30 fps = 16 seconds):
  Frames   1-115 : Act 1 — The High-Dimensional Fullness (Mind A's parallel R^d cloud)
  Frames 116-245 : Act 2 — The 1D Aperture (funnels compress thought into discrete V* token beads + lossy sparks)
  Frames 246-350 : Act 3 — Reconstruction Under Loss (Mind B tries to re-inflate flat tokens into geometry)
  Frames 351-480 : Act 4 — Beyond the 1D Aperture (aperture dilates into a 384D portal; 24 parallel ribbons sync Mind A & B)
"""

import math
import pathlib
import random
import bpy

OUT_DIR = pathlib.Path("/Users/danutek/Documents/GitHub/ai/blender")
BLEND_PATH = OUT_DIR / "scene2_1d_aperture.blend"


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
    bsdf.inputs["Roughness"].default_value = 0.22
    bsdf.inputs["Alpha"].default_value = alpha
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_animatable_emission_material(name: str, color: tuple, initial_strength: float = 2.0):
    """Emission material returning (mat, emission_strength_socket, color_socket) for keyframing."""
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Strength"].default_value = initial_strength
    bsdf.inputs["Roughness"].default_value = 0.25
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat, bsdf.inputs["Emission Strength"], bsdf.inputs["Emission Color"]


def make_obsidian_wall_material(name: str):
    """Dark brushed architectural obsidian-slate slab with subtle metallic sheen."""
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
    bsdf.inputs["Base Color"].default_value = (0.045, 0.058, 0.088, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.45
    bsdf.inputs["Roughness"].default_value = 0.34
    bsdf.inputs["Alpha"].default_value = 0.94

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 14.0
    noise.inputs["Detail"].default_value = 6.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.02

    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat, bsdf.inputs["Alpha"]


# ---------------------------------------------------------------------------
# Geometry Builders
# ---------------------------------------------------------------------------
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


def build_ring_x(name: str, center: tuple, radius: float, thickness: float, mat, col, segs: int = 72):
    """Circle lying in the YZ plane (normal along +X), centered at `center`."""
    pts = []
    for i in range(segs + 1):
        ang = 2.0 * math.pi * i / segs
        pts.append((center[0], center[1] + radius * math.cos(ang), center[2] + radius * math.sin(ang)))
    return build_curve(name, pts, thickness, mat, col)


def build_aperture_wall(name: str, center_z: float = 1.65, half_w: float = 2.35, half_h: float = 2.15,
                        r_closed: float = 0.25, r_open: float = 1.88, thickness: float = 0.10, segs: int = 64):
    """3D rectangular slab in YZ plane at x=0 with a clean circular cutout and a Shape Key
    that smoothly dilates the circular aperture from r_closed (1D pinhole) to r_open (wide portal).
    """
    hx = thickness * 0.5

    def make_verts(inner_r: float):
        vs = []
        # 4 rings of `segs` vertices:
        # 0: front inner (+hx), 1: front outer (+hx), 2: back inner (-hx), 3: back outer (-hx)
        for sign_x in (+hx, -hx):
            # Inner circle ring
            for j in range(segs):
                ang = 2.0 * math.pi * j / segs
                vs.append((sign_x, inner_r * math.cos(ang), center_z + inner_r * math.sin(ang)))
            # Outer rectangle ring projected radially along the same angle
            for j in range(segs):
                ang = 2.0 * math.pi * j / segs
                ca, sa = math.cos(ang), math.sin(ang)
                scale_y = half_w / max(abs(ca), 1e-6)
                scale_z = half_h / max(abs(sa), 1e-6)
                s = min(scale_y, scale_z)
                vs.append((sign_x, s * ca, center_z + s * sa))
        return vs

    verts_closed = make_verts(r_closed)
    verts_open = make_verts(r_open)

    faces = []
    for j in range(segs):
        jn = (j + 1) % segs
        fi0, fi1 = j, jn
        fo0, fo1 = segs + j, segs + jn
        bi0, bi1 = 2 * segs + j, 2 * segs + jn
        bo0, bo1 = 3 * segs + j, 3 * segs + jn
        # Front face (+X normal): inner -> outer -> outer_next -> inner_next
        faces.append((fi0, fo0, fo1, fi1))
        # Back face (-X normal): reversed winding
        faces.append((bi0, bi1, bo1, bo0))
        # Inner aperture bevel wall (inward normal toward hole center)
        faces.append((fi0, fi1, bi1, bi0))
        # Outer rim wall (outward normal)
        faces.append((fo0, bo0, bo1, fo1))

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts_closed, [], faces)
    mesh.update()
    for p in mesh.polygons:
        p.use_smooth = False

    obj = bpy.data.objects.new(name, mesh)
    sk_basis = obj.shape_key_add(name="Basis", from_mix=False)
    sk_open = obj.shape_key_add(name="Open_Portal", from_mix=False)
    for idx, co in enumerate(verts_open):
        sk_open.data[idx].co = co
    return obj, sk_open


def generate_fibonacci_cloud(n: int, radius: float, seed: int = 42) -> list[tuple[float, float, float]]:
    """Deterministic multi-shell 3D constellation representing a high-dimensional manifold slice."""
    rng = random.Random(seed)
    golden = (1.0 + math.sqrt(5.0)) / 2.0
    pts = []
    for i in range(n):
        t = (i + 0.5) / n
        phi = math.acos(1.0 - 2.0 * t)
        theta = 2.0 * math.pi * i / golden
        # Two shells (inner core + outer halo) for lush 3D depth
        shell = 0.52 if (i % 3 == 0) else 1.0
        r = radius * shell * (0.86 + 0.24 * rng.random())
        x = r * math.sin(phi) * math.cos(theta)
        y = r * math.sin(phi) * math.sin(theta)
        z = r * math.cos(phi)
        pts.append((x, y, z))
    return pts


def build_wire_edges_mesh(name: str, pts: list[tuple[float, float, float]], pairs: list[tuple[int, int]],
                          thickness: float, mat, col):
    """Single lightweight curve object containing all constellation edges as spline segments."""
    cd = bpy.data.curves.new(name=name, type="CURVE")
    cd.dimensions = "3D"
    cd.bevel_depth = thickness
    cd.bevel_resolution = 2
    for i, j in pairs:
        sp = cd.splines.new("POLY")
        sp.points.add(1)
        sp.points[0].co = (*pts[i], 1.0)
        sp.points[1].co = (*pts[j], 1.0)
    obj = bpy.data.objects.new(name, cd)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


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


def bezier_point(p0, p1, p2, p3, t: float) -> tuple[float, float, float]:
    u = 1.0 - t
    return tuple(
        (u ** 3) * p0[k] + 3 * (u ** 2) * t * p1[k] + 3 * u * (t ** 2) * p2[k] + (t ** 3) * p3[k]
        for k in range(3)
    )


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
    scene.frame_current = 60

    # Deep cosmic navy-slate void matching Scenes 1, 4, and 5
    world = bpy.data.worlds.new("World_ApertureVoid")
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
    col_mind_a = make_collection("01_Mind_A_Latent_Manifold")
    col_wall = make_collection("02_1D_Aperture_Wall_and_Iris")
    col_stream = make_collection("03_1D_Token_Stream_and_Loss")
    col_mind_b = make_collection("04_Mind_B_Reconstructed_Manifold")
    col_portal = make_collection("05_384D_Direct_Contact_Bridge")
    col_hud = make_collection("06_Camera_HUD")

    # --- Materials ---
    mat_cyan = make_emission_material("Mat_Node_Cyan", (0.08, 0.78, 1.0), strength=3.0)
    mat_emerald = make_emission_material("Mat_Node_Emerald", (0.10, 0.92, 0.65), strength=3.0)
    mat_violet = make_emission_material("Mat_Node_Violet", (0.64, 0.34, 1.0), strength=2.8)
    mat_gold = make_emission_material("Mat_Gold_Iris", (1.0, 0.70, 0.14), strength=3.2)
    mat_coral = make_emission_material("Mat_Loss_Coral", (1.0, 0.28, 0.24), strength=3.0)
    mat_token = make_emission_material("Mat_Discrete_Token", (1.0, 0.80, 0.36), strength=3.1)
    mat_edge_a = make_emission_material("Mat_Edge_MindA", (0.14, 0.66, 0.95), strength=1.5, alpha=0.58)
    mat_funnel = make_emission_material("Mat_Funnel_Stream", (0.20, 0.78, 1.0), strength=2.2, alpha=0.62)
    mat_token_rail = make_emission_material("Mat_Token_Rail", (1.0, 0.70, 0.22), strength=1.8, alpha=0.65)
    mat_floor = make_emission_material("Mat_Subtle_Grid", (0.08, 0.15, 0.24), strength=0.75, alpha=0.35)
    mat_wall, sock_wall_alpha = make_obsidian_wall_material("Mat_Obsidian_Aperture_Wall")

    # Mind B animatable materials (dim/lossy coral-slate in Acts 1-3 -> radiant cyan/emerald/gold in Act 4!)
    mat_b_node, sock_b_str, sock_b_col = make_animatable_emission_material("Mat_MindB_Nodes", (0.30, 0.38, 0.52), 0.7)
    mat_b_edge, sock_be_str, sock_be_col = make_animatable_emission_material("Mat_MindB_Edges", (0.25, 0.32, 0.46), 0.35)

    # Bridge ribbon palette (rich luminous 384D direct contact!)
    ribbon_mats = [
        make_emission_material("Mat_Bridge_Cyan", (0.08, 0.80, 1.0), strength=2.7, alpha=0.82),
        make_emission_material("Mat_Bridge_Emerald", (0.10, 0.94, 0.66), strength=2.7, alpha=0.82),
        make_emission_material("Mat_Bridge_Gold", (1.0, 0.72, 0.16), strength=2.7, alpha=0.82),
        make_emission_material("Mat_Bridge_Violet", (0.68, 0.36, 1.0), strength=2.6, alpha=0.80),
    ]

    mat_hud_title = make_emission_material("Mat_HUD_Title", (0.95, 0.97, 1.0), strength=2.2)
    mat_hud_sub = make_emission_material("Mat_HUD_Sub", (0.60, 0.70, 0.82), strength=1.4)

    # --- Geometry Constants ---
    CENTER_Z = 1.55
    MIND_X = 3.45
    CLOUD_R = 1.38
    R_CLOSED = 0.24
    R_OPEN = 1.68

    # Subtle reference floor lines far below clouds so spatial depth reads clearly
    for y_val in (-2.2, 0.0, 2.2):
        build_curve(f"Floor_Line_X_{y_val:+.1f}", [(-6.2, y_val, -0.35), (6.2, y_val, -0.35)], 0.008, mat_floor, col_wall, bevel_res=2)
    for x_val in (-MIND_X, 0.0, MIND_X):
        build_curve(f"Floor_Line_Y_{x_val:+.1f}", [(x_val, -2.6, -0.35), (x_val, 2.6, -0.35)], 0.008, mat_floor, col_wall, bevel_res=2)

    # Shared constellation coordinates so Mind A and Mind B share the SAME underlying topology!
    n_nodes = 40
    cloud_pts = generate_fibonacci_cloud(n_nodes, CLOUD_R, seed=42)
    # Build clean nearest-neighbor geodesic pairs
    pairs = []
    for i in range(n_nodes):
        dists = []
        for j in range(n_nodes):
            if i == j:
                continue
            d = math.dist(cloud_pts[i], cloud_pts[j])
            dists.append((d, j))
        dists.sort()
        for _, j in dists[:3]:
            a, b = min(i, j), max(i, j)
            if (a, b) not in pairs:
                pairs.append((a, b))

    # --- 1. Mind A: Radiant High-Dimensional Manifold (Left, x = -MIND_X) ---
    mind_a_pivot = bpy.data.objects.new("Mind_A_Pivot", None)
    mind_a_pivot.location = (-MIND_X, 0.0, CENTER_Z)
    col_mind_a.objects.link(mind_a_pivot)

    node_mats_a = [mat_cyan, mat_emerald, mat_violet, mat_gold]
    # Shared sphere mesh data for crisp lightweight instancing
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(0, 0, -20))
    proto_sphere = bpy.context.active_object
    sphere_mesh_base = proto_sphere.data
    for p in sphere_mesh_base.polygons:
        p.use_smooth = True
    bpy.data.objects.remove(proto_sphere, do_unlink=True)

    mind_a_node_objs = []
    for idx, pt in enumerate(cloud_pts):
        m_copy = sphere_mesh_base.copy()
        obj = bpy.data.objects.new(f"MindA_Node_{idx:02d}", m_copy)
        obj.parent = mind_a_pivot
        obj.location = pt
        r_node = 0.088 if (idx % 5 == 0) else 0.062
        obj.scale = (r_node, r_node, r_node)
        obj.data.materials.append(node_mats_a[idx % len(node_mats_a)])
        col_mind_a.objects.link(obj)
        mind_a_node_objs.append(obj)

    edges_a = build_wire_edges_mesh("MindA_Geodesic_Web", cloud_pts, pairs, 0.0085, mat_edge_a, col_mind_a)
    edges_a.parent = mind_a_pivot

    # Gentle living rotation of Mind A across the whole 16 seconds
    mind_a_pivot.rotation_euler = (0.0, 0.0, 0.0)
    mind_a_pivot.keyframe_insert(data_path="rotation_euler", frame=1)
    mind_a_pivot.rotation_euler = (math.radians(12), math.radians(-8), math.radians(78))
    mind_a_pivot.keyframe_insert(data_path="rotation_euler", frame=480)

    # --- 2. The Obsidian Wall & Dilating Golden Iris Aperture (Center, x = 0) ---
    wall_obj, sk_wall_open = build_aperture_wall(
        "Aperture_Obsidian_Wall",
        center_z=CENTER_Z,
        half_w=2.10,
        half_h=1.88,
        r_closed=R_CLOSED,
        r_open=R_OPEN,
        thickness=0.10,
        segs=64,
    )
    wall_obj.data.materials.append(mat_wall)
    col_wall.objects.link(wall_obj)

    # Crisp architectural rim outline around the obsidian wall so its silhouette reads clearly against the void
    mat_wall_rim = make_emission_material("Mat_Wall_Rim", (0.20, 0.36, 0.56), strength=1.2, alpha=0.75)
    hw, hh = 2.10, 1.88
    rim_pts = [
        (0.0, -hw, CENTER_Z - hh),
        (0.0, +hw, CENTER_Z - hh),
        (0.0, +hw, CENTER_Z + hh),
        (0.0, -hw, CENTER_Z + hh),
        (0.0, -hw, CENTER_Z - hh),
    ]
    wall_rim = build_curve("Aperture_Wall_Rim", rim_pts, 0.012, mat_wall_rim, col_wall, bevel_res=2)
    animate_scale_window(wall_rim, 1, 354, fade=18, total=480)

    # Glowing Golden Iris Ring (unit radius=1.0 scaled dynamically to match the aperture cutout!)
    iris_ring = build_ring_x("Aperture_Gold_Iris_Ring", (0.0, 0.0, 0.0), 1.0, 0.022, mat_gold, col_wall, segs=72)
    iris_ring.location = (0.0, 0.0, CENTER_Z)
    iris_ring_inner = build_ring_x("Aperture_Cyan_Halo_Ring", (0.0, 0.0, 0.0), 1.0, 0.012, mat_cyan, col_wall, segs=72)
    iris_ring_inner.location = (0.0, 0.0, CENTER_Z)

    # Synchronize wall Shape Key, wall alpha fade, and iris ring radii with sampled smoothstep (zero Bezier drift!)
    def aperture_open_factor(frame: int) -> float:
        if frame <= 340:
            return 0.0
        if frame >= 388:
            return 1.0
        return smoothstep((frame - 340) / (388 - 340))

    sample_frames = [1, 336, 340] + list(range(344, 388, 4)) + [388, 405, 480]
    for f in sample_frames:
        u = aperture_open_factor(f)
        cur_r = lerp(R_CLOSED, R_OPEN, u)
        sk_wall_open.value = u
        sk_wall_open.keyframe_insert(data_path="value", frame=f)

        # Keep ring tube thickness sleek as radius grows by scaling (1, cur_r, cur_r)
        iris_ring.scale = (1.0, cur_r, cur_r)
        iris_ring.keyframe_insert(data_path="scale", frame=f)

        inner_r = cur_r * (0.86 if u > 0.2 else 0.72)
        iris_ring_inner.scale = (1.0, inner_r, inner_r)
        iris_ring_inner.keyframe_insert(data_path="scale", frame=f)

        # Fade obsidian slab smoothly away once portal opens wide so the 384D bridge dominates
        wall_alpha = 0.94 if f <= 352 else lerp(0.94, 0.0, smoothstep((f - 352) / (396 - 352)))
        sock_wall_alpha.default_value = wall_alpha
        sock_wall_alpha.keyframe_insert(data_path="default_value", frame=f)

    # Also shrink the invisible wall cleanly after alpha=0 so it casts zero shadow in Act 4
    wall_obj.scale = (1.0, 1.0, 1.0)
    wall_obj.keyframe_insert(data_path="scale", frame=1)
    wall_obj.keyframe_insert(data_path="scale", frame=396)
    wall_obj.scale = (0.0001, 0.0001, 0.0001)
    wall_obj.keyframe_insert(data_path="scale", frame=402)

    # --- 3. Act 2 & 3: Compressing Funnel Rays, 1D Token Bead Stream (V*), and Lossy Sparks ---
    # 12 funnel curves pulling from Mind A's full 3D sphere down into the tiny golden pinhole at (0, 0, CENTER_Z)
    funnel_parent = bpy.data.objects.new("Funnel_Compression_Group", None)
    col_stream.objects.link(funnel_parent)
    for k in range(12):
        pt = cloud_pts[(k * 3) % n_nodes]
        start_w = (-MIND_X + pt[0] * 0.85, pt[1] * 0.85, CENTER_Z + pt[2] * 0.85)
        p1 = (lerp(start_w[0], -0.8, 0.45), start_w[1] * 0.75, lerp(start_w[2], CENTER_Z, 0.25))
        p2 = (-0.65, start_w[1] * 0.14, lerp(start_w[2], CENTER_Z, 0.86))
        end_w = (-0.06, 0.0, CENTER_Z)
        c_pts = [bezier_point(start_w, p1, p2, end_w, i / 20.0) for i in range(21)]
        c_obj = build_curve(f"Funnel_Ray_{k:02d}", c_pts, 0.011, mat_funnel, col_stream, bevel_res=2)
        c_obj.parent = funnel_parent
    animate_scale_window(funnel_parent, 118, 342, fade=14, total=480)

    # Straight razor-thin 1D Token Rail from pinhole x=0.05 to Mind B x=MIND_X-0.55
    token_rail = build_curve(
        "Token_1D_Channel_Rail",
        [(0.06, 0.0, CENTER_Z), (MIND_X - 0.55, 0.0, CENTER_Z)],
        0.010,
        mat_token_rail,
        col_stream,
        bevel_res=2,
    )
    animate_scale_window(token_rail, 128, 342, fade=12, total=480)

    # 14 discrete rectangular/beveled token beads marching single-file along the 1D X-axis (V*)!
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -20))
    proto_tok = bpy.context.active_object
    tok_mesh = proto_tok.data
    bpy.data.objects.remove(proto_tok, do_unlink=True)

    n_tokens = 14
    t_start_stream = 122
    t_end_stream = 342
    travel_frames = 56
    for ti in range(n_tokens):
        t_obj = bpy.data.objects.new(f"Token_Bead_{ti:02d}", tok_mesh.copy())
        t_obj.data.materials.append(mat_token)
        col_stream.objects.link(t_obj)
        # Each token launches repeatedly in a steady march along the 1D line
        # Calculate 3 cycles across frames 122..342
        phase_offset = int((ti / n_tokens) * travel_frames)
        t_obj.scale = (0.0001, 0.0001, 0.0001)
        t_obj.location = (0.08, 0.0, CENTER_Z)
        t_obj.keyframe_insert(data_path="scale", frame=1)
        t_obj.keyframe_insert(data_path="location", frame=1)

        # Sample every 4 frames during active stream window for crisp constant-speed marching
        for f in range(t_start_stream - 4, t_end_stream + 8, 4):
            if f < t_start_stream or f > t_end_stream:
                t_obj.scale = (0.0001, 0.0001, 0.0001)
                t_obj.location = (0.08, 0.0, CENTER_Z)
            else:
                cycle_pos = ((f - t_start_stream + phase_offset) % travel_frames) / travel_frames
                # Only appear once the wave has actually reached this token's first emission
                if (f - t_start_stream) < (ti * 3):
                    t_obj.scale = (0.0001, 0.0001, 0.0001)
                    t_obj.location = (0.08, 0.0, CENTER_Z)
                else:
                    x_pos = lerp(0.10, MIND_X - 0.55, cycle_pos)
                    # Crisp fade-in at pinhole, fade-out as it hits Mind B
                    edge_env = min(1.0, cycle_pos * 10.0) * min(1.0, (1.0 - cycle_pos) * 10.0)
                    # Also smooth fade out right before Act 4 portal opens
                    end_env = 1.0 if f < 328 else max(0.0, (342 - f) / 14.0)
                    s_val = max(0.0001, edge_env * end_env)
                    t_obj.location = (x_pos, 0.0, CENTER_Z)
                    # Elongated flat token lozenge (clearly 1D serialized!)
                    t_obj.scale = (0.14 * s_val, 0.055 * s_val, 0.055 * s_val)
            t_obj.keyframe_insert(data_path="location", frame=f)
            t_obj.keyframe_insert(data_path="scale", frame=f)

    # Lossy Projection Sparks (coral/red shards deflecting off the front face of the wall around the pinhole!)
    rng_loss = random.Random(99)
    for si in range(18):
        ang = 2.0 * math.pi * si / 18.0 + rng_loss.uniform(-0.1, 0.1)
        sp_obj = bpy.data.objects.new(f"Lossy_Spark_{si:02d}", sphere_mesh_base.copy())
        sp_obj.data.materials.append(mat_coral)
        col_stream.objects.link(sp_obj)
        sp_obj.scale = (0.0001, 0.0001, 0.0001)
        sp_obj.location = (-0.12, 0.0, CENTER_Z)
        sp_obj.keyframe_insert(data_path="scale", frame=1)
        sp_obj.keyframe_insert(data_path="location", frame=1)

        sp_period = 44
        sp_phase = (si * 7) % sp_period
        r_out = rng_loss.uniform(0.95, 1.85)
        for f in range(126, 346, 4):
            if f < 130 or f > 338:
                sp_obj.scale = (0.0001, 0.0001, 0.0001)
            else:
                u = ((f - 130 + sp_phase) % sp_period) / sp_period
                # Starts near pinhole rim, shoots radially outward along the wall face and dissipates!
                rad = lerp(R_CLOSED + 0.08, r_out, u ** 0.7)
                x_bounce = -0.10 - 0.35 * math.sin(math.pi * u)
                sp_obj.location = (x_bounce, rad * math.cos(ang), CENTER_Z + rad * math.sin(ang))
                s_val = max(0.0001, 0.048 * math.sin(math.pi * u))
                sp_obj.scale = (s_val, s_val, s_val)
            sp_obj.keyframe_insert(data_path="location", frame=f)
            sp_obj.keyframe_insert(data_path="scale", frame=f)

    # --- 4. Mind B: Lossy Reconstruction -> Synchronized Radiant Manifold (Right, x = +MIND_X) ---
    mind_b_pivot = bpy.data.objects.new("Mind_B_Pivot", None)
    mind_b_pivot.location = (MIND_X, 0.0, CENTER_Z)
    col_mind_b.objects.link(mind_b_pivot)

    rng_b = random.Random(77)
    for idx, pt in enumerate(cloud_pts):
        m_copy = sphere_mesh_base.copy()
        obj = bpy.data.objects.new(f"MindB_Node_{idx:02d}", m_copy)
        obj.parent = mind_b_pivot
        # Distorted/noisy coordinate during lossy 1D reconstruction (Acts 1-3)
        distorted = (
            pt[0] * 0.78 + rng_b.uniform(-0.32, 0.32),
            pt[1] * 0.78 + rng_b.uniform(-0.32, 0.32),
            pt[2] * 0.78 + rng_b.uniform(-0.32, 0.32),
        )
        r_rest = 0.088 if (idx % 5 == 0) else 0.062
        r_dim = r_rest * (0.45 if (idx % 2 == 0) else 0.72)

        # Act 1-2: dim, shrunk, waiting
        obj.location = distorted
        obj.scale = (r_dim * 0.65, r_dim * 0.65, r_dim * 0.65)
        obj.keyframe_insert(data_path="location", frame=1)
        obj.keyframe_insert(data_path="scale", frame=1)
        obj.keyframe_insert(data_path="location", frame=220)
        obj.keyframe_insert(data_path="scale", frame=220)

        # Act 3: strained partial re-inflation (still distorted/noisy from lossy 1D channel)
        obj.location = distorted
        obj.scale = (r_dim, r_dim, r_dim)
        obj.keyframe_insert(data_path="location", frame=265)
        obj.keyframe_insert(data_path="scale", frame=265)
        obj.keyframe_insert(data_path="location", frame=348)
        obj.keyframe_insert(data_path="scale", frame=348)

        # Act 4: snaps into exact isomorphic geometry with Mind A as the 384D bridge connects!
        obj.location = pt
        obj.scale = (r_rest, r_rest, r_rest)
        obj.keyframe_insert(data_path="location", frame=398)
        obj.keyframe_insert(data_path="scale", frame=398)
        obj.keyframe_insert(data_path="location", frame=480)
        obj.keyframe_insert(data_path="scale", frame=480)

        obj.data.materials.append(mat_b_node)
        col_mind_b.objects.link(obj)

    edges_b = build_wire_edges_mesh("MindB_Geodesic_Web", cloud_pts, pairs, 0.0085, mat_b_edge, col_mind_b)
    edges_b.parent = mind_b_pivot

    # Mind B rotation: out-of-phase in Acts 1-3, locking into harmonic phase with Mind A in Act 4!
    mind_b_pivot.rotation_euler = (math.radians(-18), math.radians(15), math.radians(-42))
    mind_b_pivot.keyframe_insert(data_path="rotation_euler", frame=1)
    mind_b_pivot.rotation_euler = (math.radians(-8), math.radians(10), math.radians(-12))
    mind_b_pivot.keyframe_insert(data_path="rotation_euler", frame=340)
    mind_b_pivot.rotation_euler = (math.radians(10), math.radians(-6.5), math.radians(64))
    mind_b_pivot.keyframe_insert(data_path="rotation_euler", frame=405)
    mind_b_pivot.rotation_euler = (math.radians(12), math.radians(-8), math.radians(78))
    mind_b_pivot.keyframe_insert(data_path="rotation_euler", frame=480)

    # Animate Mind B emission color & intensity: dim slate -> strained coral-amber -> radiant emerald-cyan!
    for f, col_rgb, strength, e_rgb, e_str in [
        (1,   (0.28, 0.36, 0.50, 1.0), 0.65, (0.20, 0.28, 0.42, 1.0), 0.30),
        (235, (0.30, 0.38, 0.52, 1.0), 0.75, (0.22, 0.30, 0.44, 1.0), 0.35),
        (268, (1.00, 0.32, 0.20, 1.0), 2.15, (0.95, 0.30, 0.18, 1.0), 1.05),
        (344, (1.00, 0.32, 0.20, 1.0), 2.15, (0.95, 0.30, 0.18, 1.0), 1.05),
        (392, (0.08, 0.94, 0.70, 1.0), 3.10, (0.12, 0.78, 0.98, 1.0), 1.65),
        (480, (0.08, 0.94, 0.70, 1.0), 3.10, (0.12, 0.78, 0.98, 1.0), 1.65),
    ]:
        sock_b_col.default_value = col_rgb
        sock_b_col.keyframe_insert(data_path="default_value", frame=f)
        sock_b_str.default_value = strength
        sock_b_str.keyframe_insert(data_path="default_value", frame=f)
        sock_be_col.default_value = e_rgb
        sock_be_col.keyframe_insert(data_path="default_value", frame=f)
        sock_be_str.default_value = e_str
        sock_be_str.keyframe_insert(data_path="default_value", frame=f)

    # --- 5. Act 4 Climax: 24 Parallel High-Dimensional Geodesic Contact Ribbons (384D Bridge!) ---
    bridge_group = bpy.data.objects.new("Direct_384D_Contact_Bridge", None)
    col_portal.objects.link(bridge_group)

    n_ribbons = 24
    for ri in range(n_ribbons):
        pt = cloud_pts[(ri * 7) % n_nodes]
        # Connect corresponding topological loci directly across the full 3D aperture cross-section!
        y_mid = pt[1] * 1.15
        z_mid = CENTER_Z + pt[2] * 1.15
        # Clamp slightly inside the open portal radius (R_OPEN = 1.68)
        rad_yz = math.hypot(y_mid, z_mid - CENTER_Z)
        if rad_yz > 1.42:
            scale_c = 1.42 / rad_yz
            y_mid *= scale_c
            z_mid = CENTER_Z + (z_mid - CENTER_Z) * scale_c

        p0 = (-MIND_X + pt[0] * 0.65, pt[1] * 0.92, CENTER_Z + pt[2] * 0.92)
        p3 = (+MIND_X + pt[0] * 0.65, pt[1] * 0.92, CENTER_Z + pt[2] * 0.92)
        # Graceful helical twist through the open golden portal
        twist_ang = math.radians(18.0) * (1 if ri % 2 == 0 else -1)
        ym1 = y_mid * math.cos(twist_ang) - (z_mid - CENTER_Z) * math.sin(twist_ang)
        zm1 = CENTER_Z + y_mid * math.sin(twist_ang) + (z_mid - CENTER_Z) * math.cos(twist_ang)
        p1 = (-1.15, ym1, zm1)
        p2 = (+1.15, y_mid, z_mid)

        r_pts = [bezier_point(p0, p1, p2, p3, i / 28.0) for i in range(29)]
        r_mat = ribbon_mats[ri % len(ribbon_mats)]
        r_obj = build_curve(f"Bridge_Ribbon_{ri:02d}", r_pts, 0.017, r_mat, col_portal, bevel_res=3)
        r_obj.parent = bridge_group

        # Animate curve bevel_factor_end sweeping gracefully from Mind A -> Mind B as portal opens!
        delay = (ri % 6) * 3
        f_start = 356 + delay
        f_full = 392 + delay
        r_obj.data.bevel_factor_end = 0.0
        r_obj.data.keyframe_insert(data_path="bevel_factor_end", frame=1)
        r_obj.data.keyframe_insert(data_path="bevel_factor_end", frame=f_start)
        r_obj.data.bevel_factor_end = 1.0
        r_obj.data.keyframe_insert(data_path="bevel_factor_end", frame=f_full)
        r_obj.data.keyframe_insert(data_path="bevel_factor_end", frame=480)

    animate_scale_window(bridge_group, 358, 480, fade=10, total=480)

    # Harmonic Pulse Rings radiating along the open 384D bridge in Act 4
    for pi in range(3):
        p_ring = build_ring_x(
            f"Harmonic_Pulse_Ring_{pi}",
            (0.0, 0.0, 0.0),
            1.42,
            0.016,
            mat_emerald if pi % 2 == 0 else mat_cyan,
            col_portal,
            segs=64,
        )
        p_ring.scale = (0.0001, 0.0001, 0.0001)
        p_ring.location = (0.0, 0.0, CENTER_Z)
        p_ring.keyframe_insert(data_path="scale", frame=1)
        p_ring.keyframe_insert(data_path="location", frame=1)
        p_ring.keyframe_insert(data_path="scale", frame=382)
        p_ring.keyframe_insert(data_path="location", frame=382)
        for f in range(384, 481, 4):
            u = ((f - 384 + pi * 32) % 96) / 96.0
            x_loc = lerp(-MIND_X * 0.82, MIND_X * 0.82, u)
            env = math.sin(math.pi * u)
            s_r = max(0.0001, 0.72 + 0.35 * env)
            p_ring.location = (x_loc, 0.0, CENTER_Z)
            p_ring.scale = (1.0, s_r * env, s_r * env)
            p_ring.keyframe_insert(data_path="location", frame=f)
            p_ring.keyframe_insert(data_path="scale", frame=f)

    # --- 6. Camera Rig (Framing with generous dark-sky headroom below the upper-left HUD!) ---
    cam_target = bpy.data.objects.new("Camera_Target", None)
    cam_target.location = (-1.1, 0.0, 2.15)
    col_cam.objects.link(cam_target)

    target_keyframes = [
        (1,   (-1.3, 0.0, 2.12)),   # Act 1: focus warmly on Mind A's full R^d cloud + wall edge
        (115, (0.0,  0.0, 2.22)),   # Act 2: centered wide view framing Mind A -> 1D Aperture -> Mind B
        (245, (0.7,  0.0, 2.20)),   # Act 3: slight shift right toward Mind B's strained reconstruction
        (355, (0.0,  0.0, 2.18)),   # Act 4: dead-center panoramic symmetry for the 384D portal!
        (480, (0.0,  0.0, 2.18)),
    ]
    for f, loc in target_keyframes:
        cam_target.location = loc
        cam_target.keyframe_insert(data_path="location", frame=f)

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
        (1,   (-4.8, -9.8,  2.7)),  # Act 1: intimate 3/4 view of Mind A's lush manifold
        (115, (-1.6, -12.4, 3.0)),  # Act 2: wide cinematic framing keeping both clouds inside 16:9
        (245, (2.8,  -12.0, 2.9)),  # Act 3: orbiting right to watch Mind B decode flat tokens
        (355, (2.4,  -12.4, 3.2)),  # Act 4: 3/4 panoramic view revealing the dilating golden portal ellipse
        (480, (-3.6, -12.0, 3.0)),  # Majestic closing sweep across the glowing 384D bridge
    ]
    for f, loc in cam_keyframes:
        cam_obj.location = loc
        cam_obj.keyframe_insert(data_path="location", frame=f)

    # --- 7. Camera-Locked HUD Labels ---
    hud_specs = [
        ("Act1_Fullness", "HIGH-DIMENSIONAL FULLNESS", "Inside a mind, meaning lives simultaneously across continuous latent space", (1, 108)),
        ("Act2_Aperture", "THE 1D APERTURE", "Continuous thought collapses into discrete tokens along sequential V*", (120, 236)),
        ("Act3_Loss", "RECONSTRUCTION UNDER LOSS", "Another mind must re-inflate a flat token stream back into geometry", (248, 344)),
        ("Act4_Beyond", "BEYOND THE 1D APERTURE", "Direct 384D contact  —  two manifolds touching without serialization", (356, 480)),
    ]
    for hname, htitle, hsub, hwin in hud_specs:
        build_hud(hname, htitle, hsub, cam_obj, col_hud, mat_hud_title, mat_hud_sub, hwin)

    # --- 8. Studio Lighting ---
    def add_light(name, loc, rot_deg, energy, size, color):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        col_cam.objects.link(lo)

    add_light("Key_Cool", (4.5, -7.5, 6.8), (45, 0, 25), 480, 5.5, (0.82, 0.92, 1.0))
    add_light("Rim_Gold", (-5.0, 5.5, 5.0), (55, 0, -145), 360, 4.5, (1.0, 0.78, 0.45))
    add_light("Fill_Cyan", (-4.5, -6.0, 2.2), (75, 0, -35), 180, 4.5, (0.45, 0.78, 1.0))

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    print(f"Saved Blender 5.3 Scene 2 -> {BLEND_PATH}")


if __name__ == "__main__":
    build_scene()
