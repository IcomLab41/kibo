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

## 2. Plan 1 — Kaggle T4×2 : LTX-2.5 Layout to Render (fait le 28/12)

- Dataset `icomlab/kibo-bundle` **v6** : `jobs.json` (tâche `ltx2_25_22B_layout_to_render`), `l2r/`
  (`p01_layout.mp4`, `p01_frame1.png`, `p01_look.png`), `p01_s.png`, `p01_e.png`, `docs/`, `results/`.
- Noyau `icomlab/kibo-pilot` (T4×2), script `pipeline/kaggle_pilot.py` : WanGP 24.01, IC-LoRA
  Layout-to-Render 1,0, 2 phases, 512×896, 81 images, 24 i/s, 8 pas (CFG 1), seed 6165 ;
  `video_guide` = playblast, `image_refs` = [`p01_look.png`].
- Historique : v1 poussée le 28/12 à 14:53 UTC → erreur au démarrage (dataset v2 sans dossier `img/` :
  `dir_mode="skip"` de l'API Kaggle ignore les dossiers). Dataset v3 (`dir_mode="zip"`), noyau v2 (SE
  distilled) poussé vers 17:00 UTC, resté QUEUED sans jamais tourner. Noyau v3 Layout to Render poussé vers
  18:22 UTC (dataset v5). **v4** (`kaggle_pilot.py` courant : `model_type` obligatoire, erreur si 0 clip)
  poussée vers 18:54 UTC → file d'attente ~68 min → démarrage 20:02:40 UTC (vu RUNNING à 20:03:14) →
  **COMPLETE** constaté à 20:14:43 UTC (~11,5 min de script).
- Mesures (journal `results/pilot/l2r/kibo-pilot.log`, temps depuis le début du script) : clone +
  installation WanGP 139 s ; essai à blanc validé (1/1 tâche) ; chargement du modèle LTX-2.5 22B distilled
  int8 (`int8_convrot`) ~240 s (téléchargement compris) puis de l'IC-LoRA ; encodage du prompt 3,5 s ;
  **dénoisage phase 1 (8 pas) 2 min 54 s** ; **phase 2 (3 pas) ~1 min 25 s** ; décodage VAE ~10 s ;
  audio ~4 s ; sauvegarde ; **file WanGP 1/1 en 8 min 44 s**, script 690 s (~11,5 min en tout). 2× Tesla T4,
  attention Sage, profil mémoire MMGP 4 (LowRAM_LowVRAM).
- **Résultat** `results/pilot/l2r/p01_l2r.mp4` (dataset) : **H.264, 512×896, 24 i/s, 81 images, 3,375 s,
  yuv420p, 7,19 Mb/s, 3 092 431 o** + piste AAC stéréo 48 kHz très faible (moyenne −34,2 dB, quasi muette).
  Vérifié avec `ffprobe` (81 images comptées). Images 1 et 81 : `p01_l2r_frame1.png`, `p01_l2r_frame81.png` ;
  planche 9 images (1, 11, 21, 31, 41, 51, 61, 71, 81) : `contact_l2r.jpg`.
- Contenu vu : Kibo blanc perle à liserés dorés, visière noire à deux yeux cyan/vert, cœur doré émeraude,
  fleur lumineuse turquoise à gauche, Lumi verte à ailes sur l'épaule droite, mousse et pâquerettes, fond
  bokeh violet/cyan ; antenne qui monte ; éternuement de Lumi vers l'image 41 (gerbe dorée sur la visière) ;
  billes de pollen dorées devant/autour de la visière des images 51 à 81 ; push-in net (sommet de l'antenne
  de ~23 % à ~12 % de la hauteur de l'image). Le plan suit le playblast (placement, action, push-in) et
  reprend l'image d'apparence.
- Écarts constatés : look néon/glow (turquoise, vert, violet) au lieu de la lumière dorée islandboyjuju ;
  yeux cyan/vert au lieu d'ambre ; Lumi réduite à une boule verte lumineuse (ailes, antenne) ; le pollen
  forme des billes dorées collées à la visière plutôt qu'un nuage fin ; peu de mouvement entre les images
  51 et 81 (hors caméra) ; piste audio quasi muette (à refaire en post).
- Décision : 512×896 validé pour le pilote (rendu propre, mais néon). Pour la production : image d'apparence
  à refaire avec un look plus doré ; tester 1088×1920 avec passe 2 tuilée (`~`) pour la netteté.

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

## 4. Préparation Layout to Render — Colab T4 (plan 1)

Méthode de la vidéo (Doug Hogan) : playblast gris 3D → image 1 restylée (« art-directed first frame »)
→ IC-LoRA Layout-to-Render.

- **Playblast** (`pipeline/colab_l2r.py` + `pipeline/blender_playblast.py`) : Blender 4.5.18 LTS,
  Cycles GPU OptiX (T4), scène « argile » en formes simples : Kibo agenouillé (visière, yeux, antenne
  animée, cœur, bras, jambes), fleur à gauche, Lumi à droite (oscille, se penche, éternue),
  36 particules de pollen de Lumi vers la visière, push-in caméra. 512×896, 24 i/s, 81 images (8n+1),
  16 pas, débruitage.
- Mesure : 81 images en 12 min 57 s (~9,6 s/image ; horodatage UTC 17:53:28 → 18:06:25) ;
  `l2r/p01_layout.mp4` = H.264, 512×896, 24 i/s, 81 images, 3,375 s, 284 408 o ;
  `l2r/p01_frame1.png` = 477 845 o ; planche `results/pilot/l2r/contact_layout.jpg`
  (images 1, 21, 41, 49, 61, 81).
- **Image d'apparence** : 6 candidats (planche `results/pilot/l2r/contact_look_candidates.jpg`) :
  - SDXL img2img + LoRA Pixar, forces 0,62 / 0,74 / 0,86 : garde la pose mais reste blanc/gris, perd
    la fleur et Lumi ;
  - SDXL + ControlNet canny (`diffusers/controlnet-canny-sdxl-1.0`) + LoRA Pixar, échelles 0,75 / 0,55 / 0,90 :
    garde la géométrie de l'image 1 (robot, fleur, Lumi, butte de mousse) avec un look fini, mais néon/glow ;
  - **retenu** : ControlNet, échelle 0,55, seed 6166 → `l2r/p01_look.png` (552 846 o).
- Temps Colab : 16,2 min en tout (journal 972 s : Blender en 28 s + playblast 12 min 57 s + chargement SDXL
  et 3 img2img ~2,5 min) ; 2e passe ControlNet : quelques minutes (téléchargement du ControlNet ~2,5 Go +
  3 images), non chronométrée précisément.
- Limites : le restyle SDXL + LoRA Pixar tire vers le néon, avec des yeux cyan-vert (pas la lumière dorée
  islandboyjuju ni les yeux ambre) : l'image d'apparence contredit en partie le prompt du job ; la passe 1
  du job tourne à 256×448 (la vidéo utilise 960×544 → 1920×1088), d'où un risque de manque de détail.
  Vérifié sur le clip (§2) : le rendu reprend ce look néon avec yeux cyan/vert ; pour la suite, refaire
  l'image d'apparence plus dorée, ou tester 1088×1920 avec passe 2 tuilée (`~`).
- Runtime Colab supprimé après récupération ; résultats dans le dataset, code sur GitHub.
