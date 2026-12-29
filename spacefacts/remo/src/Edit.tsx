import React from 'react';
import {Shot3D} from './Three3D';
import {Lines, CHIP, YEL, fit as fitSize} from './Loop';
import {CameraMotionBlur} from '@remotion/motion-blur';
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, continueRender, delayRender, interpolate, random, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

export type Shot = {
  s: number; d: number; k: string; img: string; img2?: string;
  l1?: string; l2?: string; name?: string; name2?: string;
  stage?: number; title?: string; sub?: string; lines?: string[]; td?: string; who?: string;
};
export type Props = {fps: number; dur: number; drop: number; beat: number; fx: string; bar: string[]; shots: Shot[]; part?: number; full?: boolean};

// 28 Dec (Masab: keep the 3D editing, Muse: full screen + huge text): full = pictures fill the whole frame, no white bar
const FULL = {v: false};

const BAR_Y = 372, BAR_H = 188;
const RED = '#ff2a2a', GREEN = '#31f05a', YELLOW = '#ffd600';

// fonts (OFL, in public/)
const fontHandle = delayRender('fonts');
Promise.all([
  new FontFace('Anton', `url(${staticFile('Anton-Regular.ttf')})`).load(),
  new FontFace('Oswald', `url(${staticFile('Oswald.ttf')})`).load(),
]).then((fs) => { fs.forEach((f) => document.fonts.add(f)); continueRender(fontHandle); })
  .catch(() => continueRender(fontHandle));

/** {word} red, [word] green, rest in `base`; emoji keep their own colour. */
const Rich: React.FC<{text: string; base: string}> = ({text, base}) => {
  const parts: React.ReactNode[] = [];
  const re = /\{([^}]*)\}|\[([^\]]*)\]/g;
  let last = 0, m: RegExpExecArray | null, i = 0;
  while ((m = re.exec(text))) {
    if (m.index > last) parts.push(<span key={i++} style={{color: base}}>{text.slice(last, m.index)}</span>);
    parts.push(<span key={i++} style={{color: m[1] !== undefined ? RED : GREEN}}>{m[1] ?? m[2]}</span>);
    last = m.index + m[0].length;
  }
  if (last < text.length) parts.push(<span key={i++} style={{color: base}}>{text.slice(last)}</span>);
  return <>{parts}</>;
};

const ease = (x: number) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);

/** A NASA picture (.jpg) or moving NASA clip (.mp4, muted). */
const Media: React.FC<{src: string; style: React.CSSProperties}> = ({src, style}) =>
  src.endsWith('.mp4') ? <OffthreadVideo src={staticFile(src)} muted style={style} /> : <Img src={staticFile(src)} style={style} />;

// 28 Dec Masab: the WHOLE planet/star must be on screen, space (stars) around it, words above it, never over it
const SKY = Array.from({length: 260}, (_, i) => ({x: random('sx' + i) * 1080, y: random('sy' + i) * 1920, r: 0.6 + 2.2 * random('sr' + i) ** 3, o: 0.35 + 0.65 * random('so' + i)}));
const Starfield: React.FC = () => (
  <svg width={1080} height={1920} style={{position: 'absolute', top: 0, left: 0}}>
    <rect width={1080} height={1920} fill="#02030a" />
    {SKY.map((st, i) => <circle key={i} cx={st.x} cy={st.y} r={st.r} fill="#fff" opacity={st.o} />)}
  </svg>
);
const PLANET_TOP = 700, PLANET_H = 1100;   // the body sits in the lower part, the big words go above it

/** Real NASA picture/clip: blurred cover behind, sharp contained picture in front. */
const Pic: React.FC<{src: string; transform: string; filter?: string; dim?: number; fit?: 'contain' | 'cover'}> = ({src, transform, filter, dim = 1, fit = 'contain'}) => {
  const vid = src.endsWith('.mp4');
  if (FULL.v) return (
    <AbsoluteFill style={{filter}}>
      <Starfield />
      <AbsoluteFill style={{transform, transformOrigin: `50% ${(PLANET_TOP + PLANET_H / 2) / 19.2}%`}}>
        <Media src={src} style={{position: 'absolute', top: PLANET_TOP, left: 0, width: 1080, height: PLANET_H, objectFit: 'contain', mixBlendMode: 'screen', filter: `brightness(${dim})`}} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
  return (
    <AbsoluteFill style={{filter}}>
      <Media src={src} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: `blur(38px) brightness(${0.45 * dim})`, transform: 'scale(1.2)'}} />
      <AbsoluteFill style={{transform, transformOrigin: '50% 58%'}}>
        <Media src={src} style={{position: 'absolute', top: vid || FULL.v ? 0 : BAR_Y + BAR_H, width: '100%', height: vid || FULL.v ? 1920 : 1920 - BAR_Y - BAR_H - 120, objectFit: vid || FULL.v ? 'cover' : fit, filter: `brightness(${dim})`}} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Bar: React.FC<{l1: string; l2: string; pop: number}> = ({l1, l2, pop}) => (
  <div style={{position: 'absolute', top: BAR_Y, left: 0, width: 1080, height: BAR_H, background: 'white', display: 'flex', flexDirection: 'column',
    justifyContent: 'center', alignItems: 'center', fontFamily: '"Liberation Sans", Arial, sans-serif', fontWeight: 700, fontStyle: 'italic',
    fontSize: 58, lineHeight: '72px', textAlign: 'center', boxShadow: '0 10px 40px rgba(0,0,0,.5)'}}>
    <div style={{transform: `scale(${pop})`}}><Rich text={l1} base="#000" /></div>
    <div style={{transform: `scale(${pop})`}}><Rich text={l2} base="#000" /></div>
  </div>
);

const Big: React.FC<{text: string; size: number; font?: string; color?: string; y: number; t: number; delay?: number; fps: number}> = ({text, size: size0, font = 'Anton', color = 'white', y, t, delay = 0, fps}) => {
  let size = size0;
  const sp = spring({frame: t - delay, fps, config: {damping: 11, stiffness: 180, mass: 0.6}});
  if (t < delay) return null;
  // keep every big line on ONE line (a wrapped line ran into the next one, 23 Dec)
  const plain = text.replace(/[{}\[\]]/g, '');
  size = Math.min(size, Math.floor(980 / ((font === 'Anton' ? 0.47 : 0.5) * Math.max(1, [...plain].length))));
  return (
    <div style={{position: 'absolute', top: y, width: 1080, textAlign: 'center', fontFamily: font, fontSize: size, color, letterSpacing: font === 'Anton' ? 2 : 0,
      lineHeight: 1.05, whiteSpace: 'nowrap', transform: `scale(${interpolate(sp, [0, 1], [2.2, 1])})`, opacity: Math.min(1, sp * 1.6), padding: '0 50px', boxSizing: 'border-box',
      textShadow: '0 0 6px #000, 0 6px 0 #000, 0 0 30px rgba(0,0,0,.9)', WebkitTextStroke: `${Math.round(size / 24)}px black`, paintOrder: 'stroke fill'}}>
      <Rich text={text} base={color} />
    </div>
  );
};

const Grain: React.FC<{f: number}> = ({f}) => (
  <svg width={1080} height={1920} style={{position: 'absolute', opacity: 0.11, mixBlendMode: 'overlay'}}>
    <filter id={`g${f % 6}`}><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={f % 6} /></filter>
    <rect width="100%" height="100%" filter={`url(#g${f % 6})`} />
  </svg>
);

const MovingPic: React.FC<{src: string; at: (t: number) => {tf: string; grade: string; dim: number}; fit: 'contain' | 'cover'}> = ({src, at, fit}) => {
  const m = at(useCurrentFrame());
  return <Pic src={src} transform={m.tf} filter={m.grade} dim={m.dim} fit={fit} />;
};

const ShotView: React.FC<{sh: Shot; p: Props; idx: number}> = ({sh, p, idx}) => {
  const t = useCurrentFrame();            // frame inside this shot
  const {fps} = useVideoConfig();
  const g = sh.s + t;                      // global frame
  const pr = t / Math.max(1, sh.d);
  const afterDrop = sh.s >= p.drop - 1 && sh.k !== 'chat' && sh.k !== 'pov';
  const rnd = (k: string) => random(`${idx}-${k}`) * 2 - 1;

  const motion = (t: number) => {   // motion of the picture at (sub)frame t of this shot
    const pr = t / Math.max(1, sh.d), g = sh.s + t;
    const cutK = afterDrop ? Math.exp(-t / 3) : 0;
    const ph = g >= p.drop ? ((g - p.drop) % p.beat) / fps : 9;
    const pulse = g >= p.drop ? 0.03 * Math.exp(-ph * 7) : 0;
    let sc = 1, rot = 0, tx = 0, ty = 0, blur = 0, dim = 1;
    if (sh.k === 'chat') { sc = 1 + 0.12 * ease(pr); rot = 2 * pr * (idx % 2 ? 1 : -1); }
    if (sh.k === 'pov') { sc = interpolate(spring({frame: t, fps, config: {damping: 14}}), [0, 1], [1.5, 1.05]); }
    if (sh.k === 'zoom') sc = 0.85 + 0.45 * ease(pr);
    if (sh.k === 'spin') { sc = 1.15; rot = (rnd('r') > 0 ? 1 : -1) * 14 * pr; }
    if (sh.k === 'close') { sc = FULL.v ? 1.15 + 0.1 * pr : 1.9 + 0.3 * pr; tx = rnd('x') * (FULL.v ? 25 : 140); ty = rnd('y') * (FULL.v ? 40 : 120); }
    if (sh.k === 'warp') { sc = 1 + 2.6 * pr * pr; blur = 14 * pr; }
    if (sh.k === 'stage') sc = 1 + 0.12 * (sh.stage ?? 1) + 0.1 * ease(pr);
    if (sh.k === 'info') { sc = 1.1 + 0.08 * pr; dim = FULL.v ? 0.6 : 0.42; }
    if (sh.k === 'hook') { sc = 1.08 + 0.1 * ease(pr); }
    if (sh.k === 'q') { sc = 1.18 - 0.1 * ease(pr); dim = 0.75; }
    // 28 Dec Muse check: last frame = first frame (hook at frame 0 is scale 1.08, no fx)
    if (sh.k === 'hookend') sc = 1.16 - 0.08 * ease(pr);
    // per-style cut transitions (Masab 21 Dec: every edit looks different)
    let shake = 0, flash = 0, split = 0;
    const ck = sh.k === 'hookend' ? 0 : cutK;
    if (p.fx === 'classic') { sc += 0.14 * ck; flash = 0.55 * ck; }
    if (p.fx === 'stages') { shake = 26 * ck; blur += 9 * ck; sc += 0.2 * ck; }
    if (p.fx === 'mono') { split = 22 * ck; }
    if (sh.k !== 'hookend') sc += pulse;
    // 28 Dec Muse check: no black space, the planet is zoomed until it fills the whole 9:16 frame
    if (FULL.v) sc = 1.18 + (sc - 1) * 0.3;   // 1.18: the picture's disk fills ~85% of the width   // 28 Dec Masab: whole body always visible, only gentle moves
    tx += shake * Math.sin(t * 2.7); ty += shake * Math.cos(t * 3.3);
    const tf = `translate(${tx}px, ${ty}px) scale(${sc}) rotate(${rot}deg)`;
    const grade = (p.fx === 'mono' ? 'grayscale(1) contrast(1.35) ' : 'contrast(1.12) saturate(1.2) ') + (blur > 0.2 ? `blur(${blur}px)` : '') + (split > 1 ? ' url(#rgb)' : '');

    return {tf, grade, flash, dim, split};
  };
  const {flash, split, grade, dim, tf} = motion(t);
  const barL = sh.k === 'chat' || sh.k === 'pov' ? [sh.l1 ?? '', sh.l2 ?? ''] : sh.k === 'info' ? (p.part ? [`Part ${p.part + 1} tomorrow.. 👀`, 'Subscribe so you {don\'t miss it} ☠️'] : ['Subscribe for a new', 'space edit every day ☠️']) : p.bar;
  const pop = sh.k === 'chat' || sh.k === 'pov' ? interpolate(spring({frame: t, fps, config: {damping: 12, stiffness: 200}}), [0, 1], [0.6, 1]) : 1;

  return (
    <AbsoluteFill style={{background: 'black', overflow: 'hidden'}}>
      <svg width={0} height={0} style={{position: 'absolute'}}>
        <filter id="rgb" x="-10%" y="-10%" width="120%" height="120%">
          <feColorMatrix in="SourceGraphic" type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="r" />
          <feOffset in="r" dx={split} result="r2" />
          <feColorMatrix in="SourceGraphic" type="matrix" values="0 0 0 0 0  0 1 0 0 0  0 0 0 0 0  0 0 0 1 0" result="g" />
          <feColorMatrix in="SourceGraphic" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 1 0 0  0 0 0 1 0" result="b" />
          <feOffset in="b" dx={-split} result="b2" />
          <feBlend in="r2" in2="g" mode="screen" result="rg" />
          <feBlend in="rg" in2="b2" mode="screen" />
        </filter>
      </svg>
      {sh.td ? (
        <AbsoluteFill style={{filter: grade, transform: `scale(${1 + (p.fx === 'classic' ? 0.14 : 0.2) * (afterDrop ? Math.exp(-t / 3) : 0)})`}}>
          <Shot3D body={sh.td} kind={sh.k} d={sh.d} seed={idx} full={p.full} />
        </AbsoluteFill>
      ) : sh.k === 'pair' && sh.img2 && FULL.v ? (
        <AbsoluteFill style={{filter: grade}}>
          <Starfield />
          {[sh.img, sh.img2].map((im, k) => (
            <div key={k} style={{position: 'absolute', left: k * 540, top: 820, width: 540, height: 900}}>
              <div style={{position: 'absolute', top: 0, width: 540, textAlign: 'center', fontFamily: 'Anton', fontSize: 84, color: 'white', textShadow: '0 4px 0 #000, 0 0 20px #000'}}>{k ? sh.name2 : sh.name}</div>
              <Media src={im} style={{position: 'absolute', top: 140, left: 10, width: 520, height: 700, objectFit: 'contain', mixBlendMode: 'screen', transform: `scale(${1 + 0.06 * pr})`}} />
            </div>
          ))}
        </AbsoluteFill>
      ) : sh.k === 'pair' && sh.img2 ? (
        <AbsoluteFill style={{filter: grade}}>
          {[sh.img, sh.img2].map((im, k) => (
            <div key={k} style={{position: 'absolute', top: FULL.v ? k * 960 : BAR_Y + BAR_H + k * 620, height: FULL.v ? 960 : 620, width: 1080, overflow: 'hidden'}}>
              <Media src={im} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${(1.05 + 0.15 * pr + (k ? 0 : 0.05)) * (FULL.v ? 1.3 : 1)})`}} />
              <div style={{position: 'absolute', top: FULL.v && !k ? 600 : 30, width: 1080, textAlign: 'center', fontFamily: 'Anton', fontSize: FULL.v ? 96 : 70, color: 'white', textShadow: '0 4px 0 #000, 0 0 20px #000'}}>{k ? sh.name2 : sh.name}</div>
            </div>
          ))}
        </AbsoluteFill>
      ) : (
        ['zoom', 'close', 'warp', 'spin'].includes(sh.k) ? (
          // real camera motion blur on the fast moves (@remotion/motion-blur)
          <CameraMotionBlur shutterAngle={200} samples={5}>
            <MovingPic src={sh.img} at={motion} fit={sh.k === 'close' || sh.k === 'warp' ? 'cover' : 'contain'} />
          </CameraMotionBlur>
        ) : (
          <Pic src={sh.img} transform={tf} filter={grade} dim={dim} fit={sh.k === 'close' || sh.k === 'warp' ? 'cover' : 'contain'} />
        )
      )}
      {sh.k === 'warp' && (
        <AbsoluteFill style={{background: 'repeating-conic-gradient(from 0deg at 50% 58%, rgba(255,255,255,.55) 0deg .6deg, transparent .6deg 7deg)',
          WebkitMaskImage: 'radial-gradient(circle at 50% 58%, transparent 12%, black 70%)', opacity: 0.25 + 0.6 * pr, transform: `scale(${1 + pr})`}} />
      )}
      {/* cinematic grade: vignette + grain */}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 55%, transparent 45%, rgba(0,0,0,.75) 100%)'}} />
      <Grain f={g} />
      {(sh.k === 'zoom' || sh.k === 'spin') && sh.name && !p.full && <Big text={sh.name} size={96} y={640} t={t} fps={fps} />}
      {sh.k === 'stage' && (
        <>
          <Big text={`STAGE ${sh.stage}`} size={130} color={YELLOW} y={600} t={t} fps={fps} />
          <Big text={sh.title ?? ''} size={66} font="Oswald" y={770} t={t} delay={4} fps={fps} />
          {sh.sub && <Big text={sh.sub} size={58} font="Oswald" y={1560} t={t} delay={Math.round(p.beat)} fps={fps} />}
        </>
      )}
      {sh.k === 'info' && !p.full && (sh.lines ?? []).map((ln, k) => (
        <Big key={k} text={ln} size={[128, 84, 66][k] ?? 60} font={k === 2 ? 'Oswald' : 'Anton'} y={[860, 1030, 1150][k] ?? 1250} t={t} delay={Math.round(k * p.beat)} fps={fps} />
      ))}
      {p.full ? (
        <>
          <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,.6) 0%, rgba(0,0,0,0) 40%)'}} />
          {sh.k === 'hookend' && <Lines lines={sh.lines ?? []} cap={165} top={260} f0={0} f={t} />}
          {sh.k === 'hook' && <Lines lines={sh.lines ?? []} cap={165} top={260} f0={sh.s === 0 ? 0 : 1} f={sh.s === 0 ? t : t + 1} />}
          {sh.k === 'chat' && (
            <div style={{position: 'absolute', top: 300, width: 1080, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
              <div style={{fontFamily: 'Oswald', fontWeight: 700, fontSize: 56, color: '#fff', background: CHIP[sh.who ?? ''] ?? '#ff6a1a', padding: '6px 30px',
                borderRadius: 14, boxShadow: '0 8px 24px rgba(0,0,0,.6)', marginBottom: 18, transform: `scale(${pop})`}}>{(sh.who ?? '').toUpperCase()}</div>
              <Lines lines={[sh.l1 ?? '']} cap={118} top={0} f0={-1} f={t - 1} rel />
            </div>
          )}
          {sh.k === 'pov' && (
            <div style={{position: 'absolute', top: 300, left: 0, width: 1080, background: '#fff', padding: '34px 30px', boxSizing: 'border-box',
              transform: `scaleY(${spring({frame: t, fps, config: {damping: 12, stiffness: 260}})})`, boxShadow: '0 12px 40px rgba(0,0,0,.6)'}}>
              <div style={{fontFamily: 'Anton', fontSize: fitSize('POV: ' + (sh.l1 ?? ''), 104), color: '#000', textAlign: 'center', whiteSpace: 'nowrap', lineHeight: 1.1}}>
                <span style={{color: '#e0001b'}}>POV: </span>{sh.l1}</div>
            </div>
          )}
          {sh.k === 'info' && <Lines lines={sh.lines ?? []} cap={118} top={270} f0={-1} f={t - 1} each={Math.max(5, Math.round(p.beat))} first={YEL} />}
          {['zoom', 'close', 'spin', 'pair', 'warp'].includes(sh.k) && <Lines lines={sh.lines ?? []} cap={118} top={270} f0={0} f={t} first={YEL} />}
          {sh.k === 'q' && <Lines lines={sh.lines ?? []} cap={130} top={290} f0={-1} f={t - 1} each={6} />}
        </>
      ) : <Bar l1={barL[0]} l2={barL[1]} pop={pop} />}
      {p.part ? (
        // series badge (Masab 23 Dec): big, so it reads on TV too (40% of watch time)
        <div style={{position: 'absolute', top: 210, width: 1080, display: 'flex', justifyContent: 'center'}}>
          <div style={{fontFamily: 'Anton', fontSize: 64, color: 'black', background: YELLOW, padding: '6px 34px', borderRadius: 14, letterSpacing: 3,
            boxShadow: '0 8px 30px rgba(0,0,0,.6)', transform: `scale(${1 + 0.06 * Math.exp(-t / 4)})`}}>SCARIEST IN SPACE #{p.part}</div>
        </div>
      ) : null}
      <AbsoluteFill style={{background: 'white', opacity: flash}} />
      <div style={{position: 'absolute', bottom: 70, width: 1080, textAlign: 'center', fontFamily: 'Oswald', fontSize: 34, color: 'rgba(255,255,255,.65)', letterSpacing: 6}}>COSMIC FACT ZONE</div>
    </AbsoluteFill>
  );
};

export const Edit: React.FC<Props> = (p) => { FULL.v = !!p.full; return (
  <AbsoluteFill style={{background: 'black'}}>
    {p.shots.map((sh, i) => (
      <Sequence key={i} from={sh.s} durationInFrames={i === p.shots.length - 1 ? p.dur - sh.s : Math.max(1, (p.shots[i + 1]?.s ?? p.dur) - sh.s)} layout="none">
        <ShotView sh={sh} p={p} idx={i} />
      </Sequence>
    ))}
    <Audio src={staticFile('music.wav')} />
  </AbsoluteFill>
); };
