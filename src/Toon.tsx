// Duo kartun "sci-fi sitcom toon" orisinal (Dr. Waru & Ucup).
// Gaya: garis tebal bergetar (boil 3 gambar @12fps), warna flat + bayangan tegas, mata putih besar pupil kecil.
// Teknik gaya terinspirasi lemo-opuscar styles/scifi-toon (kode MIT); semua karakter digambar orisinal di sini.
import React from 'react';

export const LINE = '#1b1422';
type Word = {w: string; s: number; e: number};
export type CastMember = {name: string; color: string};
export type Pose = {mouth: number; panic: number; look: number; jump: number; speaking: boolean; scream: boolean; tq: number; seed: number};

const SW = 7; // tebal garis konstan
const st = {stroke: LINE, strokeWidth: SW, strokeLinejoin: 'round' as const, strokeLinecap: 'round' as const, vectorEffect: 'non-scaling-stroke' as const};

const Eye: React.FC<{x: number; y: number; r: number; px: number; py: number; lid: number; seed: number; panic: number}> = ({x, y, r, px, py, lid, seed, panic}) => {
  const tr = panic > 0.3 ? Math.sin(seed * 12.9) * 2.2 * panic : 0;
  return (
    <g>
      <circle cx={x} cy={y} r={r} fill="#fff" {...st} />
      <circle cx={x + px + tr} cy={y + py} r={Math.max(4, r * 0.16 * (1 - panic * 0.35))} fill={LINE} />
      {lid > 0 && <path d={`M${x - r - 2} ${y - r - 4} L${x + r + 2} ${y - r - 4} L${x + r + 2} ${y - r + 2 * r * lid} Q${x} ${y - r + 2 * r * lid + 6} ${x - r - 2} ${y - r + 2 * r * lid} Z`} fill="#c58a62" {...st} />}
    </g>
  );
};

const Mouth: React.FC<{x: number; y: number; w: number; open: number; curl: number; scream: boolean}> = ({x, y, w, open, curl, scream}) => {
  const h = 4 + open * (scream ? 70 : 34); const ww = w * (scream ? 1.25 : 1);
  if (open < 0.08) return <path d={`M${x - ww / 2} ${y} Q${x} ${y + curl * 14} ${x + ww / 2} ${y}`} fill="none" {...st} />;
  return (
    <g>
      <path d={`M${x - ww / 2} ${y} Q${x} ${y - 6} ${x + ww / 2} ${y} Q${x + ww / 2} ${y + h} ${x} ${y + h} Q${x - ww / 2} ${y + h} ${x - ww / 2} ${y} Z`} fill="#4a1027" {...st} />
      <ellipse cx={x} cy={y + h * 0.75} rx={ww * 0.25} ry={h * 0.2} fill="#ff6b8a" />
      <rect x={x - ww * 0.32} y={y - 1} width={ww * 0.64} height={Math.min(10, h * 0.25)} fill="#fff" />
    </g>
  );
};

// Dr. Waru: tinggi, ponco toska, helm saringan + antena, kumis, mata ngantuk (deadpan)
export const Waru: React.FC<{p: Pose; color: string}> = ({p, color}) => {
  const br = 1 + Math.sin(p.tq * 2.2) * 0.012; const sq = 1 - p.jump * 0.18;
  const ant = Math.sin(p.tq * 5) * 10 + p.jump * 25;
  const arm = p.speaking ? Math.sin(p.tq * 3) * 18 - 20 : 0;
  return (
    <g transform={`scale(${1 + p.jump * 0.12}, ${br * sq})`}>
      <path d="M-40 -10 L-46 -95 M40 -10 L46 -95" fill="none" {...st} strokeWidth={SW} />
      <path d="M-40 -95 L-46 -12" stroke="#2a2433" strokeWidth={22} strokeLinecap="round" />
      <path d="M40 -95 L46 -12" stroke="#2a2433" strokeWidth={22} strokeLinecap="round" />
      <ellipse cx={-52} cy={-8} rx={34} ry={14} fill="#3a2b20" {...st} />
      <ellipse cx={56} cy={-8} rx={34} ry={14} fill="#3a2b20" {...st} />
      {/* ponco */}
      <path d="M-95 -90 Q-80 -300 0 -330 Q80 -300 95 -90 Q0 -70 -95 -90 Z" fill={color} {...st} />
      <path d="M40 -310 Q85 -280 95 -90 Q70 -82 50 -80 Q75 -200 40 -310 Z" fill="#1f7466" />
      <path d="M-95 -90 Q-80 -300 0 -330 Q80 -300 95 -90 Q0 -70 -95 -90 Z" fill="none" {...st} />
      {/* lengan + pemindai */}
      <g transform={`rotate(${arm} 70 -250)`}>
        <path d="M70 -250 Q130 -200 120 -150" fill="none" stroke={LINE} strokeWidth={26} strokeLinecap="round" />
        <path d="M70 -250 Q130 -200 120 -150" fill="none" stroke={color} strokeWidth={14} strokeLinecap="round" />
        <rect x={95} y={-190} width={70} height={46} rx={8} fill="#8f96a3" {...st} />
        <rect x={104} y={-182} width={52} height={28} rx={4} fill="#9cff8a" stroke={LINE} strokeWidth={4} />
      </g>
      {/* kepala */}
      <ellipse cx={0} cy={-395} rx={78} ry={84} fill="#e0a77a" {...st} />
      <path d="M40 -455 Q85 -400 50 -330 Q75 -380 40 -455 Z" fill="#c58a62" />
      <Eye x={-26} y={-405} r={30} px={p.look * 9} py={2} lid={p.panic > 0.5 ? 0.1 : 0.48} seed={p.seed} panic={p.panic} />
      <Eye x={30} y={-405} r={30} px={p.look * 9} py={2} lid={p.panic > 0.5 ? 0.1 : 0.48} seed={p.seed + 3} panic={p.panic} />
      <path d="M-50 -372 Q-26 -360 -8 -372 M12 -372 Q30 -360 52 -372" fill="none" stroke="#9a6a4c" strokeWidth={4} />
      <path d="M-42 -350 Q0 -365 42 -350 Q30 -335 0 -342 Q-30 -335 -42 -350 Z" fill="#4b2e1f" {...st} />
      <Mouth x={0} y={-335} w={40} open={p.mouth} curl={-0.2} scream={p.scream} />
      {/* helm saringan */}
      <path d="M-86 -440 Q-80 -520 0 -528 Q80 -520 86 -440 Z" fill="#c9ced6" {...st} />
      <path d="M40 -520 Q80 -505 86 -440 L60 -440 Q60 -495 40 -520 Z" fill="#a3aab5" />
      {[[-50, -462], [-20, -478], [12, -482], [44, -468], [-35, -495], [0, -505], [32, -497]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={6} fill="#5c6370" />)}
      <path d="M-96 -440 L96 -440" {...st} strokeWidth={SW + 3} />
      <path d={`M0 -528 Q${ant / 2} -570 ${ant} -600`} fill="none" {...st} />
      <circle cx={ant} cy={-606} r={13} fill="#ff3b5c" {...st} />
    </g>
  );
};

// Ucup: pendek bulat, kaos ungu + rompi pelampung oranye, senter di kepala, mata besar gemetar
export const Ucup: React.FC<{p: Pose; color: string}> = ({p, color}) => {
  const jit = p.panic * 5; const jx = Math.sin(p.seed * 7.7) * jit; const jy = Math.cos(p.seed * 5.3) * jit;
  const br = 1 + Math.sin(p.tq * 2.6) * 0.015; const sq = 1 - p.jump * 0.22;
  const armUp = p.panic > 0.5 ? -60 : p.speaking ? Math.sin(p.tq * 4) * 20 : 0;
  return (
    <g transform={`translate(${jx} ${jy - p.jump * 40}) scale(${1 + p.jump * 0.15}, ${br * sq})`}>
      {/* sorot senter: satu-satunya yang "menyala", washes datar */}
      <path d={`M-20 -300 L-220 ${-150 + p.look * 40} L-180 ${-40 + p.look * 40} Z`} fill="#fff6a8" opacity={0.18} />
      <path d="M-30 -8 L-34 -70 M30 -8 L34 -70" fill="none" stroke="#2a2433" strokeWidth={20} strokeLinecap="round" />
      <ellipse cx={-38} cy={-6} rx={26} ry={12} fill="#e8e1d4" {...st} />
      <ellipse cx={40} cy={-6} rx={26} ry={12} fill="#e8e1d4" {...st} />
      {/* badan */}
      <ellipse cx={0} cy={-140} rx={92} ry={88} fill="#6b4bb8" {...st} />
      <path d="M-70 -200 Q-40 -230 -20 -225 L-24 -60 Q-60 -70 -78 -110 Z" fill={color} {...st} />
      <path d="M70 -200 Q40 -230 20 -225 L24 -60 Q60 -70 78 -110 Z" fill={color} {...st} />
      <path d="M48 -210 Q72 -170 76 -112 L52 -90 Q60 -160 40 -215 Z" fill="#d9601e" />
      <path d="M-24 -150 L24 -150 M-24 -110 L24 -110" {...st} strokeWidth={5} />
      {/* lengan */}
      <g transform={`rotate(${armUp} -80 -170)`}><path d="M-80 -170 Q-130 -140 -120 -95" fill="none" stroke={LINE} strokeWidth={24} strokeLinecap="round" /><path d="M-80 -170 Q-130 -140 -120 -95" fill="none" stroke="#6b4bb8" strokeWidth={12} strokeLinecap="round" /></g>
      <g transform={`rotate(${-armUp} 80 -170)`}><path d="M80 -170 Q130 -140 120 -95" fill="none" stroke={LINE} strokeWidth={24} strokeLinecap="round" /><path d="M80 -170 Q130 -140 120 -95" fill="none" stroke="#6b4bb8" strokeWidth={12} strokeLinecap="round" /></g>
      {/* kepala */}
      <circle cx={0} cy={-290} r={70} fill="#f2c39b" {...st} />
      <path d="M35 -345 Q80 -290 40 -228 Q62 -290 35 -345 Z" fill="#d9a07a" />
      <path d="M-60 -330 Q0 -380 60 -330" fill="none" stroke="#3a2b20" strokeWidth={26} />
      {/* ikat kepala + senter */}
      <path d="M-70 -318 Q0 -340 70 -318" fill="none" {...st} strokeWidth={SW + 6} />
      <rect x={-36} y={-350} width={30} height={26} rx={5} fill="#8f96a3" {...st} />
      <circle cx={-36} cy={-337} r={9} fill="#fff6a8" {...st} strokeWidth={4} />
      <Eye x={-24} y={-292} r={30 + p.panic * 8} px={p.look * 8} py={-2} lid={0} seed={p.seed} panic={p.panic} />
      <Eye x={30} y={-292} r={30 + p.panic * 8} px={p.look * 8} py={-2} lid={0} seed={p.seed + 5} panic={p.panic} />
      <path d={`M-48 ${-334 - p.panic * 12} Q-26 ${-344 - p.panic * 16} -6 ${-334 - p.panic * 10} M8 ${-334 - p.panic * 10} Q30 ${-344 - p.panic * 16} 54 ${-334 - p.panic * 12}`} fill="none" {...st} />
      <Mouth x={2} y={-246} w={34} open={p.mouth} curl={p.panic > 0.4 ? -0.6 : 0.3} scream={p.scream} />
      {p.panic > 0.4 && <path d="M66 -330 Q76 -310 66 -300 Q56 -310 66 -330 Z" fill="#9fe3ff" {...st} strokeWidth={4} />}
    </g>
  );
};

const mouthAt = (words: Word[] | undefined, t: number, tq: number) => {
  if (!words) return 0;
  const w = words.find((x) => t >= x.s - 0.02 && t <= x.e + 0.02);
  return w ? 0.35 + 0.65 * Math.abs(Math.sin(tq * 9.3 + w.s * 7)) : 0;
};

export const ToonStage: React.FC<{
  frame: number; fps: number; t: number;
  cast: Record<string, CastMember>; segments: {speaker?: string; react?: string}[];
  timings: {start: number; end: number; words?: Word[]}[]; si: number;
  events: {t: number; kind: string; until?: number}[];
}> = ({frame, fps, t, cast, segments, timings, si, events}) => {
  const tq = Math.floor(t * 12) / 12; const seed = Math.floor(t * 12); const boil = Math.floor(t * 12) % 3;
  const seg = segments[si]; const tm = timings[si]; const spk = seg.speaker;
  const scare = events.filter((e) => e.kind === 'scare').map((e) => t - e.t).find((d) => d >= 0 && d < 1.2);
  const blackout = events.some((e) => e.kind === 'blackout' && t >= e.t && t < (e.until ?? e.t));
  const jump = scare !== undefined ? Math.max(0, Math.cos(scare * 9) * Math.exp(-scare * 4)) : 0;
  const react = seg.react || '';
  const pose = (who: 'a' | 'b'): Pose => {
    const speaking = spk === who;
    let panic = who === 'b' ? (react === 'panic' && speaking ? 0.7 : react === 'scared' ? 0.6 : 0.15) : (react === 'scared' ? 0.3 : 0);
    if (scare !== undefined) panic = who === 'b' ? 1 : 0.7;
    if (blackout) panic = Math.max(panic, who === 'b' ? 0.8 : 0.4);
    const scream = who === 'b' && scare !== undefined && scare < 0.9;
    return {mouth: scream ? 1 : speaking ? mouthAt(tm.words, t, tq) : 0, panic, look: who === 'a' ? 1 : -1, jump, speaking, scream, tq, seed: seed + (who === 'a' ? 0 : 50)};
  };
  // kamera: close-up reaksi Ucup saat scare / panik
  const focus = scare !== undefined ? 1 : react === 'panic' && spk === 'b' ? 0.35 : 0;
  const zoom = 1 + focus * 0.3; const fx = 780; const fy = 1650;
  const shake = scare !== undefined && scare < 0.35 ? Math.sin(frame * 2.1) * 10 : 0;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
      <defs>
        <filter id="boil" x="-10%" y="-10%" width="120%" height="120%">
          <feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves={1} seed={boil + 1} />
          <feDisplacementMap in="SourceGraphic" scale={4.5} />
        </filter>
      </defs>
      <g transform={`translate(${fx + shake} ${fy}) scale(${zoom}) translate(${-fx} ${-fy})`} filter="url(#boil)">
        {/* lantai panggung: pita warna flat */}
        <path d="M-20 1830 L1100 1830 L1100 1960 L-20 1960 Z" fill="#2a1838" {...st} />
        <path d="M-20 1860 L1100 1860" stroke="#3b2550" strokeWidth={14} />
        {spk === 'a' && !blackout && <path d={`M${300 + 0.8 * 130} ${1850 - 0.8 * 165} L240 1080 L840 1080 Z`} fill="#9cff8a" opacity={0.10 + 0.04 * Math.sin(tq * 9)} />}
        <g transform="translate(300 1850) scale(0.8)"><Waru p={pose('a')} color={cast.a?.color || '#3fb8a6'} /></g>
        <g transform="translate(780 1855) scale(0.8)"><Ucup p={pose('b')} color={cast.b?.color || '#ff8a3d'} /></g>
      </g>
    </svg>
  );
};

export const SpeakerPill: React.FC<{name: string; color: string; font: string}> = ({name, color, font}) => (
  <div style={{display: 'inline-block', background: color, color: LINE, fontFamily: font, fontWeight: 800, fontSize: 40,
    padding: '4px 22px', borderRadius: 999, border: `6px solid ${LINE}`, transform: 'rotate(-2deg)'}}>{name}</div>
);
