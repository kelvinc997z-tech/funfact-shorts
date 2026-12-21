"""Persist age-matched snapshots for the Drack hook experiment."""
import datetime as dt
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "site/data/experiment.json"
WIB = dt.timezone(dt.timedelta(hours=7))
EXPERIMENT = "drack-hook-14d"
STATE_URL = "https://raw.githubusercontent.com/kelvinc997z-tech/Drack-News/drack-v2-state/state.json"
CHANNELS = {
    "ig": {"name": "Drack News", "time": "07:45", "A": "Dampak dulu", "B": "Headline dulu"},
    "drack": {"name": "Drack Bercerita", "time": "17:40", "A": "Pertanyaan sehari-hari", "B": "Adegan konkret"},
    "kokoh": {"name": "Kokoh Klepon", "time": "21:00", "A": "Bukti visual konkret", "B": "Pertanyaan"},
}


def seed():
    start = dt.date(2026, 12, 23)
    return {"id": EXPERIMENT, "channels": CHANNELS, "rows": [
        {"day": str(start + dt.timedelta(days=i)), "channel": channel,
         "variant": "AB"[i % 2], "samples": {}}
        for i in range(14) for channel in CHANNELS
    ]}


def instant(value):
    return dt.datetime.fromisoformat(value.replace("Z", "+00:00")) if value else None


def in_slot(row, published):
    slot = dt.datetime.fromisoformat(f'{row["day"]}T{CHANNELS[row["channel"]]["time"]}:00+07:00')
    return abs((published - slot).total_seconds()) <= 900


def save_sample(row, hours, age, observed, metrics):
    key = str(hours)
    old = row["samples"].get(key)
    if hours - 3 <= age <= hours + 3 and any(v is not None for v in metrics.values()):
        if not old or abs(age - hours) < abs(old["age"] - hours):
            row["samples"][key] = {"age": round(age, 3), "at": observed, "metrics": metrics}


def record_youtube(data, videos, now):
    by_script = {v["sid"]: (video_id, v) for video_id, v in videos.items() if v.get("p") == "public"}
    rows = {(row["channel"], row["day"]): row for row in data["rows"]}
    for channel, folder in (("drack", "uploaded-drack"), ("kokoh", "uploaded")):
        for path in (ROOT / folder).glob("*.txt"):
            lines = path.read_text(encoding="utf-8").splitlines()
            if len(lines) < 3 or not lines[2].startswith(EXPERIMENT + ":"):
                continue
            row = rows.get((channel, lines[1]))
            if not row or lines[2] != f'{EXPERIMENT}:{row["variant"]}':
                continue
            match = re.search(r"/shorts/([\w-]{11})", lines[0])
            video_id, video = by_script.get(path.stem, (None, None))
            if not match or video_id != match[1]:
                continue
            published = instant(video.get("at"))
            if not published or published.astimezone(WIB).date().isoformat() != row["day"] or now < published:
                continue
            if row.get("url") not in (None, lines[0]):
                continue
            row.update(url=lines[0], published=published.isoformat())
            row["on_time"] = in_slot(row, published)
            if not row["on_time"]:
                continue
            age = (now - published).total_seconds() / 3600
            for hours in (24, 72):
                save_sample(row, hours, age, now.isoformat(),
                            {metric: video.get(k) for metric, k in (("views", "v"), ("likes", "l"), ("comments", "c"))})


def record_instagram(data, posts):
    for row in data["rows"]:
        if row["channel"] != "ig":
            continue
        entry = posts.get(f'{row["day"]}:news', {})
        if entry.get("experiment_id") != EXPERIMENT or entry.get("experiment_variant") != row["variant"]:
            continue
        published = instant(entry.get("published_at"))
        if (entry.get("status") != "published" or not published
                or published.astimezone(WIB).date().isoformat() != row["day"]
                or entry.get("duration_seconds") != 60 or not entry.get("id")):
            continue
        if row.get("media_id") not in (None, entry["id"]):
            continue
        row.update(media_id=entry["id"], published=published.isoformat())
        permalink = entry.get("permalink")
        if permalink and permalink.startswith("https://www.instagram.com/"):
            row["url"] = permalink
        row["on_time"] = in_slot(row, published)
        if not row["on_time"]:
            continue
        for hours in (24, 72):
            snapshot = entry.get("insights", {}).get(f"{hours}h", {})
            observed = instant(snapshot.get("observed_at"))
            if not observed:
                continue
            values = snapshot.get("metrics", {})
            metrics = {k: values.get(k) for k in ("views", "reach", "saved", "shares", "ig_reels_avg_watch_time")}
            for key in ("saved", "shares"):
                metrics[key + "_rate"] = 100 * metrics[key] / metrics["reach"] if metrics["reach"] and metrics[key] is not None else None
            save_sample(row, hours, (observed - published).total_seconds() / 3600, observed.isoformat(), metrics)


def update(videos, now):
    data = json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else seed()
    first, last = data["rows"][0]["day"], data["rows"][-1]["day"]
    if not first <= now.astimezone(WIB).date().isoformat() <= str(dt.date.fromisoformat(last) + dt.timedelta(days=5)):
        return
    record_youtube(data, videos, now)
    try:
        with urllib.request.urlopen(STATE_URL, timeout=15) as response:
            record_instagram(data, json.load(response).get("posts", {}))
    except (OSError, ValueError) as error:
        print(f"Instagram experiment: {error}")
    DATA.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if not DATA.exists():
        DATA.write_text(json.dumps(seed(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
