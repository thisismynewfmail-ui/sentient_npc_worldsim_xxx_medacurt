"""Repair tool (WP-V1IMG): the people suite's own cocoon harness (COCOON_JS) from one tree run against the devices.js of another (or the
same), its result kept as JSON; prints what touches. Usage: python3 -B run_js.py <tests-worktree> <out.json> [devices.js to use]"""
import importlib.util, json, os, shutil, sys, tempfile
wt, outp = sys.argv[1], sys.argv[2]
sys.path.insert(0, wt)
spec = importlib.util.spec_from_file_location("tp", os.path.join(wt, "tests", "test_hollow_people.py"))
tp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tp)
TMP = tempfile.mkdtemp(prefix="run_js_", dir="/tmp/claude-0/s/700943689241/scratchpad/factory/tmp")
try:
    tp.copy_modules(TMP)
    if len(sys.argv) > 3:
        # (renamed as copy_modules renames them)
        import re
        src = open(sys.argv[3], encoding="utf-8").read()
        src = re.sub(r"from '\./hollow/([a-z_]+)\.js'", r"from './hollow/\1.mjs'", src)
        src = re.sub(r"from '(\.\.?)/([a-z_]+)\.js'", r"from '\1/\2.mjs'", src)
        src = src.replace("from 'three'", "from 'file://%s'" % tp.THREE)
        open(os.path.join(TMP, "hollow", "devices.mjs"), "w", encoding="utf-8").write(src)
    import inspect
    kw = {"limit": 1500} if "limit" in inspect.signature(tp.node_run).parameters else {}
    if os.environ.get("PROF"):
        # (a V8 profile of the run beside the result)
        import subprocess
        real = subprocess.run
        def run(cmd, **k):
            if cmd and str(cmd[0]).endswith("node"): cmd = [cmd[0], "--cpu-prof", "--cpu-prof-interval=2000", "--cpu-prof-name=" + os.environ["PROF"], "--cpu-prof-dir=" + os.path.dirname(outp)] + list(cmd[1:])
            return real(cmd, **k)
        tp.subprocess.run = run
    r = tp.node_run(shutil.which("node"), TMP, "run_js.mjs", tp.COCOON_JS.replace("/*COCOON_MODES*/[]", json.dumps(tp.cocoon_modes(tp.captive_mind())))
                    .replace("/*CLOTHES*/{}", json.dumps(tp.clothes_templates())), **kw)
finally:
    shutil.rmtree(TMP, ignore_errors=True)
if not r or r.get("error"):
    raise SystemExit("error " + str(r and r.get("error"))[:3000])
json.dump(r, open(outp, "w"))
print("grid", {k: v for k, v in r["grid"].items()}, "staticFront %.3f" % r["staticFront"], "errors", r["errors"][:3])
for k in ("Abody", "B", "E", "HS", "G", "S"):
    rows = r.get(k) or []
    bad = [c for c in rows if c["body"]["near"] or c["body"]["cryst"] or c["body"].get("off") or c["body"].get("err") or c.get("deep", -1) >= 0]
    print(k, len(rows), "cases,", len(bad), "touch; tris", sum(c["body"]["tri"] for c in rows), "samples", sum(c["body"]["n"] for c in rows), "head/box nearest", max((c.get("deep", -99) for c in rows), default=None))
    for c in bad[:12]: print("   ", c.get("h"), c.get("md"), c.get("look"), c.get("em"), c["body"]["near"], c["body"]["inside"], c["body"]["cryst"], c["body"].get("off"), c.get("deep"), c["body"]["ex"][:2])
G = r.get("G") or []
bb = [c for c in G if c["band"]["inside"] or c["band"].get("reach") != 1 or c["band"]["across"]]
print("G bands:", len(bb), "of", len(G), "pass through; deepest", max((c["band"]["deep"] for c in G), default=None))
for c in bb[:20]: print("   ", c["h"], c["md"], c["look"], c["em"], "turn %.2f..%.2f pitch %.2f..%.2f" % (*c["turn"], *c["pitch"]), c["band"])
print("turns %.2f..%.2f pitches %.2f..%.2f" % (min(c["turn"][0] for c in G), max(c["turn"][1] for c in G), min(c["pitch"][0] for c in G), max(c["pitch"][1] for c in G)) if G else "")
