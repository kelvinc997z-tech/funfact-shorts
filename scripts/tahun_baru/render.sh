#!/usr/bin/env bash
set -euo pipefail
id=drack-074-tahun-baru-menurut-islam
mkdir -p deliver
python3 mix.py
node film.cjs preview
node film.cjs | ffmpeg -hide_banner -v error -y -f rawvideo -pix_fmt rgba -s 1080x1920 -framerate 30 -i pipe:0 -i mix.wav -af 'apad,alimiter=limit=0.93' -shortest -c:v libx264 -threads 4 -preset veryfast -crf 17 -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k "deliver/$id.mp4"
cp Sampul.jpg "deliver/$id.jpg"
cp Tahun-Baru.srt "deliver/$id.srt"
cp timeline.json "deliver/$id.props.json"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration "deliver/$id.mp4"
