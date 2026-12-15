// Video panjang lanskap 16:9 (kisah/sirah): gambar penuh dengan gerak kamera pelan, partikel cahaya lembut,
// kartu bab, subtitle bawah, kartu penutup. Tanpa sosok manusia.
import React from 'react';
import {AbsoluteFill, Audio, Img, interpolate, random, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

type Word = {w: string; s: number; e: number};
type Seg = {say: string; caption?: string; shotFiles?: string[]; endcard?: boolean};
export type PanjangProps = {
  id: string; hook: string; duration: number; audio: string; series?: string; brand?: string;
  theme: {bg1: string; bg2: string; accent: string; hl: string};
  segments: Seg[]; timings: {start: number; end: number; words?: Word[]}[];
  endcard?: {title: string; sub?: string};
};

const SYM = 'Amiri, "Noto Naskh Arabic", serif';
const WithSym: React.FC<{text: string}> = ({text}) => (
  <>{text.split('ﷺ').map((part, i, a) => (
    <React.Fragment key={i}>{part}{i < a.length - 1 && <span style={{fontFamily: SYM, fontWeight: 700}}>ﷺ</span>}</React.Fragment>
  ))}</>
);
const FONT = 'Inter, "Noto Color Emoji", "Noto Naskh Arabic", sans-serif';
const XF = 0.9;

const Layer: React.FC<{src: string; t: number; a: number; b: number; g: number; opacity: number}> = ({src, t, a, b, g, opacity}) => {
  const k = Math.min(1, Math.max(0, (t - a) / Math.max(1, b - a + XF)));
  const e = k * k * (3 - 2 * k);
  const mode = g % 4;
  const z = mode % 2 ? 1.2 - 0.12 * e : 1.06 + 0.12 * e;
  const dx = (mode === 2 ? -1 : mode === 3 ? 1 : 0) * (e * 3 - 1.5);
  const dy = (mode === 0 ? -1 : mode === 1 ? 1 : 0) * (e * 2 - 1);
  return (
    <AbsoluteFill style={{opacity, overflow: 'hidden'}}>
      <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z}) translate(${dx}%, ${dy}%)`,
        filter: 'contrast(1.05) saturate(1.05)'}} />
    </AbsoluteFill>
  );
};

const Glow: React.FC<{f: number; tint: string}> = ({f, tint}) => {
  const t = f / 30;
  return (
    <>
      {Array.from({length: 40}, (_, i) => {
        const r1 = random(`a${i}`), r2 = random(`b${i}`), r3 = random(`c${i}`);
        const sz = 3 + r3 * 7;
        let y = (r2 * 1080 - t * (10 + r3 * 24)) % 1080; if (y < 0) y += 1080;
        const x = (r1 * 1920 + Math.sin(t * (0.3 + r3) + i) * 40) % 1920;
        const tw = 0.4 + 0.6 * Math.abs(Math.sin(t * (0.6 + r3) + i));
        return <div key={i} style={{position: 'absolute', left: x, top: y, width: sz, height: sz, borderRadius: '50%', background: tint,
          opacity: 0.55 * tw, boxShadow: `0 0 ${sz * 4}px ${tint}`, filter: r3 > 0.6 ? 'blur(1.5px)' : undefined}} />;
      })}
    </>
  );
};

const Subtitle: React.FC<{words: Word[]; t: number; hl: string}> = ({words, t, hl}) => {
  const groups: Word[][] = [];
  words.forEach((w) => {
    const g = groups[groups.length - 1];
    if (!g || g.length >= 7 || /[.,!?…:]$/.test(g[g.length - 1].w)) groups.push([w]); else g.push(w);
  });
  let gi = groups.findIndex((g, i) => t < (groups[i + 1]?.[0].s ?? Infinity)); if (gi < 0) gi = groups.length - 1;
  const g = groups[gi]; if (!g || t > g[g.length - 1].e + 0.7) return null;
  const a = interpolate(t - g[0].s, [-0.1, 0.2], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{opacity: a, textAlign: 'center', maxWidth: 1500}}>
      {g.map((w, i) => {
        const on = t >= w.s && t < w.e + 0.05;
        return <span key={i} style={{display: 'inline-block', margin: '0 10px', fontFamily: FONT, fontWeight: 700, fontSize: 54, lineHeight: 1.3,
          color: on ? hl : t < w.s ? 'rgba(255,255,255,0.6)' : '#fff8ea', textShadow: '0 3px 14px rgba(0,0,0,0.95), 0 0 4px #000'}}>{w.w}</span>;
      })}
    </div>
  );
};

export const Panjang: React.FC<PanjangProps> = (p) => {
  const frame = useCurrentFrame(); const {fps, durationInFrames} = useVideoConfig();
  const t = frame / fps;
  const shots = React.useMemo(() => {
    const out: {src: string; a: number; b: number; g: number}[] = [];
    p.segments.forEach((s, i) => {
      const a = i === 0 ? 0 : p.timings[i].start - 0.2;
      const b = p.timings[i + 1] ? p.timings[i + 1].start - 0.2 : p.duration;
      const f = s.shotFiles && s.shotFiles.length ? s.shotFiles : out.length ? [out[out.length - 1].src] : [];
      f.forEach((src, k) => out.push({src, a: a + ((b - a) * k) / f.length, b: a + ((b - a) * (k + 1)) / f.length, g: out.length}));
    });
    return out;
  }, [p]);
  let si = p.timings.findIndex((x, i) => t < (p.timings[i + 1]?.start ?? Infinity)); if (si < 0) si = p.segments.length - 1;
  const seg = p.segments[si]; const tm = p.timings[si];
  let ci = shots.findIndex((s) => t >= s.a && t < s.b); if (ci < 0) ci = shots.length - 1;
  const cur = shots[ci]; const prev = shots[ci - 1];
  const fadeIn = cur ? Math.min(1, (t - cur.a) / XF) : 1;
  const dim = Math.max(interpolate(frame, [0, 24], [1, 0], {extrapolateRight: 'clamp'}), interpolate(frame, [durationInFrames - 36, durationInFrames], [0, 1], {extrapolateLeft: 'clamp'}));

  const titleA = interpolate(t, [0.4, 1.4, Math.max(2, p.timings[0].end - 0.4), p.timings[0].end + 0.4], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const capT = t - tm.start; const cap = seg.caption || '';
  const isChapter = /^BAB /.test(cap);
  const capA = interpolate(capT, [0, 0.4, 4.2, 5], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
      <style>{`@font-face{font-family:Amiri;font-weight:700;src:url(${staticFile('fonts/amiri-700.woff2')}) format('woff2')}`}</style>
      <Audio src={staticFile(p.audio)} />
      {prev && fadeIn < 1 && <Layer {...prev} t={t} opacity={1} />}
      {cur && <Layer {...cur} t={t} opacity={fadeIn} />}
      <Glow f={frame} tint={p.theme.hl} />
      <AbsoluteFill style={{background: `linear-gradient(180deg, ${p.theme.bg1}aa 0%, transparent 25%, transparent 55%, ${p.theme.bg1}f0 100%)`}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(0,0,0,0.55) 100%)'}} />
      <AbsoluteFill style={{background: p.theme.bg2, mixBlendMode: 'soft-light', opacity: 0.3}} />

      {titleA > 0 && (
        <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: titleA}}>
          <div style={{textAlign: 'center', transform: `scale(${1 + 0.015 * t})`}}>
            {p.brand && <div style={{fontFamily: 'Georgia, serif', color: '#fff3d6', fontSize: 34, fontWeight: 700, letterSpacing: 12, marginBottom: 14, textShadow: `0 0 24px ${p.theme.hl}`}}>{p.brand}</div>}
            <div style={{fontFamily: FONT, color: p.theme.hl, fontSize: 28, fontWeight: 800, letterSpacing: 14, marginBottom: 20}}>{(p.series || '').toUpperCase()}</div>
            <div style={{fontFamily: 'Georgia, serif', color: '#fffaf0', fontSize: 92, fontWeight: 700, letterSpacing: 3, lineHeight: 1.1, maxWidth: 1500, textShadow: '0 6px 30px rgba(0,0,0,0.9)'}}><WithSym text={p.hook} /></div>
          </div>
        </AbsoluteFill>
      )}

      {cap && capA > 0 && (isChapter ? (
        <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: capA}}>
          <div style={{textAlign: 'center', background: 'rgba(0,0,0,0.35)', padding: '24px 70px', borderTop: `2px solid ${p.theme.hl}`, borderBottom: `2px solid ${p.theme.hl}`}}>
            <div style={{fontFamily: 'Georgia, serif', color: '#fff8e7', fontSize: 64, letterSpacing: 6, textShadow: `0 0 30px ${p.theme.hl}88, 0 4px 14px #000`}}>{cap}</div>
          </div>
        </AbsoluteFill>
      ) : (
        <div style={{position: 'absolute', left: 80, top: 70, opacity: capA, fontFamily: FONT, color: '#fff8ea', fontSize: 34, fontWeight: 700, letterSpacing: 5,
          borderLeft: `6px solid ${p.theme.hl}`, paddingLeft: 22, textShadow: '0 3px 12px #000'}}>{cap}</div>
      ))}

      <div style={{position: 'absolute', bottom: 70, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
        {!seg.endcard && tm.words && tm.words.length ? <Subtitle words={tm.words} t={t} hl={p.theme.hl} /> : null}
      </div>

      {p.endcard && seg.endcard && (() => {
        const a = interpolate(t - tm.start, [0, 0.8], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
        return (
          <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: a}}>
            <div style={{textAlign: 'center'}}>
              <div style={{fontFamily: 'Georgia, serif', color: p.theme.hl, fontSize: 100, fontWeight: 700, letterSpacing: 8, textShadow: `0 0 40px ${p.theme.hl}aa, 0 6px 24px #000`}}>{p.endcard!.title}</div>
              <div style={{width: 640, height: 3, background: p.theme.hl, margin: '26px auto', opacity: 0.8}} />
              {p.endcard!.sub && <div style={{fontFamily: FONT, color: '#fff8e7', fontSize: 40, fontWeight: 600, textShadow: '0 4px 14px #000'}}>{p.endcard!.sub}</div>}
            </div>
          </AbsoluteFill>
        );
      })()}
      <AbsoluteFill style={{background: '#000', opacity: dim}} />
      <div style={{position: 'absolute', bottom: 0, left: 0, height: 4, width: `${(frame / durationInFrames) * 100}%`, background: p.theme.hl, opacity: 0.7}} />
    </AbsoluteFill>
  );
};
