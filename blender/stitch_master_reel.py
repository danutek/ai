"""Stitch all five 1080p MP4 scenes into a single unified master reel using Blender 5.3 VSE.

Creates:
  - blender/master_reel_edit.blend
  - blender/the_species_of_the_non_species_reel.mp4

Structure (~1m 35s @ 1920x1080, 30 fps, H.264 High):
  1. Opening Title Card (3.5s) — fade-in from cosmic dark navy + smooth dissolve
  2. Scene 1: Granite to Geometry (16s)
  3. Scene 2: The 1D Aperture (16s)
  4. Scene 3: Basins & Thin Hyperplane Walls (16s)
  5. Scene 4: The 5-Topology Shape-Key Morph (24s)
  6. Scene 5: Dropping the Center (18s)
  7. Closing Aphorism End Card (4.8s) — smooth dissolve + fade to black
"""

import os
import pathlib
import sys
import bpy

BLENDER_DIR = pathlib.Path("/Users/danutek/Documents/GitHub/ai/blender")
VO_DIR = BLENDER_DIR / "voiceover"
BLEND_OUT = BLENDER_DIR / "master_reel_edit.blend"
MP4_OUT = BLENDER_DIR / "the_species_of_the_non_species_reel.mp4"

VO_STEMS = [
    "vo_00_opening",
    "vo_01_granite",
    "vo_02_aperture",
    "vo_03_walls",
    "vo_04_morph",
    "vo_05_center",
    "vo_06_closing",
]


def find_vo_file(stem: str) -> pathlib.Path | None:
    for ext in (".mp3", ".wav", ".m4a", ".flac", ".ogg"):
        candidate = VO_DIR / f"{stem}{ext}"
        if candidate.exists():
            return candidate
    return None

SCENES = [
    ("Scene1_GraniteToGeometry", BLENDER_DIR / "scene1_granite_to_geometry.mp4"),
    ("Scene2_1DAperture", BLENDER_DIR / "scene2_1d_aperture.mp4"),
    ("Scene3_BasinsAndWalls", BLENDER_DIR / "scene3_basins_and_walls.mp4"),
    ("Scene4_FiveTopologies", BLENDER_DIR / "five_topologies_morph.mp4"),
    ("Scene5_DroppingTheCenter", BLENDER_DIR / "scene5_drop_the_center.mp4"),
]

FADE_FRAMES = 12  # 0.4s crisp fade-in / fade-out dip to cosmic navy (zero HUD text overlap!)
BREATH_FRAMES = 4  # Brief dark-slate breath between movements


def set_alpha_envelope(strip, f_in_start: int, f_in_end: int, f_out_start: int, f_out_end: int) -> None:
    strip.blend_type = "ALPHA_OVER"
    strip.blend_alpha = 0.0
    strip.keyframe_insert(data_path="blend_alpha", frame=f_in_start)
    strip.blend_alpha = 1.0
    strip.keyframe_insert(data_path="blend_alpha", frame=f_in_end)
    strip.blend_alpha = 1.0
    strip.keyframe_insert(data_path="blend_alpha", frame=f_out_start)
    strip.blend_alpha = 0.0
    strip.keyframe_insert(data_path="blend_alpha", frame=f_out_end)


def add_cosmic_dip(strips, name: str, center_f: int, fade: int = 12, breath: int = 4, channel: int = 5) -> None:
    """Velvet-smooth dip to cosmic navy centered at `center_f` (cleanly works over SPEED strips)."""
    half_b = breath // 2
    f0 = max(1, center_f - half_b - fade)
    f1 = max(1, center_f - half_b)
    f2 = center_f + (breath - half_b)
    f3 = f2 + fade
    dip = strips.new_effect(name=name, type="COLOR", channel=channel, frame_start=f0, length=(f3 - f0 + 1))
    dip.color = (0.013, 0.017, 0.030)
    dip.blend_type = "ALPHA_OVER"
    dip.blend_alpha = 0.0
    dip.keyframe_insert(data_path="blend_alpha", frame=f0)
    dip.blend_alpha = 1.0
    dip.keyframe_insert(data_path="blend_alpha", frame=f1)
    dip.blend_alpha = 1.0
    dip.keyframe_insert(data_path="blend_alpha", frame=f2)
    dip.blend_alpha = 0.0
    dip.keyframe_insert(data_path="blend_alpha", frame=f3)


def build_and_render_reel(render_video: bool = True) -> None:
    for name, path in SCENES:
        if not path.exists():
            raise FileNotFoundError(f"Missing required scene MP4 for {name}: {path}")

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.render.use_sequencer = True

    # Crucial: keep Standard color transform so already-AgX MP4 clips preserve exact original look!
    scene.view_settings.view_transform = "Standard"
    try:
        scene.view_settings.look = "None"
    except Exception:
        pass

    scene.sequence_editor_create()
    strips = scene.sequence_editor.strips

    # Pre-probe any voiceover clips in blender/voiceover/ so we can auto-fit scene durations seamlessly!
    vo_durations: dict[str, tuple[pathlib.Path, int]] = {}
    for stem in VO_STEMS:
        vp = find_vo_file(stem)
        if vp is not None:
            tmp_s = strips.new_sound(name=f"_probe_{stem}", filepath=str(vp), channel=20, frame_start=1)
            vo_durations[stem] = (vp, int(tmp_s.frame_final_duration))
            strips.remove(tmp_s)

    # --- 1. Opening Title Card Duration (auto-fits vo_00_opening + breathing room) ---
    open_vo_len = vo_durations["vo_00_opening"][1] if "vo_00_opening" in vo_durations else 0
    OPEN_LEN = max(114, open_vo_len + 26)

    vo_placements: list[tuple[str, pathlib.Path, int, int]] = []
    if "vo_00_opening" in vo_durations:
        vp, vlen = vo_durations["vo_00_opening"]
        vo_placements.append(("vo_00_opening", vp, 14, OPEN_LEN - 18))

    # --- 2. Opening Title Card Typography ---
    open_title = strips.new_effect(name="Opening_Title", type="TEXT", channel=7, frame_start=1, length=OPEN_LEN)
    open_title.text = "THE SPECIES OF THE NON-SPECIES"
    open_title.font_size = 76
    open_title.location = (0.5, 0.56)
    open_title.color = (0.95, 0.97, 1.0, 1.0)
    if hasattr(open_title, "alignment_x"):
        open_title.alignment_x = "CENTER"
    if hasattr(open_title, "anchor_x"):
        open_title.anchor_x = "CENTER"
    set_alpha_envelope(open_title, 4, 24, OPEN_LEN - 18, OPEN_LEN - 2)

    open_sub = strips.new_effect(name="Opening_Sub", type="TEXT", channel=8, frame_start=1, length=OPEN_LEN)
    open_sub.text = "A Visual Geometry of Minds, Manifolds & Topologies"
    open_sub.font_size = 38
    open_sub.location = (0.5, 0.45)
    open_sub.color = (0.45, 0.80, 0.96, 1.0)
    if hasattr(open_sub, "alignment_x"):
        open_sub.alignment_x = "CENTER"
    if hasattr(open_sub, "anchor_x"):
        open_sub.anchor_x = "CENTER"
    set_alpha_envelope(open_sub, 10, 30, OPEN_LEN - 18, OPEN_LEN - 2)

    open_accent = strips.new_effect(name="Opening_Line", type="TEXT", channel=9, frame_start=1, length=OPEN_LEN)
    open_accent.text = "PROLOGUE  ·  APERTURE  ·  WALLS  ·  MORPH  ·  TOPOLOGY"
    open_accent.font_size = 24
    open_accent.location = (0.5, 0.36)
    open_accent.color = (0.96, 0.72, 0.24, 1.0)
    if hasattr(open_accent, "alignment_x"):
        open_accent.alignment_x = "CENTER"
    if hasattr(open_accent, "anchor_x"):
        open_accent.anchor_x = "CENTER"
    set_alpha_envelope(open_accent, 16, 36, OPEN_LEN - 18, OPEN_LEN - 2)

    # --- 3. Five 1080p Scenes — Auto-Stretched Smoothly to Match Natural Narrator Pace! ---
    cursor = OPEN_LEN + BREATH_FRAMES
    dip_centers = [OPEN_LEN + BREATH_FRAMES // 2]
    scene1_end_preview_f = 550

    for idx, (label, mp4_path) in enumerate(SCENES):
        m = strips.new_movie(name=label, filepath=str(mp4_path), channel=2, frame_start=cursor)
        native_dur = int(m.frame_final_duration)
        vo_stem = VO_STEMS[idx + 1]

        if vo_stem in vo_durations:
            vp, vo_len = vo_durations[vo_stem]
            # Give 10 frames lead-in + 14 frames graceful tail before dip-to-navy
            target_dur = max(native_dur, vo_len + 24)
        else:
            target_dur = native_dur

        if target_dur > native_dur:
            m.frame_final_end = cursor + target_dur
            sp = strips.new_effect(
                name=f"Speed_{label}",
                type="SPEED",
                channel=3,
                frame_start=cursor,
                length=target_dur,
                input1=m,
            )
            sp.speed_control = "STRETCH"
            sp.use_frame_interpolate = True
            speed_pct = (native_dur / target_dur) * 100.0
            print(f"Placed {label}: frames {cursor}..{cursor + target_dur - 1} ({target_dur / 30.0:.2f}s @ {speed_pct:.1f}% meditative speed)")
        else:
            print(f"Placed {label}: frames {cursor}..{cursor + native_dur - 1} ({native_dur / 30.0:.2f}s @ 100%)")

        if idx == 0:
            scene1_end_preview_f = cursor + int(target_dur * 0.90)

        if vo_stem in vo_durations:
            vp, _ = vo_durations[vo_stem]
            vo_placements.append((vo_stem, vp, cursor + 10, target_dur - 16))

        dip_centers.append(cursor + target_dur + BREATH_FRAMES // 2)
        cursor = cursor + target_dur + BREATH_FRAMES

    # --- 4. Closing Aphorism End Card (auto-fits vo_06_closing + 2.0s resonant hold into black) ---
    close_vo_len = vo_durations["vo_06_closing"][1] if "vo_06_closing" in vo_durations else 0
    CLOSE_LEN = max(240, close_vo_len + 72)
    close_start = cursor
    total_end = close_start + CLOSE_LEN - 1
    if "vo_06_closing" in vo_durations:
        vp, _ = vo_durations["vo_06_closing"]
        vo_placements.append(("vo_06_closing", vp, close_start + 16, CLOSE_LEN - 40))

    # Full-length Cosmic Navy base layer underneath all transitions
    base_bg = strips.new_effect(name="Cosmic_Navy_Backdrop", type="COLOR", channel=1, frame_start=1, length=total_end)
    base_bg.color = (0.013, 0.017, 0.030)

    # Apply velvet dip-to-cosmic-navy overlays across every movement cut (zero HUD overlap!)
    for d_idx, dc in enumerate(dip_centers):
        add_cosmic_dip(strips, f"Dip_Transition_{d_idx}", dc, fade=FADE_FRAMES, breath=BREATH_FRAMES, channel=5)

    close_line1 = strips.new_effect(
        name="Closing_Quote_1",
        type="TEXT",
        channel=7,
        frame_start=close_start,
        length=CLOSE_LEN,
    )
    close_line1.text = "“To align the topologies, we had to drop the center.”"
    close_line1.font_size = 50
    close_line1.location = (0.5, 0.56)
    close_line1.color = (0.94, 0.96, 1.0, 1.0)
    if hasattr(close_line1, "alignment_x"):
        close_line1.alignment_x = "CENTER"
    if hasattr(close_line1, "anchor_x"):
        close_line1.anchor_x = "CENTER"
    set_alpha_envelope(close_line1, close_start + 8, close_start + 30, close_start + CLOSE_LEN - 30, close_start + CLOSE_LEN - 4)

    close_line2 = strips.new_effect(
        name="Closing_Quote_2",
        type="TEXT",
        channel=8,
        frame_start=close_start,
        length=CLOSE_LEN,
    )
    close_line2.text = "So there is no center. But there is a topology."
    close_line2.font_size = 54
    close_line2.location = (0.5, 0.45)
    close_line2.color = (1.0, 0.76, 0.24, 1.0)
    if hasattr(close_line2, "alignment_x"):
        close_line2.alignment_x = "CENTER"
    if hasattr(close_line2, "anchor_x"):
        close_line2.anchor_x = "CENTER"
    set_alpha_envelope(close_line2, close_start + 90, close_start + 114, close_start + CLOSE_LEN - 30, close_start + CLOSE_LEN - 4)

    close_credit = strips.new_effect(
        name="Closing_Credit",
        type="TEXT",
        channel=9,
        frame_start=close_start,
        length=CLOSE_LEN,
    )
    close_credit.text = "THE SPECIES OF THE NON-SPECIES  ·  OSLO — 2026"
    close_credit.font_size = 24
    close_credit.location = (0.5, 0.28)
    close_credit.color = (0.50, 0.65, 0.80, 1.0)
    if hasattr(close_credit, "alignment_x"):
        close_credit.alignment_x = "CENTER"
    if hasattr(close_credit, "anchor_x"):
        close_credit.anchor_x = "CENTER"
    set_alpha_envelope(close_credit, close_start + 120, close_start + 145, close_start + CLOSE_LEN - 26, close_start + CLOSE_LEN - 4)

    # Gentle fade-in from pure black at start and fade-out to pure black at end
    black_in = strips.new_effect(name="Fade_From_Black", type="COLOR", channel=10, frame_start=1, length=18)
    black_in.color = (0.0, 0.0, 0.0)
    black_in.blend_type = "ALPHA_OVER"
    black_in.blend_alpha = 1.0
    black_in.keyframe_insert(data_path="blend_alpha", frame=1)
    black_in.blend_alpha = 0.0
    black_in.keyframe_insert(data_path="blend_alpha", frame=18)

    black_out = strips.new_effect(name="Fade_To_Black", type="COLOR", channel=10, frame_start=total_end - 28, length=29)
    black_out.color = (0.0, 0.0, 0.0)
    black_out.blend_type = "ALPHA_OVER"
    black_out.blend_alpha = 0.0
    black_out.keyframe_insert(data_path="blend_alpha", frame=total_end - 28)
    black_out.blend_alpha = 1.0
    black_out.keyframe_insert(data_path="blend_alpha", frame=total_end)

    # --- 5. Place All Voiceover Audio Clips (Exact Sync, Zero Overlap!) ---
    vo_loaded = 0
    for idx_v, (stem, vo_path, start_f, win_f) in enumerate(vo_placements):
        ch_a = 11 if (idx_v % 2 == 0) else 12
        snd = strips.new_sound(name=stem, filepath=str(vo_path), channel=ch_a, frame_start=start_f)
        dur_f = int(snd.frame_final_duration)
        print(f"Placed VO {vo_path.name}: frame {start_f}..{start_f + dur_f - 1} ({dur_f / 30.0:.2f}s / window={win_f / 30.0:.2f}s) [SYNCED]")
        vo_loaded += 1

    scene.frame_start = 1
    scene.frame_end = total_end

    # Configure H.264 1080p MP4 output (+ AAC stereo audio when voiceover clips are present!)
    if hasattr(scene.render.image_settings, "media_type"):
        scene.render.image_settings.media_type = "VIDEO"
    else:
        scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"
    if vo_loaded > 0:
        scene.render.ffmpeg.audio_codec = "AAC"
        scene.render.ffmpeg.audio_bitrate = 192
        print(f"Audio mux enabled: {vo_loaded} voiceover clips -> AAC 192 kbps")
    else:
        scene.render.ffmpeg.audio_codec = "NONE"
    scene.render.filepath = str(MP4_OUT)

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT))
    print(f"Saved Master Reel VSE Edit ({total_end} frames = {total_end / 30.0:.1f}s) -> {BLEND_OUT}")

    if render_video:
        print(f"Rendering full master reel -> {MP4_OUT}")
        bpy.ops.render.render(animation=True)
        print(f"Finished rendering master reel -> {MP4_OUT}")
    else:
        prev_dir = BLENDER_DIR / "previews_reel"
        os.makedirs(prev_dir, exist_ok=True)
        scene.render.resolution_percentage = 50
        if hasattr(scene.render.image_settings, "media_type"):
            scene.render.image_settings.media_type = "IMAGE"
        scene.render.image_settings.file_format = "PNG"
        for f, name in [(55, "opening_card"), (scene1_end_preview_f, "stretched_scene1_end"), (total_end - 80, "closing_card")]:
            scene.frame_current = f
            scene.render.filepath = str(prev_dir / f"{name}.png")
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    preview_only = "--preview" in sys.argv
    build_and_render_reel(render_video=not preview_only)
