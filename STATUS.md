# STATUS: funfact-shorts

> Wajib dibaca di awal setiap sesi dan diperbarui sebelum sesi selesai (lihat `CLAUDE.md`).
> Sumber kebenaran tetap repo: `content/`, `content-drack/`, `uploaded/`, `uploaded-drack/`, dan riwayat GitHub Actions.
> Kalau isi file ini berbeda dari repo, ikuti repo lalu perbaiki file ini.

**Terakhir dikerjakan oleh:** akun A atau B belum dikonfirmasi pengguna, sesi Claude Duet (channel fakta-seram), Jumat 25 Desember 2026 sekitar 23.00 WIB, branch `claude/perbaiki-naskah-drack-januari-z0xe3m`.
Isi sesi itu: perbaikan 6 naskah Drack Januari (004g, 005, 007, 009, 011, 013) dan render ulangnya, lihat catatan "Perbaikan 6 naskah" di bagian 4. **Sudah dikerjakan di sini, jangan dikerjakan lagi** walau ada pesan lama yang memintanya.

Sesi sebelumnya: akun A atau B belum dikonfirmasi pengguna, sesi Claude Code, Jumat 25 Desember 2026 sekitar 08.45 WIB, branch `claude/drack-klip-stok`.
Isi sesi itu: render di muka 24 sampai 30 Des, 5 naskah keluarga Drack baru (053 sampai 057), Adam Part 5 ke akhir antrean, perbaikan naskah Kokoh, jadwal run Kokoh dimajukan, dan `src/Film.tsx` bisa menampilkan klip `.mp4`. **Digabung ke `main` 23 Des sekitar 19.15 WIB atas persetujuan pengguna.**
Setelah itu: 16 naskah Drack baru (058 sampai 073), disetujui, dijadwalkan, dan dirender di muka; artifact Drack disimpan 30 hari. Pengguna minta fokus ke Drack dulu.
Setelah itu (24 Des pagi, digabung ke `main` atas persetujuan pengguna): SEO 16 video Drack lama dirapikan (judul, tag, deskripsi, sumber hadis 036, 037, 043, 046) dan `seo-apply.yml` bisa memasukkan video ke playlist serinya (`playlist=true`) serta memproses video panjang.
SEO itu **sudah diterapkan ke YouTube** 24 Des sekitar 08.25 WIB (20 dari 20 judul publik cocok) dan playlist "Keluarga Sakinah" dibuat (042 sampai 050).
Hasil pemeriksaan gambar 24 Des (semua video Drack yang berkas rendernya masih ada, dan semua yang terjadwal):
- **036 (Hijrah, LjdUEPgh5m8) diprivatkan 24 Des 08.30 WIB** atas persetujuan pengguna: siluet manusia sekitar detik 26 dan 36, saat narasi menyebut Nabi ﷺ dan Abu Bakar. Versi perbaikan belum dibuat. Jangan dipublikkan lagi. Cara memprivatkan: `seo-apply.yml` dengan `privat=<id naskah>` dan `apply=true`.
- **051 (tayang 26 Des):** gelas mirip gelas anggur di adegan pertama diganti (prompt pembuka B di `scripts/experiment_hooks.json`, kalimatnya tetap), dirender ulang dengan suara lama (run 51483957816). Sudah diperiksa: tidak ada gelas, suara sama, dan `find_render.sh` untuk 26 Des mengambil hasil baru ini.
- **Sampul Drack satu warna (disetujui pengguna 24 Des):** `scripts/thumbnail.js` (Drack saja, Kokoh tetap), `site/thumbs/` 051 sampai 073, dan `site/covers/` untuk yang sudah tayang (gambar lama dipertahankan, hanya warna judul yang disamakan). YouTube membatasi sekitar 9 sampai 10 sampul per 24 jam per channel (429 `uploadRateLimitExceeded`). Baru 001 yang diterima 24 Des 08.38 WIB. Sisanya dicicil lewat `drack-covers.yml`: 24 Des sekitar 22.45 WIB (058, 004a, 004b, 004c, 004d, 025, 039, 042) dan 25 Des sekitar 23.15 WIB (043 sampai 050). 036 tidak dipasang (privat), 037 sudah satu warna.
- 025 (Nabi Nuh, publik) menampilkan kerumunan orang tanpa wajah saat narasi menyebut kaumnya, bukan nabi.
- **001 (Nabi Adam, publik, dgGy3dgMQQ0) kemungkinan besar menampilkan siluet lima orang berjalan** sekitar detik 43 sampai 49, setelah narasi "Dan Allah menerima tobatnya". Berkas rendernya sudah tidak ada; gambar dibuat ulang dari prompt aslinya dan memang berisi siluet. **Keputusan pengguna 24 Des: dibiarkan publik.** Jangan ditanyakan lagi.
- Video dengan `"privat": true` di naskahnya (002, 036) tidak lagi ditautkan di "Tonton juga" (`scripts/seo.py`). Deskripsi 001, 025, 037, 058 sudah diperbarui 24 Des. Sampul 049 memakai latar baru karena latar lamanya menampilkan gelas berkaki.
- Video film dibuka dengan frame hitam sekitar 0,5 detik (`src/Film.tsx`). Jangan diubah sebelum eksperimen pembuka selesai 5 Jan.
- Sampul khusus Shorts di YouTube baru untuk anggota YPP; tab Shorts tampaknya memakai potongan tengah video (043, 046, 047, 050 hitam).
- Syarat YPP penuh naik mulai 1 Feb 2027: 1.000 subscriber + 8.000 jam atau 20 juta views Shorts (support.google.com/youtube/answer/12843009).
Sesi sebelumnya: akun B, 19 Des 2026 sekitar 18.30 WIB (kunci upload, kunci ElevenLabs cadangan, `STATUS.md`, `CLAUDE.md`).

Data di bawah dicek per 23 Des 2026 sekitar 19.15 WIB.

---


**Video regular Kokoh pertama:** "Pantai Selatan" memakai komposisi baru `Dokumenter` (cuplikan NOAA, peta, grafik). Naskah di `content-kokoh-long/`, dirender dengan `drack-long.yml` `mode=render` id `kokoh-long-001-pantai-selatan`. **Disetujui pengguna 24 Des untuk tayang Sabtu 26 Des 10.00 WIB** di Kokoh, di luar slot Short 21.00 (Suanggi tetap tayang). Diunggah dari hasil render run 51619776892 (413,3 detik, sudah diperiksa) dengan `mode=jadwalkan`; catatannya di `uploaded/kokoh-long-001-pantai-selatan.txt`. Jalur `jadwalkan` sekarang menerima id `kokoh-long-*` (token Kokoh, `upload_long.py --channel` menolak token channel lain) dan menandai konten sintetis di YouTube kalau naskahnya `"ai_label": true`. Naskah yang masih uji coba diberi `"percobaan": true`: tampil di dasbor sebagai "Percobaan", tidak dihitung antrean, dan tidak bisa dijadwalkan. Permintaan pemilik untuk gaya ini: tulisan putih polos di latar rata (tanpa gradasi, bayangan, atau kata berwarna) dan ikon mata Kokoh yang bergerak (`src/Mata.tsx`) di pojok, kartu bab, penutup, dan sampul.

**Video regular Kokoh kedua: "5 Keanehan Fisika Kuantum yang Sudah Terbukti Nyata"** (`kokoh-long-002-fisika-kuantum`), diminta dan disetujui pengguna untuk tayang **Jumat 25 Des 2026 10.00 WIB** lewat `mode=jadwalkan`, di luar slot Short 21.00 (Pulau Kemaro tetap tayang). Pilihan pengguna: gambar dari cuplikan nyata beberapa sumber (NIST, NASA, Mixkit, foto Library of Congress) dan grafik buatan sendiri (`src/GrafikKuantum.tsx`), tanpa gambar AI; narator memakai suara **Vik** (`DxHSoSfqjcPfPbzWJ8Va`, Voice Library), bukan Senandika. Suara per naskah diatur di `cast.<nama>.voice.id` dan `nama`; `scripts/make_audio.py` menambahkannya ke "My Voices" kalau belum ada. Cari suara lain: `drack-long.yml` `mode=suara` dengan id = nama suara (hanya membaca). Render: run 51634096613 (469,3 detik, sudah diperiksa; run 51628984005 versi lama, jangan dipakai). **Terunggah dan terjadwal 25 Des 06.31 WIB: https://youtu.be/q1yiYyNtGj8** (sampul dan subtitle diterima, komentar pertama menyusul lewat `first-comment.yml`). **Atas permintaan pengguna ditayangkan lebih awal, 25 Des 06.33 WIB**, lewat `seo-apply.yml` `tayang=<id>` (mode baru: menayangkan video terjadwal sekarang juga).

**Video regular Kokoh ketiga: "Gunung Api Bawah Laut Kawio di Sulawesi, Setinggi Semeru"** (`kokoh-long-003-gunung-api-kawio-barat`), diminta pengguna 25 Des. **Disetujui pengguna 25 Des untuk tayang Minggu 27 Des 10.00 WIB**, sudah diunggah dan terjadwal di YouTube: https://youtu.be/ZNiw26LC9hw (render run 51694004738, jadwal run 51700134214). Komentar pertama menyusul otomatis setelah tayang. Cuplikan asli NOAA (INDEX-SATAL 2010, domain publik, diambil dari `archive.oceanexplorer.noaa.gov`), dua klip NOAA/PMEL 2006, dan grafik buatan sendiri (`src/GrafikLaut.tsx`), tanpa gambar AI, suara Vik. Naskah: `docs/naskah/kokoh-regular-003-gunung-api-kawio-barat.md`.

## 1. Aturan slot

| Channel | Workflow | Slot | Cara slot dianggap terisi |
|---|---|---|---|
| Kokoh Klepon, Fakta Seram | `daily-upload.yml` | 1 video/hari, tayang 21.00 WIB. Cron 08.12, 11.12, 14.12, 19.42 WIB (GitHub pernah menunda sampai sekitar 7 jam; video diunggah terjadwal dan tetap tayang 21.00) | Ada file `uploaded/*.txt` yang baris tanggalnya = hari ini (WIB). Naskah dipilih dari nama file `content/YYYY-MM-DD-*.json` untuk hari ini, kalau sudah terunggah dipilih naskah terlama yang belum terunggah. |
| Drack Bercerita | `drack-upload.yml` | **1 video/hari, tayang 17.40 WIB** (sejak commit `557209f`, 17 Des). Cron 08.27, 11.27, 14.27 (cadangan pagi sejak 24 Des), 16.00, 17.00, 18.00 WIB | Ada file `uploaded-drack/*.txt` yang baris tanggalnya = hari ini. Hanya naskah `"approved": true`. Urutan: kolom `antre` (kecil dulu), lalu nama file. |

Catatan:
- Brief lama menyebut Drack tayang 06.30 dan 17.40. Workflow saat ini **hanya 17.40** (naskah 047 ke atas sudah menulis 17.40). Deskripsi dan endcard naskah Drack masih menulis "setiap hari 06.30 & 17.40 WIB". Perlu keputusan pengguna (lihat masalah no. 5).
- Catatan upload berisi **tanggal tayang** (diambil dari `PublishAt`; tanggal upload kalau tayang langsung).

## 2. Kunci upload (dipasang 19 Des, branch `claude/jolly-pascal-obhzp8`)

- `concurrency` per channel dengan `cancel-in-progress: false`: run kedua menunggu, tidak memotong run yang sedang upload. Batasan GitHub: kalau sudah ada satu run yang menunggu, run menunggu yang lebih lama diganti oleh yang terbaru.
- Langkah "Pilih konten" sekarang membaca catatan upload terbaru dari `origin/main`, bukan dari checkout saat run dipicu. Sebelumnya run yang antre di belakang run lain memakai checkout lama dan bisa tidak melihat catatan upload dari run sebelumnya, lalu upload lagi. (Diuji lokal: dengan checkout sebelum catatan Drack-045, logika lama menghitung 0 video hari ini, logika baru melewati slot.)
- Langkah "Tandai sudah diupload" mencoba push catatan sampai 4 kali. Kalau tetap gagal, run ditandai error dengan pesan agar catatan diisi manual.
- Upload manual dengan `id` tetap bisa dipakai untuk susulan, tetapi dilewati kalau ID itu sudah tercatat terunggah.

## 2b. Kunci ElevenLabs cadangan (dipasang 19 Des, branch `claude/jolly-pascal-obhzp8`)

- Kalau sisa kuota kunci utama (`ELEVENLABS_API_KEY`) kurang dari kebutuhan naskah + 30 karakter, workflow mengecek secret `ELEVENLABS_API_KEY_2`. Kalau sisanya cukup, narasi dibuat dengan kunci cadangan. Kalau tidak, slot dilewati seperti sebelumnya.
- **Status: secret `ELEVENLABS_API_KEY_2` belum dipasang.** Sampai dipasang, perilaku workflow sama seperti sebelumnya.
- Suara yang dipakai: `eESTQeTcGUli0jYysKtx` (Senandika). Kalau itu suara dari Voice Library, suara itu harus ditambahkan dulu ke "My Voices" di akun ElevenLabs cadangan, kalau tidak pembuatan narasi gagal. Uji dulu dengan run manual `upload=false`.
- Kartu kuota di dasbor hanya membaca kunci utama.
- **Dasbor (disetujui pengguna, masuk `main` 24 Des):** detail naskah menampilkan sampul, playlist, dan komentar pertama (`thumb`, `playlist`, `comment` di `scripts.json`); sampul diambil otomatis dari `site/covers/` lalu `site/thumbs/`; tanggal bawaan tombol posting memakai `planned_at` atau slot kosong pertama (sebelumnya selalu slot terdekat, walau sudah terisi); kalender tidak lagi mengulang naskah Kokoh setelah tanggal terakhir; halaman Usulan diperbarui.

## 2c. Render di muka (23 Des)

- Render tanpa upload untuk tanggal tertentu: jalankan workflow dengan `id`, `upload=false`, dan `publish_date=YYYY-MM-DD`. Pembuka uji A/B hari itu ikut dipakai. Render tes tidak memakai kunci upload, jadi boleh beberapa sekaligus.
- Run harian mencari artifact dengan nama ID yang sama (`scripts/find_render.sh`). Kalau sidik jari naskah dan pembukanya persis sama (`scripts/render_key.py`), video itu langsung diunggah tanpa kredit ElevenLabs dan tanpa render ulang. Kalau tidak sama, alur biasa (render ulang).
- Mengubah `say`, `show`, `shots`, `hook`, `theme`, atau `thumbnail` membuat hasil render lama tidak dipakai. Judul, deskripsi, tag, `antre`, dan `approved` boleh diubah.
- Artifact disimpan 14 hari (Drack yang baru 30 hari).
- **Thumbnail:** `scripts/thumbnail.js` tidak lagi menggambar siluet untuk kisah nabi (aturan channel), dan judul panjang otomatis dikecilkan supaya tidak terpotong. Thumbnail terbaru video terjadwal ada di `site/thumbs/`; saat memakai hasil render lama, `produce.sh --upload-only` mengganti thumbnail bawaan dengan yang di folder itu selama sidik jari naskahnya sama (`site/thumbs/kunci.json`).
- Cover buatan khusus untuk Shorts yang sudah tayang ada di `site/covers/` dan dipasang lewat workflow `drack-covers.yml`. Enam yang gagal 21 Des (039, 042 sampai 046) sudah diterima YouTube 23 Des sekitar 21.45 WIB.
- **Video tanpa gambar:** sebagian runner GitHub tidak punya bf16 bawaan, jadi gambar AI tidak selesai dalam 25 menit dan video tetap diunggah dengan layar hitam. Sejak 23 Des `gen_images.py` memakai fp32 di prosesor seperti itu, gambar dibuat sebelum narasi, dan `produce.sh` berhenti (tidak render, tidak unggah) kalau ada gambar yang kurang.
- Prompt gambar Drack: hindari meja makan (`dining table`, `glass`), hasilnya sering menampilkan gelas mirip gelas anggur.
- Dasbor: kalender Kokoh sekarang mengikuti tanggal di nama file (`scripts/build_dash_data.py`). Sebelumnya naskah yang terlewat (Alas Purwo) menggeser semua jadwal Kokoh satu hari.
- **SEO (disetujui pengguna, di `main` dan YouTube sejak 24 Des sekitar 07.50 WIB):** pencarian baru menyumbang 3,9% views Drack. Judul 051 sampai 073 diawali frasa pencarian dan tanpa nama channel; tag mengikuti seri; "Tonton juga" memakai seri yang sama; playlist baru Keluarga Sakinah, Doa Harian, dan Sunnah Harian dibuat otomatis saat unggah pertama. Video yang sudah tayang (047 sampai 050) dan teks channel Drack (`branding/drack-bercerita/channel.json`) sudah diterapkan lewat workflow `seo-apply.yml`. Natal (058) dan Tambora terunggah sebelum SEO masuk `main`, jadi disusulkan lewat workflow yang sama; jadwal tayangnya tetap.
- **SEO + AEO + GEO (disetujui pengguna 24 Des malam, diterapkan lewat `seo-apply.yml` ke 20 video publik dan teks channel):** field `tanya` di naskah (`[[pertanyaan, jawaban], ...]`) otomatis masuk deskripsi sebagai "Tanya jawab singkat" setelah paragraf pertama. Setiap jawaban hanya memakai dalil yang sudah ada di naskah. Naskah baru sebaiknya punya 1 sampai 3 tanya jawab, dan video regular harus punya "Daftar bab" (bab minimal 10 detik, mulai 0:00). `tanya` tidak mengubah sidik jari render. Judul Short tidak diubah karena uji pembuka berjalan sampai 5 Jan.
- **Komentar pertama:** YouTube menolak komentar (403) di video terjadwal karena masih privat. Sejak 24 Des dipasang setelah tayang oleh `first-comment.yml` (`scripts/first_comment.py`), untuk video 2 hari terakhir; video yang sudah dikomentari channel dilewati. API tidak bisa menyematkan komentar. Disetujui pengguna dan masuk `main` 24 Des.
- Klip Mixkit hanya boleh yang berlisensi "Stock Video Free" (yang "Restricted" dilarang untuk YouTube), dan Mixkit melarang unduhan massal otomatis.

## 3. Sudah terunggah

### Kokoh Klepon (`uploaded/`)

| Naskah | Tanggal tayang tercatat | Link |
|---|---|---|
| 2026-12-09-gurita | 2026-12-09 | https://youtube.com/shorts/O_Am1teeDUI |
| 2026-12-09-madu | 2026-12-09 | https://youtube.com/shorts/C0sbDeY8V6k |
| 2026-12-10-bloop | 2026-12-09 | https://youtube.com/shorts/VT_AQEMzb9o |
| 2026-12-10-danau-natron | 2026-12-10 | https://youtube.com/shorts/lEOASzg-o84 |
| 2026-12-11-fakta-pocong | 2026-12-10 | https://youtube.com/shorts/L3wrABcbmwo |
| 2026-12-11-semut-zombie | 2026-12-10 | https://youtube.com/shorts/IO3T3Vl9I1E |
| 2026-12-11-kuntilanak-film | 2026-12-11 | https://youtube.com/shorts/dOjN2c5OaRQ |
| 2026-12-12-kawah-darvaza | 2026-12-11 | https://youtube.com/shorts/txw9FP03aVU |
| 2026-12-12-kapal-hantu-ourang-medan | 2026-12-12 | https://youtube.com/shorts/UBzojP7QItg |
| 2026-12-13-hiu-greenland | 2026-12-13 | https://youtube.com/shorts/CB2esM4zfps |
| 2026-12-14-dyatlov-pass | 2026-12-14 | https://youtube.com/shorts/tSpU4OCnLXQ |
| 2026-12-15-gua-movile | 2026-12-15 | https://youtube.com/shorts/jlUZONantHQ |
| 2026-12-16-nyi-roro-kidul-kamar-308 | 2026-12-16 | https://youtube.com/shorts/_FhiAiXMuxY |
| 2026-12-17-gunung-padang | 2026-12-17 | https://youtube.com/shorts/1m9aX5YmF3w |
| 2026-12-18-lawang-sewu | 2026-12-19 | https://youtube.com/shorts/IWv3-zlK2ZI |
| 2026-12-19-pulau-onrust | 2026-12-19 | https://youtube.com/shorts/Dzp_ThKjwCE |
| 2026-12-21-sukhoi-gunung-salak | 2026-12-21 | https://youtube.com/shorts/fLNDo9ALV8k |
| 2026-12-22-orang-pendek-sumatra | 2026-12-22 | https://youtube.com/shorts/LDUxm_1tp8M |
| 2026-12-23-leak-bali | 2026-12-23 | https://youtube.com/shorts/8z9bJn9gxTk |
| 2026-12-24-tambora-1815 | 2026-12-24 | https://youtube.com/shorts/fQZEvE8P-3o |

Alas Purwo (slot 20 Des, 708 karakter) terlewat dan belum terunggah; ia baru terpilih kalau tidak ada naskah bertanggal hari itu.

### Drack Bercerita (`uploaded-drack/`)

| Naskah | Tanggal tayang tercatat | Link |
|---|---|---|
| drack-001-nabi-adam | 2026-12-15 | https://youtube.com/shorts/dgGy3dgMQQ0 |
| drack-002-nabi-nuh | 2026-12-15 | https://youtube.com/shorts/DJ3l2GY95G0 |
| drack-004a-adam-part-1 | 2026-12-15 | https://youtube.com/shorts/I3Oi6njuWX4 |
| drack-025-nabi-nuh-lengkap | 2026-12-15 | https://youtube.com/shorts/CeYg5e1FZWc |
| drack-long-001-perjalanan-nabi-muhammad | 2026-12-15 | https://youtu.be/YsXssaAUFvg |
| drack-004b-adam-part-2 | 2026-12-16 | https://youtube.com/shorts/v2Ao_os8-vM |
| drack-004c-adam-part-3 | 2026-12-16 | https://youtube.com/shorts/UBuYqQ4s3R8 |
| drack-004d-adam-part-4 | 2026-12-16 | https://youtube.com/shorts/ayOHe6P6Lgw |
| drack-036-hijrah-allah-bersama-kita | 2026-12-16 | https://youtube.com/shorts/LjdUEPgh5m8 |
| drack-037-wahyu-pertama-iqra | 2026-12-16 | https://youtube.com/shorts/OudKx6juw1w |
| drack-039-hujan-adab-larangan | 2026-12-16 | https://youtube.com/shorts/JmJt7KfOf-Q |
| drack-042-istri-1-suami-terbaik | 2026-12-17 | https://youtube.com/shorts/vLa4rEshYAI |
| drack-043-istri-2-romantis-aisyah | 2026-12-18 | https://youtube.com/shorts/d0Uz9uMVz44 |
| drack-044-istri-3-setia-khadijah | 2026-12-19 | https://youtube.com/shorts/HxGaGPI2H6o |
| drack-045-istri-4-cemburu-marah | 2026-12-19 | https://youtube.com/shorts/vrgKQC7NaSE |
| drack-046-istri-5-adil | 2026-12-20 | https://youtube.com/shorts/YNytbj5-eoA |
| drack-048-warisan-hak-ahli-waris | 2026-12-21 | https://youtube.com/shorts/XtskUedFyPE |
| drack-047-nafkah-keluarga | 2026-12-22 | https://youtube.com/shorts/x5Prt5f7xCA |
| drack-049-bantu-pekerjaan-rumah | 2026-12-22 | https://youtube.com/shorts/qCegJ_YIG_A |
| drack-050-kasih-sayang-anak | 2026-12-23 | https://youtube.com/shorts/1IYf0hXdflM |
| drack-058-natal-menurut-islam | 2026-12-24 | https://youtube.com/shorts/8o-vm5i2AGA |
| drack-long-002-harta-rasulullah | tayang 2026-12-17 00:00 WIB (video panjang, di luar slot 06:30/17:40) | https://youtu.be/VPZERl4YMJg |

## 4. Jadwal ke depan (per slot)

Kolom "Render" = hasil render sudah tersimpan sebagai artifact dan akan dipakai run harian (bagian 2c). Tanda ⚠ = narasi di atas 650 karakter.

### Kokoh Klepon, 21.00 WIB, 24 sampai 30 Des

| Tanggal | Naskah | Uji | Pembuka yang dipakai | Render |
|---|---|---|---|---|
| 24 Des | 2026-12-24-tambora-1815 | B | Bagaimana Tambora mengubah cuaca dunia? | terunggah, terjadwal 21.00 |
| 25 Des | 2026-12-25-pulau-kemaro | A | Konon, dua kekasih dimakamkan di pulau ini. | siap |
| 26 Des | 2026-12-26-suanggi-papua-maluku | B | Apa akibat dituduh suanggi? | siap |
| 27 Des | 2026-12-27-manene-toraja | A | Di sini, pakaian leluhur diganti kain baru. | siap |
| 28 Des | 2026-12-28-merapi-mbah-maridjan | B | Kenapa Mbah Maridjan tetap di Merapi? | siap |
| 29 Des | 2026-12-29-gunung-kemukus | A | Di bukit ini, sebuah ritual dilarang pemerintah. | siap |
| 30 Des | 2026-12-30-batu-menangis | B | Kenapa batu ini disebut menangis? | siap |

### Kokoh Klepon, 31 Des dan seterusnya (belum dirender)

| Tanggal | Naskah | Karakter | Catatan |
|---|---|---|---|
| 31 Des | 2026-12-31-kota-tua-batavia | 501 |  |
| 1 Jan | 2027-01-01-mercusuar-flannan | 740 ⚠ |  |
| 2 Jan | 2027-01-02-danau-karachay | 728 ⚠ |  |
| 3 Jan | 2027-01-03-mary-celeste | 708 ⚠ | Topik ganda (3 dan 16 Jan) |
| 4 Jan | 2027-01-04-centralia | 716 ⚠ |  |
| 5 Jan | 2027-01-05-koloni-roanoke | 757 ⚠ |  |
| 6 Jan | 2027-01-06-gua-kristal-naica | 687 ⚠ |  |
| 7 Jan | 2027-01-07-pripyat | 689 ⚠ |  |
| 8 Jan | 2027-01-08-danau-nyos | 659 ⚠ |  |
| 9 Jan | 2027-01-09-genderuwo | 568 |  |
| 10 Jan | 2027-01-10-jembatan-overtoun | 557 |  |
| 11 Jan | 2027-01-11-pulau-poveglia | 512 |  |
| 12 Jan | 2027-01-12-wewe-gombel | 511 |  |
| 13 Jan | 2027-01-13-pasar-setan-lawu | 523 |  |
| 14 Jan | 2027-01-14-tunguska | 498 |  |
| 15 Jan | 2027-01-15-sundel-bolong | 577 |  |
| 16 Jan | 2027-01-16-mary-celeste | 542 | Topik ganda (3 dan 16 Jan) |
| 17 Jan | 2027-01-17-segitiga-bermuda | 542 |  |
| 18 Jan | 2027-01-18-pulau-boneka | 548 |  |

Cara pilih Kokoh: naskah hari ini dulu; kalau sudah terunggah, naskah terlama yang belum terunggah.

### Drack Bercerita, 17.40 WIB, 24 Des sampai 23 Jan

Pengguna minta 23 Des: Natal untuk 24 Des, petir dan banjir, serta 14 naskah baru. Menyisipkan dua video menggeser 051 sampai 057 tepat dua hari, jadi giliran uji A/B-nya sama dan hasil render lama tetap cocok (sudah dicek dengan `render_key.py`). Artifact render itu kedaluwarsa 6 Jan 2027.
Naskah 058 sampai 073 disetujui pengguna lewat chat 23 Des ("kalau bisa kamu sudah render semua dan sudah jadwalkan"). Artifact render Drack yang baru disimpan 30 hari.
Render 059, 063, 064, 065, 072 diulang 23 Des malam tanpa kredit ElevenLabs: petir memakai gaya gelap (`"img_style": "badai"` di `scripts/gen_images.py`), gelas mirip gelas anggur dan perahu bersiluet orang diganti. Digabung ke `main` 23 Des sekitar 21.42 WIB atas persetujuan pengguna.
Render ulang yang hanya mengubah gambar otomatis memakai suara lama (`scripts/reuse_audio.py`); paksa suara baru dengan `FRESH_AUDIO=1`.

| Tanggal | Naskah | Uji | Pembuka yang dipakai | Render |
|---|---|---|---|---|
| 24 Des | drack-058-natal-menurut-islam | B | Malam ini, umat Kristiani menyambut Natal. | terunggah, terjadwal 17.40 |
| 25 Des | drack-059-petir-dan-banjir | A | Apa yang dibaca saat mendengar guntur? | siap (gambar baru, lihat catatan) |
| 26 Des | drack-051-redakan-marah-di-rumah | B | Suara meninggi di meja makan. | siap |
| 27 Des | drack-052-adil-memberi-hadiah-anak | A | Pernah bingung membagi hadiah anak? | siap |
| 28 Des | drack-053-satu-sifat-pasangan | B | Handuk basah tergeletak lagi di kasur. | siap |
| 29 Des | drack-054-tangis-bayi-saat-salat | A | Pernah merasa bersalah saat anakmu menangis di masjid? | siap |
| 30 Des | drack-055-ibu-tiga-kali | B | Telepon dari ibu kembali diabaikan. | siap |
| 31 Des | drack-056-pasangan-tempat-tenang | A | Siapa yang membuat rumahmu terasa tenang? | siap |
| 1 Jan | drack-057-jangan-berkata-ah | B | Ibu menanyakan hal yang sama lagi. | siap |
| 2 Jan | drack-060-amalan-kecil-rutin | A | Kenapa target awal tahun sering gagal? | siap |
| 3 Jan | drack-061-dua-nikmat-tertipu | B | Lima menit saja. Ternyata sudah tengah malam. | siap |
| 4 Jan | drack-062-bacaan-sebelum-tidur | A | Apa yang dibaca Nabi ﷺ sebelum tidur? | siap |
| 5 Jan | drack-063-bangun-pagi-tiga-ikatan | B | Alarm berbunyi. Kamu tunda lagi. | siap (gambar baru, lihat catatan) |
| 6 Jan | drack-064-tidak-mencela-makanan | - | Masakan di rumah hari ini keasinan? | sudah dirender 25 Des dan diperiksa (run 51692878438) |
| 7 Jan | drack-004f-nabi-ibrahim | - | Ia dilempar ke api yang menyala, tapi tak terbakar. | siap (run 51523530957, kalimat ke-7 diganti atas persetujuan pengguna 24 Des, sudah diperiksa tanpa sosok orang) |
| 8 Jan | drack-065-adab-makan-anak | - | Anakmu makan berantakan ke mana-mana? | sudah dirender 25 Des dan diperiksa (run 51692882301) |
| 9 Jan | drack-004g-nabi-yunus | - | Ia ditelan ikan besar, di tengah kegelapan. | **dirender ulang 25 Des malam (run 51807187602, 48,5 detik, tadinya 44,4)**, gambar belum diperiksa, lihat catatan di bawah tabel |
| 10 Jan | drack-066-burung-kecil-abu-umair | - | Hari ini, sudah bertanya soal mainan anakmu? | sudah dirender 25 Des dan diperiksa (run 51692885721) |
| 11 Jan | drack-006-nabi-daud-besi | - | Besi dilunakkan... di tangan seorang nabi. | siap (run 51522591203, suara lama, sudah diperiksa tanpa sosok orang) |
| 12 Jan | drack-067-satu-kurma-dua-putri | - | Satu butir kurma, untuk dua anak perempuan. | siap |
| 13 Jan | drack-005-nabi-musa-laut | - | Laut terbelah... dan jalan kering terbentang. | **dirender ulang 25 Des malam (run 51807189785, 52,3 detik, tadinya 77,8)**, gambar belum diperiksa, lihat catatan di bawah tabel |
| 14 Jan | drack-068-menyambung-silaturahmi | - | Siapa keluarga yang sudah lama tidak kamu kabari? | sudah dirender 25 Des dan diperiksa (run 51693643232) |
| 15 Jan | drack-007-nabi-sulaiman | - | Seorang raja... memahami ucapan seekor semut. | **dirender ulang 25 Des malam (run 51807191760, 55,3 detik, tadinya 75,7)**, gambar belum diperiksa, lihat catatan di bawah tabel |
| 16 Jan | drack-069-batas-saling-diam | - | Sudah berapa hari kalian saling diam? | sudah dirender 25 Des dan diperiksa (run 51695345946) |
| 17 Jan | drack-009-nabi-yusuf | - | Ia dibuang ke sumur... lalu menjadi pembesar Mesir. | **dirender ulang 25 Des malam (run 51807193593, 57,2 detik, tadinya 79,7)**, gambar belum diperiksa, lihat catatan di bawah tabel |
| 18 Jan | drack-070-berkata-baik-atau-diam | - | Pesan marah itu sudah diketik. Tinggal dikirim. | sudah dirender 25 Des dan diperiksa (run 51694364532) |
| 19 Jan | drack-011-nabi-ayyub | - | Ia diuji dengan sakit... tapi tak pernah mengeluh. | **dirender ulang 25 Des malam (run 51807195580, 56,6 detik, tadinya 78,6)**, gambar belum diperiksa, lihat catatan di bawah tabel |
| 20 Jan | drack-071-hak-tetangga | - | Kamu tahu nama tetangga sebelah rumahmu? | sudah dirender 25 Des dan diperiksa (run 51699782080) |
| 21 Jan | drack-013-ashabul-kahfi | - | Mereka tertidur di dalam gua... selama 309 tahun. | **dirender ulang 25 Des malam (run 51807197902, 52,6 detik, tadinya 73,4)**, gambar belum diperiksa, lihat catatan di bawah tabel |
| 22 Jan | drack-072-doa-cemas-dan-utang | - | Malam ini pikiranmu penuh tagihan? | siap (gambar baru, lihat catatan) |
| 23 Jan | drack-073-meringankan-kesusahan | - | Ada orang di sekitarmu yang sedang susah? | siap |

**Perbaikan 6 naskah (25 Des malam, diminta pengguna: "Perbaiki 2 sampai 4", "Kerjakan di sini"):** doa Nabi Yunus di 004g dilengkapi (QS. Al-Anbiya 87); 009 sekarang menyebut saudara-saudara Yusuf datang ke Mesir (QS. Yusuf 58, 90); segmen ayat penutup di 005, 007, 009, 011, 013 dihapus beserta `ayat_penutup` dan sumbernya di deskripsi. Tanggal, urutan, judul, dan kalimat penutup tidak berubah. Prompt gambar tidak berubah, tetapi gambar layar penutup di 005, 007, 009, 011, 013 dibuat baru karena nomor segmennya bergeser. 004g dan 009 memakai suara baru (sekitar 1.170 kredit); 005, 007, 011, 013 memotong suara lama tanpa kredit (`scripts/reuse_audio.py` sekarang bisa memotong satu bagian yang hanya dihapus). Hasil render lama enam naskah ini tidak cocok lagi begitu branch masuk `main`.
**Kredit ElevenLabs:** sisa 11.810 sebelum render ini (25 Des 22.30 WIB), jadi sekitar 10.640 sesudahnya, sampai reset 19 Jan. Kokoh 31 Des sampai 18 Jan yang belum dirender butuh 11.563, jadi kurang sekitar 924: naskah 17 dan 18 Jan terancam dilewati.

**Mulai 6 Jan kisah nabi dan tips harian berselang-seling**, atas permintaan pengguna 25 Des ("Selang-seling Drack"): kisah nabi memberi sekitar 5,3 subscriber per 1.000 tayangan, tips keluarga 1,9. Antrean sampai 5 Jan tidak disentuh karena uji pembuka masih berjalan. Kalimat penutup 064, 065, 066, 068, 069, 070, 071 yang tadinya menyebut tips berikutnya ("besok kita bahas ...") sekarang menyebut kisah esok harinya, jadi **jangan menukar urutan tanpa mengganti kalimat itu**. Kalau urutan `antre` diubah, ubah juga `planned_at` di naskahnya: bot unggah memakai `antre`, tetapi kalender dasbor memakai `planned_at`. 072 dan 073 tetap berurutan. 013 (Ashabul Kahfi) kisah Al-Qur'an, bukan kisah nabi. Kunci render 004f, 004g, 006, 067, 072, 073 tidak berubah. Siluet orang di 005, 007 dan kota modern di 013 sudah diganti di naskah. Hasil render 072 dan 073 kedaluwarsa sekitar 22 Jan. Belum dibersihkan: 010 masih memakai siluet rombongan, dan naskah lama tanpa `antre` masih menampilkan "06.30 & 17.40 WIB" di layar penutup.

**SEO 6 sampai 23 Jan disetujui dan diterapkan pengguna 25 Des** ("Terapkan SEO"), sebelum videonya diunggah, jadi tanpa kuota YouTube dan tanpa render ulang. 10 judul (004f, 004g, 005, 006, 007, 009, 011, 066, 072, 073) dan judul Kawio Barat memakai frasa dari saran pencarian YouTube Indonesia. Tanya jawab ditambahkan di 005, 007, 009, 011, 013 (dicocokkan dengan terjemahan Kemenag). "hutang" dipakai di judul karena itu yang diketik orang; narasi tetap "utang". Pencarian menyumbang 3,7% tayangan Drack dan 4,4% tayangan Kokoh (28 hari per 25 Des).

Setelah itu: 008, 010, 012, 014 sampai 024, 026 sampai 035, 038 (tanpa kolom `antre`, urut nama file). drack-004e-adam-part-5 diberi `antre` 10000 supaya paling akhir (views seri Adam turun dari 1.225 ke 313).
Naskah 053 sampai 057 disetujui pengguna lewat chat pada 23 Des (dalil sudah dicek: HR. Muslim 1469; HR. Bukhari 707, 709, 5971; QS. Ar-Rum: 21; QS. Al-Isra: 23, 24).

Video panjang (`content-long/`, regular 16:9, bukan Short) di luar slot 17.40 dan dibuat lewat workflow manual `drack-long.yml`: mode `render` (tanpa unggah), periksa hasilnya, lalu mode `jadwalkan` dengan `run_id` render itu dan `publish_at` WIB. Baris kedua catatannya diawali `tayang`, supaya tidak dihitung sebagai slot Short 17.40.
Pengguna minta 24 Des: satu video regular 2 menit per minggu, khusus Drack (menggantikan rencana 5 menit dua kali seminggu). Slot yang dipakai: Selasa 06.00 WIB, lebih dari 11 jam sebelum Short 17.40. Naskah dikirim ke pengguna dulu, dan hasil videonya ditunjukkan sebelum dijadwalkan di YouTube.

| Tanggal | Video regular | Status |
|---|---|---|
| 5 Jan 06.00 (libur Isra Mikraj) | drack-long-003-isra-mikraj, 1.518 karakter | **Sudah terjadwal di YouTube** (`nF1TOyhRbdk`, privat sampai 5 Jan 06.00 WIB). Dirender di GitHub (run 51580566925, 130,5 detik), sampul, subtitle, playlist Sirah Nabawiyah, dan daftar bab terpasang 24 Des. Komentar pertama menyusul otomatis setelah tayang |
| 12 Jan 06.00 | drack-long-004-adam-dan-iblis, 1.516 karakter | naskah disetujui pengguna 24 Des, dirender di GitHub (run 51583190021, 125,1 detik) dan lolos pemeriksaan, dijadwalkan dari hasil render itu |


**Dasbor (24 Des, atas permintaan pengguna):** detail naskah menampilkan tanya jawab deskripsi, sampul 16:9, dan status video regular (bukan tombol slot 17.40). Setujui/tolak dari dasbor sekarang juga berlaku untuk `content-long/`. `dash-data.yml` ikut jalan saat `content-long/**` berubah. `news.json` memuat Reel 24 dan 25 Des; `scripts/build_news_data.py` menimpa judul yang sudah dirapikan, jadi gabungkan hasilnya, jangan ditimpa mentah.

**Cadangan pagi Drack (24 Des, disetujui pengguna):** `drack-upload.yml` sekarang juga jalan 08.27, 11.27, dan 14.27 WIB. Sebelumnya hanya 16.00 sampai 18.00 WIB, yang biasanya baru dijalankan GitHub sekitar 23.00 sampai 00.40 WIB. Jam tayang tetap 17.40 WIB dan tetap satu Short per hari: run yang menemukan slot hari itu sudah terisi langsung berhenti.

## 5. Naskah menunggu persetujuan (Drack, `"approved"` bukan `true`, belum terunggah)

| Naskah | Dalil | Status |
|---|---|---|
| drack-040-doa-keluar-rumah | lihat naskah | Dibatalkan pengguna |
| drack-041-senyum-sedekah | lihat naskah | Dibatalkan pengguna |
| drack-long-004-adam-dan-iblis (regular 2 menit, 1.516 karakter) | lihat naskah | Naskah disetujui 24 Des, jadwal 12 Jan 06.00 |

## 6. Masalah terbuka

| No | Masalah | Status per 23 Des 19.15 WIB |
|---|---|---|
| 1 | Mary Celeste dua kali di antrean (3 dan 16 Jan) | Belum diubah, menunggu keputusan mana yang dipertahankan. |
| 2 | Fakta yang belum terverifikasi | Tambora 2004: **sudah dicek** (URI, Prof. Haraldur Sigurdsson). Merapi: urutan usia Mbah Maridjan **diperbaiki** (diangkat 1982, usia 83 pada 2010). Kamar 308 dan Sukhoi sudah tayang; sumbernya masih Wikipedia. |
| 3 | Naskah Kokoh di atas 650 karakter | 1 sampai 8 Jan, lihat tabel. Belum diubah. |
| 4 | Naskah Drack lama masih menulis "06.30 & 17.40" di endcard dan deskripsi | 004f, 004g, 006 sudah diperbaiki 24 Des. Sisanya (005, 007 dan seterusnya) belum diubah. |
| 5 | Jam cron Drack | Selesai 24 Des: cadangan pagi 08.27, 11.27, 14.27 WIB ditambahkan. Pantau beberapa hari pertama. |
| 6 | Kuota ElevenLabs | **Kunci yang tersambung di kontainer sesi ini bukan akun Creator**, melainkan akun Starter lama (30.021 per bulan, sisa 85 pada 24 Des 13.20 WIB, reset 8 Jan 11.19 WIB). Suara Isra Mikraj 2 menit dibuat dari akun itu (606 kredit), jadi kuota Creator tidak terpakai. Untuk video regular berikutnya, buat suara lewat GitHub Actions (akun Creator). Cek `/v1/user/subscription` sebelum membuat suara di kontainer. Akun Creator: dasbor 23 Des 19.17 WIB: terpakai 10.486 dari 37.646, reset 19 Jan 2027 sekitar 21.33 WIB. Render 24 sampai 30 Des memakai sekitar 6.900 karakter. |
| 7 | Laporan analitik harian otomatis | Mati sejak 19 Des. |
| 8 | Video yang sudah tayang tanpa gambar (layar hitam) | Drack 043, 046, 047, 050 hitam; Drack 045 dan Pulau Onrust mengulang satu gambar. Menunggu keputusan pengguna (biarkan atau unggah ulang). Hati-hati membaca uji pembuka A/B: Drack 050 (23 Des, A) tayang tanpa gambar. Leak Bali versi hitam (TYKrIkX-cyQ) sempat publik bersama versi baru (8z9bJn9gxTk) mulai 21.00 WIB, dan sudah tidak publik saat dicek 22.27 WIB. Cover baru Drack 048 dan 050 disetujui pengguna dan dikirim ke YouTube 23 Des malam. |

## 7. Kuota YouTube API

Sekitar 1.600 unit per upload (upload video 1.600 unit). Kuota harian default 10.000 unit per project, jadi hindari upload ulang dan tes `upload=true` yang tidak perlu. Tes render pakai `upload=false`.
