// Pictures of a scene (tools/studio): node tools/studio/shoot.mjs scene.bin shots.json out_dir [registry.json]
//
// scene.bin: chunks as the server sends them (scene.py write()).  shots.json: [{name, eye, look, fov, tod, w, h, ...}] (studio.js
// shot()).  registry.json: tools/dump_registry.py's, made afresh when it is not given.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = createRequire(path.join(process.execPath, '../../lib/node_modules/x.js'))('playwright')); }
const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.join(HERE, '../..');
const [sceneF, shotsF, out, regF] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
let reg = regF;
if (!reg) { reg = path.join(out, 'registry.json'); execFileSync('python3', [path.join(ROOT, 'tools/dump_registry.py'), reg]); }
const MIME = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.bin': 'application/octet-stream', '.css': 'text/css', '.png': 'image/png' };
const server = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  const f = u === '/reg.json' ? reg : u === '/scene.bin' ? sceneF : u.startsWith('/studio/') ? path.join(HERE, u.slice(8)) : path.join(ROOT, u);
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream' }); r.end(d); });
});
await new Promise((r) => server.listen(0, r));
const url = `http://127.0.0.1:${server.address().port}/studio/studio.html`;
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
let bad = 0;
try {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1200 } });
  page.on('console', (m) => { if (['error', 'warning'].includes(m.type()) && !/GPU stall|swiftshader/i.test(m.text())) { bad++; if (bad < 12) console.log(m.type(), m.text().slice(0, 900)); } });
  page.on('pageerror', (e) => { bad++; console.log('page error', String(e).slice(0, 900)); });
  await page.goto(url);
  await page.waitForFunction('window.READY === true', null, { timeout: 60000 });
  const t0 = Date.now();
  console.log(JSON.stringify(await page.evaluate(() => window.STUDIO.load('/scene.bin'))), 'loaded in', Date.now() - t0, 'ms');
  for (const s of JSON.parse(fs.readFileSync(shotsF, 'utf8'))) {
    const t = Date.now(), tri = await page.evaluate((q) => window.STUDIO.shot(q), s);
    const data = await page.evaluate(() => document.getElementById('c').toDataURL('image/png'));
    fs.writeFileSync(path.join(out, s.name + '.png'), Buffer.from(data.split(',')[1], 'base64'));
    console.log(s.name, tri, 'triangles', Date.now() - t, 'ms');
  }
} finally { await browser.close(); server.close(); }
process.exit(bad ? 3 : 0);
