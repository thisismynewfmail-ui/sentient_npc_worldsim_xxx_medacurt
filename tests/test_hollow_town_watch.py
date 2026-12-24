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
  * fast travel to a hive with followers of 15 and 17 (and a party member of 15 out of the world): the journey itself sets
    them down clear of the hive and its pad, at its gate spot (read before any tick: sim/travel.py's own placing), the one
    out of the world turns up there too, and as the world runs they are never in the hive or its pad (neither the Hollow's
    step nor the browsers ever see them there); the one of 30 stays beside the player;
  * calls for help from a hive's courtyard, its gate broken: a curious girl of 15 and a guard of 17 are offered
    Investigate but never go in (no walk of a minor's aims into a hive or its pad: ai/actions.py Action.go); the rule bars
    no one grown;
  * the backstop alone (npcs._minors_out): a follower of 15 and a townsgirl of 15 who follows no one, set down in a hive's
    courtyard, are at its gate spot after one tick; one of 30 is left where he was put;
  * a hive founded round people: a wanderer of 15 where its compound rises, one of 15 in its pad, a follower of 17.99 -
    at its gate spot at the end of the very tick it grows (the browsers never see them in it), never in it after; one of
    30 left where he stood; a girl of 15 out of the world (of any town) whose last place is in its courtyard comes into
    the world at its gate spot (NPCManager.activate);
  * no one born in a hive or its pad (decisions): a woman whose pregnancy is due has no birth while she stands in a hive's
    courtyard, nor in its pad outside the walls - a birth queued for her there waits too, her pregnancy back on her -;
    once she walks clear the child comes, beside her, clear of every hive and pad in that very tick (never seen in one by
    the browsers); npcs._birth itself never sets a child at a mother's place in a hive or its pad (where activate put her
    instead);
  * one pregnancy, one child, and none while the Hollow has her: her town's background job sent before she was taken and back
    after it brings no child, her pregnancy still hers, one child once she is free and clear; one child too when she had it
    in the world, or waited in a pad and left the world with it, written to disk meanwhile or not;
  * the town watch is saved and loaded;
  * an old save with a townsgirl and a follower of 15 in a hive's courtyard: after the reload both come into the world at
    its gate spot and are never in it; one of 30 (a man) comes back where he was saved; no error in the game loop.

The parts: whoever is given a pregnancy is a woman of 18 to 45 by the world's own data (never by an age a section set:
may_carry), whoever plays someone grown is grown (cast), and a section that sets ages puts everyone's own back at its end
(own_ages; checked at the end for the whole world).

    python tests/test_hollow_town_watch.py [seed] [--keep]

The world data goes in a fresh temporary folder (TMPDIR decides where).
"""
import functools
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
    ages = None             # (while a section runs: whose age it has set, and the age it found - own_ages, set_age)
    ages0 = {}              # (everyone's own age in the world's data, before any section)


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


def ground_spot(x, z, r=8, y_ref=None):
    """A place to stand on the open ground about (x, z) - nothing overhead, a way to walk off (nav.nearest_ground; level
    with y_ref first, when given), its chunks loaded first - as [x, y, z], or None."""
    from sentient.ai import nav
    w = X.s.world
    load_around(w, x, z, 1)
    c = nav.nearest_ground(w, x, z, y_ref=y_ref, radius=r)
    if c is None:
        return None
    sf = nav.surface(w, *c)
    return [c[0] + 0.5, (sf if sf is not None else c[1]) + 0.01, c[2] + 0.5]


def own_ages(fn):
    """A section that sets ages for its parts (set_age): everyone has their own age back when it ends, however it ends."""
    @functools.wraps(fn)
    def run(*a, **k):
        X.ages = {}
        try:
            return fn(*a, **k)
        finally:
            was, X.ages = X.ages, None
            mgr = X.s.npcs                              # (the session of now: a section may have reloaded the world)
            # (their towns' background jobs that are out bring back the ages they were sent with: those first)
            for f in [mgr.bg_futures.get((mgr.index.get(nid) or {}).get("town")) for nid in was]:
                if f is not None:
                    f.result(timeout=60)
            mgr.bg_collect()
            for nid, age in was.items():
                n, sm = mgr.active.get(nid), mgr.index.get(nid)
                if sm is not None:
                    sm["age"] = age
                if n is not None:
                    n.age = n.d["age"] = age
                else:
                    rec = mgr.load_record(nid)
                    if rec is not None and rec.get("age") != age:
                        rec["age"] = age
                        mgr._write(rec)
    return run


def note_age(nid, age):
    if X.ages is None:
        raise AssertionError("an age set outside a section that puts it back (own_ages)")
    X.ages.setdefault(nid, float(age))


def set_age(o, age):
    if X.s.npcs.active.get(o.id) is not o:
        raise AssertionError("%s is not in the world as this object any more: her age would be set on nobody" % o.id)
    note_age(o.id, o.age)
    o.age = o.d["age"] = age
    (X.s.npcs.index.get(o.id) or {})["age"] = age


def grown(o):
    """Grown by their own data - never by an age a section gave them."""
    return o.age >= 18.0 and X.ages0.get(o.id, o.age) >= 18.0 and o.id not in (X.ages or {})


def cast(pool, parts):
    """People of the pool for the parts, in their order: "g" someone grown by their own data, "y" anyone (their age set
    down for the part).  The grown are chosen first; None where there is nobody left.  People only: an android has no age,
    and does not go to see what a noise was."""
    left, out = [o for o in pool if not o.d.get("android")], [None] * len(parts)
    for kind in "gy":
        for i, k in enumerate(parts):
            if k == kind:
                out[i] = next((o for o in left if kind == "y" or grown(o)), None)
                left = [o for o in left if o is not out[i]]
    return out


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
    mgr.index[mid]["mask_i"] = 0.35                          # (the index's own note of it goes before the record: alien_mind)
    spot = open_spot(p.pos, rmin=3)
    m = H.activate(mid, spot)
    if not check(m is not None and (m.d.get("hollow") or {}).get("form") == "mask", "a Mask walks in among them at night"):
        return
    # (people: an android looks at a face and sees a face)
    obs = [o for o in mgr.active.values() if not o.d.get("species") and not o.d.get("android") and o.alive and
           not o.d.get("taken") and o.age >= 12][:4]
    if not check(obs, "people about to watch it"):
        return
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


@own_ages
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
    folk = [o for o in mgr.active.values() if o.alive and o.town == tid and not o.d.get("species") and not o.d.get("android") and not o.d.get("taken")
            and not o.d.get("party") and o.age >= 12 and not o.sleeping]
    if not check(len(folk) >= 4, "four people of %s in the world (%d)" % (s.town_by_id[tid]["name"], len(folk))):
        return
    g17, g18, kid, young, adult_k, ad = cast(folk, "ygyygg")
    if not check(None not in (g17, g18, kid, young), "... one of them grown by the world's own data"):
        return
    for o, age in ((g17, 17.9), (g18, 18.0), (kid, 15.0), (young, 15.0)):
        set_age(o, age)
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
    actors = {o.id for o in (g17, g18, kid, young, adult_k, ad) if o is not None}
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

    acts = {}

    def calm(i):
        young.mind.emotions["fear"] = 0.0
        (young.d.get("hw") or {}).pop("fear", None)
        young.sleeping = False
        young.body.cold_stress = 0.0                    # (a winter's day: no going off to warm herself either)
        young.body.temp = max(young.body.temp, 36.8)
        cur = mgr.brains[young.id].current if mgr.brains.get(young.id) else None
        acts[getattr(cur, "name", None)] = acts.get(getattr(cur, "name", None), 0) + 1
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
    # far off with the player inside: the catch-up brings her to the gate spot, never in - set down far behind on a place
    # to stand on the open ground (never a raw point in the land: shut in a block's width of it, she would believe herself
    # trapped and call for help instead of following - the situation module's enclosure look)
    far = None
    for (fx, fz) in ((220.0, 40.0), (220.0, -40.0), (-220.0, 40.0), (40.0, 220.0), (-40.0, -220.0)):
        q = ground_spot(spot[0] + fx, spot[2] + fz)
        if q is not None and RT.minor_hive(H, q) is None:
            far = q
            break
    if not check(far is not None, "a place to stand on the open ground some 224 m behind the gate spot (%s)" % far):
        return
    young.pos = list(far)
    young.vel = [0.0, 0.0, 0.0]
    d_far = math.dist((far[0], far[2]), (spot[0], spot[2]))
    ticks(60, watch)
    check(not went_in and math.dist((young.pos[0], young.pos[2]), (spot[0], spot[2])) <= RT.WAIT_R / 2.0,
          "... far behind (%.0f m, on the ground at %s), she catches up out of sight to the gate spot only (%.1f m from it, "
          "never inside)" % (d_far, [round(c_, 1) for c_ in far], math.dist((young.pos[0], young.pos[2]), (spot[0], spot[2]))))
    # the player comes out - onto the open ground some 24 m beyond the gate spot, a place she can walk up to from where
    # she waits (nothing overhead, a way off it, and a way there the game's own path search finds - the land out here
    # has ledges a walker cannot get down, short of which she would stand however much she followed): she follows again
    from sentient.ai import nav
    out = None
    for (da, dr) in ((0.0, 24.0), (0.35, 24.0), (-0.35, 24.0), (0.0, 20.0), (0.7, 22.0), (-0.7, 22.0), (0.0, 28.0)):
        ca, sa = math.cos(da), math.sin(da)
        vx, vz = ux * ca - uz * sa, ux * sa + uz * ca
        q = ground_spot(spot[0] + vx * dr, spot[2] + vz * dr, y_ref=spot[1])
        if q is None or RT.minor_hive(H, q) is not None:
            continue
        ps = nav.PathSearch(s.world, (int(math.floor(spot[0])), int(math.floor(spot[1] + 0.05)), int(math.floor(spot[2]))),
                            (int(math.floor(q[0])), int(math.floor(q[1] + 0.05)), int(math.floor(q[2]))), max_nodes=4000,
                            near=2.0)
        n_ps = 0
        while not ps.done and n_ps < 20:
            ps.step(400)
            n_ps += 1
        if ps.result and len(ps.result) <= 2.0 * math.dist((spot[0], spot[2]), (q[0], q[2])) + 6:
            out = q
            break
    if out is None:
        oc = nav.nearest_standable(s.world, int(spot[0] + ux * 24.0), int(spot[1]), int(spot[2] + uz * 24.0), 8)
        out = [oc[0] + 0.5, oc[1] + 0.01, oc[2] + 0.5] if oc else [spot[0] + ux * 24.0, spot[1], spot[2] + uz * 24.0]
    p.pos = list(out)
    set_hour(10.0)
    free = H.follow_hold(young, p.pos) is None
    # held as steady as the calm phase above (her fear down on every tick, her commitment to follow kept) - and her belief
    # that she is shut in cleared on every tick too (the land round the player's spot out here is a hollow the enclosure
    # look counts as a small room with gaps: that is the situation module's, not the minors' rule), and a fright at the
    # Hollow's own about its gate cut short (below): what is checked is that nothing holds her back any more and that she
    # comes after the player, not what a fright near the walls, a hollow in the land or the load on the machine makes of
    # one fixed instant
    fol.clear()
    went_in.clear()
    acts.clear()
    young.d["follow_commit"] = s.clock.t + 120.0

    def unshut():
        young.situ = None                                   # (the situation module's per-person state: a fresh look)
        young.d.pop("captive", None)                        # (the belief she carries: shut in, by whom, how long)
        mgr.captives.discard(young.id)
    unshut()
    frights = []

    def no_fright(i):
        # the Hollow's own stand about its gate, a dozen metres from where she waited: the town watch's sight of one of
        # them (and the dread of them she carries) raises her fear within the tick, before her brain picks - shelter,
        # then Flee, which is never dropped half-way and runs toward her home if that lies away from them.  Her fear held
        # down after each tick cannot stop that: the fright is cut short, and not taken up again for a while (the brain's
        # own cooldown)
        br_ = mgr.brains.get(young.id)
        cur_ = br_.current if br_ is not None else None
        if cur_ is not None and cur_.name in ("flee", "shelter"):
            frights.append((i, cur_.name))
            br_.finish(mgr, interrupted=True)
            br_.cooldown["flee"] = br_.cooldown["shelter"] = s.clock.t + 20.0
    d_end, n_t, near_run = 99.0, 0, 0
    for i in range(1200):
        X.s._tick(0.05)
        calm(i)
        unshut()
        no_fright(i)
        n_t = i + 1
        d_end = math.dist((young.pos[0], young.pos[2]), (p.pos[0], p.pos[2]))
        near_run = near_run + 1 if d_end < 8.0 else 0
        if near_run >= 40:                                  # (with him for two seconds on end: she follows)
            break
    br = mgr.brains.get(young.id)
    act_name = br.current.name if br is not None and br.current is not None else None
    check(free and d_end < 8.0 and fol and not went_in,
          "the player out of the hive's reach again (at %s): nothing holds her (%s) and she follows (%.1f m from the player "
          "after %d ticks; Follow on %d of them; doing: %s at %s; her actions: %s; frights cut short: %d %s; never in the "
          "hive: %s)" % (
              [round(c_, 1) for c_ in p.pos], free, d_end, n_t, len(fol), act_name, [round(c_, 1) for c_ in young.pos],
              sorted(acts.items(), key=lambda kv: -kv[1])[:4], len(frights), frights[:3], went_in[:2]))
    p.party = [x for x in p.party if x != young.id]
    young.d["party"] = False


@own_ages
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
    folk = [o for o in mgr.active.values() if o.alive and o.town == tid and not o.d.get("species") and not o.d.get("android") and not o.d.get("taken")
            and not o.d.get("party") and o.age >= 12 and not o.sleeping and not o.d.get("collar") and not o.d.get("display")]
    if not check(len(folk) >= 4, "four people of %s in the world to travel with (%d)" % (t["name"], len(folk))):
        return
    y15, y17, a30, gone = cast(folk, "yygy")
    if not check(None not in (y15, y17, a30, gone), "... one of them grown by the world's own data"):
        return
    for o, age in ((y15, 15.0), (y17, 17.0), (a30, 30.0), (gone, 15.0)):
        set_age(o, age)
        p.party = [x for x in (p.party or []) if x != o.id] + [o.id]
        o.d["party"] = True
        o.d.pop("party_wait", None)
        (mgr.index.get(o.id) or {})["party"] = True
        o.d["follow_commit"] = s.clock.t + 120.0
        stand_at(o, [p.pos[0] + 1.5, p.pos[1], p.pos[2] + 1.0])
    mgr.release(gone.id)                     # (a party member of 15 out of the world: she travels in the background)
    for c in list(s.creatures.items.values()):
        if c.alive and c.hostile:
            s.creatures.items.pop(c.id, None)
    comp = s.travel.companions()
    plan = s.travel.plan("hive:" + hive["id"])
    s._handle(X.conn, {"t": "travel", "to": "hive:" + hive["id"]})
    if not check(s.travel.busy(), "the journey to %s sets off (%s)" % (hive["name"], plan.get("reason") or plan.get("label"))):
        return
    s.travel.finish_now()                    # (as a save on the road does: the journey worked through at once)
    check(not s.travel.busy(), "... and is made: the player before the gate (%s)" % [round(v, 1) for v in p.pos])
    arrive = list(p.pos)
    spot = RT.gate_spot(H, hive)
    # the journey's own placing (sim/travel.py _place_companions), proved alone: read before any tick of the world - so
    # before npcs._minors_out could ever move anyone - the companions of 15 and 17 are set down clear of the hive and its
    # pad (at its gate spot), the one of 30 beside the player, and the party member of 15 out of the world turns up
    # (her record's place, where she comes into the world) clear of it too
    at0 = {o.id: list(o.pos) for o in (y15, y17, a30)}
    gpos = (mgr.index.get(gone.id) or {}).get("pos")

    def _d(a, b):
        return math.dist((a[0], a[2]), (b[0], b[2]))
    check(gone.id in comp.get("gone", ()) and all(RT.minor_hive(H, at0[o.id]) is None and _d(at0[o.id], spot) <= 4.0
                                                 for o in (y15, y17)) and
          _d(at0[a30.id], arrive) <= 6.0 and gpos is not None and RT.minor_hive(H, gpos) is None and _d(gpos, spot) <= 4.0,
          "audit C1(c), the journey's own placing before any tick: the companions of 15 and 17 set down clear of the hive "
          "and its pad (%.1f m, %.1f m from its gate spot; in it or its pad: %s, %s), the one of 30 beside the player (%.1f m); "
          "the party member of 15 out of the world (%s) turns up clear of it (%s; %.1f m from the gate spot)" % (
              _d(at0[y15.id], spot), _d(at0[y17.id], spot), RT.minor_hive(H, at0[y15.id]) is not None,
              RT.minor_hive(H, at0[y17.id]) is not None, _d(at0[a30.id], arrive), gone.id in comp.get("gone", ()), gpos,
              _d(gpos, spot) if gpos else -1.0))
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
    gone_in, gone_at = [], []
    try:
        def each(i):
            done_ticks[0] = i + 1
            gn = mgr.active.get(gone.id)
            if gn is not None:
                if not gone_at:
                    gone_at.append((i, [round(c_, 1) for c_ in gn.pos]))
                if RT.minor_hive(H, gn.pos) is not None and H.inside(hive, gn.pos, 0.0):
                    gone_in.append((i, [round(c_, 1) for c_ in gn.pos]))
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
    check(not gone_in, "... and the party member of 15 who was out of the world, brought into it (%s), never in the hive (%s)"
          % (gone_at[:1] or "not yet", gone_in[:2]))
    p.party = [x for x in (p.party or []) if x != gone.id]
    (mgr.index.get(gone.id) or {})["party"] = False
    if gone.id in mgr.active:
        mgr.active[gone.id].d["party"] = False
    X.travellers = (y15, y17, a30)


@own_ages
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
    # (as they are in the world now: whoever left it and came back since is another object)
    trav = [mgr.active.get(o.id) for o in getattr(X, "travellers", None) or ()]
    if not check(len(trav) == 3 and None not in trav, "the three travellers still in the world"):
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
        set_age(o, age)
        if prof:
            o.d["profession"] = prof
        o.tags["curious"] = 0.95
        o.stats["courage"] = 0.95
        o.mind.emotions["fear"] = 0.0
        c = nav.nearest_standable(w, int(math.floor(spot[0])), int(math.floor(spot[1])), int(math.floor(spot[2])), 4)
        stand_at(o, [c[0] + 0.5, c[1] + 0.02, c[2] + 0.5] if c else list(spot))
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


def court_cells(hive, n, inside=None):
    """n standable places in the hive's courtyard near its gate (inside it: H.inside, or the `inside` test given), apart."""
    from sentient.ai import nav
    w = X.s.world
    ins = inside or (lambda q: bool(X.H.inside(hive, q, 0.0)))
    gi = hive["a"].get("gate_in") or [hive["x"], hive["y"] + 1, hive["z"]]
    out, used = [], set()
    for r in range(2, 12):
        for k in range(16):
            a = k * math.pi / 8
            c = nav.nearest_standable(w, int(gi[0] + math.cos(a) * r), int(gi[1]), int(gi[2] + math.sin(a) * r), 2)
            if not c or (c[0], c[2]) in used:
                continue
            q = [c[0] + 0.5, c[1] + 0.02, c[2] + 0.5]
            if ins(q) and all(math.dist((q[0], q[2]), (o[0], o[2])) >= 1.5 for o in out):
                out.append(q)
                used.add((c[0], c[2]))
                if len(out) >= n:
                    return out
    return out


def young_folk(n, exclude=()):
    """n people in the world to act the parts (no one of the Hollow, held, in the party, on a chain or in a field - nor
    anyone an expedition has, out or still mustering: its people follow its leader, are caught up to him out of sight and
    come back into the world beside him - sim/explorers.py, ai/journey.py.  An expedition takes only the free of 16 to 68
    (explorers._free): an actor set to 15, or taken into the party, is never taken after)."""
    mgr = X.s.npcs
    ex = getattr(X.s, "explorers", None)

    def theirs(o):
        sm = mgr.index.get(o.id) or {}
        if o.d.get("exp") or sm.get("exp"):
            return True
        try:
            return ex is not None and ex.expedition_of(o.id) is not None
        except Exception:
            return False
    return [o for o in mgr.active.values() if o.alive and not o.d.get("species") and not o.d.get("android") and
            not o.d.get("taken") and not o.d.get("party") and not o.d.get("collar") and not o.d.get("display") and not o.d.get("ahold") and
            not (mgr.index.get(o.id) or {}).get("ax") and not theirs(o) and o.age >= 12 and o.id not in exclude][:n]


def actors_for(parts, most=600):
    """cast(young_folk, parts), the world ticked on a little (at most `most` ticks) while someone is missing."""
    folk, k = cast(young_folk(400), parts), 0
    while None in folk and k < most:
        ticks(20)
        k += 20
        folk = cast(young_folk(400), parts)
    return folk


def to_start_town():
    """The player back in the start town by day (its people come into the world about him)."""
    from sentient.ai import nav
    s, p = X.s, X.s.player
    t0 = s.town_by_id[s.meta["start_town"]]
    p.pos = [t0["x"] + 0.5, float(t0.get("h", 64) or 64) + 1.01, t0["z"] + 0.5]
    load_around(s.world, t0["x"], t0["z"], 3)
    c0 = nav.nearest_standable(s.world, int(t0["x"]), int(t0.get("h", 64) or 64) + 1, int(t0["z"]), 8)
    if c0:
        p.pos = [c0[0] + 0.5, c0[1] + 0.01, c0[2] + 0.5]
    p.vel = [0.0, 0.0, 0.0]
    set_hour(10.0)


def actors_and_man(n, most=600):
    """n people to act the parts and a man besides them (a grown control the Hollow never takes: target_ok), the world
    ticked on a little (at most `most` ticks) while fewer are about: (folk, man or None)."""
    k = 0
    while True:
        pool = young_folk(400)
        man = next((o for o in pool if o.sex == "m" and grown(o)), None)
        folk = [o for o in pool if o is not man][:n]
        if (man is not None and len(folk) >= n) or k >= most:
            return folk, man
        ticks(20)
        k += 20


def away_one(tid=None, exclude=(), test=None):
    """Someone out of the world (alive, nobody's - not the Hollow's, not in the party, not held in a field or on a chain -,
    not travelling, not in a capsule, not away on an expedition): of the town tid, or (tid None) of any town, the towns
    farthest from the player first - where no activation pass reaches her, whatever her background life makes of her
    record meanwhile.  test(nid, index entry): only one it holds for.  None if there is nobody."""
    s, mgr = X.s, X.s.npcs
    px, pz = s.player.pos[0], s.player.pos[2]
    towns = [t for t in s.towns if not t.get("destroyed") and (tid is None or t["id"] == tid)]
    towns.sort(key=lambda t: -math.hypot(t["x"] - px, t["z"] - pz))
    for t in towns:
        for nid in list(mgr.by_town.get(t["id"], [])):
            sm = mgr.index.get(nid)
            if sm is None or nid in mgr.active or nid in exclude or not sm.get("alive") or sm.get("ax"):
                continue
            if sm.get("party") or sm.get("exp") or sm.get("state") in ("capsule", "dead") or sm.get("travel"):
                continue
            if sm.get("pinned") or sm.get("resume") or sm.get("display") or sm.get("species") or sm.get("andr"):
                continue
            if (sm.get("loc") or {}).get("kind") == "travel" or mgr.load_record(nid) is None:
                continue
            if test is not None and not test(nid, sm):
                continue
            return nid
    return None


def stand_at(o, q):
    """Someone set down at q, standing: whatever they were doing is ended first - an action's own stop may put them back
    where it began (a seat's stand spot, a bed: ai/actions.py), which after the move would undo it; NPCManager._minors_out
    ends it first for the same reason - and only then the place."""
    mgr = X.s.npcs
    br = mgr.brains.get(o.id)
    if br is not None and br.current is not None:
        br.finish(mgr, interrupted=True)
    o.sleeping = False
    o.sitting = None
    o.pos = list(q)
    o.vel = [0.0, 0.0, 0.0]


def join_party(o, on=True):
    p, mgr = X.s.player, X.s.npcs
    p.party = [x for x in (p.party or []) if x != o.id] + ([o.id] if on else [])
    o.d["party"] = bool(on)
    o.d.pop("party_wait", None)
    (mgr.index.get(o.id) or {})["party"] = bool(on)


@own_ages
def sec_minor_out():
    """Audit C1, npcs._minors_out alone (no journey, no walk): one of 15 set down in a hive's courtyard - a follower of the
    player's and a townsgirl who follows no one - stands at its gate spot after one tick of the world, and is never in the
    hive after; one of 30 put beside them is left where he was put."""
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    from sentient.hollow import route as RT
    from sentient.ai import nav
    hive = X.minor_hive or H.nearest_hive(p.pos[0], p.pos[2])
    folk = cast(young_folk(400), "yyg")              # (the travellers, as a rule)
    if None in folk:                                 # (else people of the start town by day, set down here as they are)
        to_start_town()
        folk = actors_for("yyg")
    load_around(s.world, hive["x"], hive["z"], 4)
    spot = RT.gate_spot(H, hive)
    cells = court_cells(hive, 3)
    if not check(None not in folk and len(cells) >= 3, "three people, one of them grown, and three places in %s's "
                 "courtyard (%s, %d)" % (hive["name"], [getattr(o, "id", None) for o in folk], len(cells))):
        return
    f15, k15, a30 = folk
    for o, age in ((f15, 15.0), (k15, 15.0), (a30, 30.0)):
        set_age(o, age)
    join_party(f15)
    ux, uz = spot[0] - (hive["x"] + 0.5), spot[2] - (hive["z"] + 0.5)
    un = math.hypot(ux, uz) or 1.0
    oc = nav.nearest_standable(s.world, int(spot[0] + ux / un * 4.0), int(spot[1]), int(spot[2] + uz / un * 4.0), 6)
    p.pos = [oc[0] + 0.5, oc[1] + 0.01, oc[2] + 0.5] if oc else [spot[0], spot[1], spot[2]]   # (outside, before the gate)
    for o, q in zip((f15, k15, a30), cells):
        stand_at(o, q)
    was = {o.id: (list(o.pos), bool(H.inside(hive, o.pos, 0.0))) for o in (f15, k15, a30)}
    ticks(1)
    after = {o.id: list(o.pos) for o in (f15, k15, a30)}

    def _d(a, b):
        return math.dist((a[0], a[2]), (b[0], b[2]))
    check(all(was[o.id][1] for o in (f15, k15, a30)) and
          all(RT.minor_hive(H, after[o.id]) is None and _d(after[o.id], spot) <= 4.0 for o in (f15, k15)) and
          _d(after[a30.id], was[a30.id][0]) <= 1.5 and bool(H.inside(hive, after[a30.id], 0.0)),
          "audit C1, the backstop alone: set down in %s's courtyard (inside: %s), the follower of 15 and the townsgirl of 15 "
          "who follows no one stand at its gate spot after one tick (%.1f m, %.1f m from it; clear of the hive and its pad: "
          "%s, %s); the one of 30 is left where he was put (%.1f m; inside %s)" % (
              hive["name"], [was[o.id][1] for o in (f15, k15, a30)], _d(after[f15.id], spot), _d(after[k15.id], spot),
              RT.minor_hive(H, after[f15.id]) is None, RT.minor_hive(H, after[k15.id]) is None,
              _d(after[a30.id], was[a30.id][0]), bool(H.inside(hive, after[a30.id], 0.0))))
    went = {f15.id: [], k15.id: []}

    def each(i):
        for o in (f15, k15):
            if o.id in mgr.active and H.inside(hive, o.pos, 0.0):
                went[o.id].append((i, [round(c_, 1) for c_ in o.pos]))
    ticks(100, each)
    check(not went[f15.id] and not went[k15.id], "... and never in the hive in the next 100 ticks (%s, %s)" % (
        went[f15.id][:2], went[k15.id][:2]))
    join_party(f15, False)


@own_ages
def sec_minor_founded():
    """Audit C1, a hive founded round people (F6 "Hive here", which keeps no distance from a town; a rolled or a ship's
    founding grows through the same job): a wanderer of 15 standing where its compound rises, one of 15 in its pad outside
    its walls, a follower of 17.99, and one of 30.  The young are at its gate spot at the end of the very
    tick the hive grows in (HollowManager.step -> npcs._minors_out, a hive new to it counting its pad as set down): the
    browsers never see them in it, nor in its pad; the grown one is left where he stood.  Then a girl of 15 out of the world
    whose last place lies in the new courtyard is brought into the world at its gate spot (NPCManager.activate), before any
    tick of the world could move her."""
    import random
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    from sentient.hollow import route as RT
    from sentient.hollow.found import FoundJob
    from sentient.ai import nav
    tid = s.meta["start_town"]
    t0 = s.town_by_id[tid]
    # back in the start town by day, people about (the actors come from there)
    p.pos = [t0["x"] + 0.5, float(t0.get("h", 64) or 64) + 1.01, t0["z"] + 0.5]
    load_around(s.world, t0["x"], t0["z"], 3)
    c0 = nav.nearest_standable(s.world, int(t0["x"]), int(t0.get("h", 64) or 64) + 1, int(t0["z"]), 8)
    if c0:
        p.pos = [c0[0] + 0.5, c0[1] + 0.01, c0[2] + 0.5]
    set_hour(10.0)
    ticks(200)
    # F6 "Hive here" beside the town (the admin's founding keeps no distance from a town): ground tried ring by ring until
    # a small hive will grow there - each job held at its site with its plan built (the plan is built once, then kept)
    job, tried = None, []
    tr0 = float(t0.get("r", 40))
    for dist in (tr0 * 1.65 + 58, tr0 * 1.65 + 78, tr0 * 1.65 + 103, tr0 * 1.65 + 133, tr0 * 1.65 + 168):
        for k in range(12):
            a = k * math.tau / 12
            at = (t0["x"] + math.cos(a) * dist, t0["z"] + math.sin(a) * dist)
            jb = FoundJob(H, t0, random.Random(5), "harvest", "small", at, "admin", 2)
            jb.sync = True
            jb._record = lambda: False              # (held at its site, its plan built: the people are put there first)
            for _ in range(100000):
                if jb.done or jb.phase == "record":
                    break
                jb.step(1e9)
            del jb._record
            if not jb.done and jb.phase == "record":
                job = jb
                break
            tried.append((round(at[0]), round(at[1]), jb.refused))
        if job is not None:
            break
    if not check(job is not None and job.site is not None,
                 "a new hive sited beside %s by F6 \"Hive here\", not grown yet (%s; %d tried first: %s)" % (
                     t0["name"], job.site if job else None, len(tried), tried[:4])):
        return
    st = job.site
    proto = {"id": "proto", "x": int(st["x"]), "y": int(st["y"]), "z": int(st["z"]), "rot": int(st["rot"]), "gen": 2}
    g = RT.HiveGraph(proto, job.plan)               # (where its walls and pad will be, before it grows)
    load_around(s.world, st["x"], st["z"], 4)

    def find(test, around, r0=0, r1=14):
        for r in range(r0, r1):
            for k in range(16):
                a = k * math.pi / 8
                c = nav.nearest_standable(s.world, int(around[0] + math.cos(a) * r), int(around[1]), int(around[2] + math.sin(a) * r), 3)
                if c:
                    q = [c[0] + 0.5, c[1] + 0.02, c[2] + 0.5]
                    if test(q):
                        return q
        return None
    mid, near_gate = g.world((30, 1, 30)), g.world((29, 1, 6))
    q_in = find(lambda q: g.inside(q, 0.0), mid)
    q_in2 = find(lambda q: g.inside(q, 0.0) and q_in is not None and math.dist((q[0], q[2]), (q_in[0], q_in[2])) >= 2.0,
                 near_gate)                          # (the follower: within the party's reach of the player outside)
    q_in3 = find(lambda q: g.inside(q, 0.0) and all(o is not None and math.dist((q[0], q[2]), (o[0], o[2])) >= 2.0
                                                    for o in (q_in, q_in2)), mid)
    q_pad = None
    for lc in ((-4, 1, 30), (64, 1, 30), (30, 1, 64), (-4, 1, 12), (64, 1, 48)):
        q_pad = find(lambda q: not g.inside(q, 0.0) and g.inside(q, RT.MINOR_PAD - 2.0), g.world(lc), 0, 4)
        if q_pad is not None:
            break
    folk = actors_for("yyyg")
    # the girl out of the world: from any town's records, the farthest town first (the start town's people may all be in
    # the world by now - the player stands in it)
    oow = away_one(exclude={o.id for o in folk if o is not None})
    if not check(None not in folk and oow is not None and None not in (q_in, q_in2, q_in3, q_pad),
                 "four people in the world and one out of it, three places where its compound will rise and one in its pad "
                 "outside the walls (%s, %s; %s %s %s %s)" % ([getattr(o, "id", None) for o in folk], oow, q_in, q_in2, q_in3, q_pad)):
        return
    w15, p15, f1799, a30 = folk
    for o, age in ((w15, 15.0), (p15, 15.0), (f1799, 17.99), (a30, 30.0)):
        set_age(o, age)
    join_party(f1799)
    smo = mgr.index.get(oow)                         # (out of the world, far off: her age and her place are set below,
    #                                                   just before she is brought in - her town's background life may
    #                                                   write her record meanwhile)
    young = (w15, p15, f1799)
    put = {w15.id: q_in, p15.id: q_pad, f1799.id: q_in2, a30.id: q_in3}
    for o in (w15, p15, f1799, a30):
        stand_at(o, put[o.id])
    oc = find(lambda q: not g.inside(q, RT.MINOR_PAD + 6.0), g.world((29, 1, -16)), 0, 30)
    p.pos = [oc[0], oc[1] - 0.01, oc[2]] if oc else list(g.world((29, 1, -24)))     # (outside, before where its gate rises)
    ticks(2)                                         # (they stand there before it grows: no one set down, no hive new)
    stood = {o.id: [round(c_, 1) for c_ in o.pos] for o in (w15, p15, f1799, a30)}
    pre = {o.id: (g.inside(o.pos, 0.0), g.inside(o.pos, RT.MINOR_PAD)) for o in (w15, p15, f1799, a30)}
    seen, watching = [], [True]
    real_send = s._send_entities

    def send():
        for o in young:
            if watching[0] and o.id in mgr.active and RT.minor_hive(H, o.pos) is not None:
                seen.append((round(o.age, 2), [round(c_, 1) for c_ in o.pos]))
        return real_send()
    s._send_entities = send
    went, bad_goal = {o.id: [] for o in young}, {o.id: [] for o in young}
    try:
        n0 = len(H.hives)
        H.jobs.append(job)                           # (the game's own founding goes on in the manager's step)
        k = 0
        while len(H.hives) == n0 and not job.done and k < 40:
            ticks(1)
            k += 1
        hv = job.hive
        grew = hv is not None and H.hives.get(hv["id"]) is hv
        end = {o.id: list(o.pos) for o in (w15, p15, f1799, a30)}     # (at the end of the tick it grew in)
        ticks(1)                                     # (and the tick after: the browsers' next send, if that one had none)
        watching[0] = False
        spot = RT.gate_spot(H, hv) if grew else None

        def each(i):
            for o in young:
                if o.id not in mgr.active:
                    continue
                if H.inside(hv, o.pos, 0.0):
                    went[o.id].append((i, [round(c_, 1) for c_ in o.pos]))
                br_ = mgr.brains.get(o.id)
                cur_ = br_.current if br_ is not None else None
                g_ = getattr(cur_, "goal", None) if cur_ is not None else None
                if g_ is not None and RT.minor_hive(H, (g_[0] + 0.5, g_[1], g_[2] + 0.5)) is not None:
                    bad_goal[o.id].append((i, cur_.name, list(g_)))
        if grew:
            ticks(200, each)
    finally:
        del s._send_entities
    if not check(grew, "the hive grows (%s, %s)" % ((hv or {}).get("id"), job.refused)):
        return

    def _d(a, b):
        return math.dist((a[0], a[2]), (b[0], b[2]))
    check(all(pre[o.id][0] for o in (w15, f1799, a30)) and pre[p15.id] == (False, True) and
          all(RT.minor_hive(H, end[o.id]) is None and _d(end[o.id], spot) <= 4.0 for o in young) and
          bool(H.inside(hv, end[a30.id], 0.0)) and _d(end[a30.id], stood[a30.id]) <= 1.5 and not seen,
          "audit C1: %s (%s) grows round them - at the end of that very tick the wanderer of 15 who stood where its compound "
          "rose, the one of 15 in its pad outside the walls and the follower of 17.99 stand at its gate spot (%.1f, %.1f, "
          "%.1f m from it; clear of the hive and its pad: %s; at %s); the browsers never see them in it or its pad (%s); "
          "the one of 30 is left where he stood (%.1f m; inside %s)" % (
              hv["id"], hv["name"], _d(end[w15.id], spot), _d(end[p15.id], spot), _d(end[f1799.id], spot),
              [RT.minor_hive(H, end[o.id]) is None for o in young], [[round(c_, 1) for c_ in end[o.id]] for o in young],
              seen[:2], _d(end[a30.id], stood[a30.id]), bool(H.inside(hv, end[a30.id], 0.0))))
    check(not any(went.values()) and not any(bad_goal.values()),
          "... and in the next 200 ticks never in the hive (%s), never a walk of theirs aimed into it or its pad (%s)" % (
              [went[o.id][:1] for o in young], [bad_goal[o.id][:1] for o in young]))
    # a girl of 15 out of the world whose last place lies in its courtyard (a hive grown round her while she was away, an
    # old save): brought into the world where the NPC manager's own activation would - at the gate spot, not inside
    court = court_cells(hv, 1)
    on = None
    if court:
        smo = mgr.index.get(oow) or smo
        note_age(oow, smo["age"])
        smo["age"] = 15.0
        smo["pos"], smo["pos_valid"] = list(court[0]), True
        on = mgr.activate(oow)
    check(court and on is not None and on.age < 18.0 and RT.minor_hive(H, on.pos) is None and _d(on.pos, spot) <= 4.0,
          "a girl of 15 out of the world (%s of %s) whose last place is in %s's courtyard (%s) comes into the world at its "
          "gate spot (NPCManager.activate, before any tick: %s, %.1f m from it, clear %s; her age %s)" % (
              oow, (smo or {}).get("town"), hv["name"], court[0] if court else None,
              [round(c_, 1) for c_ in on.pos] if on is not None else None, _d(on.pos, spot) if on is not None else -1.0,
              on is not None and RT.minor_hive(H, on.pos) is None, round(on.age, 2) if on is not None else None))
    join_party(f1799, False)
    X.founded = hv


def may_carry(nid, sm):
    """May a section give this one a pregnancy?  Only a woman of 18 to 45 by the world's own data - her age as she has it
    and as the world had it before any section, no section's - who carries none of her own."""
    age = float(sm.get("age") or 0.0)
    return (sm.get("sex") == "f" and 18.0 <= age <= 45.0 and 18.0 <= X.ages0.get(nid, age) <= 45.0 and
            nid not in (X.ages or {}) and not sm.get("preg"))


def grown_woman(at, exclude=(), most=600):
    """A woman who may_carry in the world, awake: one about (the world ticked on a little for one), else one out of the
    world brought in at `at`; or None."""
    mgr = X.s.npcs
    k = 0
    while k <= most:
        for o in young_folk(400, exclude):
            if not o.sleeping and not o.body.pregnant and 18.0 <= o.age <= 45.0 and \
                    may_carry(o.id, mgr.index.get(o.id) or {}):
                return o
        if k == 0:
            nid = away_one(exclude=exclude, test=may_carry)
            o = mgr.activate(nid, at=list(at)) if nid is not None else None
            if o is not None and not o.body.pregnant:
                return o
        ticks(20)
        k += 20
    return None


def look_ahead(o, t, n=200):
    """Ticks (of 0.05 s) from the clock at t until the NPC manager's next five-second look at o's body
    (npcs._update_npc: a due pregnancy is looked at then; everyone at a moment of their own, npcs._moment), or None."""
    for k in range(1, n + 1):
        t2 = t + (o.moment or 0.0) + 0.05 * k
        if int(t2) % 5 == 0 and int(t2 - 0.05) % 5 != 0:
            return k
    return None


def looked(o, t):
    """Was there a five-second look at o's body in the tick that left the clock at t?"""
    t += o.moment or 0.0
    return int(t) % 5 == 0 and int(t - 0.05) % 5 != 0


def sec_birth_clear():
    """Decisions (no pregnancy and no birth anywhere in the Hollow; the post-check's N3): a woman whose pregnancy is due,
    standing in a hive's courtyard, then in its pad outside the walls, has no birth there - a birth queued for her while
    she stands in the courtyard (as a journey's end before a hive's gate or her background life would queue one) waits as
    well, her pregnancy back on her (npcs._birth_held), and the five-second look leaves it on her (npcs.birth_waits, never
    even queued); once she walks clear the child comes, and in that very tick stands beside her, clear of every hive and
    pad (the browsers never see a newborn in one).  And npcs._birth itself, called for a mother standing in the courtyard,
    never sets the child at her place there: the child stays where NPCManager.activate put her."""
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    from sentient.hollow import route as RT
    from sentient.ai import nav, actions as A
    hive = X.minor_hive or H.nearest_hive(p.pos[0], p.pos[2])
    load_around(s.world, hive["x"], hive["z"], 4)
    set_hour(10.0)

    def find(test, around, r0=0, r1=10):
        for r in range(r0, r1):
            for k in range(16):
                a = k * math.pi / 8
                c = nav.nearest_standable(s.world, int(math.floor(around[0] + math.cos(a) * r)), int(math.floor(around[1])),
                                          int(math.floor(around[2] + math.sin(a) * r)), 2)
                if c:
                    q = [c[0] + 0.5, c[1] + 0.02, c[2] + 0.5]
                    if test(q):
                        return q
        return None
    court = court_cells(hive, 1)

    def gspot(x, z, r=2):
        c = nav.nearest_ground(s.world, x, z, radius=r)
        if c is None:
            return None
        sf = nav.surface(s.world, *c)
        return [c[0] + 0.5, (sf if sf is not None else c[1]) + 0.01, c[2] + 0.5]

    def pad_walk():
        """A place in the hive's pad on the open ground outside its walls (never the gate's sunken approach) and one
        clear of it beyond, a short walk apart on the open land - the game's own path search finds the way: (pad, out)."""
        cx, cz = hive["x"] + 0.5, hive["z"] + 0.5
        for k in range(16):
            a = k * math.pi / 8 + 0.2
            dx, dz = math.cos(a), math.sin(a)
            r_out = None
            for r in range(6, 160):
                x, z = cx + dx * r, cz + dz * r
                top = s.world.surface_y(int(math.floor(x)), int(math.floor(z)))
                if top is None:
                    break
                if not H.inside(hive, [x, top + 1.0, z], 0.0):
                    r_out = r
                    break
            if r_out is None:
                continue
            qp = gspot(cx + dx * (r_out + 3), cz + dz * (r_out + 3))
            if qp is None or H.inside(hive, qp, 0.0) or not H.inside(hive, qp, RT.MINOR_PAD - 2.0):
                continue
            qo = None
            for r2 in range(r_out + 9, r_out + 22):
                q2 = gspot(cx + dx * r2, cz + dz * r2)
                if q2 is not None and RT.minor_hive(H, q2) is None and not H.inside(hive, q2, RT.MINOR_PAD + 2.0):
                    qo = q2
                    break
            if qo is None:
                continue
            ps = nav.PathSearch(s.world, (int(qp[0]), int(math.floor(qp[1] + 0.05)), int(qp[2])),
                                (int(qo[0]), int(math.floor(qo[1] + 0.05)), int(qo[2])), max_nodes=3000, near=1.2)
            n_ps = 0
            while not ps.done and n_ps < 20:
                ps.step(400)
                n_ps += 1
            if ps.result and len(ps.result) <= 2.0 * math.dist((qp[0], qp[2]), (qo[0], qo[2])) + 4:
                return qp, qo
        return None, None
    q_pad, q_out = pad_walk()
    q_pl = None
    if q_pad is not None:                               # (the player beyond her way out, out of it)
        wx, wz = q_out[0] - q_pad[0], q_out[2] - q_pad[2]
        wn = math.hypot(wx, wz) or 1.0
        q_pl = find(lambda q: RT.minor_hive(H, q) is None and math.dist((q[0], q[2]), (q_out[0], q_out[2])) >= 5.0,
                    [q_out[0] + wx / wn * 8.0, q_out[1], q_out[2] + wz / wn * 8.0])
    mom = grown_woman(q_out) if q_out is not None else None
    if not check(court and None not in (q_pad, q_out, q_pl) and mom is not None,
                 "a grown woman (by the world's own data) in the world and places by %s: in its courtyard, in its pad on the open ground outside the walls, "
                 "clear of it beyond, a short walk away (%s; %s %s %s)" % (hive["name"], getattr(mom, "id", None), court[:1],
                                                                           q_pad, q_out)):
        return
    p_was = list(p.pos)
    p.pos = [q_pl[0], q_pl[1] - 0.01, q_pl[2]]                   # (the player outside, beyond her way out)
    br = mgr.brains.get(mom.id)
    if br is not None and br.current is not None:
        br.finish(mgr, interrupted=True)
    mom.sleeping = False
    mom.sitting = None
    mom.pos, mom.vel = list(q_out), [0.0, 0.0, 0.0]
    # where the child will come into the world (NPCManager.activate: her home - its chunks loaded, so that she does)
    hk = (mom.d.get("home") or {}).get("key") if isinstance(mom.d.get("home"), dict) else mom.d.get("home")
    e_ = s.townreg.by_key.get(hk) if hk else None
    t_ = s.town_by_id.get(mom.town) or {}
    home = [(e_["x0"] + e_["x1"]) / 2.0, e_["y"], (e_["z0"] + e_["z1"]) / 2.0] if e_ else [t_.get("x", q_out[0]), 64,
                                                                                         t_.get("z", q_out[2])]
    load_around(s.world, home[0], home[2], 1)
    births, qlog, seen = [], [], []
    real_birth, real_send, q0 = mgr._birth, s._send_entities, mgr.birth_q

    class _Q(list):                                     # (the birth queue, every entry it is given noted)
        def append(self, ev):
            qlog.append((X.s.tick_n, ev.get("mother")))
            list.append(self, ev)

    def birth(ev):
        m_ = mgr.active.get(ev.get("mother"))
        before = set(mgr.index)
        at = list(m_.pos) if m_ is not None else None
        r_ = real_birth(ev)
        births.append({"tick": X.s.tick_n, "mother": ev.get("mother"), "at": at,
                       "new": [nid for nid in mgr.index if nid not in before]})
        return r_

    def send():
        for b_ in births:
            for nid in b_["new"]:
                c_ = mgr.active.get(nid)
                if c_ is not None and RT.minor_hive(H, c_.pos) is not None:
                    seen.append((X.s.tick_n, nid, [round(v, 1) for v in c_.pos]))
        return real_send()
    mgr._birth, s._send_entities, mgr.birth_q = birth, send, _Q(q0)
    free = []                                           # (ticks on which anyone took her, held her, carried her off)

    def stand(q):
        mom.pos, mom.vel = list(q), [0.0, 0.0, 0.0]
        mom.sleeping = False
        mom.sitting = None

    def free_check():
        if not mom.alive or mom.d.get("ahold") or mom.d.get("taken") or mom.d.get("beam") or mom.d.get("tether") or \
                mom.id not in mgr.active:
            free.append(X.s.tick_n)

    def born(lst):                                      # (her births, of those noted)
        return [b_ for b_ in lst if b_["mother"] == mom.id]

    def queued(lst):                                    # (her entries of the birth queue, of those noted)
        return [x_ for x_ in lst if x_[1] == mom.id]
    try:
        # wait (outside, nothing due) until the next five-second look is a few ticks off - after the tick that queues her
        # birth, before she has stood there long: her time in the courtyard short, as a woman walking in there is the
        # hive's to take (target_ok; never one with child - that is another package's rule)
        n_w = 0
        while not (3 <= (look_ahead(mom, s.clock.t) or 99) <= 6) and n_w < 220:
            ticks(1)
            n_w += 1
        # (1) in the courtyard, a birth queued for her (a journey's end before a hive's gate, her background life's): it
        # waits - her pregnancy goes back on her, due - and the five-second look leaves it on her
        k0 = len(births)
        stand(court[0])
        in_court = bool(H.inside(hive, mom.pos, 0.0))
        t_q = s.clock.t
        mgr.birth_q.append({"mother": mom.id, "father": None, "t": t_q})      # (as sim/travel.py's arrival queues one)
        q_mark = len(qlog)
        stand(court[0])
        ticks(1)
        back = dict(mom.body.pregnant or {})
        held1 = not born(births[k0:]) and bool(back) and float(back.get("due", 1e18)) <= s.clock.t
        saw, n_c, inside_all = False, 0, True
        while n_c < 12:
            stand(court[0])
            ticks(1)
            free_check()
            n_c += 1
            inside_all = inside_all and bool(H.inside(hive, mom.pos, 0.0))
            if looked(mom, s.clock.t):
                saw = True
                ticks(1)
                free_check()
                break
        check(in_court and inside_all and held1 and saw and not born(births[k0:]) and not queued(qlog[q_mark:]) and
              bool(mom.body.pregnant) and not free,
              "decisions: a birth queued for a woman standing in %s's courtyard (inside %s) waits - no birth, her pregnancy "
              "back on her, due (%s) - and the five-second look while she stands there (%s) leaves it on her, never even "
              "queued (queued again: %s; births: %s; free all along: %s)" % (
                  hive["name"], in_court and inside_all, back.get("due") is not None, saw, queued(qlog[q_mark:])[:2],
                  len(born(births[k0:])), not free))
        # (2) in its pad, outside the walls: no birth either, the look leaving it on her
        k1, q1 = len(births), len(qlog)
        saw2, n_p, pad_all = False, 0, True
        while n_p < 130:
            stand(q_pad)
            ticks(1)
            free_check()
            n_p += 1
            pad_all = pad_all and RT.minor_hive(H, mom.pos) is hive and not H.inside(hive, mom.pos, 0.0)
            if looked(mom, s.clock.t):
                saw2 = True
                ticks(1)
                break
        check(pad_all and saw2 and not born(births[k1:]) and not queued(qlog[q1:]) and bool(mom.body.pregnant) and not free,
              "... nor in its pad outside the walls (at %s, on the open ground; in the pad all along %s; a look there %s; "
              "queued: %s; births: %d)" % ([round(v, 1) for v in q_pad], pad_all, saw2, queued(qlog[q1:])[:2],
                                           len(born(births[k1:]))))
        # ... nor asked for again at every tick, when whoever holds her keeps her clock itself and queues her birth whenever
        # it is due: once more, then once in a game hour
        n_ask = 0
        for _ in range(60):
            stand(q_pad)
            bp_ = mom.body.pregnant
            if bp_ and s.clock.t >= float(bp_["due"]):
                mom.body.pregnant = None
                mgr.birth_q.append({"mother": mom.id, "father": None, "t": float(bp_["due"])})
                n_ask += 1
            ticks(1)
            free_check()
        put_off = float((mom.body.pregnant or {}).get("due", 0.0)) - s.clock.t
        check(1 <= n_ask <= 2 and 0.0 < put_off <= 50.0 and not born(births[k1:]) and not free,
              "... nor is it asked for again at every tick by one who keeps her clock itself (%d times in 60 ticks; the next in "
              "%.0f s)" % (n_ask, put_off))
        if mom.body.pregnant:
            mom.body.pregnant["due"] = s.clock.t - 1.0      # (due now, for her walk)
        # (3) she walks clear (her own walk, from the pad out onto the open land): the child comes at the first look after,
        # and in that very tick stands beside her, clear of every hive and pad - her home may be a day's walk off, its land
        # not even in the world
        k2 = len(births)
        got, n_e, path, acts = None, 0, [], {}
        while n_e < 700 and got is None:
            # (held steady on her way, as the other sections hold their walkers: her fright at the hive's walls and a
            # belief that she is shut in by its gate cleared, so that her walk is her own GoTo - what is checked here is
            # where the child comes, not what a fright makes of her)
            mom.mind.emotions["fear"] = 0.0
            (mom.d.get("hw") or {}).pop("fear", None)
            mom.situ = None
            mom.d.pop("captive", None)
            mgr.captives.discard(mom.id)
            mom.body.cold_stress = 0.0                  # (a winter's day: no stop to warm herself on the way)
            mom.body.temp = max(mom.body.temp, 36.8)
            cur = mgr.brains[mom.id].current if mgr.brains.get(mom.id) else None
            acts[getattr(cur, "name", None)] = acts.get(getattr(cur, "name", None), 0) + 1
            if (n_e % 10 == 0 and (cur is None or cur.name != "goto") and RT.minor_hive(H, mom.pos) is not None) or n_e == 0:
                br_ = mgr.brains.get(mom.id)
                if br_ is not None:
                    br_.switch(A.GoTo(pos=[int(q_out[0]), int(q_out[1]), int(q_out[2])], label="on her way"), mgr)
            ticks(1)
            free_check()
            n_e += 1
            path.append(RT.minor_hive(H, mom.pos) is None)
            for b_ in born(births[k2:]):
                got = b_
        kid = mgr.active.get(got["new"][0]) if got and got["new"] else None
        n_clear = 0
        for c_ in reversed(path):
            if not c_:
                break
            n_clear += 1
        check(got is not None and got["at"] is not None and RT.minor_hive(H, got["at"]) is None and kid is not None and
              RT.minor_hive(H, kid.pos) is None and math.dist((kid.pos[0], kid.pos[2]), (mom.pos[0], mom.pos[2])) <= 1.5 and
              not seen and not free,
              "... once she walks clear the child comes (after %d ticks, %d of them clear; she clear then: %s) and in that very "
              "tick stands beside her (%.1f m), clear of every hive and pad (%s); the browsers never see a newborn in one (%s; "
              "her actions on the way: %s; she at %s)"
              % (n_e, n_clear, got is not None and got["at"] is not None and RT.minor_hive(H, got["at"]) is None,
                 math.dist((kid.pos[0], kid.pos[2]), (mom.pos[0], mom.pos[2])) if kid is not None else -1.0,
                 [round(v, 1) for v in kid.pos] if kid is not None else None, seen[:2],
                 sorted(acts.items(), key=lambda kv: -kv[1])[:4], [round(v, 1) for v in mom.pos]))
        # (4) npcs._birth itself, for a mother standing in the courtyard, then in the pad outside the walls (whatever queued
        # it): the child is never set at her place there - she stays where NPCManager.activate put her (her home here: clear)
        for where, q in (("the courtyard", court[0]), ("the pad outside the walls", q_pad)):
            load_around(s.world, home[0], home[2], 1)
            stand(q)
            k3 = len(births)
            mgr._birth({"mother": mom.id, "father": None, "t": s.clock.t})
            b3 = born(births[k3:])
            kid3 = mgr.active.get(b3[0]["new"][0]) if b3 and b3[0]["new"] else None
            check(kid3 is not None and RT.minor_hive(H, mom.pos) is hive and RT.minor_hive(H, kid3.pos) is None and
                  math.dist((kid3.pos[0], kid3.pos[2]), (mom.pos[0], mom.pos[2])) > 2.0,
                  "... and npcs._birth for a mother standing in %s never sets the child at her place there: the "
                  "child stays where NPCManager.activate put her (%s, %.0f m off; clear %s; the Hollow has her: %s)" % (
                      where, [round(v, 1) for v in kid3.pos] if kid3 is not None else None,
                      math.dist((kid3.pos[0], kid3.pos[2]), (mom.pos[0], mom.pos[2])) if kid3 is not None else -1.0,
                      kid3 is not None and RT.minor_hive(H, kid3.pos) is None, (mgr.index.get(mom.id) or {}).get("ax")))
        X.birth_places = (hive, list(q_pad), list(q_out), list(q_pl))
    finally:
        del mgr._birth
        del s._send_entities
        mgr.birth_q = list(mgr.birth_q)
        if mom.id in mgr.active:
            stand(q_out)                                # (out of the courtyard again)
        mom.body.pregnant = None
        (mgr.index.get(mom.id) or {})["preg"] = None
        p.pos = list(p_was)                             # (the player back where the section found him: by the town)


def sec_one_child():
    """Decisions (no birth in the Hollow), the paths round the world: one pregnancy, one child - and none while the Hollow has
    her.  (a) Her town's background job is out when the Hollow takes her, and comes back with her birth: no child while she
    is the hive's (npcs._merge_bg; nor by the queue, nor by npcs._birth itself), her pregnancy still hers, and exactly one
    once she is out and clear.  (b) Due in the world, or having waited in a hive's pad and left the world with it; written to
    disk meanwhile or not: exactly one child, whether she is in the world, in her town's life or back again."""
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    from sentient.sim import background as BG
    if not check(getattr(X, "birth_places", None) is not None, "the places of the section before"):
        return
    hive, q_pad, q_out, q_pl = X.birth_places
    p_was = list(p.pos)
    p.pos = [q_pl[0], q_pl[1] - 0.01, q_pl[2]]
    load_around(s.world, hive["x"], hive["z"], 5)
    set_hour(10.0)
    births, away = [], set()
    real_birth, real_act = mgr._birth, mgr.activate

    def birth(ev):
        before = set(mgr.index)
        r_ = real_birth(ev)
        births.extend((ev["mother"], nid) for nid in mgr.index if nid not in before)
        return r_

    def activate(nid, *a, **k):                         # (who is away stays away until the section wants her back)
        return None if nid in away else real_act(nid, *a, **k)

    def of(nid):
        return sum(1 for m_, _ in births if m_ == nid)

    def due(ahead=0.0):
        t = s.clock.t + ahead
        return {"father": None, "t0": round(t - s.clock.months_to_seconds(9), 1), "due": round(t, 1)}

    def ripe(bp):
        # (the one she had is over; her own life may have begun another since - a background life of a day and a half,
        # a husband at home: due nine months on, and no fault)
        return bool(bp) and bp.get("due", 0.0) <= s.clock.t + s.clock.months_to_seconds(6)

    def through_look(o, q):
        for _ in range(130):
            o.pos, o.vel, o.sleeping, o.sitting = list(q), [0.0, 0.0, 0.0], False, None
            o.mind.emotions["fear"] = 0.0
            o.situ = None                               # (nor a belief that she is shut in there: the index would hold
            o.d.pop("captive", None)                    # her where she is when she leaves the world - "pinned")
            mgr.captives.discard(o.id)
            ticks(1)
            if looked(o, s.clock.t):
                ticks(1)
                o.situ = None
                o.d.pop("captive", None)
                return True
        return False

    def town_life(nid, jobs):
        # (a quarter of a day from job to job: whoever left the world in a hive's pad is there yet - and her child waits -
        # until her own life takes her somewhere else: home for the night at the latest)
        t = s.town_by_id[mgr.index[nid]["town"]]
        for i in range(jobs):
            mgr._merge_bg(BG.simulate_town(mgr._bg_job(t, 300.0, s.clock.t + 300.0 * i)))
            ticks(2)
    mgr._birth, mgr.activate = birth, activate
    used = set()
    try:
        # (a) the job out before the taking, back after it
        nid = away_one(test=may_carry)
        if check(nid is not None, "a grown woman (by the world's own data) out of the world"):
            used.add(nid)
            away.add(nid)
            sm = mgr.index[nid]
            sm["preg"] = due(-5.0)
            t = s.town_by_id[sm["town"]]
            res = BG.simulate_town(mgr._bg_job(t, 60.0, s.clock.t))
            told = any(e["kind"] == "birth" and e["mother"] == nid for e in res["events"])
            # (the Hollow takes no one with child, hollow.takeable: the lock before this one, opened by hand here - this one
            # holds by itself, whatever way she came to be its captive)
            bp, sm["preg"] = sm["preg"], None
            H.abduct_record(hive, nid, how="raid", by=None)
            has = sm.get("ax")
            sm["preg"] = bp
            mgr._merge_bg(res)
            ticks(2)
            n1, kept1 = of(nid), bool(sm.get("preg"))
            at_ok = sm.get("pos_valid")
            sm["pos_valid"] = False                     # (that she is the Hollow's is enough, wherever it has her: a ship)
            mgr.birth_q.append({"mother": nid, "father": None, "t": s.clock.t})
            ticks(1)
            n2 = of(nid)
            mgr._birth({"mother": nid, "father": None, "t": s.clock.t})
            n3 = of(nid)
            sm["pos_valid"] = at_ok
            check(told and has and n1 == 0 and n2 == 0 and n3 == 0 and kept1 and bool(sm.get("preg")),
                  "decisions: her town's job, sent before %s took her, comes back with her birth (%s): no child while the "
                  "Hollow has her (%s) - merged %d, queued %d, npcs._birth itself %d - and her pregnancy is hers yet (%s, %s)"
                  % (hive["name"], told, has, n1, n2, n3, kept1, bool(sm.get("preg"))))
            away.discard(nid)
            n = mgr.active.get(nid) or H.activate(nid)
            if check(n is not None, "... she is in the world, in the hive"):
                if n.d.get("ahold"):
                    H.devices.release(n, "admin")
                through_look(n, q_out)                  # (set down clear of the hive, but the Hollow's yet)
                n4, has4 = of(nid), sm.get("ax")
                H.escaped(nid, hive, why="escaped")
                got = through_look(n, q_out) and through_look(n, q_out)
                check(n4 == 0 and has4 and got and of(nid) == 1 and not ripe(n.body.pregnant) and
                      not ripe(sm.get("preg")),
                      "... none out in the open while she is its captive still (%d; %s), and once she is free and clear "
                      "exactly one (%d)" % (n4, has4, of(nid)))
                n.body.pregnant = None
            sm["preg"] = None
        # the same job, and she comes into the world meanwhile: born there, or by the job - never both
        nid = away_one(exclude=used, test=may_carry)
        if check(nid is not None, "another grown woman (by the world's own data) out of the world"):
            used.add(nid)
            sm = mgr.index[nid]
            sm["preg"] = due(-5.0)
            res = BG.simulate_town(mgr._bg_job(s.town_by_id[sm["town"]], 60.0, s.clock.t))
            told = any(e["kind"] == "birth" and e["mother"] == nid for e in res["events"])
            n = mgr.activate(nid, at=list(q_out))
            got = n is not None and through_look(n, q_out)
            n1 = of(nid)
            mgr._merge_bg(res)
            ticks(2)
            got = got and through_look(n, q_out)
            check(told and got and n1 == 1 and of(nid) == 1 and not ripe(n.body.pregnant),
                  "her town's job (with her birth: %s) back after she came into the world and had her child there (%d): no "
                  "second one (%d)" % (told, n1, of(nid)))
            if n is not None:
                n.body.pregnant = None
            sm["preg"] = None
        # (b) the four ways
        for waits in (False, True):
            for saved in (False, True):
                case = "%s, %s" % ("waited in the pad and left the world" if waits else "due in the world, clear of the hives",
                                   "written to disk meanwhile" if saved else "not written meanwhile")
                n = grown_woman(q_out, exclude=used)
                if not check(n is not None, "%s: a grown woman (by the world's own data)" % case):
                    continue
                nid = n.id
                used.add(nid)
                stand_at(n, q_pad if waits else q_out)
                mgr._write(n.to_json())                 # (her record as it was before: without it)
                n.body.pregnant = due(0.0 if waits else 1.0)
                if waits:
                    through_look(n, q_pad)
                if saved:
                    mgr.sync_record(n)
                    mgr._write(n.to_json())
                if not waits:
                    through_look(n, q_out)
                    through_look(n, q_out)
                in_world = of(nid)
                away.add(nid)
                mgr.release(nid)
                sm = mgr.index[nid]
                left = bool(sm.get("preg"))
                pinned = bool(sm.get("pinned"))
                kept = True
                if waits:                               # (out of the world, her last place the pad: a birth queued waits)
                    mgr.birth_q.append({"mother": nid, "father": None, "t": s.clock.t})
                    ticks(1)
                    kept = of(nid) == 0 and bool(sm.get("preg"))
                town_life(nid, 6)      # (a day and a half)
                in_town = of(nid) - in_world
                rec = bool(((mgr.load_record(nid) or {}).get("body") or {}).get("pregnant"))
                away.discard(nid)
                load_around(s.world, q_out[0], q_out[2], 1)
                n = mgr.active.get(nid) or mgr.activate(nid, at=list(q_out))
                if n is not None:
                    through_look(n, q_out)
                    through_look(n, q_out)
                check(n is not None and of(nid) == 1 and (in_world, in_town) == ((0, 1) if waits else (1, 0)) and
                      left == waits and kept and not ripe(n.body.pregnant),
                      "one pregnancy, one child (%s): in the world %d, in her town's life %d (she left the world with it: "
                      "%s; pinned there %s; a birth queued then waited: %s; her record with it after: %s), back in the world (%s) %d; in all %d; on her body: "
                      "%s; her index: %s" % (case, in_world, in_town, left, pinned, kept, rec, n is not None,
                                             of(nid) - in_world - in_town, of(nid), n is not None and n.body.pregnant,
                                             {k: sm.get(k) for k in ("alive", "state", "ax", "loc", "pos_valid", "preg")}))
                if n is not None:
                    n.body.pregnant = None
                mgr.index[nid]["preg"] = None
    finally:
        del mgr._birth
        del mgr.activate
        p.pos = list(p_was)


@own_ages
def sec_minor_reload():
    """Audit C1, an old save (before WP-14 a minor could walk in through a broken gate): a townsgirl of 15 and a follower of
    15 saved standing in a hive's courtyard, and one of 30 beside them.  After the reload neither girl is ever in the hive:
    the NPC manager brings each into the world at its gate spot, not at her last place (NPCManager.activate), and the
    backstop sees to the rest; the grown one comes back where he was saved.  The last section: the session is replaced."""
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    from sentient.hollow import route as RT
    from sentient.ai import nav
    hive = X.minor_hive or H.nearest_hive(p.pos[0], p.pos[2])
    # the grown control is a man: a woman of 30 left standing in a hive's courtyard across a save is the hive's to take
    # (target_ok), and then not back where she was saved - which is the hive's rule, not the minors'.  The actors: people
    # about the player - else from the start town by day, where its people are
    folk, man = actors_and_man(2, most=0)
    if len(folk) < 2 or man is None:
        to_start_town()
        folk, man = actors_and_man(2)
    load_around(s.world, hive["x"], hive["z"], 4)
    cells = court_cells(hive, 3)
    if not check(len(folk) >= 2 and man is not None and len(cells) >= 3,
                 "two people, a grown man and three places in %s's courtyard (%d, %s, %d)" % (
                     hive["name"], len(folk), getattr(man, "id", None), len(cells))):
        return
    k15, f15 = folk
    a30 = man
    for o, age in ((k15, 15.0), (f15, 15.0), (a30, 30.0)):
        set_age(o, age)
    join_party(f15)
    spot = RT.gate_spot(H, hive)
    ux, uz = spot[0] - (hive["x"] + 0.5), spot[2] - (hive["z"] + 0.5)
    un = math.hypot(ux, uz) or 1.0
    oc = nav.nearest_standable(s.world, int(spot[0] + ux / un * 4.0), int(spot[1]), int(spot[2] + uz / un * 4.0), 6)
    p.pos = [oc[0] + 0.5, oc[1] + 0.01, oc[2] + 0.5] if oc else [spot[0], spot[1], spot[2]]
    for o, q in zip((k15, f15, a30), cells):
        stand_at(o, q)                               # (no tick before the save: as an old save holds them)
    ids = (k15.id, f15.id, a30.id)
    saved_in = [bool(H.inside(hive, o.pos, 0.0)) for o in (k15, f15, a30)]
    saved_at = {o.id: list(o.pos) for o in (k15, f15, a30)}
    app, name, hid = X.app, s.meta["name"], hive["id"]
    app.unload()                                     # (the world saved as it stands)
    app.load_world(name)
    while not (app.job.get("done") or app.job.get("error")):
        time.sleep(0.05)
    s = app.session
    s.stop()
    ws = FakeWS()
    conn = app.connect(ws)
    s._handle(conn, {"t": "join", "mature": True})
    X.s, X.H, X.ws, X.conn, X.W = s, s.hollow, ws, conn, s.hollow.watch
    H, mgr = s.hollow, s.npcs
    hive = H.hives.get(hid)
    out0 = [nid for nid in ids if nid not in mgr.active]
    load_around(s.world, hive["x"], hive["z"], 4)
    spot = RT.gate_spot(H, hive)
    first, went = {}, {k15.id: [], f15.id: []}

    def each(i):
        for nid in ids:
            n = mgr.active.get(nid)
            if n is None:
                continue
            first.setdefault(nid, (i, list(n.pos)))
            if nid != a30.id and H.inside(hive, n.pos, 0.0):
                went[nid].append((i, [round(c_, 1) for c_ in n.pos]))
    ticks(400, each)

    def _d(a, b):
        return math.dist((a[0], a[2]), (b[0], b[2]))
    fk, ff, fa = first.get(k15.id), first.get(f15.id), first.get(a30.id)
    check(all(saved_in) and fk and ff and _d(fk[1], spot) <= 4.0 and _d(ff[1], spot) <= 4.0 and not went[k15.id] and
          not went[f15.id],
          "audit C1, an old save: the townsgirl of 15 and the follower of 15 saved in %s's courtyard (inside %s; out of the "
          "world after the reload: %d of 3) come into the world at its gate spot (%s, %s m from it) and are never in the "
          "hive in 400 ticks (%s, %s)" % (
              hive["name"], saved_in, len(out0), round(_d(fk[1], spot), 1) if fk else None,
              round(_d(ff[1], spot), 1) if ff else None, went[k15.id][:2], went[f15.id][:2]))
    sm30 = mgr.index.get(a30.id) or {}
    rec30 = {k: sm30.get(k) for k in ("state", "ax", "taken", "pos", "pos_valid", "sex", "alive", "resume", "exp", "loc")}
    check(fa is not None and _d(fa[1], saved_at[a30.id]) <= 2.0, "... the one of 30 (a man) comes back where he was saved "
          "(%s m; first in the world at tick %s; in the world now %s; his record: %s) - the rule moves no one grown" % (
              round(_d(fa[1], saved_at[a30.id]), 1) if fa else None, fa[0] if fa else None, a30.id in mgr.active, rec30))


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
            ("a call for help from a hive: no minor goes in", sec_minor_noise),
            ("set down in a hive's courtyard: the backstop alone", sec_minor_out),
            ("a hive founded round the young", sec_minor_founded),
            ("no one born in a hive or its pad", sec_birth_clear),
            ("one pregnancy, one child; none while the Hollow has her", sec_one_child), ("saved and loaded", sec_persist),
            ("an old save with the young in a hive, reloaded", sec_minor_reload)]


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
        X.ages0 = {nid: float(sm["age"]) for nid, sm in X.s.npcs.index.items() if sm.get("age") is not None}
        for name, fn in SECTIONS:
            print("-- " + name, flush=True)
            try:
                fn()
            except Exception:
                traceback.print_exc()
                check(False, "%s: the checks ran to the end" % name)
        now = {nid: float(sm["age"]) for nid, sm in X.s.npcs.index.items() if nid in X.ages0 and sm.get("age") is not None}
        # (the world's own ageing in the days the sections take: a little over half a year)
        off = [(nid, round(X.ages0[nid], 2), round(a, 2)) for nid, a in now.items() if not -0.1 <= a - X.ages0[nid] <= 1.5]
        check(not off, "everyone a section gave another age has their own back (%s)" % off[:4])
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
