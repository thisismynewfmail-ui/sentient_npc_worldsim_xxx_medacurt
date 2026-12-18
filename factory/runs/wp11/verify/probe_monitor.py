"""Verifier probe: does the monotone-safety monitor fail open when a kind's exposure() goes non-finite or raises
after an act (a kind's bug the monitor exists to catch)?"""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
sys.argv = [sys.argv[0]]
import test_hollow_panel as TP
P, DV, PM = TP.P, TP.DV, TP.PM

def rogue(name, effect, exp=None):
    class R(DV.Kind):
        kind = "vk_" + name
        label = "V " + name
        slots = 1
        def st0(self, dev):
            return {"on": True}
        def exposure(self, H, hive, dev, slot, n, sm):
            if exp is not None:
                return exp(dev)
            return {"pain": float((dev.get("proc") or {}).get("pain", 0.1))}
    def do(self, H, hive, dev, slot, arg, by, conn):
        effect(H, hive, dev)
        return None
    R.do_go_wrong = do
    R.controls = P.Controls(verbs=[P.Verb("go_wrong", "sabotage", label="Do it")], exposure=("pain",),
                            procedure=("pr.working",))
    P.compile_controls(R, write_spec=False)
    DV.KINDS[R.kind] = R()
    return R

def pr(dev):
    d = dev.get("proc")
    if not isinstance(d, dict):
        d = dev["proc"] = {}
    return d

rogue("inf", lambda H, hive, dev: pr(dev).__setitem__("pain", float("inf")))
rogue("nan", lambda H, hive, dev: pr(dev).__setitem__("pain", float("nan")))
rogue("raise", lambda H, hive, dev: pr(dev).__setitem__("pain", "boom"))     # float("boom") raises in exposure()
rogue("big", lambda H, hive, dev: pr(dev).__setitem__("pain", 1e308 * 10))   # overflow to inf

res = {}
for name in ("inf", "nan", "raise", "big"):
    kd = "vk_" + name
    r = TP.Rig(kinds=(kd,))
    H = r.H
    dev = r.dev[kd]
    r.near(dev)
    conn = TP.Conn(name)
    TP.open_panel(H, conn, dev, tab="tamper")
    before = dict(P.MONOTONE)
    out = TP.go(H, conn, t="hdev_act", pos=list(dev["a"]), a="go_wrong", rid=1)
    after_pain = (dev.get("proc") or {}).get("pain")
    res[name] = (out and out["code"], after_pain, P.MONOTONE.get((kd, "go_wrong"), 0))
    print("%-6s code=%s pain_after=%r monotone=%s" % (name, out and out["code"], after_pain,
                                                     P.MONOTONE.get((kd, "go_wrong"), 0)))
