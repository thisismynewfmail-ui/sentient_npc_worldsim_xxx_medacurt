"""wp14r3-v probe 4: one pregnancy, one child, when she leaves the world with it and comes back.
  U1  the base game alone, no hive in it: with child, saved, out of the world before it is due; the child comes in her
      town's background life; she comes back into the world: how many births in all?
  U2  her due pregnancy waited in a hive's pad, a save came meanwhile, she left the world there; her town's life; back.
  U3  as U2 without the save (sync_record's index copy is then empty) and with the one-line fix the verdict considers
      patched in here only: the index's preg taken from her body, not from the last full dump of it.
  U4  as U3, and _birth taking the pregnancy off the written record of a mother out of the world as well.
Run from a tree's root: hrun wp14r3-v heavy 1200 <this file> [seed] [--only=U1 ...]
"""
import importlib.util
import os
import shutil
import sys
import tempfile
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("vbp", os.path.join(HERE, "v_birth_probe.py"))
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
T, X, check, ticks, load_around, note = V.T, V.X, V.check, V.ticks, V.load_around, V.note
ROOT = os.getcwd()


def full_save(n):
    mgr = X.s.npcs
    mgr.sync_record(n)
    mgr._write(n.to_json())


def one(B, case, wait, save, sync, clear):
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    from sentient.sim import background as BG
    hive = X.minor_hive
    qp, qc = X.places
    load_around(s.world, hive["x"], hive["z"], 5)
    p.pos = [qc[0] + 6.0, qc[1], qc[2]]
    n = V.bring_woman(qc, exclude=X.used)
    if not check(n is not None, "%s: a woman in the world" % case):
        return
    X.used.add(n.id)
    nid, town = n.id, s.town_by_id.get(n.town)
    k0 = len(B.of(nid))
    away = [False]
    real_act, was_birth, cls = mgr.activate, mgr._birth, type(mgr)

    def activate(i, *a, **k):                           # (the player far away: she stays out of the world meanwhile)
        if i == nid and away[0]:
            return None
        return real_act(i, *a, **k)

    def sync_record(o):
        cls.sync_record(mgr, o)
        sm_ = mgr.index.get(o.id)
        if sm_ is not None:
            sm_["preg"] = o.body.pregnant

    def birth(ev):
        r_ = was_birth(ev)
        if ev.get("mother") not in mgr.active:
            rec_ = mgr.load_record(ev.get("mother"))
            if rec_ and (rec_.get("body") or {}).get("pregnant"):
                rec_["body"]["pregnant"] = None
                mgr._write(rec_)
        return r_
    mgr.activate = activate
    if sync:
        mgr.sync_record = sync_record
    if clear:
        mgr._birth = birth
    try:
        n.body.pregnant = None
        V.until_look_soon(45, 90)
        waited = None
        if wait:
            V.stand(n, qp)
            V.make_due(n)
            V.through_look(n, qp)
            waited = not B.of(nid)[k0:] and bool(n.body.pregnant)
            V.stand(n, qp)
            if save:
                full_save(n)
            else:
                mgr.sync_record(n)                      # (the thirty-second look at everyone's record)
        else:
            V.stand(n, qc)
            V.make_due(n, ahead=1.6)
            if save:
                full_save(n)
        n0 = len(B.of(nid)[k0:])
        away[0] = True
        mgr.release(nid)
        idx1 = bool((mgr.index.get(nid) or {}).get("preg"))
        rec1 = bool(((mgr.load_record(nid) or {}).get("body") or {}).get("pregnant"))
        ticks(45)                                       # (her due passes)
        jobs = 0
        while jobs < 6 and len(B.of(nid)[k0:]) == n0:
            res = BG.simulate_town(mgr._bg_job(town, 600.0, s.clock.t))
            mgr._merge_bg(res)
            ticks(2)
            jobs += 1
        n1 = len(B.of(nid)[k0:]) - n0
        idx2 = bool((mgr.index.get(nid) or {}).get("preg"))
        rec2 = bool(((mgr.load_record(nid) or {}).get("body") or {}).get("pregnant"))
        away[0] = False
        m = mgr.active.get(nid) or mgr.activate(nid, at=list(qc))
        body = bool(m is not None and m.body.pregnant)
        n2 = 0
        if m is not None:
            V.stand(m, qc)
            for _ in range(2):
                V.through_look(m, qc, home=V.home_of(m))
            n2 = len(B.of(nid)[k0:]) - n0 - n1
        total = len(B.of(nid)[k0:])
        note("%s: waited in the pad %s; births in the world first %d; out of the world with it: index %s, record %s; in her "
             "town's life %d (after %d jobs), then index %s, record %s; back in the world (%s) with it on her body %s; "
             "births then %d; in all %d" % (case, waited, n0, idx1, rec1, n1, jobs, idx2, rec2, m is not None, body, n2, total))
        check(m is not None and total == 1 and n1 == 1, "%s: one pregnancy, one child, in her town's life (there %d, once she "
              "is back %d, in all %d)" % (case, n1, n2, total))
        if m is not None:
            m.body.pregnant = None
        (mgr.index.get(nid) or {})["preg"] = None
    finally:
        mgr.__dict__.pop("activate", None)
        mgr.__dict__.pop("sync_record", None)
        mgr._birth = was_birth


CASES = [("U1 the base game alone", False, True, False, False),
         ("U2 waited in the pad, saved meanwhile", True, True, False, False),
         ("U3 waited in the pad, not saved, sync_record's one line", True, False, True, False),
         ("U4 as U3, and _birth clearing her record", True, False, True, True)]


def main():
    only = [a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--only=")]
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seed = int(args[0]) if args else 777
    from sentient.app import App
    from sentient.core import errors
    from sentient.persist import writer
    errors.reset()
    data = tempfile.mkdtemp(prefix="v_birth4_")
    t0 = time.time()
    app = B = None
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings["gameplay"]["autosave_minutes"] = 0
        ok, d = app.new_world({"name": "VB4", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        if not check(ok and not app.job.get("error"), "a world"):
            return 1
        s = app.session
        s.stop()
        ws = T.FakeWS()
        conn = app.connect(ws)
        s._handle(conn, {"t": "join", "mature": True})
        X.app, X.s, X.ws, X.conn, X.H = app, s, ws, conn, s.hollow
        X.W = s.hollow.watch
        load_around(s.world, s.player.pos[0], s.player.pos[2], 5)
        s.player.body.immortal = True
        for i in range(800):
            s._tick(0.05)
            if X.H.rolled and not getattr(X.H, "_found_q", None) and i > 60:
                break
        check(X.H.hives, "hives (%d)" % len(X.H.hives))
        T.set_hour(10.0)
        ticks(60)
        X.minor_hive = X.H.nearest_hive(s.player.pos[0], s.player.pos[2])
        load_around(s.world, X.minor_hive["x"], X.minor_hive["z"], 5)
        X.places = V.places(X.minor_hive)[:2]
        X.used = set()
        B = V.Births()
        for case in CASES:
            if only and not any(case[0].startswith(o) for o in only):
                continue
            print("-- " + case[0], flush=True)
            try:
                one(B, *case)
            except Exception:
                traceback.print_exc()
                check(False, "%s: ran to the end" % case[0])
        check(not errors.counts(), "no error in the game loop (%s)" % (errors.counts(),))
    finally:
        if B is not None:
            B.close()
        try:
            if app is not None:
                app.unload()
        except Exception:
            traceback.print_exc()
        writer.flush()
        shutil.rmtree(data, ignore_errors=True)
    print("%s in %.0fs" % ("ALL OK" if not T.FAILS else "%d FAILED" % len(T.FAILS), time.time() - t0))
    for f in T.FAILS:
        print("  FAILED: " + f)
    return 1 if T.FAILS else 0


if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    sys.exit(main())
