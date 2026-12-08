import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {PLACES, at, pathD, pathLen, LL, setRegion} from './geo';
import {RED, Tag, YELLOW, useFonts} from './theme';

// A schematic animated map. props.beats = timed events (seconds):
//  {t, line: 'loc'|'road'|'indus'}           draw a line
//  {t, pin: 'KARGIL', side?: 'l'|'r'|'t'|'b'} pop a place pin with its name
//  {t, dots: [[lat,lon],...], every?: 0.08}  red positions spring in one after another
//  {t, arrow: [from, to], color?}            animated arrow (place names or [lat,lon])
//  {t, ring: place, r?}                      pulsing red ring (e.g. range of guns)
//  {t, tag: 'TEXT', out?}                    yellow tag top-left
//  {t, big: 'TEXT', sub?, out?}              big Anton headline at the top
//  {t, jets: [[lat,lon],...], dur?}          three jet icons fly along a path
//  {t, glow: 'loc'}                          the line pulses bright
//  {t, end: 'loc'}                           marks where the line stops, with a '?' beyond
// props.cam = [{t, at: place|[lat,lon], z}] camera keyframes (eased).
type Beat = any;

const ease = Easing.bezier(0.45, 0, 0.2, 1);
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

const camAt = (cam: any[], t: number) => {
  if (!cam || !cam.length) return {x: 960, y: 540, z: 1};
  const pts = cam.map((c) => ({t: c.t, p: at(c.at), z: c.z || 1}));
  if (t <= pts[0].t) return {x: pts[0].p[0], y: pts[0].p[1], z: pts[0].z};
  for (let i = 1; i < pts.length; i++) {
    if (t <= pts[i].t) {
      const k = ease((t - pts[i - 1].t) / Math.max(0.01, pts[i].t - pts[i - 1].t));
      return {x: lerp(pts[i - 1].p[0], pts[i].p[0], k), y: lerp(pts[i - 1].p[1], pts[i].p[1], k), z: lerp(pts[i - 1].z, pts[i].z, k)};
    }
  }
  const l = pts[pts.length - 1];
  return {x: l.p[0], y: l.p[1], z: l.z};
};

const STYLE: Record<string, {color: string; w: number; dash?: string}> = {
  loc: {color: RED, w: 7, dash: '22 14'},
  road: {color: YELLOW, w: 8},
  indus: {color: '#5FB7E5', w: 6},
  curtain: {color: '#F2F2F2', w: 6, dash: '18 12'},
};
const BLOC: Record<string, string> = {N: '#2E5F96', W: '#8E2F2A', DE: '#2E5F96', '0': '#4A545E', E: '#2E5F96', C: '#8E2F2A'};

export const MapScene: React.FC<{seconds: number; beats: Beat[]; cam?: any[]; bg?: string; note?: string; map?: string}> = ({
  beats, cam, bg, note = 'SIMPLIFIED MAP', map,
}) => {
  const REG = setRegion(map);
  const LINES: Record<string, {pts: LL[]; color: string; w: number; dash?: string}> = Object.fromEntries(
    Object.entries(REG.lines).map(([k, pts]) => [k, {pts, ...(STYLE[k] || {color: RED, w: 7, dash: '22 14'})}]));
  useFonts();
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const c = camAt(cam || [], t);
  const z = c.z * (1 + 0.012 * t); // a slow drift so the map never sits still
  const since = (b: Beat) => t - b.t;
  const on = (b: Beat) => t >= b.t && (b.out === undefined || t < b.out);
  const pop = (b: Beat, d = 0) => spring({frame: f - Math.round((b.t + d) * fps), fps, config: {damping: 11, stiffness: 160}});
  const world = `translate(960px,540px) scale(${z}) translate(${-c.x}px,${-c.y}px)`;
  const inv = 1 / z; // keep pins/labels the same size on screen at any zoom

  const lineEl = (key: string, b: Beat, i: number) => {
    const L = LINES[key];
    const len = pathLen(L.pts);
    const k = interpolate(since(b), [0, b.dur || 1.6], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease});
    const glow = beats.some((g) => g.glow === key && t >= g.t) ? 0.6 + 0.4 * Math.sin(t * 6) : 0;
    return (
      <g key={'l' + i}>
        {glow > 0 && <path d={pathD(L.pts)} stroke={L.color} strokeWidth={(L.w + 18) * inv} fill="none" opacity={0.35 * glow}
          strokeLinecap="round" strokeLinejoin="round" />}
        <mask id={`m${i}`}>
          <path d={pathD(L.pts)} stroke="white" strokeWidth={(L.w + 4) * inv} fill="none" strokeDasharray={len}
            strokeDashoffset={len * (1 - k)} strokeLinecap="round" strokeLinejoin="round" />
        </mask>
        <path d={pathD(L.pts)} stroke="#000" strokeWidth={(L.w + 5) * inv} fill="none" opacity={0.45} mask={`url(#m${i})`}
          strokeLinecap="round" strokeLinejoin="round" />
        <path d={pathD(L.pts)} stroke={L.color} strokeWidth={L.w * inv} fill="none" mask={`url(#m${i})`}
          strokeDasharray={L.dash ? L.dash.split(' ').map((x) => +x * inv).join(' ') : undefined} strokeLinecap="round"
          strokeLinejoin="round" />
      </g>
    );
  };

  return (
    <AbsoluteFill style={{background: '#16202B', overflow: 'hidden'}}>
      {bg ? (
        <Img src={staticFile(bg)} style={{position: 'absolute', inset: -60, width: 2040, height: 1200, objectFit: 'cover',
          filter: 'blur(6px) saturate(0.55) brightness(0.55)', transform: `scale(${1.05 + 0.02 * t})`}} />
      ) : (
        <svg width={1920} height={1080} style={{position: 'absolute', transform: `scale(${1.04 + 0.03 * t})`}}>
          {/* war-room terrain: soft relief noise in slate blues */}
          <filter id="relief">
            <feTurbulence type="fractalNoise" baseFrequency="0.0045" numOctaves={5} seed={7} />
            <feColorMatrix type="matrix" values="0 0 0 0 0.20  0 0 0 0 0.29  0 0 0 0 0.38  0 0 0 1.6 -0.55" />
          </filter>
          <rect width={1920} height={1080} fill="#16202B" />
          <rect width={1920} height={1080} filter="url(#relief)" opacity={0.85} />
        </svg>
      )}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(10,20,30,0.15), rgba(5,10,16,0.75))'}} />
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        <g style={{transform: world}}>
          {/* faint grid of meridians/parallels */}
          {REG.countries && (
            <g>
              {REG.split && <clipPath id="split"><path d={pathD(REG.split, true)} /></clipPath>}
              {REG.countries.map((cn, i) => {
                const hlOn = (b: Beat) => b.hl && t >= b.t && (b.out === undefined || t < b.out);
                const hl = beats.find((b) => hlOn(b) && [].concat(b.hl).includes(cn.n));
                const hlE = cn.b === 'DE' && beats.find((b) => hlOn(b) && [].concat(b.hl).includes('East Germany'));
                const d = cn.r.map((r) => pathD(r, true)).join(' ');
                const k = hl ? 0.55 + 0.45 * Math.sin((t - hl.t) * 5) : 0;
                return (
                  <g key={'c' + i}>
                    <path d={d} fill={BLOC[cn.b] || BLOC['0']} stroke="#0B1118" strokeWidth={2 * inv} strokeLinejoin="round" />
                    {cn.b === 'DE' && REG.split && <path d={d} fill={BLOC.W} clipPath="url(#split)" />}
                    {hl && <path d={d} fill={hl.color || YELLOW} opacity={0.45 * k} stroke={hl.color || YELLOW} strokeWidth={4 * inv} />}
                    {hlE && REG.split && <path d={d} clipPath="url(#split)" fill={hlE.color || YELLOW}
                      opacity={0.45 * (0.55 + 0.45 * Math.sin((t - hlE.t) * 5))} />}
                  </g>
                );
              })}
            </g>
          )}
          {(() => { const [x0, x1, y0, y1, st] = REG.grid; const ls = [];
            for (let lon = x0; lon <= x1 + 1e-6; lon += st) ls.push(<path key={'g' + lon} d={pathD([[y0, lon], [y1, lon]])} stroke="rgba(255,255,255,0.07)" strokeWidth={1.5 * inv} />);
            for (let lat = y0; lat <= y1 + 1e-6; lat += st) ls.push(<path key={'h' + lat} d={pathD([[lat, x0 - st], [lat, x1 + st]])} stroke="rgba(255,255,255,0.07)" strokeWidth={1.5 * inv} />);
            return ls; })()}
          {/* which side is which, faint so the story stays on the beats */}
          {REG.sides.map(([txt, lat, lon]) => {
            const [x, y] = at([lat, lon]);
            return (
              <text key={txt} x={x} y={y} textAnchor="middle" fill="#fff" opacity={REG.countries ? 0.3 : 0.16} fontFamily="Anton"
                fontSize={56 * inv} letterSpacing={10 * inv}>{txt}</text>
            );
          })}
          {beats.map((b, i) => (b.line && t >= b.t ? lineEl(b.line, b, i) : null))}
          {beats.map((b, i) => {
            if (!b.end || t < b.t) return null;
            const [x, y] = at(PLACES.NJ9842);
            const k = pop(b);
            return (
              <g key={'e' + i} transform={`translate(${x},${y}) scale(${k * inv})`}>
                <circle r={16} fill={RED} stroke="#fff" strokeWidth={4} />
                <text x={34} y={-30} fill="#fff" fontFamily="Anton" fontSize={64} opacity={0.5 + 0.5 * Math.sin(t * 4)}>?</text>
                <path d="M 26 -10 L 120 -70" stroke="#fff" strokeWidth={5} strokeDasharray="4 12" opacity={0.7} />
              </g>
            );
          })}
          {beats.map((b, i) => {
            if (!b.ring || t < b.t) return null;
            const [x, y] = at(b.ring);
            const k = pop(b);
            const r = (b.r || 90) * k;
            return (
              <g key={'r' + i}>
                <circle cx={x} cy={y} r={r} fill="rgba(230,50,40,0.18)" stroke={RED} strokeWidth={4 * inv} strokeDasharray={`${12 * inv} ${8 * inv}`} />
                <circle cx={x} cy={y} r={r * (1 + ((t * 0.8) % 1) * 0.4)} fill="none" stroke={RED} strokeWidth={3 * inv}
                  opacity={1 - ((t * 0.8) % 1)} />
              </g>
            );
          })}
          {beats.map((b, i) => {
            if (!b.dots || t < b.t) return null;
            return b.dots.map((d: LL, j: number) => {
              const k = pop(b, j * (b.every ?? 0.07));
              if (k <= 0.01) return null;
              const [x, y] = at(d);
              return (
                <g key={`d${i}_${j}`} transform={`translate(${x},${y}) scale(${k * inv})`}>
                  <rect x={-11} y={-11} width={22} height={22} transform="rotate(45)" fill={RED} stroke="#fff" strokeWidth={3} />
                </g>
              );
            });
          })}
          {beats.map((b, i) => {
            if (!b.arrow || t < b.t) return null;
            const [a, c2] = [at(b.arrow[0]), at(b.arrow[1])];
            const k = interpolate(since(b), [0, 0.7], [0, 1], {extrapolateRight: 'clamp', easing: ease});
            const ex = lerp(a[0], c2[0], k);
            const ey = lerp(a[1], c2[1], k);
            const ang = Math.atan2(c2[1] - a[1], c2[0] - a[0]);
            const col = b.color || RED;
            const h = 26 * inv;
            return (
              <g key={'a' + i}>
                <path d={`M${a[0]},${a[1]} L${ex},${ey}`} stroke="#000" strokeWidth={14 * inv} opacity={0.4} strokeLinecap="round" />
                <path d={`M${a[0]},${a[1]} L${ex},${ey}`} stroke={col} strokeWidth={9 * inv} strokeLinecap="round" />
                <path d={`M${ex + Math.cos(ang) * h},${ey + Math.sin(ang) * h} L${ex + Math.cos(ang + 2.4) * h},${ey + Math.sin(ang + 2.4) * h}
                  L${ex + Math.cos(ang - 2.4) * h},${ey + Math.sin(ang - 2.4) * h} Z`} fill={col} />
              </g>
            );
          })}
          {beats.map((b, i) => {
            if (!b.jets || t < b.t) return null;
            const pts = b.jets.map((p: LL) => at(p));
            const k = Math.min(1, since(b) / (b.dur || 4));
            return [0, 1, 2].map((j) => {
              const kk = Math.max(0, k - j * 0.06);
              const seg = kk * (pts.length - 1);
              const s = Math.min(pts.length - 2, Math.floor(seg));
              const u = seg - s;
              const x = lerp(pts[s][0], pts[s + 1][0], u) + (j - 1) * 22 * inv;
              const y = lerp(pts[s][1], pts[s + 1][1], u) + Math.abs(j - 1) * 26 * inv;
              const ang = (Math.atan2(pts[s + 1][1] - pts[s][1], pts[s + 1][0] - pts[s][0]) * 180) / Math.PI;
              return (
                <g key={`j${i}_${j}`} transform={`translate(${x},${y}) rotate(${ang}) scale(${inv * 1.3})`}>
                  <path d="M 22 0 L -14 -16 L -8 0 L -14 16 Z M -14 -5 L -24 -10 L -22 0 L -24 10 L -14 5 Z" fill="#E8EEF2" stroke="#000" strokeWidth={2.5} />
                </g>
              );
            });
          })}
        </g>
      </svg>
      {/* pins live in screen space so their labels stay crisp and upright */}
      {beats.map((b, i) => {
        if (!b.pin || t < b.t) return null;
        const p = at(b.pin);
        const sx = 960 + (p[0] - c.x) * z;
        const sy = 540 + (p[1] - c.y) * z;
        const k = pop(b);
        const side = b.side || 'r';
        const off: any = {r: {left: 26, top: -26}, l: {right: 26, top: -26}, t: {left: -80, bottom: 26}, b: {left: -80, top: 26}}[side];
        return (
          <div key={'p' + i} style={{position: 'absolute', left: sx, top: sy, transform: `scale(${k})`}}>
            <div style={{position: 'absolute', left: -13, top: -13, width: 26, height: 26, borderRadius: 13, background: '#fff',
              border: `6px solid ${b.red ? RED : '#111'}`, boxSizing: 'border-box'}} />
            <div style={{position: 'absolute', left: -13, top: -13, width: 26, height: 26, borderRadius: 13,
              border: '3px solid #fff', transform: `scale(${1 + ((t - b.t) % 1.2) * 1.6})`, opacity: 1 - ((t - b.t) % 1.2) / 1.2}} />
            <div style={{position: 'absolute', ...off, fontFamily: 'Montserrat', fontWeight: 800, fontSize: 34, color: '#fff',
              whiteSpace: 'nowrap', textShadow: '0 0 6px #000, 3px 3px 0 #000', letterSpacing: 1}}>{b.label || b.pin}</div>
          </div>
        );
      })}
      {beats.map((b, i) => {
        if (!b.tag || !on(b)) return null;
        const k = pop(b);
        return (
          <div key={'t' + i} style={{position: 'absolute', left: 70, top: 110 + (b.row || 0) * 88,
            transform: `translateX(${(1 - k) * -500}px)`}}><Tag text={b.tag} size={50} bg={b.red ? RED : undefined}
            color={b.red ? '#fff' : undefined} /></div>
        );
      })}
      {beats.map((b, i) => {
        if (!b.big || !on(b)) return null;
        const k = pop(b);
        return (
          <div key={'b' + i} style={{position: 'absolute', left: 0, right: 0, top: 70, textAlign: 'center',
            transform: `scale(${0.6 + 0.4 * k})`, opacity: Math.min(1, k * 2)}}>
            <div style={{fontFamily: 'Anton', fontSize: 120, color: YELLOW, lineHeight: 1, WebkitTextStroke: '3px #000',
              textShadow: '6px 6px 0 #000'}}>{b.big}</div>
            {b.sub && <div style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: 40, color: '#fff', marginTop: 10,
              textShadow: '3px 3px 0 #000', textTransform: 'uppercase'}}>{b.sub}</div>}
          </div>
        );
      })}
      <div style={{position: 'absolute', right: 40, bottom: 34, fontFamily: 'Montserrat', fontWeight: 800, fontSize: 20,
        color: 'rgba(255,255,255,0.55)', letterSpacing: 2}}>{note}</div>
    </AbsoluteFill>
  );
};
