import sys, os, json, tempfile, shutil
L = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look"
sys.path.insert(0, L)
import _mods
tmp = tempfile.mkdtemp()
three = _mods.copy(_mods.REPO, tmp, [L + "/pose_demo.js"])
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "probe_seat.mjs"), L + "/_probe.mjs")
try:
    r = _mods.run(tmp, three, "_probe.mjs", {"clothes": _mods.clothes(_mods.REPO)})
finally:
    os.remove(L + "/_probe.mjs"); shutil.rmtree(tmp, ignore_errors=True)
for x in r or []:
    print("%.2f %-8s calf back (y,z at the knee, 5, 10 cm down) %s  thigh y %.3f..%.3f z %.3f  knee %s  sole %s" % (x["h"], x["form"], x["calfBack"], x["thigh"][1], x["thigh"][4], x["thigh"][2], x["knee"], x["sole"]))
    print("              torso back z %.3f hips back z %.3f hips low y %.3f | grip %s, the hand's underside y %.3f = %.3f under the grip, its front z %.3f, x %s" % (x["torsoZ"], x["hipsZ"], x["hipsY"], x["grip"], x["handLow"], x["under"], x["handFront"], x["handX"]), " armD", x["armD"], "arm+elbow", x["pitch"])
