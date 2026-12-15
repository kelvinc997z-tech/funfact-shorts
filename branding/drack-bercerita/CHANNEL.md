# Drack Bercerita — paket branding & rencana konten

Channel kedua. Dibuat sendiri oleh pemilik di akun Google (YouTube Studio).
Workflow upload otomatis BELUM diubah.

## File gambar

| File | Ukuran | Pakai di |
|---|---|---|
| `profil_800x800.png` | 800×800 | Foto profil (YouTube memotongnya jadi lingkaran) |
| `banner_2560x1440.png` | 2560×1440 | Banner (semua teks di dalam area aman 1546×423) |
| `src/` | — | Gambar mentah dari AI, untuk diedit nanti |

Aturan visual:
- tidak ada nabi atau malaikat dalam bentuk apa pun (termasuk siluet); siluet manusia umum boleh (keputusan pemilik), wajah tetap dihindari;
- tidak ada tulisan Arab buatan AI.

Font judul memakai Cinzel (lisensi SIL OFL, bebas dipakai komersial). Teks kecil memakai Inter.

## Nama & handle

- **Nama:** Drack Bercerita
- **Handle yang disarankan:** `@DrackBercerita`. Kalau sudah dipakai, coba `@DrackBercerita.id`.

## Deskripsi channel (tempel di YouTube Studio → Kustomisasi → Info dasar)

```
Drack Bercerita menghadirkan kisah para nabi dari Al-Qur'an dan fakta ilmu pengetahuan yang bikin takjub — dari penciptaan alam semesta, tubuh manusia, sampai sejarah peradaban, diceritakan singkat dan mudah dipahami.

📖 Kisah Nabi & Rasul — diceritakan berdasarkan ayat Al-Qur'an dan kitab tafsir/sirah yang terpercaya, tanpa menggambarkan sosok nabi.
🔭 Sains & Alam Semesta — fakta dari NASA, jurnal ilmiah, dan universitas, selalu dengan sumber.
🧠 Tubuh Manusia, Bumi & Sejarah — hal sehari-hari yang ternyata luar biasa.

🗓️ Video baru: setiap hari pukul 12.00 dan 17.40 WIB

Sumber setiap video ada di deskripsinya. Kalau ada yang keliru, tulis di komentar — kami koreksi.

#KisahNabi #IlmuPengetahuan #FaktaSains #KisahIslami #DrackBercerita
```

(Jam tayang 12.00 dan 17.40 WIB; Kokoh Klepon 21.00 WIB — keputusan pemilik.)

(Kalimat pertama berisi kata kunci utama: kisah para nabi, Al-Qur'an, ilmu pengetahuan, alam semesta, tubuh manusia, sejarah.)

## Kata kunci channel (YouTube Studio → Setelan → Channel → Kata kunci)

Kurang dari 500 karakter. Tempel apa adanya:

```
"drack bercerita" "kisah nabi" "kisah para nabi" "kisah rasul" "kisah nabi dan rasul" "cerita islami" "kisah islami" "kisah dalam al quran" "ilmu pengetahuan" "fakta sains" "fakta ilmiah" "alam semesta" "luar angkasa" "tubuh manusia" "sejarah peradaban" "sains dan al quran" "edukasi" "cerita anak muslim" "fakta unik" "shorts edukasi"
```

## Rencana konten campuran

### Kategori (rotasi mingguan)

| Hari | Kategori | Contoh topik |
|---|---|---|
| Sen | Kisah Nabi | Nabi Nuh & bahtera; Nabi Yunus di perut ikan |
| Sel | Alam Semesta | Seberapa besar matahari; lubang hitam pertama yang difoto (EHT 2019) |
| Rab | Kisah Nabi | Nabi Musa & laut terbelah; Nabi Sulaiman & semut |
| Kam | Tubuh Manusia | Kenapa jantung tak pernah lelah; berapa sel yang mati tiap detik |
| Jum | Kisah Nabi / Kisah Al-Qur'an | Ashabul Kahfi; Nabi Ibrahim & api |
| Sab | Bumi & Alam | Palung Mariana; bagaimana mutiara terbentuk |
| Min | Sejarah Peradaban / Ilmuwan Muslim | Al-Khawarizmi & aljabar; Ibnu al-Haytham & optik |

Kalau satu kategori jelas lebih banyak ditonton (cek analytics setelah 2–3 minggu), porsinya ditambah.

### Aturan naskah: Kisah Nabi

- **Sumber:**
  - Utama: ayat Al-Qur'an dengan nomor surah dan ayat, misal QS. Al-Anbiya 21:87.
  - Pendukung: tafsir atau kisah yang dikenal, misal Tafsir Ibnu Katsir atau Qashashul Anbiya.
  - Detail yang hanya ada di riwayat lemah atau israiliyat wajib disebut "menurut sebagian riwayat", atau dihapus saja.
- **Visual:** pemandangan, benda, dan alam (bahtera di badai, laut, gua, api, padang pasir, semut). Siluet manusia umum boleh (misal umat, kaum, keluarga dari jauh), tapi BUKAN untuk menggambarkan nabi, sahabat, atau malaikat. Wajah tidak ditampilkan.
- **Kata:**
  - Pakai "Nabi …" / "Nabi … ‘alaihissalam" di penyebutan pertama.
  - Tidak boleh mengarang dialog yang tidak ada di sumber.
  - Tidak boleh ada tulisan Arab di gambar. Kalau perlu teks ayat, ketik sebagai teks Latin atau terjemahan di subtitle.
- **Review:** naskah kisah nabi WAJIB dibaca pemilik (atau ustadz) sebelum diunggah, jadi tidak lewat upload otomatis tanpa cek.

### Aturan naskah: Sains

- Minimal **2 sumber kredibel** per video, dicantumkan di deskripsi:
  - lembaga: NASA, ESA, BRIN/LAPAN, NOAA, USGS, WHO, NIH;
  - jurnal: Nature, Science, PNAS, The Lancet;
  - universitas atau ensiklopedia: Britannica.
- **Angka:** tulis sumbernya di file konten (`sources`), dan bulatkan dengan jujur ("sekitar", "lebih dari").
- **Klaim yang masih diteliti** disebut "menurut penelitian tahun …" atau "ilmuwan menduga …". Jangan disajikan sebagai fakta pasti.
- **Sains + Al-Qur'an:** boleh menyebut ayat yang relevan sebagai renungan. Jangan mengklaim "Al-Qur'an sudah membuktikan X" kalau para ulama atau ilmuwan masih berbeda pendapat.

### Format video

- Shorts 35–45 detik dengan gaya FILM (format yang sama dengan channel horor).
- Nada dibuat tenang, bukan menyeramkan:
  - musik ambient hangat, bukan drone horor;
  - atmos `dust` atau `none`, ditambah partikel bintang untuk sains;
  - warna emas atau teal.
- Detik pertama tetap memakai hook, misal: "Ada nabi yang hidup di perut ikan selama berhari-hari."
- Suara: voice ElevenLabs terpisah yang lebih hangat (dipilih saat setup).
- Biaya karakter ElevenLabs memakai kuota akun yang sama. Kalau dua channel jalan bersamaan, kuota Starter (30k karakter per bulan) kemungkinan tidak cukup.

### Yang dibutuhkan sebelum otomatis (belum dikerjakan)

1. Pemilik membuat channel, lalu login OAuth untuk channel itu sehingga dapat token terpisah. Token disimpan di secret GitHub, misal `YT_TOKEN_DRACK`.
2. Folder konten terpisah (`content-drack/`) dan workflow kedua, dengan jalur review: kisah nabi baru diunggah setelah disetujui.
3. Preset audio "tenang" di `make_audio.py` dan tema warna di `Film.tsx`.
