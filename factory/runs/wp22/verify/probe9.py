"""WP-22 verifier probe 9: junk records, a save/reload round trip mid-session, a one-game-day jump, NaN clocks.
Run from the worktree root: PYTHONDONTWRITEBYTECODE=1 python3 -B <this file>"""
import json
import math
import os
import random
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_cantor2 as T            # noqa: E402
from sentient.hollow import alloc as A     # noqa: E402
from sentient.hollow import cantor as C    # noqa: E402

GH, GD = T.GH, T.GD
OUT = []


def say(ok, what):
    OUT.append((ok, what))
    print(("ok   " if ok else "BAD  ") + what)


errs = []
from sentient.core import errors as E
_orig = E.report


def rep(msg, *a, **kw):
    import traceback
    errs.append((msg, traceback.format_exc().strip().splitlines()[-1]))
    return _orig(msg, *a, **kw)


E.report = rep
C.errors.report = rep

HS, H, hive, ids = T._world(10)
T._unit(H, hive, "uK", "keeper", world=True)
hive["eco"]["stock"]["gems"] = 0.0
for i in range(5):
    T._decide(C, H, hive)
# save and reload the hive record (json), go on deciding
rec = json.loads(json.dumps(hive, default=lambda o: None))
cs_ok = True
try:
    json.dumps(hive["eco"]["cantor"])
    json.dumps(hive.get("notes") or {})
    json.dumps(hive.get("missions") or [])
except Exception as e:
    cs_ok = False
    print("     not JSON:", e)
say(cs_ok, "P16 the Cantor's record, notes and missions are JSON-serialisable after 5 decisions")
hive.clear()
hive.update(rec)
H.devices.index_hive(hive)
n0 = len(errs)
for i in range(5):
    T._decide(C, H, hive)
say(len(errs) == n0, "P16b after a JSON round trip the decisions go on without an error (%r)" % errs[n0:][:3])
# a game day's jump (an unloaded hive back), then decisions
H.s.clock.t += GD
n0 = len(errs)
T._decide(C, H, hive)
T._decide(C, H, hive)
say(len(errs) == n0, "P16c a one-game-day jump: decisions without an error (%r)" % errs[n0:][:3])
# junk in the Cantor's record and notes
cs = hive["eco"]["cantor"]
for k, v in (("mv", {"w0": "x", "w1": [None], "w2": [float("nan"), 3]}), ("heart", {"d": 5, "e": None}),
             ("ask", {"w0": 7, 3: "done"}), ("after", {"w0": "dev", "w1": {"dev": None, "t": "x"}}),
             ("t", "soon"), ("dc", float("inf")), ("seen", -1e300), ("view", [1, 2])):
    cs[k] = v
hive["notes"] = {"w0": {"strike": "many", "defy_with": "w1", "sus_t": float("nan")}, "w1": 5}
hive["eco"]["stumble_t"] = float("nan")
n0 = len(errs)
for i in range(3):
    T._decide(C, H, hive)
v = [C.verdict(hive, n) for n in ("w0", "w1", "nobody", None, 5)]
C.note(hive, "w0", "strike")
C.note(hive, "w0", "nonsense")
C.note(hive, None, "strike")
try:
    C.heart_flow(hive, {"id": "d", "occ": []}, float("nan"))
except Exception as e:
    errs.append(("heart_flow on a junk heart entry raised", repr(e)))
C.mend_rate(hive, {"hollow": {"blight": {"until": "x"}}, "deck": "deep"})
C.view(hive)
say(len(errs) == n0, "P16d junk in the Cantor's record and notes: decisions, verdicts %r, notes, flows - no error (%r)"
    % (v, errs[n0:][:3]))
print("\n%d BAD of %d" % (sum(1 for ok, _ in OUT if not ok), len(OUT)))


# a junk entry for a real heart device: every decision after it
HS2 = T._hs()
T.live_kind("sx_heart", **T.HEART_ROW)
try:
    HS_, H2, hive2, ids2 = T._world(4, kinds=("berth", "cradle", "organ"))
    hd = HS2.device(H2, hive2, "sx_heart", deck=2)
    T._unit(H2, hive2, "uK", "keeper", world=True)
    T._decide(C, H2, hive2)
    hive2["eco"]["cantor"]["heart"][hd["id"]] = 5          # (a junk save)
    n0 = len(errs)
    mv0 = list(hive2.get("orders") or [])
    for i in range(4):
        T._decide(C, H2, hive2)
    say(len(errs) == n0, "P17 a junk heart entry for a real Heart (a saved record): 4 decisions - errors %r"
        % [e[1] for e in errs[n0:]][:4])
finally:
    T.forget_live("sx_heart")
print("\n%d BAD of %d" % (sum(1 for ok, _ in OUT if not ok), len(OUT)))
