"""Runtime routing in a v2 hive (sentient/hollow/route.py; docs/factory-design/design/layout.md 19), on the plan itself:

  * the graph: every walked cell of the build's walk maps to exactly one segment, and the run-time lookup (seg_at: the
    rooms' rule and the few cells kept apart - flights, doors) agrees with the walk's assignment on every one of them,
    whatever way the hive is turned; no segment below the surface longer than 24; every door its own segment; with the
    key every segment reached from the gate's;
  * routes per deck with the real nav.PathSearch over the plan as the stamp leaves it (its devices of the kinds the game
    has in place): from the gate's outside to every device's stand on every deck, every leg found within its own budget
    (60 a block of its length + 200, 400..3000) and the last leg ending at the stand;
  * escapes: with every seal-door slack, from every deck-3 stand to the gate's inside by a walker without the key (the
    legs that cross a door are "door" legs, hers to force); with them shut and not slack no route - and the first door
    on the way out is found, the cell before it reached by her own route;
  * the doors' state read from the world (19.2: a keyless walker never uses a *locked* door; the gate's rule "broken, or
    never there: the way out is open" moved inward): every seal-door broken (not slack) - out from every deck-3 stand
    through the empty doorways, walked without the key, no door left to pound on; the ramp's door shut but unlocked - her
    way goes through it; locked again - none; no cache cleared between;
  * capsule legs only for a walker that rides them; a called walk (no key, never forcing a door) never crosses a door;
  * a captive's short walks (near_segs): stands in one segment, or in two a portal joins, are near - her plain search
    with its own small budget, as ever; stands on two decks never are (farther, she goes leg by leg: LegWalk.go_short);
  * audit C1(b): a 17.9-year-old walker gets no route to any stand below the surface (an 18-year-old gets every one), no
    plain search in its place (minor_refused: the gate's inside too), and one already inside only the way out;
  * audit C1(c): a follower under 18 never follows into the hive - with the one she follows inside (a hall on any deck, the
    courtyard) she stops where she stands when that is just outside, or waits at the gate spot (clear of the hive and
    MINOR_PAD round it) when she is far off or already too near; 18.0 follows; nobody waits for one outside;
  * the cache: the same question answered from it; a door's state changing clears it; a leg failing three times marks
    its pair of segments bad for a while (then routes go round it, or there is none);
  * ECONOMY's adapter (legs): walks merged per deck, flights as stairs, times from the paces; route_time.

The same for the layout variants (hive2/variants.py: other halls in other sectors, the Long Throat winding): one of them
in every run, another every day, in the quick form beside the first plan; --variants all proves every one in every size.

    python tests/test_hollow_route.py [--quick] [--variants all | none | 3,7] [--sizes small,large] [--day N]
"""
import math
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return ok


class Keys:
    """A path cost for PathSearch: nothing extra; through locked doors only with the key."""

    def __init__(self, key):
        self.key = key

    def __call__(self, x, y, z):
        return 0.0

    def keys(self, x, y, z):
        return self.key


class FakeH:
    def __init__(self, plan, hid="h1"):
        self.plans = {hid: plan}
        self.hives = {}
        self.t = 0.0

    def now(self):
        return self.t

    def inside(self, hive, pos, pad=0.0):
        from sentient.hollow import route as RT
        return bool(RT.inside(self, hive, pos, pad))


def walk_legs(world, nav, start, legs, key):
    """Each leg searched as the walker would (its own budget, its near); (ok, legs walked, worst nodes, reason)."""
    pos = tuple(start)
    worst = 0
    for i, leg in enumerate(legs):
        if leg.kind == "capsule":
            pos = leg.cell
            continue
        ps = nav.PathSearch(world, pos, leg.cell, max_nodes=leg.max_nodes, cost_fn=Keys(key), near=leg.near)
        res = ps.run()
        worst = max(worst, ps.expanded)
        if not res:
            return False, i, worst, "leg %d of %d from %s to %s (%d nodes of %d)" % (i + 1, len(legs), pos, leg.cell, ps.expanded,
                                                                                    leg.max_nodes)
        pos = tuple(res[-1][:3])
    return True, len(legs), worst, pos


def run_plan(size, doctrine, quick=False, variant=0):
    from sentient.ai import nav
    from sentient.hollow import hive_gen2 as G2
    from sentient.hollow import route as RT
    from sentient.hollow.hive2 import walk, graph as GR
    from sentient.world import blocks as B
    tag = "%s/%s" % (size, doctrine) if not variant else "%s/%s variant %d" % (size, doctrine, variant)
    t0 = time.time()
    h = G2.build(1234, doctrine, size, variant=variant)
    plan = G2._assemble(h, h.reach, True, t0)
    R = h.reach
    # -- the graph ------------------------------------------------------------------------------------------------------
    segs = plan["segments"]
    unassigned = [c for c in R if h.seg_of.get(c) is None]
    check(not unassigned, "%s: every walked cell has its segment (%d cells, %d segments, %d portals; %d unassigned)"
          % (tag, len(R), len(segs), len(plan["portals"]), len(unassigned)))
    bad_rot = {}
    for rot in (0, 1, 2, 3):
        hive = {"id": "h1", "gen": 2, "x": 500, "z": 700, "y": 64, "rot": rot, "doors": {}}
        H = FakeH(plan)
        g = RT.graph(H, hive)
        wrong = 0
        for c in R:
            w_ = g.world(c)
            if g.local((w_[0] + 0.5, w_[1] + 0.01, w_[2] + 0.5)) != c or RT.seg_at(H, hive, (w_[0] + 0.5, w_[1] + 0.01, w_[2] + 0.5)) != h.seg_of[c]:
                wrong += 1
        bad_rot[rot] = wrong
    check(not any(bad_rot.values()), "%s: seg_at agrees with the walk on every cell at every turn of the hive (wrong: %s)"
          % (tag, bad_rot))
    long_ = [(s, e["box"]) for s, e in segs.items() if e["deck"] >= 1 and
             max(e["box"][3] - e["box"][0] + 1, e["box"][5] - e["box"][2] + 1) > GR.SEG_MAX]
    check(not long_, "%s: no segment below the surface longer than %d (%s)" % (tag, GR.SEG_MAX, long_[:3]))
    door_ids = {d["id"] for d in plan["doors"]}
    door_segs = {s[len(GR.DOOR_SEG):] for s in segs if GR.is_door(s)}
    check(door_ids == door_segs, "%s: every door is a segment of its own (%d doors: the gate, %d pens, %d seal-doors)"
          % (tag, len(door_ids), sum(1 for d in plan["doors"] if d["role"] == "pen"),
             sum(1 for d in plan["doors"] if d["role"] not in ("pen", "gate"))))
    portal_doors = [p for p in plan["portals"] if p["kind"] == "door"]
    check(all(GR.is_door(p["a"]) or GR.is_door(p["b"]) for p in portal_doors) and
          all(p["kind"] == "door" for p in plan["portals"] if GR.is_door(p["a"]) or GR.is_door(p["b"])),
          "%s: a portal is a door's exactly when it leads into or out of a door's segment" % tag)
    check(not any(GR.is_flight(s) for s in segs if s.startswith("flight_works")),
          "%s: the Flight Works is a hall, not a stair flight" % tag)
    hive = {"id": "h1", "gen": 2, "x": 30, "z": 30, "y": 0, "rot": 0, "doors": {}}       # (world = local)
    H = FakeH(plan)
    g = RT.graph(H, hive)
    gate_out = tuple(plan["gate"]["outside"])
    gate_in = tuple(plan["gate"]["inside"])
    s0 = g.seg_local(gate_out)
    seen = {s0}
    stack = [s0]
    while stack:
        a = stack.pop()
        for j in g.outs.get(a, ()):
            if g.kind[j] != "capsule" and g.pb[j] not in seen:
                seen.add(g.pb[j])
                stack.append(g.pb[j])
    check(len(seen) == len(segs), "%s: with the key every segment is reached from the gate's (%d of %d)" % (tag, len(seen), len(segs)))
    # -- routes with real PathSearch over the plan as stamped today ------------------------------------------------------
    world = walk.World(plan["grid"], plan["columns"], 20, overlay=G2.overlay(plan))
    stands = []
    for d in plan["devices"]:
        st = tuple(d.get("stand") or ())
        if st and st in R and d["kind"] not in ("stand",):
            stands.append((d["kind"], st, d["id"]))
    if quick:
        by = {}
        for k_, st, did in stands:
            by.setdefault((k_, RT.deck_of(hive, st)), (k_, st, did))
        stands = list(by.values())
    n_ok = 0
    worst = 0
    legs_n = []
    fails = []
    per_deck = {}
    for kind, st, did in stands:
        legs = RT.plan_route(H, hive, (gate_out[0] + 0.5, gate_out[1], gate_out[2] + 0.5), st, near=1.2)
        dk = RT.deck_of(hive, st)
        if legs is None:
            if dk == 0:
                continue                                      # (the surface: the walker's own search, as in v1)
            fails.append("%s %s: no route" % (kind, st))
            continue
        ok, n, w_, end = walk_legs(world, nav, gate_out, legs, True)
        worst = max(worst, w_)
        if not ok:
            fails.append("%s %s: %s" % (kind, st, end))
            continue
        if math.dist(end, st) > 1.3:
            fails.append("%s %s: ended at %s" % (kind, st, end))
            continue
        n_ok += 1
        legs_n.append(len(legs))
        per_deck[dk] = per_deck.get(dk, 0) + 1
    check(not fails and n_ok > 0, "%s: from the gate to every stand below the surface leg by leg, each leg within its budget "
          "(%d routes: %s by deck; %d-%d legs; worst leg %d nodes)%s" % (tag, n_ok, per_deck, min(legs_n or [0]), max(legs_n or [0]),
                                                                       worst, ("; " + "; ".join(fails[:3])) if fails else ""))
    check(set(per_deck) >= {1, 2, 3}, "%s: stands reached on every deck (%s)" % (tag, sorted(per_deck)))
    # -- audit C1(b): a walker under ADULT is never routed into the hive -------------------------------------------------
    H.hives = {"h1": hive}
    kid, grown = dict(RT.KEEPER, age=17.9), dict(RT.KEEPER, age=18.0)
    gpos = (gate_out[0] + 0.5, gate_out[1], gate_out[2] + 0.5)
    below = [(k_, st, did) for (k_, st, did) in stands if RT.deck_of(hive, st) >= 1]
    given = [st for (k_, st, did) in below if RT.plan_route(H, hive, gpos, st, who=kid) is not None]
    adult = sum(1 for (k_, st, did) in below if RT.plan_route(H, hive, gpos, st, who=grown) is not None)
    fall = [st for (k_, st, did) in below if not RT.minor_refused(H, st, kid)]
    gate_kid = RT.minor_refused(H, gate_in, kid) and not RT.minor_refused(H, gate_in, grown)
    gfar = (gate_out[0] + 0.5, gate_out[1], gate_out[2] - 40.5)            # (40 m out from the gate: world = local)
    far_ok = not RT.minor_refused(H, gfar, kid)
    deep3 = [st for (k_, st, did) in below if RT.deck_of(hive, st) == 3][:6]
    out_ = [RT.plan_route(H, hive, (st[0] + 0.5, st[1], st[2] + 0.5), gfar, who=kid) for st in deep3]
    check(not given and adult == len(below) and not fall and gate_kid and far_ok and deep3 and all(out_),
          "%s: a 17.9-year-old walker gets no route into the hive (%d of %d stands below; 18.0: %d), no plain search in its "
          "place either (the gate's inside refused too, the land 40 m off not), and one already inside only the way out (%d of "
          "%d deck-3 stands)" % (tag, len(given), len(below), adult, sum(1 for o in out_ if o), len(deep3)))
    inside_legs = [lg.cell for o in out_ if o for lg in o if RT.inside(H, hive, lg.cell, 0.0)]
    check(all(o and not RT.inside(H, hive, o[-1].cell, RT.MINOR_PAD) for o in out_) and inside_legs,
          "%s: ... a way out that ends outside the hive's reach (+%.0f)" % (tag, RT.MINOR_PAD))
    # -- audit C1(c): the player's followers under 18 stop at the gate and wait ---------------------------------------------
    hive["a"] = {"gate_out": list(gate_out)}

    class _P:
        pass

    def person(age, pos):
        o = _P()
        o.id, o.age, o.pos = "f%.1f" % age, age, [float(pos[0]), float(pos[1]), float(pos[2])]
        return o
    spot = RT.gate_spot(H, hive)
    targets = [(st[0] + 0.5, st[1], st[2] + 0.5) for st in deep3[:2]] + \
        [(st[0] + 0.5, st[1], st[2] + 0.5) for (k_, st, did) in below if RT.deck_of(hive, st) in (1, 2)][:4] + \
        [(gate_in[0] + 0.5, gate_in[1], gate_in[2] + 0.5)]
    near_f = person(15.0, (gate_out[0] + 0.5, gate_out[1], gate_out[2] - 14.5))       # (just outside, behind the player)
    far_f = person(17.9, (gate_out[0] + 0.5, gate_out[1], gate_out[2] - 140.5))
    in_f = person(16.0, (gate_in[0] + 0.5, gate_in[1], gate_in[2] + 0.5))              # (already in the courtyard)
    grown_f = person(18.0, near_f.pos)
    near_ok = all(RT.follow_hold(H, near_f, t) == near_f.pos for t in targets)
    far_ok_ = all(RT.follow_hold(H, far_f, t) == spot for t in targets)
    in_ok = all(RT.follow_hold(H, in_f, t) == spot for t in targets)
    grown_ok = all(RT.follow_hold(H, grown_f, t) is None for t in targets)
    out_ok = RT.follow_hold(H, near_f, gfar) is None and RT.follow_hold(H, far_f, gfar) is None
    clear = RT.minor_hive(H, spot) is None and not RT.inside(H, hive, spot, RT.MINOR_PAD) and \
        math.dist((spot[0], spot[2]), (gate_out[0] + 0.5, gate_out[2] + 0.5)) <= RT.MINOR_PAD + 6.0
    check(len(targets) >= 4 and near_ok and far_ok_ and in_ok and grown_ok and out_ok and clear,
          "%s: audit C1(c) - with the one she follows inside the hive (%d places: halls on every deck, the courtyard) a "
          "follower under 18 just outside stops where she stands (%s), one far off (17.9) or already within MINOR_PAD of it "
          "waits at the gate spot (%s, %s) - clear of the hive and its pad, %.1f m out from the gate (%s); 18.0 follows (%s); "
          "with the player 40 m out nobody waits (%s)" % (tag, len(targets), near_ok, far_ok_, in_ok,
                                                        math.dist((spot[0], spot[2]), (gate_out[0] + 0.5, gate_out[2] + 0.5)),
                                                        clear, grown_ok, out_ok))
    # -- escapes: the doors slack, then shut ------------------------------------------------------------------------------
    deep = [(k_, st, did) for (k_, st, did) in stands if RT.deck_of(hive, st) == 3]
    hive["doors"] = {d["id"]: {"slack": True} for d in plan["doors"] if d.get("sap")}
    RT.doors_changed(H, hive)
    efails = []
    ew = 0
    n_e = 0
    door_legs = 0
    for kind, st, did in deep:
        legs = RT.plan_route(H, hive, (st[0] + 0.5, st[1], st[2] + 0.5), gate_in, who=RT.CAPTIVE, near=1.5)
        if legs is None:
            efails.append("%s %s: no way out" % (kind, st))
            continue
        door_legs += sum(1 for lg in legs if lg.kind == "door")
        ok, n, w_, end = walk_legs(world, nav, st, legs, True)    # (forcing a slack door: as if it gave way)
        ew = max(ew, w_)
        if not ok or math.dist(end, gate_in) > 1.6:
            efails.append("%s %s: %s" % (kind, st, end))
            continue
        n_e += 1
    check(deep and not efails and door_legs > 0,
          "%s: every seal-door slack - a walker without the key gets out from every deck-3 stand to the gate's inside (%d; "
          "%d door legs hers to force; worst leg %d)%s" % (tag, n_e, door_legs, ew, ("; " + "; ".join(efails[:3])) if efails else ""))
    hive["doors"] = {}
    RT.doors_changed(H, hive)
    none_ = [st for (k_, st, did) in deep
             if RT.plan_route(H, hive, (st[0] + 0.5, st[1], st[2] + 0.5), gate_in, who=RT.CAPTIVE) is not None]
    check(not none_, "%s: the seal-doors shut and not slack - no way out from deck 3 (%d found one)" % (tag, len(none_)))
    nd_fail = []
    for kind, st, did in deep[:8]:
        nd = RT.nearest_door(H, hive, (st[0] + 0.5, st[1], st[2] + 0.5), RT.CAPTIVE)
        if nd is None:
            nd_fail.append("%s: no door" % (st,))
            continue
        cell, door = nd
        legs = RT.plan_route(H, hive, (st[0] + 0.5, st[1], st[2] + 0.5), cell, who=RT.CAPTIVE, near=1.2)
        if legs is None:
            nd_fail.append("%s: the cell before %s unreachable" % (st, door))
            continue
        ok, n, w_, end = walk_legs(world, nav, st, legs, False)
        d_ = next(d for d in plan["doors"] if d["id"] == door)
        if not ok:
            nd_fail.append("%s: %s" % (st, end))
            continue
        near_door = min(math.dist(end, c) for c in d_["cells"])
        if near_door > 2.6 or d_["role"] in ("pen", "gate"):
            nd_fail.append("%s: %s, %.1f from %s (%s)" % (st, end, near_door, door, d_["role"]))
    check(not nd_fail, "%s: shut in, she finds the first seal-door on the way out and reaches it without the key%s"
          % (tag, ("; " + "; ".join(nd_fail[:3])) if nd_fail else ""))
    # -- the doors as the world has them (19.2: a keyless walker never uses a *locked* door; the gate's rule - "broken, or
    # never there: the way out is open" - moved inward, 19.4): broken by the player (their sap not slack) or standing
    # unlocked, a door is open to everyone, and the plan sees it at once (no cache cleared) ------------------------------
    import types
    seal = [d for d in plan["doors"] if d["role"] not in ("pen", "gate")]
    locked0 = all(world.get(c[0], c[1], c[2]) == B.HOLLOW_DOOR and world.get_meta(c[0], c[1], c[2]) & B.DOOR_LOCKED
                  for d in seal for c in d["cells"])

    def world_with(doors, how):
        ov = dict(G2.overlay(plan) or {})
        for d in doors:
            for c in d["cells"]:
                for yy in (c[1], c[1] + 1):
                    b_, m_ = world.get(c[0], yy, c[2]), world.get_meta(c[0], yy, c[2])
                    ov[(c[0], yy, c[2])] = (0, 0) if how == "broken" else (b_, m_ & ~B.DOOR_LOCKED)
        return walk.World(plan["grid"], plan["columns"], 20, overlay=ov)
    hive["doors"] = {}
    wb = world_with(seal, "broken")
    H.s = types.SimpleNamespace(world=wb)
    try:
        bfails, bn = [], 0
        for kind, st, did in deep:
            legs = RT.plan_route(H, hive, (st[0] + 0.5, st[1], st[2] + 0.5), gate_in, who=RT.CAPTIVE, near=1.5)
            if legs is None:
                bfails.append("%s %s: no way out" % (kind, st))
                continue
            ok, n, w_, end = walk_legs(wb, nav, st, legs, False)     # (without the key: the doorways are empty)
            if not ok or math.dist(end, gate_in) > 1.6:
                bfails.append("%s %s: %s" % (kind, st, end))
                continue
            bn += 1
        nd_b = [st for (k_, st, did) in deep[:8]
                if RT.nearest_door(H, hive, (st[0] + 0.5, st[1], st[2] + 0.5), RT.CAPTIVE, to=gate_in) is not None]
        check(locked0 and deep and not bfails and not nd_b,
              "%s: every seal-door broken in the world (not slack; no cache cleared) - a walker without the key gets out "
              "from every deck-3 stand to the gate's inside through the empty doorways (%d of %d), and finds no door left "
              "to pound on (%d did)%s" % (tag, bn, len(deep), len(nd_b), ("; " + "; ".join(bfails[:3])) if bfails else ""))
        ramp = next((d for d in seal if d["role"] == "ramp"), None)
        st0 = deep[0][1] if deep else None
        pa0 = (st0[0] + 0.5, st0[1], st0[2] + 0.5) if st0 else None
        wu = world_with([ramp], "unlocked") if ramp else None
        H.s.world = wu
        lu = RT.plan_route(H, hive, pa0, gate_in, who=RT.CAPTIVE, near=1.5) if (ramp and pa0) else None
        thr = bool(lu) and any(GR.DOOR_SEG + ramp["id"] in (lg.pair or ()) for lg in lu)
        oku = bool(lu) and walk_legs(wu, nav, st0, lu, False)[0]
        H.s.world = world                                           # (the plan's own: every seal-door shut and locked)
        ll = RT.plan_route(H, hive, pa0, gate_in, who=RT.CAPTIVE, near=1.5) if pa0 else None
        nd_l = RT.nearest_door(H, hive, pa0, RT.CAPTIVE, to=gate_in) if pa0 else None
        check(thr and oku and ll is None and nd_l is not None,
              "%s: the ramp's seal-door standing shut but unlocked - her way out goes through it, walked without the key "
              "(%s legs); locked again - no way out, and a door to pound on (%s)"
              % (tag, len(lu) if lu else None, nd_l and nd_l[1]))
    finally:
        del H.s
    # -- capsules and called walks ----------------------------------------------------------------------------------------
    far = deep[0][1] if deep else None
    cap_k = RT.plan_route(H, hive, (gate_out[0] + 0.5, 1, gate_out[2] + 0.5), far, who=RT.KEEPER) if far else None
    cap_c = RT.plan_route(H, hive, (gate_out[0] + 0.5, 1, gate_out[2] + 0.5), far,
                          who={"key": True, "slack_ok": False, "capsule": True}) if far else None
    has_st = bool(plan.get("stations"))
    check(cap_k is not None and not any(lg.kind == "capsule" for lg in cap_k) and
          (not has_st or cap_c is None or all(lg.kind in ("walk", "capsule") for lg in cap_c)),
          "%s: capsule legs only for a walker that rides them (%d stations; a rider's route %s)"
          % (tag, len(plan.get("stations") or ()), None if cap_c is None else sum(1 for lg in cap_c if lg.kind == "capsule")))
    hive["doors"] = {d["id"]: {"slack": True} for d in plan["doors"] if d.get("sap")}
    RT.doors_changed(H, hive)
    crossed = 0
    called = 0
    for kind, st, did in stands[:40]:
        for kind2, st2, did2 in stands[-6:]:
            lg = RT.plan_route(H, hive, (st[0] + 0.5, st[1], st[2] + 0.5), st2, who=RT.CALLED)
            if lg is None:
                continue
            called += 1
            pairs = [p_ for leg in lg for p_ in (leg.pair or ()) if p_]
            if any(GR.is_door(p_) for p_ in pairs):
                crossed += 1
    check(called > 0 and crossed == 0, "%s: a called walk never crosses a door, slack or not (%d routes)" % (tag, called))
    # -- a captive's short walks (layout.md 19.4: a plain search inside her segment or the next, else leg by leg) ---------
    near_pairs = {"same": [0, 0], "joined": [0, 0], "decks": [0, 0]}
    some = []
    for dk_ in (0, 1, 2, 3):
        some += [x for x in stands if RT.deck_of(hive, x[1]) == dk_][:16]
    for kind, st, did in some:
        pa_ = (st[0] + 0.5, st[1], st[2] + 0.5)
        sa = RT.seg_at(H, hive, pa_)
        for kind2, st2, did2 in some:
            pb_ = (st2[0] + 0.5, st2[1], st2[2] + 0.5)
            sb = RT.seg_at(H, hive, pb_)
            ns = RT.near_segs(H, hive, pa_, pb_)
            if sa is not None and sa == sb:
                e = near_pairs["same"]
            elif sa is not None and any(g.pb[j] == sb for j in g.outs.get(sa, ())):
                e = near_pairs["joined"]
            elif RT.deck_of(hive, pa_) != RT.deck_of(hive, pb_):
                e = near_pairs["decks"]
                ns = not ns                         # (never near: two decks are a flight and two landings apart)
            else:
                continue
            e[0] += 1
            e[1] += int(bool(ns))
    check(all(a_ == b_ for a_, b_ in near_pairs.values()) and near_pairs["same"][0] > 0 and near_pairs["decks"][0] > 0,
          "%s: near_segs - stands in one segment or two a portal joins are near (a short walk's plain search), stands on two "
          "decks never (%s)" % (tag, {k: "%d/%d" % tuple(v) for k, v in near_pairs.items()}))
    # -- the cache, failures -----------------------------------------------------------------------------------------------
    hive["doors"] = {}
    RT.doors_changed(H, hive)
    a = (gate_out[0] + 0.5, 1, gate_out[2] + 0.5)
    tgt = deep[0][1] if deep else stands[-1][1]
    l1 = RT.plan_route(H, hive, a, tgt)
    n_cache = len(g.cache)
    l2 = RT.plan_route(H, hive, a, tgt)
    hit = len(g.cache) == n_cache and l1 == l2
    hive["doors"] = {d["id"]: {"slack": True} for d in plan["doors"] if d.get("sap")}
    RT.doors_changed(H, hive)
    check(hit and len(g.cache) == 0, "%s: the same question is answered from the cache; a door's change clears it" % tag)
    hive["doors"] = {}
    pair = l1[len(l1) // 2].pair
    for _ in range(3):
        RT.note_leg(H, hive, pair, False)
    l3 = RT.plan_route(H, hive, a, tgt)
    check(pair in g.bad and (l3 is None or all(lg.pair != pair for lg in l3)),
          "%s: a leg failing three times in a row marks its segments' pair bad (%s): routes go round it or there is none" % (tag, pair))
    H.t += RT.BAD_S + 1.0
    l4 = RT.plan_route(H, hive, a, tgt)
    check(l4 is not None, "%s: ... for %.0f clock seconds" % (tag, RT.BAD_S))
    # -- ECONOMY's adapter and the time -------------------------------------------------------------------------------------
    lgs = RT.legs(H, hive, a, tgt, who=RT.KEEPER)
    tt = RT.route_time(H, hive, a, tgt, who=RT.KEEPER)
    lr = RT.legs(H, hive, a, tgt)
    tr = RT.route_time(H, hive, a, tgt)
    check(lr and tr and abs(sum(e["est_s"] for e in lr) - tr) < 1.0 + 0.02 * tr and
          (not has_st or any(e["kind"] == "capsule" for e in lr) or tr <= tt + 1e-6),
          "%s: a Keeper who rides: %d entries (%s), %.0f s (walking %.0f s)" % (tag, len(lr or ()), [e["kind"] for e in lr or ()],
                                                                            tr or 0, tt or 0))
    kinds = {e["kind"] for e in lgs or ()}
    decks = [e["deck"] for e in lgs or () if e["kind"] == "walk"]
    merged = all(not (lgs[i]["kind"] == lgs[i + 1]["kind"] == "walk" and lgs[i]["deck"] == lgs[i + 1]["deck"])
                 for i in range(len(lgs or ()) - 1))
    check(lgs and "walk" in kinds and "stair" in kinds and merged and tt and tt > 0 and
          abs(sum(e["est_s"] for e in lgs) - tt) < 1.0 + 0.02 * tt,
          "%s: legs() - %d entries (%s), walks merged per deck %s, %.0f s at a led pace" % (tag, len(lgs or ()), sorted(kinds), decks, tt or 0))
    print("     %s: %.1f s" % (tag, time.time() - t0))


def option(name, default=None):
    """An option's value: --name=value or --name value."""
    for i, a in enumerate(sys.argv[1:], 1):
        if a.startswith("--%s=" % name):
            return a.split("=", 1)[1]
        if a == "--" + name and i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return default


def main():
    from sentient.hollow.hive2.variants import TABLE
    quick = "--quick" in sys.argv
    t0 = time.time()
    sizes = (option("sizes") or "small,medium,large").split(",")
    plans = [("small", "harvest"), ("medium", "harvest"), ("large", "archive")] if not quick else [("medium", "harvest")]
    plans = [(s, d, quick, 0) for s, d in plans if s in sizes] if "--only-variants" not in sys.argv else []
    asked, day = option("variants"), int(option("day", time.time() // 86400))
    if asked in (None, ""):
        every = [(s, "harvest", True, v) for v in range(1, len(TABLE)) for s in sizes]
        layouts = [every[day * 37 % len(every)]] if every else []
        print("the layout variant of day %d: %s" % (day, ", ".join("%d %s" % (v, s) for s, _d, _q, v in layouts) or "none"))
    else:
        vs = range(1, len(TABLE)) if asked == "all" else [] if asked == "none" else [int(v) for v in asked.split(",") if int(v)]
        layouts = [(s, "harvest", True, v) for s in sizes for v in vs]
    for size, doctrine, quick_, variant in plans + layouts:
        try:
            run_plan(size, doctrine, quick=quick_, variant=variant)
        except Exception as e:
            import traceback
            traceback.print_exc()
            check(False, "%s/%s variant %d: no exception (%s)" % (size, doctrine, variant, e))
    print("%s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
