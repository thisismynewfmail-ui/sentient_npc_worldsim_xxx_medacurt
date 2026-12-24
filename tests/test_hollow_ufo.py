"""The Hollow's harrow-ships (sentient/hollow/ufo.py, docs/hollow.md "The harrow-ship"), on the server, no browser:

  * every hive has its ship (a large one two), docked on its pad;
  * refusals: F6 at a man or at a girl under eighteen (ufo_check and launch), a woman who turns out to be under eighteen
    by the time the ship is over her (the beam's own check: the ship turns home without her), a hive whose reach is too
    short, a hive with no Pilot;
  * F6 at a woman out in the open in the world: the ship lifts off its pad, cruises at ~14 blocks a second at a safe
    height, seeks, hovers over her, beams her up (she rises; her items are gone the moment the beam takes her, her
    clothes are not), she leaves the world with the ship (her record riding with it), the ship lands on its pad and she
    goes through the intake (held in a device or a pen) - snapshots, the map list and the effects on the way;
  * the player waiting at the pad: she comes off into the world there, a Keeper is ordered to take her through the Maw,
    and if none does the hive takes her in all the same;
  * a woman under a roof: the ship sets down on open ground near her and sends its Reaper in (or hangs over the roof), then
    gives up and goes home;
  * far from the player: the ship flies by time and its beam is a roll - someone out of the world is taken (and held), a
    raid on a town and a flight to a place come and go;
  * a save and a load in the middle of a flight: the ship resumes its mission;
  * no error in the game loop.

    python tests/test_hollow_ufo.py [seed] [--keep]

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
    """A browser: everything sent to it, except the entity and HUD streams (parsing those is most of a long run)."""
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

    def fx(self, kind, since=0):
        return [m for m in self.out[since:] if m.get("t") == "fx" and m.get("kind") == kind]


class X:
    app = s = ws = conn = H = None
    dir = None


def load_around(w, x, z, r=3):
    cx, cz = int(x) >> 4, int(z) >> 4
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            w.request(cx + dx, cz + dz)
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            w.wait_chunk(cx + dx, cz + dz, 60)


def ticks(n):
    for _ in range(n):
        X.s._tick(0.05)


def set_hour(hour):
    c = X.s.clock
    t = ((c.day + hour / 24.0) - 0.25) * 1200.0
    while t <= c.t:
        t += 1200.0
    c.t = t


def join(app):
    s = app.session
    s.stop()
    ws = FakeWS()
    conn = app.connect(ws)
    s._handle(conn, {"t": "join", "mature": True})
    X.app, X.s, X.ws, X.conn, X.H = app, s, ws, conn, s.hollow
    load_around(s.world, s.player.pos[0], s.player.pos[2], 5)
    s.player.body.immortal = True


def open_spot(near, rmin=3):
    """A place to stand on the ground under the open sky, outside every building, near `near`."""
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


def woman(exclude=(), lo=20.0, hi=45.0):
    """An adult woman in the world near the player, else one brought into the world beside the player."""
    mgr, p = X.s.npcs, X.s.player
    for o in sorted(mgr.active.values(), key=lambda o: math.dist(o.pos, p.pos)):
        if o.alive and o.sex == "f" and lo <= o.age < hi and o.id not in exclude and o.id in mgr.brains \
                and not (o.d.get("party") or o.d.get("species") or o.d.get("taken") or o.d.get("display") or o.d.get("collar")) \
                and not o.body.unconscious and o.body.health() > 0.8 and not X.H.ships.after(o.id):
            return o
    for nid, sm in mgr.index.items():
        if sm.get("alive") and sm.get("sex") == "f" and lo <= sm.get("age", 0) < hi and sm.get("state") == "background" \
                and nid not in exclude and not (sm.get("pinned") or sm.get("exp") or sm.get("party") or sm.get("ax")):
            o = mgr.activate(nid, at=[p.pos[0] + 2.0, p.pos[1], p.pos[2] + 2.0])
            if o is not None:
                return o
    return None


def hold_still(n, at):
    """The test holds her where she was put until the beam takes her (she would otherwise run indoors from the lights)."""
    if n.id in X.s.npcs.active and not n.d.get("beam") and not n.d.get("taken"):
        n.pos = list(at)
        n.vel = [0.0, 0.0, 0.0]
        n.mind.emotions["fear"] = min(n.mind.emotions.get("fear", 0.0), 0.3)
        X.s.npcs.engaged[n.id] = X.s.clock.t + 1e9


def fly(u, limit=14000, each=None):
    """Tick until the ship is docked again with no mission; the states it went through."""
    states = []
    for i in range(limit):
        X.s._tick(0.05)
        if not states or states[-1] != u["state"]:
            states.append(u["state"])
        if each is not None:
            each(i)
        if u["state"] == "docked" and not u.get("mission"):
            break
    return states


def mission_ship(target=None):
    for u in X.H.ships.ships.values():
        m = u.get("mission")
        if m and (target is None or m.get("target") == target):
            return u
    return None


def near_a_hive():
    """The sections watch their flights live: a ship's whole flight within ufo.LIVE_R of the player.  A generator-v2 hive
    needs more room than a world dense with towns has round its start (seed 777: the nearest dock 803 m off), so the
    player goes to the town nearest the nearest hive first, when that hive is farther than 0.6 LIVE_R."""
    from sentient.hollow import ufo as UFO
    s, H, p = X.s, X.H, X.s.player
    if not H.hives:
        return
    h0 = min(H.hives.values(), key=lambda h: math.hypot(h["x"] - p.pos[0], h["z"] - p.pos[2]))
    d0 = math.hypot(h0["x"] - p.pos[0], h0["z"] - p.pos[2])
    if d0 <= UFO.LIVE_R * 0.6:
        return
    t0 = min((t for t in s.towns if not t.get("destroyed")), key=lambda t: math.hypot(t["x"] - h0["x"], t["z"] - h0["z"]))
    p.pos = [t0["x"] + 0.5, 90.0, t0["z"] + 0.5]
    load_around(s.world, p.pos[0], p.pos[2], 5)
    y = s.world.surface_y(int(t0["x"]), int(t0["z"])) or 64
    spot = open_spot([t0["x"], y, t0["z"]]) or [t0["x"] + 0.5, y + 1.01, t0["z"] + 0.5]
    p.pos = list(spot)
    ticks(60)
    print("     (the player moved to %s, %.0f m from %s; it was %.0f m off)" % (t0.get("name"), math.hypot(
        h0["x"] - p.pos[0], h0["z"] - p.pos[2]), h0["id"], d0), flush=True)


# ====================================================================== sections
def sec_fleet():
    H = X.H
    check(len(H.hives) >= 1, "the world has hives (%d)" % len(H.hives))
    ok_n, ok_pad = True, True
    for hive in H.hives.values():
        ships = sorted([u for u in H.ships.ships.values() if u["hive"] == hive["id"]], key=lambda u: u.get("slot", 0))
        want = 2 if hive.get("size") == "large" else 1
        ok_n = ok_n and len(ships) == want and all(u["state"] == "docked" and not u.get("mission") for u in ships)
        pad = hive["a"].get("pad")
        if pad and ships:
            ok_pad = ok_pad and math.hypot(ships[0]["pos"][0] - (pad[0] + 0.5), ships[0]["pos"][2] - (pad[2] + 0.5)) < 0.01 \
                and 0.5 < ships[0]["pos"][1] - pad[1] < 3.0     # (its legs reach 2.45 below its centre: docs/hollow.md)
    check(ok_n, "every hive has its ship docked (a large hive two)")
    check(ok_pad, "each hive's first ship rests on its pad")


def sec_refusals():
    from sentient.hollow import ufo as UFO
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    hive = H.nearest_hive(p.pos[0], p.pos[2])
    man = next((o for o in mgr.active.values() if o.alive and o.sex == "m" and o.age >= 18 and not o.d.get("species")), None)
    if check(man is not None, "a man in the world"):
        chk = H.ufo_check(man.id)
        check(not chk["ok"] and "women" in (chk["why"] or ""), "F6 refuses a man (%s)" % chk["why"])
        check(H.ships.launch(hive, {"kind": "abduct", "target": man.id, "by": "admin"}) is None, "no ship is launched for a man")
        check(not H.ufo_abduct(man.id) and mission_ship() is None, "... and ufo_abduct sends none")
    girl = next((o for o in mgr.active.values() if o.alive and o.sex == "f" and o.age < 18 and not o.d.get("species")), None)
    made = None
    if girl is None:
        girl = made = woman()
        made_age = girl.age
        girl.age = 16.0
        mgr.index[girl.id]["age"] = 16.0
    chk = H.ufo_check(girl.id)
    check(not chk["ok"], "F6 refuses a girl under eighteen (%s, %.1f)" % (chk["why"], girl.age))
    check(H.ships.launch(hive, {"kind": "abduct", "target": girl.id, "by": "admin"}) is None, "no ship is launched for a girl")
    if made is not None:
        made.age = made_age
        mgr.index[made.id]["age"] = made_age
    # the beam's own check: she is (made) under eighteen while the ship is on its way
    n = woman()
    spot = open_spot(p.pos)
    if not check(n is not None and spot is not None, "a woman and open ground for the beam's own check"):
        return
    age0 = n.age
    hold_still(n, spot)
    check(H.ufo_abduct(n.id), "F6 at %s: a ship sets out" % n.name)
    u = mission_ship(n.id)
    made_young = []

    def each(i):
        if u["state"] in ("cruise", "seek") and not made_young and math.hypot(u["pos"][0] - n.pos[0], u["pos"][2] - n.pos[2]) < 60:
            n.age = 16.5
            mgr.index[n.id]["age"] = 16.5
            made_young.append(1)
        if not made_young:
            hold_still(n, spot)
    states = fly(u, each=each)
    n.age = age0
    mgr.index[n.id]["age"] = age0
    mgr.engaged.pop(n.id, None)
    check(made_young and "beam" not in states and u["state"] == "docked", "a ship over a girl under eighteen never beams: it turns home (%s)" %
          states)
    check(not n.d.get("taken") and not mgr.index[n.id].get("ax"), "... and she is not taken")
    # reach, pilots
    r0 = hive.get("reach")
    hive["reach"] = 0.0
    check(H.ships.launch(hive, {"kind": "fly", "tx": hive["x"] + 600, "tz": hive["z"], "by": "admin"}) is None,
          "a hive with no reach cannot send its ship 600 blocks (range %.0f)" % H.ships.range_of(hive))
    hive["reach"] = r0
    pilots = H.units_of(hive, "pilot")
    for nid in pilots:
        mgr.index[nid]["alive"] = False
    check(H.ships.launch(hive, {"kind": "fly", "tx": hive["x"] + 60, "tz": hive["z"], "by": "admin"}) is None,
          "a hive with no Pilot alive sends no ship")
    for nid in pilots:
        mgr.index[nid]["alive"] = True
    check(UFO.CRUISE == 14.0, "cruise speed 14 blocks a second")


def sec_f6():
    from sentient.hollow import ufo as UFO
    from sentient.items import items as I
    s, H, mgr, p, ws = X.s, X.H, X.s.npcs, X.s.player, X.ws
    set_hour(10.0)
    ticks(40)
    n = woman()
    spot = open_spot(p.pos)
    if not check(n is not None and spot is not None, "a woman and open ground near the player"):
        return
    nid = n.id
    hold_still(n, spot)
    n.inv.add(I.make("bread", 2))
    n.wallet = 35.0
    clothes = sorted((k, g.get("seed")) for k, g in n.outfit.items())
    check(H.ufo_check(nid)["ok"], "F6: %s may be sent for" % n.name)
    i0 = len(ws.out)
    check(H.ufo_abduct(nid, X.conn), "F6: a ship sets out for her")
    u = mission_ship(nid)
    if not check(u is not None, "a ship has the mission"):
        return
    hive = H.hives[u["hive"]]
    dock = H.ships._dock(hive, u.get("slot", 0))
    check(math.dist(u["pos"], dock) < 0.01, "it leaves from its dock (%s)" % ([round(v, 1) for v in u["pos"]],))
    check(H.ships.after(nid) and not H.ufo_check(nid)["ok"], "a ship on its way for her: no second one")
    track = {"cruise": [], "ys": [], "lift": [], "snap": None, "api": None, "stripped": None, "gone": None, "follow": None,
             "minalt": 1e9}

    def each(i):
        st = u["state"]
        if st == "cruise" and (u.get("mission") or {}).get("phase") == "out":
            track["cruise"].append((s.clock.t, u["pos"][0], u["pos"][2]))
            g = H.ships._ground(u["pos"][0], u["pos"][2])
            track["minalt"] = min(track["minalt"], u["pos"][1] - g)
            if track["snap"] is None:
                track["snap"] = [e for e in H.snapshots(p.pos) if e.get("id") == u["id"]]
                track["api"] = [e for e in H.ships.api_list() if e.get("id") == u["id"]]
        if st == "beam" and nid in mgr.active and i % 10 == 0:
            track["ys"].append(mgr.active[nid].pos[1])
            track["lift"].append((mgr.active[nid].d.get("beam") or {}).get("lift"))
            if track["stripped"] is None:
                o = mgr.active[nid]
                track["stripped"] = ([x["k"] for x in o.inv.slots if x and not str(x.get("k", "")).startswith("cloth:")], o.d.get("wallet"))
        if track["gone"] is None and st in ("lift", "cruise") and (u.get("mission") or {}).get("phase") == "home" and nid in u.get("cargo", []):
            sm = mgr.index[nid]
            track["gone"] = (nid in mgr.active, dict(sm.get("taken") or {}), sm.get("pos_valid"), sm.get("ax"))
        if track["gone"] is not None and track["follow"] is None and st == "cruise" and nid in u.get("cargo", []):
            pp = mgr.index[nid].get("pos") or [0, 0, 0]
            track["follow"] = math.hypot(pp[0] - u["pos"][0], pp[2] - u["pos"][2])
        if not track["ys"]:
            hold_still(n, spot)
    states = fly(u, each=each)
    want = ["lift", "cruise", "seek", "hover", "beam"]
    check(states[:5] == want, "lift, cruise, seek, hover, beam (%s)" % states)
    check(states[-4:] == ["cruise", "descend", "unload", "docked"] or states[-3:] == ["descend", "unload", "docked"],
          "... then home: descend, unload, docked")
    cr = track["cruise"]
    v = 0.0
    if len(cr) > 30:
        a, b = cr[5], cr[-5]
        v = math.hypot(b[1] - a[1], b[2] - a[2]) / max(1e-6, b[0] - a[0])
    check(11.0 <= v <= 14.5, "it cruises at about 14 blocks a second (%.1f)" % v)
    check(track["minalt"] >= UFO.ALT * 0.5, "... high over the land (at least %.0f above it)" % track["minalt"])
    sn = (track["snap"] or [None])[0]
    check(sn is not None and sn.get("type") == "ufo" and set(sn) >= {"id", "type", "p", "yaw", "st", "beam", "bt", "lights"} and
          len(sn["p"]) == 3, "a snapshot for the browser (%s)" % (sn,))
    ap = (track["api"] or [None])[0]
    check(ap is not None and set(ap) >= {"id", "pos", "state", "alt", "beam", "dir"} and len(ap["pos"]) == 2 and ap["dir"] is not None and
          0.0 <= ap["alt"] <= 1.0, "the map's list (%s)" % (ap,))
    ys = track["ys"]
    check(len(ys) >= 4 and all(b >= a for a, b in zip(ys, ys[1:])) and ys[-1] - ys[0] > 6.0, "she rises in the beam (%s)" %
          [round(y, 1) for y in ys[:12]])
    lifts = [x for x in track["lift"] if x is not None]
    check(lifts and lifts == sorted(lifts) and 0.0 <= lifts[0] < 0.5, "the beam's lift grows (%s)" % lifts[:6])
    st = track["stripped"]
    check(st is not None and not st[0] and not st[1], "everything she carried is gone the moment the beam takes her (%s)" % (st,))
    g = track["gone"]
    check(g is not None and not g[0] and g[1].get("stage") == "ufo" and g[2] is False and g[3] == "captive",
          "she leaves the world with the ship: aboard, on her record (%s)" % (g,))
    check(track["follow"] is not None and track["follow"] < 2.0, "her record's place rides with the ship (%.1f off)" %
          (track["follow"] if track["follow"] is not None else -1))
    rec = mgr.load_record(nid) or {}
    sm = mgr.index.get(nid) or {}
    check(sorted((k, gg.get("seed")) for k, gg in (rec.get("outfit") or {}).items()) == clothes, "never her clothes")
    check(not [x for x in (rec.get("inv") or {}).get("slots") or [] if x and not str(x.get("k", "")).startswith("cloth:")] and
          not rec.get("wallet"), "her pockets and purse stay empty")
    check((sm.get("taken") or {}).get("stage") in ("held", "pen") and sm.get("ax") == "captive" and nid in hive.get("captives", []),
          "home, through the intake: held (%s)" % (sm.get("taken"),))
    check(ws.fx("hollow_beam", i0) and any(m.get("on") for m in ws.fx("hollow_beam", i0)) and
          any(not m.get("on") for m in ws.fx("hollow_beam", i0)), "the beam's effects (on, off)")
    check(ws.fx("hollow_land", i0), "the landing's effect")
    check(sum(1 for m in ws.fx("hollow_strip", i0) if m.get("id") == nid) == 1, "the strip's effect, once")
    X.taken = nid


def sec_near_unload():
    from sentient.hollow import ufo as UFO
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    home = list(p.pos)
    n = woman(exclude=(getattr(X, "taken", None),))
    spot = open_spot(p.pos)
    if not check(n is not None and spot is not None, "another woman for the landing near the player"):
        return
    nid = n.id
    hold_still(n, spot)
    check(H.ufo_abduct(nid), "F6: a ship sets out for %s" % n.name)
    u = mission_ship(nid)
    hive = H.hives[u["hive"]]
    moved = []

    def each(i):
        if not moved and u["state"] == "cruise" and (u.get("mission") or {}).get("phase") == "home":
            pad = hive["a"]["pad"]
            p.pos = [pad[0] + 14.5, pad[1] + 0.01, pad[2] + 0.5]
            load_around(s.world, p.pos[0], p.pos[2], 4)
            moved.append(1)
        if not moved:
            hold_still(n, spot)
    states = fly(u, each=each)
    check(moved and "beam" in states and u["state"] == "docked", "beamed up and home with the player waiting at the pad (%s)" % states)
    o = mgr.active.get(nid)
    pad = hive["a"]["pad"]
    # (set down on the pad, she does not wait there to be fetched: her mind runs for the gate - she is somewhere in the
    # compound by the time the ship has docked)
    hb = hive.get("bounds") or [pad[0] - 30, pad[2] - 30, pad[0] + 30, pad[2] + 30]
    check(o is not None and hb[0] - 2 <= o.pos[0] <= hb[2] + 3 and hb[1] - 2 <= o.pos[2] <= hb[3] + 3,
          "she comes off the ship into the world, on the pad and inside the compound (%s)" % ([round(v, 1) for v in o.pos] if o else None,))
    check((mgr.index[nid].get("taken") or {}).get("stage") == "taken", "taken, not yet through the Maw")
    orders = [x for x in hive.get("orders") or () if x.get("id") == nid]
    check(orders and orders[0].get("to") == "maw" and orders[0].get("why") == "ufo", "a Keeper is ordered to walk her through the Maw (%s)" %
          orders)
    w0 = UFO.UNLOAD_WAIT
    UFO.UNLOAD_WAIT = 5.0
    for _ in range(600):
        ticks(1)
        if (mgr.index[nid].get("taken") or {}).get("stage") in ("held", "pen"):
            break
    UFO.UNLOAD_WAIT = w0
    check((mgr.index[nid].get("taken") or {}).get("stage") in ("held", "pen") or
          not [x for x in hive.get("orders") or () if x.get("id") == nid],
          "nobody came for her: the hive takes her in all the same (%s)" % (mgr.index[nid].get("taken"),))
    p.pos = home
    load_around(s.world, p.pos[0], p.pos[2], 5)
    ticks(60)


def sec_indoors():
    from sentient.hollow import ufo as UFO
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    set_hour(10.5)
    ticks(40)
    n = spot = None
    # the home of somebody of the nearest town that is not in the world now: go there, and find her in
    here = sorted((t for t in s.towns if not t.get("destroyed")), key=lambda t: math.hypot(t["x"] - p.pos[0], t["z"] - p.pos[2]))
    for t in here[:4]:
        for nid, sm in list(mgr.index.items()):
            if sm.get("town") != t["id"] or not sm.get("alive") or sm.get("sex") != "f" or not 20 <= sm.get("age", 0) < 45 or sm.get("state") != "background" \
                    or nid in mgr.active or nid == getattr(X, "taken", None) or sm.get("pinned") or sm.get("exp") or sm.get("party") or sm.get("ax") or not H.ufo_check(nid)["ok"]:
                continue
            e = s.townreg.by_key.get(sm.get("home") if isinstance(sm.get("home"), str) else (sm.get("home") or {}).get("key") or "")
            sp = mgr._inner_spot(e) if e and e.get("status") == "built" else None
            if sp is None:
                continue
            o = e.get("outside") or [sp[0], sp[1], sp[2]]
            p.pos = [o[0] + 0.5, o[1] + 0.01, o[2] + 0.5]
            load_around(s.world, p.pos[0], p.pos[2], 5)
            ticks(10)
            n = mgr.active.get(nid) or mgr.activate(nid, at=[sp[0] + 0.5, sp[1] + 0.01, sp[2] + 0.5])
            if n is not None and s.world.surface_y(sp[0], sp[2]) >= sp[1] + 2:                       # (a roof over it)
                spot = [sp[0] + 0.5, sp[1] + 0.01, sp[2] + 0.5]
                break
        if spot is not None:
            break
    if not check(n is not None and spot is not None, "a woman at home, under her roof"):
        return
    from sentient.ai import nav
    nid = n.id
    hold_still(n, spot)
    ticks(2)
    check(not nav.open_above(s.world, int(spot[0]), int(spot[1]), int(spot[2])), "a roof over her head")
    f0, b0 = UFO.FETCH_T, UFO.BOARD_T
    UFO.FETCH_T, UFO.BOARD_T = 15.0, 8.0
    check(H.ufo_abduct(nid), "F6: a ship sets out for %s" % n.name)
    u = mission_ship(nid)
    seen = {}

    def each(i):
        m = u.get("mission") or {}
        if m.get("land") and "land" not in seen:
            seen["land"] = list(m["land"])
        if m.get("fetch") and "fetch" not in seen:
            f = m["fetch"]
            fa = mgr.active.get(f["by"])
            seen["fetch"] = (f["by"], (fa.d.get("hollow") or {}).get("task") if fa else None)
        if m.get("wait_until") and "wait" not in seen:
            seen["wait"] = m["wait_until"]
        if (u.get("mission") or {}).get("phase") != "home":
            hold_still(n, spot)
    states = fly(u, each=each)
    UFO.FETCH_T, UFO.BOARD_T = f0, b0
    mgr.engaged.pop(nid, None)
    check("beam" not in states, "no beam through a roof (%s)" % states)
    if seen.get("land"):
        check("landed" in states, "it set down on open ground near her (%s)" % (seen["land"],))
        fe = seen.get("fetch") or (None, None)
        check(fe[1] is not None and fe[1].get("k") == "fetch" and fe[1].get("target") == nid and fe[1].get("ufo") == u["id"],
              "and sent its Reaper in after her: %s" % (fe,))
    else:
        check("wait" in seen, "it hung over her roof, waiting for her to come out")
    check(u["state"] == "docked", "it gave up and went home")
    taken = (mgr.index[nid].get("taken") or {}).get("stage")
    check(taken in (None, "held", "pen", "taken"), "she is home, or the Reaper brought her out (%s)" % taken)


def sec_abstract():
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    home = list(p.pos)
    hive = H.nearest_hive(p.pos[0], p.pos[2])
    tid = hive.get("near")
    # the player goes far from the hive, its town and every ship
    far = None
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (0.7, 0.7), (-0.7, -0.7)):
        x, z = hive["x"] + dx * 1000, hive["z"] + dz * 1000
        if 60 < x < s.wm.size - 60 and 60 < z < s.wm.size - 60:
            far = [x, 90.0, z]
            break
    p.pos = far or [hive["x"] + 900, 90.0, hive["z"]]
    ticks(60)
    check(all(not H.ships._near_player(u["pos"], 700.0) for u in H.ships.ships.values() if u["hive"] == hive["id"]),
          "the player is far from the hive's ships")
    took = None
    for _ in range(600):                      # (the ship home and moored first)
        if any(u["state"] == "docked" and not u.get("mission") for u in H.ships.ships.values() if u["hive"] == hive["id"]):
            break
        s.clock.t += 5.0
        H.ships.step(0.05)
    for attempt in range(4):
        tgt = None
        for nid, sm in mgr.index.items():
            if sm.get("alive") and sm.get("sex") == "f" and 20 <= sm.get("age", 0) < 45 and sm.get("state") == "background" and \
                    sm.get("town") == tid and not (sm.get("ax") or sm.get("pinned") or sm.get("exp") or sm.get("party")) and \
                    nid not in mgr.active and H.ufo_check(nid)["ok"]:
                tgt = nid
                break
        if tgt is None:
            break
        if not H.ufo_abduct(tgt):
            break
        u = mission_ship(tgt)
        for _ in range(600):
            s.clock.t += 5.0
            H.ships.step(0.05)
            if u["state"] == "docked" and not u.get("mission"):
                break
        if (mgr.index[tgt].get("taken") or {}).get("stage") in ("held", "pen"):
            took = tgt
            break
    check(took is not None, "far from everyone a ship's beam takes a woman out of the world: held (%s)" %
          ((mgr.index.get(took) or {}).get("taken") if took else None,))
    check(took is not None and took not in mgr.active, "... and nobody saw her: she never came into the world")
    # a raid on the hive's town, and a flight over the land
    set_hour(23.0)
    u = H.ships.launch(hive, {"kind": "raid", "tid": tid, "by": hive.get("cantor")})
    if check(u is not None, "a raid sets out for %s" % (s.town_by_id[tid]["name"],)):
        for _ in range(600):
            s.clock.t += 5.0
            H.ships.step(0.05)
            if u["state"] == "docked" and not u.get("mission"):
                break
        check(u["state"] == "docked" and not H.ships.alive(u["id"]), "... and comes home (by time)")
    X.ws.out.clear()
    H.admin(X.conn, {"op": "ufo_fly", "pos": [hive["x"] + 200, hive["z"] + 50]})
    u = next((u for u in H.ships.ships.values() if (u.get("mission") or {}).get("kind") == "fly"), None)
    if check(u is not None, "the admin's ufo_fly sends a ship over the land"):
        for _ in range(600):
            s.clock.t += 5.0
            H.ships.step(0.05)
            if u["state"] == "docked" and not u.get("mission"):
                break
        check(u["state"] == "docked", "... it hovers there a while and comes home")
    p.pos = home
    load_around(s.world, p.pos[0], p.pos[2], 5)
    ticks(60)


def sec_reload():
    from sentient.persist import writer
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    set_hour(11.0)
    ticks(40)
    n = woman(exclude=(getattr(X, "taken", None),))
    spot = open_spot(p.pos)
    if not check(n is not None and spot is not None, "a woman for the flight to be saved"):
        return
    nid = n.id
    hold_still(n, spot)
    check(H.ufo_abduct(nid), "F6: a ship sets out for %s" % n.name)
    u = mission_ship(nid)
    uid = u["id"]
    for _ in range(4000):
        ticks(1)
        hold_still(n, spot)
        if u["state"] == "cruise" and (u.get("mission") or {}).get("phase") == "out" and \
                math.hypot(u["pos"][0] - n.pos[0], u["pos"][2] - n.pos[2]) < 200:
            break
    before = (u["state"], list(u["pos"]), (u.get("mission") or {}).get("target"))
    X.app.unload()
    writer.flush()
    X.app.load_world(X.dir)
    while not (X.app.job.get("done") or X.app.job.get("error")):
        time.sleep(0.2)
    if not check(not X.app.job.get("error"), "the world loads again"):
        return
    join(X.app)
    H, mgr = X.H, X.s.npcs
    u = H.ships.ships.get(uid)
    check(u is not None and u["state"] == before[0] and math.dist(u["pos"], before[1]) < 30.0 and
          (u.get("mission") or {}).get("target") == before[2], "a ship in flight is saved and loaded: %s at %s, for %s" %
          (u and u["state"], u and [round(v) for v in u["pos"]], u and (u.get("mission") or {}).get("target")))
    if u is None:
        return

    def each(i):
        o = mgr.active.get(nid)                          # (a new object after the load, once she is in the world again)
        if o is not None and (u.get("mission") or {}).get("phase") == "out":
            hold_still(o, spot)
    states = fly(u, each=each)
    check(u["state"] == "docked" and not u.get("mission") and "cruise" in states, "... it resumes its mission and comes home (%s)" % states)
    sm = mgr.index.get(nid) or {}
    check("beam" in states and (sm.get("taken") or {}).get("stage") in ("held", "pen"),
          "... found her, beamed her up and brought her in (%s)" % (sm.get("taken"),))


SECTIONS = [("the fleet", sec_fleet), ("refusals", sec_refusals), ("F6: a woman out in the open", sec_f6),
            ("unloading with the player at the pad", sec_near_unload), ("under a roof", sec_indoors),
            ("far from the player", sec_abstract), ("a save and a load in flight", sec_reload)]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seed = int(args[0]) if args else 777
    keep = "--keep" in sys.argv
    from sentient.app import App
    from sentient.core import errors
    from sentient.persist import writer
    errors.reset()
    data = tempfile.mkdtemp(prefix="hollow_ufo_")
    t0 = time.time()
    app = None
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings["gameplay"]["autosave_minutes"] = 0
        ok, d = app.new_world({"name": "Harrow", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        if not check(ok and not app.job.get("error"), "a world with hives (%s)" % (app.job.get("error") or "%.0f s" % (time.time() - t0))):
            return 1
        X.dir = d
        join(app)
        for i in range(800):
            X.s._tick(0.05)
            if X.H.rolled and not getattr(X.H, "_found_q", None) and i > 60:
                break
        ticks(60)
        near_a_hive()
        set_hour(10.0)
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
            if X.app is not None and X.app.session is not None:
                X.app.unload()
            elif app is not None:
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
