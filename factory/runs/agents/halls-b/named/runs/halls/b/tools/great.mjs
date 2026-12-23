// Explorer C's quick look: the real World (chunks, mesher, light), Environment, textures and the Hollow's hub over a hive
// dumped by world_dump.py; pictures from given eyes, with the draws and triangles of the architecture in view.
//   node great.mjs --world <dir> --out <dir> --shots <names,..|all|file.json> [--size 960x540] [--quality high|low]
//                  [--halls on|off] [--set k=v,..] [--crowd 0|1] [--sheet name] [--cols 3]
// Run from the worktree's root (web/ is served from the current directory).
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { createRequire } from 'node:module';
const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]); return a; }, []));
const ROOT = process.cwd(), WD = path.resolve(args.world), out = path.resolve(args.out);
fs.mkdirSync(out, { recursive: true });
const [W, Hh] = String(args.size || '960x540').split('x').map(Number);
const HERE = path.dirname(new URL(import.meta.url).pathname);
const SHOTS = JSON.parse(fs.readFileSync(path.join(HERE, 'shots.json'), 'utf8'));
let want = String(args.shots || 'all').split(',');
if (want[0] && want[0].endsWith('.json')) { Object.assign(SHOTS, JSON.parse(fs.readFileSync(want[0], 'utf8'))); want = Object.keys(JSON.parse(fs.readFileSync(want[0], 'utf8'))); }
const names = want[0] === 'all' ? Object.keys(SHOTS) : want.flatMap((w) => (w.endsWith('*') ? Object.keys(SHOTS).filter((k) => k.startsWith(w.slice(0, -1))) : [w])).filter((n) => { if (!SHOTS[n]) console.log('no shot ' + n); return SHOTS[n]; });
const PAGE = `<!DOCTYPE html><html><head><meta charset="utf-8"><title>great halls</title><script type="importmap">{"imports": {"three": "/lib/three.module.min.js"}}</script>
<style>html, body { overflow: hidden; background: #000; margin: 0; } canvas#g { position: fixed; left: 0; top: 0; }</style></head><body><canvas id="g"></canvas><div id="ui"></div></body></html>`;
const TYPES = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.html': 'text/html', '.json': 'application/json' };
// the chunk buffers
const bin = fs.readFileSync(path.join(WD, 'world.bin')), idx = new Map();
{ let o = 4; const n = bin.readUInt32LE(0); for (let i = 0; i < n; i++) { const cx = bin.readInt32LE(o), cz = bin.readInt32LE(o + 4), len = bin.readUInt32LE(o + 8); idx.set(cx + ',' + cz, [o + 12, len]); o += 12 + len; } }
const cacheF = path.join(WD, 'mesh.bin');
const web = process.env.WEB || path.join(ROOT, 'web'), MOODS = JSON.parse(fs.readFileSync(path.join(HERE, 'moods.json'), 'utf8'));
const srv = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://x'), u = decodeURIComponent(url.pathname);
  if (u === '/') { res.writeHead(200, { 'content-type': 'text/html' }); res.end(PAGE); return; }
  if (u === '/chunk') {
    const k = url.searchParams.get('cx') + ',' + url.searchParams.get('cz'), e = idx.get(k);
    if (e) { res.writeHead(200); res.end(bin.subarray(e[0], e[0] + e[1])); return; }
    // (beyond the dump: the flat land)
    const f = idx.values().next().value, b = Buffer.from(bin.subarray(f[0], f[0] + 20 + 32768 * 3));
    b.writeInt32LE(+url.searchParams.get('cx'), 4); b.writeInt32LE(+url.searchParams.get('cz'), 8); b.writeUInt32LE(0, 16);
    res.writeHead(200); res.end(b); return;
  }
  if (u === '/__data.json') { res.writeHead(200, { 'content-type': 'application/json' }); fs.createReadStream(path.join(WD, 'data.json')).pipe(res); return; }
  if (u === '/__mesh.bin') {
    if (req.method === 'POST') { const ws = fs.createWriteStream(cacheF); req.pipe(ws); ws.on('finish', () => { res.writeHead(200); res.end(); }); return; }
    if (!fs.existsSync(cacheF)) { res.writeHead(404); res.end(); return; }
    res.writeHead(200); fs.createReadStream(cacheF).pipe(res); return;
  }
  const f = path.normalize(path.join(web, u));
  if (!f.startsWith(web) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(res);
});
await new Promise((ok, bad) => { srv.once('error', bad); srv.listen(0, '127.0.0.1', ok); });
const port = srv.address().port;
const { chromium } = createRequire(path.join(ROOT, 'tools', 'x.mjs'))('playwright');
const t0 = Date.now(), T = () => ((Date.now() - t0) / 1000).toFixed(1) + 's';
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-watchdog'] });
const page = await browser.newPage({ viewport: { width: W, height: Hh } });
let errs = 0;
page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning' || m.text().startsWith('#')) { if (errs++ < 40) console.log(T(), m.type() + ': ' + m.text().slice(0, 900)); } });
page.on('pageerror', (e) => console.log(T(), 'pageerror: ' + String(e && e.stack ? e.stack.split('\n').slice(0, 4).join(' | ') : e)));
page.setDefaultTimeout(600000);
await page.goto(`http://127.0.0.1:${port}/`);
await page.addScriptTag({ path: path.join(HERE, 'page.js') });
const info = await page.evaluate((o) => window.__setup(o), { w: W, h: Hh, quality: args.quality || 'high', halls: args.halls !== 'off', set: args.set === true ? '' : args.set || '', crowd: args.crowd !== '0', only: args.only || '' });
console.log(T(), 'ready', JSON.stringify(info));
const rep = {};
for (const n of names) {
  const r = await page.evaluate((s) => window.__shot(s), Object.assign({ name: n, mood: args.nomood ? null : MOODS[SHOTS[n].hall] || null }, SHOTS[n]));
  fs.writeFileSync(path.join(out, n + '.jpg'), Buffer.from(r.jpg.split(',')[1], 'base64'));
  delete r.jpg;
  rep[n] = r;
  console.log(T(), n, JSON.stringify(r));
}
const fin = await page.evaluate(() => window.__final());
console.log(T(), 'final', JSON.stringify(fin));
fs.writeFileSync(path.join(out, 'report.json'), JSON.stringify({ info, rep, fin }, null, 1));
await browser.close();
srv.close();
