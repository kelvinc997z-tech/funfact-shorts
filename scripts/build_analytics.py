"""Tarik YouTube Analytics lengkap per channel -> site/data/analytics.json.
Pakai: python scripts/build_analytics.py   (butuh scripts/token.json dan scripts/token_drack.json, lokal saja)
Data Analytics tertunda +-2 hari; demografi dan negara kosong untuk channel kecil (ambang privasi YouTube)."""
import datetime as dt, json, os, sys
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(ROOT, "site", "data", "analytics.json")
CH = {"kokoh": "scripts/token.json", "drack": "scripts/token_drack.json"}
REFRESH = {"kokoh": "YT_REFRESH_TOKEN", "drack": "YT_REFRESH_TOKEN_DRACK"}
TOT = "views,engagedViews,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained,subscribersLost"
TK = ["views", "engagedViews", "min", "avgDur", "avgPct", "likes", "comments", "shares", "subsG", "subsL"]
auth_failed = False

def run(ya, st, en, **k):
    global auth_failed
    try:
        return ya.reports().query(ids="channel==MINE", startDate=str(st), endDate=str(en), **k).execute().get("rows", [])
    except Exception as e:
        if getattr(getattr(e, "resp", None), "status", None) in (401, 403):
            auth_failed = True
        print("  gagal:", k.get("dimensions"), str(e)[:90], file=sys.stderr); return []

def monet(ya, yt, end):
    """Data syarat monetisasi: jam tonton 12 bulan (video panjang), tayangan Shorts 90 hari, unggahan publik 90 hari."""
    m = {"minLong365": 0, "minShorts365": 0, "viewsShorts90": 0, "viewsLong90": 0, "uploads90": 0}
    for r in run(ya, end - dt.timedelta(days=365), end, metrics="views,estimatedMinutesWatched", dimensions="creatorContentType"):
        m["minShorts365" if str(r[0]).lower() == "shorts" else "minLong365"] += r[2]
    for r in run(ya, end - dt.timedelta(days=90), end, metrics="views", dimensions="creatorContentType"):
        m["viewsShorts90" if str(r[0]).lower() == "shorts" else "viewsLong90"] += r[1]
    try:
        up = yt.channels().list(part="contentDetails", mine=True).execute()["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        ids, tok = [], None
        while True:
            r = yt.playlistItems().list(part="contentDetails", playlistId=up, maxResults=50, pageToken=tok).execute()
            ids += [i["contentDetails"]["videoId"] for i in r["items"]]; tok = r.get("nextPageToken")
            if not tok: break
        cut = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=90)).isoformat()
        for i in range(0, len(ids), 50):
            for v in yt.videos().list(part="snippet,status", id=",".join(ids[i:i + 50])).execute()["items"]:
                if v["status"]["privacyStatus"] == "public" and v["snippet"]["publishedAt"] >= cut: m["uploads90"] += 1
    except Exception as e:
        print("  gagal unggahan:", str(e)[:90], file=sys.stderr)
    m = {k: round(x) for k, x in m.items()}
    return m

def main():
    out = {"at": dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).strftime("%d %b %Y, %H:%M WIB"), "channels": {}}
    end = dt.date.today()
    for ch, tok in CH.items():
        refresh = os.environ.get(REFRESH[ch])
        if refresh:
            c = Credentials(token=None, refresh_token=refresh,
                            token_uri="https://oauth2.googleapis.com/token",
                            client_id=os.environ["YT_CLIENT_ID"],
                            client_secret=os.environ["YT_CLIENT_SECRET"])
        else:
            c = Credentials.from_authorized_user_file(os.path.join(ROOT, tok))
        ya = build("youtubeAnalytics", "v2", credentials=c); yt = build("youtube", "v3", credentials=c)
        d = {"ranges": {}}
        daily = run(ya, end - dt.timedelta(days=90), end, metrics="views,estimatedMinutesWatched,subscribersGained,subscribersLost,likes,comments,shares", dimensions="day", sort="day")
        d["daily"] = [{"d": r[0], "views": r[1], "min": r[2], "subsG": r[3], "subsL": r[4], "likes": r[5], "comments": r[6], "shares": r[7]} for r in daily]
        for n in (7, 28, 90):
            st = end - dt.timedelta(days=n); R = {}
            t = run(ya, st, end, metrics=TOT)
            R["tot"] = dict(zip(TK, [round(x, 1) if isinstance(x, float) else x for x in t[0]])) if t else {}
            R["traffic"] = run(ya, st, end, metrics="views", dimensions="insightTrafficSourceType", sort="-views", maxResults=10)
            R["device"] = run(ya, st, end, metrics="views", dimensions="deviceType", sort="-views")
            R["country"] = run(ya, st, end, metrics="views", dimensions="country", sort="-views", maxResults=10)
            R["age"] = run(ya, st, end, metrics="viewerPercentage", dimensions="ageGroup", sort="-viewerPercentage")
            R["gender"] = run(ya, st, end, metrics="viewerPercentage", dimensions="gender", sort="-viewerPercentage")
            R["subscribed"] = run(ya, st, end, metrics="views", dimensions="subscribedStatus", sort="-views")
            vids = run(ya, st, end, metrics="views,engagedViews,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained", dimensions="video", sort="-views", maxResults=30)
            titles = {}
            for i in range(0, len(vids), 50):
                ids = ",".join(r[0] for r in vids[i:i + 50])
                if ids:
                    for v in yt.videos().list(part="snippet", id=ids).execute().get("items", []): titles[v["id"]] = v["snippet"]["title"]
            R["videos"] = [{"id": r[0], "title": titles.get(r[0], r[0]), "views": r[1], "engagedViews": r[2], "min": r[3], "avgDur": round(r[4]), "avgPct": round(r[5], 1), "likes": r[6], "comments": r[7], "shares": r[8], "subsG": r[9]} for r in vids]
            d["ranges"][str(n)] = R
        d["monet"] = monet(ya, yt, end)
        out["channels"][ch] = d
        print(ch, "ok", len(d["daily"]), "hari")
    if auth_failed:
        raise SystemExit("YouTube Analytics menolak izin token. Data analytics lama dipertahankan.")
    json.dump(out, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))

main()
