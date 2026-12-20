// The pixel map is drawn looking down at 30°, so north-south is half as long as east-west.
// Tiles use web-map numbering in that squashed space; template.html has the same formula (flat()).
export const LAT0 = 34.05368, RAD = Math.PI / 180;
const Y0 = (1 - Math.asinh(Math.tan(LAT0 * RAD)) / Math.PI) / 2, SQ = 1 / (2 * Math.cos(LAT0 * RAD)) / 360;
export const tx = (lon, z) => ((lon + 180) / 360) * 2 ** z;
export const ty = (lat, z) => (Y0 - (lat - LAT0) * SQ) * 2 ** z;
export const lonOf = (x, z) => (x / 2 ** z) * 360 - 180;
export const latOf = (y, z) => LAT0 + (Y0 - y / 2 ** z) / SQ;
export const Z = 15; // drawn everywhere; 16 and 17 only around the places
const f = Math.floor;
export const R = { x0: f(tx(-118.66, 13)) * 4, x1: f(tx(-118.0, 13) + 1) * 4, y0: f(ty(34.27, 13)) * 4, y1: f(ty(33.70, 13) + 1) * 4 };
export const N = 3;
export const part = (i) => {
  const c = i % N, r = f(i / N), at = (a, b, k) => a + Math.round(((b - a) * k) / N);
  return { x0: at(R.x0, R.x1, c), x1: at(R.x0, R.x1, c + 1), y0: at(R.y0, R.y1, r), y1: at(R.y0, R.y1, r + 1) };
};
/** Tiles kept at zoom 16 around a place: three by three. */
export const around = (p) => ({ x0: f(tx(p.ln, 16)) - 1, y0: f(ty(p.la, 16)) - 1, n: 3 });
