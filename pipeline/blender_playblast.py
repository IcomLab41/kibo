"""Blender headless (Cycles GPU) — playblast gris du plan 1 (méthode Layout to Render, vidéo LTX-2.5).

Blocking en formes simples : Kibo agenouillé, fleur, Lumi, éclosion de pollen, antenne qui se dresse,
push-in caméra. Sortie : MP4 512×896, 24 i/s, 81 images (8n+1) + PNG de l'image 1 (pour le restyle).

Lancé par colab_l2r.py :
  blender -b --factory-startup --python blender_playblast.py -- --out p01_layout.mp4 --still p01_frame1.png
"""
import argparse
import math
import random
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--still", default="")
ap.add_argument("--frames", type=int, default=81)
ap.add_argument("--res", default="512x896")
ap.add_argument("--samples", type=int, default=16)
ap.add_argument("--seed", type=int, default=7)
args = ap.parse_args(argv)
W, H = (int(v) for v in args.res.lower().split("x"))
FPS = 24


def log(msg):
    print("[kibo-playblast] " + msg, flush=True)


scene = bpy.context.scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

scene.render.resolution_x = W
scene.render.resolution_y = H
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = args.frames
try:
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
except Exception:
    pass

# --- Cycles GPU (OptiX puis CUDA) ---
prefs = bpy.context.preferences.addons["cycles"].preferences
backend = None
for candidate in ("OPTIX", "CUDA"):
    try:
        prefs.compute_device_type = candidate
        try:
            prefs.get_devices()
        except Exception:
            prefs.refresh_devices()
        if [d for d in prefs.devices if d.type == candidate]:
            for d in prefs.devices:
                d.use = d.type == candidate
            backend = candidate
            break
    except Exception as exc:
        log(f"backend {candidate} indisponible: {exc}")
if backend is None:
    raise RuntimeError("aucun GPU Cycles disponible (OPTIX/CUDA)")
log(f"Blender {bpy.app.version_string} | Cycles GPU {backend} | {[d.name for d in prefs.devices if d.use]}")

scene.render.engine = "CYCLES"
scene.cycles.device = "GPU"
scene.cycles.samples = args.samples
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 2
scene.cycles.transparent_max_bounces = 1
scene.render.film_transparent = False

# --- monde gris clair (argile) + soleil ---
world = bpy.data.worlds.new("ClayWorld")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.62, 0.62, 0.64, 1.0)
bg.inputs["Strength"].default_value = 0.85
scene.world = world
bpy.ops.object.light_add(type="SUN", location=(0, 0, 3), rotation=(math.radians(50), 0, math.radians(-25)))
bpy.context.active_object.data.energy = 2.5


def clay(name, v, rough=0.85):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (v, v, v, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    return m


MAT_BODY = clay("ClayBody", 0.78)
MAT_DARK = clay("ClayVisor", 0.12, 0.5)
MAT_EYE = clay("ClayEye", 0.97, 0.4)
MAT_GROUND = clay("ClayGround", 0.48)
MAT_PROP = clay("ClayProp", 0.62)
MAT_LUMI = clay("ClayLumi", 0.86)
MAT_POLLEN = clay("ClayPollen", 0.99, 0.3)


def add(kind, mat, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), name=None):
    if kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1.0, location=loc, rotation=rot)
    elif kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=1.0, depth=1.0, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    ob = bpy.context.active_object
    ob.scale = scale
    ob.data.materials.append(mat)
    if name:
        ob.name = name
    return ob


# --- décor ---
add("sphere", MAT_GROUND, loc=(0, 0.25, -0.82), scale=(1.5, 1.0, 0.38), name="MossMound")

# --- Kibo (formes simples) ---
add("sphere", MAT_BODY, loc=(0, 0.10, -0.22), scale=(0.25, 0.22, 0.28), name="Body")
add("sphere", MAT_BODY, loc=(0, 0.0, 0.12), scale=(0.33, 0.29, 0.29), name="Head")
add("cube", MAT_DARK, loc=(0, -0.245, 0.11), scale=(0.42, 0.09, 0.19), name="Visor")
add("sphere", MAT_EYE, loc=(-0.095, -0.30, 0.12), scale=(0.045, 0.03, 0.055), name="EyeL")
add("sphere", MAT_EYE, loc=(0.095, -0.30, 0.12), scale=(0.045, 0.03, 0.055), name="EyeR")
add("cyl", MAT_BODY, loc=(-0.35, 0.02, 0.12), scale=(0.085, 0.085, 0.06), rot=(0, math.pi / 2, 0), name="EarL")
add("cyl", MAT_BODY, loc=(0.35, 0.02, 0.12), scale=(0.085, 0.085, 0.06), rot=(0, math.pi / 2, 0), name="EarR")
add("sphere", MAT_EYE, loc=(0, -0.145, -0.15), scale=(0.05, 0.04, 0.05), name="Heart")
add("cyl", MAT_BODY, loc=(-0.26, -0.04, -0.29), scale=(0.045, 0.045, 0.17), rot=(-0.55, 0, 0), name="ArmL")
add("cyl", MAT_BODY, loc=(0.26, -0.04, -0.29), scale=(0.045, 0.045, 0.17), rot=(-0.55, 0, 0), name="ArmR")
add("sphere", MAT_BODY, loc=(-0.26, -0.155, -0.45), scale=(0.06, 0.06, 0.05), name="HandL")
add("sphere", MAT_BODY, loc=(0.26, -0.155, -0.45), scale=(0.06, 0.06, 0.05), name="HandR")
add("sphere", MAT_BODY, loc=(-0.15, 0.05, -0.48), scale=(0.14, 0.16, 0.12), name="LegL")
add("sphere", MAT_BODY, loc=(0.15, 0.05, -0.48), scale=(0.14, 0.16, 0.12), name="LegR")

# antenne : pivot à la base (tilt avant au départ, ressort après l'éternuement)
bpy.ops.object.empty_add(location=(0.0, 0.03, 0.33))
ant_pivot = bpy.context.active_object
ant_pivot.name = "AntennaPivot"
ant = add("cyl", MAT_BODY, loc=(0, 0, 0.11), scale=(0.016, 0.016, 0.22), name="Antenna")
tip = add("sphere", MAT_EYE, loc=(0, 0, 0.245), scale=(0.035, 0.035, 0.035), name="AntennaTip")
ant.parent = ant_pivot
tip.parent = ant_pivot
for frame, tilt in ((1, -0.55), (40, -0.55), (45, 0.22), (50, -0.05), (56, 0.0), (args.frames, 0.0)):
    ant_pivot.rotation_euler = (tilt, 0, 0)
    ant_pivot.keyframe_insert("rotation_euler", frame=frame)

# --- fleur (gauche) ---
FX, FY, FZ = -0.36, 0.06, -0.10
add("cyl", MAT_PROP, loc=(FX, FY, FZ - 0.26), scale=(0.014, 0.014, 0.28), name="Stem")
for i in range(6):
    a = i * math.pi / 3
    add("sphere", MAT_PROP, loc=(FX + 0.085 * math.cos(a), FY, FZ + 0.085 * math.sin(a)),
        scale=(0.075, 0.022, 0.06), rot=(0, -a, 0), name=f"Petal{i}")
add("cyl", MAT_EYE, loc=(FX, FY - 0.015, FZ), scale=(0.055, 0.055, 0.022), rot=(math.pi / 2, 0, 0), name="FlowerCore")

# --- Lumi (fée) ---
bpy.ops.object.empty_add(location=(0.28, -0.22, 0.16))
lumi = bpy.context.active_object
lumi.name = "Lumi"


def lpart(ob):
    ob.parent = lumi
    return ob


lpart(add("sphere", MAT_LUMI, loc=(0, 0, 0), scale=(0.075, 0.07, 0.095), name="LumiBody"))
lpart(add("sphere", MAT_LUMI, loc=(-0.105, 0.045, 0.065), scale=(0.10, 0.012, 0.07), rot=(0, 0.45, 0), name="WingL"))
lpart(add("sphere", MAT_LUMI, loc=(0.105, 0.045, 0.065), scale=(0.10, 0.012, 0.07), rot=(0, -0.45, 0), name="WingR"))
lpart(add("sphere", MAT_EYE, loc=(-0.028, -0.062, 0.015), scale=(0.022, 0.016, 0.026), name="LumiEyeL"))
lpart(add("sphere", MAT_EYE, loc=(0.028, -0.062, 0.015), scale=(0.022, 0.016, 0.026), name="LumiEyeR"))
lpart(add("cyl", MAT_LUMI, loc=(-0.03, 0, 0.115), scale=(0.006, 0.006, 0.04), rot=(0, -0.35, 0), name="LumiAntL"))
lpart(add("cyl", MAT_LUMI, loc=(0.03, 0, 0.115), scale=(0.006, 0.006, 0.04), rot=(0, 0.35, 0), name="LumiAntR"))

for frame, loc, rot, sc in (
    (1, (0.28, -0.22, 0.16), (0, 0, 0), (1, 1, 1)),
    (18, (0.28, -0.22, 0.19), (0, 0, 0), (1, 1, 1)),
    (30, (0.30, -0.21, 0.17), (0, -0.35, 0), (1.06, 1.06, 0.94)),
    (36, (0.30, -0.21, 0.175), (0, -0.35, 0), (1.08, 1.08, 0.92)),
    (41, (0.20, -0.25, 0.135), (0, 0.55, 0), (1, 1, 1)),
    (50, (0.25, -0.235, 0.17), (0, 0.15, 0), (1, 1, 1)),
    (args.frames, (0.30, -0.22, 0.19), (0, 0, 0), (1, 1, 1)),
):
    lumi.location = loc
    lumi.rotation_euler = rot
    lumi.scale = sc
    lumi.keyframe_insert("location", frame=frame)
    lumi.keyframe_insert("rotation_euler", frame=frame)
    lumi.keyframe_insert("scale", frame=frame)

# --- éclosion de pollen (petites sphères projetées de Lumi vers la visière de Kibo) ---
rng = random.Random(args.seed)
SRC = (0.20, -0.29, 0.135)
for i in range(36):
    tx = rng.uniform(-0.26, 0.24)
    tz = rng.uniform(-0.02, 0.24)
    ty = -0.315 + rng.uniform(-0.02, 0.02)
    r = rng.uniform(0.010, 0.024)
    ob = add("sphere", MAT_POLLEN, loc=(SRC[0] + rng.uniform(-0.03, 0.03), SRC[1], SRC[2] + rng.uniform(-0.04, 0.04)),
             scale=(0, 0, 0), name=f"Pollen{i:02d}")
    f0 = 37 + (i % 4)
    f1 = f0 + rng.randint(9, 15)
    ob.keyframe_insert("scale", frame=f0 - 1)
    ob.keyframe_insert("location", frame=f0)
    ob.scale = (r, r, r)
    ob.keyframe_insert("scale", frame=f0)
    ob.location = (tx, ty, tz)
    ob.keyframe_insert("location", frame=f1)
    ob.location = (tx + rng.uniform(-0.02, 0.02), ty, tz + rng.uniform(0.02, 0.07))
    ob.keyframe_insert("location", frame=args.frames)

# --- caméra : push-in doux ---
cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 50
cam_data.sensor_fit = "VERTICAL"
cam_data.sensor_height = 36
cam = bpy.data.objects.new("Cam", cam_data)
cam.rotation_euler = (math.pi / 2, 0, 0)
scene.collection.objects.link(cam)
scene.camera = cam
cam.location = (0.0, -2.62, 0.02)
cam.keyframe_insert("location", frame=1)
cam.location = (0.015, -2.02, 0.03)
cam.keyframe_insert("location", frame=args.frames)

# --- sortie : image 1 PNG puis MP4 H.264 ---
if args.still:
    scene.frame_set(1)
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = args.still
    bpy.ops.render.render(write_still=True)
    log("image 1 -> " + args.still)

scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "HIGH"
scene.render.ffmpeg.ffmpeg_preset = "GOOD"
scene.render.filepath = args.out
log(f"rendu {args.frames} images {W}x{H} @24 i/s, {args.samples} pas -> {args.out}")
bpy.ops.render.render(animation=True)
log("TERMINE " + args.out)
