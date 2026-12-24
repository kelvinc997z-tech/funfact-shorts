#!/usr/bin/env bash
# Video regular 16:9 gaya dokumenter. Pakai: scripts/produce_dokumenter.sh content-kokoh-long/<id>.json
# Tidak mengunggah apa pun. TTS=kosong untuk uji tata letak tanpa suara dan tanpa kredit ElevenLabs.
set -euo pipefail
cd "$(dirname "$0")/.."
C="$1"; ID=$(jq -r .id "$C"); PY=${PYTHON:-python3}
mkdir -p out
# Cuplikan dan gambar dulu, suara belakangan: kalau bahan gagal, tidak ada kredit yang terpakai.
$PY scripts/siapkan_dokumenter.py unduh "$C"
$PY scripts/gen_images.py "$C"
KURANG=$(jq -r '.segments|to_entries[]|.key as $n|(.value.shots//[])|keys[]|"img_\($n)_\(.).jpg"' "$C" | while read -r f; do [[ -s "public/$ID/$f" ]] || echo "$f"; done)
if [[ -n "$KURANG" ]]; then echo "::error::Gambar kurang, video tidak dirender: $(tr '\n' ' ' <<<"$KURANG")"; exit 1; fi
$PY scripts/make_audio.py "$C"
$PY scripts/siapkan_dokumenter.py potong "$C"
$PY scripts/siapkan_dokumenter.py bab "$C"
# sampul diambil dari cuplikan asli
K=$(jq -r '.thumbnail.klip // empty' "$C")
if [[ -n "$K" ]]; then
  ffmpeg -v error -y -ss "$(jq -r .thumbnail.detik "$C")" -i "$(ls bahan/"$K".*)" -frames:v 1 -vf "$(jq -r '.thumbnail.potong // "scale=1280:720:flags=lanczos"' "$C")" -q:v 2 "public/$ID/sampul.jpg"
  jq --arg f "public/$ID/sampul.jpg" '.thumbnail.image=$f' "$C" > "public/$ID/sampul.json"
else cp "$C" "public/$ID/sampul.json"; fi
node scripts/thumbnail.js "public/$ID/sampul.json" "out/$ID.jpg"
[[ "${HANYA_BAHAN:-}" == 1 ]] && exit 0
npx remotion render src/index.ts Dokumenter "out/$ID.mp4" --props="public/$ID/props.json" --codec=h264 --crf=20 --audio-bitrate=256k --concurrency=4 --timeout=60000
cp "public/$ID/props.json" "out/$ID.props.json"
$PY scripts/render_key.py "$C" > "out/$ID.render-key"
