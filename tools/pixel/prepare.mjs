// Point tinyworlds' Los Angeles at one ninth of our area. Usage: node prepare.mjs <pipeline dir> <part>
import fs from "node:fs";
import { R, Z, part, lonOf, latOf } from "./grid.mjs";
const [dir, i] = [process.argv[2], +process.argv[3]], p = part(i), KX = 1 / 92.1, KY = 1 / 111.2;
// the map dissolves into paper inside its outer edge; inner edges are drawn past the cut so parts join
const grow = (edge) => (edge ? -2 : 1.2);
const box = { west: lonOf(p.x0, Z) - grow(p.x0 == R.x0) * KX, east: lonOf(p.x1, Z) + grow(p.x1 == R.x1) * KX, south: latOf(p.y1, Z) - grow(p.y1 == R.y1) * KY, north: latOf(p.y0, Z) + grow(p.y0 == R.y0) * KY };
const b = { west: box.west - 2.2 * KX, east: box.east + 2.2 * KX, south: box.south - 2.2 * KY, north: box.north + 2.2 * KY };
const file = dir + "/src/cities/tinylax.ts";
let s = fs.readFileSync(file, "utf8");
const sub = (a, c) => { if (s.split(a).length !== 2) throw new Error("not found once: " + a); s = s.replace(a, c); };
sub("const BBOX = { west: -118.53, south: 33.92, east: -118.15, north: 34.165 };", `const BBOX = ${JSON.stringify(b)};`);
sub('limits: { kind: "built-up", parks: ["Griffith Park"] }', 'limits: { kind: "geojson", file: "limits.json" }');
fs.writeFileSync(file, s);
const raw = dir + "/data/tinylax/raw";
fs.mkdirSync(raw, { recursive: true });
const { west: w, south: so, east: e, north: n } = box;
fs.writeFileSync(raw + "/limits.json", JSON.stringify({ type: "FeatureCollection", features: [{ type: "Feature", properties: { name: "map" }, geometry: { type: "Polygon", coordinates: [[[w, so], [e, so], [e, n], [w, n], [w, so]]] } }] }));
console.log("part", i, p, b);
