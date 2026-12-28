# Pipeline Kibo (Colab + Kaggle)

Méthode : celle de la vidéo LTX-2.5 de Doug Hogan (playblast 3D → image d'apparence restylée → IC-LoRA
Layout-to-Render), adaptée aux GPU gratuits Colab T4 + Kaggle T4×2.

## Colab — images (look, images clés)

- Runtime T4 via l'API Colab officielle. Le poste local garde seulement le helper `tools/ccjob.py` ;
  les identifiants restent hors dépôt (`~/.config/colab/`).
- `colab_look.py` : SDXL base fp16 + LoRA `animte/pixar-sdxl-lora` (`PixarXL.safetensors`, poids 0,85),
  768×1344, 28 pas, CFG 6,5, Euler ancestral.
- Sorties : `/content/kibo/look/<nom>_<seed>.jpg` (et `.png`).
- Prompts du pilote : `kibo_ref`, `lumi_ref`, `p01_s` (image de départ du plan 1), `p01_e` (image de fin).

## Colab — préparation Layout to Render (plan 1)

1. `colab_l2r.py` installe Blender 4.5 LTS (archive officielle linux-x64, ~380 Mo, dans `/content/kibo/l2r`)
   puis lance `blender_playblast.py` :
   - scène « argile » en formes simples (Cycles GPU OptiX, 16 pas, débruitage) : Kibo agenouillé (tête, visière,
     yeux, antenne animée, cœur, bras, jambes), fleur à gauche, Lumi à droite (oscille, se penche, éternue),
     36 particules de pollen de Lumi vers la visière, push-in caméra doux ;
   - sorties : `/content/kibo/l2r/p01_layout.mp4` (H.264, 512×896, 24 i/s, 81 images = 8n+1, 3,375 s)
     et `p01_frame1.png` (image 1) ;
   - mesure T4 : 81 images en 12 min 57 s (~9,6 s par image ; horodatage UTC 17:53:28 → 18:06:25), 284 408 o.
2. Restyle de l'image 1 (« art-directed first frame ») en image d'apparence :
   - `colab_l2r.py` (étape 2) : SDXL img2img + LoRA Pixar, forces 0,62 / 0,74 / 0,86 -> `p01_look_{a,b,c}.png` ;
   - `colab_l2r_look_cn.py` : SDXL + ControlNet canny (`diffusers/controlnet-canny-sdxl-1.0`) + LoRA Pixar,
     échelle de contrôle 0,75 / 0,55 / 0,90 -> `p01_look_cn_{a,b,c}.png` ; garde la géométrie de l'image 1
     (robot, fleur, Lumi) avec le look final. Candidat retenu : `p01_look_cn_b.png` -> `p01_look.png`.
   - Planches : `results/pilot/l2r/contact_layout.jpg` et `contact_look_candidates.jpg` (dataset Kaggle).

## Colab — Blender headless (test 2.5D, historique)

- `colab_blender.py` + `blender_pushin.py` : test de faisabilité Blender (image 9:16 sur plan émissif,
  push-in ×1,28, particules, Fog Glow), 360×640, 24 images, 24 pas. Mesures : voir `results/pilot/README.md` (§3).

## Kaggle — vidéo (LTX-2.5 Layout-to-Render)

- Dataset public `icomlab/kibo-bundle` (v6) : `jobs.json`, `l2r/` (`p01_layout.mp4`, `p01_frame1.png`,
  `p01_look.png`), images clés (`p01_s.png`, `p01_e.png`), `docs/`, `results/`.
- Noyau script `icomlab/kibo-pilot` (T4×2, `machine_shape: NvidiaTeslaT4`) : `kaggle_pilot.py`.
  Adapté du notebook WanGP-Kaggle (MIT) : WanGP commit `394a418b`, profil `RTX_20`, uv.
- `kaggle_pilot.py` cherche `jobs.json` sous `/kaggle/input`, résout chaque média par son nom
  (racine, sous-dossier, archive zip/tar) pour `image_start`, `image_end`, `image_guide`, `image_refs`,
  `video_guide`, `video_guide2/3`, `video_source`, et lit le `model_type` de la tâche.
  Attention : l'API Kaggle ignore les dossiers avec `dir_mode="skip"` ; utiliser `dir_mode="zip"`.
  Noyau Kaggle **v4** = version courante de `kaggle_pilot.py` (commit `580cbcb` : `model_type` obligatoire,
  erreur si 0 clip), poussée le 28/12 vers 18:54 UTC. Restée en file ~68 min, puis démarrée à 20:02:40 UTC
  (vue RUNNING à 20:03:14) et terminée (COMPLETE constaté à 20:14:43 UTC). Mesures du journal : installation
  WanGP 139 s, chargement du modèle LTX-2.5 22B distilled int8 (`int8_convrot`) ~240 s (téléchargement
  compris), IC-LoRA Layout-to-Render 1,0 chargé, encodage du prompt 3,5 s, dénoisage phase 1 (8 pas)
  2 min 54 s, phase 2 (3 pas) ~1 min 25 s, décodage VAE ~10 s, file WanGP 1/1 en 8 min 44 s, script 690 s
  (~11,5 min). Profil MMGP 4 (LowRAM_LowVRAM), attention Sage, 2× Tesla T4, driver 580.178.04.
- Modèle `ltx2_25_22B_layout_to_render` (défauts WanGP : `video_prompt_type: "VGI"`, `guidance_phases: 2`,
  8 pas, LoRA IC-LoRA `ltx-2.5-22b-ic-lora-layout-to-render-1.0.safetensors`, multiplicateurs `1;1`,
  `ltx2_pipeline: "distilled"`). `video_guide` = playblast, `image_refs` = [image d'apparence]
  (placée en keyframe -1 dans les 2 passes). `resolution` = résolution finale ; la passe 1 tourne à moitié
  (256×448 ici) et la passe 2 à 512×896 ; `video_length: 81`, `force_fps: "control"` (24 i/s), `seed: 6165`.
  La passe 2 peut être tuilée avec `~` dans `video_prompt_type` si la VRAM manque.
  La passe 1 tourne ici à 256×448 (la vidéo utilise 960×544 → 1920×1088). Résultat vu : rendu propre à
  512×896, sans manque visible à cette taille ; prochaine option pour la netteté : 1088×1920, passe 2 tuilée (`~`).
- Sortie obtenue : `out/p01_l2r.mp4` = H.264, 512×896, 24 i/s, 81 images, 3,375 s, yuv420p, 7,19 Mb/s,
  3 092 431 o, + piste AAC stéréo 48 kHz quasi silencieuse (moyenne −34,2 dB). Copie dans le dataset v6
  (`results/pilot/l2r/`) avec images 1 et 81, planche contact et journal du noyau `kibo-pilot.log`.
- Format d'une tâche `jobs.json` (v6) :

```json
{
  "model_type": "ltx2_25_22B_layout_to_render",
  "prompt": "… (1–2 phrases : look final, pas la géométrie) …",
  "resolution": "512x896",
  "video_length": 81,
  "num_inference_steps": 8,
  "guidance_phases": 2,
  "force_fps": "control",
  "seed": 6165,
  "denoising_strength": 1.0,
  "masking_strength": 0.0,
  "input_video_strength": 1.0,
  "video_prompt_type": "VGI",
  "video_guide": "__BUNDLE__/l2r/p01_layout.mp4",
  "image_refs": ["__BUNDLE__/l2r/p01_look.png"],
  "output_filename": "p01_l2r"
}
```

- Ancien format (noyau v1/v2, remplacé) : `ltx2_25_22B_distilled`, ancrage début + fin
  (`image_prompt_type: "SE"`, `image_start`, `image_end`), sortie `p01.mp4` — jamais exécuté (noyau resté
  en file d'attente avant d'être remplacé par la v3 Layout to Render).

## Données

- `docs/ep01_shots.json` : 16 plans, 1488 images = 62,00 s à 24 i/s, prompts image début/fin + prompt vidéo.
