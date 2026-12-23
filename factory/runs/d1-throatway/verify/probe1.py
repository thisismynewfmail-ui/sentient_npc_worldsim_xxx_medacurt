"""Verifier's probes of the Throatway Station's server side.  Run from a worktree root."""
import sys, os, json, copy, math, traceback
ROOT = os.getcwd(); sys.path[:0] = [os.path.join(ROOT, "tests"), ROOT]
import kinds as K
import importlib.util
from sentient.hollow import devices as D, economy as ECO, logistics as LG, panel as P
from sentient.core import errors
sp = importlib.util.spec_from_file_location("tw", os.path.join(ROOT, "tests/kinds/throatway.py")); TW = importlib.util.module_from_spec(sp); sp.loader.exec_module(TW)
SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 5
ctx = K.Ctx("throatway", seed=SEED)
def P_(*a): print(*a, flush=True)
def fly(**kw):
    w = TW.Net(ctx, **kw); her = w.put(); assert w.until(30, lambda: w.ph(her) == "fly") is not None; return w, her
def sect(f):
    P_("==", f.__name__)
    try: f()
    except Exception: traceback.print_exc(limit=5, file=sys.stdout)

def reroute():
    for way in ("here", "lock"):
        w, her = fly(); b = w.bed; at = w.st["spine_d2"]; b.beside(at); b.run(1.0)
        k0 = w.k.trip(her.dev); src = her.dev
        P_(way, "in the tube, done", round(w.k.done(k0, b.now), 2), "she at", [round(x,1) for x in her.n.pos])
        t0 = b.now; got = b.act("reroute", None, [k0["cid"], way], dev=at)
        fx = b.fx("hollow_capsule")[-1]
        dst = at if way == "here" else w.st["surface_lock"]
        P_("  ok", got.ok, got.text, "| car fx dur", fx["dur"], "to", fx["to"] == dst["id"], "| clock moved", b.now - t0, "| held", her.dev is not None,
           "| pos", [round(x,1) for x in her.n.pos], "dst stand", dst["stand"], "| alarm", b.hive.get("alarm"), "freed", b.hive["stats"].get("freed"), "| dst st", dst["st"], "trip", w.k.trip(dst))
def override():
    w, her = fly(); b = w.bed; b.run(1.0); dev = her.dev; b.beside(dev)
    got = b.act("override", 0, dev=dev); P_("override mid-tube:", got, "held", her.dev is not None, [round(x,1) for x in her.n.pos], dev["stand"], [ (f["from"], f["dur"]) for f in b.fx("hollow_capsule")])
def goods_full():
    for full in (False, True):
        w = TW.Net(ctx); b = w.bed
        LG.gullet_put(b.hive, 2, {"n": {"plates": 30.0, "silk": 7.5}, "q": [{"k": "bread", "n": 2}]})
        b.line("pneuma", 0.0); b.run(1.0, every=1.0); dev = w.st["spine_d2"]; b.beside(dev)
        inv = b.H.s.player.inv
        P_("inv class", type(inv).__module__, type(inv).__name__, "slots", len(inv.slots))
        if full:
            for i in range(len(inv.slots)): inv.slots[i] = {"k": "axe_iron", "n": 1}
        g0 = copy.deepcopy(LG._st(b.hive)["gullet"][1]); s0 = [dict(x) for x in inv.slots if x]
        for i in range(3):
            got = b.act("goods", None, 0, dev=dev); P_(" full" if full else " room", got.code, got.text, "gullet", json.dumps(g0)[:200], "->", json.dumps(LG._st(b.hive)["gullet"][1])[:200], "proc items", dev["proc"].get("items"))
            b.wait(5)
        if not full: P_("  got", [x for x in inv.slots if x and x not in s0])
def far_breaks():
    for how in ("broken", "dark", "off", "jam", "lock"):
        w, her = fly(); b = w.bed; dst = her.dev
        if how == "broken": a = dst["a"]; b.D.on_block_broken(a[0], a[1], a[2], None, 0, None, "test")
        elif how == "dark": b.D.power_fail(b.hive, [dst])
        elif how == "off": dst["on"] = False
        elif how == "jam": dst["jam"] = True
        else: ECO.sabotage(b.H, b.hive, dst, "lockout:2", "p", b.now)
        r = w.until(150, lambda: her.dev is None)
        P_(how, "out after", r, "pos", [round(x,1) for x in her.n.pos], "stand", dst["stand"], "occ", dst["occ"], "in dev", her.dev and her.dev["id"], w.ph(her))
def saveload():
    w, her = fly(); b = w.bed; dst = her.dev
    dst["proc"] = json.loads(json.dumps(dst["proc"])); w.until(60, lambda: w.ph(her) == "docked"); P_("json trip ->", w.ph(her))
    for junk in ({}, {"id": None}, {"ph": "zzz"}, {"t": "x"}, {"t": float("nan")}, {"t1": None}, {"t0": None}, {"c": "a"}, {"ph": 5}, {"s": "q"}, {"dep": None, "t1": "q"}, {"from": 3}):
        for ph in ("board", "wait", "fly", "docked", "eq", "open"):
            try:
                w = TW.Net(ctx, keeper=False); b = w.bed; her = w.put(); T = w.k.trip(her.dev)
                T.update({"ph": ph, "t1": b.now + 5}); 
                if junk == {}: T.clear()
                else: T.update(junk)
                n0 = len(errors.REPORTS) if hasattr(errors, "REPORTS") else None
                r = w.until(220, lambda: her.dev is None)
                if r is None: P_("  STUCK", junk, ph, w.k.trip(her.dev))
                w.k.vals(b.H, b.hive, w.st["fold"], 0, None, None)
            except Exception as e: P_("  EXC", junk, ph, type(e).__name__, e)
def steps():
    for st, ev in ((0.25, 0.25), (0.5, 1.0), (2.0, 5.0), (10.0, 20.0), (50.0, 50.0)):
        w = TW.Net(ctx); b = w.bed; b.line("pneuma", .9); her = w.put(); t0 = b.now; log = []
        last = None
        while b.now - t0 < 240 and her.dev is not None:
            b.run(ev, step=st, every=ev); p = w.ph(her)
            if p != last: log.append((round(b.now - t0, 1), p)); last = p
        P_(st, ev, log, "nausea %.3f" % her.body.nausea, "fx", len(b.fx("hollow_capsule")), "ev", sorted(set(her.events)))
def leave_mid():
    for ph in ("board", "fly", "docked"):
        w = TW.Net(ctx); b = w.bed; her = w.put(); w.until(60, lambda: w.ph(her) == ph)
        dev = her.dev; b.leave(her); b.run(300, step=20, every=20); P_(ph, "out of the world 300 s:", w.k.trip(dev) and w.k.trip(dev)["ph"], dev["st"], "occ", dev["occ"])
        b.come(her); b.D.held.add(her.nid); r = w.until(60, lambda: her.dev is None); P_("   back: out after", r)
def two():
    w = TW.Net(ctx); b = w.bed; h1 = w.put(); h2 = w.put(at="surface_lock"); fl = []
    for i in range(200):
        b.run(1.0, step=.5, every=1.0); fl.append((w.ph(h1), w.ph(h2)))
        occ = [d["occ"][0] for d in w.st.values() if d["occ"][0]]
        if len(occ) != len(set(occ)): P_("double", occ)
    import itertools; P_([k for k, _ in itertools.groupby(fl)])
def order_changes():
    w, her = fly(); b = w.bed; b.hive["orders"] = []; r = w.until(120, lambda: her.dev is None); P_("order dropped in the tube: out after", r)
    w = TW.Net(ctx); b = w.bed; her = w.put(); b.hive["orders"] = []; r = w.until(120, lambda: her.dev is None); P_("no order: out after", r)
    w = TW.Net(ctx); b = w.bed; her = w.put(); b.hive["orders"][0]["to"] = "nope"; r = w.until(120, lambda: her.dev is None); P_("dead goal: out after", r)
    w, her = fly(); b = w.bed; src = b.hive["devices"].pop(w.st["fold"]["id"]); r = w.until(120, lambda: her.dev is None); P_("source station gone:", r)
def vent():
    w, her = fly(); b = w.bed; at = w.st["fold"]; b.beside(at); a0 = b.hive.get("alarm", 0); p0 = b.line("pneuma"); her2 = w.put()
    got = b.act("vent", None, dev=at); P_("vent", got, p0, "->", b.line("pneuma"), "alarm", a0, b.hive.get("alarm")); b.run(2)
    P_(w.ph(her), her.dev["st"], w.k.trip(her.dev)["coast"], at["st"]); r = w.until(60, lambda: her.dev is None); P_("out", r, "second", w.ph(her2), her2.dev and w.k.trip(her2.dev)["why"])
def junk():
    w, her = fly(); b = w.bed; at = w.st["spine_d2"]; b.beside(at); cid = w.k.trip(her.dev)["cid"]
    for a in ("reroute", "goods", "wheels", "vent", "equalise", "air", "free", "dial", "speak", "tap", "unjam", "restart", "meet", "send", "goods "):
        for arg in (None, [], [cid], [cid, "x"], [cid, "here", 1], [None, None], {"a": 1}, "x"*5000, 1e308, float("nan"), -1, [[cid], "here"], True, ["soft", 9], ["soft", "nan"], ["soft", 1.4]):
            for slot in (None, 0, 5, -1, "0"):
                try:
                    got = b.act(a, slot, arg, dev=at)
                    if got.ok and a not in ("speak", "tap"): P_("  OK?", a, slot, str(arg)[:40], got.text)
                except AssertionError as e: pass
                except Exception as e: P_("  EXC", a, slot, str(arg)[:40], type(e).__name__, e)
    P_("still rides", her.dev is not None, w.ph(her), "MONO", dict(P.MONOTONE))
def learn():
    from sentient.hollow import social as SOC
    c = [0]; o = SOC.learn
    def f(*a, **k): r = o(*a, **k); c.append(r); return r
    SOC.learn = f; N = 0
    try:
        w = TW.Net(ctx, mind=False); w.bed.H.s.npcs.rng.random = lambda: 0.05; her = w.put(); her.pin(count=1.0, fear=0.0); w.until(60, lambda: w.ph(her) == "docked"); w.bed.run(2.0)
        P_("learn calls", c, (w.bed.hive.get("soc") or w.bed.hive.get("social") or {}).get("rum") if True else 0)
    finally: SOC.learn = o
def rider_failing():
    w = TW.Net(ctx); b = w.bed; her = w.put(); her.sm["failing"] = {"t": b.now, "v": "blood"}; t = w.until(60, lambda: w.ph(her) == "fly"); P_("failing: launched after", t, her.sm.get("failing"))
    w = TW.Net(ctx); b = w.bed; her = w.put(); her.set(blood=3000.0) if True else 0; r = w.until(60, lambda: w.ph(her) == "fly" or her.dev is None); P_("low blood", r, w.ph(her), her.body.blood, her.sm.get("failing"))
if "none" not in sys.argv[2:3]:
  for f in (reroute, override, goods_full, far_breaks, steps, leave_mid, two, order_changes, vent, junk, learn, rider_failing, saveload):
      if len(sys.argv) < 3 or f.__name__ in sys.argv[2].split(","): sect(f)
