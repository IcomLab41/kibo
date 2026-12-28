# Pilotes Kibo — résultats (28/12/2026)

## 1. Look Kibo + Lumi — Colab T4 (SDXL base fp16 + LoRA Pixar 0,85, 768×1344, 28 pas, CFG 6,5)

28 images en 3 séries (fichiers dans le dataset Kaggle `icomlab/kibo-bundle`, `results/pilot/`) :

| Série | Images | Prompts | Constat |
| :--- | :--- | :--- | :--- |
| v1 | 8 (`look_v1/`) | longs (~100 mots) | Mignon, style Pixar OK, mais design qui dérive : couronnes, œil unique, visage humain ; Lumi ressemble à une fée-clochette |
| v2 | 8 (`look_v2/`) | courts (≤ 77 tokens CLIP) | Kibo à visière noire et deux yeux lumineux (`kibo_ref_4245`, `p01_s_6163`) ; Lumi fée-luciole insecte (`lumi_ref_5153`) ; `p01_e` retombe sur un visage de bébé humain |
| v3 | 4 (`look_v3/`) | plan 1 resserré | **`p01_s_6165`** : Kibo visière noire + deux yeux cyan, assis sur la mousse parmi les pâquerettes — le plus proche de la bible ; **`p01_e_7176`** : Kibo visière couverte de pollen doré, antenne dressée, paillettes |

Planches contact : `contact_look_v1.jpg`, `contact_look_v2.jpg`, `contact_look_v3.jpg`.

Limites constatées : SDXL n'affiche pas les deux personnages ensemble (Lumi absente des images du plan 1),
les yeux sortent cyan ou sombres au lieu d'ambre, et les prompts « surprise » humanisent le visage.
Pistes : prompts ≤ 77 tokens, négatifs `human, baby, crown`, plusieurs seeds, ou un modèle à meilleure
adhérence (Flux) pour les images clés de production.

## 2. Plan 1 (LTX-2.5) — Kaggle T4×2

- Dataset `icomlab/kibo-bundle` (v2) : `jobs.json`, `img/p01_s.png` (seed 6165), `img/p01_e.png` (seed 7176).
- Noyau `icomlab/kibo-pilot` : `pipeline/kaggle_pilot.py` (WanGP 24.01, `ltx2_25_22B_distilled`, 512×896, 81 images, 8 pas, seed 4242, `SE`).
- Statut : poussé le 28/12 à 14:53 UTC, en file d'attente GPU.
