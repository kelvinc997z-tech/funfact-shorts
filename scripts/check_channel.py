"""Cek koneksi: tampilkan channel YouTube yang terhubung dengan token."""
import os
from googleapiclient.discovery import build
from upload_short import load_credentials

yt = build("youtube", "v3", credentials=load_credentials(os.environ.get("YT_TOKEN", "token.json")))
for ch in yt.channels().list(part="snippet,statistics", mine=True).execute().get("items", []):
    print(f"Terhubung ke channel: {ch['snippet']['title']} ({ch['id']})")
    print(f"Subscriber: {ch['statistics'].get('subscriberCount', '?')}, video: {ch['statistics'].get('videoCount')}")
