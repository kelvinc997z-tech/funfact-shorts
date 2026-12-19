# Aturan kerja Claude di repo funfact-shorts

Repo ini dikerjakan bergantian dari dua akun Claude (akun A dan akun B) tanpa riwayat chat bersama. `STATUS.md` adalah satu-satunya catatan serah terima. Aturan di bawah wajib diikuti setiap sesi.

## Wajib di setiap sesi

1. **Selalu `git pull` sebelum mengubah file.** Jalankan `git pull` (atau `git fetch origin main` lalu gabungkan ke branch kerja) sebelum edit pertama, dan ulangi kalau sesi berjalan lama. Bot (`funfact-bot`, `dash-bot`) dan akun lain terus menambah commit ke `main`.
2. **Baca `STATUS.md` sebelum bekerja.** Baca sampai habis setelah `git pull`, sebelum merencanakan atau mengubah apa pun. Kalau isinya berbeda dengan repo (`content/`, `content-drack/`, `uploaded/`, `uploaded-drack/`) atau riwayat GitHub Actions, ikuti repo dan perbaiki `STATUS.md`.
3. **Tolak menjadwalkan ke slot yang sudah terisi.** Satu slot = satu tanggal + satu jam tayang + satu channel. Sebelum menambah naskah, memberi tanggal, mengubah `antre`, menjalankan upload manual, atau memberi `publish_date`/`publish_time`, cek tabel jadwal di `STATUS.md` dan catatan di `uploaded/` / `uploaded-drack/`. Kalau slot itu sudah terisi (sudah terunggah, atau sudah ada naskah yang dijadwalkan di sana), jangan lanjutkan: beri tahu pengguna dan tawarkan slot kosong.
4. **Perbarui `STATUS.md` sebelum selesai.** Perbarui jadwal, daftar terunggah, naskah yang menunggu persetujuan, masalah terbuka, dan baris "Terakhir dikerjakan oleh akun A/B pada tanggal/jam (WIB)". Kalau tidak tahu sedang memakai akun A atau B, tulis apa adanya dan tanyakan ke pengguna.

## Aturan lain

- Jangan push ke `main` sebelum pengguna menyetujui laporan perubahan dan commit-nya. Kerjakan di branch sendiri.
- Jangan mengubah jadwal, naskah, atau antrean yang ada tanpa permintaan pengguna.
- Kokoh Klepon | Fakta Seram: tayang 21.00 WIB (`daily-upload.yml`), tanpa gerbang persetujuan. Narasi 450 sampai 650 karakter, pembuka berupa klaim konkret, topik yang sudah dikenal orang, fokus Misteri Nusantara.
- Drack Bercerita: `drack-upload.yml`. Naskah wajib `"approved": true` sebelum tayang. Sosok nabi tidak boleh digambar dalam bentuk apa pun. Setiap ayat dan hadis wajib dicek nomor dan kesahihannya.
- Jaga kuota: YouTube API sekitar 1.600 unit per upload, kredit ElevenLabs terbatas. Untuk tes, pakai `upload=false`. Kalau hasil render masih ada sebagai artifact, posting dengan `post_only` daripada render ulang.
- Dasbor pantau.tradingsignal.cloud membaca data dari repo (`site/data/`, `uploaded*/`, `content*/`). Jangan ubah format file `uploaded*/*.txt` (baris 1 link, baris 2 tanggal) tanpa menyesuaikan `scripts/build_dash_data.py`, `scripts/seo.py`, dan `functions/api/`.
- Balas pengguna dalam bahasa Indonesia, sebut diri "saya", panggil pengguna "kamu".
