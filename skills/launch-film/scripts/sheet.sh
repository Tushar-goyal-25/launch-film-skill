#!/usr/bin/env bash
# Contact sheet of a finished video, one frame every N seconds, to check it at a glance.
#   sheet.sh <video.mp4> [every_s=5] [cols=6]   ->  <video>-sheet.jpg
set -euo pipefail
v=$1; n=${2:-5}; cols=${3:-6}
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$v")
rows=$(python3 -c "import math;print(math.ceil(float('$d')/$n/$cols))")
ffmpeg -v error -y -i "$v" -vf "fps=1/$n,scale=320:-2,tile=${cols}x${rows}:padding=6:color=white" -frames:v 1 "${v%.*}-sheet.jpg"
echo "${v%.*}-sheet.jpg"
