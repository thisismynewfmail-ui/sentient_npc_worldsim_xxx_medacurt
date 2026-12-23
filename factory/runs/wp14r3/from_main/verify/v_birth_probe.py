"""wp14r3-v probe (verifier of WP-14 post-merge fix 2): the birth wait and the child's place, attacked from sides the
suite's sec_birth_clear does not take.
  VA  fast travel to a hive with a pregnant companion whose pregnancy comes due on the road (sim/travel.py
      _settle_companions queues the birth at the journey's end): where is she set down; no birth while she stands in the
      hive or its pad; once clear, exactly one birth, the child beside her, clear.
  VB  a background life's birth merged (npcs._merge_bg) for a mother in the world standing in the pad - (1) still carrying
      her own pregnancy (the race the builder names), (2) without one: no birth there; once clear exactly one.
  VC  the race with a taking: a town's background job comes back with a birth for a woman the Hollow took out of the world
      meanwhile (abduct_record - the Cantor's missions, the ships): is a child born to the Hollow's captive?  VC0 control.
  VD  a captive released loose in the hive from a device after her (paused) pregnancy came due: no birth while inside.
  VE  a mother standing in a v2 hall on deck 1: no birth there.
  VF  the pad's edge: just inside - no birth; just outside - the birth, the child at her place, clear, not moved after.
run from a worktree root: hrun wp14r3-v heavy 1800 <this file> [seed]
"""
import importlib.util
import math
import os
import sys
import time
import traceback

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
spec = importlib.util.spec_from_file_location("ttw", os.path.join(ROOT, "tests", "test_hollow_town_watch.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
X, check, ticks, load_around, set_hour = T.X, T.check, T.ticks, T.load_around, T.set_hour


def note(t):
    print("     " + t, flush=True)


def d2(a, b):
    return math.dist((a[0], a[2]), (b[0], b[2]))


def r1(v):
    return [round(c, 1) for c in v] if v is not None else None


def months(k):
    return X.s.clock.months_to_seconds(k)


def make_due(o, ahead=0.0):
    t = X.s.clock.t
    o.body.pregnant = {"father": None, "t0": round(t + ahead - months(9), 1), "due": round(t + ahead, 1)}
    sm = X.s.npcs.index.get(o.id)
    if sm is not None:
        sm["preg"] = o.body.pregnant


class Births:
    """mgr._birth wrapped: every birth noted (mother, her place, the new ids, where each child stands after it)."""

    def __init__(self):
        mgr = X.s.npcs
        self.list = []
        self.notes = []
        real = mgr._birth

        def birth(ev):
            m_ = mgr.active.get(ev.get("mother"))
            before = set(mgr.index)
            at = list(m_.pos) if m_ is not None else None
            r_ = real(ev)
            new = [k for k in mgr.index if k not in before]
            self.list.append({"tick": X.s.tick_n, "mother": ev.get("mother"), "at": at, "new": new,
                              "kid_at": [list(mgr.active[k].pos) if k in mgr.active else None for k in new],
                              "mother_active": m_ is not None})
            return r_
        mgr._birth = birth
        real_notify = X.s.notify

        def notify(kind, text, extra=None):
            if kind == "birth":
                self.notes.append(text)
            return real_notify(kind, text, extra)
        X.s.notify = notify

    def of(self, nid):
        return [b for b in self.list if b["mother"] == nid]

    def close(self):
        try:
            del X.s.npcs._birth
        except AttributeError:
            pass
        try:
            del X.s.notify
        except AttributeError:
            pass


def gspot(x, z, r=2):
    from sentient.ai import nav
    s = X.s
    c = nav.nearest_ground(s.world, x, z, radius=r)
    if c is None:
        return None
    sf = nav.surface(s.world, *c)
    return [c[0] + 0.5, (sf if sf is not None else c[1]) + 0.01, c[2] + 0.5]


def places(hive):
    """(in the pad outside the walls, clear of every hive and pad, just inside the pad's edge, just outside it)."""
    s, H = X.s, X.H
    from sentient.hollow import route as RT
    cx, cz = hive["x"] + 0.5, hive["z"] + 0.5
    for k in range(16):
        a = k * math.pi / 8 + 0.2
        dx, dz = math.cos(a), math.sin(a)
        r_out = None
        for r in range(6, 200):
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
        if qp is None or H.inside(hive, qp, 0.0) or RT.minor_hive(H, qp) is not hive:
            continue
        e_in = e_out = None
        for r2x in range(2 * (r_out + 1), 2 * (r_out + 40)):
            r2 = r2x / 2.0
            q2 = gspot(cx + dx * r2, cz + dz * r2, r=0)
            if q2 is None:
                continue
            if RT.minor_hive(H, q2) is not None:
                e_in = q2
            elif e_in is not None:
                e_out = q2
                break
        qc = None
        for r2 in range(r_out + 12, r_out + 45):
            q2 = gspot(cx + dx * r2, cz + dz * r2)
            if q2 is not None and RT.minor_hive(H, q2) is None and not H.inside(hive, q2, RT.MINOR_PAD + 3.0):
                qc = q2
                break
        if qc is None:
            continue
        return qp, qc, e_in, e_out
    return None, None, None, None


def a_woman(exclude=(), most=600):
    k = 0
    while True:
        for o in T.young_folk(400, exclude=exclude):
            if o.sex == "f" and not o.sleeping and 18.5 <= o.age <= 45 and not o.body.pregnant:
                return o
        if k >= most:
            return None
        ticks(20)
        k += 20


def bring_woman(q, exclude=()):
    """A woman of the world in the world, set down at q: one about, else one out of the world brought in at q."""
    o = a_woman(exclude=exclude, most=0)
    if o is not None:
        T.stand_at(o, q)
        return o
    mgr = X.s.npcs
    for nid, sm in list(mgr.index.items()):
        if nid in mgr.active or nid in exclude or not sm.get("alive") or sm.get("ax") or sm.get("sex") != "f":
            continue
        if not (19.0 <= float(sm.get("age") or 0) <= 44.0) or sm.get("preg") or sm.get("party") or sm.get("exp"):
            continue
        if sm.get("state") in ("capsule", "dead") or sm.get("travel") or sm.get("pinned") or sm.get("resume"):
            continue
        if sm.get("display") or sm.get("species"):
            continue
        o = mgr.activate(nid, at=list(q))
        if o is not None:
            T.stand_at(o, q)
            return o
    return None


def home_of(o):
    s = X.s
    hk = (o.d.get("home") or {}).get("key") if isinstance(o.d.get("home"), dict) else o.d.get("home")
    e_ = s.townreg.by_key.get(hk) if hk else None
    t_ = s.town_by_id.get(o.town) or {}
    return [(e_["x0"] + e_["x1"]) / 2.0, e_["y"], (e_["z0"] + e_["z1"]) / 2.0] if e_ else [t_.get("x", o.pos[0]), 64,
                                                                                         t_.get("z", o.pos[2])]


def stand(o, q):
    o.pos, o.vel = list(q), [0.0, 0.0, 0.0]
    o.sleeping = False
    o.sitting = None


def calm(o):
    o.mind.emotions["fear"] = 0.0
    (o.d.get("hw") or {}).pop("fear", None)


def until_look_soon(lo=3, hi=6):
    n = 0
    while not (lo <= (T.look_ahead(X.s.clock.t) or 99) <= hi) and n < 220:
        ticks(1)
        n += 1


def through_look(o, q, most=130, hold=True, home=None):
    """Tick (holding o at q) until a five-second look has passed and one tick more: True if one did.  home: chunks loaded
    just before the look (a child whose home is not loaded is never brought into the world)."""
    for i in range(most):
        if hold:
            stand(o, q)
            calm(o)
        if home is not None and T.look_ahead(X.s.clock.t, 2) is not None:
            load_around(X.s.world, home[0], home[2], 1)
        ticks(1)
        if T.looked(X.s.clock.t):
            if hold:
                stand(o, q)
            ticks(1)
            return True
    return False


def taken(o):
    return bool(o.d.get("ahold") or o.d.get("taken") or o.d.get("beam") or o.d.get("tether"))


def va_travel(B):
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    from sentient.hollow import route as RT
    T.to_start_town()
    ticks(200)
    hive = H.nearest_hive(p.pos[0], p.pos[2])
    hive["visited"] = True
    X.minor_hive = hive
    mom = a_woman()
    if not check(mom is not None, "VA: a woman of the town in the world"):
        return
    p.party = [x for x in (p.party or []) if x != mom.id] + [mom.id]
    mom.d["party"] = True
    mom.d.pop("party_wait", None)
    (mgr.index.get(mom.id) or {})["party"] = True
    mom.d["follow_commit"] = s.clock.t + 120.0
    T.stand_at(mom, [p.pos[0] + 1.5, p.pos[1], p.pos[2] + 1.0])
    make_due(mom, ahead=120.0)                          # (due on the road: two game minutes on)
    for c in list(s.creatures.items.values()):
        if c.alive and c.hostile:
            s.creatures.items.pop(c.id, None)
    plan = s.travel.plan("hive:" + hive["id"])
    s._handle(X.conn, {"t": "travel", "to": "hive:" + hive["id"]})
    if not check(s.travel.busy(), "VA: the journey to %s sets off (%s)" % (hive["name"], plan.get("reason") or plan.get("label"))):
        p.party = [x for x in p.party if x != mom.id]
        mom.d["party"] = False
        return
    s.travel.finish_now()
    at0 = list(mom.pos)
    q_ev = [ev for ev in mgr.birth_q if ev.get("mother") == mom.id]
    note("VA: arrived; the player at %s; she at %s (in the hive %s, in its pad %s; %.1f m from the player); the queued "
         "birth: %s; her pregnancy on her body: %s" % (r1(p.pos), r1(at0), bool(H.inside(hive, at0, 0.0)),
                                                      RT.minor_hive(H, at0) is not None, d2(at0, p.pos), q_ev[:1],
                                                      mom.body.pregnant))
    k0 = len(B.of(mom.id))
    places_seen, born_in = [], []
    for i in range(130):
        calm(mom)
        ticks(1)
        places_seen.append((RT.minor_hive(H, mom.pos) is not None, bool(H.inside(hive, mom.pos, 0.0))))
        for b in B.of(mom.id)[k0:]:
            if b["at"] is not None and RT.minor_hive(H, b["at"]) is not None:
                born_in.append(b)
    n_in = sum(1 for a in places_seen if a[0])
    bs = B.of(mom.id)[k0:]
    note("VA: 130 ticks after the arrival: in the hive or its pad on %d of them; births %d (%s); in a hive/pad at a "
         "birth: %d; pregnancy now %s; taken %s" % (n_in, len(bs), [(b["tick"], r1(b["at"]), [r1(k) for k in b["kid_at"]])
                                                                   for b in bs][:2], len(born_in), mom.body.pregnant,
                                                    taken(mom)))
    check(not born_in, "VA: no birth while the companion stands in the hive or its pad after the journey (births at a "
          "place in one: %d)" % len(born_in))
    if mom.body.pregnant and not taken(mom):
        qp, qc, _, _ = places(hive)
        if qc is not None:
            stand(mom, qc)
            got = through_look(mom, qc)
            bs2 = B.of(mom.id)[k0:]
            kid = bs2[-1]["kid_at"][0] if bs2 and bs2[-1]["kid_at"] else None
            check(got and len(bs2) == 1 and kid is not None and RT.minor_hive(H, kid) is None and d2(kid, mom.pos) <= 1.5,
                  "VA: ... once clear (%s) one birth (%d), the child beside her (%s, %.1f m), clear" % (
                      r1(qc), len(bs2), r1(kid), d2(kid, mom.pos) if kid else -1.0))
    p.party = [x for x in (p.party or []) if x != mom.id]
    mom.d["party"] = False
    (mgr.index.get(mom.id) or {})["party"] = False
    mom.body.pregnant = None
    (mgr.index.get(mom.id) or {})["preg"] = None


def vb_merge(B):
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    from sentient.hollow import route as RT
    hive = X.minor_hive or H.nearest_hive(p.pos[0], p.pos[2])
    load_around(s.world, hive["x"], hive["z"], 4)
    qp, qc, e_in, e_out = places(hive)
    X.places = (qp, qc, e_in, e_out)
    if not check(qp is not None and qc is not None, "VB: places by %s: in its pad %s, clear %s" % (hive["name"], qp, qc)):
        return
    p.pos = [qc[0] + 6.0, qc[1], qc[2]]
    used = set()
    for case in ("own pregnancy on her", "none on her"):
        mom = bring_woman(qc, exclude=used)
        if not check(mom is not None, "VB (%s): a woman in the world" % case):
            return
        used.add(mom.id)
        until_look_soon()
        stand(mom, qp)
        if case.startswith("own"):
            make_due(mom)
        else:
            mom.body.pregnant = None
            (mgr.index.get(mom.id) or {})["preg"] = None
        k0 = len(B.of(mom.id))
        mgr._merge_bg({"tid": None, "npcs": {}, "events": [{"kind": "birth", "mother": mom.id, "father": None,
                                                              "t": s.clock.t}]})
        q_in = len([ev for ev in mgr.birth_q if ev.get("mother") == mom.id])
        saw = through_look(mom, qp)
        held = list(B.of(mom.id)[k0:])
        on = dict(mom.body.pregnant or {})
        check(saw and not held and on and float(on.get("due", 1e18)) <= s.clock.t and not taken(mom),
              "VB (%s): a background birth merged for a mother standing in %s's pad (queued %d) waits through a look (%s): "
              "births %d; her pregnancy on her, due (%s); free %s" % (case, hive["name"], q_in, saw, len(held), on.get("due"),
                                                                       not taken(mom)))
        stand(mom, qc)
        got = through_look(mom, qc, home=home_of(mom))
        ticks(120)
        bs = B.of(mom.id)[k0:]
        kid = bs[0]["kid_at"][0] if bs and bs[0]["kid_at"] else None
        check(got and len(bs) == 1 and kid is not None and RT.minor_hive(H, kid) is None and d2(kid, bs[0]["at"]) <= 1.5,
              "VB (%s): ... once clear exactly one birth (%d after a look and 120 ticks), the child beside her, clear (%s)" % (
                  case, len(bs), r1(kid)))
        mom.body.pregnant = None
        (mgr.index.get(mom.id) or {})["preg"] = None


def vf_edge(B):
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    from sentient.hollow import route as RT
    hive = X.minor_hive
    qp, qc, e_in, e_out = getattr(X, "places", (None,) * 4)
    if not check(e_in is not None and e_out is not None, "VF: the pad's edge by %s (just in %s, just out %s; %.1f m apart)" % (
            hive["name"], e_in, e_out, d2(e_in, e_out) if e_in and e_out else -1)):
        return
    mom = bring_woman(qc)
    if not check(mom is not None, "VF: a woman in the world"):
        return
    until_look_soon()
    stand(mom, e_in)
    make_due(mom)
    k0 = len(B.of(mom.id))
    saw = through_look(mom, e_in)
    check(saw and not B.of(mom.id)[k0:] and mom.body.pregnant,
          "VF: due, just inside the pad's edge (%s; minor_hive %s): no birth through a look" % (
              r1(e_in), RT.minor_hive(H, e_in) is not None))
    stand(mom, e_out)
    got = through_look(mom, e_out, home=home_of(mom))
    bs = B.of(mom.id)[k0:]
    kid_id = bs[0]["new"][0] if bs and bs[0]["new"] else None
    kid = mgr.active.get(kid_id) if kid_id else None
    k_at = list(kid.pos) if kid is not None else None
    ticks(5)
    k_after = list(kid.pos) if kid is not None and kid.id in mgr.active else None
    check(got and len(bs) == 1 and k_at is not None and RT.minor_hive(H, k_at) is None and d2(k_at, e_out) <= 1.5 and
          k_after is not None and d2(k_after, k_at) <= 1.0,
          "VF: ... just outside it (%s): the birth (%d), the child at her place (%s), clear, and not moved in the 5 ticks "
          "after (%s)" % (r1(e_out), len(bs), r1(k_at), r1(k_after)))
    mom.body.pregnant = None
    (mgr.index.get(mom.id) or {})["preg"] = None


def vd_device(B):
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    from sentient.hollow import route as RT
    from sentient.hollow import devices as HD
    hive = X.minor_hive
    load_around(s.world, hive["x"], hive["z"], 5)
    devs = []
    for did, dev in (hive.get("devices") or {}).items():
        k = HD.KINDS.get(dev["kind"])
        if k is None or not k.holds or getattr(k, "stasis", False) or dev["kind"] in ("maw",):
            continue
        if H.devices.free_slot(dev) is None:
            continue
        devs.append((did, dev))
    mom = a_woman()
    if not check(devs and mom is not None, "VD: a device of %s with a free slot (%d) and a woman" % (hive["name"], len(devs))):
        return
    p.pos = list(T.court_cells(hive, 1)[0]) if T.court_cells(hive, 1) else p.pos
    did, dev = devs[0]
    T.stand_at(mom, p.pos)
    r_ = None
    for did_, dev_ in devs[:6]:
        r_ = H.devices.put(mom, did_, by=None, how="keeper", quiet=True)
        if r_ is None:
            did, dev = did_, dev_
            break
    if not check(r_ is None and mom.d.get("ahold"), "VD: she is put in a %s (%s)" % (dev["kind"], r_)):
        return
    make_due(mom, ahead=3.0)
    k0 = len(B.of(mom.id))
    ticks(200)                                          # (her due passes while she is held: paused)
    held_b = len(B.of(mom.id)[k0:])
    court = T.court_cells(hive, 2)
    H.devices.release(mom, "admin", spot=court[-1] if court else None)
    loose_at = list(mom.pos)
    bp = dict(mom.body.pregnant or {})
    note("VD: released from the %s at %s (inside %s, pad %s); her pregnancy %s; now %.1f" % (
        dev["kind"], r1(loose_at), bool(H.inside(hive, loose_at, 0.0)), RT.minor_hive(H, loose_at) is not None, bp,
        s.clock.t))
    births_in, looks, n_in = [], 0, 0
    for i in range(240):
        calm(mom)
        ticks(1)
        if T.looked(s.clock.t):
            looks += 1
        if RT.minor_hive(H, mom.pos) is not None:
            n_in += 1
        for b in B.of(mom.id)[k0:]:
            if b["at"] is None or RT.minor_hive(H, b["at"]) is not None:
                births_in.append(b)
    check(held_b == 0 and not births_in,
          "VD: due while held (births then %d); released loose in the hive with it past due (due %s <= now %s): no birth "
          "in the hive or its pad in 240 ticks (%d looks; in the hive/pad %d ticks; held again %s; births at a place in "
          "one: %d)" % (held_b, bp.get("due"), round(s.clock.t, 1), looks, n_in, bool(mom.d.get("ahold")), len(births_in)))
    if mom.d.get("ahold"):
        H.devices.release(mom, "admin")
    mom.body.pregnant = None
    (mgr.index.get(mom.id) or {})["preg"] = None


def hall_cells(hv, deck, n=1):
    s, H = X.s, X.H
    from sentient.ai import nav
    msg = H.plan_msg(hv) if hasattr(H, "plan_msg") else None
    halls = [hl for hl in (msg or {}).get("halls", ()) if hl.get("deck") == deck]
    out = []
    for hl in halls:
        b = hl["box"]
        c = nav.nearest_standable(s.world, int((b[0] + b[3]) / 2.0), int(b[1] + 1), int((b[2] + b[5]) / 2.0), 3)
        q = [c[0] + 0.5, c[1] + 0.02, c[2] + 0.5] if c else None
        if q is not None and H.inside(hv, q, 0.0) and H.deck_of(hv, q) == deck:
            out.append((hl["id"], q))
            if len(out) >= n:
                break
    return out


def ve_deck(B):
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    from sentient.hollow import route as RT
    hv = next((h for h in H.hives.values() if int(h.get("gen", 1) or 1) >= 2 and not h.get("dead")), None)
    if not check(hv is not None, "VE: a v2 hive"):
        return
    load_around(s.world, hv["x"], hv["z"], 5)
    spot = RT.gate_spot(H, hv)
    cells = hall_cells(hv, 1, 1)
    p.pos = list(spot)
    mom = bring_woman(spot)
    if not check(cells and mom is not None, "VE: a hall on deck 1 of %s (%s) and a woman" % (hv["name"], cells)):
        return
    p.pos = list(spot)
    q = list(cells[0][1])
    T.stand_at(mom, spot)
    until_look_soon()
    stand(mom, q)
    make_due(mom)
    k0 = len(B.of(mom.id))
    saw = through_look(mom, q)
    check(saw and not B.of(mom.id)[k0:] and mom.body.pregnant,
          "VE: due, standing in hall %s on deck 1 of %s (%s; deck %s): no birth through a look (births %d)" % (
              cells[0][0], hv["name"], r1(q), H.deck_of(hv, q), len(B.of(mom.id)[k0:])))
    mom.body.pregnant = None
    (mgr.index.get(mom.id) or {})["preg"] = None
    T.stand_at(mom, spot)


def vc_race(B):
    s, H, mgr, p = X.s, X.H, X.s.npcs, X.s.player
    from sentient.sim import background as BG
    hive = X.minor_hive or H.nearest_hive(p.pos[0], p.pos[2])
    px, pz = p.pos[0], p.pos[2]
    towns = sorted([t for t in s.towns if not t.get("destroyed")], key=lambda t: -math.hypot(t["x"] - px, t["z"] - pz))
    picked = []
    for t in towns:
        for nid in list(mgr.by_town.get(t["id"], [])):
            sm = mgr.index.get(nid)
            if sm is None or nid in mgr.active or not sm.get("alive") or sm.get("ax") or sm.get("sex") != "f":
                continue
            if not (19.0 <= float(sm.get("age") or 0) <= 44.0) or sm.get("preg"):
                continue
            if sm.get("party") or sm.get("exp") or sm.get("state") in ("capsule", "dead") or sm.get("travel"):
                continue
            if sm.get("pinned") or sm.get("resume") or sm.get("display") or sm.get("species"):
                continue
            if mgr.load_record(nid) is None:
                continue
            picked.append((t, nid))
            if len(picked) >= 2:
                break
        if len(picked) >= 2:
            break
    if not check(len(picked) >= 2, "VC: two women out of the world (%s)" % [pk[1] for pk in picked]):
        return
    for case, (t, nid) in (("taken meanwhile", picked[0]), ("control: not taken", picked[1])):
        sm = mgr.index[nid]
        now = s.clock.t
        sm["preg"] = {"father": None, "t0": round(now - 5.0 - months(9), 1), "due": round(now - 5.0, 1)}
        job = mgr._bg_job(t, 60.0, now)
        mine = [n_ for n_ in job["npcs"] if n_["id"] == nid]
        res = BG.simulate_town(job)
        evs = [e for e in res.get("events", []) if e.get("kind") == "birth" and e.get("mother") == nid]
        took = None
        ticks(20)                                       # (the job out with a worker: the world runs on a second)
        if case.startswith("taken"):
            took = H.abduct_record(hive, nid, how="raid", by=None)
        t_take = s.clock.t
        ax = mgr.index.get(nid, {}).get("ax")
        k0, n0 = len(B.of(nid)), len(B.notes)
        before = set(mgr.index)
        mgr._merge_bg(res)
        ticks(2)
        bs = B.of(nid)[k0:]
        kids = [k for k in set(mgr.index) - before if ((mgr.load_record(k) or {}).get("family") or {}).get("mother") == nid]
        rec = mgr.load_record(nid) or {}
        note("VC (%s): the job's end %.1f, the taking %.1f (event t %s); her pregnancy in the index after the merge: %s; in "
             "her record: %s" % (case, now, t_take, [e.get("t") for e in evs], mgr.index.get(nid, {}).get("preg"),
                                 (rec.get("body") or {}).get("pregnant")))
        note("VC (%s): %s of %s in the job %s; the job's birth events for her %d; taken by the Hollow %s (ax %s, stage %s); "
             "births after the merge %d (mother in the world: %s); children of hers now on record %s; her record's "
             "children %s; birth notices %s" % (
                 case, nid, t["name"], bool(mine), len(evs), took, ax, (sm.get("taken") or {}).get("stage"), len(bs),
                 [b["mother_active"] for b in bs], kids, ((rec.get("family") or {}).get("children") or [])[-2:],
                 B.notes[n0:][:2]))
        if case.startswith("taken"):
            check(not evs or not ax or not bs,
                  "VC: a background birth merged for a woman the Hollow took out of the world meanwhile (ax %s) is never "
                  "a birth to its captive (births %d; children on record %s; notices %s)" % (ax, len(bs), kids,
                                                                                          B.notes[n0:][:1]))
        else:
            check(evs and len(bs) == 1, "VC0: control - the same, not taken: one birth in her town's life (%d)" % len(bs))


SCEN = [("VA fast travel with a pregnant companion", va_travel), ("VB a background birth merged in the pad", vb_merge),
        ("VF the pad's edge", vf_edge), ("VD a loose captive past due", vd_device), ("VE a v2 hall on deck 1", ve_deck),
        ("VC the background race with a taking", vc_race)]


def main():
    import shutil
    import tempfile
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seed = int(args[0]) if args else 777
    only = [a[7:] for a in sys.argv[1:] if a.startswith("--only=")]
    from sentient.app import App
    from sentient.core import errors
    from sentient.persist import writer
    errors.reset()
    data = tempfile.mkdtemp(prefix="v_birth_")
    t0 = time.time()
    app = None
    B = None
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings["gameplay"]["autosave_minutes"] = 0
        ok, d = app.new_world({"name": "VB", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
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
        ticks(100)
        B = Births()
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
