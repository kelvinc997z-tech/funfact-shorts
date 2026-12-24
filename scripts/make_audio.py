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

VOICE_ID = os.environ.get("ELEVEN_VOICE_ID", "eESTQeTcGUli0jYysKtx")  # Senandika (Indonesia); suara lain per naskah lewat cast.<nama>.voice.id

def eleven(text, prev="", nxt="", voice=None):
    """ElevenLabs TTS + timestamp per kata, dengan cache lokal (hemat kuota saat revisi)."""
    import hashlib
    key = hashlib.sha1(json.dumps([text, prev, nxt, voice, VOICE_ID], sort_keys=True).encode()).hexdigest()[:16]
    cdir = os.path.join(".tts_cache"); os.makedirs(cdir, exist_ok=True); cf = os.path.join(cdir, key + ".npz")
    if os.path.exists(cf):
        z = np.load(cf, allow_pickle=True); return z["y"], list(z["words"])
    y, words = _eleven(text, prev, nxt, voice)
    np.savez(cf, y=y, words=np.array(words, dtype=object)); return y, words

def pastikan_suara(voice):
    """Suara dari Voice Library harus ada di "My Voices" dulu. Tambahkan kalau belum ada (tidak memakai kredit)."""
    import urllib.request, urllib.error, urllib.parse
    vid, nama = voice["id"], voice.get("nama", "")
    kunci = {"xi-api-key": os.environ.get("ELEVEN_API_KEY", "proxy-injected"), "Content-Type": "application/json"}
    api = lambda jalur, isi=None: json.load(urllib.request.urlopen(urllib.request.Request("https://api.elevenlabs.io" + jalur, data=isi, headers=kunci), timeout=40))
    try:
        if any(v["voice_id"] == vid for v in api("/v1/voices")["voices"]): print("Suara", nama or vid, "sudah ada di akun"); return
        ada = [v for v in api("/v1/shared-voices?page_size=100&" + urllib.parse.urlencode({"search": nama}))["voices"] if v["voice_id"] == vid]
        api(f"/v1/voices/add/{ada[0]['public_owner_id']}/{vid}", json.dumps({"new_name": ada[0]["name"]}).encode()); print("Suara", ada[0]["name"], "ditambahkan ke akun")
    except (urllib.error.HTTPError, IndexError) as e:
        print("::warning::Suara", nama or vid, "tidak bisa ditambahkan ke akun:", e, e.read()[:200].decode("utf-8", "replace") if hasattr(e, "read") else "")

def _eleven(text, prev="", nxt="", voice=None):
    import base64, subprocess, urllib.request
    body = json.dumps({"text": text, "model_id": "eleven_multilingual_v2", "previous_text": prev, "next_text": nxt,
                       "voice_settings": {"stability": (voice or {}).get("stability", 0.4), "similarity_boost": 0.8, "style": (voice or {}).get("style", 0.35),
                                          "use_speaker_boost": True, "speed": min(1.2, max(0.7, (voice or {}).get("speed", 1.05)))}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{(voice or {}).get('id', VOICE_ID)}/with-timestamps?output_format=mp3_44100_128",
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


# ---------------- FILM (sinematik, lebih mencekam) ----------------
def _lp(x, hz, order=2):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(order, hz, btype="low", fs=SR, output="sos"), x)

def _reverb(x, rt=2.2, wet=0.3, seed=9):
    """Gema ruang besar: konvolusi dengan derau yang meluruh (stereo-less, cepat)."""
    from scipy.signal import oaconvolve
    n = int(rt * SR); t = np.arange(n) / SR
    ir = _noise(n, seed) * np.exp(-6.9 * t / rt); ir = _lp(ir, 5000); ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    w = oaconvolve(x, ir)[: len(x)]
    return (1 - wet) * x + wet * w

def _saw(f, t, harm=8):
    return sum(np.sin(2*np.pi*f*k*t) / k for k in range(1, harm + 1))

def braam(seed=0, dur=3.2):
    """Hantaman bass sinematik (orisinal, sintetis)."""
    n = int(dur * SR); t = np.arange(n) / SR
    env = np.minimum(1, t / 0.03) * np.exp(-t / 1.1)
    x = _saw(36.7, t, 12) + 0.8 * _saw(55.0 * 2 ** (-0.15 / 12), t, 10) + 0.5 * _saw(73.4, t, 8)
    cut = 120 + 1400 * np.exp(-t * 2.2)  # filter menutup perlahan
    y = np.zeros(n); blk = 2400
    from scipy.signal import butter, sosfilt
    for s0 in range(0, n, blk):
        y[s0:s0+blk] = sosfilt(butter(2, max(60, cut[s0]), btype="low", fs=SR, output="sos"), x[s0:s0+blk])
    sub = np.sin(2*np.pi*np.cumsum(30 + 25 * np.exp(-t * 6)) / SR)
    return 0.55 * np.tanh(1.8 * y * env) + 0.5 * sub * env

def swell(dur=1.3, seed=0):
    """Desis menanjak (seperti simbal terbalik) untuk pergantian adegan."""
    n = int(dur * SR); t = np.arange(n) / SR
    x = _band(_noise(n, seed), 2500, 11000); x /= np.abs(x).max() + 1e-9
    return 0.22 * x * (t / t[-1]) ** 3

def music_film(dur, seed, timings, scare_t):
    """Lapisan latar: sub-drone, rumble, string disonan bergetar, nada tinggi menusuk,
    denyut yang makin cepat menuju momen hening, dan suara logam jauh. Semua makin tegang menuju scare."""
    n = int(dur * SR); t = np.arange(n) / SR; rng = np.random.default_rng(seed)
    peak = scare_t if scare_t else dur * 0.75
    ramp = np.clip(t / peak, 0, 1) ** 1.6                        # tegangan naik sampai scare
    after = np.clip((t - peak) / 1.0, 0, 1)                        # setelah scare: tetap tinggi lalu turun
    tens = np.where(t < peak, ramp, 1.0 - 0.45 * after)
    drone = np.sin(2*np.pi*36.7*t) + 0.7*np.sin(2*np.pi*36.9*t) + 0.35*np.sin(2*np.pi*73.4*t + 0.5*np.sin(0.2*t))
    rumble = _lp(_noise(n, seed + 1), 90, 4); rumble /= np.abs(rumble).max() + 1e-9
    trem = 0.55 + 0.45 * np.sin(2*np.pi*(6 + 3 * tens) * t)       # tremolo makin cepat
    strings = sum(_saw(f * (1 + 0.002 * np.sin(2*np.pi*0.3*t + k)), t, 6) for k, f in enumerate((293.7, 311.1, 440.0, 466.2)))
    strings = _lp(strings / 4, 1800) * trem
    high = np.sin(2*np.pi*(1661 + 6 * np.sin(2*np.pi*5*t)) * t) + 0.6*np.sin(2*np.pi*1760*t)  # dua nada beradu (menusuk)
    out = 0.16 * drone * (0.7 + 0.3 * tens) + 0.10 * rumble + 0.050 * strings * (0.25 + tens) + 0.012 * high * tens ** 2
    # denyut sub (seperti jantung) dari 30% durasi, makin rapat menuju scare
    tp = peak * 0.3
    while tp < peak - 0.3:
        m = int(0.22 * SR); s0 = int(tp * SR); tt = np.arange(m) / SR
        if s0 + m < n: out[s0:s0+m] += 0.22 * (0.5 + tens[s0]) * np.sin(2*np.pi*48*tt) * np.exp(-tt / 0.05)
        tp += 1.15 - 0.65 * np.clip((tp - peak * 0.3) / (peak * 0.7), 0, 1)
    # suara logam/derit jauh, acak
    for _ in range(int(dur / 9)):
        s0 = int(rng.uniform(2, max(3, dur - 3)) * SR); m = int(1.6 * SR); tt = np.arange(m) / SR
        f = rng.uniform(380, 900)
        y = (np.sin(2*np.pi*f*tt) + 0.5*np.sin(2*np.pi*f*2.71*tt) + 0.3*np.sin(2*np.pi*f*4.13*tt)) * np.exp(-tt * 2.2)
        if s0 + m < n: out[s0:s0+m] += 0.03 * y
    out = _reverb(out, 3.0, 0.45, seed)
    fade = np.minimum(1, np.minimum(t / 0.05, (dur - t) / 1.5)); return out * fade

def film_mix(c, voice, bed_dur, timings, segs):
    dur = bed_dur; n = len(voice); events = []
    sil = [i for i, s in enumerate(segs) if "silence" in s.get("sfx", "").lower()]
    scare_t = timings[sil[0]]["end"] + 0.85 if sil and sil[0] + 1 < len(timings) else None
    bed = music_film(dur, sum(map(ord, c["id"])), timings, scare_t)
    vox = _reverb(voice, 0.9, 0.07, 3)                               # sedikit gema ruang pada narasi
    env = np.convolve(np.abs(voice) > 0.02, np.ones(SR // 5) / (SR // 5), "same")
    mix = vox + bed * (1 - 0.5 * np.clip(env * 3, 0, 1))
    fx = np.zeros(n)
    def put(y, at, gain=1.0):
        s0 = max(0, int(at * SR)); e = min(n, s0 + len(y)); fx[s0:e] += gain * y[: e - s0]
    put(braam(1), 0.0, 0.55); put(sfx_horror("static", 2), 0.0, 0.35); events.append({"t": 0.0, "kind": "punch"})
    for i, (sg, tm) in enumerate(zip(segs, timings)):
        txt = sg.get("sfx", "").lower()
        if i > 0: put(swell(1.2, 70 + i), tm["start"] - 1.2, 0.8)     # desis menanjak sebelum adegan baru
        if "silence" in txt:
            a, b = int(tm["end"] * SR), int((tm["end"] + 0.8) * SR)
            mix[a:b] -= bed[a:b] * 0.97                                # hening total
            put(sfx_horror("riser", i), tm["end"] - 1.6, 0.9)
            if scare_t:
                put(braam(i), scare_t, 1.0); put(sfx_horror("boom", i), scare_t, 0.6); put(sfx_horror("ring", i), scare_t + 0.3, 1.0)
                events.append({"t": scare_t, "kind": "scare"})
            events.append({"t": tm["end"], "kind": "blackout", "until": tm["end"] + 0.8})
        for j, k in enumerate(sfx_kinds(txt)):
            if k == "boom" and i == 0: continue
            at = tm["start"] + (0.1 if k in ("boom", "static", "ping") else 0.4 + j * 0.3)
            if k == "boom":
                put(braam(i * 10 + j, 2.2), at, 0.6); events.append({"t": at, "kind": "punch"})
            else:
                put(sfx_horror(k, i * 10 + j), at, 0.8)
    duck = 1 - 0.45 * np.clip(env * 3, 0, 1)                         # efek mengecil saat narator bicara
    if scare_t: a = int(scare_t * SR); duck[a:a + int(1.2 * SR)] = 1.0   # kecuali hantaman kaget
    mix = mix + _reverb(fx, 2.4, 0.35, 5) * duck
    return master(mix), events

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

# ---------------- TENANG (kisah nabi / sains) ----------------
def music_calm(dur, seed):
    """Pad hangat berlapis (akor D - Bm - G - A), drone rendah, petikan arpeggio lembut, gema panjang."""
    n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros(n)
    chords = [(146.8, 185.0, 220.0, 293.7), (123.5, 146.8, 185.0, 246.9), (98.0, 146.8, 196.0, 246.9), (110.0, 146.8, 164.8, 220.0)]
    L = 4.0  # detik per akor
    for ci in range(int(dur / L) + 2):
        ch = chords[ci % 4]; s0 = int(ci * L * SR); m = int((L + 2.0) * SR)
        if s0 >= n: break
        tt = np.arange(m) / SR; e = np.minimum(1, tt / 1.6) * np.minimum(1, np.maximum(0, (L + 2.0 - tt) / 2.0))
        y = sum(np.sin(2*np.pi*f*tt) + 0.5*np.sin(2*np.pi*f*1.003*tt) + 0.15*np.sin(2*np.pi*f*2*tt) for f in ch) / 4
        e2 = min(m, n - s0); out[s0:s0+e2] += 0.07 * (y * e)[:e2]
        for j in range(8):  # arpeggio lembut, seperti harpa
            a = s0 + int(j * L / 8 * SR); f = ch[(j * 3) % 4] * (2 if j % 2 else 4)
            k = int(1.6 * SR); u = np.arange(k) / SR
            pl = (np.sin(2*np.pi*f*u) + 0.3*np.sin(2*np.pi*2*f*u)) * np.exp(-u * 3.2) * np.minimum(1, u / 0.004)
            if a + k < n: out[a:a+k] += 0.022 * pl
    out += 0.05 * np.sin(2*np.pi*73.4*t) * (0.8 + 0.2*np.sin(2*np.pi*0.1*t))
    out = _reverb(out, 3.5, 0.5, seed)
    return out * np.minimum(1, np.minimum(t / 1.5, (dur - t) / 2.0))

def soft_hit(seed=0):
    """Pukulan timpani lembut untuk momen penting."""
    n = int(2.5 * SR); t = np.arange(n) / SR
    return 0.5 * np.sin(2*np.pi*np.cumsum(62 + 20*np.exp(-t*8)) / SR) * np.exp(-t / 0.6) * np.minimum(1, t / 0.01)

def chime(seed=0):
    """Lonceng lembut (pembuka/penutup)."""
    n = int(3.0 * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for k, f in enumerate((587.3, 880.0, 1174.7)):
        d = int(k * 0.12 * SR); u = t[: n - d]
        y[d:] += (np.sin(2*np.pi*f*u) + 0.25*np.sin(2*np.pi*f*2.76*u)) * np.exp(-u * 1.8) * np.minimum(1, u / 0.003) / 3
    return 0.5 * y

def calm_mix(c, voice, dur, timings, segs):
    bed = music_calm(dur, sum(map(ord, c["id"])))
    vox = _reverb(voice, 1.2, 0.08, 3)
    env = np.convolve(np.abs(voice) > 0.02, np.ones(SR // 4) / (SR // 4), "same")
    fx = np.zeros(len(vox))
    def put(y, at, g=1.0):
        s0 = max(0, int(at * SR)); e = min(len(fx), s0 + len(y)); fx[s0:e] += g * y[: e - s0]
    put(soft_hit(0), 0.0, 0.6); put(chime(0), 0.05, 0.5)   # pembuka bermerek
    for i, (sg, tm) in enumerate(zip(segs, timings)):
        if i > 0: put(swell(1.4, i) * 0.5, tm["start"] - 1.4, 1.0)
        if "boom" in sg.get("sfx", "").lower() and i > 0: put(soft_hit(i), tm["start"], 0.5)
        if sg.get("endcard"): put(chime(i), tm["start"] + 0.1, 0.45)
    fx = _reverb(fx, 2.5, 0.35, 5)
    mix = vox + (bed + fx) * (1 - 0.5 * np.clip(env * 3, 0, 1))
    return master(mix), []

# ---------------- DOKUMENTER (video regular 16:9 Kokoh) ----------------
def music_dokumenter(dur, seed):
    """Latar gelap yang tidak berebut perhatian: pad minor pelan, bas rendah, denting jarang, dan deburan laut jauh."""
    n = int(dur * SR); t = np.arange(n) / SR; pad = np.zeros(n); nada = np.zeros(n)
    akor = [(146.8, 174.6, 220.0), (116.5, 174.6, 233.1), (98.0, 146.8, 233.1), (110.0, 164.8, 220.0)]; L = 9.0
    for i in range(int(dur / L) + 1):
        ch = akor[i % 4]; s0 = int(i * L * SR); m = min(n - s0, int((L + 4) * SR))
        if m <= 0: break
        u = np.arange(m) / SR; e = np.minimum(1, u / 3.5) * np.clip((L + 4 - u) / 4.0, 0, 1)
        pad[s0:s0 + m] += e * sum(_saw(f * 1.002, u, 4) + _saw(f * 0.998, u, 4) for f in ch) / 6
        if i % 2 == 0:
            f = ch[(i // 2) % 3] * 4; k = min(n - s0, int(3.5 * SR)); v = np.arange(k) / SR
            nada[s0:s0 + k] += (np.sin(2*np.pi*f*v) + 0.3*np.sin(2*np.pi*2.01*f*v)) * np.exp(-v * 1.6) * np.minimum(1, v / 0.006)
    pad = _lp(pad, 620)
    laut = _band(_noise(n, seed), 90, 900); laut /= np.abs(laut).max() + 1e-9
    laut *= 0.35 + 0.65 * (0.5 + 0.5 * np.sin(2*np.pi*t / 8.7 + 1)) ** 2
    out = 0.085 * pad + 0.08 * np.sin(2*np.pi*36.7*t) + 0.05 * np.sin(2*np.pi*73.4*t) + 0.018 * nada + 0.07 * laut
    out = _reverb(out, 3.0, 0.4, seed)
    return out * np.minimum(1, np.minimum(t / 0.6, (dur - t) / 2.5))

def doc_mix(c, voice, dur, timings, segs):
    n = len(voice); bed = music_dokumenter(dur, sum(map(ord, c["id"])))[:n]; bed = np.pad(bed, (0, n - len(bed)))
    from scipy.ndimage import uniform_filter1d
    env = uniform_filter1d((np.abs(voice) > 0.02).astype(float), SR // 2); fx = np.zeros(n)
    def put(y, at, g=1.0):
        s0 = max(0, int(at * SR)); e = min(n, s0 + len(y)); fx[s0:e] += g * y[: e - s0]
    put(soft_hit(0), 0.0, 0.7)
    for i, (sg, tm) in enumerate(zip(segs, timings)):
        if sg.get("bab") and i:                                     # pergantian bab: desis menanjak lalu satu pukulan lembut
            put(swell(1.4, i), tm["start"] - 2.5, 0.55); put(soft_hit(i), tm["start"] - 1.1, 0.75)
    vox = _reverb(voice, 0.7, 0.04, 3)
    return master(vox + (bed + _reverb(fx, 2.4, 0.35, 5)) * (1 - 0.45 * np.clip(env * 2, 0, 1))), []

AYAH_DIR = os.path.join("assets", "ayah", "cfs")
def ayah_clip(ref, trim=None):
    """Bacaan Arab per ayat dari rekaman CC0 Copyright Free Sadaqah (hanya surah 1 dan 93-114).
    Klip dipotong oleh scripts/split_surah.py dan disimpan di assets/ayah/cfs."""
    import subprocess, sys
    s, a = [int(x) for x in str(ref).split(":")]
    f = os.path.join(AYAH_DIR, f"{s:03d}{a:03d}.mp3")
    if not os.path.exists(f):
        sys.path.insert(0, os.path.dirname(__file__)); import split_surah
        if s not in split_surah.SURAH: raise SystemExit(f"ayat {ref}: surah {s} tidak tersedia di rekaman CC0 (hanya 1 dan 93-114)")
        split_surah.split(s)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    y = np.frombuffer(raw, dtype=np.float32).copy()
    nz = np.where(np.abs(y) > 0.01)[0]
    if len(nz): y = y[max(0, nz[0] - int(0.05 * SR)): nz[-1] + int(0.15 * SR)]  # potong hening
    if trim:  # [mulai, selesai] detik, untuk ayat yang panjang
        y = y[int(trim[0] * SR): int(trim[1] * SR)]
    fo = min(len(y), int(0.35 * SR)); y[-fo:] *= np.linspace(1, 0, fo)
    y *= 0.8 / max(1e-6, np.abs(y).max())
    return y

def main(path):
    c = json.load(open(path)); out_dir = os.path.join("public", c["id"]); os.makedirs(out_dir, exist_ok=True)
    use_eleven = os.environ.get("TTS", "eleven") == "eleven"
    kosong = os.environ.get("TTS") == "kosong"  # uji tata letak tanpa suara dan tanpa kredit: waktu kata diperkirakan dari jumlah huruf
    if not use_eleven and not kosong: m, tk = tts_model()
    if use_eleven:
        for x in (c.get("cast") or {}).values():
            if (x.get("voice") or {}).get("id"): pastikan_suara(x["voice"])
    parts = [np.zeros(int(LEAD * SR))]; cur = LEAD; timings = []; segs = c["segments"]
    for i, s in enumerate(segs):
        if use_eleven:
            voice = c.get("cast", {}).get(s.get("speaker", ""), {}).get("voice")
            same = lambda j: c.get("cast") is None or segs[j].get("speaker") == s.get("speaker")
            y, words = eleven(s["say"], segs[i-1]["say"] if i and same(i-1) else "",
                              segs[i+1]["say"] if i + 1 < len(segs) and same(i+1) else "", voice)
        elif kosong:
            words, u = [], 0.05
            for w in s["say"].split(): words.append({"w": w, "s": u, "e": u + len(w) / 12.5}); u += (len(w) + 1) / 12.5 + (0.35 if w[-1] in ".?!" else 0.12 if w[-1] in ",:" else 0)
            y = np.zeros(int(u * SR), dtype=np.float32)
        else:
            y, words = synth(m, tk, s["say"], s.get("seed", 7 + i)), []
        if s.get("ayah"):  # bacaan Arab asli, jeda, lalu terjemahan (TTS)
            refs = s["ayah"] if isinstance(s["ayah"], list) else [s["ayah"]]
            ar = np.concatenate([np.concatenate([ayah_clip(r, s.get("ayah_trim")), np.zeros(int(0.25 * SR))]) for r in refs])
            lead = np.concatenate([ar, np.zeros(int(0.45 * SR))]); off = len(lead) / SR
            y = np.concatenate([lead, y]); words = [{"w": x["w"], "s": x["s"] + off, "e": x["e"] + off} for x in words]
        timings.append({"start": round(cur, 3), "end": round(cur + len(y) / SR, 3),
                        "words": [{"w": x["w"], "s": round(cur + x["s"], 3), "e": round(cur + x["e"], 3)} for x in words]})
        gap = GAP + (1.3 if "silence" in s.get("sfx", "").lower() else 0) + s.get("jeda", 0)
        parts += [y, np.zeros(int(gap * SR))]; cur += len(y) / SR + gap
    voice = np.concatenate(parts); dur = len(voice) / SR + 0.8
    voice = np.pad(voice, (0, int(dur * SR) - len(voice)))
    horror = c.get("style") in ("horror", "film")
    dok = c.get("mood") == "dokumenter"             # punya campuran sendiri (doc_mix), lewati latar bawaan yang lambat untuk audio panjang
    bed = 0 if dok else (music_horror if horror else music)(dur, sum(map(ord, c["id"])))
    # ducking: musik lebih pelan saat ada suara
    env = 0 if dok else np.convolve(np.abs(voice) > 0.02, np.ones(SR // 5) / (SR // 5), "same")
    mix = voice + bed * (1 - 0.55 * np.clip(env * 3, 0, 1))
    events = []
    if c.get("style") == "film" and c.get("mood") == "calm":
        mix, events = calm_mix(c, voice, dur, timings, segs); horror = True
    elif dok:
        mix, events = doc_mix(c, voice, dur, timings, segs); horror = True
    elif c.get("style") == "film":
        mix, events = film_mix(c, voice, dur, timings, segs); horror = True
    elif horror:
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
