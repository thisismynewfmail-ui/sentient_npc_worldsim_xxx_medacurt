"""The verifier's own mutants of WP-09 (scratch roots under out/wp09-v/mutants; nothing written into the repository)."""
import os, shutil, sys
WT = sys.argv[1]
OUT = "/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp09-v/mutants"

def sub(d, rel, a, b):
    p = os.path.join(d, rel); s = open(p).read()
    assert s.count(a) == 1, (rel, a)
    open(p, "w").write(s.replace(a, b))

M = {
  # the bench drawn 0.45 m behind her (not under her): only its height is checked?
  "bench_shift": lambda d: sub(d, "web/js/hollow/devices.js", "bone.push(box(0.54, 0.045, 0.3, [0, ECHO_TOP - 0.0225, -0.03]));",
                                "bone.push(box(0.54, 0.045, 0.3, [0, ECHO_TOP - 0.0225, 0.42]));"),
  # the head raised as in the kneel
  "head_up": lambda d: sub(d, "web/js/hollow/poses.js", "      p.headX = (p.headX || 0) + sa * 0.15;\n", "      p.headX = (p.headX || 0) + sa * 0.15 - 0.3;\n"),
  # the mouth moving always
  "talk_always": lambda d: sub(d, "web/js/hollow/poses.js", "      o.look = false;\n      o.expr = shutFace(s && s.expr);\n", "      o.look = false; o.talk = 1;\n      o.expr = shutFace(s && s.expr);\n"),
  # the Maw's tray at her hip
  "tray_on_her": lambda d: sub(d, "web/js/hollow/devices.js", "const MAW_TRAY = [0.92, 0.95, -0.26];", "const MAW_TRAY = [0.3, 0.85, -0.05];"),
  # the plate before her mouth
  "plate_mouth": lambda d: sub(d, "web/js/hollow/devices.js", "const PLATE_AT = [4.4, 1.25, -1.9], PLATE_BACK = [5.6, 1.45, -1.6];", "const PLATE_AT = [0, 1.25, -4.6], PLATE_BACK = [0, 1.45, -5.6];"),
  # the hum's open mouth let through
  "hum_open": lambda d: sub(d, "web/js/hollow/poses.js", "humming: 'uneasy', ", ""),
  # one knee down on the floor (the left leg kneeling, the right seated)
  "knee_down": lambda d: sub(d, "web/js/hollow/poses.js", "      seatLow(p, B, o, px, ECHO_SEAT);\n", "      seatLow(p, B, o, px, ECHO_SEAT); p.hipLX = 0.3; p.knL = -1.8;\n"),
  # the head turned to look (o.look left on): a look target moves the held head
  "look_on": lambda d: sub(d, "web/js/hollow/poses.js", "      o.look = false;\n      o.expr = shutFace(s && s.expr);\n", "      o.expr = shutFace(s && s.expr);\n"),
}
names = sys.argv[2:] or list(M)
for name in names:
    d = os.path.join(OUT, name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, "tests"))
    shutil.copytree(os.path.join(WT, "web"), os.path.join(d, "web"))
    shutil.copy(os.path.join(WT, "tests", "test_hollow_people.py"), os.path.join(d, "tests"))
    M[name](d)
    print(d)
