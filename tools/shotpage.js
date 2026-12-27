import * as THREE from 'three';
const R = new THREE.WebGLRenderer({ antialias: false, alpha: true, preserveDrawingBuffer: true }), TL = new THREE.TextureLoader(), cache = {}, geos = {};
const tex = (u) => cache[u] ||= TL.loadAsync('/ph/' + u).then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; return t; });
const buf = async (u, T) => new T(await (await fetch('/work/jobs/' + u)).arrayBuffer());
window.clearGeos = () => { for (const k in geos) { geos[k].dispose(); delete geos[k]; } };
const geo = async (n) => { if (geos[n]) return geos[n]; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(await buf(n + '.pos', Float32Array), 3)); g.setAttribute('normal', new THREE.BufferAttribute(await buf(n + '.nor', Float32Array), 3)); g.setAttribute('uv', new THREE.BufferAttribute(await buf(n + '.uv', Float32Array), 2)); g.setAttribute('tint', new THREE.BufferAttribute(await buf(n + '.col', Float32Array), 3)); g.setIndex(new THREE.BufferAttribute(await buf(n + '.idx', Uint32Array), 1)); return geos[n] = g; };
window.render = async (job, ss) => {
  const W = job.w * ss, H = job.h * ss, sc = new THREE.Scene(), cam = new THREE.OrthographicCamera(-job.hw, job.hw, job.hh, -job.hh, 0, job.depth * 2), mats = [];
  const c = new THREE.Vector3(...job.c), d = new THREE.Vector3(...job.dir).normalize(); cam.position.copy(c).addScaledVector(d, -job.depth); cam.up.set(...job.up); cam.lookAt(c); cam.updateMatrixWorld();
  for (const p of job.parts) { const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { t: { value: await tex(p.diff) }, a: { value: p.alpha ? await tex(p.alpha) : null }, ha: { value: p.alpha ? 1 : p.diff.endsWith('.png') ? 2 : 0 }, mode: { value: 0 } },
    vertexShader: 'attribute vec3 tint; varying vec2 vU; varying vec3 vN,vT; void main(){ vU=uv; vT=tint; vN=normalize(mat3(viewMatrix)*normal); gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }',
    fragmentShader: 'uniform sampler2D t,a; uniform float ha,mode; varying vec2 vU; varying vec3 vN,vT; void main(){ vec4 c=texture2D(t,vU); float al=ha>1.5?c.a:ha>.5?texture2D(a,vU).r:1.; if(al<.45) discard; if(ha>1.5) c.rgb/=max(c.a,.01); vec3 l=pow(c.rgb,vec3(2.2))*vT; if(mode<.5) gl_FragColor=vec4(pow(clamp(l,0.,1.),vec3(1./2.2)),1.); else { vec3 n=normalize(vN); if(n.z<0.) n=-n; gl_FragColor=vec4(n*.5+.5,1.); } }' }); mats.push(m); const me = new THREE.Mesh(await geo(p.name), m); me.frustumCulled = false; sc.add(me); }
  const rt = new THREE.WebGLRenderTarget(W, H), out = []; R.setClearColor(0, 0);
  for (const mode of [0, 1]) { mats.forEach((m) => m.uniforms.mode.value = mode); R.setRenderTarget(rt); R.clear(); R.render(sc, cam); const px = new Uint8Array(W * H * 4); R.readRenderTargetPixels(rt, 0, 0, W, H, px); await fetch(`/save/${job.out}_${mode ? 'n' : 'a'}.${W}x${H}.raw`, { method: 'POST', body: px }); }
  rt.dispose(); mats.forEach((m) => m.dispose());
};
window.ready = 1;
