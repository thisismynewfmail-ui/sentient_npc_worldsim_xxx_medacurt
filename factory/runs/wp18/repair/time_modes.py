"""Time each mode of test_hollow_factory_client's Node run separately (all / heap)."""
import json, os, shutil, subprocess, sys, tempfile, time
wt = os.path.abspath(sys.argv[1]); sys.path.insert(0, wt); sys.path.insert(0, os.path.join(wt, "tests")); os.chdir(wt)
import test_hollow_factory_client as T

data = T.server_data()
tmp = tempfile.mkdtemp(prefix="wp18r_time_")
try:
    three = "file://" + os.path.join(wt, "web", "lib", "three.module.min.js")
    for tree, mod in (("js", "three_counted.mjs"), ("jsp", "three_plain.mjs")):
        target = "file://" + os.path.join(tmp, mod)
        for sub in ("", "hollow"):
            os.makedirs(os.path.join(tmp, tree, sub), exist_ok=True)
            src = os.path.join(wt, "web", "js", sub)
            for name in os.listdir(src):
                if name.endswith(".js"):
                    open(os.path.join(tmp, tree, sub, name), "w").write(open(os.path.join(src, name)).read().replace("from 'three'", "from '%s'" % target))
        hol = os.path.join(tmp, tree, "hollow")
        open(os.path.join(hol, "kind_synth_all.js"), "w").write(T.SYNTH_KINDS.replace("from 'three'", "from '%s'" % target))
        groups = {"fold": [], "works": [], "engine": [], "every": []}
        for k, shape, grp, tier, slots in T.NEW_KINDS:
            groups[grp].append((k, shape, tier, slots))
        for grp, rows in groups.items():
            path = os.path.join(hol, "kinds_%s.js" % grp)
            txt = open(path).read()
            add = ["import { stubKind as __stub } from './kinds_common.js';"]
            if grp == "fold":
                add.append("import { batchy as __b, batchySound as __bs, landmark as __l, carrier as __c } from './kind_synth_all.js';")
                add.append("if (!KIND.batchy) KIND.batchy = __b; if (!SOUND.batchy) SOUND.batchy = __bs; if (!KIND.landmark) KIND.landmark = __l; if (!SOUND.landmark) SOUND.landmark = __bs; if (!KIND.carrier) KIND.carrier = __c;")
            for k, shape, tier, slots in rows:
                add.append("if (!KIND.%s) KIND.%s = __stub(%s, %s);" % (k, k, json.dumps(k), json.dumps({"shape": shape, "tier": tier, "slots": slots, "deck": grp})))
            open(path, "w").write(txt + "\n" + "\n".join(add) + "\n")
    open(os.path.join(tmp, "three_counted.mjs"), "w").write(T.COUNTED_THREE % (three, three))
    open(os.path.join(tmp, "three_plain.mjs"), "w").write("export * from '%s';\nexport const COUNT = { n: 0, by: {} };\n" % three)
    open(os.path.join(tmp, "package.json"), "w").write('{"type": "module"}')
    json.dump(data, open(os.path.join(tmp, "data.json"), "w"))
    open(os.path.join(tmp, "run.mjs"), "w").write(T.RUN_JS)
    flags = ["--expose-gc", "--invocation-count-for-turbofan=100", "--invocation-count-for-maglev=50", "--minimum-invocations-after-ic-update=10"]
    node = shutil.which("node")
    for mode in ("all", "heap", "people"):
        t0 = time.time()
        pr = subprocess.run([node] + flags + (["--no-concurrent-recompilation"] if mode == "heap" else []) + [os.path.join(tmp, "run.mjs"), "file://" + tmp, mode], capture_output=True, text=True, cwd=tmp)
        print(mode, "%.2fs" % (time.time() - t0), "rc", pr.returncode, pr.stderr[-300:])
finally:
    shutil.rmtree(tmp, ignore_errors=True)
