"""WP-18 re-verifier's probe harness: the same Node tree tests/test_hollow_factory_client.py builds (the client copied with
three rewritten, the 33 stubs and the synthetic kinds in the aggregators), RUN_JS's helpers (world, people, place, grid,
watcher), then a probe body of my own.  Optional: --data FILE (json merged as DATA.rv), --patch 'old=>new' applied to
devices.js in the copied tree (a mutation, never in the worktree), --people (person.js's people helpers of the test's
people run placed before the body).

usage: python3 -B rvh.py <worktree> <body.mjs> [mode all|heap|people] [--data F] [--patchfile F.json] [--people] [-- node flags]
"""
import json, os, shutil, subprocess, sys, tempfile

args = sys.argv[1:]
flags = []
if "--" in args:
    i = args.index("--"); flags = args[i + 1:]; args = args[:i]
wt = os.path.abspath(args[0]); body_file = os.path.abspath(args[1]); rest = args[2:]
mode = "all"; dataf = None; patchf = None; people = False; over = {}
i = 0
while i < len(rest):
    if rest[i] == "--data": dataf = os.path.abspath(rest[i + 1]); i += 2
    elif rest[i] == "--patchfile": patchf = os.path.abspath(rest[i + 1]); i += 2
    elif rest[i] == "--people": people = True; i += 1
    elif rest[i] == "--override": k_, v_ = rest[i + 1].split("=", 1); over[k_] = os.path.abspath(v_); i += 2
    else: mode = rest[i]; i += 1
sys.path.insert(0, wt); sys.path.insert(0, os.path.join(wt, "tests")); os.chdir(wt)
import test_hollow_factory_client as T
data = T.server_data()
if dataf:
    data["rv"] = json.load(open(dataf))
patches = json.load(open(patchf)) if patchf else []
head = T.RUN_JS.split("// ---------------------------------------------------------------------------------------------- 1. registry sync")[0]
if people:
    seg = T.RUN_JS.split("if (MODE === 'people') {")[1].split("  // the Memory Loom: women of 1.50-1.92 m put into looms")[0]
    head += "\n" + seg + "\n"
body = open(body_file, encoding="utf-8").read()
tmp = tempfile.mkdtemp(prefix="wp18rv_")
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
                txt = open(over.get(name, os.path.join(src, name)), encoding="utf-8").read()
                for p in patches:
                    if p["file"] == name:
                        if txt.count(p["old"]) != p.get("n", 1):
                            raise SystemExit("patch %r found %d times in %s" % (p["old"][:80], txt.count(p["old"]), name))
                        txt = txt.replace(p["old"], p["new"])
                txt = txt.replace("from 'three'", "from '%s'" % target)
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
    pr = subprocess.run([node] + flags + [os.path.join(tmp, "run.mjs"), "file://" + tmp, mode], capture_output=True, text=True, cwd=tmp, timeout=2400)
    print(pr.stdout[-400000:])
    if pr.returncode or pr.stderr.strip():
        print("STDERR", pr.stderr[-4000:])
    sys.exit(pr.returncode)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
