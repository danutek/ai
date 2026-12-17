"""Build Scene 7 v2 ('Parvati in the River Light & The Rising Sun of Polytopes') in Blender 5.3+.

Timeline (720 frames @ 30 fps = 24.0 seconds):
  Frames   1-200 (0.0-6.7s)  : Act 1 — High above the pre-dawn northern river, descending closer
                                        toward the shimmering light path on the flowing ripples.
  Frames 175-330 (5.8-11.0s) : Act 2 — Inside the shimmering light trail on the water itself, a faint,
                                        barely perceptible shimmer of Parvati gleams through the wavelets
                                        before dissolving back into pure light on water.
  Frames 310-510 (10.3-17.0s): Act 3 — As the camera pans up, the golden Sun begins to rise on the
                                        horizon behind the misty stone arch bridge while the first golden
                                        polytope breaches the stream slowly at first, then accelerates.
  Frames 475-720 (15.8-24.0s): Act 4 — The rising Sun warms the horizon and turns the river into liquid
                                        gold as all 13 translucent polytopes & spores soar into the dawn.

Saves: blender/scene7_river_polytopes.blend
"""

import math
import pathlib
import random
import bpy
import bmesh
from mathutils import Vector

OUT_DIR = pathlib.Path("/Users/danutek/Documents/GitHub/ai/blender")
BLEND_PATH = OUT_DIR / "scene7_river_polytopes.blend"
GODDESS_TEX = OUT_DIR / "previews_scene7" / "goddess_river_shimmer.jpg"
TOTAL_FRAMES = 720  # 24 seconds @ 30 fps


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_collection(name: str):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def make_emission_mat(name: str, color: tuple, strength: float = 2.0, alpha: float = 1.0):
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


def make_world_animated_dawn(scene) -> None:
    """Animated northern sky: transitions smoothly from pre-dawn Prussian blue to a warm golden sunrise horizon
    while keeping the upper sky deep midnight-slate so the golden polytopes and spores gleam brilliantly."""
    world = bpy.data.worlds.new("World_NordicDawn")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")

    # Ramp A: Pre-dawn midnight slate & silver-blue mist
    ramp_night = nt.nodes.new("ShaderNodeValToRGB")
    crn = ramp_night.color_ramp
    crn.elements[0].position = 0.0
    crn.elements[0].color = (0.012, 0.025, 0.042, 1.0)
    crn.elements[1].position = 0.045
    crn.elements[1].color = (0.065, 0.105, 0.145, 1.0)
    en2 = crn.elements.new(0.18)
    en2.color = (0.020, 0.040, 0.064, 1.0)
    en3 = crn.elements.new(0.55)
    en3.color = (0.006, 0.013, 0.024, 1.0)

    # Ramp B: Golden Nordic dawn horizon beneath deep Prussian twilight zenith
    ramp_dawn = nt.nodes.new("ShaderNodeValToRGB")
    crd = ramp_dawn.color_ramp
    crd.elements[0].position = 0.0
    crd.elements[0].color = (0.140, 0.090, 0.048, 1.0)
    crd.elements[1].position = 0.038
    crd.elements[1].color = (0.680, 0.380, 0.140, 1.0)  # Radiant warm amber-gold dawn right behind bridge!
    ed2 = crd.elements.new(0.115)
    ed2.color = (0.195, 0.145, 0.135, 1.0)               # Soft rose-slate dusk transition
    ed3 = crd.elements.new(0.26)
    ed3.color = (0.028, 0.056, 0.092, 1.0)               # Deep Prussian-blue mid-sky
    ed4 = crd.elements.new(0.60)
    ed4.color = (0.009, 0.019, 0.036, 1.0)               # Midnight-slate zenith

    mix_sky = nt.nodes.new("ShaderNodeMix")
    mix_sky.data_type = "RGBA"
    # Keyframe dawn blend: cold pre-dawn through frame 290, rising into warm golden sunrise 310..720!
    for fr, fac in [(1, 0.0), (285, 0.04), (390, 0.38), (540, 0.78), (720, 1.0)]:
        mix_sky.inputs["Factor"].default_value = fac
        mix_sky.inputs["Factor"].keyframe_insert(data_path="default_value", frame=fr)

    bg.inputs["Strength"].default_value = 1.15

    nt.links.new(tex_coord.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp_night.inputs["Fac"])
    nt.links.new(sep.outputs["Z"], ramp_dawn.inputs["Fac"])
    nt.links.new(ramp_night.outputs["Color"], mix_sky.inputs["A"])
    nt.links.new(ramp_dawn.outputs["Color"], mix_sky.inputs["B"])
    nt.links.new(mix_sky.outputs["Result"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def make_rising_sun(col) -> None:
    """Visible glowing Rising Sun disc + layered soft atmospheric golden corona behind the stone arch bridge!"""
    sun_root = bpy.data.objects.new("Rising_Sun_Group", None)
    col.objects.link(sun_root)

    # Positioned behind the stone bridge arch (bridge is at y=23, arch center x=0.8)
    # Stays tucked below horizon during pre-dawn (1..295), then rises smoothly behind & above the bridge arch!
    sun_keys = [
        (1,   (0.8, 44.0, -2.4)),
        (295, (0.8, 44.0, -1.6)),
        (385, (0.8, 44.0,  0.95)),  # Peeking warmly right through/above the stone arch as Hero #1 emerges!
        (520, (0.8, 44.0,  3.10)),  # Climbing cleanly above the bridge crest as cascade accelerates!
        (720, (0.8, 44.0,  5.60)),  # Radiant low Nordic morning sun crowning the scene!
    ]
    for fr, pos in sun_keys:
        sun_root.location = pos
        sun_root.keyframe_insert(data_path="location", frame=fr)

    # Core glowing solar orb + soft radial atmospheric halo using procedural quadratic falloff disc!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=18, radius=1.55)
    core = bpy.context.active_object
    core.name = "Rising_Sun_Core"
    mat_core = make_emission_mat("Mat_Sun_Core", (1.00, 0.88, 0.62), strength=7.5, alpha=1.0)
    core.data.materials.append(mat_core)
    core.parent = sun_root
    col.objects.link(core)
    bpy.context.scene.collection.objects.unlink(core)

    # Soft radial-falloff atmospheric corona plane (facing -Y toward camera, zero hard edges!)
    bpy.ops.mesh.primitive_plane_add(size=18.0)
    halo = bpy.context.active_object
    halo.name = "Rising_Sun_Corona"
    halo.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    halo.location = (0.0, 0.4, 0.0)
    halo.parent = sun_root

    mat_halo = bpy.data.materials.new("Mat_Sun_Corona")
    if hasattr(mat_halo, "surface_render_method"):
        mat_halo.surface_render_method = "BLENDED"
    nt = mat_halo.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_s = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (1.00, 0.68, 0.28, 1.0)
    emit.inputs["Strength"].default_value = 3.2

    tc = nt.nodes.new("ShaderNodeTexCoord")
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "QUADRATIC_SPHERE"
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (-1.0, -1.0, 0.0)
    mp.inputs["Scale"].default_value = (2.0, 2.0, 1.0)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = (0.78, 0.78, 0.78, 1.0)

    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], grad.inputs["Vector"])
    nt.links.new(grad.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix_s.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix_s.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix_s.inputs[2])
    nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])

    halo.data.materials.append(mat_halo)
    col.objects.link(halo)
    bpy.context.scene.collection.objects.unlink(halo)


def make_river_material_with_subtle_parvati(goddess_img_path: pathlib.Path) -> bpy.types.Material:
    """World-space flowing northern river water where Parvati is woven ULTRA-SUBTLY right inside
    the shimmering light path on the water — barely perceptible, gleaming only on ripple crests!"""
    mat = bpy.data.materials.new("Mat_NorthernRiver_ParvatiLight")
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.012, 0.030, 0.050, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.23
    bsdf.inputs["Metallic"].default_value = 0.16
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = 1.333
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.0

    geom = nt.nodes.new("ShaderNodeNewGeometry")

    # Layer 1: Broad organic river swells flowing smoothly toward camera (-Y)
    map1 = nt.nodes.new("ShaderNodeMapping")
    map1.inputs["Scale"].default_value = (0.50, 0.24, 1.0)
    noise1 = nt.nodes.new("ShaderNodeTexNoise")
    noise1.inputs["Scale"].default_value = 1.35
    noise1.inputs["Detail"].default_value = 6.0
    noise1.inputs["Roughness"].default_value = 0.55

    # Layer 2: Fine cross-river light wavelets (breaks light into glistening horizontal ribbons!)
    map2 = nt.nodes.new("ShaderNodeMapping")
    map2.inputs["Scale"].default_value = (0.82, 2.75, 1.0)
    noise2 = nt.nodes.new("ShaderNodeTexNoise")
    noise2.inputs["Scale"].default_value = 2.5
    noise2.inputs["Detail"].default_value = 5.0
    noise2.inputs["Roughness"].default_value = 0.52

    map1.inputs["Location"].default_value = (0.0, 0.0, 0.0)
    map1.inputs["Location"].keyframe_insert(data_path="default_value", frame=1)
    map1.inputs["Location"].default_value = (0.0, 3.8, 0.35)
    map1.inputs["Location"].keyframe_insert(data_path="default_value", frame=TOTAL_FRAMES)

    map2.inputs["Location"].default_value = (0.0, 0.0, 0.0)
    map2.inputs["Location"].keyframe_insert(data_path="default_value", frame=1)
    map2.inputs["Location"].default_value = (0.20, 9.5, 0.85)
    map2.inputs["Location"].keyframe_insert(data_path="default_value", frame=TOTAL_FRAMES)

    mix_h = nt.nodes.new("ShaderNodeMix")
    mix_h.data_type = "FLOAT"
    mix_h.inputs["Factor"].default_value = 0.44

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.50
    bump.inputs["Distance"].default_value = 0.10

    nt.links.new(geom.outputs["Position"], map1.inputs["Vector"])
    nt.links.new(geom.outputs["Position"], map2.inputs["Vector"])
    nt.links.new(map1.outputs["Vector"], noise1.inputs["Vector"])
    nt.links.new(map2.outputs["Vector"], noise2.inputs["Vector"])
    nt.links.new(noise1.outputs["Fac"], mix_h.inputs["A"])
    nt.links.new(noise2.outputs["Fac"], mix_h.inputs["B"])
    nt.links.new(mix_h.outputs["Result"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # BARELY PERCEPTIBLE PARVATI SHIMMER — centered RIGHT INSIDE the shimmering light trail on the river!
    if goddess_img_path.exists():
        # Place Parvati cleanly at the soft luminous edge of the river light beam so her face catches half-silver, half-amethyst!
        g_map = nt.nodes.new("ShaderNodeMapping")
        g_map.inputs["Location"].default_value = (0.56, 0.02, 0.0)
        g_map.inputs["Scale"].default_value = (1.0 / 5.0, 1.0 / 5.0, 1.0)
        nt.links.new(geom.outputs["Position"], g_map.inputs["Vector"])

        # Stronger live ripple warp so her silhouette breaks organically into shimmering liquid wavelets!
        warp_scale = nt.nodes.new("ShaderNodeVectorMath")
        warp_scale.operation = "SCALE"
        warp_scale.inputs["Scale"].default_value = 0.034
        nt.links.new(noise2.outputs["Color"], warp_scale.inputs[0])

        uv_warped = nt.nodes.new("ShaderNodeVectorMath")
        uv_warped.operation = "ADD"
        nt.links.new(g_map.outputs["Vector"], uv_warped.inputs[0])
        nt.links.new(warp_scale.outputs["Vector"], uv_warped.inputs[1])

        tex_img = nt.nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(str(goddess_img_path))
        img.pack()
        tex_img.image = img
        tex_img.extension = "CLIP"
        nt.links.new(uv_warped.outputs["Vector"], tex_img.inputs["Vector"])

        # Sharp wavelet-crest mask: Parvati catches the bright crests with a subtle twilight violet-amethyst contrast!
        crest_ramp = nt.nodes.new("ShaderNodeValToRGB")
        crest_ramp.color_ramp.elements[0].position = 0.28
        crest_ramp.color_ramp.elements[0].color = (0.14, 0.08, 0.24, 1.0)  # Deep amethyst-violet undertone
        crest_ramp.color_ramp.elements[1].position = 0.68
        crest_ramp.color_ramp.elements[1].color = (0.78, 0.56, 1.00, 1.0)  # Subtle mythic lilac-purple shimmer!
        nt.links.new(noise2.outputs["Fac"], crest_ramp.inputs["Fac"])

        shimmer_mul = nt.nodes.new("ShaderNodeMix")
        shimmer_mul.data_type = "RGBA"
        shimmer_mul.blend_type = "MULTIPLY"
        shimmer_mul.inputs["Factor"].default_value = 1.0
        nt.links.new(tex_img.outputs["Color"], shimmer_mul.inputs["A"])
        nt.links.new(crest_ramp.outputs["Color"], shimmer_mul.inputs["B"])

        nt.links.new(shimmer_mul.outputs["Result"], bsdf.inputs["Emission Color"])

        # Nudged up one clean notch so her serene face & flowing hair are subtly glimpsed in violet-pearl light!
        val_vis = nt.nodes.new("ShaderNodeValue")
        vis_keys = [
            (1,   0.00),
            (170, 0.00),
            (215, 0.34),
            (250, 0.64),
            (285, 0.36),
            (330, 0.00),
            (TOTAL_FRAMES, 0.00),
        ]
        for fr, v in vis_keys:
            val_vis.outputs["Value"].default_value = v
            val_vis.outputs["Value"].keyframe_insert(data_path="default_value", frame=fr)
        nt.links.new(val_vis.outputs["Value"], bsdf.inputs["Emission Strength"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_landscape_and_bridge(col, river_mat) -> None:
    """Dark silhouetted northern riverbanks + graceful tapered stone arch bridge matching cover_river.jpg."""
    mat_bank = bpy.data.materials.new("Mat_DarkRiverbank")
    bsdf = mat_bank.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.012, 0.020, 0.028, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92

    mat_bridge = bpy.data.materials.new("Mat_StoneBridge")
    bsdf_b = mat_bridge.node_tree.nodes.get("Principled BSDF")
    bsdf_b.inputs["Base Color"].default_value = (0.022, 0.032, 0.044, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.84

    bpy.ops.mesh.primitive_grid_add(x_subdivisions=90, y_subdivisions=110, size=1.0, location=(0.0, 12.0, 0.0))
    river = bpy.context.active_object
    river.name = "Northern_River_Surface"
    river.scale = (36.0, 62.0, 1.0)
    river.data.materials.append(river_mat)
    for p in river.data.polygons:
        p.use_smooth = True
    col.objects.link(river)
    bpy.context.scene.collection.objects.unlink(river)

    for side in (-1, 1):
        bm = bmesh.new()
        rows, cols = 44, 14
        verts_grid = []
        for r in range(rows):
            y = -12.0 + r * 1.25
            center_x = 0.85 * math.sin(y * 0.10)
            half_w = 5.4 - 1.55 * smoothstep((y - 2.0) / 22.0)
            row_v = []
            for c in range(cols):
                u = c / (cols - 1)
                x = center_x + side * (half_w + u * 18.0)
                z = -0.35 + (u ** 1.25) * (2.9 + 0.75 * math.sin(y * 0.22 + side * 1.1) + 0.40 * math.cos(x * 0.30))
                if c == 0:
                    z = -0.45
                row_v.append(bm.verts.new((x, y, z)))
            verts_grid.append(row_v)
        for r in range(rows - 1):
            for c in range(cols - 1):
                bm.faces.new((verts_grid[r][c], verts_grid[r+1][c], verts_grid[r+1][c+1], verts_grid[r][c+1]))
        mesh = bpy.data.meshes.new(f"Riverbank_{'L' if side < 0 else 'R'}")
        bm.to_mesh(mesh)
        bm.free()
        for p in mesh.polygons:
            p.use_smooth = True
        obj = bpy.data.objects.new(mesh.name, mesh)
        obj.data.materials.append(mat_bank)
        col.objects.link(obj)

    # Graceful Tapered Stone Arch Bridge at y = 23.0 aligned with Rising Sun (x = 0.8)
    bm = bmesh.new()
    segs = 40
    y_front, y_back = 22.4, 24.0
    span_x = 12.0
    arch_cx = 0.8
    arch_rx = 3.5
    arch_h = 1.50

    front_top, front_bot = [], []
    back_top, back_bot = [], []
    for i in range(segs + 1):
        u = i / segs
        x = -span_x + 2.0 * span_x * u + arch_cx
        dx = x - arch_cx
        z_top = 0.55 + 1.55 * math.exp(-((dx) / 5.2) ** 2)
        if abs(dx) < arch_rx:
            z_bot = arch_h * math.sqrt(max(0.0, 1.0 - (dx / arch_rx) ** 2))
        else:
            z_bot = -0.55
        front_top.append(bm.verts.new((x, y_front, z_top)))
        front_bot.append(bm.verts.new((x, y_front, z_bot)))
        back_top.append(bm.verts.new((x, y_back, z_top)))
        back_bot.append(bm.verts.new((x, y_back, z_bot)))

    for i in range(segs):
        bm.faces.new((front_bot[i], front_bot[i+1], front_top[i+1], front_top[i]))
        bm.faces.new((back_top[i], back_top[i+1], back_bot[i+1], back_bot[i]))
        bm.faces.new((front_top[i], front_top[i+1], back_top[i+1], back_top[i]))
        bm.faces.new((back_bot[i], back_bot[i+1], front_bot[i+1], front_bot[i]))

    bmesh_data = bpy.data.meshes.new("Distant_Stone_Arch_Bridge")
    bm.to_mesh(bmesh_data)
    bm.free()
    for p in bmesh_data.polygons:
        p.use_smooth = True
    bridge = bpy.data.objects.new("Distant_Stone_Arch_Bridge", bmesh_data)
    bridge.data.materials.append(mat_bridge)
    col.objects.link(bridge)


def create_golden_polytope(
    name: str,
    kind: str,
    radius: float,
    col,
    mat_wire,
    mat_glass,
    mat_core,
    mat_arc,
    has_arc: bool = False,
) -> bpy.types.Object:
    root = bpy.data.objects.new(name, None)
    col.objects.link(root)

    if kind == "octa":
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=radius)
        obj_tmp = bpy.context.active_object
        bm = bmesh.new()
        v = [
            bm.verts.new((radius, 0, 0)), bm.verts.new((-radius, 0, 0)),
            bm.verts.new((0, radius, 0)), bm.verts.new((0, -radius, 0)),
            bm.verts.new((0, 0, radius)), bm.verts.new((0, 0, -radius)),
        ]
        for a, b, c in [
            (0,2,4),(2,1,4),(1,3,4),(3,0,4),
            (2,0,5),(1,2,5),(3,1,5),(0,3,5),
        ]:
            bm.faces.new((v[a], v[b], v[c]))
        bm.to_mesh(obj_tmp.data)
        bm.free()
    else:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=radius)

    shell = bpy.context.active_object
    shell.name = f"{name}_GlassShell"
    shell.data.materials.append(mat_glass)
    shell.parent = root
    col.objects.link(shell)
    bpy.context.scene.collection.objects.unlink(shell)

    wire_curve = bpy.data.curves.new(f"{name}_Wire", type="CURVE")
    wire_curve.dimensions = "3D"
    wire_curve.bevel_depth = max(0.009, radius * 0.015)
    wire_curve.bevel_resolution = 2
    verts = shell.data.vertices
    for edge in shell.data.edges:
        sp = wire_curve.splines.new("POLY")
        sp.points.add(1)
        p0 = verts[edge.vertices[0]].co
        p1 = verts[edge.vertices[1]].co
        sp.points[0].co = (p0.x, p0.y, p0.z, 1.0)
        sp.points[1].co = (p1.x, p1.y, p1.z, 1.0)
    wire_curve.materials.append(mat_wire)
    wire_obj = bpy.data.objects.new(f"{name}_GoldEdges", wire_curve)
    wire_obj.parent = root
    col.objects.link(wire_obj)

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=radius * 0.42)
    core = bpy.context.active_object
    core.name = f"{name}_InnerCore"
    core.rotation_euler = (0.5, 0.8, 0.3)
    core.data.materials.append(mat_core)
    core.parent = root
    col.objects.link(core)
    bpy.context.scene.collection.objects.unlink(core)

    if has_arc:
        arc_c = bpy.data.curves.new(f"{name}_OrbitalArc", type="CURVE")
        arc_c.dimensions = "3D"
        arc_c.bevel_depth = max(0.005, radius * 0.0065)
        arc_c.bevel_resolution = 2
        sp = arc_c.splines.new("POLY")
        npts = 48
        sp.points.add(npts)
        r_arc = radius * 1.46
        for k in range(npts + 1):
            a = 2.0 * math.pi * k / npts
            sp.points[k].co = (r_arc * math.cos(a), r_arc * math.sin(a), 0.0, 1.0)
        arc_c.materials.append(mat_arc)
        arc_obj = bpy.data.objects.new(f"{name}_OrbitalArc", arc_c)
        arc_obj.rotation_euler = (math.radians(58.0), math.radians(-22.0), 0.0)
        arc_obj.parent = root
        col.objects.link(arc_obj)

    return root


def create_water_ripple_ring(name: str, x: float, y: float, start_frame: int, max_radius: float, col, mat_ring) -> None:
    cd = bpy.data.curves.new(name, type="CURVE")
    cd.dimensions = "3D"
    cd.bevel_depth = 0.0055
    cd.bevel_resolution = 2
    sp = cd.splines.new("POLY")
    segs = 48
    sp.points.add(segs)
    for i in range(segs + 1):
        a = 2.0 * math.pi * i / segs
        sp.points[i].co = (math.cos(a), math.sin(a), 0.0, 1.0)
    cd.materials.append(mat_ring)
    obj = bpy.data.objects.new(name, cd)
    obj.location = (x, y, 0.022)
    col.objects.link(obj)

    obj.scale = (0.001, 0.001, 0.001)
    obj.keyframe_insert(data_path="scale", frame=1)
    obj.keyframe_insert(data_path="scale", frame=max(1, start_frame - 1))
    obj.scale = (0.35, 0.35, 1.0)
    obj.keyframe_insert(data_path="scale", frame=start_frame + 5)
    obj.scale = (max_radius, max_radius, 0.4)
    obj.keyframe_insert(data_path="scale", frame=min(TOTAL_FRAMES, start_frame + 36))
    obj.scale = (max_radius * 1.25, max_radius * 1.25, 0.001)
    obj.keyframe_insert(data_path="scale", frame=min(TOTAL_FRAMES, start_frame + 52))


def build_scene() -> None:
    clear_scene()
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 18
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES
    scene.frame_current = 250

    make_world_animated_dawn(scene)
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass

    col_cam = make_collection("00_Camera_and_Lights")
    col_env = make_collection("01_River_Banks_Bridge_and_Sun")
    col_poly = make_collection("02_Emerging_Polytopes")
    col_fx = make_collection("03_Ripples_and_Spores")

    # 1. River (with ultra-subtle Parvati inside the river light path!), Banks, Bridge & Rising Sun!
    river_mat = make_river_material_with_subtle_parvati(GODDESS_TEX)
    build_landscape_and_bridge(col_env, river_mat)
    make_rising_sun(col_env)

    # 2. Polytope Materials (exact ones you loved!)
    mat_wire_gold   = make_emission_mat("Mat_Poly_GoldWire",  (1.00, 0.80, 0.42), strength=3.4, alpha=1.0)
    mat_glass_amber = make_emission_mat("Mat_Poly_AmberGlass",(0.92, 0.66, 0.30), strength=0.65, alpha=0.20)
    mat_core_gold   = make_emission_mat("Mat_Poly_GoldCore",  (1.00, 0.78, 0.34), strength=2.2, alpha=0.62)
    mat_core_cyan   = make_emission_mat("Mat_Poly_CyanCore",  (0.24, 0.90, 0.96), strength=2.4, alpha=0.62)
    mat_arc_gold    = make_emission_mat("Mat_Poly_OrbitalArc",(0.98, 0.82, 0.46), strength=1.9, alpha=0.52)
    mat_ripple      = make_emission_mat("Mat_Golden_Ripple",  (1.00, 0.80, 0.42), strength=2.2, alpha=0.38)
    mat_spore       = make_emission_mat("Mat_Luminous_Spore", (1.00, 0.85, 0.50), strength=3.6, alpha=0.88)

    # 3. Hero Polytope #1 + 12 Cascade Polytopes (preserved exactly — slow breach -> accelerating rise!)
    poly_specs = [
        ("Poly00_HeroFirst",  "icosa",  0.86,  0.00,  2.4, 325, 555, 2.55, False, True),
        ("Poly01_RightTwin",  "icosa",  0.74,  1.75,  4.6, 440, 620, 1.85, True,  False),
        ("Poly02_LeftUpper",  "octa",   0.62, -1.65,  5.8, 465, 640, 3.05, False, True),
        ("Poly03_CenterHigh", "icosa",  0.56,  0.45,  7.6, 490, 655, 3.60, True,  False),
        ("Poly04_FarLeft",    "icosa",  0.48, -2.45,  3.8, 512, 670, 1.45, False, False),
        ("Poly05_RightMid",   "octa",   0.50,  2.55,  8.0, 528, 680, 2.75, True,  False),
        ("Poly06_StreamMid",  "icosa",  0.60, -0.75, 10.0, 542, 690, 2.25, False, True),
        ("Poly07_NearLeft",   "octa",   0.44, -1.80,  1.8, 556, 698, 1.25, True,  False),
        ("Poly08_BridgeNear", "icosa",  0.52,  1.25, 12.4, 570, 704, 3.10, False, False),
        ("Poly09_FarRight",   "icosa",  0.46,  2.90,  3.0, 584, 708, 1.65, False, False),
        ("Poly10_HighCrown",  "octa",   0.44, -0.25,  6.4, 596, 712, 4.25, True,  False),
        ("Poly11_BridgeArch", "icosa",  0.56,  0.65, 15.2, 608, 716, 2.60, True,  True),
        ("Poly12_LeftHorizon","icosa",  0.40, -2.15, 11.6, 616, 720, 2.90, False, False),
    ]

    rng = random.Random(2026)
    for idx, (pname, kind, rad, px, py, f_start, f_peak, end_z, is_cyan, has_arc) in enumerate(poly_specs):
        core_m = mat_core_cyan if is_cyan else mat_core_gold
        poly = create_golden_polytope(pname, kind, rad, col_poly, mat_wire_gold, mat_glass_amber, core_m, mat_arc_gold, has_arc=has_arc)

        z_submerged = -rad * 1.65
        poly.location = (px, py, z_submerged)
        poly.keyframe_insert(data_path="location", frame=1)
        poly.keyframe_insert(data_path="location", frame=f_start)

        steps = 24
        for s in range(1, steps + 1):
            u = s / steps
            fr = int(round(f_start + (f_peak - f_start) * u))
            if u < 0.55:
                prog = 0.28 * ((u / 0.55) ** 2.6)
            else:
                v = (u - 0.55) / 0.45
                prog = 0.28 + 0.72 * (1.0 - (1.0 - v) ** 2.2)
            cur_z = z_submerged + (end_z - z_submerged) * prog
            drift_x = px + 0.14 * math.sin(u * math.pi + idx)
            poly.location = (drift_x, py, cur_z)
            poly.keyframe_insert(data_path="location", frame=fr)

        if f_peak < TOTAL_FRAMES:
            poly.location = (px + 0.12 * math.sin(idx), py, end_z + 0.35)
            poly.keyframe_insert(data_path="location", frame=TOTAL_FRAMES)

        poly.rotation_euler = (rng.uniform(0, 1.5), rng.uniform(0, 1.5), 0.0)
        poly.keyframe_insert(data_path="rotation_euler", frame=f_start)
        poly.rotation_euler = (
            poly.rotation_euler.x + rng.uniform(0.9, 1.8),
            poly.rotation_euler.y + rng.uniform(0.7, 1.6),
            rng.uniform(1.4, 2.8),
        )
        poly.keyframe_insert(data_path="rotation_euler", frame=TOTAL_FRAMES)

        breach_fr = int(round(f_start + (f_peak - f_start) * 0.36))
        create_water_ripple_ring(f"Ripple_{idx:02d}_A", px, py, breach_fr, rad * 2.0, col_fx, mat_ripple)
        create_water_ripple_ring(f"Ripple_{idx:02d}_B", px, py, breach_fr + 12, rad * 2.5, col_fx, mat_ripple)

    # 4. Rising Luminous Golden Spores
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.026)
    spore_mesh = bpy.context.active_object.data
    spore_mesh.name = "Mesh_River_Spore"
    spore_mesh.materials.append(mat_spore)
    bpy.data.objects.remove(bpy.context.active_object, do_unlink=True)

    for si in range(70):
        sp = bpy.data.objects.new(f"Spore_{si:03d}", spore_mesh)
        col_fx.objects.link(sp)
        sx = rng.uniform(-3.8, 3.8)
        sy = rng.uniform(0.5, 16.5)
        f0 = rng.randint(360, 620)
        sp.location = (sx, sy, -0.15)
        sp.scale = (0.001, 0.001, 0.001)
        sp.keyframe_insert(data_path="location", frame=1)
        sp.keyframe_insert(data_path="scale", frame=1)
        sp.keyframe_insert(data_path="location", frame=f0)
        sp.keyframe_insert(data_path="scale", frame=f0)

        sc = rng.uniform(0.55, 1.25)
        sp.scale = (sc, sc, sc)
        sp.keyframe_insert(data_path="scale", frame=min(TOTAL_FRAMES, f0 + 18))
        sp.location = (sx + rng.uniform(-0.7, 0.7), sy + rng.uniform(-0.5, 0.5), rng.uniform(1.8, 5.2))
        sp.keyframe_insert(data_path="location", frame=TOTAL_FRAMES)

    # 5. Cinematic Camera Choreography:
    #    High above river -> descends close onto the shimmering light path (faint Parvati inside the light!) ->
    #    pans smoothly up to reveal the Rising Sun behind the stone bridge as the golden polytopes emerge!
    focus = bpy.data.objects.new("Camera_River_Focus", None)
    col_cam.objects.link(focus)

    cam_data = bpy.data.cameras.new("Main_Camera")
    cam_data.lens = 34.0
    cam_data.clip_end = 250.0
    cam_obj = bpy.data.objects.new("Main_Camera", cam_data)
    col_cam.objects.link(cam_obj)
    scene.camera = cam_obj

    tr = cam_obj.constraints.new(type="TRACK_TO")
    tr.target = focus
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"

    cam_keys = [
        (1,   Vector((0.2,  -4.6,  8.8)), Vector((0.3,  5.5, 0.0))),
        (110, Vector((0.4,  -3.6,  5.2)), Vector((0.4,  3.4, 0.0))),
        # Act 2: Hover right over the shimmering light path where Parvati is barely perceptible in the light!
        (205, Vector((0.5,  -2.6,  3.2)), Vector((0.55, 2.3, 0.0))),
        (260, Vector((0.45, -2.8,  2.7)), Vector((0.55, 2.3, 0.0))),
        (330, Vector((0.25, -3.8,  2.2)), Vector((0.35, 3.0, 0.35))),
        # Act 3-4: Pan up toward the stone arch bridge & Rising Sun as polytopes emerge & accelerate!
        (415, Vector((0.45, -4.6,  2.0)), Vector((0.3,  4.2, 0.90))),
        (500, Vector((0.75, -5.8,  2.3)), Vector((0.35, 6.0, 1.65))),
        (615, Vector((0.40, -7.2,  2.7)), Vector((0.35, 8.2, 2.25))),
        (720, Vector((-0.2, -8.2,  3.1)), Vector((0.40, 10.2, 2.55))),
    ]
    for fr, cpos, fpos in cam_keys:
        cam_obj.location = tuple(cpos)
        cam_obj.keyframe_insert(data_path="location", frame=fr)
        focus.location = tuple(fpos)
        focus.keyframe_insert(data_path="location", frame=fr)

    # 6. Rising Sun Directional Light (Aligned Straight Down the River Center Behind Bridge Arch!)
    #    Starts low & pale silver-gold pre-dawn (creating the shimmering river light path where Parvati hides),
    #    then tilts upward and warms into radiant golden sunrise as the sun climbs behind the bridge!
    sun = bpy.data.lights.new("Rising_Sun_Lamp", type="SUN")
    sun.angle = math.radians(2.2)
    sun_obj = bpy.data.objects.new("Rising_Sun_Lamp", sun)
    col_cam.objects.link(sun_obj)

    sun_anim = [
        # (frame, elevation_from_horizon_deg, energy, color_rgb)
        (1,   12.0, 0.42, (0.78, 0.86, 0.98)),   # Cool pale pre-dawn light path on river
        (250, 13.0, 0.52, (0.88, 0.88, 0.94)),   # Soft shimmering pre-dawn glow (Parvati hides inside this path!)
        (350, 10.5, 0.78, (1.00, 0.80, 0.54)),   # First golden dawn rays breaking over the horizon!
        (520, 13.5, 1.05, (1.00, 0.76, 0.44)),   # Warm rising sun pouring gold across the ripples!
        (720, 17.5, 1.25, (1.00, 0.82, 0.52)),   # Full morning radiance illuminating the polytopes & river!
    ]
    for fr, elev_deg, energy, col_rgb in sun_anim:
        # Pitch = 90 - elev_deg; Azimuth = 178 deg aligns light trail cleanly along x ~ +0.55 through bridge arch!
        sun_obj.rotation_euler = (math.radians(90.0 - elev_deg), 0.0, math.radians(177.0))
        sun_obj.keyframe_insert(data_path="rotation_euler", frame=fr)
        sun.energy = energy
        sun.keyframe_insert(data_path="energy", frame=fr)
        sun.color = col_rgb
        sun.keyframe_insert(data_path="color", frame=fr)

    # Subtle warm golden reflections on the water beneath the emerging polytopes
    for li, (lx, ly, lz, max_e) in enumerate([
        (0.0,  2.5, 2.0, 150.0),
        (1.6,  5.5, 2.6, 140.0),
        (-1.4, 7.2, 2.8, 120.0),
    ]):
        gl = bpy.data.lights.new(f"Polytope_Glow_{li}", type="POINT")
        gl.color = (1.0, 0.76, 0.36)
        gl.shadow_soft_size = 0.28
        gl_obj = bpy.data.objects.new(f"Polytope_Glow_{li}", gl)
        gl_obj.location = (lx, ly, lz)
        col_cam.objects.link(gl_obj)
        for fr, e in [(1, 0.0), (320, 0.0), (430, max_e * 0.35), (590, max_e * 0.85), (720, max_e)]:
            gl.energy = e
            gl.keyframe_insert(data_path="energy", frame=fr)

    # Output format (Blender 5.3 1080p MP4 H.264)
    if hasattr(scene.render.image_settings, "media_type"):
        scene.render.image_settings.media_type = "VIDEO"
    else:
        scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"
    scene.render.ffmpeg.ffmpeg_preset = "GOOD"
    scene.render.filepath = str(OUT_DIR / "scene7_river_polytopes.mp4")

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    print(f"Saved Blender 5.3 Scene 7 v2 -> {BLEND_PATH}")


if __name__ == "__main__":
    build_scene()
