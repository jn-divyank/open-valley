// Shared uniforms and light model for the dream valley. Far scenery is a finished picture; near things must land on the same colours.
import * as THREE from 'three';
const v3 = (...a) => new THREE.Vector3(...a), az = 48 * Math.PI / 180, el = 28 * Math.PI / 180, K = 4.8 / Math.PI;
export const U = {}; for (const [k, v] of Object.entries({ uTime: 0, uNight: 0, uGlow: 0, uExpo: 1.5, uSunDir: v3(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el)), uSunCol: v3(K, K * 0.76, K * 0.5), uAmbT: v3(0.42, 0.42, 0.5), uAmbB: v3(0.16, 0.17, 0.14), uFogC: v3(0.45, 0.38, 0.5), uLamp: new THREE.Vector4(0, -99, 0, 0), uEye: v3(), tNoi: null, tGC: null, tGN: null, tRC: null, tRN: null, tLight: null, tH: null, tEnv: null, tWav: null, tFol: null, tBark: null, tBlos: null })) U[k] = { value: v };
export const COMMON = /* glsl */`
precision highp sampler2DArray;
uniform float uTime,uNight,uGlow,uExpo; uniform vec3 uSunDir,uSunCol,uAmbT,uAmbB,uFogC,uEye; uniform vec4 uLamp; uniform sampler2D tNoi,tLight,tH,tEnv,tWav;
const vec3 LAMP=vec3(1.,.56,.22); const float EXT=72.,LEXT=48.;
vec3 outc(vec3 c){ c*=uExpo; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); return pow(clamp(c,0.,1.),vec3(1./2.2)); }
vec3 amb(vec3 n){ return mix(uAmbB,uAmbT,n.y*.5+.5); }
float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
vec3 air(vec3 c,vec3 w){ float d=distance(w,cameraPosition); return mix(c,uFogC,1.-exp(-max(d-15.,0.)*.0011)); }
vec4 lit(vec2 p){ vec4 l=texture2D(tLight,p/(2.*LEXT)+.5); return vec4(l.rgb*l.rgb,l.a); }
vec3 envAt(vec3 d,float lod){ float a=atan(d.x,-d.z)*.15915494; vec2 q=vec2(a,1.-clamp((asin(clamp(d.y,-1.,1.))*57.29578)/90.,.002,.998)); return textureLod(tEnv,q,lod).rgb; }
float caus(vec2 p){ float t=uTime*.35; vec2 a=texture2D(tWav,p*.16+t*vec2(.05,.03)).xy,b=texture2D(tWav,p*.13-t*vec2(.04,.055)+.4).xy; float k=1.-abs(a.x+b.y-1.)*3.2; return pow(clamp(k,0.,1.),4.); }
`;
export function mat(vs, fs, o = {}) { const { uniforms = {}, ...r } = o; return new THREE.ShaderMaterial({ uniforms: { ...U, ...uniforms }, vertexShader: '#define PI 3.14159265\n' + COMMON + vs, fragmentShader: '#define PI 3.14159265\n' + COMMON + fs, ...r }); }
export async function bin(url) { const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status); let b = await r.arrayBuffer(); const h = new Uint8Array(b, 0, 2); if (h[0] === 0x1f && h[1] === 0x8b) b = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); return b; }
// [name, components, type, normalized]
export function unpack(b, attrs) { const [n, ni] = new Uint32Array(b, 0, 2); let o = 8; const g = new THREE.BufferGeometry(); for (const [name, k, T, norm] of attrs) { const a = new T(b, o, n * k); o += a.byteLength; g.setAttribute(name, new THREE.BufferAttribute(a, k, !!norm)); } g.setIndex(new THREE.BufferAttribute(new Uint32Array(b, o, ni), 1)); return g; }
