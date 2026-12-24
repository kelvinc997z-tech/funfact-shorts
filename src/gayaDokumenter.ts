// Warna, huruf, dan helper waktu yang dipakai bersama oleh Dokumenter.tsx dan grafik per topik.
import {Easing, interpolate} from 'remotion';
import type React from 'react';

export const FONT = 'Inter, "Noto Color Emoji", sans-serif';
export const TINTA = '#f4f7f6', TINTA2 = '#b9c6c4', DASAR = '#04141a', AIR = '#0b3a47', DARAT = '#8a7a58', AKSEN = '#36d6b0', AWAS = '#ffb35c';
export const J = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
export const naik = (t: number, a: number, d = 0.6) => interpolate(t, [a, a + d], [0, 1], {...J, easing: Easing.out(Easing.cubic)});
// Permintaan pemilik 24 Des 2026: tulisan polos. Tidak ada gradasi, bayangan, atau kata berwarna; keterbacaan datang dari latar rata.
export const label: React.CSSProperties = {fontFamily: FONT, color: TINTA, fontWeight: 700};
export const KOTAK = 'rgba(3,12,16,.72)';
export type G = {t: number; d: number; mode?: string; tanda?: number[]};   // tanda: detik saat kata kunci diucapkan narator
