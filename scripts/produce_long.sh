#!/usr/bin/env bash
# Video panjang lanskap (kisah/sirah). Pakai: scripts/produce_long.sh content-long/<id>.json
# Tidak mengunggah apa pun; hasil di out/<id>.mp4. TTS=mms untuk uji layout gratis (tanpa kuota ElevenLabs).
set -euo pipefail
cd "$(dirname "$0")/.."
C="$1"; ID=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['id'])" "$C")
PY=${PYTHON:-python3}
mkdir -p public/fonts && cp assets/fonts/amiri-700.woff2 public/fonts/
$PY scripts/make_audio.py "$C"
$PY scripts/gen_images.py "$C"
$PY - "$ID" <<'PYEOF'
import json, os, sys
i = sys.argv[1]; p = f"public/{i}/props.json"; d = json.load(open(p))
for n, s in enumerate(d["segments"]):
    s["shotFiles"] = [f"{i}/img_{n}_{k}.jpg" for k in range(len(s.get("shots", []))) if os.path.exists(f"public/{i}/img_{n}_{k}.jpg")]
json.dump(d, open(p, "w"), ensure_ascii=False)
PYEOF
npx remotion render src/index.ts Panjang "out/$ID.mp4" --props="public/$ID/props.json" --codec=h264 --crf=22 --audio-bitrate=256k --concurrency=4
