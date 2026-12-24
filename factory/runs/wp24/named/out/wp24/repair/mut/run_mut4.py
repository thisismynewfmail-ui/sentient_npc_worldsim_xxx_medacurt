"""Guards of the repair, each broken in a copy of HEAD: test_hollow_minds2 --no-world must fail (and be green unbroken)."""
import subprocess, sys, os, shutil, io, tarfile
from concurrent.futures import ThreadPoolExecutor
R = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp24"
D = os.path.dirname(os.path.abspath(__file__)) + "/copies"
C, S, A, L = ("sentient/hollow/%s.py" % x for x in ("captive_mind", "social", "ambient", "captive_lines"))
M = [
 ("none", None, "", ""),
 ("1 hold: closeness after the floor", C, "sc = max(sc - near, _hold_over(n))", "sc = max(sc, _hold_over(n)) - near"),
 ("2 watched pens skipped", S, 'if mode == "full" and pa[0] != "pen" and not tap and _in_world', 'if mode == "full" and not tap and _in_world'),
 ("2 whisper silent", S, 'if news and pa[0] == "pen":', 'if False:'),
 ("2 told asleep", S, "if _asleep(H, a) or _asleep(H, b):", "if False:"),
 ("2 tie grown twice", S, "if fid in mates:", "if False:"),
 ("3 event modes refused", C, ' or m in EV_MODES.get(kd, ())\n', "\n"),
 ("4 stale band stamped (v2)", A, "t = now if t is None and heard else t\n                if t is not None:\n                    rec[\"dark_t\"]", "t = now if t is None else t\n                if t is not None:\n                    rec[\"dark_t\"]"),
 ("4 stale shift", A, 'if rec.get("shift_n") is not None and heard:', 'if rec.get("shift_n") is not None:'),
 ("4 stale v1 dark", A, 'if b == "failed" and old is not None and heard:', 'if b == "failed" and old is not None:'),
 ("5 loose hear nothing", C, "    _loose_ambient(H, n, hive, cm, now)\n", "    pass\n"),
 ("6 window for the long loose", S, "if out is not None and 0.0 <= now - out <= PLAN_OPEN_S:", "if True:"),
 ("6 release not stamped", S, '        s["out_t"] = round(now, 1)\n', "        pass\n"),
 ("7 row key verbatim", C, 'lkey = (lkey.replace("%s", LINE_KIND.get(kd, kd or "frame")), lkey.replace("%s", "frame"))', "pass"),
 ("8 remote social runs", S, 'if mode == "off":', "if False:"),
 ("6 tried behind another", S, "        if _tried(p, nid, now):\n            continue ", "        if _tried(p, nid, now) and not _leads(H, p, now, nid, beside):\n            continue "),
 ("lead: beside ignored", S, "if nid is None or lead == beside:", "if nid is None:"),
 ("follow: wait at every bit", C, "if self._upon(npc) if not self.along else self._nearly(ctx):", "if False:"),
 ("follow: no trail", C, "        k = self._upon(npc)\n        self.along = k is not None\n", "        k = None\n        self.along = False\n        self.trail = [self.trail[-1]]\n"),
 ("follow: shut door between not tried", C, "                self._go_at(npc, ctx, c)\n                return True\n", "                return False\n"),
 ("follow: gives up silently", C, "            _door_held(npc, ctx, door, self.kw.get(\"plan\"))\n            return \"fail\"", "            return \"fail\""),
 ("follow: rest not given up beside her", C, "            _halt(self)\n            k = self._upon(npc)\n", "            k = self._upon(npc)\n"),
 ("follow: never loses her", C, "if d > STAY_LOST:", "if False:"),
 ("follow: saw her give it up", C, "saw = ctx.now() -", "saw = False and ctx.now() -"),
 ("follow: hold with her off", C, "add(max(base, _hold_over(n)) if with_her else base, HollowStayWith", "add(base, HollowStayWith"),
 ("follow: a door that gave to both", C, "            if self.pushed:\n                self._saw_door(npc, ctx, was) ", "            if False:\n                self._saw_door(npc, ctx, was) "),
 ("plan: place behind her", C, "if pgoal and self._behind(npc, ctx, pgoal):", "if False:"),
 ("plan: place seen unproved", S, '    _know(me, p["rid"], 0.9, now)\n    return True', "    return True"),
 ("doors: route's own door", C, "g = ROUTE.graph(H, hive) if leg is not None", "g = None if leg is not None"),
 ("doors: router not told", C, "ROUTE.doors_changed(", "(lambda *a: None)("),
 ("doors: slack ignored", C, "    d = _slack_door(hive, *door)\n        self.slack", "    d = None\n        self.slack"),
 ("pen: bars", C, "        if was is not None and any(c and abs(", "        if False and any(c and abs("),
 ("pen: open is a pen", C, "return None if pen is not None and _pen_open(H, pen) else pen", "return pen"),
 ("3 forced only its own modes", C, "    if _forceable(kd, m):\n        rt[\"force\"]", "    if m in _modes(kd) or m in (\"talk\", \"limp\"):\n        rt[\"force\"]"),
 ("9 kin wording", L, "Sisters and cousins", "Mothers and daughters"),
]
tar = subprocess.run(["git", "archive", "HEAD", "sentient", "tests"], cwd=R, capture_output=True, check=True).stdout
T = open(R + "/tests/test_hollow_minds2.py", encoding="utf-8").read()
def one(i):
    name, f, a, b = M[i]
    d = "%s/%d" % (D, i); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    tarfile.open(fileobj=io.BytesIO(tar)).extractall(d, filter="data"); open(d + "/tests/test_hollow_minds2.py", "w", encoding="utf-8").write(T)
    if f:
        p = d + "/" + f; s = open(p, encoding="utf-8").read(); n = s.count(a)
        if n != 1 and not (name[:3] in ("doo", "9 k", "9 kin"[:3]) and n):
            return "%-42s BAD ANCHOR %d" % (name, n)
        open(p, "w", encoding="utf-8").write(s.replace(a, b))
    try:
        r = subprocess.run([sys.executable, "-B", "tests/test_hollow_minds2.py", "--no-world"], cwd=d, capture_output=True, text=True, timeout=400)
    except subprocess.TimeoutExpired:
        return "%-42s TIMEOUT" % name
    fl = [x for x in r.stdout.splitlines() if x.startswith("FAIL")]
    shutil.rmtree(d, ignore_errors=True)
    return "%-42s rc %d, %d FAIL %s %s" % (name, r.returncode, len(fl), "| " + fl[0][5:150] if fl else "", r.stderr[-200:] if r.returncode and not fl else "")
sel = [int(x) for x in sys.argv[1:]] or range(len(M))
with ThreadPoolExecutor(3) as ex:
    for x in ex.map(one, sel): print(x, flush=True)
