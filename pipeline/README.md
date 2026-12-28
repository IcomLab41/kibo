# Pipeline Kibo (Colab + Kaggle)

## Colab — images (look, images clés)

- Runtime T4 via l'API Colab officielle. Le poste local garde seulement le helper `tools/ccjob.py` ;
  les identifiants restent hors dépôt (`~/.config/colab/`).
- `colab_look.py` : SDXL base fp16 + LoRA `animte/pixar-sdxl-lora` (`PixarXL.safetensors`, poids 0,85),
  768×1344, 28 pas, CFG 6,5, Euler ancestral.
- Sorties : `/content/kibo/look/<nom>_<seed>.jpg` (et `.png`).
- Prompts du pilote : `kibo_ref`, `lumi_ref`, `p01_s` (image de départ du plan 1), `p01_e` (image de fin).

## Kaggle — vidéo (LTX-2.5)

- Dataset privé `icomlab/kibo-bundle` : `jobs.json` + `img/*.png`.
- Noyau script `icomlab/kibo-pilot` (T4×2, `machine_shape: NvidiaTeslaT4`) : `kaggle_pilot.py`.
  Adapté du notebook WanGP-Kaggle (MIT) : WanGP commit `394a418b`, profil `RTX_20`, uv.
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
  "image_start": "__BUNDLE__/img/p01_s.png",
  "image_end": "__BUNDLE__/img/p01_e.png",
  "output_filename": "p01"
}
```

## Données

- `docs/ep01_shots.json` : 16 plans, 1488 images = 62,00 s à 24 i/s, prompts image début/fin + prompt vidéo.
