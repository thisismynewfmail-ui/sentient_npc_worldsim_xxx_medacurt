"""Verifier probe (WP-14, audit C1(c)): the player fast-travels to a visited v2 hive with a follower of 15 and one of 30.
Where does the travel put the young follower (sim/travel.py _place_companions sets n.pos directly - not teleport_near)?
Is she inside the hive (H.inside pad 0), inside its MINOR_PAD, and where does she go in the next ticks?

    run from the worktree root: hrun wp14-v heavy 1200 <this file> [seed]
"""
import json
import math
import os
import shutil
import sys
import tempfile
import time
import traceback

ROOT = os.getcwd()
sys.path.insert(0, ROOT)


class FakeWS:
    def __init__(self):
        self.out = []

    def send_json(self, m):
        self.out.append(m)

    def send_text(self, t):
        if t.startswith(('{"t":"ents"', '{"t":"hud"')):
            return
        try:
            self.out.append(json.loads(t))
        except ValueError:
            pass
        if len(self.out) > 6000:
            del self.out[:3000]


def load_around(w, x, z, r=3):
    cx, cz = int(x) >> 4, int(z) >> 4
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            w.request(cx + dx, cz + dz)
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            w.wait_chunk(cx + dx, cz + dz, 60)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seed = int(args[0]) if args else 777
    from sentient.app import App
    from sentient.core import errors
    from sentient.persist import writer
    from sentient.hollow import route as RT
    errors.reset()
    data = tempfile.mkdtemp(prefix="wp14v_travel_")
    app = None
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings["gameplay"]["autosave_minutes"] = 0
        ok, d = app.new_world({"name": "Probe", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        s = app.session
        s.stop()
        ws = FakeWS()
        conn = app.connect(ws)
        s._handle(conn, {"t": "join", "mature": True})
        H = s.hollow
        mgr = s.npcs
        p = s.player
        load_around(s.world, p.pos[0], p.pos[2], 4)
        p.body.immortal = True
        for i in range(900):
            s._tick(0.05)
            if H.rolled and not H.jobs and i > 60:
                break
        v2 = [h for h in H.hives.values() if int(h.get("gen", 1) or 1) >= 2 and not h.get("dead")]
        print("hives:", [(h["id"], h["size"], h["doctrine"], round(math.hypot(h["x"] - p.pos[0], h["z"] - p.pos[2]))) for h in v2])
        if not v2:
            print("PROBE: no v2 hive")
            return 2
        hive = min(v2, key=lambda h: math.hypot(h["x"] - p.pos[0], h["z"] - p.pos[2]))
        hive["visited"] = True
        tid = s.meta["start_town"]
        for i in range(60):
            s._tick(0.05)
        folk = [o for o in mgr.active.values() if o.alive and o.town == tid and not o.d.get("species") and not o.d.get("taken")
                and not o.d.get("party") and o.age >= 12 and not o.sleeping]
        if len(folk) < 2:
            print("PROBE: not enough townsfolk (%d)" % len(folk))
            return 2
        young, grown = folk[0], folk[1]
        for o, age in ((young, 15.0), (grown, 30.0)):
            o.age = age
            (mgr.index.get(o.id) or {})["age"] = age
            p.party = [x for x in (p.party or []) if x != o.id] + [o.id]
            o.d["party"] = True
            o.d.pop("party_wait", None)
            (mgr.index.get(o.id) or {})["party"] = True
            o.d["follow_commit"] = s.clock.t + 120.0
            o.pos = [p.pos[0] + 1.5, p.pos[1], p.pos[2] + 1.0]
        for c in list(s.creatures.items.values()):
            if c.alive and c.hostile:
                s.creatures.items.pop(c.id, None)
        print("travel_spot:", H.travel_spot(hive["id"]), "gate_out:", (hive.get("a") or {}).get("gate_out"),
              "gate_in:", (hive.get("a") or {}).get("gate_in"))
        s._handle(conn, {"t": "travel", "to": "hive:" + hive["id"]})
        if not s.travel.busy():
            refused = [m for m in ws.out if m.get("t") == "travel" and m.get("phase") == "refused"]
            print("PROBE: travel refused", refused[-1:] if refused else s.travel.plan("hive:" + hive["id"]))
            return 2
        n = 0
        while s.travel.busy() and n < 12000:
            s._tick(0.05)
            n += 1
            if n % 4 == 0:
                time.sleep(0.002)
        print("arrived after %d ticks; player at %s" % (n, [round(v, 2) for v in p.pos]))
        spot = RT.gate_spot(H, hive)

        def where(o):
            pos = o.pos
            return {"pos": [round(v, 2) for v in pos], "inside0": bool(H.inside(hive, pos, 0.0)),
                    "inside_pad": bool(H.inside(hive, pos, RT.MINOR_PAD)), "to_spot": round(math.dist((pos[0], pos[2]), (spot[0], spot[2])), 1),
                    "active": o.id in mgr.active, "act": (mgr.brains[o.id].current.name if mgr.brains.get(o.id) and mgr.brains[o.id].current else None)}
        print("gate spot:", [round(v, 2) for v in spot])
        print("player: inside0 %s inside_pad %s" % (H.inside(hive, p.pos, 0.0), H.inside(hive, p.pos, RT.MINOR_PAD)))
        print("ARRIVAL young (15):", where(young))
        print("ARRIVAL grown (30):", where(grown))
        # the cells travel may pick for companions (r <= 3 round the player): how many inside the hive itself?
        tr = s.travel
        cells = tr._spots_near(p.pos, 40)
        ins = [c for c in cells if H.inside(hive, c, 0.0)]
        pad = [c for c in cells if H.inside(hive, c, RT.MINOR_PAD)]
        print("companion spots round the arrival: %d; inside the hive itself: %d %s; within MINOR_PAD: %d" %
              (len(cells), len(ins), [[round(v, 1) for v in c] for c in ins[:4]], len(pad)))
        track = []
        for i in range(400):
            s._tick(0.05)
            if i % 50 == 49:
                track.append((i + 1, where(young)))
        for t_, w_ in track:
            print("  young after %d ticks: %s" % (t_, w_))
        # now the player walks in (the courtyard): she must hold at the gate spot
        gi = (hive.get("a") or {}).get("gate_in")
        p.pos = [gi[0] + 0.5, gi[1] + 0.01, gi[2] + 0.5]
        went = []
        for i in range(400):
            s._tick(0.05)
            if H.inside(hive, young.pos, 0.0):
                went.append([round(v, 1) for v in young.pos])
        print("player in the courtyard, 400 ticks: young %s; ever inside the hive itself: %s" % (where(young), went[:3]))
        print("errors:", errors.counts())
    except Exception:
        traceback.print_exc()
        return 3
    finally:
        try:
            if app is not None:
                app.unload()
        except Exception:
            traceback.print_exc()
        writer.flush()
        shutil.rmtree(data, ignore_errors=True)
    return 0


if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    sys.exit(main())
