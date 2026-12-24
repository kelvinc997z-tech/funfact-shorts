"""Pasang komentar pertama setelah video tayang. YouTube menolak komentar di video yang masih privat (terjadwal),
jadi upload_short.py melewatinya dan skrip ini menyusulkan. Aman diulang: video yang sudah dikomentari channel dilewati.
Pakai: python scripts/first_comment.py --channel drack [--days 2] [--apply]   (tanpa --apply hanya pratinjau)"""
import argparse
import datetime
import json
from pathlib import Path

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

import seo
from upload_short import load_credentials

ROOT = Path(__file__).resolve().parents[1]
WIB = datetime.timezone(datetime.timedelta(hours=7))


def candidates(channel, days, today):
    """[(id naskah, id video, komentar)] untuk video yang tanggal tayangnya hari ini sampai `days` hari lalu."""
    pr, out = seo.PROFILES[channel], []
    for rec in sorted((ROOT / pr["uploaded_dir"]).glob("*.txt")):
        row = [x for x in rec.read_text().split() if x != "tayang"]  # catatan video regular: "tayang 2027-01-05 06:00 WIB ..."
        content = next((f for d in (pr["content_dir"], "content-long", "content-kokoh-long") if (f := ROOT / d / f"{rec.stem}.json").is_file()), Path())
        if len(row) < 2 or not row[0].startswith("http") or not content.is_file():
            continue
        try:
            age = (today - datetime.date.fromisoformat(row[1])).days
        except ValueError:
            continue
        text = (json.loads(content.read_text()).get("comment") or "").strip()
        if 0 <= age <= days and text:
            out.append((rec.stem, row[0].rstrip("/").split("/")[-1], text))
    return out


def already_commented(yt, vid, channel_id):
    """Benar kalau ada komentar utama dari channel ini, termasuk yang ditulis manual."""
    page = None
    while True:
        r = yt.commentThreads().list(part="snippet", videoId=vid, maxResults=100, pageToken=page).execute()
        for t in r.get("items", []):
            author = t["snippet"]["topLevelComment"]["snippet"].get("authorChannelId", {}).get("value")
            if author == channel_id:
                return True
        page = r.get("nextPageToken")
        if not page:
            return False


def run(yt, channel, days, apply, today):
    want = seo.PROFILES[channel]["channel_id"]
    mine = [x["id"] for x in yt.channels().list(part="id", mine=True).execute().get("items", [])]
    if mine != [want]:
        raise SystemExit("Token ini bukan untuk channel yang dipilih. Tidak ada komentar yang dikirim.")
    todo = candidates(channel, days, today)
    if not todo:
        print(f"{channel}: tidak ada video baru.")
        return 0
    rows = yt.videos().list(part="snippet,status", id=",".join(v for _, v, _ in todo), maxResults=50).execute().get("items", [])
    live = {x["id"] for x in rows if x["snippet"]["channelId"] == want and x["status"]["privacyStatus"] == "public"}
    failed = 0
    for cid, vid, text in todo:
        if vid not in live:
            print(f"{cid}: belum tayang, dicoba lagi nanti.")
            continue
        try:
            if already_commented(yt, vid, want):
                print(f"{cid}: sudah ada komentar channel.")
            elif not apply:
                print(f"{cid}: akan dipasang: {text}")
            else:
                yt.commentThreads().insert(part="snippet", body={"snippet": {
                    "videoId": vid, "topLevelComment": {"snippet": {"textOriginal": text}}}}).execute()
                print(f"{cid}: komentar dipasang.")
        except HttpError as e:
            failed += 1
            print(f"::warning::{cid}: komentar gagal ({e.resp.status}).")
    return failed


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--channel", choices=sorted(seo.PROFILES), required=True)
    p.add_argument("--days", type=int, default=2)
    p.add_argument("--apply", action="store_true")
    a = p.parse_args()
    api = build("youtube", "v3", credentials=load_credentials("/dev/null"))
    if run(api, a.channel, a.days, a.apply, datetime.datetime.now(WIB).date()):
        raise SystemExit(1)
