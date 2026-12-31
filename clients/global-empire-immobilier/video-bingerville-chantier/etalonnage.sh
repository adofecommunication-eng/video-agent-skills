#!/bin/bash
# Étalonnage de « chantier_bingerville_plan_montage.mp4 » (31/12/2026) — montage du client conservé tel quel (56 s).
# Plans de jour : contraste, couleurs, ciel plus bleu, terre plus chaude, netteté, léger vignetage.
# Dernier plan (soleil, 52 – 56 s) : voile retiré, teinte dorée de fin de journée.
V="$1"; OUT="${2:-Chantier-Bingerville-etalonne.mp4}"
G="eq=contrast=1.10:saturation=1.20:gamma=1.02,colorbalance=rs=-0.02:bs=0.04:rm=0.03:bm=-0.03:rh=0.02:bh=-0.01,curves=all='0/0 0.25/0.22 0.6/0.65 1/1',unsharp=5:5:0.45,vignette=angle=PI/7"
GS="eq=contrast=1.22:saturation=1.30:gamma=0.97,colorbalance=rs=0.04:bs=-0.06:rm=0.05:bm=-0.05:rh=0.03:bh=-0.04,curves=all='0/0 0.3/0.24 0.65/0.67 1/0.97',unsharp=5:5:0.45,vignette=angle=PI/6"
ffmpeg -loglevel error -y -i "$V" -filter_complex "[0:v]trim=0:52,setpts=PTS-STARTPTS,$G[a];[0:v]trim=52,setpts=PTS-STARTPTS,$GS[b];[a][b]concat=n=2:v=1:a=0,format=yuv420p[v]" \
  -map "[v]" -an -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart "$OUT"
