"""Verifier mutants (WP-09, round 1): scratch roots (web/ and the people suite copied from the worktree) under
out/wp09-v/mutants/<name>, one change each; prints the root of each so the caller runs the suite there. Nothing is written
into the repository. python3 -B mutants.py <worktree> [names...]"""
import os, shutil, sys
WT = sys.argv[1]
OUT = "/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp09-v/mutants"

def sub(d, rel, a, b):
    p = os.path.join(d, rel); s = open(p).read()
    assert s.count(a) == 1, (rel, a, s.count(a))
    open(p, "w").write(s.replace(a, b))

DEV, POS = "web/js/hollow/devices.js", "web/js/hollow/poses.js"
M = {
  # the bench drawn 0.45 m behind her: not under her any more (only heights are checked?)
  "bench_behind": lambda d: sub(d, DEV, "bone.push(box(0.54, 0.045, 0.3, [0, ECHO_TOP - 0.0225, -0.03]));", "bone.push(box(0.54, 0.045, 0.3, [0, ECHO_TOP - 0.0225, 0.5]));"),
  # no bench at all
  "bench_gone": lambda d: sub(d, DEV, "    return { base: { chitin, bone } };\n  },\n  build(D, dev, v) {\n    const S = D.S;\n    v.bellDv", "    return { base: { chitin } };\n  },\n  build(D, dev, v) {\n    const S = D.S;\n    v.bellDv"),
  # a look target turns and lifts her head again (o.look left on)
  "look_on": lambda d: sub(d, POS, "      o.look = false;\n      o.expr = shutFace(s && s.expr);\n", "      o.expr = shutFace(s && s.expr);\n"),
  # the plate before her mouth
  "plate_mouth": lambda d: sub(d, DEV, "const PLATE_AT = [4.4, 1.25, -1.9], PLATE_BACK = [5.6, 1.45, -1.6];", "const PLATE_AT = [0, 1.25, -4.4], PLATE_BACK = [0, 1.45, -5.6];"),
  # the plate under her jaw at the front of the neck
  "plate_under_jaw": lambda d: sub(d, DEV, "const PLATE_AT = [4.4, 1.25, -1.9], PLATE_BACK = [5.6, 1.45, -1.6];", "const PLATE_AT = [0, -0.4, -3.0], PLATE_BACK = [0, -0.6, -4.5];"),
  # the arm's elbow thrown to her left: across her head
  "arm_across": lambda d: sub(d, DEV, "D._toWorldDir(dev, D._v[3].set(1, 0.1, 0.35))", "D._toWorldDir(dev, D._v[3].set(-1, 0.1, -0.35))"),
  # the mouth moving whatever she does
  "talk_always": lambda d: sub(d, POS, "      o.look = false;\n      o.expr = shutFace(s && s.expr);\n", "      o.look = false; o.talk = 1;\n      o.expr = shutFace(s && s.expr);\n"),
  # the hum's open mouth let through
  "hum_open": lambda d: sub(d, POS, "humming: 'uneasy', ", ""),
  # one knee down on the floor
  "knee_down": lambda d: sub(d, POS, "      seatLow(p, B, o, px, ECHO_SEAT);\n", "      seatLow(p, B, o, px, ECHO_SEAT); p.hipLX = 0.3; p.knL = -1.8;\n"),
  # the head raised as in the kneel
  "head_up": lambda d: sub(d, POS, "      p.headX = (p.headX || 0) + sa * 0.15;\n", "      p.headX = (p.headX || 0) + sa * 0.15 - 0.3;\n"),
  # the legs apart
  "legs_apart": lambda d: sub(d, POS, "      p.spineX -= sa * 0.1; p.chestX -= sa * 0.08;\n", "      p.spineX -= sa * 0.1; p.chestX -= sa * 0.08; p.hipLZ = -0.3; p.hipRZ = 0.3;\n"),
  # a seat as high as a chair: her feet would hang
  "seat_high": lambda d: sub(d, POS, "export const ECHO_SEAT = 0.2;", "export const ECHO_SEAT = 0.5;"),
  # the Maw's tray at her hip
  "tray_on_her": lambda d: sub(d, DEV, "const MAW_TRAY = [0.92, 0.95, -0.26];", "const MAW_TRAY = [0.3, 0.85, -0.05];"),
  # a needle back in the Memory Loom: a spike from the halo down into her head
  "needle": lambda d: sub(d, DEV, "    bone.push(torus(0.3, 0.024, HALO_C, [Math.PI / 2, 0, 0], 6, 36));\n",
                          "    bone.push(torus(0.3, 0.024, HALO_C, [Math.PI / 2, 0, 0], 6, 36));\n    bone.push(tube([[HALO_C[0], HALO_C[1], HALO_C[2]], [HALO_C[0], HALO_C[1] - 0.25, HALO_C[2] + 0.12]], 0.006, 0.004));\n"),
}
names = sys.argv[2:] or list(M)
for n in names:
    d = os.path.join(OUT, n)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, "tests"))
    shutil.copytree(os.path.join(WT, "web"), os.path.join(d, "web"))
    shutil.copy(os.path.join(WT, "tests", "test_hollow_people.py"), os.path.join(d, "tests", "test_hollow_people.py"))
    M[n](d)
    print(d)
