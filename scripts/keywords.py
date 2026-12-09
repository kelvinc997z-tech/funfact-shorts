"""Riset kata kunci dari saran pencarian YouTube Indonesia (autocomplete).
Pakai: python scripts/keywords.py "danau natron" "danau mematikan" ...
Keluar: daftar frasa yang benar-benar diketik orang, diurutkan dari yang paling sering muncul.
"""
import json, sys, urllib.parse, urllib.request
from collections import Counter

BASE = ["fakta seram", "misteri", "fakta unik", "tahukah kamu", "misteri dunia", "fakta menakutkan"]

def suggest(q):
    url = "https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&hl=id&gl=ID&q=" + urllib.parse.quote(q)
    try:
        return json.load(urllib.request.urlopen(url, timeout=10))[1]
    except Exception:
        return []

def main(subjects):
    score = Counter()
    seeds = list(subjects) + [f"{b} {s}" for s in subjects for b in ("fakta", "misteri", "fakta seram")] + BASE
    for s in subjects:
        seeds += [f"{s} {x}" for x in ("yang", "di", "adalah", "ternyata", "paling")]
    for q in seeds:
        for rank, sug in enumerate(suggest(q)):
            score[sug.lower()] += 10 - rank
    noise = ("minecraft", "spongebob", "sakura", "upin", "teletubbies", "dracin", "drama", "anime", "roblox", "film")
    out = [(k, v) for k, v in score.most_common() if not any(n in k for n in noise)]
    for k, v in out[:40]:
        print(f"{v:4d}  {k}")

if __name__ == "__main__":
    main(sys.argv[1:] or ["misteri laut"])
