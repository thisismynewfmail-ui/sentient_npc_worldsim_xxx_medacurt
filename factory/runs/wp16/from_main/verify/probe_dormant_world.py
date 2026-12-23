"""WP-16 verifier probe (world): after dormancy, can the women the hive "freed" actually leave?

A medium harvest v2 hive (as test_hollow_growth's world part).  One captive is put in a pen (out of the world, then
brought into the world in it); one held in a device is brought into the world.  The whole crew dies; growth.step
makes the hive fall silent (no units for an hour).  Then, for each freed woman in the world:
  * the pen's seal-door: still locked?  does she hold its key (npcs.has_key)?
  * a walk out (nav.find_path with her own path cost and keys) from where she stands to the outside of her pen / to
    the hive's gate outside - found or not;
  * after 1200 world ticks (60 s), is she still inside the hive (H.inside) / in the pen?
  * does anything still feed or water her (any unit alive, the hive's beat running)?

Run from the worktree root: PYTHONDONTWRITEBYTECODE=1 python3 -B <this file> [seed]
"""
import math
import os
import random
import shutil
import sys
import tempfile
import time
import traceback

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_growth as T            # noqa: E402
from sentient.hollow import growth as G   # noqa: E402
from sentient.hollow import economy as ECO  # noqa: E402
from sentient.world import blocks as B    # noqa: E402

GH, DAY = T.GH, T.DAY
OUT = []


def say(ok, what):
    OUT.append((ok, what))
    print(("ok   " if ok else "FAIL ") + what, flush=True)


def door_state(w, cell):
    out = []
    for yy in (cell[1], cell[1] + 1):
        b = w.get(cell[0], yy, cell[2])
        m = w.get_meta(cell[0], yy, cell[2]) if b else 0
        out.append((B.BLOCKS[b]["name"] if b else None, bool(m & B.DOOR_LOCKED), bool(m & 4)))
    return out


def walk(s, n, goal, nodes=4000, keys=False):
    from sentient.ai import nav
    start = (int(math.floor(n.pos[0])), int(math.floor(n.pos[1] + 0.05)), int(math.floor(n.pos[2])))
    try:
        cf = s.npcs.path_cost(n)
        if keys:
            base = cf

            def cf(x, y, z):
                return base(x, y, z)
            cf.keys = lambda x, y, z: True          # (the control: every door opens for this walker)
        p = nav.find_path(s.world, start, tuple(int(v) for v in goal), max_nodes=nodes, cost_fn=cf, near=1.5)
        return p is not None and len(p) > 0, start
    except Exception:
        traceback.print_exc()
        return None, start


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 4242
    from sentient.app import App
    from sentient.core import errors
    from sentient.persist import writer
    errors.reset()
    data = tempfile.mkdtemp(prefix="wp16v_dormant_")
    app = None
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings["gameplay"]["autosave_minutes"] = 0
        ok, d = app.new_world({"name": "Dormant", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "off"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        s = app.session
        s.stop()
        ws = T.FakeWS()
        conn = app.connect(ws)
        s._handle(conn, {"t": "join", "mature": True})

        class X:
            pass
        X.s, X.ws, X.H = s, ws, s.hollow
        T.load_round(s, s.player.pos[0], s.player.pos[2], 2)
        s.player.body.immortal = True
        T.ticks(s, 40)
        H = X.H
        h = X.h = T.found_v2(s, H, "harvest", "medium", 11)
        if h is None:
            say(False, "a v2 hive founded")
            return
        ECO.init_eco(h, H.plans[h["id"]], s.clock.t)
        w = s.world
        pens = [p for p in h.get("pens") or () if p.get("cells")]
        say(bool(pens), "the hive has pens (%d): %s" % (len(pens), [(p["id"], p.get("door"), bool(p.get("surface")))
                                                                  for p in pens][:6]))
        held = []
        for dev in sorted(h["devices"].values(), key=lambda d: d["id"]):
            for slot, nid in H.devices.occupants(dev):
                held.append((dev, nid))
        say(len(held) >= 2, "women held in the hive's devices (%d)" % len(held))
        # (1) one into a pen, out of the world; then into the world in it
        pen = pens[0]
        dev_a, nid_a = held[0]
        H.devices.release_record(nid_a, "transfer")
        sm = s.npcs.index[nid_a]
        H.pen_put_record(h, pen, nid_a)
        c0 = pen["cells"][0]
        T.above(X, c0, dy=1.0)
        s.player.pos = [c0[0] + 0.5 + 6.0, float(c0[1]) + 0.1, c0[2] + 0.5]   # (near the pen, outside it)
        T.load_round(s, c0[0], c0[2], r=2)
        T.ticks(s, 10)
        na = H.activate(nid_a)
        T.ticks(s, 5)
        dc = pen.get("door")
        say(na is not None, "woman A (%s) in pen %s, in the world at %s (door %s: %s)" % (
            nid_a, pen["id"], [round(v, 1) for v in (na.pos if na else (0, 0, 0))], dc, door_state(w, dc) if dc else None))
        # (2) one held in a device on a deck, in the world
        dev_b, nid_b = next(((d, n) for d, n in held[1:] if int(d.get("deck", 1) or 1) >= 1), held[1])
        T.load_round(s, dev_b["a"][0], dev_b["a"][2], r=1)
        nb = H.activate(nid_b)
        T.ticks(s, 5)
        say(nb is not None, "woman B (%s) in %s (deck %s), in the world" % (nid_b, dev_b["id"], dev_b.get("deck")))
        # growth sees the crew alive first (its "crew seen" rule), then the crew dies; the hive falls silent
        T.beat(X, 30.0, 1)
        say(bool(h["eco"]["decline"].get("crew")), "growth saw the crew (%d units)" % len(H.units_of(h)))
        for u in list(h.get("units") or ()):
            if u in s.npcs.index:
                s.npcs.index[u]["alive"] = False
        T.beat(X, GH + 60.0, 3)
        say(bool(h.get("dead")), "the hive fell silent: dead %s, why %s" % (h.get("dead"), (h["eco"]["decline"]).get("why")))
        na = s.npcs.active.get(nid_a)
        nb = s.npcs.active.get(nid_b)
        for tag, n in (("A", na), ("B", nb)):
            if n is None:
                say(False, "woman %s still in the world after dormancy" % tag)
                continue
            say(True, "woman %s: taken %s, ahold %s, was_taken %s, at %s" % (
                tag, n.d.get("taken"), n.d.get("ahold"), (n.d.get("was_taken") or {}).get("why"),
                [round(v, 1) for v in n.pos]))
        if na is not None and dc:
            ds = door_state(w, dc)
            key = s.npcs.has_key(na, dc[0], dc[1], dc[2])
            out_cell = pen.get("outside") or [dc[0], dc[1], dc[2]]
            found, st = walk(s, na, out_cell, nodes=600)
            ctl, _ = walk(s, na, out_cell, nodes=600, keys=True)
            say(True, "control: the same walk out of the pen with every door open to her: found %s" % ctl)
            say(not (any(x[1] for x in ds) and not key) and bool(found),
                "woman A can leave her pen after the hive fell silent: door %s, her key %s, a walk to its outside %s found %s"
                % (ds, key, out_cell, found))
        if nb is not None:
            gate = (h.get("a") or {}).get("gate_out") or [h["x"], h["y"] + 1, h["z"] - int(h.get("half", 34)) - 4]
            found, st = walk(s, nb, gate, nodes=20000)
            ctl, _ = walk(s, nb, gate, nodes=20000, keys=True)
            say(True, "control: the same walk to the gate with every door open to her: found %s" % ctl)
            locked = []
            for d in (h.get("a") or {}).get("doors") or ():
                for c in d.get("cells") or ():
                    if c and (c[0] >> 4, c[2] >> 4) in w.chunks:
                        ds = door_state(w, c)
                        if any(x[1] for x in ds):
                            locked.append((d.get("id"), d.get("role")))
            from sentient.hollow import route as RT
            h["dead"] = False                       # (the router refuses a dead hive: asked as if alive, for the control)
            try:
                as_captive = RT.plan_route(H, h, nb.pos, gate, who=RT.CAPTIVE, first_nodes=6000)
                as_keeper = RT.plan_route(H, h, nb.pos, gate, who=RT.KEEPER, first_nodes=6000)
            finally:
                h["dead"] = True
            say(True, "the hive's router from B to the gate: as a captive (no key) %s legs, as a Keeper (key) %s legs" % (
                len(as_captive) if as_captive else None, len(as_keeper) if as_keeper else None))
            say(bool(found), "woman B can walk out of the silent hive to its gate %s from %s: found %s (locked seal-doors "
                "loaded here: %d, e.g. %s)" % (gate, st, found, len(locked), locked[:4]))
        # a minute of the world: does anyone leave?
        p0a = list(na.pos) if na is not None else None
        T.ticks(s, 1200)
        na = s.npcs.active.get(nid_a)
        if na is not None:
            cell = [int(math.floor(na.pos[0])), int(math.floor(na.pos[1] + 0.05)), int(math.floor(na.pos[2]))]
            say(True, "woman A after 60 s at %s; the pen's cells %s; its door %s now %s; her brain %s" % (
                cell, pen.get("cells"), dc, door_state(w, dc) if dc else None,
                getattr(getattr(s.npcs.brains.get(nid_a), "current", None), "name", None)))
            in_pen = H.pen_at(h, na.pos) is not None or (dc is not None and cell[0] == dc[0] and cell[2] == dc[2])
            say(not in_pen, "after 60 s of the world woman A is %s the pen (moved %.1f m; hunger %.2f thirst %.2f)" % (
                "still in" if in_pen else "out of", math.dist(p0a, na.pos) if p0a else -1,
                getattr(na.body, "hunger", -1), getattr(na.body, "thirst", -1)))
        say(not H.units_of(h) or not h.get("dead") is False, "nobody of the hive left to feed or open (units alive %d; the beat skips a dead hive)" %
            len(H.units_of(h)))
    finally:
        try:
            if app is not None:
                app.unload()
        except Exception:
            traceback.print_exc()
        writer.flush()
        shutil.rmtree(data, ignore_errors=True)
    nb_ = sum(1 for ok, _ in OUT if not ok)
    print("PROBES: %d FAIL" % nb_ if nb_ else "PROBES: all ok")


if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    main()
