"""Upload satu video ke YouTube Shorts.

Contoh:
    python upload_short.py video.mp4 --title "Tips cepat" --description "..." \
        --tags tips,tutorial --privacy private
    python upload_short.py video.mp4 --title "Besok pagi" --publish-at 2026-12-10T08:00:00+07:00

Kredensial diambil dari token.json, atau dari env var
YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (untuk server/CI).
"""
import argparse
import json
import os
import subprocess
import sys
import time

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.readonly"]
MAX_SHORT_SECONDS = 180
RETRY_STATUS = {500, 502, 503, 504}


def load_credentials(token_path):
    if os.environ.get("YT_REFRESH_TOKEN"):
        creds = Credentials(
            token=None,
            refresh_token=os.environ["YT_REFRESH_TOKEN"],
            client_id=os.environ["YT_CLIENT_ID"],
            client_secret=os.environ["YT_CLIENT_SECRET"],
            token_uri="https://oauth2.googleapis.com/token",
            scopes=SCOPES,
        )
    elif os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)
    else:
        sys.exit("Kredensial tidak ditemukan. Jalankan auth.py dulu, atau set env YT_*.")
    if not creds.valid:
        creds.refresh(Request())
        if os.path.exists(token_path) and not os.environ.get("YT_REFRESH_TOKEN"):
            with open(token_path, "w") as f:
                f.write(creds.to_json())
    return creds


def probe(path):
    """Kembalikan (lebar, tinggi, durasi detik) pakai ffprobe; None kalau ffprobe tidak ada."""
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width,height:stream_tags=rotate:format=duration",
             "-of", "json", path],
            capture_output=True, text=True, check=True).stdout
    except (FileNotFoundError, subprocess.CalledProcessError):
        return None
    data = json.loads(out)
    s = data["streams"][0]
    w, h = s["width"], s["height"]
    if s.get("tags", {}).get("rotate") in ("90", "270", "-90"):
        w, h = h, w
    return w, h, float(data["format"]["duration"])


def check_short(path, force):
    info = probe(path)
    if info is None:
        print("Peringatan: ffprobe tidak ada, format video tidak dicek.")
        return
    w, h, dur = info
    problems = []
    if h < w:
        problems.append(f"video tidak vertikal ({w}x{h}); Shorts butuh rasio 9:16 atau 1:1")
    if dur > MAX_SHORT_SECONDS:
        problems.append(f"durasi {dur:.0f} detik, maksimal Shorts {MAX_SHORT_SECONDS} detik")
    print(f"Video: {w}x{h}, {dur:.1f} detik")
    if problems:
        msg = "; ".join(problems)
        if force:
            print("Peringatan: " + msg)
        else:
            sys.exit("Bukan format Shorts: " + msg + " (pakai --force untuk tetap upload)")


def upload(youtube, path, body):
    media = MediaFileUpload(path, chunksize=8 * 1024 * 1024, resumable=True)
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response, retries = None, 0
    while response is None:
        try:
            status, response = request.next_chunk()
            if status:
                print(f"  upload {int(status.progress() * 100)}%")
        except HttpError as e:
            if e.resp.status in RETRY_STATUS and retries < 5:
                retries += 1
                time.sleep(2 ** retries)
                continue
            raise
    return response


def main():
    p = argparse.ArgumentParser()
    p.add_argument("video")
    p.add_argument("--title", required=True)
    p.add_argument("--description", default="")
    p.add_argument("--tags", default="", help="dipisah koma")
    p.add_argument("--privacy", choices=["private", "unlisted", "public"], default="private")
    p.add_argument("--publish-at", help="ISO 8601, mis. 2026-12-10T08:00:00+07:00 (otomatis private sampai waktunya)")
    p.add_argument("--category", default="22", help="ID kategori YouTube (22 = People & Blogs)")
    p.add_argument("--made-for-kids", action="store_true")
    p.add_argument("--token", default="token.json")
    p.add_argument("--thumbnail", help="file JPG/PNG thumbnail (maks 2MB)")
    p.add_argument("--force", action="store_true", help="tetap upload walau bukan format Shorts")
    args = p.parse_args()

    check_short(args.video, args.force)

    title = args.title
    description = args.description
    if "#shorts" not in (title + " " + description).lower():
        description = (description + "\n\n#Shorts").strip()
    if len(title) > 100:
        sys.exit("Judul maksimal 100 karakter.")

    status = {"privacyStatus": args.privacy, "selfDeclaredMadeForKids": args.made_for_kids}
    if args.publish_at:
        status["privacyStatus"] = "private"
        status["publishAt"] = args.publish_at

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": [t.strip() for t in args.tags.split(",") if t.strip()],
            "categoryId": args.category,
        },
        "status": status,
    }

    youtube = build("youtube", "v3", credentials=load_credentials(args.token))
    print(f"Mengupload {args.video} ...")
    resp = upload(youtube, args.video, body)
    vid = resp["id"]
    print(f"Selesai. Status: {resp['status']['privacyStatus']}")
    if args.thumbnail:
        try:
            youtube.thumbnails().set(videoId=vid, media_body=MediaFileUpload(args.thumbnail)).execute()
            print("Thumbnail terpasang.")
        except HttpError as e:
            print(f"Thumbnail gagal dipasang ({e.resp.status}): channel mungkin belum diverifikasi nomor HP. Video tetap terupload.")
    print(f"https://youtube.com/shorts/{vid}")


if __name__ == "__main__":
    main()
