# Kibo — Post régie

Mini-série d'animation 3D verticale (9:16) : **Kibo**, un bébé robot dans un univers technologique et féerique.
Style et recette : islandboyjuju (drôle, émouvant, suspense, attachant). Zéro dialogue.

**Épisode 1 « DERNIÈRE ÉTINCELLE »** : 16 plans, 1488 images = 62,00 s à 24 i/s.

## Où est quoi

| Emplacement | Contenu |
| :--- | :--- |
| GitHub `docs/` | `PLAN_EP01.md` (faisabilité LTX-2.5 sur Colab + Kaggle, chaîne, budget), `EP01_BRIEF_GEMINI.md` (brief envoyé à Gemini) |
| GitHub `pipeline/` | `colab_look.py` (images, Colab T4 : SDXL + LoRA Pixar), `kaggle_pilot.py` (vidéo LTX-2.5, Kaggle T4×2), `colab_blender.py` + `blender_pushin.py` (Blender headless, Colab T4 : Cycles GPU, push-in 2.5D + particules), `README.md` |
| GitHub `results/pilot/` | Notes des pilotes (look Colab, plan 1 Kaggle, test Blender Colab) |
| Kaggle `icomlab/kibo-bundle` (public) | `docs/EP01_SCENARIO_SCRIPT.md` (scénario complet), `docs/ep01_shots.json` (16 plans, prompts), images clés, images du pilote look, test Blender, vidéo du pilote plan 1 (ajoutée dès que le noyau a fini) |

Liens : dataset https://www.kaggle.com/datasets/icomlab/kibo-bundle · noyau https://www.kaggle.com/code/icomlab/kibo-pilot

Les deux gros fichiers texte (scénario 54 Ko, `ep01_shots.json` 52 Ko) sont stockés dans le dataset Kaggle :
trop volumineux pour l'API GitHub utilisée ici.

## Pipeline en bref

1. **Colab T4** : look et images clés (SDXL base fp16 + LoRA `animte/pixar-sdxl-lora`, 768×1344, 28 pas).
2. **Kaggle T4×2** : prises LTX-2.5 (WanGP 24.01, `ltx2_25_22B_distilled`, 512×896, 8 pas, ancrage début + fin).
3. **Colab T4 (Blender headless)** : push-in 2.5D sur les images, particules, compositing (Cycles GPU OptiX).
4. Upscale IA puis montage 1080×1920 (Colab / local), QA, livraison.
