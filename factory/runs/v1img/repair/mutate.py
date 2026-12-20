"""Mutation proofs for the repair (WP-V1IMG): each mutation is applied to web/js/hollow/devices.js in the worktree, the
people suite (--no-browser) runs through hrun, the FAIL lines are recorded, and the file is restored from git.
Usage: python3 -B mutate.py <worktree> <out.json>"""
import json, os, subprocess, sys
wt, outp = sys.argv[1], sys.argv[2]
P = os.path.join(wt, "web/js/hollow/devices.js")
HRUN = "/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun"
MUT = [
    ("M1 towers' inner face 14 cm forward (coBack 0.39 -> 0.25)",
     "const coBack = (y) => { const a = 0.455 - 0.196 * y, d = a - 0.39; return 0.5 * (a + 0.39 + Math.sqrt(d * d + 0.0009)); };",
     "const coBack = (y) => { const a = 0.455 - 0.196 * y, d = a - 0.25; return 0.5 * (a + 0.25 + Math.sqrt(d * d + 0.0009)); };"),
    ("M2 the spine not arched back: the builder's path above the notch",
     "[0, 1.0, 0.645], [0, 1.15, 0.685], [0, 1.4, 0.72], [0, 1.65, 0.755],\n  [0, 1.86, 0.77], [0, 2.0, 0.745]];",
     "[0, 1.0, 0.45], [0, 1.15, 0.47], [0, 1.4, 0.505], [0, 1.65, 0.52],\n  [0, 1.86, 0.53], [0, 2.0, 0.535]];"),
    ("M3 the notch's walls 6 cm narrower",
     "[0.29, 1.12], [0.31, 1.25], [0.33, 1.34],\n  [0.355, 1.42], [0.38, 1.52], [0.405, 1.6], [0.43, 1.68], [0.45, 1.76],",
     "[0.23, 1.12], [0.25, 1.25], [0.27, 1.34],\n  [0.295, 1.42], [0.32, 1.52], [0.345, 1.6], [0.37, 1.68], [0.39, 1.76],"),
    ("M4 the low middle's inner face 8 cm forward (behind the legs, not a hem's flare)",
     "const coBack = (y) => { const a = 0.455 - 0.196 * y, d = a - 0.39;",
     "const coBack = (y) => { const a = 0.375 - 0.196 * y, d = a - 0.39;"),
    ("M5 the whole inner face 8.5 cm forward (the verifier's CO_ZC mutation, on this shape)",
     "const coZin = (x, y) => { const b = coBack(y); return b - (b - CO_ZE) * coSS(coClearW(y), coHalfW(y), Math.abs(x)); };",
     "const coZin = (x, y) => { const b = coBack(y) - 0.085; return b - (b - CO_ZE) * coSS(coClearW(y), coHalfW(y), Math.abs(x)); };"),
    ("M6 the lips turning forward 8 cm further in (through a hem and the arms)",
     "const coClearW = (y) => 0.565 - 0.2 * y + (0.02 + 0.2 * y) * coSS(0.75, 1.1, y);",
     "const coClearW = (y) => 0.485 - 0.2 * y + (0.02 + 0.2 * y) * coSS(0.75, 1.1, y);"),
]
orig = open(P).read()
res = []
try:
    for name, a, b in MUT:
        assert orig.count(a) == 1, name
        open(P, "w").write(orig.replace(a, b))
        r = subprocess.run([HRUN, "v1img", "light", "900", "tests/test_hollow_people.py", "--no-browser"], cwd=wt, capture_output=True, text=True)
        log = r.stdout.strip().split("log=")[-1].strip()
        fails = [l[:300] for l in open(log).read().splitlines() if l.startswith("FAIL")]
        res.append({"mutation": name, "rc": r.returncode, "fails": fails, "log": log})
        print(name, "rc", r.returncode, len(fails), "fails", flush=True)
        for f in fails: print("   ", f[:220], flush=True)
finally:
    open(P, "w").write(orig)
json.dump(res, open(outp, "w"), indent=1)
