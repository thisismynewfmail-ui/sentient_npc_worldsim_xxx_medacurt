"""rv2: the failing hive under the REAL v2 beat (HS.run -> beat2.run, background, Cantor) at several cadences, with pending
moves, a JSON save/reload half way, a stir, and the resume of its devices."""
import copy, json, math, os, sys
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests")]
import hollowstand as HS, test_hollow_growth as T
from sentient.hollow import growth as G, economy as ECO, background as BG, kindspec as K
bad = []
def say(ok, t):
    print(("ok   " if ok else "FAIL ") + t, flush=True)
    if not ok: bad.append(t)
GH, DAY = K.GAME_HOUR, K.GAME_DAY
def setup(women=8):
    H, hive, ids = T.stand(wrights=1, women=women)
    H.inside = T.walls_of(hive, 60.0)
    HS.run(H, hive, 100.0, dt=50.0)
    return H, hive, ids
def kill(H): H.s.npcs.index["wr0"]["alive"] = False
def where(H, hive):
    dev = [n for d in hive["devices"].values() for n in d.get("occ") or () if n]
    pen = [n for p in hive["pens"] for n in p.get("occ") or ()]
    return dev, pen
for dt in (1.0, 20.0, 120.0, DAY):
    for reload_ in (False, True):
        H, hive, ids = setup()
        # pending moves made while the crew lived
        nm = 0
        for i in ids[:4]:
            for d in hive["devices"].values():
                if BG.free_slot(d, i) is not None and isinstance(BG.move(H, hive, i, d["id"], "t", 1), dict):
                    nm += 1; break
        mv = len(hive.get("moves") or [])
        kill(H)
        HS.run(H, hive, GH + 60, dt=min(dt, 50.0))
        failing = hive["eco"]["decline"].get("failing") is not None or hive.get("dead")
        if reload_:
            h2 = json.loads(json.dumps(hive)); H.hives[hive["id"]] = h2; hive = h2
            H.inside = T.walls_of(hive, 60.0); H.devices.index_hive(hive)
        worst = 0; beats = 0; t = 0
        while not hive.get("dead") and t < 3 * DAY:
            HS.run(H, hive, dt, dt=dt); t += dt; beats += 1
            dv, pn = where(H, hive); worst = max(worst, len(dv) + len(pn))
        idx = H.s.npcs.index
        dv, pn = where(H, hive)
        st = [n for n in ids if idx[n].get("taken") or not idx[n]["alive"] or (H.s.npcs.records[n].get("ahold"))]
        say(failing and hive.get("dead") and not dv and not pn and not st,
            "dt %6.0f reload %s: %d pending moves; failing %s; silent after %.0f s (%d beats); most held at a beat's end %d; held/taken/dead after %s"
            % (dt, reload_, mv, failing, t, beats, worst, (dv, pn, st)))
# the stir: do its machines run again?
H, hive, ids = setup(4)
hive["pens"][0]["occ"] = hive["pens"][0].get("occ") or []
on0 = sum(1 for d in hive["devices"].values() if ECO.running(d))
H.inside = lambda *a, **k: True
kill(H); HS.run(H, hive, GH + 60, dt=30.0)
f = hive["eco"]["decline"].get("failing")
H.s.npcs.index["wr0"]["alive"] = True
HS.run(H, hive, 2 * DAY, dt=600.0)
on1 = sum(1 for d in hive["devices"].values() if ECO.running(d))
say(f is not None and hive["eco"]["decline"].get("failing") is None and on1 >= on0 * 0.8,
    "stir: running devices before %d, two game days after the crew is back %d (dead %s)" % (on0, on1, hive.get("dead")))
# a cap edge: 1 grown+1 queued by another order; every kind over many daily plans never passes the cap
for sd in range(3):
    H, hive, ids = T.stand(plan=T.small_plan(), women=4)
    T.bloom_store(H, hive); g = G._g(hive); over = 0
    for day in range(40):
        hive["eco"]["stock"].update({"bloom": 3.0, "plates": 30.0, "silk": 10.0, "gems": 5.0, "designs": float(sd)})
        for r in ("plates", "silk", "lumen", "serum", "plasma"): g["need"][r] = 0.9
        T.run(H, hive, DAY / 2, 3600.0 if sd else 600.0)
        by = {}
        for x in list(hive.get("grown") or []) + list(g["queue"]): by[x["kind"]] = by.get(x["kind"], 0) + 1
        over = max(over, max(by.values() or [0]))
        tot = len(hive.get("grown") or []) + len(g["queue"])
    say(over <= G.CAP_GROW and tot <= G.CAP[hive["size"]], "caps over 20 game days (variant %d): most of a kind %d, total %d, %s" % (sd, over, tot, by))
print("PROBES:", "%d FAIL" % len(bad) if bad else "all ok"); sys.exit(1 if bad else 0)
