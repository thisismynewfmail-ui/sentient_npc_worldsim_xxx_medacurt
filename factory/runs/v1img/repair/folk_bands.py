"""The people suite's cocoon harness on the worktree; prints every G and C case whose bands meet her. Usage: folk_bands.py <wt> <out.json>"""
import importlib.util, json, os, shutil, sys, tempfile
wt, outp = sys.argv[1:3]; sys.path[:0] = [wt, os.path.join(wt, "tests")]
sp = importlib.util.spec_from_file_location("tp", wt + "/tests/test_hollow_people.py"); tp = importlib.util.module_from_spec(sp); sp.loader.exec_module(tp)
T = tempfile.mkdtemp(prefix="fb_", dir="/tmp/claude-0/s/700943689241/scratchpad/factory/tmp"); tp.copy_modules(T)
r = tp.node_run(shutil.which("node"), T, "c.mjs", tp.COCOON_JS.replace("/*COCOON_MODES*/[]", json.dumps(tp.cocoon_modes(tp.captive_mind()))).replace("/*CLOTHES*/{}", json.dumps(tp.clothes_templates())), limit=2400)
shutil.rmtree(T); json.dump(r, open(outp, "w"))
print(r.get("error"))
for k in ("G", "C"):
    n = 0
    for c in r[k]:
        b = c["band"]
        if b["inside"] or b["deep"] > -0.002 or b.get("across"): n += 1; print(k, c["h"], c["look"], c["md"], c["em"], b["inside"], b["deep"], b.get("across"), b["ex"])
    print(k, n, "of", len(r[k]))
