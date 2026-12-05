#!/usr/bin/env bash
# Mixe la voix off et les effets sonores sur la vidéo muette du générique.
# Voix off à 0,4 s ; whoosh « flutter » avec le logo (0,35 s) ; « take flight » avec « Achetez… » (2,8 s) ;
# « whoosh end » avec le bandeau de contact (7,1 s).
set -euo pipefail
cd "$(dirname "$0")"
ffmpeg -loglevel error -y -i video-muette.mp4 \
  -i sons/voix-off-fin-gei.mp3 -i sons/whoosh-flutter.mp3 -i sons/whoosh-take-flight.mp3 -i sons/whoosh-end.mp3 \
  -filter_complex "\
[1:a]aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=11,adelay=400|400[vo];\
[2:a]aresample=48000,volume=0.45,adelay=350|350[w1];\
[3:a]aresample=48000,atrim=0:2.5,afade=t=out:st=1.6:d=0.9,volume=0.30,adelay=2800|2800[w2];\
[4:a]aresample=48000,atrim=0:2.5,afade=t=out:st=1.6:d=0.9,volume=0.30,adelay=7100|7100[w3];\
[vo][w1][w2][w3]amix=inputs=4:normalize=0:duration=longest,alimiter=limit=0.89,apad,atrim=0:15.5,afade=t=out:st=15:d=0.5[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -ac 2 -shortest -movflags +faststart generique-fin-gei-1080x1920.mp4
rm -f video-muette.mp4
