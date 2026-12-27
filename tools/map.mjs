import * as W from '../src/world.js'; import { execFileSync } from 'node:child_process'; import fs from 'node:fs';
let t = performance.now(); W.buildHeights(); console.log('heights ms', (performance.now() - t) | 0); t = performance.now();
const T = W.place(); console.log('place ms', (performance.now() - t) | 0, Object.fromEntries(Object.entries(T).map(([k, v]) => [k, v.length])));
for (const [n, x, z] of [['lodge', 0, 170], ['steps', 0, 158], ['mid', 5, 94], ['shore', 0, 36], ['treehill', 152, 66], ['village', 52, -172], ['clifftop', 114, -40], ['bridge', -91, -50], ['isle', -30, -66], ['north end', 48, -322], ['forest', -190, 40]]) console.log(n, W.terrainH(x, z).toFixed(1), 'slope', W.slopeAt(x, z).toFixed(2));
W.PATHS.forEach((p, i) => { let m = 0; for (let k = 1; k < p.length; k++) m = Math.max(m, Math.abs(p.h[k] - p.h[k - 1]) / Math.hypot(p[k][0] - p[k - 1][0], p[k][1] - p[k - 1][1])); console.log('path', i, 'len', p.length * 2, 'max grade', m.toFixed(2)); });
