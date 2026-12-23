"""What a player beside the station sees after `reroute`: where she stands, against the car's remaining way."""
import os, sys
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests")]
import tests.kinds.throatway as TK
import test_hollow_kind as R
seen = {}
def probe(ctx):
    w = TK.Net(ctx); b = w.bed
    b.line("pneuma", .9); b.free("pneuma", "sap")
    her = w.put()
    for _ in range(200):
        b.run(.1, every=.1)
        st = w.st["fold"]["st"]; ph = w.ph(her)
        if ph and ph not in seen: seen[ph] = (dict(her.dev["st"]), round(b.k.vals(b.H, b.hive, her.dev, 0, b.H.s.npcs.active.get(her.nid), {})["hatch"], 2))
        if ph == "board": last = (dict(st)["dock"], round(w.k.trip(her.dev)["c"], 2)); seen["board_last"] = last
        if her.dev is w.st["spine_d3"]: break
    d = w.st["spine_d2"]; n = b.H.s.npcs.active[her.nid]
    cid = b.k.trip(her.dev)["cid"]
    print("act", b.act("reroute", None, [cid, "here"], dev=d))
    print("fx", b.fx("hollow_capsule")[-1]); print("held", n.d.get("ahold"), "pos", getattr(n, "pos", None), "stand", d["stand"], "st", d["st"])
    print(seen)
TK.CHECKS = [("probe", probe)] if hasattr(TK, "CHECKS") else None
print([x for x in dir(TK) if not x.startswith("__")])
