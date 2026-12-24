"""The Hollow (sentient/hollow/, docs/hollow.md), checked end to end on the server:

  * the world option: "off" grows no hive; "always" grows hives near towns, each with its crew of aliens and 20-40% of
    its capacity already held - adult women only, every one of them without a single item (her clothes on her);
  * a hive is stamped into the chunks: every device's anchor block and its hdev tile, in chunks generated afresh and in
    chunks loaded when it was founded; the chunk payloads a browser fetches carry those tiles as the devices push them;
  * near the hive its people come into the world: aliens in their true form (designation, caste) and captives held
    exactly where their devices hold them, running nothing but the held action; the snapshots carry hold/al/cst;
  * the hard rules: nobody under eighteen and no man is ever put into a device, sent a ship or taken; taking strips
    items and money and never clothing;
  * the device panel: opened beside a device, it shows who is in it; "free" lets her out (no longer held, her record
    says so); the panel closes when the player walks away;
  * the NPC menu of a held woman offers "free" and "device" with the device's own words;
  * the hive's power failing opens the stasis pods;
  * a death in a device frees the device;
  * the Sorting Maw, end to end (audit A2, D5, F-13; decisions.md): a captive walked through it has her pockets emptied
    and a removable band closed round her left wrist (med.band, taken.band) - never a mark, nothing that hurts; the
    snapshot carries band: 1 while she is the hive's, and it comes off with her release; a glyph from an older save glows
    (mark: 1) while she is theirs, and once she is released it shows at most three game days and never as a scar; an old
    record's "scar", built here, reads as faded - in the snapshot and in the F6 inspector;
  * adults only, everywhere a hive touches (decisions.md; audit C1): the town watch's candidates for someone of 17.9 -
    a rescue at a device, a search or a fight inside the hive's reach - are never offered, while sheltering is, and a
    grown-up's are; a kin of 17.9 still searches in town;
  * walking inside marks the hive visited; travel lists every hive and refuses one never walked into;
  * everything survives a save and reload: the hives, their devices, who is held where;
  * the Tow Tether in the player's hand works as the NPC Collar does;
  * F6 "Hive here" (the message web/js/admin.js sends, with "here"): a hive founded beside the player grows exactly at
    the middle of the view - a founding job of a second or two, the game never waiting on it - and its blocks - every
    device's anchor, the gate's seal-doors - stand in the chunks that were loaded (cloned, stamped and swapped in, the
    player's own first), their versions moved on, their cached payloads dropped and the browsers told (chunks_refresh);
    its people come into the world, and nothing goes wrong; over ground somebody has changed (a block set down there: a
    chunk edited is never stamped) it is refused with a word why, and nothing of it is kept;
  * generator v2 in the world (docs/factory-design/design/layout.md 21.5): the rolled hives are v2 hives (gen 2); after a
    reload the plan's meta is derived from the seed again; every deck's devices (the kinds the game has) and seal-doors
    stand in the chunks, the bays of kinds it has not yet stay empty; routes leg by leg (the real path search, each leg in
    its budget) from the gate to a stand on every deck; one of the hive walks from the gate to a deck-3 stand by its own
    action; a captive loose on deck 3 makes for the gate and ends at the first seal-door shut between (and with the doors
    slack and open, at the gate); inside() by the rooms' boxes (the land over a deep wing is not inside); activation by
    deck (the player on deck 3: the surface's people stay out, the cap kept); an edit inside the hive survives the reload
    (the chunk is never stamped again); a hive recorded as gen 1 (an old save's) restores and stamps exactly as before;
  * nothing in the faction's own words is sexual (a scan of every string in sentient/hollow/).

    python tests/test_hollow.py [seed]
"""
import ast
import math
import os
import re
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

FAILS = []
FORBIDDEN = ("sex", "sexual", "naked", "nude", "nudity", "breast", "nipple", "genital", "erotic", "aroused", "arousal",
             "orgasm", "lust", "seduc", "undress", "strip her", "lewd", "fondl", "grope", "rape", "molest", "intercourse",
             "breed", "pregnan", "womb", "ovar", "fertil", "lingerie", "panties", "thong")
# (words that are fine: "strip" alone is the Hollow taking items; "pregnant" never appears in the faction's text)
ALLOW = ("sex ==", "sex !=", "sex\"", "target_sex", "sex)", "sex,", "\"sex\"", "sex=", "sex_chr", ".sex", "sex or")


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


class FakeWS:
    """A browser that keeps what it is sent - broadcasts too (ents, fx, hdev_state come as text).  The last 1500-3000
    messages in `sent`; every notify and chunks_refresh ever sent in `kept` (a founding job takes a few hundred ticks of
    snapshots: what the admin is told must not be cut off with them)."""
    KEEP = ("notify", "chunks_refresh")

    def __init__(self):
        self.sent = []
        self.kept = []

    def send_json(self, m):
        self.sent.append(m)
        if isinstance(m, dict) and m.get("t") in self.KEEP:
            self.kept.append(m)

    def send_text(self, t):
        import json
        try:
            m = json.loads(t)
        except ValueError:
            return
        self.sent.append(m)
        if isinstance(m, dict) and m.get("t") in self.KEEP:
            self.kept.append(m)
        if len(self.sent) > 3000:
            del self.sent[:1500]


def join(app, around=4):
    s = app.session
    s.stop()
    ws = FakeWS()
    conn = app.connect(ws)
    s._handle(conn, {"t": "join", "mature": True})
    w = s.world
    p = s.player
    cx, cz = int(p.pos[0]) >> 4, int(p.pos[2]) >> 4
    for dx in range(-around, around + 1):
        for dz in range(-around, around + 1):
            w.request(cx + dx, cz + dz)
    for dx in range(-around, around + 1):
        for dz in range(-around, around + 1):
            w.wait_chunk(cx + dx, cz + dz, 30)
    return s, conn, ws


def ticks(s, n):
    for _ in range(n):
        s._tick(0.05)


def until(s, n, cond, every=5):
    """Tick up to n times until cond() holds (checked every `every` ticks): the tick it held at, or None."""
    for i in range(n):
        s._tick(0.05)
        if i % every == 0 and cond():
            return i
    return None


def load_round(s, x, z, r=5, wait=60):
    w = s.world
    cx, cz = int(x) >> 4, int(z) >> 4
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            w.request(cx + dx, cz + dz)
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            w.wait_chunk(cx + dx, cz + dz, wait)


class Keys:
    """A path cost for PathSearch: nothing extra; through locked doors only with the key."""

    def __init__(self, key):
        self.key = key

    def __call__(self, x, y, z):
        return 0.0

    def keys(self, x, y, z):
        return self.key


def writes_digest(writes):
    """A digest of a hive's compiled writes (what the stamp puts in every chunk)."""
    import hashlib
    import json
    hh = hashlib.sha1()
    for k in sorted(writes):
        e = writes[k]
        hh.update(repr((k, sorted(e.cols), sorted(e.cells), sorted(e.blight), e.box, sorted(e.displays))).encode())
        hh.update(json.dumps(sorted(((i, t) for i, t in e.tiles), key=lambda it: it[0]), sort_keys=True).encode())
        hh.update(repr([(i, bytes(a.tobytes() if hasattr(a, "tobytes") else bytes(a)), bytes(m)) for i, a, m in e.runs]).encode())
    return hh.hexdigest()


def v2_world(s, conn, ws, h, B, nav):
    """Generator v2 in the world (layout.md 21.5): the hive's decks stamped, walked, lived in."""
    import random as _r
    from sentient.hollow import route as RT, alien_actions as AA, captive_mind as CM, stamp as ST, manager as HM
    import sentient.hollow as HL
    from sentient.ai import actions as A
    H, mgr, w, p = s.hollow, s.npcs, s.world, s.player
    hid = h["id"]
    check(int(h.get("gen", 1) or 1) == 2 and h.get("zones") and h.get("r") and h.get("extent") and h["a"].get("posts")
          and h["a"].get("spawn_by_deck") and isinstance(h.get("doors"), dict),
          "%s is a v2 hive: gen 2, its zones, reach (%.0f), extent, posts, spawn points by deck and doors in the record"
          % (hid, h.get("r") or 0))
    plan = H.plans.get(hid)
    g = RT.graph(H, h)
    check(plan is not None and plan.get("grid") is None and plan.get("portals") and g is not None and len(g.segs) > 100,
          "its plan's meta derived from the seed again after the reload (%d segments, %d portals), the grid dropped once "
          "stamped" % (len(g.segs) if g else 0, len(plan.get("portals") or ()) if plan else 0))
    # audit 3.4: the meta round-trips through pickle; a saved hive's plan and stamp from the worker (as a hive far from the
    # player gets them at load: manager._restore_later) are those the load made here, and nothing is stamped again
    import json as _json
    import pickle as _pickle
    def mj(m_):
        return _json.dumps({k_: v_ for k_, v_ in m_.items() if k_ != "stats"}, sort_keys=True, default=str)   # (stats: timings)
    meta = H.plans[hid]
    back = _pickle.loads(_pickle.dumps(meta, protocol=_pickle.HIGHEST_PROTOCOL))
    j0 = mj(meta)
    dig0 = writes_digest(H.stamper.hives[hid])
    fut = H._restore_later(h)
    t_r = until(s, 1200, lambda: not H.restoring, every=1)
    print("     (the restore: pickled back %s, from the worker %s, the writes %s)" % (mj(back) == j0, mj(H.plans[hid]) == j0,
                                                                                  writes_digest(H.stamper.hives[hid]) == dig0))
    check(mj(back) == j0 and getattr(fut, "hollow_path", None) == "process" and
          t_r is not None and mj(H.plans[hid]) == j0 and writes_digest(H.stamper.hives[hid]) == dig0,
          "audit 3.4: the plan's meta round-trips through pickle; a saved hive's plan and stamp from the worker process "
          "(%s, after %s ticks) are the load's own" % (getattr(fut, "hollow_path", None), t_r))
    g = RT.graph(H, h)
    go = h["a"]["gate_out"]
    p.pos = [go[0] + 0.5, go[1] + 0.01, go[2] + 0.5]
    load_round(s, h["x"], h["z"], r=5)
    ticks(s, 60)
    # -- every deck's devices and seal-doors stand in the chunks; the bays of kinds the game has not yet stay empty ---
    by = {}
    for dev in h["devices"].values():
        dk = RT.deck_of(h, dev["a"])
        e = by.setdefault(dk, [0, 0])
        e[1] += 1
        e[0] += int(w.get(*dev["a"]) == B.HOLLOW_DEVICE.get(dev["kind"]))
    check(set(by) >= {0, 1, 2, 3} and all(a == b for a, b in by.values()),
          "every deck's devices stand in the chunks (by deck: %s)" % {k: "%d/%d" % tuple(v) for k, v in sorted(by.items())})
    seal = [d for d in h["a"].get("doors") or () if d.get("role") not in ("gate", "pen")]
    n_cells = sum(len(d["cells"]) for d in seal)

    def door_open():
        return [d["id"] for d in seal if any(not (w.get(*c) == B.bid("hollow_door") and w.get_meta(*c) & B.DOOR_LOCKED)
                                             for c in d["cells"])]
    # (one of the hive passing through a seal-door holds it open a moment: shut and locked again behind it, never left)
    t_d = until(s, 600, lambda: not door_open(), every=1)
    check(seal and t_d is not None, "its seal-doors stand shut and locked (%d cells, %d doors; open after %s ticks: %s)"
          % (n_cells, len(seal), t_d, door_open()))
    to_world, rot = ST.transform(h, plan)
    res = plan.get("reserved") or ()
    stood = [r_ for r_ in res if w.get(*to_world(*r_["a"])) in B.DEVICE_KIND]
    check(res and not stood, "the bays of kinds the game has not yet stay empty (%d reserved, %d with a device block)"
          % (len(res), len(stood)))
    # -- routes, leg by leg, from the gate to a stand on every deck -----------------------------------------------------
    stands = {}
    for dev in sorted(h["devices"].values(), key=lambda d_: d_["id"]):
        dk = RT.deck_of(h, dev["a"])
        if dk >= 1 and dk not in stands and dev.get("stand"):
            stands[dk] = dev
    ok_r = {}
    for dk, dev in sorted(stands.items()):
        legs = RT.plan_route(H, h, (go[0] + 0.5, go[1] + 0.01, go[2] + 0.5), dev["stand"], near=1.2)
        if not legs:
            ok_r[dk] = "no route"
            continue
        pos = tuple(go)
        worst = 0
        for leg in legs:
            ps = nav.PathSearch(w, pos, leg.cell, max_nodes=leg.max_nodes, cost_fn=Keys(True), near=leg.near)
            r_ = ps.run()
            worst = max(worst, ps.expanded)
            if not r_:
                pos = None
                break
            pos = tuple(r_[-1][:3])
        ok_r[dk] = ("%d legs, worst %d" % (len(legs), worst)) if pos and math.dist(pos, dev["stand"]) <= 1.3 else \
            "failed at %s" % (pos,)
    check(len(ok_r) == 3 and all("legs" in v for v in ok_r.values()),
          "from the gate to a stand on every deck leg by leg in the world, each leg in its budget (%s)" % ok_r)
    # -- one of the hive walks from the gate to a deck-3 stand by its own action ----------------------------------------
    dev3 = stands.get(3)
    walker = None
    for nid in H.units_of(h, "wright") + H.units_of(h, "keeper") + H.units_of(h, "drone"):
        if nid in mgr.active and not mgr.active[nid].d.get("tether"):
            walker = mgr.active[nid]
            break
    if dev3 is not None and walker is not None:
        gi = h["a"]["gate_in"]
        br = mgr.brains.get(walker.id)
        if br is not None and br.current is not None:
            br.finish(mgr, interrupted=True)
        walker.pos = [gi[0] + 0.5, gi[1] + 0.01, gi[2] + 0.5]
        walker.vel = [0.0, 0.0, 0.0]
        act = AA.HollowPost(spot=list(dev3["stand"]), dur=600.0, post="post", near=1.2)
        act.interruptible = False
        # (the path nodes the walker is given a tick - the world's shared budget, npcs.PATH_BUDGET - and its legs' own)
        grants, legs_seen = {}, set()
        pb0 = mgr.path_budget

        def pb(n_, want):
            k_ = pb0(n_, want)
            if n_ is walker:
                grants[s.tick_n] = grants.get(s.tick_n, 0) + k_
            return k_
        mgr.path_budget = pb
        try:
            okw = br.switch(act, mgr) if br is not None else False

            def there():
                if getattr(act, "leg_cur", None) is not None:
                    legs_seen.add(act.leg_cur)
                return math.dist(walker.pos, [dev3["stand"][0] + 0.5, dev3["stand"][1], dev3["stand"][2] + 0.5]) < 2.0
            t_w = until(s, 2400, there, every=1)
        finally:
            mgr.path_budget = pb0
        from sentient.sim.npcs import PATH_BUDGET
        check(okw and t_w is not None, "one of the hive walks from the gate to a deck-3 stand by its own action (%s, %.0f m "
              "below; arrived after %s s of game time, %d legs)" % (dev3["kind"], h["y"] + 1 - dev3["stand"][1],
                                                                  None if t_w is None else t_w * 0.05, len(legs_seen)))
        check(grants and max(grants.values()) <= PATH_BUDGET and len(legs_seen) > 10 and
              max(lg.max_nodes for lg in legs_seen) <= RT.LEG_MAX,
              "... its legs' searches never given more than the world's %d path nodes a tick (at most %d), no leg's over %d "
              "nodes" % (PATH_BUDGET, max(grants.values() or [0]), RT.LEG_MAX))
        if br is not None and br.current is act:
            br.finish(mgr, interrupted=True)
    else:
        check(False, "a deck-3 stand and one of the hive to walk there (%s, %s)" % (dev3 and dev3["id"], walker))
    # -- a captive loose on deck 3: the first seal-door between her and the gate; with the doors open, the gate --------
    def pin(br_, act_):
        """(These checks are the route's and the escape's, not the brain's choice: a forced interrupt - a scream from a
        device nearby - may replace even an action that cannot be dropped with the game's own escape, home by a plain
        search, which cannot work from the decks (seen with PYTHONHASHSEED=13).  While her escape runs nothing replaces
        it; unpin() gives the brain back its own decide.)"""
        dec0 = br_.decide

        def dec(ctx_, force=False):
            return br_.current if br_.current is act_ else dec0(ctx_, force)
        br_.decide = dec

    def unpin(br_):
        if br_ is not None:
            br_.__dict__.pop("decide", None)
    her = None
    for nid in H.captives_of(h):
        o = mgr.active.get(nid)
        # (one held in a device or loose - not on a gallery's display stand, whose field holds her where she stands)
        if o is not None and o.alive and not o.d.get("tether") and not o.body.unconscious and not o.d.get("display") \
                and not o.d.get("crown") and not o.d.get("beam") \
                and ((o.d.get("taken") or {}).get("stage") or "held") != "gallery":
            her = o
            break
    if her is not None and dev3 is not None:
        # (the hive's own out of the way meanwhile - out of the world and off its list: a Keeper or a Sentinel near would
        # take her back the moment she is loose - this is the route's test, not theirs)
        away = list(h.get("units") or ())
        for nid in away:
            if nid in mgr.active:
                mgr.release(nid)
        h["units"] = []
        if her.d.get("ahold"):
            H.devices.release(her, "test")
        br = mgr.brains.get(her.id)
        if br is not None and br.current is not None:
            br.finish(mgr, interrupted=True)
        st3 = dev3["stand"]
        her.pos = [st3[0] + 0.5, st3[1] + 0.01, st3[2] + 0.5]
        her.vel = [0.0, 0.0, 0.0]
        tk = her.d.setdefault("taken", {"hive": hid})
        tk["stage"] = "loose"
        (mgr.index.get(her.id) or {}).setdefault("taken", {})["stage"] = "loose"
        door_cells = [tuple(c) for d in seal for c in d["cells"]]

        def at_door():
            return min(math.dist(her.pos, (c[0] + 0.5, c[1], c[2] + 0.5)) for c in door_cells) < 3.2
        her.d.pop("hollow_gate", None)
        nd0 = RT.nearest_door(H, h, her.pos, RT.CAPTIVE, to=h["a"]["gate_in"])
        act = CM.HollowEscape(mode="away")
        act.interruptible = False
        oke = br.switch(act, mgr) if br is not None else False
        pin(br, act)
        esc = []

        def esc_end():
            lc_ = getattr(act, "leg_cur", None)
            esc.append((s.tick_n, [round(v, 1) for v in her.pos], getattr(act, "phase", None), lc_ and lc_.kind,
                        len(getattr(act, "legs", None) or ()), getattr(act, "replans", 0), getattr(act, "gate", None)))
            del esc[:-6]
            return (br.current is not act) or her.d.get("hollow_gate")
        t_e = until(s, 2400, esc_end)
        unpin(br)
        ok_e = check(oke and her.d.get("hollow_gate") and at_door(),
                     "a captive loose on deck 3 makes for the gate and, the seal-doors shut, pounds on the first one between "
                     "(at %s, after %s s)" % ([round(v, 1) for v in her.pos], None if t_e is None else round(t_e * 0.05, 1)))
        if not ok_e:
            # (what she was doing: the door named at the start, the doors' state now, her last steps, what ended it)
            print("     (the first door named: %s; now: %s; hollow_gate %s; the action now %s, door %s; her last steps %s; "
                  "doors open: %s)" % (nd0, br.current.name if br.current else None, her.d.get("hollow_gate"),
                                       getattr(act, "label", None), getattr(act, "door", None), esc,
                                       [d["id"] for d in seal if RT.door_open(H, h, d["id"])]))
        if br is not None and br.current is act:
            br.finish(mgr, interrupted=True)
        # the doors slack - and given way (the sap that holds them gone: open, unlocked) - she gets to the gate
        h["doors"] = {d["id"]: {"slack": True} for d in seal}
        RT.doors_changed(H, h)
        for d in seal:
            for c in d["cells"]:
                for yy in (c[1], c[1] + 1):
                    if w.get(c[0], yy, c[2]) == B.bid("hollow_door"):
                        w.set(c[0], yy, c[2], B.bid("hollow_door"), (w.get_meta(c[0], yy, c[2]) & ~B.DOOR_LOCKED) | 4, ("hollow", "test"))
        her.pos = [st3[0] + 0.5, st3[1] + 0.01, st3[2] + 0.5]
        her.d.pop("hollow_gate", None)
        gi = h["a"]["gate_in"]
        act = CM.HollowEscape(mode="away")
        act.interruptible = False
        oke = br.switch(act, mgr) if br is not None else False
        pin(br, act)
        t_g = until(s, 3600, lambda: math.dist(her.pos, [gi[0] + 0.5, gi[1], gi[2] + 0.5]) < 3.0 or br.current is not act)
        unpin(br)
        check(oke and math.dist(her.pos, [gi[0] + 0.5, gi[1], gi[2] + 0.5]) < 3.0,
              "with the seal-doors slack and given way she runs leg by leg up the decks to the gate (at %s, after %s s)"
              % ([round(v, 1) for v in her.pos], None if t_g is None else round(t_g * 0.05, 1)))
        if br is not None and br.current is act:
            br.finish(mgr, interrupted=True)
        h["doors"] = {}
        RT.doors_changed(H, h)
        for d in seal:
            for c in d["cells"]:
                for yy in (c[1], c[1] + 1):
                    if w.get(c[0], yy, c[2]) == B.bid("hollow_door"):
                        w.set(c[0], yy, c[2], B.bid("hollow_door"), (w.get_meta(c[0], yy, c[2]) & ~4) | B.DOOR_LOCKED, ("hollow", "test"))
        # the seal-doors broken (their blocks gone - the player's pickaxe - their sap NOT slack): no door to anyone now (the
        # gate's rule, "broken, or never there: the way out is open", moved inward: layout.md 19.4).  The router reads it
        # from the world at once (no cache cleared here), and she runs up the decks to the gate
        kept = {}
        for d in seal:
            for c in d["cells"]:
                for yy in (c[1], c[1] + 1):
                    if w.get(c[0], yy, c[2]) == B.bid("hollow_door"):
                        kept[(c[0], yy, c[2])] = w.get_meta(c[0], yy, c[2])
        her.pos = [st3[0] + 0.5, st3[1] + 0.01, st3[2] + 0.5]
        her.vel = [0.0, 0.0, 0.0]
        her.d.pop("hollow_gate", None)
        shut_lg = RT.plan_route(H, h, her.pos, gi, who=RT.CAPTIVE, near=1.5)
        for cc in kept:
            w.set(cc[0], cc[1], cc[2], 0, 0, ("hollow", "test"))
        try:
            br_lg = RT.plan_route(H, h, her.pos, gi, who=RT.CAPTIVE, near=1.5)
            br_nd = RT.nearest_door(H, h, her.pos, RT.CAPTIVE, to=gi)
            act = CM.HollowEscape(mode="away")
            act.interruptible = False
            oke = br.switch(act, mgr) if br is not None else False
            pin(br, act)
            t_b = until(s, 3600, lambda: math.dist(her.pos, [gi[0] + 0.5, gi[1], gi[2] + 0.5]) < 3.0 or br.current is not act)
            unpin(br)
            check(oke and shut_lg is None and br_lg and br_nd is None and
                  math.dist(her.pos, [gi[0] + 0.5, gi[1], gi[2] + 0.5]) < 3.0,
                  "the seal-doors broken, not slack (%d blocks gone): her way out read from the world at once (shut: %s; "
                  "broken: %s legs, no door left to pound on: %s) - she runs up the decks to the gate (at %s, after %s s)"
                  % (len(kept), shut_lg, len(br_lg) if br_lg else None, br_nd, [round(v, 1) for v in her.pos],
                     None if t_b is None else round(t_b * 0.05, 1)))
            if br is not None and br.current is act:
                br.finish(mgr, interrupted=True)
        finally:
            for cc, m_ in kept.items():
                w.set(cc[0], cc[1], cc[2], B.bid("hollow_door"), m_, ("hollow", "test"))
        h["units"] = away
    else:
        check(False, "a captive to try the way out (%s)" % (her,))
    # -- inside() by deck: a deck-2 hall inside, the land over a deep wing not -----------------------------------------
    rooms = plan["rooms"]
    r2 = next((k for k, r_ in rooms.items() if r_["deck"] == 2 and r_["kind"] == "hall"), None)
    b2 = rooms[r2]["box"]
    c2 = to_world((b2[0] + b2[3]) // 2, b2[1], (b2[2] + b2[5]) // 2)
    wing = None
    for (lx, lz) in ((80, 40), (82, 30), (-20, 40), (-25, 30), (40, 78), (30, -15)):
        X, _, Z = to_world(lx, 0, lz)
        yl = w.surface_y(X, Z) if hasattr(w, "surface_y") else None
        if yl is not None:
            wing = (X + 0.5, float(yl), Z + 0.5)
            if not H.inside(h, wing):
                break
    check(H.inside(h, (c2[0] + 0.5, c2[1] + 0.01, c2[2] + 0.5)) and wing is not None and not H.inside(h, wing)
          and RT.deck_of(h, c2) == 2,
          "inside() by the rooms: deck 2's %s is inside; the land over a deep wing (%s) is not" % (r2, wing))
    # -- activation by deck: the player on deck 3 -----------------------------------------------------------------------
    from sentient.sim.npcs import MAX_ACTIVE
    p.pos = [h["x"] + 400.5, h["y"] + 40.0, h["z"] + 0.5]
    ticks(s, 60)
    lb = rooms["landing_d3"]["box"]
    lc = g.world(((lb[0] + lb[3]) // 2, -36, (lb[2] + lb[5]) // 2))
    load_round(s, lc[0], lc[2], r=3)            # (its chunks may have gone with the player - every 200 ticks: back first)
    land = None
    for lx in range(lb[0], lb[3] + 1):
        for lz in range(lb[2], lb[5] + 1):
            sg = g.seg_local((lx, -36, lz))
            if sg and sg.startswith("landing_d3") and w.get(*g.world((lx, -37, lz))) and not w.get(*g.world((lx, -36, lz))):
                land = g.world((lx, -36, lz))
                break
        if land:
            break
    p.pos = [land[0] + 0.5, land[1] + 0.01, land[2] + 0.5]
    load_round(s, land[0], land[2], r=5)
    # (everyone of the hive out of the world now: the order they would come back in, from deck 3's landing)
    order = H.activation_order(p)
    resp = set(HM.RESPONDERS)

    def deck_of_(nid):
        return RT.deck_of(h, mgr.index[nid]["pos"])
    plain = [nid for d_, nid, pos_ in order if (mgr.index.get(nid) or {}).get("hcaste") not in resp
             and g.room_at(mgr.index[nid]["pos"]) not in set(g.rooms["landing_d3"].get("sees") or ()) | {"landing_d3"}]
    first0 = next((i for i, nid in enumerate(plain) if deck_of_(nid) == 0), len(plain))
    last3 = max([i for i, nid in enumerate(plain) if deck_of_(nid) == 3] or [-1])
    n3 = sum(1 for nid in plain if deck_of_(nid) == 3)
    check(order and n3 and last3 < first0,
          "activation by deck: from deck 3's landing its people come first, the surface's last (%d in the order: %d of deck "
          "3 before the first of the surface, at %d)" % (len(order), n3, first0))
    # the cap binding: room for only a few more - deck 3's take it
    extra0 = HM.HIVE_EXTRA
    room = min(6, n3)
    HM.HIVE_EXTRA = len(mgr.active) - MAX_ACTIVE + room
    try:
        H._activation(p)
    finally:
        HM.HIVE_EXTRA = extra0
    came = [(nid, pos_) for d_, nid, pos_ in order if nid in mgr.active]
    head = [nid for d_, nid, pos_ in order[:room]]
    proom = g.room_at(p.pos)                    # (the player's hall: deck 3's landing)
    seen3 = set((g.rooms.get(proom) or {}).get("sees") or ()) | {proom}

    def why_(nid, pos_):
        """(no deck penalty - layout.md 20.4: on the player's deck, a responder, or in a hall deck 3's landing sees -
        the landings see each other up the column)"""
        if RT.deck_of(h, pos_) == 3:
            return "d3"
        if (mgr.index.get(nid) or {}).get("hcaste") in resp:
            return "responder"
        return "seen" if g.room_at(pos_) in seen3 else None
    check(len(came) == room and all(why_(nid, pos_) for nid, pos_ in came),
          "... and with the world full but for %d places, those are deck 3's, its responders' or of a hall its landing "
          "sees (from %s: %s; the order's head %s)"
          % (room, proom, [(RT.deck_of(h, pos_), (mgr.index.get(nid) or {}).get("hcaste"), why_(nid, pos_), nid in head)
                    for nid, pos_ in came], [(round(d_, 1), deck_of_(nid)) for d_, nid, pos_ in order[:room]]))
    ticks(s, 45)
    hp = [nid for nid in list(h.get("units") or ()) + list(h.get("captives") or ())]
    near = [nid for nid in hp if (mgr.index.get(nid) or {}).get("pos_valid")
            and math.hypot(mgr.index[nid]["pos"][0] - p.pos[0], mgr.index[nid]["pos"][2] - p.pos[2]) < HM.ACTIVE_R - 4]
    check(len(mgr.active) <= MAX_ACTIVE + HM.HIVE_EXTRA and all(nid in mgr.active for nid in near),
          "... and under the cap the whole hive near the player comes, every deck (%d of %d; %d active, the cap %d)"
          % (sum(1 for nid in near if nid in mgr.active), len(near), len(mgr.active), MAX_ACTIVE + HM.HIVE_EXTRA))
    # audit C1(b): someone under eighteen is never brought into the world inside a hive (a record put there by hand)
    kid = next((nid for nid, sm_ in mgr.index.items() if nid not in mgr.active and sm_.get("alive") and
                float(sm_.get("age", 30) or 30) < HL.ADULT and not sm_.get("ax") and sm_.get("state") != "capsule"), None)
    if kid is not None:
        sm_ = mgr.index[kid]
        keep = {k_: sm_.get(k_) for k_ in ("pos", "pos_valid", "ax")}
        sm_["pos"], sm_["pos_valid"], sm_["ax"] = [p.pos[0] + 1.5, p.pos[1], p.pos[2] + 0.5], True, "captive"
        h["captives"].append(kid)
        try:
            listed = any(nid == kid for d_, nid, pos_ in H.activation_order(p))
            act_kid = H.activate(kid, sm_["pos"])
        finally:
            h["captives"].remove(kid)
            for k_, v_ in keep.items():
                if v_ is None:
                    sm_.pop(k_, None)
                else:
                    sm_[k_] = v_
        check(not listed and act_kid is None and kid not in mgr.active,
              "audit C1(b): someone of %.1f inside the hive is never brought into the world there (in the order: %s)"
              % (float(sm_.get("age", 0)), listed))
    else:
        check(False, "audit C1(b): someone under eighteen to try")
    p.pos = [go[0] + 0.5, go[1] + 0.01, go[2] + 0.5]
    ticks(s, 45)


def f6_spot(s, H, p, lm, G2, SITE):
    """A spot of quiet land for F6 "Hive here" that a v2 hive of any size can take (some turn of it passes the guard)."""
    covers = {sz: G2.build_meta_and_cover(4321, "harvest", sz) for sz in ("small", "medium", "large")}
    best = None
    hives = list(H.hives.values())
    for far_t, far_h in ((160, 380), (100, 340), (60, 330)):
        for gx in range(160, s.wm.size - 160, 48):
            for gz in range(160, s.wm.size - 160, 48):
                if any(lm.column(gx + dx, gz + dz)[1] is not None for dx in (-60, 0, 60) for dz in (-60, 0, 60)):
                    continue
                if min([math.hypot(t["x"] - gx, t["z"] - gz) - t.get("r", 40) for t in s.towns] or [1e9]) < far_t or \
                        min([math.hypot(h_["x"] - gx, h_["z"] - gz) for h_ in hives] or [1e9]) < far_h:
                    continue
                d_ = math.hypot(gx - p.pos[0], gz - p.pos[2])
                if best is not None and d_ >= best[0]:
                    continue
                y = int(round(lm.column(gx, gz)[0]))
                ok = True
                for sz, cv in covers.items():
                    if not any(SITE.run_iter(SITE.here_reason2(s, gx, gz, y, rot, cv["extent"], cv["cover"], hives)) is None
                               for rot in range(4)):
                        ok = False
                        break
                if ok:
                    best = (d_, gx, gz)
        if best is not None:
            break
    return best


def keeper_orders():
    """A free Keeper's choice among the Cantor's orders (alien_mind._keeper; no world: stand-ins for the hive's people).
    In a v2 hive the vital floor's ("failing": to recovery, boundary 4) first, however long the others have waited and
    however often the floor renewed its own; among the rest none waits for good (age counts from when it was first
    posted); a v1 hive keeps the nearest first."""
    from sentient.hollow import alien_mind as AM, alien_actions as AA

    class Took(Exception):
        pass

    class P_:
        def __init__(self, nid, pos):
            self.id, self.pos, self.alive, self.d = nid, list(pos), True, {}

    class Ctx_:
        def __init__(self, people):
            self.active = {q.id: q for q in people}

    class H_:
        def deck_of(self, hive, pos):
            yl = pos[1] - hive["y"]
            return 0 if yl >= -3 else 1 if yl >= -15 else 2 if yl >= -26 else 3

        def inside(self, hive, pos, pad=0.0):
            return True

    keeper = P_("k1", (0.0, 51.0, 0.0))                      # deck 1
    near20 = P_("fail", (20.0, 51.0, 0.0))
    far60 = P_("rest", (60.0, 51.0, 0.0))
    far150 = P_("old", (150.0, 51.0, 0.0))
    near10 = P_("new", (10.0, 51.0, 0.0))

    def pick(orders, people, now, gen=2):
        hive = {"id": "h1", "gen": gen, "x": 0, "z": 0, "y": 64, "orders": orders}

        def add(score, cls, text, **kw):
            if cls is AA.HollowOrder:
                raise Took(kw.get("target"))
        try:
            AM._keeper(H_(), Ctx_(people + [keeper]), keeper, hive, {}, {"obey": 0.5, "tend": 0.5}, None, {"loose": []},
                       True, now, add, None, None)
        except Took as e:
            return e.args[0]
        return None
    now = 5000.0
    rows = []
    for age in (0, 300, 600, 700, 900, 1100):
        # (the floor's order first posted long ago, renewed by ask() 10 s ago - and a routine one waiting `age`)
        orders = [{"id": "rest", "to": "h1:loom:1", "why": "rested", "t": now - age},
                  {"id": "fail", "to": "h1:cradle:1", "why": "failing", "t": now - 10.0, "t0": now - 1150.0}]
        rows.append((age, pick(orders, [near20, far60], now)))
        orders = [{"id": "rest", "to": "h1:loom:1", "why": "rested", "t": now - age},
                  {"id": "fail", "to": "h1:cradle:1", "why": "failing", "t": now - 10.0}]
        rows.append((age, pick(orders, [P_("fail", (120.0, 29.0, 0.0)), P_("rest", (5.0, 51.0, 0.0))], now)))
    old_first = pick([{"id": "new", "to": "h1:loom:1", "why": "rested", "t": now - 5.0},
                      {"id": "old", "to": "h1:loom:2", "why": "gallery", "t": now - 700.0}], [far150, near10], now)
    fresh = pick([{"id": "new", "to": "h1:loom:1", "why": "rested", "t": now - 5.0},
                  {"id": "old", "to": "h1:loom:2", "why": "gallery", "t": now - 60.0}], [far150, near10], now)
    v1 = pick([{"id": "rest", "to": "h1:loom:1", "why": "rested", "t": now - 5.0},
               {"id": "fail", "to": "h1:cradle:1", "why": "failing", "t": now - 5.0}], [near20, P_("rest", (8.0, 51.0, 0.0))],
              now, gen=1)
    check(all(t_ == "fail" for a_, t_ in rows) and old_first == "old" and fresh == "new" and v1 == "rest",
          "the Keepers' orders in a v2 hive: the vital floor's first whatever the others have waited (0-1100 s) and "
          "wherever she is (%s); none waits for good - a gallery order 150 m off waited 700 s comes before a fresh one 10 m "
          "off (%s; waited 60 s: %s); a v1 hive keeps the nearest first (%s)"
          % (sorted(set(t_ for a_, t_ in rows)), old_first, fresh, v1))


def strings_of(path):
    """Every string literal in a Python file (docstrings and comments are not lines anyone says, but strings are)."""
    with open(path, "r", encoding="utf-8") as f:
        tree = ast.parse(f.read())
    docs = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(getattr(first, "value", None), ast.Constant):
                docs.add(id(first.value))          # (docstrings state the rules; they are not said by anyone)
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs:
            out.append(node.value)
    return out


def scan_words():
    bad = []
    d = os.path.join(ROOT, "sentient", "hollow")
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".py"):
            continue
        for s_ in strings_of(os.path.join(d, fn)):
            low = s_.lower()
            if len(low) < 4 or low.isidentifier():
                continue                  # (a key or a name in the code - "pregnant", "sex" - is not a line anyone says)
            for w in FORBIDDEN:
                if re.search(r"\b" + re.escape(w), low):
                    if w == "sex" and (len(low) < 12 or "sexual" not in low and " sex " not in " %s " % low):
                        continue
                    bad.append((fn, w, s_[:80]))
    return bad


def snap_of(s, nid):
    sn = [e for e in s.npcs.snapshots(s.player.pos) if e.get("id") == nid]
    return sn[0] if sn else None


def maw_bands(s, H, h, mgr, rng):
    """The Sorting Maw end to end: her pockets emptied, a band round her wrist - never a mark, no pain; the band comes off
    with her release; an older save's glyph fades within three game days of it; an old record's "scar" reads as faded.
    The player is put back where they stood (the later sections expect them there)."""
    p = s.player
    at = list(p.pos)
    try:
        _maw_bands(s, H, h, mgr, rng)
    finally:
        p.pos = at


def _maw_bands(s, H, h, mgr, rng):
    from sentient.hollow import dev_maw as MW
    from sentient.hollow import hooks as HK
    from sentient.items import items as I
    from sentient.life.memory import GAME_DAY
    from sentient.life.npc import make_npc
    p = s.player
    maw = next((d_ for d_ in h["devices"].values() if d_["kind"] == "maw"), None)
    check(maw is not None, "the hive has its Sorting Maw")      # (check() returns nothing here: the test is on maw itself)
    if maw is None:
        return
    a = maw["stand"]
    p.pos = [a[0] + 0.5, a[1] + 0.01, a[2] - 2.5]
    ticks(s, 120)
    keepers = H.units_of(h, "keeper")
    by = keepers[0] if keepers else (h.get("cantor") or h["units"][0])
    order = ("frame", "cocoon", "cradle", "berth")          # (a stasis pod's last: the power section below wants them)
    held = sorted((mgr.active[x] for x in h["captives"] if x in mgr.active and (mgr.active[x].d.get("ahold") or {}).get("kind")
                   in order), key=lambda o: order.index(o.d["ahold"]["kind"]))
    check(bool(held), "a captive in the world to walk through the Maw (%d)" % len(held))
    if not held:
        return
    n = held[0]
    H.devices.release(n, "transfer", by)
    n.inv.add(I.make("bread", 2))
    n.d.setdefault("med", {})["mark"] = True                # (an older save's glyph on her hand: the band takes its place)
    hand0 = n.body.parts["l_hand"]["pain"]
    why = MW.intake(H, h, maw, n, by)
    for i in range(200):
        s._tick(0.05)
        if (n.d.get("ahold") or {}).get("kind") != "maw" and i > 130:
            break
    med, tk = n.d.get("med") or {}, n.d.get("taken") or {}
    band = MW.band_of(h, n.id)
    check(why is None and med.get("band") == band and tk.get("band") == band and not med.get("mark")
          and not n.inv.count("bread") and n.body.parts["l_hand"]["pain"] <= hand0 + 1e-9,
          "the Maw: her pockets emptied, a band round her left wrist (%s) - never a mark, nothing that hurts (hand pain %.2f -> %.2f)"
          % (med.get("band"), hand0, n.body.parts["l_hand"]["pain"]))
    if snap_of(s, n.id) is None:                            # (led on to her first station already: go where she is)
        p.pos = [n.pos[0] + 1.2, n.pos[1], n.pos[2]]
    e = snap_of(s, n.id) or {}
    check(e.get("band") == 1 and "mark" not in e, "the snapshot: band 1 while she is the hive's, no mark (%s)"
          % {k: e.get(k) for k in ("band", "mark")})
    # a glyph an older save left on her (or a Keeper's hand where no Maw was free): glowing while she is theirs ...
    med["mark"] = True
    e = snap_of(s, n.id) or {}
    check(e.get("mark") == 1, "an older save's glyph glows while she is theirs (mark 1)")
    # ... she gets away: the band comes off with her release, and no scar is ever shown on her hand
    H.escaped(n.id, h)
    t0 = s.clock.t
    e = snap_of(s, n.id) or {}
    check(not n.d.get("taken") and not MW.band_on(n.d) and "band" not in e and e.get("mark") in (None, 1),
          "released: the band is off her wrist, and no scar on her hand (%s)" % {k: e.get(k) for k in ("band", "mark")})
    # the glyph after her release, as her record may hold it - a glyph (True) or what an older build wrote at the escape
    # ("scar"): a glyph glows on for at most three game days, a "scar" reads as faded at once - never mark 2
    seen = {}
    for mk in (True, "scar"):
        n.d["med"]["mark"] = mk
        for days in (0.5, 2.9, 3.1, 30.0):
            e2 = {}
            mgr.now = lambda t=t0 + days * GAME_DAY: t
            try:
                HK.snapshot(mgr, n, e2)
                seen[(mk, days)] = e2.get("mark")
            finally:
                del mgr.now
    want = {(True, 0.5): 1, (True, 2.9): 1, (True, 3.1): None, (True, 30.0): None,
            ("scar", 0.5): None, ("scar", 2.9): None, ("scar", 3.1): None, ("scar", 30.0): None}
    check(seen == want, "after her release a glyph glows at most three game days and a 'scar' reads as faded - never a scar "
          "shown (mark at 0.5, 2.9, 3.1, 30 days: %s)" % sorted((str(k[0]), k[1], v) for k, v in seen.items()))
    # an old record's "scar" (written by an older save), built here: faded - nothing in the snapshot or the inspector
    oid = mgr.new_id()
    d = make_npc(rng, oid, None, s.hist, sex="f", age=34.0)
    d["pos"] = [p.pos[0] + 1.5, p.pos[1], p.pos[2] + 1.5]
    d["med"] = {"mark": "scar", "plasma": 0.0}
    d["was_taken"] = {"hive": h["id"], "t": s.clock.t - 30 * GAME_DAY, "back": s.clock.t - 20 * GAME_DAY, "why": "escaped"}
    mgr._register(d)
    mgr._write(d)
    o = mgr.activate(oid, at=list(d["pos"]))
    e = snap_of(s, oid) or {}
    out = {}
    HK.detail(mgr, oid, o, out)
    check(o is not None and "mark" not in e and "mark" not in ((out.get("hollow") or {}).get("med") or {}),
          "an old record's 'scar' reads as faded: no mark in the snapshot (%s) nor in the F6 inspector" % e.get("mark"))


def minors_kept_out(s, H, h, mgr, rng):
    """Adults only, everywhere a hive touches: the town watch's candidates for someone of 17.9 never take them into a hive -
    no rescue at a device, no search or errand inside its reach or the margin past it - while sheltering and hurrying home
    are offered wherever they lead; a grown-up's all are."""
    from sentient.ai import actions as A
    from sentient.hollow import hooks as HK
    from sentient.hollow import town_watch as TW
    from sentient.life.npc import make_npc
    p = s.player
    held = next((mgr.active[x] for x in h["captives"] if x in mgr.active and mgr.active[x].d.get("ahold")), None)
    town = min(s.towns, key=lambda t: math.hypot(t["x"] - h["x"], t["z"] - h["z"]))
    inside = [h["x"] + 0.5, h["y"] + 1.0, h["z"] + 0.5]
    margin = [h["x"] + 0.5 + HK._reach(H, h) + HK.MINOR_PAD / 2.0, h["y"] + 1.0, h["z"] + 0.5]   # (past its reach, in the pad)
    in_town = [town["x"] + 0.5, 64.0, town["z"] + 0.5]
    people = {}
    for tag, age in (("minor", 17.9), ("adult", 18.0)):
        nid = mgr.new_id()
        d = make_npc(rng, nid, None, s.hist, sex="m", age=age)
        d["pos"] = [p.pos[0] + 2.0, p.pos[1], p.pos[2] + 2.0]
        mgr._register(d)
        mgr._write(d)
        people[tag] = mgr.activate(nid, at=list(d["pos"]))
    ready = all(people.values()) and held is not None
    check(ready, "a youth of 17.9, a grown-up of 18 and a held woman")
    if not ready:
        return
    watch = H.watch
    real = watch.candidates

    def offers(add_, ctx_=None):
        add_(1.0, TW.HollowFree, "I have to get her out of that thing", target=held.id)
        add_(1.0, TW.HollowSearch, "I have to find her", intent={"kind": "hollow_search", "w": 0.8, "data": {"pos": inside, "name": "Ada"}})
        add_(1.0, TW.HollowSearch, "I have to find her", intent={"kind": "hollow_search", "w": 0.8, "data": {"pos": in_town, "name": "Ada"}})
        add_(1.0, A.Investigate, "Where did that thing go?", pos=list(inside))
        add_(1.0, A.Investigate, "Where did that thing go?", pos=list(margin))
        add_(1.0, TW.HollowCurfew, "Curfew - I have to get home", pos=list(margin))
        add_(1.0, A.Shelter, "That thing is out there - I have to get inside", threat=None)
    got = {}
    try:
        watch.candidates = lambda br, ctx, n, out, add, sch: offers(add)
        for tag, o in people.items():
            out = []
            HK.human(None, mgr, o, out, lambda sc, cls, why, **kw: out.append((cls.name, kw.get("intent", {}).get("data", {}).get("pos")
                                                                               if kw.get("intent") else None)), {})
            got[tag] = out
    finally:
        watch.candidates = real
    names = {tag: [c[0] for c in v] for tag, v in got.items()}
    check(names["minor"] == ["hollow_search", "hollow_curfew", "shelter"] and got["minor"][0][1] == in_town,
          "someone of 17.9: no rescue at a device, no search or errand inside the hive or its margin - a search in town, home "
          "before the curfew and shelter (%s)" % names["minor"])
    check(names["adult"] == ["hollow_free", "hollow_search", "hollow_search", "investigate", "investigate", "hollow_curfew", "shelter"],
          "a grown-up of 18: every one of them (%s)" % names["adult"])
    check(HK.hive_near(H, inside) is h and HK.hive_near(H, margin) is h and HK.hive_near(H, in_town) is None,
          "the hive's reach and its margin: inside and the margin yes, the town no")


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 4242
    from sentient.app import App
    from sentient.ai import nav
    from sentient.ai import routes as R
    from sentient.core import errors
    from sentient.world import blocks as B
    from sentient.items import items as I
    from sentient.life.npc import NPC, make_npc
    from sentient.persist import writer
    from sentient import hollow as HL
    from sentient.hollow import devices as D
    t0 = time.time()

    # -- the words first (cheap) --------------------------------------------------------------------------------------
    bad = scan_words()
    check(not bad, "nothing sexual in any string of sentient/hollow/ (%s)" % bad[:4])
    check(set(D.KINDS) >= {"berth", "frame", "cocoon", "loom", "memory", "cradle", "organ", "dynamo", "maw", "echo", "vine",
                           "skinvat", "rest", "nexus"}, "every device kind is registered (%s)" % sorted(D.KINDS))
    check(HL.target_ok("f", 18.0) and not HL.target_ok("f", 17.9) and not HL.target_ok("m", 30) and not HL.target_ok("f", 30, False),
          "target_ok: adult women only (and only the living)")
    # found.driven: a session ticked by its caller (a test, a tool: another thread than its loop's) is driven; a tick on
    # its own loop's thread never is - not even the one under way when Session.stop() clears `running` from another
    # thread (quitting), which must keep the loop's budgets and never wait on the worker holding the session's lock
    import threading
    from sentient.hollow import found as FD

    class _Sess:
        running, thread = False, None
    fs = _Sess()
    seen_ = {}
    loop_ = threading.Thread(target=lambda: seen_.setdefault("loop", FD.driven(fs)))
    fs.thread = loop_
    loop_.start()
    loop_.join()
    never = _Sess()
    check(seen_.get("loop") is False and FD.driven(fs) is True and FD.driven(never) is True,
          "found.driven: the loop's own tick keeps its budgets though `running` was just cleared (%s); a caller's tick, "
          "and a session whose loop never started, wait for the worker (%s, %s)"
          % (seen_.get("loop"), FD.driven(fs), FD.driven(never)))
    keeper_orders()

    data = tempfile.mkdtemp(prefix="hollow_")
    try:
        # -- the option "off": no hive ---------------------------------------------------------------------------------
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings.setdefault("gameplay", {})["autosave_minutes"] = 0
        app.new_world({"name": "HollowOff", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "off"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        s, conn, ws = join(app, around=2)
        ticks(s, 200)
        check(s.hollow.rolled and not s.hollow.hives, "the option 'off': rolled, and no hive grew")
        app.unload()

        # -- "always": hives grow ----------------------------------------------------------------------------------
        app.new_world({"name": "Hollow", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        s, conn, ws = join(app, around=2)
        H = s.hollow
        mgr = s.npcs
        for i in range(2400):
            s._tick(0.05)
            if H.rolled and not getattr(H, "_found_q", None) and not H.jobs and i > 60:
                break
        check(len(H.hives) >= 1, "the option 'always': %d hive(s) grew" % len(H.hives))
        check(all(int(h_.get("gen", 1) or 1) == 2 for h_ in H.hives.values()), "they are generator v2's hives (gen 2)")
        # audit 3.4: the roll's founding ran its plan and its compile in the Hollow's worker process (the world makes its
        # chunks in processes) - pickled both ways, not quietly in a thread
        grew = [e for e in H.found_log if e.get("grew")]
        check(grew and all(any(st == "build" and str(pth).endswith("process") for st, pth in e["paths"]) and
                           ("compile", "process") in e["paths"] for e in grew),
              "audit 3.4: founding ran in the worker process, its plan and stamp pickled both ways (%s)"
              % [(e["hid"], e["paths"]) for e in grew])
        if not H.hives:
            raise RuntimeError("no hive")
        for h in H.hives.values():
            units = [mgr.index[x] for x in h["units"] if x in mgr.index]
            castes = {}
            for u in units:
                castes[u.get("hcaste")] = castes.get(u.get("hcaste"), 0) + 1
            want = HL.CREW[h["size"]]
            check(castes == {k: v for k, v in want.items() if v}, "%s (%s, %s): its crew %s" % (h["id"], h["size"], h["doctrine"], castes))
            pens = [p_ for p_ in h["pens"] if p_.get("cells")]
            cap = H.devices.capacity(h) + 3 * len(pens)             # (three a pen: docs/hollow.md, the blueprint's SLOTS)
            caps = H.captives_of(h)
            check(0.15 * cap <= len(caps) <= 0.45 * cap + 1, "%s: %d held of a capacity of %d (20-40%%)" % (h["id"], len(caps), cap))
            from sentient.hollow import cantor as CANTOR, hive_gen as HG, alien_actions as AA
            kept = [x for x in caps if ((mgr.index.get(x) or {}).get("taken") or {}).get("stage") != "gallery"]
            check(HL.PEN_ROOM == HG.SLOTS["pen"] == AA.PEN_ROOM == 3 and all(HL.pen_room(p_) == 3 for p_ in pens)
                  and H.capacity_of(h) == cap and CANTOR._capacity_left(H, h) == cap - len(kept),
                  "%s: one pen capacity everywhere - the blueprint, the prefill, the Cantor's takings, the Keepers (%d pens of 3; "
                  "%d left)" % (h["id"], len(pens), CANTOR._capacity_left(H, h)))
            ok_people = True
            no_items = True
            for nid in caps:
                rec = mgr.load_record(nid)
                if not HL.target_ok(rec.get("sex"), rec.get("age")):
                    ok_people = False
                inv = (rec.get("inv") or {}).get("slots") or []
                if any(it and not str(it.get("k", "")).startswith("cloth:") for it in inv) or (rec.get("wallet") or 0) > 0:
                    no_items = False
            check(ok_people, "%s: every captive is an adult woman" % h["id"])
            check(no_items, "%s: no captive carries an item or a coin" % h["id"])
            held = sum(1 for dev in h["devices"].values() for o in dev["occ"] if o)
            kinds = {dev["kind"] for dev in h["devices"].values() if any(dev["occ"])}
            check(held >= len(caps) * 0.6, "%s: most of them are held in devices (%d)" % (h["id"], held))
            check(len(kinds) >= 5, "%s: held in many kinds of device (%s)" % (h["id"], sorted(kinds)))

        h = H.hives[sorted(H.hives)[0]]
        p = s.player
        p.body.immortal = True
        # -- to the hive ------------------------------------------------------------------------------------------------
        p.pos = [h["x"] + 0.5, h["y"] + 1.0, h["z"] + 0.5]
        cx, cz = int(p.pos[0]) >> 4, int(p.pos[2]) >> 4
        for dx in range(-5, 6):
            for dz in range(-5, 6):
                s.world.request(cx + dx, cz + dz)
        for dx in range(-5, 6):
            for dz in range(-5, 6):
                s.world.wait_chunk(cx + dx, cz + dz, 60)
        ticks(s, 300)
        shown = 0
        blocks = 0
        for dev in h["devices"].values():
            a = dev["a"]
            if s.world.get(*a) == B.HOLLOW_DEVICE.get(dev["kind"]):
                blocks += 1
            t = s.world.get_tile(*a)
            if t and t.get("type") == "hdev" and t.get("dev") == dev["id"] and t.get("occ") == dev["occ"]:
                shown += 1
        check(blocks == len(h["devices"]), "every device's anchor block is in the world (%d of %d)" % (blocks, len(h["devices"])))
        check(shown == len(h["devices"]), "every device's hdev tile shows who is in it (%d of %d)" % (shown, len(h["devices"])))
        # the chunk payloads a browser fetches carry those tiles (chunk.client_tile), field for field as the devices push them
        import json
        import struct
        from sentient.world.chunk import CS as _CS, H as _CH
        paid = 0
        for dev in h["devices"].values():
            a = dev["a"]
            pay = s.world.client_payload(a[0] >> 4, a[2] >> 4, wait=1.0)
            if not pay:
                continue
            tl = struct.unpack_from("<4siiII", pay, 0)[4]
            off = struct.calcsize("<4siiII") + _CS * _CS * _CH * 3
            t = json.loads(pay[off:off + tl].decode("utf-8")).get(str((((a[0] & 15) << 4) | (a[2] & 15)) * _CH + a[1]))
            if t and t.get("type") == "hdev" and t == json.loads(json.dumps(s.world.get_tile(*a))) and t.get("dev") == dev["id"]:
                paid += 1
        check(paid == len(h["devices"]), "the chunk payloads carry every device's tile as the devices push it (%d of %d)"
              % (paid, len(h["devices"])))
        check(h.get("visited"), "walking inside the hive marks it visited")
        act_units = [mgr.active[x] for x in h["units"] if x in mgr.active]
        act_held = [mgr.active[x] for x in h["captives"] if x in mgr.active and mgr.active[x].d.get("ahold")]
        check(len(act_units) >= len(h["units"]) * 0.7, "its people come into the world (%d of %d aliens)" % (len(act_units), len(h["units"])))
        check(len(act_held) >= 5, "and the women it holds (%d)" % len(act_held))
        pinned_ok = all(math.dist(n.pos, n.d["ahold"]["at"]) < 0.05 for n in act_held)
        check(pinned_ok, "every held woman is exactly where her device holds her")
        acts = {(mgr.brains[n.id].current.name if mgr.brains.get(n.id) and mgr.brains[n.id].current else None) for n in act_held}
        check(acts == {"hollow_held"}, "and does nothing but the held action (%s)" % acts)
        ents = [m for m in ws.sent if m.get("t") == "ents"]
        last = ents[-1]["list"] if ents else []
        snap_held = [e for e in last if e.get("hold")]
        snap_al = [e for e in last if e.get("al")]
        okh = bool(snap_held) and all(set(("k", "m", "sg", "sa", "ey", "at", "f", "s")) <= set(e["hold"]) and e.get("pose") == "hold"
                                      for e in snap_held)
        check(okh, "the snapshot carries hold {k m sg sa ey at f s} for the held (%d)" % len(snap_held))
        check(bool(snap_al) and all(e.get("cst") and e.get("name") for e in snap_al), "and al/cst/designation for aliens (%d)" % len(snap_al))
        app_true = [n.appearance() for n in act_units if (n.d.get("hollow") or {}).get("form") == "true"]
        check(bool(app_true) and all(a.get("alien", {}).get("caste") and a.get("glow") for a in app_true),
              "a true form's appearance carries 'alien' and 'glow'")

        # -- the hard rules ----------------------------------------------------------------------------------------
        frame = next((d for d in h["devices"].values() if d["kind"] == "frame" and not all(d["occ"])), None) or \
            next(d for d in h["devices"].values() if d["kind"] == "berth" and not all(d["occ"]))
        rng = __import__("random").Random(5)
        sp = frame["stand"]
        man = mgr.new_id()
        d = make_npc(rng, man, None, s.hist, sex="m", age=30.0)
        d["pos"] = [sp[0] + 0.5, sp[1] + 0.01, sp[2] + 0.5]
        mgr._register(d)
        mgr._write(d)
        girl = mgr.new_id()
        d2 = make_npc(rng, girl, None, s.hist, sex="f", age=16.0)
        d2["pos"] = [sp[0] + 0.5, sp[1] + 0.01, sp[2] + 0.5]
        mgr._register(d2)
        mgr._write(d2)
        nm = mgr.activate(man, at=[sp[0] + 0.5, sp[1] + 0.01, sp[2] + 0.5])
        ng = mgr.activate(girl, at=[sp[0] + 0.5, sp[1] + 0.01, sp[2] + 0.5])
        check(nm is not None and ng is not None, "a man and a girl of sixteen stand beside a device")
        if nm is not None and ng is not None:
            r1 = H.devices.put(nm, frame["id"])
            r2 = H.devices.put(ng, frame["id"])
            check(r1 and r2 and not nm.d.get("ahold") and not ng.d.get("ahold"), "neither can be put into it (%s / %s)" % (r1, r2))
            check(H.devices.put_record(girl, frame["id"]) is not None or ng.d.get("ahold") is None,
                  "nor out of the world")
            check(not H.ufo_check(man)["ok"] and not H.ufo_check(girl)["ok"], "no ship is sent for either (%s / %s)" %
                  (H.ufo_check(man)["why"], H.ufo_check(girl)["why"]))
            check(H.take(nm) is None and H.take(ng) is None and not nm.d.get("taken") and not ng.d.get("taken"),
                  "neither can be taken")
        # a woman with things in her pockets: stripped, clothes kept
        woman = mgr.new_id()
        d3 = make_npc(rng, woman, None, s.hist, sex="f", age=31.0)
        mgr._register(d3)
        mgr._write(d3)
        nw = mgr.activate(woman, at=[sp[0] + 0.5, sp[1] + 0.01, sp[2] + 0.5])
        if nw is not None:
            nw.inv.add(I.make("bread", 2))
            nw.inv.add(I.make("knife", 1)) if I.get("knife") else None
            nw.wallet = 37.5
            outfit = dict(nw.outfit)
            k = H.strip(nw, None)
            left = [it for it in nw.inv.slots if it and not str(it.get("k", "")).startswith("cloth:")]
            check(k >= 1 and not left and nw.wallet == 0 and nw.outfit == outfit, "the strip takes every item and the purse, "
                                                                                      "and never her clothes")
            r = H.devices.put(nw, frame["id"])
            check(r is None and nw.d.get("ahold") and nw.d["ahold"]["dev"] == frame["id"], "an adult woman can be put in (%s)" % r)
            ticks(s, 60)
            check(math.dist(nw.pos, nw.d["ahold"]["at"]) < 0.05 and mgr.brains[woman].current.name == "hollow_held",
                  "pinned in the device, held")
            # the NPC menu: free and device, in the device's words
            p.pos = [sp[0] + 0.5, sp[1] + 0.01, sp[2] + 1.5]
            ws.sent.clear()
            s._handle(conn, {"t": "npc_interact", "id": woman})
            mm = [m for m in ws.sent if m.get("t") == "npc_menu"]
            s._handle(conn, {"t": "npc_bye"})               # (the window shut again: the world goes on)
            check(bool(mm) and "free" in mm[-1]["menu"] and "device" in mm[-1]["menu"] and (mm[-1].get("labels") or {}).get("free"),
                  "her menu offers 'free' and 'device' (%s)" % ((mm[-1].get("labels") if mm else None),))
            # the device panel
            ws.sent.clear()
            s._handle(conn, {"t": "hdev_open", "pos": frame["a"]})
            op = [m for m in ws.sent if m.get("t") == "hdev_open"]
            vals = (op[-1].get("vals") or {}) if op else {}
            okp = bool(op) and op[-1]["kind"] == frame["kind"] and op[-1].get("pv") == 2 and \
                (vals.get("h.who") or {}).get("name") == nw.name and (vals.get("a.free") or {}).get("en") is True
            check(okp, "the device panel shows her and offers to free her")
            slot = next(i for i, o in enumerate(frame["occ"]) if o == woman)
            s._handle(conn, {"t": "hdev_act", "pos": frame["a"], "a": "free", "slot": slot})
            check(not nw.d.get("ahold") and frame["occ"][slot] is None and (nw.d.get("taken") or {}).get("stage") != "held",
                  "freed: out of the device, which is empty again, and her record knows it")
            p.pos = [sp[0] + 40.5, sp[1] + 6.0, sp[2] + 0.5]
            ws.sent.clear()
            ticks(s, 40)
            check(any(m.get("t") == "hdev_close" for m in ws.sent), "walking away closes the panel")
            # death in a device frees the device
            r = H.devices.put(nw, frame["id"])
            if r is None:
                slot = nw.d["ahold"]["slot"]
                mgr._death(nw, "test")
                check(frame["occ"][slot] is None and not nw.d.get("ahold"), "a death in a device frees it")

        # -- the Sorting Maw: a band, never a mark; old glyphs fade; an old scar reads as faded -------------------------
        maw_bands(s, H, h, mgr, rng)
        # -- adults only: the town watch never sends anyone under eighteen into a hive --------------------------------
        minors_kept_out(s, H, h, mgr, rng)

        # -- power failure opens the stasis pods ------------------------------------------------------------------
        berths = [d_ for d_ in h["devices"].values() if d_["kind"] == "berth" and any(d_["occ"])]
        held_b = [o for d_ in berths for o in d_["occ"] if o]
        if held_b:
            h["power"] = 0.04
            H.devices.power_fail(h)
            check(all(not o for d_ in berths for o in d_["occ"]), "the power fails: every stasis pod opens (%d women)" % len(held_b))
            h["power"] = 1.0

        # -- travel and the map --------------------------------------------------------------------------------------
        pl = s.travel.places()
        hp = [x for x in pl if x.get("kind") == "hive"]
        check(len(hp) == len(H.hives) and all("visited" in x for x in hp), "travel lists every hive (%d)" % len(hp))
        others = [hid for hid in H.hives if not H.hives[hid].get("visited")]
        if others:
            plan = s.travel.plan("hive:" + others[0])
            check(not plan.get("ok") and "never set foot" in (plan.get("reason") or ""), "a hive never walked into is refused (%s)" %
                  plan.get("reason"))
        code, body, kind = s.http_get("hollow/ufos", {})
        check(code == 200 and isinstance(body.get("list"), list), "GET /api/hollow/ufos answers")

        # -- the Tow Tether works as the NPC Collar does ----------------------------------------------------------
        p.inv.slots[8] = I.make("hollow_tether")
        p.hotbar = 8
        town_w = [o for o in mgr.active.values() if o.alive and not HL.is_hollow(o) and not o.d.get("ahold") and not o.d.get("taken")
                  and o.age >= 18 and o.id != woman]
        if town_w:
            o = town_w[0]
            p.pos = [o.pos[0] + 1.0, o.pos[1], o.pos[2]]
            s._handle(conn, {"t": "collar", "id": o.id})
            check(bool(o.d.get("collar")) and o.d["collar"].get("k") == "hollow_tether" and p.leash == o.id,
                  "the player's Tow Tether goes on like the NPC Collar (and is remembered as the tether)")
            s._handle(conn, {"t": "collar", "id": o.id})
            check(not o.d.get("collar"), "and comes off again")
        al = next((n for n in act_units if (n.d.get("hollow") or {}).get("form") == "true"), None)
        if al is not None:
            p.pos = [al.pos[0] + 1.0, al.pos[1], al.pos[2]]
            s._handle(conn, {"t": "collar", "id": al.id})
            check(not al.d.get("collar"), "it won't close on one of the Hollow")

        # -- an old save's hive: a v1 hive (gen 1) founded the old way, to be restored and stamped exactly so -----------
        import random as _rnd
        hv1 = None
        for t_ in sorted([t_ for t_ in s.towns if not t_.get("destroyed")], key=lambda t_: math.hypot(t_["x"] - h["x"], t_["z"] - h["z"]))[-12:]:
            hv1 = H.found_hive(t_, _rnd.Random(3), "harvest", "small", why="admin", gen=1)
            if hv1 is not None:
                break
        check(hv1 is not None and "gen" not in hv1 and H.plans[hv1["id"]].get("blocks") is not None,
              "a v1 hive (gen 1, as an old save holds) can still be founded: no 'gen' in its record, v1's plan")
        dig1 = writes_digest(H.stamper.hives[hv1["id"]]) if hv1 is not None else None
        # -- an edit inside the v2 hive (a block of its deck 1 changed by the player): the chunk is never stamped again --
        sp1 = (h["a"].get("spawn_by_deck") or [[], []])[1][0]
        load_round(s, sp1[0], sp1[2], r=1)
        edit = (sp1[0], sp1[1] - 1, sp1[2])
        cob = B.bid("cobblestone")
        edited = s.world.set(edit[0], edit[1], edit[2], cob, 0, ("player", p.id))
        # -- save and reload ----------------------------------------------------------------------------------------
        before = {nid: (H.devices.get(rec_dev)[1] or {}).get("id") for nid, rec_dev in
                  ((nid, (mgr.load_record(nid) or {}).get("ahold", {}).get("dev")) for nid in h["captives"]) if rec_dev}
        name = s.meta["name"]
        nh = len(H.hives)
        app.unload()
        app.load_world(name)
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.1)
        s, conn, ws = join(app, around=3)
        H = s.hollow
        mgr = s.npcs
        h = H.hives.get(h["id"])
        check(h is not None and len(H.hives) == nh, "after a reload: every hive is back")
        after = {nid: (mgr.load_record(nid) or {}).get("ahold", {}).get("dev") for nid in before}
        same = sum(1 for nid in before if before[nid] == after.get(nid))
        check(same == len(before), "everyone held is held in the same device (%d of %d)" % (same, len(before)))
        occ_ok = all(dev["occ"][(mgr.load_record(nid) or {}).get("ahold", {}).get("slot", 0)] == nid for nid in before
                     for dev in [H.devices.get(before[nid])[1]] if dev is not None)
        check(occ_ok, "and every device names who is in it")
        ticks(s, 200)
        if hv1 is not None:
            hv1b = H.hives.get(hv1["id"])
            check(hv1b is not None and "gen" not in hv1b and H.plans[hv1["id"]].get("blocks") is not None and
                  writes_digest(H.stamper.hives[hv1["id"]]) == dig1,
                  "the v1 hive restores as v1 (no 'gen', v1's plan) and its stamp is exactly what it was")
        load_round(s, edit[0], edit[2], r=1)
        check(edited and s.world.get(*edit) == cob, "an edit inside the v2 hive survives the reload: the chunk it touched is "
              "never stamped again")
        v2_world(s, conn, ws, h, B, nav)

        # -- F6 "Hive here" (web/js/admin.js): a hive founded at the middle of the view beside the player - the same
        # message the button sends - is stamped at once into the chunks already loaded there (stamp.stamp_loaded) ------
        p = s.player
        p.body.immortal = True
        w = s.world
        lm = R.landmap(s.wm)
        from sentient.hollow import hive_gen2 as G2, site as SITE
        spot = f6_spot(s, H, p, lm, G2, SITE)              # quiet land a v2 hive of any size can take, away from the rest
        check(spot is not None, "F6: a quiet stretch of land for a hive (%s)" % (spot,))
        if spot is not None:
            hx, hz = spot[1], spot[2]
            p.pos = [hx - 44.5, float(lm.height(hx - 44, hz)) + 1.0, hz + 0.5]           # the player, beside it
            for dx in range(-4, 5):
                for dz in range(-4, 5):
                    w.request((hx >> 4) + dx, (hz >> 4) + dz)
            for dx in range(-4, 5):
                for dz in range(-4, 5):
                    w.wait_chunk((hx >> 4) + dx, (hz >> 4) + dz, 60)
            ticks(s, 20)
            loaded = {k: c for k, c in w.chunks.items() if not c.touched and abs(k[0] - (hx >> 4)) <= 4 and abs(k[1] - (hz >> 4)) <= 4}
            vers = {k: c.version for k, c in loaded.items()}
            for k in loaded:
                w.client_payload(k[0], k[1], wait=0)           # (a browser has fetched them: their payloads are cached)
            nerr = len(errors._seen)
            known = set(H.hives)
            i0 = len(ws.kept)
            s._handle(conn, {"t": "hollow_admin", "op": "hive_found", "pos": [hx, 64, hz], "here": True})
            job_n = len(H.jobs)
            t_f = until(s, 2400, lambda: not H.jobs and not H.stamper.queue, every=1)
            notes = [m.get("text") for m in ws.kept[i0:] if m.get("t") == "notify"]
            hv = next((H.hives[k] for k in H.hives if k not in known), None)
            check(job_n == 1 and hv is not None and any("grew near" in str(t) for t in notes) and math.hypot(hv["x"] - hx, hv["z"] - hz) < 1.0
                  and int(hv.get("gen", 1)) == 2,
                  "F6 'Hive here': a founding job, and a v2 hive grows at the middle of the view, beside the player (%s; at %s; "
                  "after %s ticks)" % (notes, hv and (hv["x"], hv["z"]), t_f))
            if hv is not None:
                keys = {tuple(k) for k in hv.get("chunks") or ()}
                old = keys & set(loaded)
                anchors = [d_ for d_ in hv["devices"].values() if (d_["a"][0] >> 4, d_["a"][2] >> 4) in old]
                ok_a = [d_ for d_ in anchors if w.get(*d_["a"]) == B.HOLLOW_DEVICE.get(d_["kind"])]
                doors = [c for c in hv["a"].get("gate_doors") or () if c and (c[0] >> 4, c[2] >> 4) in old]
                ok_d = [c for c in doors if w.get(*c) == B.bid("hollow_door")]
                check(len(old) >= 0.8 * len(keys) and bool(anchors) and len(ok_a) == len(anchors) and bool(doors) and len(ok_d) == len(doors),
                      "at once its blocks stand in the chunks that were loaded: every device's anchor and the gate's seal-doors "
                      "(%d of %d anchors, %d of %d doors, in %d of its %d chunks)" % (len(ok_a), len(anchors), len(ok_d), len(doors),
                                                                                       len(old), len(keys)))
                moved = [k for k in old if w.chunks.get(k) is not None and w.chunks[k].version > vers[k]]
                stale = [k for k in old if (w.payload_cache.get(k) or (None,))[0] == vers[k]]
                told = {tuple(c) for m in ws.kept[i0:] if m.get("t") == "chunks_refresh" for c in m.get("list") or ()}
                check(bool(old) and len(moved) == len(old) and not stale and old <= told,
                      "their versions moved on, their cached payloads were dropped and the browsers told to fetch them again "
                      "(%d of %d moved, %d stale, %d told)" % (len(moved), len(old), len(stale), len(told & old)))
                ticks(s, 200)
                act = [x for x in hv["units"] if x in mgr.active]
                check(bool(hv["units"]) and len(act) >= 0.7 * len(hv["units"]),
                      "its people come into the world (%d of %d aliens)" % (len(act), len(hv["units"])))
            check(len(errors._seen) == nerr, "and nothing went wrong (%s)" % list(errors._seen)[nerr:][:2])
            # -- ... and over ground somebody has changed (a town's, or here a block the player set down at the middle of
            # the view): a chunk edited - or saved - is never stamped, so a hive there would grow with holes in it.  It is
            # refused with a word why, and nothing of it is kept: no record, plan, stamp, id or people ----------------------
            # (land its decks could stand on - the floor 51..105 - so that what refuses it is the changed ground)
            tx, tz = (hx + 170 if hx < s.wm.size // 2 else hx - 170), hz
            for dz_ in (0, 48, -48, 96, -96, 144, -144):
                if 51 <= int(round(lm.column(tx, hz + dz_)[0])) <= 105 and lm.column(tx, hz + dz_)[1] is None:
                    tz = hz + dz_
                    break
            for dx in range(-1, 2):
                for dz in range(-1, 2):
                    w.request((tx >> 4) + dx, (tz >> 4) + dz)
            for dx in range(-1, 2):
                for dz in range(-1, 2):
                    w.wait_chunk((tx >> 4) + dx, (tz >> 4) + dz, 60)
            ty = w.surface_y(tx, tz)
            cob = B.bid("cobblestone")
            placed = ty is not None and w.set(tx, ty + 1, tz, cob, 0, ("player", p.id))
            ch = w.chunks.get((tx >> 4, tz >> 4))
            kept0 = (set(H.hives), set(H.plans), set(H.stamper.hives), dict(H.next_id), len(mgr.index))
            nerr = len(errors._seen)
            i0 = len(ws.kept)
            s._handle(conn, {"t": "hollow_admin", "op": "hive_found", "pos": [tx, ty or 64, tz], "here": True})
            until(s, 2400, lambda: not H.jobs, every=1)
            notes = [m.get("text") for m in ws.kept[i0:] if m.get("t") == "notify"]
            kept1 = (set(H.hives), set(H.plans), set(H.stamper.hives), dict(H.next_id), len(mgr.index))
            check(placed and ch is not None and ch.touched and kept1 == kept0 and w.get(tx, ty + 1, tz) == cob
                  and any("ground has been changed" in str(t) for t in notes),
                  "F6 'Hive here' over ground somebody has changed (a block set down at the middle of the view): refused, "
                  "with a word why - no hive, plan, stamp, id or people kept, the block as it was (%s; hives %d -> %d)"
                  % (notes, len(kept0[0]), len(kept1[0])))
            check(len(errors._seen) == nerr, "and nothing went wrong (%s)" % list(errors._seen)[nerr:][:2])
    except Exception as e:
        import traceback
        traceback.print_exc()
        check(False, "no exception (%s)" % e)
    finally:
        try:
            app.unload()
        except Exception:
            pass
        writer.flush()
        log = os.path.join(data, "errors.log")
        errs = open(log).read() if os.path.exists(log) else ""
        hollow_errs = [b for b in errs.split("\n[") if "hollow" in b.lower() or "Hollow" in b]
        check(not hollow_errs, "no Hollow errors in the log (%d)%s" % (len(hollow_errs), ("\n" + hollow_errs[0][:1500]) if hollow_errs else ""))
        shutil.rmtree(data, ignore_errors=True)
    print("%s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
