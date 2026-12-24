// WP-10b re-verifier: serves the base (WP-10), verified and trunk trees side by side to one page and runs a job list in it
// node rv_server.mjs --jobs jobs.json --out dir --port 8932 [--w 1200 --h 800]
import fs from 'node:fs'; import http from 'node:http'; import path from 'node:path'; import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, r) => { if (v.startsWith('--')) a.push([v.slice(2), r[i + 1]]); return a; }, []));
const O = '/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp10b-rv/fix', RV = '/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp10b-rv', out = path.resolve(A.out), port = +(A.port || 8932), W = +(A.w || 1200), H = +(A.h || 800);
if (!out.startsWith(O)) throw new Error('out must be in my folder');
fs.mkdirSync(out, { recursive: true });
const ROOT = { base: `${RV}/trees/base/web`, trunk: `${RV}/trees/trunk/web` }; for (const n of fs.readdirSync(`${O}/trees`)) ROOT[n] = `${O}/trees/${n}/web`;
const PAGE = `<!DOCTYPE html><html><head><meta charset="utf-8"><script type="importmap">{"imports": {"three": "/t/trunk/lib/three.module.min.js"}}</script>
<style>html,body{margin:0;background:#000;overflow:hidden} #lab{position:fixed;inset:0;pointer-events:none;font:12px monospace;color:#9fc} #lab div{position:absolute;background:rgba(0,0,0,.5);padding:1px 4px}</style></head>
<body><canvas id="g"></canvas><div id="lab"></div><script type="module">window.RV_TREES = ${A.trees ? JSON.stringify(A.trees.split(',')) : 'undefined'}; import('/__rv.mjs').then((m) => { window.P = m; window.ready = true; }).catch((e) => { window.loadErr = String(e.stack || e); });</script></body></html>`;
const TY = { '.js': 'text/javascript', '.mjs': 'text/javascript' };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(new URL(q.url, 'http://x').pathname);
  if (u === '/') { r.writeHead(200, { 'content-type': 'text/html' }); r.end(PAGE); return; }
  if (u === '/__rv.mjs') { r.writeHead(200, { 'content-type': 'text/javascript' }); r.end(fs.readFileSync(`${O}/tools/rv_page.mjs`)); return; }
  const m = /^\/t\/(\w+)\/(.*)$/.exec(u); if (!m || !ROOT[m[1]]) { r.writeHead(404); r.end(); return; }
  const f = path.normalize(path.join(ROOT[m[1]], m[2])); if (!f.startsWith(ROOT[m[1]]) || !fs.existsSync(f)) { r.writeHead(404); r.end(); return; }
  r.writeHead(200, { 'content-type': TY[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});
await new Promise((ok) => srv.listen(port, '127.0.0.1', ok));
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await b.newPage({ viewport: { width: W, height: H } }); const logs = [];
page.on('console', (m) => logs.push(m.type() + ': ' + m.text())); page.on('pageerror', (e) => logs.push('pageerror: ' + e.message));
await page.goto(`http://127.0.0.1:${port}/`); await page.waitForFunction(() => window.ready || window.loadErr, null, { timeout: 180000 });
const le = await page.evaluate(() => window.loadErr); if (le) { console.log('LOAD ERROR', le); process.exit(1); }
const jobs = JSON.parse(fs.readFileSync(A.jobs, 'utf8')), res = {};
for (const j of jobs) {
  const t0 = Date.now();
  try {
    const r = await page.evaluate((x) => window.P.run(x), { ...j, W: j.W || W, H: j.H || H });
    res[j.name] = r;
    if (j.shot) { if (j.W || j.H) await page.setViewportSize({ width: j.W || W, height: j.H || H }); await page.screenshot({ path: `${out}/${j.name}.png` }); if (j.W || j.H) await page.setViewportSize({ width: W, height: H }); }
    console.log(j.name, JSON.stringify(r).slice(0, 700), Date.now() - t0 + 'ms');
  } catch (e) { console.log(j.name, 'JOB ERROR', String(e.message).slice(0, 600)); res[j.name] = { err: String(e.message).slice(0, 600) }; }
  fs.writeFileSync(`${out}/results_${path.basename(A.jobs, '.json')}.json`, JSON.stringify(res));
}
const errs = [...new Set(logs.filter((l) => /error|warn/i.test(l) && !/GPU stall|swiftshader|Automatic fallback/i.test(l)))];
console.log('console problems:', errs.length ? errs.slice(0, 12).join('\n').slice(0, 3000) : 'none');
await b.close(); srv.close();
