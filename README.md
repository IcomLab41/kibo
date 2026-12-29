# Kibo — mini-série 3D verticale (9:16) — « Les Fables de Kibo »

**Kibo**, un bébé robot dans un univers technologique et féerique ; **Lumi**, fée-luciole.
Chaque épisode est une **fable avec sa morale**, en **1 min 05 s (65,00 s = 1560 images à 24 i/s)**, vertical 9:16, **sans parole ni voix** : tout se comprend par les émotions et la musique.
**Aucun carton titre.** Les 3 premières secondes montrent Kibo dans un petit moment sans rapport avec l'événement qui suit, puis un **événement inattendu** lance l'histoire (recette islandboyjuju). Aucun texte pendant l'histoire ; seul texte à l'écran : la morale finale (≤ 8 mots), sur la fin du dernier plan.

## Où est quoi

| Emplacement | Contenu |
| :--- | :--- |
| GitHub `README.md` | ce fichier |
| GitHub `pipeline/kaggle_pilot.py` | lanceur Kaggle T4×2 : WanGP 24.01, LTX-2.5 Layout-to-Render 22B ; pour l'étape production : lit `jobs.json` du dataset, écrit `out/<id>.mp4` |
| Kaggle `icomlab/kibo-bundle` | `docs/` (scénario épisode 1, brief, référence islandboyjuju), `ref/` (4 vues de Kibo) |
| Kaggle `icomlab/kibo-pilot` | noyau prêt pour l'étape production (exécute `pipeline/kaggle_pilot.py`) |

`docs/` dans le dataset :
- `SCENARIO_EP01.md` — fable du jour de l'an « Il passait le réveillon tout seul… puis sa maison a failli exploser » : recette appliquée, fable, morale « À deux, même le noir s'allume. », variantes de morale, 2 autres pistes, script des 16 plans (image de départ / action et caméra / image de fin / son), publication ;
- `BRIEF_SCENARIO.md` — brief envoyé à Antigravity CLI (Gemini Helium High) ;
- `REFERENCE_ISLANDBOYJUJU.md` — format et recette d'islandboyjuju, exemples viraux, sources.

## État (29/12/2026)

- **Étape 1 — scénario : fable du jour de l'an, version datacenter féerique livrée**, en attente de validation.
- Étape suivante (après validation) : images clés Flow → playblast Blender → LTX-2.5 Layout-to-Render, plan par plan ; `jobs.json` et médias seront alors ajoutés au dataset.
- Les versions précédentes (format 30 s, « Étoile de Minuit », boulon-œuf « Rivet », fable de la lanterne et du baluchon) sont abandonnées et retirées du dataset.
