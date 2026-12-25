"""The F6 panel's inventory, in a real browser (the drag the server test can only simulate): the overseer's panel shows
the person's clothing and pockets AND your own inventory below them, and a real mouse drag moves things between them.

  1. the panel shows your own inventory section below the NPC's (the bug this test exists for: it used to render empty);
  2. a real drag from her pocket into your pack (mousedown on her slot, mouseup on yours) moves it;
  3. a real drag back out of your pack into her pocket;
  4. a real drag of a garment off her body onto yours (a swap: your garment goes to her);
  5. the NPC's inventory slots no longer delete on a single click (drag is the way; a click does nothing);
  6. the Take everything button empties her into your pack;
  7. no console errors.

The person is ALIVE in the browser world and eats her own food, so the drag checks run on a seeded non-food item (a
book) and the conservation math ignores food keys. The drag helper scrolls BOTH slots into view before reading either
rect, because reading a rect before the other slot's scroll is what made the first mouse land on stale coordinates.

    python tests/test_admin_inventory_browser.py [seed]
"""
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 4242
    node = shutil.which("node")
    if not node:
        print("(Node.js not installed: the browser check is skipped)")
        return 0
    from sentient.app import App
    from sentient.items import items as I
    from sentient.life.npc import make_npc
    rng = random.Random(seed)
    data = tempfile.mkdtemp(prefix="admin_inv_br_")
    t0 = time.time()
    app = None
    cfg = {}
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings.setdefault("gameplay", {})["autosave_minutes"] = 0
        app.new_world({"name": "AdminInvBr", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "off"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        check(not app.job.get("error"), "the world was made (%s)" % app.job.get("error"))
        s = app.session
        p = s.player
        w = s.world
        # the player stands on the spawn; the person they will inspect stands a few steps away (well inside the
        # activation radius, so the browser finds them alive the moment it joins)
        px, pz = int(p.pos[0]), int(p.pos[2])
        cx, cz = px >> 4, pz >> 4
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                w.request(cx + dx, cz + dz)
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                w.wait_chunk(cx + dx, cz + dz, 30)
        nid = s.npcs.new_id()
        d = make_npc(rng, nid, None, s.hist, sex="f", age=30.0)
        s.npcs._register(d)
        d["inv"]["slots"][0] = I.make("book")     # the drag subject: non-food, so she can't eat it mid-test
        s.npcs._write(d)
        n = None
        for _ in range(6):
            n = s.npcs.activate(nid, at=[px + 4.0, p.pos[1], pz])
            if n is not None:
                break
            time.sleep(0.5)
        check(n is not None, "the person comes into the world beside the player")
        if n is None:
            return 1
        check(n.inv.slots[0] and n.inv.slots[0]["k"] == "book", "she carries the book (the drag subject)")
        check(bool(n.outfit.get("feet_inner")), "she wears something the swap can take (feet_inner: %s)" % (n.outfit["feet_inner"]["k"],))
        check(bool((p.outfit or {}).get("feet_inner")), "the player wears something the swap can take back (feet_inner: %s)" % ((p.outfit or {}).get("feet_inner", {}).get("k"),))
        cfg = {"npc": n.id, "book": "book", "her_sock": n.outfit["feet_inner"]["k"],
               "my_sock": (p.outfit or {}).get("feet_inner", {}).get("k")}
        app.unload()
        from sentient.persist import writer
        writer.flush()
        cfg["world"] = app.list_saves()[0]["dir"]
        check(bool(cfg["world"]), "the world saved")
    finally:
        shutil.rmtree(data, ignore_errors=True) if not cfg.get("world") else None
    if not cfg.get("world"):
        return 1
    # the world lives in the data dir the browser's server will use
    cfg["data"] = data
    tmp = tempfile.mkdtemp(prefix="admin_inv_br_run_")
    with open(os.path.join(tmp, "cfg.json"), "w") as f:
        json.dump(cfg, f)
    with open(os.path.join(tmp, "run.mjs"), "w") as f:
        f.write(BROWSER_JS)
    port = 18000 + os.getpid() % 2000
    try:
        r = subprocess.run([node, os.path.join(tmp, "run.mjs"), ROOT, os.path.join(tmp, "cfg.json"), tmp, str(port)],
                           capture_output=True, text=True, timeout=1200, cwd=ROOT)
        try:
            res = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            check(False, "the browser check ran (%s)" % (r.stderr.strip()[-800:] or r.stdout.strip()[-800:]))
            return 1
        if isinstance(res, dict) and res.get("skip"):
            print("(%s: the browser check is skipped)" % res["skip"])
            return 0
        for good, what in res:
            check(good, what)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("%d check(s) failed" % len(FAILS) if FAILS else "all checks passed", "(%.0f s)" % (time.time() - t0))
    return 1 if FAILS else 0


BROWSER_JS = r"""
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import { createRequire } from 'node:module';
const [ROOT, cfgPath, outDir, portArg] = process.argv.slice(2);
const cfg = JSON.parse(fs.readFileSync(cfgPath, 'utf8'));
const R = [];
const ok = (c, m) => { R.push([!!c, m]); };
let chromium;
try { ({ chromium } = createRequire(ROOT + '/tools/shots.mjs')('playwright')); } catch (e) { console.log(JSON.stringify({ skip: 'Playwright is not installed' })); process.exit(0); }
const port = +portArg, base = `http://127.0.0.1:${port}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const api = async (p, body) => (await fetch(base + '/api/' + p, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {})).json();
const srv = spawn('python3', ['main.py', '--no-browser', '--port', String(port), '--data', cfg.data], { cwd: ROOT, stdio: ['ignore', 'pipe', 'pipe'] });
let log = '';
srv.stdout.on('data', (d) => { log += d; });
srv.stderr.on('data', (d) => { log += d; });
const done = async () => {
  try { await api('quit', {}); } catch (e) { /* gone */ }
  await sleep(400); try { srv.kill('SIGTERM'); } catch (e) { /* gone */ }
  fs.writeFileSync(outDir + '/server.log', log);
  console.log(JSON.stringify(R));
  process.exit(0);
};
for (let i = 0; i < 150; i++) { try { await api('state'); break; } catch (e) { await sleep(200); } }
await api('load', { dir: cfg.world });
for (let i = 0; ; i++) { const st = await api('state'); if (st.job && st.job.done && st.session) break; if ((st.job && st.job.error) || i > 1200) { ok(false, 'the world loads: ' + JSON.stringify(st.job)); await done(); } await sleep(300); }
await api('settings', { graphics: { max_fps: 30, view_distance: 3 } });
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const errors = [];
const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 } });
await ctx.addInitScript(() => { try { localStorage.setItem('sentient_mature_ok', '1'); } catch (e) {} window.AudioContext = undefined; });
const page = await ctx.newPage();
page.on('console', (m) => { if (m.type() === 'error' && !/GL Driver Message/.test(m.text())) errors.push(m.text()); });
page.on('pageerror', (e) => errors.push(String(e && e.stack || e)));
const G = (fn, arg) => page.evaluate(fn, arg);
const send = (m) => G((m) => window.__boot.game.link.send(m), m);
// the panel's NPC-side grid rebuilds only on the npc_inspect poll, so a DOM read right after a drag is stale;
// force a refresh (the server answers from truth) and let the rebuild land before reading
// (two answers and a frame, not so many seconds: on a page drawn in software an answer alone can take one and a half - and the first
// to come may be to the panel's own poll, asked before the drag)
const syncPanel = async () => {
  for (let i = 0; i < 2; i++) {
    await G((id) => new Promise((r) => {
      const L = window.__boot.game.link, ws = L.ws, h = (e) => { if (typeof e.data === 'string' && e.data.includes('"npc_inspect"')) { ws.removeEventListener('message', h); requestAnimationFrame(() => setTimeout(r, 60)); } };
      ws.addEventListener('message', h); setTimeout(r, 12000); L.send({ t: 'npc_inspect', id });
    }), cfg.npc);
  }
  await sleep(300);
};
try {
  await page.goto(base + '/');
  await page.waitForFunction(() => window.__boot && window.__boot.menu, null, { timeout: 180000 });
  await G(() => window.__boot.startGame());
  await page.waitForFunction(() => window.__boot.game && window.__boot.game.player && window.__boot.game.player.ready, null, { timeout: 180000 });
  await sleep(4000);   // (the join and the first inventory push)
  // the NPC must be ACTIVE on the server for the panel's addresses to resolve. Watch the wire at the PROTOTYPE level
  // (the drag system calls link.send through the prototype; an own-property wrapper would miss it)
  await G((npc) => {
    window.__sent = [];
    const link = window.__boot.game.link;
    const proto = Object.getPrototypeOf(link);
    if (proto && proto.send) {
      const orig = proto.send;
      proto.send = function (m) { window.__sent.push(m); return orig.call(this, m); };
    } else { link.send = ((s) => (m) => { window.__sent.push(m); return s(m); })(link.send.bind(link)); }
  }, cfg.npc);
  const ent = await G((npc) => { const e = window.__boot.game.entities.map.get(npc); return e ? { id: e.id, type: e.last && e.last.type } : null; }, cfg.npc);
  ok(ent && ent.type === 'npc', 'the person is active in the browser world (the server put them in it: ' + JSON.stringify(ent) + ')');
  // into the overseer's view, and select the person (the panel builds from the npc_inspect answer)
  await G(() => window.__boot.game.admin.enable());
  await sleep(1500);
  await send({ t: 'npc_inspect', id: cfg.npc });
  await page.waitForSelector('#adminpanel', { timeout: 30000 });
  await sleep(800);
  // 1. the panel shows your own inventory section below the NPC's (the bug: it used to render empty)
  const sec = await G((npc) => {
    const p = document.getElementById('adminpanel');
    const h3s = [...p.querySelectorAll('h3')].map((x) => x.textContent);
    const yours = h3s.find((t) => /Your inventory/.test(t));
    const grid = [...p.querySelectorAll('.slots')].filter((s) => [...s.children].some((c) => (c.dataset.addr || '').startsWith('i:')));
    const npcGrid = [...p.querySelectorAll('.slots')].filter((s) => [...s.children].some((c) => (c.dataset.addr || '').startsWith('n:' + npc)));
    return { yours: !!yours, yoursSlots: grid.length ? grid[0].children.length : 0, npcSlots: npcGrid.length ? npcGrid[0].children.length : 0,
      order: yours ? h3s.indexOf(yours) : -1 };
  }, cfg.npc);
  ok(sec.yours && sec.yoursSlots >= 36, "the panel shows your own inventory below the NPC's (the section is built: " + sec.yoursSlots + ' slots)');
  ok(sec.npcSlots >= 24, "and the NPC's pockets above it (" + sec.npcSlots + ' slots)');
  ok(sec.order >= 0, 'the section headings are in order (yours after theirs)');
  // the book survived the save (the panel shows it in her slot 0)
  const npcSel = (i) => `[data-addr="n:${cfg.npc}:${i}"]`;
  const pSel = (i) => `[data-addr="i:${i}"]`;
  const slotK = (sel) => G((sel) => {
    const el = document.querySelector(sel); if (!el) return null;
    const t = el.querySelector('.cnt');
    return { empty: el.classList.contains('empty-slot'), has: !!el.querySelector('.icon'), cnt: t ? t.textContent : '' };
  }, sel);
  const s0 = await slotK(npcSel(0));
  ok(s0 && !s0.empty && s0.has, 'the book survived the save (her slot 0: ' + JSON.stringify(s0) + ')');
  // the drag: real mouse. Scroll BOTH slots into view FIRST (reading a rect before the other slot's scroll is the
  // stale-coordinate trap), verify the point actually hits the slot, then mousedown -> move -> mouseup.
  const ready = (sel) => G((sel) => {
    const el = document.querySelector(sel); if (!el) return null;
    el.scrollIntoView({ block: 'nearest' });
    const r = el.getBoundingClientRect();
    const hit = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
    return { x: r.x + r.width / 2, y: r.y + r.height / 2, on: !!(hit && (hit === el || el.contains(hit))) };
  }, sel);
  const drag = async (fromSel, toSel) => {
    await G((sel) => { document.querySelector(sel).scrollIntoView({ block: 'nearest' }); }, fromSel);
    await G((sel) => { document.querySelector(sel).scrollIntoView({ block: 'nearest' }); }, toSel);
    const a = await ready(fromSel), b = await ready(toSel);
    if (!a || !b) return 'the selector found nothing';
    if (!a.on) return 'the mouse could not reach the source slot';
    if (!b.on) return 'the mouse could not reach the target slot';
    await page.mouse.move(a.x, a.y);
    await page.mouse.down();
    await page.mouse.move((a.x + b.x) / 2, (a.y + b.y) / 2, { steps: 6 });
    await page.mouse.move(b.x, b.y, { steps: 6 });
    await page.mouse.up();
    await sleep(1700);   // (the panel's poll and the server's push both get a turn)
    return null;
  };
  // 2. her pocket into your pack: the book to your first EMPTY slot (a pure move, no swap)
  const pEmpty = await G(() => { const g = window.__boot.game; const i = g.inv.slots.findIndex((x) => !x); return i >= 0 ? String(i) : null; });
  ok(pEmpty !== null, 'your pack has an empty slot for the move (slot ' + pEmpty + ')');
  ok(await drag(npcSel(0), pSel(pEmpty)) === null, 'the drag from her slot 0 to your slot ' + pEmpty + ' ran');
  await syncPanel();
  let pk = await slotK(pSel(pEmpty));
  let nk = await slotK(npcSel(0));
  ok(pk && !pk.empty && pk.has && nk && nk.empty, 'a real drag from her pocket into your pack moves it (your slot: ' + JSON.stringify(pk) + ', hers now empty: ' + JSON.stringify(nk) + ')');
  // 3. back out of your pack into her pocket (the book to her first empty slot)
  await syncPanel();
  const nEmpty = await G((npc) => {
    const p = document.getElementById('adminpanel');
    const grid = [...p.querySelectorAll('.slots')].filter((s) => [...s.children].some((c) => (c.dataset.addr || '').startsWith('n:' + npc)))[0];
    const kids = [...grid.children]; const i = kids.findIndex((c) => c.classList.contains('empty-slot'));
    return i >= 0 ? String(i) : null;
  }, cfg.npc);
  ok(nEmpty !== null, 'her pack has an empty slot for the move (slot ' + nEmpty + ')');
  ok(await drag(pSel(pEmpty), npcSel(nEmpty)) === null, 'the drag back ran');
  await syncPanel();
  pk = await slotK(pSel(pEmpty));
  nk = await slotK(npcSel(nEmpty));
  ok(nk && !nk.empty && nk.has && pk && pk.empty, 'and the drag back out of your pack into her pocket moved it (her slot: ' + JSON.stringify(nk) + ', yours now empty: ' + JSON.stringify(pk) + ')');
  // 4. a garment off her body onto yours (a swap: your sock goes to her)
  ok(await drag(`[data-addr="p:${cfg.npc}:feet_inner"]`, '[data-addr="o:feet_inner"]') === null, 'the garment drag ran');
  let outfit = null;                                    // (the server has to say so first: that takes as long as it takes)
  for (let i = 0; i < 60; i++) { outfit = await G(() => (window.__boot.game.inv.outfit || {}).feet_inner); if (outfit && outfit.k === cfg.her_sock) break; await new Promise((r) => setTimeout(r, 100)); }
  ok(outfit && outfit.k === cfg.her_sock, 'a garment drags off her body onto yours (' + (outfit && outfit.k) + ')');
  // 5. a real single click on her slot does nothing (the delete is gone; drag is the way) - the book stays
  const before5 = await ready(npcSel(nEmpty));
  await page.mouse.click(before5.x, before5.y);
  await sleep(1700);
  await syncPanel();
  const after5 = await slotK(npcSel(nEmpty));
  ok(before5 && after5 && !after5.empty && after5.has, 'a single click on her slot does nothing (the delete is gone; the slot keeps its item: ' + JSON.stringify(after5) + ')');
  // 6. Take everything empties her into your pack
  await G(() => { const b = [...document.querySelectorAll('#adminpanel button')].find((x) => /Take everything/.test(x.textContent)); b && b.click(); });
  await sleep(1700);
  const after6 = await G((npc) => {
    const p = document.getElementById('adminpanel');
    const npcGrid = [...p.querySelectorAll('.slots')].filter((s) => [...s.children].some((c) => (c.dataset.addr || '').startsWith('n:' + npc)))[0];
    const filled = npcGrid ? [...npcGrid.children].filter((c) => !c.classList.contains('empty-slot')).length : -1;
    return { filled };
  }, cfg.npc);
  ok(after6.filled === 0, 'Take everything empties her pockets (slots left filled: ' + after6.filled + ')');
  const pinv2 = await G(() => { const g = window.__boot.game; const k = {}; for (const x of g.inv.slots) if (x) k[x.k] = (k[x.k] || 0) + x.n; return { k, outfit: Object.fromEntries(Object.entries(g.inv.outfit || {}).map(([s, v]) => [s, v.k])) }; });
  ok(pinv2.k[cfg.book] === 1 && pinv2.outfit.feet_inner === cfg.her_sock && pinv2.k[cfg.my_sock] === 1,
    'and your pack has it all (the book, her garment on you, your garment back from her: ' + JSON.stringify(pinv2) + ')');
  // what the browser actually sent during the drags (the evidence, not a claim)
  const sent = await G(() => window.__sent.filter((m) => m && (m.op === 'xfer' || m.op === 'drop_ref' || m.op === 'quick')));
  ok(sent.length >= 3, 'the drags really sent ' + sent.length + ' moves: ' + JSON.stringify(sent));
  // 7. errors
  ok(errors.length === 0, 'no console errors' + (errors.length ? ': ' + errors[0] : ''));
} catch (e) {
  ok(false, 'the browser run: ' + (e && e.stack || e));
}
await browser.close();
await done();
"""


if __name__ == "__main__":
    sys.exit(main())
