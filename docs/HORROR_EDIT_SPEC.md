# Spesifikasi Editing Horor: Template "Fakta Seram"

Format: YouTube Shorts, 1080x1920, 30 fps, 30–45 detik, Bahasa Indonesia.
Stack: React + Remotion 4 (semua visual dibuat lewat CSS/SVG/React, tanpa footage atau gambar), narasi ElevenLabs, musik dan SFX disintesis dengan numpy/scipy di `scripts/make_audio.py`.
Status: spesifikasi saja. Belum ada file kode yang diubah. Template ceria `FunFact` tetap ada; gaya horor dibuat sebagai komposisi terpisah (`FaktaSeram`).

Patokan utama gaya ini: **seram karena atmosfer dan suara, bukan karena gambar mengerikan.** Gelap, sunyi, lalu satu hentakan yang tepat waktu. Tanpa gore, tanpa wajah jeritan (screamer), dan tanpa flash strobo.

---

## 0. Batas keselamatan (WAJIB, berlaku di semua bagian)

| Aturan | Nilai | Cara menegakkannya |
|---|---|---|
| Flash (naik lalu turunnya luminansi relatif rata-rata frame ≥ 10%, atau perubahan merah jenuh layar penuh) | **≤ 3 per detik** (WCAG 2.3.1). Template memakai margin: jarak minimum antar-awal flash **12 frame** (2,5/dtk) | Semua overlay yang bisa jadi flash (kilat, scare, frame glitch, kedip lampu) WAJIB dijadwalkan lewat `planFlashes()` (§2.11). Tidak boleh ada komponen yang membuat kilat sendiri. |
| Total flash per video | ≤ 6 | `planFlashes(..., maxTotal=6)` |
| Kilat putih | opacity puncak ≤ 0,35, meluruh ≤ 6 frame | Konstanta `FLASH_WHITE_MAX = 0.35` |
| Overlay merah | tidak pernah merah jenuh layar penuh di atas opacity 0,25; denyut merah hanya di vignette (bagian tengah layar tetap gelap) | Konstanta `RED_OVERLAY_MAX = 0.25` |
| Kedip lampu | hanya **menggelapkan** (overlay hitam ≤ 0,35) di scene yang sudah gelap, jadi selisih luminansinya < 10%. Tetap dijadwalkan lewat planner (prioritas terendah) supaya ada margin | `planFlicker()` lalu `planFlashes()` |
| Jump-scare | maksimal **1 besar + 1 mini** per video. Tanpa wajah, tanpa darah, tanpa suara jeritan | Validasi di `make_audio.py`: tolak konten yang punya > 1 `scare:"big"` atau > 1 `scare:"mini"` |
| Volume hentakan | true peak ≤ -1 dBTP (limiter master). Boom tidak lebih dari +3 dB di atas puncak narasi | §3.6 |
| Nada tinggi | dering telinga (tinnitus) ≤ -34 dBFS, ≤ 2,5 dtk, 6–8 kHz | Konstanta di `tinnitus()` |
| Emoji terlarang | 🩸 🔪 🪓 🔫 💉 🧟 ⚰️ (kesan kekerasan atau gore) | Validasi daftar hitam di `make_audio.py` |
| Audit otomatis | render diukur per frame, gagal jika ada jendela 1 dtk dengan > 3 flash | `scripts/flash_audit.py` (§4, P1) |

Konten: fakta tetap harus BENAR (minimal 2 sumber, sama seperti `CONTENT_GUIDE.md`). Jangan menyajikan hantu atau klaim supranatural sebagai fakta. Jangan memakai tragedi nyata yang ada korbannya. Sebaiknya pakai sudut sains atau sejarah yang terdengar seram (misalnya sleep paralysis, tungau Demodex di wajah, suara "Bloop", katakombe Paris). Video **bukan** "made for kids".

---

## 1. Prinsip retensi Shorts horor

### 1.1 Detik 0–1: hook (dirinci per frame)

Frame 0 adalah frame yang dilihat penonton saat menggeser layar. **Jangan fade dari hitam.** Frame 0 harus sudah menampilkan scene lengkap dan teks hook mulai muncul.

| Frame (30 fps) | Visual | Audio |
|---|---|---|
| f0 | Scene lengkap: background gelap + kabut + vignette. Kamera *punch* scale 1.10, meluruh ke 1.00 dalam 12 frame (`Easing.out(Easing.cubic)`). Grain "static burst" opacity 0.35. **Flash #1** (dijadwalkan, prioritas 2). | `boom()` versi mini (gain -6 dB) + `static(0.25)` tepat di t=0. Drone musik sudah berbunyi penuh (fade-in 50 ms, bukan 1 dtk). |
| f0–f8 | Teks hook bergetar: translateX acak ±6 px, chromatic aberration 8 px turun ke 2 px. Tag kecil "⚠ FAKTA SERAM" muncul berkedip pelan (opacity noise 0.6–1, bukan on/off). | Ekor static. |
| f0–f16 | Hook diketik huruf per huruf, **1,5 karakter/frame** (hook 24 karakter selesai di f16 ≈ 0,53 dtk) dengan kursor "▌". | |
| f4–f18 | Emoji segmen 0 muncul dari gelap (`emoji_fx:"rise"`, lihat §2.4). | |
| f6 | Grain kembali ke opacity 0.10. | |
| f8 (0,25 dtk) | | Narasi mulai. `LEAD` horor = **0.25 dtk** (sekarang 0.3). |
| f8–f30 | Karaoke kata pertama tampil. Push-in pelan mulai berjalan. | Kalimat pertama berisi ancaman atau kata "kamu" ("Setiap malam, ada yang merayap di wajahmu."). |

Rumus copy hook (≤ 26 karakter, HURUF BESAR, langsung menyasar penonton):
- `ADA YANG TINGGAL DI WAJAHMU` (tungau Demodex)
- `KAMU PERNAH LUMPUH SAAT TIDUR?` (sleep paralysis)
- `6 JUTA ORANG DI BAWAH PARIS` (katakombe)
Hindari kata "hantu asli" atau "terbukti" untuk klaim supranatural.

### 1.2 Pacing

- Durasi target 32–42 dtk, total `say` sekitar 420–520 karakter.
- Narasi lebih pelan dan tenang daripada gaya ceria. ElevenLabs: `speed 0.95`, `stability 0.55`, `style 0.2` (dibuat override-able lewat field `voice` di JSON). Jangan memakai suara "hantu" yang karikatural; ketegangan datang dari mix audionya.
- Panjang segmen 3–6 dtk. Kelompok karaoke **2–3 kata** (sekarang 4) supaya terasa lebih berat.
- **Aturan 2 detik:** harus ada perubahan visual minimal setiap 2 dtk, misalnya ganti kelompok kata, kedip lampu, glitch kata kunci, efek emoji, transisi, atau perubahan kamera. Scene horor yang statis membuat penonton menggeser.
- `GAP` antar kalimat horor **0.25 dtk** (sekarang 0.35). Jeda panjang hanya di tempat yang dipilih (§1.3).

### 1.3 Jeda hening

Hening adalah senjata utama, tapi hening yang terlalu panjang menurunkan retensi.
- Maksimal **2 jeda hening** per video:
  1. **Sebelum reveal** (segmen 1): `pause_before: 0.6`.
  2. **Sebelum klimaks** (fakta terakhir, sasaran teaser): `pause_before: 0.8`, didahului riser lalu `silence_drop`.
- Satu jeda tidak lebih dari 1,0 dtk, dan total hening ≤ 1,5 dtk per video.
- "Hening" artinya musik dan ambience turun ke 0 (lewat `silence_drop`). Grain dan kabut **tetap bergerak** supaya layar tidak terlihat freeze.

### 1.4 Jump-scare yang aman

Anatomi scare **besar** (sekali saja, di awal fakta klimaks; waktunya `t_hit` diambil dari `events` audio):

| Waktu | Visual | Audio |
|---|---|---|
| t_hit − 2,3 → t_hit − 0,5 | Push-in makin cepat (scale +0.04), kedip lampu 1 kali | `riser(1.8)` |
| t_hit − 0,5 → t_hit | Lampu "mati": overlay hitam 0.5, emoji lama fade out, handheld berhenti (diam itu mencekam) | `silence_drop(0.5)`: semua musik dan ambience = 0 |
| t_hit (f0 scare) | Emoji klimaks langsung terang di scale 1.25 → 1.0 (10 frame). Kamera punch +0.14 (attack 2 frame, decay 14 frame) + shake 22 px meluruh dalam 10 frame. Kilat putih 0.35 → 0 dalam 6 frame **atau** denyut vignette merah 0.25 (pilih satu). **Flash prioritas 3.** | `boom()` 0 dB |
| t_hit → +2,5 dtk | Grain 0.14, karaoke lanjut seperti biasa | `tinnitus(2.5)`, musik kembali dari -6 dB lalu naik ke 0 dB dalam 4 dtk |

Scare **mini** (di reveal segmen 1): punch +0.06, shake 8 px, denyut vignette merah 0.2, tanpa kilat putih. Audio: `boom` -6 dB.

Larangan: wajah atau mata realistis yang muncul tiba-tiba, darah, teriakan, scare di 3 dtk terakhir (merusak loop), atau dua scare berjarak < 8 dtk.

### 1.5 Struktur dan timeline contoh (7 segmen, ±38 dtk)

| Seg | Peran | ± Waktu | visual default | sfx default |
|---|---|---|---|---|
| 0 | HOOK | 0,0–3,5 | bg fog, emoji rise, camera push | boom mini + static @0, drone |
| 1 | REVEAL | 4,1–6,0 (pause_before 0.6) | transition blackout, scare mini, emoji eye | whisper reverse di gap_before, boom -6 @start |
| 2 | FAKTA 1 | 6,3–11,5 | cut, handheld | heartbeat under 60 bpm |
| 3 | FAKTA 2 (+teaser) | 11,8–17,5 | glitch | static @start, creak @end |
| 4 | FAKTA 3 | 17,8–23,5 | creep | heartbeat under 70→95 bpm |
| 5 | KLIMAKS | 24,3–31,5 (pause_before 0.8) | blackout, scare big | riser + silence + boom + tinnitus |
| 6 | CTA / loop | 31,8–37,5 | glitch, still | static @start, drone fade; 0,4 dtk terakhir static yang "menyambung" ke frame 0 |

Loop: frame terakhir harus mirip frame 0 (gelap + static), dan kalimat CTA bisa diakhiri ke arah hook ("...dan malam ini, mereka keluar lagi.") supaya penonton menonton ulang.

---

## 2. Visual (CSS/SVG/React)

### 2.1 Palet

Preset dipilih lewat `theme.preset`. Field `bg1/bg2/accent/hl` tetap dipakai supaya kompatibel dengan tipe yang sudah ada.

| Token | `darah` (default) | `cctv` | `dingin` |
|---|---|---|---|
| bg1 (atas) | `#050507` | `#030805` | `#04060c` |
| bg2 (bawah) | `#1a0608` | `#0c1f12` | `#0d1a2b` |
| accent (garis, label, progress) | `#b3121b` | `#3dff7a` | `#5d8bb5` |
| hl (kata aktif karaoke) | `#ff3b3b` | `#c8ff4d` | `#bfe3ff` |
| key (kata kunci non-aktif) | `#ffd9a0` | `#e8ffd0` | `#e6f0ff` |
| fog | `#8a8f98` | `#6f8f78` | `#9fb3c8` |
| bone (teks utama) | `#e8e2d0` | `#d8e8d8` | `#e2e8f0` |
| muted | `#9a948a` | `#7f9a85` | `#8a96a8` |

Kontras: `#ff3b3b` di atas `#050507` sekitar 5,3:1. Ditambah stroke hitam 3 px, aman dibaca di layar HP.
Background: `linear-gradient(180deg, bg1 0%, bg1 35%, bg2 100%)`, sudutnya statis. Gradien yang berayun (seperti sekarang) terasa terlalu ceria.

### 2.2 Layout dan safe zone

Overlay UI Shorts menutupi kira-kira y > 1500 (judul, channel, musik) dan kolom kanan x > 920 pada y 900–1700 (tombol). Semua teks harus berada di x 60–900 (caption boleh simetris 70–1010 asalkan di atas y 1500) dan y 0–1500.

| Elemen | Posisi |
|---|---|
| Progress bar | y 0, tinggi 6 px |
| Hook (setelah mengecil jadi header) | top 110 |
| Hook (besar, detik 0–3) | top 200 |
| Label segmen | top 430 |
| Emoji | top 560, font-size 340 |
| Karaoke | top 1060–1340 |
| Teaser | top 1390 |
| (Dihapus) titik nomor segmen di bottom 300 | sekarang ada di zona UI. Ganti dengan penghitung "2/4" kecil di label |

### 2.3 Lapisan background (urutan z dari bawah)

1. **Gradien** (2.1).
2. **Lampu atas**: `radial-gradient(ellipse 900px 700px at 50% -5%, rgba(255,220,180,0.10), transparent 70%)`. Opacity-nya ikut kedip lampu (2.3.6).
3. **Kabut** (`<Fog>`): 3 elips radial-gradient besar, tanpa CSS blur (mahal saat render).
   ```tsx
   const hexA = (hex: string, a: number) => hex + Math.round(a * 255).toString(16).padStart(2, '0');
   const FOG = [
     {y: 1300, w: 1900, h: 760, p: 17, a: 0.18},
     {y: 1560, w: 2100, h: 820, p: 23, a: 0.22},
     {y: 420,  w: 1600, h: 600, p: 29, a: 0.08},
   ];
   export const Fog: React.FC<{color: string}> = ({color}) => {
     const t = useCurrentFrame() / 30;
     return <AbsoluteFill style={{pointerEvents: 'none'}}>{FOG.map((l, i) => {
       const x = 540 + Math.sin((2 * Math.PI * t) / l.p + i * 2.1) * 260;
       const y = l.y + Math.sin((2 * Math.PI * t) / (l.p * 1.7) + i) * 40;
       return <div key={i} style={{position: 'absolute', left: x - l.w / 2, top: y - l.h / 2, width: l.w, height: l.h,
         background: `radial-gradient(ellipse at center, ${hexA(color, l.a)} 0%, transparent 70%)`}} />;
     })}</AbsoluteFill>;
   };
   ```
4. **(Konten + kamera)**: lihat 2.10.
5. **Vignette**: `radial-gradient(ellipse at 50% 45%, transparent ${inner}%, rgba(0,0,0,0.65) 75%, rgba(0,0,0,0.95) 100%)`. Nilai `inner` 35, turun ke 30 sesaat (8 frame) di setiap event `heartbeat` agar vignette ikut "bernapas" dengan detak jantung. Denyut merah scare memakai `radial-gradient(... transparent 45%, rgba(179,18,27,α) 100%)` dengan α ≤ 0.25.
6. **Film grain** (`<FilmGrain>`): SVG feTurbulence, seed berganti tiap 2 frame, dirender 540x960 lalu di-scale 2x agar ringan.
   ```tsx
   export const FilmGrain: React.FC<{opacity: number}> = ({opacity}) => {
     const seed = Math.floor(useCurrentFrame() / 2) % 97;
     return <AbsoluteFill style={{pointerEvents: 'none', mixBlendMode: 'overlay', opacity}}>
       <svg width={540} height={960} style={{transform: 'scale(2)', transformOrigin: '0 0'}}>
         <filter id={`grain${seed}`}>
           <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={seed} stitchTiles="stitch" />
           <feColorMatrix type="saturate" values="0" />
         </filter>
         <rect width="100%" height="100%" filter={`url(#grain${seed})`} />
       </svg>
     </AbsoluteFill>;
   };
   ```
   Opacity normal 0.10, setelah scare 0.14, saat static burst 0.35 (maksimal 6 frame dan lewat planner). Jika waktu render naik > 30%, pakai fallback: 4 layer grain dengan seed tetap yang opacity-nya dirotasi per frame.
7. **Scanline / VHS** (`<Scanlines>`): `repeating-linear-gradient(0deg, rgba(0,0,0,0.22) 0 2px, transparent 2px 4px)` dengan opacity 0.5 (preset `cctv`: 0.9), ditambah pita terang setinggi 180 px yang turun 300 px/dtk (`rgba(255,255,255,0.04)`, posisi `(frame*10) % 2100 - 180`). Di mode `bg:"cctv"` tambahkan teks "REC ●" dan timestamp palsu "03:13:07" yang berjalan (Inter 700, 34 px, bone, kiri atas 60/60). Titik ● berkedip 1 Hz; elemennya kecil, jadi bukan flash.
8. **Overlay flash/blackout** (2.9, 2.11).

#### 2.3.6 Kedip lampu

```ts
import {random} from 'remotion';
export type Flicker = {frame: number; len: number};
export function planFlicker(total: number, seed: string): Flicker[] {
  const out: Flicker[] = []; let f = 45, i = 0;
  while (f < total - 30) {
    out.push({frame: f, len: 2 + Math.floor(random(`${seed}-l${i}`) * 3)});   // 2–4 frame
    f += Math.round(45 + random(`${seed}-g${i}`) * 75); i++;                     // jarak 1,5–4 dtk
  }
  return out;
}
```
Saat kedip, lampu atas ×0.2 dan overlay hitam 0.30. Frame kedip ikut dimasukkan ke `planFlashes` (prioritas 0); kedip yang ditolak planner tidak ditampilkan. Kedip juga dipakai sebagai "perubahan visual" untuk aturan 2 detik.

### 2.4 Perlakuan emoji

Dasar untuk semua emoji (tanpa bob atau rotasi ceria):
```ts
filter: 'grayscale(0.8) sepia(0.2) brightness(0.75) contrast(1.25) drop-shadow(0 0 24px rgba(255,20,20,0.55)) drop-shadow(0 30px 40px rgba(0,0,0,0.9))'
transform: `translateY(${Math.sin(frame / 45) * 6}px)`    // melayang pelan
```
Untuk preset `cctv`/`dingin`, glow memakai warna accent (rgba dari hex accent, alpha 0.5).

| `emoji_fx` | Rumus (local = frame sejak awal segmen) |
|---|---|
| `rise` (default) | 0–18 f: `brightness` 0 → 0.75, scale 0.9 → 1, translateY 40 → 0, `Easing.out(Easing.cubic)`. `WebkitMaskImage: radial-gradient(circle, #000 ${r}%, transparent ${r+20}%)` dengan r 0 → 80 (muncul dari gelap) |
| `shake` | getar terus-menerus: x = (random(`sx${frame}`) − 0.5)·6 px, y = (random(`sy${frame}`) − 0.5)·4 px |
| `flicker` | opacity × 0.25 saat event kedip lampu; di luar itu 1 |
| `eye` (untuk 👁️ 🌑) | buka: scaleY 0.05 → 1 dalam 8 f; satu kedipan di tengah segmen (scaleY → 0.1 → 1 dalam 6 f) |
| `static` | 6 f pertama: 2 salinan emoji opacity 0.5 offset ±8 px dengan `mixBlendMode:'screen'` + `clipPath: inset(${a}% 0 ${b}% 0)` acak per frame, lalu normal |

Emoji yang disarankan: 👁️ 🕯️ 🌑 🏚️ 👻 💀 🕷️ 🦇 🌫️ 🪞 🚪 ⏳ 🧠 📻 🔦 🦠 🕳️. Daftar hitam ada di §0.

### 2.5 Tipografi karaoke (`HorrorKaraoke`)

- Font Inter 900, uppercase, `letterSpacing: 1`, font-size 88 (kelompok 2–3 kata). Batas lebar 900.
- Masuk kelompok: tidak memakai spring memantul. Opacity 0 → 1 dalam 4 frame, `filter: blur(6px)` → 0, translateY 10 → 0.
- Warna:
  - kata belum diucapkan: `bone` opacity 0.55
  - kata sudah diucapkan: `bone` opacity 1
  - **kata aktif**: `hl` (`#ff3b3b`), scale 1.06, glow
  - kata kunci (KATA BESAR di `show`) saat tidak aktif: `key` (`#ffd9a0`)
- Stroke `WebkitTextStroke: '3px rgba(0,0,0,0.9)'`, `paintOrder: 'stroke fill'`.
- Chromatic aberration ringan yang selalu menyala:
  ```ts
  textShadow: `-${ca}px 0 rgba(255,0,60,0.55), ${ca}px 0 rgba(0,220,255,0.45), 0 0 18px rgba(255,0,0,${active ? 0.45 : 0})`
  ```
  `ca = 2`. Saat kata kunci mulai diucapkan: `ca = 7` selama 3 frame + translateX acak ±5 px (mikro-glitch, area kecil sehingga bukan flash).
- Kelompok dipotong di tanda baca atau setelah 3 kata (sekarang 4).

### 2.6 Hook banner horor (`HorrorHook`)

- Tag di atasnya: "⚠ FAKTA SERAM", Inter 800, 34 px, `letterSpacing: 8`, warna accent, opacity noise 0.6–1 per frame (`0.6 + 0.4*random(frame)`), bukan on/off.
- Kotak: background `rgba(5,5,7,0.88)`, border `3px solid accent`, `borderRadius: 6` (tajam), padding 20/36, **tanpa rotasi**, boxShadow `0 0 40px ${accent}55`.
- Teks: bone, 900, font-size `Math.min(92, Math.floor(1450 / hook.length))`, diketik `Math.floor(frame * 1.5)` karakter, kursor "▌" berkedip 2 Hz sampai selesai (elemen kecil).
- f0–f8: jitter X ±6 px, chromatic aberration 8 → 2 px.
- Mengecil jadi header memakai logika `hookShrink` yang sudah ada (scale 1 → 0.62, top 200 → 110). Di mode header, opacity "bernapas" 0.85–1 (sin, periode 3 dtk).

### 2.7 Teaser horor

- Teks contoh: "Fakta terakhir paling ngeri…" (titik-titik dianimasikan, 1 titik per 10 frame).
- Gaya: bone di atas `rgba(5,5,7,0.9)`, `borderBottom: 4px solid accent`, radius 4, font 50/900.
- Masuk: opacity `min(1, local/10) * (0.6 + 0.4*random(frame))` selama 10 frame pertama, scale 0.96 → 1 (creep). Tanpa spring.
- Posisi top 1390. Durasi tetap 2,8 dtk (logika yang sudah ada). SFX: `whisper(reverse=true)` di `teaser.from`.

### 2.8 Progress bar dan label

- Progress bar: tinggi 6 px, warna accent, `boxShadow: 0 0 12px accent`, ujung depan 16 px lebih terang (`hl`). Saat event `heartbeat`, tinggi 6 → 9 px selama 6 frame.
- Label segmen ("FAKTA #2 · 2/4"): tanpa pill. Inter 800, 44 px, `letterSpacing: 6`, warna accent, diketik 2 karakter/frame, `textShadow: 0 0 14px accent`.

### 2.9 Transisi antar segmen (`visual.transition`)

Batas segmen adalah `timings[i].start`. Jeda `pause_before` ada di antara `timings[i-1].end` dan `timings[i].start`.

| Nilai | Implementasi |
|---|---|
| `cut` (default fakta → fakta) | hard cut. Push-in kamera di-reset tepat di potongan |
| `blackout` | overlay hitam: 0 → 1 dalam 3 f yang berakhir di `prev.end`, ditahan selama jeda, lalu 1 → 0 dalam 8 f mulai `next.start − 2 f`. Scene gelap → hitam → gelap, jadi bukan flash |
| `glitch` | 4 frame berpusat di `next.start`: filter `url(#rgbsplit)` dengan dx 12 → 0 pada wrapper kamera, translateX acak ±30 px, 3–5 bar horizontal (tinggi 6–40 px, warna hitam atau accent, y acak lewat `random()`), scanline opacity 1. Frame glitch dimasukkan ke planner (prioritas 1); jika ditolak, turun menjadi `cut`. SFX static di waktu yang sama |
| `creep` | tanpa efek potong. Konten baru mulai di scale 0.97 lalu bergabung dengan push-in |

Filter RGB split (sekali saja di root, dx diisi dari state frame):
```tsx
<svg width={0} height={0} style={{position: 'absolute'}}>
  <filter id="rgbsplit" x="-5%" y="0" width="110%" height="100%" colorInterpolationFilters="sRGB">
    <feColorMatrix in="SourceGraphic" type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="r" />
    <feOffset in="r" dx={d} dy={0} result="r2" />
    <feColorMatrix in="SourceGraphic" type="matrix" values="0 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 1 0" result="gb" />
    <feOffset in="gb" dx={-d} dy={0} result="gb2" />
    <feBlend in="r2" in2="gb2" mode="screen" />
  </filter>
</svg>
```
Filter ini hanya dipasang pada frame glitch karena biayanya mahal.

### 2.10 Kamera virtual (`useCamera`)

Wrapper membungkus gradien, kabut, emoji, label, hook, dan karaoke. Grain, vignette, scanline, dan overlay flash/blackout berada **di luar** kamera (menempel di layar). Overscan dasar scale 1.05 supaya tepi frame tidak terlihat saat kamera bergeser.

```ts
const t = frame / fps;
// push-in per segmen
const push = mode === 'still' ? 0 : interpolate(local, [0, segFrames], [0, 0.06], {extrapolateRight: 'clamp', easing: Easing.inOut(Easing.quad)});
// handheld halus (frekuensi tidak saling kelipatan supaya tidak terasa berulang)
const hh = mode === 'handheld' || mode === 'push' ? (mode === 'handheld' ? 1 : 0.5) : 0;
const x = hh * (4 * Math.sin(2 * Math.PI * 0.31 * t) + 2.5 * Math.sin(2 * Math.PI * 0.83 * t + 1.3));
const y = hh * (3 * Math.sin(2 * Math.PI * 0.47 * t + 0.7) + 2 * Math.sin(2 * Math.PI * 1.13 * t));
const rot = hh * 0.35 * Math.sin(2 * Math.PI * 0.21 * t);
// punch dari event scare (frame dari props.events)
const d = frame - scareFrame;                       // ≥ 0 setelah scare
const amp = big ? 0.14 : 0.06, sh = big ? 22 : 8;
const punch = d < 0 ? 0 : d < 2 ? amp * (d / 2) : amp * Math.exp(-(d - 2) / 5);
const shake = d >= 0 && d < 10 ? (random(`k${frame}`) - 0.5) * 2 * sh * (1 - d / 10) : 0;
// hook: punch 0.10 meluruh di f0–f12
transform = `translate(${x + shake}px, ${y + shake * 0.6}px) rotate(${rot}deg) scale(${1.05 + push + punch + hookPunch})`;
```
Ini menggantikan `shake`/`flash` putih 0.85 yang ada sekarang di frame 0–12.

### 2.11 Penjadwal flash (`src/horror/safety.ts`)

```ts
export const MIN_FLASH_GAP = 12;     // frame @30fps -> maks 2,5 flash/dtk (< batas WCAG 3/dtk)
export const MAX_FLASH_TOTAL = 6;
export const FLASH_WHITE_MAX = 0.35;
export const RED_OVERLAY_MAX = 0.25;
export type FlashCand = {frame: number; prio: number; id: string}; // prio: 3 scare besar, 2 hook/scare mini, 1 glitch, 0 kedip
export function planFlashes(c: FlashCand[], maxTotal = MAX_FLASH_TOTAL): Set<string> {
  const ok: FlashCand[] = [];
  for (const x of [...c].sort((a, b) => b.prio - a.prio || a.frame - b.frame)) {
    if (ok.length >= maxTotal) break;
    if (ok.every((y) => Math.abs(y.frame - x.frame) >= MIN_FLASH_GAP)) ok.push(x);
  }
  return new Set(ok.map((x) => x.id));
}
```
Dihitung sekali di level komposisi (`useMemo`), lalu setiap komponen hanya menggambar flash yang `id`-nya lolos. Event apa pun yang durasi efeknya > 6 frame tidak boleh memakai kilat.

---

## 3. Audio (numpy/scipy, `SR = 48000`)

Semua resep di bawah sudah diuji jalan (numpy + scipy). Level yang disebut adalah **peak dBFS sebelum master**, dengan asumsi puncak narasi -3 dBFS. Normalisasi narasi: setiap potongan ElevenLabs di-scale ke peak -3 dBFS (sekarang 0.9 ≈ -1 dBFS).

### 3.1 Helper

```python
from scipy.signal import butter, sosfilt, resample_poly
from scipy.ndimage import minimum_filter1d, uniform_filter1d
db = lambda d: 10 ** (d / 20)
mtof = lambda n: 440 * 2 ** ((n - 69) / 12)
def _sos(kind, f, o=2): return butter(o, f, btype=kind, fs=SR, output="sos")
def lp(x, f, o=2): return sosfilt(_sos("lowpass", f, o), x)
def hp(x, f, o=2): return sosfilt(_sos("highpass", f, o), x)
def bp(x, lo, hi, o=2): return sosfilt(_sos("bandpass", [lo, hi], o), x)
def peak_to(x, dbfs): return x / (np.abs(x).max() + 1e-12) * db(dbfs)
def fade(x, a=0.01, r=0.05):
    e = np.ones(len(x)); na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return x * e
def osc(freq, t):  # sinus dengan frekuensi konstan atau array (glide)
    return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(freq, t.shape)) / SR)
```

### 3.2 Musik latar `horror_music(dur, seed, root=28)`

`root` adalah nada MIDI: 28 = E1 (41,2 Hz), alternatif 29 (F1) atau 33 (A1), dipilih dari `seed`. Empat lapisan:

| Lapisan | Resep | Peak |
|---|---|---|
| L1 sub drone | sin(f0) + sin(f0 + 0.2 Hz) (beating 0,2 Hz) + 0.5·lowpass 260 Hz dari "saw" (harmonik 1–8, amplitudo 1/k). Amplitudo LFO 0,07 Hz kedalaman 30% | -18 dBFS |
| L2 cluster disonan | nada root+12 (oktaf, 0 dB), root+13 (minor 2nd, -4 dB), root+18 (tritone, -6 dB). Tiap nada 2 osilator detune ±8 cent; LFO amplitudo acak 0,03–0,11 Hz; fade-in 4 dtk | -28 dBFS |
| L3 angin | white noise → bandpass 200–800 Hz, LFO amplitudo 0,05 Hz (0.6 ± 0.4) | -32 dBFS |
| L4 lonceng fals (opsional `music.bell`) | tiap 6–9 dtk: nada skala frigia oktaf +4 dari root, ditala **-30 cent** (sumbang), parsial inharmonik ×1, ×2.76 (0.4), ×5.4 (0.2), decay exp(-1.6t), panjang 3 dtk | -30 dBFS |

```python
def horror_music(dur, seed, root=28, bell=True):
    rng = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR; f0 = mtof(root)
    saw = sum(np.sin(2*np.pi*f0*k*t) / k for k in range(1, 9))
    d1 = np.sin(2*np.pi*f0*t) + np.sin(2*np.pi*(f0+0.2)*t) + 0.5*lp(saw, 260)
    d1 = peak_to(d1 * (1 - 0.3*(0.5+0.5*np.sin(2*np.pi*0.07*t + rng.random()*6))), -18)
    cl = np.zeros(n)
    for semi, lvl in [(12, 0), (13, -4), (18, -6)]:
        f = mtof(root + semi); lfo = 0.5 + 0.5*np.sin(2*np.pi*rng.uniform(0.03, 0.11)*t + rng.random()*6)
        cl += db(lvl) * lfo * (np.sin(2*np.pi*f*2**(8/1200)*t) + np.sin(2*np.pi*f*2**(-8/1200)*t))
    cl = peak_to(cl * np.minimum(1, t/4.0), -28)
    air = bp(rng.standard_normal(n), 200, 800) * (0.6 + 0.4*np.sin(2*np.pi*0.05*t + rng.random()*6))
    air = peak_to(air, -32)
    bellb = np.zeros(n); pos = rng.uniform(3, 5)
    while bell and pos < dur - 3:
        fb = mtof(root + 48 + rng.choice([0, 1, 3, 5, 7, 8, 10])) * 2**(-30/1200)
        tt = np.arange(3*SR) / SR; s = int(pos*SR)
        tone = sum(a*np.sin(2*np.pi*fb*r*tt) for r, a in [(1, 1), (2.76, .4), (5.4, .2)])
        seg = tone * np.exp(-tt*1.6) * (1 - np.exp(-tt*300)); e = min(n, s+len(tt)); bellb[s:e] += seg[:e-s]
        pos += rng.uniform(6, 9)
    if bellb.any(): bellb = peak_to(bellb, -30)
    env = np.clip(np.minimum(t/0.05, (dur - t)/1.5), 0, 1)   # sudah penuh sejak frame 0
    return (d1 + cl + air + bellb) * env
```
Kembalikan juga per-lapisan (`d1+cl+bell` = bus musik, `air` = bus ambience) supaya ducking-nya bisa dibedakan.

### 3.3 Riser `riser(length=2.0)`

Glide sinus 110 → 880 Hz eksponensial (+ kuint ×1.5 pada -6 dB), ditambah noise yang di-crossfade dari band 300–1200 Hz ke 2000–7000 Hz. Amplitudo naik dengan kurva x³, peak -10 dBFS. **Diakhiri potongan keras tanpa fade-out**; potongan itulah yang membuka `silence_drop`.
```python
def riser(length=2.0, seed=3):
    n = int(length*SR); t = np.arange(n)/SR; x = t/length; z = np.random.default_rng(seed).standard_normal(n)
    glide = osc(110*8**x, t) + 0.5*osc(165*8**x, t)
    nz = (1-x)*bp(z, 300, 1200) + x*bp(z, 2000, 7000)
    return peak_to(fade((0.6*glide + nz) * x**3, 0.05, 0.0), -10)
```

### 3.4 SFX

| SFX | Parameter | Durasi | Peak |
|---|---|---|---|
| `heartbeat(beats, bpm0, bpm1)` | "lub" 58 Hz 0,25 dtk + "dub" 48 Hz 0,22 dtk (amp 0.7) berjarak 0,28 dtk. Pitch turun 40% (`f0*(0.6+0.4e^{-25t})`), envelope `(1-e^{-400t})e^{-18t}`, LP 180 Hz + 0.35·tanh(3x) untuk harmonik di speaker HP. bpm interpolasi linear (mis. 60 → 95 menuju klimaks) | beats·60/bpm + 0,8 | -14 |
| `whisper(dur, seed, reverse)` | noise → BP 1800–6500 Hz + BP 700–1200 Hz (-10 dB). Envelope "suku kata": bump Hann 80–200 ms setiap 120–250 ms (~5/dtk), amplitudo 0.4–1. Tidak ada kata yang bisa dipahami. `reverse=True` = bisikan terbalik | 1,6 | -26 |
| `static(dur)` | white noise × gating acak per 5 ms (0.2–1) + crackle ±4 Poisson ~200/dtk, sample-hold decimate ×6, bitcrush 4-bit (`round(x*8)/8`), HP 300 Hz, LP 8 kHz | 0,15–0,3 | -20 |
| `boom(dur)` | sinus glide `35 + 60e^{-8t}` Hz, attack 2 ms, decay e^{-2.5t}, + klik noise 20 ms LP 2 kHz (-12 dB), saturasi `tanh(2x)` agar ada energi 100–300 Hz (speaker HP tidak bisa memutar < 80 Hz), fade-out 0,3 dtk | 1,8 | -3 |
| `creak(dur)` | deret impuls dengan laju 25–65 tik/dtk (random walk di-LP 3 Hz), lewat 3 resonator BP sempit (±3%) di 620 Hz (1.0), 1340 Hz (0.7), 2780 Hz (0.4), envelope `sin(πt/dur)^0.5` | 1,2 | -20 |
| `tinnitus(dur, f)` | sinus 7000 Hz + vibrato fase 0.3 rad @3 Hz, fade-in 0,3 dtk, fade-out 1,5 dtk | 2,5 | **-34** |
| `silence_drop` | bukan suara, tapi operasi gain pada bus musik + ambience (3.5) | 0,4–0,8 | — |

```python
def thump(f0, dur, amp):
    t = np.arange(int(dur*SR))/SR
    return amp*(1-np.exp(-t*400))*np.exp(-t*18)*osc(f0*(0.6+0.4*np.exp(-t*25)), t)

def heartbeat(beats=4, bpm0=60, bpm1=60):
    on = [0.0]
    for k in range(1, beats): on.append(on[-1] + 60/(bpm0 + (bpm1-bpm0)*k/max(1, beats-1)))
    y = np.zeros(int((on[-1]+0.8)*SR)); lub, dub = thump(58, .25, 1.0), thump(48, .22, .7)
    for o in on:
        for snd, off in [(lub, 0), (dub, .28)]:
            s = int((o+off)*SR); y[s:s+len(snd)] += snd
    y = lp(y, 180); return peak_to(y + 0.35*np.tanh(3*y), -14), on   # kembalikan onset untuk event visual

def whisper(dur=1.6, seed=5, reverse=False):
    rng = np.random.default_rng(seed); n = int(dur*SR); z = rng.standard_normal(n)
    hiss = bp(z, 1800, 6500) + db(-10)*bp(z, 700, 1200); env = np.zeros(n); pos = 0.05
    while pos < dur - 0.1:
        L = int(rng.uniform(.08, .2)*SR); s = int(pos*SR); e = min(n, s+L)
        env[s:e] += rng.uniform(.4, 1)*np.hanning(L)[:e-s]; pos += rng.uniform(.12, .25)
    y = fade(hiss*env, .05, .2); return peak_to(y[::-1] if reverse else y, -26)

def static(dur=0.3, seed=7):
    rng = np.random.default_rng(seed); n = int(dur*SR); x = rng.standard_normal(n)
    blk = int(.005*SR); x *= np.repeat(rng.uniform(.2, 1, n//blk+1), blk)[:n]
    x[rng.random(n) < 200/SR] += rng.choice([-4, 4])
    x = np.repeat(x[::6], 6)[:n]; x = np.round(np.clip(x/4, -1, 1)*8)/8
    return peak_to(fade(lp(hp(x, 300), 8000), .003, .03), -20)

def boom(dur=1.8, seed=9):
    rng = np.random.default_rng(seed); n = int(dur*SR); t = np.arange(n)/SR
    body = osc(35 + 60*np.exp(-t*8), t)*(1-np.exp(-t*500))*np.exp(-t*2.5)
    click = np.zeros(n); m = int(.02*SR); click[:m] = lp(rng.standard_normal(m), 2000)*np.linspace(1, 0, m)
    return peak_to(fade(np.tanh(2*(body + db(-12)*click)), 0, .3), -3)

def creak(dur=1.2, seed=11):
    rng = np.random.default_rng(seed); n = int(dur*SR); t = np.arange(n)/SR
    w = lp(np.cumsum(rng.standard_normal(n)), 3); w -= w.min()
    rate = 25 + 40*w/(np.ptp(w)+1e-9); ph = np.cumsum(rate)/SR
    imp = np.zeros(n); imp[np.nonzero(np.diff(np.floor(ph)))[0]] = 1
    y = sum(a*bp(imp, f*.97, f*1.03) for f, a in [(620, 1), (1340, .7), (2780, .4)])
    return peak_to(fade(y*np.sin(np.pi*t/dur)**.5, .02, .1), -20)

def tinnitus(dur=2.5, f=7000):
    t = np.arange(int(dur*SR))/SR
    return peak_to(fade(np.sin(2*np.pi*f*t + .3*np.sin(2*np.pi*3*t)), .3, 1.5), -34)
```

### 3.5 Silence drop dan ducking

```python
def silence_drop(bus, t_hit, length=0.5, ramp=0.04, recover=4.0):
    """Bus musik/ambience -> 0 selama `length` dtk sebelum t_hit, kembali di -6 dB lalu naik ke 0 dB dalam `recover` dtk."""
    t = np.arange(len(bus))/SR; ts = t_hit - length
    before = np.clip(1 - (t - ts)/ramp, 0, 1)
    after = np.clip((t - t_hit)/0.3, 0, 1) * (db(-6) + (1 - db(-6))*np.clip((t - t_hit - 0.3)/recover, 0, 1))
    bus *= np.where(t < t_hit, before, after); return bus

def duck_env(voice, depth_db=-9, att=0.015, rel=0.3, thr=0.02):
    """Sidechain dari narasi; dihitung di 1 kHz supaya loop Python cepat (<1 dtk untuk 45 dtk audio)."""
    x = np.convolve((np.abs(voice) > thr).astype(float), np.ones(480)/480, "same")[::48]
    a, r = np.exp(-1/(att*1000)), np.exp(-1/(rel*1000)); v = 0.0; e = np.zeros_like(x)
    for i, s in enumerate(x):
        c = a if s > v else r; v = c*v + (1-c)*s; e[i] = v
    e = np.interp(np.arange(len(voice)), np.arange(len(x))*48, e)
    return 1 - (1 - db(depth_db))*np.clip(e*1.5, 0, 1)
```

Aturan ducking per bus:

| Bus | Isi | Duck saat narasi |
|---|---|---|
| voice | narasi ElevenLabs | — (referensi, peak -3 dBFS) |
| music | drone L1 + cluster L2 + lonceng L4 + riser | -9 dB (attack 15 ms, release 300 ms) |
| ambience | angin L3 | -6 dB |
| under | heartbeat | -4 dB |
| hits | boom, static, creak, whisper, tinnitus | tidak di-duck. **whisper dan creak hanya boleh ditempatkan di jeda** (scheduler menggeser ke gap terdekat jika menabrak kata) |

`silence_drop` dikenakan pada bus music + ambience + under, bukan pada voice dan hits.

### 3.6 Mixing dan master (target -14 LUFS, -1 dBTP)

```
mix = voice + music*duck(-9) + ambience*duck(-6) + under*duck(-4) + hits
master: HP 30 Hz orde 4 -> normalisasi -14 LUFS (pyloudnorm) -> limiter lookahead 5 ms, ceiling -1.3 dBFS -> ulang 3x -> cek true peak (oversample 4x) ≤ -1 dBTP
```
```python
def limiter(x, ceil_db=-1.0, look=0.005):
    g = np.minimum(1, db(ceil_db - 0.3)/(np.abs(x) + 1e-9)); w = int(look*SR)
    return x * uniform_filter1d(minimum_filter1d(g, 2*w+1), w)

def master(mix, target=-14.0):
    import pyloudnorm as pyln
    mix = hp(mix, 30, 4); meter = pyln.Meter(SR)
    for _ in range(3):
        mix = limiter(mix * db(target - meter.integrated_loudness(mix)))
    tp = 20*np.log10(np.abs(resample_poly(mix, 4, 1)).max())
    assert tp <= -0.9, f"true peak {tp:.2f}"
    return mix
```
(Diuji: mix 40 dtk dengan boom memberi -14,00 LUFS, TP -1,07 dBTP.)

Level relatif yang dipakai (dB terhadap puncak narasi):

| Elemen | Level | Catatan |
|---|---|---|
| Narasi | 0 | peak -3 dBFS |
| Drone/musik saat ada narasi | sekitar -24 (peak -18, duck -9 → efektif ≈ -27 dBFS) | narasi harus selalu jelas |
| Musik saat jeda tanpa narasi | -15 | |
| Heartbeat | -11 (peak -14) | di-duck -4 saat narasi |
| Static | -17 | |
| Creak | -17 | hanya di jeda |
| Whisper | -23 | hanya di jeda |
| Riser (puncak) | -7 | |
| Boom besar | 0 (peak -3) | boom mini -6 |
| Tinnitus | -31 | |

Pemeriksaan: loudness jangka pendek narasi di tengah video harus berada di -15 sampai -17 LUFS. Jika limiter memotong boom lebih dari 4 dB (bandingkan peak sebelum dan sesudah), turunkan gain boom 3 dB. Render Remotion: tambahkan `--audio-bitrate=256k` di `produce.sh`. WAV ditulis 48 kHz 16-bit (cukup; 24-bit opsional).

### 3.7 Penempatan SFX relatif terhadap segmen

Nilai `at`: `start` (= `timings[i].start + offset`), `end` (= `timings[i].end`), `under` (sepanjang segmen), `gap_before` (di tengah jeda sebelum segmen), `word:N` (= waktu mulai kata ke-N dari timestamp ElevenLabs; untuk menyinkronkan kata seram).

| Peran | Default (dipakai bila segmen tidak punya `sfx`) |
|---|---|
| HOOK (seg 0) | `boom` -6 dB @0.0 + `static 0.25` @0.0 (absolut, sebelum `LEAD`) |
| REVEAL (seg 1) | `whisper reverse` @gap_before (selesai 0,1 dtk sebelum `start`), `boom` -6 dB @start (scare mini) |
| FAKTA biasa | `heartbeat under` (60 bpm, beats sesuai durasi) di fakta pertama; `static 0.15` @start jika transisi `glitch`; `creak` @end (masuk ke gap) di salah satu fakta |
| Fakta sebelum klimaks | `heartbeat under` 70 → 95 bpm (akselerasi) |
| KLIMAKS | `riser 1.8` berakhir di `start − pause_before` (= `prev.end`), `silence_drop` dari `prev.end` sampai `start`, `boom` 0 dB @start (dari sinilah `t_hit` diambil), `tinnitus` @start+0.05 |
| TEASER | `whisper reverse` @teaser.from |
| CTA | `static 0.15` @start; drone fade-out 1,5 dtk; `static 0.4` di 0,4 dtk terakhir (menyambung ke frame 0 untuk loop) |

Setiap SFX yang ditempatkan ditulis ke `props.events` (§4) agar visual tersinkron tepat ke frame audio.

---

## 4. Perubahan kode (urut prioritas)

### 4.1 Skema JSON konten (tambahan, kompatibel mundur)

```jsonc
{
  "id": "2026-12-10-demodex",
  "style": "horror",                       // baru: memilih komposisi FaktaSeram
  "theme": {"preset": "darah", "bg1": "#050507", "bg2": "#1a0608", "accent": "#b3121b", "hl": "#ff3b3b"},
  "hook": "ADA YANG TINGGAL DI WAJAHMU",
  "hook_tag": "⚠ FAKTA SERAM",             // opsional
  "music": {"root": 28, "bell": true},     // opsional
  "voice": {"speed": 0.95, "stability": 0.55, "style": 0.2},  // opsional, override ElevenLabs
  "teaser": {"text": "Fakta terakhir paling ngeri…", "segment": 3},
  "segments": [
    {"say": "Setiap malam, ada makhluk kecil yang merayap di wajahmu.",
     "show": "Setiap malam, ada yang MERAYAP di WAJAHMU", "emoji": "👁️", "label": "Malam ini",
     "visual": {"bg": "fog", "emoji_fx": "eye", "camera": "push"},
     "sfx": [{"kind": "boom", "at": "start", "offset": -0.25, "gain_db": -6}, {"kind": "static", "at": "start", "offset": -0.25, "dur": 0.25}]},
    {"say": "namanya, tungau Demodex.", "show": "Namanya... DEMODEX", "emoji": "🕷️", "label": "Namanya",
     "pause_before": 0.6,
     "visual": {"transition": "blackout", "scare": "mini", "emoji_fx": "rise"},
     "sfx": [{"kind": "whisper", "at": "gap_before", "reverse": true}, {"kind": "boom", "at": "start", "gain_db": -6}]}
    // ... fakta, klimaks dengan "pause_before": 0.8, "visual": {"transition":"blackout","scare":"big"}
  ]
}
```
(Isi fakta di atas hanya ilustrasi format. Tetap verifikasi ke sumber.)

Tipe TS:
```ts
type SfxKind = 'boom' | 'heartbeat' | 'whisper' | 'static' | 'creak' | 'tinnitus' | 'riser' | 'silence';
type SfxCue = {kind: SfxKind; at?: 'start' | 'end' | 'under' | 'gap_before' | `word:${number}`;
  offset?: number; gain_db?: number; dur?: number; bpm?: [number, number]; reverse?: boolean};
type Visual = {bg?: 'fog' | 'cctv' | 'void'; emoji_fx?: 'rise' | 'shake' | 'flicker' | 'eye' | 'static';
  transition?: 'cut' | 'blackout' | 'glitch' | 'creep'; camera?: 'push' | 'handheld' | 'still'; scare?: 'none' | 'mini' | 'big'};
type HorrorSegment = Segment & {visual?: Visual; sfx?: SfxCue[]; pause_before?: number};
type AudioEvent = {kind: SfxKind | 'scare_mini' | 'scare_big' | 'beat'; t: number; dur: number; seg: number};
export type HorrorProps = Omit<FunFactProps, 'segments'> & {style: 'horror'; segments: HorrorSegment[];
  events: AudioEvent[]; hook_tag?: string; theme: FunFactProps['theme'] & {preset?: 'darah' | 'cctv' | 'dingin'; fog?: string}};
```

### 4.2 Daftar pekerjaan

**P0: wajib untuk versi pertama**

1. `scripts/make_audio.py`
   - Cabang `style == "horror"`: `LEAD = 0.25`, `GAP = 0.25`, mendukung `pause_before` per segmen (menggeser `cur`; timings visual otomatis ikut).
   - Fungsi baru: helper §3.1, `horror_music` (mengembalikan bus music dan ambience terpisah), `riser`, `heartbeat`, `whisper`, `static`, `boom`, `creak`, `tinnitus`, `silence_drop`, `duck_env`, `limiter`, `master`.
   - `schedule_sfx(segments, timings) -> (hits_bus, under_bus, events)`: memetakan `at`/`offset` ke waktu absolut, memakai default per peran (§3.7) jika `sfx` tidak ada, dan menggeser whisper/creak ke gap jika menabrak kata.
   - Validasi: ≤ 1 scare big, ≤ 1 scare mini, jarak antar-scare ≥ 8 dtk, tidak ada scare di 3 dtk terakhir, emoji daftar hitam, total `pause_before` ≤ 1,5 dtk.
   - `eleven()` menerima override `voice` (stability/style/speed); narasi di-scale ke peak -3 dBFS.
   - Tulis `events` (termasuk onset heartbeat sebagai `beat`, serta `scare_big`/`scare_mini` di waktu boom) ke `props.json`.
   - Ganti `mix / max * 0.95` dengan `master()` (untuk horor; FunFact boleh ikut belakangan).
   - `requirements.txt`: tambah `pyloudnorm`.
2. `src/horror/safety.ts`: konstanta §0 dan `planFlashes` (§2.11), `planFlicker` (§2.3.6).
3. `src/Horror.tsx` (komponen `FaktaSeram`, FunFact tidak disentuh): penentuan segmen aktif sama seperti FunFact, ditambah kamera (`useCamera`), lapisan background, emoji `rise`, `HorrorKaraoke`, `HorrorHook`, overlay flash yang terjadwal. Emoji dan karaoke diposisikan sesuai §2.2.
4. `src/horror/layers.tsx`: `Fog`, `Vignette` (bernapas di event `beat`, denyut merah scare), `FilmGrain`, `Scanlines`, `TopLight`.
5. `src/Root.tsx`: tambah `<Composition id="FaktaSeram" component={Horror} ... />` dengan `calculateMetadata` yang sama.
6. `scripts/produce.sh`: `COMP=$(jq -r 'if .style=="horror" then "FaktaSeram" else "FunFact" end' "$C")`, render dengan `"$COMP"` dan `--audio-bitrate=256k`.

**P1: kualitas dan keselamatan**

7. Transisi `blackout` / `glitch` / `creep` (§2.9), termasuk filter `#rgbsplit` dan bar glitch, semuanya lewat planner.
8. Varian emoji `shake` / `flicker` / `eye` / `static`; kedip lampu terhubung ke `TopLight` + overlay.
9. Teaser horor, progress bar yang berdenyut, label gaya stempel, penghapusan titik segmen di zona UI.
10. `scripts/flash_audit.py`: `ffmpeg -i out.mp4 -vf "scale=108:192,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-" -f null -`, konversi YAVG (0–255, luma) ke perkiraan luminansi relatif `((Y/255)**2.2)`, hitung pasangan perubahan berlawanan ≥ 0.1 yang luminansi sisi gelapnya < 0.8, dan gagal (exit 1) jika ada jendela 30 frame dengan > 3 flash. Jalankan di `produce.sh` sebelum upload.
11. Mode `bg:"cctv"` (scanline kuat, REC + timestamp) dan preset tema `cctv`/`dingin`.

**P2: penyempurnaan**

12. Bagian "Fakta Seram" di `CONTENT_GUIDE.md`: rumus hook horor, aturan konten aman, field baru, dan contoh lengkap `content/…-horror-example.json`.
13. Output audio stereo: whisper di-pan bergantian L/R, creak dari satu sisi (sekarang mono). Ini perlu `wav.write` 2 kanal dan pengukuran LUFS stereo.
14. Mikro-glitch kata kunci yang sinkron dengan `word:N` dari `events`.
15. Fallback grain dengan 4 layer seed tetap, jika profil render menunjukkan feTurbulence per frame terlalu lambat.

### 4.3 Kriteria selesai

- `npx remotion still` di f0, f8, f16, t_hit, dan frame terakhir: hook terbaca di f16, tidak ada teks di y > 1500 atau x > 1010.
- `flash_audit.py` lolos, dan jumlah flash = jumlah id yang lolos dari `planFlashes`.
- Integrated loudness -14 ± 0,5 LUFS, TP ≤ -1 dBTP, narasi tetap jelas di bawah drone saat diputar di speaker HP.
- Hanya ada satu scare besar, sinkron dengan boom (selisih ≤ 1 frame, karena diambil dari `events`).
- Loop: frame terakhir terlihat dan terdengar menyambung ke frame 0.
