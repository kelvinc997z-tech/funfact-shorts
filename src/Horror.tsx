import React from 'react';
import {AbsoluteFill, Audio, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, random} from 'remotion';
import {continueRender, delayRender} from 'remotion';
import {ToonStage, SpeakerPill, CastMember} from './Toon';
import {SceneScreen, Scene} from './Scenes';

// Baloo 2 ExtraBold (SIL OFL 1.1), disimpan lokal di public/fonts
const BALOO = 'Baloo2Local';
if (typeof window !== 'undefined' && !(window as any).__balooLoaded) {
  (window as any).__balooLoaded = true;
  const h = delayRender('Baloo 2');
  new FontFace(BALOO, `url(${staticFile('fonts/Baloo2-ExtraBold.woff2')})`, {weight: '800'}).load()
    .then((f) => { (document as any).fonts.add(f); continueRender(h); })
    .catch(() => continueRender(h));
}

type Word = {w: string; s: number; e: number};
type Seg = {say: string; show: string; emoji: string; label: string; visual?: string; sfx?: string; speaker?: string; react?: string; scene?: Scene; image?: string};
type Ev = {t: number; kind: 'punch' | 'scare' | 'blackout'; until?: number};
export type HorrorProps = {
  id: string; hook: string; duration: number; audio: string;
  theme: {bg1: string; bg2: string; accent: string; hl: string};
  segments: Seg[]; timings: {start: number; end: number; words?: Word[]}[];
  teaser?: {text: string; from: number; to: number}; events?: Ev[]; cast?: Record<string, CastMember>; kind?: string;
};

const FONT = 'Inter, "Noto Color Emoji", sans-serif';
const clean = (w: string) => w.toLowerCase().replace(/[^a-z0-9]/g, '');

// Kedip lampu: hanya menggelapkan, jarang, deterministik (aman fotosensitif)
const flickerDim = (f: number) => {
  const block = Math.floor(f / 6);
  if (random(`fl${block}`) > 0.93 && f % 6 < 3) return 0.45;
  return 0;
};

const Grain: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <svg style={{position: 'absolute', inset: 0, opacity: 0.16, mixBlendMode: 'screen'}} width="1080" height="1920">
      <filter id="gr"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={Math.floor(f / 2) % 50} /><feColorMatrix type="saturate" values="0" /></filter>
      <rect width="1080" height="1920" filter="url(#gr)" />
    </svg>
  );
};

const Fog: React.FC<{color: string}> = ({color}) => {
  const f = useCurrentFrame();
  return (
    <>
      {[0, 1, 2].map((i) => (
        <div key={i} style={{
          position: 'absolute', width: 1600, height: 900, left: -260 + Math.sin((f + i * 200) / (140 + i * 40)) * 220,
          top: 300 + i * 520 + Math.cos((f + i * 90) / 160) * 60, borderRadius: '50%',
          background: `radial-gradient(ellipse at center, ${color}33 0%, ${color}11 40%, transparent 70%)`,
        }} />
      ))}
    </>
  );
};

const Karaoke: React.FC<{words: Word[]; t: number; keys: Set<string>; hl: string; font?: string; size?: number}> = ({words, t, keys, hl, font, size}) => {
  const groups: Word[][] = [];
  words.forEach((w) => {
    const g = groups[groups.length - 1];
    if (!g || g.length >= 3 || (g.length >= 2 && /[.,!?…]$/.test(g[g.length - 1].w))) groups.push([w]); else g.push(w);
  });
  let gi = groups.findIndex((g, i) => t < (groups[i + 1]?.[0].s ?? Infinity));
  if (gi < 0) gi = groups.length - 1;
  const g = groups[gi]; if (!g) return null;
  return (
    <div style={{textAlign: 'center', maxWidth: 940}}>
      {g.map((w, i) => {
        const active = t >= w.s && t < w.e + 0.08; const key = keys.has(clean(w.w));
        const ca = active && key ? 7 : 2;
        return (
          <span key={i} style={{
            display: 'inline-block', margin: '0 18px', fontSize: size || 96, fontWeight: 900, fontFamily: font || FONT, textTransform: 'uppercase',
            color: active ? hl : key ? '#e9d9c9' : '#cfc6bd', opacity: t < w.s ? 0.35 : 1, lineHeight: 1.15,
            textShadow: `${-ca}px 0 0 rgba(255,0,40,0.75), ${ca}px 0 0 rgba(0,220,255,0.55), 0 8px 18px rgba(0,0,0,0.9)`,
            transform: active ? 'scale(1.08)' : 'scale(1)',
          }}>{w.w}</span>
        );
      })}
    </div>
  );
};

export const Horror: React.FC<HorrorProps> = (p) => {
  const frame = useCurrentFrame(); const {fps, durationInFrames} = useVideoConfig();
  const t = frame / fps; const {theme, segments, timings} = p; const ev = p.events || [];

  let si = timings.findIndex((x, i) => t < (timings[i + 1]?.start ?? Infinity)); if (si < 0) si = segments.length - 1;
  const seg = segments[si]; const tm = timings[si]; const local = Math.max(0, frame - Math.round(tm.start * fps));

  // kamera: push-in pelan + handheld + punch saat boom/scare
  const push = 1 + 0.06 * Math.min(1, local / (fps * 5));
  let punch = 0, shake = 0;
  for (const e of ev) {
    if (e.kind === 'blackout') continue;
    const d = t - e.t;
    if (d >= 0 && d < 0.4) { const k = 1 - d / 0.4; punch = Math.max(punch, (e.kind === 'scare' ? 0.12 : 0.08) * k); shake = Math.max(shake, (e.kind === 'scare' ? 26 : 14) * k); }
  }
  const hx = Math.sin(frame / 23) * 6 + Math.sin(frame / 7.3) * 2 + Math.sin(frame * 1.7) * shake;
  const hy = Math.cos(frame / 29) * 5 + Math.cos(frame * 1.3) * shake * 0.7;

  const blackout = ev.find((e) => e.kind === 'blackout' && t >= e.t - 0.1 && t < (e.until ?? e.t));
  const scareFlash = ev.filter((e) => e.kind === 'scare').reduce((m, e) => Math.max(m, interpolate(t - e.t, [0, 0.12], [0.32, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) * (t >= e.t ? 1 : 0)), 0);
  const hookFlash = interpolate(frame, [0, 5], [0.3, 0], {extrapolateRight: 'clamp'});
  const dim = Math.max(flickerDim(frame), blackout ? 0.93 : 0);

  const rise = spring({frame: local, fps, config: {damping: 20, mass: 1.2}});
  const breathe = 0.55 + 0.1 * Math.sin(frame / 15);

  // hook: berkas kasus, efek ketik
  const typed = p.hook.slice(0, Math.floor(frame * 1.5));
  const hookSmall = interpolate(t, [timings[0].end - 0.2, timings[0].end + 0.4], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  const teaserOn = p.teaser && t >= p.teaser.from && t < p.teaser.to;
  const teaserA = p.teaser ? interpolate(t - p.teaser.from, [0, 0.5], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 0;
  const toon = !!p.cast;
  const L = toon ? {label: 345, emoji: 400, emojiSize: 220, cap: 1035, teaser: 900} : {label: 470, emoji: 580, emojiSize: 380, cap: 1090, teaser: 1420};
  const keys = new Set(seg.show.split(/\s+/).filter((w) => /[A-Z]{2,}|\d/.test(w) && w === w.toUpperCase()).map(clean));

  return (
    <AbsoluteFill style={{background: '#000', fontFamily: FONT, overflow: 'hidden'}}>
      <Audio src={staticFile(p.audio)} />
      <AbsoluteFill style={{transform: `translate(${hx}px, ${hy}px) scale(${push + punch})`}}>
        <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 42%, ${theme.bg2} 0%, ${theme.bg1} 55%, #000 100%)`}} />
        <Fog color={theme.accent} />

        {/* label kasus */}
        {!toon && <div style={{position: 'absolute', top: L.label, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
          <div style={{opacity: rise * 0.9, color: theme.accent, fontSize: 44, fontWeight: 800, letterSpacing: 8, textTransform: 'uppercase',
            borderTop: `3px solid ${theme.accent}88`, borderBottom: `3px solid ${theme.accent}88`, padding: '8px 30px'}}>{seg.label}</div>
        </div>}

        {/* emoji muncul dari gelap */}
        {!toon && <div style={{position: 'absolute', top: L.emoji, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
          <div style={{fontSize: L.emojiSize, lineHeight: 1, opacity: 0.25 + 0.75 * rise,
            transform: `translateY(${(1 - rise) * 120 + Math.sin(frame / 18) * 10}px) scale(${0.9 + 0.1 * rise})`,
            filter: `grayscale(0.65) brightness(${0.55 + 0.35 * rise}) contrast(1.2) drop-shadow(0 0 40px ${theme.hl}aa) drop-shadow(0 30px 40px #000)`}}>{seg.emoji}</div>
        </div>}

        {/* subtitle karaoke */}
        {!toon && (
          <div style={{position: 'absolute', top: L.cap, left: 0, right: 0, display: 'flex', justifyContent: 'center', padding: '0 70px'}}>
            {tm.words && tm.words.length ? <Karaoke words={tm.words} t={t} keys={keys} hl={theme.hl} /> : null}
          </div>
        )}
      </AbsoluteFill>

      {/* lapisan atmosfer (tidak ikut kamera) */}
      <AbsoluteFill style={{background: `radial-gradient(ellipse at center, transparent 35%, rgba(0,0,0,${breathe + 0.25}) 100%)`}} />
      <AbsoluteFill style={{background: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.18) 0px, rgba(0,0,0,0.18) 2px, transparent 2px, transparent 5px)'}} />
      <Grain />
      {toon && (
        <>
          <AbsoluteFill style={{opacity: blackout ? 0.15 : 1}}>
            <SceneScreen scene={seg.scene} emoji={seg.emoji} label={seg.label} t={t} segStart={tm.start} segEnd={timings[si + 1]?.start ?? p.duration}
              words={tm.words} accent={theme.hl} img={seg.image ? `${p.id}/img_${si}.jpg` : undefined} seed={si} x={50} y={interpolate(hookSmall, [0, 1], [400, 330])} w={980} h={680} />
            <ToonStage frame={frame} fps={fps} t={t} cast={p.cast!} segments={segments} timings={timings} si={si} events={ev} />
          </AbsoluteFill>
          <div style={{position: 'absolute', top: L.cap, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14, padding: '0 60px'}}>
            {seg.speaker && p.cast![seg.speaker] && <SpeakerPill name={p.cast![seg.speaker].name} color={p.cast![seg.speaker].color} font={BALOO} />}
            {tm.words && tm.words.length ? <Karaoke words={tm.words} t={t} keys={keys} hl={theme.hl} font={BALOO} size={84} /> : null}
          </div>
        </>
      )}

      {/* hook */}
      <div style={{position: 'absolute', left: 0, right: 0, top: interpolate(hookSmall, [0, 1], [toon ? 150 : 190, 100]), display: 'flex', justifyContent: 'center',
        transform: `scale(${interpolate(hookSmall, [0, 1], [1, 0.6])})`}}>
        <div style={{maxWidth: 960, textAlign: 'center'}}>
          <div style={{color: theme.hl, fontSize: 30, fontWeight: 800, letterSpacing: 10, marginBottom: 10}}>● REC · {p.kind === 'kisah' ? 'KISAH NYATA' : 'FAKTA SERAM'}</div>
          <div style={{color: '#f2e6d8', fontSize: Math.min(96, Math.floor(1700 / p.hook.length)), fontWeight: 900, lineHeight: 1.05,
            textShadow: `-4px 0 0 rgba(255,0,40,0.7), 4px 0 0 rgba(0,220,255,0.5), 0 0 30px ${theme.hl}88`}}>
            {typed}<span style={{opacity: frame % 16 < 8 ? 1 : 0}}>▌</span>
          </div>
        </div>
      </div>

      {teaserOn && (
        <div style={{position: 'absolute', top: L.teaser, left: 0, right: 0, display: 'flex', justifyContent: 'center', opacity: teaserA}}>
          <div style={{color: '#fff', background: `${theme.hl}cc`, fontWeight: 900, fontSize: 48, padding: '12px 30px', borderRadius: 10, letterSpacing: 1}}>{p.teaser!.text}</div>
        </div>
      )}

      {/* progress bar berdenyut */}
      <div style={{position: 'absolute', top: 0, left: 0, height: 10, width: `${(frame / durationInFrames) * 100}%`, background: theme.hl, boxShadow: `0 0 ${12 + 8 * Math.sin(frame / 8)}px ${theme.hl}`}} />

      <AbsoluteFill style={{background: '#000', opacity: dim}} />
      {blackout && (
        <AbsoluteFill style={{display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
          <div style={{color: '#bbb', fontSize: 54, fontWeight: 700, letterSpacing: 6, opacity: 0.8}}>. . .</div>
        </AbsoluteFill>
      )}
      <AbsoluteFill style={{background: '#fff', opacity: Math.max(scareFlash, hookFlash)}} />
    </AbsoluteFill>
  );
};
