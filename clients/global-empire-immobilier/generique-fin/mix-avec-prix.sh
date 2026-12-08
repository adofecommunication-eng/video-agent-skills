#!/usr/bin/env bash
# Assemble intro prix (4,8 s) + générique (15,5 s) muets, puis mixe la voix off « avec prix » et les whooshes.
set -euo pipefail
cd "$(dirname "$0")"
ffmpeg -loglevel error -y -i intro-muette.mp4 -i video-muette.mp4 -filter_complex "[0:v][1:v]concat=n=2:v=1:a=0[v]" -map "[v]" \
  -c:v libx264 -pix_fmt yuv420p -crf 17 -preset slow tout-muet.mp4
ffmpeg -loglevel error -y -i tout-muet.mp4 \
  -i sons/voix-off-fin-avec-prix.mp3 -i sons/whoosh-take-flight.mp3 -i sons/whoosh-flutter.mp3 -i sons/whoosh-take-flight.mp3 -i sons/whoosh-end.mp3 \
  -filter_complex "\
[1:a]aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=11[vo];\
[2:a]aresample=48000,atrim=0:2.5,afade=t=out:st=1.6:d=0.9,volume=0.28,adelay=0|0[w1];\
[3:a]aresample=48000,volume=0.40,adelay=650|650[w2];\
[4:a]aresample=48000,atrim=0:2.5,afade=t=out:st=1.6:d=0.9,volume=0.28,adelay=7600|7600[w3];\
[5:a]aresample=48000,atrim=0:2.5,afade=t=out:st=1.6:d=0.9,volume=0.28,adelay=11900|11900[w4];\
[vo][w1][w2][w3][w4]amix=inputs=5:normalize=0:duration=longest,alimiter=limit=0.89,apad,atrim=0:20.3,afade=t=out:st=19.8:d=0.5[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -ac 2 -shortest -movflags +faststart generique-fin-gei-avec-prix-1080x1920.mp4
rm -f intro-muette.mp4 video-muette.mp4 tout-muet.mp4
