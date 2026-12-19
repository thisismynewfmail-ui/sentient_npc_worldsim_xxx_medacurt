"""What people make of the Hollow (sentient/hollow/town_watch.py), on the server, no browser:

  * one of them in its true form in a town's street: the people who see it are terrified (they cry out, and those who
    hear the cry are afraid too), a guard goes for it, the town's alert rises and it knows (a rumour, or for certain);
  * a Mask among them by night: the people watching it grow suspicious of it, look by look; a guard's grapple tears the
    worn face through and it comes away (alien_mind.shed: once, its words, the index and its mind told);
  * a woman taken far from anyone's eyes: her town notices that night (the news), her family learns it when they are next
    about (a memory, grief, the wish to search) - by day they go out looking, calling her name, and they weep;
  * she comes home: a reunion, and the town knows for certain - and where the hive is (its explorers' guild too);
  * high alert at night: the curfew - women indoors, guards on the edge of town;
  * adults only, everywhere a hive touches (audit C1(a), (c), (d)): a guard of 17.9 who sees a woman held in a device
    takes no rescue intent (one of 18.0 does), an old rescue intent of a minor is dropped and her rescue never starts; a
    minor never goes for one of them (an adult guard does); a kin of 15 searches only clear of every hive's extent and
    reach plus 24 m - her intent (_tell's own pull-back too), every goal of her search, every step of it; npcs.teleport_near
    never sets one of 15 down in a hive (the gate spot instead; a grown one where asked); a follower of 15 stops short of
    the hive the player walks into and waits at its gate (never inside nor within its pad, the Follow action aiming at her
    hold, calm or afraid; a catch-up from far off brings her only to the gate), and follows again once the player comes out;
  * fast travel to a hive with followers of 15 and 17: the journey sets them down beside the player before its gate, and
    from the first tick of the world they are at its gate spot - never in the hive or its pad as the world runs (neither
    the Hollow's step nor the browsers ever see them there); the one of 30 stays beside the player;
  * calls for help from a hive's courtyard, its gate broken: a curious girl of 15 and a guard of 17 are offered
    Investigate but never go in (no walk of a minor's aims into a hive or its pad: ai/actions.py Action.go); the rule bars
    no one grown;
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
    minor_hive = travellers = None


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


def sec_minors():
    """Audit C1(a), (c), (d): adults only, everywhere a hive touches."""
    s, H, W, mgr, p = X.s, X.H, X.W, X.s.npcs, X.s.player
    from sentient.hollow import town_watch as TW, route as RT
    tid = s.meta["start_town"]
    hive = H.nearest_hive(p.pos[0], p.pos[2])
    set_hour(10.0)
    ticks(20)
    now = s.clock.t
    # people of the town in the world to act the parts (their ages set for the test)
    folk = [o for o in mgr.active.values() if o.alive and o.town == tid and not o.d.get("species") and not o.d.get("taken")
            and not o.d.get("party") and o.age >= 12 and not o.sleeping]
    if not check(len(folk) >= 4, "four people of %s in the world (%d)" % (s.town_by_id[tid]["name"], len(folk))):
        return
    g17, g18, kid, young = folk[:4]
    for o, age in ((g17, 17.9), (g18, 18.0), (kid, 15.0), (young, 15.0)):
        o.age = age
        (mgr.index.get(o.id) or {})["age"] = age
    for o in (g17, g18):
        o.d["profession"] = "guard"
        o.stats["courage"] = 0.9
        o.mind.emotions["fear"] = 0.0
        (o.d.get("hw") or {}).pop("fear", None)
    check(not TW._guard(g17) and TW._guard(g18), "a guard is grown: 17.9 is no guard of the watch, 18.0 is")
    # -- a woman held in a device, seen by both: the rescue intent only for the grown one -----------------------------
    dev = next((d for d in hive["devices"].values() if any(d["occ"]) and d["kind"] not in ("maw",)), None)
    if not check(dev is not None, "a woman held in one of %s's devices" % hive["id"]):
        return
    vid = next(o for o in dev["occ"] if o)
    load_around(s.world, dev["a"][0], dev["a"][2], 1)
    v = H.activate(vid)
    pc = {"id": vid, "held": dev["kind"], "held_by": None, "name": (mgr.index.get(vid) or {}).get("first") or "her",
          "pos": list(dev["a"])}
    for o in (g17, g18):
        o.mind.intents.items = [it for it in o.mind.intents.items if it.get("kind") != "hollow_rescue"]
        W._saw_held(o, pc, now)
    r17, r18 = g17.mind.intents.of("hollow_rescue"), g18.mind.intents.of("hollow_rescue")
    check(not r17 and r18, "audit C1(d): a guard of 17.9 who sees a woman held in a %s takes no rescue intent (%d); one of "
          "18.0 does (%d)" % (dev["kind"], len(r17), len(r18)))
    # an old rescue intent of a minor (an older save's): its candidate never offers the rescue, the intent goes, and the
    # rescue itself never starts for her
    it = g17.mind.intents.add("hollow_rescue", 0.9, now, target=vid, data={"kind": dev["kind"]})
    c17 = dict(cands(g17))
    check("hollow_free" not in c17 and it not in g17.mind.intents.items and not TW.HollowFree(target=vid).start(g17, mgr),
          "an old rescue intent of a minor: never offered, dropped, and HollowFree never starts for her (%s)" %
          sorted(c17)[:6])
    c18 = dict(cands(g18)) if v is not None and v.d.get("ahold") else {}
    check(v is not None and v.d.get("ahold") and "hollow_free" in c18, "the grown guard is offered the rescue (%s)" %
          c18.get("hollow_free"))
    # -- one of them in the street: a minor never goes for it; the grown guard does -------------------------------------
    aid = (H.units_of(hive, "sentinel") or H.units_of(hive, "reaper"))[0]
    a = H.activate(aid, open_spot(p.pos, rmin=8))
    if check(a is not None, "one of the Hollow in the street"):
        for o in (g17, g18):
            o.pos = [a.pos[0] + 3.0, a.pos[1], a.pos[2] + 1.0]
            o.mind.emotions["fear"] = 0.0
        W._go_fight(g17, aid)
        W._go_fight(g18, aid)
        f17 = (mgr.brains[g17.id].current.name if mgr.brains.get(g17.id) and mgr.brains[g17.id].current else None)
        f18 = (mgr.brains[g18.id].current.name if mgr.brains.get(g18.id) and mgr.brains[g18.id].current else None)
        check(f17 != "fight" and f18 == "fight", "a fight with one of them can lead into its hive: never for 17.9 (%s), the "
              "grown guard goes for it (%s)" % (f17, f18))
        put_away(aid, hive)
    # a pursuit (society.py's, after a report) never takes a minor after anyone into a hive: the chase ends at its pad
    from sentient.ai import actions as A
    gin = hive["a"].get("gate_in") or [hive["x"], hive["y"] + 1, hive["z"]]
    inside_pos = [gin[0] + 0.5, gin[1] + 0.01, gin[2] + 0.5]

    class _Ctx:
        def known_pos(self, n, tid, age):
            return inside_pos

        def entity_alive(self, tid):
            return True

        def follow_hold(self, n, pos):
            return mgr.follow_hold(n, pos)
    pit = g17.mind.intents.add("pursue", 0.9, now, target=aid, data={"crime": "hollow", "pos": inside_pos})
    act = A.Pursue(intent=pit)
    act.it, act.repath = pit, 0.0
    r_ = act.step(g17, _Ctx(), 0.05)
    check(r_ == "done" and pit not in g17.mind.intents.items and mgr.follow_hold(g18, inside_pos) is None,
          "a pursuit never takes one of 17.9 after anyone into a hive: it ends at the hive's pad, the intent dropped (%s); "
          "18.0 is not held back" % r_)
    if v is not None and vid in mgr.active:
        mgr.release(vid)
    ticks(10)
    # -- a kin of 15 searches only clear of every hive -------------------------------------------------------------------
    actors = {o.id for o in folk[:6]}
    vic = next((nid for nid, sm in mgr.index.items() if sm.get("town") == tid and sm.get("alive") and sm.get("sex") == "f"
                and 20 <= sm.get("age", 0) < 60 and not sm.get("ax") and nid not in actors and not sm.get("party")), None)
    if vic is not None and vic in mgr.active:
        mgr.release(vic)
    if check(vic is not None and vic not in mgr.active, "a woman of %s out of the world to go missing" % s.town_by_id[tid]["name"]):
        H.abduct_record(hive, vic, how="raid", by=None)
        m = W._entry(tid, vic)
        go = hive["a"].get("gate_out") or [hive["x"], hive["y"] + 1, hive["z"]]
        if m is not None:
            m["pos"] = [go[0] + 0.5, go[1], go[2] + 0.5]          # (she was last seen at the hive's very gate)
            m["kin_told"] = []
        adult_k = folk[4] if len(folk) > 4 else None
        if adult_k is not None:
            adult_k.age = 30.0
            (mgr.index.get(adult_k.id) or {})["age"] = 30.0
        sp = W._search_pos(tid, m) if m else None
        W._tell(kid, tid, vic, now)
        if adult_k is not None:
            W._tell(adult_k, tid, vic, now)
        ik = max(kid.mind.intents.of("hollow_search"), key=lambda x: x["w"], default=None)
        pk = ((ik or {}).get("data") or {}).get("pos")
        ia = max(adult_k.mind.intents.of("hollow_search"), key=lambda x: x["w"], default=None) if adult_k else None
        pa = ((ia or {}).get("data") or {}).get("pos")
        check(pk is not None and TW.minor_clear(H, pk) and (pa is None or pa == sp),
              "audit C1(a): the kin of 15 searches clear of every hive's extent and reach + %.0f m (%s: clear %s); a grown "
              "kin where she was last seen (%s: clear %s)" % (TW.MINOR_MARGIN, pk, TW.minor_clear(H, pk) if pk else None,
                                                              pa, TW.minor_clear(H, pa) if pa else None))
        # a place at the hive's very gate is drawn back toward her town until clear (minor_spot) - at the intent and at the
        # candidate for an intent that names such a place (an older one, a hive grown since)
        g_at = [go[0] + 0.5, go[1], go[2] + 0.5]
        sp_in = W.minor_spot(tid, g_at)
        check(not TW.minor_clear(H, g_at) and sp_in is not None and TW.minor_clear(H, sp_in) and
              math.dist((sp_in[0], sp_in[2]), (s.town_by_id[tid]["x"], s.town_by_id[tid]["z"])) <
              math.dist((g_at[0], g_at[2]), (s.town_by_id[tid]["x"], s.town_by_id[tid]["z"])),
              "a search at the hive's gate is drawn back toward her town until it is clear for one of 15 (%s)" % sp_in)
        if ik is not None:
            ik.setdefault("data", {})["pos"] = list(g_at)
            set_hour(10.0)
            c_k = dict(cands(kid))
            pk2 = (ik.get("data") or {}).get("pos")
            check("hollow_search" in c_k and pk2 is not None and TW.minor_clear(H, pk2),
                  "... and an intent of hers naming the gate is drawn back at the candidate (%s: clear %s)" %
                  (pk2, TW.minor_clear(H, pk2) if pk2 else None))
            ik["data"]["pos"] = list(pk)                # (her own search again, by her town, for the walk below)
        if ik is not None:
            br = mgr.brains.get(kid.id)
            cen = (ik.get("data") or {}).get("pos") or pk
            load_around(s.world, cen[0], cen[2], 2)
            kid.pos = [cen[0], cen[1], cen[2]] if math.dist((kid.pos[0], kid.pos[2]), (cen[0], cen[2])) > 40 else kid.pos
            act = TW.HollowSearch(intent=ik)
            started = br is not None and br.switch(act, mgr)
            goals, near_hive = [], []
            if started and act.goal is not None:
                goals.append(act.goal)

            def each(i):
                cur = mgr.brains[kid.id].current if mgr.brains.get(kid.id) else None
                if cur is act and act.goal is not None and (not goals or goals[-1] != act.goal):
                    goals.append(act.goal)
                if RT.minor_hive(H, kid.pos) is not None or not TW.minor_clear(H, kid.pos, margin=TW.MINOR_MARGIN - 16.0):
                    near_hive.append([round(c_, 1) for c_ in kid.pos])
            ticks(400, each)
            check(started and goals and all(TW.minor_clear(H, (g_[0] + 0.5, g_[1], g_[2] + 0.5)) for g_ in goals) and not near_hive,
                  "... out searching (started %s): every goal clear of the hives (%d goals), never a step toward one (%s)" %
                  (started, len(goals), near_hive[:2]))
        # _tell's own pull-back: here her town's edge is clear of the hive, so the place _search_pos gives never needs it -
        # made the hive's very gate for these two calls, the intent of the kin of 15 is drawn back toward her town, clear;
        # a grown kin's stays where she was last seen
        if m is not None:
            for o in (kid, adult_k):
                if o is not None:
                    o.mind.intents.items = [x_ for x_ in o.mind.intents.items if x_.get("kind") != "hollow_search"]
            m["kin_told"] = []
            W._search_pos = lambda tid_, m_: list(g_at)
            try:
                W._tell(kid, tid, vic, now)
                if adult_k is not None:
                    W._tell(adult_k, tid, vic, now)
            finally:
                del W._search_pos
            ik3 = max(kid.mind.intents.of("hollow_search"), key=lambda x: x["w"], default=None)
            pk3 = ((ik3 or {}).get("data") or {}).get("pos")
            ia3 = max(adult_k.mind.intents.of("hollow_search"), key=lambda x: x["w"], default=None) if adult_k else None
            pa3 = ((ia3 or {}).get("data") or {}).get("pos")
            check(pk3 is not None and TW.minor_clear(H, pk3) and (adult_k is None or pa3 == g_at),
                  "... and _tell itself draws a search place at the hive's gate back for one of 15 (%s: clear %s); a grown "
                  "kin keeps it (%s)" % (pk3, TW.minor_clear(H, pk3) if pk3 else None, pa3))
    # -- a follower of 15 stops short of the hive and waits at its gate -------------------------------------------------
    X.minor_hive = hive
    ad = folk[5] if len(folk) > 5 else None
    if ad is not None:
        ad.age = 30.0
        (mgr.index.get(ad.id) or {})["age"] = 30.0
    spot = RT.gate_spot(H, hive)
    load_around(s.world, hive["x"], hive["z"], 5)
    gi = hive["a"].get("gate_in")
    # npcs.teleport_near (a catch-up, a journey's end) never sets one under 18 down in a hive: asked for a courtyard cell
    # she is put at the gate spot; a grown one where asked
    gin_c = [gi[0] + 0.5, gi[1] + 0.01, gi[2] + 0.5]
    other = ad if ad is not None else g18
    keep = (list(young.pos), list(other.pos))
    mgr.teleport_near(young, gin_c)
    mgr.teleport_near(other, gin_c)
    yp, op = list(young.pos), list(other.pos)
    young.pos, other.pos = keep[0], keep[1]
    check(math.dist((yp[0], yp[2]), (spot[0], spot[2])) <= 3.0 and RT.minor_hive(H, yp) is None and
          math.dist((op[0], op[2]), (gin_c[0], gin_c[2])) <= 3.0 and bool(H.inside(hive, op, 0.0)),
          "npcs.teleport_near never sets one of 15 down in a hive: asked for the courtyard she is put at the gate spot "
          "(%.1f m from it, clear of the pad %s); a grown one where asked (%.1f m, inside %s)" % (
              math.dist((yp[0], yp[2]), (spot[0], spot[2])), RT.minor_hive(H, yp) is None,
              math.dist((op[0], op[2]), (gin_c[0], gin_c[2])), bool(H.inside(hive, op, 0.0))))
    p.party = [x for x in (p.party or []) if x != young.id] + [young.id]
    young.d["party"] = True
    young.d.pop("party_wait", None)
    young.sleeping = False
    (mgr.index.get(young.id) or {})["party"] = True
    ux, uz = spot[0] - (hive["x"] + 0.5), spot[2] - (hive["z"] + 0.5)
    un = math.hypot(ux, uz) or 1.0
    ux, uz = ux / un, uz / un
    young.pos = [spot[0] + ux * 6.0, spot[1], spot[2] + uz * 6.0]       # (just behind the player, outside the gate)
    p.pos = [gi[0] + 0.5, gi[1] + 0.01, gi[2] + 0.5]                  # (the player in the courtyard, inside the walls)
    went_in, in_pad, goal_in = [], [], []

    def watch(i):
        # inside the hive itself - its compound or a hall: what C1 forbids; and no walk of hers ever aims into it or its
        # pad (ai/actions.py Action.go), whatever her fright makes her do (the pad's edge on her own way out is counted)
        if any(not h_.get("dead") and H.inside(h_, young.pos, 0.0) for h_ in H.hives.values()):
            went_in.append([round(c_, 1) for c_ in young.pos])
        if RT.minor_hive(H, young.pos) is not None:
            in_pad.append([round(c_, 1) for c_ in young.pos])
        cur_ = mgr.brains[young.id].current if mgr.brains.get(young.id) else None
        g_ = getattr(cur_, "goal", None) if cur_ is not None else None
        if g_ is not None and RT.minor_hive(H, (g_[0] + 0.5, g_[1], g_[2] + 0.5)) is not None:
            goal_in.append((cur_.name, list(g_)))
    ticks(300, watch)
    br = mgr.brains.get(young.id)
    act_name = br.current.name if br is not None and br.current is not None else None
    hold = H.follow_hold(young, p.pos)
    check(not went_in and not goal_in and math.dist((young.pos[0], young.pos[2]), (spot[0], spot[2])) <= RT.WAIT_R and
          hold is not None,
          "audit C1(c): with the player in the courtyard the follower of 15 stops short and waits (%.1f m from the gate spot, "
          "held there: %s; doing: %s; never in the hive: %s; never a walk aimed into it or its pad: %s; the pad's edge on "
          "her own way: %d ticks)" % (
              math.dist((young.pos[0], young.pos[2]), (spot[0], spot[2])), hold is not None, act_name, went_in[:2],
              goal_in[:2], len(in_pad)))
    if ad is not None:
        check(H.follow_hold(ad, p.pos) is None, "a grown follower may follow in (follow_hold None)")
    # the Follow action itself heads for her hold, never for the player inside: from just before the gate (within the pad,
    # outside the walls) its walk aims at the gate spot
    from sentient.ai import actions as A
    go_ = hive["a"].get("gate_out") or [hive["x"], hive["y"] + 1, hive["z"]]
    keep_pos = list(young.pos)
    young.pos = [go_[0] + 0.5 + ux * 2.0, go_[1] + 0.02, go_[2] + 0.5 + uz * 2.0]
    fa = A.Follow(target=p.id)
    fa.start(young, mgr)
    fa.step(young, mgr, 0.05)
    fg = fa.goal
    if fa.mover is not None or fa.search is not None:
        fa.stop(young, mgr)
    young.pos = keep_pos
    check(fg is not None and math.dist((fg[0] + 0.5, fg[2] + 0.5), (spot[0], spot[2])) <= 2.0 and
          RT.minor_hive(H, (fg[0] + 0.5, fg[1], fg[2] + 0.5)) is None,
          "the Follow action of one of 15, the player in the courtyard: its walk aims at the gate spot (%s; %.1f m from it), "
          "never after him" % (fg, math.dist((fg[0] + 0.5, fg[2] + 0.5), (spot[0], spot[2])) if fg else -1.0))
    # calm (her fear held down), the brain's Follow runs while the player is inside: she keeps to her hold - clear of the
    # hive and its pad - every walk of hers aimed clear of it
    fol, bad_goal = [], []
    went_in.clear()
    in_pad.clear()
    goal_in.clear()
    young.d["follow_commit"] = s.clock.t + 60.0

    def calm(i):
        young.mind.emotions["fear"] = 0.0
        (young.d.get("hw") or {}).pop("fear", None)
        young.sleeping = False
        cur = mgr.brains[young.id].current if mgr.brains.get(young.id) else None
        if cur is not None and cur.name == "follow":
            fol.append(i)
        g_ = getattr(cur, "goal", None) if cur is not None else None
        if g_ is not None and RT.minor_hive(H, (g_[0] + 0.5, g_[1], g_[2] + 0.5)) is not None:
            bad_goal.append(list(g_))
        watch(i)
    ticks(300, calm)
    check(len(fol) >= 150 and not bad_goal and not went_in and not in_pad and
          math.dist((young.pos[0], young.pos[2]), (spot[0], spot[2])) <= RT.WAIT_R,
          "... calm, she follows (Follow on %d of 300 ticks) no farther than her hold: never a goal in the hive or its pad "
          "(%s), never in it (%s) nor within its pad (%s); %.1f m from the gate spot" % (
              len(fol), bad_goal[:2], went_in[:2], in_pad[:2], math.dist((young.pos[0], young.pos[2]), (spot[0], spot[2]))))
    # far off with the player inside: the catch-up brings her to the gate spot, never in
    young.pos = [spot[0] + 220.0, spot[1], spot[2] + 40.0]
    ticks(60, watch)
    check(not went_in and math.dist((young.pos[0], young.pos[2]), (spot[0], spot[2])) <= RT.WAIT_R / 2.0,
          "... far behind (224 m), she catches up out of sight to the gate spot only (%.1f m from it, never inside)" %
          math.dist((young.pos[0], young.pos[2]), (spot[0], spot[2])))
    # the player comes out: she follows again
    from sentient.ai import nav
    oc = nav.nearest_standable(s.world, int(spot[0] + ux * 24.0), int(spot[1]), int(spot[2] + uz * 24.0), 8)
    out = [oc[0] + 0.5, oc[1] + 0.01, oc[2] + 0.5] if oc else [spot[0] + ux * 24.0, spot[1], spot[2] + uz * 24.0]
    p.pos = list(out)
    set_hour(10.0)
    young.mind.emotions["fear"] = 0.0                      # (calm again, away from the walls)
    (young.d.get("hw") or {}).pop("fear", None)
    young.d["follow_commit"] = s.clock.t + 60.0
    young.sleeping = False
    free = H.follow_hold(young, p.pos) is None
    ticks(600)
    d_end = math.dist((young.pos[0], young.pos[2]), (p.pos[0], p.pos[2]))
    check(free and d_end < 8.0, "the player out of the hive's reach again: nothing holds her (%s) and she follows (%.1f m "
          "from the player)" % (free, d_end))
    p.party = [x for x in p.party if x != young.id]
    young.d["party"] = False


def sec_minor_travel():
    """Audit C1(c), fast travel: the player travels to a hive he has walked into, with followers of 15 and 17 and one of 30.
    The journey sets its companions down beside him, before the hive's very gate (sim/travel.py) - the young ones never
    stand in the hive or its pad while the world runs (npcs._minors_out, before anyone acts or anything is sent): they
    wait at its gate spot; the grown one stays beside him."""
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    from sentient.hollow import route as RT
    tid = s.meta["start_town"]
    t = s.town_by_id[tid]
    hive = X.minor_hive or H.nearest_hive(p.pos[0], p.pos[2])
    hive["visited"] = True
    # back in the start town, by day, people about
    p.pos = [t["x"] + 0.5, float(t.get("h", 64) or 64) + 1.01, t["z"] + 0.5]
    from sentient.ai import nav
    load_around(s.world, t["x"], t["z"], 3)
    c0 = nav.nearest_standable(s.world, int(t["x"]), int(t.get("h", 64) or 64) + 1, int(t["z"]), 8)
    if c0:
        p.pos = [c0[0] + 0.5, c0[1] + 0.01, c0[2] + 0.5]
    p.vel = [0.0, 0.0, 0.0]
    set_hour(9.0)
    ticks(200)
    folk = [o for o in mgr.active.values() if o.alive and o.town == tid and not o.d.get("species") and not o.d.get("taken")
            and not o.d.get("party") and o.age >= 12 and not o.sleeping and not o.d.get("collar") and not o.d.get("display")]
    if not check(len(folk) >= 3, "three people of %s in the world to travel with (%d)" % (t["name"], len(folk))):
        return
    y15, y17, a30 = folk[:3]
    for o, age in ((y15, 15.0), (y17, 17.0), (a30, 30.0)):
        o.age = age
        (mgr.index.get(o.id) or {})["age"] = age
        p.party = [x for x in (p.party or []) if x != o.id] + [o.id]
        o.d["party"] = True
        o.d.pop("party_wait", None)
        (mgr.index.get(o.id) or {})["party"] = True
        o.d["follow_commit"] = s.clock.t + 120.0
        o.pos = [p.pos[0] + 1.5, p.pos[1], p.pos[2] + 1.0]
        o.vel = [0.0, 0.0, 0.0]
    for c in list(s.creatures.items.values()):
        if c.alive and c.hostile:
            s.creatures.items.pop(c.id, None)
    plan = s.travel.plan("hive:" + hive["id"])
    s._handle(X.conn, {"t": "travel", "to": "hive:" + hive["id"]})
    if not check(s.travel.busy(), "the journey to %s sets off (%s)" % (hive["name"], plan.get("reason") or plan.get("label"))):
        return
    s.travel.finish_now()                    # (as a save on the road does: the journey worked through at once)
    check(not s.travel.busy(), "... and is made: the player before the gate (%s)" % [round(v, 1) for v in p.pos])
    arrive = list(p.pos)
    spot = RT.gate_spot(H, hive)
    for o in (y15, y17, a30):
        o.d["follow_commit"] = s.clock.t + 120.0          # (still with him after the road: the brain's Follow)
    first = {}
    # what the rest of the world sees in the first ticks after the arrival (before anyone could walk anywhere): the
    # Hollow's own step and the browsers
    seen = {"hollow": [], "sent": []}
    done_ticks = [0]

    def young_in(tag):
        if done_ticks[0] >= 3:
            return
        for o in (y15, y17):
            if o.id in mgr.active and RT.minor_hive(H, o.pos) is not None:
                seen[tag].append((round(o.age), [round(c_, 1) for c_ in o.pos]))
    real_step, real_send = H.step, s._send_entities

    def h_step(dt):
        young_in("hollow")
        return real_step(dt)

    def send():
        young_in("sent")
        return real_send()
    H.step, s._send_entities = h_step, send
    inside = {o.id: [] for o in (y15, y17)}
    margin = {o.id: [] for o in (y15, y17)}
    bad_goal = {o.id: [] for o in (y15, y17)}
    try:
        def each(i):
            done_ticks[0] = i + 1
            for o in (y15, y17):
                br_ = mgr.brains.get(o.id)
                cur_ = br_.current if br_ is not None else None
                g_ = getattr(cur_, "goal", None) if cur_ is not None else None
                if g_ is not None and RT.minor_hive(H, (g_[0] + 0.5, g_[1], g_[2] + 0.5)) is not None:
                    bad_goal[o.id].append((i, cur_.name, list(g_)))
                if H.inside(hive, o.pos, 0.0):
                    inside[o.id].append((i, [round(c_, 1) for c_ in o.pos], cur_.name if cur_ is not None else None))
                elif RT.minor_hive(H, o.pos) is not None:
                    margin[o.id].append((i, cur_.name if cur_ is not None else None))
            if i == 0:
                first.update(d15=math.dist((y15.pos[0], y15.pos[2]), (spot[0], spot[2])),
                             d17=math.dist((y17.pos[0], y17.pos[2]), (spot[0], spot[2])),
                             da=math.dist((a30.pos[0], a30.pos[2]), (arrive[0], arrive[2])),
                             held=H.follow_hold(y15, p.pos) is not None and H.follow_hold(y17, p.pos) is not None)
        ticks(200, each)
    finally:
        del H.step
        del s._send_entities
    check(not seen["hollow"] and not seen["sent"] and first.get("d15", 99.0) <= 4.0 and first.get("d17", 99.0) <= 4.0 and
          first.get("held"),
          "audit C1(c): fast travel to %s with followers of 15 and 17 - set down beside the player, before the gate, they are "
          "at its gate spot from the first tick of the world (%.1f m, %.1f m from it), held there while the player is before "
          "the gate (%s): neither the Hollow's step nor the browsers ever see them in the hive or its pad (%s, %s)" % (
              hive["name"], first.get("d15", -1.0), first.get("d17", -1.0), first.get("held"), seen["hollow"][:2],
              seen["sent"][:2]))
    check(not inside[y15.id] and not inside[y17.id] and not bad_goal[y15.id] and not bad_goal[y17.id],
          "... and for 200 ticks never in the hive (15: %s; 17: %s), never a walk of theirs aimed into it or its pad (%s, %s) "
          "(through the pad's edge on their own way: %d, %d ticks %s)" % (
              inside[y15.id][:2], inside[y17.id][:2], bad_goal[y15.id][:2], bad_goal[y17.id][:2], len(margin[y15.id]),
              len(margin[y17.id]), (margin[y15.id] + margin[y17.id])[:2]))
    check(a30.id in mgr.active and first.get("da", 99.0) <= 6.0,
          "... the follower of 30 set down beside the player (%.1f m) - the rule moves no one grown" % first.get("da", -1.0))
    X.travellers = (y15, y17, a30)


def sec_minor_noise():
    """Audit C1(a) (decisions: no one under 18 is ever routed into a hive - curious townsfolk too): a call for help from a
    hive's courtyard, the gate broken as a player's pickaxe leaves it.  A curious girl of 15 and a guard of 17 standing at
    the gate spot never go in - the generic brain offers them Investigate, and no walk of theirs aims into the hive or its
    pad (ai/actions.py Action.go) - while the rule bars no one grown."""
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    from sentient.hollow import route as RT
    from sentient.ai import nav, actions as A
    from sentient.world import blocks as B
    hive = X.minor_hive or H.nearest_hive(p.pos[0], p.pos[2])
    trav = getattr(X, "travellers", None)
    if not check(trav is not None and all(o.id in mgr.active for o in trav), "the three travellers still in the world"):
        return
    kid, g17, adult = trav
    p.party = [x for x in (p.party or []) if x not in (kid.id, g17.id, adult.id)]
    for o in trav:
        o.d["party"] = False
        (mgr.index.get(o.id) or {})["party"] = False
    w = s.world
    spot = RT.gate_spot(H, hive)
    go_ = hive["a"].get("gate_out")
    gi = hive["a"].get("gate_in")
    load_around(w, hive["x"], hive["z"], 5)
    p.pos = [spot[0] + 3.0, spot[1], spot[2]]
    doors = []
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            for dy in (0, 1):
                cell = (int(go_[0]) + dx, int(go_[1]) + dy, int(go_[2]) + dz)
                b_ = w.get(*cell) or 0
                if "door" in B.block_name(b_):
                    doors.append((cell, b_, w.get_meta(*cell), w.get_tile(*cell)))
    for (cell, b_, m_, t_) in doors:
        w.set(cell[0], cell[1], cell[2], 0, 0, ("player", p.id))
    check(doors and all(not w.get(*c_[0]) for c_ in doors), "the gate's doors broken (%d blocks)" % len(doors))
    set_hour(10.0)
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
    ncell = nav.nearest_standable(w, int(noise_at[0]), int(noise_at[1]), int(noise_at[2]), 3)
    # the rule itself: a walk to the courtyard refused for both minors, never for the grown one
    starts = {}
    for o in (kid, g17, adult):
        act = A.Investigate(pos=noise_at)
        starts[o.id] = bool(act.start(o, mgr))
        act.stop(o, mgr)
    check(ncell is not None and bool(H.inside(hive, (ncell[0] + 0.5, ncell[1], ncell[2] + 0.5), 0.0)) and
          not starts[kid.id] and not starts[g17.id] and starts[adult.id] and mgr.minor_refused(kid, ncell) and
          mgr.minor_refused(g17, ncell) and not mgr.minor_refused(adult, ncell),
          "a noise from the courtyard (inside %s): the walk there refused for 15 and 17 (Investigate starts: %s, %s), the "
          "grown one may go (%s)" % (ncell is not None and bool(H.inside(hive, (ncell[0] + 0.5, ncell[1], ncell[2] + 0.5), 0.0)),
                                    starts[kid.id], starts[g17.id], starts[adult.id]))
    went = {kid.id: [], g17.id: [], adult.id: []}
    offered, bad_goal = {}, {kid.id: [], g17.id: []}

    def each(i):
        if i % 40 == 0:
            mgr.hear_noise(noise_at, 1.0, "help", "test")
        for o in (kid, g17, adult):
            o.mind.emotions["fear"] = 0.0                   # (unafraid and curious, as the scenario wants them)
            (o.d.get("hw") or {}).pop("fear", None)
            o.sleeping = False
            if H.inside(hive, o.pos, 0.0):
                went[o.id].append(i)
            br = mgr.brains.get(o.id)
            cur = br.current if br else None
            if o is not adult and cur is not None:
                g_ = getattr(cur, "goal", None)
                if g_ is not None and RT.minor_hive(H, (g_[0] + 0.5, g_[1], g_[2] + 0.5)) is not None:
                    bad_goal[o.id].append((cur.name, list(g_)))
            if o is not adult and i % 20 == 0 and br is not None:
                for c_ in br.candidates(mgr):
                    if c_[1] is A.Investigate:
                        offered[o.id] = offered.get(o.id, 0) + 1
    ticks(500, each)
    check(offered.get(kid.id, 0) > 0 and offered.get(g17.id, 0) > 0 and not went[kid.id] and not went[g17.id] and
          not bad_goal[kid.id] and not bad_goal[g17.id],
          "audit C1(a): calls for help from the courtyard, the gate broken - the curious girl of 15 and the guard of 17 are "
          "offered Investigate (%d, %d times) but never go in (inside on %d, %d ticks; goals in the hive or its pad: %s, %s); "
          "the grown one on %d" % (offered.get(kid.id, 0), offered.get(g17.id, 0), len(went[kid.id]), len(went[g17.id]),
                                   bad_goal[kid.id][:1], bad_goal[g17.id][:1], len(went[adult.id])))
    for (cell, b_, m_, t_) in doors:                         # (the gate mended again)
        w.set(cell[0], cell[1], cell[2], b_, m_, ("npc", "test"), tile=t_)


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
            ("she comes home", sec_back), ("the curfew", sec_curfew), ("adults only, everywhere a hive touches", sec_minors),
            ("fast travel to a hive: young followers wait at its gate", sec_minor_travel),
            ("a call for help from a hive: no minor goes in", sec_minor_noise), ("saved and loaded", sec_persist)]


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
