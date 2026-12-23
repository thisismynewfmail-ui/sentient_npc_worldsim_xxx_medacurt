"""The builders' case: `free` behind a step that an earlier world already did.  A tiny kind: level -> free (a when), and an override that
frees her in the same round; then the same with a lock in front.  Run from a worktree."""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests"), os.path.join(os.path.dirname(os.path.dirname(HERE)), "demo", "panel")]
sys.argv = ["gate.py", "--kind", "tk_behind"]
import gate as G
from sentient.hollow import devices as DV, panel as P
import hollowstand as HS
V, S = P.Verb, P.Step
class Behind(DV.Kind):
    kind, label, slots = "tk_behind", "Behind", 2
    def st0(self, dev): return {"on": True}
    def pl(self, dev, i):
        s = dev.setdefault("proc", {}).setdefault("s", [])
        while len(s) <= i: s.append({"lev": False, "open": False})
        return s[i]
    def on_enter(self, H, hive, dev, slot, n, ah, now): self.pl(dev, slot).update(lev=False, open=False)
    def on_free(self, H, hive, dev, slot, nid, n, by, how): self.pl(dev, slot).update(lev=False, open=False)
    def do_level(self, H, hive, dev, slot, arg, by, conn): self.pl(dev, slot)["lev"] = True
    def do_ring(self, H, hive, dev, slot, arg, by, conn): self.pl(dev, slot)["open"] = True
    controls = P.Controls(verbs=[
        V("level", "release", on="slot", label="Level it", when=lambda c: "It is level." if c.v["s.lev"] else None),
        V("ring", "release", label="Ring it true", on="slot"),
        V("free", "release", on="slot", label="Let her out", fx="free", when=lambda c: None if c.v["s.lev"] and c.v["s.open"] else "Level it and ring it first.")],
        seqs=[P.Seq("out", "release", on="slot", steps=[S("level", done=lambda v: v["s.lev"]), S("free", done=lambda v: v["occ"] is None, ready=lambda v: v["s.lev"] and v["s.open"], why="Level it and ring it first.")])],
        locks=[P.Lock("rings", "match", on="slot", verb="ring")], override="Spring it")
HS.standin_kind("tk_behind", cls=Behind, slots=2)
G.sec_verbs(DV.KINDS["tk_behind"], P.compiled("tk_behind"))
print("FAILS", G.FAILS)
