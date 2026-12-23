// Verifier's browser probe (WP-12): the panel v2 in headless Chromium - computed brightness per frame through state
// changes (the light rule as the page sees it, CSS included), prefers-reduced-motion, small viewports. Outputs outside the repo.
//   node browser_probe.mjs <worktree> <fixtures.json> <outdir>
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { createRequire } from 'node:module';
const { chromium } = createRequire('/opt/node-tools/node_modules/')('playwright');
const [WT, FIX, OUT] = process.argv.slice(2);
fs.mkdirSync(OUT, { recursive: true });
const PAGE = `<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="/css/style.css">
<style>html,body{overflow:hidden;margin:0;background:#1a1410} #ui{position:fixed;inset:0}</style></head><body><div id="ui"></div></body></html>`;
const TYPES = { '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.json': 'application/json', '.svg': 'image/svg+xml', '.woff2': 'font/woff2' };
const web = path.join(WT, 'web');
const srv = http.createServer((req, res) => {
  const u = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  if (u === '/') { res.writeHead(200, { 'content-type': 'text/html' }); res.end(PAGE); return; }
  if (u === '/__fix.json') { res.writeHead(200, { 'content-type': 'application/json' }); fs.createReadStream(FIX).pipe(res); return; }
  const f = path.normalize(path.join(web, u));
  if (!f.startsWith(web) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(res);
});
await new Promise((ok) => srv.listen(0, '127.0.0.1', ok));
const port = srv.address().port;
const browser = await chromium.launch({ args: ['--disable-gpu', '--disable-dev-shm-usage'] });
const R = {};
async function newPage(vp, opts = {}) {
  const ctx = await browser.newContext({ viewport: vp, deviceScaleFactor: 1, reducedMotion: opts.reduced ? 'reduce' : 'no-preference' });
  const page = await ctx.newPage();
  const logs = [];
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') logs.push(m.type() + ': ' + m.text()); });
  page.on('pageerror', (e) => logs.push('pageerror: ' + e.message));
  await page.goto('http://127.0.0.1:' + port + '/');
  await page.evaluate(async () => {
    const icons = await import('/js/icons.js'); if (icons.installIcons) icons.installIcons();
    window.DP = await import('/js/hollow/devpanel.js');
    window.FX = await (await fetch('/__fix.json')).json();
    window.sent = [];
    window.game = { link: { send: (m) => window.sent.push(m) }, player: { pos: [0, 0, 0], dead: false }, world: { get: () => -1 }, reg: { blocks: {} },
      ui: { win: null, find() { return this.win; }, close(w) { this.win = null; w.obj.dispose(); }, top() { return this.win; } },
      entities: { map: new Map() }, hollow: { devices: { preview() {} } }, audio: null };
    window.open1 = (name) => {
      const m = JSON.parse(JSON.stringify(FX[name]));
      const ui = document.getElementById('ui'); while (ui.firstChild) ui.removeChild(ui.firstChild);
      if (window.P) window.P.dispose();
      game.player.pos = [m.pos[0] + 0.5, m.pos[1] + 1, m.pos[2] + 1.5];
      const P = window.P = DP.devicePanel(game, m);
      P.el.classList.add('win'); ui.appendChild(P.el);
      game.ui.win = { kind: 'hdev', obj: P, el: P.el };
      return P;
    };
    window.live = (vals) => P.onLive({ pos: P.pos, sig: P.sig, focus: P.focus, tab: P.tab, rt: 60, v: 9, vals });
    // effective brightness of an element: its own and its ancestors' opacity x filter brightness
    const bri = (el) => { let v = 1; for (let n = el; n && n.nodeType === 1; n = n.parentElement) { const cs = getComputedStyle(n); v *= Number(cs.opacity); const m = /brightness\(([\d.]+)\)/.exec(cs.filter); if (m) v *= Number(m[1]); if (n.id === 'hdev-panel') break; } return v; };
    window.sample = async (frames, actions) => {
      const els = Array.from(P.el.querySelectorAll('*')).filter((e) => e.getClientRects().length);
      let prev = els.map(bri), tPrev = performance.now();
      const worst = new Map(); const dts = [];
      for (let i = 0; i < frames; i++) {
        if (actions[i]) actions[i]();
        await new Promise((ok) => requestAnimationFrame(ok));
        const t = performance.now(); dts.push(t - tPrev); tPrev = t;
        P.tick(1 / 60);
        const cur = els.map(bri);
        for (let k = 0; k < els.length; k++) {
          const d = Math.abs(cur[k] - prev[k]);
          if (d > 0.25) { const e = els[k]; const key = e.tagName.toLowerCase() + '.' + (e.getAttribute('class') || '').split(' ').join('.') + '@' + i; worst.set(key, Math.round(d * 1000) / 1000); }
        }
        prev = cur;
      }
      dts.sort((a, b) => a - b);
      return { over: Array.from(worst.entries()).slice(0, 40), nOver: worst.size, dtMedian: Math.round(dts[dts.length >> 1]), dtMax: Math.round(dts[dts.length - 1]) };
    };
  });
  return { page, ctx, logs };
}

// A. the light rule as the page sees it, through state changes the server makes
{
  const { page, ctx, logs } = await newPage({ width: 900, height: 1000 });
  R.lab = await page.evaluate(async () => {
    open1('lab'); P.setTab('tamper', false);
    await new Promise((ok) => setTimeout(ok, 300));
    const out = {};
    out.tamper = await sample(120, {
      10: () => live({ 'lk.grille': { st: 'open', tries: 0, until: 0, clue: [3, 5, 3], t0: null } }),
      40: () => live({ 'lk.seal': { st: 'out', tries: 3, until: 30, clue: [1, 2, 0], t0: null } }),
      70: () => live({ 'a.bleed': { en: true, why: null, cd: 0 } }),
      90: () => live({ 'a.bleed': { en: false, why: 'Only with nobody on it.', cd: 0 } }),
    });
    P.setTab('machine', false);
    await new Promise((ok) => setTimeout(ok, 300));
    out.machine = await sample(140, {
      5: () => live({ 'a.latch': { on: false, en: true, why: null, cd: 0 } }),
      20: () => live({ 'a.latch': { on: true, en: false, why: 'The hive must reset it.', cd: 0 } }),
      40: () => live({ strip: [null, 0.5, null, 0.5], ring: { angle: 1, cells: [1, null, 1, null, 1, null] }, drumv: [[true, false, true, false, true, false], [false, true, false, true, false, true], [true, true, false, false, true, true]] }),
      70: () => live({ strip: [0.5, null, 0.5, null], ring: { angle: 2, cells: [null, 1, null, 1, null, 1] }, drumv: [[false, true, false, true, false, true], [true, false, true, false, true, false], [false, false, true, true, false, false]] }),
      100: () => live({ strip: [null, 0.5, null, 0.5], ring: { angle: 3, cells: [1, null, 1, null, 1, null] } }),
      120: () => live({ lamp: 'bad' }),
    });
    return out;
  });
  R.ward = await page.evaluate(async () => {
    open1('ward'); P.setTab('held', false);
    await new Promise((ok) => setTimeout(ok, 300));
    const f = P.el.querySelector('input.hv-filter');
    return await sample(60, {
      10: () => { f.value = 'mari'; f.dispatchEvent(new Event('input')); },
      30: () => { f.value = ''; f.dispatchEvent(new Event('input')); },
    });
  });
  R.labLogs = logs.slice(0, 10);
  await ctx.close();
}
// B. prefers-reduced-motion: does anything still move?
{
  const { page, ctx, logs } = await newPage({ width: 900, height: 1000 }, { reduced: true });
  R.reduced = await page.evaluate(async () => {
    const mm = matchMedia('(prefers-reduced-motion: reduce)').matches;
    open1('orrery'); P.setTab('held', false);
    live({ vit: { hr: 80, bp: [118, 80], spo2: 98, temp: 37, pain: 0, stress: 0.1, con: 1, failing: null } });
    const tr = () => P.el.querySelector('polyline.hv-trace').getAttribute('points');
    const sw = () => P.el.querySelector('line.hv-sweep').getAttribute('x1');
    for (let i = 0; i < 10; i++) { await new Promise((ok) => requestAnimationFrame(ok)); P.tick(1 / 60); }
    const a = [tr(), sw()];
    await new Promise((ok) => setTimeout(ok, 500));
    for (let i = 0; i < 10; i++) { await new Promise((ok) => requestAnimationFrame(ok)); P.tick(1 / 60); }
    const b = [tr(), sw()];
    open1('lab'); P.setTab('machine', false);
    for (let i = 0; i < 5; i++) { await new Promise((ok) => requestAnimationFrame(ok)); P.tick(1 / 60); }
    const bead = () => Array.from(P.el.querySelectorAll('circle.hv-bead')).map((c) => c.getAttribute('cx')).join(',');
    const wl = () => P.el.querySelector('polyline.hv-wline').getAttribute('points').slice(0, 60);
    const c = [bead(), wl()];
    await new Promise((ok) => setTimeout(ok, 400));
    for (let i = 0; i < 10; i++) { await new Promise((ok) => requestAnimationFrame(ok)); P.tick(1 / 60); }
    const d = [bead(), wl()];
    return { matches: mm, traceMoves: a[0] !== b[0], sweepMoves: a[1] !== b[1], beadsMove: c[0] !== d[0], waveMoves: c[1] !== d[1],
      cssAnimations: getComputedStyle(P.el).animationName + ' / ' + getComputedStyle(P.el.querySelector('.hv-key') || P.el).transitionDuration };
  });
  await ctx.close();
}
// C. small viewports, read by eye
for (const [name, vp, kind, tab] of [['v1024x600_orrery', { width: 1024, height: 600 }, 'orrery', 'held'], ['v800x600_lab_tamper', { width: 800, height: 600 }, 'lab', 'tamper'],
  ['v1366x768_ward', { width: 1366, height: 768 }, 'ward', 'held'], ['v1280x720_census_find', { width: 1280, height: 720 }, 'census', 'find']]) {
  const { page, ctx, logs } = await newPage(vp);
  const info = await page.evaluate(async ([kind, tab]) => {
    open1(kind); P.setTab(tab, false);
    for (let i = 0; i < 30; i++) { await new Promise((ok) => requestAnimationFrame(ok)); P.tick(1 / 60); }
    const r = (sel) => { const e = P.el.querySelector(sel); if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.top), Math.round(b.height)]; };
    return { panel: r('.pbody') && [Math.round(P.el.getBoundingClientRect().height)], head: r('.hv-head'), tabs: r('.hv-tabs'), scroll: r('.hv-scroll'), foot: r('.hv-foot') };
  }, [kind, tab]);
  await page.screenshot({ path: path.join(OUT, name + '.png') });
  R[name] = { info, logs: logs.slice(0, 5) };
  await ctx.close();
}
await browser.close();
srv.close();
console.log(JSON.stringify(R, null, 1));
