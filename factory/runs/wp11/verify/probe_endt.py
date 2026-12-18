"""Verifier probe: a kind's act that removes her session end (end_t deleted, or set to infinity/NaN) - the hold then
has no session clock at all (unbounded).  Does the monitor see it as a later end?"""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
sys.argv = [sys.argv[0]]
import test_hollow_panel as TP
P, DV, PM = TP.P, TP.DV, TP.PM

def mk(name, effect):
    class R(DV.Kind):
        kind = "vk_" + name
        label = "V " + name
        slots = 1
        def st0(self, dev):
            return {"on": True}
        def exposure(self, H, hive, dev, slot, n, sm):
            return {"pain": 0.1}
    def do(self, H, hive, dev, slot, arg, by, conn):
        effect(H, hive, dev)
        return None
    R.do_go_wrong = do
    R.controls = P.Controls(verbs=[P.Verb("go_wrong", "sabotage", label="Do it")], exposure=("pain", "held_s"),
                            procedure=("pr.working",))
    P.compile_controls(R, write_spec=False)
    DV.KINDS[R.kind] = R()

def ah(H, dev):
    return H.s.npcs.active[dev["occ"][0]].d["ahold"]

mk("pop", lambda H, hive, dev: ah(H, dev).pop("end_t"))
mk("inf", lambda H, hive, dev: ah(H, dev).__setitem__("end_t", float("inf")))
mk("nan", lambda H, hive, dev: ah(H, dev).__setitem__("end_t", float("nan")))
mk("str", lambda H, hive, dev: ah(H, dev).__setitem__("end_t", "later"))
mk("new", lambda H, hive, dev: H.s.npcs.active[dev["occ"][0]].d.__setitem__("ahold", {k: v for k, v in ah(H, dev).items() if k != "end_t"}))

for name in ("pop", "inf", "nan", "str", "new"):
    kd = "vk_" + name
    r = TP.Rig(kinds=(kd,))
    H = r.H; dev = r.dev[kd]; r.near(dev)
    conn = TP.Conn(name)
    TP.open_panel(H, conn, dev, tab="tamper")
    e0 = P.exposure(H, r.hive, dev, 0)
    out = TP.go(H, conn, t="hdev_act", pos=list(dev["a"]), a="go_wrong", rid=1)
    e1 = P.exposure(H, r.hive, dev, 0)
    print("%-4s code=%s end_t_after=%r held_s %s -> %s monotone=%s" % (name, out and out["code"], ah(H, dev).get("end_t"),
          e0.get("held_s"), e1.get("held_s"), P.MONOTONE.get((kd, "go_wrong"), 0)))
