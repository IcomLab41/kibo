# Kibo — Les Fables de Kibo

Mini-série d'animation 3D verticale (9:16, 24 i/s) pour enfants de 3 à 7 ans.
Chaque épisode est une **fable de 30,00 s (720 images, 8 plans) sans paroles**, avec une morale courte.
Univers : **technologique et féerique** — cuivre, engrenages, ampoules et lucioles, poussière d'étoiles.
Héros : **Kibo** (petit robot blanc perle et bleu canard) et **Lumi** (fée-luciole aux ailes de vitrail).

**Épisode 1 « Le Réveillon du jour de l'an »** — morale : « Ensemble, notre lumière brille plus fort. »
8 plans : 89 + 89 + 97 + 89 + 89 + 89 + 97 + 81 = 720 images = 30,000 s.

## Où est quoi

| Emplacement | Contenu |
| :--- | :--- |
| GitHub `README.md` | ce fichier |
| GitHub `pipeline/kaggle_pilot.py` | lanceur Kaggle T4×2 : WanGP 24.01, `ltx2_25_22B_layout_to_render`, lit `jobs.json` du dataset, écrit `out/<id>.mp4` |
| Kaggle `icomlab/kibo-bundle` (public) | `jobs.json`, `l2r/` (playblast + image d'apparence), `flow/` (images clés Flow du plan 1), `ref/` (4 vues de Kibo), `docs/`, `pipeline/` (scripts du playblast), `results/` (clips du plan 1 + aperçus) |
| Kaggle `icomlab/kibo-pilot` | noyau qui exécute `pipeline/kaggle_pilot.py` sur le dataset |

`docs/` dans le dataset :
- `FORMAT_FABLES.md` — format de la série (5 temps, 10 règles d'or, bible des personnages, 10 idées d'épisodes) ;
- `EP01_REVEILLON.md` — fable, morale, tableau des 8 plans, storyboard détaillé ;
- `ep01_reveillon_shots.json` — pour chaque plan : images, beat, action, prompts EN `image_start_prompt`, `image_end_prompt`, `video_prompt` ;
- `EP01_REVEILLON_BRIEF.md` — brief envoyé à Antigravity CLI (Gemini Helium High) pour écrire la série et l'épisode 1.

Liens : dataset https://www.kaggle.com/datasets/icomlab/kibo-bundle · noyau https://www.kaggle.com/code/icomlab/kibo-pilot

## Pipeline d'un plan (méthode Layout-to-Render)

1. **Images clés (Flow, Nano Banana 3, 9:16)** : `image_start` et `image_end` du plan, avec l'ingrédient « Kibo Personnage » pour garder le design.
2. **Playblast Blender** (Colab T4, Cycles GPU, argile gris, 512×896, 24 i/s, 8n+1 images) : décor, Kibo, Lumi, caméra du plan.
3. **Rendu LTX-2.5 Layout-to-Render** (Kaggle T4×2) : `video_guide` = playblast, `image_refs` = image d'apparence (image clé de départ), `image_end` = image clé de fin ; prompt = look + action ; 8 pas, 2 phases, 512×896.

## Plan 1 « La terrasse en fête » (89 images, 3,708 s)

Images clés Flow (2 candidats par image) :
- `flow/p01_start.png` (choisie) : Kibo fier près du socle de l'Étoile de Minuit, Lumi au-dessus du globe, cadran vers minuit ;
- `flow/p01_end.png` (choisie) : Kibo mains ouvertes d'admiration, Lumi tourbillonne au-dessus du globe avec un filet de bulles dorées ;
- `flow/p01_start_b.png`, `flow/p01_end_b.png` : candidats non retenus.

Playblast Blender (argile, 89 images, 512×896, 24 i/s) :
- `l2r/p01_layout.mp4` (version finale) : Kibo pose sa main près du globe, sautille, puis lève ses deux mains ouvertes en regardant Lumi ; Lumi monte au-dessus du globe et laisse un filet de bulles ; léger travelling d'approche ;
- `l2r/p01_layout_v1.mp4` : premier jet (Kibo garde la main près du globe) ;
- scripts : `pipeline/blender_playblast.py`, `pipeline/run_playblast.py`.

Rendu LTX-2.5 Layout-to-Render (Kaggle, noyau `icomlab/kibo-pilot` v6, 8 pas, 2 phases, seed 3102, 11 min 43 s) :
- `jobs.json` : `video_guide` = playblast, `image_refs` = `l2r/p01_look.png` (image clé de départ en 512×896), `image_end` = `flow/p01_end.png` ;
- `results/p01_l2r.mp4` : **rendu final du plan 1** (H.264, 512×896, 24 i/s, 89 images, 3,708 s, 6,2 Mo) — aperçus : `results/p01_l2r_f01.jpg`, `_f45.jpg`, `_f60.jpg`, `_f89.jpg`, `_sheet.jpg`, `_sheet_mid.jpg` ;
- `results/p01_l2r_v1.mp4` + `jobs_v1.json` : premier rendu (sans image de fin, l'action s'arrêtait à la main près du globe), conservé pour comparaison.

Reste à faire pour le plan complet : carton titre « KIBO » (< 0,8 s) en post-production, retirer la piste audio silencieuse au montage, upscale 1080×1920.
