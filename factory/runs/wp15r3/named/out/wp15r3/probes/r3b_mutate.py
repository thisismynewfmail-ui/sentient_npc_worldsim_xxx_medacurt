"""WP15R3 (resumed): each bends one place of sentient/hollow/logistics.py in a scratch copy; the logistics suite must
go red on a check other than its wall clock.  python3 -B <this> <worktree> <scratch> <fuzz.py>"""
import os, shutil, subprocess, sys
SRC, M, FZ = sys.argv[1:4]
MIXU = '''            if res in ("gems", "geodes"):
                _mix_take(hive, res, it["k"], n)    # (the stones taken are gone: no chest offers their like again)
'''
MUT = {
 "MC10 a second shortfall overwrites": ("ow[res] = round(min(UNITS_MAX, _fin(ow.get(res)) + short), 6)", "ow[res] = round(min(UNITS_MAX, short), 6)"),
 "MC14 _settle stops at the first it cannot pay": ("        if n - got > 1e-9:\n            ow[res] = round(n - got, 6)\n", "        if n - got > 1e-9:\n            ow[res] = round(n - got, 6)\n            break\n"),
 "MC4 after_beat with the cheap form": ("self._dropped(hive, full=True)):", "self._dropped(hive, full=False)):"),
 "MC11 marks only chests 0-1": ("            if i >= len(VAULT_LAYOUT):\n                continue                            # (a hoard", "            if i >= 2:\n                continue                            # (a hoard"),
 "R-a marks count every chest (the regression)": ("self._mark(hive, [e[0] for e in seen])", "self._mark(hive, range(len(vaults)))"),
 "R-b an unread vault forgotten": ("        self._away[hive.get(\"id\")] = away\n", ""),
 "R-c away for good": ("        if any(w.get(*c) is not None for c in self._away.get(hid) or ()):", "        if self._away.get(hid):"),
 "R-d chest 0 unmarked": ("        for i in read:\n            if i >=", "        for i in read:\n            if i == 0 or i >="),
 "O-a owed: any stock (the old filter)": ("if k in OWABLE and _fin(v)", "if k in K.STOCKS and _fin(v)"),
 "O-b owed: money dropped": ('"geodes", "money", "food"', '"geodes", "food"'),
 "O-c owed: gems dropped": ('+ ["gems", "geodes",', '+ ["geodes",'),
 "O-d owed: reach allowed": ('"tools", "medicine"])\nHEAL_FX', '"tools", "medicine", "reach"])\nHEAL_FX'),
 "U the routed stone stays in the mix": (MIXU, ""),
 "B a broken vault not booked": ("                if lg[\"shown\"][i]:\n                    missing += self._book(", "                if False:\n                    missing += self._book("),
 "I after_beat blind to the hoard": ('if self._near_hall(hive) and (_st(hive).get("dirty") or self._dropped(hive, full=True)):', 'if self._near_hall(hive) and self._dropped(hive, full=True):'),
}


def run(cwd, *a):
    e = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    try:
        p = subprocess.run([sys.executable, "-B", *a], cwd=cwd, env=e, capture_output=True, text=True, timeout=120)
        return p.returncode, p.stdout + p.stderr[-300:]
    except subprocess.TimeoutExpired:
        return 99, "FAIL hung"


def tree(edit):
    shutil.rmtree(M, ignore_errors=True)
    shutil.copytree(SRC, M, ignore=shutil.ignore_patterns(".git", "*.pyc", "node_modules"))
    p = os.path.join(M, "sentient/hollow/logistics.py")
    s = open(p, encoding="utf-8").read()
    if edit:
        if s.count(edit[0]) != 1:
            return False
        open(p, "w", encoding="utf-8").write(s.replace(*edit))
    return True


red = 0
for name, ed in [("CLEAN", None)] + list(MUT.items()):
    if not tree(ed):
        print("PATTERN?", name, flush=True)
        continue
    rc, out = run(M, "tests/test_hollow_logistics.py")
    f = [x for x in out.splitlines() if x.startswith("FAIL") and "the suite ran in" not in x and "ran in" not in x[:24]]
    red += bool(f) and ed is not None
    print("%-9s %-48s %d fails  %s" % ("red" if f else "green", name, len(f), (f or [""])[0][:130]), flush=True)
    if name[:2] in ("CL", "MC", "R-", "U ") and name[:4] not in ("MC4 ",):
        rc, out = run(M, FZ, "60", "300", "split", "1000")
        print("          fuzz:", out.splitlines()[0][:190] if out else rc, flush=True)
print("%d of %d red" % (red, len(MUT)))
