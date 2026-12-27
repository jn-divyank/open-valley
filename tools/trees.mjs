// Turns multi-million-triangle CC0 trees into (a) image render jobs and (b) light near-camera meshes.
import fs from 'node:fs'; import * as THREE from 'three'; import { load, components, simplify, compact, tris, bbox } from './gl.mjs'; import { rng, sstep, mix, clamp } from '../src/noise.js';
const D = process.argv[2], OUT = process.argv[3]; fs.mkdirSync(OUT + '/jobs', { recursive: true });
const jobs = [], near = {}, V = (x, y, z) => new THREE.Vector3(x, y, z);
const u8 = (a) => Buffer.from(a.buffer, a.byteOffset, a.byteLength);
function part(name, m, diff, alpha, rgb) { // rgb: Float32 per vertex tint
  fs.writeFileSync(`${OUT}/jobs/${name}.pos`, u8(new Float32Array(m.pos))); fs.writeFileSync(`${OUT}/jobs/${name}.nor`, u8(new Float32Array(m.nor))); fs.writeFileSync(`${OUT}/jobs/${name}.uv`, u8(new Float32Array(m.uv))); fs.writeFileSync(`${OUT}/jobs/${name}.idx`, u8(new Uint32Array(m.idx))); fs.writeFileSync(`${OUT}/jobs/${name}.col`, u8(rgb)); return { name, diff, alpha };
}
const flat = (n, f) => { const c = new Float32Array(n * 3); for (let i = 0; i < n; i++) c.set(f(i), i * 3); return c; };
function crownAO(pos, cy0, cy1, R) { return (i) => { const x = pos[i * 3], y = pos[i * 3 + 1], z = pos[i * 3 + 2], t = clamp((y - cy0) / (cy1 - cy0), 0, 1), r = Math.hypot(x, z) / Math.max(R(t), 0.2); const a = mix(0.36, 1, sstep(0.25, 1, r)) * mix(0.72, 1.05, t); return [a, a, a]; }; }
const views = (name, parts, half, y0, y1, n = 8) => { for (let k = 0; k < n; k++) { const a = k / n * Math.PI * 2; jobs.push({ out: `${name}_${k}`, parts, w: 256, h: 512, c: [0, (y0 + y1) / 2, 0], dir: [-Math.sin(a), 0, -Math.cos(a)], up: [0, 1, 0], hw: half, hh: (y1 - y0) / 2, depth: 40 }); } };

// ---------- firs ----------
{ const f = load(D, 'fir_tree_01');
  for (const v of ['a', 'b']) {
    const get = (k) => f.find((p) => p.node.includes(`_${v}_`) && p.mat.includes(k)), bark = get('bark'), trunk = get('trunk'), twig = get('twig'), [, tb] = bbox(twig.pos), [ta] = bbox(twig.pos);
    const R = (t) => mix(3.0, 0.35, Math.pow(t, 0.9)), ao = (m) => flat(m.pos.length / 3, crownAO(m.pos, ta[1], tb[1], R)), T = (k) => `fir_tree_01/textures/fir_tree_01_${k}_diff_1k.jpg`;
    const pTr = part(`fir${v}_trunk`, trunk, T('trunk_' + v), null, flat(trunk.pos.length / 3, (i) => { const a = mix(1, 0.45, sstep(ta[1], ta[1] + 3, trunk.pos[i * 3 + 1])); return [a, a, a]; }));
    const pBk = part(`fir${v}_bark`, bark, T('bark'), null, ao(bark)), pTw = part(`fir${v}_twig`, twig, T('twig'), 'fir_tree_01/alpha_twig_alpha.jpg', ao(twig));
    const half = Math.max(tb[0], -ta[0], tb[2], -ta[2]) + 0.1, top = tb[1] + 0.1; views('imp_fir' + v, [pTr, pBk, pTw], half, 0, top);
    // primary branches -> cards
    const br = components(bark).map((ix) => { let r0 = 9, r1 = 0, a = 0, b = 0; for (const k of ix) { const r = Math.hypot(bark.pos[k * 3], bark.pos[k * 3 + 2]); if (r < r0) { r0 = r; a = k; } if (r > r1) { r1 = r; b = k; } } const P = (k) => V(bark.pos[k * 3], bark.pos[k * 3 + 1], bark.pos[k * 3 + 2]); const A = P(a), B = P(b); let M = V(0, 0, 0), n = 0; for (const k of ix) { const q = P(k), s = q.clone().sub(A).dot(B.clone().sub(A)) / B.distanceToSquared(A); if (s > 0.35 && s < 0.65) { M.add(q); n++; } } if (n) M.divideScalar(n); else M = A.clone().lerp(B, 0.5); return { A, B, M, r0, r1, L: A.distanceTo(B) }; }).filter((b) => b.r0 < 0.42 && b.L > 0.45);
    near['fir' + v] = { half, top, crown: [ta[1], tb[1]], branches: br.map((b) => [...b.A.toArray(), ...b.M.toArray(), ...b.B.toArray()].map((x) => +x.toFixed(3))) };
    console.log('fir', v, 'primary branches', br.length, 'half', half.toFixed(2), 'top', top.toFixed(2));
    if (v === 'a') { // render three typical branches plus the leader tip as card images
      const by = br.filter((b) => b.r0 < 0.25).sort((p, q) => q.L - p.L), pick = [by[2], by[(by.length * 0.35) | 0], by[(by.length * 0.7) | 0]];
      const cen = new Float32Array(twig.idx.length / 3 * 3); for (let i = 0; i < twig.idx.length; i += 3) for (let c = 0; c < 3; c++) cen[i + c] = (twig.pos[twig.idx[i] * 3 + c] + twig.pos[twig.idx[i + 1] * 3 + c] + twig.pos[twig.idx[i + 2] * 3 + c]) / 3;
      near.firCard = [];
      pick.forEach((b, k) => { const X = b.B.clone().sub(b.A).normalize(), Z = V(0, 1, 0).cross(X).normalize().negate(), Y = Z.clone().cross(X).normalize(); if (Y.y < 0) Y.negate(); const others = br.filter((o) => o !== b);
        const keep = [], q = V(0, 0, 0); let hw = 0, L = 0; const seg = (p, o) => { const d = o.B.clone().sub(o.A), t = clamp(p.clone().sub(o.A).dot(d) / d.lengthSq(), 0, 1); return p.distanceTo(o.A.clone().addScaledVector(d, t)); };
        for (let i = 0; i < cen.length; i += 3) { q.set(cen[i], cen[i + 1], cen[i + 2]).sub(b.A); const x = q.dot(X), y = q.dot(Y), z = q.dot(Z); if (x < 0.05 || x > b.L * 1.25 || Math.abs(y) > 0.4 || Math.abs(z) > b.L * 0.5) continue; q.add(b.A); const d0 = seg(q, b); let ok = true; for (const o of others) if (Math.abs(o.A.y - b.A.y) < 1.2 && seg(q, o) < d0) { ok = false; break; } if (!ok) continue; keep.push(twig.idx[i], twig.idx[i + 1], twig.idx[i + 2]); hw = Math.max(hw, Math.abs(z)); L = Math.max(L, x); }
        const m = compact(twig, keep), white = flat(m.pos.length / 3, () => [1, 1, 1]), nm = 'card_firb' + k, bk = compact(bark, components(bark).filter((ix) => { const P = V(bark.pos[ix[0] * 3], bark.pos[ix[0] * 3 + 1], bark.pos[ix[0] * 3 + 2]); return seg(P, b) < 0.06; }).flat());
        hw = Math.min(hw, 0.95) + 0.03; L += 0.05; const c = b.A.clone().addScaledVector(X, L / 2);
        jobs.push({ out: nm, parts: [part(nm, m, T('twig'), 'fir_tree_01/alpha_twig_alpha.jpg', white), part(nm + 'k', bk, T('bark'), null, flat(bk.pos.length / 3, () => [1, 1, 1]))], w: 512, h: 512, c: c.toArray(), dir: Y.clone().negate().toArray(), up: Z.toArray(), hw: L / 2, hh: hw, depth: 3 }); near.firCard.push({ L: L / b.L, W: hw / b.L }); console.log(' branch card', k, 'tris', keep.length / 3, 'L', L.toFixed(2), 'hw', hw.toFixed(2)); });
      jobs.push({ out: 'card_firb3', parts: [pTr, pBk, pTw], w: 512, h: 512, c: [0, tb[1] - 1.15, 0], dir: [0, 0, -1], up: [0, 1, 0], hw: 1.2, hh: 1.2, depth: 5 });
    }
    near['fir' + v].trunk = pack(simplify(trunk, 420, { sloppy: true }));
  }
}
function pack(m) { return { pos: [...m.pos].map((x) => +x.toFixed(3)), nor: [...m.nor].map((x) => +x.toFixed(2)), uv: [...m.uv].map((x) => +x.toFixed(4)), idx: [...m.idx] }; }

// ---------- broadleaf trees: real skeletons, leaves re-scattered at real-world size ----------
function kmeans(P, K, r) { const n = P.length / 3; let C = []; for (let k = 0; k < K; k++) { let best = 0, bd = -1; for (let t = 0; t < 24; t++) { const i = (r() * n) | 0; let d = 1e9; for (const c of C) d = Math.min(d, (P[i * 3] - c[0]) ** 2 + (P[i * 3 + 1] - c[1]) ** 2 + (P[i * 3 + 2] - c[2]) ** 2); if (d > bd) { bd = d; best = i; } } C.push([P[best * 3], P[best * 3 + 1], P[best * 3 + 2]]); }
  const as = new Int32Array(n); for (let it = 0; it < 7; it++) { const S = C.map(() => [0, 0, 0, 0]); for (let i = 0; i < n; i++) { let b = 0, bd = 1e9; for (let k = 0; k < K; k++) { const d = (P[i * 3] - C[k][0]) ** 2 + (P[i * 3 + 1] - C[k][1]) ** 2 + (P[i * 3 + 2] - C[k][2]) ** 2; if (d < bd) { bd = d; b = k; } } as[i] = b; const s = S[b]; s[0] += P[i * 3]; s[1] += P[i * 3 + 1]; s[2] += P[i * 3 + 2]; s[3]++; } C = C.map((c, k) => S[k][3] ? [S[k][0] / S[k][3], S[k][1] / S[k][3], S[k][2] / S[k][3]] : c); }
  const rad = C.map(() => []); for (let i = 0; i < n; i++) { const c = C[as[i]]; rad[as[i]].push(Math.hypot(P[i * 3] - c[0], P[i * 3 + 1] - c[1], P[i * 3 + 2] - c[2])); } return C.map((c, k) => { const l = rad[k].sort((a, b) => a - b); return { c, n: l.length, r: l[(l.length * 0.92) | 0] || 0 }; }).filter((c) => c.n > 8); }
function broadleaf(key, src, scale, K, spawn, size, jitter, leafTex, leafAlpha, cells, tint, trunkTris, limbTris) {
  const r = rng(key.length * 991 + 5), f = load(D, src), lv = f.find((p) => p.mat.endsWith('leaves')), br = f.find((p) => p.mat.endsWith('branches')), tk = f.find((p) => p !== lv && p !== br);
  for (const p of [lv, br, tk]) { p.pos = p.pos.map((x) => x * scale); }
  const cs = components(lv), P = new Float32Array(cs.length * 3); cs.forEach((ix, i) => { for (const k of ix) for (let c = 0; c < 3; c++) P[i * 3 + c] += lv.pos[k * 3 + c] / ix.length; });
  const [a, b] = bbox(P), cx = [(a[0] + b[0]) / 2, a[1] + (b[1] - a[1]) * 0.42, (a[2] + b[2]) / 2], half = Math.max(b[0], -a[0], b[2], -a[2]) + 0.25, top = b[1] + 0.25, ex = (b[0] - a[0]) / 2, ey = (b[1] - a[1]) / 2, ez = (b[2] - a[2]) / 2;
  const q = V(0, 0, 0), n = cs.length * spawn, pos = new Float32Array(n * 12), nor = new Float32Array(n * 12), uv = new Float32Array(n * 8), idx = new Uint32Array(n * 6), col = new Float32Array(n * 12), qt = new THREE.Quaternion(), X = V(0, 0, 0), Y = V(0, 0, 0), N = V(0, 0, 0);
  const shade = (x, y, z) => { const d = Math.hypot((x - cx[0]) / ex, (y - cx[1]) / ey, (z - cx[2]) / ez); return mix(0.4, 1.05, sstep(0.3, 1.0, d)) * mix(0.72, 1.06, clamp((y - a[1]) / (b[1] - a[1]), 0, 1)); };
  for (let i = 0; i < n; i++) { const k = (i / spawn) | 0; q.set(P[k * 3] + (r() - 0.5) * jitter, P[k * 3 + 1] + (r() - 0.5) * jitter, P[k * 3 + 2] + (r() - 0.5) * jitter); N.set(r() - 0.5, r() - 0.2, r() - 0.5).normalize(); qt.setFromUnitVectors(V(0, 0, 1), N); X.set(1, 0, 0).applyAxisAngle(V(0, 0, 1), r() * 6.28); Y.set(0, 0, 1).cross(X); X.applyQuaternion(qt); Y.applyQuaternion(qt); const s = size * (0.7 + r() * 0.6), [u0, v0, u1, v1, as] = cells[(r() * cells.length) | 0], sh = shade(q.x, q.y, q.z), tc = tint(r);
    [[-1, -1, u0, v1], [1, -1, u1, v1], [1, 1, u1, v0], [-1, 1, u0, v0]].forEach(([x, y, u, v], j) => { const o = i * 12 + j * 3; pos[o] = q.x + (X.x * x * as + Y.x * y) * s; pos[o + 1] = q.y + (X.y * x * as + Y.y * y) * s; pos[o + 2] = q.z + (X.z * x * as + Y.z * y) * s; nor.set([N.x, N.y, N.z], o); uv.set([u, v], i * 8 + j * 2); col.set([tc[0] * sh, tc[1] * sh, tc[2] * sh], o); }); idx.set([0, 1, 2, 0, 2, 3].map((e) => e + i * 4), i * 6); }
  const leafM = { pos, nor, uv, idx }, dk = (m) => flat(m.pos.length / 3, (i) => { const s = mix(1, 0.5, sstep(a[1], a[1] + ey, m.pos[i * 3 + 1])); return [s, s, s]; }), TX = (m) => `${src}/${m.img}`;
  const pT = part(key + '_trunk', tk, TX(tk), null, dk(tk)), pB = part(key + '_br', br, TX(br), null, dk(br)), pL = part(key + '_leaf', leafM, leafTex, leafAlpha, col);
  views('imp_' + key, [pT, pB, pL], half, 0, top);
  const cl = kmeans(P, K, r), med = cl.map((c) => c.r).sort((x, y) => x - y)[cl.length >> 1], big = cl.filter((c) => c.r > med * 0.85 && c.r < med * 1.15).sort((x, y) => y.n - x.n), pick = []; for (const c of big) { if (pick.length < 4 && pick.every((o) => Math.hypot(...o.c.map((v, i) => v - c.c[i])) > 1.2)) pick.push(c); }
  pick.forEach((c, k) => { const keep = [], hs = c.r * 1.12; for (let i = 0; i < n; i++) { const o = i * 12, x = (pos[o] + pos[o + 6]) / 2, y = (pos[o + 1] + pos[o + 7]) / 2, z = (pos[o + 2] + pos[o + 8]) / 2, d = Math.hypot(x - c.c[0], y - c.c[1], z - c.c[2]); if (d < c.r * (0.8 + 0.25 * r())) keep.push(...[0, 1, 2, 0, 2, 3].map((e) => e + i * 4)); } const m = compact(leafM, keep), rr = rng(k + 3), cc = new Float32Array(m.pos.length); for (let i = 0; i < cc.length; i += 12) { const t = tint(rr), d = Math.hypot(m.pos[i] - c.c[0], m.pos[i + 1] - c.c[1], m.pos[i + 2] - c.c[2]) / c.r, s = mix(0.62, 1.05, sstep(0.1, 0.9, d)); for (let j = 0; j < 4; j++) cc.set([t[0] * s, t[1] * s, t[2] * s], i + j * 3); }
    const dir = V(-(c.c[0] - cx[0]), 0, -(c.c[2] - cx[2])).normalize(); jobs.push({ out: `card_${key}${k}`, parts: [part(`card_${key}${k}`, m, leafTex, leafAlpha, cc)], w: 512, h: 512, c: c.c, dir: dir.toArray(), up: [0, 1, 0], hw: hs, hh: hs, depth: 6 }); console.log(' card', key, k, 'leaves', keep.length / 6, 'r', c.r.toFixed(2)); });
  const limbs = components(br).sort((x, y) => y.length - x.length).slice(0, 60), lm = simplify(compact(br, limbs.flat()), limbTris, { sloppy: true }), tm = simplify(tk, trunkTris, { sloppy: true });
  near[key] = { half, top, centre: cx.map((x) => +x.toFixed(2)), ext: [ex, ey, ez].map((x) => +x.toFixed(2)), clusters: cl.map((c) => [...c.c, c.r].map((x) => +x.toFixed(2))), trunk: pack(tm), limbs: pack(lm) };
  console.log(key, 'leaves', n, 'half', half.toFixed(1), 'top', top.toFixed(1), 'clusters', cl.length, 'trunk', tris(tm), 'limbs', tris(lm));
}
const oakCells = [[0.02, 0.02, 0.15, 0.4], [0.17, 0.02, 0.34, 0.4], [0.36, 0.03, 0.48, 0.37], [0.51, 0.05, 0.65, 0.37], [0.01, 0.62, 0.18, 0.98], [0.21, 0.58, 0.35, 0.99], [0.42, 0.6, 0.56, 0.98]].map((c) => [...c, 0.42]);
broadleaf('oak', 'island_tree_01', 3.3, 165, 5, 0.12, 0.5, 'island_tree_01/textures/island_tree_01_leaves_diff_1k.jpg', 'island_tree_01/alpha_leaves_alpha.jpg', oakCells, (r) => { const v = 0.85 + r() * 0.5; return [1.0 * v, 1.12 * v, 0.72 * v]; }, 900, 700);
broadleaf('cherry', 'jacaranda_tree', 0.42, 150, 3, 0.062, 0.28, 'blossom.png', null, [[0, 0, 0.5, 0.5, 1], [0.5, 0, 1, 0.5, 1], [0, 0.5, 0.5, 1, 1], [0.5, 0.5, 1, 1, 1]], (r) => { const v = 0.86 + r() * 0.2, w = r(); return [v, v * mix(0.8, 0.98, w), v * mix(0.86, 1, w)]; }, 700, 800);
fs.writeFileSync(OUT + '/jobs.json', JSON.stringify(jobs)); fs.writeFileSync(OUT + '/near.json', JSON.stringify(near)); console.log('jobs', jobs.length);
