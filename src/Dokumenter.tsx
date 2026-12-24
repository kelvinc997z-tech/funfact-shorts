// Video regular 16:9 gaya dokumenter (Kokoh Klepon): cuplikan asli, peta, dan grafik penjelas buatan sendiri yang dibahas narator.
// Waktu tiap adegan sudah dihitung scripts/siapkan_dokumenter.py dari waktu kata di audio, komponen ini tinggal menggambar.
import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import peta from './data/peta.json';

type Word = {w: string; s: number; e: number};
export type Adegan = {a: number; b: number; jenis: 'klip' | 'gambar' | 'grafis'; src?: string; grafis?: string; mode?: string; kredit?: string; teks?: string; gelap?: number; gerak?: number; tanda?: number[]; lingkar?: {x: number; y: number; rx: number; ry: number; di: number}};
export type DokumenterProps = {
  id: string; hook: string; duration: number; audio: string; series?: string; brand?: string;
  theme: {bg1: string; bg2: string; accent: string; hl: string};
  segments: {say: string; bab?: string; endcard?: boolean}[]; timings: {start: number; end: number; words?: Word[]}[];
  adegan: Adegan[]; endcard?: {title: string; sub?: string};
};

const FONT = 'Inter, "Noto Color Emoji", sans-serif';
const TINTA = '#f4f7f6', TINTA2 = '#b9c6c4', DASAR = '#04141a', AIR = '#0b3a47', DARAT = '#8a7a58', AKSEN = '#36d6b0', AWAS = '#ffb35c';
const XF = 0.45;
const J = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
const naik = (t: number, a: number, d = 0.6) => interpolate(t, [a, a + d], [0, 1], {...J, easing: Easing.out(Easing.cubic)});
const label: React.CSSProperties = {fontFamily: FONT, color: TINTA, fontWeight: 700, textShadow: '0 2px 12px rgba(0,0,0,.85)'};

/* ---------- grafik penjelas ---------- */
type G = {t: number; d: number; mode?: string; tanda?: number[]};   // tanda: detik saat kata kunci diucapkan narator

const PetaJawa: React.FC<G> = ({t, d, mode}) => {
  const P = peta.jawa.titik as unknown as Record<string, [number, number]>;
  const tsunami = mode === 'tsunami';
  const [fx, fy] = tsunami ? [620, 600] : P.parangtritis;
  const z = interpolate(t, [0, Math.max(3, d)], tsunami ? [1.25, 1.55] : [1, 1.5], {...J, easing: Easing.inOut(Easing.cubic)});
  const S = ([x, y]: [number, number]): [number, number] => [960 + (x - fx) * z, 500 + (y - fy) * z];
  const Pin: React.FC<{p: [number, number]; teks: string; di: number; dx?: number; dy?: number; warna?: string}> = ({p, teks, di, dx = 26, dy = 14, warna = AKSEN}) => {
    const [x, y] = S(p); const k = naik(t, di);
    return (<g opacity={k}><circle cx={x} cy={y} r={11} fill={warna} stroke={DASAR} strokeWidth={4} />
      <text x={x + dx} y={y + dy} style={{...label, fontSize: 44}} fill={TINTA} textAnchor={dx < 0 ? 'end' : 'start'}>{teks}</text></g>);
  };
  const [gx, gy] = S(P.gempa2006);
  return (
    <AbsoluteFill style={{background: AIR}}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <g transform={`translate(${960 - fx * z} ${500 - fy * z}) scale(${z})`}><path d={peta.jawa.darat} fill={DARAT} stroke="#d8c79a" strokeWidth={1.6} /></g>
        {tsunami && [0, 1, 2, 3].map((i) => {
          const u = ((t - 0.8) / 4 + i / 4) % 1; if (t < 0.8 || u < 0) return null;
          return <circle key={i} cx={gx} cy={gy} r={20 + u * 420} fill="none" stroke={AWAS} strokeWidth={4} opacity={0.75 * (1 - u)} />;
        })}
        {tsunami ? <>
          <Pin p={P.gempa2006} teks="Pusat gempa, 17 Juli 2006" di={0.4} warna={AWAS} dx={30} dy={62} />
          <Pin p={P.pangandaran} teks="Pangandaran" di={1.2} dy={-24} />
        </> : <>
          <Pin p={P.yogyakarta} teks="Yogyakarta" di={0.6} dy={-22} warna={TINTA2} />
          <Pin p={P.parangtritis} teks="Pantai Parangtritis" di={1.2} dy={46} />
        </>}
        {!tsunami && <text x={640} y={800} style={{fontFamily: FONT, fontSize: 46, fontWeight: 500, letterSpacing: 14}} fill="#7fb3bf" opacity={naik(t, 0.3)}>SAMUDRA HINDIA</text>}
      </svg>
    </AbsoluteFill>
  );
};

const PetaSamudra: React.FC<G> = ({t, d, tanda = [0.8, 2.2]}) => {
  const P = peta.samudra.titik as unknown as Record<string, [number, number]>;
  const [bx, by] = P.badai, [jx, jy] = P.jawa;
  const maju = interpolate(t, [tanda[1], Math.max(tanda[1] + 2.5, d - 0.6)], [0, 1], J);
  const z = interpolate(t, [0, d], [1.02, 1.1], J);
  return (
    <AbsoluteFill style={{background: AIR}}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <g transform={`translate(960 540) scale(${z}) translate(-960 -540)`}>
          <path d={peta.samudra.garis} fill="none" stroke="#17505f" strokeWidth={1.2} />
          <path d={peta.samudra.darat} fill={DARAT} stroke="#d8c79a" strokeWidth={1.4} />
          {peta.samudra.jalur.map((j, i) => <path key={i} d={j} fill="none" stroke={AKSEN} strokeWidth={6} strokeLinecap="round" pathLength={1} strokeDasharray={`${maju} 1`} opacity={0.9} />)}
          <g transform={`translate(${bx} ${by}) rotate(${-t * 40})`} opacity={naik(t, tanda[0])}>
            {[0, 120, 240].map((r) => <path key={r} transform={`rotate(${r})`} d="M8 0 C 40 6 58 34 46 70" fill="none" stroke={TINTA} strokeWidth={9} strokeLinecap="round" />)}
            <circle r={13} fill={TINTA} />
          </g>
          <circle cx={jx} cy={jy} r={13} fill={AWAS} stroke={DASAR} strokeWidth={4} opacity={naik(t, 0.4)} />
          <text x={jx + 30} y={jy + 44} style={{...label, fontSize: 44}} fill={TINTA} opacity={naik(t, 0.4)}>Selatan Jawa</text>
          <text x={bx + 92} y={by + 26} style={{...label, fontSize: 44}} fill={TINTA} opacity={naik(t, tanda[0])}>Badai</text>
          <text x={P.antartika[0]} y={P.antartika[1] - 4} style={{...label, fontSize: 40, textShadow: 'none'}} fill={DASAR} textAnchor="middle" opacity={naik(t, 0.8)}>Antartika</text>
          <text x={P.samudra[0] - 110} y={P.samudra[1] + 40} style={{fontFamily: FONT, fontSize: 40, fontWeight: 500, letterSpacing: 12}} fill="#7fb3bf" textAnchor="middle">SAMUDRA HINDIA</text>
        </g>
        <text x={1840} y={86} textAnchor="end" style={{fontFamily: FONT, fontSize: 28, fontWeight: 500}} fill={TINTA2}>Letak badai hanya contoh</text>
      </svg>
    </AbsoluteFill>
  );
};

// Pantai dilihat dari atas. mode: "arus" (cara kerja), "lebar" (ukuran), "selamat" (cara keluar), "pilih" (dua sisi, tanpa jawaban)
const DiagramArus: React.FC<G> = ({t, d, mode = 'arus', tanda = []}) => {
  const t1 = tanda[0] ?? (mode === 'selamat' ? 3.4 : 0.6), t2 = tanda[1] ?? (mode === 'selamat' ? 7 : 2.4);
  const cx = 960, L = 150; const selamat = mode === 'selamat', pilih = mode === 'pilih';
  const buih = (x0: number, x1: number, y: number, f: number) => {
    let s = `M${x0} ${y}`; const n = Math.round((x1 - x0) / 60);
    for (let i = 0; i < n; i++) { const x = x0 + ((i + 1) * (x1 - x0)) / n; s += ` q ${(x1 - x0) / n / 2} ${-20 - 8 * Math.sin(i * 2 + f)} ${(x1 - x0) / n} 0`; }
    return s;
  };
  const panah = (x: number, y0: number, y1: number, w: number, warna: string, op: number, k: string) => {
    const h = Math.sign(y1 - y0) * w * 1.5;
    return <g key={k} opacity={op}><line x1={x} y1={y0} x2={x} y2={y1 - h} stroke={warna} strokeWidth={w} strokeLinecap="round" /><path d={`M${x - w * 1.35} ${y1 - h} L${x + w * 1.35} ${y1 - h} L${x} ${y1} Z`} fill={warna} /></g>;
  };
  const kiri = [330, 610], kanan = [1310, 1590];
  // perenang: terbawa ke tengah, lalu menyamping, lalu kembali ke pantai
  const sampai = Math.max(t2 + 1.4, d - 0.4);
  const px = selamat ? interpolate(t, [0, t1, t2, sampai], [cx, cx, 1400, 1430], J) : cx, py = selamat ? interpolate(t, [0, Math.max(0.5, t1 - 0.6), t1, t2, sampai], [690, 330, 330, 330, 760], J) : 0;
  return (
    <AbsoluteFill style={{background: '#0a3946'}}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <defs>
          <linearGradient id="laut" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#072a36" /><stop offset=".72" stopColor="#17788a" /><stop offset="1" stopColor="#37a3a8" /></linearGradient>
          <linearGradient id="alur" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#062530" stopOpacity="0" /><stop offset=".25" stopColor="#062530" stopOpacity=".85" /><stop offset="1" stopColor="#0a4452" stopOpacity=".85" /></linearGradient>
        </defs>
        <rect width={1920} height={1080} fill="url(#laut)" />
        <path d={`M${cx - L - 60} 180 C ${cx - L} 330 ${cx - L} 560 ${cx - L - 10} 800 L ${cx + L + 10} 800 C ${cx + L} 560 ${cx + L} 330 ${cx + L + 60} 180 Z`} fill="url(#alur)" />
        <path d="M0 800 C 320 770 640 822 960 806 C 1280 790 1600 826 1920 790 L1920 1080 L0 1080 Z" fill="#c9ad78" />
        <path d="M0 800 C 320 770 640 822 960 806 C 1280 790 1600 826 1920 790" fill="none" stroke="#fff" strokeWidth={10 + 4 * Math.sin(t * 2)} opacity={0.85} />
        {[0, 1, 2, 3].map((i) => {
          const u = ((t * 0.16 + i / 4) % 1), y = 330 + u * 420, op = Math.sin(Math.PI * u);
          return <g key={i} stroke="#fff" strokeWidth={13} fill="none" strokeLinecap="round" opacity={0.85 * op}><path d={buih(40, cx - L - 40, y, t * 3 + i)} /><path d={buih(cx + L + 40, 1880, y, t * 3 + i + 1)} /></g>;
        })}
        {!pilih && !selamat && <>
          {[...kiri, ...kanan].map((x, i) => panah(x, 420, 640, 16, TINTA, naik(t, (mode === 'lebar' ? 0 : t1) + i * 0.12) * (0.75 + 0.25 * Math.sin(t * 3)), `m${i}`))}
          {panah(cx, 740, 250, 34, AWAS, naik(t, mode === 'lebar' ? 0 : t2), 'k')}
          <g opacity={naik(t, mode === 'lebar' ? 0 : t1)}><text x={90} y={286} style={{...label, fontSize: 44}} fill={TINTA}>Ombak mendorong air ke pantai</text></g>
          {mode === 'arus' && <g opacity={naik(t, t2 + 0.2)}><text x={cx} y={200} textAnchor="middle" style={{...label, fontSize: 48}} fill={TINTA}>Air kembali ke laut lewat celah</text></g>}
          {mode === 'lebar' && <g opacity={naik(t, 0.5)}><path d={`M${cx - L} 600 v-26 M${cx + L} 600 v-26 M${cx - L} 587 H${cx + L}`} stroke={TINTA} strokeWidth={5} /><rect x={cx - 150} y={612} width={300} height={74} rx={6} fill={DASAR} opacity={0.82} /><text x={cx} y={664} textAnchor="middle" style={{...label, fontSize: 46}} fill={TINTA}>15–30 meter</text></g>}
        </>}
        {pilih && tanda[0] !== undefined && panah(cx, 740, 250, 34, AWAS, naik(t, tanda[0]), 'jawab')}
        {pilih && <g opacity={naik(t, 0.3)}>
          {([['A', 430], ['B', cx], ['C', 1490]] as const).map(([h, x]) => <g key={h}><circle cx={x} cy={560} r={56} fill={DASAR} opacity={0.85} /><text x={x} y={582} textAnchor="middle" style={{fontFamily: FONT, fontWeight: 800, fontSize: 62}} fill={TINTA}>{h}</text></g>)}
        </g>}
        {selamat && <>
          {panah(cx, 760, 240, 30, AWAS, 0.55, 'k')}
          <path d={`M${cx} 330 H1400 Q1440 330 1432 420 L1430 740`} fill="none" stroke={AKSEN} strokeWidth={10} strokeDasharray="4 26" strokeLinecap="round" opacity={naik(t, t1 - 0.4)} />
          <circle cx={px} cy={py + 6 * Math.sin(t * 3)} r={26} fill={TINTA} stroke={DASAR} strokeWidth={6} />
          <text x={cx + 230} y={280} style={{...label, fontSize: 46}} fill={TINTA} opacity={naik(t, t1)}>Menyamping, sejajar pantai</text>
          <text x={1480} y={610} style={{...label, fontSize: 46}} fill={TINTA} opacity={naik(t, t2)}>Baru ke darat</text>
        </>}
      </svg>
    </AbsoluteFill>
  );
};

const Panggung: React.FC<{children: React.ReactNode}> = ({children}) => (
  <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 35%, #0c2f3a 0%, ${DASAR} 75%)`, padding: '150px 170px 230px', justifyContent: 'center'}}>{children}</AbsoluteFill>
);

const Angka: React.FC<G> = ({t, mode}) => {
  const [besar, a, b] = (mode || '').split('|');
  return (
    <Panggung>
      <div style={{opacity: naik(t, 0.1), transform: `translateY(${(1 - naik(t, 0.1)) * 30}px)`, fontFamily: FONT, fontWeight: 800, fontSize: 280, lineHeight: 1, letterSpacing: -10, color: TINTA}}>{besar}</div>
      <div style={{opacity: naik(t, 0.6), fontFamily: FONT, fontWeight: 700, fontSize: 58, color: TINTA, marginTop: 34, maxWidth: 1400, lineHeight: 1.25}}>{a}</div>
      {b && <div style={{opacity: naik(t, 1), fontFamily: FONT, fontWeight: 500, fontSize: 38, color: TINTA2, marginTop: 22, maxWidth: 1400}}>{b}</div>}
    </Panggung>
  );
};

// mode: "Judul|label;nilai;satuan|label;nilai;satuan" (skala mulai dari nol)
const Batang: React.FC<G> = ({t, mode, tanda = []}) => {
  const [judul, ...r] = (mode || '').split('|'); const data = r.map((x) => x.split(';')); const maks = Math.max(...data.map((x) => +x[1].replace(',', '.')));
  return (
    <Panggung>
      <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 60, color: TINTA, marginBottom: 70, opacity: naik(t, 0)}}>{judul}</div>
      {data.map(([nama, nilai, satuan], i) => {
        const di = tanda[i] ?? 0.4 + i * 0.9, k = naik(t, di, 1);
        return (
          <div key={nama} style={{marginBottom: 62, opacity: naik(t, Math.max(0, di - 0.5))}}>
            <div style={{fontFamily: FONT, fontWeight: 600, fontSize: 42, color: TINTA2, marginBottom: 18}}>{nama}</div>
            <div style={{display: 'flex', alignItems: 'center', gap: 34}}>
              <div style={{width: (1130 * +nilai.replace(',', '.')) / maks * k, height: 60, background: i ? AKSEN : AWAS, borderRadius: '0 4px 4px 0'}} />
              <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 62, color: TINTA, whiteSpace: 'nowrap'}}>{nilai} <span style={{fontSize: 38, fontWeight: 600, color: TINTA2}}>{satuan}</span></div>
            </div>
          </div>
        );
      })}
    </Panggung>
  );
};

// Kain berbagai warna di permukaan laut: warna yang mirip air memudar, warna terang tetap terlihat. mode "pudar" | "terang"
const Warna: React.FC<G> = ({t, mode, tanda = [1.2]}) => {
  const terang = mode === 'terang';
  const data: [string, string, boolean][] = terang ? [['Hijau tua', '#2f6b5a', true], ['Hijau neon', '#6dff2f', false], ['Oranye neon', '#ff7a1a', false]] : [['Biru muda', '#6fb6c9', true], ['Abu-abu', '#7f979c', true], ['Hijau', '#3b8a76', true]];
  const pudar = interpolate(t, [tanda[0], tanda[0] + 2], [1, 0.42], J);
  return (
    <AbsoluteFill style={{background: 'linear-gradient(180deg,#125565,#2b8c93)'}}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        {Array.from({length: 15}, (_, i) => <path key={i} d={`M-100 ${40 + i * 74} ${Array.from({length: 14}, (_, k) => `q 40 ${(k % 2 ? 16 : -16) * Math.sin(t * 1.3 + i)} 160 0`).join(' ')}`} fill="none" stroke="#bfe6e6" strokeWidth={4} opacity={0.16 + 0.08 * Math.sin(t + i)} />)}
        {data.map(([nama, w, redup], i) => {
          const x = 400 + i * 560, y = 440 + 14 * Math.sin(t * 1.6 + i * 2), o = naik(t, 0.2 + i * 0.3);
          return <g key={nama} opacity={o}>
            <g opacity={redup ? pudar : 1} transform={`translate(${x} ${y}) rotate(${4 * Math.sin(t + i)})`}><path d="M-150 -90 C-80 -130 60 -120 150 -80 C 170 -10 160 60 130 100 C 40 130 -70 124 -140 92 C -170 40 -168 -40 -150 -90 Z" fill={w} /><path d="M-90 -80 C-40 -20 -60 60 -80 96 M40 -92 C 20 -20 60 40 50 104" stroke="rgba(0,0,0,.2)" strokeWidth={7} fill="none" /></g>
            <text x={x} y={700} textAnchor="middle" style={{...label, fontSize: 46}} fill={TINTA}>{nama}</text>
          </g>;
        })}
        <text x={1840} y={86} textAnchor="end" style={{fontFamily: FONT, fontSize: 28, fontWeight: 500}} fill={TINTA}>Ilustrasi, bukan foto uji</text>
      </svg>
    </AbsoluteFill>
  );
};

const LiniMasa: React.FC<G> = ({t, tanda = [1.2, 2.4]}) => {
  const x = (th: number) => 260 + ((th - 1550) / 500) * 1400; const k = naik(t, 0.2, 1.4);
  const Titik: React.FC<{th: number; a: string; b: string; di: number; atas?: boolean}> = ({th, a, b, di, atas}) => (
    <g opacity={naik(t, di)}><line x1={x(th)} x2={x(th)} y1={540} y2={atas ? 420 : 660} stroke={TINTA2} strokeWidth={3} /><circle cx={x(th)} cy={540} r={15} fill={AWAS} stroke={DASAR} strokeWidth={5} />
      <text x={x(th)} y={atas ? 340 : 720} textAnchor="middle" style={{fontFamily: FONT, fontWeight: 800, fontSize: 54}} fill={TINTA}>{a}</text>
      <text x={x(th)} y={atas ? 392 : 774} textAnchor="middle" style={{fontFamily: FONT, fontWeight: 500, fontSize: 38}} fill={TINTA2}>{b}</text></g>);
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 35%, #0c2f3a 0%, ${DASAR} 75%)`}}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <line x1={260} x2={260 + 1400 * k} y1={540} y2={540} stroke="#3c6570" strokeWidth={6} />
        <rect x={x(1577)} y={522} width={(x(1637) - x(1577)) * naik(t, tanda[0], 1)} height={36} rx={4} fill={AKSEN} opacity={0.85} />
        <g opacity={naik(t, tanda[0])}><text x={x(1607)} y={640} textAnchor="middle" style={{fontFamily: FONT, fontWeight: 800, fontSize: 48}} fill={TINTA}>Perkiraan umur endapan</text><text x={x(1607)} y={694} textAnchor="middle" style={{fontFamily: FONT, fontWeight: 500, fontSize: 38}} fill={TINTA2}>sekitar 400 tahun lalu</text></g>
        <Titik th={1590} a="Awal Mataram Islam" b="masa Panembahan Senopati" di={tanda[1]} atas />
        <Titik th={2006} a="2006" b="tsunami Pangandaran" di={0.8} atas />
      </svg>
    </AbsoluteFill>
  );
};

const GRAFIS: Record<string, React.FC<G>> = {petaJawa: PetaJawa, petaSamudra: PetaSamudra, arus: DiagramArus, angka: Angka, batang: Batang, warna: Warna, liniMasa: LiniMasa};

/* ---------- lapisan gambar ---------- */
const Lapis: React.FC<{s: Adegan; i: number; t: number}> = ({s, i, t}) => {
  const d = s.b - s.a, u = t - s.a; const k = Math.min(1, Math.max(0, u / (d + XF)));
  if (s.jenis === 'grafis') { const C = GRAFIS[s.grafis || '']; if (!C) throw new Error(`grafis tidak dikenal: ${s.grafis}`); return <C t={u} d={d} mode={s.mode} tanda={s.tanda} />; }
  const g = s.gerak ?? (s.jenis === 'gambar' ? 0.12 : 0.04); const z = i % 2 ? 1 + g * (1 - k) : 1 + g * k;
  const gaya: React.CSSProperties = {width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z}) translateX(${s.jenis === 'gambar' ? (i % 2 ? 1 : -1) * (k - 0.5) * 2 : 0}%)`};
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      {s.jenis === 'klip' ? <OffthreadVideo src={staticFile(s.src!)} muted style={gaya} /> : <Img src={staticFile(s.src!)} style={gaya} />}
      {s.lingkar && u > s.lingkar.di && (
        <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute'}}>
          <ellipse cx={s.lingkar.x * 1920} cy={s.lingkar.y * 1080} rx={s.lingkar.rx * 1920} ry={s.lingkar.ry * 1080} fill="none" stroke={AWAS} strokeWidth={9} pathLength={1} strokeDasharray={`${naik(u, s.lingkar.di, 0.9)} 1`} strokeLinecap="round" />
        </svg>
      )}
      {s.gelap ? <AbsoluteFill style={{background: DASAR, opacity: s.gelap}} /> : null}
    </AbsoluteFill>
  );
};

const Takarir: React.FC<{words: Word[]; t: number; hl: string}> = ({words, t, hl}) => {
  const baris = React.useMemo(() => {
    // potong per tanda baca, lalu frasa panjang dibagi rata supaya tidak ada sisa satu-dua kata di baris berikutnya
    const frasa: Word[][] = [[]]; words.forEach((w) => { frasa[frasa.length - 1].push(w); if (/[.,!?…:]$/.test(w.w)) frasa.push([]); });
    return frasa.filter((f) => f.length).flatMap((f) => { const n = Math.ceil(f.length / 7), k = Math.ceil(f.length / n); return Array.from({length: n}, (_, i) => f.slice(i * k, (i + 1) * k)).filter((g) => g.length); });
  }, [words]);
  let i = baris.findIndex((_, n) => t < (baris[n + 1]?.[0].s ?? Infinity)); if (i < 0) i = baris.length - 1;
  const g = baris[i]; if (!g || t < g[0].s - 0.15 || t > g[g.length - 1].e + 0.6) return null;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 74, textAlign: 'center', padding: '0 200px', fontFamily: FONT, fontWeight: 700, fontSize: 52, lineHeight: 1.3}}>
      <span style={{background: 'rgba(3,12,16,.62)', padding: '10px 26px', borderRadius: 6, boxDecorationBreak: 'clone', WebkitBoxDecorationBreak: 'clone'}}>
        {g.map((w, n) => <span key={n} style={{color: t >= w.s && t < (g[n + 1]?.s ?? w.e + 0.05) ? hl : '#fff'}}>{w.w}{n < g.length - 1 ? ' ' : ''}</span>)}
      </span>
    </div>
  );
};

export const Dokumenter: React.FC<DokumenterProps> = (p) => {
  const frame = useCurrentFrame(); const {fps, durationInFrames} = useVideoConfig(); const t = frame / fps;
  let si = p.timings.findIndex((_, i) => t < (p.timings[i + 1]?.start ?? Infinity)); if (si < 0) si = p.segments.length - 1;
  const seg = p.segments[si], tm = p.timings[si];
  const bi = p.segments.slice(0, si + 1).map((s) => !!s.bab).lastIndexOf(true), bab = bi >= 0 ? p.segments[bi].bab : '', ta = bi >= 0 ? t - (bi === 0 ? 0 : p.timings[bi].start - 1.1) : 99;
  const babA = interpolate(ta, [0.1, 0.6, 3, 3.6], [0, 1, 1, 0], J);
  const cur = p.adegan.find((s) => t >= s.a && t < s.b);
  const akhir = p.endcard && seg.endcard ? naik(t, tm.end - 2.6, 0.6) : 0;
  const redup = Math.max(interpolate(frame, [0, 8], [0.6, 0], J), interpolate(frame, [durationInFrames - 24, durationInFrames - 1], [0, 1], J));
  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
      <Audio src={staticFile(p.audio)} />
      {p.adegan.map((s, i) => {
        const dari = Math.max(0, Math.round(s.a * fps)), lama = Math.max(1, Math.round((s.b + XF) * fps) - dari);
        return (
          <Sequence key={i} from={dari} durationInFrames={lama} layout="none">
            <AbsoluteFill style={{opacity: i === 0 ? 1 : interpolate(t, [s.a, s.a + XF], [0, 1], J)}}><Lapis s={s} i={i} t={t} /></AbsoluteFill>
          </Sequence>
        );
      })}
      {cur && cur.jenis !== 'grafis' && <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(2,10,14,.5) 0%, transparent 22%, transparent 62%, rgba(2,10,14,.72) 100%)'}} />}
      {cur && (cur.kredit || cur.teks) && (
        <div style={{position: 'absolute', left: 72, top: 60, opacity: naik(t, cur.a, 0.4), fontFamily: FONT, color: '#fff', textShadow: '0 2px 10px rgba(0,0,0,.9)'}}>
          {cur.teks && <div style={{fontSize: 38, fontWeight: 700}}>{cur.teks}</div>}
          {cur.kredit && <div style={{fontSize: 27, fontWeight: 500, opacity: 0.88, marginTop: cur.teks ? 8 : 0}}>{cur.kredit}</div>}
        </div>
      )}
      {bab && bi > 0 && babA > 0 && (
        <AbsoluteFill style={{background: `rgba(3,14,18,${0.66 * babA})`, justifyContent: 'center', padding: '0 170px'}}>
          <div style={{opacity: babA, fontFamily: FONT, fontWeight: 800, fontSize: 104, lineHeight: 1.12, letterSpacing: -2, color: '#fff', maxWidth: 1400}}>{bab}</div>
        </AbsoluteFill>
      )}
      {tm.words && tm.words.length > 0 && akhir < 0.5 && <Takarir words={tm.words} t={t} hl={p.theme.hl} />}
      {akhir > 0 && (
        <AbsoluteFill style={{background: `rgba(3,14,18,${0.72 * akhir})`, justifyContent: 'center', padding: '0 170px'}}>
          <div style={{opacity: akhir, fontFamily: FONT, color: '#fff'}}>
            <div style={{fontWeight: 800, fontSize: 116, letterSpacing: -2}}>{p.endcard!.title}</div>
            {p.endcard!.sub && <div style={{fontWeight: 500, fontSize: 46, color: TINTA2, marginTop: 18}}>{p.endcard!.sub}</div>}
          </div>
        </AbsoluteFill>
      )}
      <AbsoluteFill style={{background: '#000', opacity: redup}} />
    </AbsoluteFill>
  );
};
