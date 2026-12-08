# Générique de fin GEI — script

**Format :** vertical 1080 × 1920 (Reels, TikTok, stories, YouTube Shorts) · **Durée :** 15,5 secondes (version avec voix off) · **30 images/s**
**Usage :** à coller à la fin de chaque vidéo GEI (visites de chantier, présentations de programmes, témoignages).
**Charte :** fond Bleu Empire `#0A1496` → `#1F5BE0`, accents Jaune Lumière `#D4E021`, bandeau Vert Terre `#6B8E23`, Montserrat Black, logo lisible dans sa carte blanche.

## Déroulé plan par plan

| Temps | À l'image | Animation |
|---|---|---|
| 0,0 – 0,8 s | Fond bleu dégradé seul, fines rayures en diagonale | Fondu d'entrée depuis la vidéo précédente |
| 0,3 – 1,2 s | **Logo GEI** dans sa carte blanche, centré en haut | Apparition avec zoom léger (80 % → 100 %) et petit rebond |
| 1,0 – 1,6 s | Double **chevron « ‹‹ »** bleu clair à gauche | Glisse de la gauche vers sa place |
| 1,3 – 2,2 s | **ACHETEZ / EN TOUTE SÉCURITÉ.** (« SÉCURITÉ » en jaune) | Chaque ligne monte depuis un masque, 0,15 s d'écart |
| 2,3 – 2,7 s | **Trait jaune** centré | Se dessine du centre vers les côtés |
| 2,6 – 3,5 s | **DEVENEZ PROPRIÉTAIRE / EN TOUTE SÉRÉNITÉ.** (« SÉRÉNITÉ » en jaune) | Même animation que la première phrase |
| 3,2 – 4,4 s | **Photo de la villa** au crépuscule, fondue dans le bleu, en bas de l'écran | Monte de 80 px en fondu, puis zoom lent continu (100 % → 106 %) jusqu'à la fin |
| 4,4 – 5,0 s | **Bandeau vert** en bas | Glisse depuis le bas |
| 4,8 – 5,6 s | Dans le bandeau : **POSEZ VOTRE QUESTION** · Cocody, Cité des Arts · geisarl.com — à droite : **WhatsApp (+225) 07 04 75 53 06** et **📞 07 09 71 85 30 · 07 08 62 30 38** | Textes en fondu, de gauche à droite |
| 5,6 – 8,0 s | Image complète tenue | Seul le zoom lent de la photo continue ; dernière seconde : léger fondu au blanc facultatif |

## Textes à l'écran (exacts)

- ACHETEZ EN TOUTE **SÉCURITÉ**.
- DEVENEZ PROPRIÉTAIRE EN TOUTE **SÉRÉNITÉ**.
- POSEZ VOTRE QUESTION
- Cocody, Cité des Arts · geisarl.com
- WhatsApp : (+225) 07 04 75 53 06
- 📞 07 09 71 85 30 · 07 08 62 30 38

## Son

- **Musique :** reprise de la fin de la musique de la vidéo, ou un court « logo sting » (note tenue + léger « whoosh » à 1,3 s et à 4,4 s). Musique sous licence commerciale.
- **Voix off (facultative, voix féminine posée, environ 7 s) :**
  « Global Empire Immobilier. Achetez en toute sécurité, devenez propriétaire en toute sérénité. Écrivez-nous sur WhatsApp. »

## Changements par rapport au visuel d'origine

- Numéros mis à jour : WhatsApp **07 04 75 53 06** + **07 09 71 85 30 · 07 08 62 30 38**.
- Logo remplacé par la version lisible (`logo/logo-gei-lisible.png`).

## Version 2 — avec la voix off et les effets sonores de 7CREATIVE (15,5 s)

| Temps | Son | À l'image |
|---|---|---|
| 0,35 s | Whoosh « flutter » | Le logo apparaît |
| 0,4 – 3,2 s | Voix : « Avec Global Empire Immobilier Sarl. » | Logo seul à l'écran |
| 2,8 s | Whoosh « take flight » | Chevrons « ‹‹ » |
| 3,4 – 5,0 s | Voix : « Achetez en toute sécurité, » | ACHETEZ / EN TOUTE SÉCURITÉ. |
| 5,0 – 7,3 s | Voix : « devenez propriétaire en toute sérénité. » | DEVENEZ PROPRIÉTAIRE / EN TOUTE SÉRÉNITÉ. puis la photo de la villa |
| 7,1 s | Whoosh « end » | Le bandeau vert monte |
| 7,7 – 14,2 s | Voix : « Écrivez-nous sur WhatsApp au +225 07 04 75 53 06. » | Grande carte blanche sur la photo : « Écrivez-nous sur WhatsApp » + **07 04 75 53 06** en très grand ; le numéro pulse deux fois pendant qu’il est dicté |
| 15,0 – 15,5 s | Fin du son | Fondu au noir |

Mixage : voix normalisée à −16 LUFS (standard réseaux sociaux), effets à environ −10 dB sous la voix. Rendu : `render.js` (images) puis `mix.sh` (son).

## Version 3 — avec les prix en ouverture (19,5 s) · `generique-fin-gei-avec-prix-1080x1920.mp4`

| Temps | Son | À l'image |
|---|---|---|
| 0 – 0,6 s | Whoosh « take flight » | Fond bleu, logo, étiquette jaune **PRIX D'ACQUISITION** |
| 0,6 – 1,9 s | Whoosh « flutter » | Carte blanche **GROS ŒUVRE · 75 MILLIONS FCFA**, puis « — OU — » et carte jaune **TOUT FINI · 95 MILLIONS FCFA** |
| 2,0 – 3,3 s | — | Les deux cartes pulsent l'une après l'autre |
| 3,5 – 4,0 s | — | Fondu vers le générique (version 2, inchangée) |

Prix du programme de Bingerville (Cité Les Opulences, duplex ~200 m²). Rendu : `render-intro.js` puis assemblage ffmpeg avec `generique-fin-gei-sans-prix-1080x1920.mp4`.
