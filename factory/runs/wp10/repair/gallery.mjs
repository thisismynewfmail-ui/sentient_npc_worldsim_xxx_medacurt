// WP-10 scratch tool: the part library and materials v2 rendered in headless Chromium, sheet by sheet (never written into
// the repository). node parts_gallery.mjs --wt <worktree> --out <dir> [--sheets a,b] [--times 0.6,2.9] [--port 8851]
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]); return a; }, []));
const WT = path.resolve(args.wt), out = path.resolve(args.out), port = +(args.port || 8851);
if (out.startsWith(WT)) throw new Error('refusing to write into the worktree');
fs.mkdirSync(out, { recursive: true });
const here = path.dirname(new URL(import.meta.url).pathname);
const PAGE = `<!DOCTYPE html><html><head><meta charset="utf-8"><script type="importmap">{"imports": {"three": "/lib/three.module.min.js"}}</script>
<style>html,body{margin:0;background:#000;overflow:hidden} #lab{position:fixed;inset:0;pointer-events:none;font:12px monospace;color:#9fc} #lab div{position:absolute;background:rgba(0,0,0,.45);padding:1px 4px}</style>
</head><body><canvas id="g"></canvas><div id="lab"></div><script type="module">import('/__parts.mjs').then((m) => { window.P = m; window.ready = true; }).catch((e) => { window.loadErr = String(e.stack || e); });</script></body></html>`;
const TYPES = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.html': 'text/html' };
const srv = http.createServer((req, res) => {
  const u = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  if (u === '/' || u === '/index.html') { res.writeHead(200, { 'content-type': 'text/html' }); res.end(PAGE); return; }
  if (u === '/__parts.mjs') { res.writeHead(200, { 'content-type': 'text/javascript' }); res.end(fs.readFileSync(path.join(here, args.page || 'car_page.mjs'))); return; }
  const f = path.normalize(path.join(WT, 'web', u));
  if (!f.startsWith(path.join(WT, 'web')) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(res);
});
await new Promise((ok) => srv.listen(port, '127.0.0.1', ok));
// clothed women (the registry's own clothes and NPCs, as tools/hollow_people_gallery.mjs makes them; no hats)
import { spawnSync } from 'node:child_process';
const PY = `
import json, random, sys
sys.path.insert(0, ${JSON.stringify(WT)})
from sentient.life.npc import make_npc, NPC
from sentient.items import clothing as C
rng = random.Random(11)
def person(nid, age, culture):
    d = make_npc(rng, nid, None, None, culture=culture, sex="f", age=age, wealth_tier=2)
    n = NPC(d)
    n.outfit = {k: v for k, v in d["wardrobe"]["casual"].items() if k != "hat"}
    return n.appearance()
print(json.dumps({"clothes": C.client_templates(), "women": [person("w%d" % i, a, c) for i, (a, c) in enumerate([(27, "neo"), (34, "elder"), (31, "hearth"), (25, "neo")])]}))
`;
const py = spawnSync('python3', ['-B', '-c', PY], { cwd: WT, encoding: 'utf8', maxBuffer: 64 << 20, env: Object.assign({}, process.env, { PYTHONDONTWRITEBYTECODE: '1' }) });
if (py.status !== 0) throw new Error('could not make the people:\n' + py.stderr);
const PEOPLE = JSON.parse(py.stdout);
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const W = +(args.w || 1200), H = +(args.h || 600);
const page = await browser.newPage({ viewport: { width: W, height: H } });
const logs = [];
page.on('console', (m) => logs.push(m.type() + ': ' + m.text()));
page.on('pageerror', (e) => logs.push('pageerror: ' + e.message));
await page.goto(`http://127.0.0.1:${port}/`);
await page.waitForFunction(() => window.ready || window.loadErr, null, { timeout: 120000 });
const le = await page.evaluate(() => window.loadErr);
if (!le) await page.evaluate((pp) => window.P.setPeople(pp), PEOPLE);
if (le) { console.log('LOAD ERROR', le); process.exit(1); }
const sheets = (args.sheets || 'car').split(',');
const times = String(args.times || '0.6').split(',').map(Number);
const report = {};
for (const sh of sheets) for (const t of times) {
  const t0 = Date.now();
  const r = await page.evaluate(([s, tt, w, h]) => window.P.sheet(s, tt, w, h), [sh, t, W, H]);
  const f = path.join(out, `${sh}_t${String(t).replace('.', '_')}.png`);
  await page.screenshot({ path: f });
  report[sh + '@' + t] = Object.assign(r, { ms: Date.now() - t0, file: f });
  console.log(sh, t, JSON.stringify(r).slice(0, 400), (Date.now() - t0) + 'ms');
}
fs.writeFileSync(path.join(out, 'report.json'), JSON.stringify({ report, logs: logs.filter((l) => !/GPU stall|swiftshader|Automatic fallback/i.test(l)) }, null, 1));
const errs = logs.filter((l) => /error|warn/i.test(l) && !/GPU stall|swiftshader|Automatic fallback/i.test(l));
console.log('console problems:', errs.length ? '\n' + [...new Set(errs)].slice(0, 30).join('\n') : 'none');
await browser.close();
srv.close();
