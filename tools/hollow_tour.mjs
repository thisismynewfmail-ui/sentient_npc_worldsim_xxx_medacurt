// A screenshot tour of a live hive of the Hollow (sentient/hollow/, docs/hollow.md), for checking how it all looks in the
// real game: the compound from the air by day and by night, the gate, the landing pad, the underground factory and its
// belt, every kind of device from the front (an occupied one where there is), the racks, the organ, the gallery, the
// pens, the hive's people - and a harrow-ship called over it.
//
//   node tools/hollow_tour.mjs --data <dir> [--seed 4242] [--port 8792] [--out <dir>] [--keep] [--fps 6] [--only frame,berth]
//
// Starts the server on its own port with its own data folder, creates a world with the option "The Hollow: always" (or
// loads the one there), waits for a hive to grow, asks the server where its devices are (GET /api/hollow/devices) and
// flies the camera (noclip) to each, waiting until the chunks around are meshed.  Browser errors are listed at the end.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const TOOL = 'hollow_tour';
const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => {
  if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]);
  return a;
}, []));
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

// ---------------------------------------------------------------------------------------------- output paths (CLIENT 10.1)
// Everything this tool writes goes outside the repository: the world (--data, required) and the shots (--out, default
// <data>/shots), resolved against the working directory and through any symlink, may not be the repository's root or under
// it - this checkout's, and for a worktree its main checkout's too (every folder above holding a .git). One inside: exit 2
// with a one-line reason, before anything is written. --dry-run prints the paths and stops.
function realOf(p) {
  let cur = path.resolve(p);
  const rest = [];
  for (;;) {
    try { return path.join(fs.realpathSync(cur), ...rest); } catch (e) { /* not there yet: its nearest existing folder */ }
    const up = path.dirname(cur);
    if (up === cur) return path.resolve(p);
    rest.unshift(path.basename(cur));
    cur = up;
  }
}
function repoRoots() {
  const out = [realOf(ROOT)];
  for (let d = path.dirname(out[0]); d !== path.dirname(d); d = path.dirname(d)) if (fs.existsSync(path.join(d, '.git'))) out.push(d);
  return out;
}
function insideRepo(p) {
  const r = realOf(p);
  return repoRoots().find((R) => { const rel = path.relative(R, r); return rel === '' || (!rel.startsWith('..') && !path.isAbsolute(rel)); }) || null;
}
function guardPaths(named) {
  for (const [what, p] of named) {
    const R = insideRepo(p);
    if (R) { process.stderr.write(`${TOOL}: refused: the ${what} ${p} lies inside the repository (${R}); give a path outside it\n`); process.exit(2); }
  }
}
if (typeof args.data !== 'string') { process.stderr.write(`${TOOL}: refused: --data <dir> is required (the world is written there; outside the repository)\n`); process.exit(2); }
const data = path.resolve(args.data);
const out = path.resolve(typeof args.out === 'string' ? args.out : path.join(data, 'shots'));
guardPaths([['data dir', data], ['out dir', out]]);
console.log('data: ' + data);
console.log('out: ' + out);
if (args['dry-run']) process.exit(0);
const { chromium } = createRequire(import.meta.url)('playwright');
const port = +(args.port || 8792);
const W = +(args.width || 1280), H = +(args.height || 720);
fs.mkdirSync(out, { recursive: true });
const base = `http://127.0.0.1:${port}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];
const only = args.only ? String(args.only).split(',') : null;

async function api(p, body) {
  const r = await fetch(base + '/api/' + p, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {});
  return r.json();
}

// a camera `back` blocks out from point p along facing f (looking back at p), `up` above it, pitched a little down
function facing(p, f, back, up, pitch) {
  const [dx, dz] = DIRS[f & 3];
  return { pos: [p[0] + 0.5 + dx * back, p[1] + up, p[2] + 0.5 + dz * back], yaw: Math.atan2(dx, dz), pitch: pitch === undefined ? -0.12 : pitch };
}

async function main() {
  const srv = spawn('python3', ['-B', 'main.py', '--no-browser', '--port', String(port), '--data', data], { cwd: ROOT, stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
  let log = '';
  srv.stdout.on('data', (d) => { log += d; });
  srv.stderr.on('data', (d) => { log += d; });
  const stop = () => { try { srv.kill('SIGTERM'); } catch (e) { /* gone */ } };
  process.on('exit', stop);
  for (let i = 0; i < 150; i++) { try { await api('state'); break; } catch (e) { await sleep(200); } }
  const saves = (await api('saves')).saves || [];
  const name = args.world || 'HollowTour';
  const have = saves.find((s) => s.name === name);
  const t0 = Date.now();
  if (have) await api('load', { dir: have.dir });
  else await api('new', { name, seed: String(args.seed || 4242), size: 2048, party: false, start: 'town', player_name: 'Camera', world: { hollow: 'always' } });
  for (;;) {
    const st = await api('state');
    if (st.job && st.job.error) throw new Error('world job failed: ' + st.job.error + '\n' + log.slice(-3000));
    if (st.job && st.job.done && st.session) break;
    await sleep(500);
  }
  console.log(`world ready in ${((Date.now() - t0) / 1000).toFixed(1)}s`);
  if (args.fps) await api('settings', { graphics: { max_fps: +args.fps } });
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
    '--disable-gpu-watchdog'] });
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: +(args.scale || 1) });
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.addInitScript(() => { try { localStorage.setItem('sentient_mature_ok', '1'); } catch (e) { /* private mode */ } });
  await page.goto(base + '/');
  await page.waitForFunction(() => window.__boot && window.__boot.menu, null, { timeout: 120000 });
  await page.evaluate(() => window.__boot.startGame());
  await page.waitForFunction(() => window.__boot.game && window.__boot.game.player && window.__boot.game.player.ready, null, { timeout: 120000 });
  await page.evaluate(() => window.__boot.game.link.send({ t: 'creative', on: true }));
  // the hive: grown a few seconds into the world
  let hv = null;
  for (let i = 0; i < 120 && !(hv && hv.hive); i++) { hv = await api('hollow/devices').catch(() => null); if (!(hv && hv.hive)) await sleep(1000); }
  if (!hv || !hv.hive) throw new Error('no hive grew');
  console.log(`hive ${hv.hive} "${hv.name}" at ${hv.x},${hv.y},${hv.z} (rot ${hv.rot}), ${hv.devices.length} devices`);
  const a = hv.a || {};
  const shots = [];
  const add = (s) => { if (!only || only.includes(s.tag || s.name)) shots.push(s); };
  const c = [hv.x, hv.y, hv.z];
  add({ name: 'air_day', pos: [c[0] + 0.5, c[1] + 48, c[2] + 70], yaw: 0, pitch: -0.62, hour: 12, tag: 'air' });
  add({ name: 'air_night', pos: [c[0] + 0.5, c[1] + 48, c[2] + 70], yaw: 0, pitch: -0.62, hour: 23, tag: 'air' });
  if (a.gate_out) {
    // outside the gate, a little back from it, looking at the hive's middle (whatever way the hive is turned)
    const gx = a.gate_out[0] + 0.5, gz = a.gate_out[2] + 0.5, ox = gx - (c[0] + 0.5), oz = gz - (c[2] + 0.5), ol = Math.hypot(ox, oz) || 1;
    add({ name: 'gate', pos: [gx + ox / ol * 9, a.gate_out[1] + 3.2, gz + oz / ol * 9], yaw: Math.atan2(ox, oz), pitch: -0.08, hour: 17, tag: 'gate' });
  }
  if (a.pad) add({ name: 'pad', pos: [a.pad[0] + 0.5, a.pad[1] + 9, a.pad[2] + 16], yaw: 0, pitch: -0.45, hour: 21, tag: 'pad' });
  // the devices: one shot per kind, the occupied one first
  const byKind = {};
  for (const d of hv.devices) (byKind[d.kind] = byKind[d.kind] || []).push(d);
  const CAM = { berth: [3.2, 0.85, -0.12], frame: [3.0, 1.7, -0.1], cocoon: [2.8, 1.7, -0.05], loom: [2.4, 1.8, -0.25], memory: [2.6, 1.9, -0.3],
    cradle: [3.4, -2.6, -0.12], organ: [3.4, 2.0, 0.0], dynamo: [7.0, -0.4, 0.05], maw: [6.0, 2.2, -0.05], echo: [1.7, 1.6, -0.25], vine: [5.5, 1.2, -0.05],
    skinvat: [2.6, 1.6, -0.15], rest: [2.6, 1.6, -0.1], nexus: [4.0, 2.4, -0.25] };
  for (const [kind, list] of Object.entries(byKind)) {
    // an occupied one (for a rack, the bottom tier: seen level from the aisle, through the pod's glass foot end)
    const occ = list.filter((x) => x.occ && x.occ.length).sort((p, q) => (kind === 'berth' ? p.a[1] - q.a[1] : q.a[1] - p.a[1]));
    const d = occ[0] || list[0];
    const [back, up, pitch] = CAM[kind] || [3, 1.7, -0.1];
    if (kind === 'maw' && d.stand) {
      // the arch stands inside its hood: from the Keeper's stand, a little back from the arch, looking at it
      const ox = d.stand[0] - d.a[0], oz = d.stand[2] - d.a[2], ol = Math.hypot(ox, oz) || 1;
      add({ name: 'dev_maw', pos: [d.stand[0] + 0.5 + ox / ol * 2.5, d.stand[1] + 2.0, d.stand[2] + 0.5 + oz / ol * 2.5],
        yaw: Math.atan2(ox, oz), pitch: -0.05, hour: 13, tag: kind, wait: 4 });
      continue;
    }
    add({ name: 'dev_' + kind, ...facing(d.a, d.f, back, up, pitch), hour: 13, tag: kind, wait: 4 });   // (in front of whoever it holds)
  }
  if (byKind.berth) {
    const d = byKind.berth[0];
    add({ name: 'racks_aisle', ...facing(d.a, d.f, 5.5, 2.4, -0.2), hour: 13, tag: 'berth' });
  }
  if (byKind.frame && a.belts && a.belts.length) {
    const b = a.belts[Math.floor(a.belts.length / 2)];
    add({ name: 'hall_belt', pos: [b[0] + 0.5, b[1] + 4.5, b[2] + 6.5], yaw: 0, pitch: -0.35, hour: 13, tag: 'frame' });
  }
  if (hv.stands && hv.stands.length) {
    const st = hv.stands[0];
    add({ name: 'gallery', pos: [st[0] + 0.5, st[1] + 2.2, st[2] + 5.5], yaw: 0, pitch: -0.1, hour: 13, tag: 'gallery', wait: 4 });
  }
  if (hv.pens && hv.pens.length) {
    const pn = hv.pens.find((p) => p.surface) || hv.pens[0];
    if (pn.outside) add({ name: 'pen', pos: [pn.outside[0] + 0.5, pn.outside[1] + 2.2, pn.outside[2] + 0.5], yaw: 0, pitch: -0.25, hour: 16, tag: 'pen' });
  }
  if (a.pad) {
    add({ name: 'ufo_sky', pos: [a.pad[0] + 0.5, a.pad[1] + 4, a.pad[2] + 40], yaw: 0, pitch: 0.25, hour: 22.5, tag: 'ufo', wait: 9,
      send: [{ t: 'hollow_admin', op: 'ufo_fly', pos: [a.pad[0] + 20, a.pad[2] + 10] }] });
  }
  for (const s of shots) {
    await page.evaluate(({ p, yaw, pitch, hour }) => {
      const g = window.__boot.game;
      g.player.noclip = true;
      g.player.fly = true;
      g.player.renderViewmodel = () => {};
      g.player.setPos(p);
      g.player.vel = [0, 0, 0];
      g.player.yaw = yaw;
      g.player.pitch = pitch;
      if (hour !== undefined) g.link.send({ t: 'chat', text: '/time ' + hour });
      const ui = document.getElementById('ui');
      if (ui) ui.style.visibility = 'hidden';
    }, { p: s.pos, yaw: s.yaw || 0, pitch: s.pitch || 0, hour: s.hour });
    const tw = Date.now();
    await page.waitForFunction(() => {
      const g = window.__boot.game, w = g.world;
      const [cx, cz] = [Math.floor(g.player.pos[0]) >> 4, Math.floor(g.player.pos[2]) >> 4];
      let ok = 0, all = 0;
      for (let dx = -3; dx <= 3; dx++) for (let dz = -3; dz <= 3; dz++) { all++; const ch = w.chunk(cx + dx, cz + dz); if (ch && ch.meshes.length && !ch.dirty) ok++; }
      return ok >= all - 2 && w.loading.size === 0;
    }, null, { timeout: 180000, polling: 500 }).catch(() => console.log('  (not every chunk meshed in time)'));
    if (s.send) await page.evaluate((msgs) => { const g = window.__boot.game; for (const m of msgs) g.link.send(m); }, s.send);
    await sleep((s.wait || 3) * 1000);
    await page.evaluate(({ p, yaw, pitch }) => { const g = window.__boot.game; g.player.setPos(p); g.player.yaw = yaw; g.player.pitch = pitch; if (g.env.settle) g.env.settle(); },
      { p: s.pos, yaw: s.yaw || 0, pitch: s.pitch || 0 });
    await sleep(500);
    await page.evaluate(() => {
      const g = window.__boot.game;
      g.scene.traverse((o) => { if ((o.isLine || o.isLineSegments) && o.visible && !o.userData.keepInShots) o.visible = false; });
      if (g.player.outline) g.player.outline.visible = false;
    });
    const seen = await page.evaluate(() => {
      const g = window.__boot.game, out = { npcs: 0, held: 0, aliens: 0, ufo: 0, models: 0 };
      for (const e of g.entities.map.values()) {
        const s = e.last || {};
        if (e.type === 'ufo') out.ufo++;
        if (e.type !== 'npc') continue;
        out.npcs++;
        if (e.model) out.models++;
        if (s.hold) out.held++;
        if (s.al) out.aliens++;
      }
      return out;
    }).catch(() => null);
    const file = path.join(out, s.name + '.png');
    await page.screenshot({ path: file, timeout: 240000 });
    console.log(`${file}  (${((Date.now() - tw) / 1000).toFixed(1)}s)${seen ? '  ' + JSON.stringify(seen) : ''}`);
  }
  if (errors.length) console.log('browser errors:\n  ' + [...new Set(errors)].slice(0, 30).join('\n  '));
  else console.log('no browser errors');
  await browser.close();
  if (!args.keep) {
    await api('quit', {}).catch(() => null);
    await sleep(500);
  }
  stop();
  process.exit(0);
}

main().catch((e) => { console.error(e); process.exit(1); });
