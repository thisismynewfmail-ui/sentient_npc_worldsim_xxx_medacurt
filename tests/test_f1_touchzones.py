"""F1 touch-zone highlight, in the real browser (headless Chromium via Playwright; skipped when Node or Playwright
is missing):

  * press F1 once: the toggle is on and the debug group holds the contact-area markers for the NPC in view;
  * press F1 again: the toggle is OFF and the markers are GONE from the scene (this is the bug that was reported -
    the first press lit them and the second could not put them out);
  * press F1 a third time: they come back (the toggle is repeatable, not one-shot);
  * press F1 a fourth time: off and cleared again;
  * and the page logs no errors.

    python tests/test_f1_touchzones.py

Starts its own server on a free port with a temporary data folder, makes a world with a town (so there are people
to light), enters it like a player, and waits for someone whose model has been built.
"""
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


JS = r"""
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.cwd() + '/')('playwright');
const [ROOT, DATA, PORT] = process.argv.slice(2);
const base = 'http://127.0.0.1:' + PORT;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const api = async (p, body) => (await fetch(base + '/api/' + p, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {})).json();
const out = { errors: [], checks: [] };
const log = (...a) => console.error(...a);
const check = (ok, what) => { out.checks.push([!!ok, what]); console.error((ok ? 'ok   ' : 'FAIL ') + what); };

const srv = spawn('python3', ['main.py', '--no-browser', '--port', PORT, '--data', DATA], { cwd: ROOT, stdio: ['ignore', 'pipe', 'pipe'] });
let srvLog = '';
srv.stdout.on('data', (d) => { srvLog += d; });
srv.stderr.on('data', (d) => { srvLog += d; });
const stopAll = () => { try { srv.kill('SIGTERM'); } catch (e) { /* gone */ } };
process.on('exit', stopAll);
let browser = null;
try {
  for (let i = 0; i < 150; i++) { try { await api('state'); break; } catch (e) { await sleep(200); } }
  await api('new', { name: 'F1Zone', seed: 'f1zone', size: 2048, party: false, start: 'town', player_name: 'Tester' });
  for (;;) {
    const st = await api('state');
    if (st.job && st.job.error) throw new Error('world: ' + st.job.error);
    if (st.job && st.job.done && st.session) break;
    await sleep(500);
  }
  await api('settings', { graphics: { max_fps: 30, view_distance: 4, clouds: false, shadows: false, sun_shadows: false, cloud_shadows: false,
    glow: false, ambient_particles: false, weather_particles: false, ground_fx: false, npc_detail: 'low' } });
  browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-accelerated-2d-canvas'] });
  const ctx = await browser.newContext({ viewport: { width: 960, height: 540 } });
  await ctx.addInitScript(() => { try { localStorage.setItem('sentient_mature_ok', '1'); } catch (e) { /* private mode */ } window.AudioContext = undefined; });
  const page = await ctx.newPage();
  page.on('console', (m) => { if (m.type() === 'error' && !/GL Driver Message/.test(m.text())) out.errors.push(m.text()); });
  page.on('pageerror', (e) => out.errors.push('pageerror: ' + String(e)));
  await page.goto(base + '/');
  await page.waitForFunction(() => window.__boot && window.__boot.menu, null, { timeout: 180000 });
  await page.evaluate(() => { window.__boot.startGame(); });
  await page.waitForFunction(() => window.__boot.game && window.__boot.game.player && window.__boot.game.player.ready, null, { timeout: 180000 });

  // the debug group's touch-zone markers (each carries userData.tzpart); the toggle state lives on game.debug
  const probe = () => page.evaluate(() => {
    const g = window.__boot.game, d = g.debug;
    const marks = d.group.children.filter((o) => o.userData && o.userData.tzpart);
    const npc = [...g.entities.map.values()].filter((e) => e.last && e.last.type === 'npc' && e.model && e.model.j);
    return { on: d.touchZones, marks: marks.length, npcs: npc.length };
  });

  // wait for someone whose model has been built (the model builder works nearest-first, a few a frame)
  const built = await page.waitForFunction(() => [...window.__boot.game.entities.map.values()]
    .some((e) => e.last && e.last.type === 'npc' && e.model && e.model.j), null, { timeout: 120000, polling: 500 }).then(() => true, () => false);
  out.built = built;
  if (!built) { out.noNpc = true; }
  else {
    await sleep(1500);
    const before = await probe();
    out.before = before;
    check(before.on === false && before.marks === 0, `before F1: the toggle is off and no markers are drawn (on=${before.on} marks=${before.marks})`);

    await page.keyboard.press('F1');
    await sleep(1200);
    const p1 = await probe();
    out.p1 = p1;
    check(p1.on === true && p1.marks > 0, `F1 press 1: on, and the contact areas are lit (${p1.on} on, ${p1.marks} markers)`);

    await page.keyboard.press('F1');
    await sleep(1200);
    const p2 = await probe();
    out.p2 = p2;
    check(p2.on === false && p2.marks === 0, `F1 press 2: OFF, and the markers are gone from the scene (${p2.on} on, ${p2.marks} markers)`);

    await page.keyboard.press('F1');
    await sleep(1200);
    const p3 = await probe();
    out.p3 = p3;
    check(p3.on === true && p3.marks > 0, `F1 press 3: on again, the toggle is repeatable (${p3.on} on, ${p3.marks} markers)`);

    await page.keyboard.press('F1');
    await sleep(1200);
    const p4 = await probe();
    out.p4 = p4;
    check(p4.on === false && p4.marks === 0, `F1 press 4: off and cleared again (${p4.on} on, ${p4.marks} markers)`);
  }
} catch (e) {
  out.fatal = String(e.stack || e);
}
if (browser) await browser.close().catch(() => null);
await api('quit', {}).catch(() => null);
await sleep(500);
stopAll();
out.serverErrors = srvLog.split('\n').filter((l) => /Traceback|Error/.test(l)).slice(0, 10);
console.log(JSON.stringify(out));
process.exit(0);
"""


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def main():
    node = shutil.which("node")
    if not node:
        print("skipped: Node.js is not installed")
        return 0
    probe = subprocess.run([node, "-e", "require('playwright')"], capture_output=True, text=True, cwd=ROOT)
    if probe.returncode != 0:
        print("skipped: Playwright is not installed for Node")
        return 0
    data = tempfile.mkdtemp(prefix="f1zone_")
    tmp = tempfile.mkdtemp(prefix="f1zone_js_")
    t0 = time.time()
    try:
        with open(os.path.join(tmp, "f1.mjs"), "w", encoding="utf-8") as f:
            f.write(JS)
        r = subprocess.run([node, os.path.join(tmp, "f1.mjs"), ROOT, data, str(free_port())],
                           capture_output=True, text=True, timeout=900, cwd=ROOT)
        try:
            res = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            check(False, "the browser ran (%s)" % (r.stderr.strip()[-800:] or r.stdout.strip()[-800:]))
            return 1
        if res.get("fatal"):
            check(False, "the browser ran (%s)" % res["fatal"][:800])
        if res.get("noNpc"):
            check(False, "an NPC with a built model came into range (%s)" % json.dumps(res)[:400])
        for key in ("before", "p1", "p2", "p3", "p4"):
            if res.get(key):
                print("     %s: %s" % (key, json.dumps(res[key])))
        for ok, what in res.get("checks", []):
            check(ok, what)
        errors = [e for e in res.get("errors", []) if "GL Driver Message" not in e]
        check(not errors, "no errors in the page (%s)" % errors[:5])
        check(not res.get("serverErrors"), "no errors on the server (%s)" % res.get("serverErrors"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.rmtree(data, ignore_errors=True)
    print("\n%d failure(s)  (%.0f s)" % (len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
