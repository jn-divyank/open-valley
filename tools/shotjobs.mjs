// Renders the jobs from trees.mjs in headless Chromium. usage: node tools/shotjobs.mjs <phdir> <workdir>
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { build } from 'esbuild'; import { chromium } from 'playwright';
const [PH, WK] = process.argv.slice(2); fs.mkdirSync(WK + '/raw', { recursive: true });
const js = (await build({ entryPoints: ['tools/shotpage.js'], bundle: true, write: false, format: 'esm' })).outputFiles[0].text;
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url); if (u.startsWith('/save/')) { const f = fs.createWriteStream(`${WK}/raw/${path.basename(u)}`); q.pipe(f); f.on('finish', () => r.end('ok')); return; } if (u === '/') { r.setHeader('content-type', 'text/html'); return r.end('<script type=module src=/m.js></script>'); } if (u === '/m.js') { r.setHeader('content-type', 'text/javascript'); return r.end(js); } const f = u.startsWith('/ph/') ? path.join(PH, path.normalize(u.slice(3))) : path.join(WK, path.normalize(u.slice(5))); if (!fs.existsSync(f)) { r.statusCode = 404; return r.end(); } fs.createReadStream(f).pipe(r); }).listen(0, '127.0.0.1');
await new Promise((r) => srv.once('listening', r));
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage(); p.on('console', (m) => console.log('>', m.text())); p.on('pageerror', (e) => console.log('ERR', e.message));
await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction(() => window.ready); p.setDefaultTimeout(0);
const jobs = JSON.parse(fs.readFileSync(WK + '/jobs.json')).filter((j) => !process.argv[4] || j.out.includes(process.argv[4])); let last = '';
for (const j of jobs) { const t = Date.now(), k = j.out.replace(/_?\d$/, ''); if (k !== last && last) await p.evaluate(() => window.clearGeos()); last = k; await p.evaluate(([j, ss]) => window.render(j, ss), [j, j.out.startsWith('imp') ? 4 : 2]); console.log(j.out, ((Date.now() - t) / 1000).toFixed(1) + 's'); }
await b.close(); srv.close();
