"""Terapkan SEO dari repo ke YouTube untuk video yang SUDAH tayang dan teks channel. Tanpa --apply hanya pratinjau.
Pakai: python scripts/seo_apply.py --channel drack [--ids drack-049-...,drack-050-...] [--teks-channel] [--apply]
Judul, deskripsi, tag, dan terjemahan diambil dari content JSON; teks channel dari branding/<nama>/channel.json."""
import argparse
import json
from pathlib import Path

from googleapiclient.discovery import build

import seo
from upload_short import load_credentials

ROOT = Path(__file__).resolve().parents[1]
CHANNEL_FILE = {"drack": "branding/drack-bercerita/channel.json"}


def video_url_id(channel, cid):
    rec = ROOT / seo.PROFILES[channel]["uploaded_dir"] / f"{cid}.txt"
    if not rec.is_file():
        raise SystemExit(f"{cid} belum tercatat terunggah.")
    return rec.read_text().split()[0].rstrip("/").split("/")[-1]


def show(name, old, new):
    print(f"  {name}: tetap" if old == new else f"  {name}:\n    lama: {old}\n    baru: {new}")


def update_video(yt, channel, cid, channel_id, apply):
    c = json.loads((ROOT / seo.PROFILES[channel]["content_dir"] / f"{cid}.json").read_text())
    vid = video_url_id(channel, cid)
    items = yt.videos().list(part="snippet,localizations,status", id=vid).execute().get("items", [])
    if not items or items[0]["snippet"]["channelId"] != channel_id:
        raise SystemExit(f"{cid} ({vid}) tidak ditemukan di channel ini.")
    sn, loc = items[0]["snippet"], items[0].get("localizations", {})
    desc, tags = seo.enrich(c, yt)
    st = items[0]["status"]
    print(f"== {cid} {vid} ({st['privacyStatus']}{', tayang ' + st['publishAt'] if st.get('publishAt') else ''})")
    show("judul", sn["title"], c["title"])
    show("deskripsi", f"{len(sn.get('description', ''))} karakter", f"{len(desc)} karakter")
    show("tag", sorted(sn.get("tags", [])), sorted(tags))
    body = {k: sn[k] for k in ("categoryId", "defaultLanguage", "defaultAudioLanguage") if k in sn}
    body.update(title=c["title"], description=desc, tags=tags)
    body.setdefault("defaultLanguage", "id")
    loc[body["defaultLanguage"]] = {"title": c["title"], "description": desc}
    if c.get("en"):
        loc["en"] = {"title": c["en"]["title"][:100], "description": c["en"].get("description", "")}
    if apply:
        yt.videos().update(part="snippet,localizations", body={"id": vid, "snippet": body, "localizations": loc}).execute()
        print("  DITERAPKAN")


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
    p.add_argument("--apply", action="store_true")
    a = p.parse_args()
    yt = build("youtube", "v3", credentials=load_credentials("/dev/null"))
    want = seo.PROFILES[a.channel]["channel_id"]
    mine = [x["id"] for x in yt.channels().list(part="id", mine=True).execute().get("items", [])]
    if mine != [want]:
        raise SystemExit("Token ini bukan untuk channel yang dipilih. Tidak ada yang diubah.")
    if a.teks_channel:
        update_channel(yt, a.channel, want, a.apply)
    for cid in filter(None, (x.strip() for x in a.ids.split(","))):
        update_video(yt, a.channel, cid, want, a.apply)
    print("Selesai." if a.apply else "Pratinjau saja, tidak ada yang diubah.")


if __name__ == "__main__":
    main()
