// Where the built things are. Shared by the offline build (geometry) and the runtime (collision, lights).
import { LODGE, PATHS, TREEHILL, terrainH, pathD, addBox, addPlatform, addCircle, shoreE, VILLAGE } from './world.js';
export const HX = 5.6, HZ = 4.2, DECK = { x: 6.8, z0: -9.4, z1: -4.2 }, WALL_H = 2.9;
// walls in lodge space: from, to, openings [a, b, y0, y1] measured along the wall
export const WALLS = [
  { a: [-HX, -HZ], b: [HX, -HZ], out: [0, -1], open: [[1.0, 3.4, 0.7, 2.3], [4.2, 7.0, 0, 2.4], [7.8, 10.2, 0.7, 2.3]] },
  { a: [HX, HZ], b: [-HX, HZ], out: [0, 1], open: [[1.4, 3.4, 0.95, 2.2]] },
  { a: [-HX, HZ], b: [-HX, -HZ], out: [-1, 0], open: [[2.4, 6.4, 0.6, 2.35]] },
  { a: [HX, -HZ], b: [HX, HZ], out: [1, 0], open: [] }];
export const FIRE = [4.85, 0.38, 0], HANG = [[-2.6, 2.75, 0], [1.5, 2.75, 0]];
export const FURN = [ // model, x, y, z, rotation, scale
  ['sofa_03', 0.35, 0, 0, 90, 0.95], ['throw_pillows_01', 0.42, 0.52, 0.72, 70, 0.8], ['ArmChair_01', 2.7, 0, -2.45, 40, 1], ['ArmChair_01', 2.7, 0, 2.45, 140, 1], ['chinese_tea_table', 2.35, 0, 0, 0, 1], ['jug_01', 2.2, 0.5, 0.18, 30, 0.8],
  ['wooden_bookshelf_worn', -2.5, 0, 3.82, 180, 1.05], ['vintage_grandfather_clock_01', -0.6, 0, 3.88, 180, 1], ['potted_plant_02', -4.75, 0, -3.35, 20, 1.15], ['round_wooden_table_01', -4.1, 0, 0.35, 0, 0.72], ['Lantern_01', -4.0, 0.72, 0.5, 40, 1.15], ['potted_plant_04', -4.4, 0.72, 0.1, 0, 1], ['Rockingchair_01', -3.4, -0.1, -1.6, -60, 1],
  ['wicker_basket_01', 4.7, 0, 1.65, 80, 1.3], ['brass_pot_01', 4.75, 1.42, 0.7, 0, 0.8], ['jug_01', 4.75, 1.42, -0.75, 200, 0.9], ['fancy_picture_frame_01', 4.5, 1.95, 0, -90, 1.5], ['standing_picture_frame_01', 4.72, 1.42, 0.1, 180, 1],
  ['Lantern_01', -2.6, 2.42, 0, 0, 1.5], ['Lantern_01', 1.5, 2.42, 0, 60, 1.5],
  ['Rockingchair_01', -3.6, -0.1, -5.35, 172, 1], ['Rockingchair_01', -5.2, -0.1, -5.3, 195, 1], ['wine_barrel_01', 5.9, 0, -5.0, 0, 0.95], ['Lantern_01', 5.9, 0.83, -5.0, 20, 1.3], ['painted_wooden_bench', 3.3, 0, -4.72, 180, 1.1], ['potted_plant_02', -1.95, 0, -4.8, 100, 1.0], ['potted_plant_04', 2.2, 0, -4.7, 0, 1.6], ['wooden_bucket_01', 4.95, 0, -4.7, 40, 1], ['wooden_lantern_01', 1.75, 0, -9.05, 20, 1.0], ['wooden_lantern_01', -1.75, 0, -9.05, -30, 1.0]];
export const PIER = { x: 0, z0: 39, z1: 14, w: 1.3, y: 0.72, hx: 3.6, hz: 2.4 };
export const BRIDGE = (() => { const a = [-91.5, -50.2], b = [-41.4, -62.7], dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz); return { a, b, L, x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, ry: -Math.atan2(dz, dx), w: 1.25, ya: 0.62, yb: 2.1, rise: 1.7 }; })();
export const bridgeY = (t) => BRIDGE.ya + (BRIDGE.yb - BRIDGE.ya) * t + BRIDGE.rise * 4 * t * (1 - t);
// x, z, rotation, width, depth, storeys height, shutter colour index
export const HOUSES = [[28, -184, 0.12, 8, 9, 4.6, 0], [38, -153, -0.1, 7, 8, 4.2, 1], [66, -154, 0.08, 8.5, 9, 4.8, 2], [74, -190, -0.15, 9, 10, 5, 0], [94, -182, 0.1, 7.5, 8, 4.4, 1], [89, -146, 0.22, 7, 8.5, 4.4, 0], [114, -174, -0.2, 8, 9, 4.6, 2], [119, -144, 0.3, 7.5, 8, 4.2, 1], [33, -211, 0.2, 7, 8, 4.2, 2], [69, -216, -0.1, 8, 9, 4.6, 1], [-4, -149, -0.2, 6.5, 7.5, 4, 0]];
export const CHAPEL = [8, -184, 0.05];
export const BENCHES = [[TREEHILL.x - 5.5, TREEHILL.z - 4, -2.18], [101.6, -45.6, -1.45], [-26, -74, 0.4]];
export const PITS = [[-13, 47]];
export const SIGNS = [[2.6, 151, 0.2, ['Lake  ↓', 'Hamlet  →']], [8.2, 92, 0.3, ['← Forest & Island', 'Oak Hill  →']], [-106, -45, 1.3, ['Blossom Island  →', '← Hamlet']], [172, -27, -1.2, ['Waterfall  ←', 'Oak Hill  →']], [47, -166, 0, ['North Trail  ↑', 'Waterfall  →']]];
export const LANTERNS = [], FENCES = [];
export function buildLayout() {
  const alongs = (p, d0, step, fn) => { let acc = d0, k = 0; for (let i = 1; i < p.length; i++) { const dx = p[i][0] - p[i - 1][0], dz = p[i][1] - p[i - 1][1], l = Math.hypot(dx, dz); acc -= l; if (acc <= 0) { fn(p[i][0], p[i][1], dx / l, dz / l, k++); acc = step; } } };
  const lan = (x, z, dx, dz, k) => { const s = k % 2 ? 1 : -1, X = x - dz * s * 2.1, Z = z + dx * s * 2.1; if (shoreE(X, Z) > 1 && Math.hypot(X - LODGE.x, Z - LODGE.z + 4) > 9) LANTERNS.push([X, terrainH(X, Z), Z, Math.atan2(dz * s, -dx * s) + Math.PI / 2]); };
  alongs(PATHS[0], 16, 15, lan); alongs(PATHS[1], 12, 24, lan); alongs(PATHS[4], 20, 26, lan); alongs(PATHS[2], 14, 20, lan); alongs(PATHS[5], 14, 28, lan);
  for (const [x, z] of [[-3.3, 12], [3.3, 12], [1.55, 36]]) LANTERNS.push([x, PIER.y, z, 0]);
  for (const t of [0.015, 0.985]) for (const s of [-1, 1]) { const x = BRIDGE.a[0] + (BRIDGE.b[0] - BRIDGE.a[0]) * t, z = BRIDGE.a[1] + (BRIDGE.b[1] - BRIDGE.a[1]) * t; LANTERNS.push([x + Math.sin(BRIDGE.ry) * s * 1.7, terrainH(x, z), z + Math.cos(BRIDGE.ry) * s * 1.7, 0]); }
  LANTERNS.push([ISLE_L[0], terrainH(...ISLE_L), ISLE_L[1], 0.5]);
  for (const s of [-1, 1]) { let run = []; const flush = () => { if (run.length > 3) FENCES.push(run); run = []; }; PATHS[0].forEach(([x, z], i, p) => { if (i % 1 || i < 6 || i > p.length - 14 || (s > 0 && i > 28 && i < 40) || (s < 0 && i > 27 && i < 41)) return flush(); const q = p[i + 1] || p[i], dx = q[0] - x, dz = q[1] - z, l = Math.hypot(dx, dz) || 1; run.push([x - dz / l * s * 3, z + dx / l * s * 3]); }); flush(); }
}
const ISLE_L = [-33, -60];
export function buildColliders() {
  const X = LODGE.x, Z = LODGE.z, y = LODGE.y, T = 0.16;
  addPlatform(X, Z, HX, HZ + 0.1, 0, y); addPlatform(X, Z + (DECK.z0 + DECK.z1) / 2, DECK.x, (DECK.z1 - DECK.z0) / 2, 0, y);
  addPlatform(X, Z + DECK.z0 - 0.6, 1.5, 0.62, 0, (lx, lz) => y - 0.55 * (0.62 - lz) / 1.24);
  for (const w of WALLS) { const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]), ux = (w.b[0] - w.a[0]) / L, uz = (w.b[1] - w.a[1]) / L; let s = 0; const doors = w.open.filter((o) => o[2] < 0.1); for (const o of [...doors, [L, L]]) { const m = (s + o[0]) / 2, h = (o[0] - s) / 2; if (h > 0.02) addBox(X + w.a[0] + ux * m, Z + w.a[1] + uz * m, ux ? h : T, uz ? h : T, 0); s = o[1]; } }
  const dy = [y - 1, y + 3]; addBox(X - DECK.x, Z - 6.8, 0.06, 2.6, 0, ...dy); addBox(X + DECK.x, Z - 6.8, 0.06, 2.6, 0, ...dy); for (const s of [-1, 1]) addBox(X + s * 4.15, Z + DECK.z0, 2.65, 0.06, 0, ...dy);
  addBox(X + 5.0, Z, 0.6, 1.15); // hearth
  for (const [m, x, , z, , s] of FURN) { const r = { sofa_03: 0, ArmChair_01: 0.42, round_wooden_table_01: 0.45, chinese_tea_table: 0.42, wine_barrel_01: 0.36, Rockingchair_01: 0.36, potted_plant_02: 0.28, vintage_grandfather_clock_01: 0.3 }[m]; if (r) addCircle(X + x, Z + z, r * s); }
  addBox(X + 0.35, Z, 0.42, 1.25); addBox(X - 2.5, Z + 3.85, 0.75, 0.3); addBox(X + 3.3, Z - 4.65, 0.6, 0.22);
  addPlatform(PIER.x, (PIER.z0 + PIER.z1) / 2, PIER.w, (PIER.z0 - PIER.z1) / 2, 0, PIER.y); addPlatform(PIER.x, PIER.z1 - PIER.hz + 0.1, PIER.hx, PIER.hz, 0, PIER.y);
  addPlatform(BRIDGE.x, BRIDGE.z, BRIDGE.L / 2, BRIDGE.w, BRIDGE.ry, (lx) => bridgeY(lx / BRIDGE.L + 0.5));
  for (const s of [-1, 1]) addBox(BRIDGE.x + Math.sin(BRIDGE.ry) * s * (BRIDGE.w + 0.05), BRIDGE.z + Math.cos(BRIDGE.ry) * s * (BRIDGE.w + 0.05), BRIDGE.L / 2, 0.05, BRIDGE.ry, 0.2, 6);
  for (const [x, z, r, w, d] of HOUSES) addBox(x, z, w / 2 + 0.1, d / 2 + 0.1, r);
  addBox(CHAPEL[0], CHAPEL[1] - 4, 3.1, 5.1, CHAPEL[2]); addBox(CHAPEL[0], CHAPEL[1] + 2.4, 1.8, 1.8, CHAPEL[2]);
  for (const [x, , z] of LANTERNS) addCircle(x, z, 0.1); for (const [x, z] of PITS) addCircle(x, z, 0.75); for (const [x, z, r] of BENCHES) addBox(x, z, 0.62, 0.25, r);
}
export { VILLAGE };
