"""Sidik jari bagian naskah yang memengaruhi hasil render (narasi, gambar, teks di layar, warna).
Judul, deskripsi, tag, antrean, dan status persetujuan tidak dihitung, jadi boleh diubah tanpa render ulang.
Pakai: python scripts/render_key.py content/<id>.json"""
import hashlib
import json
import sys

FIELDS = ("id", "style", "mood", "brand", "cast", "series", "hook", "segments", "endcard", "teaser",
          "theme", "atmos", "thumbnail", "kind", "ayat_penutup", "img_style", "sumber_klip")


def render_key(content):
    picked = {k: content[k] for k in FIELDS if k in content}
    return hashlib.sha256(json.dumps(picked, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


if __name__ == "__main__":
    print(render_key(json.load(open(sys.argv[1], encoding="utf-8"))))
