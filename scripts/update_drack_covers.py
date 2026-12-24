"""Apply the approved Drack Bercerita cover set to matching Shorts."""
import json
import os
from pathlib import Path
import re

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

from upload_short import load_credentials

root = Path(__file__).resolve().parents[1]
site = root / "site"
videos = json.loads((site / "data" / "videos.json").read_text())
targets = {}
for video_id, row in videos.items():
    sid = row.get("sid", "")
    if not re.fullmatch(r"drack-[a-z0-9-]+", sid) or (sid == "drack-047-nafkah-keluarga" and video_id not in os.environ.get("COVER_VIDEO_IDS", "").split(",")):
        continue
    cover = site / "covers" / f"{sid}.jpg"
    if not cover.is_file():
        continue
    match = re.fullmatch(r"PT(?:(\d+)M)?(?:(\d+)S)?", row.get("dur", ""))
    if not match or not 0 < int(match[1] or 0) * 60 + int(match[2] or 0) <= 180:
        continue
    if not 0 < cover.stat().st_size <= 2_000_000:
        raise SystemExit(f"JPG tidak valid: {sid}")
    targets[video_id] = cover

requested = os.environ.get("COVER_VIDEO_IDS", "").strip()
if requested:
    identifiers = requested.split(",")
    if any(video_id not in targets for video_id in identifiers):
        raise SystemExit("Ada ID yang tidak memiliki cover Shorts Drack Bercerita.")
    targets = {video_id: targets[video_id] for video_id in identifiers}

if not targets:
    raise SystemExit("Tidak ada Shorts yang cocok.")
youtube = build("youtube", "v3", credentials=load_credentials("/dev/null"))
owned = youtube.channels().list(part="id", mine=True, maxResults=1).execute().get("items", [])
if len(owned) != 1:
    raise SystemExit("Kanal pemilik tidak dapat diverifikasi.")
channel_id = owned[0]["id"]
owner_rows = youtube.videos().list(part="snippet", id=",".join(targets), maxResults=50).execute().get("items", [])
if {item["id"] for item in owner_rows if item["snippet"]["channelId"] == channel_id} != targets.keys():
    raise SystemExit("Sebagian ID tidak cocok dengan kanal Drack Bercerita. Tidak ada thumbnail yang diubah.")

failed = []
for video_id, cover in targets.items():
    try:
        result = youtube.thumbnails().set(videoId=video_id, media_body=MediaFileUpload(str(cover), mimetype="image/jpeg")).execute()
        if not result.get("items"):
            raise RuntimeError("YouTube tidak mengembalikan thumbnail")
        print(f"DITERIMA {video_id} {cover.stem}", flush=True)
    except HttpError as error:
        failed.append(video_id)
        try:
            reasons = [item.get("reason", "") for item in json.loads(error.content)["error"].get("errors", [])]
        except (KeyError,ValueError,TypeError):
            reasons = []
        retry = error.resp.get("retry-after", "")
        print(f"GAGAL {video_id} HTTP {error.resp.status} {' '.join(reasons)} retry_after={retry}", flush=True)
        if error.resp.status in (401, 429) or b'"quotaExceeded"' in error.content:
            break
    except RuntimeError:
        failed.append(video_id)
        print(f"GAGAL {video_id}: respons kosong", flush=True)
if failed:
    raise SystemExit(f"Sebagian cover belum diterima. Target: {len(targets)}, gagal: {len(failed)}.")
print(f"YouTube menerima {len(targets)} cover Drack Bercerita.")
