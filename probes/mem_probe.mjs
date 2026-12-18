// Real server + real browser, test_hud's world; after the game is ready, ask for creative and record the socket traffic.
// node browser_probe.mjs <ROOT> <DATA> <PORT>
import { createRequire } from 'node:module';
const { chromium } = createRequire('/opt/node-tools/node_modules/')('playwright');
import { spawn } from 'child_process';
const [ROOT, DATA, PORT] = process.argv.slice(2);
const base = 'http://127.0.0.1:' + PORT;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const api = async (p, body) => (await fetch(base + '/api/' + p, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {})).json();
const srv = spawn('python3', ['-B', 'main.py', '--no-browser', '--port', PORT, '--data', DATA], { cwd: ROOT, stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
let srvLog = ''; srv.stdout.on('data', (d) => { srvLog += d; }); srv.stderr.on('data', (d) => { srvLog += d; });
const out = { errors: [], sent: [], recv: {}, closes: [], timeline: [] };
let browser = null;
try {
  for (let i = 0; i < 150; i++) { try { await api('state'); break; } catch (e) { await sleep(200); } }
  await api('new', { name: 'Hud', seed: '4242', size: 2048, party: true, start: 'town', player_name: 'Tester' });
  for (;;) { const st = await api('state'); if (st.job && st.job.done && st.session) break; await sleep(500); }
  await api('settings', { graphics: { max_fps: 20, view_distance: 2, clouds: false, sun_shadows: false, cloud_shadows: false, glow: false, ambient_particles: false, weather_particles: false, ground_fx: false, npc_detail: 'low' } });
  browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') out.errors.push(m.type() + ': ' + m.text().slice(0, 300)); });
  page.on('pageerror', (e) => out.errors.push('pageerror: ' + String(e.stack || e).slice(0, 600)));
  let watch = false;
  page.on('websocket', (ws) => {
    out.timeline.push('ws open ' + ws.url());
    ws.on('framesent', (f) => { try { const m = JSON.parse(f.payload); if (watch || m.t !== 'look') out.sent.push(m.t + (m.t === 'creative' ? JSON.stringify(m) : '')); } catch (e) { /* binary */ } });
    ws.on('framereceived', (f) => { if (!watch) return; try { const m = JSON.parse(f.payload); out.recv[m.t] = (out.recv[m.t] || 0) + 1; if (m.t === 'hud') out.lastHudCreative = m.hud && m.hud.creative; } catch (e) { /* binary */ } });
    ws.on('close', () => out.closes.push('ws close at ' + Date.now()));
  });
  await page.addInitScript(() => { try { localStorage.setItem('sentient_mature_ok', '1'); } catch (e) { /* */ } window.AudioContext = undefined; window.webkitAudioContext = undefined; });
  await page.goto(base);
  await page.waitForFunction(() => window.__boot && window.__boot.menu && document.querySelector('#menu .menu-btns'), null, { timeout: 180000 });
  await page.evaluate(() => window.__boot.startGame());
  await page.waitForFunction(() => window.__boot.game && window.__boot.game.player && window.__boot.game.player.ready && window.__boot.game.hud, null, { timeout: 180000 });
  await sleep(4000);
  const { execSync } = await import('child_process');
  const rss = () => { try { const o = execSync("ps -eo rss,args | grep -E 'chrome|main.py' | grep -v grep", { encoding: 'utf8' });
    let ch = 0, py = 0; for (const l of o.trim().split('\n')) { const kb = parseInt(l.trim().split(/\s+/)[0], 10) || 0; if (l.includes('main.py')) py += kb; else ch += kb; }
    return [Math.round(ch / 1024), Math.round(py / 1024)]; } catch (e) { return [-1, -1]; } };
  out.mem = [['ready', ...rss()]];
  await page.setViewportSize({ width: 1600, height: 900 });
  for (let i = 1; i <= 16; i++) { await sleep(5000); out.mem.push([i * 5 + 's@1600', ...rss()]); }
  out.before = await page.evaluate(() => ({ creative: window.__boot.game.creative, linkOpen: !!(window.__boot.game.link && (window.__boot.game.link.ws || {}).readyState === 1), modals: [...document.querySelectorAll('.win, .modal, .dialog')].filter((e) => e.offsetParent).map((e) => e.id || e.className).slice(0, 8) }));
  watch = true; out.sent = [];
  await page.evaluate(() => window.__boot.game.link.send({ t: 'creative', on: true }));
  const t0 = Date.now();
  let ok = false;
  for (let i = 0; i < 40; i++) { await sleep(500); if (await page.evaluate(() => window.__boot.game.creative)) { ok = true; break; } }
  out.creativeAfter = ok ? (Date.now() - t0) + ' ms' : 'NEVER (20 s)';
  out.after = await page.evaluate(() => ({ creative: window.__boot.game.creative, hudCreative: window.__boot.game.hud && window.__boot.game.hud.creative, linkState: (window.__boot.game.link && window.__boot.game.link.ws) ? window.__boot.game.link.ws.readyState : 'no ws' }));
} catch (e) {
  out.fatal = String(e.stack || e).slice(0, 800);
} finally {
  if (browser) await browser.close().catch(() => null);
  try { srv.kill('SIGTERM'); } catch (e) { /* */ }
  out.srvTail = srvLog.slice(-1500);
  console.log(JSON.stringify(out, null, 1));
  process.exit(0);
}
