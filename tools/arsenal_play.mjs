// The arsenal in the running game, for checking how it looks and plays:
//   * the Shock Stick in your hands (first person), idle and mid-jab with the current crackling between its prongs;
//   * prodding a real person in the arm: the current into them, their reaction (the arm locked rigid, shaking), the cry,
//     the paired burn left on their skin (a close-up), their fear;
//   * people holding the arsenal's weapons - a rifle shouldered, a pistol out in both hands, a minigun at the hip, a
//     sword, a prod - their hands on the grips, and others holstered on hips and backs;
//   * your own guns: a rifle aimed down its sights, a shotgun fired, reloading.
//
//   node tools/arsenal_play.mjs [--port 8798] [--out <dir>] [--seed 31] [--keep] [--only held,prod,holds,fp,inventory]
// (--only: just those scenes - they stand on their own, so several can run at once, each on its own --port)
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
const port = +(args.port || 8798);
const data = args.data ? path.resolve(args.data) : fs.mkdtempSync(path.join(os.tmpdir(), 'arsenal-play-'));
const out = path.resolve(args.out || path.join(ROOT, '.shots', 'arsenal'));
fs.mkdirSync(out, { recursive: true });
const base = `http://127.0.0.1:${port}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const W = 1280, H = 720;
const only = typeof args.only === 'string' ? args.only.split(',') : null;
const want = (scene) => !only || only.includes(scene);

async function api(p, body) {
  const r = await fetch(base + '/api/' + p, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {});
  return r.json();
}

async function main() {
  const srv = spawn('python3', ['main.py', '--no-browser', '--port', String(port), '--data', data], { cwd: ROOT, stdio: ['ignore', 'pipe', 'pipe'] });
  let log = '';
  srv.stdout.on('data', (d) => { log += d; });
  srv.stderr.on('data', (d) => { log += d; });
  const stop = () => { try { srv.kill('SIGTERM'); } catch (e) { /* gone */ } };
  process.on('exit', stop);
  for (let i = 0; i < 100; i++) { try { await api('state'); break; } catch (e) { await sleep(200); } }
  await api('settings', { llm: { enabled: false }, graphics: { max_fps: 10 } });
  await api('new', { name: 'Arsenal', seed: String(args.seed || 31), size: 2048, party: false, start: 'town', player_name: 'Tester' });
  for (;;) {
    const st = await api('state');
    if (st.job && st.job.error) throw new Error('world job failed: ' + st.job.error + '\n' + log.slice(-3000));
    if (st.job && st.job.done && st.session) break;
    await sleep(500);
  }
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-watchdog'] });
  const page = await browser.newPage({ viewport: { width: W, height: H } });
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') errors.push(m.type() + ': ' + m.text()); });
  page.on('pageerror', (e) => errors.push('pageerror: ' + String(e) + '\n' + (e.stack || '')));
  await page.addInitScript(() => { try { localStorage.setItem('sentient_mature_ok', '1'); } catch (e) { /* private mode */ } });
  await page.goto(base + '/');
  await page.waitForFunction(() => window.__boot && window.__boot.menu, null, { timeout: 120000 });
  await page.evaluate(() => window.__boot.startGame());
  await page.waitForFunction(() => window.__boot.game && window.__boot.game.player && window.__boot.game.player.ready, null, { timeout: 120000 });
  await page.evaluate(() => { const g = window.__boot.game; g.link.send({ t: 'creative', on: true }); g.link.send({ t: 'chat', text: '/time 11' }); });
  await sleep(2500);
  const closeWins = async () => { await sleep(500); await page.evaluate(() => { const g = window.__boot.game; if (g.ui.closeAll) g.ui.closeAll(); }); };
  const shot = async (name) => {
    // (every window shut first - but the inventory's own shot)
    await page.evaluate((nm) => { const g = window.__boot.game; if (g.ui.closeAll && nm !== '30_inventory') g.ui.closeAll(); }, name).catch(() => {});
    const f = path.join(out, name + '.png');
    await page.screenshot({ path: f, timeout: 240000 });
    console.log('wrote', f);
  };
  const waitChunks = async () => page.waitForFunction(() => {
    const g = window.__boot.game, w = g.world;
    const [cx, cz] = [Math.floor(g.player.pos[0]) >> 4, Math.floor(g.player.pos[2]) >> 4];
    let ok = 0, all = 0;
    for (let dx = -2; dx <= 2; dx++) for (let dz = -2; dz <= 2; dz++) { all++; const c = w.chunk(cx + dx, cz + dz); if (c && c.meshes.length && !c.dirty) ok++; }
    return ok >= all - 2;
  }, null, { timeout: 180000, polling: 500 }).catch(() => console.log('  (not every chunk meshed in time)'));
  await waitChunks();
  // ---- 1. the Shock Stick in hand (hotbar 7)
  const kit = await page.evaluate(() => {
    const g = window.__boot.game;
    g.selectHotbar(6);
    const it = g.inv.slots[6];
    return it ? { k: it.k, name: it.name, ld: it.ld, a: it.w && it.w.a } : null;
  });
  console.log('hotbar 7:', JSON.stringify(kit));
  // where we stand (out in the street): every later scene starts from here
  const home = await page.evaluate(() => { const p = window.__boot.game.player; return { pos: p.pos.slice(), yaw: p.yaw }; });
  const goHome = () => page.evaluate((h) => {
    const p = window.__boot.game.player;
    p.noclip = false; p.fly = false;
    p.setPos(h.pos); p.yaw = h.yaw; p.pitch = 0;
    p.renderViewmodel = Object.getPrototypeOf(p).renderViewmodel;
  }, home);
  await sleep(1500);
  await page.evaluate(() => { const ui = document.getElementById('ui'); if (ui) ui.style.visibility = 'visible'; });
  if (want('held')) await shot('01_shock_stick_held');
  // ---- 2. a person to prod: the nearest grown-up, brought in front of us
  const npc = !want('prod') ? null : await page.evaluate(() => {
    const g = window.__boot.game;
    let best = null;
    for (const e of g.entities.map.values()) {
      if (!e.last || e.last.type !== 'npc' || e.last.dead || (e.last.age || 30) < 20 || !e.model) continue;
      const d = Math.hypot(e.pos[0] - g.player.pos[0], e.pos[2] - g.player.pos[2]);
      if (!best || d < best.d) best = { id: e.id, d, name: e.last.name };
    }
    return best;
  });
  if (want('prod')) console.log('target:', JSON.stringify(npc));
  if (npc) {
    // bring them to us (out in the open where we stand), hold them there facing us (F6's Hold still), and stand at a
    // prod's length looking at them
    await page.evaluate((id) => window.__boot.game.link.send({ t: 'npc_admin', id, op: 'teleport_player' }), npc.id);
    await sleep(600);
    await page.evaluate((id) => window.__boot.game.link.send({ t: 'npc_admin', id, op: 'hold_still', secs: 90 }), npc.id);
    await closeWins();
    await sleep(1500);
    await page.evaluate((id) => {
      const g = window.__boot.game, e = g.entities.map.get(id);
      if (!e) return;
      const p = g.player;
      const dx = e.pos[0] - p.pos[0], dz = e.pos[2] - p.pos[2];
      const d = Math.hypot(dx, dz) || 1;
      // a prod's length off (1.6 blocks), square on
      p.setPos([e.pos[0] - dx / d * 1.6, p.pos[1], e.pos[2] - dz / d * 1.6]);
      p.vel = [0, 0, 0];
      p.yaw = Math.atan2(-dx, -dz);
      p.pitch = -0.18;
    }, npc.id);
    await sleep(1500);
    // the jab: through the player's own input path, aimed at their right hand (bare, as a forearm in a sleeve isn't)
    const r = await page.evaluate((id) => {
      const g = window.__boot.game, p = g.player, e = g.entities.map.get(id);
      if (!e) return 'gone';
      p.targetEnt = e;
      const held = p.heldItem();
      p.wvm.prod(true);
      const part = e.model && e.model.partAt ? e.model.partAt(p.camera.position.clone(), new (p.camera.position.constructor)(e.pos[0] - p.camera.position.x, e.pos[1] + 1.1 - p.camera.position.y, e.pos[2] - p.camera.position.z).normalize()) : null;
      g.link.send({ t: 'attack', id, part: 'r_hand', face: 0, u: 0.5, v: 0.5, aim: [e.pos[0], e.pos[1] + 0.8, e.pos[2]] });
      return { held: held && held.name, ld: held && held.ld, part };
    }, npc.id);
    console.log('prod:', JSON.stringify(r));
    console.log('placed:', JSON.stringify(await page.evaluate((id) => { const g = window.__boot.game, e = g.entities.map.get(id);
      return e ? { npc: e.pos.map((v) => +v.toFixed(2)), me: g.player.pos.map((v) => +v.toFixed(2)), anim: e.last.anim } : null; }, npc.id)));
    await sleep(70);
    await shot('02_prod_contact');
    await sleep(350);
    await shot('03_prod_reaction');
    await sleep(1200);
    // again, the chest: the whole body seizes
    await page.evaluate((id) => { const g = window.__boot.game; g.player.wvm.prod(true); g.link.send({ t: 'attack', id, part: 'chest', face: 0, u: 0.5, v: 0.4 }); }, npc.id);
    await sleep(220);
    await shot('04_prod_chest_convulse');
    await sleep(2500);
    // the mark: a close-up of the arm (third person: noclip camera beside them, no viewmodel)
    const mk = await page.evaluate((id) => {
      const g = window.__boot.game, e = g.entities.map.get(id), p = g.player;
      if (!e) return null;
      p.noclip = true; p.fly = true;
      const yaw = e.last.yaw || 0;
      // in front of them and a little to their right, the eye level with the right hand, looking straight at it (where
      // the model's own hand is: partPoint)
      const fx = -Math.sin(yaw), fz = -Math.cos(yaw), rx = Math.cos(yaw), rz = -Math.sin(yaw);
      const hp = e.model.partPoint ? e.model.partPoint('r_hand') : null;
      const at = hp ? [hp.x, hp.y, hp.z] : [e.pos[0] + rx * 0.35, e.pos[1] + 0.8, e.pos[2] + rz * 0.35];
      const eye = (p.camera.position.y - p.pos[1]) || 1.6;
      const cam = [at[0] + fx * 1.15 + rx * 0.55, at[1] + 0.45, at[2] + fz * 1.15 + rz * 0.55];   // (a little high: the arm's top and front)
      p.setPos([cam[0], cam[1] - eye, cam[2]]);
      p.vel = [0, 0, 0];
      p.yaw = Math.atan2(-(at[0] - cam[0]), -(at[2] - cam[2]));
      p.pitch = Math.atan2(at[1] - cam[1], Math.hypot(at[0] - cam[0], at[2] - cam[2]));
      g.player.renderViewmodel = () => {};
      const m = e.model, sk = m && m.skin;
      return { mk: e.last.mk, mkv: e.last.mkv, anim: e.last.anim, fl: e.last.fl, key: m && m._marksKey,
               skin: sk ? { canvas: !!sk.canvas, under: !!sk.under, clean: !!sk.clean, tex: !!sk.texture } : null };
    }, npc.id);
    console.log('marks:', JSON.stringify(mk));
    await sleep(1500);
    await shot('05_prod_burn_mark');
  }
  await goHome();
  await sleep(800);
  // ---- 3. people holding the arsenal: each given a weapon, drawn and held on us - one at a time, close up
  const people = !want('holds') ? [] : await page.evaluate(() => {
    const g = window.__boot.game, out = [];
    for (const e of g.entities.map.values()) if (e.last && e.last.type === 'npc' && !e.last.dead && (e.last.age || 30) >= 20 && e.model) out.push(e.id);
    return out.slice(1, 9);
  });
  const kinds = [['rifle', 'meridian'], ['pistol', 'scrap'], ['minigun', 'foundry'], ['sword', 'relic'], ['shotgun', 'oldworld'], ['raygun', 'hollow'],
    ['shockstick', 'foundry'], ['sniper', 'hollow']];
  for (let i = 0; i < people.length && i < kinds.length; i++) {
    const id = people[i];
    await goHome();
    await page.evaluate((id) => window.__boot.game.link.send({ t: 'npc_admin', id, op: 'teleport_player' }), id);
    await sleep(400);
    await page.evaluate(({ id, a, f }) => window.__boot.game.link.send({ t: 'npc_admin', id, op: 'arm', arch: a, faction: f, aim: true, secs: 14 }), { id, a: kinds[i][0], f: kinds[i][1] });
    await closeWins();
    await sleep(1800);
    const info = await page.evaluate(({ id }) => {
      const g = window.__boot.game, e = g.entities.map.get(id), p = g.player;
      if (!e) return null;
      p.noclip = true; p.fly = true;
      // three-quarter from their front right, a little above
      const yaw = (e.last.yaw || 0) - 0.75;
      const fx = -Math.sin(yaw), fz = -Math.cos(yaw);
      p.setPos([e.pos[0] + fx * 2.6, e.pos[1] + 0.25, e.pos[2] + fz * 2.6]);
      p.vel = [0, 0, 0];
      p.yaw = Math.atan2(-(e.pos[0] - p.pos[0]), -(e.pos[2] - p.pos[2]));
      p.pitch = -0.1;
      p.renderViewmodel = () => {};
      return { hw: e.last.hw, anim: e.last.anim, wst: e.last.wst, armed: !!(e.model && e.model.arms && e.model.arms.w) };
    }, { id });
    console.log('hold', kinds[i].join('/'), JSON.stringify(info));
    await sleep(1400);
    await shot('10_hold_' + kinds[i][0] + '_' + kinds[i][1]);
    // ... and firing: the shot as the server tells it, the effects stopped a fiftieth of a second in to be looked at
    if (info && info.hw && !['sword', 'shockstick'].includes(kinds[i][0])) {
      const fired = await page.evaluate(({ id }) => {
        const g = window.__boot.game, e = g.entities.map.get(id), A = g.arsenal;
        const sp = e && A.get(e.last.hw);
        if (!sp) return null;
        const yaw = e.last.yaw || 0, fx = -Math.sin(yaw), fz = -Math.cos(yaw);
        A.onFx({ t: 'fx', kind: 'shot', by: id, w: sp.id, a: sp.a, pc: sp.pc, dt: sp.st.dt, pel: sp.st.pel || 1, el: sp.el, beam: sp.st.beam, smoke: sp.st.smoke,
          from: [e.pos[0], e.pos[1] + 1.4, e.pos[2]], to: [e.pos[0] + fx * 9 + fz * 1.5, e.pos[1] + 1.3, e.pos[2] + fz * 9 - fx * 1.5], hit: true });
        const go = A.update;
        go.call(A, 0.02);
        A.update = () => {};
        window.__thaw = () => { A.update = go; };
        return { fx: A.fx.length, dt: sp.st.dt, pc: sp.pc };
      }, { id });
      console.log('  fires', JSON.stringify(fired));
      if (fired) { await sleep(250); await shot('11_fire_' + kinds[i][0] + '_' + kinds[i][1]); await page.evaluate(() => window.__thaw && window.__thaw()); }
    }
    // (off they go: the next has the street to themselves)
    await page.evaluate(({ id }) => { const g = window.__boot.game; g.link.send({ t: 'npc_admin', id, op: 'command', text: 'go home' }); }, { id });
  }
  await goHome();
  // ---- 4. your own guns: a rifle aimed down the sights, a shotgun fired, a reload
  for (const [a, f, name] of !want('fp') ? [] : [['rifle', 'meridian', '20_fp_rifle_ads'], ['shotgun', 'scrap', '21_fp_shotgun_fire'], ['pistol', 'neon', '22_fp_pistol_reload']]) {
    await page.evaluate(({ a, f }) => {
      const g = window.__boot.game;
      g.link.send({ t: 'admin', op: 'give', k: 'wpn_' + a });
      void f;
    }, { a, f });
    await sleep(1200);
    await page.evaluate(() => {
      const g = window.__boot.game, p = g.player;
      p.renderViewmodel = Object.getPrototypeOf(p).renderViewmodel;
      p.noclip = false; p.fly = false;
      // the newest weapon into hand (into the hotbar's first slot)
      let idx = -1;
      g.inv.slots.forEach((s, i) => { if (s && s.w && s.w.a !== 'shockstick' && s.w.a !== 'knife' && i !== 0) idx = i; });
      if (idx > 0) g.link.send({ t: 'inv', op: 'xfer', a: 'i:' + idx, b: 'i:0' });
      g.selectHotbar(0);
      p.pitch = 0.02;
    });
    await sleep(1500);
    if (name.includes('ads')) {
      await page.evaluate(() => { const p = window.__boot.game.player; p.ads = true; p._forceAds = true; const orig = p._arsenalInput.bind(p); p._arsenalInput = (dt, held, input) => { const r = orig(dt, held, input); p.ads = true; return r; }; });
      await sleep(900);
      await shot(name);
      await page.evaluate(() => { const p = window.__boot.game.player; delete p._arsenalInput; p.ads = false; });
    } else if (name.includes('fire')) {
      await page.evaluate(() => {
        const g = window.__boot.game, p = g.player, it = p.heldItem();
        if (it && it.w) { it.ld = Math.max(1, it.ld || 0); const res = p._fireRays(it.w.st); p.wvm.fire({ rec: it.w.st.rec, casing: 'shell' }); g.arsenal.localShot(p, it.w, res); }
      });
      await sleep(70);
      await shot(name);
    } else {
      await page.evaluate(() => { const p = window.__boot.game.player; p.wvm.reload(2.0); });
      await sleep(500);
      await shot(name);
    }
  }
  // ---- 5. the inventory: the icons and a weapon's card
  if (want('inventory')) {
  await page.evaluate(() => { const g = window.__boot.game; g.player.renderViewmodel = () => {}; g.input.unlock && g.input.unlock(); });
  await page.evaluate(() => { const g = window.__boot.game; g.input.emit('action', 'inventory', {}); });
  await sleep(1200);
  // a weapon's card: hover the shock stick's slot
  await page.evaluate(() => {
    const g = window.__boot.game;
    const it = g.inv.slots.find((s) => s && s.w && s.w.a === 'shockstick');
    if (it) g.ui.showTip(it, undefined, document.body);
    const t = document.getElementById('tooltip');
    if (t) { t.style.left = '900px'; t.style.top = '120px'; }
  });
  await sleep(400);
  await shot('30_inventory');
  }
  const errs = [...new Set(errors)].filter((e) => !/favicon|AudioContext|THREE.WebGLRenderer: Context Lost/.test(e));
  if (errs.length) console.log('browser messages:\n  ' + errs.slice(0, 30).join('\n  '));
  await browser.close();
  // (the server saves as it goes down: its folder is taken away once it has)
  const gone = new Promise((r) => { srv.once('exit', r); setTimeout(r, 15000); });
  stop();
  await gone;
  if (!args.keep && !args.data) fs.rmSync(data, { recursive: true, force: true, maxRetries: 8, retryDelay: 250 });
  process.exit(0);
}
main().catch((e) => { console.error(e); process.exit(1); });
