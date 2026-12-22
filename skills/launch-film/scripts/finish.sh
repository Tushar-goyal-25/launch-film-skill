#!/usr/bin/env bash
# Puts picture, poster and sound together.
#   finish.sh <film_dir> <vertical|landscape> <cut> [music_version]
# Needs out/<fmt>-<cut>-silent.mp4 (render.cjs) and out/audio-<cut>[-<version>].wav (mix.py).
# With music versions in film.json and none given, the default version is used.
# The poster is a still of the strongest settled frame (film.json "poster": {"cut", "t"}),
# baked over frame 0 so every feed shows it as the thumbnail. It replaces frame 0; it adds no frame.
set -euo pipefail
film=$1; fmt=$2; cut=$3; ver=${4:-}; here=$(cd "$(dirname "$0")" && pwd)
read -r pcut pt slug < <(python3 -c "import json,sys;F=json.load(open(sys.argv[1]));p=F.get('poster',{});print(p.get('cut','$cut'),p.get('t',0),F.get('slug','film'))" "$film/film.json")
poster="$film/out/s-$fmt-$pcut-$(printf '%.1f' "$pt").png"
[ -n "$ver" ] || ver=$(python3 -c "import json,sys;m=json.load(open(sys.argv[1])).get('music',{});print(m.get('default','') if 'versions' in m else '')" "$film/film.json")
audio="$film/out/audio-$cut${ver:+-$ver}.wav"; name="$slug-$cut-$fmt${ver:+-$ver}"
[ -f "$poster" ] || node "$here/render.cjs" "$film" "$fmt" "$pcut" stills "$pt"
ffmpeg -v error -y -i "$film/out/$fmt-$cut-silent.mp4" -i "$poster" -i "$audio" \
  -filter_complex "[0:v][1:v]overlay=enable='eq(n\,0)',format=yuv420p[v]" -map "[v]" -map 2:a \
  -c:v libx264 -crf 17 -preset medium -c:a aac -b:a 192k -movflags +faststart -shortest \
  "$film/out/$name.mp4"
echo "wrote $film/out/$name.mp4"
