// Gaya "film horor bercerita": gambar penuh layar, satu narator, gerak kamera ala film,
// letterbox, grain, subtitle sinematik, kartu judul & kartu lokasi.
import React from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

type Word = {w: string; s: number; e: number};
type Seg = {say: string; show?: string; caption?: string; shotFiles?: string[]; depthFiles?: (string | null)[]; label?: string};
type Ev = {t: number; kind: 'punch' | 'scare' | 'blackout'; until?: number};
export type FilmProps = {
  id: string; hook: string; duration: number; audio: string; series?: string;
  theme: {bg1: string; bg2: string; accent: string; hl: string};
  segments: Seg[]; timings: {start: number; end: number; words?: Word[]}[];
  teaser?: {text: string; from: number; to: number}; events?: Ev[]; mood?: string; brand?: string; endcard?: {title: string; sub?: string};
  atmos?: 'dust' | 'embers' | 'snow' | 'rain' | 'spores' | 'glow' | 'none';
};

const FONT = 'Inter, "Noto Color Emoji", sans-serif';
const BAR = 120; // letterbox
const XF = 0.45; // durasi crossfade antar shot (detik)

type Shot = {src: string; depth?: string | null; a: number; b: number; g: number; seg: number};

const buildShots = (p: FilmProps): Shot[] => {
  const out: Shot[] = []; let g = 0;
  p.segments.forEach((s, i) => {
    const a = i === 0 ? 0 : p.timings[i].start - 0.15;
    const b = p.timings[i + 1] ? p.timings[i + 1].start - 0.15 : p.duration;
    const files = s.shotFiles && s.shotFiles.length ? s.shotFiles : out.length ? [out[out.length - 1].src] : [];
    const n = files.length;
    const depths = s.shotFiles && s.shotFiles.length ? s.depthFiles || [] : out.length ? [out[out.length - 1].depth] : [];
    files.forEach((f, k) => { out.push({src: f, depth: depths[k] || null, a: a + ((b - a) * k) / n, b: a + ((b - a) * (k + 1)) / n, g: g++, seg: i}); });
  });
  return out;
};

// Parallax 2.5D: piksel digeser sesuai peta kedalaman (dekat bergeser lebih jauh dari latar),
// arah dan besar geseran beranimasi sepanjang shot -> terasa seperti kamera bergerak di ruang 3D.
const PX = 46; // besar parallax (px)
const ShotLayer: React.FC<{s: Shot; t: number; opacity: number; calm?: boolean}> = ({s, t, opacity, calm}) => {
  const k = Math.min(1, Math.max(0, (t - s.a) / Math.max(0.5, s.b - s.a + XF)));
  const e = k * k * (3 - 2 * k); // gerak halus (ease)
  const mode = s.g % 4; // variasi gerak kamera
  const z0 = mode === 1 ? 1.2 : 1.08; const z1 = mode === 1 ? 1.09 : 1.2;
  const z = z0 + (z1 - z0) * e;
  const dx = (mode === 2 ? -1 : mode === 3 ? 1 : 0) * (e * 3 - 1.5);
  const dy = (mode === 0 ? -1 : mode === 1 ? 1 : 0) * (e * 2.4 - 1.2);
  const vertical = mode === 0 || mode === 1; // shot naik/turun: parallax vertikal, lainnya horizontal
  const dir = mode === 2 || mode === 1 ? -1 : 1;
  const sc = dir * PX * (1 - 2 * e);
  const id = `dm${s.g}`;
  const grade = calm ? 'contrast(1.04) saturate(1.06) brightness(1.0)' : 'contrast(1.12) saturate(0.82) brightness(0.92)';
  const {fps} = useVideoConfig();
  if (/\.mp4$/i.test(s.src)) { // klip video asli: sudah bergerak sendiri, cukup dorongan kamera tipis
    return (
      <AbsoluteFill style={{opacity}}>
        <div style={{position: 'absolute', inset: 0, transform: `scale(${1 + 0.05 * e})`}}>
          <Sequence from={Math.round(s.a * fps)} layout="none">
            <OffthreadVideo src={staticFile(s.src)} muted style={{width: 1080, height: 1920, objectFit: 'cover', display: 'block', filter: grade}} />
          </Sequence>
        </div>
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{opacity}}>
      {s.depth && (
        <>
          <Img src={staticFile(s.depth)} style={{position: 'absolute', width: 1, height: 1, opacity: 0}} />
          <svg width="0" height="0" style={{position: 'absolute'}}>
            <filter id={id} x="0" y="0" width="1080" height="1920" filterUnits="userSpaceOnUse" primitiveUnits="userSpaceOnUse" colorInterpolationFilters="sRGB">
              <feImage href={staticFile(s.depth)} x="0" y="0" width="1080" height="1920" preserveAspectRatio="none" result="d" />
              <feDisplacementMap in="SourceGraphic" in2="d" scale={sc} xChannelSelector={vertical ? 'G' : 'R'} yChannelSelector={vertical ? 'B' : 'G'} />
            </filter>
          </svg>
        </>
      )}
      <div style={{position: 'absolute', inset: 0, transform: `scale(${z}) translate(${dx}%, ${dy}%)`}}>
        <Img src={staticFile(s.src)} style={{width: 1080, height: 1920, objectFit: 'cover', display: 'block',
          filter: s.depth ? `url(#${id}) ${grade}` : grade}} />
      </div>
    </AbsoluteFill>
  );
};

// Suasana bergerak: kabut mengalir + partikel melayang (debu/bara/salju/hujan/spora)
const Atmos: React.FC<{f: number; kind: string; tint: string}> = ({f, kind, tint}) => {
  const t = f / 30;
  const fog = (
    <>
      {[0, 1, 2].map((i) => (
        <div key={i} style={{position: 'absolute', left: -600 + ((t * (14 + i * 7) + i * 500) % 2200) - 300, top: 300 + i * 420, width: 1400, height: 700,
          background: `radial-gradient(ellipse at center, ${i === 1 ? tint : '#cfd8dc'}55 0%, transparent 65%)`, filter: 'blur(40px)', opacity: 0.32, mixBlendMode: 'screen'}} />
      ))}
    </>
  );
  if (kind === 'none') return fog;
  const N = kind === 'rain' ? 70 : 46;
  const dots = Array.from({length: N}, (_, i) => {
    const r1 = random(`a${i}`), r2 = random(`b${i}`), r3 = random(`c${i}`);
    const sz = kind === 'rain' ? 2 : kind === 'snow' ? 4 + r3 * 6 : kind === 'embers' ? 3 + r3 * 5 : 2 + r3 * 4;
    const sp = kind === 'rain' ? 1400 : kind === 'snow' ? 70 + r3 * 60 : kind === 'embers' ? 60 + r3 * 90 : 12 + r3 * 20;
    const up = kind === 'embers' || kind === 'spores' || kind === 'glow';
    let y = (r2 * 1920 + (up ? -1 : 1) * t * sp) % 1920; if (y < 0) y += 1920;
    const x = (r1 * 1080 + Math.sin(t * (0.4 + r3) + i) * (kind === 'rain' ? 0 : 30) + (kind === 'rain' ? t * 200 : 0)) % 1080;
    const tw = kind === 'embers' ? 0.5 + 0.5 * Math.sin(t * 6 + i) : 0.6 + 0.4 * Math.sin(t * 1.5 + i);
    const col = kind === 'embers' ? '#ffb347' : kind === 'spores' || kind === 'glow' ? tint : '#f4efe8';
    return <div key={i} style={{position: 'absolute', left: x, top: y, width: sz, height: kind === 'rain' ? 46 : sz, borderRadius: kind === 'rain' ? 1 : '50%',
      background: col, opacity: (kind === 'rain' ? 0.25 : kind === 'dust' ? 0.35 : 0.7) * tw,
      boxShadow: kind === 'embers' ? `0 0 ${sz * 3}px ${col}` : kind === 'dust' ? 'none' : `0 0 ${sz}px ${col}`,
      transform: kind === 'rain' ? 'rotate(10deg)' : undefined, filter: r3 > 0.7 && kind !== 'rain' ? 'blur(2px)' : undefined}} />;
  });
  return <>{fog}{dots}</>;
};

const Grain: React.FC<{f: number}> = ({f}) => (
  <svg style={{position: 'absolute', inset: 0, opacity: 0.13, mixBlendMode: 'screen'}} width="1080" height="1920">
    <filter id="fg"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={Math.floor(f / 2) % 40} /><feColorMatrix type="saturate" values="0" /></filter>
    <rect width="1080" height="1920" filter="url(#fg)" />
  </svg>
);

const Subtitle: React.FC<{words: Word[]; t: number; hl: string}> = ({words, t, hl}) => {
  const groups: Word[][] = [];
  words.forEach((w) => {
    const g = groups[groups.length - 1];
    if (!g || g.length >= 4 || /[.,!?…]$/.test(g[g.length - 1].w)) groups.push([w]); else g.push(w);
  });
  let gi = groups.findIndex((g, i) => t < (groups[i + 1]?.[0].s ?? Infinity)); if (gi < 0) gi = groups.length - 1;
  const g = groups[gi]; if (!g || t > g[g.length - 1].e + 0.6) return null;
  const a = interpolate(t - g[0].s, [-0.1, 0.12], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{opacity: a, transform: `translateY(${(1 - a) * 12}px)`, textAlign: 'center', maxWidth: 920}}>
      {g.map((w, i) => {
        const on = t >= w.s && t < w.e + 0.05;
        return <span key={i} style={{display: 'inline-block', margin: '0 12px', fontFamily: FONT, fontWeight: 800, fontSize: 70, lineHeight: 1.2,
          color: on ? hl : t < w.s ? 'rgba(255,255,255,0.55)' : '#f4efe8', textShadow: '0 4px 16px rgba(0,0,0,0.95), 0 0 4px #000'}}>{w.w}</span>;
      })}
    </div>
  );
};

export const Film: React.FC<FilmProps> = (p) => {
  const frame = useCurrentFrame(); const {fps, durationInFrames} = useVideoConfig();
  const t = frame / fps; const ev = p.events || []; const calm = p.mood === 'calm';
  const shots = React.useMemo(() => buildShots(p), [p]);
  let si = p.timings.findIndex((x, i) => t < (p.timings[i + 1]?.start ?? Infinity)); if (si < 0) si = p.segments.length - 1;
  const seg = p.segments[si]; const tm = p.timings[si];

  // shot aktif + shot sebelumnya untuk crossfade
  let ci = shots.findIndex((s) => t >= s.a && t < s.b); if (ci < 0) ci = shots.length - 1;
  const cur = shots[ci]; const prev = shots[ci - 1];
  const fadeIn = cur ? Math.min(1, (t - cur.a) / XF) : 1;
  const hardCut = cur && prev && ev.some((e) => e.kind === 'scare' && Math.abs(e.t - cur.a) < 1.2); // potong keras saat kaget

  let shake = 0, punch = 0;
  for (const e of ev) {
    if (e.kind === 'blackout') continue;
    const d = t - e.t;
    if (d >= 0 && d < 0.45) { const k = 1 - d / 0.45; shake = Math.max(shake, (e.kind === 'scare' ? 22 : 8) * k); punch = Math.max(punch, (e.kind === 'scare' ? 0.08 : 0.03) * k); }
  }
  const hx = Math.sin(frame / 31) * 3 + Math.sin(frame * 1.9) * shake; const hy = Math.cos(frame / 37) * 3 + Math.cos(frame * 1.4) * shake * 0.7;
  const blackout = ev.find((e) => e.kind === 'blackout' && t >= e.t - 0.1 && t < (e.until ?? e.t));
  const flash = ev.filter((e) => e.kind === 'scare').reduce((m, e) => Math.max(m, t >= e.t ? interpolate(t - e.t, [0, 0.15], [0.55, 0], {extrapolateRight: 'clamp'}) : 0), 0);
  const flicker = calm ? 0 : random(`ff${Math.floor(frame / 5)}`) > 0.95 && frame % 5 < 2 ? 0.25 : 0;
  const dim = Math.max(blackout ? 0.94 : 0, flicker, interpolate(frame, [0, 10], [1, 0], {extrapolateRight: 'clamp'}),
    interpolate(frame, [durationInFrames - 12, durationInFrames], [0, 1], {extrapolateLeft: 'clamp'}));

  // kartu judul (segmen 0) dan kartu lokasi (caption)
  const titleA = interpolate(t, [0.2, 0.8, Math.max(1.2, p.timings[0].end - 0.3), p.timings[0].end + 0.3], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const capT = t - tm.start; const cap = seg.caption || '';
  const capTyped = cap.slice(0, Math.max(0, Math.floor(capT * 22)));
  const capA = interpolate(capT, [0, 0.2, 3.2, 3.8], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const teaserOn = p.teaser && t >= p.teaser.from && t < p.teaser.to;

  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
      <Audio src={staticFile(p.audio)} />
      <AbsoluteFill style={{transform: `translate(${hx}px, ${hy}px) scale(${1 + punch})`}}>
        {prev && !hardCut && fadeIn < 1 && <ShotLayer s={prev} t={t} opacity={1} calm={calm} />}
        {cur && <ShotLayer s={cur} t={t} opacity={hardCut ? 1 : fadeIn} calm={calm} />}
      </AbsoluteFill>
      <Atmos f={frame} kind={p.atmos || 'dust'} tint={p.theme.accent} />
      {/* grading: bayangan biru-hijau dingin + vignette */}
      <AbsoluteFill style={{background: `linear-gradient(180deg, ${p.theme.bg1}cc 0%, transparent 28%, transparent 62%, ${p.theme.bg1}ee 100%)`}} />
      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 45%, transparent ${calm ? 50 : 40}%, rgba(0,0,0,${calm ? 0.5 : 0.75}) 100%)`}} />
      <AbsoluteFill style={{background: p.theme.bg2, mixBlendMode: 'soft-light', opacity: 0.35}} />
      {!calm && <Grain f={frame} />}

      {/* kartu judul */}
      {titleA > 0 && (
        <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: titleA}}>
          <div style={{textAlign: 'center', transform: `scale(${1 + 0.04 * t})`}}>
            {p.brand && <div style={{fontFamily: 'Georgia, serif', color: '#fff3d6', fontSize: 40, fontWeight: 700, letterSpacing: 12, marginBottom: 10, textShadow: `0 0 24px ${p.theme.hl}`}}>{p.brand}</div>}
            <div style={{fontFamily: FONT, color: p.theme.hl, fontSize: 30, fontWeight: 800, letterSpacing: 14, marginBottom: 18}}>{(p.series || 'KISAH HOROR').toUpperCase()}</div>
            <div style={{fontFamily: FONT, color: '#f4efe8', fontSize: Math.min(110, Math.floor(1900 / p.hook.length)), fontWeight: 900, letterSpacing: 4, lineHeight: 1.05, maxWidth: 940,
              textShadow: '0 6px 30px rgba(0,0,0,0.9)'}}>{p.hook}</div>
          </div>
        </AbsoluteFill>
      )}

      {/* kartu lokasi ala film */}
      {cap && capA > 0 && (
        <div style={{position: 'absolute', left: 70, top: BAR + 70, opacity: capA, fontFamily: FONT, color: '#f4efe8', fontSize: 38, fontWeight: 700, letterSpacing: 6,
          borderLeft: `6px solid ${p.theme.hl}`, paddingLeft: 20, textShadow: '0 3px 12px #000'}}>{capTyped}<span style={{opacity: frame % 16 < 8 ? 1 : 0}}>_</span></div>
      )}

      {teaserOn && (
        <div style={{position: 'absolute', top: BAR + 170, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
          <div style={{fontFamily: FONT, color: '#fff', background: `${p.theme.hl}d0`, fontWeight: 800, fontSize: 44, padding: '10px 28px', borderRadius: 8}}>{p.teaser!.text}</div>
        </div>
      )}

      {/* subtitle */}
      {si > 0 || titleA < 0.5 ? (
        <div style={{position: 'absolute', top: 1280, left: 0, right: 0, display: 'flex', justifyContent: 'center', padding: '0 60px'}}>
          {tm.words && tm.words.length ? <Subtitle words={tm.words} t={t} hl={p.theme.hl} /> : null}
        </div>
      ) : null}

      {/* kartu penutup (segmen dengan endcard: true) */}
      {p.endcard && (seg as any).endcard && (() => {
        const a = interpolate(t - tm.start, [0, 0.6], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
        return (
          <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: a}}>
            <div style={{textAlign: 'center', marginTop: -260}}>
              <div style={{fontFamily: 'Georgia, serif', color: p.theme.hl, fontSize: 86, fontWeight: 700, letterSpacing: 6, textShadow: `0 0 40px ${p.theme.hl}aa, 0 6px 24px #000`}}>{p.endcard!.title}</div>
              <div style={{width: 520, height: 3, background: p.theme.hl, margin: '22px auto', opacity: 0.8}} />
              {p.endcard!.sub && <div style={{fontFamily: FONT, color: '#fff8e7', fontSize: 38, fontWeight: 600, textShadow: '0 4px 14px #000'}}>{p.endcard!.sub}</div>}
            </div>
          </AbsoluteFill>
        );
      })()}
      <AbsoluteFill style={{background: '#000', opacity: dim}} />
      <AbsoluteFill style={{background: '#fff', opacity: flash}} />
      {/* letterbox + progres */}
      <div style={{position: 'absolute', top: 0, left: 0, right: 0, height: BAR, background: '#000'}} />
      <div style={{position: 'absolute', bottom: 0, left: 0, right: 0, height: BAR, background: '#000'}} />
      <div style={{position: 'absolute', top: BAR - 4, left: 0, height: 4, width: `${(frame / durationInFrames) * 100}%`, background: p.theme.hl, opacity: 0.8}} />
    </AbsoluteFill>
  );
};
