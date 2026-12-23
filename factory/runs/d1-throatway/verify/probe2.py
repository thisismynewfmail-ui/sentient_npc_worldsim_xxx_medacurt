"""Creative mode, the alarm of a car the player aired, the ride's nausea against the exposure."""
import sys, os
sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else "5", "none"]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "probe1.py")).read())
def aired():
    w = TW.Net(ctx, keeper=False); b = w.bed; her = w.put(); b.run(12.0); b.beside(her.dev)
    got = b.act("equalise", 0, dev=her.dev); r = w.until(60, lambda: her.dev is None)
    P_("player airs, never opens:", got.ok, "out after", r, "freed", b.hive["stats"].get("freed"), "alarm", b.hive.get("alarm"), "orders", len(b.hive["orders"]))
def creative():
    for verb, slot, arg in (("vent", None, None), ("reroute", None, "r"), ("equalise", 0, None), ("free", 0, None), ("override", 0, None), ("goods", None, 0)):
        w, her = fly(); b = w.bed; pl = b.H.s.player
        for k in ("creative", "hidden"): setattr(pl, k, True)
        pl.gamemode = pl.mode = "creative"
        from sentient.hollow import alarm as AL
        at = w.st["spine_d2"]
        if verb in ("equalise", "free", "override"): w.until(30, lambda: w.ph(her) == ("open" if verb == "free" else "docked")); at = her.dev
        if verb == "goods": LG.gullet_put(b.hive, 2, {"n": {"plates": 3.0}, "q": []}); b.run(1.0)
        b.beside(at); a0 = b.hive.get("alarm", 0)
        got = b.act(verb, slot, [w.k.trip(her.dev)["cid"], "here"] if arg == "r" else arg, dev=at)
        P_(verb, "hidden", AL.hidden(b.H, "p"), got.ok, got.code, got.text, "alarm", a0, b.hive.get("alarm", 0), "freed", b.hive["stats"].get("freed"))
        b.run(30); P_("   later", b.hive.get("alarm", 0), b.hive["stats"].get("freed"))
def exposure():
    w = TW.Net(ctx); b = w.bed; her = w.put(); b.beside(her.dev); s0 = her.body.nausea
    P_("exposure promised", w.k.exposure(b.H, b.hive, her.dev, 0, her.n, her.sm)); w.until(40, lambda: w.ph(her) == "docked"); b.run(2); P_("nausea", s0, "->", her.body.nausea)
for f in (aired, creative, exposure): sect(f)
