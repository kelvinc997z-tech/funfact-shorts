#!/usr/bin/env python3
"""Potong rekaman surah CC0 (Copyright Free Sadaqah) menjadi klip per ayat.
Pakai: split_surah.py <nomor_surah>  -> assets/ayah/cfs/<SSS><AAA>.mp3
Batas ayat dicari dari jeda (hening) terpanjang; hasil dicek dengan faster-whisper bila tersedia."""
import os, sys, re, subprocess, urllib.request, urllib.parse, json
SURAH = {1:("Al Fatihah",7),93:("Ad Duhaa",11),94:("Al Inshirah",8),95:("At Tin",8),96:("Al Alaq",19),97:("Al Qadr",5),98:("Al Bayyinah",8),
 99:("Az Zalzalah",8),100:("Al Adiyat",11),101:("Al Qari'ah",11),102:("At Takathur",8),103:("Al Asr",3),104:("Al Humazah",9),105:("Al Fil",5),
 106:("Quraysh",4),107:("Al Ma'un",7),108:("Al Kawthar",3),109:("Al Kafirun",6),110:("An Nasr",3),111:("Al Masad",5),112:("Al Ikhlas",4),
 113:("Al Falaq",5),114:("An Nas",6)}
BASE = "https://copyright-free-sadaqah.github.io/Surah/"
OUT = os.path.join("assets", "ayah", "cfs"); RAW = os.path.join("assets", "ayah", "_raw")
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
def silences(f):
    r = subprocess.run(["ffmpeg","-hide_banner","-i",f,"-af","silencedetect=noise=-38dB:d=0.18","-f","null","-"],capture_output=True,text=True).stderr
    s = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", r)]; e = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", r)]
    return [(a, b) for a, b in zip(s, e) if a > 0.3]
def split(n, basmalah=None):
    name, cnt = SURAH[n]; os.makedirs(OUT, exist_ok=True); os.makedirs(RAW, exist_ok=True)
    fn = f"{n}. {name}.mp3"; raw = os.path.join(RAW, f"{n:03d}.mp3")
    if not os.path.exists(raw):
        req = urllib.request.Request(BASE + urllib.parse.quote(fn), headers={"User-Agent": "Mozilla/5.0"})
        open(raw, "wb").write(urllib.request.urlopen(req, timeout=120).read())
    total = dur(raw); sil = silences(raw)
    if basmalah is None: basmalah = n != 1 and n != 9
    cuts_file = os.path.join("assets", "ayah", "cfs_cuts.json")  # batas manual hasil verifikasi (detik), utamakan ini
    manual = json.load(open(cuts_file)).get(str(n)) if os.path.exists(cuts_file) else None
    need = cnt + (1 if basmalah else 0) - 1   # jumlah titik potong
    if manual:  # batas perkiraan -> geser ke tengah jeda terdekat (±1,2 dtk) bila ada
        snapped = []
        for c in manual:
            near = [((a + b) / 2) for a, b in silences(raw) if abs((a + b) / 2 - c) <= 1.2]
            snapped.append(min(near, key=lambda x: abs(x - c)) if near else c)
        sil = [(c, c) for c in snapped]
    top = sorted(sorted(sil, key=lambda x: x[1]-x[0], reverse=True)[:need])
    if manual and len(top) != need: raise SystemExit(f'cuts manual surah {n}: {len(top)} != {need}')
    if len(top) < need: raise SystemExit(f"surah {n}: hanya {len(top)} jeda ditemukan, butuh {need}")
    cuts = [0.0] + [(a+b)/2 for a, b in top] + [total]
    segs = list(zip(cuts[:-1], cuts[1:]))
    if basmalah: segs = segs[1:]
    for i, (a, b) in enumerate(segs, 1):
        out = os.path.join(OUT, f"{n:03d}{i:03d}.mp3")
        subprocess.run(["ffmpeg","-loglevel","error","-y","-ss",f"{a:.3f}","-to",f"{b:.3f}","-i",raw,"-c:a","libmp3lame","-q:a","4",out],check=True)
    return [(i, round(b-a, 1)) for i, (a, b) in enumerate(segs, 1)]
if __name__ == "__main__":
    print(split(int(sys.argv[1])))
