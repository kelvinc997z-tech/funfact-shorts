# Panduan Produksi Harian: Fun Fact Shorts (Kokoh Klepon)

Target: **2 Short per hari**, Bahasa Indonesia, 30–45 detik, topik campuran (sains, hewan, tubuh manusia, sejarah, luar angkasa, makanan).
Upload: video 1 ±12.00 WIB, video 2 ±19.00 WIB (jam ramai penonton Indonesia).

## 1. Riset topik
- Pilih fakta yang **mengejutkan tapi BENAR**. Wajib dicek dari minimal 2 sumber tepercaya (jurnal, NASA, NatGeo, Smithsonian, BBC, universitas, museum).
- Hindari mitos populer yang ternyata salah (contoh: "manusia cuma pakai 10% otak", "Tembok Besar terlihat dari luar angkasa").
- Utamakan topik yang sedang banyak dicari (cek tren: momen hari ini, berita sains terbaru, hari peringatan).
- Jangan ulangi topik yang sudah ada di `content/` (cek nama file).
- Aman untuk semua umur: tanpa kekerasan, kesehatan menakutkan, atau klaim medis.

## 2. Struktur naskah (± 450–550 karakter total di semua `say`, hemat kuota ElevenLabs)
| Segmen | Isi | Durasi |
|---|---|---|
| 0 HOOK | Klaim paling mengejutkan, langsung tanpa basa-basi ("Hewan ini punya 3 jantung!") | 2–3 dtk |
| 1 REVEAL | Jawaban/subjek ("Namanya gurita.") | 1–2 dtk |
| 2–5 FAKTA | 3–4 fakta pendek, makin lama makin mengejutkan; tiap kalimat ≤ 15 kata | 5–7 dtk/fakta |
| 6 CTA | Pertanyaan untuk komentar + ajakan follow | 3 dtk |
- Set `teaser` di segmen 2 atau 3 ("Fakta terakhir paling gila 🤯") → *open loop* agar penonton bertahan.
- `say` = teks yang diucapkan (angka boleh ditulis angka; ElevenLabs bisa membacanya).
- `show` = versi ringkas; kata HURUF BESAR jadi kata kunci berwarna di subtitle.
- Akhir video harus nyambung ke awal (loop) supaya penonton menonton ulang.

## 3. SEO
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
