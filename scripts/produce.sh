#!/usr/bin/env bash
# Pakai: scripts/produce.sh content/<id>.json [--no-upload]
# Buat narasi (ElevenLabs) -> render (Remotion) -> upload ke YouTube Shorts.
set -euo pipefail
cd "$(dirname "$0")/.."
C="$1"; ID=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['id'])" "$C")
PY=${PYTHON:-python3}
$PY scripts/make_audio.py "$C"
npx remotion render src/index.ts FunFact "out/$ID.mp4" --props="public/$ID/props.json" --codec=h264 --crf=20
if [[ "${2:-}" != "--no-upload" ]]; then
  ARGS=(--title "$(jq -r .title "$C")" --description "$(jq -r .description "$C")" --tags "$(jq -r '.tags|join(",")' "$C")" --category 27 --privacy public)
  PUB=$(jq -r '.publish_at // empty' "$C"); [[ -n "$PUB" ]] && ARGS+=(--publish-at "$PUB")
  (cd scripts && $PY upload_short.py "../out/$ID.mp4" "${ARGS[@]}" --token "${YT_TOKEN:-../token.json}") | tee "out/$ID.upload.log"
fi
