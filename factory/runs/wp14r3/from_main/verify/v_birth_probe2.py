"""wp14r3-v probe 2 (verifier of WP-14 post-merge fix 2): what v_birth_probe.py leaves open.
  P1  after the race with a taking (a town's background job back with a birth for a woman the Hollow took meanwhile):
      how many children come of the ONE pregnancy once she is out of the hive again?  P1c: the same, the birth's branch
      skipping her as the death's branch does (the fix the verdict proposes, patched in here only).
  P2  a birth that waited (queued for her in the pad, held), born once she is clear, then she leaves the world at once
      (NPCManager.release), her town's life runs on, she comes back: one child in all (the index's own copy never stale).
  P3  saved and loaded while a due pregnancy waits in the pad: still hers, still due, no birth in the pad after the load,
      one birth once clear.
  P4  a hive founded round a woman whose pregnancy is due (F6 "Hive here"): no birth where she stands.
  P5  a mother whose own home lies in a hive's pad (F6 "Hive here" beside a town): where the child comes when the mother
      stands in the hive (npcs._birth), and what her town's background life does with a birth there.
  P6  two births queued in one tick, one mother in the pad and one clear: the first waits, the second comes; the queue empty.
run from a worktree root: hrun wp14r3-v heavy 1500 <this file> [seed] [--only=P1 ...]
"""
import importlib.util
import math
import os
import random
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


def out_women(n, far=True):
    """Women of the towns out of the world, free, with a record: [(town, nid)]."""
    s, mgr, p = X.s, X.s.npcs, X.s.player
    px, pz = p.pos[0], p.pos[2]
    got = []
    for t in sorted([t for t in s.towns if not t.get("destroyed")],
                    key=lambda t: (-1 if far else 1) * math.hypot(t["x"] - px, t["z"] - pz)):
        for nid in list(mgr.by_town.get(t["id"], [])):
            sm = mgr.index.get(nid)
            if sm is None or nid in mgr.active or not sm.get("alive") or sm.get("ax") or sm.get("sex") != "f":
                continue
            if not (19.0 <= float(sm.get("age") or 0) <= 44.0) or sm.get("preg") or sm.get("party") or sm.get("exp"):
                continue
            if sm.get("state") in ("capsule", "dead") or sm.get("travel") or sm.get("pinned") or sm.get("resume"):
                continue
            if sm.get("display") or sm.get("species") or mgr.load_record(nid) is None:
                continue
            got.append((t, nid))
            if len(got) >= n:
                return got
    return got


def p1_second(B):
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    from sentient.hollow import route as RT
    from sentient.sim import background as BG
    hive = X.minor_hive or H.nearest_hive(p.pos[0], p.pos[2])
    load_around(s.world, hive["x"], hive["z"], 5)
    qp, qc, _, _ = V.places(hive)
    X.places = (qp, qc)
    women = out_women(2)
    if not check(len(women) >= 2 and qc is not None, "P1: two women out of the world and a clear place (%s)" % women):
        return
    p.pos = [qc[0] + 6.0, qc[1], qc[2]]
    for case, (t, nid) in (("as built", women[0]), ("birth branch skipping ax", women[1])):
        sm = mgr.index[nid]
        now = s.clock.t
        sm["preg"] = {"father": None, "t0": round(now - 5.0 - V.months(9), 1), "due": round(now - 5.0, 1)}
        job = mgr._bg_job(t, 60.0, now)
        res = BG.simulate_town(job)
        ticks(4)
        k0 = len(B.of(nid))
        took = H.abduct_record(hive, nid, how="raid", by=None)
        if case.startswith("birth"):
            res["events"] = [e for e in res.get("events", ()) if not (e.get("kind") == "birth" and
                                                                      (mgr.index.get(e["mother"]) or {}).get("ax"))]
        mgr._merge_bg(res)
        ticks(2)
        n1 = len(B.of(nid)[k0:])
        idx = dict((mgr.index.get(nid) or {}).get("preg") or {})
        tk = dict((mgr.index.get(nid) or {}).get("taken") or {})
        # she comes into the world where the hive has her; let out of her device by the game's own release; walks clear
        n = mgr.active.get(nid) or H.activate(nid)
        if n is None:
            check(False, "P1 (%s): she comes into the world from the hive (taken %s: %s)" % (case, took, tk))
            continue
        if n.d.get("ahold"):
            H.devices.release(n, "admin")
        body = dict(n.body.pregnant or {})
        V.stand(n, qc)
        V.calm(n)
        H.escaped(nid, hive, why="escaped")
        got = V.through_look(n, qc, home=V.home_of(n))
        ticks(60)
        bs = B.of(nid)[k0:]
        note("P1 (%s): %s taken %s (%s); births at the merge %d; her pregnancy in the index then %s; on her body once in "
             "the world %s; births in all once clear %d (look %s); children %s" % (
                 case, nid, took, tk.get("stage"), n1, idx.get("due"), body.get("due"), len(bs), got, [b["new"] for b in bs]))
        if case == "as built":
            check(n1 == 0 and len(bs) <= 1, "P1: one pregnancy, one child at most, and none while the hive has her (born while "
                  "captive %d; in all %d)" % (n1, len(bs)))
        else:
            check(n1 == 0 and len(bs) == 1, "P1c: with the birth's branch skipping one the Hollow has, as the death's does: "
                  "none while captive (%d), exactly one once she is clear (%d)" % (n1, len(bs)))
        n.body.pregnant = None
        (mgr.index.get(nid) or {})["preg"] = None


def p2_stale(B):
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    from sentient.sim import background as BG
    hive = X.minor_hive or H.nearest_hive(p.pos[0], p.pos[2])
    qp, qc = X.places
    mom = V.bring_woman(qc)
    if not check(mom is not None, "P2: a woman in the world"):
        return
    V.until_look_soon()
    V.stand(mom, qp)
    mom.body.pregnant = None
    k0 = len(B.of(mom.id))
    mgr.birth_q.append({"mother": mom.id, "father": None, "t": s.clock.t})
    ticks(1)
    held = not B.of(mom.id)[k0:] and bool(mom.body.pregnant)
    V.stand(mom, qc)
    k_b = 0
    while not B.of(mom.id)[k0:] and k_b < 260:
        V.stand(mom, qc)
        V.calm(mom)
        ticks(1)
        k_b += 1
    n1 = len(B.of(mom.id)[k0:])
    stale = (mgr.index.get(mom.id) or {}).get("preg")
    nid, town = mom.id, s.town_by_id.get(mom.town)
    mgr.release(nid)                                    # (out of the world the very tick after)
    after = (mgr.index.get(nid) or {}).get("preg")
    rec = (mgr.load_record(nid) or {}).get("body") or {}
    evs = []
    if town is not None:
        job = mgr._bg_job(town, 60.0, s.clock.t)
        res = BG.simulate_town(job)
        evs = [e for e in res.get("events", ()) if e.get("kind") == "birth" and e.get("mother") == nid]
        mgr._merge_bg(res)
    ticks(2)
    n = mgr.active.get(nid) or mgr.activate(nid, at=list(qc))
    if n is not None:
        V.stand(n, qc)
        V.through_look(n, qc)
        ticks(110)
    bs = B.of(nid)[k0:]
    check(held and n1 == 1 and len(bs) == 1 and not evs and after is None and not rec.get("pregnant"),
          "P2: held in the pad (%s), born once clear (%d); out of the world at once: the index's pregnancy %s -> %s, her "
          "record's %s, her town's births for her %d; back in the world: %d in all" % (
              held, n1, bool(stale), after, rec.get("pregnant"), len(evs), len(bs)))


def p6_two(B):
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    qp, qc = X.places
    a = V.bring_woman(qc)
    b = V.bring_woman(qc, exclude={a.id} if a is not None else ())
    if not check(a is not None and b is not None and a is not b, "P6: two women in the world"):
        return
    V.until_look_soon(8, 60)
    V.stand(a, qp)
    V.stand(b, qc)
    for o in (a, b):
        o.body.pregnant = None
    ka, kb = len(B.of(a.id)), len(B.of(b.id))
    t0 = s.clock.t
    mgr.birth_q.append({"mother": a.id, "father": None, "t": t0})
    mgr.birth_q.append({"mother": b.id, "father": None, "t": t0})
    ticks(1)
    check(not B.of(a.id)[ka:] and bool(a.body.pregnant) and len(B.of(b.id)[kb:]) == 1 and not mgr.birth_q,
          "P6: two births queued in one tick: the one in the pad waits (births %d, on her again %s), the other's comes (%d), "
          "the queue empty (%d)" % (len(B.of(a.id)[ka:]), bool(a.body.pregnant), len(B.of(b.id)[kb:]), len(mgr.birth_q)))
    for o in (a, b):
        o.body.pregnant = None
        (mgr.index.get(o.id) or {})["preg"] = None


def p4_founded(B):
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    from sentient.hollow import route as RT
    from sentient.ai import nav
    T.to_start_town()
    ticks(100)
    t0 = s.town_by_id[s.meta["start_town"]]
    tr0 = float(t0.get("r", 40))
    mom = V.a_woman()
    if not check(mom is not None, "P4: a woman in the world"):
        return
    n0 = set(H.hives)
    hv = None
    for dist in (tr0 * 1.65 + 58, tr0 * 1.65 + 78, tr0 * 1.65 + 103, tr0 * 1.65 + 133, tr0 * 1.65 + 168):
        for k in range(12):
            a = k * math.tau / 12 + 0.13
            at = (t0["x"] + math.cos(a) * dist, t0["z"] + math.sin(a) * dist)
            load_around(s.world, at[0], at[1], 3)
            c = nav.nearest_ground(s.world, at[0], at[1], radius=6)
            if c is None:
                continue
            q = [c[0] + 0.5, (nav.surface(s.world, *c) or c[1]) + 0.01, c[2] + 0.5]
            V.stand(mom, q)
            V.make_due(mom)
            births0 = len(B.of(mom.id))
            hv = H.found_hive(t0, random.Random(5), "harvest", "small", at=at, why="admin", gen=2)
            if hv is not None:
                break
        if hv is not None:
            break
    if not check(hv is not None, "P4: a hive founded at her place"):
        return
    in_ = RT.minor_hive(H, mom.pos) is not None
    n_in, bad = 0, []
    for i in range(120):
        V.calm(mom)
        ticks(1)
        if RT.minor_hive(H, mom.pos) is not None:
            n_in += 1
        for b_ in B.of(mom.id)[births0:]:
            if b_["at"] is None or RT.minor_hive(H, b_["at"]) is not None:
                bad.append(b_)
    check(in_ and not bad, "P4: %s founded round a woman whose pregnancy is due (in it or its pad %s; still so on %d of 120 "
          "ticks): no birth at a place in it (%d; births in all %d; taken %s)" % (
              hv["name"], in_, n_in, len(bad), len(B.of(mom.id)[births0:]), V.taken(mom)))
    X.p4 = hv
    if mom.d.get("ahold"):
        H.devices.release(mom, "admin")
    mom.body.pregnant = None
    (mgr.index.get(mom.id) or {})["preg"] = None


def p5_home(B):
    """A mother whose home lies in a hive's pad: a birth called for her in the hive (the child activated at home)."""
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    from sentient.hollow import route as RT
    from sentient.sim import background as BG
    hive = X.minor_hive or H.nearest_hive(p.pos[0], p.pos[2])
    qp, qc = X.places
    load_around(s.world, hive["x"], hive["z"], 5)
    p.pos = [qc[0] + 6.0, qc[1], qc[2]]
    mom = V.bring_woman(qc)
    if not check(mom is not None, "P5: a woman in the world"):
        return
    hk = (mom.d.get("home") or {}).get("key") if isinstance(mom.d.get("home"), dict) else mom.d.get("home")
    e = s.townreg.by_key.get(hk) if hk else None
    if not check(e is not None, "P5: she has a home (%s)" % hk):
        return
    old = {k: e[k] for k in ("x0", "x1", "y", "z0", "z1")}
    try:
        # (her house stands in the pad: its box put there for this check - F6 "Hive here" keeps no distance from a town)
        e["x0"], e["x1"] = int(qp[0]) - 1, int(qp[0]) + 1
        e["z0"], e["z1"] = int(qp[2]) - 1, int(qp[2]) + 1
        e["y"] = int(qp[1])
        court = T.court_cells(hive, 1)
        V.stand(mom, court[0] if court else qp)
        before = set(mgr.index)
        mgr._birth({"mother": mom.id, "father": None, "t": s.clock.t})
        new = [k for k in mgr.index if k not in before]
        kid = mgr.active.get(new[0]) if new else None
        at = list(kid.pos) if kid is not None else None
        check(new and (at is None or RT.minor_hive(H, at) is None),
              "P5: npcs._birth for a mother in the courtyard whose home is in the pad: the child is never in the hive or its "
              "pad (in the world %s, at %s, clear %s)" % (kid is not None, V.r1(at), at is None or RT.minor_hive(H, at) is None))
        V.stand(mom, qc)
    finally:
        e.update(old)


def p3_reload(B):
    """The last: the session is replaced."""
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    from sentient.hollow import route as RT
    hive = X.minor_hive or H.nearest_hive(p.pos[0], p.pos[2])
    qp, qc = X.places
    load_around(s.world, hive["x"], hive["z"], 4)
    p.pos = [qc[0] + 6.0, qc[1], qc[2]]
    mom = V.bring_woman(qc)
    if not check(mom is not None, "P3: a woman in the world"):
        return
    V.until_look_soon()
    V.stand(mom, qp)
    mom.body.pregnant = None
    k0 = len(B.of(mom.id))
    t_q = s.clock.t
    mgr.birth_q.append({"mother": mom.id, "father": None, "t": t_q})
    ticks(1)
    V.stand(mom, qp)
    held = not B.of(mom.id)[k0:] and bool(mom.body.pregnant)
    due0 = (mom.body.pregnant or {}).get("due")
    nid, hid = mom.id, hive["id"]
    app, name = X.app, s.meta["name"]
    B.close()
    app.unload()
    app.load_world(name)
    while not (app.job.get("done") or app.job.get("error")):
        time.sleep(0.05)
    s = app.session
    s.stop()
    ws = T.FakeWS()
    conn = app.connect(ws)
    s._handle(conn, {"t": "join", "mature": True})
    X.s, X.H, X.ws, X.conn, X.W = s, s.hollow, ws, conn, s.hollow.watch
    H, mgr = s.hollow, s.npcs
    hive = H.hives.get(hid)
    B2 = V.Births()
    try:
        sm = mgr.index.get(nid) or {}
        idx = dict(sm.get("preg") or {})
        load_around(s.world, hive["x"], hive["z"], 4)
        n, k = mgr.active.get(nid), 0
        while n is None and k < 200:
            ticks(1)
            k += 1
            n = mgr.active.get(nid)
        if not check(n is not None, "P3: she is back in the world after the load (%s)" % {q: sm.get(q) for q in (
                "state", "ax", "pos", "resume")}):
            return
        back_at, body = list(n.pos), dict(n.body.pregnant or {})
        saw = V.through_look(n, qp)
        in_b = len(B2.of(nid))
        V.stand(n, qc)
        V.through_look(n, qc, home=V.home_of(n))
        ticks(110)
        bs = B2.of(nid)
        check(held and saw and body.get("due") == due0 and in_b == 0 and len(bs) == 1,
              "P3: saved and loaded while it waits in the pad: due %s in the index, %s on her body (%s before) at %s; a look "
              "there after the load: births %d; once clear %d in all" % (idx.get("due"), body.get("due"), due0, V.r1(back_at),
                                                                         in_b, len(bs)))
    finally:
        B2.close()


SCEN = [("P1 one pregnancy, two children", p1_second), ("P2 the index never stale", p2_stale), ("P6 two in one tick", p6_two),
        ("P5 a home in the pad", p5_home), ("P4 a hive founded round her", p4_founded), ("P3 saved and loaded", p3_reload)]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seed = int(args[0]) if args else 777
    only = [a[7:] for a in sys.argv[1:] if a.startswith("--only=")]
    from sentient.app import App
    from sentient.core import errors
    from sentient.persist import writer
    errors.reset()
    data = tempfile.mkdtemp(prefix="v_birth2_")
    t0 = time.time()
    app = B = None
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings["gameplay"]["autosave_minutes"] = 0
        ok, d = app.new_world({"name": "VB2", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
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
        ticks(100)
        X.minor_hive = X.H.nearest_hive(s.player.pos[0], s.player.pos[2])
        load_around(s.world, X.minor_hive["x"], X.minor_hive["z"], 5)
        X.places = V.places(X.minor_hive)[:2]
        B = V.Births()
        for name, fn in SCEN:
            if only and not any(name.startswith(o) for o in only):
                continue
            print("-- " + name, flush=True)
            try:
                fn(B)
            except Exception:
                traceback.print_exc()
                check(False, "%s: ran to the end" % name)
        check(not errors.counts(), "no error in the game loop (%s)" % (errors.counts(),))
    finally:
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
