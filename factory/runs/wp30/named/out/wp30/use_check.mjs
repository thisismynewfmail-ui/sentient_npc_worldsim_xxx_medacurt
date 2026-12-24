// Item 16 in the real browser: the crosshair on a machine's BODY (never its anchor block), the use key pressed: does its panel open?
//   node use_check.mjs <worktree> <data dir> <out dir> [port]     (founds a small labor hive; a world already in the data dir is loaded)
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import { createRequire } from 'node:module';
const [ROOT, data, out, port = '8874'] = process.argv.slice(2);
const { chromium } = createRequire(ROOT + '/tools/x.mjs')('playwright');
fs.mkdirSync(out, { recursive: true });
const base = `http://127.0.0.1:${port}`, sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const api = async (p, b) => (await fetch(base + '/api/' + p, b ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(b) } : {})).json();
const srv = spawn('python3', ['-B', 'main.py', '--no-browser', '--port', port, '--data', data], { cwd: ROOT, env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' }, stdio: ['ignore', 'inherit', 'inherit'] });
process.on('exit', () => srv.kill('SIGTERM'));
for (let i = 0; i < 300; i++) { try { await api('state'); break; } catch (e) { await sleep(200); } }
const have = ((await api('saves')).saves || [])[0];
if (have) await api('load', { dir: have.dir }); else await api('new', { name: 'Use', seed: '4242', size: 2048, party: false, start: 'town', player_name: 'Hand', world: { hollow: 'off' } });
for (;;) { const s = await api('state'); if (s.job && s.job.error) throw new Error(s.job.error); if (s.job && s.job.done && s.session) break; await sleep(500); }
const br = await chromium.launch({ channel: 'chromium', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-watchdog'] });
const page = await br.newPage({ viewport: { width: 960, height: 540 } });
const errs = []; page.on('pageerror', (e) => errs.push(String(e)));
await page.addInitScript(() => { try { localStorage.setItem('sentient_mature_ok', '1'); } catch (e) { /**/ } window.AudioContext = undefined; });
await page.goto(base + '/');
await page.waitForFunction(() => window.__boot && window.__boot.menu, null, { timeout: 180000 });
await page.evaluate(() => window.__boot.startGame());
await page.waitForFunction(() => window.__boot.game?.player?.ready, null, { timeout: 180000 });
await page.evaluate(() => window.__boot.game.link.send({ t: 'creative', on: true }));
if (!((await api('hollow/debug')).hives || []).length) await page.evaluate(() => window.__boot.game.link.send({ t: 'hollow_admin', op: 'hive_found', pos: [1349, 64, 1519], here: true, size: 'small', doctrine: 'labor' }));
let hive = null;
for (let i = 0; i < 200 && !hive; i++) { hive = ((await api('hollow/debug')).hives || [])[0]; if (!hive) await sleep(1500); }
console.log('hive', hive && hive.id, hive && hive.size);
await sleep(8000);
const dv = await api('hollow/devices?hive=' + hive.id);
const list = Array.isArray(dv) ? dv : dv.devices || Object.values(dv)[0];
const byKind = {};
for (const d of list) (byKind[d.kind] ||= []).push(d);
const rows = [];
for (const [kind, ds] of Object.entries(byKind)) {
  let row = null;
  for (const d of ds.slice(0, 3)) {
    const a = d.a || d.pos;
    row = await page.evaluate(async ({ a, kind }) => {
      const g = window.__boot.game, P = g.player, PH = await import('/js/physics.js'), wait = (ms) => new Promise((r) => setTimeout(r, ms));
      P.noclip = P.fly = true; P.vel = [0, 0, 0]; P.setPos([a[0] + 0.5, a[1] + 1, a[2] + 3.5]);
      let dev = null;
      for (let i = 0; i < 90 && !(dev && dev.vis && dev.pick.length && !g.world.loading.size); i++) { await wait(400); dev = g.hollow.devices.devAt(a[0], a[1], a[2]); }
      if (!dev || !dev.pick.length || !dev.vis) return { kind, why: 'not built or no body to pick' };
      // every spot round it a player could stand at: the crosshair on a part of the body where no block answers
      for (const b of dev.pick) for (const fy of [0.7, 0.4, 0.9]) {
        const lx = (b[0] + b[3]) / 2, lz = (b[2] + b[5]) / 2, y = dev.oy + b[1] + (b[4] - b[1]) * fy;
        const x = dev.ox + lx * dev.cos + lz * dev.sin, z = dev.oz - lx * dev.sin + lz * dev.cos;
        for (let r = 2; r <= 5; r += 1) for (let k = 0; k < 8; k++) {
          const px = x + Math.cos(k * Math.PI / 4) * r, pz = z + Math.sin(k * Math.PI / 4) * r, py = a[1] + 0.02;
          if (PH.collides(g.world, px, py, pz, 0.3, 1.75)) continue;
          P.setPos([px, py, pz]); P.vel = [0, 0, 0];
          const dx = x - px, dz = z - pz, dy = y - (py + 1.62);
          P.yaw = Math.atan2(-dx, -dz); P.pitch = Math.atan2(dy, Math.hypot(dx, dz));
          await wait(350);
          if (!P.devPick || P.devPick.pos.join() !== a.join()) continue;
          const block = P.target ? g.reg.blocks[g.world.get(P.target.x, P.target.y, P.target.z)]?.name : null;
          return { kind, a, spot: [px, py, pz].map((v) => +v.toFixed(1)), dist: +P.devPick.dist.toFixed(2), block, picked: P.devPick.kind };
        }
      }
      return { kind, a, why: 'no spot where the body alone is under the crosshair' };
    }, { a, kind });
    if (row.picked) break;
  }
  if (row.picked) {
    await page.evaluate(() => { const g = window.__boot.game; g.input.locked = true; g.input.uiMode = false; window.__opened = null;
      const H = g.hollow, f = H.openPanel; if (!H.__w) { H.__w = 1; H.openPanel = function (m) { window.__opened = [m.kind, m.pos]; return f.call(this, m); }; } });
    await page.keyboard.down('KeyE'); await sleep(500); await page.keyboard.up('KeyE');
    for (let i = 0; i < 20 && !row.opened; i++) { await sleep(250); row.opened = await page.evaluate(() => window.__opened); }
    if (kind === 'organ' || kind === 'loom') await page.screenshot({ path: `${out}/${kind}.png` });
    await page.evaluate(() => { const w = window.__boot.game.ui; if (w.closeAll) w.closeAll(); else if (w.closeTop) w.closeTop(); });
  }
  rows.push(row); console.log(JSON.stringify(row));
}
const tried = rows.filter((r) => r.picked), ok = tried.filter((r) => r.opened && r.opened[1].join() === r.a.join());
console.log(`${ok.length} of ${tried.length} kinds opened by their body; ${rows.length - tried.length} never under the crosshair by the body alone; page errors ${JSON.stringify(errs.slice(0, 5))}`);
await br.close(); process.exit(ok.length === tried.length && tried.length ? 0 : 1);
