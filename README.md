# Kibo — mini-série 3D verticale (9:16)

**Kibo**, un bébé robot dans un univers technologique et féerique ; sa meilleure amie **Lumi**, fée-luciole.
Mini-épisodes de **1 min 05 s (65,00 s = 1560 images à 24 i/s)**, format vertical 9:16, **sans paroles ni texte à l'écran**.
Style : la recette **islandboyjuju** — drôle, émouvant, suspense, attachant (accroche dès la 1re seconde, petit en danger, gag de respiration, payoff émotionnel, cliffhanger « PART 1 »).

## Où est quoi

| Emplacement | Contenu |
| :--- | :--- |
| GitHub `README.md` | ce fichier |
| GitHub `pipeline/kaggle_pilot.py` | lanceur Kaggle T4×2 : WanGP 24.01, LTX-2.5 Layout-to-Render 22B ; pour l'étape production : lit `jobs.json` du dataset, écrit `out/<id>.mp4` |
| Kaggle `icomlab/kibo-bundle` | `docs/` (scénario épisode 1, brief, référence islandboyjuju), `ref/` (4 vues de Kibo) |
| Kaggle `icomlab/kibo-pilot` | noyau prêt pour l'étape production (exécute `pipeline/kaggle_pilot.py`) |

`docs/` dans le dataset :
- `SCENARIO_EP01.md` — épisode 1 « Il a voulu réparer un boulon cassé… et il a éclos. » : recette appliquée, 5 idées d'épisodes, scénario en 4 temps, script des 16 plans (image de départ / action et caméra / image de fin / son), publication ;
- `BRIEF_SCENARIO.md` — brief envoyé à Antigravity CLI (Gemini Helium High) ;
- `REFERENCE_ISLANDBOYJUJU.md` — format et recette d'islandboyjuju, exemples viraux, sources.

## État (29/12/2026)

- **Étape 1 — scénario : fait**, en attente de validation.
- Étape suivante (après validation) : images clés Flow → playblast Blender → LTX-2.5 Layout-to-Render, plan par plan ; `jobs.json` et médias seront alors ajoutés au dataset.
- Les essais précédents (format « fables » de 30 s, « Réveillon du jour de l'an », plan 1) sont abandonnés et retirés du dataset.
