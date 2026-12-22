"""Export age-based Instagram Reel observations from the publisher journal."""
import json
import math
import sys
import urllib.request
from pathlib import Path

from build_experiment import ROOT, STATE_URL, instant

OUT = ROOT / "site/data/reel-performance.json"
WINDOWS = {"24h": (20, 29), "72h": (68, 77)}
METRICS = ("views", "reach", "like_count", "comments_count", "saved", "shares",
           "ig_reels_avg_watch_time", "follows")


def export(state):
    reels = {}
    for post in state.get("posts", {}).values():
        if post.get("status") != "published" or not post.get("id"):
            continue
        published = instant(post.get("published_at"))
        if not published or published.tzinfo is None:
            continue
        reel = {"id": str(post["id"]), "story": post.get("story_id"), "at": published.isoformat(),
                "format": post.get("format"), "checkpoints": {}}
        for label, (low, high) in WINDOWS.items():
            snapshot = post.get("insights", {}).get(label, {})
            captured = instant(snapshot.get("observed_at"))
            if not captured or captured.tzinfo is None:
                continue
            age = (captured - published).total_seconds() / 3600
            if not low <= age <= high:
                continue
            values = {key: value for key in METRICS
                      if type(value := snapshot.get("metrics", {}).get(key)) in (int, float)
                      and math.isfinite(value) and value >= 0}
            if values:
                reel["checkpoints"][label] = {"at": captured.isoformat(), "age": round(age, 2),
                                               "metrics": values}
        reels[reel["id"]] = reel
    return {"windows": WINDOWS, "reels": sorted(reels.values(), key=lambda x: x["at"], reverse=True)}


def build():
    try:
        if len(sys.argv) > 1:
            state = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        else:
            with urllib.request.urlopen(STATE_URL, timeout=15) as response:
                state = json.load(response)
        if not isinstance(state.get("posts"), dict):
            raise ValueError("Jurnal publikasi tidak valid")
        data = export(state)
        OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        print(f'Reel performance: {len(data["reels"])} Reel')
    except (OSError, ValueError) as error:
        print(f"Reel performance: {error}", file=sys.stderr)


if __name__ == "__main__":
    build()
