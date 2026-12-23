"""the check for eased currents on five versions of the demo: the fixed one, the old one, a thread (vein) whose speed is eased, the same summed up, a speed switched in the dark"""
import json, os, shutil, sys, tempfile
sys.dont_write_bytecode = True
D = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit"
sys.path.insert(0, D + "/scratch/client/mut_flow")
import run as R
new, old = open(D + "/demo/client/kind_demo.js").read(), open(D + "/scratch/client/kind_demo_before_tide.js").read()
BUILD = "    v.tooth = 0; v.heard = 0;\n"
assert new.count(BUILD) == 1
vein = lambda frame: new.replace(BUILD, BUILD + "    v.vn = { uColor: dev.u.uGlowC, uI: 0.5, uSpeed: 0.3, uSpacing: 0.4, uWidth: 0.1 }; D._mesh(D.S.g.unitCyl, D.S.m.vein, v.vn, v.grp); s0.set(v, { bead: 0.01, dark: 0.01 });\n").replace(
    "const KIND = {", "const s0 = new WeakMap();\nconst KIND = {", 1).replace("    // its current. The shader", "    " + frame + "\n    // its current. The shader", 1)
CASES = [("the demo as it is now", new), ("the demo before (uFlow eased)", old),
         ("a thread, uSpeed eased", vein("v.vn.uSpeed = 0.05 + 0.5 * s.spin;")),
         ("a thread, summed up", vein("{ const b = s0.get(v); b.bead = (b.bead + (0.05 + 0.5 * s.spin) * dt) % 0.4; v.vn.uSpeed = b.bead / Math.max(0.01, f.t % 3600); }")),
         ("a thread, speed switched at once", vein("v.vn.uSpeed = k01(st.flow) > 0.5 ? 0.6 : 0.2;"))]
for name, src in CASES:
    open(D + "/scratch/client/mut_flow/kind_demo.js", "w").write(src)
    tmp = tempfile.mkdtemp(prefix="flow_")
    try:
        so, se = R.start(R.PREVIEW, tmp, "demo").communicate(timeout=200)
        try: a = json.loads(so.strip().splitlines()[-1]); print("%-34s" % name, json.dumps(a["flow"]), "| errs", (a["run"].get("errs") or [])[:2], "| on", a["on"].get("dark"), a["on"].get("off"))
        except (ValueError, IndexError): print(name, "does not run:", (se or so)[-600:])
    finally: shutil.rmtree(tmp, ignore_errors=True)
