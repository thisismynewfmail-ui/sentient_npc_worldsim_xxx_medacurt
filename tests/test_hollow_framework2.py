"""Framework v2 (plan.md WP-20; integration.md F-7, F-9, F-14, G-1, G-9, N-4, N-7, P-5, 3.8; layout.md 8.1), with no world
(the stand-in H of tests/hollowstand.py and generator v2's own plans):

  * the looks (G-1): written at every put, put_record and transfer, cleared at every release, cached in the index mirror
    (sm["hl"]), published as the tile's lk (state()) for an occupied place only; cleared on every way out - the
    framework's own, the manager's _heal at a load, the background cursor (Devices._leftovers), a bare occ write - and
    never another woman's; a held woman's first touch in the world writes her live look (a place held without one: an
    older save's, a restore's, an activation's; a stale one replaced), and a place her hold names, found empty, is
    re-occupied with it; CLIENT 4.1's grammar, derived as the browser's lookOfApp derives it (crafted appearances:
    dresses, skirts, trousers, shorts, sleeves, hair lengths, clamps), from clothing and hair colours, height and build
    only;
  * the static geometry (3.8): tile.g.sc equal to the body_at frames minus the anchor's floor centre within 1 mm, for
    every device of a generator-v2 hive at each of the four turns, and a kind without a body_at of its own (the stubs')
    holding each body on its slot's own cell; spec v2 moved to the world as the anchor is (points,
    slot cells and their facings, boxes re-normalised, gates, the half-cell wheel and peal as points), ax, and CLIENT
    I-3's fields (censer h, carillon c, lung land/R, heart win, spark sp, palate seg/chute, lavage len);
  * pw per deck (F-7): each deck's bank, deck 0 reading deck 1's, 0 while off, a v1 hive's power; st published only, with
    fault and broken from the record (N-7), occ at most 16;
  * the temperature band (F-9): a kind's body.temp_band replaces the halls' clamp;
  * Devices.at on a console (N-4): hive["consoles"] and hpart tiles;
  * hold.k a slot (P-5): a synthetic two-pose kind (arbour / healer) through Devices.snap and hooks.snapshot;
  * the records and the runtime (F-14, G-9): proc, p, locks, sab, looks on every new record; runtime state on Devices,
    never in the saved hive; an older record's private st keys read in both places, moved on the first write, never shown;
  * an older save's hold gets its session end on the first touch - now plus what is left, never 0, a spread grace when
    overdue (audit 3.2);
  * WP-13's registry wiring through the framework's own paths: update_held's sitting/working flags and a faint's rest
    anim from the row's posture in the hive's own generator (Devices._update_held), and the vital floor's let-out to
    the recovery kinds of the hive's generator (Devices._let_out: a v2 berth takes no air);
  * hooks.cage_blame: a hive's reach + 16 m (v1: 60 m exactly) - WP-02's hand-off.

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_framework2.py [seed]
"""
import copy
import json
import math
import os
import random
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import hollowstand as HS                            # noqa: E402
from sentient.hollow import devices as D            # noqa: E402
from sentient.hollow import kindspec as K           # noqa: E402

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return ok


def guarded(fn):
    def run(*a, **kw):
        try:
            return fn(*a, **kw)
        except Exception as e:
            import traceback
            traceback.print_exc()
            check(False, "%s ran (%s: %s)" % (fn.__name__, type(e).__name__, e))
    run.__name__ = fn.__name__
    return run


def live(H, n):
    H.s.npcs.active[n.id] = n
    return n


# ====================================================================== the looks (G-1)
def _app(**kw):
    a = {"skin": "#c08a6a", "hair": "#2a1a10", "hairstyle": {"style": "bun_sticks"}, "h": 1.62, "fat": 0.2, "build": 0.0,
         "seed": 4242, "outfit": {}}
    a.update(kw)
    return a


def _g(k, col):
    return {"k": "cloth:" + k, "col": col}


@guarded
def look_grammar():
    L = D.look_of_app
    cases = [
        (_app(), "a:c08a6a:2a1a10:1:6b6458:2:4a4038:0:2a2420:162:0:4242", "nothing worn listed: the default top and hips"),
        (_app(outfit={"outer_top": _g("sundress", "#aa3344")}), None, "a knee dress: its colour over the hips, to the knee"),
        (_app(outfit={"outer_top": _g("gown", "#223355"), "jacket": _g("work_jacket", "#665544")}), None,
         "a jacket over a gown: the jacket's colour on the torso, the gown's to the ankle"),
        (_app(outfit={"outer_top": _g("frilly_blouse", "#f0f0f8"), "outer_bottom": _g("long_skirt", "#8a6a3a")}), None,
         "a blouse (puff sleeves) over a long skirt"),
        (_app(outfit={"outer_top": _g("chemise", "#ffffff"), "outer_bottom": _g("mini_skirt", "#101010")}), None,
         "a short skirt: to the knee"),
        (_app(outfit={"outer_top": _g("chemise", "#ffffff"), "outer_bottom": _g("denim_shorts", "#3355aa")}), None,
         "shorts: to the knee"),
        (_app(outfit={"outer_top": _g("chemise", "#ffffff"), "outer_bottom": _g("overalls", "#3355aa")}), None,
         "overalls: full length"),
        (_app(hairstyle={"style": "long_wavy"}, h=2.4, fat=1.0, build=2.0, seed=123456789), None, "the clamps"),
        (_app(hairstyle={"style": "crew"}, h=1.2, fat=0.0, build=-3.0, seed=-77), None, "the low clamps"),
        (_app(hairstyle={"style": "bob_short"}, skin="nonsense", hair=None, outfit={"inner_top": {"k": "cloth:chemise",
                                                                                                 "col": "bad"}}), None,
         "junk colours: the defaults"),
    ]
    want = {
        1: ("aa3344", 1), 2: ("223355", 2), 3: ("8a6a3a", 2), 4: ("101010", 1), 5: ("3355aa", 1), 6: ("3355aa", 0)}
    for i, (app, exact, what) in enumerate(cases):
        s = L(app)
        ok = bool(D.LOOK_RE.match(s))
        f = s.split(":")
        if exact is not None:
            ok = ok and s == exact
        if i in want:
            ok = ok and (f[6], int(f[7])) == want[i]
        if i == 2:
            ok = ok and f[4] == "665544"
        if i == 3:
            ok = ok and f[5] == "1"                        # (puff sleeves: short)
        if i == 7:
            ok = ok and f[3] == "3" and f[9] == "200" and f[10] == "3" and f[11] == str(123456789 % 100000)
        if i == 8:
            ok = ok and f[3] == "0" and f[9] == "140" and f[10] == "-3" and f[11] == "77"
        if i == 9:
            ok = ok and f[1] == D.LOOK_DEFAULT["skin"] and f[2] == D.LOOK_DEFAULT["hair"] and f[3] == "2" and \
                f[4] == D.LOOK_DEFAULT["top"]
        check(ok, "look grammar: %s (%s)" % (what, s))
    # only clothing and hair colours, height and build: nothing of her body but those (boundary 2)
    a = _app(outfit={"outer_top": _g("sundress", "#aa3344")})
    b = dict(a, eye="#00ff00", face={"jaw": 0.9}, traits={"x": 1}, age=44.0, makeup={"lip": "#ff0000"})
    check(L(a) == L(b), "the look reads nothing but colours, hair, height, build and the seed (eyes, face, makeup, age: "
          "nothing)")


@guarded
def looks_written(seed):
    H = HS.stand_h()
    hive = HS.v1_hive(H)
    frame = HS.device(H, hive, "frame", i=1, a=[3, 46, 0])
    cradle = HS.device(H, hive, "cradle", i=2, a=[6, 46, 0])
    berth = HS.device(H, hive, "berth", i=3, a=[9, 46, 0])
    n = live(H, HS.woman(H, "lw1", seed=seed))
    why = H.devices.put(n, frame["id"], 0, by="a1")
    look = D.look_of(n)
    st = H.devices.state(hive, frame)
    check(why is None and frame["looks"][0] == look and D.LOOK_RE.match(look or "") and st["lk"] == [look],
          "put: her look written in the record and published as lk (%s)" % look)
    check(H.s.npcs.index[n.id].get("hl") == look, "... and cached in her index mirror (sm['hl'])")
    from sentient.world.chunk import client_tile
    t, st = H.devices.tile(hive, frame), H.devices.state(hive, frame)
    c = client_tile(t)
    check(t == st and set(t) == {"type", "kind", "dev", "v", "f", "occ", "pw", "st", "cfg", "lk", "g"} and t["lk"] == [look] and
          isinstance(t["g"].get("sc"), list), "a device's tile is the whole tile v2: the looks and the layout on it (%s)" % sorted(t))
    check(c == t and c["g"] is not t["g"] and c["lk"] is not t["lk"], "... and a chunk's payload carries it as a push does, copied")
    old = {k: v for k, v in t.items() if k not in ("lk", "g")}
    check(client_tile(old) == old and "g" not in client_tile(dict(t, g="x", lk=7)), "... a tile without them (a stamp's, an older save's) goes out as it is")

    # a chunk that arrives: a tile without the layout, or with another, gets the device's own; once
    class Ch:
        cx, cz, tiles = 0, 0, {}

        def get_tile(self, x, y, z):
            return self.tiles.get((x, y, z))
    H.devices.index_hive(hive)
    ch, asked, push = Ch(), [], H.devices.push

    def pushed(did):
        asked.append(did)
        d = H.devices.get(did)[1]
        ch.tiles[tuple(d["a"])] = json.loads(json.dumps(H.devices.tile(hive, d)))        # (as a save brings it back)
    H.devices.push = pushed
    try:
        here = [d for d in hive["devices"].values() if (d["a"][0] >> 4, d["a"][2] >> 4) == (0, 0)]
        for d in here:
            ch.tiles[tuple(d["a"])] = {"type": "hdev", "kind": d["kind"], "dev": d["id"], "v": int(d.get("v", 1)), "f": d["f"], "occ": list(d["occ"]), "pw": 1.0, "st": {}, "cfg": {}}
        rounds = []
        for k in range(3):
            H.devices._on_chunk(ch)
            rounds.append(sorted(asked))
            asked.clear()
            if k == 1:
                ch.tiles[tuple(frame["a"])]["g"]["sc"][0][1] += 0.5
        check(rounds == [sorted(d["id"] for d in here), [], [frame["id"]]] and len(here) >= 3,
              "a chunk arrives: tiles without the layout, or with another, are written anew, and only once (%s)" % rounds)
    finally:
        H.devices.push = push
    why = H.devices.transfer(n, cradle["id"], None, by="a1")
    check(why is None and frame["looks"][0] is None and cradle["looks"][0] == look and
          H.devices.state(hive, frame)["lk"] == [None] and H.devices.state(hive, cradle)["lk"] == [look],
          "transfer: cleared at the old place, written at the new")
    H.devices.release(n, "admin")
    check(cradle["looks"][0] is None and cradle["occ"][0] is None and H.devices.state(hive, cradle)["lk"] == [None],
          "release: cleared")
    # out of the world: the cache, else the record (once)
    m = HS.woman(H, "lw2", seed=seed + 1)
    rec_look = D.look_of(H.s.npcs.records["lw2"])
    made = []
    orig = D.look_of
    D.look_of = lambda who: (made.append(1), orig(who))[1]
    try:
        r1 = H.devices.put_record("lw2", berth["id"], 0, by="a1")
        first = len(made)
        H.devices.release_record("lw2", "admin")
        r2 = H.devices.put_record("lw2", berth["id"], 0, by="a1")
    finally:
        D.look_of = orig
    check(r1 is None and r2 is None and berth["looks"][0] == rec_look and first == 1 and len(made) == 1 and
          H.s.npcs.index["lw2"].get("hl") == rec_look,
          "put_record: her look made once from the record, then read from the index's cache (no record needed: %d made)"
          % len(made))
    H.devices.release_record("lw2", "admin")
    check(berth["looks"][0] is None, "release_record: cleared")
    # a place filled elsewhere (a restore writes occ itself): the tile takes the cached look
    berth["occ"][0] = "lw2"
    berth["looks"] = [None]
    check(H.devices.state(hive, berth)["lk"] == [rec_look] and berth["looks"][0] == rec_look,
          "a place filled where no look was written: the index's cached look, written on the way")
    # ... and freed by a bare write (a restore's, a fallback's): no look for nobody, on the tile or in the record
    berth["occ"][0] = None
    check(H.devices.state(hive, berth)["lk"] == [None] and berth["looks"][0] is None,
          "a place freed by a bare occ write: lk null, and the record's look cleared on the way (3.8)")
    # put_record from one device to another: the old place's look goes, the new place's is written
    r3 = H.devices.put_record("lw2", berth["id"], 0, by="a1")
    r4 = H.devices.put_record("lw2", frame["id"], 0, by="a1")
    check(r3 is None and r4 is None and berth["occ"][0] is None and berth["looks"][0] is None and
          H.devices.state(hive, berth)["lk"] == [None] and frame["looks"][0] == rec_look and
          H.devices.state(hive, frame)["lk"] == [rec_look],
          "put_record from one device to another: cleared at the old place, written at the new")
    H.devices.release_record("lw2", "admin")
    # a woman who dies out of the world: work() frees her place and her look
    H.devices.put_record("lw2", berth["id"], 0, by="a1")
    H.s.npcs.index["lw2"]["alive"] = False
    H.devices.work(hive, 1.0, H.now())
    check(berth["occ"][0] is None and berth["looks"][0] is None, "a place freed by the device's work: its look cleared")
    # the ways out written outside the framework go through Devices._leftovers, which takes her look off the place:
    # the manager's _heal at every load (a dead woman, a record gone) ...
    from sentient.hollow.manager import HollowManager
    for j, gone in enumerate((False, True)):
        nid = "lw%d" % (3 + j)
        HS.woman(H, nid, seed=seed + 3 + j)
        H.devices.put_record(nid, berth["id"], 0, by="a1")
        had = berth["looks"][0]
        if gone:
            H.s.npcs.index.pop(nid)
        else:
            H.s.npcs.index[nid]["alive"] = False
        HollowManager._heal(H)
        check(bool(had) and berth["occ"][0] is None and berth["looks"][0] is None and
              H.devices.state(hive, berth)["lk"] == [None],
              "the manager's _heal frees the place of a %s: her look goes with her"
              % ("record gone" if gone else "dead woman"))
    # ... never another woman's look (only a free place's, or the leaver's own)
    HS.woman(H, "lw5", seed=seed + 5)
    H.devices.put_record("lw5", berth["id"], 0, by="a1")
    look5 = berth["looks"][0]
    H.devices._leftovers(hive, berth, 0, "lw_other", None, None, "gone")
    check(bool(look5) and berth["occ"][0] == "lw5" and berth["looks"][0] == look5,
          "Devices._leftovers for someone else never clears the look of the woman in the place")
    # ... and the background cursor (background.work_one: WP-17's, once merged) frees a dead woman's place the same way
    from sentient.hollow import background as BG
    if hasattr(BG, "work_one"):
        H.s.npcs.index["lw5"]["alive"] = False
        berth["wt"] = H.now() - 10.0
        BG.work_one(H, hive, berth, H.now())
        check(berth["occ"][0] is None and berth["looks"][0] is None and H.devices.state(hive, berth)["lk"] == [None],
              "the background cursor frees a dead woman's place: her look goes with her")
    else:
        H.devices.release_record("lw5", "admin")
        print("skip the background cursor's way out (background.work_one is WP-17's: not on this tree)")
    # in the world: her first touch writes her live look on a place filled without one (an older save's hold, a
    # restore, the manager's activation: occ written by hand) and caches it; a stale look is replaced
    w = live(H, HS.woman(H, "lw6", seed=seed + 6))
    HS.hold_in(H, hive, frame, w, 0)
    frame.pop("looks", None)
    H.s.npcs.index["lw6"].pop("hl", None)
    wl = D.look_of(w)

    def fl():
        return (frame.get("looks") or [None])[0]
    H.devices._update_held(w, 0.1, H.now())
    check(bool(wl) and fl() == wl and H.devices.state(hive, frame)["lk"] == [wl] and
          H.s.npcs.index["lw6"].get("hl") == wl,
          "her first touch in the world writes her live look on a place held without one, and caches it (sm['hl'])")
    w.ahold_rt = None                               # (back in the world: a first touch again)
    D.Devices._look_slot(frame, 0, rec_look)        # (a look cached for her before: her clothes since changed)
    H.devices._update_held(w, 0.1, H.now())
    check(fl() == wl, "... and replaces a stale look with her live one")
    # a place her hold names, found empty (a bare write lost it), is hers again at her next update - with her look
    frame["occ"][0] = None
    D.Devices._look_slot(frame, 0, None)
    H.devices._update_held(w, 0.1, H.now())
    check(frame["occ"][0] == "lw6" and fl() == wl and H.devices.state(hive, frame)["lk"] == [wl],
          "a place her hold names, found empty, is re-occupied with her look")
    H.devices.release(w, "admin")
    # junk: a malformed look is never written
    D.Devices._look_slot(frame, 0, rec_look)
    D.Devices._look_slot(frame, 0, "a:zz")
    check(frame["looks"][0] is None, "a malformed look is never written (None)")


# ====================================================================== the geometry (3.8) and spec v2 (layout.md 8.1)
G2_KINDS = ("carousel", "censer", "carillon", "lung", "inmost", "ignition", "palate", "lavage", "galvanic", "shelfward",
            "orchard", "arbour", "somnarium", "yoke", "stepmill", "galley")


def _standins(plan):
    """Stand-in Kinds for the factory kinds a plan places (hollowstand.standin_kind: a lenient row and a plain Kind - its
    bodies on its spec's slot cells)."""
    made = []
    slots = {}
    for d in plan["devices"]:
        slots[d["kind"]] = max(slots.get(d["kind"], 0), int(d.get("slots", 1)))
    for k in G2_KINDS:
        if k in slots and k not in D.KINDS:
            n = slots[k]
            HS.standin_kind(k, slots=n, holds=n > 0, capacity=n > 0, pose=(k if n > 0 else None))
            made.append(k)
    return made


def _plain(kd, k):
    """The kind as one that says nothing of where its bodies are: k itself when it does not (a stand-in, a stub), else a
    plain Kind of the same places (a live kind has a body_at of its own; the framework's must hold for the next)."""
    if type(k).body_at is D.Kind.body_at:
        return k
    return type("Plain_%s" % kd, (D.Kind,), {"kind": kd, "slots": k.slots, "holds": True})()


def _rot_vec(v, r):
    x, z = v
    for _ in range(r % 4):
        x, z = -z, x
    return x, z


@guarded
def geometry():
    from sentient.hollow import hive_gen2 as G2
    from sentient.hollow import stamp as ST
    t0 = time.time()
    plan = G2.build_hive2(7, "harvest", "small", blocks=False)
    made = _standins(plan)
    try:
        worst, n_dev, n_slot = 0.0, 0, 0
        moved_bad, i3_bad = [], []
        sc_bad, n_sc, spread = [], 0, 0
        apart = (99.0, None, 0, 0)
        recs = {}
        for rot in range(4):
            H = HS.stand_h()
            hive = HS._base_record("g%d" % rot, 7, "harvest", "small", (1000, 60, 1000))
            hive["rot"] = rot
            to_world, r_ = ST.transform(hive, plan)
            for spec in plan["devices"]:
                if spec["kind"] in ("pen", "stand") or spec["kind"] not in D.KINDS:
                    continue
                dev = H.devices.make(hive, spec, to_world, r_)
                hive["devices"][dev["id"]] = dev
                recs.setdefault(spec["id"], {})[rot] = dev
                k = D.KINDS[dev["kind"]]
                a = dev["a"]
                g = dev["g"]
                n_dev += 1
                for i in range(int(dev["slots"])):
                    p, yaw = k.body_at(dev, i)
                    e = g["sc"][i]
                    worst = max(worst, abs(e[0] - (p[0] - a[0] - 0.5)), abs(e[1] - (p[1] - a[1])),
                                abs(e[2] - (p[2] - a[2] - 0.5)))
                    n_slot += 1
                # a kind with no body_at of its own (the stubs', WP-31) holds each body on its slot's own cell: the
                # cell's floor centre, facing the cell's f (Kind.body_at) - never all on the anchor
                if dev["kind"] in G2_KINDS and isinstance(dev.get("sc"), list) and int(dev["slots"]) > 0:
                    cells = set()
                    plain = _plain(dev["kind"], k)      # (the framework's own body_at: k's, unless k is live with its own)
                    own = [k.body_at(dev, i)[0] for i in range(int(dev["slots"]))]
                    for i in range(len(own)):           # (whoever places them: never two women in one place)
                        for j in range(i):
                            apart = min(apart, (math.dist(own[i], own[j]), spec["id"], j, i))
                    for i in range(int(dev["slots"])):
                        c = dev["sc"][i]
                        p, yaw = plain.body_at(dev, i)
                        want = (c[0] + 0.5, c[1] + 0.0625, c[2] + 0.5)
                        if max(abs(p[j] - want[j]) for j in range(3)) > 1e-9 or \
                                abs(yaw - D.yaw_of(int(c[3]) if len(c) > 3 else dev["f"])) > 1e-9:
                            sc_bad.append((spec["id"], i, rot))
                        cells.add((round(p[0], 3), round(p[2], 3)))
                        n_sc += 1
                    spread += int(len(cells) > 1)
                # the spec moved as the anchor is: every slot cell, path cell, gate and box corner keeps its offset from
                # the anchor, turned by the hive's turn; facings turned; the wheel and the peal kept as points
                sa = spec["a"]
                for key in ("sc", "path", "walk", "shaft"):
                    for c_spec, c_dev in zip(spec.get(key) or (), dev.get(key) or ()):
                        want = _rot_vec((c_spec[0] - sa[0], c_spec[2] - sa[2]), rot)
                        got = (c_dev[0] - a[0], c_dev[2] - a[2])
                        if abs(want[0] - got[0]) > 1e-6 or abs(want[1] - got[1]) > 1e-6 or c_dev[1] - a[1] != c_spec[1] - sa[1]:
                            moved_bad.append((spec["id"], key, rot))
                        if key == "sc" and len(c_spec) > 3 and c_dev[3] != (int(c_spec[3]) + rot) & 3:
                            moved_bad.append((spec["id"], "sc.f", rot))
                for name, c_spec in (spec.get("gates") or {}).items():
                    want = _rot_vec((c_spec[0] - sa[0], c_spec[2] - sa[2]), rot)
                    c_dev = dev["gates"][name]
                    if (c_dev[0] - a[0], c_dev[2] - a[2]) != want:
                        moved_bad.append((spec["id"], "gates", rot))
                for key in ("wheel", "peal"):
                    if key in spec:
                        want = _rot_vec((spec[key][0] - sa[0] - 0.5, spec[key][2] - sa[2] - 0.5), rot)
                        got = (dev[key][0] - a[0] - 0.5, dev[key][2] - a[2] - 0.5)
                        if abs(want[0] - got[0]) > 1e-6 or abs(want[1] - got[1]) > 1e-6:
                            moved_bad.append((spec["id"], key, rot))
                if "fp" in spec:
                    fp = dev["fp"]
                    corners = [spec["fp"][:3], spec["fp"][3:]]
                    w = [to_world(*c) for c in corners]
                    want = [min(w[0][0], w[1][0]), min(w[0][1], w[1][1]), min(w[0][2], w[1][2]),
                            max(w[0][0], w[1][0]), max(w[0][1], w[1][1]), max(w[0][2], w[1][2])]
                    if fp != want or not (fp[0] <= fp[3] and fp[1] <= fp[4] and fp[2] <= fp[5]):
                        moved_bad.append((spec["id"], "fp", rot))
                if dev["f"] != (int(spec.get("f", 0)) + rot) & 3 or dev.get("deck") != spec.get("deck") or \
                        dev.get("hall") != spec.get("hall") or ("var" in spec and dev.get("var") != spec["var"]):
                    moved_bad.append((spec["id"], "f/deck/hall/var", rot))
                # CLIENT I-3
                kd = dev["kind"]
                if kd == "censer" and g.get("h") != [round(dev["hang"][i] - a[i], 3) for i in range(3)]:
                    i3_bad.append((kd, rot))
                if kd == "carillon" and g.get("c") != [round(dev["peal"][i] - a[i], 3) for i in range(3)]:
                    i3_bad.append((kd, rot))
                if kd == "lung" and (g.get("land") != 0 or g.get("R") != 6.1):
                    i3_bad.append((kd, rot))
                if kd == "inmost" and g.get("win") != dev["f"]:
                    i3_bad.append((kd, rot))
                if kd == "ignition" and g.get("sp") != spec.get("sp"):
                    i3_bad.append((kd, rot))
                if kd == "palate" and g.get("seg") != spec.get("var"):
                    i3_bad.append((kd, rot))
                if kd == "lavage" and g.get("len") != len(spec.get("path") or ()):
                    i3_bad.append((kd, rot))
                if kd == "carousel" and (g.get("ax") != [0.0, 0.0, 0.0]):
                    i3_bad.append((kd, rot, g.get("ax")))
                if kd in ("lung", "inmost") and g.get("ax") != [round(dev["hub"][0] - a[0], 3), round(dev["hub"][1] - a[1], 3),
                                                                 round(dev["hub"][2] - a[2], 3)]:
                    i3_bad.append((kd, "ax", rot))
            pal = [d for d in hive["devices"].values() if d["kind"] == "palate"]
            ch = [H.devices.state(hive, d)["g"]["chute"] for d in pal]
            if pal and sorted(ch) != [0] * (len(pal) - 1) + [1]:
                i3_bad.append(("palate chute", rot, ch))
        check(worst <= 0.001 and n_slot > 60, "tile.g.sc == body_at frames minus the anchor's floor centre within 1 mm, every "
              "slot of %d devices at four turns (%d slots; worst %.4f m)" % (n_dev // 4, n_slot, worst))
        check(not sc_bad and n_sc > 40 and spread > 8,
              "a factory kind with no body_at of its own sits her on her spec's slot cell (Kind.body_at: each cell's floor "
              "centre, facing its f): %d bodies, %d devices of several places spread over their cells (%s)" % (
                  n_sc, spread, sc_bad[:3] or "every one"))
        check(0.4 < apart[0] < 99.0, "... and no factory kind - by its own body_at, once it is live - puts two women in one "
              "place: the nearest two sit %.2f m apart (%s, places %s and %s)" % apart)
        check(not moved_bad, "spec v2 moved as the anchor is: slot cells (facings turned), paths, walks, shafts, gates, "
              "boxes re-normalised, the wheel and the peal as points; f, deck, hall, var kept (%s)" % (moved_bad[:4] or
                                                                                                      "every turn"))
        check(not i3_bad, "CLIENT I-3: censer h, carillon c, lung land/R, heart win, spark sp, palate seg and one chute, "
              "lavage len, ax from the hub and the wheel (%s)" % (i3_bad[:4] or "all"))
        multi = [d for d in recs.values() if d[0]["kind"] in ("galvanic", "galley") and d[0]["g"].get("ax")]
        check(multi and all(abs(sum(e[0] for e in d[0]["g"]["sc"]) / len(d[0]["g"]["sc"]) - d[0]["g"]["ax"][0]) < 1e-3
                            for d in multi), "ax for a row kind with no hub: the centroid of its slots")
        one = [d for d in recs.values() if d[0]["kind"] in ("frame", "palate")]
        check(len({d[0]["kind"] for d in one}) == 2 and all("ax" not in d[0]["g"] for d in one),
              "ax omitted for a one-slot kind without a hub, a fold of the gut among them (its model stands at its anchor)")
        check(time.time() - t0 < 20.0, "geometry ran in %.1f s" % (time.time() - t0))
    finally:
        for k in made:
            HS.forget_kind(k)


# ====================================================================== pw per deck (F-7), st (N-7), occ
@guarded
def power_and_state():
    from sentient.hollow import economy as ECO
    H = HS.stand_h()
    hive = HS.v2_hive(H)
    hive["eco"]["power"]["bank"] = [0.9, 0.6, 0.3]
    devs = {}
    for deck in (0, 1, 2, 3):
        devs[deck] = HS.device(H, hive, "frame", deck=deck, i=900 + deck)
    got = {d: H.devices.tile(hive, devs[d])["pw"] for d in devs}
    check(got == {0: 0.9, 1: 0.9, 2: 0.6, 3: 0.3}, "pw is the device's deck bank - deck 0 reads deck 1's (F-7): %s" % got)
    check(all(H.devices.tile(hive, devs[d])["pw"] == round(ECO.power_at(hive, devs[d]), 2) for d in devs),
          "pw == economy.power_at")
    devs[2]["on"] = False
    check(H.devices.tile(hive, devs[2])["pw"] == 0.0, "pw 0 while it is off")
    v1 = HS.v1_hive(HS.stand_h(), power=0.42)
    H1 = HS.stand_h()
    v1 = HS.v1_hive(H1, power=0.42)
    f1 = HS.device(H1, v1, "frame", i=1)
    check(H1.devices.tile(v1, f1)["pw"] == 0.42, "a v1 hive: its power")
    d = devs[1]
    d["st"].update({"gem": 0.5, "zz_private": 3, "gr": 0.4, "clue": {"l1": [1, 2]}})
    d["fault"] = True
    st = H.devices.tile(hive, d)["st"]
    check(st.get("fault") == 1 and "broken" not in st and "zz_private" not in st and st.get("gr") == 0.4 and
          st.get("clue") == {"l1": [1, 2]} and st.get("gem") == 0.5,
          "st: the published keys and the generic ones (gr, clue), fault from the record, a private key never shown "
          "(N-7, F-14): %s" % sorted(st))
    d["broken"] = True
    check(H.devices.tile(hive, d)["st"].get("broken") == 1, "broken from the record")
    big = HS.device(H, hive, "berth", i=950, slots=20)
    big["occ"] = ["w%d" % i for i in range(20)]
    t = H.devices.state(hive, big)
    check(len(t["occ"]) == 16 and len(t["lk"]) == 16, "occ and lk keep at most 16 places")


# ====================================================================== the temperature band (F-9)
@guarded
def temp_band():
    H = HS.stand_h()
    hive = HS.v1_hive(H)
    HS.standin_kind("tk_warm", slots=1, holds=True, pose="tk_warm",
                    body={"fed": True, "warmth": 0.9, "exertion": 0.05, "temp_band": (35.9, 38.5), "touches": (),
                          "stasis": False, "conscious_floor": 0.0, "posture": "seated"})
    try:
        check(D.temp_band("tk_warm") == (35.9, 38.5) and D.temp_band("frame") == D.HALL_BAND and
              D.temp_band("no_such") == D.HALL_BAND, "temp_band: the kind's own band, else the halls' (35.9-37.7)")
        out = {}
        for kind in ("tk_warm", "frame"):
            dev = HS.device(H, hive, kind, i=70 + len(out), a=[30 + 3 * len(out), 46, 0])
            n = live(H, HS.woman(H, "tb-%s" % kind, seed=5))
            ah = HS.hold_in(H, hive, dev, n, 0)
            rt = H.devices._rt(n, H.now())
            n.body.temp = 38.3
            H.devices._body(n, D.KINDS[kind], hive, dev, ah, rt, 0.05, H.now())
            t1 = round(n.body.temp, 2)
            n.body.temp = 39.4
            H.devices._body(n, D.KINDS[kind], hive, dev, ah, rt, 0.05, H.now())
            out[kind] = (t1, round(n.body.temp, 2))
        check(out["tk_warm"][0] >= 38.2 and out["tk_warm"][1] <= 38.5 and out["frame"][0] <= 37.7 and out["frame"][1] <= 37.7,
              "a held body is kept in her kind's band: a warm kind lets 38.3 stand and clamps at 38.5 (under the floor's "
              "39.5); the frame clamps at the halls' 37.7 (%s)" % out)
    finally:
        HS.forget_kind("tk_warm")


# ====================================================================== consoles (N-4) and hold.k (P-5)
class _TileWorld(HS.World):
    def __init__(self, tiles):
        self.tiles = tiles

    def get_tile(self, x, y, z):
        return self.tiles.get((x, y, z))


@guarded
def consoles():
    H = HS.stand_h()
    hive = HS.v1_hive(H)
    loom = HS.device(H, hive, "loom", i=1, a=[3, 46, 0])
    organ = HS.device(H, hive, "organ", i=2, a=[9, 46, 0])
    hive["consoles"] = {"20,46,5": loom["id"], "21,46,5": "organ:2", "bad": "x", "22,46,5": "h1:nothing:9"}
    H.devices.index_hive(hive)
    check(H.devices.at((20, 46, 5)) == (hive, loom) and H.devices.at((21, 46, 5)) == (hive, organ),
          "Devices.at on a console cell: its device (hive['consoles'], a local id read as the hive's)")
    check(H.devices.at((22, 46, 5)) == (None, None) and H.devices.at((99, 46, 9)) == (None, None) and
          H.devices.at(("x", 1, 2)) == (None, None) and H.devices.at((1, 2)) == (None, None),
          "a console naming no device, an empty cell and junk: nothing")
    check(H.devices.at((3, 46, 0)) == (hive, loom) and H.devices.at((3, 47, 0)) == (hive, loom),
          "the anchor, and the cell above it, as before")
    H.s.world = _TileWorld({(5, 46, 7): {"type": "hpart", "dev": organ["id"]}, (5, 46, 8): {"type": "hpart", "dev": "zz"}})
    check(H.devices.at((5, 46, 7)) == (hive, organ) and H.devices.at((5, 46, 8)) == (None, None),
          "Devices.at on a socket whose tile is {'type': 'hpart', 'dev': id}: its device (an unknown id: nothing)")
    H.devices.forget_hive(hive["id"])
    check(not H.devices.by_console and H.devices.at((20, 46, 5)) == (None, None), "a forgotten hive's consoles go with it")


@guarded
def hold_k():
    from sentient.hollow import hooks as HK
    H = HS.stand_h()
    H.s.npcs.s = H.s                                # (hooks reach the Hollow through the NPC manager's session)
    hive = HS.v1_hive(H)
    HS.standin_kind("tk_arb", slots=2, holds=True, pose=("arbour", "healer"))
    try:
        dev = HS.device(H, hive, "tk_arb", i=1, a=[3, 46, 0], slots=2)
        out = []
        for slot in (0, 1):
            n = live(H, HS.woman(H, "hk%d" % slot, seed=slot + 3))
            HS.hold_in(H, hive, dev, n, slot)
            e = {}
            HK.snapshot(H.s.npcs, n, e)
            out.append((H.devices.snap(n)["k"], (e.get("hold") or {}).get("k")))
        check(out == [("arbour", "arbour"), ("healer", "healer")],
              "hold.k a slot from the row's pose tuple (P-5): the Devices snapshot and hooks.snapshot (%s)" % out)
        fr = HS.device(H, hive, "dynamo", i=2, a=[9, 46, 0])
        n = live(H, HS.woman(H, "hk9", seed=9))
        HS.hold_in(H, hive, fr, n, 1)
        check(H.devices.snap(n)["k"] == "wheel" and D.pose_of(D.KINDS["frame"], 3) == "frame",
              "a v1 kind's hold.k as before (the wheel's walkers: 'wheel')")
    finally:
        HS.forget_kind("tk_arb")


# ====================================================================== records and the runtime (F-14, G-9)
@guarded
def records():
    from sentient.hollow import hive_gen2 as G2
    from sentient.hollow import stamp as ST
    H = HS.stand_h()
    for name in ("sent", "holding", "traces", "logs", "lockrt", "say", "by_console", "panels", "offers"):
        check(isinstance(getattr(H.devices, name, None), dict), "Devices.%s: runtime state (never saved)" % name)
    plan = {"w": 60, "d": 60, "devices": [{"id": "frame:1", "kind": "frame", "a": [3, -25, 3], "f": 1, "slots": 1,
                                            "stand": [4, -25, 3], "room": "sanguine", "hall": "sanguine", "deck": 2}]}
    hive = HS._base_record("h9", 7, "harvest", "small", (500, 60, 500))
    to_world, rot = ST.transform(hive, plan)
    dev = H.devices.make(hive, plan["devices"][0], to_world, rot)
    check(all(isinstance(dev.get(k), dict) and not dev[k] for k in ("proc", "p", "locks", "sab")) and dev["looks"] == [None]
          and dev["deck"] == 2 and dev["hall"] == "sanguine",
          "a new record carries proc, p, locks, sab (empty), looks a slot, its deck and hall")
    for i in range(12):
        D.say_at(H.devices, dev["id"], "Ana", "consoler.phrase", 100.0 + i)
    q = H.devices.say[dev["id"]]
    check(len(q) == 8 and q[-1]["t"] == 111.0 and q[0]["t"] == 104.0, "say: the last 8 lines heard at a device (G-9)")
    hive["devices"][dev["id"]] = dev
    saved = json.dumps(hive)
    check(all(w not in saved for w in ("consoler.phrase", "lockrt", "holding")), "the runtime state is never in the saved hive")
    # an older record keeping a private key in st: read in both places, moved on the first write, never shown
    old = {"id": "h9:frame:2", "kind": "frame", "a": [1, 2, 3], "f": 0, "slots": 1, "occ": [None],
           "st": {"gem": 0.2, "gk": None, "flow": 0.0, "on": True, "old_pend": 0.7}}
    check(D.private(old, "old_pend") == 0.7 and D.private(old, "gem") is None and "old_pend" not in D.published(old),
          "an older record's private st key: read (private), never published; a published key is not private")
    D.set_private(old, "old_pend", 0.9)
    check(old["proc"] == {"old_pend": 0.9} and "old_pend" not in old["st"] and D.private(old, "old_pend") == 0.9,
          "the first write moves it to proc")
    old2 = {"id": "x", "kind": "frame", "occ": [None, "w"], "st": {"gem": 0.1, "a1": 1, "a2": 2}}
    moved = D.migrate_record(old2)
    check(sorted(moved) == ["a1", "a2"] and old2["st"] == {"gem": 0.1} and old2["proc"] == {"a1": 1, "a2": 2} and
          old2["looks"] == [None, None] and all(old2.get(k) == {} for k in ("p", "locks", "sab")),
          "migrate_record: every private key moved, the records made, looks a slot")
    # stepped: the row's st steps decide a push, as each kind's own shown(dev, steps) does (dev_cradle.shown)
    import inspect
    import re as _re
    from sentient.hollow import dev_cradle as DC
    bad, seen = [], set()
    for kind in K.BLOCK_ORDER:
        src = inspect.getsource(type(D.KINDS[kind]))
        for m in _re.finditer(r"shown\(dev, (\{[^}]*\})\)", src):
            lit = eval(m.group(1))
            seen.add(kind)
            if lit != K.SPECS[kind]["st"]:
                bad.append((kind, lit))
    check(not bad and {"berth", "cocoon", "cradle", "frame"} <= seen,
          "every kind's own shown(dev, steps) passes its row's st steps - stepped(dev) reads the same (%s; %s)"
          % (bad or "agree", ", ".join(sorted(seen))))
    rng = random.Random(5)
    same = True
    for i in range(300):
        st = {"gem": round(rng.uniform(0, 1), 2), "gk": rng.choice((None, "gem_ruby")), "flow": round(rng.uniform(0, 1), 2),
              "on": rng.choice((True, False))}
        d1, d2 = {"kind": "frame", "st": dict(st), "shown": {}}, {"kind": "frame", "st": dict(st), "shown": {}}
        for j in range(4):
            d1["st"]["gem"] = d2["st"]["gem"] = round(rng.uniform(0, 1), 2)
            d1["st"]["flow"] = d2["st"]["flow"] = round(d1["st"]["flow"] + rng.uniform(-0.12, 0.12), 2)
            if D.stepped(d1) != DC.shown(d2, K.SPECS["frame"]["st"]) or d1["shown"] != d2["shown"]:
                same = False
    check(same, "stepped(dev) == dev_cradle.shown(dev, the row's st) on 1200 seeded steps of a frame")
    tk = {"id": "y", "kind": "tk_none", "st": {"q": 1}}
    check(D.published(tk) == {"q": 1} and D.private(tk, "q") is None, "a kind without a row: its st shown as it is")


# ====================================================================== an older save's session end (audit 3.2)
@guarded
def session_end():
    H = HS.stand_h()
    hive = HS.v1_hive(H)
    now = H.now()
    mem = HS.device(H, hive, "memory", i=1, a=[3, 46, 0])
    ber = HS.device(H, hive, "berth", i=2, a=[6, 46, 0])
    cap = K.session_of("memory", 1)["cap_h"] * K.GAME_HOUR
    ah = {"dev": mem["id"], "kind": "memory", "slot": 0, "t": round(now - 10.0, 1)}
    e1 = D.session_end(H.devices, hive, mem, 0, ah, now, "s1")
    check(e1 == round(now + cap - 10.0, 1), "a hold without end_t: now + what is left of her session (%s, cap %s)"
          % (e1 - now, cap))
    check(D.session_end(H.devices, hive, mem, 0, ah, now + 500.0, "s1") == e1, "set once: never moved again here")
    ends = []
    for i in range(6):
        ah = {"dev": mem["id"], "kind": "memory", "slot": 0, "t": round(now - 50000.0, 1)}
        ends.append(D.session_end(H.devices, hive, mem, 0, ah, now, "over%d" % i))
    check(all(now < e <= now + 0.5 * cap + 1e-6 for e in ends) and len(set(ends)) >= 4,
          "held past her session: a short grace, never 0, never past, spread by her id (%s)" % [round(e - now, 1) for e in ends])
    ah = {"dev": ber["id"], "kind": "berth", "slot": 0, "t": round(now - 10.0, 1)}
    check(D.session_end(H.devices, hive, ber, 0, ah, now, "s3") is None and "end_t" not in ah,
          "a hold with no time cap (the berth's store): no end_t")
    ah = {"dev": mem["id"], "kind": "memory", "slot": 0, "t": "junk"}
    e = D.session_end(H.devices, hive, mem, 0, ah, now, "s4")
    check(e is not None and e > now, "a junk start: still a session end ahead (%s)" % e)
    # the first touch in the world sets it
    n = live(H, HS.woman(H, "se1", seed=8))
    hold = HS.hold_in(H, hive, mem, n, 0)
    hold.pop("end_t", None)
    hold["t"] = round(now - 20.0, 1)
    H.s.tick_n += 1
    H.devices.update_held(n, 0.05, 0.001, H.now())
    check(n.d.get("ahold", {}).get("end_t") == round(H.now() + cap - 20.0, 1),
          "her first update in the world sets it (%s)" % n.d.get("ahold", {}).get("end_t"))


# ====================================================================== update_held's flags and the faint (WP-13)
V1_SITTING = ("loom", "memory", "echo")         # (the v1 code: pose in loom/memory; the echo seated since WP-08)
V1_WORKING = ("loom", "dynamo")                 # (pose in loom/wheel)
V1_LIES = ("berth", "cradle")                   # (a faint shown as rest: pose in berth/cradle)


@guarded
def held_update():
    """Devices._update_held reads the registry's posture (economy_minds.md 4.5: devices.held_flags -> kindspec.flags):
    the needs' sitting/working flags and a faint's anim, for every v1 kind that holds, and for a factory kind (a stand-in
    in a v2 hive) by its row's posture alone."""
    H = HS.stand_h()
    hive = HS.v1_hive(H)
    kinds = [k for k in K.BLOCK_ORDER if k in D.KINDS and D.KINDS[k].holds and 1 in K.SPECS[k]["gen"]]
    flags, anim = {}, {}

    def held(hv, kind, i, gen_now):
        dev = HS.device(H, hv, kind, i=50 + i, a=[3 * i, 46, 30 + 3 * gen_now])
        n = live(H, HS.woman(H, "hu%d_%d" % (gen_now, i), seed=200 + i))
        HS.hold_in(H, hv, dev, n, 0)
        seen = []
        n.mind.tick_needs = lambda dt, fl, seen=seen: seen.append(dict(fl))
        H.devices._update_held(n, 0.5, 5005.0)                  # (a 5-second mark: her needs ticked with the flags)
        f = seen[-1] if seen else {}
        H.devices._body = lambda *a, **kw: None                 # (her body's step held still: she stays in her faint)
        try:
            n.body.consciousness, n.body.unconscious = 0.1, True
            H.devices._update_held(n, 0.1, 5005.2)
        finally:
            del H.devices._body
        out = (bool(f.get("sitting")), bool(f.get("working"))), (n.anim if n.d.get("ahold") else "let go")
        if n.d.get("ahold"):
            H.devices.release(n, "admin")
        return out
    for i, kind in enumerate(kinds):
        flags[kind], anim[kind] = held(hive, kind, i, 1)
    want = {k: (k in V1_SITTING, k in V1_WORKING) for k in kinds}
    check(flags == want, "update_held's flags from the row's posture through _update_held: sitting %s, working %s, no "
          "other v1 kind (%s)" % (sorted(k for k in kinds if want[k][0]), sorted(k for k in kinds if want[k][1]),
                                  {k: v for k, v in flags.items() if v != want[k]} or "the v1 table"))
    wanta = {k: ("idle" if k in V1_LIES else "unconscious") for k in kinds}
    check(anim == wanta, "a faint through _update_held: rest (idle) where her body already lies (%s), a collapse "
          "elsewhere (%s)" % (", ".join(V1_LIES), {k: v for k, v in anim.items() if v != wanta[k]} or "every kind"))
    # a factory kind by its posture alone (a stand-in row in a v2 hive): lying rests, seated sits, working works
    v2 = HS.v1_hive(H, hid="hu2", at=(500, 60, 0))
    v2["gen"] = 2
    got = {}
    keys = {"lying": "tklie", "seated": "tkseat", "working": "tkwork", "standing": "tkstand"}
    try:
        for j, (posture, key) in enumerate(keys.items()):
            HS.standin_kind(key, slots=1, holds=True, pose=key, body={"posture": posture})
            got[posture] = held(v2, key, j, 2)
    finally:
        for key in keys.values():
            HS.forget_kind(key)
    check(got == {"lying": ((False, False), "idle"), "seated": ((True, False), "unconscious"),
                  "working": ((False, True), "unconscious"), "standing": ((False, False), "unconscious")},
          "a factory kind's flags and faint by its row's posture in a v2 hive (%s)" % got)
    # ... read in the hive's own generator: a kind of both whose v2 override changes the posture (seated in a v1 hive,
    # lying in a factory hive) sits in the one and rests in the other
    HS.standin_kind("tkvar", slots=1, holds=True, pose="tkvar", gen=(1, 2), body={"posture": "seated"},
                    v2={"body": {"posture": "lying"}})
    try:
        by_gen = (held(hive, "tkvar", 20, 1), held(v2, "tkvar", 21, 2))
    finally:
        HS.forget_kind("tkvar")
    check(by_gen == (((True, False), "unconscious"), ((False, False), "idle")),
          "the flags and the faint read in the hive's own generator (a v2 override of the posture: %s)" % (by_gen,))


# ====================================================================== the vital floor's let-out by generator (WP-13)
@guarded
def let_out_gen():
    """Devices._let_out sends a failing woman to the kinds whose recovery row treats the failing vital in her hive's own
    generator (devices.recovery_kinds(vital, gen_of(hive)), F-3): v1 the Hush Cradle, else the berth, for every vital; a
    v2 hive's berth takes no air (ECONOMY 8.2), so with the cradle full she is set down beside her device."""
    out = {}
    for gen, vital, cradle_full in ((1, "air", True), (2, "air", True), (2, "plasma", True), (2, "air", False)):
        H = HS.stand_h()
        hive = HS.v1_hive(H, hid="lo%d" % gen)
        if gen == 2:
            hive["gen"] = 2
        frame = HS.device(H, hive, "frame", i=1, a=[3, 46, 0])
        cradle = HS.device(H, hive, "cradle", i=2, a=[6, 46, 0])
        HS.device(H, hive, "berth", i=3, a=[9, 46, 0])
        if cradle_full:
            for s in range(len(cradle["occ"])):
                HS.hold_out(H, hive, cradle, HS.woman(H, "lo_o%d" % s, seed=31 + s), s)
        n = live(H, HS.woman(H, "lo_n", seed=40))
        why = H.devices.put(n, frame["id"], 0, by="a1")
        ah = n.d.get("ahold")
        if why is None and ah:
            H.devices._let_out(n, D.KINDS["frame"], hive, frame, ah, vital, H.now())
        out[(gen, vital, cradle_full)] = (n.d.get("ahold") or {}).get("kind") or ("set down" if why is None else why)
    want = {(1, "air", True): "berth", (2, "air", True): "set down", (2, "plasma", True): "berth",
            (2, "air", False): "cradle"}
    check(out == want, "the vital floor's let-out by the hive's generator: v1 air -> the berth when the cradle is full; "
          "v2 air -> the cradle, else set down (its berth takes no air); v2 plasma -> the berth (%s)"
          % {"%d %s %s" % k: v for k, v in out.items()})


# ====================================================================== hooks.cage_blame (WP-02's hand-off)
class _N:
    def __init__(self, pos, taken=None):
        self.pos = list(pos)
        self.d = {"taken": taken} if taken else {}


@guarded
def cage_blame():
    from sentient.hollow import hooks as HK
    H = HS.stand_h()
    H.hive_at = __import__("sentient.hollow.manager", fromlist=["HollowManager"]).HollowManager.hive_at.__get__(H)
    v1 = HS.v1_hive(H, hid="c1", at=(0, 60, 0))
    v1["cantor"] = "n7"
    mgr = H.s.npcs
    mgr.s = H.s
    check(HK.cage_blame(mgr, _N((59.0, 60, 0))) == "n7" and HK.cage_blame(mgr, _N((61.0, 60, 0))) is None,
          "a v1 hive: 60 m exactly (44 + 16), as before")
    check(HK.cage_blame(mgr, _N((10.0, 60, 0), {"by": "k3"})) == "k3", "the alien that brought her first")
    v2 = HS.v1_hive(H, hid="c2", at=(1000, 60, 0))
    v2.update({"gen": 2, "r": 90.0, "cantor": None})
    check(HK.cage_blame(mgr, _N((1100.0, 60, 0))) == "hive:c2" and HK.cage_blame(mgr, _N((1107.0, 60, 0))) is None,
          "a v2 hive: its reach + 16 (90 + 16 = 106 m) - its deep halls past the old 60 m are the hive's")


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].lstrip("-").isdigit() else 20261218
    print("seed %d" % seed)
    t0 = time.time()
    look_grammar()
    looks_written(seed)
    geometry()
    power_and_state()
    temp_band()
    consoles()
    hold_k()
    records()
    session_end()
    held_update()
    let_out_gen()
    cage_blame()
    print("\n%d failure(s)  (%.1f s)" % (len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
