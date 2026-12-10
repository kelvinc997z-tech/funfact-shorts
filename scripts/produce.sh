#!/usr/bin/env bash
# Pakai: scripts/produce.sh content/<id>.json [--no-upload]
# Buat narasi (ElevenLabs) -> render (Remotion) -> upload ke YouTube Shorts.
set -euo pipefail
cd "$(dirname "$0")/.."
C="$1"; ID=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['id'])" "$C")
PY=${PYTHON:-python3}
$PY scripts/make_audio.py "$C"
# gambar AI gratis untuk layar penjelas; kalau gagal, segmen itu kembali ke adegan kartun
$PY scripts/gen_images.py "$C" || echo "PERINGATAN: gambar AI gagal, pakai adegan kartun"
$PY - "$ID" <<'PYEOF'
import json, os, sys
i = sys.argv[1]; p = f"public/{i}/props.json"; d = json.load(open(p))
for n, s in enumerate(d["segments"]):
    if s.get("image") and not os.path.exists(f"public/{i}/img_{n}.jpg"):
        s.pop("image"); print(f"segmen {n}: tanpa gambar AI")
    if s.get("shots"):
        s["shotFiles"] = [f"{i}/img_{n}_{k}.jpg" for k in range(len(s["shots"])) if os.path.exists(f"public/{i}/img_{n}_{k}.jpg")]
json.dump(d, open(p, "w"), ensure_ascii=False)
PYEOF
case "$(jq -r '.style // empty' "$C")" in horror) COMP=FaktaSeram;; film) COMP=Film;; *) COMP=FunFact;; esac
npx remotion render src/index.ts $COMP "out/$ID.mp4" --props="public/$ID/props.json" --codec=h264 --crf=20 --audio-bitrate=256k && ffmpeg -loglevel error -y -i "out/$ID.mp4" -c:v libx264 -crf 27 -preset slow -c:a copy -movflags +faststart "out/$ID.small.mp4" && mv "out/$ID.small.mp4" "out/$ID.mp4"
node scripts/thumbnail.js "$C" "out/$ID.jpg"
if [[ "${2:-}" != "--no-upload" ]]; then
  ARGS=(--title "$(jq -r .title "$C")" --description "$(jq -r .description "$C")" --tags "$(jq -r '.tags|join(",")' "$C")" --category 24 --privacy public --thumbnail "../out/$ID.jpg" --content "../$C" --props "../public/$ID/props.json")
  PUB=$(jq -r '.publish_at // empty' "$C"); [[ -n "$PUB" ]] && ARGS+=(--publish-at "$PUB")
  (cd scripts && $PY upload_short.py "../out/$ID.mp4" "${ARGS[@]}" --token "${YT_TOKEN:-../token.json}") | tee "out/$ID.upload.log"
fi
