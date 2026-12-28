"""Blender headless (Cycles GPU) — décor 2.5D Kibo : push-in sur une image + particules dorees.

Lance par colab_blender.py :
  blender -b --factory-startup --python blender_pushin.py -- --image in.jpg --out out.mp4 --frames 24 --res 360x640 --samples 24
"""
import argparse
import math
import random
import sys

import bmesh
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--image", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--frames", type=int, default=24)
ap.add_argument("--res", default="360x640")
ap.add_argument("--samples", type=int, default=24)
ap.add_argument("--seed", type=int, default=7)
ap.add_argument("--particles", type=int, default=55)
args = ap.parse_args(argv)
W, H = (int(v) for v in args.res.lower().split("x"))


def log(msg):
    print("[kibo-blender] " + msg, flush=True)


scene = bpy.context.scene

# --- scene propre ---
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

scene.render.resolution_x = W
scene.render.resolution_y = H
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = args.frames
try:
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
except Exception as exc:  # noms de colorimetrie differents selon la version
    log(f"colorimetrie par defaut ({exc})")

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
        devs = [d for d in prefs.devices if d.type == candidate]
        if devs:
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
scene.cycles.max_bounces = 4
scene.cycles.transparent_max_bounces = 2
scene.render.film_transparent = False

# --- monde sombre ---
world = bpy.data.worlds.new("KiboWorld")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.004, 0.006, 0.016, 1.0)
bg.inputs["Strength"].default_value = 1.0
scene.world = world

# --- image 9:16 en fond (plan vertical, face camera) ---
PW, PH = 1.0, 16.0 / 9.0
mesh = bpy.data.meshes.new("Backdrop")
mesh.from_pydata(
    [(-PW / 2, -PH / 2, 0), (PW / 2, -PH / 2, 0), (PW / 2, PH / 2, 0), (-PW / 2, PH / 2, 0)],
    [],
    [(0, 1, 2, 3)],
)
uv = mesh.uv_layers.new(name="UVMap")
for i, (u, v) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
    uv.data[i].uv = (u, v)
mesh.update()
plane = bpy.data.objects.new("Backdrop", mesh)
plane.rotation_euler = (math.pi / 2, 0, 0)
scene.collection.objects.link(plane)

img = bpy.data.images.load(args.image)
mat = bpy.data.materials.new("BackdropEmission")
mat.use_nodes = True
nt = mat.node_tree
nt.nodes.clear()
tex = nt.nodes.new("ShaderNodeTexImage")
tex.image = img
tex.interpolation = "Cubic"
em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Strength"].default_value = 1.0
outn = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(tex.outputs["Color"], em.inputs["Color"])
nt.links.new(em.outputs["Emission"], outn.inputs["Surface"])
mesh.materials.append(mat)

# --- camera : push-in doux, 9:16 ---
cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 50
cam_data.sensor_fit = "VERTICAL"
cam_data.sensor_height = 36
cam = bpy.data.objects.new("Cam", cam_data)
cam.rotation_euler = (math.pi / 2, 0, 0)
scene.collection.objects.link(cam)
scene.camera = cam
TAN_HALF_V = (cam_data.sensor_height / 2) / cam_data.lens
D_START = (PH / 2) / TAN_HALF_V * 0.996
D_END = D_START * 0.78
cam.location = (0.0, -D_START, 0.0)
cam.keyframe_insert("location", frame=1)
cam.location = (0.028, -D_END, 0.012)
cam.keyframe_insert("location", frame=args.frames)
log(f"camera {D_START:.3f} -> {D_END:.3f} (zoom x{D_START / D_END:.2f})")

# --- particules de pollen emettrices (3 intensites) ---
rng = random.Random(args.seed)


def pollen_mesh(name, strength, color):
    m = bpy.data.materials.new(name + "Mat")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    e = t.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1.0)
    e.inputs["Strength"].default_value = strength
    o = t.nodes.new("ShaderNodeOutputMaterial")
    t.links.new(e.outputs["Emission"], o.inputs["Surface"])
    bm = bmesh.new()
    try:
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    except TypeError:
        bmesh.ops.create_icosphere(bm, subdivisions=1, diameter=1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    return me


pollen_meshes = [
    pollen_mesh("PollenSoft", 1.2, (1.0, 0.52, 0.14)),
    pollen_mesh("PollenGold", 1.8, (1.0, 0.64, 0.20)),
    pollen_mesh("PollenHot", 2.6, (1.0, 0.78, 0.34)),
]
for i in range(args.particles):
    y = rng.uniform(-1.70, -0.35)
    depth = -y
    half_h = depth * TAN_HALF_V
    half_w = half_h * W / H
    x = rng.uniform(-0.85, 0.85) * half_w
    z = rng.uniform(-0.85, 0.85) * half_h
    r = 0.0026 + (rng.random() ** 2) * 0.0070
    ob = bpy.data.objects.new(f"Pollen{i:02d}", pollen_meshes[rng.randrange(3)])
    ob.location = (x, y, z)
    ob.scale = (r, r, r)
    scene.collection.objects.link(ob)
    ob.keyframe_insert("location", frame=1)
    ob.keyframe_insert("scale", frame=1)
    ob.location = (
        x + rng.uniform(-0.035, 0.035),
        y + rng.uniform(-0.03, 0.03),
        z + rng.uniform(0.05, 0.26),
    )
    rs = r * rng.uniform(0.8, 1.35)
    ob.scale = (rs, rs, rs)
    ob.keyframe_insert("location", frame=args.frames)
    ob.keyframe_insert("scale", frame=args.frames)

# --- halo (Glare / Fog Glow) au compositing ---
try:
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    rl = tree.nodes.new("CompositorNodeRLayers")
    gl = tree.nodes.new("CompositorNodeGlare")
    comp = tree.nodes.new("CompositorNodeComposite")
    for attr, val in (("glare_type", "FOG_GLOW"), ("quality", "MEDIUM"), ("threshold", 0.9), ("size", 7)):
        if hasattr(gl, attr):
            try:
                setattr(gl, attr, val)
            except Exception as exc:
                log(f"glare.{attr}: {exc}")
    for sock, val in (("Threshold", 0.9), ("Strength", 0.4), ("Size", 0.55)):
        if sock in gl.inputs:
            try:
                gl.inputs[sock].default_value = val
            except Exception as exc:
                log(f"glare[{sock}]: {exc}")
    tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
    tree.links.new(gl.outputs["Image"], comp.inputs["Image"])
    log("compositing: Fog Glow actif")
except Exception as exc:
    log(f"compositing ignore ({type(exc).__name__}: {exc})")
    scene.use_nodes = False

# --- sortie MP4 H.264 ---
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "HIGH"
scene.render.ffmpeg.ffmpeg_preset = "GOOD"
scene.render.filepath = args.out
log(f"rendu {args.frames} images {W}x{H} @24 i/s, {args.samples} pas -> {args.out}")
bpy.ops.render.render(animation=True)
log("TERMINE " + args.out)
