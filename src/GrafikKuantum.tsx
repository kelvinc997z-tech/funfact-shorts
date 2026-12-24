// Grafik penjelas untuk video fisika kuantum. Semua digambar sendiri: warna rata, tulisan polos, angka hanya yang ada sumbernya.
import React from 'react';
import {AbsoluteFill, interpolate} from 'remotion';
import {AIR, AKSEN, AWAS, DASAR, FONT, G, J, label, naik, TINTA, TINTA2} from './gayaDokumenter';

const LATAR = '#06222b', GARIS = '#3c6570';
const acak = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const Kanvas: React.FC<{children: React.ReactNode; catatan?: string}> = ({children, catatan}) => (
  <AbsoluteFill style={{background: DASAR}}>
    <svg width={1920} height={1080} viewBox="0 0 1920 1080">
      {children}
      {catatan && <text x={1840} y={86} textAnchor="end" style={{fontFamily: FONT, fontSize: 28, fontWeight: 500}} fill={TINTA2}>{catatan}</text>}
    </svg>
  </AbsoluteFill>
);
const Teks: React.FC<{x: number; y: number; o?: number; besar?: number; redup?: boolean; rata?: 'start' | 'middle' | 'end'; children: React.ReactNode}> = ({x, y, o = 1, besar = 46, redup, rata = 'middle', children}) => (
  <text x={x} y={y} textAnchor={rata} opacity={o} style={{...label, fontSize: besar, fontWeight: redup ? 500 : 700}} fill={redup ? TINTA2 : TINTA}>{children}</text>
);

// Mobil naik mulus, energi atom hanya bisa di anak tangga. tanda[0] = saat energi atom disebut
const Tangga: React.FC<G> = ({t, d, tanda = [3]}) => {
  const u = interpolate(t, [0.3, Math.max(3, d)], [0, 1], J), k = naik(t, tanda[0]);
  const x0 = 200, x1 = 860, y0 = 760, y1 = 360; const mx = x0 + 70 + (x1 - x0 - 160) * u, my = y0 - ((mx - x0) / (x1 - x0)) * (y0 - y1), sudut = (-Math.atan2(y0 - y1, x1 - x0) * 180) / Math.PI;
  const n = 5, lebar = 130, tinggi = 80, tx = 1080; const lantai = (i: number) => y0 - (i + 1) * tinggi;
  const urut = [0, 1, 3, 2, 4, 1, 3, 0, 2]; const i = urut[Math.floor(Math.max(0, t - tanda[0]) / 0.75) % urut.length];
  return (
    <Kanvas>
      <path d={`M${x0} ${y0} L${x1} ${y1} V${y0} Z`} fill={AIR} />
      <g transform={`translate(${mx} ${my}) rotate(${sudut})`}><path d="M-62 -22 H62 V-46 Q62 -56 50 -58 L30 -60 L14 -88 H-34 L-48 -58 Q-62 -56 -62 -46 Z" fill={AWAS} /><circle cx={-34} cy={-16} r={16} fill={TINTA} /><circle cx={34} cy={-16} r={16} fill={TINTA} /></g>
      <Teks x={(x0 + x1) / 2} y={250}>Mobil di tanjakan</Teks>
      <g opacity={k}>
        <path d={`M${tx} ${y0} ${Array.from({length: n}, (_, j) => `V${lantai(j)} h${lebar}`).join(' ')} V${y0} Z`} fill={AIR} />
        <circle cx={tx + lebar * (i + 0.5)} cy={lantai(i) - 30} r={28} fill={TINTA} />
        <Teks x={tx + (lebar * n) / 2} y={250}>Energi atom</Teks>
      </g>
    </Kanvas>
  );
};

// Atom menyala, melompat ke tingkat lain, padam, lalu kembali. tanda = [melompat, balik]
const Loncat: React.FC<G> = ({t, tanda = [2.5, 5]}) => {
  const gelap = t >= tanda[0] && t < tanda[1]; const y = gelap ? 330 : 640;
  return (
    <Kanvas>
      {[[640, 'Tingkat biasa'], [330, 'Tingkat lain']].map(([yy, n]) => <g key={n}><rect x={220} y={(yy as number) + 34} width={620} height={8} fill={GARIS} /><Teks x={220} y={(yy as number) + 96} redup besar={40} rata="start">{n}</Teks></g>)}
      <circle cx={530} cy={y} r={34} fill={gelap ? LATAR : TINTA} stroke={TINTA} strokeWidth={6} />
      <circle cx={1370} cy={470} r={150} fill={gelap ? LATAR : TINTA} stroke={gelap ? GARIS : TINTA} strokeWidth={8} />
      <Teks x={1370} y={730} besar={60}>{gelap ? 'Padam' : 'Menyala'}</Teks>
    </Kanvas>
  );
};

/* ---- dua celah ---- */
const N = 3600;
const sebar = (garis: boolean) => {   // sebaran posisi mendarat: dengan atau tanpa pola garis
  const M = 1200, p = Array.from({length: M}, (_, i) => { const u = (i / (M - 1)) * 2 - 1; return Math.exp(-((u / 0.55) ** 2)) * (garis ? Math.cos(Math.PI * u * 3.6) ** 2 : 1); });
  let s = 0; const cdf = p.map((x) => (s += x)); const seed = garis ? 0 : 50000;
  return Array.from({length: N}, (_, i) => { const r = acak(i + seed) * s; let a = 0, b = M - 1; while (a < b) { const m = (a + b) >> 1; if (cdf[m] < r) a = m + 1; else b = m; } return [(a / (M - 1)) * 2 - 1, acak(i + seed + 9000)] as const; });
};
const POLA = sebar(true), RATA = sebar(false);
const titik = (d: readonly (readonly [number, number])[], dari: number, n: number) => { let s = ''; for (let i = dari; i < n; i++) s += `M${(LX + 14 + d[i][1] * (LW - 28)).toFixed(1)} ${(TENGAH + d[i][0] * 300).toFixed(1)}h.01`; return s; };
const DX = 760, TENGAH = 480, S1 = 400, S2 = 560, LX = 1240, LW = 480;

// mode "titik": baru sedikit | "pola": pola garis muncul | "rekam": ada alat pencatat (tanda = [alat dipasang, pola hilang])
const Celah: React.FC<G> = ({t, d, mode = 'titik', tanda = []}) => {
  const rekam = mode === 'rekam', pola = mode === 'pola', langkah = 0.85;
  const ke = Math.floor(t / langkah), u = t / langkah - ke; const alat = rekam ? naik(t, tanda[0] ?? 0.4) : 0;
  const pilih = acak(ke + 77) > 0.5 ? S1 : S2;
  const n = pola ? Math.min(N, Math.floor(12 * Math.exp((Math.log(N / 12) * t) / Math.max(3, d * 0.62)))) : rekam ? N : Math.max(0, ke);
  const ganti = rekam ? Math.floor(N * interpolate(t, [tanda[1] ?? 2, (tanda[1] ?? 2) + 2.6], [0, 1], J)) : 0;
  const ukuran = pola ? interpolate(n, [12, 400, N], [11, 8, 5], J) : rekam ? 5 : 12;
  const mendarat = (rekam && alat > 0.5 ? RATA : POLA)[(ke + 1) % N];
  return (
    <Kanvas catatan="Simulasi, bukan foto">
      <rect x={120} y={TENGAH - 44} width={120} height={88} rx={8} fill={AIR} /><rect x={240} y={TENGAH - 14} width={36} height={28} fill={AIR} />
      <Teks x={190} y={TENGAH + 110} redup besar={36}>Elektron</Teks>
      {[[150, S1 - 30], [S1 + 30, S2 - 30], [S2 + 30, 810]].map(([a, b]) => <rect key={a} x={DX - 14} y={a} width={28} height={b - a} fill={GARIS} />)}
      <rect x={LX} y={150} width={LW} height={660} fill={LATAR} stroke={GARIS} strokeWidth={4} />
      <path d={titik(POLA, ganti, n)} stroke={TINTA} strokeWidth={ukuran} strokeLinecap="round" fill="none" />
      {rekam && <path d={titik(RATA, 0, ganti)} stroke={TINTA} strokeWidth={ukuran} strokeLinecap="round" fill="none" />}
      {u < 0.42 && <circle cx={interpolate(u, [0, 0.42], [285, DX - 24], J)} cy={TENGAH} r={13} fill={AWAS} />}
      {u >= 0.42 && u < 0.97 && (alat > 0.5
        ? <circle cx={interpolate(u, [0.42, 0.97], [DX + 24, LX + 30], J)} cy={interpolate(u, [0.42, 0.97], [pilih, TENGAH + mendarat[0] * 300], J)} r={13} fill={AWAS} />
        : <g fill="none" stroke={AWAS} strokeWidth={5} opacity={0.75}>{[S1, S2].flatMap((s) => [0, 60, 120].map((g) => { const r = ((u - 0.42) / 0.55) * 460 - g; return r > 6 ? <path key={`${s}${g}`} d={`M${DX + 16} ${s - r} A ${r} ${r} 0 0 1 ${DX + 16} ${s + r}`} strokeWidth={4} opacity={r > 330 ? 0 : 1 - r / 400} /> : null; }))}</g>)}
      {alat > 0 && <g opacity={alat}>{[S1, S2].map((s) => <g key={s}><rect x={DX + 26} y={s - 30} width={16} height={60} fill={u > 0.4 && u < 0.7 && s === pilih ? AWAS : AKSEN} /></g>)}<Teks x={DX} y={880} besar={40}>Alat pencatat di celah</Teks></g>}
      <Teks x={LX + LW / 2} y={880} besar={40} o={rekam ? naik(t, (tanda[1] ?? 2) + 1.6) : 1}>{rekam ? 'Pola garis hilang' : pola && n > 1500 ? 'Pola garis muncul' : 'Layar'}</Teks>
    </Kanvas>
  );
};

// Satu atom di dua posisi, digambar sesuai skala: jarak 80 nm = 11 kali ukuran semula. tanda = [terpisah]; mode "lanjut": [jarak, sebelas]
const DuaTempat: React.FC<G> = ({t, mode, tanda = []}) => {
  const lanjut = mode === 'lanjut', t0 = lanjut ? -9 : tanda[0] ?? 0.6, tj = lanjut ? tanda[0] ?? 0.3 : 1e6, ts = tanda[1] ?? 1e6;
  const k = naik(t, t0, 1.6), jarak = 440 * k, gt = 5 * Math.sin(t * 5); const y = 440, r = 40;
  return (
    <Kanvas catatan="Sesuai skala">
      <circle cx={960 - jarak} cy={y + gt} r={r} fill={TINTA} opacity={1 - 0.25 * k} />
      <circle cx={960 + jarak} cy={y - gt} r={r} fill={TINTA} opacity={1 - 0.25 * k} />
      {k < 0.05 && <Teks x={960} y={330}>Satu atom</Teks>}
      <g opacity={naik(t, tj)}>
        <path d={`M520 580 v-28 M1400 580 v-28 M520 566 H1400`} stroke={TINTA2} strokeWidth={5} fill="none" />
        <Teks x={960} y={660} besar={72}>80 nanometer</Teks>
      </g>
      <Teks x={960} y={730} redup besar={42} o={naik(t, ts)}>sekitar 11 kali ukurannya semula</Teks>
      <Teks x={960} y={290} o={naik(t, t0 + 1.4)}>Atom yang sama, dua posisi</Teks>
    </Kanvas>
  );
};

// Bola memantul, gelombang partikel sebagian tembus. tanda = [masuk dunia kuantum]
const Terowongan: React.FC<G> = ({t, tanda = [2.5]}) => {
  const kuantum = t >= tanda[0], W = 940, L = 80, y = 480;
  const T = (t - tanda[0]) % 5.2, h = 1.5, v = 430;
  const paket = (x: number, c: number) => Math.exp(-(((x - c) / 110) ** 2));
  const garis = (a: number, b: number, f: (x: number) => number) => { let s = ''; for (let x = a; x <= b; x += 5) s += `${s ? 'L' : 'M'}${x} ${(y - 150 * f(x)).toFixed(1)}`; return s; };
  const kiri = (x: number) => paket(x, W - v * (h - T)) * Math.cos(x / 15 - T * 22) + 0.92 * paket(x, W - v * (T - h)) * Math.cos(x / 15 + T * 22) * (T > h - 0.6 ? 1 : 0);
  const kanan = (x: number) => 0.36 * paket(x, W + L + v * (T - h)) * Math.cos(x / 15 - T * 22) * (T > h - 0.5 ? 1 : 0);
  const tepi = 0.36 * paket(W, W + v * (T - h)), dalam = (x: number) => (T > h - 0.6 ? (tepi + (paket(W, W - v * (h - T)) - tepi) * Math.exp(-(x - W) / 22)) * Math.cos(W / 15 - T * 22) : 0);
  const b = (t % 2.4) / 1.2, bx = b < 1 ? 260 + (W - 50 - 260) * b : W - 50 - (W - 50 - 260) * (b - 1), by = 640 - 210 * Math.sin(Math.PI * (b < 1 ? b * 0.75 + 0.12 : 0.87 - (b - 1) * 0.75));
  return (
    <Kanvas catatan={kuantum ? 'Ilustrasi, tidak sesuai skala' : undefined}>
      <rect x={W} y={200} width={L} height={560} fill={GARIS} />
      <rect x={160} y={760} width={1600} height={6} fill={GARIS} />
      {!kuantum && <circle cx={bx} cy={by} r={42} fill={AWAS} />}
      {kuantum && <>
        <path d={garis(160, W, kiri)} fill="none" stroke={AWAS} strokeWidth={8} strokeLinejoin="round" />
        <path d={garis(W, W + L, dalam)} fill="none" stroke={AWAS} strokeWidth={8} opacity={0.8} />
        <path d={garis(W + L, 1760, kanan)} fill="none" stroke={AWAS} strokeWidth={8} strokeLinejoin="round" />
        <Teks x={550} y={290} o={naik(t, tanda[0] + 0.2)}>Sebagian besar memantul</Teks>
        <Teks x={1400} y={290} o={naik(t, tanda[1] ?? tanda[0] + 2)}>Sebagian kecil tembus</Teks>
      </>}
    </Kanvas>
  );
};

// Dua inti hidrogen saling menolak; tanda[0] = saat akhirnya ada yang bergabung
const Inti: React.FC<G> = ({t, tanda = [3]}) => {
  const k = naik(t, tanda[0] + 0.3, 0.9), b = Math.abs(Math.sin(t * 1.9)); const jarak = (150 + 330 * b) * (1 - k) + 46 * k, gabung = naik(t, tanda[0] + 1.1, 0.5);
  const sinar = Math.max(0, t - tanda[0] - 1.2);
  return (
    <Kanvas catatan="Ilustrasi, tidak sesuai skala">
      {Array.from({length: 12}, (_, i) => { const a = (i * Math.PI) / 6, r = 130 + (sinar * 260) % 420; return <line key={i} x1={960 + r * Math.cos(a)} y1={450 + r * Math.sin(a) * 0.72} x2={960 + (r + 60) * Math.cos(a)} y2={450 + (r + 60) * Math.sin(a) * 0.72} stroke={AWAS} strokeWidth={9} strokeLinecap="round" opacity={sinar > 0 ? Math.max(0, 1 - (r - 130) / 420) : 0} />; })}
      {[-1, 1].map((s) => <g key={s} transform={`translate(${960 + s * jarak} 450)`}><circle r={74} fill={AWAS} /><path d="M-32 0 H32 M0 -32 V32" stroke={DASAR} strokeWidth={13} strokeLinecap="round" /></g>)}
      <Teks x={960} y={730} o={1 - naik(t, tanda[0], 0.3)}>Dua inti hidrogen saling menolak</Teks>
      <Teks x={960} y={730} o={gabung}>Bergabung dan melepaskan energi</Teks>
    </Kanvas>
  );
};

const Panah: React.FC<{x: number; y: number; atas?: boolean; putar?: number; r?: number; pasti?: boolean}> = ({x, y, atas, putar = 0, r = 90, pasti}) => (
  <g transform={`translate(${x} ${y})`}><circle r={r} fill={pasti ? AIR : LATAR} stroke={pasti ? TINTA : GARIS} strokeWidth={6} />
    <g transform={`rotate(${pasti ? (atas ? 0 : 180) : putar}) scale(${r / 90})`} opacity={pasti ? 1 : 0.55}><path d="M0 48 V-14" stroke={TINTA} strokeWidth={16} strokeLinecap="round" /><path d="M-32 -8 L0 -52 L32 -8 Z" fill={TINTA} /></g></g>
);
const tali = (x0: number, x1: number, y: number, t: number, a = 16) => { let s = ''; for (let x = x0; x <= x1; x += 8) s += `${s ? 'L' : 'M'}${x} ${(y + a * Math.sin(x / 34 - t * 5)).toFixed(1)}`; return s; };

// mode "ukur": yang satu diukur, pasangannya langsung pasti (tanda[0]) | "satelit": tanda = [kirim, jarak, bertahan] | "acak": hasil di kedua sisi selalu acak
const Terikat: React.FC<G> = ({t, mode = 'ukur', tanda = []}) => {
  if (mode === 'satelit') {
    const k = interpolate(t, [tanda[0] ?? 0.8, (tanda[0] ?? 0.8) + 2.2], [0, 1], J), kiri = [470, 706], kanan = [1450, 706], sat = [960, 250];
    const di = (p: number[], f: number) => [sat[0] + (p[0] - sat[0]) * f, sat[1] + 50 + (p[1] - 30 - sat[1] - 50) * f]; const ulang = k >= 1 ? ((t * 0.55) % 1) : k;
    return (
      <Kanvas catatan="Ilustrasi, tidak sesuai skala">
        <path d="M0 800 Q960 640 1920 800 V1080 H0 Z" fill={AIR} />
        {[kiri, kanan].map((p) => <g key={p[0]}><line x1={sat[0]} y1={sat[1] + 50} x2={sat[0] + (p[0] - sat[0]) * k} y2={sat[1] + 50 + (p[1] - 30 - sat[1] - 50) * k} stroke={AWAS} strokeWidth={5} strokeDasharray="6 20" strokeLinecap="round" />
          <circle cx={di(p, ulang)[0]} cy={di(p, ulang)[1]} r={17} fill={AWAS} />
          <path d={`M${p[0] - 46} ${p[1] - 30} Q${p[0]} ${p[1] + 26} ${p[0] + 46} ${p[1] - 30} Z M${p[0] - 7} ${p[1]} V${p[1] + 50} H${p[0] + 7} V${p[1]} Z`} fill={TINTA} /></g>)}
        <g><rect x={sat[0] - 40} y={sat[1] - 38} width={80} height={76} rx={6} fill={TINTA} />{[-1, 1].map((s) => <rect key={s} x={sat[0] + (s < 0 ? -190 : 60)} y={sat[1] - 26} width={130} height={52} fill={AKSEN} />)}</g>
        <g opacity={naik(t, tanda[1] ?? 3)}><path d="M470 803 v-22 M1450 803 v-22 M470 792 H1450" stroke={TINTA} strokeWidth={5} fill="none" /><Teks x={960} y={878} besar={64}>1.200 kilometer</Teks></g>
      </Kanvas>
    );
  }
  if (mode === 'acak') {
    const n = Math.min(7, Math.floor(t / 0.55) + 1);
    return (
      <Kanvas>
        {[[330, 'Di sini'], [610, 'Di sana']].map(([y, nama], b) => <g key={nama}><Teks x={330} y={(y as number) + 16} rata="end">{nama}</Teks>
          {Array.from({length: n}, (_, i) => <Panah key={i} x={470 + i * 190} y={y as number} r={74} pasti atas={acak(i + 21) > 0.5 === (b === 0)} />)}</g>)}
        <Teks x={960} y={800} redup besar={42} o={naik(t, tanda[0] ?? 2)}>Selalu berpasangan, tetapi urutannya acak</Teks>
      </Kanvas>
    );
  }
  const di = tanda[0] ?? 2.5, pasti = t >= di;
  return (
    <Kanvas>
      <path d={tali(560, 1360, 450, t)} fill="none" stroke={AWAS} strokeWidth={6} opacity={naik(t, 0.2)} />
      <Panah x={450} y={450} r={118} pasti={pasti} atas putar={t * 420} /><Panah x={1470} y={450} r={118} pasti={pasti} putar={-t * 420 + 180} />
      <Teks x={450} y={680}>{pasti ? 'Diukur' : 'Belum pasti'}</Teks><Teks x={1470} y={680}>{pasti ? 'Langsung diketahui' : 'Belum pasti'}</Teks>
    </Kanvas>
  );
};

export const GRAFIS_KUANTUM: Record<string, React.FC<G>> = {tangga: Tangga, loncat: Loncat, celah: Celah, duaTempat: DuaTempat, terowongan: Terowongan, inti: Inti, terikat: Terikat};
