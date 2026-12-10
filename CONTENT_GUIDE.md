# Panduan Produksi Harian: Fakta Seram Shorts (Kokoh Klepon)

Target: **1 Short per hari**, format **FAKTA SERAM / MISTERI NYATA** (horor berbasis fakta), Bahasa Indonesia, 30–45 detik.
Tayang otomatis **23.00 WIB** (GitHub Actions `.github/workflows/daily-upload.yml`, ambil konten hari ini atau antrean terlama yang belum diupload).
Wajib `"style": "horror"` + field `thumbnail` {top, big, emoji}. Contoh lengkap: `content/2026-12-10-bloop.json`. Spesifikasi editing: `docs/HORROR_EDIT_SPEC.md`.

**Aturan horor aman monetisasi:** fakta nyata dengan ≥2 sumber tepercaya; tanpa gore/kekerasan/korban nyata yang dieksploitasi; legenda disebut sebagai legenda lalu diluruskan dengan sains; emoji terlarang: 🩸 🔪 🪓 🔫 💉 🧟 ⚰️.
**Per segmen** tambahkan `visual` (arahan) dan `sfx` (kata kunci yang dikenali: boom/hit/crack, heartbeat, whisper, static/buzz, creak/scrape, sonar/ping/beep, tick/typewriter, drip/bubbling, rising, silence). Tepat SATU segmen berisi `silence` (jeda hening + lampu padam) tepat sebelum fakta paling ngeri → otomatis riser + scare boom.

## 0. FORMAT STANDAR: duo kartun Dr. Waru & Ucup (wajib)
Setiap video = horor fakta + **dialog dua tokoh kartun orisinal** (gaya sci-fi sitcom toon: garis bergetar, warna flat).
- **Ucup** (`"speaker": "b"`): penakut, bertanya, panik, gagap ("Me, me-merah?!"), membuka video (hook) dan menutup (CTA).
- **Dr. Waru** (`"speaker": "a"`): ilmuwan kalem, datar, menjawab dengan fakta pendek. Lelucon datang dari kontras reaksi mereka.
- Salin blok `"cast"` PERSIS dari `content/2026-12-10-danau-natron.json` (nama, warna, setelan suara).
- 8 segmen: 0 Ucup hook → 1 Waru reveal → 2 Ucup panik bertanya → 3–4 Waru fakta → 5 Ucup takut bertanya (sfx `silence`, react `scared`) → 6 Waru fakta paling ngeri (react `scream`) → 7 Ucup CTA (atau 6 Waru twist + 7 Ucup CTA).
- `react` opsional per segmen: `panic` (Ucup gemetar + kamera mendekat), `scared` (keduanya tegang), `scream` (dipakai di segmen setelah jeda hening).
- Gagap ditulis per suku kata dengan koma ("Ze, zombie?!"), jangan pakai tanda hubung berulang. Nama ilmiah ditulis sesuai bunyi di `say`, ejaan asli di `show`.
- Jangan meniru karakter, nama, atau gaya bicara acara kartun mana pun.

### Layar animasi per segmen (wajib, bukan ikon)
Setiap segmen WAJIB punya `"scene"`: adegan kartun animasi di monitor Dr. Waru yang **memperagakan isi kalimat itu** (bukan sekadar ikon).
```json
"scene": {"bg": "lake", "tint": "#b8323f", "fx": "steam", "cam": "zoomin",
  "items": [{"k": "thermometer", "x": 0.55, "y": 0.82, "anim": "fill", "value": 0.85, "label": "60°C", "on": "suhu"}]}
```
- `bg`: lake, ocean, deep, jungle, desert, space, cave, lab, sky, night, snow, city. `tint` = warna air/tanah/langit utama (opsional).
- `items[].k`: flamingo, bird, fish, anglerfish, whale, octopus, jellyfish, ant, fungus, mushroom, bat, frog, snake, spider, volcano, tree, palm, leaf, rock, crystal, cloud, sun, moon, planet, blackhole, star, comet, iceberg, wave, thermometer, gauge, bacteria, virus, atom, dna, beaker, magnifier, pyramid, mummy, ghost, submarine, ship, rocket, satellite, plane, house, globe, pin, clock, eye, soundwave, hazard, nest, egg, bone, question, exclaim, arrow, text, emoji.
  - `text` memakai `label` sebagai tulisan (≤ 14 huruf); `emoji` memakai `label` sebagai emoji (hanya kalau tidak ada benda yang cocok).
- `x` 0–1 (kiri→kanan), `y` 0–1 = posisi ALAS benda (0.85–0.95 = di tanah), `s` skala (0.5–1.6), `flip` hadap kiri, `color` warna, `label` papan nama kecil di bawah benda, `value` 0–1 (termometer/gauge/fungus), `stone: true` = jadi batu/fosil/abu-abu, `n` = jumlah salinan berjajar (≤ 6).
- `anim`: walk, swim, fly, bob, grow, pulse, shake, spin, fall, rise, sink, climb, fill.
- `on`: potongan kata di `say` → benda muncul TEPAT saat kata itu diucapkan (paling bagus). Atau `at` 0–1 = muncul pada bagian segmen.
- `fx`: bubbles, steam, spores, rain, snow, stars, dust, sparkle, embers, glow. `cam`: zoomin | pan.
- 2–4 benda per adegan; benda utama besar di tengah. Komposisi bisa digabung (mis. `fungus` di kepala `ant`, lihat `content/2026-12-11-semut-zombie.json`).
- Benda tak dikenal → tampil sebagai emoji `label`; hindari.

### Gambar AI di layar (standar)
Setiap segmen boleh (dan sebaiknya) punya `"image"`: deskripsi adegan dalam **bahasa Inggris** untuk gambar AI gratis (SDXL-Turbo, dibuat otomatis oleh `scripts/gen_images.py`; gaya kartun 3D sinematik ditambahkan otomatis). Gambar tampil di monitor dengan gerak kamera pelan; `scene` tetap dipakai untuk label/teks/angka di atasnya (pakai item `text`, `thermometer`, `gauge`, `pin`, `arrow`; hilangkan benda kartun yang sudah ada di gambar).
- Satu subjek jelas + lokasi + cahaya, mis. "a small bird preserved as a chalky white statue on white salt crust, dramatic side light, close-up".
- JANGAN: wajah/orang nyata, tulisan di gambar, darah/gore/mayat (kata `blood`, `gore`, `corpse`, `dead body`, `skeleton`, `wound` otomatis ditolak; pakai "crimson" bukan "blood red").
- Konsep yang terlalu rumit (mis. jamur tumbuh dari kepala semut) sering gagal digambar AI: untuk segmen seperti itu JANGAN isi `image`, pakai `scene` kartun lengkap (lihat segmen 6 `content/2026-12-11-semut-zombie.json`).
- Kalau pembuatan gambar gagal, segmen otomatis kembali ke adegan kartun `scene`, jadi `scene` tetap wajib lengkap (bg + items).

### Jenis konten: FAKTA SERAM dan KISAH HOROR (selang-seling)
- **Fakta seram**: fenomena/makhluk/tempat nyata, seperti contoh.
- **Kisah horor**: kisah NYATA terdokumentasi yang menyeramkan atau misterius (mis. insiden, hilangnya kapal/orang, tempat terbengkalai, eksperimen ganjil) dengan sumber tepercaya; atau legenda/cerita rakyat yang JELAS disebut legenda ("katanya", "menurut legenda") dan diakhiri penjelasan ilmiah/fakta yang diketahui. Tanpa gore, tanpa menyebut korban secara merendahkan, tanpa menuduh orang nyata. Hook boleh "KISAH NYATA ..." ; label segmen boleh "Kronologi", "Kejadian", "Misteri", "Penjelasan". Dr. Waru tetap pencerita kalem, Ucup tetap penakut.

### SEO otomatis saat upload (scripts/seo.py)
Uploader otomatis menambah tag dari riset kata kunci (hanya frasa yang semua kata pentingnya ada di naskah), tag niche channel, tautan "Tonton juga", playlist, link subscribe, dan #shorts. Jangan menaruh nama film/serial/game/merek di tags (dianggap menyesatkan).

## 1. Riset topik
- Pilih fakta yang **mengejutkan tapi BENAR**. Wajib dicek dari minimal 2 sumber tepercaya (jurnal, NASA, NatGeo, Smithsonian, BBC, universitas, museum).
- Hindari mitos populer yang ternyata salah (contoh: "manusia cuma pakai 10% otak", "Tembok Besar terlihat dari luar angkasa").
- Utamakan topik yang sedang banyak dicari (cek tren: momen hari ini, berita sains terbaru, hari peringatan).
- Jangan ulangi topik yang sudah ada di `content/` (cek nama file).
- Aman untuk semua umur: tanpa kekerasan, kesehatan menakutkan, atau klaim medis.

## 2. Struktur naskah (± 450–550 karakter total di semua `say`, hemat kuota ElevenLabs)
| Segmen | Isi | Durasi |
|---|---|---|
| (lihat format duo di atas) | | |
| 0 HOOK | Klaim paling mengejutkan, langsung tanpa basa-basi ("Hewan ini punya 3 jantung!") | 2–3 dtk |
| 1 REVEAL | Jawaban/subjek ("Namanya gurita.") | 1–2 dtk |
| 2–5 FAKTA | 3–4 fakta pendek, makin lama makin mengejutkan; tiap kalimat ≤ 15 kata | 5–7 dtk/fakta |
| 6 CTA | Pertanyaan untuk komentar + ajakan follow | 3 dtk |
- Set `teaser` di segmen 2 atau 3 ("Fakta terakhir paling gila 🤯") → *open loop* agar penonton bertahan.
- `say` = teks yang diucapkan (angka boleh ditulis angka; ElevenLabs bisa membacanya).
- `show` = versi ringkas; kata HURUF BESAR jadi kata kunci berwarna di subtitle.
- Akhir video harus nyambung ke awal (loop) supaya penonton menonton ulang.

## 3. SEO
- **Riset kata kunci dulu (wajib):** `python3 scripts/keywords.py "<subjek>" "<sinonim>"` → ambil 1 frasa skor tertinggi untuk awal judul, frasa lain untuk kalimat pertama deskripsi & tags. Buang frasa yang tidak relevan/menyesatkan.
- Kata kunci utama di **awal judul** (contoh: "Danau Paling Mematikan di Dunia, ..."), bukan di akhir.
- **3 hashtag pertama** di deskripsi tampil di atas judul: urutkan #faktaseram #misteri #<subjek>.
- `comment`: komentar pertama berupa pertanyaan yang memancing jawaban (otomatis diposting; pin manual di YouTube Studio bila sempat).
- `en`: {title, description} bahasa Inggris → terjemahan otomatis untuk penonton luar negeri.
- Upload otomatis juga: subtitle Indonesia (dari timing suara), bahasa video = Indonesia, masuk playlist "Fakta Seram".
- **Judul** (≤ 70 karakter, idealnya ≤ 60): kata kunci + rasa penasaran + 1 emoji + `#shorts`.
  Rumus: `[Klaim mengejutkan]! [emoji] #shorts #faktaunik` atau `Kenapa [X]? Ternyata... [emoji] #shorts`.
- **Deskripsi**: 2 baris pertama berisi kata kunci utama (fakta unik, tahukah kamu, fakta menarik, + subjek), lalu ringkasan 1 kalimat, lalu **Sumber** (URL), lalu 3–5 hashtag.
- **Tags** (8–15): fakta unik, fakta menarik, tahukah kamu, fun fact indonesia, pengetahuan umum, + subjek spesifik (gurita, fakta hewan, dll), + variasi bahasa Inggris (fun facts, did you know).
- **Hashtag**: #shorts #faktaunik #faktamenarik #tahukahkamu + 1 subjek.
- Pin komentar pertanyaan (manual / nanti otomatis).

## 4. Format file `content/YYYY-MM-DD-<slug>.json`
Lihat contoh `content/2026-12-09-gurita.json`. Field: id, title, description, tags, theme {bg1,bg2,accent,hl}, hook (≤ 26 karakter, HURUF BESAR), teaser {text, segment}, segments [{say, show, emoji, label}], opsional publish_at (ISO 8601 +07:00).
Variasikan `theme` (warna) per topik agar channel tidak monoton.

## 5. Produksi
```bash
scripts/produce.sh content/<id>.json            # buat + upload
scripts/produce.sh content/<id>.json --no-upload # buat saja
```
Setelah render, cek 3–4 frame (`npx remotion still ... --frame=N`) bahwa teks tidak terpotong.
