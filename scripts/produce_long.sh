#!/usr/bin/env bash
# Video panjang lanskap (kisah/sirah). Pakai: scripts/produce_long.sh content-long/<id>.json
# Tidak mengunggah apa pun; hasil di out/<id>.mp4, sampul out/<id>.jpg. TTS=mms untuk uji layout gratis (tanpa kuota ElevenLabs).
set -euo pipefail
cd "$(dirname "$0")/.."
C="$1"; ID=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['id'])" "$C")
PY=${PYTHON:-python3}
mkdir -p out public/fonts && cp assets/fonts/amiri-700.woff2 public/fonts/
# Gambar lebih dulu daripada suara, supaya kalau gambar gagal tidak ada kredit ElevenLabs yang terbuang.
$PY scripts/gen_images.py "$C"
KURANG=$(jq -r '.segments|to_entries[]|.key as $n|(.value.shots//[])|keys[]|"img_\($n)_\(.).jpg"' "$C" | while read -r f; do [[ -s "public/$ID/$f" ]] || echo "$f"; done)
if [[ -n "$KURANG" ]]; then echo "::error::Gambar kurang, video tidak dirender: $(tr '\n' ' ' <<<"$KURANG")"; exit 1; fi
$PY scripts/make_audio.py "$C"
$PY - "$ID" <<'PYEOF'
import json, os, sys
i = sys.argv[1]; p = f"public/{i}/props.json"; d = json.load(open(p))
for n, s in enumerate(d["segments"]):
    s["shotFiles"] = [f"{i}/img_{n}_{k}.jpg" for k in range(len(s.get("shots", []))) if os.path.exists(f"public/{i}/img_{n}_{k}.jpg")]
json.dump(d, open(p, "w"), ensure_ascii=False)
PYEOF
npx remotion render src/index.ts Panjang "out/$ID.mp4" --props="public/$ID/props.json" --codec=h264 --crf=22 --audio-bitrate=256k --concurrency=4
node scripts/thumbnail.js "$C" "out/$ID.jpg"
# ikut disimpan di artifact: waktu kata untuk takarir, dan sidik jari naskah
cp "public/$ID/props.json" "out/$ID.props.json"
$PY scripts/render_key.py "$C" > "out/$ID.render-key"
