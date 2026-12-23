"""Verifier probe (WP-14): a save and reload mid-session with growth's blocks in flight.  A v2 hive grows a device in a
saved, unloaded chunk (its writes queued in hive["edits"]) and one in a loaded chunk; the world is saved and loaded again.
After the reload: hive["grown"], hive["edits"], hive["consoles"] are back and JSON-shaped; the restored plan meta has the
grown devices (no bud for their slots); the queued writes are made when their chunk loads; both devices' blocks and tiles
are in the world; the plan message still builds.  Run from the worktree root (it imports the suite's helpers)."""
import json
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

OUT = []


def say(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    OUT.append((ok, what))


def main():
    import test_hollow_plan_msg as T
    from sentient.app import App
    from sentient.core import errors
    from sentient.persist import writer
    from sentient.world import blocks as B
    from sentient.hollow import stamp as ST
    from sentient.hollow.devices import KINDS
    errors.reset()
    data = tempfile.mkdtemp(prefix="wp14v_reload_")
    app = None
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings["gameplay"]["autosave_minutes"] = 0
        ok, d = app.new_world({"name": "Reload", "seed": 4242, "size": 2048, "party": False, "world": {"hollow": "off"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        s = app.session
        s.stop()
        ws = T.FakeWS()
        conn = app.connect(ws)
        s._handle(conn, {"t": "join", "mature": True})
        H = s.hollow
        T.load_round(s, s.player.pos[0], s.player.pos[2], 2)
        s.player.body.immortal = True
        T.ticks(s, 40)
        h = T.found_v2(s, H, "harvest", "medium", 11)
        if h is None:
            say(False, "a v2 hive founded")
            return 1
        hid = h["id"]
        plan = H.plans[hid]
        to_world, rot = ST.transform(h, plan)
        w = s.world
        slots = [a for a in plan["alcoves"] if a.get("spec") and a["spec"]["kind"] in KINDS]

        def wa(al):
            return list(to_world(*al["a"]))
        by_chunk = {}
        for al in slots:
            k = (wa(al)[0] >> 4, wa(al)[2] >> 4)
            by_chunk.setdefault(k, al)
        picks = list(by_chunk.items())[:2]
        if len(picks) < 2:
            say(False, "two v1 growth slots in two chunks")
            return 1
        (kA, alA), (kB, alB) = picks
        # A: a saved chunk, not loaded
        T.load_round(s, wa(alA)[0], wa(alA)[2], r=0)
        T.until(s, 400, lambda: not H.stamper.queue)
        c = w.chunks.get(kA)
        if c is not None:
            c.touched = True
            c.dirty = True
        T.unload(w, kA)
        devA = H.grow_device(h, alA["id"])
        qA = [e for e in h.get("edits") or () if (e["cell"][0] >> 4, e["cell"][2] >> 4) == kA]
        say(devA is not None and qA, "grown in a saved, unloaded chunk %s: queued %d writes" % (kA, len(qA)))
        # B: a loaded chunk
        p = s.player
        p.pos = [wa(alB)[0] + 0.5, wa(alB)[1] + 0.01, wa(alB)[2] + 0.5]
        T.load_round(s, wa(alB)[0], wa(alB)[2], r=1)
        T.until(s, 400, lambda: not H.stamper.queue)
        devB = H.grow_device(h, alB["id"])
        bidA, bidB = B.HOLLOW_DEVICE.get(alA["spec"]["kind"]), B.HOLLOW_DEVICE.get(alB["spec"]["kind"])
        say(devB is not None and w.get(*wa(alB)) == bidB, "grown in a loaded chunk %s: block %s" % (kB, w.get(*wa(alB))))
        # keep the player far from A's chunk so it is not loaded at the reload
        far = [wa(alB)[0] + 0.5, wa(alB)[1] + 0.01, wa(alB)[2] + 0.5]
        cons_before = dict(h.get("consoles") or {})
        grown_before = [dict(g) for g in h.get("grown") or ()]
        name = s.meta["name"]
        app.unload()
        app.load_world(name)
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.1)
        s = app.session
        s.stop()
        ws = T.FakeWS()
        conn = app.connect(ws)
        s._handle(conn, {"t": "join", "mature": True})
        H = s.hollow
        w = s.world
        h = H.hives.get(hid)
        say(h is not None, "after the reload the hive is back")
        grown_after = [{k: v for k, v in g.items()} for g in h.get("grown") or ()]
        say([(g["slot"], g["kind"]) for g in grown_after] == [(g["slot"], g["kind"]) for g in grown_before],
            "hive['grown'] back as it was (%s)" % [(g["slot"], g["kind"]) for g in grown_after])
        say(isinstance(h.get("consoles"), dict) and h.get("consoles") == cons_before, "hive['consoles'] back (%d)" % len(h.get("consoles") or {}))
        qA2 = [e for e in h.get("edits") or () if (e["cell"][0] >> 4, e["cell"][2] >> 4) == kA]
        say(kA in w.chunks or qA2, "the queued writes for %s are still queued (%d; loaded already: %s)" % (kA, len(qA2), kA in w.chunks))
        say(devA["id"] in h["devices"] and devB["id"] in h["devices"], "both grown devices in the record")
        T.load_round(s, far[0], far[2], 2)
        T.ticks(s, 60)
        plan2 = H.plans.get(hid)
        ids = {d_["id"] for d_ in (plan2 or {}).get("devices") or ()}
        al_ids = {a["id"] for a in (plan2 or {}).get("alcoves") or ()}
        say(plan2 is not None and alA["id"] in ids and alB["id"] in ids and alA["id"] not in al_ids and alB["id"] not in al_ids,
            "the restored plan meta has both grown devices and no growth slot for them")
        m = H.plan_msg(h)
        buds = {b["id"] for b in (m or {}).get("buds") or ()}
        say(m is not None and alA["id"] not in buds and alB["id"] not in buds, "the plan message after the reload: no bud for them")
        T.load_round(s, wa(alA)[0], wa(alA)[2], r=0)
        T.ticks(s, 5)
        tA = w.get_tile(*wa(alA))
        left = [e for e in h.get("edits") or () if (e["cell"][0] >> 4, e["cell"][2] >> 4) == kA]
        say(w.get(*wa(alA)) == bidA and tA and tA.get("dev") == devA["id"] and not left,
            "A's chunk loads after the reload: its block %s, tile %s, the queue drained (%d)" % (w.get(*wa(alA)), (tA or {}).get("dev"), len(left)))
        tB = w.get_tile(*wa(alB))
        say(w.get(*wa(alB)) == bidB and tB and tB.get("dev") == devB["id"], "B's block and tile after the reload (%s, %s)" %
            (w.get(*wa(alB)), (tB or {}).get("dev")))
        say(not errors.counts(), "no error in the game loop (%s)" % (errors.counts(),))
    except Exception:
        traceback.print_exc()
        say(False, "the probe ran to its end")
    finally:
        try:
            if app is not None:
                app.unload()
        except Exception:
            traceback.print_exc()
        writer.flush()
        shutil.rmtree(data, ignore_errors=True)
    bad = [w_ for ok, w_ in OUT if not ok]
    print("PROBE %s (%d checks, %d failed)" % ("OK" if not bad else "FAILED", len(OUT), len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    sys.exit(main())
