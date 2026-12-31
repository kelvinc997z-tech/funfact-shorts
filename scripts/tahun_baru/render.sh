#!/usr/bin/env bash
set -euo pipefail
id=drack-074-tahun-baru-menurut-islam
mkdir -p deliver
python3 mix.py

python3 compose.py full "$1" | ffmpeg -hide_banner -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -framerate 30 -i pipe:0 -c:v libx264 -threads 3 -preset veryfast -crf 17 -pix_fmt yuv420p "part$1.mp4"
