# Sous-titres « mot-clé » (style de la vidéo de référence)

Un mot-clé à la fois, en très grand (Inter Display Black, lettres serrées, dégradé blanc → argent, ombre douce),
les petits mots qui le précèdent en petit au-dessus à gauche, apparition avec un flou qui se resserre.

Chaîne utilisée pour « vid dg bondoukou 1 » (28/12/2026) :
1. transcription mot par mot (faster-whisper large-v3) → `V.words.json`
2. `words_fix.py` : corrections (noms, lieux, numéro) → `words_fixed.json`
3. `cards.py` : regroupe en cartes (petits mots + mot-clé) → `cards.json`
4. `txt.js` (Playwright) : rend chaque mot-clé et ses petits mots en PNG transparent
5. `compose.py` : anime (flou + échelle + fondu, 7 images) et écrit `overlay.txt`
6. ffmpeg : `overlay=x=0:y=1320` sur la vidéo 1440×2560

Pas de sous-titres sur le carton final (le texte y est déjà).
