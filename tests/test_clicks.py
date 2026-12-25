"""That a click arrives: with a real mouse, in the real page, in a great works at work (headless Chromium; skipped where Node or Playwright is missing).

The other browser tests press a button by calling its click(): that never asks what lies over it.  A real mouse does.  Once the loudspeaker of a works had
spoken there was a sheet over the whole screen that nobody could see, and no window of the game could be clicked any more, wherever one went.  So:

  * while the loudspeaker and a machine speak, while a memory that is not one's own goes by, with a waypoint set: the pause menu, the inventory and the map
    are opened with their keys, and something in each is pressed with the mouse - it is what lies under the pointer, the click arrives, and does its work;
  * the same when all of that has gone, and the same again from far away;
  * nothing that is drawn over the game lets a click end in it: every layer over the screen that is no window lets it through.

    python tests/test_clicks.py            about 80 s (SENTIENT_TEST_WORLD names a world to stand the works in, else one is made: about 40 s more)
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
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)


JS = r"""
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.cwd() + '/')('playwright');
const [ROOT, DATA, PORT] = process.argv.slice(2), base = 'http://127.0.0.1:' + PORT, sleep = (ms) => new Promise((r) => setTimeout(r, ms)), out = { rounds: {}, errors: [] };
const api = async (p, b) => (await fetch(base + '/api/' + p, b ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(b) } : {})).json();
const srv = spawn('python3', ['main.py', '--no-browser', '--port', PORT, '--data', DATA], { cwd: ROOT, stdio: ['ignore', 'pipe', 'pipe'] }); let log = ''; srv.stdout.on('data', (d) => { log += d; }); srv.stderr.on('data', (d) => { log += d; });
process.on('exit', () => { try { srv.kill('SIGTERM'); } catch (e) { /* gone */ } }); let browser = null;
try {
  for (let i = 0; i < 150; i++) { try { await api('state'); break; } catch (e) { await sleep(200); } }
  await api('load', { dir: ((await api('saves')).saves || [])[0].dir }); for (let i = 0; i < 400; i++) { const st = await api('state'); if (st.job && st.job.error) throw new Error('world: ' + st.job.error); if (st.job && st.job.done && st.session) break; await sleep(150); }
  browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-watchdog'] });
  const page = await browser.newPage({ viewport: { width: 1000, height: 640 } }); page.on('pageerror', (e) => out.errors.push(String(e.stack || e).slice(0, 400)));
  await page.addInitScript(() => { try { localStorage.setItem('sentient_mature_ok', '1'); } catch (e) { /* private */ } }); await page.goto(base + '/'); await page.waitForFunction(() => window.__boot && window.__boot.menu, null, { timeout: 60000 });
  await page.evaluate(() => window.__boot.startGame()); await page.waitForFunction(() => { const g = window.__boot.game; return g && g.player && g.player.ready && g.androids && g.androids.plants.size; }, null, { timeout: 60000 });
  await page.evaluate(() => { const g = window.__boot.game; g.settings.graphics.max_fps = 8; g.settings.graphics.view_distance = 5; if (g.world) g.world.viewDist = 5; if (g.renderer && g.renderer.setPixelRatio) g.renderer.setPixelRatio(0.3); });

  // everything that is drawn over the game and is no window, as it comes into the page
  const speak = () => page.evaluate(() => { const g = window.__boot.game, A = g.androids, P = [...A.plants.values()][0], p = g.player.pos; P.far = 0; A.onFx({ a: 'tannoy', key: P.key, text: 'LADIES AND GENTLEMEN, THIS IS A TEST OF WHO CAN STILL PRESS ANYTHING. THOSE WHO CANNOT: DO NOT WORRY. SOMEBODY WILL BE ROUND TO PRESS YOU.' });
    A.onFx({ a: 'mumble', pos: [p[0], p[1] + 2, p[2] - 3], text: 'I can hear the others', secs: 40 }); A.onFx({ a: 'remember', v: -0.6, text: 'they let six of us down together', who: 'Solder' }); });
  // one window: opened by its key; a thing in it, pressed with the mouse
  const press = async (key, pick, did) => {
    await page.evaluate(() => window.__boot.game.ui.closeAll(true)); await sleep(150); await page.keyboard.press(key);
    const at = await page.waitForFunction((pick) => { const W = [...document.querySelectorAll('.win')].filter((e) => e.offsetWidth && !e.classList.contains('aside')).pop(); if (!W) return null; const b = [...W.querySelectorAll(pick)].filter((e) => { const r = e.getBoundingClientRect(); return r.width > 8 && r.height > 8 && r.top >= 0 && r.bottom <= innerHeight; })[0]; if (!b) return null;
      const r = b.getBoundingClientRect(); if (window.__at && Math.hypot(r.left - window.__at[0], r.top - window.__at[1]) < 0.5) { window.__at = null; window.__b = b; window.__got = 0; b.addEventListener('click', () => { window.__got++; }, true); b.addEventListener('mousedown', () => { window.__down = 1; }, true); window.__down = 0; return [r.left + r.width / 2, r.top + r.height / 2]; } window.__at = [r.left, r.top]; return null; }, pick, { timeout: 15000, polling: 120 }).then((h) => h.jsonValue()).catch(() => null);
    if (!at) return { key, open: false }; const under = await page.evaluate(([x, y]) => { const u = document.elementFromPoint(x, y), b = window.__b; return b === u || b.contains(u) ? 'it' : u ? u.id || String(u.className) || u.tagName : 'nothing'; }, at);
    await page.mouse.move(at[0] - 4, at[1] - 2); await page.mouse.click(at[0], at[1], { delay: 40 }); await sleep(350); const r = await page.evaluate((did) => { const g = window.__boot.game; return { got: window.__got, down: window.__down, did: did ? !!new Function('g', 'return ' + did)(g) : true }; }, did); return { key, open: true, under, ...r };
  };
  const round = async (name) => { const L = []; for (const w of [['Escape', '.btn:nth-of-type(3), .menu-btns .btn, .btn', null], ['i', '.slot:not(.empty-slot), .slot', null], ['m', '.mapzoom .btn', null]]) L.push(await press(...w)); out.rounds[name] = L; };
  // what covers the screen, is no window, and would take a click (the game's own picture is there to be clicked)
  const covers = () => page.evaluate(() => { const bad = []; for (const e of document.querySelectorAll('body *')) { const c = getComputedStyle(e); if (c.pointerEvents === 'none' || c.display === 'none' || c.visibility === 'hidden') continue; const r = e.getBoundingClientRect(); if (r.width < innerWidth * 0.6 || r.height < innerHeight * 0.6 || e.id === 'game' || e.closest('.win, .screen, .dimmer, .rb-dialog')) continue; bad.push(e.id || String(e.className) || e.tagName); } return bad; });

  await speak(); await sleep(500); out.layers = await page.evaluate(() => Object.fromEntries(['.pw-words', '.pw-tannoy', '.pw-word', '.and-mem'].map((q) => { const e = document.querySelector(q); return [q, e ? getComputedStyle(e).pointerEvents : 'not there']; }))); out.covers = await covers();
  await round('speaking'); out.still = await page.evaluate(() => !!document.querySelector('.pw-words'));
  // (each of the others by itself, in the place where the game hangs it: a label, a note, a window that is going)
  out.others = await page.evaluate(() => { const ui = document.getElementById('ui'), o = {}; for (const c of ['wp-label', 'mk-label', 'saving-note', 'win aside', 'bubble', 'nametag', 'and-mem', 'pw-words']) for (const at of [ui, document.body]) { const e = document.createElement('div'); e.className = c; at.appendChild(e); o[c + (at === ui ? ' in the ui' : '')] = getComputedStyle(e).pointerEvents; e.remove(); } const w = document.createElement('div'); w.className = 'win'; ui.appendChild(w); o.win = getComputedStyle(w).pointerEvents; w.remove(); return o; });
  await page.evaluate(() => { const W = window.__boot.game.androids.words; W.L.forEach((q) => { q.T = 0; }); W.queue.length = 0; if (W.line) W.line.T = 0; document.querySelectorAll('.and-mem').forEach((e) => e.remove()); }); out.gone = await page.waitForFunction(() => !document.querySelector('.pw-words'), null, { timeout: 15000 }).then(() => true, () => false);
  await round('silent');
  await speak(); await sleep(300); await page.evaluate(() => { const g = window.__boot.game, p = g.player.pos; g.ui.closeAll(true); g.link.send({ t: 'creative', on: true }); g.player.fly = true; g.player.setPos([p[0], p[1] + 30, p[2] - 190]); }); await sleep(2500); out.away = await page.evaluate(() => [...window.__boot.game.androids.plants.values()][0]?.far ?? 99); await round('far away');
} catch (e) { out.fatal = String(e.stack || e).slice(0, 900) + ' ' + log.slice(-500); }
if (browser) await browser.close().catch(() => 0); console.log('@@' + JSON.stringify(out)); process.exit(0);
"""


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def main():
    t = time.time()
    node = shutil.which("node")
    if not node or subprocess.run([node, "-e", "require('playwright')"], capture_output=True, cwd=ROOT).returncode:
        print("     (skipped: it needs Node and Playwright)")
        return
    data, tmp = tempfile.mkdtemp(prefix="clicks_"), tempfile.mkdtemp(prefix="clicks_js_")
    try:
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tests", "plantground.py"), data, "meridian", "12", "grand"], capture_output=True, text=True, timeout=300, cwd=ROOT)
        if not os.path.isdir(os.path.join(data, "saves", "Plant")):
            return check(False, "a works to go into (%s)" % r.stderr[-600:])
        js = os.path.join(tmp, "clicks.mjs")
        with open(js, "w", encoding="utf-8") as f:
            f.write(JS)
        r = subprocess.run([node, js, ROOT, data, str(free_port())], capture_output=True, text=True, timeout=300, cwd=ROOT)
        i = r.stdout.rfind("@@")
        if i < 0:
            return check(False, "the page ran (%s)" % (r.stderr[-800:] or r.stdout[-800:]))
        o = json.loads(r.stdout[i + 2:])
        check(not o.get("fatal"), "the game was played in a great works (%s)" % (o.get("fatal") or "%.0f s" % (time.time() - t)))
        L = o.get("layers") or {}
        check(len(L) == 4 and all(v == "none" for v in L.values()), "the loudspeaker, a voice in the air and somebody's memory are there to be read, and a click goes through them (%s)" % L)
        check(o.get("covers") == [], "nothing over the whole screen that is no window would take one (%s)" % o.get("covers"))
        names = {"Escape": "the pause menu", "i": "the inventory", "m": "the map"}
        for when, rows in (o.get("rounds") or {}).items():
            bad = ["%s: %s" % (names[q["key"]], "did not open" if not q["open"] else "under the pointer is %s, clicks that arrived: %d" % (q["under"], q["got"])) for q in rows if not (q["open"] and q["under"] == "it" and q["got"] >= 1 and q["down"])]
            check(len(rows) == 3 and not bad, "%s: the mouse presses what it points at in the pause menu, the inventory and the map %s" % ({"speaking": "while they speak", "silent": "when they have done", "far away": "a long way off"}[when], bad))
        check(len(o.get("rounds") or {}) == 3 and o.get("still"), "... and they were speaking all the while")
        check(o.get("gone") is True, "when nobody speaks the layer it was written on is gone")
        others = o.get("others") or {}
        win = others.pop("win", None)
        check(win == "auto" and len(others) == 16 and all(v == "none" for v in others.values()), "a window takes clicks; a label, a note and a window that is going do not, wherever they hang (%s)" % [k for k, v in others.items() if v != "none"])
        check(not o.get("errors"), "and no errors in the page (%s)" % (o.get("errors") or [])[:2])
    finally:
        shutil.rmtree(data, ignore_errors=True)
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
    print("%s" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS)))
    sys.exit(1 if FAILS else 0)
