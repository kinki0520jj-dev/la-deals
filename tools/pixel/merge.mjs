// Build zooms 14..8 from zoom 15. Usage: node merge.mjs <dir with node_modules/sharp> <tiles>
import fs from "node:fs";
import { createRequire } from "node:module";
const [, , mod, out] = process.argv, sharp = createRequire(fs.realpathSync(mod) + "/package.json")("sharp");
const list = (z) => fs.readdirSync(`${out}/${z}`).flatMap((x) => fs.readdirSync(`${out}/${z}/${x}`).map((y) => [+x, parseInt(y)]));
for (let z = 14; z >= 8; z--) {
  const up = new Set(list(z + 1).map(([x, y]) => `${x >> 1}/${y >> 1}`));
  for (const k of up) {
    const [x, y] = k.split("/").map(Number), put = [];
    for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { const f = `${out}/${z + 1}/${2 * x + a}/${2 * y + b}.webp`; if (fs.existsSync(f)) put.push({ input: f, left: a * 512, top: b * 512 }); }
    const full = await sharp({ create: { width: 1024, height: 1024, channels: 3, background: "#f7f7f5" } }).composite(put).png().toBuffer();
    fs.mkdirSync(`${out}/${z}/${x}`, { recursive: true });
    await sharp(full).resize(512, 512, { kernel: "lanczos3" }).webp({ quality: 72, effort: 5 }).toFile(`${out}/${z}/${x}/${y}.webp`);
  }
  console.log("zoom", z, up.size);
}
