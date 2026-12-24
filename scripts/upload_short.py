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
        )
    elif os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path)  # tanpa SCOPES: pakai semua izin yang sudah diberikan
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


def upload(youtube, path, body, part="snippet,status"):
    media = MediaFileUpload(path, chunksize=8 * 1024 * 1024, resumable=True)
    request = youtube.videos().insert(part=part, body=body, media_body=media)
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


def srt_from_props(props_path):
    """Subtitle Indonesia (SRT) dari timing kata ElevenLabs: membantu YouTube memahami isi video."""
    p = json.load(open(props_path)); lines = []; n = 0
    fmt = lambda t: f"{int(t//3600):02d}:{int(t%3600//60):02d}:{int(t%60):02d},{int(t*1000%1000):03d}"
    for tm in p["timings"]:
        ws = tm.get("words") or []
        for i in range(0, len(ws), 6):
            g = ws[i:i+6]; n += 1
            lines.append(f"{n}\n{fmt(g[0]['s'])} --> {fmt(g[-1]['e'])}\n{' '.join(w['w'] for w in g)}\n")
    return "\n".join(lines)

def extras(youtube, vid, args, content):
    """Langkah SEO tambahan; butuh izin youtube.force-ssl. Dilewati dengan aman kalau izin belum ada."""
    import io, seo
    from googleapiclient.http import MediaIoBaseUpload
    def safe(name, fn):
        try:
            fn(); print(f"{name}: OK")
        except HttpError as e:
            print(f"{name}: dilewati ({e.resp.status}{', perlu login ulang dengan izin tambahan' if e.resp.status in (401, 403) else ''})")
    if args.props:
        srt = srt_from_props(args.props)
        safe("Subtitle Indonesia", lambda: youtube.captions().insert(part="snippet",
             body={"snippet": {"videoId": vid, "language": "id", "name": "Indonesia", "isDraft": False}},
             media_body=MediaIoBaseUpload(io.BytesIO(srt.encode()), mimetype="application/octet-stream")).execute())
    if content.get("comment") and args.publish_at:
        print("Komentar pertama: menyusul otomatis setelah video tayang (first-comment.yml)")
    elif content.get("comment"):
        safe("Komentar pertama", lambda: youtube.commentThreads().insert(part="snippet",
             body={"snippet": {"videoId": vid, "topLevelComment": {"snippet": {"textOriginal": content["comment"]}}}}).execute())
    if args.playlist:
        def add_pl():
            pls = youtube.playlists().list(part="snippet", mine=True, maxResults=50).execute().get("items", [])
            pl = next((x["id"] for x in pls if x["snippet"]["title"] == args.playlist), None)
            if not pl:
                pl = youtube.playlists().insert(part="snippet,status", body={"snippet": {"title": args.playlist,
                     "description": seo.playlist_description(content, args.playlist), "defaultLanguage": "id"},
                     "status": {"privacyStatus": "public"}}).execute()["id"]
                time.sleep(5)  # playlist baru butuh waktu sebelum bisa diisi (409)
            youtube.playlistItems().insert(part="snippet", body={"snippet": {"playlistId": pl,
                "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute()
        safe(f"Playlist '{args.playlist}'", add_pl)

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
    p.add_argument("--content", help="content JSON (untuk caption, komentar, playlist, terjemahan)")
    p.add_argument("--props", help="props.json hasil make_audio (timing kata untuk subtitle)")
    p.add_argument("--playlist", default="Fakta Seram", help="nama playlist tujuan ('' = tidak)")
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
            "defaultLanguage": "id",
            "defaultAudioLanguage": "id",
        },
        "status": status,
    }

    content = json.load(open(args.content)) if args.content else {}
    if content.get("en"):  # judul & deskripsi bahasa Inggris untuk penonton luar negeri
        body["localizations"] = {"en": {"title": content["en"]["title"][:100], "description": content["en"].get("description", "")}}
        body["snippet"]["defaultLanguage"] = "id"
    youtube = build("youtube", "v3", credentials=load_credentials(args.token))
    if content.get("id"):  # SEO otomatis: tag diperkaya riset kata kunci, deskripsi + tautan internal
        try:
            import seo
            desc2, tags2 = seo.enrich(content, youtube)
            body["snippet"]["description"], body["snippet"]["tags"] = desc2, tags2
            print(f"SEO: {len(tags2)} tag ({len(','.join(tags2))} karakter), deskripsi {len(desc2)} karakter")
        except Exception as e:
            print(f"SEO tambahan dilewati: {e}")
    print(f"Mengupload {args.video} ...")
    part = "snippet,status,localizations" if "localizations" in body else "snippet,status"
    resp = upload(youtube, args.video, body, part)
    vid = resp["id"]
    print(f"Selesai. Status: {resp['status']['privacyStatus']}")
    publish_at = resp["status"].get("publishAt")
    if args.publish_at and not publish_at:
        try:
            items = youtube.videos().list(part="status", id=vid).execute().get("items", [])
            publish_at = items[0]["status"].get("publishAt") if items else None
        except HttpError as error:
            print(f"Verifikasi publishAt gagal ({error.resp.status}).")
    if publish_at:
        print(f"PublishAt: {publish_at}")
    if args.thumbnail:
        try:
            youtube.thumbnails().set(videoId=vid, media_body=MediaFileUpload(args.thumbnail)).execute()
            print("Thumbnail terpasang.")
        except HttpError as e:
            print(f"Thumbnail gagal dipasang ({e.resp.status}): channel mungkin belum diverifikasi nomor HP. Video tetap terupload.")
    extras(youtube, vid, args, content)
    print(f"https://youtube.com/shorts/{vid}")


if __name__ == "__main__":
    main()
