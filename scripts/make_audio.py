"""Buat narasi (Meta MMS, offline) + musik latar, tulis public/<id>/audio.wav dan props.json."""
import json, sys, os
import numpy as np, scipy.io.wavfile as wav
from scipy.signal import resample_poly

SR = 48000
GAP = 0.35  # jeda antar kalimat (detik)
LEAD = 0.3

def tts_model():
    from transformers import VitsModel, AutoTokenizer
    m = VitsModel.from_pretrained("facebook/mms-tts-ind"); t = AutoTokenizer.from_pretrained("facebook/mms-tts-ind")
    m.config.speaking_rate = 1.08
    return m, t

def synth(m, t, text, seed):
    import torch
    torch.manual_seed(seed)
    with torch.no_grad():
        y = m(**t(text, return_tensors="pt")).waveform[0].numpy()
    y = resample_poly(y, 3, 1)  # 16k -> 48k
    return y / (np.abs(y).max() + 1e-9) * 0.9

def music(dur, seed):
    """Musik latar orisinal: pad akor lembut + pluck arpeggio."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    roots = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
    if seed % 2: roots = [[50, 53, 57], [46, 50, 53], [53, 57, 60], [48, 52, 55]]  # Dm Bb F C
    out = np.zeros_like(t); bar = 2.4
    f = lambda n: 440 * 2 ** ((n - 69) / 12)
    for i in range(int(dur / bar) + 1):
        ch = roots[i % 4]; s = int(i * bar * SR); e = min(len(t), int((i + 1) * bar * SR) + SR // 2)
        tt = t[s:e] - i * bar; env = np.minimum(1, tt / 0.4) * np.exp(-tt * 0.5)
        for n in ch:
            out[s:e] += 0.05 * env * (np.sin(2 * np.pi * f(n) * tt) + 0.3 * np.sin(2 * np.pi * f(n) * 2 * tt))
        for k in range(8):  # arpeggio
            ps = s + int(k * bar / 8 * SR); pe = min(len(t), ps + SR)
            if ps >= len(t): break
            n = ch[k % 3] + 12 + (12 if k in (3, 7) else 0); tt2 = t[ps:pe] - t[ps]
            out[ps:pe] += 0.035 * np.exp(-tt2 * 6) * np.sin(2 * np.pi * f(n) * tt2) * (0.7 + 0.3 * rng.random())
    fade = np.minimum(1, np.minimum(t / 1.0, (dur - t) / 1.5)); return out * fade

def sfx(kind):
    """Efek suara sintetis orisinal."""
    if kind == "whoosh":
        n = int(0.35 * SR); t = np.arange(n) / SR
        noise = np.random.default_rng(1).standard_normal(n)
        # filter sederhana: noise yang disapu (moving average makin pendek)
        k = np.linspace(40, 4, n).astype(int); c = np.cumsum(np.insert(noise, 0, 0))
        idx = np.arange(n); lo = np.maximum(0, idx - k)
        y = (c[idx + 1] - c[lo]) / (idx + 1 - lo)
        return 0.5 * y * np.sin(np.pi * t / t[-1]) ** 2
    if kind == "ding":
        n = int(0.9 * SR); t = np.arange(n) / SR
        return 0.22 * np.exp(-t * 5) * (np.sin(2*np.pi*1318*t) + 0.5*np.sin(2*np.pi*1975*t))
    if kind == "pop":
        n = int(0.12 * SR); t = np.arange(n) / SR
        return 0.35 * np.exp(-t * 40) * np.sin(2*np.pi*(600 - 2500*t)*t)

VOICE_ID = os.environ.get("ELEVEN_VOICE_ID", "eESTQeTcGUli0jYysKtx")  # Senandika (Indonesia)

def eleven(text, prev="", nxt="", voice=None):
    """ElevenLabs TTS + timestamp per kata, dengan cache lokal (hemat kuota saat revisi)."""
    import hashlib
    key = hashlib.sha1(json.dumps([text, prev, nxt, voice, VOICE_ID], sort_keys=True).encode()).hexdigest()[:16]
    cdir = os.path.join(".tts_cache"); os.makedirs(cdir, exist_ok=True); cf = os.path.join(cdir, key + ".npz")
    if os.path.exists(cf):
        z = np.load(cf, allow_pickle=True); return z["y"], list(z["words"])
    y, words = _eleven(text, prev, nxt, voice)
    np.savez(cf, y=y, words=np.array(words, dtype=object)); return y, words

def _eleven(text, prev="", nxt="", voice=None):
    import base64, subprocess, urllib.request
    body = json.dumps({"text": text, "model_id": "eleven_multilingual_v2", "previous_text": prev, "next_text": nxt,
                       "voice_settings": {"stability": (voice or {}).get("stability", 0.4), "similarity_boost": 0.8, "style": (voice or {}).get("style", 0.35),
                                          "use_speaker_boost": True, "speed": min(1.2, max(0.7, (voice or {}).get("speed", 1.05)))}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}/with-timestamps?output_format=mp3_44100_128",
        data=body, headers={"Content-Type": "application/json", "xi-api-key": os.environ.get("ELEVEN_API_KEY", "proxy-injected")})
    d = json.load(urllib.request.urlopen(req, timeout=120))
    pitch = (voice or {}).get("pitch", 1.0)
    af = ["-af", f"rubberband=pitch={pitch}:formant=preserved"] if abs(pitch - 1) > 0.01 else []
    pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "pipe:0", *af, "-f", "f32le", "-ac", "1", "-ar", str(SR), "pipe:1"],
                         input=base64.b64decode(d["audio_base64"]), capture_output=True, check=True).stdout
    y = np.frombuffer(pcm, dtype=np.float32).copy()
    a = d["alignment"]; words = []; w = ""; ws = None
    for ch, st, en in zip(a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]):
        if ch.isspace():
            if w: words.append({"w": w, "s": ws, "e": prev_e}); w = ""
            continue
        if not w: ws = st
        w += ch; prev_e = en
    if w: words.append({"w": w, "s": ws, "e": prev_e})
    return y, words


# ---------------- HOROR ----------------
def _noise(n, seed=0):
    return np.random.default_rng(seed).standard_normal(n)

def _band(x, lo, hi):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(4, [lo, hi], btype="band", fs=SR, output="sos"), x)

def music_horror(dur, seed):
    """Drone rendah + cluster disonan + angin + lonceng sumbang (orisinal)."""
    n = int(dur * SR); t = np.arange(n) / SR
    drone = 0.5 * np.sin(2*np.pi*41.2*t) + 0.5 * np.sin(2*np.pi*41.4*t) + 0.25 * np.sin(2*np.pi*82.4*t + np.sin(t * 0.3))
    lfo = 0.6 + 0.4 * np.sin(2*np.pi*0.07*t + seed)
    cluster = sum(np.sin(2*np.pi*f*t) for f in (110, 116.5, 155.6)) / 3 * (0.5 + 0.5*np.sin(2*np.pi*0.05*t))
    wind = _band(_noise(n, seed), 200, 800); wind /= np.abs(wind).max() + 1e-9
    wind *= 0.5 + 0.5 * np.sin(2*np.pi*0.11*t + 1)
    out = 0.13 * drone * lfo + 0.04 * cluster + 0.03 * wind
    for k in range(int(dur / 7)):  # lonceng sumbang tiap ±7 dtk
        s0 = int((3 + k * 7) * SR); e = min(n, s0 + 4 * SR)
        if s0 >= n: break
        tt = t[s0:e] - t[s0]; f = 659.3 * 2 ** (-30 / 1200)
        out[s0:e] += 0.035 * np.exp(-tt * 1.2) * (np.sin(2*np.pi*f*tt) + 0.4*np.sin(2*np.pi*f*2.76*tt))
    fade = np.minimum(1, np.minimum(t / 0.05, (dur - t) / 1.5)); return out * fade

def sfx_horror(kind, seed=0):
    def env(n, a, d):
        t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d), t
    if kind == "boom":
        n = int(1.6 * SR); e, t = env(n, 0.005, 0.45)
        f = 35 + 60 * np.exp(-t * 8); ph = 2*np.pi*np.cumsum(f) / SR
        return 0.9 * np.tanh(2.5 * np.sin(ph) * e) + 0.15 * _band(_noise(n, seed), 80, 400) * e
    if kind == "heartbeat":
        out = np.zeros(int(1.7 * SR))
        for i, (st, f) in enumerate([(0, 58), (0.28, 48), (0.85, 58), (1.13, 48)]):
            n = int(0.25 * SR); e, t = env(n, 0.004, 0.06); s0 = int(st * SR)
            out[s0:s0+n] += (0.8 if i % 2 == 0 else 0.6) * np.tanh(3 * np.sin(2*np.pi*f*t) * e)
        return out
    if kind == "whisper":
        n = int(1.4 * SR); x = _band(_noise(n, seed), 1800, 6500); t = np.arange(n) / SR
        am = (0.5 + 0.5 * np.sin(2*np.pi*5.5*t) * np.sin(2*np.pi*1.3*t)) * np.sin(np.pi * t / t[-1])
        return 0.25 * x / (np.abs(x).max() + 1e-9) * am
    if kind == "static":
        n = int(0.6 * SR); x = _noise(n, seed) * (np.random.default_rng(seed+1).random(n) > 0.4)
        t = np.arange(n) / SR; return 0.18 * _band(x, 500, 8000) * np.sin(np.pi * t / t[-1]) ** 0.5
    if kind == "creak":
        n = int(1.2 * SR); t = np.arange(n) / SR
        pulses = (np.sin(2*np.pi*(18 + 10*t)*t) > 0.97).astype(float) * _noise(n, seed) * 0.5
        y = sum(_band(pulses, f*0.95, f*1.05) for f in (620, 1340, 2780))
        return 0.5 * y / (np.abs(y).max() + 1e-9) * np.sin(np.pi * t / t[-1])
    if kind == "ping":
        n = int(1.5 * SR); e, t = env(n, 0.003, 0.35); return 0.3 * e * np.sin(2*np.pi*1500*t)
    if kind == "tick":
        out = np.zeros(int(2 * SR))
        for i in range(4):
            n = int(0.03 * SR); e, t = env(n, 0.0005, 0.004); s0 = int(i * 0.5 * SR)
            out[s0:s0+n] += 0.4 * e * _noise(n, seed + i)
        return _band(out, 1500, 6000) * 3
    if kind == "drip":
        n = int(0.5 * SR); e, t = env(n, 0.001, 0.06); f = 900 + 1200 * np.exp(-t * 30)
        return 0.35 * e * np.sin(2*np.pi*np.cumsum(f) / SR)
    if kind == "riser":
        n = int(1.8 * SR); t = np.arange(n) / SR; f = 110 * 8 ** (t / t[-1])
        return 0.2 * (t / t[-1]) ** 2 * (np.sin(2*np.pi*np.cumsum(f) / SR) + 0.3 * _band(_noise(n, seed), 2000, 8000))
    if kind == "ring":
        n = int(1.8 * SR); t = np.arange(n) / SR; return 0.03 * np.sin(2*np.pi*7000*t) * np.exp(-t * 1.5)
    return np.zeros(1)

SFX_WORDS = [("silence", None), ("boom", "boom"), ("hit", "boom"), ("crack", "boom"), ("heartbeat", "heartbeat"),
             ("whisper", "whisper"), ("static", "static"), ("buzz", "static"), ("creak", "creak"), ("scrape", "creak"),
             ("sonar", "ping"), ("ping", "ping"), ("beep", "ping"), ("tick", "tick"), ("typewriter", "tick"),
             ("drip", "drip"), ("bubbl", "drip"), ("rising", "riser"), ("thud", "boom")]

def sfx_kinds(text):
    t = (text or "").lower(); return [k for w, k in SFX_WORDS if w in t and k]

def master(x):
    from scipy.signal import butter, sosfilt
    x = sosfilt(butter(2, 30, btype="high", fs=SR, output="sos"), x)
    try:
        import pyloudnorm as pyln
        x = pyln.normalize.loudness(x, pyln.Meter(SR).integrated_loudness(x), -14.0)
    except Exception:
        x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * 0.2
    return 0.89 * np.tanh(x)  # limiter lunak, puncak ≤ -1 dBFS

def main(path):
    c = json.load(open(path)); out_dir = os.path.join("public", c["id"]); os.makedirs(out_dir, exist_ok=True)
    use_eleven = os.environ.get("TTS", "eleven") == "eleven"
    if not use_eleven: m, tk = tts_model()
    parts = [np.zeros(int(LEAD * SR))]; cur = LEAD; timings = []; segs = c["segments"]
    for i, s in enumerate(segs):
        if use_eleven:
            voice = c.get("cast", {}).get(s.get("speaker", ""), {}).get("voice")
            same = lambda j: c.get("cast") is None or segs[j].get("speaker") == s.get("speaker")
            y, words = eleven(s["say"], segs[i-1]["say"] if i and same(i-1) else "",
                              segs[i+1]["say"] if i + 1 < len(segs) and same(i+1) else "", voice)
        else:
            y, words = synth(m, tk, s["say"], s.get("seed", 7 + i)), []
        timings.append({"start": round(cur, 3), "end": round(cur + len(y) / SR, 3),
                        "words": [{"w": x["w"], "s": round(cur + x["s"], 3), "e": round(cur + x["e"], 3)} for x in words]})
        gap = GAP + (1.3 if "silence" in s.get("sfx", "").lower() else 0)
        parts += [y, np.zeros(int(gap * SR))]; cur += len(y) / SR + gap
    voice = np.concatenate(parts); dur = len(voice) / SR + 0.8
    voice = np.pad(voice, (0, int(dur * SR) - len(voice)))
    horror = c.get("style") in ("horror", "film")
    bed = (music_horror if horror else music)(dur, sum(map(ord, c["id"])))
    # ducking: musik lebih pelan saat ada suara
    env = np.convolve(np.abs(voice) > 0.02, np.ones(SR // 5) / (SR // 5), "same")
    mix = voice + bed * (1 - 0.55 * np.clip(env * 3, 0, 1))
    events = []
    if horror:
        mix = voice + bed * (1 - 0.6 * np.clip(env * 3, 0, 1))
        def put(y, at, gain=1.0):
            s0 = max(0, int(at * SR)); e = min(len(mix), s0 + len(y)); mix[s0:e] += gain * y[: e - s0]
        put(sfx_horror("boom", 1), 0.0, 0.6); put(sfx_horror("static", 2), 0.0, 0.8); events.append({"t": 0.0, "kind": "punch"})
        for i, (sg, tm) in enumerate(zip(segs, timings)):
            txt = sg.get("sfx", "").lower()
            if "silence" in txt:  # musik hilang saat jeda hening, lalu scare
                a, b = int(tm["end"] * SR), int((tm["end"] + 0.8) * SR)
                mix[a:b] -= bed[a:b] * 0.95
                put(sfx_horror("riser", i), tm["end"] - 1.6, 0.8)
                if i + 1 < len(timings):  # boom tepat setelah gelap, ±0.45 dtk sebelum kalimat berikutnya
                    tb = tm["end"] + 0.85
                    put(sfx_horror("boom", i), tb, 1.0); put(sfx_horror("ring", i), tb + 0.3, 1.0)
                    events.append({"t": tb, "kind": "scare"})
                events.append({"t": tm["end"], "kind": "blackout", "until": tm["end"] + 0.8})
            for j, k in enumerate(sfx_kinds(txt)):
                if k == "boom" and i == 0: continue
                at = tm["start"] + (0.1 if k in ("boom", "static", "ping") else 0.4 + j * 0.3)
                put(sfx_horror(k, i * 10 + j), at, 0.55 if k == "boom" else 0.8)
                if k == "boom": events.append({"t": at, "kind": "punch"})
            if i > 0: put(sfx_horror("static", 50 + i), tm["start"] - 0.12, 0.35)
        mix = master(mix)
    for i, tm in enumerate(timings if not horror else []):  # SFX tiap ganti segmen
        kind = "pop" if i == 0 else ("ding" if i == 1 else "whoosh")
        y = sfx(kind); s0 = max(0, int((tm["start"] - (0.25 if kind == "whoosh" else 0.05)) * SR))
        e = min(len(mix), s0 + len(y)); mix[s0:e] += y[: e - s0]
    if not horror: mix = mix / np.abs(mix).max() * 0.95
    wav.write(os.path.join(out_dir, "audio.wav"), SR, (mix * 32767).astype(np.int16))
    if c.get("teaser"):
        ts = timings[c["teaser"]["segment"]]["start"]
        c["teaser"] = {"text": c["teaser"]["text"], "from": ts, "to": ts + 2.8}
    props = {**c, "events": events, "timings": timings, "duration": round(dur, 3), "audio": f"{c['id']}/audio.wav"}
    json.dump(props, open(os.path.join(out_dir, "props.json"), "w"), ensure_ascii=False, indent=1)
    print(f"{c['id']}: {dur:.1f} detik")

if __name__ == "__main__":
    for p in sys.argv[1:]: main(p)
