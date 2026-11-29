import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {Tag, YELLOW, useFonts} from './theme';

// Chapter sting (about 1.8 s): the chapter's first picture, darkened and pushing in, a yellow bar wipes across,
// "CHAPTER 03" tag + the chapter title slam in, then a quick zoom-out hands over to the scene.
export const ChapterCard: React.FC<{seconds: number; num: number; title: string; bg?: string}> = ({num, title, bg}) => {
  useFonts();
  const f = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const t = f / fps;
  const T = durationInFrames / fps;
  const s1 = spring({frame: f - 2, fps, config: {damping: 13, stiffness: 180}});
  const s2 = spring({frame: f - 6, fps, config: {damping: 12, stiffness: 170}});
  const wipe = interpolate(t, [0, 0.35], [0, 1], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const outK = interpolate(t, [T - 0.3, T], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.cubic)});
  const size = title.length > 22 ? 118 : 150;
  return (
    <AbsoluteFill style={{background: '#0b0f14', overflow: 'hidden'}}>
      {bg ? <Img src={staticFile(bg)} style={{position: 'absolute', width: 1920, height: 1080, objectFit: 'cover',
        transform: `scale(${1.12 + 0.06 * t - 0.1 * outK})`, filter: `brightness(${0.38 + 0.6 * outK}) saturate(${0.7 + 0.3 * outK}) blur(${3 * (1 - outK)}px)`}} /> : null}
      <AbsoluteFill style={{opacity: 1 - outK}}>
        <div style={{position: 'absolute', left: 0, top: 452, height: 176, width: 1920 * wipe, background: 'rgba(0,0,0,0.55)'}} />
        <div style={{position: 'absolute', left: 0, top: 630, height: 12, width: 1920 * wipe, background: YELLOW}} />
        <div style={{position: 'absolute', left: 120, top: 360, transform: `translateX(${(1 - s1) * -600}px)`}}>
          <Tag text={`CHAPTER ${String(num).padStart(2, '0')}`} size={52} />
        </div>
        <div style={{position: 'absolute', left: 120, top: 455, fontFamily: 'Anton', fontSize: size, lineHeight: 1.12,
          color: '#fff', textTransform: 'uppercase', WebkitTextStroke: '3px #000', textShadow: '7px 7px 0 #000',
          transform: `translateX(${(1 - s2) * 900}px)`, whiteSpace: 'nowrap'}}>{title}</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
