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
| Kaggle `icomlab/kibo-bundle` (public) | `jobs.json`, `l2r/` (playblast + image d'apparence), `flow/` (images clés Flow du plan 1), `ref/` (4 vues de Kibo), `docs/`, `pipeline/` (scripts du playblast), `results/` (clip du plan 1 + aperçus) |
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
3. **Image d'apparence** : l'image clé de départ (ou l'image 1 du playblast restylée) qui fixe le look.
4. **Rendu LTX-2.5 Layout-to-Render** (Kaggle T4×2) : `video_guide` = playblast, `image_refs` = image d'apparence, prompt = look + action ; 8 pas, 2 phases, CFG 1, 512×896.

## Plan 1 « La terrasse en fête » (89 images, 3,708 s)

- `flow/p01_start.png` : Kibo fier près du socle de l'Étoile de Minuit, Lumi au-dessus du globe, cadran vers minuit.
- `flow/p01_end.png` : Kibo mains ouvertes d'admiration, Lumi tourbillonne avec un filet de bulles dorées.
- `l2r/p01_layout.mp4` : playblast argile (posé, sauts de Kibo, vol de Lumi, bulles, léger travelling d'approche).
- `l2r/p01_look.png` : image d'apparence (image clé de départ, 512×896).
- `jobs.json` : tâche `p01_l2r` → `out/p01_l2r.mp4`.
- `results/p01_l2r.mp4` : **rendu final du plan 1** (H.264, 512×896, 24 i/s, 89 images, 3,708 s, 5,1 Mo).
  Noyau `icomlab/kibo-pilot` v5 : 9 min 43 s de rendu WanGP, seed 3101. Aperçus : `results/p01_l2r_f01.jpg`, `_f45.jpg`, `_f89.jpg`, `_sheet.jpg`.
