// Shared uniforms, GLSL and time-of-day looks. Every material uses one lighting model so the world stays coherent.
import * as THREE from 'three';
const v3 = (...a) => new THREE.Vector3(...a);
export const U = {}; const u = (k, v) => { U[k] = { value: v }; };
u('uTime', 0); u('uNight', 0); u('uExpo', 1); u('uFogD', 0.0006); u('uFogH', 0.012); u('uGlow', 0); u('uCloud', 0); u('uWarm', 1); u('uBG', 0); u('uBD', 0); u('uSnow', 1);
u('uSunDir', v3(0, 1, 0)); u('uSunCol', v3(1, 1, 1)); u('uAmbT', v3(1, 1, 1)); u('uAmbB', v3(1, 1, 1)); u('uFogC', v3()); u('uFogS', v3()); u('uSkyT', v3()); u('uSkyM', v3()); u('uLamp', new THREE.Vector4(0, -99, 0, 0));
u('tNoi', null); u('tH', null); u('tSpl', null); u('tLig', null); u('tMat', null); u('tNor', null); u('tMod', null); u('tFol', null); u('tShW', null); u('tShL', null); u('uShW', new THREE.Matrix4()); u('uShL', new THREE.Matrix4()); u('uLodge', v3()); u('uStill', 0);
export { TIMES } from './looks.js';
export function setLook(t) { U.uSunDir.value.set(...t.sun).normalize(); for (const k of ['sunCol', 'ambT', 'ambB', 'fogC', 'fogS', 'skyT', 'skyM']) U['u' + k[0].toUpperCase() + k.slice(1)].value.set(...t[k]); U.uFogD.value = t.fogD; U.uExpo.value = t.expo; U.uGlow.value = t.glow; U.uNight.value = t.night; U.uCloud.value = t.cloud; U.uBG.value = t.bg; U.uBD.value = t.bd; U.uWarm.value = t.warm; }
export const COMMON = /* glsl */`
precision highp sampler2DArray; precision highp sampler2DShadow;
uniform float uTime,uNight,uExpo,uFogD,uFogH,uGlow,uCloud,uWarm,uBG,uBD,uStill; uniform vec3 uSunDir,uSunCol,uAmbT,uAmbB,uFogC,uFogS,uSkyT,uSkyM,uLodge; uniform vec4 uLamp; uniform sampler2D tNoi,tH,tSpl,tLig;
const vec3 LAMP=vec3(1.,.56,.22);
vec3 hazeCol(vec3 d){ float s=max(dot(d,uSunDir),0.); return mix(uFogC,uFogS,s*s*s*.55+pow(s,24.)*.45); }
vec4 haze(vec3 wp){ vec3 v=wp-cameraPosition; float d=length(v); vec3 r=v/max(d,.001); float k=r.y*uFogH; float a=uFogD*exp(-max(cameraPosition.y,0.)*uFogH)*(abs(k*d)<.002?d:(1.-exp(-k*d))/k); return vec4(hazeCol(r),1.-exp(-a)); }
vec3 fogged(vec3 c,vec3 wp){ vec4 h=haze(wp); return mix(c,h.rgb,h.a); }
vec3 outc(vec3 c){ if(uNight>.5){ float l=dot(c,vec3(.25,.65,.10)); c=mix(c,l*vec3(.78,.98,1.38),.62*smoothstep(.34,.02,l)*(1.-smoothstep(.0,.6,(c.r-c.b)/(c.r+c.b+.002)*1.4-.35))); } c*=uExpo; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); return pow(clamp(c,0.,1.),vec3(1./2.2)); }
vec2 huv(vec2 p){ return (p*.5+200.5)/401.; } vec2 suv(vec2 p){ return p/800.+.5; }
float cloudSh(vec2 p){ return 1.-uCloud*smoothstep(.48,.62,texture2D(tNoi,p*.0011+uTime*vec2(.0011,.0006)).g); }
vec3 amb(vec3 n){ return mix(uAmbB,uAmbT,n.y*.5+.5); }
vec3 lampL(vec3 wp,vec3 n){ vec3 d=uLamp.xyz-wp; float r=dot(d,d); return LAMP*uLamp.w*(.35+.65*max(dot(n,d)/sqrt(r+.001),0.))/(1.+r*.3); }
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
vec3 meadow(vec2 p){ vec4 a=texture2D(tNoi,p*.0061), b=texture2D(tNoi,p*.027); vec3 c=mix(vec3(.82,1.02,.62),vec3(1.32,1.12,.62),smoothstep(.36,.66,a.g)); c=mix(c,vec3(.72,.98,.66),smoothstep(.52,.7,b.g)*.5); return c*(.8+.42*b.r); }
// one light model for everything that grows: soft wrap plus light glowing through leaves toward the sun
vec3 leafLight(vec3 alb,vec3 n,vec3 wp,float sh,float ao,float lan,float thin){ vec3 V=normalize(wp-cameraPosition); float nl=clamp(dot(n,uSunDir)*.62+.38,0.,1.); nl=mix(nl*nl,nl,.4); float s=max(dot(V,uSunDir),0.); float tr=(pow(s,5.)*.75+.10+.20*uBD)*thin; vec3 l=uSunCol*sh*(nl*vec3(.92,1.,1.04)+tr*vec3(.80,1.05,.6))+amb(n)*ao; l+=LAMP*lan*uGlow*1.6+lampL(wp,n); return alb*l; }
`;
const PRE = '#define PI 3.14159265\n';
export function mat(vs, fs, o = {}) { const { uniforms = {}, ...r } = o; const m = new THREE.ShaderMaterial({ uniforms: { ...U, ...uniforms }, vertexShader: PRE + COMMON + vs, fragmentShader: PRE + COMMON + fs, ...r }); return m; }
export async function bin(url) { const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status); let b = await r.arrayBuffer(); const h = new Uint8Array(b, 0, 2); if (h[0] === 0x1f && h[1] === 0x8b) b = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); return b; }
export function unpack(b, extra) { const [n, ni] = new Uint32Array(b, 0, 2); let o = 8; const g = new THREE.BufferGeometry(), f = (T, k, name, norm) => { const a = new T(b, o, n * k); o += a.byteLength; g.setAttribute(name, new THREE.BufferAttribute(a, k, norm)); }; f(Float32Array, 3, 'position'); f(Float32Array, 2, 'uv'); f(Int8Array, 4, 'aN', true); for (const [name, norm] of extra) f(Uint8Array, 4, name, norm); g.setIndex(new THREE.BufferAttribute(new Uint32Array(b, o, ni), 1)); return g; }
