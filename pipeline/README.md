# pipeline

- `kaggle_pilot.py` — lanceur Kaggle T4×2 : WanGP 24.01, `ltx2_25_22B_layout_to_render` (IC-LoRA Layout-to-Render 1.0), 2 phases, 8 pas, 512×896. Lit `jobs.json` du dataset `icomlab/kibo-bundle`, écrit `out/<id>.mp4`. Sert à l'étape production (prises vidéo des plans), après validation du scénario.

## État (29/12/2026)

Étape 1 : scénario seulement (voir `docs/SCENARIO_EP01.md` dans le dataset `icomlab/kibo-bundle`). Les scripts des essais précédents (format « fables » 30 s : look SDXL, playblast/L2R du plan 1) ont été retirés du dataset et ne sont plus utilisés.
