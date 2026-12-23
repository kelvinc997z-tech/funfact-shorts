"""Pakai ulang suara dari hasil render sebelumnya kalau narasinya sama persis dan hanya gambar/tampilan yang berubah.
Tidak memakai kredit ElevenLabs. Menulis public/<id>/audio.wav dan props.json, sama seperti make_audio.py.
Pakai: python scripts/reuse_audio.py content/<id>.json   (keluar 1 = tidak ada yang cocok, buat suara baru)
Butuh GH_TOKEN dan GITHUB_REPOSITORY. FRESH_AUDIO=1 memaksa suara baru."""
import io
import json
import os
import subprocess
import sys
import tempfile
import zipfile


def narasi(c):
    """Semua bagian yang memengaruhi audio.wav."""
    return json.dumps([c.get("style"), c.get("mood"), c.get("cast"),
                       [[s.get(k) for k in ("speaker", "say", "sfx", "seed", "ayah", "ayah_trim")] for s in c["segments"]]],
                      ensure_ascii=False, sort_keys=True)


def gh(path):
    return subprocess.run(["gh", "api", path], capture_output=True, check=True, timeout=120).stdout


def main(path):
    c = json.load(open(path, encoding="utf-8"))
    repo = os.environ.get("GITHUB_REPOSITORY")
    if os.environ.get("FRESH_AUDIO") or not repo:
        return 1
    i, out = c["id"], os.path.join("public", c["id"])
    arts = json.loads(gh(f"repos/{repo}/actions/artifacts?name={i}&per_page=20"))["artifacts"]
    arts = [a for a in arts if not a["expired"] and a["workflow_run"]["head_repository_id"] == a["workflow_run"]["repository_id"]]
    for a in arts[:4]:
        z = zipfile.ZipFile(io.BytesIO(gh(f"repos/{repo}/actions/artifacts/{a['id']}/zip")))
        if not {f"{i}.mp4", f"{i}.props.json"} <= set(z.namelist()):
            continue
        old = json.loads(z.read(f"{i}.props.json"))
        if narasi(old) != narasi(c) or not old.get("timings"):
            continue
        os.makedirs(out, exist_ok=True)
        wav = os.path.join(out, "audio.wav")
        with tempfile.NamedTemporaryFile(suffix=".mp4") as t:
            t.write(z.read(f"{i}.mp4")); t.flush()
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", t.name, "-vn", "-c:a", "pcm_s16le", wav], check=True)
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav]))
        if abs(dur - old["duration"]) > 0.2:
            continue
        props = {**c, **{k: old[k] for k in ("events", "timings", "duration", "audio")}}
        if c.get("teaser"):  # sama seperti di make_audio.py
            ts = old["timings"][c["teaser"]["segment"]]["start"]
            props["teaser"] = {"text": c["teaser"]["text"], "from": ts, "to": ts + 2.8}
        json.dump(props, open(os.path.join(out, "props.json"), "w"), ensure_ascii=False, indent=1)
        print(f"Suara lama dipakai ulang untuk {i} (artifact {a['id']}, {dur:.1f} detik), tanpa kredit ElevenLabs.")
        return 0
    print(f"Tidak ada suara lama yang cocok untuk {i}.")
    return 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1]))
    except Exception as e:  # apa pun masalahnya, alur biasa tetap jalan
        print("Suara lama tidak bisa dipakai:", type(e).__name__, e)
        sys.exit(1)
