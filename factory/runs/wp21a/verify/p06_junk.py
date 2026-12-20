"""Probe P6: junk panel messages through the manager's door (HollowManager.on_message -> Devices.on_message -> the
engine): wrong types, NaN, huge numbers, unknown keys, wrong phases, other places, every message type - no exception
escapes, no error reported, nothing in the hive's records changes, nothing reaches a kind (spies)."""
import os, sys, json, math, copy
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_controls_fuzz as F
from sentient.core import errors
from sentient.hollow import devices as DV, panel as P
from sentient.hollow.manager import HollowManager

errors.reset()
JUNK_POS = [None, "1,2,3", [1, 2], [1, 2, 3, 4], [float("nan"), 0, 0], [float("inf"), 0, 0], [10**30, 0, 0],
            ["a", "b", "c"], {"x": 1}, [True, False, True], [[1], [2], [3]], -1]
JUNK_VAL = [None, float("nan"), float("inf"), -1, 10**18, "x" * 5000, [], {}, [[[]]], True, {"__proto__": 1}, "\u0000"]
TYPES = list(HollowManager.PANEL_MESSAGES)
bad = []
for kind in ("frame", "dynamo", "loom", "orrery", "tk_lab", "tk_ward"):
    F.stand_ins()
    W = F.Walker(kind, 7, witness=True)
    H, hive, dev = W.H, W.hive, W.dev
    spies = F.Spies(W)
    conn = F.Conn("junk")
    a = list(dev["a"])
    before = F.records(W)
    mgr_on = lambda m: HollowManager.on_message(H, conn, m) if hasattr(H, "devices") else None
    msgs = []
    for t in TYPES + ["hdev_unknown", "", None, 7]:
        for pos in JUNK_POS + [a]:
            for key in ("slot", "focus", "tab", "a", "arg", "ph", "op", "name", "q", "by", "page", "cfg", "rid", "final", "reopen"):
                for v in JUNK_VAL:
                    msgs.append({"t": t, "pos": pos, key: v})
    n0 = spies.total()
    exc = 0
    for m in msgs:
        try:
            H.devices.on_message(conn, m)
        except Exception as e:
            exc += 1
            if exc < 3:
                bad.append((kind, "raised", repr(e)[:120], str(m)[:120]))
    # what a junk open may legitimately change: the panel's own lazy state is runtime - compare the hive's records,
    # minus cfg (a junk hdev_cfg is cleaned to nothing or to valid values) - report any change for reading
    after = F.records(W)
    reached = spies.total() - n0
    print(json.dumps({"kind": kind, "msgs": len(msgs), "exceptions": exc, "reached_kind": reached,
                      "records_changed": before != after, "errors": dict(errors.counts()) if hasattr(errors, "counts") else None}))
    if before != after:
        import difflib
        d = list(difflib.unified_diff(json.dumps(json.loads(before), indent=0, sort_keys=True).splitlines(),
                                      json.dumps(json.loads(after), indent=0, sort_keys=True).splitlines(), lineterm="", n=0))
        print("   diff:", d[:12])
    spies.off()
print("bad:", bad)
