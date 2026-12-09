import React from 'react';
import {
  AbsoluteFill, Audio, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing,
} from 'remotion';

type Word = {w: string; s: number; e: number};
type Segment = {say: string; show: string; emoji: string; label: string};
export type FunFactProps = {
  id: string; hook: string; duration: number; audio: string;
  theme: {bg1: string; bg2: string; accent: string; hl: string};
  segments: Segment[]; timings: {start: number; end: number; words?: Word[]}[];
  teaser?: {text: string; from: number; to: number};
};

const FONT = 'Inter, "Noto Color Emoji", sans-serif';

const Bubbles: React.FC<{color: string}> = ({color}) => {
  const frame = useCurrentFrame();
  return (
    <>
      {Array.from({length: 14}).map((_, i) => {
        const size = 60 + ((i * 97) % 220);
        const x = (i * 173) % 1080;
        const speed = 0.6 + ((i * 31) % 10) / 10;
        const y = 1920 + 200 - ((frame * speed * 2 + i * 260) % 2400);
        return (
          <div key={i} style={{
            position: 'absolute', left: x - size / 2, top: y, width: size, height: size,
            borderRadius: '50%', background: color, opacity: 0.08 + (i % 4) * 0.03,
            transform: `translateX(${Math.sin((frame + i * 40) / 40) * 30}px)`,
          }} />
        );
      })}
    </>
  );
};

// Kata HURUF BESAR (≥2 huruf) atau angka diberi warna highlight
const isHl = (w: string) => /[A-Z]{2,}|\d/.test(w) && w === w.toUpperCase();

const Caption: React.FC<{text: string; progress: number; hl: string; accent: string; local: number}> = ({text, progress, hl, accent, local}) => {
  const lines = text.split('\n');
  const all = lines.flatMap((l) => l.split(' '));
  const shown = Math.ceil(all.length * Math.min(1, progress * 1.25 + 0.05));
  let idx = 0;
  const {fps} = useVideoConfig();
  const pop = spring({frame: local, fps, config: {damping: 14}});
  return (
    <div style={{
      transform: `translateY(${(1 - pop) * 60}px)`, opacity: pop,
      background: 'rgba(0,0,0,0.38)', borderRadius: 40, padding: '36px 44px',
      border: `4px solid ${accent}55`, maxWidth: 940,
    }}>
      {lines.map((line, li) => (
        <div key={li} style={{textAlign: 'center', lineHeight: 1.18}}>
          {line.split(' ').map((w, wi) => {
            const visible = idx++ < shown;
            return (
              <span key={wi} style={{
                display: 'inline-block', margin: '0 12px', fontSize: 74, fontWeight: 900,
                color: isHl(w) ? hl : '#fff', opacity: visible ? 1 : 0.12,
                transform: visible ? 'scale(1)' : 'scale(0.92)',
                textShadow: '0 6px 0 rgba(0,0,0,0.35)', fontFamily: FONT,
              }}>{w}</span>
            );
          })}
        </div>
      ))}
    </div>
  );
};

const clean = (w: string) => w.toLowerCase().replace(/[^a-z0-9]/g, '');

const Karaoke: React.FC<{words: Word[]; t: number; keys: Set<string>; hl: string; accent: string}> = ({words, t, keys, hl, accent}) => {
  const {fps} = useVideoConfig();
  // potong jadi grup 3-4 kata, tampilkan grup yang sedang diucapkan
  const groups: Word[][] = [];
  words.forEach((w) => {
    const g = groups[groups.length - 1];
    if (!g || g.length >= 4 || (g.length >= 2 && /[.,!?]$/.test(g[g.length - 1].w))) groups.push([w]);
    else g.push(w);
  });
  let gi = groups.findIndex((g, i) => t < (groups[i + 1]?.[0].s ?? Infinity));
  if (gi < 0) gi = groups.length - 1;
  const g = groups[gi];
  if (!g) return null;
  const pop = spring({frame: Math.max(0, (t - g[0].s) * fps), fps, config: {damping: 11, mass: 0.6}});
  return (
    <div style={{textAlign: 'center', transform: `scale(${0.85 + 0.15 * pop})`, maxWidth: 960}}>
      {g.map((w, i) => {
        const active = t >= w.s && t < w.e + 0.08;
        const key = keys.has(clean(w.w));
        return (
          <span key={i} style={{
            display: 'inline-block', margin: '0 20px', fontSize: 92, fontWeight: 900, fontFamily: FONT,
            color: active ? hl : key ? accent : '#fff', textTransform: 'uppercase',
            transform: active ? 'scale(1.08) translateY(-6px)' : 'scale(1)',
            WebkitTextStroke: '3px rgba(0,0,0,0.85)', paintOrder: 'stroke fill',
            textShadow: '0 8px 0 rgba(0,0,0,0.45)', lineHeight: 1.15,
          }}>{w.w}</span>
        );
      })}
    </div>
  );
};

export const FunFact: React.FC<FunFactProps> = (p) => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const t = frame / fps;
  const {theme, segments, timings} = p;

  let si = timings.findIndex((x, i) => t < (timings[i + 1]?.start ?? Infinity));
  if (si < 0) si = segments.length - 1;
  const seg = segments[si];
  const tm = timings[si];
  const segStartFrame = Math.round(tm.start * fps);
  const local = Math.max(0, frame - segStartFrame);
  const progress = (t - tm.start) / Math.max(0.1, tm.end - tm.start);

  const emojiPop = spring({frame: local, fps, config: {damping: 9, mass: 0.8}});
  const bob = Math.sin(frame / 12) * 14;
  const rot = Math.sin(frame / 20) * 5;

  // Hook besar di awal, lalu mengecil jadi header
  const hookShrink = interpolate(t, [timings[0].end - 0.2, timings[0].end + 0.5], [0, 1], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic),
  });
  const hookPulse = 1 + (1 - hookShrink) * Math.sin(frame / 4) * 0.03;
  const hookIn = spring({frame, fps, config: {damping: 12}});

  const angle = 160 + Math.sin(frame / 90) * 20;
  const shake = frame < 12 ? Math.sin(frame * 2.5) * (12 - frame) * 1.6 : 0;
  const flash = interpolate(frame, [0, 6], [0.85, 0], {extrapolateRight: 'clamp'});
  const teaserOn = p.teaser && t >= p.teaser.from && t < p.teaser.to;
  const teaserPop = p.teaser ? spring({frame: Math.max(0, frame - p.teaser.from * fps), fps, config: {damping: 10}}) : 0;

  return (
    <AbsoluteFill style={{background: `linear-gradient(${angle}deg, ${theme.bg1}, ${theme.bg2})`, fontFamily: FONT, transform: `translate(${shake}px, ${shake * 0.6}px)`}}>
      <Bubbles color={theme.accent} />
      <Audio src={staticFile(p.audio)} />

      {/* progress bar */}
      <div style={{position: 'absolute', top: 0, left: 0, height: 14, width: `${(frame / durationInFrames) * 100}%`, background: theme.accent}} />

      {/* hook */}
      <div style={{
        position: 'absolute', left: 0, right: 0,
        top: interpolate(hookShrink, [0, 1], [180, 110]),
        display: 'flex', justifyContent: 'center',
        transform: `scale(${interpolate(hookShrink, [0, 1], [1, 0.62]) * hookPulse * hookIn})`,
      }}>
        <div style={{
          background: theme.hl === '#ffffff' ? '#e8262f' : theme.hl, color: theme.hl === '#ffffff' ? '#fff' : '#111',
          fontWeight: 900, fontSize: Math.min(96, Math.floor(1500 / p.hook.length)), padding: '22px 40px', borderRadius: 28,
          transform: 'rotate(-2deg)', boxShadow: '0 14px 0 rgba(0,0,0,0.3)', maxWidth: 940, textAlign: 'center', lineHeight: 1.1,
        }}>{p.hook}</div>
      </div>

      {/* label */}
      <div style={{position: 'absolute', top: 470, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
        <div style={{
          opacity: emojiPop, transform: `translateY(${(1 - emojiPop) * -30}px)`,
          color: theme.accent, fontSize: 56, fontWeight: 800, letterSpacing: 2,
          border: `4px solid ${theme.accent}`, borderRadius: 999, padding: '10px 36px', background: 'rgba(0,0,0,0.25)',
        }}>{seg.label}</div>
      </div>

      {/* emoji */}
      <div style={{position: 'absolute', top: 590, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
        <div style={{
          fontSize: 360, lineHeight: 1,
          transform: `translateY(${bob}px) rotate(${rot}deg) scale(${emojiPop})`,
          filter: 'drop-shadow(0 30px 30px rgba(0,0,0,0.35))',
        }}>{seg.emoji}</div>
      </div>

      {/* caption */}
      <div style={{position: 'absolute', top: 1080, left: 0, right: 0, display: 'flex', justifyContent: 'center', padding: '0 70px'}}>
        {tm.words && tm.words.length ? (
          <Karaoke words={tm.words} t={t} hl={theme.hl === '#ffffff' ? '#ffe066' : theme.hl} accent={theme.accent}
            keys={new Set(seg.show.split(/\s+/).filter((w) => /[A-Z]{2,}|\d/.test(w) && w === w.toUpperCase()).map(clean))} />
        ) : (
          <Caption text={seg.show} progress={progress} hl={theme.hl === '#ffffff' ? '#ffe066' : theme.hl} accent={theme.accent} local={local} />
        )}
      </div>

      {/* nomor segmen */}
      <div style={{position: 'absolute', bottom: 300, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 18}}>
        {segments.map((_, i) => (
          <div key={i} style={{width: i === si ? 54 : 18, height: 18, borderRadius: 9, background: i <= si ? theme.accent : 'rgba(255,255,255,0.3)'}} />
        ))}
      </div>
      {teaserOn && (
        <div style={{position: 'absolute', bottom: 380, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
          <div style={{transform: `scale(${teaserPop}) rotate(2deg)`, background: '#e8262f', color: '#fff', fontWeight: 900,
            fontSize: 52, padding: '14px 34px', borderRadius: 20, boxShadow: '0 10px 0 rgba(0,0,0,0.3)'}}>{p.teaser!.text}</div>
        </div>
      )}
      <AbsoluteFill style={{background: '#fff', opacity: flash, pointerEvents: 'none'}} />
    </AbsoluteFill>
  );
};
