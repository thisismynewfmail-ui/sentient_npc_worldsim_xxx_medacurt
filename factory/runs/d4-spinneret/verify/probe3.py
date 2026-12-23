"""Verifier's server probes, part three.  usage: probe3.py <tree> [seed]"""
import sys, json, copy
T = sys.argv[1]; SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 13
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
def ichor_levels():
    "1 her platelets and the silk by the ichor in reach"
    for q in (0.0, 0.2, 0.5, 1.0):
        b = ctx.bed(mind=False); h = b.put("rested"); b.run(3)
        real = ECO.settle
        b.stock("ichor", 0.0 if q == 0 else 13.3 * q * 3 / GH)     # (what a 3 s beat finds; held)
        b.run(GH); print("ichor", q, "sat", b.dev.get("sat"), "plt %.4f silk %.3f" % (h.med["plt"], b.tray("clotsilk")))

@t
def speed():
    "2 a fast clock: ticks of 60 clock s"
    b = ctx.bed(mind=False); h = b.put("rested"); m = b.body0 = h.body.blood
    b.run(1, scale=1.0); 
    for _ in range(3): b.run(1, scale=60.0)
    print("plt", h.med["plt"], "circ", pl(b)["circuit_ml"], "loss", h.body.blood_loss, "silk", b.tray("clotsilk"))

@t
def saved():
    "3 json there and back in mid-draw"
    b = ctx.bed(mind=False); h = b.put("rested"); b.run(70)
    s = json.dumps(b.dev, sort_keys=True, default=str); d2 = json.loads(s)
    for k in list(b.dev): 
        if k in d2 and k in ("st", "proc", "tray"): b.dev[k] = d2[k]
    b.run(10); print(pl(b), K.errors.counts(), h.med["plt"])

@t
def who_refused():
    "4 who may work the hive's levers and who is refused a place"
    b = ctx.bed(mind=False); h = b.put("rested"); b.run(30); b.act("brake")
    for by in (None, "p", "a player", b.H.s.player.id, "w0"): print(by, b.k.restart(b.H, b.hive, b.dev, by), b.k.unjam(b.H, b.hive, b.dev, by))
    for ov in (dict(age=17.9), dict(sex="m")):
        b2 = ctx.bed(mind=False)
        try: print(ov, b2.try_put("rested", **ov))
        except Exception as e: print(ov, "refused", repr(e)[:120])

@t
def intact():
    "5 a session's end: is it 'best' whoever, whatever was taken"
    from sentient.hollow import cantor as C
    b = ctx.bed(mind=False); h = b.put("rested"); b.act("brake"); 
    h.ah["end_t"] = b.now + 5; h.sm.setdefault("taken", {})["end_t"] = b.now + 5
    b.run(10); print("spun", pl(b)["spun_ml"], "notes", {k: v for k, v in (b.hive["eco"].get("cantor") or {}).items() if "w0" in json.dumps(v, default=str)})

@t
def exposure():
    "6 the panel's plasma ahead against what a session then spins; and with no ichor"
    for q in (None, 0.0):
        b = ctx.bed(mind=False); h = b.put("rested"); b.run(1)
        if q is not None: b.stock("ichor", q); b.run(3)
        e = b.k.exposure(b.H, b.hive, b.dev, 0, h.n, h.sm)["plasma_ml"]; s0 = pl(b)["spun_ml"]; end = h.ah["end_t"]
        b.run(end - b.now - 0.5); print("ahead", e, "then", pl(b)["spun_ml"] - s0, "plt", h.med["plt"])

@t
def chores_new():
    "7 a new machine's open chores, empty and with a woman"
    b = ctx.bed(mind=False); print(b.open_chores()); h = b.put("rested"); b.run(5); print(b.open_chores(), b.dev["st"])
@t
def words():
    "8 what the settled dials do over a long unseen stop: restart is unseen after 3 gh, only by a living wright"
    b = ctx.bed(mind=False, near=False); h = b.put("rested", out=True); b.far(20, 2)
    b.k._stop(b.H, b.dev); b.far(100, 10); print("100 s", ECO.running(b.dev), pl(b)["circuit_ml"]); b.far(60, 6); print("160 s", ECO.running(b.dev), b.dev["occ"], pl(b)["circuit_ml"])
