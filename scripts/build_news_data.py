#!/usr/bin/env python3
"""Bangun site/data/news.json dari repo Drack-News (antrean, status publikasi, laporan follower).
Pakai: build_news_data.py <folder-clone-drack-news>
Hanya membaca berkas repo; tidak memanggil Instagram dan tidak butuh token."""
import glob, json, os, re, subprocess, sys

repo = sys.argv[1] if len(sys.argv) > 1 else "../drack-news"
MEDIA = "https://kelvinc997z-tech.github.io/drack-news-media/"
OUT = os.path.join(os.path.dirname(__file__), "..", "site", "data", "news.json")

def state():
    try:
        subprocess.run(["git", "-C", repo, "fetch", "-q", "--depth=1", "origin", "drack-v2-state"], check=True)
        return json.loads(subprocess.run(["git", "-C", repo, "show", "FETCH_HEAD:state.json"], capture_output=True, text=True, check=True).stdout)
    except Exception as e:
        print("state tidak terbaca:", e); return {"posts": {}, "reports": {}}

def nice(sid):
    t = re.sub(r"-?\d{4}-\d{2}-\d{2}$", "", sid or "")
    t = re.sub(r"^faq[- ]", "", t); return t.replace("-", " ").strip().capitalize()

def episode(sid):
    """Baca narasi (lines.json) dan sumber (facts.md) dari cabang production/<story_id>. Kembali kosong bila tidak ada."""
    br = "production/" + sid
    try:
        subprocess.run(["git", "-C", repo, "fetch", "-q", "--depth=1", "--filter=blob:none", "origin", br], check=True, capture_output=True)
        def show(path):
            r = subprocess.run(["git", "-C", repo, "show", "FETCH_HEAD:" + path], capture_output=True, text=True)
            return r.stdout if r.returncode == 0 else ""
        base = sid + "/video/episode/"
        lines = json.loads(show(base + "lines.json") or "[]")
        nar = [{"say": (l.get("text") or l.get("say") or "").strip(), "cap": l.get("id", "")} for l in lines if (l.get("text") or l.get("say"))]
        facts = show(base + "facts.md")
        links = re.findall(r"\]\((https://[^)\s]+)\)", facts)
        return nar, list(dict.fromkeys(links))
    except Exception as e:
        print("episode", sid, "tidak terbaca:", str(e)[:80]); return [], []

st = state(); items = []
for f in sorted(glob.glob(os.path.join(repo, "growth", "queue", "*.json"))):
    n = os.path.basename(f)[:-5]
    m = re.match(r"(\d{4}-\d{2}-\d{2})(?:-(.+))?$", n)
    if not m: continue
    date, slot = m.group(1), m.group(2) or "faq"
    try: d = json.load(open(f, encoding="utf-8"))
    except Exception: continue
    key = f"{date}:{slot}"; p = st["posts"].get(key, {})
    at = d.get("publish_after") or (f"{date}T07:45:00+07:00" if slot == "news" else f"{date}T19:00:00+07:00")
    nar, links = episode(d.get("story_id", ""))
    items.append({
        "narration": nar, "links": links, "story": d.get("story_id", ""), "key": key, "date": date, "slot": slot, "at": at, "title": nice(d.get("story_id")),
        "format": d.get("format", ""), "status": p.get("status", "antre"),
        "keyword": d.get("keyword", ""), "caption": d.get("caption", ""),
        "sources": d.get("source_domains", []), "dur": d.get("duration_seconds"),
        "hook": d.get("hook_variant"), "score": p.get("score_24h"),
        "cover": MEDIA + d["cover"] if d.get("cover") else "", "video": MEDIA + d["video"] if d.get("video") else "",
    })
import urllib.request
def exists(u):
    if not u: return False
    try:
        r = urllib.request.Request(u, method="HEAD", headers={"User-Agent": "dash"})
        return urllib.request.urlopen(r, timeout=20).status == 200
    except Exception:
        return False
for x in items: x["rendered"] = exists(x["video"])
items.sort(key=lambda x: x["at"], reverse=True)
hist = [{"d": k, "f": v.get("followers"), "p": v.get("posts")} for k, v in sorted(st["reports"].items())]
last = hist[-1] if hist else {}
json.dump({"followers": last.get("f"), "posts": last.get("p"), "hist": hist, "items": items},
          open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
print("news", len(items), "item,", len(hist), "hari follower")
