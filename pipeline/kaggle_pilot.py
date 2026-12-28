"""Kaggle script — WanGP (LTX-2.5 Layout-to-Render 22B) pour Kibo (pilote plan 1).

Base sur le notebook https://github.com/kayas881/WanGP-Kaggle (MIT), version 24.01.
Entree  : dataset icomlab/kibo-bundle (jobs.json ; medias a la racine, dans un sous-dossier ou une archive)
Sortie  : /kaggle/working/out/<id>.mp4
Chaque tache de jobs.json peut avoir son model_type et des medias : image_start, image_end,
image_refs (liste ou chaine), video_guide (playblast de layout), video_guide2/3, video_source, image_guide.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
import urllib.request
import zipfile
from pathlib import Path

T0 = time.time()
ROOT = Path("/kaggle/tmp")
RESULTS = Path("/kaggle/working/out")
WAN = ROOT / "WanGP"
PY = WAN / "env_uv/bin/python"
START_MODEL = ""  # model_type de la premiere tache de jobs.json (obligatoire)
WANGP = "394a418b73de3cd7f096e2d01089e07f608e74b3"
SOFT_LIMIT_S = 10.5 * 3600  # arret propre a un debut de tache, avant la limite Kaggle de 12 h


def log(msg):
    print(f"[{time.time() - T0:7.1f}s] {msg}", flush=True)


def find_bundle(root=Path("/kaggle/input")):
    """Dossier du dataset qui contient jobs.json (images a la racine, dans img/ ou dans une archive)."""
    for dp, dns, fns in os.walk(root):
        if "jobs.json" in fns:
            return Path(dp)
    return None


def _search_file(base, name):
    for dp, dns, fns in os.walk(base):
        if name in fns:
            return Path(dp) / name
    return None


def resolve_image(bundle, raw, extract_dir=None):
    """Trouve l'image citee par jobs.json (__BUNDLE__/img/x.png -> x.png) : dataset, img/ ou archive zip/tar."""
    name = Path(str(raw)).name
    found = _search_file(bundle, name)
    if found:
        return found
    extract_dir = Path(extract_dir) if extract_dir else ROOT / "bundle"
    extract_dir.mkdir(parents=True, exist_ok=True)
    for archive in sorted(bundle.rglob("*")):
        if not archive.is_file():
            continue
        target = extract_dir / archive.stem
        low = archive.name.lower()
        try:
            if low.endswith(".zip"):
                with zipfile.ZipFile(archive) as zf:
                    zf.extractall(target)
            elif low.endswith((".tar", ".tgz", ".tar.gz")):
                with tarfile.open(archive) as tf:
                    try:
                        tf.extractall(target, filter="data")
                    except TypeError:
                        tf.extractall(target)
            else:
                continue
        except (zipfile.BadZipFile, tarfile.TarError, OSError):
            continue
        found = _search_file(target, name)
        if found:
            return found
    return None


def main():
    bundle = find_bundle()
    if bundle is None:
        listing = sorted(str(p) for p in Path("/kaggle/input").glob("**/*"))[:40] if Path("/kaggle/input").exists() else []
        raise RuntimeError("dataset kibo-bundle introuvable (jobs.json) ; /kaggle/input = " + ", ".join(listing))
    log(f"bundle: {bundle} ; contenu: {sorted(p.name for p in bundle.iterdir())[:12]}")
    jobs = json.loads((bundle / "jobs.json").read_text(encoding="utf-8"))
    media_keys = ("image_start", "image_end", "image_guide", "image_refs",
                  "video_guide", "video_guide2", "video_guide3", "video_source")
    for job in jobs:
        for key in media_keys:
            raw = job.get(key)
            if not raw:
                continue
            vals = raw if isinstance(raw, list) else [raw]
            found = []
            for v in vals:
                path = resolve_image(bundle, v)
                if path is None:
                    raise RuntimeError(f"media {v} introuvable dans le dataset {bundle}")
                found.append(str(path))
                log(f"{key}: {v} -> {path}")
            job[key] = found if isinstance(raw, list) else found[0]
    if not jobs or not jobs[0].get("model_type"):
        raise RuntimeError("jobs.json doit contenir au moins une tache avec model_type")
    start_model = str(jobs[0]["model_type"])
    models = sorted({str(j.get("model_type", start_model)) for j in jobs})
    log("modeles: " + ", ".join(models))
    jobs_path = Path("/kaggle/working/jobs_final.json")
    jobs_path.write_text(json.dumps(jobs, ensure_ascii=False, indent=1), encoding="utf-8")
    log(f"{len(jobs)} taches : {[j['output_filename'] for j in jobs]}")

    for setting in [s for s in os.environ if s.startswith(("PYTHON", "MPL", "UV_", "PIP_"))]:
        del os.environ[setting]
    os.environ["PYTHONUNBUFFERED"] = "1"

    gpus = subprocess.run("nvidia-smi --query-gpu=name,driver_version --format=csv,noheader", shell=True, capture_output=True, text=True).stdout.strip().splitlines()
    log(f"GPU: {gpus}")
    if not gpus:
        raise RuntimeError("aucun GPU")
    name, driver = gpus[0].split(", ")
    if int(driver.split(".")[0]) < 580:
        raise RuntimeError(f"driver NVIDIA {driver} trop ancien (PyTorch de WanGP demande 580 ou plus)")
    urllib.request.urlopen("https://pypi.org/simple/uv/", timeout=15)
    ROOT.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    log(f"{len(gpus)} x {name}, driver {driver}, {shutil.disk_usage(ROOT).free / 1e9:.0f} Go libres")

    # --- installation WanGP (comme le notebook WanGP-Kaggle) ---
    if subprocess.run("command -v uv > /dev/null", shell=True).returncode != 0:
        subprocess.run("pip install -q uv", shell=True, check=True)
    setup_dir = ROOT / "wangp_setup"
    setup_dir.mkdir(parents=True, exist_ok=True)
    if not (WAN / "envs.json").exists():
        log("clone WanGP ...")
        subprocess.run(f"git init -q {WAN} && git -C {WAN} fetch -q --depth 1 https://github.com/deepbeepmeep/WanGP {WANGP} && git -C {WAN} -c advice.detachedHead=false checkout -qf FETCH_HEAD", shell=True, check=True)
        log("installation WanGP (profil RTX_20) ...")
        installer = subprocess.Popen(
            [sys.executable, "setup.py", "install", "--env", "uv", "--auto", "--profile", "RTX_20"], cwd=WAN,
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )
        messages = []
        for line in installer.stdout:
            messages.append(line)
            if re.match(r"\[\d/\d\]", line):
                print(line.strip(), flush=True)
        if installer.wait():
            raise RuntimeError("installation WanGP en echec:\n" + "".join(messages[-40:]))
    for mt in models:
        if not (WAN / "defaults" / f"{mt}.json").exists():
            raise RuntimeError(f"WanGP n'a pas de modele {mt}")
    log("uv triton fix ...")
    subprocess.run(f"uv pip install -q --no-deps --python {PY} 'triton>=3.2,<3.3'", shell=True)

    test_code = """
import torch
import torch.nn.functional as F
for i in range(torch.cuda.device_count()):
    a = torch.randn(2048, 2048, device=f"cuda:{i}", dtype=torch.float16)
    assert torch.isfinite(a @ a / 2048).all(), f"GPU {i} returned broken numbers"
print("PyTorch", torch.__version__, "works on", torch.cuda.get_device_name(0))
try:
    from shared.sage1_core import attention
    k = torch.randn(1, 6144, 12, 128, device="cuda", dtype=torch.float16)
    q, v = k + 0.3 * torch.randn_like(k), torch.randn_like(k)
    exact = F.scaled_dot_product_attention(*(x.transpose(1, 2) for x in (q, k, v))).transpose(1, 2)
    quick = attention([q, k, v])
    match = F.cosine_similarity(exact.float().flatten(), quick.float().flatten(), 0).item()
    print(f"Fast attention: {'on' if match > 0.98 else 'off'} ({match:.1%} match)")
except Exception as problem:
    print(f"Fast attention: off ({type(problem).__name__}: {str(problem)[:300]})")
"""
    test = subprocess.run([str(PY), "-c", test_code], cwd=WAN, capture_output=True, text=True)
    if test.returncode:
        raise RuntimeError("PyTorch GPU en echec:\n" + test.stderr[-2000:])
    print(test.stdout.strip(), flush=True)
    fast_attention = "Fast attention: on" in test.stdout
    if not fast_attention:
        subprocess.run(f"uv pip install -q --no-deps --python {PY} triton==3.6.0", shell=True)

    settings = json.loads((WAN / "wgp_config.json").read_text())
    settings["last_model_type"] = start_model
    settings["show_all_model_filter"], settings["model_output_filter"] = True, "all"
    settings["attention_mode"] = "sage" if fast_attention else "sdpa"
    settings["transformer_quantization"] = "int8"
    settings["text_encoder_quantization"] = "int8"
    for kind in ("save_path", "image_save_path", "audio_save_path", "mesh_save_path"):
        settings[kind] = str(RESULTS)
    (WAN / "wgp_config.json").write_text(json.dumps(settings, indent=4))
    log(f"config OK (attention={settings['attention_mode']})")

    # --- essai a blanc ---
    log("dry-run ...")
    dry = subprocess.run([str(PY), "wgp.py", "--process", str(jobs_path), "--dry-run"], cwd=WAN, capture_output=True, text=True)
    tail = "\n".join((dry.stdout + "\n" + dry.stderr).splitlines()[-40:])
    print(tail, flush=True)
    if dry.returncode:
        log("AVERTISSEMENT: dry-run en echec, le rendu continue (les taches invalides seront sautees)")

    # --- rendu ---
    log("lancement du rendu ...")
    proc = subprocess.Popen(
        [str(PY), "wgp.py", "--process", str(jobs_path), "--output-dir", str(RESULTS)], cwd=WAN,
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1,
    )
    task_re = re.compile(r"^\[Task (\d+)/(\d+)\]")
    stopped = False
    for line in proc.stdout:
        print(line, end="", flush=True)
        m = task_re.match(line)
        if m and int(m.group(1)) > 1 and time.time() - T0 > SOFT_LIMIT_S:
            log(f"budget de temps atteint ({time.time() - T0:.0f} s) : arret propre avant la tache {m.group(1)}/{m.group(2)}")
            stopped = True
            time.sleep(5)  # laisse la sauvegarde du clip precedent se terminer
            proc.terminate()
            try:
                proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                proc.kill()
            break
    code = proc.wait()
    log(f"wgp termine, code {code}" + (" (arret budget)" if stopped else ""))
    out_files = sorted(str(p.relative_to(RESULTS)) + f" ({p.stat().st_size // 1024} Ko)" for p in RESULTS.rglob("*") if p.is_file())
    log("fichiers: " + ", ".join(out_files))
    n_out = len(list(RESULTS.rglob("*.mp4")))
    if n_out == 0 and not stopped:
        raise RuntimeError(f"WanGP a echoue sans produire de clip (code {code})")
    if code != 0 and not stopped:
        log(f"AVERTISSEMENT: WanGP code {code}, mais {n_out} clip(s) present(s)")


if __name__ == "__main__":
    main()
