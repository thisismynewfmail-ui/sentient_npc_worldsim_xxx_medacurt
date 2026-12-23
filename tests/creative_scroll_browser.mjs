// The creative (F4) palette keeps its scroll position when you take an item:
//
//   node tests/creative_scroll_browser.mjs [--port 8831] [--data <dir>] [--keep] [--shots <dir>]   (5-10 minutes)
//
// Starts the server on its own port with its own data folder, makes one small world (or reuses it with --data),
// enters it by a double click on Continue, turns creative mode on and checks, in real play:
//   * the F4 inventory's right-hand palette is scrollable (its group overflows the box);
//   * scrolling it down and then CLICKING a tile (which re-renders the whole inventory window) leaves the palette
//     exactly where it was scrolled, at the top and at the bottom of the list;
//   * no browser console errors.
// Prints ok / FAIL lines and exits 1 on a failure. Uses the full Chromium (new headless) when it is installed.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { createRequire } from 'node:module';

const { chromium } = createRequire(import.meta.url)('playwright');
const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => {
  if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]);
  return a;
}, []));
const ROOT = path.dirname(path.dirname(new URL(import.meta.url).pathname));
const port = +(args.port || 8831);
const data = path.resolve(args.data || fs.mkdtempSync(path.join(os.tmpdir(), 'cscroll-')));
const shots = args.shots ? path.resolve(args.shots) : null;
if (shots) fs.mkdirSync(shots, { recursive: true });
const base = `http://127.0.0.1:${port}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const FAILS = [];
const check = (ok, what) => { console.log((ok ? 'ok   ' : 'FAIL ') + what); if (!ok) FAILS.push(what); };
const t0 = Date.now();
const note = (s) => console.log(`     [${((Date.now() - t0) / 1000).toFixed(0)}s] ${s}`);

async function api(p, body) {
  const r = await fetch(base + '/api/' + p, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {});
  return r.json();
}
async function waitWorld() {
  for (;;) {
    const st = await api('state');
    if (st.job && st.job.error) throw new Error('world job failed: ' + st.job.error);
    if (st.job && st.job.done && st.session) return st;
    await sleep(500);
  }
}
async function ensureWorld(name, seed) {
  const saves = (await api('saves')).saves || [];
  const have = saves.find((s) => s.name === name);
  if (have) { await api('load', { dir: have.dir }); await waitWorld(); return have.dir; }
  const r = await api('new', { name, seed: String(seed), size: 2048, party: false, start: 'town', player_name: 'Tester' });
  await waitWorld();
  return r.dir;
}

async function main() {
  const srv = spawn('python3', ['main.py', '--no-browser', '--port', String(port), '--data', data], { cwd: ROOT, stdio: ['ignore', 'pipe', 'pipe'] });
  let log = '';
  srv.stdout.on('data', (d) => { log += d; });
  srv.stderr.on('data', (d) => { log += d; });
  const stopSrv = () => { try { srv.kill('SIGTERM'); } catch (e) { /* gone */ } };
  process.on('exit', stopSrv);
  for (let i = 0; i < 150; i++) { try { await api('state'); break; } catch (e) { await sleep(200); } }
  const dirA = await ensureWorld('Scroll A', 4444);
  note('world ready');
  await api('settings', { graphics: { max_fps: 8, view_distance: 3, clouds: false, cloud_shadows: false, weather_particles: false, ambient_particles: false, glow: false } });

  let browser;
  const launchArgs = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-accelerated-2d-canvas'];
  try { browser = await chromium.launch({ channel: 'chromium', args: launchArgs }); } catch (e) { browser = await chromium.launch({ args: launchArgs }); }
  const page = await browser.newPage({ viewport: { width: 960, height: 540 } });
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error' && !/Failed to load resource|Pointer Lock/.test(m.text())) errors.push(m.text()); });
  page.on('pageerror', (e) => { const s = String(e.stack || e); if (!/Pointer Lock/.test(s)) errors.push(s); });
  page.on('response', (r) => { if (r.status() >= 400 && !r.url().endsWith('/favicon.ico') && !(r.status() === 404 && r.url().includes('/chunk?'))) errors.push('HTTP ' + r.status() + ' ' + r.url()); });
  const G = (fn, arg) => page.evaluate(fn, arg);
  const send = (m) => G((m) => window.__boot.game.link.send(m), m);

  try {
    await page.addInitScript(() => { try { localStorage.setItem('sentient_mature_ok', '1'); } catch (e) { /* private mode */ } });
    await page.goto(base + '/');
    await page.waitForFunction(() => window.__boot && window.__boot.menu && document.querySelector('#menu button'), null, { timeout: 180000 });
    await page.locator('button', { hasText: 'Continue' }).dblclick();
    await page.waitForFunction(() => window.__boot.game && window.__boot.game.player && window.__boot.game.player.ready, null, { timeout: 180000 });
    await sleep(3000);
    await send({ t: 'creative', on: true });
    await send({ t: 'admin', op: 'time', hour: 12, forward: false });
    await sleep(1500);

    // ---- open the inventory (Tab): in creative mode its right-hand column is the palette
    await page.keyboard.press('Tab');
    await page.waitForFunction(() => document.querySelector('.creative-grid'), null, { timeout: 30000, polling: 200 });
    const g1 = await G(() => {
      const el = document.querySelector('.creative-grid');
      return { found: !!el, tiles: el ? el.children.length : 0, sh: el ? el.scrollHeight : 0, ch: el ? el.clientHeight : 0 };
    });
    check(g1.found && g1.tiles > 0, 'the F4 palette opened with items in it (' + g1.tiles + ' tiles)');
    check(g1.sh > g1.ch, 'the palette is scrollable (content ' + g1.sh + 'px in a ' + g1.ch + 'px box)');

    // ---- scroll it down, take an item (a re-render), and the scroll must survive
    const mid = await G(() => {
      const el = document.querySelector('.creative-grid');
      el.scrollTop = Math.floor((el.scrollHeight - el.clientHeight) / 2);
      return el.scrollTop;
    });
    check(mid > 0, 'the palette scrolled down to ' + mid + 'px');
    await G(() => { const t = document.querySelectorAll('.creative-grid .slot')[6]; t && t.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, button: 0 })); });
    await sleep(1200);
    const after = await G(() => { const el = document.querySelector('.creative-grid'); return { top: el.scrollTop, tiles: el.children.length }; });
    check(after.tiles === g1.tiles, 'the palette kept its tiles through the re-render (' + after.tiles + ')');
    check(after.top === mid, 'the palette is STILL scrolled to ' + after.top + 'px after taking an item (was ' + mid + 'px)');
    if (shots) { await G(() => { document.getElementById('ui').style.visibility = 'visible'; }); await page.screenshot({ path: path.join(shots, 'scroll_mid.png') }); }

    // ---- the same at the very bottom of the list
    const bot = await G(() => { const el = document.querySelector('.creative-grid'); el.scrollTop = el.scrollHeight; return el.scrollTop; });
    check(bot > mid, 'the palette scrolled to the bottom (' + bot + 'px)');
    await G(() => { const s = document.querySelectorAll('.creative-grid .slot'); const t = s[s.length - 1]; t && t.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, button: 0 })); });
    await sleep(1200);
    const afterB = await G(() => ({ top: document.querySelector('.creative-grid').scrollTop }));
    check(afterB.top === bot, 'the palette is STILL at the bottom (' + afterB.top + 'px) after taking an item');

    check(errors.length === 0, 'no browser console errors (' + JSON.stringify(errors.slice(0, 4)) + ')');
  } catch (e) {
    check(false, 'probe threw: ' + (e && e.stack ? e.stack.split('\n').slice(0, 3).join(' | ') : e));
  }

  const nfail = FAILS.length;
  console.log(nfail ? `\n${nfail} FAILED` : '\nALL OK');
  if (!args.keep) { try { await browser.close(); } catch (e) { /* gone */ } stopSrv(); }
  process.exit(nfail ? 1 : 0);
}
main();
