// Real 3D shots (Masab 22 Dec: "behtar se behtar"): textured planet / glowing Sun / black hole with
// accretion disk, camera flying in or orbiting. Rendered by @remotion/three (three.js in the render browser).
import React, {useEffect, useMemo, useState} from 'react';
import {ThreeCanvas} from '@remotion/three';
import {continueRender, delayRender, random, staticFile, useCurrentFrame} from 'remotion';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';

const ease = (x: number) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);

export function useTex(file: string | null) {
  const [tex, setTex] = useState<THREE.Texture | null>(null);
  const [handle] = useState(() => (file ? delayRender('tex ' + file) : 0));
  useEffect(() => {
    if (!file) return;
    new THREE.TextureLoader().load(staticFile(file), (t) => {
      t.colorSpace = THREE.SRGBColorSpace;
      setTex(t);
      // let React + three draw a frame with the texture before Remotion takes the picture
      requestAnimationFrame(() => requestAnimationFrame(() => continueRender(handle)));
    }, undefined, () => continueRender(handle));
  }, [file, handle]);
  return tex;
}

/** Soft radial glow texture (for the Sun and the black hole's light). */
export function glowTex(inner: string, outer: string) {
  const c = document.createElement('canvas');
  c.width = c.height = 256;
  const g = c.getContext('2d')!;
  const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, inner);
  gr.addColorStop(0.35, outer);
  gr.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = gr;
  g.fillRect(0, 0, 256, 256);
  return new THREE.CanvasTexture(c);
}

/** Accretion disk: hot white inner edge -> orange -> dark red outside, with streaks. */
function diskTex() {
  const c = document.createElement('canvas');
  c.width = c.height = 1024;
  const g = c.getContext('2d')!;
  const gr = g.createRadialGradient(512, 512, 150, 512, 512, 512);
  gr.addColorStop(0, 'rgba(255,240,215,.95)');
  gr.addColorStop(0.1, 'rgba(255,190,110,.85)');
  gr.addColorStop(0.35, 'rgba(230,100,20,.6)');
  gr.addColorStop(0.7, 'rgba(120,25,0,.3)');
  gr.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = gr;
  g.fillRect(0, 0, 1024, 1024);
  g.globalCompositeOperation = 'destination-out';
  for (let i = 0; i < 260; i++) {   // dark streaks = turbulent gas
    g.strokeStyle = `rgba(0,0,0,${0.15 + 0.35 * random('s' + i)})`;
    g.lineWidth = 1 + 5 * random('w' + i);
    const r = 160 + 340 * random('r' + i), a = 6.283 * random('a' + i);
    g.beginPath();
    g.arc(512, 512, r, a, a + 0.4 + 1.6 * random('l' + i));
    g.stroke();
  }
  return new THREE.CanvasTexture(c);
}

export const Stars: React.FC = () => {
  const geo = useMemo(() => {
    const n = 2500, p = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const u = random('u' + i) * 2 - 1, th = random('t' + i) * 6.283, r = 60 + 40 * random('d' + i);
      p.set([r * Math.sqrt(1 - u * u) * Math.cos(th), r * Math.sqrt(1 - u * u) * Math.sin(th), r * u], i * 3);
    }
    const gm = new THREE.BufferGeometry();
    gm.setAttribute('position', new THREE.BufferAttribute(p, 3));
    return gm;
  }, []);
  return <points geometry={geo}><pointsMaterial size={0.18} color="#ffffff" sizeAttenuation /></points>;
};

const Planet: React.FC<{body: string; t: number}> = ({body, t}) => {
  const tex = useTex(body === 'sun' ? 'tex_sun.jpg' : `tex_${body}.jpg`);
  const atmo = {earth: '#4aa8ff', venus: '#ffd27a', neptune: '#5b8cff', uranus: '#8ff0ff', mars: '#ff8a5a', jupiter: '#ffd9a8', saturn: '#ffe3a8'}[body];
  const glow = useMemo(() => glowTex('rgba(255,240,200,1)', 'rgba(255,140,20,.55)'), []);
  if (body === 'sun') {
    return (
      <group>
        <mesh rotation={[0.2, t * 0.15, 0]}><sphereGeometry args={[2, 96, 96]} /><meshBasicMaterial key={tex ? "t" : "n"} map={tex ?? undefined} color="#ffffff" toneMapped={false} /></mesh>
        <sprite scale={[8, 8, 1]} position={[0, 0, -2.5]}><spriteMaterial map={glow} blending={THREE.AdditiveBlending} transparent depthWrite={false} /></sprite>
      </group>
    );
  }
  return (
    <group rotation={[0.35, 0, 0.12]}>
      <mesh rotation={[0, t * 0.25, 0]}><sphereGeometry args={[2, 128, 128]} /><meshStandardMaterial key={tex ? "t" : "n"} map={tex ?? undefined} roughness={0.9} metalness={0} /></mesh>
      {atmo && (
        <mesh scale={1.04}><sphereGeometry args={[2, 64, 64]} /><meshBasicMaterial color={atmo} transparent opacity={0.18} side={THREE.BackSide} blending={THREE.AdditiveBlending} depthWrite={false} /></mesh>
      )}
      {body === 'saturn' && (
        <mesh rotation={[Math.PI / 2.3, 0, 0]}><ringGeometry args={[2.6, 4.4, 128]} /><meshBasicMaterial color="#d9c59a" transparent opacity={0.65} side={THREE.DoubleSide} /></mesh>
      )}
    </group>
  );
};

const BlackHole: React.FC<{t: number}> = ({t}) => {
  const disk = useMemo(() => diskTex(), []);
  const glow = useMemo(() => glowTex('rgba(255,220,170,.9)', 'rgba(255,120,20,.25)'), []);
  return (
    <group rotation={[0.18, 0, 0.08]}>
      {/* flat disk around the hole */}
      <mesh rotation={[-Math.PI / 2 + 0.12, 0, t * 0.6]}><ringGeometry args={[1.25, 5.2, 256]} /><meshBasicMaterial map={disk} transparent opacity={0.8} side={THREE.DoubleSide} blending={THREE.AdditiveBlending} depthWrite={false} /></mesh>
      {/* the far side of the disk, bent over the top by gravity (the Interstellar look) */}
      <mesh position={[0, 0, -0.4]} rotation={[0, 0, t * 0.6]}><ringGeometry args={[1.12, 2.4, 256]} /><meshBasicMaterial map={disk} transparent opacity={0.6} blending={THREE.AdditiveBlending} depthWrite={false} /></mesh>
      <sprite scale={[10, 10, 1]} position={[0, 0, -1]}><spriteMaterial map={glow} blending={THREE.AdditiveBlending} transparent depthWrite={false} opacity={0.55} /></sprite>
      {/* event horizon: pure black */}
      <mesh><sphereGeometry args={[1.08, 96, 96]} /><meshBasicMaterial color="#000000" /></mesh>
    </group>
  );
};

// 28 Dec Masab: whole body on screen (r=2 sphere: 85% of the width at distance ~11); rings and disks need more room
const FAR = (body: string) => (body === 'blackhole' ? 2.3 : body === 'saturn' ? 2.0 : 1);

/** One 3D shot. kind: zoom = fly in, spin = orbit around, anything else = slow drift. */
export const Shot3D: React.FC<{body: string; kind: string; d: number; seed: number; full?: boolean}> = ({body, kind, d, seed, full}) => {
  const f0 = useCurrentFrame();
  // the loop end plays the opening shot backwards, so the very last frame is the very first frame
  const f = kind === 'hookend' ? Math.max(0, d - 1 - f0) : f0;
  const pr = f / Math.max(1, d), t = f / 30;
  let cam: [number, number, number] = [0, 0, 9];
  // full screen (28 Dec): the camera ends close enough that the body fills the frame
  if (kind === 'zoom') cam = full ? [0.3, 0.1 + 0.1 * FAR(body), FAR(body) * (16 - 4.6 * ease(pr))] : [0.6, 0.3, 26 - 13 * ease(pr)];
  else if (kind === 'spin') {
    const a = full ? (seed % 2 ? 1 : -1) * 0.5 * pr - 0.15 : (seed % 2 ? 1 : -1) * (0.9 * pr) + 0.4;   // full: stay on the lit side
    const rr = full ? FAR(body) * 11.4 : 12;
    cam = [rr * Math.sin(a), full ? 0.5 : 1.6, rr * Math.cos(a)];
  } else cam = full ? [0.2, 0.2, FAR(body) * (11.6 - 0.4 * pr)] : [0.2, 0.2, 11 - 1.2 * pr];
  return (
    <ThreeCanvas width={1080} height={1920} style={{position: 'absolute', top: 0, left: 0}} camera={{fov: 42, position: cam, near: 0.1, far: 400}}
      onCreated={({camera}) => camera.lookAt(0, 0, 0)}>
      <CamRig cam={cam} />
      <color attach="background" args={['#000005']} />
      <ambientLight intensity={0.08} />
      <directionalLight position={[-6, 2, 5]} intensity={2.6} />
      <Stars />
      <group position={[0, full ? -0.135 * FAR(body) * 11.6 : 0, 0]}>{body === 'blackhole' ? <BlackHole t={t} /> : <Planet body={body} t={t} />}</group>
    </ThreeCanvas>
  );
};

const CamRig: React.FC<{cam: [number, number, number]; lift?: number}> = ({cam, lift = 0}) => {
  const {camera} = useThree();
  camera.position.set(...cam);
  // lift > 0 looks a bit above the body, so the body sits lower in the frame, under the big words
  camera.lookAt(0, lift * Math.hypot(...cam), 0);
  return null;
};

export const HAS_3D = ['sun', 'earth', 'moon', 'mercury', 'venus', 'mars', 'jupiter', 'saturn', 'uranus', 'neptune', 'blackhole'];
