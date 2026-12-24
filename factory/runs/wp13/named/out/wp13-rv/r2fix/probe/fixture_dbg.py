import os, sys, copy
ROOT = os.getcwd(); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests")); sys.dont_write_bytecode = True
sys.argv = ["x"]
src = open("/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13-rv/r2fix/probe/loadpath_fuzz.py").read().split("FRAMES = [")[0]
exec(compile(src, "lf", "exec"))
for kind in ("vine", "skinvat", "rest", "nexus", "maw", "dynamo"):
    H, hive, devs, wom = scene(kind)
    d = devs[1]
    print(kind, "occ", d["occ"], "slots", d["slots"], "body", d["body"], "class slots", D.KINDS[kind].slots, "row slots", D.KS.SPECS[kind]["slots"])
    d["body"] = [["x", 0, 0, 0]]
    d.pop("g", None)
    print("   healed:", D.heal_device(d["id"], d), "->", d["body"])
    try:
        print("   geometry", H.devices.geometry(hive, d))
    except Exception as e:
        print("   geometry RAISES", type(e).__name__, e)
