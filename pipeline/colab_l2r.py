"""Colab T4 — préparation du plan 1 selon la méthode Layout to Render (vidéo LTX-2.5, Doug Hogan).

1. Blender headless (Cycles GPU) : playblast gris 512×896, 24 i/s, 81 images (8n+1) -> p01_layout.mp4 + p01_frame1.png
2. SDXL base fp16 + LoRA Pixar : restyle de l'image 1 du playblast (img2img) -> p01_look_*.png
   (l'image d'apparence « art-directed first frame » de la méthode).

Lancement : python /content/kibo/colab_l2r.py   (log : /content/kibo/l2r.log)
"""
import argparse
import glob
import os
import re
import subprocess
import tarfile
import time
import urllib.request

T0 = time.time()
BASE = "/content/kibo/l2r"
SERIES = "Blender4.5"


def log(msg):
    print(f"[{time.time() - T0:6.1f}s] {msg}", flush=True)


def install_blender():
    found = sorted(glob.glob(BASE + "/blender-*-linux-x64/blender"))
    if found:
        return found[0]
    index = f"https://download.blender.org/release/{SERIES}/"
    html = urllib.request.urlopen(index, timeout=60).read().decode("utf-8", "ignore")
    names = set(re.findall(r"blender-4\.\d+\.\d+-linux-x64\.tar\.xz", html))
    if not names:
        raise RuntimeError("aucune archive Blender linux-x64 trouvee dans " + index)
    name = max(names, key=lambda s: [int(x) for x in s.split("-")[1].split(".")])
    archive = os.path.join(BASE, name)
    log("telechargement " + index + name)
    t = time.time()
    urllib.request.urlretrieve(index + name, archive)
    log(f"telecharge {os.path.getsize(archive) / 1e6:.0f} Mo en {time.time() - t:.0f}s")
    with tarfile.open(archive) as tf:
        tf.extractall(BASE, filter="data")
    os.remove(archive)
    found = sorted(glob.glob(BASE + "/blender-*-linux-x64/blender"))
    if not found:
        raise RuntimeError("blender introuvable apres extraction")
    return found[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", type=int, default=81)
    ap.add_argument("--res", default="512x896")
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--seed", type=int, default=6165)
    args = ap.parse_args()
    os.makedirs(BASE, exist_ok=True)
    gpu = subprocess.run(
        "nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader",
        shell=True, capture_output=True, text=True,
    ).stdout.strip()
    log("GPU: " + gpu.replace("\n", " | "))
    if not gpu:
        raise RuntimeError("aucun GPU sur ce runtime")

    here = os.path.dirname(os.path.abspath(__file__))
    script = os.path.join(here, "blender_playblast.py")
    if not os.path.exists(script):
        raise RuntimeError("blender_playblast.py manquant a cote de colab_l2r.py")

    # --- 1. playblast gris (layout) ---
    layout = BASE + "/p01_layout.mp4"
    frame1 = BASE + "/p01_frame1.png"
    blender = install_blender()
    ver = subprocess.run([blender, "--version"], capture_output=True, text=True).stdout.splitlines()
    log("Blender: " + (ver[0] if ver else "?"))
    cmd = [
        blender, "-b", "--factory-startup", "--python", script, "--",
        "--out", layout, "--still", frame1, "--frames", str(args.frames),
        "--res", args.res, "--samples", str(args.samples),
    ]
    t = time.time()
    rlog = BASE + "/playblast.log"
    with open(rlog, "w") as fh:
        rc = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT).returncode
    log(f"playblast code {rc} en {time.time() - t:.0f}s")
    tail = open(rlog, errors="ignore").read().splitlines()[-8:]
    print("\n".join(tail), flush=True)
    if rc != 0 or not os.path.exists(layout):
        raise RuntimeError("playblast en echec (voir " + rlog + ")")
    log(f"layout {os.path.getsize(layout) // 1024} Ko ; frame1 {os.path.getsize(frame1) // 1024} Ko")

    # --- 2. restyle de l'image 1 (SDXL img2img + LoRA Pixar) ---
    import torch
    from diffusers import EulerAncestralDiscreteScheduler, StableDiffusionXLImg2ImgPipeline
    from PIL import Image

    PROMPT = (
        "breathtaking 3D image in the pixar style, pixar-style, cute chubby baby robot with pearl-white shell, "
        "mint-teal belly, copper antenna with glowing tip, glowing golden heart on chest, kneeling on lush moss "
        "before a glowing glass flower with brass gears, tiny glowing fairy sprite with stained-glass wings "
        "hovering at his face, golden pollen sparkles, golden-hour light, bokeh, vertical"
    )
    NEG = ("noisy, sloppy, messy, grainy, photo, realistic, text, watermark, logo, "
           "extra limbs, deformed, blurry, ugly, low quality")
    W, H = (int(v) for v in args.res.lower().split("x"))
    log("chargement SDXL img2img ...")
    pipe = StableDiffusionXLImg2ImgPipeline.from_pretrained(
        "stabilityai/stable-diffusion-xl-base-1.0",
        torch_dtype=torch.float16,
        variant="fp16",
        use_safetensors=True,
        add_watermarker=False,
    )
    pipe.scheduler = EulerAncestralDiscreteScheduler.from_config(pipe.scheduler.config)
    pipe.load_lora_weights("animte/pixar-sdxl-lora", weight_name="PixarXL.safetensors", adapter_name="pixar")
    pipe.set_adapters(["pixar"], adapter_weights=[0.85])
    pipe.to("cuda")
    init = Image.open(frame1).convert("RGB").resize((W, H))
    log("SDXL pret")
    for tag, strength in (("a", 0.62), ("b", 0.74), ("c", 0.86)):
        g = torch.Generator(device="cuda").manual_seed(args.seed)
        img = pipe(
            prompt=PROMPT, negative_prompt=NEG, image=init, strength=strength,
            guidance_scale=6.5, num_inference_steps=30, generator=g,
        ).images[0]
        out = f"{BASE}/p01_look_{tag}.png"
        img.save(out)
        log(f"img2img {tag} (strength {strength}) -> {out}")

    for f in ("p01_layout.mp4", "p01_frame1.png", "p01_look_a.png", "p01_look_b.png", "p01_look_c.png"):
        p = os.path.join(BASE, f)
        if os.path.exists(p):
            log(f"SORTIE {f} ({os.path.getsize(p) // 1024} Ko)")
    log("TERMINE")


if __name__ == "__main__":
    main()
