"""What people make of the Hollow (sentient/hollow/town_watch.py), on the server, no browser:

  * one of them in its true form in a town's street: the people who see it are terrified (they cry out, and those who
    hear the cry are afraid too), a guard goes for it, the town's alert rises and it knows (a rumour, or for certain);
  * a Mask among them by night: the people watching it grow suspicious of it, look by look; a guard's grapple tears the
    worn face through and it comes away (alien_mind.shed: once, its words, the index and its mind told);
  * a woman taken far from anyone's eyes: her town notices that night (the news), her family learns it when they are next
    about (a memory, grief, the wish to search) - by day they go out looking, calling her name, and they weep;
  * she comes home: a reunion, and the town knows for certain - and where the hive is (its explorers' guild too);
  * high alert at night: the curfew - women indoors, guards on the edge of town;
  * the town watch is saved and loaded; no error in the game loop.

    python tests/test_hollow_town_watch.py [seed] [--keep]

The world data goes in a fresh temporary folder (TMPDIR decides where).
"""
import json
import math
import os
import shutil
import sys
import tempfile
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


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


class X:
    app = s = ws = conn = H = W = None


def load_around(w, x, z, r=3):
    cx, cz = int(x) >> 4, int(z) >> 4
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            w.request(cx + dx, cz + dz)
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            w.wait_chunk(cx + dx, cz + dz, 60)


def ticks(n, each=None):
    for i in range(n):
        X.s._tick(0.05)
        if each is not None:
            each(i)


def set_hour(hour):
    c = X.s.clock
    t = ((c.day + hour / 24.0) - 0.25) * 1200.0
    while t <= c.t:
        t += 1200.0
    c.t = t


def open_spot(near, rmin=3):
    from sentient.ai import nav
    s = X.s
    w = s.world
    c = (int(near[0]), int(near[1]), int(near[2]))
    for r in range(rmin, 40):
        for k in range(16):
            a = k * math.pi / 8
            cell = nav.nearest_ground(w, int(c[0] + math.cos(a) * r), int(c[2] + math.sin(a) * r), y_ref=c[1], radius=2)
            if cell and nav.open_above(w, *cell) and s.townreg.room_at(cell[0] + 0.5, cell[1], cell[2] + 0.5)[1] is None:
                return [cell[0] + 0.5, nav.surface(w, *cell) + 0.01, cell[2] + 0.5]
    return None


def cands(n):
    br = X.s.npcs.brains.get(n.id)
    return [(c[1].name, round(c[0], 2)) for c in sorted(br.candidates(X.s.npcs), key=lambda c: -c[0])] if br else []


def news_since(k0, word):
    return [x["text"] for x in X.s.director.news[k0:] if word in x["text"]]


def put_away(nid, hive):
    """An alien sent home out of the world (the test is done with it)."""
    mgr = X.s.npcs
    if nid in mgr.active:
        mgr.release(nid)
    sm = mgr.index.get(nid)
    g = hive["a"].get("gate_in") or [hive["x"], hive["y"] + 1, hive["z"]]
    if sm is not None:
        sm["pos"] = [g[0] + 0.5, g[1] + 0.01, g[2] + 0.5]
        sm["pos_valid"] = True


# ====================================================================== sections
def sec_true_form():
    s, H, W, mgr, p = X.s, X.H, X.W, X.s.npcs, X.s.player
    tid = s.meta["start_town"]
    hive = H.nearest_hive(p.pos[0], p.pos[2])
    set_hour(10.0)
    ticks(40)
    k0 = len(s.director.news)
    g = None
    for nid, sm in mgr.index.items():
        if sm.get("town") == tid and sm.get("prof") in ("guard", "soldier") and sm.get("alive") and not sm.get("ax"):
            g = mgr.active.get(nid) or mgr.activate(nid, at=[p.pos[0] + 3.0, p.pos[1], p.pos[2] + 2.0])
            if g is not None:
                break
    check(g is not None, "a guard of %s in the world" % s.town_by_id[tid]["name"])
    aid = (H.units_of(hive, "sentinel") or H.units_of(hive, "reaper"))[0]
    spot = open_spot(p.pos, rmin=6)
    a = H.activate(aid, spot)
    if not check(a is not None and (a.d.get("hollow") or {}).get("form") == "true", "one of the Hollow in its true form in the street"):
        return
    seen_fight = []

    def each(i):
        if g is not None:
            br = mgr.brains.get(g.id)
            cur = br.current if br is not None else None
            if cur is not None and cur.name == "fight" and cur.kw.get("target") == aid:
                seen_fight.append(i)
    ticks(400, each)
    afraid = [o for o in mgr.active.values() if not o.d.get("species") and ((o.d.get("hw") or {}).get("fear") or {}).get("id") == aid
              and o.mind.emotions.get("fear", 0.0) > 0.3]
    check(len(afraid) >= 2, "the people who see it (or hear the cry) are terrified (%s)" %
          [(o.name, round(o.mind.emotions.get("fear", 0.0), 2)) for o in afraid][:6])
    mem = [o for o in mgr.active.values() if any(m.get("kind") == "hollow" and m.get("who") == aid for m in o.mind.mem.items)]
    check(mem, "a memory of it (%d people)" % len(mem))
    check(g is not None and seen_fight, "the guard goes for it (%s)" % ("fighting" if seen_fight else
                                                                       (mgr.brains[g.id].current.name if g and mgr.brains.get(g.id) and mgr.brains[g.id].current else None)))
    rec = W.towns.get(tid) or {}
    check(rec.get("alert", 0.0) > 0.1 and W.rumour_level(tid) in ("rumour", "known"), "the town's alert rises (%.2f) and it knows (%s)" %
          (rec.get("alert", 0.0), W.rumour_level(tid)))
    check(news_since(k0, s.town_by_id[tid]["name"]), "the news: %s" % news_since(k0, s.town_by_id[tid]["name"]))
    put_away(aid, hive)
    ticks(20)


def sec_mask():
    s, H, W, mgr, p = X.s, X.H, X.W, X.s.npcs, X.s.player
    hive = H.nearest_hive(p.pos[0], p.pos[2])
    set_hour(22.0)
    ticks(40)
    mids = H.units_of(hive, "mask")
    if not check(mids, "the hive has a Mask"):
        return
    mid = mids[0]
    rec = mgr.load_record(mid)
    rec["hollow"]["mask"]["integrity"] = 0.35                # (a worn face: the tell shows)
    mgr._write(rec)
    spot = open_spot(p.pos, rmin=3)
    m = H.activate(mid, spot)
    if not check(m is not None and (m.d.get("hollow") or {}).get("form") == "mask", "a Mask walks in among them at night"):
        return
    obs = [o for o in mgr.active.values() if not o.d.get("species") and o.alive and not o.d.get("taken") and o.age >= 12][:4]
    places = {o.id: [m.pos[0] + 2.0 + 0.6 * i, m.pos[1], m.pos[2] + 1.0] for i, o in enumerate(obs)}

    def stand(o):
        # (they stand and watch - as people do with a stranger; calm: the fright of the afternoon is past)
        o.pos = list(places[o.id])
        o.vel = [0.0, 0.0, 0.0]
        o.sleeping = False
        o.mind.emotions["fear"] = min(o.mind.emotions.get("fear", 0.0), 0.2)
        (o.d.get("hw") or {}).pop("fear", None)
        mgr.engaged[o.id] = s.clock.t + 1e9
    for o in obs:
        stand(o)
    p.pos = [m.pos[0] - 1.0, m.pos[1], m.pos[2]]
    hist = []

    def each(i):
        mm = mgr.active.get(mid)
        if mm is not None and i % 10 == 0:
            mm.pos = [p.pos[0] + 1.0, p.pos[1], p.pos[2]]
            mm.vel = [0.0, 0.0, 0.0]
            for o in obs:
                stand(o)
        if i % 200 == 0:
            hist.append(max(float((((o.d.get("hw") or {}).get("susp") or {}).get(mid) or [0.0])[0]) for o in obs))
    ticks(1600, each)
    su = [float((((o.d.get("hw") or {}).get("susp") or {}).get(mid) or [0.0])[0]) for o in obs]
    check(max(su) > 0.1 and hist == sorted(hist), "watching it by night, they grow suspicious of it, look by look (%s)" %
          [round(v, 2) for v in hist])
    wary = [o for o, v in zip(obs, su) if v >= 0.5]
    check(not wary or all(any(mm.get("kind") == "suspicion" for mm in o.mind.mem.items) for o in wary),
          "past a doubt they remember it (%d of them)" % len(wary))
    # a guard's grapple tears the worn face through (town_watch._tear): it comes away by the alien's own shedding
    # (alien_mind.shed) - once, in front of them, its words, the index told, its mind told
    m = mgr.active.get(mid)
    if check(m is not None and (m.d.get("hollow") or {}).get("form") == "mask", "the Mask still wears its face"):
        from sentient.hollow import alien_lines as AL
        reveal = {v for pair in AL.LINES.get("mask_reveal", ()) for v in pair}
        X.ws.out.clear()
        W._tear(m, obs[0].id if obs else p.id, 1.0, s.clock.t)
        sheds = [x for x in X.ws.out if x.get("t") == "fx" and x.get("kind") == "hollow_shed" and x.get("id") == mid]
        said = [x.get("text") for x in X.ws.out if x.get("t") == "say" and x.get("id") == mid]
        br = mgr.brains.get(mid)
        check((m.d.get("hollow") or {}).get("form") == "true" and len(sheds) == 1,
              "a guard's grapple tears its face through: it comes away, once (fx hollow_shed x%d)" % len(sheds))
        check(any(t in reveal for t in said), "and it speaks as what it is (%s)" % said[:2])
        check((mgr.index.get(mid) or {}).get("mask_i") == 0.0 and br is not None and br.interrupt == "shed",
              "the index knows the face is gone, and its mind is told (mask_i %s, %s)"
              % ((mgr.index.get(mid) or {}).get("mask_i"), br.interrupt if br is not None else None))
        W._tear(m, obs[0].id if obs else p.id, 1.0, s.clock.t)
        check(len([x for x in X.ws.out if x.get("t") == "fx" and x.get("kind") == "hollow_shed" and x.get("id") == mid]) == 1,
              "torn at again, nothing comes away twice")
    for o in obs:
        mgr.engaged.pop(o.id, None)
    put_away(mid, hive)
    ticks(20)


def sec_missing():
    s, H, W, mgr, p = X.s, X.H, X.W, X.s.npcs, X.s.player
    tid = s.meta["start_town"]
    hive = H.nearest_hive(p.pos[0], p.pos[2])
    vic = kid = None
    for nid, sm in mgr.index.items():
        if sm.get("town") == tid and sm.get("alive") and sm.get("sex") == "f" and 20 <= sm.get("age", 0) < 60 and not sm.get("ax"):
            kin = [k for k in W._kin_of(nid) if mgr.index[k].get("age", 0) >= 14]
            if kin:
                vic, kid = nid, kin[0]
                break
    if not check(vic is not None, "a woman of %s with family" % s.town_by_id[tid]["name"]):
        return
    X.vic, X.kid = vic, kid
    set_hour(11.0)
    ticks(20)
    if vic in mgr.active:
        mgr.release(vic)
    k0 = len(s.director.news)
    check(H.abduct_record(hive, vic, how="raid", by=None), "%s is taken far from anyone's eyes" % mgr.index[vic]["name"])
    ent = W._entry(tid, vic)
    check(ent is not None and not ent["seen"] and not ent["noticed"], "missing - but nobody knows it yet")
    set_hour(23.6)                                       # (missed at home by 22:00, give or take an hour and a half)
    ticks(60)
    check(ent["noticed"] and news_since(k0, "missing"), "that night her town notices: %s" % news_since(k0, "missing"))
    k = mgr.active.get(kid) or mgr.activate(kid, at=[p.pos[0] + 2.0, p.pos[1], p.pos[2] + 2.0])
    if not check(k is not None, "her kin %s in the world" % mgr.index[kid]["name"]):
        return
    k.sleeping = False
    ticks(60)
    mems = [mm for mm in k.mind.mem.items if mm.get("kind") == "missing" and mm.get("about") == vic]
    check(mems, "her family learns it: %s" % [mm.get("text") for mm in mems])
    check(vic in ((k.d.get("hw") or {}).get("kin") or {}) and k.mind.intents.of("hollow_search"), "grief, and the wish to search")
    check(k.mind.emotions.get("grief", 0.0) > 0.1 or k.mind.emotions.get("anxiety", 0.0) > 0.1, "afraid for her (%s)" %
          {e: round(v, 2) for e, v in k.mind.emotions.items() if e in ("grief", "anxiety", "fear", "sadness")})
    set_hour(10.0)
    ticks(30)
    c = dict(cands(k))
    check("hollow_search" in c, "by day they go looking for her (%s)" % c.get("hollow_search"))
    check("emote" in c, "... and weep (%s)" % c.get("emote"))
    from sentient.hollow import town_watch as TW
    it = max(k.mind.intents.of("hollow_search"), key=lambda x: x["w"])
    br = mgr.brains.get(k.id)
    if br is not None and br.switch(TW.HollowSearch(intent=it), mgr):
        calls = []
        ticks(400, lambda i: calls.append(k.speech) if k.speech and k.speech not in calls else None)
        name = mgr.index[vic]["first"]
        check(any(name in (x or "") for x in calls), "out searching, they call her name (%s)" % calls[:3])
    else:
        check(False, "the search starts")


def sec_back():
    s, H, W, mgr, p = X.s, X.H, X.W, X.s.npcs, X.s.player
    vic, kid = getattr(X, "vic", None), getattr(X, "kid", None)
    if vic is None:
        return
    tid = s.meta["start_town"]
    hive = H.hives[(mgr.index[vic].get("taken") or {}).get("hive") or H.nearest_hive(p.pos[0], p.pos[2])["id"]]
    k0 = len(s.director.news)
    H.devices.release_record(vic, "rescued")
    v = mgr.activate(vic, at=[p.pos[0] + 3.0, p.pos[1], p.pos[2] + 3.0])
    check(v is not None, "she is back in the world, in her town")
    H.escaped(vic, hive, why="rescued")
    k = mgr.active.get(kid)
    if k is not None:
        k.pos = [p.pos[0] + 4.0, p.pos[1], p.pos[2] + 2.0]
    ticks(60)
    ent = [m for m in W.towns[tid]["missing"] if m["id"] == vic]
    check(ent and ent[0].get("home"), "she came home: the family's reunion")
    check(news_since(k0, "came home"), "the news: %s" % news_since(k0, "came home"))
    rec = W.towns[tid]
    check(rec["level"] == "known" and hive["id"] in (rec.get("hives") or {}), "the town knows for certain - and where the hive is (%s)" %
          rec.get("hives"))
    g = (s.explorers.guilds or {}).get(tid)
    if g is not None:
        check("hive:" + hive["id"] in (g.get("known") or {}), "its explorers' guild knows the place")
    if k is not None:
        check(any(mm.get("kind") == "missing" and "came home" in mm.get("text", "") for mm in k.mind.mem.items),
              "her family remembers her coming home")


def sec_curfew():
    s, H, W, mgr, p = X.s, X.H, X.W, X.s.npcs, X.s.player
    tid = s.meta["start_town"]
    rec = W._t(tid)
    rec["alert"] = 0.85
    set_hour(22.0)
    ticks(40)
    check(rec["curfew"] and W.alert(tid) > 0.5, "high alert at night: the curfew (%.2f)" % W.alert(tid))
    wmn = None
    for o in mgr.active.values():
        if o.sex == "f" and o.age >= 18 and o.town == tid and not (o.d.get("species") or o.d.get("taken")) and (o.d.get("home") or {}).get("key"):
            o.sleeping = False
            spot = open_spot(p.pos, rmin=4)
            o.pos = list(spot)
            wmn = o
            break
    if check(wmn is not None, "a woman of the town out in the street at night"):
        c = dict(cands(wmn))
        check("hollow_curfew" in c, "she makes for home (%s)" % c.get("hollow_curfew"))
    gd = next((o for o in mgr.active.values() if o.town == tid and o.profession in ("guard", "soldier") and o.alive), None)
    if gd is not None:
        gd.sleeping = False
        c = dict(cands(gd))
        check("hollow_watch" in c, "a guard keeps watch on the town's edge (%s)" % c.get("hollow_watch"))
    set_hour(12.0)
    ticks(40)
    check(not rec["curfew"], "by day, no curfew")


def sec_persist():
    from sentient.hollow.town_watch import TownWatch
    W = X.W
    d = json.loads(json.dumps(W.to_json()))
    W2 = TownWatch(X.H)
    W2.from_json(d)
    check(json.dumps(W2.to_json(), sort_keys=True) == json.dumps(d, sort_keys=True), "the town watch is saved and loaded as it was")
    tid = X.s.meta["start_town"]
    check(W2.alert(tid) == W.alert(tid) and W2.rumour_level(tid) == W.rumour_level(tid), "alert and level survive (%.2f, %s)" %
          (W2.alert(tid), W2.rumour_level(tid)))


SECTIONS = [("one of them in the street", sec_true_form), ("a Mask by night", sec_mask), ("a woman missing", sec_missing),
            ("she comes home", sec_back), ("the curfew", sec_curfew), ("saved and loaded", sec_persist)]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seed = int(args[0]) if args else 777
    keep = "--keep" in sys.argv
    from sentient.app import App
    from sentient.core import errors
    from sentient.persist import writer
    errors.reset()
    data = tempfile.mkdtemp(prefix="hollow_watch_")
    t0 = time.time()
    app = None
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings["gameplay"]["autosave_minutes"] = 0
        ok, d = app.new_world({"name": "Watch", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        if not check(ok and not app.job.get("error"), "a world with hives (%s)" % (app.job.get("error") or "%.0f s" % (time.time() - t0))):
            return 1
        s = app.session
        s.stop()
        ws = FakeWS()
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
        check(X.H.hives and X.W is not None, "hives, and the town watch (%d hives)" % len(X.H.hives))
        ticks(100)
        for name, fn in SECTIONS:
            print("-- " + name, flush=True)
            try:
                fn()
            except Exception:
                traceback.print_exc()
                check(False, "%s: the checks ran to the end" % name)
        check(not errors.counts(), "no error in the game loop (%s)" % (errors.counts(),))
    finally:
        try:
            if app is not None:
                app.unload()
        except Exception:
            traceback.print_exc()
        writer.flush()
        if keep:
            print("     the world is kept in %s" % data)
        else:
            shutil.rmtree(data, ignore_errors=True)
    print("%s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    for f in FAILS:
        print("  FAILED: " + f)
    return 1 if FAILS else 0


if __name__ == "__main__":                 # (required: the world's process pools import this file again)
    import multiprocessing
    multiprocessing.freeze_support()
    sys.exit(main())
