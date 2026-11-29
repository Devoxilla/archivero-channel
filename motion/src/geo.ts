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

export const KPX = 600; // pixels per degree of latitude at zoom 1
const C: LL = [34.75, 76.2];
export const proj = ([lat, lon]: LL): [number, number] => [960 + (lon - C[1]) * 0.8229 * KPX, 540 - (lat - C[0]) * KPX];
export const pathD = (pts: LL[]) => pts.map((p, i) => `${i ? 'L' : 'M'}${proj(p)[0].toFixed(1)},${proj(p)[1].toFixed(1)}`).join(' ');
export const pathLen = (pts: LL[]) => {
  let n = 0;
  for (let i = 1; i < pts.length; i++) {
    const a = proj(pts[i - 1]);
    const b = proj(pts[i]);
    n += Math.hypot(b[0] - a[0], b[1] - a[1]);
  }
  return n;
};
export const at = (name: string | LL): [number, number] => proj(typeof name === 'string' ? PLACES[name] : name);
