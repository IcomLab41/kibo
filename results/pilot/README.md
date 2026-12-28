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

- Dataset `icomlab/kibo-bundle` (v4) : `jobs.json`, `p01_s.png` (seed 6165), `p01_e.png` (seed 7176) à la racine,
  `docs/` et `results/`.
- Noyau `icomlab/kibo-pilot` : `pipeline/kaggle_pilot.py` (WanGP 24.01, `ltx2_25_22B_distilled`, 512×896, 81 images, 8 pas, seed 4242, `SE`).
- Historique : 1re version poussée le 28/12 à 14:53 UTC → erreur au démarrage : le dataset v2 n'avait pas
  de dossier `img/` (`dir_mode="skip"` de l'API Kaggle ignore les dossiers). Dataset corrigé en v3
  (images à la racine, `dir_mode="zip"`), noyau v2 poussé le 28/12 vers 17:00 UTC.
- Statut : en file d'attente GPU (vérifié le 28/12 vers 17:20 UTC) ; aucune vidéo `p01.mp4` produite à ce stade.

## 3. Test Blender headless — Colab T4 (Cycles GPU)

- Objectif : vérifier que Blender tourne sur un GPU Colab, sans rien installer sur le PC.
- `pipeline/colab_blender.py` + `pipeline/blender_pushin.py` : Blender 4.5.18 LTS, Cycles GPU **OptiX**
  (Tesla T4), scène 2.5D sur `p01_s.png` (plan 1, seed 6165) : plan émissif + push-in caméra (zoom ×1,28)
  + 55 particules de pollen dorées + halo Fog Glow. 360×640, 24 images à 24 i/s, 24 pas, débruitage.
- Mesures : installation Blender (378 Mo) en 30 s ; 1er rendu 166 s avec installation ; 2e rendu 132 s
  (Blender déjà installé) ; ~5,5 s par image.
- Fichiers (dataset Kaggle, `results/pilot/blender/`) : `kibo_pushin.mp4` (H.264, 360×640, 24 i/s, 1,0 s,
  126 193 o / 123 Ko) et `contact_blender.jpg` (images 1, 13, 24 ; 48 936 o).
- Extrapolation (non mesurée) : 512×896 a ~2× plus de pixels que 360×640, soit ~11 s/image et ~15 min
  pour 81 images ; plus pour des scènes 3D lourdes.
- Limites : EEVEE non testé (headless non garanti) ; scène 2.5D sur image fixe, pas de personnage 3D animé.
- Coût : le rendu tourne sur le T4 Colab ; le PC ne sert qu'à envoyer/récupérer les fichiers.
