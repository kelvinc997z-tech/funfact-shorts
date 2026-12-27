"""Penguat SEO otomatis untuk setiap upload.
- Tag: diisi sampai ±480 karakter dengan frasa pencarian YouTube Indonesia yang RELEVAN dan JUJUR
  (setiap kata pentingnya harus ada di naskah/judul/deskripsi), plus tag niche channel.
- Deskripsi: pastikan #shorts, tambah "Tonton juga" (3 video terakhir), link playlist, link subscribe.
Pakai manual untuk video lama: python scripts/seo.py update <videoId> content/<id>.json [--token scripts/token.json]
"""
import glob, json, os, re, sys

CHANNEL_ID = "UC9A8-dTNpzC6nVMmsyiB3ng"
NICHE = ["fakta seram", "misteri", "kisah horor", "cerita seram", "fakta menakutkan", "misteri dunia", "fakta unik",
         "tahukah kamu", "kisah nyata", "horor", "scary facts", "shorts"]
GENERIC = set("fakta seram misteri unik dunia menakutkan tahukah kamu paling yang di dan ini itu nyata kisah horor cerita "
              "adalah ternyata bikin merinding terbaru dari ke untuk jadi".split())
BLOCK = ("the last of us", "minecraft", "roblox", "spongebob", "upin", "anime", "dracin", "drama", "film", "trans7",
         "cinta", "dong", "sejarah indonesia")
MAX_TAGS = 480

# Profil per channel. Konten memilih lewat field "channel" (default: kokoh = Kokoh Klepon).
PROFILES = {
    "kokoh": {"channel_id": CHANNEL_ID, "niche": NICHE, "hashtags": "#faktaseram #misteri #shorts",
              "playlist_label": "Semua video horor", "content_dir": "content", "uploaded_dir": "uploaded",
              "query": ["{s}", "{s} adalah", "fakta {s}", "misteri {s}", "{s} di"]},
    "drack": {"channel_id": "UCxQpoLT-tHXdXhsB86zvozQ",
              "niche": ["kisah nabi", "kisah para nabi", "kisah islami", "cerita islami", "kisah nabi dan rasul",
                        "kisah dalam al quran", "edukasi islami", "shorts"],
              # tag dan kueri riset mengikuti seri, supaya video doa tidak diberi tag kisah nabi atau sains
              "series_niche": {
                  "Keluarga Sakinah": ["keluarga sakinah", "keluarga islami", "rumah tangga islami", "hadis nabi",
                                       "sunnah rasulullah", "nasihat islami", "kajian islam singkat", "shorts"],
                  "Doa Harian": ["doa harian", "doa sehari hari", "doa dan artinya", "doa rasulullah",
                                 "sunnah rasulullah", "kajian islam singkat", "shorts"],
                  "Sunnah Harian": ["sunnah rasulullah", "sunnah nabi", "hadis nabi", "adab islami",
                                    "nasihat islami", "kajian islam singkat", "shorts"],
                  "Gaya Hidup Nabi": ["sunnah rasulullah", "sunnah nabi", "hadis nabi", "adab islami", "thaharah",
                                      "kajian islam singkat", "shorts"],
                  "Ilmu di Zaman Nabi": ["ilmu di zaman nabi", "kisah nabi", "islam dan sains", "kisah islami",
                                         "edukasi islami", "shorts"]},
              "series_query": ["{s}", "{s} dalam islam", "{s} menurut islam", "hadis {s}", "{s} rasulullah"],
              "hashtags": "#kisahnabi #kisahislami #shorts", "playlist_label": "Semua kisah",
              "content_dir": "content-drack", "uploaded_dir": "uploaded-drack",
              "query": ["{s}", "kisah {s}", "cerita {s}", "{s} adalah", "{s} dalam al quran"]},
}
GENERIC |= set("kisah nabi para rasul islami cerita al quran quran sains ilmu pengetahuan edukasi singkat lengkap".split())


def profile(c):
    return PROFILES.get(c.get("channel", "kokoh"), PROFILES["kokoh"])


def niche(c):
    pr = profile(c)
    return pr.get("series_niche", {}).get(c.get("series"), pr["niche"])


def queries(c):
    pr = profile(c)
    return pr["series_query"] if c.get("series") in pr.get("series_niche", {}) else pr["query"]


# kata pendek yang boleh ada di frasa pencarian walau tidak ada di naskah
SHORT_OK = set("di ke al an ar as az ya ia vs".split())


def relevant(k, text):
    """Frasa pencarian hanya dipakai kalau semua kata pentingnya ada di naskah. Kata pendek dan angka yang tidak
    dikenal ("tambora ul", "tambora g4"), tagar, dan kata berulang ("sumbawa sumbawa") ditolak."""
    ws = _words(k)
    if not ws or "#" in k or len(set(ws)) != len(ws):
        return False
    if any(w not in text and w not in SHORT_OK for w in ws if len(w) <= 2 or w.isdigit()):
        return False
    important = [w for w in ws if w not in GENERIC and len(w) > 2]
    return bool(important) and all(w in text for w in important)


def _words(s):
    return re.findall(r"[a-z0-9]+", s.lower())


def content_text(c):
    parts = [c.get("title", ""), c.get("description", ""), " ".join(c.get("tags", []))]
    parts += [s.get("say", "") + " " + s.get("show", "") for s in c.get("segments", [])]
    parts += [x for qa in c.get("tanya", []) for x in qa]
    return " ".join(parts).lower()


def subjects(c):
    slug = c.get("subject") or c["id"].split("-", 3)[-1].replace("-", " ")
    subs = [slug] + [t for t in c.get("tags", [])[:6] if len(t) > 3]
    seen, out = set(), []
    for s in subs:
        if s.lower() not in seen and not any(g == s.lower() for g in niche(c)):
            seen.add(s.lower()); out.append(s)
    return out[:3]


def research(c):
    try:
        sys.path.insert(0, os.path.dirname(__file__))
        from keywords import suggest
    except Exception:
        return []
    text = set(_words(content_text(c)))
    score = {}
    for s in subjects(c):
        for q in [t.format(s=s) for t in queries(c)]:
            for rank, sug in enumerate(suggest(q)):
                k = sug.lower().strip()
                if any(b in k for b in BLOCK):
                    continue
                if relevant(k, text):  # jujur: semua kata penting ada di konten
                    score[k] = score.get(k, 0) + 10 - rank
    return [k for k, _ in sorted(score.items(), key=lambda x: -x[1])]


def build_tags(c, extra=None):
    tags, total = [], 0
    for t in list(c.get("tags", [])) + list(extra or []) + niche(c):
        t = t.strip().lower()
        if not t or t in tags or any(b in t for b in BLOCK) or len(t) > 60:
            continue
        cost = len(t) + (2 if " " in t else 0) + 1  # YouTube menghitung kutip untuk tag berspasi
        if total + cost > MAX_TAGS:
            continue
        tags.append(t); total += cost
    return tags


def recent_videos(c, n=3):
    """Video terkait: seri yang sama dulu, lalu yang terbaru menurut tanggal tayang."""
    pr = profile(c)
    root = os.path.join(os.path.dirname(__file__), "..")
    out = []
    for f in glob.glob(os.path.join(root, pr["uploaded_dir"], "*.txt")):
        vid = os.path.basename(f)[:-4]
        cf = os.path.join(root, pr["content_dir"], vid + ".json")
        rec = open(f).read().split()
        if vid == c["id"] or not os.path.exists(cf) or not rec or not rec[0].startswith("http"):
            continue
        o = json.load(open(cf))
        if o.get("privat"):  # video disembunyikan dari publik: jangan ditautkan
            continue
        same = bool(c.get("series")) and o.get("series") == c.get("series")
        out.append((same, rec[1] if len(rec) > 1 else "", vid, re.sub(r"\s*#\w+", "", o["title"]).strip(), rec[0]))
    return [(t, u) for *_, t, u in sorted(out, reverse=True)[:n]]


def with_answers(c):
    """Deskripsi dengan tanya jawab singkat (field "tanya": [[pertanyaan, jawaban], ...]) setelah paragraf pertama.
    Untuk mesin pencari dan mesin jawaban AI: pertanyaan seperti yang diketik orang, jawaban langsung dengan dalilnya."""
    d = c.get("description", "").rstrip()
    if not c.get("tanya") or "Tanya jawab singkat:" in d:
        return d
    first, _, rest = d.partition("\n\n")
    qa = "Tanya jawab singkat:\n" + "\n\n".join(f"{q}\n{a}" for q, a in c["tanya"])
    return "\n\n".join(x for x in (first, qa, rest) if x)


def build_description(c, playlist_id=None):
    d = with_answers(c)
    lines = d.split("\n")
    # pastikan baris hashtag ada #shorts
    for i in range(len(lines) - 1, -1, -1):
        if lines[i].strip().startswith("#"):
            if "#shorts" not in lines[i].lower():
                lines[i] = lines[i].rstrip() + " #shorts"
            break
    else:
        lines.append(profile(c)["hashtags"])
    tags_line = lines.pop(i) if lines and lines[i].strip().startswith("#") else ""
    body = "\n".join(lines).rstrip()
    extra = []
    pr = profile(c)
    rv = recent_videos(c)
    if rv:
        extra.append("▶️ Tonton juga:\n" + "\n".join(f"• {t}: {u}" for t, u in rv))
    if playlist_id:
        extra.append(f"📺 {pr['playlist_label']}: https://www.youtube.com/playlist?list={playlist_id}")
    extra.append(f"🔔 Subscribe biar nggak ketinggalan: https://www.youtube.com/channel/{pr['channel_id']}?sub_confirmation=1")
    out = body + "\n\n" + "\n\n".join(extra) + ("\n\n" + tags_line if tags_line else "")
    return out[:4900]


PLAYLISTS = {
    "Kisah Para Nabi": "Kisah para nabi dari Al-Qur'an dan hadis, singkat dan lengkap dengan rujukan ayatnya.",
    "Keluarga Sakinah": "Adab suami istri, orang tua, dan anak menurut Al-Qur'an dan hadis, lengkap dengan nomor hadisnya.",
    "Doa Harian": "Doa sehari-hari dari Al-Qur'an, Rasulullah \ufdfa, dan para sahabat, dengan bacaan, arti, dan rujukannya.",
    "Sunnah Harian": "Sunnah Rasulullah \ufdfa yang mudah diamalkan setiap hari, lengkap dengan nomor hadisnya.",
    "Gaya Hidup Nabi": "Kebiasaan Rasulullah \ufdfa sehari-hari menurut hadis, lengkap dengan rujukannya.",
    "Ilmu di Zaman Nabi": "Ilmu dan teknologi di zaman para nabi, dari Al-Qur'an dan sejarah.",
}


def playlist_description(c, name):
    if c.get("channel") == "kokoh" and c.get("format") == "long":
        if name == "Misteri Sains":
            return "Dari fisika kuantum hingga perjalanan waktu, Kokoh Klepon menjelaskan sains lewat eksperimen dan ilustrasi sederhana."
        if name == "Misteri Alam":
            return "Telusuri fenomena alam Indonesia bersama Kokoh Klepon, dari arus balik Pantai Selatan hingga gunung api di dasar Laut Sulawesi."
    if c.get("channel") == "drack":
        return PLAYLISTS.get(name, "Kisah dan ilmu Islam singkat dengan rujukan Al-Qur'an dan hadis.") + " Video baru setiap hari pukul 17.40 WIB."
    return "Kumpulan fakta seram dan misteri nyata. Video baru setiap hari jam 21.00 WIB."


def find_playlist(youtube, name="Fakta Seram"):
    try:
        for p in youtube.playlists().list(part="snippet", mine=True, maxResults=50).execute().get("items", []):
            if p["snippet"]["title"] == name:
                return p["id"]
    except Exception:
        pass
    return None


def enrich(c, youtube=None):
    """Kembalikan (description, tags) yang sudah diperkuat."""
    pl = find_playlist(youtube, c.get("playlist") or "Fakta Seram") if youtube else None
    return build_description(c, pl), build_tags(c, research(c))


if __name__ == "__main__" and len(sys.argv) >= 4 and sys.argv[1] == "update":
    from googleapiclient.discovery import build
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    tok = sys.argv[sys.argv.index("--token") + 1] if "--token" in sys.argv else os.path.join(os.path.dirname(__file__), "token.json")
    cr = Credentials.from_authorized_user_file(tok); cr.refresh(Request())
    yt = build("youtube", "v3", credentials=cr)
    vid, c = sys.argv[2], json.load(open(sys.argv[3]))
    desc, tags = enrich(c, yt)
    v = yt.videos().list(part="snippet", id=vid).execute()["items"][0]
    sn = v["snippet"]; sn["description"] = desc; sn["tags"] = tags
    yt.videos().update(part="snippet", body={"id": vid, "snippet": {k: sn[k] for k in
        ("title", "description", "tags", "categoryId", "defaultLanguage", "defaultAudioLanguage") if k in sn}}).execute()
    print(f"{vid}: {len(tags)} tag ({len(','.join(tags))} karakter), deskripsi {len(desc)} karakter")
elif __name__ == "__main__" and len(sys.argv) >= 3 and sys.argv[1] == "preview":
    c = json.load(open(sys.argv[2])); d, t = enrich(c)
    print(d); print("\nTAGS", len(",".join(t)), t)
