import React from 'react';
import {Composition} from 'remotion';
import {Edit, Props} from './Edit';
import {Wild, WildProps} from './Wild';
import {Loop, LoopProps} from './Loop';

export const Root: React.FC = () => (
  <>
  <Composition
    id="Edit"
    component={Edit as unknown as React.FC<Record<string, unknown>>}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={300}
    defaultProps={{fps: 30, dur: 300, drop: 90, beat: 14, fx: 'classic', bar: ['POV:', ''], shots: []} as unknown as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as Props).dur || 300})}
  />
  <Composition
    id="Wild"
    component={Wild as unknown as React.FC<Record<string, unknown>>}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={300}
    defaultProps={{dur: 300, audio: '', brand: '', clips: [], caps: [], hooks: []} as unknown as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as WildProps).dur || 300})}
  />
  <Composition
    id="Loop"
    component={Loop as unknown as React.FC<Record<string, unknown>>}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={360}
    defaultProps={{dur: 360, t: [66, 98, 130, 162, 200, 290], scene: {body: 'jupiter'}, hook: ['YOUR DAY ENDS', 'IN {10 HOURS}'], chat: [], pov: '', info: [], q: []} as unknown as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as LoopProps).dur || 360})}
  />
  </>
);
