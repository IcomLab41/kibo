"""Colab T4 — Blender headless (Cycles GPU) : installation + rendu test Kibo.

Installe la derniere version 4.5 LTS de Blender (archive officielle linux-x64) dans
/content/kibo/blender, puis rend un push-in 2.5D sur une image Kibo avec particules dorees.
Le GPU Colab (T4) fait le rendu Cycles (OptiX ou CUDA) ; aucun rendu sur le PC.

Usage : python /content/kibo/colab_blender.py [--image ...] [--frames 24] [--res 360x640] [--samples 24]
Sortie : /content/kibo/blender/kibo_pushin.mp4 (log : /content/kibo/blender/render.log)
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
BASE = "/content/kibo/blender"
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
    os.makedirs(BASE, exist_ok=True)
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
    ap.add_argument("--image", default=BASE + "/input.jpg")
    ap.add_argument("--out", default=BASE + "/kibo_pushin.mp4")
    ap.add_argument("--frames", type=int, default=24)
    ap.add_argument("--res", default="360x640")
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    os.makedirs(BASE, exist_ok=True)
    gpu = subprocess.run(
        "nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader",
        shell=True, capture_output=True, text=True,
    ).stdout.strip()
    log("GPU: " + gpu.replace("\n", " | "))
    if not gpu:
        raise RuntimeError("aucun GPU sur ce runtime")
    if not os.path.exists(args.image):
        raise RuntimeError("image absente: " + args.image)
    blender = install_blender()
    ver = subprocess.run([blender, "--version"], capture_output=True, text=True).stdout.splitlines()
    log("Blender: " + (ver[0] if ver else "?"))
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "blender_pushin.py")
    if not os.path.exists(script):
        raise RuntimeError("blender_pushin.py manquant a cote de colab_blender.py")
    log_path = BASE + "/render.log"
    cmd = [
        blender, "-b", "--factory-startup", "--python", script, "--",
        "--image", args.image, "--out", args.out, "--frames", str(args.frames),
        "--res", args.res, "--samples", str(args.samples), "--seed", str(args.seed),
    ]
    t = time.time()
    with open(log_path, "w") as fh:
        rc = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT).returncode
    log(f"blender code {rc} en {time.time() - t:.0f}s")
    tail = open(log_path, errors="ignore").read().splitlines()[-20:]
    print("\n".join(tail), flush=True)
    if rc != 0:
        raise RuntimeError("rendu Blender en echec (voir " + log_path + ")")
    outs = sorted(glob.glob(os.path.splitext(args.out)[0] + "*.mp4"))
    for f in outs:
        log(f"SORTIE {f} ({os.path.getsize(f) / 1024:.0f} Ko)")
    if not outs:
        raise RuntimeError("aucun mp4 produit")
    log("TERMINE")


if __name__ == "__main__":
    main()
