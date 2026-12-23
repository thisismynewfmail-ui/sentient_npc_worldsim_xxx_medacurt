"""Verifier's server probes, part two.  usage: probe2.py <tree> [seed]"""
import sys, json, math
T = sys.argv[1]; SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 12
sys.path[:0] = [T, T + "/tests"]
sys.dont_write_bytecode = True
import kinds as K
from kinds import ECO, P, D, KS, LG
GH = 50.0
ctx = K.Ctx("spinneret", seed=SEED)
def pl(b): return b.k.look(b.dev, 0)
def t(fn):
    print("\n== " + fn.__doc__)
    try: fn()
    except Exception:
        import traceback; traceback.print_exc()

@t
def eats_after():
    "1 the ledger's units for a woman past her end, out of the world (ichor eaten for silk nobody winds)"
    b = ctx.bed(); h = b.put("rested", out=True)
    end = h.sm["taken"]["end_t"]; b.far(end - b.now + 10, 40)
    lst = ECO._occ_list(b.H.s.npcs, b.dev)
    print("past end by", b.now - end, "eco_units", b.k.eco_units(b.hive, b.dev, "ichor", lst))
    b.hive["moves"] = [{"id": h.sm.get("id") or "w0", "to": "x", "eta": b.now + 500}]
    b.far(60, 60); print("a move under way, +%.0f: occ %s circuit %s sp %s" % (b.now - end, b.dev["occ"], pl(b)["circuit_ml"], b.dev["st"]["sp"]))

@t
def failing_far():
    "2 a failing woman (eased) who leaves the world"
    b = ctx.bed(mind=False); h = b.put("rested"); b.run(70)
    h.n.body.energy = 0.0 if hasattr(h.n.body, "energy") else 0
    h.ah["ease"] = "energy"; D.mark_failing(b.H, h.n, "energy", b.now)
    b.k.ease(b.H, b.hive, b.dev, 0, h.n, h.ah, 1.0, b.now)
    print("eased", pl(b)["hold"], pl(b)["circuit_ml"], "plt", h.med["plt"])
    b.leave(h); print("sm failing", h.sm.get("failing")); p0 = h.sm["med"]["plt"]
    b.far(50, 5); print("plt", p0, "->", h.sm["med"]["plt"], "hold", pl(b)["hold"], "silk", b.tray("clotsilk"))

@t
def faint_far():
    "3 a hold taken in the world (faint / bleed) out of it"
    b = ctx.bed(mind=False); h = b.put("rested"); b.run(60); h.body.parts["l_forearm"]["bleed"] = 0.02; b.run(1); print(pl(b)["hold"])
    b.leave(h); b.far(100, 5); print("hold", pl(b)["hold"], "circuit", pl(b)["circuit_ml"])

@t
def ways():
    "4 blood conserved: every way, plus overrides, out-and-in, twice given back"
    b = ctx.bed(mind=False); h = b.put("rested"); b.run(90)
    tot = h.body.blood + pl(b)["circuit_ml"]; n = h.n
    print("lent", pl(b)["circuit_ml"], "total", tot, "max", n.body.blood_max)
    print("override", b.act("override", 0)); print("after", n.body.blood, pl(b), b.dev["st"], b.dev["occ"])
    print("again", b.H.devices.give_back(b.hive, b.dev, 0, "override", n.id, n), n.body.blood)
    b = ctx.bed(mind=False); h = b.put("rested"); b.run(90); tot = h.body.blood + pl(b)["circuit_ml"]
    b.leave(h); b.far(20, 2); b.come(h); b.run(3); print("leave 20 s, back: total before %.1f after %.1f" % (tot, h.body.blood + pl(b)["circuit_ml"]))
    b.leave(h); b.far(60, 3); b.come(h); b.run(3); print("leave 60 s, back: %.1f" % (h.body.blood + pl(b)["circuit_ml"]))

@t
def junk():
    "5 junk in the record and in messages"
    b = ctx.bed(mind=False); h = b.put("rested"); b.run(20)
    nan = float("nan")
    for bad in (None, [], {"s": None}, {"s": [None]}, {"s": [{"circuit_ml": nan, "ct": nan}]}, {"s": [{"circuit_ml": "x", "hold": 7}]}, {"s": [{"circuit_ml": 1e9, "ct": -1e9}]}, {"s": [{"circuit_ml": -500}]}):
        b.dev["proc"] = bad
        try:
            b.run(3); b.k.vals(b.H, b.hive, b.dev, 0, h.n, h.sm); json.dumps(b.dev["st"], allow_nan=False)
            print(str(bad)[:60], "-> circ", pl(b)["circuit_ml"], "blood", h.body.blood if h.held else ("out", h.n.body.blood))
        except Exception as e: print("RAISED", bad, repr(e))
        if not h.held: print("  let out"); break
    print("errors", K.errors.counts())
    b = ctx.bed(mind=False); h = b.put("rested"); b.run(70); pn = b.panel(0)
    for v, a in (("toggle", [0, 1]), ("toggle", [0, 0, 0]), ("toggle", "x"), ("toggle", [1e9, nan, {}]), ("dial", ["clamp", 5]), ("dial", ["clamp", nan]), ("dial", ["clamp", 0.0]), ("dial", ["clamp", 0.5]), ("dial", ["clamp", 0.8]), ("dial", ["x", 0.5]), ("rinse", {"a": 1}), ("restart", None), ("unjam", None), ("retune", None), ("bobbin", 99), ("snarl", None), ("_stop", None), ("withdraw", None), ("free", None)):
        for s in (0, None, 7, -1, "0", True):
            r = b.H.devices
            try: x = pn.raw(v, s, a)
            except Exception as e: x = "RAISED " + repr(e)
            if str(x).startswith("RAISED"): print(v, s, a, x)
    print("clamp", P.dial(b.dev, "clamp", None, "spinneret"), "st", b.dev["st"], "held", h.held, "errors", K.errors.counts())

@t
def lines_left():
    "6 lines withdrawn, she is not freed, the machine is running: does any hand set them again"
    b = ctx.bed(mind=False); h = b.put("rested"); h.med["plt"] = 0.349; b.run(120); print("why", b.k.why(b.hive, b.dev, pl(b), h.med), pl(b)["circuit_ml"])
    print(b.act("withdraw", 0).ok, pl(b)["lines"], "running", ECO.running(b.dev), "open", b.open_chores())
    b = ctx.bed(mind=False); h = b.put("rested"); print("withdraw at once:", b.act("withdraw", 0), "why", b.k.why(b.hive, b.dev, pl(b), h.med)); b.run(100); print("plt", h.med.get("plt"), "running", ECO.running(b.dev), "open", b.open_chores())

@t
def jam_combo():
    "7 snarl, brake, seal in every order; every state has an open chore and the chore clears it"
    import itertools
    for seqn in list(itertools.permutations(("snarl", "brake", "toggle"))) + [("brake",), ("snarl",), ("toggle",), ("snarl", "brake")]:
        b = ctx.bed(mind=False); h = b.put("rested"); b.run(60); b.free("bloom"); b.free("stock:bloom"); b.eco["stock"]["bloom"] = 3.0
        log = []
        for v in seqn:
            arg = None
            if v == "toggle":
                b.offers(0); arg = list(b.dev["st"]["clue"]["seal"])
            log.append((v, b.act(v, None, arg).ok))
        chain = []
        for _ in range(4):
            o = [c for c in b.open_chores() if c in ("restart", "unjam")]
            if not o: break
            chain.append((o, b.do(o[0])))
        print(log, chain, "running", ECO.running(b.dev), "why", b.k.why(b.hive, b.dev, pl(b), h.med), "bloom", b.stock("bloom"), {k: b.dev["st"].get(k) for k in ("on", "seal", "snarl")})

@t
def rest_left():
    "8 spars lowered, she is freed: the next"
    b = ctx.bed(mind=False); h = b.put("rested"); b.act("spars", 0); b.release(h); b.run(2); print("empty, rest:", b.dev["st"]["rest"]); h2 = b.put("rested", out=True); b.far(20, 2); print("next (out):", b.dev["st"]["rest"])

@t
def broken():
    "9 broken with a woman in it, and mended while sealed"
    b = ctx.bed(mind=False); h = b.put("rested"); b.run(60); tot = h.body.blood + pl(b)["circuit_ml"]; n = h.n
    b.offers(0); b.act("toggle", None, list(b.dev["st"]["clue"]["seal"])); b.let_out(h, "broken"); print("blood", n.body.blood, tot, b.dev.get("broken"), b.open_chores())
