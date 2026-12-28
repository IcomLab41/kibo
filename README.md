# Kibo — Post régie

Mini-série d'animation 3D verticale (9:16) : **Kibo**, un bébé robot dans un univers technologique et féerique.
Style et recette : islandboyjuju (drôle, émouvant, suspense, attachant). Zéro dialogue.

**Épisode 1 « DERNIÈRE ÉTINCELLE »** : 16 plans, 1488 images = 62,00 s à 24 i/s.

## Où est quoi

| Emplacement | Contenu |
| :--- | :--- |
| GitHub `docs/` | `PLAN_EP01.md` (faisabilité, chaîne, budget), `EP01_BRIEF_GEMINI.md` (brief envoyé à Gemini) |
| GitHub `pipeline/` | `colab_look.py` (images, Colab T4 : SDXL + LoRA Pixar), `colab_l2r.py` + `blender_playblast.py` (playblast gris Blender du plan 1), `colab_l2r_look_cn.py` (restyle de l'image 1 : SDXL ControlNet canny + LoRA Pixar), `kaggle_pilot.py` (vidéo LTX-2.5 Layout-to-Render, Kaggle T4×2), `colab_blender.py` + `blender_pushin.py` (test Blender 2.5D), `README.md` |
| GitHub `results/pilot/` | Notes des pilotes (look Colab, plan 1 Kaggle Layout to Render, test Blender) |
| Kaggle `icomlab/kibo-bundle` (public) | `jobs.json`, `l2r/` (playblast + image d'apparence), images clés, `docs/EP01_SCENARIO_SCRIPT.md` + `docs/ep01_shots.json` (16 plans, prompts), images du pilote look, test Blender, résultat du pilote plan 1 |

Liens : dataset https://www.kaggle.com/datasets/icomlab/kibo-bundle · noyau https://www.kaggle.com/code/icomlab/kibo-pilot

Les deux gros fichiers texte (scénario 54 Ko, `ep01_shots.json` 52 Ko) sont stockés dans le dataset Kaggle :
trop volumineux pour l'API GitHub utilisée ici.

## Pipeline en bref (méthode de la vidéo LTX-2.5 × Doug Hogan)

1. **Colab T4 — look** : SDXL base fp16 + LoRA `animte/pixar-sdxl-lora`, 768×1344 : design de Kibo, Lumi, images clés.
2. **Colab T4 — préparation Layout to Render** : playblast gris Blender (Cycles GPU, 512×896, 24 i/s, 81 images)
   du plan 1 (Kibo, fleur, Lumi, éclosion de pollen, antenne, push-in) + **image d'apparence** = image 1 du
   playblast restylée par SDXL (ControlNet canny + LoRA Pixar).
3. **Kaggle T4×2 — plan peint** : WanGP 24.01, `ltx2_25_22B_layout_to_render` (IC-LoRA Layout-to-Render 1,0,
   2 phases, 8 pas, CFG 1, 8n+1 images, dimensions multiples de 64) : `video_guide` = playblast,
   `image_refs` = image d'apparence ; le prompt décrit le rendu final (look), pas la géométrie.
   Mesure du 28/12 : noyau 11,5 min (rendu WanGP 8 min 44 s) ; clip `p01_l2r.mp4` 512×896, 24 i/s, 81 images.
4. Étapes suivantes : upscale IA, montage 1080×1920, étalonnage chaud SDR, QA, livraison
   (Alpha Gen et SDR→HDR/EXR ne sont pas repris, voir `docs/PLAN_EP01.md`).
