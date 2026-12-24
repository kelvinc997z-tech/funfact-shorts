"""Bangun data dasbor: site/data/scripts.json (dari content/ dan content-drack/) dan
site/data/stats.json (statistik YouTube, bila env token tersedia)."""
import shutil, glob, json, os, re, sys, urllib.error, urllib.parse, urllib.request, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *p: os.path.join(ROOT, *p)
WIB = datetime.timezone(datetime.timedelta(hours=7))

def marker(folder, cid):
    p = J(folder, cid + ".txt")
    if not os.path.exists(p):
        return False, ""
    t = open(p, encoding="utf-8").read().split()
    return True, next((x for x in t if x.startswith("http")), "")

def thumb(cid):
    """Sampul di repo: covers/ (sudah dipasang di YouTube) lalu thumbs/ (video yang belum tayang)."""
    return next((f"{d}/{cid}.jpg" for d in ("covers", "thumbs") if os.path.exists(J("site", d, cid + ".jpg"))), "")

def build_scripts():
    out = []
    for ch, folder, mk in (("drack", "content-drack", "uploaded-drack"), ("drack", "content-long", "uploaded-drack"), ("kokoh", "content", "uploaded"), ("kokoh", "content-kokoh-long", "uploaded")):
        for i, f in enumerate(sorted(glob.glob(J(folder, "*.json")))):
            d = json.load(open(f, encoding="utf-8"))
            cid = d.get("id") or os.path.basename(f)[:-5]
            up, url = marker(mk, cid)
            segs = [s for s in d.get("segments", []) if s.get("speaker", "n") in ("n", "N", None) and s.get("say")]
            nar = []
            for s in segs:
                cap = s.get("caption") or s.get("label") or ""
                if not cap and s.get("show") and s["show"] != s["say"] and re.match(r"^(QS|HR)", s["show"]):
                    cap = s["show"]
                nar.append({"say": s["say"], "cap": cap})
            ay = []
            for s in d.get("segments", []):
                a = s.get("ayah")
                if not a: continue
                refs = a if isinstance(a, list) else [a]
                tr = (s.get("say") or "").strip()
                for r in refs:
                    sr, ayn = [int(x) for x in str(r).split(":")]
                    src = J("assets", "ayah", "cfs", "%03d%03d.mp3" % (sr, ayn))
                    if not os.path.exists(src): continue
                    os.makedirs(J("site", "audio"), exist_ok=True)
                    dst = J("site", "audio", "%03d%03d.mp3" % (sr, ayn))
                    if not os.path.exists(dst): shutil.copyfile(src, dst)
                    ay.append({"ref": "%d:%d" % (sr, ayn), "file": "audio/%03d%03d.mp3" % (sr, ayn)})
            plan = d.get("planned_at")
            # video percobaan: tampil di dasbor, tetapi tidak dihitung antrean dan tidak mengisi slot kalender
            coba = bool(d.get("percobaan")) and not up
            # Kokoh: naskah bertanggal tayang pada tanggal di nama filenya (sama dengan cara daily-upload.yml memilih).
            # Yang tanggalnya sudah lewat tidak dikunci, supaya mengisi slot kosong berikutnya.
            m = re.match(r"(\d{4}-\d{2}-\d{2})-", cid)
            if not plan and ch == "kokoh" and m and m.group(1) >= datetime.datetime.now(WIB).strftime("%Y-%m-%d"):
                plan = m.group(1) + "T21:00:00+07:00"
            out.append({
                "id": cid, "channel": ch, "ayah": ay, "order": i, "_antre": d.get("antre", 9999), "_rank": 1 if folder == "content-long" else 0, "title": d.get("title", cid),
                "series": d.get("series", ""), "kind": d.get("kind", ""),
                "chars": sum(len(n["say"]) for n in nar),
                "approved": bool(d.get("approved", ch == "kokoh")) and not coba, "rejected": bool(d.get("rejected")),
                "uploaded": up, "url": url, "narration": nar,
                **({"plannedAt": plan} if plan else {}),
                **({"trial": True} if coba else {}),
                **({"tanya": d["tanya"]} if d.get("tanya") else {}),
                "comment": d.get("comment", ""), "playlist": d.get("playlist", ""), "thumb": thumb(cid),
                "dalil": d.get("sources", []) if isinstance(d.get("sources"), list) else [],
                "flags": (["ayat penutup CC0 (dengarkan klip)"] if d.get("ayat_penutup") else []) + (["versi diperpanjang"] if d.get("lengthened") else []) + (["video panjang 16:9"] if d.get("format") == "long" else []),
            })
    # Drack: urutan antrean global = kolom "antre" (angka kecil duluan), lalu Shorts sebelum video panjang, lalu nama
    dr = sorted((o for o in out if o["channel"] == "drack"), key=lambda o: (o.pop("_antre"), o["_rank"], o["id"]))
    for n, o in enumerate(dr): o["order"] = n
    for o in out: o.pop("_antre", None); o.pop("_rank", None)
    json.dump(out, open(J("site", "data", "scripts.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("scripts", len(out))

VIDS = {}

def yt(cid, secret, rt, label):
    d = urllib.parse.urlencode({"client_id": cid, "client_secret": secret, "refresh_token": rt, "grant_type": "refresh_token"}).encode()
    tok = json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", d))["access_token"]
    def api(path):
        r = urllib.request.Request("https://www.googleapis.com/youtube/v3/" + path, headers={"Authorization": "Bearer " + tok})
        try:
            return json.load(urllib.request.urlopen(r))
        except urllib.error.HTTPError as e:
            print("YouTube API", e.code, path.split("?")[0], e.read()[:300].decode("utf-8", "replace"), file=sys.stderr)
            raise
    ch = api("channels?part=statistics,snippet,contentDetails&mine=true")["items"][0]
    # daftar unggahan lewat playlist (1 unit kuota); search.list memakan 100 unit per panggilan
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = [i["contentDetails"]["videoId"] for i in api("playlistItems?part=contentDetails&maxResults=50&playlistId=" + up)["items"]]
    vids = []
    for v in api("videos?part=snippet,statistics&id=" + ",".join(ids))["items"]:
        s = v["statistics"]
        vids.append({"id": v["id"], "t": v["snippet"]["title"][:70], "v": int(s.get("viewCount", 0)), "l": int(s.get("likeCount", 0)), "p": v["snippet"].get("publishedAt", "")})
    vids.sort(key=lambda x: -x["v"])
    s = ch["statistics"]
    cut = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%SZ")
    wk = [v for v in vids if v["p"] >= cut]
    # statistik per video untuk semua konten yang sudah diunggah
    mine = {}
    for d in json.load(open(J("site", "data", "scripts.json"), encoding="utf-8")):
        m = re.search(r"(?:shorts/|v=|youtu\.be/)([\w-]{11})", d.get("url") or "")
        if m and d["channel"] == label:
            mine[m.group(1)] = d["id"]
    per = {}
    idl = list(mine)
    for i in range(0, len(idl), 50):
        for v in api("videos?part=snippet,statistics,status,contentDetails&id=" + ",".join(idl[i:i + 50]))["items"]:
            s2 = v["statistics"]
            per[v["id"]] = {"sid": mine[v["id"]], "v": int(s2.get("viewCount", 0)), "l": int(s2.get("likeCount", 0)),
                            "c": int(s2.get("commentCount", 0)), "p": v["status"]["privacyStatus"],
                            "at": v["status"].get("publishAt") or v["snippet"].get("publishedAt", ""),
                            "dur": v["contentDetails"].get("duration", "")}
    VIDS.update(per)
    return {"title": ch["snippet"]["title"], "subs": int(s["subscriberCount"]), "videos": int(s["videoCount"]),
            "wviews": sum(v["v"] for v in wk), "wvideos": len(wk), "wlikes": sum(v["l"] for v in wk), "top": wk[:6]}

def build_stats():
    cid, sec = os.environ.get("YT_CLIENT_ID"), os.environ.get("YT_CLIENT_SECRET")
    if not (cid and sec):
        return
    sp = J("site", "data", "stats.json")
    old = json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else {}
    st = {"at": datetime.datetime.now(WIB).strftime("%d %b %Y, %H:%M WIB")}
    failed = False
    for k, env in (("kokoh", "YT_REFRESH_TOKEN"), ("drack", "YT_REFRESH_TOKEN_DRACK")):
        if os.environ.get(env):
            try:
                st[k] = yt(cid, sec, os.environ[env], k)
            except Exception as e:
                # kuota atau token bermasalah: pakai angka sebelumnya, jangan gagalkan seluruh sinkron (naskah dan jadwal tetap diperbarui)
                print("PERINGATAN: stats", k, "gagal:", e, file=sys.stderr); failed = True
                if k in old:
                    st[k] = old[k]; st["at_" + k] = old.get("at_" + k, old.get("at"))
    json.dump(st, open(sp, "w", encoding="utf-8"), ensure_ascii=False)
    vp = J("site", "data", "videos.json")
    from build_experiment import update
    update(VIDS, datetime.datetime.now(datetime.timezone.utc))
    if failed and os.path.exists(vp):
        VIDS.update({i: v for i, v in json.load(open(vp, encoding="utf-8")).items() if i not in VIDS})
    json.dump(VIDS, open(vp, "w", encoding="utf-8"))
    if "kokoh" in st and "drack" in st and not failed:
        hp = J("site", "data", "history.json")
        h = json.load(open(hp)) if os.path.exists(hp) else []
        h.append({"t": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
                  "ks": st["kokoh"]["subs"], "kv": st["kokoh"]["wviews"],
                  "ds": st["drack"]["subs"], "dv": st["drack"]["wviews"]})
        json.dump(h[-1500:], open(hp, "w"))
    print("stats ok")

def build_quota():
    """Kuota ElevenLabs -> site/data/quota.json (hanya angka; kunci API tidak pernah ditulis)."""
    key = os.environ.get("ELEVEN_API_KEY")
    if not key:
        return
    import urllib.request
    try:
        req = urllib.request.Request("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": key})
        d = json.load(urllib.request.urlopen(req, timeout=20))
        q = {"tier": d.get("tier"), "used": d.get("character_count"), "limit": d.get("character_limit"),
             "reset": d.get("next_character_count_reset_unix"),
             "at": datetime.datetime.now(WIB).strftime("%d %b %Y, %H:%M WIB")}
        json.dump(q, open(J("site", "data", "quota.json"), "w"), ensure_ascii=False)
        print("quota ok", q["used"], "/", q["limit"])
    except Exception as e:
        print("PERINGATAN: kuota gagal:", type(e).__name__, file=sys.stderr)

if __name__ == "__main__":
    build_scripts(); build_stats(); build_quota()
