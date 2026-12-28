# Kibo — Épisode 1 « DERNIÈRE ÉTINCELLE » — Plan de production

Date : 28/12/2026. Base : la méthode de la vidéo « Doug Hogan Builds a Production-Ready AI Video Pipeline with LTX-2.5 » (LTX_io, https://www.youtube.com/watch?v=a-nID13pasg), adaptée aux GPU gratuits Colab + Kaggle.

Mise à jour 28/12 (soir) : le pilote plan 1 suit maintenant la méthode de la vidéo jusqu'au bout — playblast gris Blender → image d'apparence (image 1 restylée) → LTX-2.5 Layout-to-Render IC-LoRA (`ltx2_25_22B_layout_to_render`). Détails : `pipeline/README.md` et `results/pilot/README.md` (§4).

Mise à jour 28/12 (nuit) : pilote plan 1 exécuté sur Kaggle T4×2 — `p01_l2r.mp4` (512×896, 24 i/s,
81 images, 3,375 s) produit en 8 min 44 s de rendu (11,5 min de noyau, ~68 min de file). Géométrie et
action fidèles au playblast ; look néon/yeux cyan au lieu de l'or/ambre → image d'apparence à refaire
plus dorée. Voir `results/pilot/README.md` (§2).

## 1. Verdict de faisabilité

**Oui, la méthode est adaptable.** Le cœur de la méthode (LTX-2.5 open weights + cohérence de personnage + images de référence) passe sur Colab + Kaggle gratuits. Trois briques de la vidéo ne passent pas sur T4 gratuit : on les remplace sans perdre le résultat.

| Brique de la vidéo (Doug Hogan) | Réalité sur T4 gratuit | Adaptation Kibo |
| :--- | :--- | :--- |
| LoRA personnage LTX-2.5 22B (LTX Trainer) | 32 Go de VRAM minimum (80 Go conseillé), Ampere+ ; 2 h 23 et 62 Go de pointe sur RTX PRO 6000 dans la démo. Impossible sur T4 16 Go | **Verrouillage par images clés** : une bible de design unique (Kibo, Lumi) + une image de référence, puis chaque plan est ancré par une image de DÉBUT et une image de FIN (« SE ») — déjà validé sur 23 prises TETSU |
| Layout-to-Render IC-LoRA (playblast 3D → plan final) | Inférence possible sur T4 en two-stage (passe 1 à moitié résolution, passe 2 tuilable avec `~`) ; qualité et VRAM à mesurer | **Repris** : playblast gris Blender (Colab T4, 512×896, 81 images) → image 1 restylée = image d'apparence → WanGP `ltx2_25_22B_layout_to_render` (IC-LoRA Layout-to-Render 1,0, 2 phases, 8 pas, CFG 1) |
| Alpha Gen, clean plate, SAM 3.1, SDR→HDR, EXR | Passe lourde, inutile pour un short vertical sans compositing | **Non repris** : étalonnage final SDR (Rec.709) au montage |
| Version locking (mêmes fichiers + seed = même rendu) | Abordable | **Repris** : manifeste `manifest.json` (modèle, seed, prompts, images, nombre d'images) figé par épisode |
| Chaîne officielle LTX (ComfyUI + workflows 2.5) | Lourde à installer et à piloter en session | **WanGP 24.01** (open source) sur Kaggle (LTX-2.5 22B distilled int8, two-stage, 8 pas) : réglages déjà validés sur les 23 prises TETSU ; noyau Kibo `icomlab/kibo-pilot` créé et exécuté le 28/12 (`p01_l2r.mp4`, 8 min 44 s de rendu) |

Autre option si un jour un GPU 32–48 Go est loué (ou le trainer web LTX) : entraîner un LoRA Kibo (rank 32, 1 500–2 000 pas, 25–50 clips). Pas nécessaire pour l'épisode 1.

## 2. Ce qui change par rapport à TETSU (pour un rendu plus cinématique et cohérent)

1. **Direction artistique 3D type Pixar** (style islandboyjuju) au lieu du manga sombre : or miel, cuivre, mousse émeraude, lumière dorée volumétrique, bokeh crémeux.
2. **Un seul design par personnage**, décrit une fois dans la bible (jeton de design anglais répété dans chaque prompt) et **vérifié sur les images clés avant tout rendu vidéo**.
3. **Plans courts (3,4 à 4,4 s)**, 16 plans, une action lisible par plan (silhouette claire, pas de mouvement de caméra violent).
4. **Netteté** : 512×896 (validé) → **upscale IA ×2 sur Colab** vers 1024×1792, puis montage 1080×1920. Option à tester : rendu direct 1088×1920 (passe 2 tuilée) si la mémoire T4×2 le permet.
5. **Audio** : musique (kalimba → cordes → piano/harpe) + bruitages + petits sons de Kibo et Lumi. **Aucun dialogue** : rien à synchroniser, tout est lisible partout.
6. **Cartons** ajoutés au montage, pas générés par l'IA : « KIBO » (0,3–2,5 s) et « À SUIVRE… » (fin du plan 16).

## 3. La recette islandboyjuju appliquée à Kibo

| Recette islandboyjuju | Épisode 1 Kibo |
| :--- | :--- |
| Bébé héros ultra mignon, gros yeux brillants | Kibo, bébé robot de 30 cm, visière noire, yeux ambre géants, cœur lumineux doré |
| Compagnon bébé minuscule | Lumi, fée-luciole de 8 cm, ailes en vitrail, ventre miel-rosé |
| Monde luxuriant et féerique | Le Vallon de Cuivre-Mousse : arbres-câbles, champignons-ampoules, fleurs-engrenages, arche-cadran |
| Histoire 100 % visuelle, sans dialogue | Sons mignons + musique ; 0 parole |
| Rire | Éternuement de pollen doré (P1–P2), Kibo qui essaie de voler et tombe sur les fesses (P3) |
| Suspense | Orage indigo, goutte sur l'aile, pétale qui glisse au-dessus du torrent, pluie (P5–P9) |
| Émotion, sacrifice | Kibo ouvre son cœur et donne son étincelle ; il s'éteint ; Lumi se rallume et le serre (P10–P14) |
| Câlin final qui réchauffe | Kibo se rallume, câlin doré (P15) |
| Cliffhanger « PART 2 » | Deux yeux rouges géants s'ouvrent dans la brume + « À SUIVRE… » (P16) |
| Gros titre 3D doré | Carton « KIBO » + miniature « SON CŒUR ?! » |

## 4. Découpage épisode 1 (16 plans, 1488 images, 62,00 s à 24 i/s)

| # | Images | Durée | Beat | Émotion |
| :-: | :-: | :-: | :--- | :--- |
| 1 | 81 | 3,38 s | Lumi éternue un nuage de pollen doré sur Kibo | Rire |
| 2 | 89 | 3,71 s | Kibo se nettoie la visière et éternue « Bi-TCHOU » | Rire |
| 3 | 97 | 4,04 s | Kibo essaie de voler comme Lumi et tombe sur les fesses | Rire |
| 4 | 89 | 3,71 s | Lumi se blottit contre la visière de Kibo | Tendresse |
| 5 | 89 | 3,71 s | L'orage arrive, Lumi est emportée par le vent | Suspense |
| 6 | 97 | 4,04 s | Une goutte géante frappe l'aile de Lumi, elle tombe sur un pétale | Suspense |
| 7 | 89 | 3,71 s | Kibo sprinte sous la pluie | Suspense |
| 8 | 97 | 4,04 s | Lumi glisse du pétale, Kibo tend la main | Suspense |
| 9 | 89 | 3,71 s | Kibo plonge et rattrape Lumi au ras de l'eau | Suspense |
| 10 | 97 | 4,04 s | La lumière de Lumi s'éteint | Émotion |
| 11 | 97 | 4,04 s | Kibo la tapote, puis regarde son propre cœur | Émotion |
| 12 | 105 | 4,38 s | Kibo ouvre son cœur en pétales de laiton | Émotion |
| 13 | 105 | 4,38 s | Kibo donne son étincelle ; il s'éteint | Sacrifice |
| 14 | 97 | 4,04 s | Lumi se rallume, découvre Kibo éteint, se blottit contre lui | Émotion |
| 15 | 89 | 3,71 s | Kibo se rallume ; câlin doré | Soulagement |
| 16 | 81 | 3,38 s | Câlin + deux yeux rouges géants dans la brume | Cliffhanger |
| **Total** | **1488** | **62,00 s** | | |

Temps forts : accroche 0–14,83 s (P1–P4) · suspense 14,83–38,08 s (P5–P10) · émotion 38,08–54,92 s (P11–P14) · fin + cliffhanger 54,92–62,00 s (P15–P16).

Contrôle : 2×81 + 6×89 + 6×97 + 2×105 = 1488 images ; 1488 ÷ 24 = 62,00 s. Les durées du tableau sont arrondies au centième ; seul le total en images fait foi. La version exploitable par la machine (prompts anglais de début ET de fin, nombre d'images) est dans `ep01_shots.json`.

Le détail (bible, scénario, images de départ/fin, prompts image et vidéo, textes de publication) est dans `EP01_SCENARIO_SCRIPT.md`.

## 5. Chaîne Colab + Kaggle

| Étape | Où | Ce qui est fait | Sortie |
| :--- | :--- | :--- | :--- |
| 0. Histoire | Local | Bible + scénario + script par Gemini Helium (High) via Antigravity CLI — **fait** | `EP01_SCENARIO_SCRIPT.md` |
| 1. Verrouillage du look (pilote) | Colab T4 | 2–4 images test (Kibo + Lumi, plan 1). Modèle retenu : SDXL base fp16 + LoRA `animte/pixar-sdxl-lora` (PixarXL, poids 0,85), 768×1344 (même ratio que 512×896), 28 pas, CFG 6,5 | `results/pilot/` : image de référence Kibo, image de référence Lumi, keyframes plan 1 |
| 2. Pilote vidéo (Layout to Render) | Colab T4 + Kaggle T4×2 | Playblast gris Blender du plan 1 (81 i, 512×896, 24 i/s) + image d'apparence (image 1 restylée, SDXL ControlNet) → WanGP `ltx2_25_22B_layout_to_render` (IC-LoRA 1,0, 2 phases, 8 pas, CFG 1, 8n+1 images). **Fait le 28/12** : 81 images en 8 min 44 s de rendu (11,5 min de noyau) ; géométrie et action fidèles au playblast, mais look néon/yeux cyan → image d'apparence à refaire plus dorée | Décision : 512×896 (+ upscale IA) ; tester 1088×1920 (passe 2 tuilée) |
| 3. Images clés | Colab T4 | 32 images (début + fin des 16 plans) avec la même référence et le même prompt maître ; prompts dans `ep01_shots.json` ; contrôle sur planche contact | `kibo/keys/p01_s..p16_e.png` |
| 4. Prises vidéo | Kaggle T4×2 | 16 prises LTX-2.5 (81 à 105 images), 2 en parallèle (1 par T4), nommées `p01..p16` | `kibo/clips/p01..p16.mp4` (512×896, 24 i/s) |
| 5. Upscale IA | Colab T4 | 512×896 → 1024×1792 (Real-ESRGAN ou équivalent), puis 1080×1920 au montage | `kibo/clips_upscaled/` |
| 6. Audio | Local | Musique originale ou libre (kalimba, cordes, piano, harpe), bruitages, sons Kibo/Lumi, silence au plan 10, coupure + grondement au plan 16 | `kibo/audio/` |
| 7. Montage + QA | Local | Assemblage 16 plans, cartons « KIBO » et « À SUIVRE… », étalonnage chaud, mixage (−14 LUFS, TP ≤ −1,3 dBTP), contrôle image et son | `KIBO_EP01_FINAL.mp4` 1080×1920, 24 i/s, 62,00 s, + miniature + légendes |

Règle de cohérence : un plan n'est lancé que si ses deux images clés montrent le même Kibo (coque blanc perle, ventre menthe, articulations cuivre, visière noire, yeux ambre, antenne cuivre à pointe dorée, cœur doré au torse, écusson feuille à l'épaule gauche) et la même Lumi (corps crème translucide, yeux turquoise, ailes vitrail à nervures dorées, ventre miel-rosé).

## 6. Budget et durée

| Ressource | Disponible | Besoin estimé | Marge |
| :--- | :--- | :--- | :--- |
| Kaggle T4×2 | ~27 h 45 cette semaine (30 h/semaine, 12 h max par session) | 16 prises ≈ 35–40 min réelles (référence TETSU : 3 829 images en 1 h 20) + pilote + reprises ≈ **1 h 30 à 2 h de quota** | ×13 |
| Colab T4 | Sessions gratuites (T4 16 Go) | Images clés 10–20 min + upscale 10–15 min, en 2 sessions ≈ **1 h** | large |
| Disque local | — | ~1–2 Go pour l'épisode (clips + images) | — |
| Quota Gemini (agy) | 6 % restants (reset le 02/01/2027) | 0 % pour l'épisode 1 (scénario déjà écrit) | — |

Calendrier réaliste : 1 session Colab (look + images clés) → 1 session Kaggle (16 prises) → 1 session Colab (upscale) → montage local ≈ une demi-journée.

## 7. Risques et parades

| Risque | Parade |
| :--- | :--- |
| Kibo change de tête ou de couleurs entre deux plans | Images clés toutes générées avec la même image de référence + même seed ; planche contact validée avant de lancer Kaggle ; un plan raté est relancé seul |
| Rendu 512×896 trop mou après upscale | Pilote vu : rendu propre à 512×896 ; sinon upscale IA ×2 + léger renforcement de netteté ; option 1088×1920 (passe 2 tuilée) ; gros plans serrés privilégiés |
| Plan d'action illisible (plongée, éclaboussure, fin de plan 16) | Images début/fin très nettes et différentes ; au besoin scinder en deux plans ; garder 1 reprise par plan |
| Mémoire Kaggle (OOM) | Rester sur int8 two-stage 512×896, 1 prise à la fois par T4, 81–105 images (jamais 120) |
| Droits musique / label IA | Musique CC0 ou générée, bruitages maison ; cocher la mention « contenu généré par IA » sur YouTube et Instagram |
| Durée pas exactement 62 s | Timeline en images (1488) et contrôle `ffprobe` avant livraison |

## 8. Prochaines actions (quand tu donnes le GO)

1. Colab : pilote du look (Kibo + Lumi) et choix du modèle image.
2. Kaggle : pilote du plan 1 (81 images) pour mesurer temps et qualité — **fait le 28/12** (`p01_l2r.mp4`).
3. Lancer la production : 32 images clés → 16 prises → upscale → montage + QA → livraison de `KIBO_EP01_FINAL.mp4`.

## 9. Points ouverts (non faits, à savoir)

- **Nettoyage Kaggle (28/12)** : anciens noyaux `tetsu-film`, `fable-3d-preview`, `fable-3d-render`, `cc-probe`, `cc-trellis2`, `notebook65db628ec8` et jeux de données `tetsu-bundle`, `fable3d-bundle`, `crazy-center-env` supprimés. Reste `icomlab/notebookf26977cbaa` (relancé le 28/12 à 12:37 UTC, pas par cet agent ; laissé). Les vieux runtimes Colab n'existaient déjà plus. Le projet est stocké sur https://github.com/IcomLab41/kibo.
- **Quota Gemini (agy)** : 14 % restants avant la génération, 6 % après (reset normal le 02/01/2027 à 17:01 UTC). Le cadeau de Noël (« holiday reset ») se réclame dans l'application Antigravity (chapeau du Père Noël dans la zone de prompt), pas dans la CLI ; non utilisé, car pas nécessaire.
- **Colab** : l'authentification répond (API OK). La session T4 sera créée au premier lancement avec le même helper (`tools/ccjob.py`) que les images TETSU.
- **Style des plans d'orage (5 à 14)** : dans `ep01_shots.json`, la phrase de style est passée en lumière froide indigo (la sortie Gemini répétait « golden-hour god rays » même sous la pluie).
