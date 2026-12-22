#!/bin/bash
# Fetch the four CC0 recordings and cut each into a 44 s seamless loop for the site.
cd "$(dirname "$0")/.."; mkdir -p assets/sounds web/public/sound; FF=${FFMPEG:-ffmpeg}
while read -r n from url; do
  [ -f assets/sounds/$n.mp3 ] || curl -sL -A "asset-fetch/1.0" "$url" -o assets/sounds/$n.mp3
  "$FF" -y -v error -ss $from -t 48 -i assets/sounds/$n.mp3 -filter_complex "[0]asplit[a][b];[a]atrim=0:44,asetpts=PTS-STARTPTS[x];[b]atrim=44:48,asetpts=PTS-STARTPTS[t];[x]asplit[h][r];[h]atrim=0:4,asetpts=PTS-STARTPTS[h4];[r]atrim=4:44,asetpts=PTS-STARTPTS[body];[t][h4]acrossfade=d=3.99:c1=qsin:c2=qsin[j];[j][body]concat=n=2:v=0:a=1,loudnorm=I=-26:TP=-3:LRA=9[o]" -map "[o]" -ar 48000 -c:a aac -b:a 72k web/public/sound/$n.m4a
done <<'L'
birds 6 https://cdn.freesound.org/previews/353/353311_199526-hq.mp3
wind 40 https://cdn.freesound.org/previews/381/381717_2462-hq.mp3
crickets 60 https://cdn.freesound.org/previews/195/195969_3447639-hq.mp3
fire 60 https://cdn.freesound.org/previews/501/501417_10869493-hq.mp3
L
