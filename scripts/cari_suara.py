"""Cari suara ElevenLabs menurut nama: python scripts/cari_suara.py vik   (hanya membaca, tidak memakai kredit)"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request


def ambil(jalur, **q):
    u = f"https://api.elevenlabs.io{jalur}?{urllib.parse.urlencode(q)}"
    try:
        return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"xi-api-key": os.environ["ELEVEN_API_KEY"]}), timeout=40))
    except urllib.error.HTTPError as e:
        print("  gagal", jalur, e.code, e.read()[:200].decode("utf-8", "replace")); return {}


nama = sys.argv[1]
print("== Suara di akun ini")
for v in ambil("/v1/voices").get("voices", []):
    L = v.get("labels") or {}
    print(" ", v["voice_id"], "|", v["name"], "|", v.get("category"), "|", L.get("language"), L.get("accent"), L.get("gender"), L.get("age"), L.get("use_case") or L.get("use case"))
for ket, q in (("bahasa Indonesia", {"search": nama, "language": "id"}), ("semua bahasa", {"search": nama})):
    print(f"== Voice Library, '{nama}', {ket}")
    for v in ambil("/v1/shared-voices", page_size=40, **q).get("voices", []):
        bahasa = [x.get("language") for x in v.get("verified_languages") or []]
        print(" ", v["voice_id"], "|", v["public_owner_id"][:12], "|", v["name"], "|", v.get("language"), v.get("accent"), v.get("gender"), v.get("age"), v.get("use_case"), "| dipakai", v.get("cloned_by_count"), "| gratis", v.get("free_users_allowed"), "| kelipatan", v.get("rate"), "| terverifikasi", bahasa[:12], "|", (v.get("description") or "")[:110].replace("\n", " "))
