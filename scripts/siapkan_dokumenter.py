"""Bahan video dokumenter 16:9 (komposisi Dokumenter): cuplikan asli dari sumber bebas pakai, diatur mengikuti kata narator.

python scripts/siapkan_dokumenter.py unduh  content-kokoh-long/<id>.json   # sebelum suara dibuat: unduh dan cocokkan sha256
python scripts/siapkan_dokumenter.py potong content-kokoh-long/<id>.json   # sesudah suara dibuat: hitung waktu adegan, potong cuplikan

Tiap segmen punya "adegan": daftar {"klip": kunci sumber, "dari": dtk, "sampai": dtk} | {"foto": kunci sumber} | {"gambar": nomor shot} | {"grafis": nama, "mode": ...}.
"di" berisi potongan kalimat narasi: adegan dimulai tepat saat kata itu diucapkan. Tanpa "di", waktunya dibagi rata. "potong" di adegan menggantikan "potong" di sumbernya."""
import concurrent.futures as cf
import hashlib
import json
import os
import re
import subprocess
import sys

BAHAN = "bahan"           # unduhan mentah, tidak ikut repo
AWAL = 0.25               # gambar berganti sedikit sebelum katanya terdengar
XF = 0.45                 # sama dengan XF di src/Dokumenter.tsx
UJI = os.environ.get("UJI") == "1"   # potongan kecil dan cepat, hanya untuk memeriksa tata letak
MIN_LAJU = 0.62           # cuplikan boleh diperlambat paling banyak sampai segini


def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")).split()


def berkas(kunci, s):
    return os.path.join(BAHAN, kunci + (os.path.splitext(s["url"].split("?")[0])[1] or ".mp4"))


def unduh(c):
    os.makedirs(BAHAN, exist_ok=True)

    def satu(kv):
        k, s = kv; f = berkas(k, s)
        if not os.path.exists(f):
            subprocess.run(["curl", "-fsSL", "--retry", "4", "--retry-delay", "5", "-A", "Mozilla/5.0", "-o", f, s["url"]], check=True)
        h = hashlib.sha256(open(f, "rb").read()).hexdigest()
        if h != s["sha256"]:
            raise SystemExit(f"::error::{k}: isi berkas berbeda dari yang sudah diperiksa ({h})")
        return f"{k}: cocok, {os.path.getsize(f) // 1048576} MB"
    with cf.ThreadPoolExecutor(3) as e:
        for r in e.map(satu, c["sumber_klip"].items()): print("Bahan", r, flush=True)
    # periksa isi "di", kunci, dan nomor gambar sebelum kredit suara terpakai
    for i, s in enumerate(c["segments"]):
        if not s.get("adegan"): raise SystemExit(f"::error::segmen {i} tidak punya adegan")
        for a in s["adegan"]:
            for f in [a.get("di"), a.get("lingkar", {}).get("di"), *a.get("tanda", [])]:
                if f and cari([{"w": w} for w in s["say"].split()], f) is None: raise SystemExit(f"::error::segmen {i}: '{f}' tidak ada di narasi")
            if {a.get("klip"), a.get("foto")} - {None} - set(c["sumber_klip"]): raise SystemExit(f"::error::segmen {i}: sumber cuplikan tidak dikenal")
            if "gambar" in a and a["gambar"] >= len(s.get("shots", [])): raise SystemExit(f"::error::segmen {i}: gambar {a['gambar']} tidak ada")


def cari(words, frasa):
    w = [norm(x["w"]) for x in words]; rata = [(t, i) for i, x in enumerate(w) for t in x]; f = norm(frasa)
    for n in range(len(rata) - len(f) + 1):
        if [t for t, _ in rata[n:n + len(f)]] == f: return rata[n][1]
    return None


def adegan(c, p):
    segs, tim, out = c["segments"], p["timings"], []
    mulai = [0.0 if i == 0 else tim[i]["start"] - (1.2 if s.get("bab") else AWAL) for i, s in enumerate(segs)] + [p["duration"]]
    for i, s in enumerate(segs):
        A = s["adegan"]; t = [None] * len(A) + [mulai[i + 1]]; t[0] = mulai[i]
        for k, a in enumerate(A):
            if k and a.get("di"):
                w = tim[i]["words"]; t[k] = w[cari(w, a["di"])]["s"] - AWAL
        k = 0
        while k < len(A):                                  # yang tanpa "di" dibagi rata di antara dua waktu yang pasti
            j = k + 1
            while t[j] is None: j += 1
            for m in range(k + 1, j): t[m] = t[k] + (t[j] - t[k]) * (m - k) / (j - k)
            k = j
        for k, a in enumerate(A):
            if t[k + 1] - t[k] < 0.8: raise SystemExit(f"::error::segmen {i} adegan {k} terlalu pendek ({t[k + 1] - t[k]:.1f} dtk)")
            kapan = lambda f: round(tim[i]["words"][cari(tim[i]["words"], f)]["s"] - t[k], 2)   # detik sejak adegan dimulai
            if a.get("tanda"): a = {**a, "tanda": [kapan(f) for f in a["tanda"]]}
            if a.get("lingkar"): a = {**a, "lingkar": {**a["lingkar"], "di": kapan(a["lingkar"]["di"])}}
            out.append({**a, "a": round(t[k], 3), "b": round(t[k + 1], 3), "_n": f"{i}_{k}", "_i": i})
    return out


def potong(c):
    d = f"public/{c['id']}"; pj = f"{d}/props.json"; p = json.load(open(pj)); hasil, kerja, salah = [], [], []
    for a in adegan(c, p):
        r = {k: a[k] for k in ("a", "b", "teks", "gelap", "gerak", "mode", "grafis", "tanda", "lingkar") if k in a}
        if "klip" in a:
            s = c["sumber_klip"][a["klip"]]; perlu = a["b"] - a["a"] + XF + 0.1; ada = a["sampai"] - a["dari"]; laju = min(a.get("laju", 1.0), ada / perlu)
            if laju < min(MIN_LAJU, a.get("laju", 1)) * 0.9: salah.append(f"segmen {a['_n']} butuh {perlu:.1f} dtk, cuplikan hanya {ada:.1f} dtk")
            if laju < 0.98: print(f"  {a['_n']}: {a['klip']} {a['dari']}-{a['sampai']} diperlambat {laju:.2f}")
            f = f"{d}/klip_{a['_n']}.mp4"; pot = a.get("potong", s.get("potong")); vf = ([pot] if pot else []) + \
                [f"setpts=PTS/{laju:.4f}", "minterpolate=fps=30:mi_mode=blend" if laju < 0.98 and not UJI else "fps=30", *(["scale=960:540:force_original_aspect_ratio=increase", "crop=960:540"] if UJI else ["scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos", "crop=1920:1080"]), s.get("warna", "eq=contrast=1.06:saturation=0.92:brightness=-0.03"), "setsar=1", "format=yuv420p"]
            kerja.append((f, ["ffmpeg", "-v", "error", "-y", "-ss", str(a["dari"]), "-t", f"{perlu * laju + 0.2:.3f}", "-i", berkas(a["klip"], s), "-an",
                              "-vf", ",".join(vf), "-c:v", "libx264", "-preset", "ultrafast" if UJI else "veryfast", "-crf", "17", "-g", "15", f]))
            r.update(jenis="klip", src=f"{c['id']}/klip_{a['_n']}.mp4", kredit=s["kredit"])
        elif "foto" in a:
            s = c["sumber_klip"][a["foto"]]; f = f"{d}/foto_{a['_n']}.jpg"
            kerja.append((f, ["ffmpeg", "-v", "error", "-y", "-i", berkas(a["foto"], s), "-frames:v", "1", "-vf", ",".join(([s["potong"]] if s.get("potong") else []) +
                              ["scale=2304:1296:force_original_aspect_ratio=increase:flags=lanczos", "crop=2304:1296"] + ([s["warna"]] if s.get("warna") else [])), "-q:v", "2", f]))
            r.update(jenis="gambar", src=f"{c['id']}/foto_{a['_n']}.jpg", kredit=s["kredit"])
        elif "gambar" in a:
            r.update(jenis="gambar", src=f"{c['id']}/img_{a['_i']}_{a['gambar']}.jpg", **({"kredit": "Ilustrasi AI"} if not a.get("kredit") else {"kredit": a["kredit"]}))
        else:
            r.update(jenis="grafis")
        hasil.append(r)

    if salah: raise SystemExit("::error::" + "; ".join(salah))

    def jalan(x):
        subprocess.run(x[1], check=True)
        if not os.path.getsize(x[0]) > 10000: raise SystemExit(f"::error::{x[0]} kosong")
    with cf.ThreadPoolExecutor(3) as e: list(e.map(jalan, kerja))
    p["adegan"] = hasil; json.dump(p, open(pj, "w"), ensure_ascii=False)
    n = {j: sum(x["b"] - x["a"] for x in hasil if x["jenis"] == j) for j in ("klip", "gambar", "grafis")}
    print(f"{len(hasil)} adegan:", ", ".join(f"{k} {v:.0f} dtk" for k, v in n.items()))


def bab(c):
    """Isi {{BAB}} di deskripsi dari waktu suara yang sebenarnya, lalu simpan paket unggah."""
    p = json.load(open(f"public/{c['id']}/props.json")); L = []
    for i, s in enumerate(c["segments"]):
        if s.get("bab"):
            d = 0 if not L else int(max(0, p["timings"][i]["start"] - 1.2)); L.append((d, s["bab"]))
    pendek = [b for (a, b), (z, _) in zip(L, L[1:] + [(p["duration"], "")]) if z - a < 10]
    if pendek: raise SystemExit(f"::error::bab kurang dari 10 detik: {pendek}")
    desk = c["description"].replace("{{BAB}}", "\n".join(f"{d // 60}:{d % 60:02d} {b}" for d, b in L))
    if "{{" in desk or len(desk) > 4900: raise SystemExit(f"::error::deskripsi {len(desk)} karakter atau masih ada tanda kosong")
    json.dump({"title": c["title"], "description": desk, "tags": c["tags"], "comment": c["comment"], "en": c.get("en"), "ai_label": bool(c.get("ai_label"))}, open(f"out/{c['id']}.unggah.json", "w"), ensure_ascii=False, indent=1)
    open(f"out/{c['id']}.judul-deskripsi.txt", "w").write(f"JUDUL\n{c['title']}\n\nDESKRIPSI\n{desk}\n\nTAG\n{', '.join(c['tags'])}\n\nKOMENTAR SEMATAN\n{c['comment']}\n")
    print(f"Paket unggah: judul {len(c['title'])}, deskripsi {len(desk)}, {len(L)} bab")


if __name__ == "__main__":
    {"unduh": unduh, "potong": potong, "bab": bab}[sys.argv[1]](json.load(open(sys.argv[2], encoding="utf-8")))
