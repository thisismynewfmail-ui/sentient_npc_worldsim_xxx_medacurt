"""rv2: a failing hive in the world, not W6's way: NIGHT, the player on deck 3 (not at the gate), real beats (H's own), a
save + reload of the world half way.  argv: seed doctrine hour"""
import math, os, random, shutil, sys, tempfile, time, traceback
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests")]
import test_hollow_growth as T
from sentient.hollow import growth as G, economy as ECO, route as RT
from sentient.world import blocks as B
bad = []
def say(ok, t):
    print(("ok   " if ok else "FAIL ") + t, flush=True)
    if not ok: bad.append(t)
def join(app):
    s = app.session; s.stop(); ws = T.FakeWS(); c = app.connect(ws); s._handle(c, {"t": "join", "mature": True})
    s.player.body.immortal = True
    return s, ws
def calm(s):
    for c in list((getattr(getattr(s, "creatures", None), "items", None) or {}).values()):
        if getattr(c, "transient", False) and getattr(c, "temper", None) in ("undead", "hostile"): c.left = True
def main():
    from sentient.app import App
    from sentient.core import errors
    from sentient.persist import writer
    from sentient.sim import clock as CLK
    seed, doctrine, hour = int(sys.argv[1]), sys.argv[2], float(sys.argv[3])
    data = tempfile.mkdtemp(prefix="rv2w_"); app = App(T.ROOT, data)
    app.settings["llm"]["enabled"] = False; app.settings["gameplay"]["autosave_minutes"] = 0
    try:
        ok, d = app.new_world({"name": "F", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "off"}})
        while not (app.job.get("done") or app.job.get("error")): time.sleep(.2)
        s, ws = join(app); T.load_round(s, s.player.pos[0], s.player.pos[2], 2); T.ticks(s, 40)
        H = s.hollow; h = T.found_v2(s, H, doctrine, "medium", 11); hid = h["id"]
        ECO.init_eco(h, H.plans[hid], s.clock.t)
        day = math.floor(s.clock.day_float) + 1
        s.clock.t = (day + hour / 24.0 - 0.25) * CLK.DAY_SECONDS
        deep = next(x for x in sorted(h["devices"].values(), key=lambda x: x["id"]) if int(x.get("deck", 1)) == 3)
        p = [deep["a"][0] + 1.5, float(deep["a"][1]) + .1, deep["a"][2] + .5]
        s.player.pos = list(p); T.load_round(s, p[0], p[2], 7); calm(s); T.ticks(s, 100)
        H.beat(1.0) if False else None
        for _ in range(4): s.clock.t += 10; G.step(H, h, 10.0, s.clock.t); T.ticks(s, 5)
        women = list(H.captives_of(h)); mgr = s.npcs
        for u in list(h["units"]):
            n = mgr.active.get(u)
            if n is not None: mgr._death(n, "test")
            if u in mgr.index: mgr.index[u]["alive"] = False
        G.step(H, h, 50.0, s.clock.t); s.clock.t += T.GH + 60; G.step(H, h, T.GH + 60, s.clock.t)
        dec = h["eco"]["decline"]
        say(dec.get("failing") is not None, "seed %d %s from %.1f h: failing with %d women (%d in the world), hour %.1f" % (
            seed, doctrine, hour, len(women), sum(1 for n in women if n in mgr.active), s.clock.hour))
        t0 = s.clock.t; reloaded = False; free = {}; nxt = 0
        while s.clock.t - t0 < 1500 and not h.get("dead"):
            [(T.ticks(s, 20), G.step(H, h, 1.0, s.clock.t)) for _ in range(5)]; calm(s)
            for n in women:
                if n not in free and n not in H.captives_of(h): free[n] = (round(s.clock.t - t0), (mgr.index.get(n) or {}).get("alive"))
            if s.clock.t - t0 >= nxt:
                nxt += 150
                print("     t %4d hour %.1f free %d/%d; %s" % (s.clock.t - t0, s.clock.hour, len(free), len(women), [
                    (n, getattr(getattr(mgr.brains.get(n), "current", None), "name", None), RT.deck_of(h, (mgr.active[n].pos if n in mgr.active else mgr.index[n]["pos"])), n in mgr.active)
                    for n in H.captives_of(h)][:8]), flush=True)
            if not reloaded and s.clock.t - t0 > 40:
                reloaded = True; base = [x for x in os.listdir(app.save_root)][0]
                left0 = len(H.captives_of(h)); app.unload(); app.load_world(base); time.sleep(.3)
                while not (app.job.get("done") or app.job.get("error")): time.sleep(.2)
                s, ws = join(app); H = s.hollow; h = H.hives[hid]; mgr = s.npcs
                s.player.pos = list(p); T.load_round(s, p[0], p[2], 7); T.ticks(s, 20)
                say(h["eco"]["decline"].get("failing") is not None or h.get("dead"), "saved and reloaded mid-fall: still failing, %d women left (before %d), %d door cells recorded" % (
                    len(H.captives_of(h)), left0, len(h["eco"]["decline"].get("fell") or [])))
        door = B.bid("hollow_door"); w = s.world
        st = [c for c in G._door_cells(h) if (c[0] >> 4, c[2] >> 4) in w.chunks and w.get(*c) == door]
        left = H.captives_of(h)
        dead = [n for n in women if not (mgr.index.get(n) or {}).get("alive")]
        held = [n for n in women if ((mgr.active[n].d if n in mgr.active else mgr.load_record(n) or {}).get("ahold"))]
        say(not left and h.get("dead") and not dead and not held, "after %d s: silent %s, left %s, dead %s, held %s, doors standing %d; freed at %s" % (
            s.clock.t - t0, h.get("dead"), [(n, getattr(getattr(mgr.brains.get(n), "current", None), "name", None), [round(v) for v in mgr.index[n]["pos"]]) for n in left], dead, held, len(st), sorted(v[0] for v in free.values())))
        say(not errors.counts(), "errors %s" % (errors.counts(),))
    except Exception:
        traceback.print_exc(); bad.append("crash")
    finally:
        try: app.unload()
        except Exception: traceback.print_exc()
        writer.flush(); shutil.rmtree(data, ignore_errors=True)
    print("PROBES: %d FAIL" % len(bad) if bad else "PROBES: all ok")
    return 1 if bad else 0
if __name__ == "__main__":
    import multiprocessing; multiprocessing.freeze_support(); sys.exit(main())
