import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {Tag, YELLOW, useFonts} from './theme';

// Long-video end screen (YouTube end-screen elements go on top): a slow cross-fading montage of the episode's
// pictures behind a dark veil, BRINKMAN wordmark + tagline, animated LIKE and SUBSCRIBE buttons
// (a cursor clicks each) and the line SUBSCRIBE AND LIKE TO WATCH MORE VIDEOS. No end-screen placeholder frames (Fahd 2026-12-05).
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
  // Animated buttons: pop in, then a cursor "clicks" each one (Subscribe turns grey "SUBSCRIBED", Like turns blue).
  const clickSub = 2.2, clickLike = 3.4;
  const subbed = t > clickSub, liked = t > clickLike;
  const press = (c: number) => 1 - 0.12 * Math.max(0, 1 - Math.abs(t - c) / 0.15);
  const pulse = 1 + 0.035 * Math.sin(t * 4.2);
  const cur = t < clickSub ? {x: interpolate(t, [1.3, clickSub], [1500, 1120], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)}), y: interpolate(t, [1.3, clickSub], [1000, 690], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)})}
    : {x: interpolate(t, [clickSub + 0.3, clickLike], [1120, 690], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)}), y: 690};
  const curOp = interpolate(t, [1.2, 1.5, clickLike + 0.6, clickLike + 1.0], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const btn: React.CSSProperties = {display: 'flex', alignItems: 'center', gap: 22, height: 150, padding: '0 54px', borderRadius: 75,
    fontFamily: 'Anton', fontSize: 74, letterSpacing: 2, color: '#fff', border: '6px solid #000', boxShadow: '10px 10px 0 #000'};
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
      <div style={{position: 'absolute', left: 0, right: 0, top: 560, display: 'flex', justifyContent: 'center', gap: 70}}>
        <div style={{...btn, background: liked ? '#2f7cf6' : '#fff', color: liked ? '#fff' : '#111', transform: `scale(${s(0.9) * press(clickLike) * (liked ? 1 : pulse)})`}}>
          <svg width="84" height="84" viewBox="0 0 24 24"><path fill="currentColor" d="M2 21h4V9H2v12zm20-11a2 2 0 0 0-2-2h-6.3l1-4.6v-.3c0-.4-.2-.8-.4-1.1L13.2 1 6.6 7.6C6.2 8 6 8.5 6 9v10a2 2 0 0 0 2 2h9c.8 0 1.5-.5 1.8-1.2l3-7.1c.1-.2.2-.5.2-.7v-2z"/></svg>
          LIKE
        </div>
        <div style={{...btn, background: subbed ? '#555' : '#e62117', transform: `scale(${s(0.7) * press(clickSub) * (subbed ? 1 : pulse)})`}}>
          <svg width="84" height="84" viewBox="0 0 24 24"><path fill="#fff" d="M12 22a2 2 0 0 0 2-2h-4a2 2 0 0 0 2 2zm6-6V11c0-3.1-1.6-5.6-4.5-6.3V4a1.5 1.5 0 0 0-3 0v.7C7.6 5.4 6 7.9 6 11v5l-2 2v1h16v-1l-2-2z"/></svg>
          {subbed ? 'SUBSCRIBED' : 'SUBSCRIBE'}
        </div>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 820, textAlign: 'center', transform: `scale(${s(1.6)})`}}>
        <Tag text="SUBSCRIBE AND LIKE TO WATCH MORE VIDEOS" size={58} />
      </div>
      <svg width="90" height="90" viewBox="0 0 24 24" style={{position: 'absolute', left: cur.x, top: cur.y, opacity: curOp,
        transform: `scale(${t > clickSub - 0.1 && t < clickSub + 0.1 || t > clickLike - 0.1 && t < clickLike + 0.1 ? 0.85 : 1})`, filter: 'drop-shadow(4px 4px 0 #000)'}}>
        <path fill="#fff" stroke="#000" strokeWidth="1.2" d="M5 2l14 11-6.5 1 3.8 7.5-2.8 1.4-3.8-7.6L5 20z"/></svg>
    </AbsoluteFill>
  );
};
