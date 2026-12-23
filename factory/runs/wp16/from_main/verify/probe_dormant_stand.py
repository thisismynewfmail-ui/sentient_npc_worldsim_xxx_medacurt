"""WP-16 verifier probe (world): a captive on one of the hive's gallery stands when the hive falls silent.

growth._go_dormant reads the stands' manager as getattr(H.s, "display", None); the session keeps it as s.displays
(sim/session.py; gallery.py reads "displays").  This puts a captive on a stand (gallery.place, as a Keeper does), lets
growth see the crew, kills it, and beats growth until the hive is dormant; then reads whether she is still held in the
stand's field.

Run from the worktree root: PYTHONDONTWRITEBYTECODE=1 python3 -B <this file> [seed]
"""
import math
import os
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
from sentient.hollow import economy as ECO  # noqa: E402

GH = T.GH
OUT = []


def say(ok, what):
    OUT.append((ok, what))
    print(("ok   " if ok else "FAIL ") + what, flush=True)


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 4242
    from sentient.app import App
    from sentient.core import errors
    from sentient.persist import writer
    from sentient.hollow import gallery as GAL
    errors.reset()
    data = tempfile.mkdtemp(prefix="wp16v_stand_")
    app = None
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings["gameplay"]["autosave_minutes"] = 0
        ok, d = app.new_world({"name": "Stand", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "off"}})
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
        ECO.init_eco(h, H.plans[h["id"]], s.clock.t)
        say(getattr(s, "displays", None) is not None and getattr(s, "display", None) is None,
            "the session's stands: s.displays %s, s.display %s" % (type(getattr(s, "displays", None)).__name__,
                                                                  getattr(s, "display", None)))
        st = [tuple(int(v) for v in c) for c in h.get("stands") or ()]
        if not st:
            say(False, "the hive has gallery stands")
            return
        cell = st[0]
        s.player.pos = [cell[0] + 0.5 + 5.0, float(cell[1]) + 0.1, cell[2] + 0.5]
        T.load_round(s, cell[0], cell[2], r=2)
        T.ticks(s, 20)
        held = []
        for dev in sorted(h["devices"].values(), key=lambda d: d["id"]):
            for slot, nid in H.devices.occupants(dev):
                held.append((dev, nid))
        dev, nid = held[0]
        T.load_round(s, dev["a"][0], dev["a"][2], r=1)
        n = H.activate(nid)
        T.ticks(s, 3)
        wr = (H.units_of(h, "wright") or H.units_of(h))[0]
        got, why = GAL.place(H, h, n, cell, wr)
        T.ticks(s, 3)
        say(got is not None and bool(n.d.get("display")), "she (%s) is on the stand %s: display %s (%s)" % (
            nid, cell, bool(n.d.get("display")), why))
        T.beat(X, 30.0, 1)
        say(bool(h["eco"]["decline"].get("crew")), "growth saw the crew")
        for u in list(h.get("units") or ()):
            if u in s.npcs.index:
                s.npcs.index[u]["alive"] = False
        T.beat(X, GH + 60.0, 3)
        say(bool(h.get("dead")), "the hive fell silent (%s)" % (h["eco"]["decline"]).get("why"))
        n = s.npcs.active.get(nid) or n
        tile = s.displays.tile(cell) if getattr(s, "displays", None) is not None else None
        say(not n.d.get("display") and not (tile or {}).get("occ"),
            "after the hive fell silent she is off the stand: display %s, the stand's occupant %s, taken %s, was_taken %s" %
            (bool(n.d.get("display")), (tile or {}).get("occ"), n.d.get("taken"), (n.d.get("was_taken") or {}).get("why")))
    finally:
        try:
            if app is not None:
                app.unload()
        except Exception:
            traceback.print_exc()
        writer.flush()
        shutil.rmtree(data, ignore_errors=True)
    nb = sum(1 for ok, _ in OUT if not ok)
    print("PROBES: %d FAIL" % nb if nb else "PROBES: all ok")


if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    main()
