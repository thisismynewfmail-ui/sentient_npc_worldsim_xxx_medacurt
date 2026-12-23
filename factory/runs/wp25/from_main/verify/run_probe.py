"""WP-25 verifier: run a Node probe (verify/<name>.mjs) on the worktree's browser code, copied to a temp dir with
`from 'three'` rewritten (as tests/test_hollow_decks.py does), with the server's block registry in data.json.

    PYTHONDONTWRITEBYTECODE=1 python3 -B run_probe.py <repo> <probe.mjs> [args...]
"""
import json, os, shutil, subprocess, sys, tempfile
repo, probe = sys.argv[1], sys.argv[2]
sys.path.insert(0, repo)
from sentient.world import blocks as B
node = shutil.which("node") or "/opt/node22/bin/node"
tmp = tempfile.mkdtemp(prefix="wp25v_")
try:
    three = "file://" + os.path.join(repo, "web", "lib", "three.module.min.js")
    target = "file://" + os.path.join(tmp, "three_plain.mjs")
    for sub in ("", "hollow"):
        os.makedirs(os.path.join(tmp, "js", sub), exist_ok=True)
        src = os.path.join(repo, "web", "js", sub)
        for name in os.listdir(src):
            if name.endswith(".js"):
                with open(os.path.join(src, name), encoding="utf-8") as f:
                    txt = f.read().replace("from 'three'", "from '%s'" % target)
                with open(os.path.join(tmp, "js", sub, name), "w", encoding="utf-8") as f:
                    f.write(txt)
    with open(os.path.join(tmp, "three_plain.mjs"), "w") as f:
        f.write("export * from '%s';\n" % three)
    with open(os.path.join(tmp, "package.json"), "w") as f:
        f.write('{"type": "module"}')
    with open(os.path.join(tmp, "data.json"), "w") as f:
        json.dump({"blocks": B.client_registry()}, f)
    shutil.copy(probe, os.path.join(tmp, "probe.mjs"))
    # optional: the graph fix of finding 1 applied to the copy (WP25V_PATCH_GRAPH=1) - each run end joined to the nearest
    # point of every other run within 1.5 m
    if os.environ.get("WP25V_PATCH_GRAPH"):
        p = os.path.join(tmp, "js", "hollow", "conduits.js")
        t = open(p, encoding="utf-8").read()
        old = """      let best = -1, bd = 2.25;
      runs.forEach((o, m) => {
        if (m === k) return;
        for (let i = 0; i < o.D.n; i++) { const b = base[m] + i, dx = pts[b][0] - pts[a][0], dy = pts[b][1] - pts[a][1], dz = pts[b][2] - pts[a][2], d = dx * dx + dy * dy + dz * dz; if (d < bd) { bd = d; best = b; } }
      });
      if (best >= 0) link(a, best);"""
        new = """      runs.forEach((o, m) => {
        if (m === k) return;
        let best = -1, bd = 2.25;
        for (let i = 0; i < o.D.n; i++) { const b = base[m] + i, dx = pts[b][0] - pts[a][0], dy = pts[b][1] - pts[a][1], dz = pts[b][2] - pts[a][2], d = dx * dx + dy * dy + dz * dz; if (d < bd) { bd = d; best = b; } }
        if (best >= 0) link(a, best);
      });"""
        assert old in t, "patch anchor not found"
        open(p, "w", encoding="utf-8").write(t.replace(old, new))
    # optional (WP25V_PATCH_ITER=1): the frame's Map iterations (Conduits.update, _nets) over an array instead
    if os.environ.get("WP25V_PATCH_ITER"):
        p = os.path.join(tmp, "js", "hollow", "conduits.js")
        t = open(p, encoding="utf-8").read()
        a1 = "    for (const net of this.nets.values()) {\n      if (!net.built) continue;"
        b1 = "    this._nl = this._nl || []; this._nl.length = 0; this.nets.forEach(this._push || (this._push = (v) => this._nl.push(v)));\n    for (let ni = 0; ni < this._nl.length; ni++) {\n      const net = this._nl[ni];\n      if (!net.built) continue;"
        a2 = "    for (const net of this.nets.values()) if (!D.plans.has(net.P.id)) { net.dispose(); this.nets.delete(net.P.id); }"
        b2 = "    if (this.nets.size !== D.plans.size || true) this.nets.forEach(this._gone || (this._gone = (net) => { if (!this.hub.decks.plans.has(net.P.id)) { net.dispose(); this.nets.delete(net.P.id); } }));"
        assert a1 in t and a2 in t, "iter anchors not found"
        open(p, "w", encoding="utf-8").write(t.replace(a1, b1).replace(a2, b2))
    # optional: the hysteresis fix of finding 2 (WP25V_PATCH_HYST=1) - CLIENT 3.7's window y1 + 2.5, and never above the
    # upper deck's floor
    if os.environ.get("WP25V_PATCH_HYST"):
        p = os.path.join(tmp, "js", "hollow", "decks.js")
        t = open(p, encoding="utf-8").read()
        old = "if (!D || y < D.y0 - DECK_HYST || y > D.y1 + 1 + DECK_HYST || y >= P.bound[0] + 0.5) d = -1;"
        new = "const Up = d > 1 ? P.byDeck[d - 1] : null; if (!D || y < D.y0 - DECK_HYST || y > D.y1 + DECK_HYST || (Up && y >= Up.y0) || y >= P.bound[0] + 0.5) d = -1;"
        assert old in t, "hyst anchor not found"
        open(p, "w", encoding="utf-8").write(t.replace(old, new))
    r = subprocess.run([node, "--expose-gc", os.path.join(tmp, "probe.mjs"), "file://" + tmp] + sys.argv[3:], capture_output=True, text=True,
                       timeout=1500, cwd=tmp)
    sys.stdout.write(r.stdout[-20000:])
    if r.returncode:
        sys.stdout.write("\nSTDERR:\n" + r.stderr[-6000:])
    sys.exit(r.returncode)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
