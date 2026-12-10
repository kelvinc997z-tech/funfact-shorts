// Layar penjelas animasi (monitor hologram Dr. Waru) untuk format duo kartun.
// Setiap segmen boleh punya "scene": {bg, tint?, items[], fx?, cam?} — semua digambar orisinal gaya toon
// (garis tebal, warna flat, bayangan tegas) dan dianimasikan step 12fps.
import React from 'react';
import {Img, staticFile} from 'remotion';
import {LINE} from './Toon';

export const W = 900; export const H = 520;
const SW = 6;
const st = {stroke: LINE, strokeWidth: SW, strokeLinejoin: 'round' as const, strokeLinecap: 'round' as const};
type Word = {w: string; s: number; e: number};

export type SceneItem = {
  k: string; x?: number; y?: number; s?: number; anim?: string; flip?: boolean;
  color?: string; label?: string; value?: number; stone?: boolean; on?: string; at?: number; n?: number;
};
export type Scene = {bg?: string; tint?: string; items?: SceneItem[]; fx?: string; cam?: string};
type IP = {ph: number; v: number; c?: string; label?: string; lt: number};

// ---------- latar ----------
const sky = (top: string, bot: string, id: string) => (
  <>
    <defs><linearGradient id={id} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={top} /><stop offset="1" stopColor={bot} /></linearGradient></defs>
    <rect x={0} y={0} width={W} height={H} fill={`url(#${id})`} />
  </>
);
const waves = (y: number, col: string, ph: number, amp = 8) => {
  let d = `M-20 ${y}`;
  for (let x = -20; x <= W + 40; x += 60) d += ` Q${x + 15} ${y - amp * Math.sin(ph + x / 90)} ${x + 30} ${y} T${x + 60} ${y}`;
  return <path d={d} fill="none" stroke={col} strokeWidth={5} strokeLinecap="round" />;
};
const BG: Record<string, (ph: number, tint?: string) => React.ReactNode> = {
  lake: (ph, tint = '#2f6f8f') => (<>
    {sky('#3a2a4a', '#c9785a', 'gL')}
    <circle cx={720} cy={150} r={46} fill="#ffcf7a" opacity={0.85} />
    <path d={`M-20 300 Q150 210 300 280 Q450 200 620 270 Q760 220 940 290 L940 330 L-20 330 Z`} fill="#4a3557" {...st} />
    <rect x={-20} y={318} width={W + 40} height={H} fill={tint} {...st} />
    {waves(360, '#ffffff55', ph)}{waves(420, '#ffffff40', ph + 1.7)}{waves(480, '#ffffff30', ph + 3.1)}
    <path d="M-20 505 Q200 470 450 500 Q700 470 940 505 L940 540 L-20 540 Z" fill="#e8dcc0" {...st} />
  </>),
  ocean: (ph, tint = '#1f5f8a') => (<>
    {sky('#2c3d63', '#7aa6c2', 'gO')}
    <rect x={-20} y={200} width={W + 40} height={H} fill={tint} {...st} />
    {waves(205, '#ffffffaa', ph, 10)}{waves(280, '#ffffff40', ph + 1)}{waves(380, '#ffffff30', ph + 2)}
  </>),
  deep: (ph, tint = '#06223a') => (<>
    {sky(tint, '#01070f', 'gD')}
    {[120, 330, 560, 760].map((x, i) => <path key={i} d={`M${x} -10 L${x + 70} -10 L${x + 160 + Math.sin(ph / 3 + i) * 20} ${H} L${x - 40} ${H} Z`} fill="#4fb3ff" opacity={0.07} />)}
    <path d="M-20 470 Q120 430 260 465 Q420 440 560 470 Q740 430 940 465 L940 540 L-20 540 Z" fill="#14202b" {...st} />
  </>),
  jungle: (ph, tint = '#1f4d2b') => (<>
    {sky('#16301f', '#3f7a45', 'gJ')}
    {[0, 1, 2, 3, 4, 5].map((i) => <ellipse key={i} cx={i * 180} cy={70} rx={140} ry={90} fill={i % 2 ? '#2c6b36' : '#235a2e'} {...st} />)}
    {[90, 380, 690].map((x, i) => <path key={i} d={`M${x} 0 Q${x + 20 + Math.sin(ph / 2 + i) * 12} 160 ${x - 10} 260`} fill="none" stroke="#5b8f3a" strokeWidth={10} />)}
    <rect x={-20} y={440} width={W + 40} height={120} fill={tint} {...st} />
    {[60, 240, 520, 800].map((x, i) => <path key={i} d={`M${x} 450 Q${x - 40} 390 ${x - 70} 400 M${x} 450 Q${x + 40} 380 ${x + 80} 395`} fill="none" stroke="#3c8a3f" strokeWidth={12} strokeLinecap="round" />)}
  </>),
  desert: (ph, tint = '#d9a35a') => (<>
    {sky('#e8794a', '#ffd38a', 'gS')}
    <circle cx={700} cy={130} r={70} fill="#fff1b8" {...st} />
    <path d="M-20 360 Q200 290 420 350 Q650 300 940 350 L940 540 L-20 540 Z" fill="#c98d48" {...st} />
    <path d="M-20 430 Q260 380 520 430 Q720 400 940 430 L940 540 L-20 540 Z" fill={tint} {...st} />
    {[0, 1, 2].map((i) => <path key={i} d={`M${100 + i * 280 + (ph * 10) % 60} ${200 + i * 30} q20 -10 40 0`} fill="none" stroke="#fff6" strokeWidth={4} />)}
  </>),
  space: (ph, tint = '#090a1c') => (<>
    <rect x={0} y={0} width={W} height={H} fill={tint} />
    {Array.from({length: 40}).map((_, i) => <circle key={i} cx={(i * 197) % W} cy={(i * 113) % H} r={(i % 3) + 1.5} fill="#fff" opacity={0.4 + 0.5 * Math.abs(Math.sin(ph / 2 + i))} />)}
  </>),
  cave: (ph, tint = '#2b2233') => (<>
    <rect x={0} y={0} width={W} height={H} fill="#120d17" />
    <path d={`M-20 -10 L940 -10 L940 120 Q860 80 820 160 Q760 60 680 120 Q600 40 520 110 Q420 30 340 120 Q260 50 180 130 Q100 60 -20 140 Z`} fill={tint} {...st} />
    {[200, 470, 720].map((x, i) => <path key={i} d={`M${x - 20} 100 L${x} ${190 + i * 20} L${x + 20} 100 Z`} fill={tint} {...st} />)}
    <path d="M-20 450 Q200 400 420 440 Q640 410 940 450 L940 540 L-20 540 Z" fill={tint} {...st} />
  </>),
  lab: (ph, tint = '#24323f') => (<>
    <rect x={0} y={0} width={W} height={H} fill={tint} />
    {Array.from({length: 10}).map((_, i) => <path key={i} d={`M${i * 100} 0 L${i * 100} 400`} stroke="#ffffff10" strokeWidth={3} />)}
    {Array.from({length: 5}).map((_, i) => <path key={i} d={`M0 ${i * 90} L${W} ${i * 90}`} stroke="#ffffff10" strokeWidth={3} />)}
    <rect x={-20} y={400} width={W + 40} height={140} fill="#5a6672" {...st} />
    <path d="M-20 420 L940 420" stroke="#ffffff22" strokeWidth={6} />
  </>),
  sky: (ph, tint = '#4f8fd0') => (<>
    {sky(tint, '#bfe2ff', 'gK')}
    {[0, 1, 2].map((i) => { const x = ((i * 330 + ph * 6) % (W + 300)) - 150; return <g key={i} transform={`translate(${x} ${80 + i * 110})`}><path d="M0 40 Q-10 0 40 5 Q60 -25 100 0 Q150 -5 140 40 Z" fill="#fff" {...st} /></g>; })}
  </>),
  night: (ph, tint = '#0e1430') => (<>
    {sky(tint, '#2a2050', 'gN')}
    {Array.from({length: 25}).map((_, i) => <circle key={i} cx={(i * 211) % W} cy={(i * 71) % 300} r={2.5} fill="#fff" opacity={0.3 + 0.6 * Math.abs(Math.sin(ph / 2 + i))} />)}
    <circle cx={720} cy={110} r={50} fill="#f4f0d0" {...st} /><circle cx={740} cy={100} r={44} fill={tint} />
    <path d="M-20 430 Q220 380 460 420 Q700 390 940 430 L940 540 L-20 540 Z" fill="#141826" {...st} />
  </>),
  snow: (ph, tint = '#9fc3dd') => (<>
    {sky(tint, '#e8f3fb', 'gW')}
    <path d="M-20 320 L160 150 L300 300 L470 120 L640 290 L780 170 L940 320 Z" fill="#7d93a8" {...st} />
    <path d="M120 188 L160 150 L200 188 Z M430 158 L470 120 L510 158 Z" fill="#fff" />
    <path d="M-20 420 Q260 380 520 420 Q720 395 940 420 L940 540 L-20 540 Z" fill="#f4f9ff" {...st} />
  </>),
  city: (ph, tint = '#1d1a33') => (<>
    {sky(tint, '#4a3a6a', 'gC')}
    {[[20, 220], [140, 160], [250, 260], [370, 120], [500, 200], [620, 150], [740, 240], [830, 180]].map(([x, y], i) => (
      <g key={i}><rect x={x} y={y} width={100} height={H} fill={i % 2 ? '#2b2747' : '#25213d'} {...st} />
        {Array.from({length: 6}).map((_, j) => <rect key={j} x={x + 20 + (j % 2) * 40} y={y + 30 + Math.floor(j / 2) * 50} width={20} height={26} fill={(i + j) % 3 ? '#ffd86b' : '#3a355c'} />)}</g>))}
  </>),
};

// ---------- benda / makhluk (titik 0,0 = alas tengah, tinggi ±180 pada s=1) ----------
const legs = (ph: number, x1: number, x2: number, y: number, len: number, col = LINE) => {
  const a = Math.sin(ph) * 14;
  return <path d={`M${x1} ${y} L${x1 + a} ${y + len} M${x2} ${y} L${x2 - a} ${y + len}`} fill="none" stroke={col} strokeWidth={7} strokeLinecap="round" />;
};
const eye = (x: number, y: number, r = 9) => (<g><circle cx={x} cy={y} r={r} fill="#fff" {...st} strokeWidth={4} /><circle cx={x + 2} cy={y} r={r * 0.35} fill={LINE} /></g>);

const ITEMS: Record<string, (p: IP) => React.ReactNode> = {
  flamingo: ({ph, c = '#ff8fb1'}) => (<g>
    {legs(ph, -6, 8, -95, 95, '#e0607f')}
    <ellipse cx={0} cy={-120} rx={50} ry={32} fill={c} {...st} />
    <path d="M-40 -120 Q-55 -150 -30 -140" fill="#e0607f" {...st} strokeWidth={4} />
    <path d="M38 -128 Q70 -190 40 -220 Q20 -245 45 -265" fill="none" stroke={LINE} strokeWidth={22} strokeLinecap="round" />
    <path d="M38 -128 Q70 -190 40 -220 Q20 -245 45 -265" fill="none" stroke={c} strokeWidth={10} strokeLinecap="round" />
    <circle cx={50} cy={-268} r={18} fill={c} {...st} />
    <path d="M64 -270 L88 -262 Q84 -246 66 -256 Z" fill="#2a2433" {...st} strokeWidth={4} />{eye(50, -273, 6)}
  </g>),
  bird: ({ph, c = '#6f8fc4'}) => { const wg = Math.sin(ph * 1.6) * 30; return (<g transform="translate(0 -60)">
    <path d={`M-10 0 Q-40 ${-30 - wg} -80 ${-10 - wg}`} fill="none" stroke={LINE} strokeWidth={18} strokeLinecap="round" />
    <ellipse cx={0} cy={0} rx={48} ry={28} fill={c} {...st} />
    <circle cx={40} cy={-20} r={20} fill={c} {...st} />{eye(46, -24, 6)}
    <path d="M58 -20 L80 -14 L58 -8 Z" fill="#ffb03b" {...st} strokeWidth={4} />
    <path d="M-46 -4 L-74 -18 L-70 8 Z" fill={c} {...st} />
    <path d={`M0 -6 Q-20 ${-40 - wg} -50 ${-30 - wg} Q-30 -10 0 -6 Z`} fill={c} {...st} />
  </g>); },
  fish: ({ph, c = '#ffb03b'}) => (<g transform={`translate(0 -60) rotate(${Math.sin(ph) * 4})`}>
    <path d={`M-50 0 L-90 ${-30 + Math.sin(ph * 2) * 8} L-90 ${30 + Math.sin(ph * 2) * 8} Z`} fill={c} {...st} />
    <ellipse cx={0} cy={0} rx={60} ry={36} fill={c} {...st} />{eye(30, -8, 9)}
    <path d="M-10 -34 Q10 -60 30 -32" fill={c} {...st} />
  </g>),
  anglerfish: ({ph, c = '#3b3f5c'}) => (<g transform="translate(0 -80)">
    <path d="M-70 0 L-110 -30 L-110 30 Z" fill={c} {...st} />
    <ellipse cx={0} cy={0} rx={80} ry={60} fill={c} {...st} />
    <path d="M30 -50 Q80 -120 110 -80" fill="none" stroke={LINE} strokeWidth={6} />
    <circle cx={110} cy={-78} r={14 + Math.sin(ph * 2) * 3} fill="#c8ff6b" {...st} strokeWidth={4} />
    <circle cx={110} cy={-78} r={36} fill="#c8ff6b" opacity={0.2} />
    <path d="M30 20 L80 10 L80 34 Z" fill="#1a1426" {...st} />
    <path d="M40 16 L46 26 L52 14 L58 26 L64 14 L70 26" fill="none" stroke="#fff" strokeWidth={4} />{eye(36, -14, 11)}
  </g>),
  whale: ({ph, c = '#4f6f9a'}) => (<g transform="translate(0 -70)">
    <path d={`M-120 0 Q-170 ${-50 + Math.sin(ph) * 10} -190 ${-40 + Math.sin(ph) * 10} Q-170 0 -190 ${40 + Math.sin(ph) * 10} Q-160 30 -120 10 Z`} fill={c} {...st} />
    <path d="M-130 0 Q-60 -80 60 -60 Q140 -40 130 20 Q60 60 -60 40 Q-120 30 -130 0 Z" fill={c} {...st} />
    <path d="M-60 30 Q40 50 128 18" fill="none" stroke="#c9d6e8" strokeWidth={10} />{eye(70, -18, 10)}
  </g>),
  octopus: ({ph, c = '#c0567a'}) => (<g transform="translate(0 -40)">
    {[-60, -30, 0, 30, 60].map((x, i) => <path key={i} d={`M${x * 0.6} -20 Q${x} 10 ${x + Math.sin(ph + i) * 20} 40`} fill="none" stroke={LINE} strokeWidth={22} strokeLinecap="round" />)}
    {[-60, -30, 0, 30, 60].map((x, i) => <path key={'c' + i} d={`M${x * 0.6} -20 Q${x} 10 ${x + Math.sin(ph + i) * 20} 40`} fill="none" stroke={c} strokeWidth={10} strokeLinecap="round" />)}
    <ellipse cx={0} cy={-80} rx={62} ry={72} fill={c} {...st} />{eye(-22, -70, 12)}{eye(22, -70, 12)}
  </g>),
  jellyfish: ({ph, c = '#b98cff'}) => (<g transform={`translate(0 ${-60 + Math.sin(ph) * 8})`}>
    {[-30, -10, 10, 30].map((x, i) => <path key={i} d={`M${x} -40 Q${x + Math.sin(ph + i) * 14} 0 ${x} 40`} fill="none" stroke={c} strokeWidth={6} />)}
    <path d="M-60 -40 Q-60 -110 0 -110 Q60 -110 60 -40 Q30 -30 0 -40 Q-30 -30 -60 -40 Z" fill={c} opacity={0.85} {...st} />{eye(-18, -70, 8)}{eye(18, -70, 8)}
  </g>),
  ant: ({ph, c = '#5a2f22'}) => (<g transform="translate(0 -40)">
    {[-26, 0, 26].map((x, i) => <path key={i} d={`M${x} 0 L${x - 14 + Math.sin(ph + i) * 10} 40 M${x} 0 L${x + 14 - Math.sin(ph + i) * 10} 40`} fill="none" stroke={LINE} strokeWidth={6} strokeLinecap="round" />)}
    <ellipse cx={-50} cy={-6} rx={34} ry={26} fill={c} {...st} />
    <ellipse cx={0} cy={-4} rx={20} ry={16} fill={c} {...st} />
    <circle cx={40} cy={-14} r={24} fill={c} {...st} />{eye(48, -20, 7)}
    <path d="M50 -34 Q60 -70 80 -70 M40 -36 Q40 -70 56 -78" fill="none" stroke={LINE} strokeWidth={5} />
  </g>),
  fungus: ({v, c = '#d8c27a'}) => { const h = 20 + v * 170; return (<g>
    <path d={`M0 0 Q-10 ${-h / 2} 0 ${-h}`} fill="none" stroke={LINE} strokeWidth={18} strokeLinecap="round" />
    <path d={`M0 0 Q-10 ${-h / 2} 0 ${-h}`} fill="none" stroke={c} strokeWidth={8} strokeLinecap="round" />
    {v > 0.6 && <ellipse cx={0} cy={-h} rx={12 + (v - 0.6) * 40} ry={9 + (v - 0.6) * 25} fill="#e9a25a" {...st} strokeWidth={4} />}
  </g>); },
  mushroom: ({c = '#d94a4a'}) => (<g>
    <path d="M-20 0 L-16 -70 L16 -70 L20 0 Z" fill="#f2e6d0" {...st} />
    <path d="M-80 -60 Q-70 -150 0 -150 Q70 -150 80 -60 Z" fill={c} {...st} />
    {[[-40, -100], [10, -125], [45, -85]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={11} fill="#fff" />)}
  </g>),
  bat: ({ph, c = '#3a2f4a'}) => { const wg = Math.sin(ph * 2) * 25; return (<g transform="translate(0 -80)">
    <path d={`M0 0 Q-40 ${-20 - wg} -90 ${-10 - wg} Q-70 10 -60 20 Q-30 10 0 10 Q30 10 60 20 Q70 10 90 ${-10 - wg} Q40 ${-20 - wg} 0 0 Z`} fill={c} {...st} />
    <circle cx={0} cy={0} r={22} fill={c} {...st} />{eye(-8, -2, 5)}{eye(8, -2, 5)}
  </g>); },
  frog: ({ph, c = '#5fbf4a'}) => (<g>
    <ellipse cx={0} cy={-45} rx={60} ry={45} fill={c} {...st} />
    {eye(-26, -92, 14)}{eye(26, -92, 14)}
    <path d={`M-30 -40 Q0 ${-25 + Math.sin(ph) * 5} 30 -40`} fill="none" {...st} />
  </g>),
  snake: ({ph, c = '#7fae3a'}) => (<g>
    <path d={`M-120 -10 Q-80 ${-50 + Math.sin(ph) * 10} -40 -10 Q0 ${30 - Math.sin(ph) * 10} 40 -10 Q70 -40 90 -40`} fill="none" stroke={LINE} strokeWidth={30} strokeLinecap="round" />
    <path d={`M-120 -10 Q-80 ${-50 + Math.sin(ph) * 10} -40 -10 Q0 ${30 - Math.sin(ph) * 10} 40 -10 Q70 -40 90 -40`} fill="none" stroke={c} strokeWidth={18} strokeLinecap="round" />
    <ellipse cx={100} cy={-44} rx={26} ry={18} fill={c} {...st} />{eye(106, -50, 6)}
  </g>),
  spider: ({ph, c = '#2d2438'}) => (<g transform="translate(0 -50)">
    {[0, 1, 2, 3].map((i) => <path key={i} d={`M0 0 Q${-50 - i * 8} ${-30 + i * 14} ${-70 - i * 6} ${10 + i * 12 + Math.sin(ph + i) * 6} M0 0 Q${50 + i * 8} ${-30 + i * 14} ${70 + i * 6} ${10 + i * 12 - Math.sin(ph + i) * 6}`} fill="none" stroke={LINE} strokeWidth={7} />)}
    <ellipse cx={0} cy={-10} rx={40} ry={34} fill={c} {...st} />{eye(-12, -16, 7)}{eye(12, -16, 7)}
  </g>),
  volcano: ({ph, c = '#6b4a3a'}) => (<g>
    {[0, 1, 2].map((i) => <circle key={i} cx={Math.sin(ph / 2 + i) * 20} cy={-230 - i * 45 - ((ph * 8) % 45)} r={26 + i * 10} fill="#8a8494" opacity={0.75} {...st} strokeWidth={4} />)}
    <path d="M-170 0 L-50 -200 L50 -200 L170 0 Z" fill={c} {...st} />
    <path d="M-50 -200 Q-30 -180 -40 -150 Q-10 -170 0 -130 Q10 -170 40 -150 Q30 -180 50 -200 Z" fill="#ff6a2b" {...st} strokeWidth={4} />
    <path d="M60 -180 L150 -10 L170 0 L90 0 Z" fill="#00000033" />
  </g>),
  tree: ({ph, c = '#3f8f45'}) => (<g>
    <path d="M-16 0 L-12 -110 L12 -110 L16 0 Z" fill="#7a5233" {...st} />
    <g transform={`rotate(${Math.sin(ph / 2) * 2} 0 -110)`}><circle cx={0} cy={-170} r={70} fill={c} {...st} /><circle cx={-50} cy={-130} r={45} fill={c} {...st} /><circle cx={50} cy={-130} r={45} fill={c} {...st} /></g>
  </g>),
  palm: ({ph, c = '#4aa04a'}) => (<g>
    <path d="M0 0 Q-10 -100 10 -200" fill="none" stroke={LINE} strokeWidth={26} strokeLinecap="round" /><path d="M0 0 Q-10 -100 10 -200" fill="none" stroke="#9a6a3c" strokeWidth={14} strokeLinecap="round" />
    {[-60, -20, 20, 60, 100].map((a, i) => <path key={i} transform={`rotate(${a + Math.sin(ph / 2 + i) * 4} 10 -200)`} d="M10 -200 Q60 -230 110 -190 Q60 -205 10 -200 Z" fill={c} {...st} />)}
  </g>),
  leaf: ({ph, c = '#4fae4a'}) => (<g transform={`rotate(${-30 + Math.sin(ph / 2) * 3})`}>
    <path d="M0 0 L0 -40" stroke="#3a7a35" strokeWidth={8} />
    <path d="M0 -40 Q-90 -120 0 -260 Q90 -120 0 -40 Z" fill={c} {...st} /><path d="M0 -40 L0 -240" stroke="#2f7a30" strokeWidth={5} />
  </g>),
  rock: ({c = '#7a7584'}) => (<g><path d="M-90 0 Q-100 -70 -40 -90 Q20 -120 70 -70 Q100 -30 90 0 Z" fill={c} {...st} /><path d="M40 -90 Q90 -50 88 0 L60 0 Q70 -50 40 -90 Z" fill="#00000030" /></g>),
  crystal: ({ph, c = '#8fe3ff'}) => (<g>{[[-40, 100, -10], [0, 160, 0], [40, 110, 12]].map(([x, h, r], i) => <path key={i} transform={`rotate(${r} ${x} 0)`} d={`M${x - 22} 0 L${x - 22} ${-h + 30} L${x} ${-h} L${x + 22} ${-h + 30} L${x + 22} 0 Z`} fill={c} opacity={0.75 + 0.2 * Math.sin(ph + i)} {...st} />)}</g>),
  cloud: ({c = '#e9eef7'}) => (<g transform="translate(0 -40)"><path d="M-90 30 Q-110 -20 -50 -15 Q-30 -60 20 -40 Q70 -60 90 -10 Q130 0 100 30 Z" fill={c} {...st} /></g>),
  sun: ({ph, c = '#ffcf4a'}) => (<g transform={`translate(0 -90) rotate(${ph * 6})`}>{Array.from({length: 10}).map((_, i) => <path key={i} transform={`rotate(${i * 36})`} d="M0 -70 L12 -100 L-12 -100 Z" fill={c} {...st} strokeWidth={4} />)}<circle r={60} fill={c} {...st} /></g>),
  moon: ({c = '#f4f0d0'}) => (<g transform="translate(0 -80)"><circle r={70} fill={c} {...st} /><circle cx={-20} cy={-15} r={12} fill="#d8d2b0" /><circle cx={25} cy={20} r={16} fill="#d8d2b0" /></g>),
  planet: ({ph, c = '#d98a4a'}) => (<g transform="translate(0 -90)"><circle r={70} fill={c} {...st} /><path d="M-60 -20 Q0 -40 60 -10 M-66 14 Q0 0 66 24" fill="none" stroke="#00000030" strokeWidth={10} /><ellipse rx={120} ry={22} fill="none" stroke={LINE} strokeWidth={14} transform={`rotate(${-15 + Math.sin(ph / 4) * 3})`} /><ellipse rx={120} ry={22} fill="none" stroke="#f0d79a" strokeWidth={6} transform={`rotate(${-15 + Math.sin(ph / 4) * 3})`} /></g>),
  blackhole: ({ph}) => (<g transform="translate(0 -100)"><ellipse rx={160} ry={40} fill="none" stroke="#ffb03b" strokeWidth={18} transform={`rotate(${ph * 4})`} opacity={0.8} /><circle r={70} fill="#000" stroke="#ff8a3d" strokeWidth={6} /></g>),
  star: ({ph, c = '#ffe66b'}) => (<g transform={`translate(0 -60) scale(${1 + Math.sin(ph) * 0.08})`}><path d="M0 -55 L16 -18 L56 -16 L24 8 L35 48 L0 25 L-35 48 L-24 8 L-56 -16 L-16 -18 Z" fill={c} {...st} /></g>),
  comet: ({c = '#9fe3ff'}) => (<g transform="translate(0 -80)"><path d="M0 0 L-200 -40 L-190 0 L-200 40 Z" fill={c} opacity={0.5} /><circle r={30} fill="#e9f6ff" {...st} /></g>),
  iceberg: ({ph}) => (<g><path d="M-80 0 L-50 -110 L-10 -150 L40 -120 L80 0 Z" fill="#eaf6ff" {...st} /><path d="M40 -120 L80 0 L50 0 Z" fill="#bcdcf0" /><path d="M-140 0 L-60 160 L90 170 L150 0 Z" fill="#9fc8e0" opacity={0.45} {...st} strokeWidth={4} /></g>),
  wave: ({ph, c = '#3f8fc4'}) => (<g><path d={`M-150 0 Q-140 -160 0 ${-200 + Math.sin(ph) * 10} Q100 -200 120 -120 Q60 -150 40 -100 Q90 -60 150 0 Z`} fill={c} {...st} /><path d="M0 -190 Q80 -190 110 -125" fill="none" stroke="#fff" strokeWidth={8} /></g>),
  thermometer: ({v, label, c = '#ff3b3b'}) => (<g>
    <rect x={-24} y={-230} width={48} height={210} rx={24} fill="#f2f2f2" {...st} />
    <rect x={-11} y={-25 - 185 * v} width={22} height={185 * v} fill={c} />
    <circle cx={0} cy={-18} r={36} fill={c} {...st} />
    {[0, 1, 2, 3, 4].map((i) => <path key={i} d={`M14 ${-60 - i * 36} L24 ${-60 - i * 36}`} stroke={LINE} strokeWidth={4} />)}
  </g>),
  gauge: ({v, c = '#ff3b3b'}) => (<g transform="translate(0 -40)">
    <path d="M-110 0 A110 110 0 0 1 110 0 Z" fill="#f2efe6" {...st} />
    <path d="M-90 0 A90 90 0 0 1 -45 -78" fill="none" stroke="#4ad66b" strokeWidth={16} />
    <path d="M-45 -78 A90 90 0 0 1 45 -78" fill="none" stroke="#ffd34a" strokeWidth={16} />
    <path d="M45 -78 A90 90 0 0 1 90 0" fill="none" stroke={c} strokeWidth={16} />
    <path transform={`rotate(${-90 + 180 * v})`} d="M-6 0 L0 -96 L6 0 Z" fill={LINE} {...st} strokeWidth={3} /><circle r={12} fill={LINE} />
  </g>),
  bacteria: ({ph, c = '#ff5a7a'}) => (<g transform="translate(0 -50)">
    {[[-60, 0, 0], [10, -40, 1], [60, 10, 2], [-10, 30, 3]].map(([x, y, i]) => (
      <g key={i} transform={`translate(${x + Math.sin(ph + i) * 8} ${y + Math.cos(ph * 0.8 + i) * 8}) rotate(${i * 40 + Math.sin(ph / 2 + i) * 15})`}>
        <rect x={-34} y={-14} width={68} height={28} rx={14} fill={c} {...st} strokeWidth={4} />
        <path d={`M34 0 Q48 ${Math.sin(ph * 2 + i) * 10} 60 0`} fill="none" stroke={LINE} strokeWidth={4} />
        <circle cx={14} cy={-3} r={4} fill={LINE} />
      </g>))}
  </g>),
  virus: ({ph, c = '#7ad65a'}) => (<g transform={`translate(0 -80) rotate(${ph * 5})`}>{Array.from({length: 8}).map((_, i) => <g key={i} transform={`rotate(${i * 45})`}><path d="M0 -50 L0 -75" stroke={LINE} strokeWidth={6} /><circle cy={-78} r={10} fill={c} {...st} strokeWidth={4} /></g>)}<circle r={52} fill={c} {...st} /></g>),
  atom: ({ph, c = '#6bd0ff'}) => (<g transform="translate(0 -100)">{[0, 60, 120].map((a, i) => <ellipse key={i} rx={90} ry={30} fill="none" stroke={c} strokeWidth={6} transform={`rotate(${a + ph * 3})`} />)}<circle r={18} fill="#ff6b6b" {...st} strokeWidth={4} /></g>),
  dna: ({ph}) => (<g transform="translate(0 -20)">{Array.from({length: 9}).map((_, i) => { const y = -i * 22; const x = Math.sin(ph / 2 + i * 0.7) * 40; return <g key={i}><path d={`M${x} ${y} L${-x} ${y}`} stroke="#ffffff88" strokeWidth={4} /><circle cx={x} cy={y} r={8} fill="#ff6b8a" {...st} strokeWidth={3} /><circle cx={-x} cy={y} r={8} fill="#6bd0ff" {...st} strokeWidth={3} /></g>; })}</g>),
  beaker: ({ph, c = '#7dff8a'}) => (<g><path d="M-40 -170 L-40 -100 L-80 -10 Q-80 0 -70 0 L70 0 Q80 0 80 -10 L40 -100 L40 -170 Z" fill="#e9f6ff" opacity={0.9} {...st} /><path d="M-62 -40 L62 -40 L78 -8 Q78 -2 70 -2 L-70 -2 Q-78 -2 -78 -8 Z" fill={c} />{[0, 1, 2].map((i) => <circle key={i} cx={-20 + i * 20} cy={-50 - ((ph * 10 + i * 25) % 90)} r={7} fill={c} {...st} strokeWidth={3} />)}</g>),
  magnifier: ({ph}) => (<g transform={`translate(${Math.sin(ph / 2) * 20} -110) rotate(-20)`}><circle r={60} fill="#bfe8ff" opacity={0.55} {...st} strokeWidth={10} /><path d="M42 42 L100 100" stroke={LINE} strokeWidth={26} strokeLinecap="round" /><path d="M48 48 L96 96" stroke="#8a5a3a" strokeWidth={12} strokeLinecap="round" /><path d="M-30 -20 Q-20 -40 0 -44" fill="none" stroke="#fff" strokeWidth={8} /></g>),
  pyramid: ({c = '#e2b46a'}) => (<g><path d="M-160 0 L0 -180 L160 0 Z" fill={c} {...st} /><path d="M0 -180 L160 0 L40 0 Z" fill="#00000030" /><path d="M-107 -60 L107 -60 M-53 -120 L53 -120" stroke="#00000030" strokeWidth={5} /></g>),
  mummy: ({ph, c = '#e8dcc0'}) => (<g transform={`rotate(${Math.sin(ph / 2) * 3})`}>
    <path d="M-40 0 L-44 -150 Q-44 -200 0 -200 Q44 -200 44 -150 L40 0 Z" fill={c} {...st} />
    {[-170, -140, -110, -80, -50, -20].map((y, i) => <path key={i} d={`M-44 ${y} L44 ${y - 14}`} stroke="#b8a888" strokeWidth={5} />)}
    <rect x={-30} y={-180} width={60} height={20} rx={8} fill="#2a2433" />{eye(-12, -170, 7)}{eye(14, -170, 7)}
  </g>),
  ghost: ({ph, c = '#eef2ff'}) => (<g transform={`translate(0 ${-20 + Math.sin(ph) * 10})`} opacity={0.9}>
    <path d={`M-60 0 L-60 -110 Q-60 -170 0 -170 Q60 -170 60 -110 L60 0 L40 ${-15 + Math.sin(ph * 2) * 6} L20 0 L0 ${-15 - Math.sin(ph * 2) * 6} L-20 0 L-40 -15 Z`} fill={c} {...st} />
    <ellipse cx={-20} cy={-110} rx={10} ry={16} fill={LINE} /><ellipse cx={20} cy={-110} rx={10} ry={16} fill={LINE} /><ellipse cx={0} cy={-75} rx={12} ry={14} fill={LINE} />
  </g>),
  submarine: ({ph, c = '#ffcf3a'}) => (<g transform={`translate(0 ${-70 + Math.sin(ph) * 6})`}>
    <rect x={-120} y={-45} width={240} height={90} rx={45} fill={c} {...st} /><rect x={-20} y={-90} width={70} height={50} rx={10} fill={c} {...st} />
    {[-60, 0, 60].map((x, i) => <circle key={i} cx={x} cy={0} r={18} fill="#7fd0ff" {...st} strokeWidth={5} />)}
    <path d={`M-120 0 L-150 ${-20 + Math.sin(ph * 3) * 10} L-150 ${20 - Math.sin(ph * 3) * 10} Z`} fill="#8f96a3" {...st} />
  </g>),
  ship: ({ph, c = '#c94a3a'}) => (<g transform={`rotate(${Math.sin(ph / 2) * 3})`}><path d="M-140 -60 L140 -60 L100 0 L-110 0 Z" fill={c} {...st} /><rect x={-60} y={-120} width={110} height={60} fill="#f2efe6" {...st} /><rect x={-10} y={-170} width={30} height={50} fill="#2a2433" {...st} /></g>),
  rocket: ({ph, c = '#e9edf5'}) => (<g><path d={`M-20 0 Q0 ${60 + Math.sin(ph * 3) * 15} 20 0 Z`} fill="#ff8a3d" {...st} strokeWidth={4} /><path d="M-36 -10 L-36 -160 Q0 -240 36 -160 L36 -10 Z" fill={c} {...st} /><circle cx={0} cy={-130} r={18} fill="#7fd0ff" {...st} strokeWidth={5} /><path d="M-36 -60 L-70 -10 L-36 -10 Z M36 -60 L70 -10 L36 -10 Z" fill="#ff4a4a" {...st} /></g>),
  satellite: ({ph}) => (<g transform={`translate(0 -100) rotate(${Math.sin(ph / 3) * 10})`}><rect x={-140} y={-20} width={90} height={40} fill="#3b6fd0" {...st} /><rect x={50} y={-20} width={90} height={40} fill="#3b6fd0" {...st} /><rect x={-40} y={-40} width={80} height={80} rx={10} fill="#d8d2c4" {...st} /><path d="M0 -40 L0 -80" stroke={LINE} strokeWidth={6} /><circle cy={-86} r={8} fill="#ff4a4a" /></g>),
  plane: ({c = '#e9edf5'}) => (<g transform="translate(0 -80)"><path d="M-130 0 Q-130 -20 -100 -20 L110 -20 Q150 -10 150 0 Q150 10 110 20 L-100 20 Q-130 20 -130 0 Z" fill={c} {...st} /><path d="M-10 -10 L-60 -90 L-30 -90 L40 -10 Z M-10 10 L-60 90 L-30 90 L40 10 Z M-110 -15 L-140 -60 L-120 -60 L-90 -15 Z" fill="#9aa4b8" {...st} /></g>),
  house: ({c = '#c9a27a'}) => (<g><rect x={-80} y={-110} width={160} height={110} fill={c} {...st} /><path d="M-100 -100 L0 -190 L100 -100 Z" fill="#8a3a3a" {...st} /><rect x={-20} y={-60} width={40} height={60} fill="#5a3a2a" {...st} /><rect x={30} y={-90} width={34} height={30} fill="#ffd86b" {...st} strokeWidth={4} /></g>),
  globe: ({ph}) => (<g transform="translate(0 -110)"><circle r={100} fill="#3f8fd0" {...st} />
    <g transform={`translate(${((ph * 8) % 200) - 100} 0)`}><path d="M-60 -50 Q-20 -80 10 -40 Q0 0 -40 10 Q-80 -10 -60 -50 Z M30 10 Q70 0 80 40 Q50 70 30 40 Z M-160 -30 Q-130 -60 -110 -20 Q-130 10 -160 -30 Z" fill="#5fbf4a" {...st} strokeWidth={4} /></g>
    <circle r={100} fill="none" {...st} /></g>),
  pin: ({ph, c = '#ff3b5c'}) => (<g transform={`translate(0 ${-Math.abs(Math.sin(ph)) * 12})`}><path d="M0 0 Q-50 -80 -50 -110 A50 50 0 1 1 50 -110 Q50 -80 0 0 Z" fill={c} {...st} /><circle cx={0} cy={-112} r={18} fill="#fff" {...st} strokeWidth={4} /></g>),
  clock: ({ph}) => (<g transform="translate(0 -100)"><circle r={80} fill="#f2efe6" {...st} /><path d={`M0 0 L0 -50`} stroke={LINE} strokeWidth={8} strokeLinecap="round" transform={`rotate(${ph * 30})`} /><path d="M0 0 L36 0" stroke={LINE} strokeWidth={8} strokeLinecap="round" transform={`rotate(${ph * 3})`} /><circle r={8} fill={LINE} /></g>),
  eye: ({ph}) => { const bl = Math.floor(ph * 2) % 13 === 0 ? 0.1 : 1; return (<g transform={`translate(0 -90) scale(1 ${bl})`}><path d="M-110 0 Q0 -90 110 0 Q0 90 -110 0 Z" fill="#fff" {...st} /><circle cx={Math.sin(ph / 2) * 20} r={36} fill="#c94a3a" {...st} /><circle cx={Math.sin(ph / 2) * 20} r={14} fill={LINE} /></g>); },
  soundwave: ({ph, c = '#9fe3ff'}) => (<g transform="translate(0 -100)">{[0, 1, 2, 3].map((i) => { const r = 30 + ((ph * 20 + i * 40) % 160); return <circle key={i} r={r} fill="none" stroke={c} strokeWidth={8} opacity={1 - r / 190} />; })}<circle r={20} fill={c} {...st} /></g>),
  hazard: ({ph, c = '#ffd23a'}) => (<g transform={`translate(0 -10) scale(${1 + Math.abs(Math.sin(ph)) * 0.05})`}><path d="M0 -190 L110 0 L-110 0 Z" fill={c} {...st} strokeWidth={9} /><rect x={-8} y={-130} width={16} height={70} rx={6} fill={LINE} /><circle cy={-36} r={10} fill={LINE} /></g>),
  nest: () => (<g><path d="M-80 0 Q-90 -40 -60 -50 L60 -50 Q90 -40 80 0 Z" fill="#9a7048" {...st} />{[0, 1, 2].map((i) => <ellipse key={i} cx={-30 + i * 30} cy={-55} rx={18} ry={22} fill="#f6f0e2" {...st} strokeWidth={4} />)}</g>),
  egg: () => (<g><ellipse cx={0} cy={-50} rx={38} ry={50} fill="#f6f0e2" {...st} /></g>),
  bone: () => (<g transform="translate(0 -30)"><path d="M-70 -8 L70 -8 L70 8 L-70 8 Z" fill="#f2ead8" {...st} /><circle cx={-74} cy={-12} r={14} fill="#f2ead8" {...st} /><circle cx={-74} cy={12} r={14} fill="#f2ead8" {...st} /><circle cx={74} cy={-12} r={14} fill="#f2ead8" {...st} /><circle cx={74} cy={12} r={14} fill="#f2ead8" {...st} /></g>),
  question: ({ph, c = '#ffd23a'}) => (<g transform={`translate(0 -40) rotate(${Math.sin(ph) * 8})`}><text x={0} y={0} textAnchor="middle" fontSize={180} fontWeight={900} fill={c} stroke={LINE} strokeWidth={8} paintOrder="stroke" fontFamily="Baloo2Local, sans-serif">?</text></g>),
  exclaim: ({ph, c = '#ff4a4a'}) => (<g transform={`translate(0 -40) scale(${1 + Math.abs(Math.sin(ph * 1.5)) * 0.1})`}><text x={0} y={0} textAnchor="middle" fontSize={180} fontWeight={900} fill={c} stroke={LINE} strokeWidth={8} paintOrder="stroke" fontFamily="Baloo2Local, sans-serif">!</text></g>),
  arrow: ({ph, c = '#ffd23a'}) => (<g transform={`translate(${Math.sin(ph * 1.5) * 12} -40)`}><path d="M-80 -18 L20 -18 L20 -45 L80 0 L20 45 L20 18 L-80 18 Z" fill={c} {...st} /></g>),
  text: ({label = '', c = '#ffd23a'}) => (<g transform="translate(0 -30) rotate(-3)">
    <rect x={-(label.length * 19 + 30)} y={-50} width={label.length * 38 + 60} height={84} rx={18} fill={c} {...st} />
    <text x={0} y={12} textAnchor="middle" fontSize={56} fontWeight={800} fill={LINE} fontFamily="Baloo2Local, sans-serif">{label}</text>
  </g>),
  emoji: ({label = '❓'}) => (<text x={0} y={0} textAnchor="middle" fontSize={170} fontFamily="'Noto Color Emoji', sans-serif">{label}</text>),
};
export const SCENE_ITEMS = Object.keys(ITEMS); export const SCENE_BGS = Object.keys(BG);

// ---------- efek partikel ----------
const FX: Record<string, (tq: number) => React.ReactNode> = {
  bubbles: (t) => Array.from({length: 14}).map((_, i) => { const y = H - ((t * (30 + (i % 4) * 12) + i * 67) % (H + 40)); return <circle key={i} cx={(i * 131) % W + Math.sin(t * 2 + i) * 10} cy={y} r={5 + (i % 3) * 4} fill="none" stroke="#ffffffaa" strokeWidth={3} />; }),
  steam: (t) => Array.from({length: 8}).map((_, i) => { const k = ((t * 0.4 + i / 8) % 1); return <circle key={i} cx={(i * 117) % W + Math.sin(t + i) * 30} cy={H - 80 - k * 300} r={20 + k * 40} fill="#ffffff" opacity={0.25 * (1 - k)} />; }),
  spores: (t) => Array.from({length: 24}).map((_, i) => { const k = ((t * 0.12 + i / 24) % 1); return <circle key={i} cx={(i * 97) % W + Math.sin(t * 1.5 + i) * 25} cy={k * H} r={4 + (i % 3) * 2} fill="#e9ffb0" opacity={0.85} />; }),
  rain: (t) => Array.from({length: 30}).map((_, i) => { const y = ((t * 600 + i * 83) % (H + 60)) - 30; const x = (i * 61) % W; return <path key={i} d={`M${x} ${y} L${x - 8} ${y + 30}`} stroke="#bfe2ff" strokeWidth={4} opacity={0.7} />; }),
  snow: (t) => Array.from({length: 30}).map((_, i) => <circle key={i} cx={(i * 61) % W + Math.sin(t + i) * 15} cy={((t * 50 + i * 47) % (H + 20)) - 10} r={4 + (i % 3)} fill="#fff" />),
  stars: (t) => Array.from({length: 20}).map((_, i) => <circle key={i} cx={(i * 173) % W} cy={(i * 89) % (H - 100)} r={3} fill="#fff" opacity={0.3 + 0.7 * Math.abs(Math.sin(t * 2 + i))} />),
  dust: (t) => Array.from({length: 18}).map((_, i) => <circle key={i} cx={((i * 151 + t * 25) % W)} cy={(i * 79) % H + Math.sin(t + i) * 10} r={3} fill="#f2e6d0" opacity={0.5} />),
  sparkle: (t) => Array.from({length: 10}).map((_, i) => { const s = Math.abs(Math.sin(t * 2.5 + i * 1.3)); return <path key={i} transform={`translate(${(i * 197) % W} ${(i * 113) % (H - 80) + 40}) scale(${s})`} d="M0 -16 L4 -4 L16 0 L4 4 L0 16 L-4 4 L-16 0 L-4 -4 Z" fill="#fff6a8" />; }),
  embers: (t) => Array.from({length: 18}).map((_, i) => { const k = ((t * 0.3 + i / 18) % 1); return <circle key={i} cx={(i * 109) % W + Math.sin(t * 3 + i) * 20} cy={H - k * H} r={4} fill="#ffb03b" opacity={1 - k} />; }),
  glow: (t) => Array.from({length: 12}).map((_, i) => <circle key={i} cx={(i * 157) % W} cy={(i * 97) % H} r={5} fill="#7dffea" opacity={0.3 + 0.6 * Math.abs(Math.sin(t * 1.3 + i))} />),
};

// ---------- animasi per benda ----------
const startOf = (it: SceneItem, words: Word[] | undefined, segStart: number, dur: number) => {
  if (it.on && words) {
    const key = it.on.toLowerCase();
    const w = words.find((x) => x.w.toLowerCase().replace(/[^a-z0-9°%]/g, '').includes(key));
    if (w) return w.s - segStart - 0.1;
  }
  return (it.at || 0) * dur;
};

const Item: React.FC<{it: SceneItem; lt: number; tq: number; dur: number; t0: number; i: number}> = ({it, lt, tq, dur, t0, i}) => {
  const draw = ITEMS[it.k] || ITEMS.emoji;
  const dt = Math.floor((lt - t0) * 12) / 12;
  if (dt < 0) return null;
  const pop = it.anim === 'grow' || it.anim === 'fall' ? 1 : (() => { const k = Math.min(1, dt / 0.35); return k >= 1 ? 1 : 1 + 2.2 * Math.pow(k - 1, 3) + 1.2 * Math.pow(k - 1, 2); })();
  let x = (it.x ?? 0.5) * W; let y = (it.y ?? 0.85) * H; let rot = 0; let sc = (it.s ?? 1);
  const dir = it.flip ? -1 : 1; const ph = tq * 6 + i;
  let v = it.value ?? 0.7;
  switch (it.anim) {
    case 'walk': x += dt * 55 * dir; y -= Math.abs(Math.sin(ph)) * 6; break;
    case 'swim': x += dt * 60 * dir; y += Math.sin(ph / 2) * 12; break;
    case 'fly': x += dt * 110 * dir; y += Math.sin(ph / 1.5) * 18; break;
    case 'bob': case 'float': y += Math.sin(ph / 2.5) * 10; break;
    case 'grow': v = Math.min(1, dt / 1.6) * (it.value ?? 1); sc *= 0.4 + 0.6 * Math.min(1, dt / 0.8); break;
    case 'pulse': sc *= 1 + Math.sin(ph) * 0.06; break;
    case 'shake': x += Math.sin(tq * 40) * 6; break;
    case 'spin': rot = dt * 90; break;
    case 'fall': { const k = Math.min(1, dt / 0.6); y -= (1 - k) * (1 - k) * 600; break; }
    case 'rise': y -= dt * 40; break;
    case 'sink': y += dt * 35; break;
    case 'climb': y -= dt * 45; break;
    case 'fill': v = Math.min(1, dt / 1.5) * (it.value ?? 0.9); break;
  }
  const label = it.label && it.k !== 'text' && it.k !== 'emoji';
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${sc * pop * dir} ${sc * pop})`} filter={it.stone ? 'url(#stone)' : undefined}>
      {draw({ph, v, c: it.stone ? undefined : it.color, label: it.label, lt: dt})}
      {label && (
        <g transform={`scale(${dir} 1) translate(0 30)`}>
          <rect x={-(it.label!.length * 15 + 20)} y={-6} width={it.label!.length * 30 + 40} height={60} rx={14} fill="#fff6d6" {...st} strokeWidth={5} />
          <text x={0} y={40} textAnchor="middle" fontSize={42} fontWeight={800} fill={LINE} fontFamily="Baloo2Local, sans-serif">{it.label}</text>
        </g>
      )}
    </g>
  );
};

// ---------- monitor ----------
export const SceneScreen: React.FC<{
  scene?: Scene; emoji: string; label: string; t: number; segStart: number; segEnd: number; words?: Word[]; accent: string;
  x: number; y: number; w: number; h: number; img?: string; seed?: number;
}> = ({scene, emoji, label, t, segStart, segEnd, words, accent, x, y, w, h, img, seed = 0}) => {
  const lt = t - segStart; const tq = Math.floor(t * 12) / 12; const dur = Math.max(1, segEnd - segStart);
  const ph = tq * 6; const boil = Math.floor(t * 12) % 3;
  const sc = scene || {bg: 'night', items: [{k: 'emoji', label: emoji, anim: 'bob', y: 0.8}]};
  const bg = BG[sc.bg || 'night'] || BG.night;
  const camK = Math.min(1, lt / dur);
  const cam = sc.cam === 'zoomin' ? `translate(${W / 2} ${H / 2}) scale(${1 + 0.15 * camK}) translate(${-W / 2} ${-H / 2})`
    : sc.cam === 'pan' ? `translate(${-40 * camK + 20} 0)` : '';
  const sw = Math.max(0, 1 - lt / 0.18); // pindah "channel"
  const pad = 22; const bar = 64; const sx = (w - 2 * pad) / W; const sy = (h - bar - 2 * pad) / H;
  return (
    <>
    <svg width={w} height={h} x={x} y={y} style={{position: 'absolute', left: x, top: y, overflow: 'visible'}}>
      <defs>
        <filter id="boil2" x="-5%" y="-5%" width="110%" height="110%">
          <feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves={1} seed={boil + 7} />
          <feDisplacementMap in="SourceGraphic" scale={4} />
        </filter>
        <filter id="stone"><feColorMatrix type="matrix" values="0.3 0.45 0.1 0 0.08  0.3 0.45 0.1 0 0.07  0.3 0.45 0.1 0 0.06  0 0 0 1 0" /></filter>
        <clipPath id="scr"><rect x={0} y={0} width={W} height={H} rx={18} /></clipPath>
      </defs>
      <g filter="url(#boil2)">
        {/* rangka monitor */}
        <rect x={10} y={14} width={w - 20} height={h - 14} rx={40} fill="#00000066" />
        <rect x={0} y={0} width={w - 10} height={h - 14} rx={40} fill="#3a3550" stroke={LINE} strokeWidth={8} />
        <rect x={pad} y={14} width={w - 10 - 2 * pad} height={bar - 22} rx={14} fill={accent} stroke={LINE} strokeWidth={6} />
        <text x={(w - 10) / 2} y={bar - 18} textAnchor="middle" fontSize={34} fontWeight={800} fill={LINE} fontFamily="Baloo2Local, sans-serif" letterSpacing={3}>{label.toUpperCase()}</text>
        <circle cx={pad + 26} cy={35} r={9} fill={Math.floor(t * 2) % 2 ? '#ff3b5c' : '#5a1020'} stroke={LINE} strokeWidth={4} />
      </g>
    </svg>
      {img && (
        <div style={{position: 'absolute', left: x + pad, top: y + bar, width: W * sx, height: H * sy, borderRadius: 18 * sx, overflow: 'hidden', background: '#000'}}>
          <Img src={staticFile(img)} style={{width: '100%', height: '100%', objectFit: 'cover',
            transform: `scale(${1.04 + 0.12 * camK}, ${(1.04 + 0.12 * camK) * (1 - sw * 0.9)}) translate(${(seed % 2 ? -1 : 1) * (camK * 3 - 1.5)}%, ${seed % 3 === 0 ? camK * 2 - 1 : 0}%)`,
            filter: 'contrast(1.05) saturate(1.05)'}} />
        </div>
      )}
      <svg width={w} height={h} style={{position: 'absolute', left: x, top: y, overflow: 'visible'}}>
      <g transform={`translate(${pad} ${bar}) scale(${sx} ${sy})`}>
        <g clipPath="url(#scr)">
          <g transform={`translate(0 ${H / 2}) scale(1 ${1 - sw * 0.9}) translate(0 ${-H / 2})`}>
            <g transform={cam} filter="url(#boil2)">
              {!img && bg(ph, sc.tint)}
              {(sc.items || []).map((it, i) => {
                const n = Math.min(6, it.n || 1);
                return Array.from({length: n}).map((_, j) => (
                  <Item key={i + '-' + j} it={n > 1 ? {...it, x: (it.x ?? 0.5) + (j - (n - 1) / 2) * 0.22, s: (it.s ?? 1) * (j % 2 ? 0.85 : 1)} : it}
                    lt={lt} tq={tq + j * 0.37} dur={dur} t0={startOf(it, words, segStart, dur) + j * 0.15} i={i * 7 + j} />
                ));
              })}
              {sc.fx && FX[sc.fx] && FX[sc.fx](tq)}
            </g>
          </g>
          {/* garis layar + kilau */}
          {Array.from({length: 26}).map((_, i) => <rect key={i} x={0} y={i * 20} width={W} height={4} fill="#000" opacity={0.12} />)}
          <rect x={0} y={0} width={W} height={H} fill="#fff" opacity={sw * 0.8} />
          <path d={`M0 0 L${W * 0.35} 0 L${W * 0.15} ${H} L0 ${H} Z`} fill="#fff" opacity={0.05} />
        </g>
        <rect x={0} y={0} width={W} height={H} rx={18} fill="none" stroke={LINE} strokeWidth={10} />
      </g>
    </svg>
    </>
  );
};
