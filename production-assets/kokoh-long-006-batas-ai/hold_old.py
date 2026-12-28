import sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/"scripts"))
from googleapiclient.discovery import build
from upload_short import load_credentials
from seo import PROFILES
yt=build("youtube","v3",credentials=load_credentials("token.json"))
assert [c["id"] for c in yt.channels().list(part="id",mine=True).execute()["items"]]==[PROFILES["kokoh"]["channel_id"]]
vid="pXWklQtVruA"
s=yt.videos().list(part="status,snippet",id=vid).execute()["items"][0]
assert s["snippet"]["channelId"]==PROFILES["kokoh"]["channel_id"] and s["status"]["privacyStatus"]=="private"
keep={k:v for k,v in s["status"].items() if k in ("privacyStatus","embeddable","license","publicStatsViewable","selfDeclaredMadeForKids","containsSyntheticMedia")}
if s["status"].get("publishAt"):
    yt.videos().update(part="status",body={"id":vid,"status":{**keep,"privacyStatus":"unlisted"}}).execute()
    yt.videos().update(part="status",body={"id":vid,"status":keep}).execute()
s=yt.videos().list(part="status",id=vid).execute()["items"][0]["status"]
assert s["privacyStatus"]=="private" and not s.get("publishAt")
print("Versi MMS ditahan: privat, tanpa jadwal publikasi.")
