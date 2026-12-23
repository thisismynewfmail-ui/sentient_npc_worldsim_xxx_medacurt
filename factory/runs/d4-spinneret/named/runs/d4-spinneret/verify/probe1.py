"""Verifier's server probes of the Clot Spinneret on the per-kind runner's bed.  usage: probe1.py <tree with tests/kinds> [seed]"""
import sys, copy
T = sys.argv[1]; SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 11
sys.path[:0] = [T, T + "/tests"]
sys.dont_write_bytecode = True
import kinds as K
from kinds import ECO, P, D, KS, LG
GH = 50.0
ctx = K.Ctx("spinneret", seed=SEED)
def H(t): print("\n== " + t)
def pl(b): return b.k.look(b.dev, 0)

def t(fn):
    H(fn.__doc__ or fn.__name__)
    try: fn()
    except Exception:
        import traceback; traceback.print_exc()

@t
def past_end():
    "1 out of the world, past her session's end"
    b = ctx.bed(); h = b.put("rested", out=True)
    end = h.sm["taken"].get("end_t"); print("end", end - b.now, "HELD_BOUND", D.HELD_BOUND)
    b.far(end - b.now - 5, 20)
    print("before end", pl(b)["circuit_ml"], b.dev["st"]["sp"], b.used("ichor"), b.tray("clotsilk"), b.dev["proc"].get("wound"))
    b.far(6, 6)
    for i in range(5):
        i0, w0 = b.used("ichor"), b.dev["proc"].get("wound")
        b.far(4, 4)
        print("  +%5.1f after end: circuit %.0f sp %s eff %s ichor used %.3f wound %.4f occ %s bl %s" % (b.now - end, pl(b)["circuit_ml"], b.dev["st"]["sp"], pl(b)["eff"], b.used("ichor") - i0, (b.dev["proc"].get("wound") or 0) - (w0 or 0), b.dev["occ"], h.sm["med"].get("bl")))

@t
def past_end_world():
    "2 in the world, past her session's end"
    b = ctx.bed(mind=False); h = b.put("rested")
    h.ah["end_t"] = b.now + 60; h.sm.setdefault("taken", {})["end_t"] = b.now + 60
    b.run(59); print(pl(b)["circuit_ml"], b.dev["st"]["sp"])
    b.run(17); print(pl(b)["circuit_ml"], b.dev["st"]["sp"], pl(b)["hold"])

@t
def no_ichor():
    "3 no ichor at all: platelets drawn, silk made"
    for q in (0.0,):
        b = ctx.bed(mind=False); h = b.put("rested"); b.stock("ichor", q)
        b.run(GH)
        v = b.k.vals(b.H, b.hive, b.dev, 0, h.n, h.sm)
        print("sat", b.dev.get("sat"), "plt", h.med["plt"], "silk", b.tray("clotsilk"), "circuit", pl(b)["circuit_ml"], "spun", pl(b)["spun_ml"], "|", v["word"], "|", v["turns"], v["broth"], v["wound_h"], v["gland"], v["strand"])

@t
def false_bobbin():
    "4 a woman put out of the world where others' bobbins were wound: the first words she gets in the world"
    b = ctx.bed(mind=False); b.dev.setdefault("proc", {})["wound"] = 12.4
    h = b.put("rested", out=True); b.far(10, 10); b.come(h); b.events.clear() if hasattr(b.events, "clear") else None
    b.run(60); print("wound", b.dev["proc"]["wound"], "bob_n", h.ah.get("bob_n"), "events", b.events[:10])

@t
def chill():
    "5 the chill as the circuit comes back (rinse)"
    b = ctx.bed(mind=False); h = b.put("rested"); b.run(120); b.events.clear(); h.ah.pop("evt", None)
    print(b.act("brake").ok); n0 = pl(b)["circuit_ml"]; b.run(20); print("given back", n0 - pl(b)["circuit_ml"], "events", b.events)

@t
def loads():
    "6 the panel's load / toll when nothing is drawn"
    for how in ("floor", "bleed", "lines", "dark"):
        b = ctx.bed(mind=False); h = b.put("rested"); b.run(70)
        if how == "floor": h.med["plt"] = 0.35; b.run(20)
        if how == "bleed":
            h.body.parts["l_forearm"]["bleed"] = 0.2; b.run(1)
        if how == "lines":
            h.med["plt"] = 0.35; b.run(20); print(b.act("withdraw", 0).ok)
        if how == "dark": b.bank(0.0); b.run(20)
        p = b.panel(0); 
        v = p.vals
        print(how, "why", b.k.why(b.hive, b.dev, pl(b), h.med), {k: v[k] for k in v if any(s in k for s in ("toll", "load", "held.arms", "held.bleed", "word", "count"))} )
        print("   vals()", {k: b.k.vals(b.H, b.hive, b.dev, 0, h.n, h.sm)[k] for k in ("word", "floor_in", "braked", "pace", "bleed")})

@t
def far_loss():
    "7 one long step against many, a woman with some blood loss"
    for bl in (0.03, 0.05, 0.08, 0.095, 0.12):
        out = []
        for steps in (1, 60, 1200):
            b = ctx.bed(); h = b.put("rested", out=True)
            m = h.sm["med"]; m["bl"] = bl; m["bl_t"] = b.now; m.setdefault("bmax", 4000)
            b.far(150, steps if steps < 1200 else 150)
            out.append(tuple(round(x, 4) for x in (m.get("plt", 0), m["bl"], pl(b)["circuit_ml"], b.tray("clotsilk"))))
        print(bl, out)
