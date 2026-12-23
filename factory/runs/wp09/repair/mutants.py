"""WP-09 repair mutants: scratch roots under out/wp09/repair/mutants/<name> (web/ and the people suite copied from the
worktree as it is now, sentient/ linked read-only for the suite's server tables), one change each; prints each root. The
caller runs the suite there: hrun wp09 light 300 <root>/tests/test_hollow_people.py --no-browser. Nothing is written into
the repository. python3 -B mutants.py <worktree> [names...]"""
import os
import shutil
import sys

WT = sys.argv[1]
OUT = "/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp09/repair/mutants"


def sub(d, rel, a, b):
    p = os.path.join(d, rel)
    with open(p, encoding="utf-8") as f:
        s = f.read()
    assert s.count(a) == 1, (rel, a, s.count(a))
    with open(p, "w", encoding="utf-8") as f:
        f.write(s.replace(a, b))


DEV, POS, PAN = "web/js/hollow/devices.js", "web/js/hollow/poses.js", "web/js/hollow/devpanel.js"
M = {
    # finding 1: the builder's table as it was - the echo's rage kept under 'rage' (never carried), MODE_WORDS.rage back
    "panel_rage": lambda d: (sub(d, PAN, "'echo.struggle': 'Raging at the bell'", "'echo.rage': 'Raging at the bell'"),
                             sub(d, PAN, "slump: 'Slumped, driven on', terror: 'Terrified',\n", "slump: 'Slumped, driven on', terror: 'Terrified', rage: 'Raging',\n")),
    # finding 2 (the verifier's bench_behind): the slab 0.5 m behind her, so she sits on air (the heights unchanged)
    "bench_behind": lambda d: sub(d, DEV, "bone.push(box(0.54, 0.045, 0.3, [0, ECHO_TOP - 0.0225, -0.03]));",
                                  "bone.push(box(0.54, 0.045, 0.3, [0, ECHO_TOP - 0.0225, 0.5]));"),
    # finding 2, the other way: the slab pushed forward over her shins (her hips at its back edge, her calves through it)
    "bench_forward": lambda d: sub(d, DEV, "bone.push(box(0.54, 0.045, 0.3, [0, ECHO_TOP - 0.0225, -0.03]));",
                                   "bone.push(box(0.54, 0.045, 0.3, [0, ECHO_TOP - 0.0225, -0.3]));"),
    # finding 3 (the verifier's look_on): o.look left on, so a look target turns and lifts her head
    "look_on": lambda d: sub(d, POS, "      o.look = false;\n      o.expr = shutFace(s && s.expr);\n", "      o.expr = shutFace(s && s.expr);\n"),
    # finding 4 (the verifier's arm_across): the arm's elbow thrown to her left, across her head
    "arm_across": lambda d: sub(d, DEV, "D._toWorldDir(dev, D._v[3].set(1, 0.1, 0.35))", "D._toWorldDir(dev, D._v[3].set(-1, 0.1, -0.35))"),
    # the verifier's other eleven (runs/wp09/verify/v2/mutants.py, the same substitutions): the new suite must stay red on them
    "bench_gone": lambda d: sub(d, DEV, "    return { base: { chitin, bone } };\n  },\n  build(D, dev, v) {\n    const S = D.S;\n    v.bellDv",
                                "    return { base: { chitin } };\n  },\n  build(D, dev, v) {\n    const S = D.S;\n    v.bellDv"),
    "plate_mouth": lambda d: sub(d, DEV, "const PLATE_AT = [4.4, 1.25, -1.9], PLATE_BACK = [5.6, 1.45, -1.6];", "const PLATE_AT = [0, 1.25, -4.4], PLATE_BACK = [0, 1.45, -5.6];"),
    "plate_under_jaw": lambda d: sub(d, DEV, "const PLATE_AT = [4.4, 1.25, -1.9], PLATE_BACK = [5.6, 1.45, -1.6];", "const PLATE_AT = [0, -0.4, -3.0], PLATE_BACK = [0, -0.6, -4.5];"),
    "talk_always": lambda d: sub(d, POS, "      o.look = false;\n      o.expr = shutFace(s && s.expr);\n", "      o.look = false; o.talk = 1;\n      o.expr = shutFace(s && s.expr);\n"),
    "hum_open": lambda d: sub(d, POS, "humming: 'uneasy', ", ""),
    "knee_down": lambda d: sub(d, POS, "      seatLow(p, B, o, px, ECHO_SEAT);\n", "      seatLow(p, B, o, px, ECHO_SEAT); p.hipLX = 0.3; p.knL = -1.8;\n"),
    "head_up": lambda d: sub(d, POS, "      p.headX = (p.headX || 0) + sa * 0.15;\n", "      p.headX = (p.headX || 0) + sa * 0.15 - 0.3;\n"),
    "legs_apart": lambda d: sub(d, POS, "      p.spineX -= sa * 0.1; p.chestX -= sa * 0.08;\n", "      p.spineX -= sa * 0.1; p.chestX -= sa * 0.08; p.hipLZ = -0.3; p.hipRZ = 0.3;\n"),
    "seat_high": lambda d: sub(d, POS, "export const ECHO_SEAT = 0.2;", "export const ECHO_SEAT = 0.5;"),
    "tray_on_her": lambda d: sub(d, DEV, "const MAW_TRAY = [0.92, 0.95, -0.26];", "const MAW_TRAY = [0.3, 0.85, -0.05];"),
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
    os.symlink(os.path.join(WT, "sentient"), os.path.join(d, "sentient"))
    M[n](d)
    print(d)
