"""Second verifier's probes (server): the wait with a Keeper there, when a rerouted woman is out, out of the world, the real line."""
import sys, os
sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else "5", "none"]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "probe1.py")).read())
def keeper_idle():
    w, her = fly(); b = w.bed; dst = her.dev; w.until(40, lambda: w.ph(her) == "docked"); t0 = b.now
    k = b.H.s.npcs.active[w.keeper]; s = dst["stand"]; k.pos[:] = [s[0]+.5, s[1], s[2]+.5]
    r = w.until(200, lambda: w.ph(her) == "open"); r2 = w.until(200, lambda: her.dev is None)
    P_("a Keeper stands there and does nothing: docked ->open after", r, "then out", r2, "| 1 gh =", ctx.GH)
    w = TW.Net(ctx, keeper=False); b = w.bed; k = TW._keeper(b, w.st["fold"], 1.0); her = w.put(); r = w.until(200, lambda: w.ph(her) == "open"); P_("waiting to launch, a Keeper beside her, no far Keeper: open after", r)
def reroute_time():
    w, her = fly(); b = w.bed; at = w.st["spine_d2"]; b.beside(at); cid = w.k.trip(her.dev)["cid"]
    got = b.act("reroute", None, [cid, "here"], dev=at); f = b.fx("hollow_capsule")[-1]
    P_("reroute: car still travels", f["dur"], "s; held at once?", her.dev is not None, "alarm at once", b.hive.get("alarm"), "log", at.get("log", [])[-1:] )
def waiting_reroute():
    w = TW.Net(ctx, keeper=False); b = w.bed; her = w.put(); w.until(30, lambda: w.ph(her) == "wait"); at = w.st["spine_d2"]; b.beside(at)
    P_("a car that waits: rides offered", w.k.vals(b.H, b.hive, at, None, None, None)["rides"], b.act("reroute", None, ["x", "here"], dev=at))
def far_away():
    for ph in ("board", "fly", "docked", "open"):
        w = TW.Net(ctx); b = w.bed; her = w.put(); w.until(100, lambda: w.ph(her) == ph); dev = her.dev
        b.leave(her); io = b.io; log = []
        for i in range(8):
            b.run(20, step=20, every=20); tk = her.sm.get("taken") or {}
            log.append((i*20+20, dev["occ"][0], (w.k.trip(dev) or {}).get("ph"), tk.get("dev"), tk.get("stage")))
        P_(ph, log, "orders", len(b.hive.get("orders") or ()), "stat", her.sm.get("pos"))
def real_line():
    w, her = fly(); b = w.bed; b.free("pneuma"); at = w.st["fold"]; b.beside(at); P_("before", b.line("pneuma"))
    got = b.act("vent", None, dev=at); L = [b.line("pneuma")]
    for i in range(6): b.run(1.0); L.append(b.line("pneuma"))
    P_("line after vent", L, w.ph(her), w.k.trip(her.dev) and w.k.trip(her.dev)["coast"])
def same_deck():
    w = TW.Net(ctx); b = w.bed; d = b.device("throatway", var="recovery"); her = w.put(at="spine_d2"); b.hive["orders"][0]["to"] = b.device("cradle", deck=2)["id"]
    P_("same deck", w.k.target(b.H, b.hive, w.st["spine_d2"], her.nid, b.now)[1], "send", w.k.send(b.H, b.hive, w.st["spine_d2"], 0, d["id"]), w.k.target(b.H, b.hive, w.st["spine_d2"], her.nid, b.now)[1])
for f in (keeper_idle, reroute_time, waiting_reroute, far_away, real_line, same_deck): sect(f)
def keeper_trace():
    w, her = fly(); b = w.bed; dst = her.dev; w.until(40, lambda: w.ph(her) == "docked"); t0 = b.now
    k = b.H.s.npcs.active[w.keeper]; s = dst["stand"]; k.pos[:] = [s[0]+.5, s[1], s[2]+.5]; last = None
    while b.now - t0 < 250:
        b.run(.5, step=.5, every=.5); x = (w.ph(her), her.dev is not None, dst["st"]["dock"])
        if x != last: P_("  docked +%.1f" % (b.now - t0), x); last = x
sect(keeper_trace)
