#!/usr/bin/env bash
# Cari hasil render (artifact GitHub Actions) yang persis cocok dengan naskah dan pembuka uji hari ini.
# Cocok -> berkas disalin ke out/ dan "1" dicetak; tidak cocok / gagal -> "0" (alur biasa: render ulang).
# Pakai: scripts/find_render.sh content/<id>.json   (butuh GH_TOKEN dan GITHUB_REPOSITORY)
set -uo pipefail
cd "$(dirname "$0")/.."
C="$1"; ID=$(basename "$C" .json); TMP=$(mktemp -d); mkdir -p out
trap 'rm -rf "$TMP"' EXIT
WANT="$C"
if [[ -n "${HOOK_EXPERIMENT_CHANNEL:-}" ]]; then
  DAY=${PUBLISH_DATE:-$(TZ=Asia/Jakarta date +%F)}
  python3 scripts/prepare_experiment.py "$HOOK_EXPERIMENT_CHANNEL" "$DAY" "$C" "$TMP/exp.json" >&2 || { echo 0; exit 0; }
  [[ -f "$TMP/exp.json" ]] && WANT="$TMP/exp.json"
fi
KEY=$(python3 scripts/render_key.py "$WANT") || { echo 0; exit 0; }
# hanya artifact dari repo ini sendiri (bukan dari fork), yang terbaru dulu
URLS=$(gh api "repos/$GITHUB_REPOSITORY/actions/artifacts?name=$ID&per_page=20" \
  --jq '[.artifacts[]|select(.expired==false and .workflow_run.head_repository_id==.workflow_run.repository_id)][0:3][].archive_download_url' 2>/dev/null) || { echo 0; exit 0; }
# Hanya terima render lama jika perubahan persis revisi sampul yang tercatat.
LEGACY=$(jq -r --arg id "$ID" --arg key "$KEY" '.[$id] | select(.[0] == $key) | .[1] // empty' scripts/drack_cover_keys.json)
for U in $URLS; do
  rm -rf "$TMP/a"; mkdir "$TMP/a"
  gh api "$U" > "$TMP/a.zip" 2>/dev/null && unzip -qo "$TMP/a.zip" -d "$TMP/a" || continue
  if [[ -s "$TMP/a/$ID.mp4" && -s "$TMP/a/$ID.jpg" && -s "$TMP/a/$ID.render-key" && ( "$(cat "$TMP/a/$ID.render-key")" == "$KEY" || ( -n "$LEGACY" && "$(cat "$TMP/a/$ID.render-key")" == "$LEGACY" ) ) ]] \
    && jq -e 'all(.segments[]; ((.shots//[])|length) == ((.shotFiles//[])|length))' "$TMP/a/$ID.props.json" >/dev/null 2>&1; then  # semua gambar lengkap
    cp "$TMP/a/$ID".* out/ && { echo "Hasil render siap pakai ditemukan untuk $ID." >&2; echo 1; exit 0; }
  fi
done
echo "Tidak ada hasil render yang cocok untuk $ID." >&2; echo 0
