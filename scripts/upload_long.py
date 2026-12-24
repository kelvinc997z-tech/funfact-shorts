"""Unggah video panjang lanskap (bukan Shorts) ke YouTube. Memakai helper upload_short.py.
Pakai: python upload_long.py ../out/<id>.mp4 --content ../content-long/<id>.json --props ../public/<id>/props.json
       --thumbnail ../out/<id>.jpg --token ../token_drack.json [--privacy public|private]"""
import argparse, json, sys, time
from googleapiclient.discovery import build
import seo
from upload_short import load_credentials, probe, upload, extras

p = argparse.ArgumentParser()
p.add_argument("video"); p.add_argument("--content", required=True); p.add_argument("--props")
p.add_argument("--thumbnail"); p.add_argument("--token", default="token.json")
p.add_argument("--privacy", default="public", choices=["private", "unlisted", "public"])
p.add_argument("--category", default="27")
p.add_argument("--channel", choices=list(seo.PROFILES), help="tolak unggah kalau token bukan milik channel ini")
p.add_argument("--publish-at", help="jadwal tayang ISO 8601, mis. 2026-12-17T00:00:00+07:00 (video diunggah privat lalu tayang otomatis)")
a = p.parse_args()
c = json.load(open(a.content)); info = probe(a.video)
if not info or info[0] <= info[1]: sys.exit("Video harus lanskap.")
print(f"Video: {info[0]}x{info[1]}, {info[2]:.1f} detik")
desc = seo.with_answers(c)
if "{{BAB}}" in desc: sys.exit("Deskripsi masih berisi {{BAB}}; isi daftar bab dulu.")
if len(c["title"]) > 100: sys.exit("Judul > 100 karakter.")
if len(desc) > 4900: sys.exit("Deskripsi > 4900 karakter.")
body = {"snippet": {"title": c["title"], "description": desc, "tags": c["tags"], "categoryId": a.category,
                    "defaultLanguage": "id", "defaultAudioLanguage": "id"},
        "status": {"privacyStatus": "private" if a.publish_at else a.privacy, "selfDeclaredMadeForKids": False}}
if a.publish_at:
    import datetime
    body["status"]["publishAt"] = datetime.datetime.fromisoformat(a.publish_at).astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
if c.get("ai_label"): body["status"]["containsSyntheticMedia"] = True  # label "konten sintetis" YouTube: ada ilustrasi AI yang mirip foto
if c.get("en"): body["localizations"] = {"en": {"title": c["en"]["title"][:100], "description": c["en"].get("description", "")}}
yt = build("youtube", "v3", credentials=load_credentials(a.token))
if a.channel and [x["id"] for x in yt.channels().list(part="id", mine=True).execute().get("items", [])] != [seo.PROFILES[a.channel]["channel_id"]]:
    sys.exit(f"Token ini bukan milik channel {a.channel}. Tidak ada yang diunggah.")
r = upload(yt, a.video, body, part="snippet,status,localizations" if "localizations" in body else "snippet,status"); vid = r["id"]; print("Video ID:", vid, "https://youtu.be/" + vid)
if a.thumbnail:
    from googleapiclient.http import MediaFileUpload
    try: yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(a.thumbnail)).execute(); print("Thumbnail: OK")
    except Exception as e: print("Thumbnail gagal:", e)
class A: pass
x = A(); x.props = a.props; x.playlist = ""; x.publish_at = a.publish_at
extras(yt, vid, x, c)
pl_name = c.get("playlist")
if pl_name:  # playlist dengan deskripsi sesuai niche Drack Bercerita
    try:
        pls = yt.playlists().list(part="snippet", mine=True, maxResults=50).execute().get("items", [])
        pl = next((i["id"] for i in pls if i["snippet"]["title"] == pl_name), None)
        if not pl:
            pl = yt.playlists().insert(part="snippet,status", body={"snippet": {"title": pl_name, "defaultLanguage": "id",
                 "description": "Kisah Nabi Muhammad dan para nabi dari Al-Qur'an dan hadis shahih. Video baru setiap hari jam 06.30 dan 17.40 WIB."},
                 "status": {"privacyStatus": "public"}}).execute()["id"]; time.sleep(5)
        yt.playlistItems().insert(part="snippet", body={"snippet": {"playlistId": pl, "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute()
        print("Playlist:", pl_name, "OK")
    except Exception as e: print("Playlist dilewati:", e)
