import os, subprocess, sys
M = sys.argv[1]
MUTS = [
  ("m10 v1 loom socket moved", "web/js/hollow/tether.js", "loom: Object.freeze({ at: [0, 0.95, -1.0]", "loom: Object.freeze({ at: [0, 0.95, -0.4]", "tests/test_hollow_ufo_client.py"),
  ("m10b follow axis ignored (x)", "web/js/hollow/tether.js", "if (spec.follow === 'x') lx = rx * side[0] + rz * side[1];", "", "tests/test_hollow_ufo_client.py"),
  ("m15 moods not staggered", "web/js/hollow/standins.js", "const epoch = Math.floor((num(t, 0) + (sd % 61)) / (40 + (sd % 50)));", "const epoch = Math.floor(num(t, 0) / (40 + (sd % 50)));", "tests/test_hollow_standins.py"),
  ("m21 picking ignores holdLying", "web/js/entities.js", "(hub && hub.holdLying ? hub.holdLying(hold) : hold.k === 'berth' || hold.k === 'cradle')", "false", "tests/test_hollow_people.py --no-browser"),
  ("m22 KICK_S 5", "web/js/hollow/poses.js", "export const KICK_S = 3;", "export const KICK_S = 5;", "tests/test_hollow_standins.py"),
  ("m23 arc fx no kick", "web/js/hollow/index.js", "hollow_arc: 'jolt', ", "", "tests/test_hollow_standins.py"),
  ("m24 dynamo stand-in seats (walk cells order) - expected missed by suite", "web/js/hollow/standins.js", "const [ax, az] = DIRS[(f + 1) & 3], off = [-0.9, 0, 0.9][((slot % 3) + 3) % 3];", "const [ax, az] = DIRS[(f + 3) & 3], off = [-1, 0, 1][((slot % 3) + 3) % 3];", "tests/test_hollow_standins.py"),
  ("m25 lookOfApp hair crop styles", "web/js/hollow/standins.js", "if (s === 'crew' || s === 'pixie' || s === 'buzz' || s === 'bald' || s === 'receding') return 0;", "if (s === 'crew') return 0;", "tests/test_hollow_standins.py"),
  ("m26 crowd frame allocates an object per figure", "web/js/hollow/standins.js", "    F.force = false;\n", "    F.force = false; F._junk = { a: Math.random() };\n", "tests/test_hollow_standins.py"),
]
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
for name, path, old, new, suite in MUTS:
    p = os.path.join(M, path)
    src = open(p, encoding="utf-8").read()
    if old not in src:
        print("SKIP %s: anchor not found" % name); continue
    open(p, "w", encoding="utf-8").write(src.replace(old, new, 1))
    try:
        r = subprocess.run(["timeout", "400", "nice", "-n", "10", "python3", "-B"] + suite.split(), cwd=M, capture_output=True, text=True, env=env)
        fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
        print(("CAUGHT " if r.returncode else "MISSED ") + name + " rc=%d fails=%d" % (r.returncode, len(fails)) + ("  first: " + fails[0][:220] if fails else ""))
    finally:
        open(p, "w", encoding="utf-8").write(src)
