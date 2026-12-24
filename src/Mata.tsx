// Ikon Kokoh Klepon (branding/profile.html) versi datar yang hidup: melirik, berkedip, pupil melebar dan menyempit.
// Gerakannya tetap sama setiap render karena dihitung dari waktu, bukan angka acak.
import React from 'react';
import {Easing, interpolate} from 'remotion';

const J = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
const acak = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const deret = (jeda: (n: number) => number) => { const a: number[] = [0]; while (a[a.length - 1] < 1200) a.push(a[a.length - 1] + jeda(a.length)); return a; };
const LIRIK = deret((n) => 1.2 + 1.9 * acak(n)), KEDIP = deret((n) => 2.6 + 2.6 * acak(n + 900));
const SASARAN: [number, number][] = [[0, 0], [-0.8, -0.3], [-0.45, 0.5], [0.15, -0.1], [-1, 0.1], [0.7, -0.2], [-0.6, -0.7]];
const ke = (n: number): [number, number] => (n <= 0 ? [0, 0] : SASARAN[Math.floor(acak(n + 40) * SASARAN.length)]);

export const Mata: React.FC<{t: number; lebar: number; buka?: number; arah?: [number, number]; kuat?: number; kedipDi?: number[]}> = ({t, lebar, buka = 1, arah, kuat = 1, kedipDi}) => {
  let i = 0; while (i + 1 < LIRIK.length && t >= LIRIK[i + 1]) i++;
  let j = 0; while (j + 1 < KEDIP.length && t >= KEDIP[j + 1]) j++;
  const m = interpolate(t, [LIRIK[i], LIRIK[i] + 0.16], [0, 1], {...J, easing: Easing.out(Easing.cubic)});
  const dari = ke(i - 1), sampai = ke(i);
  const lirik = [0, 1].map((n) => dari[n] + (sampai[n] - dari[n]) * m) as [number, number];
  const [gx, gy] = arah ? ([0, 1].map((n) => lirik[n] + (arah[n] - lirik[n]) * kuat) as [number, number]) : lirik;
  const tutupLalu = (u: number) => interpolate(u, [0, 0.08, 0.11, 0.26], [0, 1, 1, 0], J);
  const kedip = kedipDi ? Math.max(...kedipDi.map((k) => tutupLalu(t - k))) : j === 0 ? 0 : tutupLalu(t - KEDIP[j]);
  const tutup = Math.max(kedip, 1 - buka);
  const atas = 150 + 455 * tutup, x = 400 + gx * 125, y = 400 + gy * 30, pupil = 36 + 7 * Math.sin(t * 0.9) + 4 * Math.sin(t * 2.3);
  const bentuk = `M90 400 Q400 ${atas} 710 400 Q400 650 90 400 Z`, id = `mata-${Math.round(lebar)}`;
  return (
    <svg width={lebar} height={lebar * 300 / 660} viewBox="70 250 660 300" style={{display: 'block', overflow: 'visible'}}>
      <defs><clipPath id={id}><path d={bentuk} /></clipPath></defs>
      <path d={bentuk} fill="#f2e6d8" />
      <g clipPath={`url(#${id})`}>
        <g stroke="#c4695f" strokeWidth={5} fill="none"><path d="M150 380 q60 -10 110 20" /><path d="M640 420 q-60 15 -110 -15" /><path d="M200 470 q50 -20 90 -5" /><path d="M600 330 q-40 10 -80 0" /></g>
        <circle cx={x} cy={y} r={144} fill="#7a0d08" /><circle cx={x} cy={y} r={120} fill="#e8341c" /><circle cx={x} cy={y} r={76} fill="#ff8a3a" />
        <ellipse cx={x} cy={y} rx={pupil} ry={116} fill="#000" /><circle cx={x + 55} cy={y - 55} r={22} fill="#fff" />
      </g>
      <path d={bentuk} fill="none" stroke="#000" strokeWidth={14} strokeLinejoin="round" />
    </svg>
  );
};
