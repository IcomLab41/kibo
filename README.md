# Kibo — Post régie

Mini-série d'animation 3D verticale (9:16) : **Kibo**, un bébé robot dans un univers technologique et féerique.
Style et recette : islandboyjuju (drôle, émouvant, suspense, attachant). Zéro dialogue.

**Épisode 1 « DERNIÈRE ÉTINCELLE »** : 16 plans, 1488 images = 62,00 s à 24 i/s.

## Contenu

| Dossier | Contenu |
| :--- | :--- |
| `docs/` | Bible Kibo/Lumi, scénario et script des 16 plans (Gemini Helium High via Antigravity CLI), brief, `ep01_shots.json` (prompts image début + fin + vidéo, données machine) |
| `pipeline/` | Scripts Colab (images) et Kaggle (vidéo LTX-2.5), voir `pipeline/README.md` |
| `results/pilot/` | Résultats des pilotes : look Kibo + Lumi (Colab), plan 1 (Kaggle) |

## Fichiers

- `docs/PLAN_EP01.md` — faisabilité de la méthode LTX-2.5 (vidéo a-nID13pasg) sur Colab + Kaggle gratuits, chaîne, budget, risques.
- `docs/EP01_SCENARIO_SCRIPT.md` — bible, scénario, script plan par plan, textes de publication.
- `docs/EP01_BRIEF_GEMINI.md` — brief envoyé à Gemini.
- `docs/ep01_shots.json` — 16 plans : images, durée, émotion, prompts anglais (début, fin, vidéo).

## Pipeline en bref

1. **Colab T4** : look et images clés (SDXL base + LoRA Pixar).
2. **Kaggle T4×2** : prises LTX-2.5 (WanGP 24.01, `ltx2_25_22B_distilled`, 512×896, 8 pas, ancrage début + fin).
3. Upscale IA puis montage 1080×1920 (Colab / local), QA, livraison.
