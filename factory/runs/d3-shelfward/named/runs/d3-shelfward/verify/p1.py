"""verifier probes, server lens. run from a tree holding tests/kinds/__init__.py (the wp31r runner)"""
import sys, os, copy, json, traceback, random, collections
sys.path.insert(0, os.getcwd()); sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
import test_hollow_kind as T
from sentient.hollow import economy as ECO, background as BG, panel as P, kindspec as KS
from sentient.hollow.devices import KINDS
r = T.Run("shelfward", 5, False)
def ctx(): return r.ctx("V")
want = sys.argv[1:]
def probe(f):
    if want and f.__name__ not in want: return f
    print("\n== " + f.__name__, "-", (f.__doc__ or "").strip())
    try: f()
    except Exception: traceback.print_exc(limit=-6, file=sys.stdout)
    return f

@probe
def events_lost():
    "a word stamped between two ticks at a clock that is no round number: does the neighbour hear each?"
    for frac in (0.0, 0.0004, 0.0007):
        bed = ctx().bed(mind=False); a = bed.put("rested", slot=0); bed.put("rested", slot=5)
        bed.H.s.clock.t += frac; bed.run(3); n = 0; N = 40
        for i in range(N):
            k0 = sum(1 for e in bed.events if e[1] == a.nid and e[2] == "grille")
            bed.k._lift(bed.hive, bed.dev, 7, bed.now); bed.run(5)
            n += sum(1 for e in bed.events if e[1] == a.nid and e[2] == "grille") > k0
        print("  clock +%.4f: heard %d of %d lifts" % (frac, n, N))

@probe
def junk():
    "junk in a save: does the tier heal or raise every beat?"
    from sentient.core import errors
    for path, v in [("proc.up", []), ("proc.up", {"x": 1}), ("proc.up", {"3": "soon"}), ("proc.up", {"44": None}), ("proc.thread", "x"), ("proc.thread", {"at": "q", "k": None, "t": None}),
                    ("st.w", "x"), ("st.w", float("nan")), ("st.jam", "x"), ("st.jam", -1), ("st.jam", 99999), ("st.sp", None), ("st.sp", float("nan")), ("proc.temp", "cold"), ("proc.din", float("inf")),
                    ("proc.mia", None), ("proc", []), ("proc.sp_until", "x"), ("proc.bell_t", "x"), ("proc.owe", "x"), ("proc.dark_t", "x"), ("proc.bar_t", "x"), ("proc.lift_t", "x"), ("res", "x"), ("res", [1, 2])]:
        bed = ctx().bed(mind=False); w = bed.put("rested", slot=2); bed.run(2)
        d = bed.dev
        ks = path.split(".")
        o = d
        for k in ks[:-1]: o = o.setdefault(k, {})
        o[ks[-1]] = copy.deepcopy(v)
        bad = []
        for _ in range(3):
            try: bed.k.work(bed.H, bed.hive, d, 1.0, bed.now)
            except Exception as e: bad.append("work %s %s" % (type(e).__name__, e))
            try: bed.k.tick(bed.H, bed.hive, d, 2, w.n, w.ah, 1.0, bed.now)
            except Exception as e: bad.append("tick %s %s" % (type(e).__name__, e))
            try: bed.k.vals(bed.H, bed.hive, d, 2, w.n, w.sm)
            except Exception as e: bad.append("vals %s %s" % (type(e).__name__, e))
            bed.H.s.clock.t += 1
        print("  %-14s %-22r %s" % (path, v, "RAISES x%d: %s" % (len(bad), collections.Counter(bad).most_common(2)) if bad else "ok w=%s g=%s" % (d["st"].get("w"), d["st"].get("g"))))

@probe
def jam_sweep():
    "a jammed niche's bar against the reservations' sweep and the doors"
    bed = ctx().bed(mind=False); bed.put("rested", slot=0)
    print("  jam", bed.act("jam_open"), bed.dev["st"]["jam"], bed.dev.get("res"))
    BG._sweep(bed.H, bed.hive); print("  after sweep res", bed.dev.get("res"), "free slot now", bed.D.free_slot(bed.dev))
    w = bed.put("rested"); print("  the next woman between sweep and work goes to niche", w.slot, "jam bits", bed.dev["st"]["jam"])
    bed.run(60); print("  a minute on: held", w.held, "g", bed.dev["st"]["g"], "grille", bed.panel(w.slot).vals.get("grille"))

@probe
def entry_open():
    "how long after she is put in can she be freed with no lock at all?"
    bed = ctx().bed(mind=False); w = bed.put("rested", slot=4)
    for t in (0, 10, 25, 31):
        bed.run(t - (bed.now - bed.t0)) if t else bed.run(0.5)
        o = bed.offers(4)
        print("  %4.1fs g=%s offered: %s" % (bed.now - bed.t0, bed.dev["st"]["g"], sorted((k[0], getattr(v, "why", None) if not isinstance(v, dict) else v.get("why")) for k, v in o.items() if k[0] in ("free", "prise", "tumble"))))

@probe
def dark_put():
    "a tier open in the dark (w 0): what happens to a woman put in, and the log"
    bed = ctx().bed(mind=False); bed.fill("rested", 3); bed.dev["st"]["w"] = 0.0; bed.bank(0.0); bed.run(5)
    print("  in after 5 s:", sum(map(bool, bed.dev["occ"])))
    for i in range(5):
        try: w = bed.put("rested"); bed.run(3); print("   put", i, "held after 3 s", w.held)
        except Exception as e: print("   refused", e); 
    print("  logs", [x.get("k") if isinstance(x, dict) else x for x in (bed.D.logs.get(bed.dev["id"]) or [])])

@probe
def dark_cold():
    "the floor in the dark against 'held at 18 C or more'"
    bed = ctx().bed(mind=False); w = bed.put("rested"); bed.dev["st"]["w"] = 1.0; bed.bank(0.0); bed.run(400)
    print("  temp", bed.dev["proc"]["temp"], "exposure", bed.k.exposure(bed.H, bed.hive, bed.dev, w.slot, w.n, w.sm), "her body", w.body.temp)

@probe
def hidden():
    "creative mode: every verb by a hidden player raises nothing, now or later"
    for verbs in (["spouts"], ["jam_open"], ["bl_open", "bl_pawl"], ["prise"], ["open_tier"], ["prise", "free"]):
        bed = ctx().bed(mind=False); bed.fill("rested", 5); bed.run(35); bed.equip("hive_sigil")
        p = bed.H.s.player
        for at in ("mode", "creative"):
            pass
        from sentient.hollow import alarm as AL
        was = AL.hidden
        hid = [m for m in dir(p) if "creat" in m or "mode" in m or "invis" in m]
        try: p.gamemode = "creative"
        except Exception: pass
        p.creative = True
        got = [bool(bed.act(v, 1 if v in ("prise", "free") else None)) for v in verbs]
        print("  ", verbs, got, "hidden():", was(bed.H, p.id), "alarm", bed.hive.get("alarm"), "sab", bed.dev.get("sab"), end=" | ")
        if "bl_pawl" in verbs:
            bed.bank(0.0); bed.run(20)
            print("dark: in", sum(map(bool, bed.dev["occ"])), "alarm", bed.hive.get("alarm"), "missing", bed.hive.get("missing"), bed.hive.get("freed"))
        else: print()

@probe
def sap():
    "is the lift's sap also drawn per head by the settle?"
    bed = ctx().bed(mind=False); bed.fill("rested", 10); bed.run(40); u0 = bed.used("sap"); bed.free("sap"); bed.run(50); print("  sap used in a game hour with ten women and no lift:", bed.used("sap") - u0, "line", bed.line("sap"))

@probe
def two_days_60x():
    "two game days at 60x, ten minds: how often the thread, how many copies of a memory, the unknown feeling"
    bed = ctx().bed(); ws = bed.fill("rested", 10); bed.run(2400, scale=60.0, step=3.0)
    print("  thread", bed.dev["proc"].get("thread"), "w", bed.dev["st"]["w"])
    c = collections.Counter(e[2] for e in bed.events); print("  events", dict(c), "real seconds 40, ten women")
    held = [w for w in ws if w.n is not None]
    mem = collections.Counter()
    for w in held:
        for m in w.memories: mem[(w.nid, str(m)[:70] if not isinstance(m, dict) else m.get("text", "")[:70])] += 1
    print("  most copies of one memory:", mem.most_common(3))
    for w in held[:2]: print("  ", w.mode, {k: round(v, 2) for k, v in w.n.mind.emotions.items() if v > .01})
    print("  unknown feelings:", sorted({e for w in held for e in w.n.mind.emotions} - set(__import__("sentient.life.mind", fromlist=["EMOTIONS"]).EMOTIONS)))
    print("  modes", collections.Counter(w.mode for w in held), "wise", sum(1 for w in held if w.ah.get("wise")))
