"""Verifier probe (WP-14, audit C1(a)/(c), decisions "curious townsfolk"): a curious 15-year-old standing at the hive's
gate spot (where WP-14 makes a young follower wait) and a 17-year-old guard by profession hear a call for help from the
hive's courtyard.  The generic brain (ai/brain.py) offers Investigate toward the noise - A.Investigate walks there by a
plain search (Action.go: no minors' rule).  Do they walk into the hive (H.inside pad 0) or its MINOR_PAD?

    run from the worktree root: hrun wp14-v heavy 1500 <this file> [seed]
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


def set_hour(s, hour):
    c = s.clock
    t = ((c.day + hour / 24.0) - 0.25) * 1200.0
    while t <= c.t:
        t += 1200.0
    c.t = t


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seed = int(args[0]) if args else 777
    from sentient.app import App
    from sentient.core import errors
    from sentient.persist import writer
    from sentient.hollow import route as RT
    from sentient.ai import nav
    from sentient.world import blocks as B
    errors.reset()
    data = tempfile.mkdtemp(prefix="wp14v_noise_")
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
        if not v2:
            print("PROBE: no v2 hive")
            return 2
        hive = min(v2, key=lambda h: math.hypot(h["x"] - p.pos[0], h["z"] - p.pos[2]))
        print("hive", hive["id"], hive["size"], hive["doctrine"], "at", hive["x"], hive["z"])
        tid = s.meta["start_town"]
        folk = [o for o in mgr.active.values() if o.alive and o.town == tid and not o.d.get("species") and not o.d.get("taken")
                and not o.d.get("party") and o.age >= 12 and not o.sleeping]
        if len(folk) < 3:
            print("PROBE: not enough townsfolk (%d)" % len(folk))
            return 2
        kid, g17, adult = folk[0], folk[1], folk[2]
        # the player stands at the hive (as when a young follower waits at its gate): the chunks round it loaded
        spot = RT.gate_spot(H, hive)
        gi = (hive.get("a") or {}).get("gate_in")
        go = (hive.get("a") or {}).get("gate_out")
        load_around(s.world, hive["x"], hive["z"], 5)
        spot = RT.gate_spot(H, hive)
        p.pos = [spot[0] + 3.0, spot[1], spot[2]]
        print("gate_out", go, "gate_in", gi, "gate spot", [round(v, 2) for v in spot])
        gx = [c for c in ((hive.get("a") or {}).get("gate") or [])][:4]
        w = s.world
        doors = []
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                cell = (int(go[0]) + dx, int(go[1]), int(go[2]) + dz)
                b = w.get(*cell)
                nm = B.block_name(b or 0)
                if "door" in nm or "gate" in nm:
                    doors.append((cell, nm, w.get_meta(*cell)))
        print("door-ish blocks round the gate's outside:", doors[:8])
        if "--open" in sys.argv:
            # the gate broken (as the player's pickaxe leaves it: route.door_open reads a broken door from the world)
            for (cell, nm, meta) in doors:
                for yy in (cell[1], cell[1] + 1):
                    if "door" in B.block_name(w.get(cell[0], yy, cell[2]) or 0):
                        w.set(cell[0], yy, cell[2], 0, 0, ("player", p.id))
            print("the gate's doors broken:", [(c, B.block_name(w.get(*c) or 0)) for (c, nm, mt) in doors])
        set_hour(s, 10.0)
        for o, age, prof in ((kid, 15.0, None), (g17, 17.0, "guard"), (adult, 30.0, None)):
            o.age = age
            (mgr.index.get(o.id) or {})["age"] = age
            if prof:
                o.d["profession"] = prof
            o.tags["curious"] = 0.95
            o.stats["courage"] = 0.95
            o.mind.emotions["fear"] = 0.0
            c = nav.nearest_standable(w, int(math.floor(spot[0])), int(math.floor(spot[1])), int(math.floor(spot[2])), 4)
            o.pos = [c[0] + 0.5, c[1] + 0.02, c[2] + 0.5] if c else list(spot)
            o.vel = [0.0, 0.0, 0.0]
            br = mgr.brains.get(o.id)
            if br and br.current:
                br.finish(mgr, interrupted=True)
        noise_at = [gi[0] + 0.5, gi[1] + 0.5, gi[2] + 4.5]
        print("noise in the courtyard at", noise_at, "inside0", H.inside(hive, noise_at, 0.0))

        def where(o):
            br = mgr.brains.get(o.id)
            cur = br.current if br else None
            return {"age": o.age, "pos": [round(v, 1) for v in o.pos], "inside0": bool(H.inside(hive, o.pos, 0.0)),
                    "pad": bool(H.inside(hive, o.pos, RT.MINOR_PAD)), "act": cur.name if cur else None,
                    "goal": list(getattr(cur, "goal", None) or []) if cur else None}
        went = {kid.id: [], g17.id: [], adult.id: []}
        cand_seen = {}
        for i in range(1200):
            if i % 40 == 0:
                mgr.hear_noise(noise_at, 1.0, "help", "probe")
            s._tick(0.05)
            for o in (kid, g17, adult):
                if H.inside(hive, o.pos, 0.0):
                    went[o.id].append(i)
                br = mgr.brains.get(o.id)
                if br and br.current and br.current.name == "investigate" and o.id not in cand_seen:
                    cand_seen[o.id] = (i, list(br.current.kw.get("pos") or []))
            if i % 200 == 199:
                print("t=%d kid %s | g17 %s | adult %s" % (i + 1, where(kid), where(g17), where(adult)))
        for o, tag in ((kid, "kid 15"), (g17, "guard 17"), (adult, "adult 30")):
            print("RESULT %s: investigated %s; inside the hive itself on %d ticks (first %s); now %s" %
                  (tag, cand_seen.get(o.id), len(went[o.id]), went[o.id][:1], where(o)))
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
