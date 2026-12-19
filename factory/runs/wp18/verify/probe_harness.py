"""WP-18 verifier probe harness: builds the same Node tree as tests/test_hollow_factory_client.py (the client copied
with three rewritten, the 33 stubs and the synthetic kinds added to the aggregators), then runs a probe script that
reuses RUN_JS's helpers (world, people, place, grid, watcher) with its own body.

usage: python3 -B probe_harness.py <worktree> <probe.mjs body file> [mode all|heap] [node flags ...]
"""
import json, os, shutil, subprocess, sys, tempfile

wt = os.path.abspath(sys.argv[1])
body_file = sys.argv[2]
mode = sys.argv[3] if len(sys.argv) > 3 else "all"
flags = sys.argv[4:]
sys.path.insert(0, wt)
sys.path.insert(0, os.path.join(wt, "tests"))
os.chdir(wt)
import test_hollow_factory_client as T

T.CRADLE["under"] = T.load_under()
data = T.server_data()
head = T.RUN_JS.split("// ---------------------------------------------------------------------------------------------- 1. registry sync")[0]
body = open(body_file, encoding="utf-8").read()
tmp = tempfile.mkdtemp(prefix="wp18v_probe_")
try:
    three = "file://" + os.path.join(wt, "web", "lib", "three.module.min.js")
    for tree, mod in (("js", "three_counted.mjs"), ("jsp", "three_plain.mjs")):
        target = "file://" + os.path.join(tmp, mod)
        for sub in ("", "hollow"):
            os.makedirs(os.path.join(tmp, tree, sub), exist_ok=True)
            src = os.path.join(wt, "web", "js", sub)
            for name in os.listdir(src):
                if not name.endswith(".js"):
                    continue
                txt = open(os.path.join(src, name), encoding="utf-8").read().replace("from 'three'", "from '%s'" % target)
                open(os.path.join(tmp, tree, sub, name), "w", encoding="utf-8").write(txt)
        hol = os.path.join(tmp, tree, "hollow")
        open(os.path.join(hol, "kind_synth_all.js"), "w", encoding="utf-8").write(T.SYNTH_KINDS.replace("from 'three'", "from '%s'" % target))
        groups = {"fold": [], "works": [], "engine": [], "every": []}
        for k, shape, grp, tier, slots in T.NEW_KINDS:
            groups[grp].append((k, shape, tier, slots))
        for grp, rows in groups.items():
            path = os.path.join(hol, "kinds_%s.js" % grp)
            txt = open(path, encoding="utf-8").read()
            add = ["import { stubKind as __stub } from './kinds_common.js';"]
            if grp == "fold":
                add.append("import { batchy as __b, batchySound as __bs, landmark as __l, carrier as __c } from './kind_synth_all.js';")
                add.append("if (!KIND.batchy) KIND.batchy = __b; if (!SOUND.batchy) SOUND.batchy = __bs; if (!KIND.landmark) KIND.landmark = __l;"
                           " if (!SOUND.landmark) SOUND.landmark = __bs; if (!KIND.carrier) KIND.carrier = __c;")
            for k, shape, tier, slots in rows:
                add.append("if (!KIND.%s) KIND.%s = __stub(%s, %s);" % (k, k, json.dumps(k), json.dumps({"shape": shape, "tier": tier, "slots": slots, "deck": grp})))
            open(path, "w", encoding="utf-8").write(txt + "\n" + "\n".join(add) + "\n")
    open(os.path.join(tmp, "three_counted.mjs"), "w").write(T.COUNTED_THREE % (three, three))
    open(os.path.join(tmp, "three_plain.mjs"), "w").write("export * from '%s';\nexport const COUNT = { n: 0, by: {} };\n" % three)
    open(os.path.join(tmp, "package.json"), "w").write('{"type": "module"}')
    json.dump(data, open(os.path.join(tmp, "data.json"), "w"))
    open(os.path.join(tmp, "run.mjs"), "w", encoding="utf-8").write(head + "\n" + body + "\nconsole.log(JSON.stringify(out));\n")
    node = shutil.which("node") or "/opt/node22/bin/node"
    pr = subprocess.run([node] + flags + [os.path.join(tmp, "run.mjs"), "file://" + tmp, mode], capture_output=True, text=True, cwd=tmp, timeout=1200)
    print(pr.stdout[-20000:])
    if pr.returncode:
        print("STDERR", pr.stderr[-4000:])
finally:
    shutil.rmtree(tmp, ignore_errors=True)
