# Panduan Produksi Harian: Fakta Seram Shorts (Kokoh Klepon)

## Standar animasi 3D untuk Drack Bercerita dan Kokoh Klepon

Mulai 31 Desember 2026, gunakan animasi 3D untuk produksi baru kedua kanal, termasuk Shorts dan video reguler. Pertahankan video yang telah terjadwal atau lolos pemeriksaan. Drack News memiliki alur Studio sendiri.

Acuan visual Drack Bercerita adalah episode *Tahun Baru Menurut Islam, Kenapa Telepon Ibu?* (`drack-074-tahun-baru-menurut-islam`). Lihat [model, kamera, komposisi, dan audio episode](https://github.com/kelvinc997z-tech/funfact-shorts/tree/a07736a6234eb60967dca2b4af9231f85829a294/scripts/tahun_baru). Animasi 3D episode ini memakai `world.py` dan `compose.py`. Untuk Kokoh Klepon, lihat pula [Multiverse](https://youtube.com/shorts/4EGtyH8wjKI).

### Cara menyusun adegan

1. Petakan setiap bagian narasi ke objek, gerakan, sudut kamera, dan perubahan cahaya yang menjelaskan isi kalimat. Pilih lokasi dan objek khusus topik. Pada episode tahun baru, kamera mendekati jam saat narator menagih janji, halaman kalender berbalik saat sistem penanggalan berganti, dan layar ponsel menyala saat panggilan tersambung.
2. Bangun objek bervolume, latar depan, tengah, dan belakang. Gunakan perspektif, material, bayangan kontak, pantulan dan pencahayaan sesuai ruang. Gerakkan kamera melintasi ruang, kombinasikan pandangan luas dengan detail dekat dan gerak objek yang memiliki sebab. Zoom pada gambar diam saja belum memenuhi standar ini.
3. Mulai dengan gerakan yang menarik perhatian. Selaraskan lintasan kamera, jeda, animasi objek, efek suara dan takarir dengan waktu kata narator. Beri penonton waktu untuk membaca kutipan, sumber, dan angka. Gunakan 1080 × 1920 untuk Shorts dan 1920 × 1080 untuk reguler, 30 fps. Buat sampul khusus dari adegan yang mewakili topik.
4. **Drack Bercerita** memakai nuansa sinematik hangat dan gerak kamera yang lembut. Pertahankan narator kanal, takarir Indonesia, rujukan yang diperiksa dan judul sampul satu warna. Ikuti aturan visual di `branding/drack-bercerita/CHANNEL.md`. Jangan gambarkan nabi atau malaikat, termasuk siluet. Gunakan benda, ruang dan cahaya untuk bercerita.
5. **Kokoh Klepon** mengikuti suasana cerita. Untuk sains, gerakkan kamera di antara model dan tunjukkan perubahan skala. Untuk misteri, manfaatkan kedalaman lorong, perubahan cahaya, kabut dan bayangan. Bedakan ilustrasi dari bukti, serta teori dari fakta. Pertahankan identitas Kokoh dan suara Vik dari ElevenLabs pada video reguler.
6. Periksa hasil MP4 pada awal, pergantian adegan dan akhir. Pastikan narasi, pembuka uji bila berlaku, pergerakan kamera, audio, keterbacaan teks, dan sampul sesuai episode. Catat ID render yang lolos pemeriksaan. Gunakan hanya master tersebut untuk unggah. Jika render 3D gagal, perbaiki atau laporkan kendalanya sebelum publikasi.

Alur harian lama masih dapat memproses antrean yang ada. Untuk produksi baru, siapkan master 3D terlebih dahulu. Pengaturan `style: film` dan gambar dengan efek kedalaman saja tidak menghasilkan animasi 3D penuh. Ikuti slot, persetujuan tayang, dan aturan uji pembuka yang berlaku.

Target: **1 Short per hari**, format **FAKTA SERAM / MISTERI NYATA** (horor berbasis fakta), Bahasa Indonesia, 35–75 detik (batas atas 1 menit 15 detik; kisah bernama boleh panjang, fakta ringan tetap 35–50 detik).
Tayang otomatis **21.00 WIB** (GitHub Actions `.github/workflows/daily-upload.yml`, ambil konten hari ini atau antrean terlama yang belum diupload).
Wajib `"style": "film"` + field `thumbnail` {top, big, emoji}. Contoh lengkap: `content/2026-12-11-kuntilanak-film.json`.

**Aturan horor aman monetisasi:** fakta nyata dengan ≥2 sumber tepercaya; tanpa gore/kekerasan/korban nyata yang dieksploitasi; legenda disebut sebagai legenda lalu diluruskan dengan sains; emoji terlarang: 🩸 🔪 🪓 🔫 💉 🧟 ⚰️.
**Per segmen** tambahkan `visual` (arahan) dan `sfx` (kata kunci yang dikenali: boom/hit/crack, heartbeat, whisper, static/buzz, creak/scrape, sonar/ping/beep, tick/typewriter, drip/bubbling, rising, silence). Tepat SATU segmen berisi `silence` (jeda hening + lampu padam) tepat sebelum fakta paling ngeri → otomatis riser + scare boom.

## 0. FORMAT STANDAR: FILM STORYTELLING (wajib, sejak 2026-12-11)
Setiap video = **film pendek horor penuh layar dengan satu narator**: adegan sinematik AI berganti-ganti dengan gerak kamera pelan, kartu judul, kartu lokasi terketik, letterbox, grain, subtitle di bawah. Format duo kartun Dr. Waru & Ucup **tidak dipakai lagi** (`style: "horror"` hanya untuk arsip). Contoh lengkap: `content/2026-12-11-kuntilanak-film.json`.
- `"style": "film"`, `"kind": "fakta"` atau `"kisah"`, `"series"` (judul seri di kartu judul: "Fakta Seram" atau "Kisah Horor Klasik Indonesia" / "Kisah Nyata"), `"hook"` (≤ 28 karakter HURUF BESAR, tampil di kartu judul).
- Salin blok `"cast"` PERSIS dari contoh (satu narator `"n"`, suara berat dan pelan). Semua segmen `"speaker": "n"`.
- **Naskah ±600–760 karakter total (target ±1 menit)** di semua `say` (narator pelan: ±450 karakter = 40 detik, ±750 karakter = 1 menit 15 detik; jangan lewat 760). Tiap `say` ≤ 15 kata, kalimat pendek, pakai "..." untuk jeda dramatis.
- **Aturan retensi (wajib):**
  - **Detik pertama langsung mengejutkan**: segmen 0 ≤ 8 kata, langsung klaim/pertanyaan paling seram ("Kota ini... dinamai dari hantu."). Tanpa salam, tanpa "tahukah kamu", tanpa pengantar.
  - **Durasi 35–75 detik** (total `say` 450–760 karakter). Panjang hanya kalau tiap kalimat tetap membawa informasi baru; kalau mulai berputar, potong. Retensi lebih penting dari durasi.
  - **Ending nyambung ke awal (loop)**: kalimat terakhir sebelum "Follow!" menggantung dan mengarah balik ke kalimat pembuka, supaya penonton otomatis menonton ulang. Contoh: pembuka "Kota ini dinamai dari hantu." → penutup "...dan sejak malam itu, kota ini punya nama.". 
  - Setiap 2–3 kalimat ada informasi baru atau naik ketegangan; jangan ada kalimat pengisi.
- 8 segmen bercerita:
  - fakta: 0 hook pertanyaan/pernyataan mengejutkan → 1 reveal subjek + tempat → 2–4 fakta naik bertahap → 5 kalimat tegang pendek (sfx `silence`) → 6 fakta paling ngeri → 7 penutup + "Follow!".
  - kisah: 0 hook → 1 pembuka (tempat & tahun) → 2–4 kronologi → 5 momen sunyi (sfx `silence`) → 6 puncak/temuan paling ngeri → 7 apa yang diketahui sekarang + "Follow!".
- Per segmen: `say`, `show` (= say, nama asing dengan ejaan asli), `label` (""), `sfx`, dan **`shots`**: 1–2 deskripsi adegan bahasa Inggris (total 12–15 shot per video; 1 shot untuk segmen pendek). Shot dibagi rata sepanjang segmen dan berganti dengan fade.
- `caption` opsional per segmen = kartu lokasi terketik di kiri atas, mis. "SUNGAI KAPUAS · 1771", "PALUNG MARIANA · 10.994 M" (≤ 26 karakter, pakai 2–3 kali per video, termasuk segmen 1).
- `atmos` = partikel bergerak di atas gambar: `dust` (default, gua/ruang tertutup), `snow` (salju/kutub), `embers` (api/kawah), `rain` (badai/laut), `spores` (hutan/jamur), `none`. Kabut mengalir selalu aktif.
- Setiap gambar otomatis diberi peta kedalaman (`scripts/gen_depth.py`) sehingga bergerak 2.5D (parallax). Shot dengan subjek dekat yang jelas di depan latar jauh memberi efek 3D paling kuat.
- `teaser` {text, segment: 3}, `theme` {bg1, bg2, accent, hl} warna gelap (bg2 = tint warna adegan, hl = warna kata aktif subtitle), `thumbnail`, `comment`, `en`, `sources`.

### Menulis `shots` (gambar AI gratis, SDXL-Turbo, potret 576×1024)
Dibuat otomatis oleh `scripts/gen_images.py`; gaya "cinematic horror film still, stylized 3d animated feature film, moody lighting, fog, cold grade" ditambahkan otomatis.
- Satu subjek jelas + lokasi + cahaya + sudut kamera, mis. "aerial view of a wide misty jungle river at night in Borneo, a lone wooden boat, moonlight".
- Variasikan sudut: aerial / wide / close-up / dari belakang / siluet. Sosok hantu atau manusia: dari jauh, dari belakang, atau siluet — tanpa wajah jelas.
- Sebutkan detail lokal agar akurat (mis. "traditional Malay wooden boat", bukan sekadar "boat", supaya tidak jadi kapal layar Eropa).
- JANGAN: wajah/orang nyata, tulisan di gambar, darah/gore/mayat (kata `blood`, `gore`, `corpse`, `dead body`, `skeleton`, `wound` otomatis ditolak; pakai "crimson").
- Konsep terlalu rumit (mis. jamur tumbuh dari kepala semut) sering gagal: gambarkan sudut lain yang lebih sederhana (mis. close-up semut di daun dalam kabut).

### Jenis konten: FAKTA SERAM dan KISAH HOROR (selang-seling)
- **Fakta seram**: fenomena/makhluk/tempat nyata, diceritakan seperti dokumenter horor.
- **Kisah horor**: kisah NYATA terdokumentasi yang menyeramkan atau misterius (insiden, hilangnya kapal/orang, tempat terbengkalai, eksperimen ganjil) dengan sumber tepercaya; atau legenda/cerita rakyat yang JELAS disebut legenda ("konon", "menurut legenda") dan diakhiri fakta yang diketahui. Tanpa gore, tanpa merendahkan korban, tanpa menuduh orang nyata.

### Judul (SEO)
- Mulai dengan frasa yang benar-benar diketik orang (`python scripts/keywords.py "topik"`), baru sudut ceritanya. Contoh: "Hak Tetangga dalam Islam: Sebesar Apa?".
- Maksimal sekitar 55 karakter sebelum `#shorts`. Jangan menambah nama channel di judul (sudah tampil di bawah video).
- Kalimat pertama deskripsi mengulang topik itu dengan wajar. Isi `comment` dan `en` di setiap naskah.
- Drack: `playlist` mengikuti seri (Keluarga Sakinah, Doa Harian, Sunnah Harian, Kisah Para Nabi).
- Video yang sudah tayang: ubah naskahnya di repo, lalu jalankan workflow `seo-apply.yml` (pratinjau dulu, baru `apply`).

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
Lihat contoh `content/2026-12-11-kuntilanak-film.json` (bagian 0). Opsional publish_at (ISO 8601 +07:00).
Variasikan `theme` (warna) per topik agar channel tidak monoton.

## 5. Produksi
```bash
scripts/produce.sh content/<id>.json            # buat + upload
scripts/produce.sh content/<id>.json --no-upload # buat saja
```
Setelah render, cek 3–4 frame (`npx remotion still ... --frame=N`) bahwa teks tidak terpotong.

## Thumbnail video reguler Kokoh Klepon

Standar pilihan pemilik sejak 27 Desember 2026 untuk `content-kokoh-long/`. Shorts dan Drack tetap memakai gaya masing-masing.

- Gunakan satu gambar dokumenter sinematik memenuhi bidang 16:9. Tempatkan satu subjek besar di kanan dan sisakan ruang gelap alami di kiri. Hindari panel solid, label kategori, logo tambahan dan teks kecil.
- Tulis 2–5 kata dalam `thumbnail.big`. Pakai huruf kapital tebal dan padat, rata kiri, baris pertama putih dan baris kedua kuning terang. Pilih pertanyaan atau fakta yang dijawab video. Jaga sudut kanan bawah untuk label durasi.
- Siapkan JPG final 1280 × 720 di `site/thumbs/<id>.jpg`. Tinjau pada lebar 190 piksel. Pastikan subjek mudah dikenali, teks utuh dan ilustrasi akurat. Untuk revisi, ganti JPG final juga.
- `scripts/thumbnail.js` mengutamakan JPG final. Jika belum ada, template memakai gambar tanpa tulisan dari `thumbnail.image` atau gambar adegan pertama. Periksa komposisi sebelum unggah.

Contoh yang disetujui pemilik
- [Misteri Pantai Selatan: Nyi Roro Kidul dan Bahaya Arus Balik](site/thumbs/kokoh-long-001-pantai-selatan.jpg)
- [5 Fakta Fisika Kuantum yang Sulit Dipercaya tapi Nyata](site/thumbs/kokoh-long-002-fisika-kuantum.jpg)
- [Kawio Barat, Gunung Api Bawah Laut di Sulawesi Setinggi Semeru?](site/thumbs/kokoh-long-003-gunung-api-kawio-barat.jpg)
- [Mesin Waktu Einstein: Bisakah Kita Pergi ke Masa Depan?](site/thumbs/kokoh-long-004-mesin-waktu.jpg)
- [Jika Matahari Padam, Berapa Lama Sampai Bumi Gelap?](site/thumbs/kokoh-long-005-cahaya.jpg)

## Narator video reguler Kokoh Klepon

Gunakan Vik dari ElevenLabs (`DxHSoSfqjcPfPbzWJ8Va`) untuk semua video reguler 16:9 Kokoh Klepon. Jika render suara gagal, laporkan kendalanya sebelum penjadwalan atau publikasi.
