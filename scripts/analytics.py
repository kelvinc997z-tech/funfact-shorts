"""Laporan singkat YouTube Analytics channel (butuh token dengan izin yt-analytics.readonly).
Pakai: python scripts/analytics.py [hari=14] [--token scripts/token.json]
Catatan: data Analytics tertunda ±2–3 hari dari hari ini.
"""
import argparse, datetime as dt
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

p = argparse.ArgumentParser(); p.add_argument("days", nargs="?", type=int, default=14)
p.add_argument("--token", default="scripts/token.json"); a = p.parse_args()
c = Credentials.from_authorized_user_file(a.token)
ya = build("youtubeAnalytics", "v2", credentials=c); yt = build("youtube", "v3", credentials=c)
end = dt.date.today(); start = end - dt.timedelta(days=a.days)
R = dict(ids="channel==MINE", startDate=str(start), endDate=str(end))

def q(title, **k):
    r = ya.reports().query(**R, **k).execute(); rows = r.get("rows", [])
    print(f"\n== {title}"); print(" | ".join(h["name"] for h in r["columnHeaders"]))
    for row in rows: print(" | ".join(str(round(x, 1) if isinstance(x, float) else x) for x in row))
    return rows

rows = q("Per video", metrics="views,engagedViews,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained",
         dimensions="video", sort="-views", maxResults=25)
if rows:
    t = {v["id"]: v["snippet"]["title"][:50] for v in yt.videos().list(part="snippet", id=",".join(r[0] for r in rows)).execute()["items"]}
    print("\nJudul:"); [print(f"  {r[0]}  {t.get(r[0], '?')}") for r in rows]
q("Sumber trafik", metrics="views", dimensions="insightTrafficSourceType", sort="-views")
q("Harian", metrics="views,subscribersGained,subscribersLost", dimensions="day")
