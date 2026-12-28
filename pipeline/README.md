# pipeline

- `kaggle_pilot.py` — lanceur Kaggle T4×2 : WanGP 24.01, `ltx2_25_22B_layout_to_render` (IC-LoRA Layout-to-Render 1.0), 2 phases, 8 pas, 512×896. Lit `jobs.json` du dataset `icomlab/kibo-bundle`, écrit `out/<id>.mp4`.

Les scripts des anciens essais (look SDXL sur Colab, playblast et L2R de l'ancien épisode) ont été retirés le 28/12/2026.
Le playblast Blender du nouveau format (plan 1) est dans le dataset : `pipeline/blender_playblast.py`, `pipeline/run_playblast.py`.
