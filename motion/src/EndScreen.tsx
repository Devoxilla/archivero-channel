import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {Tag, YELLOW, useFonts} from './theme';

// Long-video end screen (YouTube end-screen elements go on top): a slow cross-fading montage of the episode's
// pictures behind a dark veil, BRINKMAN wordmark + tagline, two framed slots for "next video" elements and a
// round slot for the subscribe element (safe areas match YouTube's end-screen editor at 1920x1080).
export const EndScreen: React.FC<{seconds: number; bgs: string[]; line?: string; next?: string}> = ({bgs, line, next}) => {
  useFonts();
  const f = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const t = f / fps;
  const T = durationInFrames / fps;
  const each = 2.6;
  const idx = Math.floor(t / each);
  const u = (t % each) / each;
  const fadeIn = interpolate(t, [0, 0.8], [0, 1], {extrapolateRight: 'clamp'});
  const fadeOut = interpolate(t, [T - 1.0, T], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const s = (d: number) => spring({frame: f - Math.round(d * fps), fps, config: {damping: 13, stiffness: 150}});
  const slot = (x: number, d: number, label: string) => (
    <div style={{position: 'absolute', left: x, top: 470, width: 640, height: 360, transform: `scale(${s(d)})`}}>
      <div style={{position: 'absolute', inset: 0, border: `6px solid ${YELLOW}`, borderRadius: 18, background: 'rgba(0,0,0,0.35)',
        boxShadow: '10px 10px 0 #000'}} />
      <div style={{position: 'absolute', left: 24, top: -34}}><Tag text={label} size={44} /></div>
    </div>
  );
  return (
    <AbsoluteFill style={{background: '#0b0f14', overflow: 'hidden', opacity: fadeIn * fadeOut}}>
      {bgs.length ? [idx, idx + 1].map((k, j) => {
        const src = bgs[k % bgs.length];
        const op = j === 0 ? 1 : interpolate(u, [0.78, 1], [0, 1], {extrapolateLeft: 'clamp'});
        const z = 1.06 + 0.08 * (j === 0 ? u : 0);
        return <Img key={k} src={staticFile(src)} style={{position: 'absolute', width: 1920, height: 1080, objectFit: 'cover', opacity: op,
          transform: `scale(${z})`, filter: 'brightness(0.32) saturate(0.6) blur(2px)'}} />;
      }) : null}
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.55), rgba(0,0,0,0.1) 45%, rgba(0,0,0,0.6))'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 96, textAlign: 'center', transform: `scale(${0.7 + 0.3 * s(0.2)})`,
        opacity: Math.min(1, s(0.2) * 2)}}>
        <div style={{fontFamily: 'Anton', fontSize: 170, color: '#fff', letterSpacing: 6, lineHeight: 1, textShadow: '8px 8px 0 #000'}}>BRINKMAN</div>
        <div style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: 42, color: YELLOW, marginTop: 14, textShadow: '3px 3px 0 #000'}}>{line}</div>
      </div>
      {slot(150, 0.7, next || 'WATCH NEXT')}
      {slot(1130, 0.9, 'MORE BRINKMAN')}
      <div style={{position: 'absolute', left: 960 - 120, top: 530, width: 240, height: 240, borderRadius: 120,
        border: `6px solid ${YELLOW}`, background: 'rgba(0,0,0,0.35)', transform: `scale(${s(1.1)})`, boxShadow: '8px 8px 0 #000'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 800, textAlign: 'center', transform: `scale(${s(1.3)})`}}>
        <Tag text="SUBSCRIBE" size={48} />
      </div>
    </AbsoluteFill>
  );
};
