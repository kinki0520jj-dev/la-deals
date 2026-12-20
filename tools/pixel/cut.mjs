// Cut a drawn part into web-map tiles. Usage: node cut.mjs <pipeline dir> <part> <places.json> <out>
import fs from "node:fs";
import { createRequire } from "node:module";
import { Z, part, around, lonOf, latOf, LAT0, RAD } from "./grid.mjs";
const [, , dir, i, placesFile, out] = process.argv;
const sharp = createRequire(fs.realpathSync(dir) + "/package.json")("sharp");
const data = dir + "/out/tinylax", m = JSON.parse(fs.readFileSync(data + "/manifest.json")), p = part(+i), T = m.tileSize;
const M = RAD * 6371008.8, K = m.geo.k * Math.SQRT2, cos = Math.cos(m.geo.lat0 * RAD);
if (Math.abs(m.geo.betaDeg - 45) > 1e-9 || Math.abs(m.geo.lat0 - LAT0) > 1e-9) throw new Error("unexpected view");
const X = (lon) => (lon - m.geo.lon0) * M * cos * K - m.origin.x, Y = (lat) => (-(lat - m.geo.lat0) * M * K) / 2 - m.origin.y;
let made = 0, empty = 0;
async function tile(z, x, y) {
  const x0 = X(lonOf(x, z)), x1 = X(lonOf(x + 1, z)), y0 = Y(latOf(y, z)), y1 = Y(latOf(y + 1, z));
  const l = Math.max(0, Math.floor(Math.log2((x1 - x0) / 512))), s = 2 ** l;
  const L = Math.round(x0 / s), U = Math.round(y0 / s), W = Math.round(x1 / s) - L, H = Math.round(y1 / s) - U, put = [];
  for (let a = Math.floor(L / T); a <= Math.floor((L + W - 1) / T); a++)
    for (let b = Math.floor(U / T); b <= Math.floor((U + H - 1) / T); b++) {
      const f = `${data}/tiles/${l}/${a}_${b}.webp`;
      if (!fs.existsSync(f)) continue;
      const cl = Math.max(0, L - a * T), cu = Math.max(0, U - b * T), cr = Math.min(T, L + W - a * T), cb = Math.min(T, U + H - b * T);
      put.push({ input: await sharp(f).extract({ left: cl, top: cu, width: cr - cl, height: cb - cu }).png().toBuffer(), left: a * T + cl - L, top: b * T + cu - U });
    }
  if (!put.length) return empty++;
  const full = await sharp({ create: { width: W, height: H, channels: 4, background: "#f7f7f5" } }).composite(put).png().toBuffer();
  fs.mkdirSync(`${out}/${z}/${x}`, { recursive: true });
  await sharp(full).flatten({ background: "#f7f7f5" }).resize(512, 512, { fit: "fill", kernel: "lanczos3" }).webp({ quality: z > Z ? 72 : 60, effort: 5 }).toFile(`${out}/${z}/${x}/${y}.webp`);
  made++;
}
const jobs = [];
for (let x = p.x0; x < p.x1; x++) for (let y = p.y0; y < p.y1; y++) jobs.push([Z, x, y]);
const seen = new Set();
for (const q of JSON.parse(fs.readFileSync(placesFile, "utf8")).places) {
  const a = around(q);
  for (const z of [16, 17]) { const k = z - 16, n = a.n << k;
    for (let x = a.x0 << k; x < (a.x0 << k) + n; x++) for (let y = a.y0 << k; y < (a.y0 << k) + n; y++) {
      const X5 = x >> (z - Z), Y5 = y >> (z - Z), key = z + "/" + x + "/" + y;
      if (X5 >= p.x0 && X5 < p.x1 && Y5 >= p.y0 && Y5 < p.y1 && !seen.has(key)) { seen.add(key); jobs.push([z, x, y]); }
    } }
}
await Promise.all([0, 1, 2, 3].map(async () => { for (let j; (j = jobs.pop()); ) await tile(...j); }));
console.log("cut", made, "tiles,", empty, "empty");
