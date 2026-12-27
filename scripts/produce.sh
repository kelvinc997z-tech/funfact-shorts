#!/usr/bin/env bash
# Pakai: scripts/produce.sh content/<id>.json [--no-upload | --upload-only]
# --upload-only: pakai hasil render di out/ (tanpa render ulang), langsung upload.
# Buat narasi (ElevenLabs) -> render (Remotion) -> upload ke YouTube Shorts.
set -euo pipefail
cd "$(dirname "$0")/.."
C="$1"; ID=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['id'])" "$C")
PY=${PYTHON:-python3}
# Pembuka uji dipakai untuk run harian, dan untuk render di muka (--no-upload dengan PUBLISH_DATE).
if [[ -n "${HOOK_EXPERIMENT_CHANNEL:-}" && "${PUBLISH_NOW:-}" != true && ( -z "${2:-}" || ( "$2" == --no-upload && -n "${PUBLISH_DATE:-}" ) ) ]]; then
  EXP_DAY=${PUBLISH_DATE:-$(TZ=Asia/Jakarta date +%F)}
  EXP_CONTENT="out/$ID.experiment.json"
  mkdir -p out
  EXP_TAG=$($PY scripts/prepare_experiment.py "$HOOK_EXPERIMENT_CHANNEL" "$EXP_DAY" "$C" "$EXP_CONTENT")
  if [[ "$EXP_TAG" == drack-hook-14d:* ]]; then
    C="$EXP_CONTENT"
    printf '%s\n' "$EXP_TAG" > "out/$ID.experiment-tag"
  elif [[ -n "$EXP_TAG" ]]; then
    echo "$EXP_TAG"
  fi
fi
if [[ "${2:-}" != "--upload-only" ]]; then
# Gambar AI dibuat lebih dulu daripada narasi, supaya kalau gagal tidak ada kredit ElevenLabs yang terbuang.
timeout "${IMG_TIMEOUT:-4500}" $PY scripts/gen_images.py "$C" || echo "PERINGATAN: gambar AI gagal atau melewati batas waktu"
# Gaya film tidak punya adegan cadangan: tanpa gambar, layarnya hitam. Jadi berhenti di sini; run berikutnya mencoba lagi.
if [[ "$(jq -r '.style // empty' "$C")" == film ]]; then
  KURANG=$(jq -r '.segments|to_entries[]|.key as $n|(.value.shots//[])|keys[]|"img_\($n)_\(.).jpg"' "$C" | while read -r f; do [[ -s "public/$ID/$f" ]] || echo "$f"; done)
  if [[ -n "$KURANG" ]]; then echo "::error::Gambar kurang ($(wc -l <<<"$KURANG") file), video tidak dirender dan tidak diunggah: $(tr '\n' ' ' <<<"$KURANG")"; exit 1; fi
fi
$PY scripts/reuse_audio.py "$C" || $PY scripts/make_audio.py "$C"
# peta kedalaman untuk parallax 2.5D (gaya film); kalau gagal, gambar tetap tampil tanpa parallax
[[ "$(jq -r '.style // empty' "$C")" == film ]] && { timeout 600 $PY scripts/gen_depth.py "$C" || echo "PERINGATAN: peta kedalaman gagal"; }
$PY - "$ID" <<'PYEOF'
import json, os, sys
i = sys.argv[1]; p = f"public/{i}/props.json"; d = json.load(open(p))
for n, s in enumerate(d["segments"]):
    if s.get("image") and not os.path.exists(f"public/{i}/img_{n}.jpg"):
        s.pop("image"); print(f"segmen {n}: tanpa gambar AI")
    if s.get("shots"):
        ks = [k for k in range(len(s["shots"])) if os.path.exists(f"public/{i}/img_{n}_{k}.jpg")]
        s["shotFiles"] = [f"{i}/img_{n}_{k}.jpg" for k in ks]
        s["depthFiles"] = [f"{i}/img_{n}_{k}_d.png" if os.path.exists(f"public/{i}/img_{n}_{k}_d.png") else None for k in ks]
json.dump(d, open(p, "w"), ensure_ascii=False)
PYEOF
case "$(jq -r '.style // empty' "$C")" in horror) COMP=FaktaSeram;; film) COMP=Film;; *) COMP=FunFact;; esac
npx remotion render src/index.ts $COMP "out/$ID.mp4" --props="public/$ID/props.json" --codec=h264 --crf=20 --audio-bitrate=256k && ffmpeg -loglevel error -y -i "out/$ID.mp4" -c:v libx264 -crf 27 -preset slow -c:a copy -movflags +faststart "out/$ID.small.mp4" && mv "out/$ID.small.mp4" "out/$ID.mp4"
node scripts/thumbnail.js "$C" "out/$ID.jpg"
# ikut disimpan di artifact: waktu kata untuk subtitle, dan sidik jari naskah supaya hasil ini bisa dipakai ulang
cp "public/$ID/props.json" "out/$ID.props.json"
$PY scripts/render_key.py "$C" > "out/$ID.render-key"
fi
if [[ "${2:-}" != "--no-upload" ]]; then
  # thumbnail yang sudah diperbaiki di repo menggantikan thumbnail bawaan render lama, selama naskahnya masih sama
  if [[ "${2:-}" == "--upload-only" && -s "site/thumbs/$ID.jpg" && -s "out/$ID.render-key" ]] \
    && [[ "$(jq -r --arg i "$ID" '.[$i] // empty' site/thumbs/kunci.json 2>/dev/null)" == "$(cat "out/$ID.render-key")" ]]; then
    cp "site/thumbs/$ID.jpg" "out/$ID.jpg"; echo "Thumbnail dari site/thumbs dipakai."
  fi
  # Gunakan JPG hook pada render baru maupun arsip sebelum revisi sampul.
  if [[ -s "out/$ID.render-key" ]] && jq -e --arg id "$ID" --arg key "$(cat "out/$ID.render-key")" '.[$id] // [] | index($key) != null' scripts/drack_cover_keys.json >/dev/null; then
    for cover in "site/covers/$ID.jpg" "site/thumbs/$ID.jpg"; do
      if [[ -s "$cover" ]]; then cp "$cover" "out/$ID.jpg"; break; fi
    done
  fi
  ARGS=(--title "$(jq -r .title "$C")" --description "$(jq -r .description "$C")" --tags "$(jq -r '.tags|join(",")' "$C")" --category 24 --privacy public --thumbnail "../out/$ID.jpg" --content "../$C" --playlist "$(jq -r '.playlist // "Fakta Seram"' "$C")")
  if [[ -f "public/$ID/props.json" ]]; then ARGS+=(--props "../public/$ID/props.json")
  elif [[ -f "out/$ID.props.json" ]]; then ARGS+=(--props "../out/$ID.props.json"); fi
  PUB=$(jq -r '.publish_at // empty' "$C")
  [[ -z "$PUB" && -n "${PUBLISH_AT_TIME:-}" ]] && PUB="$(TZ=Asia/Jakarta date +%F)T${PUBLISH_AT_TIME}:00+07:00"  # jadwal tayang harian (Drack: 17:40)
  # tanggal/jam pilihan dari dasbor (WIB); kosong = jadwal harian
  if [[ -z "$(jq -r '.publish_at // empty' "$C")" && ( -n "${PUBLISH_DATE:-}" || -n "${PUBLISH_TIME:-}" ) ]]; then
    PUB="${PUBLISH_DATE:-$(TZ=Asia/Jakarta date +%F)}T${PUBLISH_TIME:-${PUBLISH_AT_TIME:-}}:00+07:00"
    [[ "$PUB" == *"T:00+07:00" ]] && PUB=""
  fi
  [[ "${PUBLISH_NOW:-}" == "true" ]] && PUB=""  # "Posting sekarang" dari dasbor: tayang langsung, tanpa jadwal
  # jadwal yang sudah lewat (atau kurang dari 5 menit lagi) -> tayang langsung
  [[ -n "$PUB" ]] && [[ $(date -d "$PUB" +%s) -lt $(( $(date +%s) + 300 )) ]] && { echo "Jadwal $PUB sudah lewat/terlalu dekat: tayang langsung"; PUB=""; }
  [[ -n "$PUB" ]] && ARGS+=(--publish-at "$PUB")
  (cd scripts && $PY upload_short.py "../out/$ID.mp4" "${ARGS[@]}" --token "${YT_TOKEN:-../token.json}") | tee "out/$ID.upload.log"
fi
