// Composes full fir branch cards from the scanned twig sprites, and adds jobs card_firb0..2.
import fs from 'node:fs'; import { rng, mix } from '../src/noise.js';
const OUT = process.argv[2], r = rng(12), u8 = (a) => Buffer.from(a.buffer, a.byteOffset, a.byteLength);
const tw = [[0.19, 0.04, 0.42, 0.32, 0.305], [0.65, 0.035, 0.94, 0.37, 0.81], [0.31, 0.40, 0.645, 0.785, 0.4825], [0.64, 0.455, 0.96, 0.835, 0.79]]; // u0,v0,u1,v1,rootU (root at v1)
const jobs = JSON.parse(fs.readFileSync(OUT + '/jobs.json')).filter((j) => !/card_firb[012]/.test(j.out)), near = JSON.parse(fs.readFileSync(OUT + '/near.json'));
near.firCard = [];
[[2.6, 0.62, 21], [2.0, 0.55, 17], [1.3, 0.46, 13]].forEach(([L, W, n], k) => {
  const pos = [], uv = [], col = [], idx = [];
  const twig = (x, y, ang, len, z, sh) => { const c = tw[(r() * 4) | 0], h = c[3] - c[1], s = len / h, dx = Math.cos(ang), dy = Math.sin(ang), b = pos.length / 3; [[c[0], c[3]], [c[2], c[3]], [c[2], c[1]], [c[0], c[1]]].forEach(([u, v]) => { const a = (c[3] - v) * s, l = (u - c[4]) * s; pos.push(x + dx * a - dy * l, y + dy * a + dx * l, z); uv.push(u, v); col.push(sh * 0.98, sh, sh * 0.96); }); idx.push(b, b + 1, b + 2, b, b + 2, b + 3); };
  for (let i = 0; i < n; i++) { const t = (i + 0.6) / n, x = t * L * 0.9; for (const s of [-1, 1]) { const len = (W * mix(1.12, 0.36, Math.pow(t, 0.85))) * (0.85 + r() * 0.3), sh = mix(0.72, 1.12, t) * (0.88 + r() * 0.24); twig(x + (r() - 0.5) * 0.08, 0, s * (0.75 + r() * 0.3), len, r() * 0.2, sh); if (r() < 0.65) twig(x, s * len * 0.28, s * (0.3 + r() * 0.5), len * 0.72, 0.2 + r() * 0.2, sh * 1.06); } }
  twig(L * 0.82, 0, 0, L * 0.18 + 0.1, 0.45, 1.12);
  const sb = pos.length / 3; [[0, -0.022], [L * 0.86, -0.006], [L * 0.86, 0.006], [0, 0.022]].forEach(([x, y]) => { pos.push(x, y, 0.1); uv.push(0.06 + x * 0.02, 0.2 + y); col.push(0.55, 0.5, 0.45); }); idx.push(sb, sb + 1, sb + 2, sb, sb + 2, sb + 3);
  const N = pos.length / 3, name = 'card_firb' + k; for (const [e, a] of [['pos', new Float32Array(pos)], ['nor', new Float32Array(N * 3).map((_, i) => i % 3 === 2 ? 1 : 0)], ['uv', new Float32Array(uv)], ['col', new Float32Array(col)], ['idx', new Uint32Array(idx)]]) fs.writeFileSync(`${OUT}/jobs/${name}.${e}`, u8(a));
  const hw = W * 1.0; jobs.push({ out: name, parts: [{ name, diff: 'fir_tree_01/textures/fir_tree_01_twig_diff_1k.jpg', alpha: 'fir_tree_01/alpha_twig_alpha.jpg' }], w: 512, h: 512, c: [L / 2, 0, 0], dir: [0, 0, -1], up: [0, 1, 0], hw: L / 2, hh: hw, depth: 3 }); near.firCard.push({ ratio: hw / L });
});
fs.writeFileSync(OUT + '/jobs.json', JSON.stringify(jobs)); fs.writeFileSync(OUT + '/near.json', JSON.stringify(near));
