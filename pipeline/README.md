# Pipeline Kibo (Colab + Kaggle)

## Colab — images (look, images clés)

- Runtime T4 via l'API Colab officielle. Le poste local garde seulement le helper `tools/ccjob.py` ;
  les identifiants restent hors dépôt (`~/.config/colab/`).
- `colab_look.py` : SDXL base fp16 + LoRA `animte/pixar-sdxl-lora` (`PixarXL.safetensors`, poids 0,85),
  768×1344, 28 pas, CFG 6,5, Euler ancestral.
- Sorties : `/content/kibo/look/<nom>_<seed>.jpg` (et `.png`).
- Prompts du pilote : `kibo_ref`, `lumi_ref`, `p01_s` (image de départ du plan 1), `p01_e` (image de fin).

## Colab — Blender headless (Cycles GPU)

- `colab_blender.py` : télécharge et installe la dernière version 4.5 LTS de Blender (archive officielle
  linux-x64, ~380 Mo) dans `/content/kibo/blender`, puis lance le rendu. Mesuré sur Colab T4 :
  téléchargement + extraction 30 s, Blender 4.5.18 LTS, moteur Cycles sur GPU **OptiX** (repli CUDA).
- `blender_pushin.py` : scène 2.5D — image 9:16 sur un plan émissif, caméra en push-in (zoom ×1,28),
  particules de pollen dorées (sphères émissives animées), halo Fog Glow au compositing.
- Usage : envoyer `blender_pushin.py` à côté de `colab_blender.py`, puis
  `python /content/kibo/colab_blender.py --image /content/kibo/blender/input.jpg --frames 24 --res 360x640 --samples 24`.
- Sortie : `/content/kibo/blender/kibo_pushin.mp4` (H.264, 24 i/s) et `render.log`.
- Mesures T4 (360×640, 24 pas, débruitage) : ~5,5 s par image, 24 images en 132 s (Blender déjà installé).
  Prévoir ~4× pour du 512×896 (~20 s/image, 81 images ≈ 27 min) et plus pour des scènes 3D lourdes.
- Limite : EEVEE n'est pas testé (rendu headless non garanti) ; le test porte sur une image fixe (2.5D),
  pas sur un personnage 3D animé.

## Kaggle — vidéo (LTX-2.5)

- Dataset public `icomlab/kibo-bundle` : `jobs.json`, images clés à la racine (`p01_s.png`, `p01_e.png`),
  `docs/` (scénario, `ep01_shots.json`) et `results/` (images du pilote look, test Blender, vidéos).
- Noyau script `icomlab/kibo-pilot` (T4×2, `machine_shape: NvidiaTeslaT4`) : `kaggle_pilot.py`.
  Adapté du notebook WanGP-Kaggle (MIT) : WanGP commit `394a418b`, profil `RTX_20`, uv.
- `kaggle_pilot.py` cherche `jobs.json` sous `/kaggle/input` et résout chaque image par son nom :
  racine du dataset, `img/`, ou archive zip/tar. Attention : l'API Kaggle ignore les dossiers avec
  `dir_mode="skip"` ; utiliser `dir_mode="zip"` (Kaggle extrait les archives).
- Modèle `ltx2_25_22B_distilled`, `512x896`, 8 pas, `image_prompt_type: "SE"` (image de début + image de fin).
- Sorties : `/kaggle/working/out/p01.mp4`.
- Format d'une tâche `jobs.json` :

```json
{
  "model_type": "ltx2_25_22B_distilled",
  "prompt": "…",
  "resolution": "512x896",
  "video_length": 81,
  "num_inference_steps": 8,
  "seed": 4242,
  "image_prompt_type": "SE",
  "image_start": "__BUNDLE__/p01_s.png",
  "image_end": "__BUNDLE__/p01_e.png",
  "output_filename": "p01"
}
```

## Données

- `docs/ep01_shots.json` : 16 plans, 1488 images = 62,00 s à 24 i/s, prompts image début/fin + prompt vidéo.
