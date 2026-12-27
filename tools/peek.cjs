// usage: node tools/peek.cjs <url> <out.png> [waitMs] : screenshot any page with software GL
const { chromium } = require('playwright');
const [url, out, wait = '25000'] = process.argv.slice(2);
(async () => { const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1100, height: 620 } }); p.on('pageerror', (e) => console.log('ERR', e.message.slice(0, 200)));
  await p.goto(url, { waitUntil: 'domcontentloaded' }); await p.waitForTimeout(+wait); await p.screenshot({ path: out, timeout: 120000 }).catch((e) => console.log(e.message));
  console.log((await p.evaluate(() => document.body.innerText)).slice(0, 600)); await b.close(); })();
