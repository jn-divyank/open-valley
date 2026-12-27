// Pure world data: terrain heights, paths, placement, walkable ground and colliders.
import { rng, noise2, fbm, ridged, clamp, mix, sstep } from './noise.js';
export const HALF = 400, N = 401, CELL = 2;
export const C = { x: 0, z: -40 };                 // lake centre
export const LODGE = { x: 0, z: 170, g: 24, y: 24.55 }; // ground / floor height
export const ISLE = { x: -30, z: -66 };
export const TREEHILL = { x: 152, z: 66 };
export const VILLAGE = { x: 52, z: -172 };
export const FALL_A = -0.22;                        // direction of the waterfall from the lake centre
export const SUNSET_A = Math.atan2(-0.8, -0.6);
const adiff = (a, b) => { let d = a - b; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; };
export const lakeR = (t) => 84 + 9 * Math.sin(2 * t + 0.6) + 5 * Math.sin(3 * t - 1.1) + 3 * Math.sin(5 * t + 2);
export const shoreE = (x, z) => { const dx = x - C.x, dz = z - C.z; return Math.hypot(dx, dz) - lakeR(Math.atan2(dz, dx)); };
export const PLATEAU = 31;

export function baseH(x, z) {
  const dx = x - C.x, dz = z - C.z, r = Math.hypot(dx, dz), t = Math.atan2(dz, dx), e = r - lakeR(t);
  let h;
  if (e < 0) h = e * 0.05 - 5 * sstep(-2, -34, e);
  else {
    h = Math.min(e, 14) * 0.075 + Math.max(e - 14, 0) * 0.05;
    h += fbm(x * 0.011 + 3, z * 0.011 - 7, 4) * 7 * sstep(8, 80, e);
    const far = sstep(150, 340, e); if (far > 0) h += far * 46 * (0.75 + fbm(x * 0.006, z * 0.006 + 40, 4) * 1.3);
    const m = sstep(230, 1000, e);
    if (m > 0) { const gap = 1 - 0.86 * Math.exp(-((adiff(t, SUNSET_A) / 0.34) ** 2)); h += m * gap * (120 + 640 * ridged(x * 0.00135 + 1.7, z * 0.00135 + 4.2, 6)); }
    // cliff and plateau that carry the waterfall
    const a = adiff(t, FALL_A), am = sstep(0.62, 0.36, Math.abs(a) + 0.03 * noise2(x * 0.05, z * 0.05));
    if (am > 0) {
      const top = PLATEAU + fbm(x * 0.03, z * 0.03, 3) * 2.5;
      let p = sstep(2, 11, e + noise2(x * 0.09, z * 0.09) * 1.6 * sstep(0.03, 0.12, Math.abs(a))) * (1 - 0.55 * sstep(70, 180, e));
      h = Math.max(h, mix(h, top, am * p));
      const lat = Math.abs(r * Math.sin(a)); if (e < 66) h -= 1.5 * sstep(6.5, 3.5, lat) * sstep(8.5, 11, e) * sstep(66, 56, e);
    }
    h += 15 * Math.exp(-((x / 78) ** 2 + ((z - 186) / 56) ** 2));
    h += 15 * Math.exp(-(((x - TREEHILL.x) / 34) ** 2 + ((z - TREEHILL.z) / 34) ** 2));
  }
  const di = Math.hypot(x - ISLE.x, z - ISLE.z) + noise2(x * 0.08, z * 0.08) * 2;
  h = mix(h, 2.1 + noise2(x * 0.1, z * 0.1) * 0.3, sstep(24, 11, di));
  const lx = Math.max(Math.abs(x - LODGE.x) - 9, 0), lz = Math.max(Math.abs(z - LODGE.z + 1) - 8, 0);
  return mix(h, LODGE.g, sstep(22, 4, Math.hypot(lx, lz)));
}

const RAW_PATHS = [
  [[0, 161], [1, 148], [15, 122], [5, 94], [-7, 70], [0, 52], [0, 36]],
  [[5, 94], [-38, 87], [-82, 68], [-114, 32], [-124, -8], [-110, -42], [-119, -82], [-113, -126], [-78, -156], [-30, -166], [18, -164], [52, -172], [92, -164], [140, -152], [180, -118], [192, -70], [176, -24], [164, 22], [152, 58], [112, 84], [60, 94], [5, 94]],
  [[176, -24], [146, -33], [120, -39], [103, -42]],
  [[-110, -42], [-100, -48], [-91, -50]],
  [[-114, 32], [-150, 52], [-190, 40], [-214, 4], [-196, -40], [-156, -60], [-119, -82]],
  [[52, -172], [56, -205], [44, -240], [66, -282], [48, -322]],
];
function catmull(pts, step) {
  const out = [], g = (i) => pts[clamp(i, 0, pts.length - 1)];
  for (let i = 0; i < pts.length - 1; i++) {
    const [a, b, c, d] = [g(i - 1), g(i), g(i + 1), g(i + 2)], n = Math.max(1, Math.round(Math.hypot(c[0] - b[0], c[1] - b[1]) / step));
    for (let k = 0; k < n; k++) { const t = k / n, f = (j) => 0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t * t * t); out.push([f(0), f(1)]); }
  }
  out.push(pts[pts.length - 1].slice()); return out;
}
export const PATHS = RAW_PATHS.map((p) => catmull(p, 2));

export const H = new Float32Array(N * N);
const PD = new Float32Array(N * N).fill(99);
export function buildHeights() {
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) H[j * N + i] = baseH(i * CELL - HALF, j * CELL - HALF);
  const PH = new Float32Array(N * N), W = 9;
  for (const p of PATHS) {
    let h = p.map(([x, z]) => baseH(x, z));
    for (let k = 0; k < 90; k++) { const q = h.slice(); for (let i = 1; i < h.length - 1; i++) h[i] = (q[i - 1] + q[i] * 2 + q[i + 1]) / 4; }
    if (p === PATHS[0]) p.forEach(([, z], i) => { h[i] = Math.max(h[i], 24.0 - Math.max(0, 159.2 - z) * 0.41); }); // meet the foot of the deck stairs
    p.h = h;
    p.forEach(([x, z], i) => {
      const a = Math.floor((x - W + HALF) / CELL), b = Math.ceil((x + W + HALF) / CELL), c = Math.floor((z - W + HALF) / CELL), d = Math.ceil((z + W + HALF) / CELL);
      for (let v = Math.max(0, c); v <= Math.min(N - 1, d); v++) for (let u = Math.max(0, a); u <= Math.min(N - 1, b); u++) {
        const dd = Math.hypot(u * CELL - HALF - x, v * CELL - HALF - z), k = v * N + u;
        if (dd < PD[k]) { PD[k] = dd; PH[k] = Math.max(h[i], 0.45); }
      }
    });
  }
  for (let k = 0; k < N * N; k++) if (PD[k] < W) H[k] = mix(H[k], PH[k], sstep(W, 2.4, PD[k]));
}
export function terrainH(x, z) { // matches the finest terrain triangles exactly
  const u = clamp((x + HALF) / CELL, 0, N - 1.001), v = clamp((z + HALF) / CELL, 0, N - 1.001), i = u | 0, j = v | 0, fx = u - i, fz = v - j, k = j * N + i;
  const a = H[k], b = H[k + 1], c = H[k + N], d = H[k + N + 1];
  return fx + fz <= 1 ? a + (b - a) * fx + (c - a) * fz : d + (c - d) * (1 - fx) + (b - d) * (1 - fz);
}
export function pathD(x, z) { const i = clamp(Math.round((x + HALF) / CELL), 0, N - 1), j = clamp(Math.round((z + HALF) / CELL), 0, N - 1); return PD[j * N + i]; }
export function slopeAt(x, z) { return Math.hypot(terrainH(x + 1.5, z) - terrainH(x - 1.5, z), terrainH(x, z + 1.5) - terrainH(x, z - 1.5)) / 3; }

// ---------- colliders and platforms ----------
const circles = new Map(), obbs = [], plats = [];
const ck = (x, z) => ((Math.floor(x / 12) + 500) * 1000 + Math.floor(z / 12) + 500);
export function addCircle(x, z, r) { const k = ck(x, z); if (!circles.has(k)) circles.set(k, []); circles.get(k).push([x, z, r]); }
export function addBox(x, z, hx, hz, ry = 0, y0 = -99, y1 = 99) { obbs.push({ x, z, hx, hz, c: Math.cos(ry), s: Math.sin(ry), y0, y1 }); }
export function addPlatform(x, z, hx, hz, ry, y) { plats.push({ x, z, hx, hz, c: Math.cos(ry), s: Math.sin(ry), y: typeof y === 'function' ? y : () => y }); }
const local = (o, x, z) => { const dx = x - o.x, dz = z - o.z; return [dx * o.c - dz * o.s, dx * o.s + dz * o.c]; };
export function groundAt(x, z, curY = 1e9) {
  let best = terrainH(x, z), plat = false;
  for (const p of plats) { const [lx, lz] = local(p, x, z); if (Math.abs(lx) <= p.hx && Math.abs(lz) <= p.hz) { const y = p.y(lx, lz); if (y > best && y <= curY + 0.75) { best = y; plat = true; } } }
  return { y: best, plat };
}
export function collide(pos, y, rad = 0.28) { // pushes pos {x,z} out of solid things
  for (let it = 0; it < 2; it++) {
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) {
      const l = circles.get(ck(pos.x + a * 12, pos.z + b * 12)); if (!l) continue;
      for (const [x, z, r] of l) { const dx = pos.x - x, dz = pos.z - z, d = Math.hypot(dx, dz), m = r + rad; if (d < m && d > 1e-4) { pos.x = x + dx / d * m; pos.z = z + dz / d * m; } }
    }
    for (const o of obbs) {
      if (y > o.y1 || y < o.y0) continue;
      const [lx, lz] = local(o, pos.x, pos.z), ex = o.hx + rad, ez = o.hz + rad;
      if (Math.abs(lx) < ex && Math.abs(lz) < ez) {
        const px = ex - Math.abs(lx), pz = ez - Math.abs(lz); let nx = lx, nz = lz;
        if (px < pz) nx = Math.sign(lx || 1) * ex; else nz = Math.sign(lz || 1) * ez;
        pos.x = o.x + nx * o.c + nz * o.s; pos.z = o.z - nx * o.s + nz * o.c;
      }
    }
  }
}
export const BOUND = 378;
export function walkable(x, z, curY) { if (Math.hypot(x, z) > BOUND) return false; const g = groundAt(x, z, curY); return g.y > -0.6; }

// ---------- placement ----------
export const inVillage = (x, z) => Math.hypot((x - VILLAGE.x) / 62, (z - VILLAGE.z) / 40) < 1;
export function forestD(x, z) {
  const e = shoreE(x, z); if (e < 9) return 0;
  let d = sstep(-88, -128, x) * sstep(-130, -95, z) * sstep(150, 105, z);
  d = Math.max(d, sstep(118, 190, e) * 0.85);
  d *= 0.35 + 0.65 * sstep(-0.12, 0.2, fbm(x * 0.018 + 9, z * 0.018, 3));
  const view = sstep(118, 78, Math.abs(x - 6)) * sstep(20, 40, z) * sstep(215, 175, z); // open meadow below the lodge
  return d * (1 - view);
}
export function place() {
  const r = rng(77), T = { pine: [], cherry: [], oak: [], bush: [], rock: [] };
  const lodgeD = (x, z) => Math.hypot(Math.max(Math.abs(x - LODGE.x) - 8, 0), Math.max(Math.abs(z - LODGE.z + 2) - 9, 0));
  const ok = (x, z, pd, s = 0.85) => Math.abs(x) < 392 && Math.abs(z) < 392 && pathD(x, z) > pd && slopeAt(x, z) < s && lodgeD(x, z) > 7;
  const put = (k, x, z, s, tint, cr) => { T[k].push({ x, y: terrainH(x, z) - 0.12, z, s, rot: r() * 6.28, tint }); if (cr) addCircle(x, z, cr); };
  for (let z = -396; z < 396; z += 7.4) for (let x = -396; x < 396; x += 7.4) {
    const px = x + r() * 6.6, pz = z + r() * 6.6, f = forestD(px, pz), q = r();
    if (q < f * 0.78 && ok(px, pz, 4) && !inVillage(px, pz)) put('pine', px, pz, 0.75 + r() * 0.75, r(), 0.4);
  }
  // framing pines beside the lodge
  for (const [x, z] of [[-19, 168], [-24, 176], [-17, 184], [20, 172], [25, 180], [17, 187], [-29, 164], [30, 167], [-10, 190], [8, 192], [-34, 178], [36, 184]]) put('pine', x, z, 1 + r() * 0.5, r(), 0.4);
  const ring = (k, cx, cz, n, r0, r1, s0, s1, pd, cr) => { for (let i = 0, t = 0; i < n && t < n * 12; t++) { const a = r() * 6.28, d = r0 + (r1 - r0) * Math.sqrt(r()), x = cx + Math.cos(a) * d, z = cz + Math.sin(a) * d; if (shoreE(x, z) < 1.5 && Math.hypot(x - ISLE.x, z - ISLE.z) > 13) continue; if (!ok(x, z, pd)) continue; if (T[k].some((o) => Math.hypot(o.x - x, o.z - z) < 4.6)) continue; put(k, x, z, s0 + r() * (s1 - s0), r(), cr); i++; } };
  ring('cherry', ISLE.x, ISLE.z, 7, 5.5, 12, 0.85, 1.15, 0, 0.35);
  ring('cherry', 44, 52, 13, 0, 28, 0.85, 1.3, 3, 0.35);
  ring('cherry', -98, -52, 9, 0, 22, 0.8, 1.25, 2.6, 0.35);
  ring('cherry', VILLAGE.x, VILLAGE.z + 16, 7, 14, 42, 0.8, 1.1, 3.4, 0.35);
  ring('cherry', -14, 74, 5, 6, 26, 0.8, 1.2, 3.2, 0.35);
  ring('oak', 85, 60, 10, 10, 52, 0.8, 1.4, 3.5, 0.4);
  ring('oak', -55, 110, 9, 8, 42, 0.8, 1.4, 3.5, 0.4);
  ring('oak', 5, -200, 9, 30, 90, 0.8, 1.3, 3.5, 0.4);
  ring('oak', 190, -40, 9, 14, 60, 0.8, 1.3, 3.5, 0.4);
  ring('oak', -60, -190, 10, 0, 50, 0.8, 1.3, 3.5, 0.4);
  put('oak', TREEHILL.x + 3, TREEHILL.z + 7, 2.7, 0.2, 1.3);
  for (let i = 0; i < 1500 && T.bush.length < 230; i++) { const x = (r() - 0.5) * 620, z = (r() - 0.5) * 620; if (shoreE(x, z) < 3 || !ok(x, z, 2.6) || inVillage(x, z)) continue; if (r() > 0.25 + forestD(x, z)) continue; put('bush', x, z, 0.6 + r() * 0.9, r(), 0); }
  for (const s of [-1, 1]) for (let i = 0; i < 5; i++) put('bush', s * (8.6 + r()), 161 + i * 3.1, 0.6 + r() * 0.4, r(), 0);
  const rock = (x, z, s, sq = 0.7) => { T.rock.push({ x, y: terrainH(x, z) - s * 0.25, z, s, rot: r() * 6.28, tint: sq }); if (s > 0.7) addCircle(x, z, s * 0.8); };
  for (let i = 0; i < 700 && T.rock.length < 95; i++) { const a = r() * 6.28, e = -3 + r() * 6, R = lakeR(a) + e, x = C.x + Math.cos(a) * R, z = C.z + Math.sin(a) * R; if (Math.hypot(x, z - 34) < 7 || Math.hypot(x + 91, z + 50) < 6 || pathD(x, z) < 3) continue; rock(x, z, 0.35 + r() * r() * 1.8); }
  for (let i = 0; i < 46; i++) { const s = r() < 0.5 ? -1 : 1, a = FALL_A + s * (0.05 + r() * 0.42), e = 0.5 + r() * 11, R = lakeR(a) + e, x = C.x + Math.cos(a) * R, z = C.z + Math.sin(a) * R; rock(x, z, 1.6 + r() * 2.6, 0.95); }
  for (let i = 0; i < 400 && T.rock.length < 200; i++) { const x = (r() - 0.5) * 660, z = (r() - 0.5) * 660; if (shoreE(x, z) < 12 || pathD(x, z) < 3 || lodgeD(x, z) < 8 || inVillage(x, z)) continue; rock(x, z, 0.4 + r() * r() * 2.4); }
  return T;
}
