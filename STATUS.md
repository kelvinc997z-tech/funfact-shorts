# STATUS: funfact-shorts

> Wajib dibaca di awal setiap sesi dan diperbarui sebelum sesi selesai (lihat `CLAUDE.md`).
> Sumber kebenaran tetap repo: `content/`, `content-drack/`, `uploaded/`, `uploaded-drack/`, dan riwayat GitHub Actions.
> Kalau isi file ini berbeda dari repo, ikuti repo lalu perbaiki file ini.

> **Catatan 23 Des 2026 sekitar 17.30 WIB** (akun belum dikonfirmasi pengguna, sesi Claude Code, branch `claude/drack-klip-stok`): uji gaya video klip stok untuk Drack. `src/Film.tsx` kini bisa menampilkan `.mp4` di `shotFiles`. Hanya uji: naskah, antrean, jadwal, dan `main` tidak diubah, tidak ada yang diunggah. Tabel di bawah masih data 19 Des; untuk unggahan 20 sampai 23 Des lihat `uploaded/` dan `uploaded-drack/`. Klip Mixkit hanya boleh yang berlisensi "Stock Video Free" (yang "Restricted" dilarang untuk YouTube), dan Mixkit melarang unduhan massal otomatis.

**Terakhir dikerjakan oleh:** akun B (dikonfirmasi pengguna), sesi Claude Code, Sabtu 19 Desember 2026 sekitar 18.30 WIB.
Isi sesi itu: kunci upload dan kunci ElevenLabs cadangan di `daily-upload.yml` dan `drack-upload.yml`, membuat `STATUS.md` dan `CLAUDE.md`. Dikerjakan di branch `claude/jolly-pascal-obhzp8`, digabung ke `main` 19 Des 2026 atas persetujuan pengguna.

Data di bawah dicek per 19 Des 2026 sekitar 18.15 WIB.

---

## 1. Aturan slot

| Channel | Workflow | Slot | Cara slot dianggap terisi |
|---|---|---|---|
| Kokoh Klepon, Fakta Seram | `daily-upload.yml` | 1 video/hari, tayang 21.00 WIB. Cron 19.40, 20.40, 21.40 WIB (dua di antaranya cadangan karena GitHub sering menunda) | Ada file `uploaded/*.txt` yang baris tanggalnya = hari ini (WIB). Naskah dipilih dari nama file `content/YYYY-MM-DD-*.json` untuk hari ini, kalau sudah terunggah dipilih naskah terlama yang belum terunggah. |
| Drack Bercerita | `drack-upload.yml` | **1 video/hari, tayang 17.40 WIB** (sejak commit `557209f`, 17 Des). Cron 16.00, 17.00, 18.00 WIB | Ada file `uploaded-drack/*.txt` yang baris tanggalnya = hari ini. Hanya naskah `"approved": true`. Urutan: kolom `antre` (kecil dulu), lalu nama file. |

Catatan:
- Brief lama menyebut Drack tayang 06.30 dan 17.40. Workflow saat ini **hanya 17.40**. Deskripsi dan endcard naskah Drack masih menulis "setiap hari 06.30 & 17.40 WIB". Perlu keputusan pengguna (lihat masalah no. 5).
- Catatan upload berisi **tanggal upload**, bukan tanggal tayang. Upload manual dengan `publish_date` ke hari lain tetap tercatat di tanggal upload.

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

## 3. Sudah terunggah

### Kokoh Klepon (`uploaded/`)

| Naskah (tanggal slot di nama file) | Tanggal tercatat upload | Link |
|---|---|---|
| 2026-12-09-gurita | 2026-12-09 | https://youtube.com/shorts/O_Am1teeDUI |
| 2026-12-09-madu | 2026-12-09 | https://youtube.com/shorts/C0sbDeY8V6k |
| 2026-12-10-bloop | 2026-12-09 | https://youtube.com/shorts/VT_AQEMzb9o |
| 2026-12-10-danau-natron | 2026-12-10 | https://youtube.com/shorts/lEOASzg-o84 |
| 2026-12-11-fakta-pocong | 2026-12-10 | https://youtube.com/shorts/L3wrABcbmwo |
| 2026-12-11-kuntilanak-film | 2026-12-11 | https://youtube.com/shorts/dOjN2c5OaRQ |
| 2026-12-11-semut-zombie | 2026-12-10 | https://youtube.com/shorts/IO3T3Vl9I1E |
| 2026-12-12-kapal-hantu-ourang-medan | 2026-12-12 | https://youtube.com/shorts/UBzojP7QItg |
| 2026-12-12-kawah-darvaza | 2026-12-11 | https://youtube.com/shorts/txw9FP03aVU |
| 2026-12-13-hiu-greenland | 2026-12-13 | https://youtube.com/shorts/CB2esM4zfps |
| 2026-12-14-dyatlov-pass | 2026-12-14 | https://youtube.com/shorts/tSpU4OCnLXQ |
| 2026-12-15-gua-movile | 2026-12-15 | https://youtube.com/shorts/jlUZONantHQ |
| 2026-12-16-nyi-roro-kidul-kamar-308 | 2026-12-16 | https://youtube.com/shorts/_FhiAiXMuxY |
| 2026-12-17-gunung-padang | 2026-12-17 | https://youtube.com/shorts/1m9aX5YmF3w |
| 2026-12-18-lawang-sewu | 2026-12-19 | https://youtube.com/shorts/IWv3-zlK2ZI |
| 2026-12-19-pulau-onrust | 2026-12-19 | https://youtube.com/shorts/Dzp_ThKjwCE |

Lawang Sewu (slot 18 Des) dan Pulau Onrust (slot 19 Des) **sama-sama tayang langsung sekitar 02.52 WIB, 19 Des**, setelah token diperbaiki. Akibatnya slot 21.00 WIB malam ini (19 Des) dianggap terisi dan run malam ini akan melewati upload. Ini sesuai aturan, bukan error.

### Drack Bercerita (`uploaded-drack/`)

| Naskah | Tanggal tercatat upload | Link |
|---|---|---|
| drack-001-nabi-adam | 2026-12-15 | https://youtube.com/shorts/dgGy3dgMQQ0 |
| drack-002-nabi-nuh | 2026-12-15 | https://youtube.com/shorts/DJ3l2GY95G0 |
| drack-004a-adam-part-1 | 2026-12-15 | https://youtube.com/shorts/I3Oi6njuWX4 |
| drack-025-nabi-nuh-lengkap | 2026-12-15 | https://youtube.com/shorts/CeYg5e1FZWc |
| drack-long-001-perjalanan-nabi-muhammad (video panjang) | 2026-12-15 | https://youtu.be/YsXssaAUFvg |
| drack-004b-adam-part-2 | 2026-12-16 | https://youtube.com/shorts/v2Ao_os8-vM |
| drack-004c-adam-part-3 | 2026-12-16 | https://youtube.com/shorts/UBuYqQ4s3R8 |
| drack-004d-adam-part-4 | 2026-12-16 | https://youtube.com/shorts/ayOHe6P6Lgw |
| drack-036-hijrah-allah-bersama-kita | 2026-12-16 | https://youtube.com/shorts/LjdUEPgh5m8 |
| drack-037-wahyu-pertama-iqra | 2026-12-16 | https://youtube.com/shorts/OudKx6juw1w |
| drack-039-hujan-adab-larangan | 2026-12-16 | https://youtube.com/shorts/JmJt7KfOf-Q |
| drack-long-002-harta-rasulullah (video panjang) | tayang 2026-12-17 00.00 WIB | https://youtu.be/VPZERl4YMJg |
| drack-042-istri-1-suami-terbaik | 2026-12-17 | https://youtube.com/shorts/vLa4rEshYAI |
| drack-043-istri-2-romantis-aisyah | 2026-12-18 | https://youtube.com/shorts/d0Uz9uMVz44 |
| drack-045-istri-4-cemburu-marah | 2026-12-19 (dijadwalkan tayang 19 Des 17.40) | https://youtube.com/shorts/vrgKQC7NaSE |

Seri Istri Nabi tayang tidak urut: #4 (045) sudah tayang sebelum #3 (044), karena upload 044 gagal pada 19 Des dini hari (OAuth client terhapus).

## 4. Jadwal ke depan (per slot)

Belum ada yang terunggah untuk slot di bawah. Kolom "Karakter" = total narasi; panduan Kokoh 450 sampai 650 karakter. Tanda ⚠ = di atas 650.

**Peringatan kuota:** sisa ElevenLabs hanya sekitar 912 karakter (lihat masalah no. 2). Kemungkinan besar hanya **satu** video (Drack atau Kokoh) yang bisa dirender sebelum kuota reset. Slot lain akan otomatis dilewati workflow sampai kuota reset.

### Kokoh Klepon, 21.00 WIB

| Tanggal | Naskah | Karakter | Catatan |
|---|---|---|---|
| 19 Des | (slot sudah terisi oleh Pulau Onrust) | | Run malam ini dilewati |
| 20 Des | 2026-12-20-alas-purwo | 708 ⚠ | Kemungkinan dilewati kuota (Drack jalan lebih dulu, 16.00 WIB) |
| 21 Des | 2026-12-21-sukhoi-gunung-salak | 675 ⚠ | Fakta belum terverifikasi (masalah no. 4) |
| 22 Des | 2026-12-22-orang-pendek-sumatra | 692 ⚠ | |
| 23 Des | 2026-12-23-leak-bali | 694 ⚠ | |
| 24 Des | 2026-12-24-tambora-1815 | 648 | Fakta belum terverifikasi (masalah no. 4) |
| 25 Des | 2026-12-25-pulau-kemaro | 486 | |
| 26 Des | 2026-12-26-suanggi-papua-maluku | 477 | |
| 27 Des | 2026-12-27-manene-toraja | 514 | |
| 28 Des | 2026-12-28-merapi-mbah-maridjan | 609 | |
| 29 Des | 2026-12-29-gunung-kemukus | 497 | |
| 30 Des | 2026-12-30-batu-menangis | 517 | |
| 31 Des | 2026-12-31-kota-tua-batavia | 501 | |
| 1 Jan | 2027-01-01-mercusuar-flannan | 740 ⚠ | |
| 2 Jan | 2027-01-02-danau-karachay | 728 ⚠ | |
| 3 Jan | 2027-01-03-mary-celeste | 708 ⚠ | Duplikat topik dengan 16 Jan |
| 4 Jan | 2027-01-04-centralia | 716 ⚠ | |
| 5 Jan | 2027-01-05-koloni-roanoke | 757 ⚠ | |
| 6 Jan | 2027-01-06-gua-kristal-naica | 687 ⚠ | |
| 7 Jan | 2027-01-07-pripyat | 689 ⚠ | |
| 8 Jan | 2027-01-08-danau-nyos | 659 ⚠ | Hari reset kuota (sekitar 11.19 WIB) |
| 9 Jan | 2027-01-09-genderuwo | 568 | |
| 10 Jan | 2027-01-10-jembatan-overtoun | 557 | |
| 11 Jan | 2027-01-11-pulau-poveglia | 512 | |
| 12 Jan | 2027-01-12-wewe-gombel | 511 | |
| 13 Jan | 2027-01-13-pasar-setan-lawu | 523 | |
| 14 Jan | 2027-01-14-tunguska | 498 | |
| 15 Jan | 2027-01-15-sundel-bolong | 577 | |
| 16 Jan | 2027-01-16-mary-celeste | 542 | Duplikat topik dengan 3 Jan |
| 17 Jan | 2027-01-17-segitiga-bermuda | 542 | |
| 18 Jan | 2027-01-18-pulau-boneka | 548 | Akhir antrean |

Cara pilih Kokoh: naskah hari ini dulu; kalau sudah terunggah, naskah terlama yang belum terunggah. Jadi naskah yang terlewat karena kuota **tidak** otomatis menyusul selama naskah bertanggal hari itu masih ada. Setelah kuota reset, naskah 20 Des sampai 7 Jan yang terlewat menumpuk sebagai backlog dan perlu keputusan: digeser tanggalnya, diunggah manual, atau dibatalkan.

### Drack Bercerita, 17.40 WIB (urutan antrean, bukan tanggal pasti)

| Urutan | Naskah | Karakter | Catatan |
|---|---|---|---|
| 1 | drack-044-istri-3-setia-khadijah (antre 3) | 588 | **Sudah pernah dirender 19 Des** (artifact `drack-044-istri-3-setia-khadijah`, kedaluwarsa 1 Jan 2027). Posting pakai "post_only" dari dasbor supaya tidak memakai kredit ElevenLabs lagi. Kalau dibiarkan, run otomatis 20 Des akan render ulang (588 karakter). |
| 2 | drack-046-istri-5-adil (antre 5) | 529 | Penutup seri Istri Nabi |
| 3 dst. | drack-004e-adam-part-5, 004f-nabi-ibrahim, 004g-nabi-yunus, 005 sampai 024, 026 sampai 035, 038 | 369 sampai 1.100 | Tanpa kolom `antre`, urut nama file. Naskah 026 sampai 035 sekitar 1.000 karakter per video. |

Video panjang (`content-long/`) di luar slot 06.30/17.40 dan diunggah manual (`scripts/upload_long.py`).

## 5. Naskah menunggu persetujuan (Drack, `"approved"` bukan `true`, belum terunggah)

| Naskah | Karakter |
|---|---|
| drack-040-doa-keluar-rumah | 512 |
| drack-041-senyum-sedekah | 622 |

Sebelum disetujui: cek nomor dan kesahihan setiap ayat dan hadis, dan pastikan sosok nabi tidak digambar dalam bentuk apa pun.
(`drack-001-nabi-adam` juga `approved: false` tetapi sudah terunggah 15 Des.)

## 6. Masalah terbuka

| No | Masalah | Status per 19 Des 18.15 WIB |
|---|---|---|
| 1 | Token YouTube Kokoh (`YT_REFRESH_TOKEN`) kedaluwarsa, upload gagal sejak 18 Des | **Sudah beres.** Run 18 Des gagal dengan `unauthorized_client` / `deleted_client` (OAuth client terhapus). Setelah secret diganti, run 19 Des sekitar 02.15 WIB berhasil mengunggah Onrust dan Lawang Sewu. Token Drack juga jalan (Drack-045 terunggah 19 Des sekitar 11.11 WIB). |
| 2 | Kredit ElevenLabs Starter hampir habis | **Masih berlaku, lebih mendesak.** Data dasbor (`site/data/quota.json`, 19 Des 11.08 WIB): terpakai 29.109 dari 30.021, sisa sekitar 912 karakter. Reset tercatat **8 Jan 2027 sekitar 11.19 WIB**, bukan 6 Jan. Workflow otomatis melewati slot kalau sisa kurang dari kebutuhan + 30. Kebutuhan 20 Des sampai 7 Jan sekitar 12.000 karakter untuk Kokoh saja. Perlu keputusan: upgrade paket, tambah kredit, atau terima slot kosong sampai 8 Jan. Workflow sudah siap memakai kunci cadangan (bagian 2b); tinggal pasang secret `ELEVENLABS_API_KEY_2`. |
| 3 | Mary Celeste dua kali di antrean (3 Jan dan 16 Jan) | **Masih berlaku.** `content/2027-01-03-mary-celeste.json` (708 karakter) dan `content/2027-01-16-mary-celeste.json` (542 karakter). Belum diubah, menunggu keputusan mana yang dipertahankan. |
| 4 | Belum terverifikasi: laporan KNKT Sukhoi, sumber Kamar 308, pemukiman Tambora 2004 | **Masih berlaku.** Sumber di naskah hanya Wikipedia. Kamar 308 **sudah tayang** 16 Des (kalau keliru, koreksi lewat deskripsi atau komentar tersemat). Sukhoi dijadwalkan 21 Des, Tambora 24 Des; keduanya kemungkinan tertahan kuota, jadi masih ada waktu untuk verifikasi. |
| 5 | Jadwal Drack | **Baru ditemukan.** Brief menyebut 06.30 dan 17.40, workflow hanya 17.40 sejak 17 Des. Deskripsi dan endcard naskah Drack masih menulis "06.30 & 17.40". Perlu keputusan: kembali ke 2 slot, atau ubah teks naskah ke 1 slot. |
| 6 | Banyak naskah Kokoh di atas 650 karakter | **Baru ditemukan.** 12 naskah di antrean melewati batas 650 (lihat tabel). Belum diubah. |
| 7 | Batas kunci slot | Catatan upload berisi tanggal upload, bukan tanggal tayang. Upload manual dengan `publish_date` hari lain tidak dihitung di slot hari tayangnya. Hati-hati saat menjadwalkan manual. |

## 7. Kuota YouTube API

Sekitar 1.600 unit per upload (upload video 1.600 unit). Kuota harian default 10.000 unit per project, jadi hindari upload ulang dan tes `upload=true` yang tidak perlu. Tes render pakai `upload=false`.
