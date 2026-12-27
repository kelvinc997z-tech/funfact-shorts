"""Terapkan SEO dari repo ke YouTube untuk video yang SUDAH tayang dan teks channel. Tanpa --apply hanya pratinjau.
Pakai: python scripts/seo_apply.py --channel drack [--ids drack-049-...,drack-050-...] [--teks-channel] [--playlist] [--apply]
Judul, deskripsi, tag, dan terjemahan diambil dari content JSON; teks channel dari branding/<nama>/channel.json."""
import argparse
import re
import json
import time
from pathlib import Path

from googleapiclient.discovery import build

import seo
from upload_short import load_credentials

ROOT = Path(__file__).resolve().parents[1]
PLAYLIST_IDS, NEW_PLAYLISTS = {}, {}
CHANNEL_FILE = {"drack": "branding/drack-bercerita/channel.json"}


def video_url_id(channel, cid):
    rec = ROOT / seo.PROFILES[channel]["uploaded_dir"] / f"{cid}.txt"
    if not rec.is_file():
        raise SystemExit(f"{cid} belum tercatat terunggah.")
    return rec.read_text().split()[0].rstrip("/").split("/")[-1]


def load(channel, cid):
    """Naskah Short, atau video panjang dari content-long/."""
    for d in (seo.PROFILES[channel]["content_dir"], "content-kokoh-long" if channel=="kokoh" else "content-long"):
        f = ROOT / d / f"{cid}.json"
        if f.is_file():
            return json.loads(f.read_text())
    raise SystemExit(f"Naskah {cid} tidak ditemukan.")


def add_to_playlist(yt, c, vid, apply):
    """Pastikan video ada di playlist serinya. Playlist lain tidak diubah dan video tidak dikeluarkan dari mana pun."""
    name = c.get("playlist")
    if not name:
        return
    if name not in PLAYLIST_IDS:
        page = None
        while True:
            r = yt.playlists().list(part="snippet", mine=True, maxResults=50, pageToken=page).execute()
            PLAYLIST_IDS.update({p["snippet"]["title"]: p["id"] for p in r.get("items", [])})
            page = r.get("nextPageToken")
            if not page:
                break
    pid = PLAYLIST_IDS.get(name)
    if pid and (pid in NEW_PLAYLISTS and vid in NEW_PLAYLISTS[pid] or pid not in NEW_PLAYLISTS and yt.playlistItems().list(
            part="id", playlistId=pid, videoId=vid).execute().get("items")):
        print(f"  playlist: tetap ({name})")
        return
    print(f"  playlist: masuk ke {name}" + ("" if pid else " (playlist baru)"))
    if not apply:
        return
    if not pid:
        pid = yt.playlists().insert(part="snippet,status", body={
            "snippet": {"title": name, "description": seo.playlist_description(c, name), "defaultLanguage": "id"},
            "status": {"privacyStatus": "public"}}).execute()["id"]
        PLAYLIST_IDS[name], NEW_PLAYLISTS[pid] = pid, set()
        time.sleep(5)
    yt.playlistItems().insert(part="snippet", body={"snippet": {
        "playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute()
    if pid in NEW_PLAYLISTS:
        NEW_PLAYLISTS[pid].add(vid)


def show(name, old, new):
    print(f"  {name}: tetap" if old == new else f"  {name}:\n    lama: {old}\n    baru: {new}")


def update_video(yt, channel, cid, channel_id, apply, playlist=False):
    c = load(channel, cid)
    vid = video_url_id(channel, cid)
    items = yt.videos().list(part="snippet,localizations,status", id=vid).execute().get("items", [])
    if not items or items[0]["snippet"]["channelId"] != channel_id:
        raise SystemExit(f"{cid} ({vid}) tidak ditemukan di channel ini.")
    sn, loc = items[0]["snippet"], items[0].get("localizations", {})
    # video panjang memakai deskripsi dan tag apa adanya, sama seperti upload_long.py (tanpa #shorts)
    desc, tags = (seo.with_answers(c), c["tags"]) if c.get("format") == "long" else seo.enrich(c, yt)
    st = items[0]["status"]
    print(f"== {cid} {vid} ({st['privacyStatus']}{', tayang ' + st['publishAt'] if st.get('publishAt') else ''})")
    regular = channel == "kokoh" and cid.startswith("kokoh-long-")
    if regular:
        chapters = re.findall(r"^\d+:\d+.*", sn["description"], re.M)
        if "{{BAB}}" in desc or any(line not in desc for line in chapters):
            raise SystemExit("Periksa bab video sebelum menerapkan metadata.")
        print("Bab dipertahankan", len(chapters))
    show("judul", sn["title"], c["title"])
    show("deskripsi", f"{len(sn.get('description', ''))} karakter", f"{len(desc)} karakter")
    show("tag", sorted(sn.get("tags", [])), sorted(tags))
    body = {k: sn[k] for k in ("categoryId", "defaultLanguage", "defaultAudioLanguage") if k in sn}
    body.update(title=c["title"], description=desc, tags=tags)
    body.setdefault("defaultLanguage", "id")
    loc[body["defaultLanguage"]] = {"title": c["title"], "description": desc}
    if c.get("en"):
        loc["en"] = {"title": c["en"]["title"][:100], "description": c["en"].get("description", "")}
    def differences(snippet):
        def norm(k, value):
            if k=="tags":
                return sorted(set(x.strip().casefold() for x in value))
            return " ".join(value.split())
        return [k for k in ("title","description","tags") if norm(k,snippet.get(k, [] if k=="tags" else "")) != norm(k,body[k])]
    changed = differences(sn)
    if apply and (not regular or changed):
        yt.videos().update(part="snippet,localizations", body={"id": vid, "snippet": body, "localizations": loc}).execute()
        print("  DITERAPKAN")
    if playlist:
        add_to_playlist(yt, c, vid, apply)
    if regular and apply:
        from googleapiclient.http import MediaFileUpload
        image = ROOT / "site" / "thumbs" / (cid + ".jpg")
        if vid != "otKAE7gv9zs":
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(image))).execute()
        print("Sampul OK", vid)
        for attempt in range(3):
            v = yt.videos().list(part="snippet,status",id=vid).execute()["items"][0]
            if not differences(v["snippet"]):
                break
            time.sleep(3)
        else:
            print("Selisih",vid,differences(v["snippet"]),len(v["snippet"]["description"]),set(body["tags"])-set(v["snippet"].get("tags",[])))
        assert all(v["status"].get(k)==st.get(k) for k in ("privacyStatus","publishAt"))
        print("Status", vid, differences(v["snippet"]), v["status"].get("publishAt","public"))


def make_private(yt, channel, cid, channel_id, apply):
    """Sembunyikan video dari publik. Video tidak dihapus dan bisa dibuka lagi dari YouTube Studio."""
    vid = video_url_id(channel, cid)
    items = yt.videos().list(part="snippet,status", id=vid).execute().get("items", [])
    if not items or items[0]["snippet"]["channelId"] != channel_id:
        raise SystemExit(f"{cid} ({vid}) tidak ditemukan di channel ini.")
    st = items[0]["status"]
    print(f"== {cid} {vid}: {st['privacyStatus']} -> private")
    if apply and st["privacyStatus"] != "private":
        # pengaturan lain dikirim balik apa adanya; yang tidak dikirim akan direset YouTube
        body = {k: st[k] for k in ("license", "embeddable", "publicStatsViewable", "selfDeclaredMadeForKids",
                                   "containsSyntheticMedia") if k in st}
        yt.videos().update(part="status", body={"id": vid, "status": {**body, "privacyStatus": "private"}}).execute()
        print("  DITERAPKAN")


def publish_now(yt, channel, cid, channel_id, apply):
    """Tayangkan sekarang video yang sudah terjadwal (jadwal lamanya hilang). Hanya untuk naskah yang disetujui."""
    f = next((f for d in (seo.PROFILES[channel]["content_dir"], "content-long", "content-kokoh-long") if (f := ROOT / d / f"{cid}.json").is_file()), None)
    c = json.loads(f.read_text()) if f else {}
    if c.get("approved") is not True or c.get("percobaan") or c.get("privat"):
        raise SystemExit(f"{cid} belum disetujui tayang.")
    vid = video_url_id(channel, cid)
    get = lambda: yt.videos().list(part="snippet,status", id=vid).execute().get("items", [])
    items = get()
    if not items or items[0]["snippet"]["channelId"] != channel_id:
        raise SystemExit(f"{cid} ({vid}) tidak ditemukan di channel ini.")
    st = items[0]["status"]
    print(f"== {cid} {vid}: {st['privacyStatus']}, jadwal {st.get('publishAt')}, {st.get('uploadStatus')} -> public")
    if st["privacyStatus"] == "public":
        print("  sudah tayang"); return
    if not st.get("publishAt") or st.get("uploadStatus") != "processed":
        raise SystemExit(f"{cid} tidak sedang terjadwal atau belum selesai diproses YouTube.")
    if apply:
        body = {k: st[k] for k in ("license", "embeddable", "publicStatsViewable", "selfDeclaredMadeForKids",
                                   "containsSyntheticMedia") if k in st}
        yt.videos().update(part="status", body={"id": vid, "status": {**body, "privacyStatus": "public"}}).execute()
        now = get()[0]
        print("  DITERAPKAN, status sekarang:", now["status"]["privacyStatus"], now["snippet"]["publishedAt"])


def update_channel(yt, channel, channel_id, apply):
    new = json.loads((ROOT / CHANNEL_FILE[channel]).read_text())
    item = yt.channels().list(part="brandingSettings", id=channel_id).execute()["items"][0]
    bs = item["brandingSettings"]  # dikirim balik utuh, supaya banner dan pengaturan lain tidak terhapus
    ch = bs["channel"]
    kw = " ".join(f'"{k}"' if " " in k else k for k in new["keywords"])
    if len(kw) > 500 or len(new["description"]) > 1000:
        raise SystemExit("Teks channel terlalu panjang (deskripsi 1000, kata kunci 500 karakter).")
    print("== teks channel")
    show("deskripsi", ch.get("description", ""), new["description"])
    show("kata kunci", ch.get("keywords", ""), kw)
    ch["description"], ch["keywords"] = new["description"], kw
    if apply:
        yt.channels().update(part="brandingSettings", body={"id": channel_id, "brandingSettings": bs}).execute()
        print("  DITERAPKAN")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--channel", choices=sorted(seo.PROFILES), required=True)
    p.add_argument("--ids", default="")
    p.add_argument("--teks-channel", action="store_true")
    p.add_argument("--playlist", action="store_true", help="masukkan juga ke playlist serinya")
    p.add_argument("--privat", default="", help="ID naskah yang videonya disembunyikan dari publik")
    p.add_argument("--tayang", default="", help="ID naskah terjadwal yang ditayangkan sekarang")
    p.add_argument("--apply", action="store_true")
    a = p.parse_args()
    yt = build("youtube", "v3", credentials=load_credentials("/dev/null"))
    want = seo.PROFILES[a.channel]["channel_id"]
    mine = [x["id"] for x in yt.channels().list(part="id", mine=True).execute().get("items", [])]
    if mine != [want]:
        raise SystemExit("Token ini bukan untuk channel yang dipilih. Tidak ada yang diubah.")
    if a.teks_channel:
        update_channel(yt, a.channel, want, a.apply)
    for cid in filter(None, (x.strip() for x in a.privat.split(","))):
        make_private(yt, a.channel, cid, want, a.apply)
    for cid in filter(None, (x.strip() for x in a.tayang.split(","))):
        publish_now(yt, a.channel, cid, want, a.apply)
    for cid in filter(None, (x.strip() for x in a.ids.split(","))):
        update_video(yt, a.channel, cid, want, a.apply, a.playlist)
    print("Selesai." if a.apply else "Pratinjau saja, tidak ada yang diubah.")


if __name__ == "__main__":
    main()
