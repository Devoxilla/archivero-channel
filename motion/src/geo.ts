// Simplified geography for Kashmir/Ladakh maps (approximate lat/lon, for a schematic explainer map only).
export type LL = [number, number];

export const PLACES: Record<string, LL> = {
  SRINAGAR: [34.08, 74.8], SONAMARG: [34.3, 75.29], 'ZOJI LA': [34.28, 75.47], DRAS: [34.43, 75.76],
  KARGIL: [34.56, 76.13], BATALIK: [34.66, 76.36], LEH: [34.16, 77.58], SKARDU: [35.3, 75.63],
  SIACHEN: [35.42, 77.1], NJ9842: [35.0, 77.33], TOLOLING: [34.46, 75.79], 'TIGER HILL': [34.5, 75.73],
  MUSHKOH: [34.42, 75.6], 'POINT 5140': [34.47, 75.83],
};

// National Highway 1 (Srinagar - Kargil - Leh), simplified
export const NH1: LL[] = [[34.08, 74.8], [34.2, 75.0], [34.3, 75.29], [34.28, 75.47], [34.36, 75.62], [34.43, 75.76],
  [34.5, 75.95], [34.56, 76.13], [34.45, 76.3], [34.38, 76.42], [34.28, 76.78], [34.32, 76.88], [34.25, 77.1],
  [34.19, 77.33], [34.16, 77.58]];

// Line of Control, simplified (it ends at NJ9842; nothing was drawn beyond it)
export const LOC: LL[] = [[34.35, 74.2], [34.5, 74.55], [34.62, 74.85], [34.66, 75.2], [34.6, 75.45], [34.54, 75.72],
  [34.6, 75.95], [34.7, 76.12], [34.76, 76.36], [34.86, 76.6], [34.88, 76.85], [34.96, 77.1], [35.0, 77.33]];

// Indus river, simplified (Skardu down to Leh)
export const INDUS: LL[] = [[35.33, 75.3], [35.3, 75.63], [35.1, 75.95], [34.9, 76.15], [34.72, 76.3], [34.55, 76.55],
  [34.33, 76.85], [34.22, 77.2], [34.13, 77.5], [34.05, 77.75]];

// Regions: each episode's maps pick one with motion {map: 'europe'} (default 'kashmir').
import EUROPE from './europe.json';
import EUROPE1914 from './europe1914.json';
export type Region = {C: LL; kpx: number; places: Record<string, LL>; lines: Record<string, LL[]>; sides: [string, number, number][];
  grid: [number, number, number, number, number]; countries?: {n: string; b: string; r: LL[][]}[]; split?: LL[]};

// Iron Curtain (simplified): Baltic coast, inner-German border, Czechoslovak border, Austria-Hungary
export const CURTAIN: LL[] = [[54.05, 10.85], [53.4, 10.95], [52.6, 10.95], [51.6, 10.6], [50.9, 10.0], [50.4, 11.0],
  [50.3, 12.1], [49.6, 12.5], [48.8, 13.6], [48.75, 14.7], [48.6, 16.9], [47.7, 17.1], [46.9, 16.3]];
// the part of modern Germany east of the inner-German border = East Germany (for the 1983 colours)
const GDR: LL[] = [[55.5, 10.85], [54.05, 10.85], [53.4, 10.95], [52.6, 10.95], [51.6, 10.6], [50.9, 10.0], [50.4, 11.0],
  [50.3, 12.1], [50.0, 12.6], [50.4, 16.0], [55.5, 16.0]];


// Western Front 1914-1918 (simplified): Belgian coast to the Swiss border
export const WFRONT: LL[] = [[51.15, 2.72], [50.85, 2.9], [50.4, 2.8], [49.9, 2.75], [49.5, 3.0], [49.4, 3.5], [49.3, 4.6],
  [49.2, 5.4], [48.9, 6.2], [48.5, 6.9], [48.0, 7.0], [47.6, 7.2]];

export const REGIONS: Record<string, Region> = {
  kashmir: {C: [34.75, 76.2], kpx: 600, places: PLACES, lines: {loc: LOC, road: NH1, indus: INDUS},
    sides: [['PAKISTANI SIDE', 35.3, 75.55], ['INDIAN SIDE', 34.15, 76.55]], grid: [74, 78.5, 33.5, 36, 0.5]},
  europe: {C: [52, 18], kpx: 48, countries: EUROPE as any, split: GDR,
    places: {MOSCOW: [55.75, 37.62], MONS: [50.45, 3.95], BRUSSELS: [50.85, 4.35], LONDON: [51.5, -0.12],
      WASHINGTON: [38.9, -77.04], BONN: [50.73, 7.1], BERLIN: [52.52, 13.4], WARSAW: [52.23, 21.01],
      PRAGUE: [50.08, 14.43], BUDAPEST: [47.5, 19.04], MUTLANGEN: [48.82, 9.88], GENEVA: [46.2, 6.15],
      SERPUKHOV: [54.92, 37.41], HELSINKI: [60.17, 24.94], VYBORG: [60.71, 28.75], 'FINNISH BORDER': [60.6, 27.8],
      'EAST GERMANY': [52.4, 12.6], POLAND: [52.1, 19.4], 'WEST GERMANY': [50.6, 8.6], PARIS: [48.86, 2.35],
      ROME: [41.9, 12.5], KYIV: [50.45, 30.52], MINSK: [53.9, 27.57], OSLO: [59.91, 10.75], ANKARA: [39.93, 32.85],
      SICILY: [37.5, 14.2], 'UK BASES': [52.4, 0.5], NETHERLANDS: [52.2, 5.5], BELGIUM: [50.6, 4.6], ITALY: [42.5, 12.8],
      'WARSAW PACT': [53.0, 30.0], NATO: [48.5, 1.5]},
    lines: {curtain: CURTAIN}, sides: [['NATO', 47.0, 0.0], ['WARSAW PACT', 51.0, 31.0]], grid: [-20, 60, 35, 70, 5]},
  europe1914: {C: [48, 16], kpx: 48, countries: EUROPE1914 as any,
    places: {SARAJEVO: [43.86, 18.41], BELGRADE: [44.82, 20.46], VIENNA: [48.21, 16.37], BUDAPEST: [47.5, 19.04],
      BERLIN: [52.52, 13.4], POTSDAM: [52.39, 13.06], 'ST PETERSBURG': [59.94, 30.31], MOSCOW: [55.75, 37.62],
      PARIS: [48.86, 2.35], LONDON: [51.5, -0.12], BRUSSELS: [50.85, 4.35], 'LIÈGE': [50.63, 5.57], AACHEN: [50.78, 6.08],
      LUXEMBOURG: [49.61, 6.13], ROME: [41.9, 12.5], CONSTANTINOPLE: [41.01, 28.98], 'THE MARNE': [48.95, 3.3],
      KRONSTADT: [59.99, 29.77], 'ALSACE-LORRAINE': [48.6, 7.0], BOSNIA: [44.2, 17.8], SERBIA: [44.0, 20.9],
      WARSAW: [52.23, 21.01], VERSAILLES: [48.8, 2.12], BERGEN: [60.39, 5.32], DANUBE: [44.85, 20.6],
      'NORTH SEA': [55.5, 3.5], SWITZERLAND: [46.8, 8.2], BELGIUM: [50.6, 4.6], FRANCE: [47.0, 2.5], GERMANY: [51.3, 10.3],
      RUSSIA: [55.0, 33.0], 'AUSTRIA-HUNGARY': [47.6, 18.5], BRITAIN: [52.6, -1.5], ITALY: [42.5, 12.8]},
    lines: {front: WFRONT}, sides: [], grid: [-20, 60, 30, 70, 5]},
};
let R: Region = REGIONS.kashmir;
export const setRegion = (name?: string) => { R = REGIONS[name || 'kashmir'] || REGIONS.kashmir; return R; };
export const region = () => R;
export const proj = ([lat, lon]: LL): [number, number] =>
  [960 + (lon - R.C[1]) * Math.cos((R.C[0] * Math.PI) / 180) * R.kpx, 540 - (lat - R.C[0]) * R.kpx];
export const pathD = (pts: LL[], close = false) =>
  pts.map((p, i) => `${i ? 'L' : 'M'}${proj(p)[0].toFixed(1)},${proj(p)[1].toFixed(1)}`).join(' ') + (close ? ' Z' : '');
export const pathLen = (pts: LL[]) => {
  let n = 0;
  for (let i = 1; i < pts.length; i++) {
    const a = proj(pts[i - 1]);
    const b = proj(pts[i]);
    n += Math.hypot(b[0] - a[0], b[1] - a[1]);
  }
  return n;
};
export const at = (name: string | LL): [number, number] => proj(typeof name === 'string' ? R.places[name] : name);
