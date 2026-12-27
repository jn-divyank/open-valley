// Tiny glTF reader plus mesh helpers used by the offline asset build.
import fs from 'node:fs'; import * as THREE from 'three'; import { MeshoptSimplifier as MS } from 'meshoptimizer';
await MS.ready;
const CT = { 5126: Float32Array, 5125: Uint32Array, 5123: Uint16Array, 5121: Uint8Array }, NC = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
export function load(dir, name) { // -> [{node, mat, pos, nor, uv, idx}] in model space
  const g = JSON.parse(fs.readFileSync(`${dir}/${name}/${name}.gltf`)), bins = g.buffers.map((b) => { const f = fs.readFileSync(`${dir}/${name}/${b.uri}`); return f; });
  const acc = (i) => { const a = g.accessors[i], v = g.bufferViews[a.bufferView], n = NC[a.type], T = CT[a.componentType], off = (v.byteOffset || 0) + (a.byteOffset || 0), b = bins[v.buffer]; if (v.byteStride && v.byteStride !== n * T.BYTES_PER_ELEMENT) { const o = new T(a.count * n), dv = new DataView(b.buffer, b.byteOffset); for (let k = 0; k < a.count; k++) for (let c = 0; c < n; c++) o[k * n + c] = dv.getFloat32(off + k * v.byteStride + c * 4, true); return o; } const start = b.byteOffset + off; return start % T.BYTES_PER_ELEMENT ? new T(b.buffer.slice(start, start + a.count * n * T.BYTES_PER_ELEMENT)) : new T(b.buffer, start, a.count * n); };
  const out = [], walk = (ni, pm) => { const n = g.nodes[ni], m = new THREE.Matrix4(); if (n.matrix) m.fromArray(n.matrix); else m.compose(new THREE.Vector3(...(n.translation || [0, 0, 0])), new THREE.Quaternion(...(n.rotation || [0, 0, 0, 1])), new THREE.Vector3(...(n.scale || [1, 1, 1]))); m.premultiply(pm);
    if (n.mesh != null) for (const p of g.meshes[n.mesh].primitives) { const mt = g.materials[p.material], tx = mt.pbrMetallicRoughness?.baseColorTexture, tt = tx?.extensions?.KHR_texture_transform; const pos = acc(p.attributes.POSITION), nor = acc(p.attributes.NORMAL), uv0 = p.attributes.TEXCOORD_0 != null ? acc(p.attributes.TEXCOORD_0) : new Float32Array(pos.length / 3 * 2), idx = acc(p.indices); let uv = uv0; if (tt) { const [ox, oy] = tt.offset || [0, 0], [sx, sy] = tt.scale || [1, 1]; uv = new Float32Array(uv0.length); for (let i = 0; i < uv.length; i += 2) { uv[i] = uv0[i] * sx + ox; uv[i + 1] = uv0[i + 1] * sy + oy; } } out.push({ node: n.name, mat: mt.name, img: tx ? g.images[g.textures[tx.index].source].uri : null, matrix: m.clone(), pos, nor, uv, idx }); }
    (n.children || []).forEach((c) => walk(c, m)); };
  g.scenes[g.scene || 0].nodes.forEach((n) => walk(n, new THREE.Matrix4())); return out;
}
export const tris = (m) => m.idx.length / 3;
export function compact(m, idx) { const map = new Map(), P = [], N = [], U = [], I = new Uint32Array(idx.length), C = m.col ? [] : null; for (let i = 0; i < idx.length; i++) { const v = idx[i]; let k = map.get(v); if (k === undefined) { k = map.size; map.set(v, k); P.push(m.pos[v * 3], m.pos[v * 3 + 1], m.pos[v * 3 + 2]); N.push(m.nor[v * 3], m.nor[v * 3 + 1], m.nor[v * 3 + 2]); U.push(m.uv[v * 2], m.uv[v * 2 + 1]); if (C) C.push(m.col[v]); } I[i] = k; } return { ...m, pos: new Float32Array(P), nor: new Float32Array(N), uv: new Float32Array(U), idx: I, ...(C ? { col: new Float32Array(C) } : {}) }; }
export function simplify(m, target, { err = 1, sloppy = false, uvw = 0.6, nw = 0.4 } = {}) {
  let idx = new Uint32Array(m.idx); const n = m.pos.length / 3, attr = new Float32Array(n * 5); for (let i = 0; i < n; i++) { attr.set([m.nor[i * 3], m.nor[i * 3 + 1], m.nor[i * 3 + 2], m.uv[i * 2], m.uv[i * 2 + 1]], i * 5); }
  const pos = new Float32Array(m.pos); let r = MS.simplifyWithAttributes(idx, pos, 3, attr, 5, [nw, nw, nw, uvw, uvw], null, target * 3, err, []);
  if (sloppy && r[0].length > target * 3 * 1.4) r = MS.simplifySloppy(r[0], pos, 3, null, target * 3, 1);
  return compact(m, r[0]);
}
export function components(m) { // connected parts, welding by position
  const n = m.pos.length / 3, par = new Uint32Array(n).map((_, i) => i), f = (a) => { while (par[a] !== a) { par[a] = par[par[a]]; a = par[a]; } return a; }, h = new Map();
  for (let i = 0; i < n; i++) { const k = `${Math.round(m.pos[i * 3] * 2e3)},${Math.round(m.pos[i * 3 + 1] * 2e3)},${Math.round(m.pos[i * 3 + 2] * 2e3)}`; const o = h.get(k); if (o === undefined) h.set(k, i); else par[f(i)] = f(o); }
  for (let i = 0; i < m.idx.length; i += 3) { const a = f(m.idx[i]), b = f(m.idx[i + 1]), c = f(m.idx[i + 2]); par[b] = a; par[f(c)] = f(a); }
  const g = new Map(); for (let i = 0; i < m.idx.length; i += 3) { const r = f(m.idx[i]); let l = g.get(r); if (!l) g.set(r, l = []); l.push(m.idx[i], m.idx[i + 1], m.idx[i + 2]); } return [...g.values()];
}
export function bbox(pos) { const a = [1e9, 1e9, 1e9], b = [-1e9, -1e9, -1e9]; for (let i = 0; i < pos.length; i++) { const k = i % 3; if (pos[i] < a[k]) a[k] = pos[i]; if (pos[i] > b[k]) b[k] = pos[i]; } return [a, b]; }
export function apply(m, mat) { const p = new Float32Array(m.pos.length), q = new Float32Array(m.nor.length), v = new THREE.Vector3(), nm = new THREE.Matrix3().getNormalMatrix(mat); for (let i = 0; i < p.length; i += 3) { v.fromArray(m.pos, i).applyMatrix4(mat).toArray(p, i); v.fromArray(m.nor, i).applyMatrix3(nm).normalize().toArray(q, i); } return { ...m, pos: p, nor: q }; }
