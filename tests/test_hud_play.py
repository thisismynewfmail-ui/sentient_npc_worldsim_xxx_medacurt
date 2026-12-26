"""The HUD at play: what you hold, what you look at, what you carry in capsules, saving in between, and looking on while another browser
plays (web/js/player.js, game.js, ui.js, panels.js).  A real server and a headless browser; needs Node.js and Playwright.

    python tests/test_hud_play.py [--shots=DIR]

  * a block in the hand is the block itself (blockmodel.js; test_held_blocks.py goes through all of them), upright in the view whatever way
    the arm points, with no black on it that its textures do not have; and so in somebody else's hand;
  * whatever one can use has the four green marks round it and no black outline, a plain block the outline and no marks - never both, never
    neither - and what grows is no machine of a works, though both are called "plant"; a door and a bed are marked whole;
  * the capsules are creative mode's: out of it their rack is put away, whoever is in it, and there again with the next F4;
  * "Save world" in the pause menu shuts it at once, as Resume does, and says when the world is saved;
  * another browser comes in: this one is told so, has no controls, sees where the other one goes, takes over with one key, and gets the
    controls back when the other one leaves; when the world is closed from there it goes back to the menu.
"""
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return bool(ok)


JS = r"""
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.cwd() + '/')('playwright');
const [ROOT, DATA, PORT, SHOTS] = process.argv.slice(2), base = 'http://127.0.0.1:' + PORT, sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const api = async (p, body) => (await fetch(base + '/api/' + p, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {})).json();
const out = { errors: [] }, srv = spawn('python3', ['main.py', '--no-browser', '--port', PORT, '--data', DATA], { cwd: ROOT, stdio: ['ignore', 'pipe', 'pipe'] });
let log = ''; srv.stdout.on('data', (d) => { log += d; }); srv.stderr.on('data', (d) => { log += d; }); const stopAll = () => { try { srv.kill('SIGTERM'); } catch (e) { /* gone */ } }; process.on('exit', stopAll);
let browser = null;
try {
  for (let i = 0; i < 150; i++) { try { await api('state'); break; } catch (e) { await sleep(200); } }
  await api('new', { name: 'Play', seed: '4242', size: 2048, party: true, start: 'town', player_name: 'Tester' });
  for (;;) { const st = await api('state'); if (st.job && st.job.error) throw new Error('world: ' + st.job.error); if (st.job && st.job.done && st.session) break; await sleep(400); }
  await api('settings', { graphics: { max_fps: 20, view_distance: 2, clouds: false, sun_shadows: false, cloud_shadows: false, glow: false, ambient_particles: false, weather_particles: false, ground_fx: false, npc_detail: 'low' }, gameplay: { autosave_minutes: 0 } });
  browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  page.on('console', (m) => { if (m.type() === 'error') out.errors.push(m.text()); }); page.on('pageerror', (e) => out.errors.push('pageerror: ' + String(e.stack || e)));
  await page.addInitScript(() => { try { localStorage.setItem('sentient_mature_ok', '1'); } catch (e) { /* private mode */ } window.AudioContext = undefined; window.webkitAudioContext = undefined; });
  const G = (fn, arg) => page.evaluate(fn, arg), shot = async (name) => { if (SHOTS) await page.screenshot({ path: SHOTS + '/' + name + '.png' }).catch(() => null); };
  await page.goto(base); await page.waitForFunction(() => window.__boot && window.__boot.menu && document.querySelector('#menu .menu-btns'), null, { timeout: 180000 });
  await G(() => window.__boot.startGame());
  await page.waitForFunction(() => window.__boot.game && window.__boot.game.player && window.__boot.game.player.ready && window.__boot.game.hud, null, { timeout: 180000 });
  await sleep(2500);
  await G(() => { const g = window.__boot.game; g.link.send({ t: 'admin', op: 'time', hour: 11, forward: false }); g.link.send({ t: 'weather_set', kind: 'clear', seconds: 6000 }); g.link.send({ t: 'admin', op: 'god', on: true }); });
  // ---- in the hand
  out.hand = {};
  for (const k of ['b:planks_oak', 'b:sand', 'b:stairs_oak', 'b:slab_stone']) {
    out.hand[k] = await G(async (k) => {
      const g = window.__boot.game, p = g.player, THREE = await import('three'), wait = (ms) => new Promise((r) => setTimeout(r, ms));
      if (!g.inv.slots.some((s) => s && s.k === k)) g.link.send({ t: 'admin', op: 'give', k, n: 8 });
      let i = -1; for (let q = 0; q < 60 && i < 0; q++) { await wait(100); i = g.inv.slots.findIndex((s) => s && s.k === k); } if (i < 0) return { none: true };
      if (i > 8) { g.link.send({ t: 'inv', op: 'move', a: i, b: 4 }); for (let q = 0; q < 60; q++) { await wait(100); const s = g.inv.slots[4]; if (s && s.k === k) break; } i = 4; }
      for (let q = 0; q < 40; q++) { g.selectHotbar(i); await wait(100); const h = p.heldItem(); if (h && h.k === k && q > 8 && p.swing <= 0 && p.heldRoot.children[0] && p.heldKey === k) break; }
      const m = p.heldRoot.children[0]; if (!m) return { none: true };
      m.updateWorldMatrix(true, true); const up = new THREE.Vector3(0, 1, 0).transformDirection(m.matrixWorld);
      // the thing alone, against magenta, in full light: how much of it is black
      const r = g.renderer, S = 200, rt = new THREE.WebGLRenderTarget(S, S), sc = p.vmScene, was = [p.armMesh.visible, p.sleeveMesh.visible, sc.background, sc.children[0].intensity, sc.children[1].intensity, p.vmRoot.visible];
      p.armMesh.visible = p.sleeveMesh.visible = false; p.vmRoot.visible = true; sc.background = new THREE.Color(1, 0, 1); sc.children[0].intensity = 1.6; sc.children[1].intensity = 0.8;
      const c = new THREE.PerspectiveCamera(16, 1, 0.01, 10), at = new THREE.Box3().setFromObject(m).getCenter(new THREE.Vector3()); c.position.set(0, 0, 0); c.lookAt(at); c.updateMatrixWorld(true);
      const auto = r.autoClear; r.autoClear = true; r.setRenderTarget(rt); r.render(sc, c); const px = new Uint8Array(S * S * 4); r.readRenderTargetPixels(rt, 0, 0, S, S, px); r.setRenderTarget(null); r.autoClear = auto; rt.dispose();
      [p.armMesh.visible, p.sleeveMesh.visible, sc.background, sc.children[0].intensity, sc.children[1].intensity, p.vmRoot.visible] = was;
      let on = 0, black = 0; for (let q = 0; q < px.length; q += 4) { if (px[q] > 240 && px[q + 1] < 8 && px[q + 2] > 240) continue; on++; if (Math.max(px[q], px[q + 1], px[q + 2]) < 2) black++; }
      return { block: !!m.userData.block, up: +up.y.toFixed(4), on, black: +(black / Math.max(1, on)).toFixed(3) };
    }, k);
    await shot('hand_' + k.slice(2));
  }
  out.other = await G(async () => {
    const g = window.__boot.game, THREE = await import('three'), e = [...g.entities.map.values()].find((q) => q.last && q.last.type === 'npc' && q.model && q.model.setHeld && !q.last.ad); if (!e) return null;
    const M = e.model; M.setHeld('b:stairs_oak'); const m = M.heldMesh, r = m && [m.rotation.x, m.rotation.z], block = m && !!m.userData.block; M.setHeld('wood_axe'); const t = M.heldMesh && M.heldMesh.rotation.x; M.setHeld(null); return { block, r, tool: t };
  });
  // ---- what one looks at: the marks and the outline
  out.marks = await G(async () => {
    const g = window.__boot.game, p = g.player, w = g.world, R = g.reg.blocks, THREE = await import('three'), P0 = p.pos.map(Math.floor), rows = [], seen = new Set();
    const cam = p.camera, keep = [cam.position.clone(), cam.quaternion.clone()], pick = g.entities.pick; g.entities.pick = () => null;            // (nobody in the way)
    for (let r = 1; r <= 26; r++) for (let x = -r; x <= r; x++) for (let z = -r; z <= r; z++) { if (Math.max(Math.abs(x), Math.abs(z)) !== r) continue; for (let y = -4; y <= 7; y++) {
      const X = P0[0] + x, Y = P0[1] + y, Z = P0[2] + z, id = w.get(X, Y, Z); if (id <= 0) continue; const b = R[id]; if (seen.has(b.name) || b.shape === 'liquid') continue;
      for (const [dx, dy, dz] of [[0, 0.35, -1.8], [1.8, 0.35, 0], [0, 0.35, 1.8], [-1.8, 0.35, 0], [0, 1.9, 0.02], [0, -1.7, 0.02], [0, 1.1, -1.2], [1.2, 1.1, 0], [0, 1.1, 1.2], [-1.2, 1.1, 0]]) {
        const bx = w.shapeBoxes(X, Y, Z, id, w.getMeta(X, Y, Z))[0]; if (!bx) break; const c = [X + (bx[0] + bx[3]) / 2, Y + (bx[1] + Math.min(1, bx[4])) / 2, Z + (bx[2] + bx[5]) / 2];
        cam.position.set(c[0] + dx, c[1] + dy, c[2] + dz); cam.lookAt(c[0], c[1], c[2]); cam.updateMatrixWorld(true); p._target(true);
        if (!p.target || p.target.x !== X || p.target.y !== Y || p.target.z !== Z) continue;
        seen.add(b.name); g._targetText(); const br = g.ui.brackets.classList.contains('on'), t = p.target;
        rows.push({ n: b.name, use: !!(b.use || b.container || b.station || ['door', 'gate', 'bed', 'chest'].includes(b.shape)), plain: ['cube', 'slab', 'stairs'].includes(b.shape) && !b.use && !b.container && !b.station && !b.furniture, grows: (b.tags || []).includes('plant') && !(b.tags || []).includes('machine') && !b.use && b.shape !== 'crop',
          marks: br, line: p.outline.visible, h: b.shape === 'door' ? g._blockBox(t) && w.get(X, Y + 1, Z) === id || w.get(X, Y - 1, Z) === id : null });
        break;
      }
    } }
    // (one of each that may not be about)
    const by = (n) => R.findIndex((b) => b && b.name === n), is = (n) => p._interactive({ id: by(n), meta: 0 });
    const named = { tall_grass: is('tall_grass'), pumpkin: is('pumpkin'), cactus: is('cactus'), plant_hull: is('plant_hull'), chest: is('chest'), door_wood: is('door_wood'), k_vendor: is('k_vendor'), display_stand: is('display_stand'), stone: is('stone') };
    g.entities.pick = pick; cam.position.copy(keep[0]); cam.quaternion.copy(keep[1]); p._target(true); g._targetText();
    return { rows, named };
  });
  // ---- the capsules
  const rack = () => G(() => { const g = window.__boot.game, c = document.getElementById('canister'); return { creative: !!g.creative, held: (g.capsules || []).length, shown: !c.classList.contains('hidden') && getComputedStyle(c).display !== 'none' && c.offsetHeight > 0 }; });
  const mode = async (on) => { await G((on) => window.__boot.game.link.send({ t: 'creative', on }), on); await page.waitForFunction((on) => !!window.__boot.game.creative === on, on, { timeout: 20000 }); await sleep(400); };
  out.caps = [await rack()]; await mode(true);
  await G(() => { const g = window.__boot.game, p = g.player.pos, e = [...g.entities.map.values()].filter((q) => q.last && q.last.type === 'npc' && !q.last.dead && !q.last.ad).sort((a, b) => Math.hypot(a.pos[0] - p[0], a.pos[2] - p[2]) - Math.hypot(b.pos[0] - p[0], b.pos[2] - p[2]))[0]; g.link.send({ t: 'capsule', op: 'capture', id: e.id }); });
  await page.waitForFunction(() => (window.__boot.game.capsules || []).length === 1, null, { timeout: 20000 }).catch(() => null);
  out.caps.push(await rack()); await mode(false); out.caps.push(await rack()); await shot('capsules_put_away'); await mode(true); out.caps.push(await rack()); await mode(false);
  // ---- saved in between
  out.save = await G(async () => {
    const g = window.__boot.game, P = await import('/js/panels.js'), wait = (ms) => new Promise((r) => setTimeout(r, ms)); for (const n of document.querySelectorAll('#notify .note')) n.remove(); if (g.ui._noteLive) g.ui._noteLive.clear();
    g.openWin(P.pauseWindow(g)); await wait(400); const open = g.ui.windows.length, b = [...document.querySelectorAll('.pausewin .btn')].find((q) => /save world/i.test(q.textContent)), t = performance.now(); b.click();
    const r = { open, after: g.ui.windows.length, ui: g.input.uiMode, note: null }; for (let i = 0; i < 300 && !r.note; i++) { await wait(100); if ([...document.querySelectorAll('#notify .note')].some((n) => /World saved/.test(n.textContent))) r.note = Math.round(performance.now() - t); }
    return r;
  });
  // ---- another browser plays: here one looks on
  out.look = await G(async () => {
    const g = window.__boot.game, wait = (ms) => new Promise((r) => setTimeout(r, ms)), r = {}, got = [];
    const come = () => new Promise((ok) => { const ws = new WebSocket('ws://' + location.host + '/ws'); ws.onmessage = (e) => { const m = JSON.parse(e.data); for (const q of Array.isArray(m) ? m : [m]) if (q.t === 'wheel') got.push(q); }; ws.onopen = () => { ws.send('{"t":"join","mature":true}'); ok(ws); }; });
    const until = async (fn, ms = 8000) => { const t = performance.now(); while (performance.now() - t < ms) { if (fn()) return true; await wait(50); } return false; };
    let ws = await come(); r.told = await until(() => g.watching); const bar = document.getElementById('watchbar'), box = bar && bar.getBoundingClientRect();
    r.bar = !!bar && box.width > 200 && box.left >= 0 && box.right <= innerWidth && box.bottom <= innerHeight && [...bar.querySelectorAll('.btn')].map((b) => b.textContent).join('|'); r.free = g.ui.isOpen() && await until(() => !g.input.locked, 3000);
    window.dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyM', bubbles: true })); await wait(300); r.keys = g.ui.windows.length; window.dispatchEvent(new KeyboardEvent('keyup', { code: 'KeyM' }));
    // the keys on the HUD out of reach; a word that went to every browser opens nothing; a journey's screen comes and goes and the mouse stays free
    const under = (sel) => { const q = document.querySelector(sel).getBoundingClientRect(), e = document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2); return !!(e && e.closest('#hud')); };
    r.reach = ['#hud .hk.help', '#hud .hk.map', '#hotbar'].filter(under); g.link.emit('sign_edit', { x: 0, y: 0, z: 0, block: 'sign_oak', text: '' }); r.opened = g.ui.windows.length;
    const jw = g.ui.open(document.createElement('div'), { kind: 'travel', sticky: true }); await wait(100); g.ui.close(jw); await wait(500); r.mouse = !g.input.locked && g.input.uiMode && getComputedStyle(g.ui.watchEl).pointerEvents !== 'none';
    // dead meanwhile: no way back into life from here, but as soon as one has the controls
    const at = { p: g.player.pos.slice(), yaw: g.player.yaw, pitch: g.player.pitch }; g.link.emit('hud', { hud: { ...g.hud, alive: false }, clock: g.env.clock, weather: g.env.weather }); r.dead = [g.player.dead, !!g.ui.find('death')];
    g._wheel({ ...at, on: true }); r.dead.push(!!g.ui.find('death')); g._wheel({ ...at, on: false }); r.dead.push(!!g.ui.find('death')); g.player.dead = false; await wait(200);
    const send = g.link.send, mine = []; g.link.send = (m) => { mine.push(m.t); return send.call(g.link, m); };
    const p0 = g.player.pos.slice(), to = [p0[0] + 1.2, p0[1], p0[2]]; for (let i = 1; i <= 8; i++) { ws.send(JSON.stringify({ t: 'input', p: [p0[0] + 0.15 * i, p0[1], p0[2]], yaw: 0.8, pitch: -0.3, ground: true })); await wait(60); }
    r.eyes = await until(() => Math.abs(g.player.pos[0] - to[0]) < 0.05 && Math.abs(g.player.yaw - 0.8) < 0.03 && Math.abs(g.player.pitch + 0.3) < 0.03); r.at = [g.player.pos.map((v) => +v.toFixed(2)), to.map((v) => +v.toFixed(2))]; r.silent = !mine.includes('input'); g.link.send = send;
    window.__ws = ws; window.__got = got; return r;
  });
  await shot('looking_on');
  await page.click('#watchbar .btn.primary');
  Object.assign(out.look, await G(async () => {
    const g = window.__boot.game, wait = (ms) => new Promise((r) => setTimeout(r, ms)), r = {}, got = window.__got, until = async (fn, ms = 8000) => { const t = performance.now(); while (performance.now() - t < ms) { if (fn()) return true; await wait(50); } return false; };
    r.taken = await until(() => !g.watching) && !document.getElementById('watchbar') && !g.ui.isOpen() && await until(() => got.length && got[got.length - 1].on === false); window.__ws.close();
    const ws = new WebSocket('ws://' + location.host + '/ws'); await new Promise((ok) => { ws.onopen = ok; }); ws.send('{"t":"join","mature":true}'); r.again = await until(() => g.watching); ws.close(); r.back = await until(() => !g.watching) && !document.getElementById('watchbar'); await wait(600); r.play = !g.ui.isOpen() && g.running; return r;
  }));
  // ---- the world closed from elsewhere
  await api('quit', {});
  await page.waitForFunction(() => document.querySelector('#menu .menu-btns') && document.querySelector('.rb-dialog'), null, { timeout: 30000 }).catch(() => null);
  out.closed = await G(() => ({ menu: !!document.querySelector('#menu .menu-btns'), says: (document.querySelector('.rb-dialog') || {}).textContent || '', hud: !!document.getElementById('hud'), bar: !!document.getElementById('watchbar') }));
} catch (e) { out.fatal = String(e.stack || e); }
finally { try { if (browser) await browser.close(); } catch (e) { /* gone */ } out.trace = /Traceback/.test(log) ? log.slice(-1500) : ''; stopAll(); }
console.log('@@' + JSON.stringify(out)); process.exit(0);
"""


def main():
    t0 = time.time()
    shots = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--shots=")), "")
    node = shutil.which("node")
    if not node or subprocess.run([node, "-e", "require('playwright')"], capture_output=True, cwd=ROOT).returncode != 0:
        print("skipped: this needs Node.js and Playwright")
        return 0
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    data, tmp = tempfile.mkdtemp(prefix="hud_play_"), tempfile.mkdtemp(prefix="hud_play_js_")
    if shots:
        shots = os.path.abspath(shots)
        os.makedirs(shots, exist_ok=True)
    try:
        js = os.path.join(tmp, "run.mjs")
        with open(js, "w", encoding="utf-8") as f:
            f.write(JS)
        r = subprocess.run([node, js, ROOT, data, str(port), shots], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT, timeout=600)
        line = next((ln for ln in r.stdout.splitlines() if ln.startswith("@@")), None)
        if not check(line is not None, "the browser reports back (%s)" % (r.stderr.strip()[-500:] or r.stdout[-300:] or "ok")):
            return 1
        o = json.loads(line[2:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.rmtree(data, ignore_errors=True)
    if o.get("fatal"):
        check(False, "it runs through: " + o["fatal"][:700])
    hand = o.get("hand") or {}
    check(len(hand) == 4 and all(h.get("block") and h.get("up", 0) > 0.999 for h in hand.values()), "a block in the hand is the block itself, straight up and down in the view (%s)" % {k: h.get("up") for k, h in hand.items()})
    check(len(hand) == 4 and all(h.get("on", 0) > 1500 and h.get("black", 1) < 0.02 for h in hand.values()), "... and nowhere black (%s)" % {k: "%s of %s" % (h.get("black"), h.get("on")) for k, h in hand.items()})
    ot = o.get("other")
    check(ot and ot["block"] and abs(ot["r"][0]) < 0.01 and abs(ot["r"][1]) < 0.01 and ot["tool"] < -1, "somebody else holds a block upright too, a tool pointing away (%s)" % ot)
    mk = o.get("marks") or {}
    rows, named = mk.get("rows") or [], mk.get("named") or {}
    both = [q["n"] for q in rows if q["marks"] == q["line"]]
    use, plain, grows = [q for q in rows if q["use"]], [q for q in rows if q["plain"]], [q for q in rows if q["grows"]]
    check(len(rows) > 25 and not both, "of %d kinds of thing looked at each has the marks or the outline, never both, never neither (%s)" % (len(rows), both[:6] or "every one"))
    check(len(use) >= 5 and all(q["marks"] and not q["line"] for q in use), "what one can use has the marks and no black box: %s (%s)" % (", ".join(q["n"] for q in use[:8]), [q["n"] for q in use if not q["marks"]][:6] or "every one"))
    check(len(plain) >= 5 and all(q["line"] and not q["marks"] for q in plain), "a plain block has the outline and no marks: %s (%s)" % (", ".join(q["n"] for q in plain[:8]), [q["n"] for q in plain if q["marks"]][:6] or "every one"))
    check(all(not q["marks"] for q in grows) and not any(named.get(k) for k in ("tall_grass", "pumpkin", "cactus", "stone")) and all(named.get(k) for k in ("plant_hull", "chest", "door_wood", "k_vendor", "display_stand")),
          "what grows is nothing to work, a works' machine is (%s)" % named)
    c = o.get("caps") or []
    check(len(c) == 4 and not c[0]["shown"] and c[1]["shown"] and c[1]["held"] == 1 and c[2]["held"] == 1 and not c[2]["creative"] and not c[2]["shown"] and c[3]["shown"] and c[3]["held"] == 1,
          "the capsules are put away out of creative mode, whoever is in them, and there again with it (%s)" % [(q["creative"], q["held"], q["shown"]) for q in c])
    s = o.get("save") or {}
    check(s.get("open") == 1 and s.get("after") == 0 and s.get("ui") is False and s.get("note") and s["note"] < 8000, "Save world shuts the pause menu at once, and says when it is saved (%s)" % s)
    lk = o.get("look") or {}
    check(lk.get("told") and lk.get("bar") == "Take over|Leave" and lk.get("free") and lk.get("keys") == 0, "another browser comes in: this one says so, its keys do nothing (%s)" % {k: lk.get(k) for k in ("told", "bar", "free", "keys")})
    check(lk.get("reach") == [] and lk.get("opened") == 0, "... nor can the keys on the HUD be pressed, and no window opens here (%s)" % {k: lk.get(k) for k in ("reach", "opened")})
    check(lk.get("mouse"), "a journey's screen comes and goes there: the mouse stays free")
    check(lk.get("dead") == [True, False, True, False], "dead meanwhile: the way back into life is with whoever has the controls (%s)" % lk.get("dead"))
    check(lk.get("eyes") and lk.get("silent"), "one looks on through your eyes, and says nothing of where one is (%s)" % lk.get("at"))
    check(lk.get("taken") and lk.get("again") and lk.get("back") and lk.get("play"), "one key takes over; and when the other one leaves the controls are here again (%s)" % {k: lk.get(k) for k in ("taken", "again", "back", "play")})
    cl = o.get("closed") or {}
    check(cl.get("menu") and "closed from another browser" in cl.get("says", "") and not cl.get("hud") and not cl.get("bar"), "the world closed from elsewhere: back at the menu, and told why (%s)" % cl)
    errs = [e for e in o.get("errors") or [] if "GPU stall" not in e and "GL Driver" not in e and "404" not in e]
    check(not errs and not o.get("trace"), "no errors in the page nor on the server (%s)" % ((errs[:3] or [o.get("trace")])[0] or "none"))
    print("\n%d failure(s)  (%.0f s)" % (len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
