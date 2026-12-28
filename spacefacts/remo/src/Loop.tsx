// Cosmic "loop" Short (27 Dec, Masab + Muse review of the channel):
// full-screen 3D (no small picture in black space), huge text, the easy big number on the very first
// frame, hard names only later, 12 s, ends on a question for comments, NO subscribe card, and the
// camera + spin come back to the first frame so the Short loops without a seam.
import React, {useMemo} from 'react';
import {AbsoluteFill, Audio, interpolate, random, spring, staticFile, useCurrentFrame} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {Stars, glowTex, useTex} from './Three3D';

type V3 = [number, number, number];
export type Scene = {body: string; spin?: number; comp?: string; compR?: number; compAt?: V3; streaks?: number;
  sun?: V3; tilt?: number; side?: number; ring?: number; orbit?: number; pulse?: number; moon?: number; beam?: number; label?: string; wide?: number};
export type LoopProps = {dur: number; t: number[]; scene: Scene; hook: string[]; chat: [string, string][]; pov: string;
  info: string[]; q: string[]; music?: string};

export const YEL = '#FFD400';
const ease = (x: number) => { const c = Math.min(1, Math.max(0, x)); return c * c * (3 - 2 * c); };
const lerp = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];

// ---------- camera: one pose per beat of the story, last second flies back to the first frame ----------
function camAt(f: number, t: number[], D: number, wide: number): {pos: V3; look: V3} {
  const [H, C1, C2, CE, PE, IE] = t;
  const W = (p: V3): V3 => [p[0] * wide, p[1], p[2] * wide];
  const hook = (x: number): V3 => W([0.7 - 0.25 * x, 0.3, 6.6 - 0.5 * x]);
  const look: V3 = [0, 1.15, 0];
  if (f < H) return {pos: hook(f / H), look};
  const chats: V3[] = [[2.5, 0.6, 7.4], [-2.6, -0.2, 7.6], [0.3, 2.3, 8.0]];
  const cs = [H, C1, C2, CE];
  for (let i = 0; i < 3; i++) {
    if (f < cs[i + 1]) {
      const k = (f - cs[i]) / (cs[i + 1] - cs[i]);
      const p = chats[i];
      return {pos: W([p[0], p[1], p[2] - 0.6 * k]), look: [0, 1.15, 0]};
    }
  }
  if (f < PE) {   // POV on the music drop: hard punch in from far away
    const k = (f - CE) / (PE - CE);
    const z = 16 - 9.2 * (1 - Math.pow(1 - Math.min(1, k * 2.2), 3));
    return {pos: W([0.3, 0.6, z]), look: [0, 1.0, 0]};
  }
  const orbit = (k: number): V3 => { const a = 0.55 - 0.9 * k; return W([7.8 * Math.sin(a), 1.2, 7.8 * Math.cos(a)]); };
  if (f < IE) return {pos: orbit((f - PE) / (D - PE)), look: [0, 1.1, 0]};
  const back = Math.max(0, (f - (D - 32)) / 32);   // last ~1 s: glide back to frame 0
  const p = orbit((f - PE) / (D - PE));
  return {pos: lerp(p, hook(0), ease(back)), look: lerp([0, 1.1, 0], look, ease(back))};
}

const Rig: React.FC<{pos: V3; look: V3}> = ({pos, look}) => {
  const {camera} = useThree();
  camera.position.set(...pos);
  camera.lookAt(...look);
  return null;
};

const Body: React.FC<{body: string; r: number; rot: number}> = ({body, r, rot}) => {
  const tex = useTex(`tex_${body}.jpg`);
  const glow = useMemo(() => glowTex('rgba(255,245,215,1)', 'rgba(255,140,20,.55)'), []);
  if (body === 'sun') {
    return (
      <group>
        <mesh rotation={[0.2, rot, 0]}><sphereGeometry args={[r, 128, 128]} /><meshBasicMaterial key={tex ? 't' : 'n'} map={tex ?? undefined} color="#ffffff" toneMapped={false} /></mesh>
        <sprite scale={[r * 4.2, r * 4.2, 1]} position={[0, 0, -r * 1.2]}><spriteMaterial map={glow} blending={THREE.AdditiveBlending} transparent depthWrite={false} /></sprite>
      </group>
    );
  }
  return (
    <group>
      <mesh rotation={[0, rot, 0]}><sphereGeometry args={[r, 160, 160]} /><meshStandardMaterial key={tex ? 't' : 'n'} map={tex ?? undefined} roughness={0.9} metalness={0} /></mesh>
      {body === 'saturn' && <mesh rotation={[Math.PI / 2 - 0.45, 0, 0]}><ringGeometry args={[r * 1.25, r * 2.25, 256]} /><meshBasicMaterial color="#cdb98f" transparent opacity={0.55} side={THREE.DoubleSide} depthWrite={false} /></mesh>}
    </group>
  );
};

/** Streaks of passing stars (Earth racing through space). Moves a whole number of box widths: seamless loop. */
const Streaks: React.FC<{p: number}> = ({p}) => {
  const seeds = useMemo(() => Array.from({length: 220}, (_, i) => [random('sx' + i), random('sy' + i), random('sz' + i), random('sl' + i)]), []);
  const L = 60;
  return (
    <group>
      {seeds.map(([a, b, c, l], i) => {
        const x = ((a * L - p * 2 * L) % L + L) % L - L / 2, len = 1.5 + 5 * l;
        return <mesh key={i} position={[x, (b - 0.5) * 30, -24 + c * 26]}><boxGeometry args={[len, 0.05, 0.05]} /><meshBasicMaterial color="#d8ecff" transparent opacity={0.8} /></mesh>;
      })}
    </group>
  );
};

const World: React.FC<{s: Scene; f: number; D: number}> = ({s, f, D}) => {
  const p = f / D;
  const rot = 2 * Math.PI * (s.spin ?? 1) * p;
  const R = 2;
  const glow = useMemo(() => glowTex('rgba(255,250,230,1)', 'rgba(255,170,60,.5)'), []);
  const blue = useMemo(() => glowTex('rgba(255,255,255,1)', 'rgba(255,220,140,.6)'), []);
  const tilt = ((s.tilt ?? 0) * Math.PI) / 180;
  const w = (1 - Math.cos(2 * Math.PI * p)) / 2;   // 0 -> 1 -> 0 over the Short
  const orbitR = s.sun ? Math.hypot(s.sun[0], s.sun[2]) : 0;
  return (
    <>
      <color attach="background" args={['#000004']} />
      <ambientLight intensity={s.side ? 0.02 : 0.06} />
      <directionalLight position={s.side ? [-12, 0.5, 0] : [-6, 2, 5]} intensity={2.8} />
      <Stars />
      {s.sun && <sprite scale={[16, 16, 1]} position={s.sun}><spriteMaterial map={glow} blending={THREE.AdditiveBlending} transparent depthWrite={false} /></sprite>}
      {s.streaks ? <Streaks p={p} /> : null}
      <group rotation={[0.3, 0, 0.1 + tilt]}>
        <Body body={s.body} r={R} rot={rot} />
        {s.ring ? <mesh rotation={[Math.PI / 2, 0, 0]}><ringGeometry args={[R * 1.45, R * 1.62, 256]} /><meshBasicMaterial color="#bfe9f0" transparent opacity={0.35} side={THREE.DoubleSide} /></mesh> : null}
      </group>
      {s.orbit && s.sun ? (
        <mesh position={[s.sun[0], 0, s.sun[2]]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[orbitR - 0.05, orbitR + 0.05, 1024]} /><meshBasicMaterial color="#7fb0ff" transparent opacity={0.55} side={THREE.DoubleSide} /></mesh>
      ) : null}
      {s.pulse ? [0, 1, 2].map((i) => {
        const q = ((p * 4 + i / 3) % 1);
        return <mesh key={i} scale={1.9 - 0.85 * q}><sphereGeometry args={[R, 64, 64]} /><meshBasicMaterial color="#ffae42" transparent opacity={0.22 * Math.sin(q * Math.PI)} side={THREE.BackSide} blending={THREE.AdditiveBlending} depthWrite={false} /></mesh>;
      }) : null}
      {s.comp ? <group position={s.compAt ?? [1.3, 1.9, 3.4]}><Body body={s.comp} r={s.compR ?? 0.2} rot={rot * 0.5} /></group> : null}
      {s.moon ? (() => {
        // the Moon drifts away from Earth (off to the left, farther from us) and comes back for the loop
        const rad = 2.65 + 0.8 * w, a = -0.19 - 1.56 * w;
        return <group position={[rad * Math.sin(a), -0.4 + 0.4 * w, rad * Math.cos(a)]}><Body body="moon" r={0.4} rot={0} /></group>;
      })() : null}
      {s.beam && s.compAt ? Array.from({length: 18}, (_, i) => {
        // sunlight packets flying from the Sun's surface to Earth
        const k = ((p * 3 + i / 18) % 1);
        const b = s.compAt as V3, n = Math.hypot(...b), a: V3 = [b[0] / n * R * 1.02, b[1] / n * R * 1.02, b[2] / n * R * 1.02];
        return <sprite key={i} position={lerp(a, b, k)} scale={[0.07, 0.07, 1]}><spriteMaterial map={blue} blending={THREE.AdditiveBlending} transparent depthWrite={false} opacity={Math.sin(k * Math.PI)} /></sprite>;
      }) : null}
    </>
  );
};

// ---------- text ----------
const Rich: React.FC<{text: string; base: string}> = ({text, base}) => (
  <>{text.split(/(\{[^}]*\})/).map((part, i) => part.startsWith('{')
    ? <span key={i} style={{color: YEL}}>{part.slice(1, -1)}</span>
    : <span key={i} style={{color: base}}>{part}</span>)}</>
);
export const fit = (s: string, cap: number) => Math.min(cap, 990 / (0.5 * Math.max(1, s.replace(/[{}]/g, '').length)));
const STROKE: React.CSSProperties = {WebkitTextStroke: '5px #000', paintOrder: 'stroke fill',
  textShadow: '0 7px 0 #000, 0 0 28px rgba(0,0,0,.85)'};

export const Lines: React.FC<{lines: string[]; cap: number; top: number; f0: number; f: number; each?: number; color?: string; first?: string; rel?: boolean}> = ({lines, cap, top, f0, f, each = 0, color = '#fff', first, rel}) => (
  <div style={{position: rel ? 'relative' : 'absolute', top, width: 1080, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
    {lines.map((l, i) => {
      const st = f0 + i * each, df = f - st;
      if (df < 0) return null;
      const sp = f0 === 0 && st === 0 ? 1 : spring({frame: df, fps: 30, config: {damping: 13, stiffness: 220}});
      return <div key={i} style={{fontFamily: 'Anton', fontSize: fit(l, i === 0 && first ? cap * 1.1 : cap), lineHeight: 1.08, whiteSpace: 'nowrap', letterSpacing: 1,
        transform: `scale(${interpolate(sp, [0, 1], [1.35, 1])})`, opacity: Math.min(1, sp * 2), ...STROKE}}>
        <Rich text={l} base={i === 0 && first ? first : color} /></div>;
    })}
  </div>
);

function toScreen(pos: V3, look: V3, P: V3): [number, number] {
  const c = new THREE.PerspectiveCamera(42, 1080 / 1920, 0.01, 500);
  c.position.set(...pos); c.lookAt(...look); c.updateMatrixWorld(); c.updateProjectionMatrix();
  const v = new THREE.Vector3(...P).project(c);
  return [(v.x + 1) * 540, (1 - v.y) * 960];
}

export const CHIP: Record<string, string> = {Earth: '#1f7cff', You: '#19b35a'};

export const Loop: React.FC<LoopProps> = (p) => {
  const f = useCurrentFrame();
  const D = p.dur;
  const [H, C1, C2, CE, PE, IE] = p.t;
  const s = p.scene;
  const wide = s.wide ?? 1;
  const cam = camAt(f, p.t, D, wide);
  // every cut: short punch-in + white flash; the drop gets a bigger hit + shake
  const cuts = [H, C1, C2, CE, PE];
  const last = cuts.filter((c) => f >= c).pop();
  const since = last === undefined ? 99 : f - last;
  const big = last === CE;
  const punch = 1 + (big ? 0.12 : 0.06) * Math.exp(-since / 4);
  const flash = (big ? 0.85 : 0.45) * Math.exp(-since / 2.5);
  const shake = big && since < 12 ? (random('sh' + f) - 0.5) * 26 * (1 - since / 12) : 0;
  const ci = f < C1 ? 0 : f < C2 ? 1 : 2;
  const who = p.chat[ci]?.[0] ?? '';
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {p.music ? <Audio src={staticFile(p.music)} /> : null}
      <AbsoluteFill style={{transform: `translate(${shake}px, ${shake * 0.6}px) scale(${punch})`}}>
        <ThreeCanvas width={1080} height={1920} style={{position: 'absolute', top: 0, left: 0}} camera={{fov: 42, position: cam.pos, near: 0.01, far: 500}}>
          <Rig pos={cam.pos} look={cam.look} />
          <World s={s} f={f} D={D} />
        </ThreeCanvas>
      </AbsoluteFill>
      {/* light vignette so white text always reads, no black bars */}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 55%, rgba(0,0,0,0) 45%, rgba(0,0,0,.55) 100%)'}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,.55) 0%, rgba(0,0,0,0) 38%)'}} />

      {f < H && <Lines lines={p.hook} cap={165} top={270} f0={0} f={f} />}
      {f >= H && f < CE && (
        <div style={{position: 'absolute', top: 300, width: 1080, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
          <div style={{fontFamily: 'Oswald', fontWeight: 700, fontSize: 56, color: '#fff', background: CHIP[who] ?? '#ff6a1a', padding: '6px 30px',
            borderRadius: 14, boxShadow: '0 8px 24px rgba(0,0,0,.6)', marginBottom: 18}}>{who.toUpperCase()}</div>
          <Lines lines={[p.chat[ci]?.[1] ?? '']} cap={118} top={0} rel f0={[H, C1, C2][ci]} f={f} />
        </div>
      )}
      {f >= CE && f < PE && (
        <div style={{position: 'absolute', top: 300, left: 0, width: 1080, background: '#fff', padding: '34px 30px', boxSizing: 'border-box',
          transform: `scaleY(${spring({frame: f - CE, fps: 30, config: {damping: 12, stiffness: 260}})})`, boxShadow: '0 12px 40px rgba(0,0,0,.6)'}}>
          <div style={{fontFamily: 'Anton', fontSize: fit('POV: ' + p.pov, 104), color: '#000', textAlign: 'center', whiteSpace: 'nowrap', lineHeight: 1.1}}>
            <span style={{color: '#e0001b'}}>POV: </span>{p.pov}</div>
        </div>
      )}
      {f >= PE && f < IE && <Lines lines={p.info} cap={118} top={270} f0={PE} f={f} each={Math.round((IE - PE) / 3)} first={YEL} />}
      {f >= IE && <Lines lines={p.q} cap={130} top={290} f0={IE} f={f} each={6} />}
      {s.label && s.compAt ? (() => {
        const [x, y] = toScreen(cam.pos, cam.look, s.compAt as V3);
        return <div style={{position: 'absolute', left: x - 200, top: y + 22, width: 400, textAlign: 'center', fontFamily: 'Anton', fontSize: 58, lineHeight: 1, color: YEL, ...STROKE, WebkitTextStroke: '4px #000'}}>
          <div style={{fontSize: 64}}>&#9650;</div>{s.label}</div>;
      })() : null}
      <AbsoluteFill style={{background: '#fff', opacity: flash}} />
    </AbsoluteFill>
  );
};
