set -e
node_modules/.bin/remotion render src/index.ts Dokumenter ../Waktu/Kokoh-Klepon-Mesin-Waktu.mp4 --props=public/kokoh-long-004-mesin-waktu/props.json --browser-executable=/usr/bin/chromium --concurrency=4 --crf=19 --audio-bitrate=192k --timeout=90000 --overwrite
