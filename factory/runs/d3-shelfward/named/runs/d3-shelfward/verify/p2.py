import sys, os
sys.argv = [sys.argv[0], "none"] + sys.argv[1:]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "p1.py")).read().split("@probe")[0])
mode = sys.argv[2]
if mode == "temp":
    from sentient.hollow import kindspec as KS
    for ex in (0.1, 0.08, 0.05):
        KS.SPECS["shelfward"]["body"]["exertion"] = ex
        for sc, step in ((1, None), (60, 3.0), (60, 60.0), (60, 600.0)):
            bed = ctx().bed(mind=False); w = bed.put("rested"); hist = []
            for _ in range(6):
                bed.run(200, scale=sc, step=step); hist.append(round(w.body.temp, 2) if w.n is not None else None)
            print(" exertion", ex, "scale", sc, "step", step, "temp each 4 gh", hist, "alive", w.alive, "held", w.held)
if mode == "still":
    for prof in ("rested", "angry", "calm"):
        for tr in range(3):
            c = ctx(); bed = c.bed(); ws = bed.fill(prof, 10); tot = collections.Counter(); hist = []
            for _ in range(48):
                bed.run(50, scale=5.0, step=2.5)
                tot.update(w.mode for w in ws if w.held); hist.append(round(bed.dev["st"]["w"], 2))
            print(prof, tr, dict(tot), "w", hist[::8], "wise", sum(1 for w in ws if w.held and w.ah.get("wise")), "dq", bed.dev["st"]["dq"])
if mode == "clock":
    import random
    rnd = random.Random(3)
    for name, dt in (("0.05 fixed", lambda: .05), ("0.05*1.2", lambda: .06), ("wall", lambda: rnd.uniform(.045, .06))):
        bed = ctx().bed(mind=False); a = bed.put("rested", slot=0); bed.run(3); lost = 0
        t = 1234.0
        for i in range(400):
            for _ in range(20): t += dt()
            bed.H.s.clock.t = t
            bed.k.tick(bed.H, bed.hive, bed.dev, 0, a.n, a.ah, 1.0, t)
            bed.k._lift(bed.hive, bed.dev, 7, t)          # (a hand or the beat, after her tick of the same clock)
            for _ in range(20): t += dt()
            ev = bed.k.tick(bed.H, bed.hive, bed.dev, 0, a.n, a.ah, 1.0, t)
            lost += "grille" not in ev
        print(name, "lost", lost, "of 400")
if mode == "together":
    for seed in (5, 6, 7, 8):
        r.seed = seed
        for prof, keep in (("rested", {}), ("angry", {}), ("angry", dict(anger=0.7, hope=0.8, fear=0.1)), ("rested", dict(hope=0.9, fear=0.1))):
            bed = ctx().bed(); ws = bed.fill(prof, 10); tot = collections.Counter(); hist = []; most = 0
            for w in ws: w.ah["wise"] = 1
            for _ in range(96):
                if keep:
                    for w in ws: w.set(**keep)
                bed.run(25, scale=5.0, step=2.5); tot.update(w.mode for w in ws if w.held); hist.append(bed.dev["st"]["w"])
                most = max(most, sum(w.mode == "still" for w in ws))
            print(seed, prof, keep, "still share %.2f most at once %d" % (tot["still"] / max(1, sum(tot.values())), most), "w min %.2f end %.2f" % (min(hist), hist[-1]))
if mode == "clock2":
    for t0 in (1234.0, 1234.0004, 50000.0, 777777.0 / 7, 86400.0 * 1.0137):
        for sc in (1.0, 1.7, 60.0):
            bed = ctx().bed(mind=False); a = bed.put("rested", slot=0); bed.run(3); t = t0; bed.H.s.clock.t = t; lost = 0
            bed.k.tick(bed.H, bed.hive, bed.dev, 0, a.n, a.ah, 1.0, t)
            for i in range(200):
                bed.H.s.clock.t = t
                bed.k.tick(bed.H, bed.hive, bed.dev, 0, a.n, a.ah, 1.0, t)
                bed.k._lift(bed.hive, bed.dev, 7, t)
                for _ in range(20): t += 0.05 * sc
                lost += "grille" not in bed.k.tick(bed.H, bed.hive, bed.dev, 0, a.n, a.ah, 1.0, t)
            print("start %.4f scale %s: lost %d of 200" % (t0, sc, lost))
if mode == "jamworld":
    from sentient.hollow import beat2
    bed = ctx().bed(others=("vine", "berth")); bed.fill("rested", 2); bed.act("jam_open"); print(bed.dev.get("res"), bed.dev["st"]["jam"])
    gaps = 0
    for i in range(60):
        bed.run(5, hive="full", every=5.0)
        gaps += not (bed.dev.get("res") or [0] * 9)[2]
    print("beats after which the jammed niche is not barred:", gaps, "of 60; jam", bed.dev["st"]["jam"], "res", bed.dev.get("res"))
    print("explicit place:", bed.try_put("rested", slot=2), bed.dev["occ"][:4])
if mode == "jam2":
    bed = ctx().bed(others=("vine", "berth")); bed.fill("rested", 2); bed.act("jam_open"); bed.run(5, hive="full", every=5.0)
    w = bed.put("rested"); print("jammed niche", bed.dev["st"]["jam"].bit_length() - 1, "- the next woman the doors take goes to niche index", w.slot)
    bed.run(300, hive="full", every=5.0); print("300 s on: held", w.held, "slot", w.slot, "g", bed.dev["st"]["g"], "free offered", {k: v for k, v in bed.offers(w.slot).items() if k[0] in ("free", "prise", "tumble")}.keys())
if mode == "dry":
    for gel, water in ((0.0, 1.0), (5.0, 0.0), (5.0, 1.0)):
        bed = ctx().bed(mind=False); w = bed.put("rested", hunger=.44, thirst=.44); bed.stock("gel", gel); bed.line("water", water); bed.run(3); w.set(hunger=.44, thirst=.44)
        o = [v for k, v in bed.offers(None).items() if k[0] == "spouts"]
        d = bed.act("spouts"); 
        print("gel", gel, "water", water, "->", d, "thirst %.2f hunger %.2f" % (w.body.thirst, w.body.hunger), end=" ")
        bed.run(60); print("a minute on: sp", bed.dev["st"]["sp"], "thirst %.2f" % w.body.thirst, "water line", bed.line("water"))
if mode == "full":
    from sentient.core import errors
    for sc in (1.0, 60.0):
        bed = ctx().bed(others=("vine", "cradle", "berth", "dynamo")); ws = bed.fill("rested", 8); bed.run(1200, scale=sc, step=max(.5, sc / 20), hive="full", every=max(2.0, sc))
        print("scale", sc, "held", sum(w.held for w in ws), "alive", all(w.alive for w in ws), "st", bed.dev["st"], "proc keys", sorted(bed.dev["proc"]))
        json.dumps(bed.dev)
if mode == "dark_spouts":
    for what in ("dark", "water dry"):
        for hrs in (1, 3, 6, 10):
            bed = ctx().bed(mind=False); w = bed.put("rested"); bed.dev["st"]["w"] = 1.0
            if what == "dark": bed.bank(0.0)
            else: bed.line("water", 0.0)
            bed.run(hrs * 50, scale=5, step=2.5); h, t = w.body.hunger, w.body.thirst
            g0 = bed.dev.get("cd"); d = bed.act("spouts")
            print(what, hrs, "gh: hunger %.2f thirst %.2f ->" % (h, t), d, "-> hunger %.2f thirst %.2f sp_until %s" % (w.body.hunger, w.body.thirst, bed.dev["proc"].get("sp_until")))
if mode == "heat":
    for ex in (0.1, 0.08, 0.05):
        bed0 = ctx().bed(mind=False); bed0.k.exertion = ex; KS.SPECS["shelfward"]["body"]["exertion"] = ex
        for step in (300, 600, 900, 1200, 2400):
            alive = 0
            for i in range(6):
                bed = ctx().bed(mind=False); w = bed.put(["rested", "fresh", "old", "worst", "calm", "angry"][i]); bed.run(120); n = w.n
                bed.H.s.clock.t += step; bed.D._update_held(n, 1.0, bed.now) if False else bed.run(step, scale=60.0, step=step)
                alive += bool(w.alive)
            print("exertion", ex, "one body step of", step, "s: alive", alive, "of 6")
