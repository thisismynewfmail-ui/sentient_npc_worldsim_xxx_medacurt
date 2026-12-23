"""wp14r3-v probe 3: the index's own copy of a pregnancy (sm["preg"]) after a birth in the world.
sync_record rebuilds the index entry from n.d["body"], which only a full to_json (a save, a release) refreshes: a woman
saved while with child, whose child then comes, and who leaves the world before the next save.
  S1  clear ground all along: saved while with child, the child comes, she leaves the world: the index's preg; then her
      town's background life (does a second birth of the same pregnancy come?); then back in the world.
  S2  the same, but she waited in a hive's pad when the save was made (the wait this package adds).
  S3  the same as S1, and the Hollow takes her record meanwhile: what does its captive carry when it brings her in?
Runs on any tree (the base too): hrun wp14r3-v heavy 1200 <this file> [seed]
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
    """What a save does for someone in the world (NPCManager.save: sync_record, then her whole record written)."""
    mgr = X.s.npcs
    mgr.sync_record(n)
    mgr._write(n.to_json())


def one(B, case):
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
    at = qp if case.startswith("S2") else qc
    V.until_look_soon(20, 60)
    V.stand(n, at)
    V.make_due(n, ahead=0.4)
    full_save(n)                                        # (an autosave while she is with child)
    k0 = len(B.of(nid))
    if case.startswith("S2"):
        V.through_look(n, qp)
        waited = not B.of(nid)[k0:] and bool(n.body.pregnant)
    else:
        waited = None
    V.stand(n, qc)
    V.through_look(n, qc, home=V.home_of(n))
    n1 = len(B.of(nid)[k0:])
    on_body = n.body.pregnant
    mgr.release(nid)
    idx = (mgr.index.get(nid) or {}).get("preg")
    rec = ((mgr.load_record(nid) or {}).get("body") or {}).get("pregnant")
    took = None
    if case.startswith("S3"):
        took = H.abduct_record(hive, nid, how="raid", by=None)
    evs = []
    if town is not None:
        job = mgr._bg_job(town, 60.0, s.clock.t)
        res = BG.simulate_town(job)
        evs = [e for e in res.get("events", ()) if e.get("kind") == "birth" and e.get("mother") == nid]
        mgr._merge_bg(res)
        ticks(2)
    n2 = len(B.of(nid)[k0:])
    if case.startswith("S3"):
        m = mgr.active.get(nid) or H.activate(nid)
        body = dict(m.body.pregnant or {}) if m is not None else None
        preg_shown = None
        if m is not None:
            ticks(3)
            preg_shown = getattr(m, "preg", None)
        note("%s: births in the world %d; her body then %s, her record %s, the index %s; taken by the Hollow %s; brought into "
             "the world by it (held in a device %s): on her body %s" % (case, n1, on_body, rec, idx, took,
                                                                   bool(m is not None and m.d.get("ahold")), body))
        check(n1 == 1 and not body, "%s: a woman whose child has come, taken after it, is not with child in the hive (index "
              "%s; on her body there %s)" % (case, bool(idx), bool(body)))
        if m is not None and m.d.get("ahold"):
            H.devices.release(m, "admin")
        if m is not None:
            m.body.pregnant = None
        (mgr.index.get(nid) or {})["preg"] = None
        return
    note("%s: waited in the pad %s; births in the world %d; her body then %s, her record %s, the index's preg after she left "
         "the world %s; her town's background births for her %d; births in all %d" % (case, waited, n1, on_body, rec, idx,
                                                                                    len(evs), n2))
    check(n1 == 1 and not idx and n2 == 1, "%s: one pregnancy, one child: born %d in the world, the index's copy gone with it "
          "(%s), none more in her town's background life (%d in all)" % (case, n1, not idx, n2))
    (mgr.index.get(nid) or {})["preg"] = None


def s4(B, how):
    """She waited in the pad with a birth put back on her (npcs._birth_held: "her pregnancy goes back on her ... and into
    the index"), the player goes away and she leaves the world there: does the child come in her town's life (she is home,
    clear), or only when the player is near again?  how: "held at the queue" / "held at the look" (due on her body)."""
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    from sentient.sim import background as BG
    hive = X.minor_hive
    qp, qc = X.places
    load_around(s.world, hive["x"], hive["z"], 5)
    p.pos = [qc[0] + 6.0, qc[1], qc[2]]
    n = V.bring_woman(qc, exclude=X.used)
    if not check(n is not None, "S4 (%s): a woman in the world" % how):
        return
    X.used.add(n.id)
    nid, town = n.id, s.town_by_id.get(n.town)
    V.until_look_soon(8, 60)
    V.stand(n, qp)
    n.body.pregnant = None
    k0 = len(B.of(nid))
    if how.startswith("held at the queue"):
        mgr.birth_q.append({"mother": nid, "father": None, "t": s.clock.t})
    else:
        V.make_due(n)
    ticks(1)
    idx0 = bool((mgr.index.get(nid) or {}).get("preg"))
    V.through_look(n, qp)
    waited = not B.of(nid)[k0:] and bool(n.body.pregnant)
    if "saved" in how:
        full_save(n)                                    # (an autosave while she waits there, a tick before she leaves)
        V.stand(n, qp)
        ticks(1)
        V.stand(n, qp)
    mgr.release(nid)
    idx1 = (mgr.index.get(nid) or {}).get("preg")
    rec = ((mgr.load_record(nid) or {}).get("body") or {}).get("pregnant")
    evs = 0
    for _ in range(6):                                  # (six background jobs of her town: ten game minutes each)
        job = mgr._bg_job(town, 600.0, s.clock.t)
        mine = [m for m in job["npcs"] if m["id"] == nid]
        res = BG.simulate_town(job)
        evs += len([e for e in res.get("events", ()) if e.get("kind") == "birth" and e.get("mother") == nid])
        mgr._merge_bg(res)
        ticks(2)
        if nid in mgr.active:
            break
    n_bg = len(B.of(nid)[k0:])
    note("S4 (%s): waited in the pad %s; the index's preg while she waits %s, after she left the world %s; her record's %s; in "
         "her town's jobs %s; births in six jobs of ten minutes: %d" % (how, waited, idx0, bool(idx1), bool(rec), bool(mine),
                                                                     n_bg))
    check(waited and n_bg == 1, "S4 (%s): a birth that waited in the pad comes once she is clear - in her town's life too, "
          "when she left the world (births %d; the index knew %s, her record %s)" % (how, n_bg, bool(idx1), bool(rec)))
    (mgr.index.get(nid) or {})["preg"] = None


SCEN = ["S1 clear ground", "S2 saved while waiting in the pad", "S3 taken after her child came"]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seed = int(args[0]) if args else 777
    from sentient.app import App
    from sentient.core import errors
    from sentient.persist import writer
    errors.reset()
    data = tempfile.mkdtemp(prefix="v_birth3_")
    t0 = time.time()
    app = B = None
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings["gameplay"]["autosave_minutes"] = 0
        ok, d = app.new_world({"name": "VB3", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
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
        for case in SCEN:
            print("-- " + case, flush=True)
            try:
                one(B, case)
            except Exception:
                traceback.print_exc()
                check(False, "%s: ran to the end" % case)
        for how in ("held at the queue", "held at the look", "held at the look, saved while she waits"):
            print("-- S4 left the world while waiting: " + how, flush=True)
            try:
                s4(B, how)
            except Exception:
                traceback.print_exc()
                check(False, "S4 (%s): ran to the end" % how)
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
