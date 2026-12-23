"""WP-09 repair, finding 1: drive the real device panel (devpanel.js's devicePanel, its tick -> _doing) in Node, with the
devices suite's own page stub, for every mode of the echo, the Maw and the Memory Loom: the panel opens with the server's
words for one mode (devices.panel_spec: o.mode = the snapshot's mode, o.words = captive_mind.mode_words), then her
snapshot's hold.m changes to each other mode's snapshot mode, and the panel's 'doing' line is read. Expected: the server's
words for her new mode (captive_mind.WORDS[(kind, mode)], first letter capitalised; the Memory Loom's needles are WP-08's
filaments).

    python3 -B probe_panel.py <root with web/ and tests/> <worktree for the server tables>

Read only: copies the modules into a temporary directory. Prints one line per case and a summary."""
import json
import os
import shutil
import subprocess
import sys
import tempfile

SRC_ROOT, WT = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(SRC_ROOT, "tests"))
sys.path.insert(0, WT)
import test_hollow_people as T  # noqa: E402  (its copy_modules, pointed at SRC_ROOT below)
import sentient.hollow.captive_mind as cm  # noqa: E402

T.ROOT = SRC_ROOT
with open(os.path.join(SRC_ROOT, "tests", "test_hollow_devices.py"), encoding="utf-8") as f:
    dsrc = f.read()
a = dsrc.index("// ---- a small page")
b = dsrc.index("const ROOTDIR = process.argv[2];")
STUB = dsrc[a:b]

cases = []
for kd in ("echo", "maw", "memory"):
    modes = cm.KIND_MODES[kd]
    for m0 in modes:
        for m1 in modes:
            if m1 == m0:
                continue
            w1 = cm.WORDS[(kd, m1)].replace("needles", "filaments")
            cases.append({"kd": kd, "open": cm._hm(kd, m0), "openWords": cm.WORDS[(kd, m0)], "to": cm._hm(kd, m1), "toMode": m1,
                          "want": w1[0].upper() + w1[1:]})

JS = r"""
globalThis.setTimeout = () => 0; globalThis.clearTimeout = () => {};
""" + STUB + r"""
const { devicePanel } = await import('./hollow/devpanel.mjs');
const CASES = /*CASES*/[];
const out = [];
for (const c of CASES) {
  const ent = { id: 'n1', last: { name: 'Mara', hold: { k: c.kd, m: c.open, at: [10, 40, 10] } } };
  const g = { entities: { map: new Map([['n1', ent]]) }, world: { get: () => -1 }, reg: { blocks: [] }, player: { pos: [10.5, 41, 11], dead: false },
    ui: { find: () => null, close() {} }, link: { send() {} } };
  const P = devicePanel(g, { t: 'hdev_open', pos: [10, 40, 10], kind: c.kd, label: 'x', dev: 'h1:' + c.kd + ':1', v: 1,
    occ: [{ slot: 0, id: 'n1', name: 'Mara', mode: c.open, words: c.openWords, vit: {} }], st: {}, cfg: {}, pw: 1, actions: [], fields: [] });
  const atOpen = P.el.querySelector('.hdp-doing').textContent;
  ent.last = { name: 'Mara', hold: { k: c.kd, m: c.to, at: [10, 40, 10] } };
  P.tick(1);
  out.push({ ...c, atOpen, live: P.el.querySelector('.hdp-doing').textContent });
}
console.log(JSON.stringify(out));
"""

tmp = tempfile.mkdtemp(prefix="wp09_panel_")
try:
    T.copy_modules(tmp)
    path = os.path.join(tmp, "panel.mjs")
    with open(path, "w", encoding="utf-8") as f:
        f.write(JS.replace("/*CASES*/[]", json.dumps(cases)))
    r = subprocess.run([shutil.which("node"), path], capture_output=True, text=True, timeout=120, cwd=tmp)
    if r.returncode or not r.stdout.strip():
        print("NODE ERROR", r.stderr[-2000:])
        sys.exit(2)
    res = json.loads(r.stdout.strip().splitlines()[-1])
finally:
    shutil.rmtree(tmp, ignore_errors=True)

bad = 0
for c in res:
    ok = c["live"] == c["want"]
    bad += not ok
    print("%s %-6s open %-8s (%s) -> %-8s [%s]: %r%s" % ("ok  " if ok else "BAD ", c["kd"], c["open"], c["atOpen"], c["to"], c["toMode"], c["live"],
                                                        "" if ok else "  (want %r)" % c["want"]))
print("cases %d, wrong words %d" % (len(res), bad))
sys.exit(1 if bad else 0)
