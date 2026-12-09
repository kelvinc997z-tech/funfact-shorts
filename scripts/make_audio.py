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

def eleven(text, prev="", nxt=""):
    """ElevenLabs TTS + timestamp per kata. Key disisipkan proxy (header xi-api-key)."""
    import base64, subprocess, urllib.request
    body = json.dumps({"text": text, "model_id": "eleven_multilingual_v2", "previous_text": prev, "next_text": nxt,
                       "voice_settings": {"stability": 0.4, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True, "speed": 1.05}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}/with-timestamps?output_format=mp3_44100_128",
        data=body, headers={"Content-Type": "application/json", "xi-api-key": os.environ.get("ELEVEN_API_KEY", "proxy-injected")})
    d = json.load(urllib.request.urlopen(req, timeout=120))
    pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "pipe:0", "-f", "f32le", "-ac", "1", "-ar", str(SR), "pipe:1"],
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

def main(path):
    c = json.load(open(path)); out_dir = os.path.join("public", c["id"]); os.makedirs(out_dir, exist_ok=True)
    use_eleven = os.environ.get("TTS", "eleven") == "eleven"
    if not use_eleven: m, tk = tts_model()
    parts = [np.zeros(int(LEAD * SR))]; cur = LEAD; timings = []; segs = c["segments"]
    for i, s in enumerate(segs):
        if use_eleven:
            y, words = eleven(s["say"], segs[i-1]["say"] if i else "", segs[i+1]["say"] if i + 1 < len(segs) else "")
        else:
            y, words = synth(m, tk, s["say"], s.get("seed", 7 + i)), []
        timings.append({"start": round(cur, 3), "end": round(cur + len(y) / SR, 3),
                        "words": [{"w": x["w"], "s": round(cur + x["s"], 3), "e": round(cur + x["e"], 3)} for x in words]})
        parts += [y, np.zeros(int(GAP * SR))]; cur += len(y) / SR + GAP
    voice = np.concatenate(parts); dur = len(voice) / SR + 0.8
    voice = np.pad(voice, (0, int(dur * SR) - len(voice)))
    bed = music(dur, sum(map(ord, c["id"])))
    # ducking: musik lebih pelan saat ada suara
    env = np.convolve(np.abs(voice) > 0.02, np.ones(SR // 5) / (SR // 5), "same")
    mix = voice + bed * (1 - 0.55 * np.clip(env * 3, 0, 1))
    for i, tm in enumerate(timings):  # SFX tiap ganti segmen
        kind = "pop" if i == 0 else ("ding" if i == 1 else "whoosh")
        y = sfx(kind); s0 = max(0, int((tm["start"] - (0.25 if kind == "whoosh" else 0.05)) * SR))
        e = min(len(mix), s0 + len(y)); mix[s0:e] += y[: e - s0]
    mix = mix / np.abs(mix).max() * 0.95
    wav.write(os.path.join(out_dir, "audio.wav"), SR, (mix * 32767).astype(np.int16))
    if c.get("teaser"):
        ts = timings[c["teaser"]["segment"]]["start"]
        c["teaser"] = {"text": c["teaser"]["text"], "from": ts, "to": ts + 2.8}
    props = {**c, "timings": timings, "duration": round(dur, 3), "audio": f"{c['id']}/audio.wav"}
    json.dump(props, open(os.path.join(out_dir, "props.json"), "w"), ensure_ascii=False, indent=1)
    print(f"{c['id']}: {dur:.1f} detik")

if __name__ == "__main__":
    for p in sys.argv[1:]: main(p)
