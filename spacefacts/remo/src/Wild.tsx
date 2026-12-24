// Wild Fact Zoo editing v2 (Masab 24 Dec: views falling, every video looked the same).
// Real animal clips (already checked by the AI eye in animalfacts/make.py) + Remotion motion graphics:
// big word-by-word captions with the spoken word in yellow, punch-in + shake + flash on every cut,
// title card slam in the first second, progress bar so viewers see how short it is.
import React from 'react';
import {AbsoluteFill, Audio, OffthreadVideo, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

export type WildProps = {
  dur: number; audio: string; brand: string;
  clips: {src: string; s: number; d: number}[];
  caps: {s: number; e: number; t: string; y: boolean}[];
  hooks: {s: number; e: number; t: string}[];
};

const YEL = '#ffe500';

const Clip: React.FC<{src: string; d: number; idx: number}> = ({src, d, idx}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const k = idx === 0 ? 0 : Math.exp(-f / 3.5);                // cut "hit"
  const pop = idx === 0 ? 0 : 1 - spring({frame: f, fps, config: {damping: 13, stiffness: 220}});
  const drift = 1 + 0.06 * (f / Math.max(1, d));              // slow push-in on every shot
  const sc = drift + 0.16 * pop;
  const sh = 18 * k;
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: 'black'}}>
      <OffthreadVideo src={staticFile(src)} muted style={{width: '100%', height: '100%', objectFit: 'cover',
        transform: `translate(${sh * Math.sin(f * 2.9)}px, ${sh * Math.cos(f * 3.7)}px) scale(${sc}) rotate(${(idx % 2 ? 1 : -1) * 1.2 * k}deg)`,
        filter: `contrast(1.08) saturate(1.25) brightness(${1 + 0.35 * k})`}} />
      <AbsoluteFill style={{background: 'white', opacity: 0.35 * Math.max(0, 1 - f / 2.5) * (idx ? 1 : 0)}} />
    </AbsoluteFill>
  );
};

/** One caption line: words appear as they are spoken; the current word is yellow and bigger. */
const Caption: React.FC<{t: string; d: number; yellow: boolean}> = ({t, d, yellow}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const words = t.toUpperCase().split(/\s+/).filter(Boolean);
  const per = d / Math.max(1, words.length);
  const cur = Math.min(words.length - 1, Math.floor(f / per));
  const size = Math.min(118, Math.floor(1900 / Math.max(8, t.length)));
  return (
    <div style={{position: 'absolute', top: 1060, width: 1080, padding: '0 60px', boxSizing: 'border-box', textAlign: 'center',
      fontFamily: 'Anton', fontSize: size, lineHeight: 1.1, letterSpacing: 1}}>
      {words.map((w, i) => {
        if (i > cur) return null;
        const sp = spring({frame: f - i * per, fps, config: {damping: 10, stiffness: 260, mass: 0.5}});
        const on = i === cur;
        return (
          <span key={i} style={{display: 'inline-block', margin: '0 18px', color: on || yellow ? YEL : 'white',
            transform: `scale(${interpolate(sp, [0, 1], [0.4, on ? 1.12 : 1])})`, WebkitTextStroke: '9px black', paintOrder: 'stroke fill',
            textShadow: '0 8px 0 rgba(0,0,0,.85), 0 0 28px rgba(0,0,0,.7)'}}>{w}</span>
        );
      })}
    </div>
  );
};

const Hook: React.FC<{t: string}> = ({t}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sp = spring({frame: f, fps, config: {damping: 9, stiffness: 200, mass: 0.6}});
  const size = Math.min(92, Math.floor(1700 / Math.max(10, t.length)));
  return (
    <div style={{position: 'absolute', top: 250, width: 1080, display: 'flex', justifyContent: 'center'}}>
      <div style={{maxWidth: 960, background: 'rgba(0,0,0,.82)', border: `6px solid ${YEL}`, borderRadius: 26, padding: '18px 34px',
        fontFamily: 'Anton', fontSize: size, color: YEL, textAlign: 'center', lineHeight: 1.08,
        transform: `scale(${interpolate(sp, [0, 1], [2.4, 1])}) rotate(${interpolate(sp, [0, 1], [-6, -1.5])}deg)`, opacity: Math.min(1, sp * 2)}}>
        {t.toUpperCase()}
      </div>
    </div>
  );
};

export const Wild: React.FC<WildProps> = (p) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: 'black'}}>
      {p.clips.map((c, i) => (
        <Sequence key={'c' + i} from={c.s} durationInFrames={c.d} layout="none"><Clip src={c.src} d={c.d} idx={i} /></Sequence>
      ))}
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,.45) 0%, transparent 28%, transparent 52%, rgba(0,0,0,.55) 100%)'}} />
      {p.caps.map((c, i) => (
        <Sequence key={'t' + i} from={c.s} durationInFrames={Math.max(1, c.e - c.s)} layout="none"><Caption t={c.t} d={c.e - c.s} yellow={c.y} /></Sequence>
      ))}
      {p.hooks.map((h, i) => (
        <Sequence key={'h' + i} from={h.s} durationInFrames={Math.max(1, h.e - h.s)} layout="none"><Hook t={h.t} /></Sequence>
      ))}
      {/* progress bar */}
      <div style={{position: 'absolute', bottom: 0, left: 0, height: 12, width: `${(100 * f) / Math.max(1, p.dur)}%`, background: YEL}} />
      <div style={{position: 'absolute', bottom: 150, width: 1080, textAlign: 'center', fontFamily: 'Oswald', fontSize: 40, color: 'rgba(255,255,255,.8)', letterSpacing: 3,
        textShadow: '0 2px 6px #000'}}>{p.brand}</div>
      <Audio src={staticFile(p.audio)} />
    </AbsoluteFill>
  );
};
