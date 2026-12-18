"""Mutation runs on the scratch copy: each (file, old, new, suite args) applied alone, the suite run, the file restored.
Prints whether the suite went red (caught) or stayed green (missed)."""
import os, subprocess, sys
M = sys.argv[1]
MUTS = [
  ("m1 fasc back in KICKS", "web/js/hollow/poses.js", "Object.freeze(['start', 'jolt',", "Object.freeze(['fasc', 'start', 'jolt',", "tests/test_hollow_standins.py"),
  ("m2 garment: no darkening", "web/js/hollow/standins.js", "if (cdist(col, skin) >= GARMENT_MIN) return col;", "return col;", "tests/test_hollow_standins.py"),
  ("m3 hips box in skin", "web/js/hollow/standins.js", "put(5, bot, bot, 0, -1);", "put(5, L.skin, L.skin, 0, -1);", "tests/test_hollow_standins.py"),
  ("m4 two sources (live + crowd)", "web/js/hollow/standins.js", "this._mark(key, SOURCE_LIVE); if (this.figs.has(key)) this._drop(key); continue; }", "this._mark(key, SOURCE_LIVE); }", "tests/test_hollow_standins.py"),
  ("m5 no hysteresis", "web/js/entities.js", "if (!e._crowd && dist > R + 4)", "if (!e._crowd && dist > R)", "tests/test_hollow_standins.py"),
  ("m6 flinch sags the knees", "web/js/hollow/poses.js", "p.chestX = (p.chestX || 0) - 0.05 * k; p.headX = (p.headX || 0) - 0.2 * k;", "p.chestX = (p.chestX || 0) - 0.05 * k; p.headX = (p.headX || 0) - 0.2 * k; p.knL = (p.knL || 0) - 0.3 * k;", "tests/test_hollow_people.py --no-browser"),
  ("m7 registry: unknown pose standing skipped (no breath guard)", "web/js/hollow/poses.js", "broken = badP(p) || !fin(o.hipsY) || !fin(o.lean) || !fin(o.spin);", "broken = false;", "tests/test_hollow_people.py --no-browser"),
  ("m8 holdGroup null not exact zero", "web/js/hollow/poses.js", "if (!hold) { g.rotation.set(0, 0, 0); g.position.set(0, 0, 0); m.holdTurn = null; return; }", "if (!hold) { g.rotation.set(0, 0, 1e-9); g.position.set(0, 0, 0); m.holdTurn = null; return; }", "tests/test_hollow_people.py --no-browser"),
  ("m9 carried frame ignored", "web/js/entities.js", "if (hub.carriedFrame(hold, cp, cr)) { st.pos = cp; st.yaw = cr.y; }", "if (hub.carriedFrame(hold, cp, cr)) { }", "tests/test_hollow_standins.py"),
  ("m10 crown cables: v1 loom socket moved", "web/js/hollow/tether.js", "galley: { at: [0, 0.9, 0]", "galley: { at: [0, 0.9, 0]", "tests/test_hollow_ufo_client.py"),
  ("m11 SEATS capsule height changed", "web/js/hollow/poses.js", "capsule: { h: 0.11, back: 0.1, low: true }", "capsule: { h: 0.12, back: 0.1, low: true }", "tests/test_hollow_people.py --no-browser"),
  ("m12 stand-in drawn for hidden device", "web/js/hollow/standins.js", "if (!shown) continue;", "", "tests/test_hollow_standins.py"),
  ("m13 echo shows face 3 (open mouth) - no check expected", "web/js/hollow/standins.js", "put(0, L.skin, L.skin, 0, L.seed % 4);", "put(0, L.skin, L.skin, 0, 3);", "tests/test_hollow_standins.py"),
  ("m14 thighs in skin colour - no check expected", "web/js/hollow/standins.js", "for (const i of [10, 11]) put(i, L.bot, L.bot, 0, -1);", "for (const i of [10, 11]) put(i, L.skin, L.skin, 0, -1);", "tests/test_hollow_standins.py"),
]
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
for name, path, old, new, suite in MUTS:
    p = os.path.join(M, path)
    src = open(p, encoding="utf-8").read()
    if old not in src:
        print("SKIP %s: anchor not found" % name); continue
    if old == new:
        print("SKIP %s: no-op" % name); continue
    open(p, "w", encoding="utf-8").write(src.replace(old, new, 1))
    try:
        r = subprocess.run(["timeout", "400", "nice", "-n", "10", "python3", "-B"] + suite.split(), cwd=M, capture_output=True, text=True, env=env)
        fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
        print(("CAUGHT " if r.returncode else "MISSED ") + name + " rc=%d fails=%d" % (r.returncode, len(fails)) + ("  first: " + fails[0][:200] if fails else ""))
    finally:
        open(p, "w", encoding="utf-8").write(src)
