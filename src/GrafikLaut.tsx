// Grafik penjelas untuk video gunung api bawah laut. Semua digambar sendiri: warna rata, tulisan polos, angka hanya yang ada sumbernya.
import React from 'react';
import {AbsoluteFill, Easing, interpolate} from 'remotion';
import peta from './data/peta.json';
import {AIR, AKSEN, AWAS, DARAT, DASAR, FONT, G, J, label, naik, TINTA, TINTA2} from './gayaDokumenter';

const LAUT = '#0d4557', BATU = '#3a3330', BATU2 = '#544a43';
const acak = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const Kanvas: React.FC<{children: React.ReactNode; catatan?: string; latar?: string}> = ({children, catatan, latar = DASAR}) => (
  <AbsoluteFill style={{background: latar}}>
    <svg width={1920} height={1080} viewBox="0 0 1920 1080">
      {children}
      {catatan && <text x={1840} y={86} textAnchor="end" style={{fontFamily: FONT, fontSize: 28, fontWeight: 500}} fill={TINTA2}>{catatan}</text>}
    </svg>
  </AbsoluteFill>
);
const Teks: React.FC<{x: number; y: number; o?: number; besar?: number; redup?: boolean; rata?: 'start' | 'middle' | 'end'; children: React.ReactNode}> = ({x, y, o = 1, besar = 46, redup, rata = 'middle', children}) => (
  <text x={x} y={y} textAnchor={rata} opacity={o} style={{...label, fontSize: besar, fontWeight: redup ? 500 : 700}} fill={redup ? TINTA2 : TINTA}>{children}</text>
);
// Panah lurus dengan kepala segitiga; u = bagian yang sudah tergambar
const Panah: React.FC<{a: [number, number]; b: [number, number]; warna: string; w?: number; u?: number; o?: number}> = ({a, b, warna, w = 14, u = 1, o = 1}) => {
  const L = Math.hypot(b[0] - a[0], b[1] - a[1]), h = w * 2, ux = (b[0] - a[0]) / L, uy = (b[1] - a[1]) / L, r = Math.max(h + 1, L * u), x = a[0] + ux * r, y = a[1] + uy * r;
  if (u <= 0.02) return null;
  return <g opacity={o}><line x1={a[0]} y1={a[1]} x2={x - ux * h} y2={y - uy * h} stroke={warna} strokeWidth={w} strokeLinecap="round" />
    <path d={`M${x} ${y} L${x - ux * h - uy * w * 1.2} ${y - uy * h + ux * w * 1.2} L${x - ux * h + uy * w * 1.2} ${y - uy * h - ux * w * 1.2} Z`} fill={warna} /></g>;
};

// mode "lokasi": Bitung ke Kawio Barat, tanda = [Kawio, jarak]. mode "tetangga": Kawio Barat dan Banua Wuhu, tanda = [Banua Wuhu]
const PetaSangihe: React.FC<G> = ({t, d, mode = 'lokasi', tanda = []}) => {
  const P = peta.sangihe.titik as unknown as Record<string, [number, number]>; const dekat = mode === 'tetangga';
  const f: [number, number] = dekat ? [1040, 470] : [960, 520]; const z = interpolate(t, [0, Math.max(3, d)], dekat ? [1.7, 2] : [1, 1.22], {...J, easing: Easing.inOut(Easing.cubic)});
  const S = ([x, y]: [number, number]): [number, number] => [960 + (x - f[0]) * z, 470 + (y - f[1]) * z];
  const k = S(P.kawio), b = S(P.bitung), w = S(P.banua); const di = tanda[0] ?? 0.8, jr = tanda[1] ?? di + 2;
  const Pin: React.FC<{p: [number, number]; o: number; warna: string; teks: string; sub?: string; kiri?: boolean}> = ({p, o, warna, teks, sub, kiri}) => (
    <g opacity={o}><circle cx={p[0]} cy={p[1]} r={15} fill={warna} stroke={DASAR} strokeWidth={5} />
      <Teks x={p[0] + (kiri ? -34 : 34)} y={p[1] + 14} rata={kiri ? 'end' : 'start'} besar={50}>{teks}</Teks>{sub && <Teks x={p[0] + (kiri ? -34 : 34)} y={p[1] + 62} rata={kiri ? 'end' : 'start'} besar={36} redup>{sub}</Teks>}</g>);
  const jarak = (p: [number, number], q: [number, number], u: number, teks: string) => {
    const mx = (p[0] + q[0]) / 2, my = (p[1] + q[1]) / 2;
    return <g><line x1={p[0]} y1={p[1]} x2={p[0] + (q[0] - p[0]) * u} y2={p[1] + (q[1] - p[1]) * u} stroke={TINTA} strokeWidth={5} strokeDasharray="4 16" strokeLinecap="round" />
      <g opacity={naik(u, 0.6, 0.4)}><rect x={mx - 330} y={my - 40} width={296} height={76} rx={6} fill={DASAR} /><Teks x={mx - 182} y={my + 14} besar={42}>{teks}</Teks></g></g>;
  };
  return (
    <Kanvas latar={AIR}>
      <g transform={`translate(${960 - f[0] * z} ${470 - f[1] * z}) scale(${z})`}><path d={peta.sangihe.darat} fill={DARAT} stroke="#d8c79a" strokeWidth={1.4} /></g>
      {!dekat && <>
        <Teks x={S(P.filipina)[0]} y={Math.max(74, S(P.filipina)[1])} besar={38} o={naik(t, 0.3)}>Filipina</Teks>
        <Teks x={S(P.sulawesi)[0]} y={S([725, 780])[1]} besar={38} o={naik(t, 3.4)}>Sulawesi</Teks>
        <text x={S(P.laut)[0]} y={S(P.laut)[1]} textAnchor="middle" style={{fontFamily: FONT, fontSize: 42, fontWeight: 500, letterSpacing: 12}} fill="#7fb3bf" opacity={naik(t, 3.4)}>LAUT SULAWESI</text>
        {jarak(b, k, interpolate(t, [jr, jr + 1.4], [0, 1], J), '± 360 km')}
        <Pin p={b} o={naik(t, 0.6)} warna={TINTA2} teks="Bitung" />
      </>}
      {dekat && jarak(k, w, interpolate(t, [di + 0.3, di + 1.5], [0, 1], J), '± 170 km')}
      <Pin p={k} o={dekat ? 1 : naik(t, Math.min(di, 1.2))} warna={AKSEN} teks="Kawio Barat" sub={dekat ? 'puncak 1.850 m di bawah laut' : undefined} kiri={dekat} />
      {dekat && <Pin p={w} o={naik(t, di)} warna={AWAS} teks="Banua Wuhu" sub="puncak sekitar 5 m di bawah laut" />}
    </Kanvas>
  );
};

// Potongan laut dengan skala tegak yang benar: 5.500 m = 700 px. mode "puncak" tanda = [dasar, puncak]; mode "semeru" tanda = [Semeru, tenggelam]
const TinggiLaut: React.FC<G> = ({t, mode = 'puncak', tanda = []}) => {
  const y0 = 150, km = 700 / 5.5, dsr = y0 + 700, pk = y0 + 1.85 * km, ps = dsr - 3.676 * km; const sm = mode === 'semeru'; const a = tanda[0] ?? 0.8, b = tanda[1] ?? 2.4;
  const kerucut = (cx: number, top: number, w: number, kaw = 26) => `M${cx - w} ${dsr} C ${cx - w * 0.5} ${dsr - 40} ${cx - w * 0.22} ${top + (dsr - top) * 0.42} ${cx - kaw} ${top} L${cx + kaw} ${top} C ${cx + w * 0.22} ${top + (dsr - top) * 0.42} ${cx + w * 0.5} ${dsr - 40} ${cx + w} ${dsr} Z`;
  const cx = sm ? 620 : 960, k2 = sm ? naik(t, a, 1) : 0;
  const Ukur: React.FC<{x: number; y1: number; y2: number; o: number; teks: string}> = ({x, y1, y2, o, teks}) => <g opacity={o}><path d={`M${x} ${y1} V${y2} M${x - 16} ${y1} h32 M${x - 16} ${y2} h32`} stroke={TINTA} strokeWidth={5} fill="none" /><Teks x={x + 34} y={(y1 + y2) / 2 + 16} rata="start" besar={48}>{teks}</Teks></g>;
  return (
    <Kanvas catatan="Tinggi sesuai skala, lebar disederhanakan">
      <rect x={0} y={y0} width={1920} height={930} fill={LAUT} />
      <rect x={0} y={y0 + 2.75 * km} width={1920} height={930} fill={AIR} />
      <path d={`M0 ${y0} ${Array.from({length: 16}, (_, i) => `q 60 ${(i % 2 ? 9 : -9) * Math.sin(t * 1.6)} 120 0`).join(' ')}`} fill="none" stroke={TINTA} strokeWidth={5} />
      <path d={kerucut(cx, pk, 430)} fill={BATU2} />
      {sm && <g opacity={k2} transform={`translate(${(1 - k2) * 160} 0)`}><path d={kerucut(1330, ps, 430, 14)} fill={DARAT} /></g>}
      <rect x={0} y={dsr} width={1920} height={300} fill={BATU} />
      <Teks x={80} y={y0 + 58} rata="start" besar={38} redup>Permukaan laut</Teks>
      <Teks x={80} y={dsr + 56} rata="start" besar={38} redup o={sm ? 1 : naik(t, a)}>Dasar laut, sekitar 5.500 m</Teks>
      {!sm && <><Ukur x={cx} y1={y0 + 8} y2={pk - 10} o={naik(t, b)} teks="1.850 m" /><Teks x={cx + 210} y={pk + 190} rata="start" besar={52} o={naik(t, 0.4)}>Kawio Barat</Teks></>}
      {sm && <><Teks x={cx} y={dsr - 70} besar={44}>Kawio Barat</Teks><g opacity={k2}><Teks x={1330} y={dsr - 70} besar={44}>Semeru, 3.676 m</Teks></g><Ukur x={1330} y1={y0 + 8} y2={ps - 10} o={naik(t, b)} teks="± 1.800 m" /></>}
    </Kanvas>
  );
};

// Lempeng Laut Maluku menunjam ke barat di bawah Sangihe. tanda = [menunjam, meleleh, naik]
const Tunjam: React.FC<G> = ({t, tanda = [1, 3, 5]}) => {
  const [a, b, c] = [tanda[0] ?? 1, tanda[1] ?? 3, tanda[2] ?? 5]; const g = interpolate(t, [a, a + 8], [0, 1], J), r = interpolate(t, [c, c + 1.8], [0, 1], J);
  return (
    <Kanvas catatan="Skema, tidak sesuai skala">
      <rect x={0} y={250} width={1920} height={830} fill={LAUT} />
      <rect x={0} y={620} width={1920} height={460} fill="#2a2523" />
      <path d="M1920 500 L1330 520 C 1180 530 1080 640 960 760 L 760 960 L 880 1040 L 1050 860 C 1160 740 1250 640 1360 628 L1920 610 Z" fill="#6c5f55" />
      <path d="M0 480 H330 C 420 470 470 400 505 352 L545 352 C 580 400 630 470 720 478 C 790 470 850 360 905 205 L945 205 C 990 350 1060 480 1250 530 C 1140 560 1060 650 970 730 L0 730 Z" fill={BATU2} />
      <g opacity={naik(t, a)}>{[0, 1, 2].map((i) => { const u = (g * 3 + i / 3) % 1; return <path key={i} d={`M${1780 - u * 330} ${556 + u * 12} l-46 0 m18 -18 l-18 18 l18 18`} stroke={TINTA} strokeWidth={8} fill="none" strokeLinecap="round" opacity={Math.sin(Math.PI * u)} />; })}</g>
      <g opacity={naik(t, b)}>{Array.from({length: 9}, (_, i) => <circle key={i} cx={860 + acak(i) * 170} cy={760 - acak(i) * 60 + 22 * Math.sin(t * 1.4 + i)} r={13 + acak(i + 40) * 12} fill={AWAS} />)}</g>
      <path d="M925 730 C 930 600 930 420 925 215" stroke={AWAS} strokeWidth={18} fill="none" pathLength={1} strokeDasharray={`${r} 1`} strokeLinecap="round" opacity={r ? 1 : 0} />
      <path d="M870 740 C 700 690 540 600 525 362" stroke={AWAS} strokeWidth={18} fill="none" pathLength={1} strokeDasharray={`${r} 1`} strokeLinecap="round" opacity={r ? 1 : 0} />
      <Teks x={925} y={170} besar={46}>Sangihe</Teks>
      <Teks x={500} y={318} besar={46}>Kawio Barat</Teks>
      <Teks x={1600} y={690} besar={42} o={naik(t, a)}>Lempeng Laut Maluku</Teks>
      <Teks x={1090} y={800} besar={42} rata="start" o={naik(t, b)}>Batuan meleleh</Teks>
      <Teks x={80} y={318} besar={34} rata="start" redup>Laut Sulawesi</Teks>
    </Kanvas>
  );
};

// Cara kerja lubang air panas. tanda = [meresap, dipanaskan, naik, butiran]
const Lubang: React.FC<G> = ({t, tanda = [0.6, 2, 4, 6]}) => {
  const [a, b, c, e] = [tanda[0] ?? 0.6, tanda[1] ?? 2, tanda[2] ?? 4, tanda[3] ?? 6]; const alir = (di: number, d = 1.4) => interpolate(t, [di, di + d], [0, 1], J);
  return (
    <Kanvas catatan="Skema, tidak sesuai skala">
      <rect x={0} y={0} width={1920} height={460} fill={LAUT} />
      <path d="M0 470 C 300 440 600 480 860 452 L900 330 L930 322 L990 322 L1020 330 L1060 452 C 1320 480 1620 440 1920 466 V1080 H0 Z" fill={BATU2} />
      <path d="M560 1080 C 620 850 780 790 960 790 C 1140 790 1300 850 1360 1080 Z" fill={AWAS} opacity={0.35 + 0.65 * naik(t, b)} />
      {[[430, 700], [1490, 1220]].map(([x, x2], i) => <g key={i}><Panah a={[x, 400]} b={[x, 640]} warna="#7fd0e6" u={alir(a)} /><Panah a={[x, 690]} b={[x2, 790]} warna="#7fd0e6" u={alir(a + 0.9)} /></g>)}
      <Panah a={[960, 770]} b={[960, 360]} warna={AWAS} w={24} u={alir(c)} />
      {t > e && Array.from({length: 70}, (_, i) => { const u = ((t - e) * 0.22 + acak(i)) % 1; if ((t - e) * 0.22 < u - 0.02 && t - e < 4.5) return null; const y = 316 - u * 330, x = 960 + (acak(i + 90) - 0.5) * (70 + 460 * u) + 14 * Math.sin(t * 2 + i); return <circle key={i} cx={x} cy={y} r={5 + acak(i + 7) * 10} fill={TINTA} opacity={0.9 * (1 - u * 0.75)} />; })}
      <Teks x={430} y={356} besar={42} o={naik(t, a)}>Air laut masuk</Teks>
      <text x={960} y={868} textAnchor="middle" opacity={naik(t, b)} style={{...label, fontSize: 42}} fill={DASAR}>Dipanaskan magma</text>
      <Teks x={1050} y={620} besar={42} rata="start" o={naik(t, c)}>Membawa mineral</Teks>
      <Teks x={1330} y={230} besar={42} rata="start" o={naik(t, e)}>Mineral jadi butiran</Teks>
    </Kanvas>
  );
};

// Awal rantai makanan di darat dan di lubang air panas. tanda = [darat, sini]
const Rantai: React.FC<G> = ({t, tanda = [0.4, 3]}) => {
  const baris = (y: number, di: number, judul: string, isi: string[], warna: string) => <g key={judul}>
    <Teks x={170} y={y - 100} rata="start" besar={42} redup o={naik(t, di)}>{judul}</Teks>
    {isi.map((s, i) => { const x = 170 + i * 560, o = naik(t, di + i * 0.7); return <g key={s} opacity={o}><rect x={x} y={y - 66} width={460} height={132} rx={8} fill={i ? AIR : warna} /><text x={x + 230} y={y + 17} textAnchor="middle" style={{...label, fontSize: 48}} fill={i ? TINTA : DASAR}>{s}</text>{i > 0 && <Panah a={[x - 88, y]} b={[x - 14, y]} warna={TINTA} w={9} />}</g>; })}
  </g>;
  return <Kanvas>{baris(350, tanda[0] ?? 0.4, 'Di darat', ['Matahari', 'Tumbuhan', 'Hewan'], TINTA2)}{baris(690, tanda[1] ?? 3, 'Di Kawio Barat', ['Zat kimia', 'Bakteri', 'Hewan'], AWAS)}</Kanvas>;
};

// Banua Wuhu memunculkan pulau lalu tenggelam lagi. mode "satu": 1835 dan 1848. mode "dua": 1919 dan 1935. Skala tegak 3,2 px per meter. tanda = [naik, tahun kedua disebut, turun]
const PulauHilang: React.FC<G> = ({t, mode = 'satu', tanda = [1, 4, 5]}) => {
  const satu = mode === 'satu', [a, l, b] = [tanda[0] ?? 1, tanda[1] ?? 4, tanda[2] ?? 5]; const ease = {...J, easing: Easing.inOut(Easing.cubic)};
  const h = interpolate(t, [a, a + 1.8, b, b + 1.8], satu ? [-8, 90, 90, -5] : [-5, 12, 12, -5], ease), y0 = 560, top = y0 - h * 3.2; const l2 = t >= l;
  const batu = satu ? naik(t, b + 1.2, 0.8) : 0;
  const [th, ket] = satu ? (l2 ? ['1848', 'Tinggal beberapa batu'] : ['1835', 'Pulau setinggi 90 meter']) : (l2 ? ['1935', 'Pulaunya hilang lagi'] : ['1919', 'Pulau baru muncul']);
  return (
    <Kanvas catatan="Banua Wuhu, ilustrasi">
      <path d={`M280 1080 C 700 1000 ${1230 - 190} ${top + 200} ${1230 - 60} ${top + 6} Q 1230 ${top - 8} ${1230 + 60} ${top + 6} C ${1230 + 190} ${top + 200} 1660 960 1920 1000 V1080 Z`} fill={BATU2} />
      {[[-120, 26], [-40, 38], [50, 30], [130, 20]].map(([x, r], i) => <path key={i} d={`M${1230 + x - r * 1.3} ${y0 + 14} L${1230 + x - r * 0.4} ${y0 - r * batu} L${1230 + x + r * 0.5} ${y0 - r * 0.8 * batu} L${1230 + x + r * 1.3} ${y0 + 14} Z`} fill={DARAT} opacity={batu} />)}
      <rect x={0} y={y0} width={1920} height={520} fill={LAUT} opacity={0.78} />
      <path d={`M0 ${y0} ${Array.from({length: 24}, (_, i) => `q 40 ${(i % 2 ? 12 : -12) * Math.sin(t * 1.8)} 80 0`).join(' ')}`} fill="none" stroke={TINTA} strokeWidth={5} />
      <g opacity={naik(t, l2 ? l : 0.2)}><text x={150} y={330} style={{fontFamily: FONT, fontWeight: 800, fontSize: 170, letterSpacing: -5}} fill={TINTA}>{th}</text><Teks x={156} y={412} rata="start" besar={48} o={naik(t, l2 ? b : a)}>{ket}</Teks></g>
    </Kanvas>
  );
};

// Kapal menurunkan alat ukur dan menangkap jejak air panas tanpa melihat sumbernya. tanda = [diturunkan, terdeteksi, sumber tidak terlihat]
const AlatUkur: React.FC<G> = ({t, tanda = [1, 4, 8]}) => {
  const [a, b, c] = [tanda[0] ?? 1, tanda[1] ?? 4, tanda[2] ?? 8]; const y0 = 210, turun = interpolate(t, [a, a + 3.2], [y0 + 60, 470], {...J, easing: Easing.inOut(Easing.cubic)}), k = naik(t, b, 1), x = 700;
  return (
    <Kanvas catatan="Skema, tidak sesuai skala">
      <rect x={0} y={y0} width={1920} height={900} fill={LAUT} /><rect x={0} y={560} width={1920} height={560} fill={AIR} />
      <path d={`M620 850 C 900 820 1090 700 1190 560 L1250 560 C 1350 700 1540 820 1820 850 Z`} fill={BATU2} /><rect x={0} y={850} width={1920} height={240} fill={BATU} />
      {Array.from({length: 64}, (_, i) => { const u = (t * 0.07 + acak(i)) % 1, naikan = Math.min(1, u * 4), px = 1220 - Math.max(0, u - 0.14) * 1080 + (acak(i + 30) - 0.5) * 50, py = 552 - naikan * 78 + (acak(i + 60) - 0.5) * (30 + 70 * u); return <circle key={i} cx={px} cy={py} r={6 + acak(i + 9) * 11} fill={AWAS} opacity={k * (0.75 - 0.6 * u)} />; })}
      <path d={`M0 ${y0} ${Array.from({length: 16}, (_, i) => `q 60 ${(i % 2 ? 9 : -9) * Math.sin(t * 1.6)} 120 0`).join(' ')}`} fill="none" stroke={TINTA} strokeWidth={5} />
      <g transform={`translate(0 ${4 * Math.sin(t * 1.6)})`}><path d={`M${x - 150} ${y0 - 34} H${x + 190} L${x + 140} ${y0 + 26} H${x - 120} Z`} fill={TINTA} /><path d={`M${x - 90} ${y0 - 40} V${y0 - 92} H${x + 30} V${y0 - 40} Z M${x - 50} ${y0 - 98} V${y0 - 140} H${x - 30} V${y0 - 98} Z`} fill={TINTA2} /></g>
      <line x1={x} y1={y0 + 20} x2={x} y2={turun} stroke={TINTA} strokeWidth={4} opacity={naik(t, a, 0.3)} />
      <g opacity={naik(t, a, 0.3)}><rect x={x - 26} y={turun} width={52} height={74} rx={8} fill={t > b && Math.sin(t * 7) > 0 ? AWAS : TINTA} stroke={DASAR} strokeWidth={5} /></g>
      <Teks x={x - 60} y={turun + 52} rata="end" besar={44} o={naik(t, a + 0.6)}>Alat ukur</Teks>
      <Teks x={x + 330} y={390} rata="start" besar={44} o={k}>Jejak air panas</Teks>
      <text x={1220} y={730} textAnchor="middle" opacity={naik(t, c)} style={{fontFamily: FONT, fontWeight: 800, fontSize: 150}} fill={TINTA}>?</text>
    </Kanvas>
  );
};

export const GRAFIS_LAUT: Record<string, React.FC<G>> = {petaSangihe: PetaSangihe, tinggiLaut: TinggiLaut, alatUkur: AlatUkur, tunjam: Tunjam, lubang: Lubang, rantai: Rantai, pulauHilang: PulauHilang};
