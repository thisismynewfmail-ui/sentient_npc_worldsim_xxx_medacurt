"""Logistics v2 on stand-ins (economy_minds.md 2.8 and 11 E8; plan.md WP-15's acceptance): a few cells of a fake world,
no game, under 3 s.

  L0  v1 unchanged: a v1 hive's store (vaults, then the queue), flush, drop_on_line (watched: onto the belt; far:
      a vault), belts at 1.1 b/s and the gullet into a vault; its watch radius and one 60 m sweep; none of the v2 API
      touches it.  A gen-2 hive with no ledger yet keeps v1's paths with WP-02's hand-off: its belt lines swept where
      they lie, its watch radius its reach + 30
  L1  trays: put() into the kind's tray up to its TRAY_MAX (a full tray spills, counted), else into the bank; fluids
      by vein; the belts carry whole units to the deck's gullet within the beat (fractions stay); under torque 0.3
      the trays wait (watched) and empty themselves out of sight after TRAY_H (a loom's 3 gh); collect(); a tray of
      bands is no goods
  L2  belts by torque: (0.4 + 1.0 torque) x (0.9 + 0.1 rhythm) blocks a second, standing under 0.3; step() moves an
      item at that speed
  L3  gullets per deck: an item reaching a deck's gullet joins that deck's gullet; deck 1's is home at once
  L4  goods capsules by pneuma: 0.004 a crate of 6 units while pneuma >= 0.3, home after their ride (nothing banked
      before); under 0.3 the crates wait, the Drones carry them by the stairs out of sight (a crate a trip, 2 / 3 gh a
      round trip a Drone), never while the player watches (their chore); haul() and arrive(); the capsule's fx
  L5  the Vault Hall mirror: the chests show VAULT_LAYOUT; written only while as last written; a taken stack is
      reconciled - the stock debited, counted, tagged (F1(1)), raise_alarm("loot", 0.03, by=player, pos=chest) at most
      once in 30 real s, none in creative mode (the stock still debited); what the player put in becomes the hive's;
      the reserve gate (lumen above the care reserve - audit D3 -, salt and haem above theirs, nothing in a care debt);
      a broken vault spills what it showed; the chest the player has open is never written; old contents migrate
  L6  the hoard: by identity, FIFO, 400 stacks; the router (food, tools, medicine, coins, the hive's products; bait
      and the rest kept, sorted) within its budget, the routed identities kept (64); the Drones' sort out of sight,
      none while a Lexicon Well answers
  L7  the vault-read API: stock_items and take (reserves, care debts, the commonest stones first, items by identity)
  L8  a v2 hive's store and drop_on_line; the standing belt's goods; the pipeline (in transit, never drawable); the
      hive's items left on a belt out of sight delivered; a junk save made sane; the timing
  L9  no chest offers more than a non-care hand may take: stale offers written over at once (every stock the chests
      show; the open chest too, its window to the joined tabs or the opener alone), a vault the mirror cannot read
      counted for nothing and read as soon as its chunk is loaded (sec_unread), a care reserve that rises with the
      chest held open or opened later, or in the beat (sec_reserve_rise); what a take outran owed and paid out of the
      stock's free goods - the race in the game's tick order, two kinds of stone in it, one stock stuck under its
      reserve beside two paid, the same with after_beat, a scripted client racing every pass, lumen owed paid only
      above the care reserve (sec_owed); a hoard thing handed out once with after_beat, the hook round the player's
      move or the mirror run as a vault breaks (sec_identity); a watched long beat's fx; a stone with only a "from" is
      bait
  L10 junk vault records (tile["mir"]) and junk shown records never wedge the mirror nor bank goods twice
      (sec_junk_tile)

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_logistics.py
"""
import json
import math
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import hollowstand as HS                                    # noqa: E402
from sentient.hollow import economy as ECO                 # noqa: E402
from sentient.hollow import kindspec as K                  # noqa: E402
from sentient.hollow import logistics as L                 # noqa: E402
from sentient.items import items as I                      # noqa: E402
from sentient.world import blocks as B                     # noqa: E402

FAILS = []
GH = ECO.GAME_HOUR
OFF = (0, 60, 0)                    # where the stand-in v2 hive stands (hollowstand.v2_hive's default)
FAR = (4000.5, 61.0, 4000.5)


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


def near(a, b, ab=1e-6):
    return abs(a - b) <= ab


# ====================================================================== a few cells of a world
class World:
    """Blocks and tiles by position in the loaded chunks; anything else is unloaded (None)."""
    def __init__(self):
        self.blocks, self.metas, self.tiles = {}, {}, {}
        self.loaded = set()
        self.writes = []

    def load(self, x, z):
        self.loaded.add((int(x) >> 4, int(z) >> 4))

    def unload(self, x, z):
        self.loaded.discard((int(x) >> 4, int(z) >> 4))

    def _in(self, x, z):
        return (int(x) >> 4, int(z) >> 4) in self.loaded

    def put(self, c, bid, meta=0, tile=None):
        c = (int(c[0]), int(c[1]), int(c[2]))
        self.load(c[0], c[2])
        self.blocks[c] = bid
        self.metas[c] = meta
        if tile is not None:
            self.tiles[c] = tile

    def get(self, x, y, z):
        if not self._in(x, z):
            return None
        return self.blocks.get((int(x), int(y), int(z)), 0)

    def get_meta(self, x, y, z):
        return self.metas.get((int(x), int(y), int(z)), 0)

    def get_tile(self, x, y, z):
        if not self._in(x, z):
            return None
        return self.tiles.get((int(x), int(y), int(z)))

    def set_tile(self, x, y, z, data):
        if not self._in(x, z):
            return False
        self.tiles[(int(x), int(y), int(z))] = data
        return True

    def update_tile(self, x, y, z, data, notify=True):
        if not self.set_tile(x, y, z, data):
            return False
        self.writes.append((int(x), int(y), int(z)))
        return True


class Ent:
    _n = [0]

    def __init__(self, item, pos, vel=None, owner=None):
        Ent._n[0] += 1
        self.id = "e%d" % Ent._n[0]
        self.item, self.pos, self.owner = dict(item), list(pos), owner
        self.vel = list(vel or (0.0, 0.0, 0.0))
        self.rest = True


class Entities:
    def __init__(self):
        self.items = {}

    def drop(self, item, pos, vel=None, owner=None, delay=0.6, thrown_by=None):
        e = Ent(item, pos, vel, owner)
        self.items[e.id] = e
        return e

    def near(self, pos, radius):
        r2 = radius * radius
        return [e for e in self.items.values() if sum((e.pos[k] - pos[k]) ** 2 for k in range(3)) <= r2]

    def remove(self, eid):
        return self.items.pop(eid, None)


def wv(c):
    return [c[0] + OFF[0], c[1] + OFF[1], c[2] + OFF[2]]


BELT, GULLET, VAULT = L.BELT, L.GULLET, L.VAULT
LINE2 = [[74, -25, z, B.S] for z in range(10, 31)]            # hive2/deck2.py: x 74 flowing south into gullet_d2
LINE3 = [[x, -36, -12, B.W] for x in range(30, 9, -1)]        # hive2/deck3.py: z -12 flowing west into gullet_d3


def chest():
    return {"type": "chest", "inv": [None] * 27, "owner": None, "plot": "hive"}


def rig(kinds=None, player=FAR):
    """A stand-in H with a fake world and its v2 hive: the plan meta's vaults, gullets, stations and decks in world
    cells, deck 2's and deck 3's belt lines as hive2 lays them, every block in loaded chunks."""
    H = HS.stand_h()
    H.s.world = World()
    H.s.entities = Entities()
    H.s.player.pos = list(player)
    hive = HS.v2_hive(H, kinds=kinds if kinds is not None else HS.first_kinds())
    plan = HS.load_plan()
    a = hive["a"]
    a["gullets"] = [{"id": g["id"], "deck": g["deck"], "a": wv(g["a"]), "s": wv(g["s"]), "dock": wv(g["dock"])}
                    for g in plan["gullets"]]
    a["stations"] = [{"dev": "%s:%s" % (hive["id"], st["dev"]), "deck": st["deck"], "name": st["name"],
                      "dock": wv(st["dock"]), "stand": wv(st["stand"]), "run": st.get("run")} for st in plan["stations"]]
    a["belt_lines"] = [{"id": "belt_d2", "deck": 2, "gullet": wv([74, -25, 31]),
                        "cells": [wv(c[:3]) + [c[3]] for c in LINE2]},
                       {"id": "belt_d3", "deck": 3, "gullet": wv([9, -36, -12]),
                        "cells": [wv(c[:3]) + [c[3]] for c in LINE3]}]
    a["belts"] = [c for ln in a["belt_lines"] for c in ln["cells"]]
    w = H.s.world
    for c in a["belts"]:
        w.put(c, BELT, c[3])
    for g in a["gullets"]:
        w.put(g["a"], GULLET, 0, chest())
    for c in a["vaults"]:
        w.put(c, VAULT, B.W, chest())
    return H, hive


def lg_of(hive):
    return L._st(hive)


def watch(H, at=(10.5, 61.0, 10.5)):
    H.s.player.pos = list(at)


def hall(H, hive):
    v = hive["a"]["vaults"]
    H.s.player.pos = [v[0][0] - 1.5, v[0][1] + 0.0, v[0][2] + 3.5]


def tile_of(H, c):
    return H.s.world.get_tile(c[0], c[1], c[2])


def inv_count(t, key, **flags):
    return sum(int(s["n"]) for s in (t or {}).get("inv") or () if s and s["k"] == key
               and all(s.get(f) == v for f, v in flags.items()) and (flags or "geode" not in s))


class Alarms:
    """alien_mind.on_alarm recorded (raise_alarm's door reaches it only when the level rose)."""
    def __enter__(self):
        from sentient.hollow import alien_mind as AM
        self.AM, self.was, self.calls = AM, AM.on_alarm, []
        AM.on_alarm = lambda H, hive, why, nid, by, pos=None: self.calls.append((why, by, pos))
        return self

    def __exit__(self, *a):
        self.AM.on_alarm = self.was


# ====================================================================== L0 v1 unchanged
@guarded
def sec_v1():
    H = HS.stand_h()
    H.s.world = World()
    H.s.entities = Entities()
    hive = HS.v1_hive(H, a={"vaults": [[58, 52, 3], [58, 52, 4]], "belts": [[10, 50, 0, B.E], [11, 50, 0, B.E]],
                            "gullet": [12, 50, 0]}, vault_q=[])
    w = H.s.world
    for c in hive["a"]["vaults"]:
        w.put(c, VAULT, B.W, None)
    for c in hive["a"]["belts"]:
        w.put(c, BELT, c[3])
    w.put(hive["a"]["gullet"], GULLET, 0, chest())
    lg = H.logi
    check(not L.is_v2(hive) and lg.watch_r(hive) == 96.0 and lg.sweeps(hive) == [((0, 60, 0), 60.0)]
          and L.belt_speed(hive) == 1.1,
          "v1: no ledger - watch radius 96, one 60 m sweep round the centre, belts at 1.1 b/s")
    lg.store(hive, [I.make("bread", 3), I.make("gem_ruby", 2)])
    t = tile_of(H, (58, 52, 3))
    check(t is not None and t.get("plot") == "hive:h1" and t.get("owner") is None and inv_count(t, "bread") == 3
          and inv_count(t, "gem_ruby") == 2 and hive["vault_q"] == [] and "mir" not in t,
          "v1 store: into the first loaded vault (plot hive:h1, owner none, no mirror record), nothing queued")
    w.unload(58, 3)
    lg.store(hive, [I.make("rope", 2)])
    check(hive["vault_q"] == [I.make("rope", 2)], "v1 store: a vault's chunk unloaded - the goods wait in the queue")
    w.load(58, 3)
    H.s.tick_n = 1000
    lg.step(0.05)
    check(hive["vault_q"] == [] and inv_count(tile_of(H, (58, 52, 3)), "rope") == 2,
          "v1 flush (every 5 real s in step): the queue into the vaults once their chunk is loaded")
    H.s.player.pos = [5.0, 61.0, 5.0]
    ok = lg.drop_on_line(hive, I.make("gem_topaz", 1), near=[10, 52, 1])
    es = list(H.s.entities.items.values())
    check(ok is True and len(es) == 1 and es[0].pos == [10.5, 51.05, 0.5] and es[0].owner == "hive:h1",
          "v1 drop_on_line watched: the gem onto the nearest belt (owned by the hive)")
    H.s.player.pos = list(FAR)
    ok = lg.drop_on_line(hive, I.make("gem_diamond", 1), near=[10, 52, 1])
    check(ok is False and inv_count(tile_of(H, (58, 52, 3)), "gem_diamond") == 1,
          "v1 drop_on_line far away: straight into a vault")
    H.s.player.pos = [5.0, 61.0, 5.0]
    e = es[0]
    e.pos = [10.5, 51.0, 0.4]
    lg.step(0.05)
    check(near(e.vel[0], 1.1) and near(e.vel[2], 0.2) and e.rest is False,
          "v1 step: an item on a belt goes along it at 1.1 b/s, kept centred (vel %s)" % [round(v, 3) for v in e.vel])
    e.pos = [12.5, 51.0, 0.5]
    H.s.app.sent.clear()
    lg.step(0.05)
    check(e.id not in H.s.entities.items and inv_count(tile_of(H, (58, 52, 3)), "gem_topaz") == 1
          and any(m.get("kind") == "hollow_gulp" for m in H.s.app.sent),
          "v1 step: the gullet swallows it into a vault (fx hollow_gulp)")
    before = json.dumps(hive, sort_keys=True)
    nw = len(w.writes)
    got = (lg.mirror(hive), lg.reconcile(hive), lg.beat(hive), L.put(hive, "plates", 2.0), L.hoard_route(hive, 5),
           L.pipeline(hive), L.collect(hive, {"id": "x", "tray": {"plates": 2}}))
    check(got == (0, 0, None, 0.0, [], {}, None) and json.dumps(hive, sort_keys=True) == before and len(w.writes) == nw
          and "eco" not in hive,
          "v1: the v2 API leaves the hive as it was (mirror, reconcile, beat, put, route, pipeline, collect)")
    # a gen-2 hive with no ledger yet: v1's paths, WP-02's hand-off geometry
    H2 = HS.stand_h()
    H2.s.world = World()
    H2.s.entities = Entities()
    h2 = HS.v1_hive(H2, hid="h2", gen=2, r=80.0, vault_q=[],
                    a={"vaults": [[58, 52, 3]], "gullet": [58, 52, 2],
                       "belt_lines": [{"id": "belt_d2", "deck": 2, "gullet": wv([74, -25, 31]),
                                       "cells": [wv(c[:3]) + [c[3]] for c in LINE2]}]})
    h2["a"]["belts"] = list(h2["a"]["belt_lines"][0]["cells"])
    for c in h2["a"]["belts"]:
        H2.s.world.put(c, BELT, c[3])
    H2.s.world.put(wv([74, -25, 31]), GULLET, 0, chest())
    H2.s.world.put([58, 52, 3], VAULT, B.W, None)
    sw = H2.logi.sweeps(h2)
    check(not L.is_v2(h2) and H2.logi.watch_r(h2) == 110.0 and len(sw) == 1 and math.dist(sw[0][0], (74.5, 35.5, 20.5)) < 1e-9,
          "a gen-2 hive without its ledger: watch radius r + 30 (110), its belt line swept where it lies %s" % (sw,))
    H2.s.player.pos = [60.0, 61.0, 20.0]
    e2 = H2.s.entities.drop(I.make("gem_ruby", 1), (74.5, 36.0, 15.5), (0, 0, 0), owner="hive:h2")
    H2.logi.step(0.05)
    check(near(e2.vel[2], 1.1), "... an item on its deck-2 belt, 76 blocks from the centre, moves at v1's 1.1 b/s")
    e2.pos = [74.5, 36.0, 31.5]
    H2.logi.step(0.05)
    check(e2.id not in H2.s.entities.items and inv_count(H2.s.world.get_tile(58, 52, 3), "gem_ruby") == 1,
          "... and its gullet stores it into a vault as v1 does")


# ====================================================================== L1 trays
@guarded
def sec_trays():
    H, hive = rig()
    loom = next(d for d in hive["devices"].values() if d["kind"] == "loom")
    frame = next(d for d in hive["devices"].values() if d["kind"] == "frame")
    eco = hive["eco"]
    p0 = ECO.stock_of(hive, "plates")
    a1 = L.put(hive, "plates", 3.5, loom)
    a2 = L.put(hive, "plates", 1.0, loom)
    a3 = L.put(hive, "silk", 2.0, loom)
    check(near(a1, 3.5) and near(a2, 0.5) and near(a3, 2.0) and loom["tray"] == {"plates": 4.0, "silk": 2.0}
          and near(eco["stats"]["spill"].get("plates", 0.0), 0.5) and near(ECO.stock_of(hive, "plates"), p0),
          "put: into the loom's tray up to its TRAY_MAX (plates 4), the rest spilled and counted; nothing banked")
    g0 = ECO.stock_of(hive, "gems")
    b1 = L.put(hive, "plates", 2.0)
    b2 = L.put(hive, "gems", 1.0, frame)
    check(near(b1, 2.0) and near(ECO.stock_of(hive, "plates"), p0 + 2.0) and near(b2, 1.0)
          and near(ECO.stock_of(hive, "gems"), g0 + 1.0) and not frame.get("tray"),
          "put: without a device, or a kind with no tray for it, into the bank (economy.put)")
    HS.standin_kind("sx_tray", tray={"serum": 12, "haem": 3, "census": 6}, deck=(1,))
    try:
        st = HS.device(H, hive, "sx_tray", deck=1)
        eco["stock"]["haem"] = 1.0                       # (under its cap: the founding 8 is over the base cap of 6)
        L.put(hive, "serum", 5.0, st)
        L.put(hive, "haem", 2.0, st)
        st["tray"]["census"] = 3                         # (bands the bander keeps: its own use, never goods)
        check(st["tray"].get("serum") == 5.0 and "haem" not in st["tray"] and near(ECO.stock_of(hive, "haem"), 3.0),
              "put: haem goes by vein into its bank even where a row names a tray for it; serum vials into the tray")
        loom["tray"]["plates"] = 3.5
        lg = lg_of(hive)
        eco["stock"]["serum"] = 0.0                      # (room under its cap of 6)
        s0 = ECO.stock_of(hive, "serum")
        eco["line"]["pneuma"] = 0.6
        r = H.logi.beat(hive, H.now())
        rode = L._bundle()
        for c in lg["fly"]:
            L._merge(rode, c["goods"])
        check(r["trays"] >= 2 and loom["tray"] == {"plates": 0.5, "silk": 0.0}
              and rode["n"] == {"plates": 3.0, "silk": 2.0} and all(c["d"] == 3 for c in lg["fly"])
              and st["tray"]["serum"] == 0.0 and near(ECO.stock_of(hive, "serum"), s0 + 5.0)
              and st["tray"]["census"] == 3,
              "torque 0.5: within the beat the belts carry every tray's whole units - the loom's to deck 3's gullet and "
              "up the Spine (fractions stay), deck 1's straight home; the bands stay in their tray (%s, %s)"
              % (loom["tray"], rode["n"]))
        eco["line"]["torque"] = 0.1
        L.put(hive, "serum", 2.0, st)
        L.put(hive, "plates", 2.0, loom)
        watch(H)
        t0 = H.now() + 10.0
        H.logi.beat(hive, t0)
        H.logi.beat(hive, t0 + 5 * GH)
        check(near(st["tray"]["serum"], 2.0) and near(loom["tray"]["plates"], 2.5),
              "torque 0.1 and the player watching: the belts stand and the trays wait for a Drone (5 gh)")
        H.s.player.pos = list(FAR)
        L.collect(hive, st)
        L.collect(hive, loom)
        ta = t0 + 6 * GH
        H.logi.beat(hive, ta)                            # (empty trays: no wait counted)
        L.put(hive, "serum", 2.0, st)
        L.put(hive, "plates", 2.0, loom)
        H.logi.beat(hive, ta + 1.0)                      # (the wait counts from the beat that first sees a whole unit)
        H.logi.beat(hive, ta + 1.0 + 1.9 * GH)
        mid = (st["tray"]["serum"], loom["tray"]["plates"])
        H.logi.beat(hive, ta + 1.0 + 2.05 * GH)
        two = (st["tray"]["serum"], loom["tray"]["plates"])
        H.logi.beat(hive, ta + 1.0 + 3.05 * GH)
        three = (st["tray"]["serum"], loom["tray"]["plates"])
        check(near(mid[0], 2.0) and near(mid[1], 2.5) and near(two[0], 0.0) and near(two[1], 2.5) and near(three[1], 0.5),
              "out of sight the standing belts' trays empty by themselves after TRAY_H: 2 gh, a loom's 3 gh "
              "(1.9 gh %s, 2.05 %s, 3.05 %s)" % (mid, two, three))
        st["tray"]["serum"] = 2.5
        got = L.collect(hive, st)
        check(got == {"n": {"serum": 2.0}, "q": []} and near(st["tray"]["serum"], 0.5) and L.collect(hive, st) is None
              and st["tray"]["census"] == 3,
              "collect(): a Drone takes the whole units (2 of 2.5 vials), an empty tray gives nothing, bands never")
    finally:
        HS.forget_kind("sx_tray")


# ====================================================================== L2 belts by torque
@guarded
def sec_belts():
    H, hive = rig()
    L_ = hive["eco"]["line"]
    got = []
    for tq, rh, want in ((0.5, 0.6, 0.9 * 0.96), (1.0, 1.0, 1.4), (0.3, 0.3, 0.7 * 0.93), (0.29, 1.0, 0.0),
                         (0.0, 1.0, 0.0)):
        L_["torque"], L_["rhythm"] = tq, rh
        got.append((tq, rh, round(L.belt_speed(hive), 4), round(want, 4)))
    check(all(near(g[2], g[3]) for g in got),
          "belt speed (0.4 + 1.0 torque) x (0.9 + 0.1 rhythm), standing under torque 0.3: %s" % got)
    watch(H)
    L_["torque"], L_["rhythm"] = 0.8, 0.5
    c = wv([74, -25, 15])
    e = H.s.entities.drop(I.make("gem_ruby", 1), (c[0] + 0.3, c[1] + 1.0, c[2] + 0.5), owner="hive:h1")
    H.logi.step(0.05)
    v = 1.2 * 0.95
    check(near(e.vel[2], v) and near(e.vel[0], 0.4) and e.rest is False,
          "step: an item on deck 2's belt runs south at %.3f b/s, kept centred (vel %s)"
          % (v, [round(x, 3) for x in e.vel]))
    L_["torque"] = 0.2
    H.logi.step(0.05)
    check(near(e.vel[2], 0.0), "step: torque 0.2 - the belt stands and the item lies still on it")


# ====================================================================== L3 gullets per deck
@guarded
def sec_gullets():
    H, hive = rig()
    watch(H)
    lg = lg_of(hive)
    g2 = wv([74, -25, 31])
    e = H.s.entities.drop(I.make("gem_emerald", 1), (g2[0] + 0.5, g2[1] + 1.0, g2[2] + 0.5), owner="hive:h1")
    H.s.app.sent.clear()
    gm0 = ECO.stock_of(hive, "gems")
    H.logi.step(0.05)
    check(e.id not in H.s.entities.items and lg["gullet"][1]["q"] == [I.make("gem_emerald", 1)]
          and near(ECO.stock_of(hive, "gems"), gm0) and any(m.get("kind") == "hollow_gulp" for m in H.s.app.sent),
          "an item reaching deck 2's gullet is swallowed into deck 2's gullet (fx hollow_gulp), not banked yet")
    g1 = wv([58, -8, 2])
    e = H.s.entities.drop(I.make("gem_ruby", 2), (g1[0] + 0.5, g1[1] + 1.0, g1[2] + 0.5), owner="hive:h1")
    H.logi.step(0.05)
    check(e.id not in H.s.entities.items and near(ECO.stock_of(hive, "gems"), gm0 + 2)
          and L._mix(hive, "gems").get("gem_ruby") == 2 and L._empty(lg["gullet"][0]),
          "deck 1's gullet is in the Vault Hall: two rubies home at once (gems +2, the mix knows them)")
    L.gullet_put(hive, 3, {"n": {"plates": 2.0}, "q": []})
    L.gullet_put(hive, 3, {"n": {"plates": float("nan"), "salt": -1}, "q": [{"k": 5}, "x"]})
    check(lg["gullet"][2]["n"] == {"plates": 2.0} and lg["gullet"][2]["q"] == [],
          "gullet_put: goods into deck 3's gullet; junk goods are nothing")


# ====================================================================== L4 goods capsules by pneuma
@guarded
def sec_capsules():
    H, hive = rig()
    lg = lg_of(hive)
    eco = hive["eco"]
    eco["line"]["pneuma"] = 0.6
    L.gullet_put(hive, 2, {"n": {"plates": 3.0}, "q": []})
    r = H.logi.beat(hive, H.now() - 50.0)
    check(r["launched"] == 1 and not L.made_here(hive, "pneuma") and eco["line"]["pneuma"] == 0.6,
          "no Lung built: the goods post rides on pneuma's founding value without wearing it down")
    H.logi.beat(hive, H.now() - 40.0)
    HS.standin_kind("sx_lung", slots=4, deck=(1,), makes={"pneuma": 0.042}, draw=0.004)
    try:
        HS.device(H, hive, "sx_lung", deck=1)
        p0 = ECO.stock_of(hive, "plates")
        L.gullet_put(hive, 2, {"n": {"plates": 8.0}, "q": [I.make("rope", 4), I.make("gem_ruby", 2)]})
        now = H.now()
        r = H.logi.beat(hive, now)
        pipe = L.pipeline(hive)
        check(r["launched"] == 1 and r["crates"] == 3 and L.made_here(hive, "pneuma")
              and near(eco["line"]["pneuma"], 0.6 - 3 * 0.004)
              and len(lg["fly"]) == 1 and lg["fly"][0]["eta"] == round(now + 8.0, 3) and lg["fly"][0]["crates"] == 3
              and L._empty(lg["gullet"][1]) and round(L._units(lg["fly"][0]["goods"]), 3) == 14.0
              and near(ECO.stock_of(hive, "plates"), p0) and near(pipe.get("plates", 0.0), 8.0)
              and pipe.get("gems") == 2.0,
              "a Lung built, pneuma 0.6: 14 units leave deck 2's gullet in one goods capsule of 3 crates (6, 6, 2), "
              "0.004 pneuma a crate, riding 8 s; nothing banked yet, all in the pipeline (%s)" % pipe)
    finally:
        for d in [k for k, dv in hive["devices"].items() if dv["kind"] == "sx_lung"]:
            del hive["devices"][d]
        HS.forget_kind("sx_lung")
    rp0 = sum(int(s.get("n", 1)) for s in hive.get("vault_q") or () if s["k"] == "rope")
    r = H.logi.beat(hive, now + 7.0)
    mid = (r["arrived"], ECO.stock_of(hive, "plates"))
    r = H.logi.beat(hive, now + 8.0)
    check(mid == (0, p0) and r["arrived"] == 1 and near(ECO.stock_of(hive, "plates"), p0 + 8.0)
          and sum(int(s.get("n", 1)) for s in hive["vault_q"] if s["k"] == "rope") == rp0 + 4
          and L._mix(hive, "gems").get("gem_ruby") == 2 and lg["fly"] == [],
          "after their ride the crates are home: plates +8 into the stock, the rope into the hoard, the rubies into "
          "the gems' mix")
    eco["line"]["pneuma"] = 0.25
    L.gullet_put(hive, 3, {"n": {"plates": 20.0}, "q": []})
    t = now + 100.0
    H.logi.beat(hive, t)
    H.logi.beat(hive, t + 10 * GH)
    check(near(lg["gullet"][2]["n"].get("plates", 0.0), 20.0) and lg["fly"] == [],
          "pneuma 0.25: the crates wait at deck 3's gullet (no Drone: nobody carries them; 10 gh)")
    H.s.npcs.index["d1"] = {"id": "d1", "alive": True, "hcaste": "drone"}
    H.s.npcs.index["d2"] = {"id": "d2", "alive": True, "hcaste": "drone"}
    hive["units"] = ["d1", "d2"]
    t2 = t + 10 * GH + 1
    H.logi.beat(hive, t2)
    pl1 = ECO.stock_of(hive, "plates")
    H.logi.beat(hive, t2 + 2.9 * GH)
    a1 = ECO.stock_of(hive, "plates") - pl1
    H.logi.beat(hive, t2 + 3.0 * GH)
    a2 = ECO.stock_of(hive, "plates") - pl1
    check(near(a1, 6.0) and near(a2, 12.0) and near(lg["gullet"][2]["n"].get("plates", 0.0), 8.0),
          "out of sight two Drones carry deck 3's crates by the stairs, a crate (6) a trip, 3 gh a round trip "
          "each: 2.9 gh -> %.0f, 3.0 gh -> %.0f units home" % (a1, a2))
    watch(H)
    H.logi.beat(hive, t2 + 3.0 * GH + 1)
    H.logi.beat(hive, t2 + 9.0 * GH)
    check(near(lg["gullet"][2]["n"].get("plates", 0.0), 8.0),
          "the player watching: no unseen hauling (the Drones' haul is their chore, seen)")
    crate = L.haul(hive, 3)
    check(crate == {"n": {"plates": 6.0}, "q": []} and near(lg["gullet"][2]["n"].get("plates", 0.0), 2.0),
          "haul(): a Drone's crate of 6 from deck 3's gullet")
    pl2 = ECO.stock_of(hive, "plates")
    L.arrive(hive, crate, "haul")
    check(near(ECO.stock_of(hive, "plates"), pl2 + 6.0) and L.haul(hive, 2) is None,
          "arrive(): put down at the Vault Hall, the crate is home; an empty gullet gives no crate")
    eco["line"]["pneuma"] = 0.7
    H.s.app.sent.clear()
    L.gullet_put(hive, 2, {"n": {"plates": 3.0}, "q": []})
    H.logi.beat(hive, t2 + 9.0 * GH + 1)
    fx = [m for m in H.s.app.sent if m.get("kind") == "hollow_capsule"]
    f2 = [m for m in fx if m.get("from") == "h1:throatway:3"]
    f3 = [m for m in fx if m.get("from") == "h1:throatway:4"]
    check(len(f2) == 1 and f2[0]["to"] == "h1:throatway:2" and f2[0]["cargo"] == "goods" and f2[0]["dur"] == 8.0
          and f2[0]["nid"] is None and len(f3) == 1 and f3[0]["dur"] == 13.0 and len(fx) == 2,
          "a goods capsule's launch is seen near the Spine: fx hollow_capsule from each deck's station to the Fold's "
          "for the rest of its ride (deck 2: 8 s; deck 3's crates waited for pneuma, so theirs left as the beat began: "
          "13 of its 14 s still to ride) %s" % (fx,))


# ====================================================================== L5 the Vault Hall mirror
@guarded
def sec_mirror():
    H, hive = rig()
    w = H.s.world
    eco = hive["eco"]
    lg = lg_of(hive)
    v = [tuple(c) for c in hive["a"]["vaults"]]
    hive["vault_q"] = [dict(I.make("ring_gold", 1), owner="w7", **{"from": "strip"}), I.make("rope", 3)]
    hall(H, hive)
    H.s.tick_n = 10000
    H.logi.step(0.05)                                      # (the 5-second pass: near the Vault Hall, the mirror)
    t0, t1, t3, t4 = (tile_of(H, v[i]) for i in (0, 1, 3, 4))
    gems = int(ECO.stock_of(hive, "gems"))
    check(inv_count(t0, "gem_quartz") == gems and inv_count(t0, "gem_quartz", geode=1) == int(ECO.stock_of(hive, "geodes"))
          and inv_count(t1, "chitin_plate") == int(ECO.stock_of(hive, "plates"))
          and inv_count(t1, "neural_silk") == int(ECO.stock_of(hive, "silk"))
          and inv_count(t1, "lumen_cell") == int(ECO.lumen_total(hive) - ECO.care_reserve(hive))
          and inv_count(t3, "salt") == int(ECO.stock_of(hive, "salt"))
          and [s for s in t4["inv"] if s] == hive["vault_q"],
          "the mirror: chest 0 the gems and geodes, 1 the parts and the cells above the care reserve, 3 the salt, "
          "4 the hoard (oldest first, identity kept)")
    check(all(L._mir_of(tile_of(H, c)) == L._sigs(tile_of(H, c)["inv"]) for c in v),
          "every chest's tile['mir'] is what was written there")
    nw = len(w.writes)
    H.logi.mirror(hive)
    check(len(w.writes) == nw, "a second pass with nothing changed writes nothing")
    # the player takes two plates
    plates0 = ECO.stock_of(hive, "plates")
    slot = next(i for i, s in enumerate(t1["inv"]) if s and s["k"] == "chitin_plate")
    t1["inv"][slot]["n"] -= 2
    eco["stock"]["plates"] = round(plates0 + 5.0, 6)        # (meanwhile the stock grew: the chest must not be written)
    al0 = hive.get("alarm", 0.0)
    with Alarms() as al:
        nw = len(w.writes)
        H.s.tick_n += 100
        H.logi.step(0.05)
        t1b = tile_of(H, v[1])
        tg = ECO.tagged(hive, "stock:plates", H.now())
        check(inv_count(t1b, "chitin_plate") == int(plates0) - 2 and near(ECO.stock_of(hive, "plates"), plates0 + 3.0)
              and near(eco["stats"]["looted"].get("plates", 0), 2.0) and tg is not None and tg.get("by") == "p"
              and near(hive["alarm"], al0 + 0.03) and len(al.calls) == 1 and al.calls[0][0] == "loot"
              and al.calls[0][1] == "p" and al.calls[0][2] == (v[1][0] + 0.5, v[1][1] + 0.5, v[1][2] + 0.5)
              and L._mir_of(t1b) == L._sigs(t1b["inv"]),
              "two plates taken: the changed chest is not written; reconciled - plates -2, looted 2, the stock "
              "tagged by the player, raise_alarm('loot', +0.03, by=player, pos=chest) once")
        H.s.tick_n += 100
        H.logi.step(0.05)
        check(inv_count(tile_of(H, v[1]), "chitin_plate") == int(plates0 + 3.0),
              "at the next pass the chest shows the stock again (%d plates)" % int(plates0 + 3.0))
        t1c = tile_of(H, v[1])
        slot = next(i for i, s in enumerate(t1c["inv"]) if s and s["k"] == "chitin_plate")
        t1c["inv"][slot]["n"] -= 1
        H.s.tick_n += 100                                  # (5 real s later: inside the 30)
        H.logi.step(0.05)
        n_in = len(al.calls)
        t1d = tile_of(H, v[1])
        H.logi.mirror(hive)
        t1d = tile_of(H, v[1])
        slot = next(i for i, s in enumerate(t1d["inv"]) if s and s["k"] == "chitin_plate")
        t1d["inv"][slot]["n"] -= 1
        H.s.tick_n += 600                                  # (30 real s on)
        H.logi.step(0.05)
        check(n_in == 1 and len(al.calls) == 2 and near(eco["stats"]["looted"]["plates"], 4.0),
              "a take 5 s after the alarm raises none; one 30 real s later does (alarms %d, %d)" % (n_in, len(al.calls)))
        # creative mode: the goods still go, nothing is raised
        H.logi.mirror(hive)
        H.s.player.gamemode = "creative"
        t1e = tile_of(H, v[1])
        slot = next(i for i, s in enumerate(t1e["inv"]) if s and s["k"] == "chitin_plate")
        st0, al1, calls1, ev1 = ECO.stock_of(hive, "plates"), hive["alarm"], len(al.calls), len(H.events)
        t1e["inv"][slot]["n"] -= 3
        H.s.tick_n += 1000
        H.logi.step(0.05)
        check(near(ECO.stock_of(hive, "plates"), st0 - 3) and hive["alarm"] == al1 and len(al.calls) == calls1
              and len(H.events) == ev1,
              "creative mode: three plates taken are debited, but nothing is raised (no level, no mind, no log)")
        H.s.player.gamemode = "survival"
    # what the player puts in becomes the hive's
    H.logi.mirror(hive)
    t3 = tile_of(H, v[3])
    free = [i for i, s in enumerate(t3["inv"]) if s is None]
    t3["inv"][free[0]] = I.make("bread", 2)
    t3["inv"][free[1]] = dict(I.make("necklace", 1))
    t3["inv"][free[2]] = I.make("chitin_plate", 1)
    f0, pl0 = ECO.stock_of(hive, "food"), ECO.stock_of(hive, "plates")
    q0 = len(hive["vault_q"])
    with Alarms() as al:
        H.logi.mirror(hive)
    shown_neck = sum(inv_count(tile_of(H, c), "necklace") for c in v[4:])
    check(near(ECO.stock_of(hive, "food"), f0 + 2) and near(ECO.stock_of(hive, "plates"), pl0 + 1)
          and len(hive["vault_q"]) == q0 + 1 and hive["vault_q"][-1]["k"] == "necklace" and al.calls == []
          and shown_neck == 1,
          "put in by the player: bread into the gut's queue (food +2), a plate into its stock, a necklace into the "
          "hoard - no alarm; read before any chest is written, the necklace shows in a hoard chest that same pass")
    # a hoard item leaving by another hand: the chests are mirrored at once (no 5-second wait)
    shown_q = sum(inv_count(tile_of(H, c), "rope") for c in v[4:])
    out = []
    took = L.take(hive, "rope", 3, "bind", out)
    tick = H.s.tick_n
    H.logi.step(0.05)
    check(took == 3 and shown_q == 3 and H.s.tick_n == tick and sum(inv_count(tile_of(H, c), "rope") for c in v[4:]) == 0,
          "three ropes taken from the hoard by another hand: at the next tick the hoard chest no longer shows them")
    H.logi.mirror(hive)
    check(inv_count(tile_of(H, v[3]), "bread") == 0, "... and at the next pass chest 3 shows only its own stocks again")
    # the reserve gate (audit D3; CONTROLS 3.8)
    HS.fill(H, hive, 6, kinds=("berth", "cradle"))
    res = ECO.care_reserve(hive)
    HS_lumen = math.floor(res) + 3
    hive["lumen"], eco["power"]["lumen_f"] = HS_lumen, 0.7
    H.logi.mirror(hive)
    shown = inv_count(tile_of(H, v[1]), "lumen_cell")
    want = int(math.floor(ECO.lumen_total(hive) - res + 1e-9))
    check(res > 0 and shown == want and shown <= ECO.lumen_total(hive) - res,
          "the care reserve %.2f cells (6 women in care): chest 1 shows only the %d cells above it" % (res, shown))
    t1 = tile_of(H, v[1])
    slot = next(i for i, s in enumerate(t1["inv"]) if s and s["k"] == "lumen_cell")
    t1["inv"][slot] = None
    with Alarms():
        H.logi.mirror(hive)
    check(ECO.lumen_total(hive) >= res - 1e-9 and "lumen" not in eco["debt"]
          and ECO.tagged(hive, "deck:1", H.now()) is not None and ECO.tagged(hive, "line:power", H.now()) is not None,
          "every shown cell taken: the battery never goes under the care reserve (%.2f >= %.2f), no debt; the loot "
          "tags every deck and line:power" % (ECO.lumen_total(hive), res))
    eco["debt"]["salt"] = 0.5
    H.logi.mirror(hive)
    H.logi.mirror(hive)
    s_shown = inv_count(tile_of(H, v[3]), "salt")
    del eco["debt"]["salt"]
    eco["stock"]["haem"] = 9.0
    H.logi.mirror(hive)
    H.logi.mirror(hive)
    check(s_shown == 0 and inv_count(tile_of(H, v[3]), "salt") == int(ECO.stock_of(hive, "salt")
                                                                     - ECO.reserve_of(hive, "salt") + 1e-9),
          "salt: nothing shown while a care debt on it stands, then only what lies above its reserve")
    hf = I.get("haem_flask")
    check(hf is None or inv_count(tile_of(H, v[2]), "haem_flask") == int(9.0 - ECO.reserve_of(hive, "haem")),
          "haem flasks (once the item exists): only above the haem reserve")
    # the chest the player has open is never written
    t1 = tile_of(H, v[1])
    H.s.player.open = {"kind": "container", "pos": list(v[1])}
    eco["stock"]["plates"] = ECO.stock_of(hive, "plates") + 4
    nw = len(w.writes)
    H.logi.mirror(hive)
    wrote = [c for c in w.writes[nw:] if c == v[1]]
    H.s.player.open = None
    H.logi.mirror(hive)
    check(wrote == [] and v[1] in w.writes[nw:], "the chest the player has open is not written; closed, it is")
    # a vault broken open spills what it showed: taken
    shown1 = L._sigs(tile_of(H, v[1])["inv"])
    plates_shown = sum(n for s, n in shown1.items() if json.loads(s)["k"] == "chitin_plate")
    pb = ECO.stock_of(hive, "plates")
    w.blocks[v[1]] = 0
    w.tiles.pop(v[1], None)
    H.logi.mirror(hive)
    check(plates_shown > 0 and near(ECO.stock_of(hive, "plates"), pb - plates_shown) and lg["shown"][1] == {},
          "a vault broken open: the %d plates it showed are taken (its spill is the player's)" % plates_shown)
    # old contents (a chest filled before its ledger: no record) migrate into the hive's goods
    w.blocks[v[1]] = VAULT
    w.tiles[v[1]] = {"type": "chest", "inv": [I.make("gem_sapphire", 3), I.make("hammer", 1)] + [None] * 25,
                     "owner": None, "plot": "hive:h1"}
    g0, q0 = ECO.stock_of(hive, "gems"), len(hive["vault_q"])
    with Alarms() as al:
        H.logi.mirror(hive)
    check(near(ECO.stock_of(hive, "gems"), g0 + 3) and len(hive["vault_q"]) == q0 + 1 and al.calls == []
          and L._mix(hive, "gems").get("gem_sapphire") == 3,
          "a chest with old contents and no record: its stones join the gems (mix kept), the hammer the hoard; no alarm")
    H.logi.mirror(hive)
    g1 = ECO.stock_of(hive, "gems")
    got = take_all(tile_of(H, v[0]), "gem_sapphire")
    with Alarms():
        H.logi.mirror(hive)
    check(got == 3 and near(ECO.stock_of(hive, "gems"), g1 - 3) and L._mix(hive, "gems").get("gem_sapphire") is None,
          "the three sapphires chest 0 shows, taken: the gems -3 and the sapphires gone from the mix by their key")
    # nothing is written far from the Vault Hall; the first pass after the player left reconciles once
    H.logi.mirror(hive)
    t0 = tile_of(H, v[0])
    slot = next(i for i, s in enumerate(t0["inv"]) if s)
    k0 = t0["inv"][slot]["k"]
    t0["inv"][slot]["n"] -= 1
    H.s.player.pos = list(FAR)
    H.logi._mir_near[hive["id"]] = True
    g1 = ECO.stock_of(hive, "gems") + ECO.stock_of(hive, "geodes")
    nw = len(w.writes)
    H.s.tick_n += 200
    H.logi.step(0.05)
    after = ECO.stock_of(hive, "gems") + ECO.stock_of(hive, "geodes")
    H.s.tick_n += 200
    H.logi.step(0.05)
    check(near(after, g1 - 1) and all(c == v[0] for c in w.writes[nw:]) and len(w.writes) - nw <= 1,
          "the player gone: one last reconcile (a %s taken just before: debited), no stock chest written, then "
          "nothing" % k0)


# ====================================================================== L6 the hoard and its router
@guarded
def sec_hoard():
    H, hive = rig()
    hive["vault_q"] = []
    items = [dict(I.make("rope", 1), owner="o%d" % i) for i in range(410)]
    L.hoard_add(hive, items, "haul")
    q = hive["vault_q"]
    check(len(q) == 400 and q[0]["owner"] == "o10" and q[-1]["owner"] == "o409",
          "the hoard keeps 400 stacks: the 10 oldest lost, the rest oldest first by identity")
    hive["vault_q"] = []
    L.hoard_add(hive, [I.make("bread", 3)], "strip", owner="a", frm="strip")
    L.hoard_add(hive, [I.make("bread", 2)], "strip", owner="b", frm="strip")
    L.hoard_add(hive, [I.make("bread", 63)], "strip", owner="a", frm="strip")
    q = hive["vault_q"]
    check([(s["owner"], s["n"]) for s in q] == [("a", 64), ("b", 2), ("a", 2)] and all(s["from"] == "strip" for s in q),
          "identity kept: a's bread and b's never stack; a's joins a's up to a stack (64)")
    out = []
    n = L.take(hive, "hoard", 65, "use", out)
    check(n == 65 and [(s["owner"], s["n"]) for s in out] == [("a", 64), ("b", 1)]
          and [(s["owner"], s["n"]) for s in hive["vault_q"]] == [("b", 1), ("a", 2)],
          "take(hoard): the oldest first, by identity")
    hive["vault_q"] = []
    hive["money"] = 0.0
    eco = hive["eco"]
    stock0 = {k: ECO.stock_of(hive, k) for k in ("food", "tools", "medicine", "plates", "gems")}
    L.hoard_add(hive, [I.make("bread", 2), I.make("wood_pickaxe", 1), I.make("bandage", 1), I.make("healing_salve", 1),
                       I.make("arsenic", 1), I.make("coin_purse", 1, coins=7.5), I.make("ring_gold", 1),
                       I.make("chitin_plate", 2), I.make("gem_ruby", 1), I.make("book", 1)], "raid", owner="t9",
                frm="raid")
    rt = L.hoard_route(hive, 100, by="lexicon")
    lg = lg_of(hive)
    left = [s["k"] for s in hive["vault_q"]]
    gained = {k: round(ECO.stock_of(hive, k) - stock0[k], 6) for k in stock0}
    check(gained == {"food": 2.0, "tools": 1.0, "medicine": 2.0, "plates": 2.0, "gems": 0.0}
          and near(hive["money"], 7.5) and left == ["arsenic", "ring_gold", "gem_ruby", "book"] and lg["sorted"] == 4
          and L._mix(hive, "gems").get("gem_ruby") is None,
          "the router: bread to food, the pickaxe to tools, the bandage and the salve to medicine, the purse's 7.5 coins "
          "to the purse, the plates to their stock; the poison, the ring and the ruby (a person's valuables: bait, by "
          "their identity) and the book stay, sorted (%s, %s)" % (gained, left))
    check(len(rt) == 6 and all(r.get("owner") == "t9" and r.get("from") == "raid" for r in rt)
          and eco["stats"]["routed"][-1]["k"] == rt[-1]["k"],
          "every routed thing is remembered by identity (owner t9, from raid) in eco['stats']['routed']")
    out = []
    check(L.stock_items(hive, "bait") == 2 and L.take(hive, "bait", 1, "lure", out) == 1 and out[0]["k"] == "ring_gold"
          and out[0]["owner"] == "t9" and L.stock_items(hive, "bait") == 1 and lg["sorted"] == 3,
          "the bait: the sorted ring leaves the hoard for a lure with its identity (the ruby still waits as bait)")
    gem_t = {"k": "gem_ruby", "n": 1, "owner": "w3", "from": "strip"}
    check(L.klass(gem_t) == "bait" and L.product(gem_t) is None and L.klass(I.make("gem_ruby", 1)) == "product"
          and L.klass(dict(I.make("ring_gold", 1), owner="w3")) == "bait",
          "a stone taken from a person (owner or from) is a valuable - bait, kept by its identity; an untagged one is "
          "the hive's own product")
    # a stone that carries only a "from" (a raid's haul, nobody's name on it) is a person's too (finding D)
    gem_f = {"k": "gem_topaz", "n": 1, "from": "raid"}
    H2, h2 = rig()
    h2["vault_q"] = [I.make("bread", 1)]
    g0 = ECO.stock_of(h2, "gems")
    L.hoard_add(h2, [I.make("gem_topaz", 2)], "raid", frm="raid")
    rt_f = L.hoard_route(h2, 10)
    check(L.klass(gem_f) == "bait" and L.product(gem_f) is None and [r["k"] for r in rt_f] == ["bread"]
          and near(ECO.stock_of(h2, "gems"), g0) and L._mix(h2, "gems").get("gem_topaz") is None
          and h2["vault_q"] == [dict(I.make("gem_topaz", 2), **{"from": "raid"})] and L.stock_items(h2, "bait") == 2
          and lg_of(h2)["sorted"] == 1,
          "a stone with only a 'from' (no owner) is bait too: the router banks the bread and keeps the two topazes "
          "by their identity, sorted, the gems stock untouched")
    L.hoard_add(hive, [I.make("bread", 5), I.make("bandage", 4)], "raid")
    rt = L.hoard_route(hive, 3)
    check(sum(r["n"] for r in rt) == 3
          and [(s["k"], s["n"]) for s in hive["vault_q"][3:]] == [("bread", 2), ("bandage", 4)],
          "the router's budget: 3 items a call, the rest of the stack left unsorted")
    hive["vault_q"] = [I.make("ring_gold", 1), I.make("bread", 2)]
    lg["sorted"] = 0
    r1 = L.hoard_route(hive, 1)
    r2 = L.hoard_route(hive, 1)
    check(r1 == [] and lg["sorted"] >= 1 and [r["k"] for r in r2] == ["bread"] and r2[0]["n"] == 1,
          "the router's budget is spent on the stacks it keeps too: a ring looked at uses the call, the bread waits")
    I.ITEMS["sx_tonic"] = {"key": "sx_tonic", "name": "Tonic", "cat": "potion", "stack": 16, "value": 5, "weight": 0.2,
                           "tags": ["potion"], "potion": {"effects": [["heal", 5, 0], ["poison", 0.5, 0]]}}
    try:
        check(L.klass(I.make("sx_tonic", 1)) is None and L.klass(I.make("healing_salve", 1)) == "medicine",
              "a potion that heals but poisons too is no medicine (it stays, sorted); the salve is")
    finally:
        I.ITEMS.pop("sx_tonic", None)
    st = eco.setdefault("stats", {})
    st["routed"] = [{"k": "x"}] * 70
    L.hoard_add(hive, [I.make("bread", 1)], "raid")
    L.hoard_route(hive, 50)
    check(len(st["routed"]) == L.ROUTED_MAX, "the routed identities are bounded (%d)" % len(st["routed"]))
    # the Drones' sort out of sight; none while a Lexicon Well answers
    hive["vault_q"] = []
    L.hoard_add(hive, [I.make("bread", 1, owner="z%d" % i) for i in range(12)], "raid")
    H.s.npcs.index["d1"] = {"id": "d1", "alive": True, "hcaste": "drone"}
    hive["units"] = ["d1"]
    t = H.now()
    H.logi.beat(hive, t)
    H.logi.beat(hive, t + 2 * GH)
    after_drones = len(hive["vault_q"])
    lex = {"id": "h1:lexicon:1", "kind": "lexicon", "a": [56, 46, 10], "deck": 1, "occ": ["w1"], "slots": 1, "st": {},
           "on": True}
    hive["devices"][lex["id"]] = lex
    H.logi.beat(hive, t + 4 * GH)
    check(after_drones == 6 and len(hive["vault_q"]) == 6,
          "out of sight the Drones sort 3 a game hour (12 -> %d in 2 gh); a Lexicon Well answering, they leave it to "
          "her (still %d)" % (after_drones, len(hive["vault_q"])))
    del hive["devices"][lex["id"]]
    watch(H)
    H.logi.beat(hive, t + 6 * GH)
    check(len(hive["vault_q"]) == 6, "the player watching: no unseen sort (the Drones' chore)")


# ====================================================================== L7 the vault-read API
@guarded
def sec_api():
    H, hive = rig()
    eco = hive["eco"]
    hive["vault_q"] = []
    eco["stock"]["ichor"] = 260.0
    L.hoard_add(hive, [I.make("bread", 4), I.make("gem_ruby", 2), I.make("chitin_plate", 3)], "raid")
    check(L.stock_items(hive, "plates") == int(ECO.stock_of(hive, "plates")) and L.stock_items(hive, "ichor") == 5
          and L.stock_items(hive, "food") == int(ECO.stock_of(hive, "food")) + 4
          and L.stock_items(hive, "hoard") == 9
          and L.stock_items(hive, "chitin_plate") == 3 + int(ECO.stock_of(hive, "plates"))
          and L.stock_items(hive, "gem_ruby") == 2 + L._mix(hive, "gems").get("gem_ruby", 0),
          "stock_items: a stock's whole units (ichor in 50 ml vials), food with the hoard's unsorted bread, the hoard, "
          "an item key with its stock")
    HS.fill(H, hive, 6, kinds=("berth", "cradle"))
    res = ECO.care_reserve(hive)
    hive["lumen"], eco["power"]["lumen_f"] = int(math.floor(res)) + 2, 0.5
    got = L.take(hive, "lumen", 10, "crown")
    check(got == 2 and ECO.lumen_total(hive) >= res - 1e-9,
          "take(lumen): only the whole cells above the care reserve (%d of 10; the battery %.2f >= %.2f)"
          % (got, ECO.lumen_total(hive), res))
    eco["debt"]["salt"] = 0.2
    s0 = ECO.stock_of(hive, "salt")
    got = L.take(hive, "salt", 2, "brine")
    del eco["debt"]["salt"]
    check(got == 0 and near(ECO.stock_of(hive, "salt"), s0), "take(salt): nothing while a care debt on salt stands")
    lg = lg_of(hive)
    lg["gems_q"] = {"gem_ruby": 2, "gem_topaz": 5}
    eco["stock"]["gems"] = 9.0
    got = L.take(hive, "gems", 3, "core")
    mix = L._mix(hive, "gems")
    check(got == 3 and near(ECO.stock_of(hive, "gems"), 6.0) and mix == {"gem_ruby": 2, "gem_topaz": 4},
          "take(gems): the commonest stones go first (the founding quartz, then a topaz): %s" % mix)
    out = []
    got = L.take(hive, "gem_ruby", 3, "lure", out)
    check(got == 3 and [s["k"] for s in out] == ["gem_ruby"] and out[0]["n"] == 2
          and L._mix(hive, "gems").get("gem_ruby") == 1 and near(ECO.stock_of(hive, "gems"), 5.0),
          "take(an item key): the hoard's rubies first (with their identity), then the stock's")
    out = []
    got = L.take(hive, "food", int(ECO.stock_of(hive, "food")) + 2, "gut", out)
    check(got == int(ECO.stock_of(hive, "food") + got - 2) + 2 and out and out[0]["k"] == "bread",
          "take(food): the stock first, then the hoard's unsorted food by identity")


# ====================================================================== L8 a v2 hive's store and line, the pipeline
@guarded
def sec_v2_paths():
    H, hive = rig()
    eco = hive["eco"]
    lg = lg_of(hive)
    hive["vault_q"] = []
    p0, g0, l0 = ECO.stock_of(hive, "plates"), ECO.stock_of(hive, "gems"), ECO.lumen_total(hive)
    got = [I.make("chitin_plate", 2), I.make("gem_topaz", 1), I.make("lumen_cell", 1), dict(I.make("bread", 2), owner="x")]
    H.logi.store(hive, got)
    check(near(ECO.stock_of(hive, "plates"), p0) and near(ECO.stock_of(hive, "gems"), g0)
          and near(ECO.lumen_total(hive), l0) and hive["vault_q"] == got,
          "a v2 hive's store (strips, hauls, a v1 kind's delivery): everything into the hoard, nothing banked "
          "(2.8: v1 store() becomes hoard_add)")
    H.logi.flush(hive)
    check(hive["vault_q"] == got, "flush leaves a v2 hive's hoard where it is (the chests mirror it)")
    rt = L.hoard_route(hive, 10)
    check(near(ECO.stock_of(hive, "plates"), p0 + 2) and near(ECO.stock_of(hive, "gems"), g0 + 1)
          and near(ECO.lumen_total(hive), l0 + 1) and L._mix(hive, "gems").get("gem_topaz") == 1
          and hive["vault_q"] == [] and [r["to"] for r in rt] == ["plates", "gems", "lumen", "food"],
          "as the router sorts, the hive's own products go to their stocks (the plates, the topaz into the mix, the "
          "cell into the battery) and the bread to the gut")
    frame_at = wv([75, -25, 14])
    watch(H)
    ok = H.logi.drop_on_line(hive, I.make("gem_amethyst", 1), near=frame_at)
    es = [e for e in H.s.entities.items.values() if e.item["k"] == "gem_amethyst"]
    check(ok is True and len(es) == 1 and es[0].owner == "h1" or (ok is True and len(es) == 1
                                                                   and es[0].owner == "hive:h1"),
          "a frame's gem, the player watching: onto deck 2's belt beside it")
    H.s.player.pos = list(FAR)
    ok = H.logi.drop_on_line(hive, I.make("gem_ruby", 1), near=frame_at)
    check(ok is False and lg["gullet"][1]["q"] == [I.make("gem_ruby", 1)],
          "out of sight, the belts running: the belt carries it to deck 2's gullet")
    eco["line"]["torque"] = 0.1
    H.logi.drop_on_line(hive, I.make("gem_diamond", 1), near=frame_at)
    t0 = H.now()
    check(lg["line"][1]["q"] == [I.make("gem_diamond", 1)] and lg["line_t"][1] == round(t0, 3),
          "torque 0.1: it waits on deck 2's standing belt")
    H.logi.beat(hive, t0 + 1.5 * GH)
    mid = list(lg["line"][1]["q"])
    eco["line"]["torque"] = 0.6
    H.logi.beat(hive, t0 + 1.6 * GH)
    check(mid == [I.make("gem_diamond", 1)] and lg["line"][1]["q"] == [] and lg["line_t"][1] is None
          and I.make("gem_diamond", 1) in [it for c in lg["fly"] for it in c["goods"]["q"]] + lg["gullet"][1]["q"],
          "torque back: the waiting gem rides on to the gullet and up")
    eco["line"]["torque"] = 0.1
    H.logi.drop_on_line(hive, I.make("gem_quartz", 1), near=frame_at)
    t1 = H.now()
    H.logi.beat(hive, t1 + 1.9 * GH)
    a = list(lg["line"][1]["q"])
    H.logi.beat(hive, t1 + 2.05 * GH)
    check(a == [I.make("gem_quartz", 1)] and lg["line"][1]["q"] == [],
          "the belts standing, out of sight: after TRAY_H (2 gh) the Drones have carried it to the gullet")
    # the pipeline: in transit, never drawable
    eco["line"]["torque"] = 0.6
    eco["line"]["pneuma"] = 0.6
    loom = next(d for d in hive["devices"].values() if d["kind"] == "loom")
    loom["tray"] = {"plates": 2.5}
    lg["line"][2] = {"n": {"silk": 3.0}, "q": []}
    lg["gullet"][2] = {"n": {"plates": 4.0}, "q": [I.make("chitin_plate", 1)]}
    lg["fly"] = [{"id": 99, "d": 3, "eta": t1 + 1000.0, "goods": {"n": {"plates": 1.0}, "q": [I.make("gem_ruby", 2)]}}]
    pipe = L.pipeline(hive)
    pl = ECO.stock_of(hive, "plates")
    got = ECO.draw(hive, "plates", pl + 5.0)
    check(near(pipe.get("plates", 0), 2.5 + 4 + 1 + 1) and near(pipe.get("silk", 0), 3.0) and near(pipe.get("gems", 0), 2.0)
          and near(got, pl),
          "pipeline: trays, standing belts, gullets and capsules in transit (%s); a draw gets only what is home" % pipe)
    # the hive's items left on its belts out of sight are delivered
    lg["gullet"][1] = L._bundle()
    c = wv([74, -25, 20])
    mine = H.s.entities.drop(I.make("gem_topaz", 1), (c[0] + 0.5, c[1] + 1.0, c[2] + 0.5), owner="hive:h1")
    theirs = H.s.entities.drop(I.make("apple", 1), (c[0] + 0.5, c[1] + 1.0, c[2] + 1.5), owner="p")
    H.s.player.pos = list(FAR)
    H.logi.beat(hive, t1 + 1001.0)
    check(mine.id not in H.s.entities.items and theirs.id in H.s.entities.items
          and I.make("gem_topaz", 1) in lg["gullet"][1]["q"] + [it for cc in lg["fly"] for it in cc["goods"]["q"]],
          "out of sight the hive's own item on its belt is delivered to the gullet (another's is left where it lies)")


def ride(H, e, dt=0.05, limit=4000):
    """Ticks of the logistics step with a plain mover (pos += vel dt; the item come to rest on the belt's top, as the
    game's falling item does) until the entity is swallowed: how many."""
    e.pos[1] = math.floor(e.pos[1] - 0.05) + 0.001
    for i in range(limit):
        H.s.tick_n += 1
        H.s.clock.t += dt
        H.logi.step(dt)
        if e.id not in H.s.entities.items:
            return i + 1
        e.pos[0] += e.vel[0] * dt
        e.pos[2] += e.vel[2] * dt
    return None


@guarded
def sec_journey():
    """A frame's gem from the gland to the Vault Hall's chest, the player watching all the way: on the belt beside
    the frame, carried at the line shaft's speed into deck 2's gullet, up the Spine in a goods capsule, home, shown."""
    H, hive = rig()
    eco = hive["eco"]
    lg = lg_of(hive)
    eco["line"]["rhythm"] = 1.0
    watch(H, at=(60.5, 40.0, 20.5))
    frame_at = wv([75, -25, 14])
    g0 = ECO.stock_of(hive, "gems")
    times, seen = {}, []
    for tq in (1.0, 0.4):
        eco["line"]["torque"] = tq
        H.logi.drop_on_line(hive, I.make("gem_sapphire", 1), near=frame_at)
        e = next(x for x in H.s.entities.items.values() if x.item["k"] == "gem_sapphire")
        times[tq] = ride(H, e)
        seen.append((ECO.stock_of(hive, "gems") - g0, len(lg["fly"]) + len(lg["gullet"][1]["q"])))
    ratio = times[0.4] / float(times[1.0]) if times[1.0] else 0.0
    check(times[1.0] and times[0.4] and abs(ratio - 1.4 / 0.8) < 0.08,
          "the gem rides deck 2's belt from the frame into its gullet at the line shaft's speed: %d ticks at torque "
          "1.0, %d at 0.4 (x%.2f; the speeds' ratio 1.75)" % (times[1.0] or -1, times[0.4] or -1, ratio))
    # the logistics step's own beats (a clock second apart while watched) send it up the Spine: at the moment it is
    # swallowed it is in the gullet or a capsule, not yet home
    t = H.now()
    for k in range(25):
        H.s.tick_n += 20
        H.s.clock.t = t + k + 1.0
        H.logi.step(0.05)
    check(seen[0] == (0.0, 1) and near(ECO.stock_of(hive, "gems"), g0 + 2) and lg["fly"] == []
          and L._mix(hive, "gems").get("gem_sapphire") == 2,
          "swallowed, each gem was still on its way (gems +0, one crate - %s); the step's own beats sent it up the "
          "Spine in a goods capsule, home: gems +2, the sapphires in the mix" % (seen,))
    hall(H, hive)
    H.s.tick_n += 200
    H.logi.step(0.05)
    t0 = tile_of(H, hive["a"]["vaults"][0])
    check(inv_count(t0, "gem_sapphire") == 2, "and the Vault Hall's first chest shows the two sapphires")


class Interact:
    """The game's interact as the mirror sees it: the open container's message sent to a connection (its id recorded);
    one connection that joined the game (app.clients: {"id", "player", ...} as app.connect makes them)."""
    def __init__(self, H):
        self.sent = []
        H.s.interact = self
        H.s.app.clients = [{"id": 1, "player": "p", "joined": 1.0}]

    def _send_container(self, conn):
        self.sent.append(conn["id"])


def take_all(t, key=None):
    """The player takes every stack the chest shows (of `key`): how many items."""
    got = 0
    for i, s in enumerate(t["inv"]):
        if s and (key is None or s["k"] == key):
            got += int(s["n"])
            t["inv"][i] = None
    return got


def tick(H, n=1):
    """n ticks of the logistics step (within one 5-second pass: only the at-once mirror can run)."""
    for _ in range(n):
        H.s.tick_n += 1
        H.logi.step(0.05)


@guarded
def sec_stale():
    """No chest ever offers what the hive no longer holds (the verifier's D3 and conservation findings): a stock a
    chest shows falls -> the mirror at once, the open chest written over and its window sent again; a take is debited
    only above the reserves; a gift is not shown twice; reconcile by identity, router-moved goods, the open chest's
    take, far-away writes."""
    # D3, the one tick a draw can race a take: chest 1 open with a full stack of cells, care draws the battery under
    # its reserve, every cell taken before the next tick - the take is debited only above the reserve
    H, hive = rig()
    eco = hive["eco"]
    v = [tuple(c) for c in hive["a"]["vaults"]]
    HS.fill(H, hive, 6, kinds=("berth", "cradle"))
    res = ECO.care_reserve(hive)
    hive["lumen"], eco["power"]["lumen_f"] = int(math.floor(res)) + 40, 0.0
    hall(H, hive)
    H.logi.mirror(hive)
    t1 = tile_of(H, v[1])
    shown = inv_count(t1, "lumen_cell")
    H.s.player.open = {"kind": "container", "pos": list(v[1])}
    ECO.draw(hive, "lumen", ECO.lumen_total(hive) - (res - 0.5), care=True)
    before = ECO.lumen_total(hive)
    got = take_all(t1, "lumen_cell")
    with Alarms():
        H.logi.mirror(hive)
    after = ECO.lumen_total(hive)
    check(shown == 32 and got == 32 and after >= min(before, res) - 1e-9 and near(after, before)
          and "lumen" not in eco["debt"] and near(eco["stats"].get("looted_short", {}).get("lumen", 0.0), 32.0),
          "D3, a take racing care's draw within a tick: chest 1 open with 32 cells, care draws the battery under its "
          "reserve (%.2f), every cell taken - the battery stays %.2f (only care draws on the reserve), the 32 counted "
          "short" % (res, after))
    # ... and with the ticks between (the game): the open chest is written over at once, its window sent again
    H, hive = rig()
    eco = hive["eco"]
    ia = Interact(H)
    HS.fill(H, hive, 6, kinds=("berth", "cradle"))
    res = ECO.care_reserve(hive)
    hive["lumen"], eco["power"]["lumen_f"] = int(math.floor(res)) + 40, 0.0
    hall(H, hive)
    H.s.tick_n = 10000
    H.logi.step(0.05)
    t1 = tile_of(H, v[1])
    shown = inv_count(t1, "lumen_cell")
    H.s.player.open = {"kind": "container", "pos": list(v[1])}
    ECO.draw(hive, "lumen", ECO.lumen_total(hive) - (res - 0.5), care=True)
    before = ECO.lumen_total(hive)
    tick(H)
    t1b = tile_of(H, v[1])
    got = take_all(t1b, "lumen_cell")
    tick(H)
    check(shown == 32 and t1b is not t1 and got == 0 and ia.sent == [1] and near(ECO.lumen_total(hive), before)
          and not eco["stats"].get("looted_short"),
          "care draws the battery under its reserve while chest 1 is open: at the next tick the open chest shows no "
          "cell and its window is sent again - nothing of the reserve can be taken")
    # conservation (the verifier's P-C): chest 1 open with 10 plates, the hive uses 9 meanwhile, the player takes
    # everything shown - debited exactly what was taken, nothing made from nothing
    H, hive = rig()
    eco = hive["eco"]
    ia = Interact(H)
    eco["stock"]["plates"] = 10.0
    hall(H, hive)
    H.s.tick_n = 10000
    H.logi.step(0.05)
    t1 = tile_of(H, v[1])
    shown = inv_count(t1, "chitin_plate")
    H.s.player.open = {"kind": "container", "pos": list(v[1])}
    ECO.draw(hive, "plates", 9.0)
    tick(H)
    t1b = tile_of(H, v[1])
    got = take_all(t1b, "chitin_plate")
    tick(H)
    check(shown == 10 and got == 1 and near(ECO.stock_of(hive, "plates"), 0.0) and ia.sent == [1]
          and near(eco["stats"]["looted"].get("plates", 0.0), 1.0) and not eco["stats"].get("looted_short"),
          "chest 1 open with 10 plates, the hive uses 9: at the next tick the open chest shows the 1 left (its window "
          "sent again); the player takes it - debited 1, nothing made from nothing")
    # a chest not held open: a stock it shows falls between two 5-second passes -> written at the next tick
    ns = len(ia.sent)
    H.s.player.open = None
    eco["stock"]["plates"] = 30.0
    tick(H, 3)
    still = inv_count(tile_of(H, v[1]), "chitin_plate")
    H.s.tick_n += 100                                     # (the 5-second pass: a risen stock waits for it)
    H.logi.step(0.05)
    nw = len(H.s.world.writes)
    w30 = inv_count(tile_of(H, v[1]), "chitin_plate")
    ECO.draw(hive, "plates", 20.0)
    tick(H)
    check(still == 0 and w30 == 30 and inv_count(tile_of(H, v[1]), "chitin_plate") == 10
          and len(H.s.world.writes) > nw and len(ia.sent) == ns,
          "a stock that rose waits for the 5-second pass (%d, then %d plates shown); one that fell is written at the "
          "next tick: the hive uses 20 of 30, chest 1 shows 10 (no window to send: none is open)" % (still, w30))
    # ... every stock any chest shows, one at a time: the hive uses one item's worth between two passes and its chest
    # offers one fewer at the next tick - the stones and geodes of chest 0, the parts of chest 1, the salt of chest 3
    H, hive = rig()

    def offered(i, res):
        return sum(int(s["n"]) for s in tile_of(H, v[i])["inv"] if s and (L.product(s) or ("",))[0] == res)
    hall(H, hive)
    H.s.tick_n = 10000
    one = {}
    for i, keys in enumerate(L.VAULT_LAYOUT):
        for res in keys:
            key, unit = L.ITEM_OF.get(res, (None, 1.0))
            # (never more than one stack: a design slate lies alone in its slot, and of three the chest would offer one
            # before and after)
            ECO.put(hive, res, unit * min(3, I.stack_size(key) if key in I.ITEMS else 3))
            H.s.tick_n += 100
            H.logi.step(0.05)                             # (the pass: the chest offers what may be taken of it)
            n0 = offered(i, res)
            if n0:                                        # (an item the game does not have yet is not shown)
                ECO.draw(hive, res, unit)
                tick(H)
                one[res] = (i, n0, offered(i, res))
    check({"gems", "geodes", "plates", "silk", "lumen", "salt", "designs"} <= set(one) and one["salt"][0] == 3
          and all(b == a - 1 for i, a, b in one.values()),
          "every stock the chests show, one at a time: the hive uses one item's worth and at the next tick its chest "
          "offers one fewer - %s" % ", ".join("%s %d -> %d (chest %d)" % (r, a, b, i) for r, (i, a, b) in one.items()))
    # a gift is not shown twice (in the chest it was put into and in the hoard's chest it joined)
    H, hive = rig()
    hive["vault_q"] = []
    hall(H, hive)
    H.logi.mirror(hive)
    t3 = tile_of(H, v[3])
    t3["inv"][[i for i, s in enumerate(t3["inv"]) if s is None][0]] = I.make("necklace", 1)
    with Alarms():
        H.logi.mirror(hive)
    where = [inv_count(tile_of(H, c), "necklace") for c in v]
    got = sum(take_all(tile_of(H, c), "necklace") for c in v)
    with Alarms():
        H.logi.mirror(hive)
    check(sum(where) == 1 and where[3] == 0 and got == 1 and L.stock_items(hive, "necklace") == 0,
          "a necklace put into chest 3 joins the hoard and is shown once, in the hoard's chest (%s): taking every one "
          "shown takes one" % where)
    # reconcile by identity: a's ring and b's ring; the player takes b's -> the hoard keeps a's
    H, hive = rig()
    hive["vault_q"] = [dict(I.make("ring_gold", 1), owner="a"), dict(I.make("ring_gold", 1), owner="b")]
    hall(H, hive)
    H.logi.mirror(hive)
    t4 = tile_of(H, v[4])
    for i, s in enumerate(t4["inv"]):
        if s and s.get("owner") == "b":
            t4["inv"][i] = None
    with Alarms():
        H.logi.mirror(hive)
    check([s.get("owner") for s in hive["vault_q"]] == ["a"],
          "two rings of one key, a's and b's: the player takes b's - the hoard keeps a's (by identity)")
    # goods the router moved between the write and the take (the same tick): debited from where they went
    H, hive = rig()
    hive["vault_q"] = [I.make("bread", 5)]
    hall(H, hive)
    H.logi.mirror(hive)
    f0 = ECO.stock_of(hive, "food")
    L.hoard_route(hive, 10)
    f1 = ECO.stock_of(hive, "food")
    got = take_all(tile_of(H, v[4]), "bread")
    with Alarms():
        H.logi.mirror(hive)
    check(near(f1, f0 + 5) and got == 5 and near(ECO.stock_of(hive, "food"), f0),
          "the router banks the 5 bread a hoard chest shows, the player takes them in that tick: the food is debited "
          "(never twice the goods)")
    # ... a stone too, out of the gems' mix as out of their stock: the rubies the player took are not offered in chest 0
    H, hive = rig()
    hive["eco"]["stock"]["gems"], hive["eco"]["stock"]["geodes"] = 4.0, 0.0
    hive["vault_q"] = [I.make("gem_ruby", 2)]
    hall(H, hive)
    H.logi.mirror(hive)
    L.hoard_route(hive, 10)
    got = take_all(tile_of(H, v[4]), "gem_ruby")
    with Alarms():
        H.logi.mirror(hive)
    left = {s["k"]: int(s["n"]) for s in tile_of(H, v[0])["inv"] if s}
    check(got == 2 and near(ECO.stock_of(hive, "gems"), 4.0) and left == {"gem_quartz": 4},
          "the router banks the 2 rubies a hoard chest shows beside the hive's 4 quartz, the player takes them in that "
          "tick: the gems are 4 again and chest 0 offers %s - never those rubies a second time" % left)
    # a product lying in the hoard (a v1 kind's delivery) taken from a hoard chest comes out of the hoard
    H, hive = rig()
    hive["vault_q"] = []
    H.logi.store(hive, [I.make("chitin_plate", 3)])
    hall(H, hive)
    H.logi.mirror(hive)
    p0 = ECO.stock_of(hive, "plates")
    got = take_all(tile_of(H, v[4]), "chitin_plate")
    with Alarms():
        H.logi.mirror(hive)
    check(got == 3 and hive["vault_q"] == [] and near(ECO.stock_of(hive, "plates"), p0),
          "three plates lying in the hoard, taken from its chest: out of the hoard, the plates stock untouched")
    # the open chest is still read: a take from it is booked at the next pass (only writing waits)
    H, hive = rig()
    eco = hive["eco"]
    hall(H, hive)
    H.logi.mirror(hive)
    H.s.player.open = {"kind": "container", "pos": list(v[1])}
    p0 = ECO.stock_of(hive, "plates")
    t1 = tile_of(H, v[1])
    slot = next(i for i, s in enumerate(t1["inv"]) if s and s["k"] == "chitin_plate")
    t1["inv"][slot]["n"] -= 2
    with Alarms() as al:
        H.logi.mirror(hive)
    check(near(ECO.stock_of(hive, "plates"), p0 - 2) and near(eco["stats"]["looted"].get("plates", 0.0), 2.0)
          and len(al.calls) == 1,
          "two plates taken from the chest the player holds open: booked at the next pass (debited, looted, the alarm)")
    # a take and the chest shut again within one tick: read once more at the next tick (booked at once)
    H.s.tick_n = 30000
    H.logi.step(0.05)
    H.s.player.open = {"kind": "container", "pos": list(v[1])}
    tick(H)
    p1 = ECO.stock_of(hive, "plates")
    t1 = tile_of(H, v[1])
    slot = next(i for i, s in enumerate(t1["inv"]) if s and s["k"] == "chitin_plate")
    t1["inv"][slot]["n"] -= 3
    H.s.player.open = None
    with Alarms():
        tick(H)
    check(near(ECO.stock_of(hive, "plates"), p1 - 3),
          "three plates taken and the chest shut within a tick: booked at the next tick, not the next 5-second pass")
    # far from the Vault Hall nothing is written, even with the stocks changing
    H.s.player.open = None
    H.s.tick_n = 50000
    H.logi.step(0.05)
    H.s.player.pos = list(FAR)
    H.s.tick_n += 100
    H.logi.step(0.05)                                     # (the leaving pass: reads only)
    nw = len(H.s.world.writes)
    eco["stock"]["plates"] = ECO.stock_of(hive, "plates") + 7
    eco["stock"]["salt"] = max(0.0, ECO.stock_of(hive, "salt") - 3)
    hive.setdefault("vault_q", []).append(I.make("rope", 2))
    for _ in range(4):
        H.s.tick_n += 100
        H.logi.step(0.05)
    check(len(H.s.world.writes) == nw,
          "the player far from the Vault Hall: the stocks and the hoard change, no chest is written (%d writes)"
          % (len(H.s.world.writes) - nw))
    # a care debt hides the stones
    H, hive = rig()
    eco = hive["eco"]
    eco["stock"]["gems"] = 5.0
    eco["debt"]["gems"] = 0.5
    hall(H, hive)
    H.logi.mirror(hive)
    stones = sum(int(s["n"]) for s in tile_of(H, v[0])["inv"] if s and s["k"].startswith("gem_") and not s.get("geode"))
    check(stones == 0 and L.take(hive, "gems", 2, "core") == 0 and near(ECO.stock_of(hive, "gems"), 5.0),
          "a care debt on the gems: chest 0 shows no stone and take(gems) gives none")
    # the open chest's window goes to the connection that holds it (the re-verifier's finding C): never to a socket
    # that did not join (the menu); only to the opener once p.open names it (interact's hand-off)
    H, hive = rig()
    eco = hive["eco"]
    ia = Interact(H)
    H.s.app.clients = [{"id": 1, "player": "p"}, {"id": 2, "player": "p"}, {"id": 3, "player": None}]
    eco["stock"]["plates"] = 10.0
    hall(H, hive)
    H.s.tick_n = 10000
    H.logi.step(0.05)
    H.s.player.open = {"kind": "container", "pos": list(v[1])}
    tick(H)
    ECO.draw(hive, "plates", 9.0)
    tick(H)
    joined = list(ia.sent)
    H.s.player.open = {"kind": "container", "pos": list(v[1]), "conn": 2}
    ECO.draw(hive, "plates", 1.0)
    tick(H)
    check(joined == [1, 2] and ia.sent[len(joined):] == [2],
          "the open chest written over: its window goes to the joined tabs, never to the menu's socket (%s); once "
          "p.open names the opener, to it alone (%s)" % (joined, ia.sent[len(joined):]))


@guarded
def sec_unread():
    """A vault the mirror cannot read - its chunk not loaded, no cell in a junk plan - still offering what the hive used
    since (the third fix's finding 2): the stock's fall runs the mirror once, not every tick for a chest it cannot
    write over.  Its chunk loaded again, the chest is read at the next tick, not at the next 5-second pass: it never
    stands there offering what is gone."""
    def runs(H, n):                                        # (how often the mirror runs in n ticks within one pass)
        calls, real = [0], type(H.logi).mirror

        def counted(h, write=True):
            calls[0] += 1
            return real(H.logi, h, write)
        H.logi.mirror = counted
        try:
            tick(H, n)
        finally:
            del H.logi.mirror
        return calls[0]
    got = {}
    for case in ("loaded", "unloaded", "no cell"):
        H, hive = rig()
        v = [tuple(c) for c in hive["a"]["vaults"]]
        hive["eco"]["stock"]["plates"] = 10.0
        hall(H, hive)
        H.s.tick_n = 10000
        H.logi.step(0.05)                                  # (the pass: chest 1 offers the 10 plates)
        if case == "unloaded":
            H.s.world.unload(v[1][0], v[1][2])
        elif case == "no cell":
            hive["a"]["vaults"][1] = None
        ECO.draw(hive, "plates", 9.0)
        got[case] = runs(H, 60)
        if case == "unloaded":
            H.s.world.load(v[1][0], v[1][2])
            stale = inv_count(tile_of(H, v[1]), "chitin_plate")
            first = runs(H, 1)
            back = inv_count(tile_of(H, v[1]), "chitin_plate")
            rest = runs(H, 30)
    check(got == {"loaded": 1, "unloaded": 1, "no cell": 1},
          "chest 1 offers 10 plates and the hive uses 9, its chunk unloaded or its cell gone from a junk plan: the "
          "mirror runs once for the fall in 60 ticks, not every tick (%s)" % got)
    check(stale == 10 and first == 1 and back == 1 and rest == 0,
          "its chunk loaded again, chest 1 still offers the 10: read at the next tick (%d run) it offers the 1 left, and "
          "the mirror is quiet again (%d plates, then %d; %d runs in 30 ticks)" % (first, stale, back, rest))


@guarded
def sec_reserve_rise():
    """A care reserve that rises with no draw at all - two more women held in care kinds (the re-verifier's finding
    A): chest 1's cells that now lie under the reserve are offered no longer.  The chest held open is written over at
    the next tick (its window sent again) and a take is debited in full; a closed chest at the first tick it is held
    open.  The reserves are worked out (a pass over the devices) only while a vault is held open."""
    def setup():
        H, hive = rig()
        eco = hive["eco"]
        ia = Interact(H)
        HS.fill(H, hive, 2, kinds=("berth", "cradle"))
        res0 = ECO.care_reserve(hive)
        hive["lumen"], eco["power"]["lumen_f"] = int(math.floor(res0)) + 6, 0.0
        hall(H, hive)
        H.s.tick_n = 10000
        H.logi.step(0.05)
        return H, hive, eco, ia, res0
    H, hive, eco, ia, res0 = setup()
    v = [tuple(c) for c in hive["a"]["vaults"]]
    shown0 = inv_count(tile_of(H, v[1]), "lumen_cell")
    H.s.player.open = {"kind": "container", "pos": list(v[1])}
    tick(H)
    HS.fill(H, hive, 2, kinds=("berth", "cradle"), prefix="x")
    res1, bat = ECO.care_reserve(hive), ECO.lumen_total(hive)
    tick(H)
    t1b = tile_of(H, v[1])
    shown1 = inv_count(t1b, "lumen_cell")
    got = take_all(t1b, "lumen_cell")
    with Alarms():
        tick(H)
    after = ECO.lumen_total(hive)
    check(res1 > res0 + 1.0 and shown0 == int(bat - res0) and shown1 == int(math.floor(bat - res1 + 1e-9)) > 0
          and got == shown1 and near(bat - after, got) and after >= res1 - 1e-9 and len(ia.sent) == 1
          and not eco["stats"].get("looted_short"),
          "the care reserve rises %.2f -> %.2f (two more women in care) while chest 1 is held open with %d cells: at "
          "the next tick it offers the %d above the new reserve (its window sent again); the %d taken are debited in "
          "full (battery %.2f -> %.2f), nothing counted short" % (res0, res1, shown0, shown1, got, bat, after))
    H, hive, eco, ia, res0 = setup()
    HS.fill(H, hive, 2, kinds=("berth", "cradle"), prefix="x")
    res1 = ECO.care_reserve(hive)
    calls = [0]
    real = ECO.reserve_of

    def counted(h, r):
        calls[0] += 1
        return real(h, r)
    ECO.reserve_of = counted
    try:
        tick(H, 5)
        idle = calls[0]
        stale = inv_count(tile_of(H, v[1]), "lumen_cell")
        H.s.player.open = {"kind": "container", "pos": list(v[1])}
        tick(H)
        held = calls[0] - idle
    finally:
        ECO.reserve_of = real
    opened = inv_count(tile_of(H, v[1]), "lumen_cell")
    check(idle == 0 and held > 0 and opened == int(math.floor(ECO.lumen_total(hive) - res1 + 1e-9)) and len(ia.sent) == 1,
          "the same rise with chest 1 closed: five ticks read no reserve (%d reads; still %d cells shown until it is "
          "opened or the pass comes); held open, at its first tick it is written over to the %d above the reserve, "
          "its window sent" % (idle, stale, opened))
    # the cheap form keeps the reserve as it stood: a care draw on the cells of a closed chest 1 is seen at once
    H, hive, eco, ia, res0 = setup()
    ECO.draw(hive, "lumen", 2.5, care=True)
    tick(H)
    check(inv_count(tile_of(H, v[1]), "lumen_cell") == int(math.floor(ECO.lumen_total(hive) - res0 + 1e-9)) == 3,
          "care draws 2.5 cells with chest 1 closed: at the next tick it offers only the 3 above the reserve (the "
          "reserve as it stood at the last pass, no pass over the devices)")
    # the reserve rises in the hive's beat, no chest held open: after_beat right after it works the reserves out and
    # writes chest 1 over before the next tick's messages can take from it
    H, hive, eco, ia, res0 = setup()
    shown0 = inv_count(tile_of(H, v[1]), "lumen_cell")
    HS.fill(H, hive, 2, kinds=("berth", "cradle"), prefix="x")
    res1, bat = ECO.care_reserve(hive), ECO.lumen_total(hive)
    ran = H.logi.after_beat(hive)
    H.s.player.open = {"kind": "container", "pos": list(v[1])}      # (the next tick's messages: open, take all, shut)
    got = take_all(tile_of(H, v[1]), "lumen_cell")
    H.s.player.open = None
    with Alarms():
        H.logi.mirror(hive)
    after = ECO.lumen_total(hive)
    check(ran is True and res1 > res0 + 1.0 and shown0 > got == int(math.floor(bat - res1 + 1e-9)) > 0
          and near(bat - after, got) and after >= res1 - 1e-9 and not eco["stats"].get("looted_short")
          and lg_of(hive)["owed"] == {},
          "the reserve rises %.2f -> %.2f in the hive's beat, every chest shut: after_beat writes chest 1 over at once "
          "(%d cells -> the %d above the new reserve); the next tick's messages take them, debited in full (battery "
          "%.2f -> %.2f), nothing owed" % (res0, res1, shown0, got, bat, after))


@guarded
def sec_owed():
    """The one tick a draw can race a take (the re-verifier's finding B): a chest written in a tick's logistics step,
    the hive's beat drawing after it, the next tick's messages opening the chest, taking everything and shutting it.
    The take is debited at once only from what a non-care hand may take; what it outran is owed and paid out of the
    stock's free goods as they come - no chest offers that stock meanwhile, take() and stock_items count without it.
    Nothing is made from nothing, however often a scripted client races; with Logistics.after_beat right after the
    beat (WP-30's call) the race never happens."""
    def setup():
        H, hive = rig()
        hive["eco"]["stock"]["plates"] = 10.0
        Interact(H)
        hall(H, hive)
        H.s.tick_n = 10000
        H.logi.step(0.05)                                  # (the pass: chest 1 offers the 10 plates)
        return H, hive, hive["eco"], [tuple(c) for c in hive["a"]["vaults"]]

    def batch(H, v):                                      # (one tick's messages: open, take every plate, shut)
        H.s.player.open = {"kind": "container", "pos": list(v[1])}
        got = take_all(tile_of(H, v[1]), "chitin_plate")
        H.s.player.open = None
        return got
    H, hive, eco, v = setup()
    shown = inv_count(tile_of(H, v[1]), "chitin_plate")
    ECO.draw(hive, "plates", 9.0)                         # (the hive's beat, after the tick's logistics step)
    got = batch(H, v)
    with Alarms():
        tick(H)
    lg, st = lg_of(hive), eco["stats"]
    owed1 = dict(lg["owed"])
    check(shown == 10 and got == 10 and near(ECO.stock_of(hive, "plates"), 0.0) and owed1 == {"plates": 9.0}
          and near(st["looted"]["plates"], 10.0) and near(st["looted_short"]["plates"], 9.0)
          and inv_count(tile_of(H, v[1]), "chitin_plate") == 0,
          "the race: chest 1 written with 10 plates, the beat draws 9 after the step, the next tick's messages take "
          "all 10 - 1 debited at once, the 9 it outran owed (%s), nothing offered" % owed1)
    ECO.put(hive, "plates", 4.0)
    early = (L.take(hive, "plates", 4, "use"), L.stock_items(hive, "plates"), L.stock_items(hive, "chitin_plate"))
    H.logi.beat(hive, H.now() + 1.0)
    mid = (dict(lg["owed"]), ECO.stock_of(hive, "plates"))
    ECO.put(hive, "plates", 12.0)
    H.logi.beat(hive, H.now() + 2.0)
    H.s.tick_n += 100
    H.logi.step(0.05)
    check(early == (0, 0, 0) and mid == ({"plates": 5.0}, 0.0) and lg["owed"] == {}
          and near(ECO.stock_of(hive, "plates"), 7.0) and near(st["looted_paid"]["plates"], 9.0)
          and inv_count(tile_of(H, v[1]), "chitin_plate") == 7,
          "what is owed comes first: 4 plates made - nobody can take them (take 0, stock_items 0) and the beat pays "
          "them (5 still owed); 12 more - the 5 paid, chest 1 offers the 7 left: 10 + 16 made - 9 used - 10 taken = 7")
    # a race on two kinds of stone in one chest: each kind's shortfall is booked by itself and the gems owe the sum
    H, hive = rig()
    eco = hive["eco"]
    eco["stock"]["gems"], eco["stock"]["geodes"] = 10.0, 0.0
    lg_of(hive)["gems_q"] = {"gem_ruby": 5, "gem_sapphire": 5}
    hall(H, hive)
    H.s.tick_n = 10000
    H.logi.step(0.05)                                      # (the pass: chest 0 offers 5 rubies and 5 sapphires)
    ECO.draw(hive, "gems", 8.0)                            # (the beat after it)
    got = {k: take_all(tile_of(H, v[0]), k) for k in ("gem_ruby", "gem_sapphire")}
    with Alarms():
        tick(H)
    lg, st = lg_of(hive), eco["stats"]
    owed1, left = dict(lg["owed"]), ECO.stock_of(hive, "gems")
    ECO.put(hive, "gems", 11.0)
    H.logi.beat(hive, H.now() + 1.0)
    H.s.tick_n += 100
    H.logi.step(0.05)
    row = [(s["k"], int(s["n"])) for s in tile_of(H, v[0])["inv"] if s]
    check(got == {"gem_ruby": 5, "gem_sapphire": 5} and owed1 == {"gems": 8.0} and near(left, 0.0)
          and near(st["looted"]["gems"], 10.0) and near(st["looted_short"]["gems"], 8.0) and lg["owed"] == {}
          and near(st["looted_paid"]["gems"], 8.0) and near(ECO.stock_of(hive, "gems"), 3.0)
          and sum(n for k, n in row) == 3,
          "a race on two kinds of stone: 5 rubies and 5 sapphires taken, the beat having used 8 of the 10 - 2 debited, "
          "the 3 and the 5 they outran both owed (%s); 11 stones made: 8 pay it, chest 0 offers 3 (%s) - 10 + 11 made "
          "- 8 used - 10 taken = 3, nothing from nothing" % (owed1, row))
    # three stocks owed at once, the middle one stuck: the cells wait for the care reserve, the stones and the plates
    # are paid as they are made and offered again
    H, hive = rig()
    eco = hive["eco"]
    HS.fill(H, hive, 6, kinds=("berth", "cradle"))
    res = ECO.care_reserve(hive)
    hive["lumen"], eco["power"]["lumen_f"] = int(math.floor(res)) + 40, 0.0
    eco["stock"]["gems"], eco["stock"]["geodes"], eco["stock"]["plates"] = 10.0, 0.0, 10.0
    hall(H, hive)
    H.s.tick_n = 10000
    H.logi.step(0.05)
    ECO.draw(hive, "lumen", ECO.lumen_total(hive) - (res - 0.5), care=True)
    ECO.draw(hive, "gems", 9.0)
    ECO.draw(hive, "plates", 9.0)
    got = (take_all(tile_of(H, v[0])), take_all(tile_of(H, v[1]), "chitin_plate"),
           take_all(tile_of(H, v[1]), "lumen_cell"))
    with Alarms():
        tick(H)
    owed1 = dict(lg_of(hive)["owed"])
    ECO.put(hive, "gems", 9.0)
    ECO.put(hive, "plates", 12.0)
    H.logi.beat(hive, H.now() + 1.0)
    owed2, bat = dict(lg_of(hive)["owed"]), ECO.lumen_total(hive)
    H.s.tick_n += 100
    H.logi.step(0.05)
    again = (inv_count(tile_of(H, v[1]), "chitin_plate"), inv_count(tile_of(H, v[1]), "lumen_cell"))
    check(got == (10, 10, 32) and owed1 == {"gems": 9.0, "lumen": 32.0, "plates": 9.0} and owed2 == {"lumen": 32.0}
          and near(ECO.stock_of(hive, "gems"), 0.0) and near(ECO.stock_of(hive, "plates"), 3.0) and near(bat, res - 0.5)
          and again == (3, 0),
          "stones, cells and plates owed in one race (%s), the battery under its care reserve: 9 stones and 12 plates "
          "made pay theirs in one beat and chest 1 offers the 3 plates left, while the 32 cells stay owed and the "
          "battery stands untouched at %.2f under the reserve's %.2f" % (owed1, bat, res))
    # the hand-off's tick order: Logistics.after_beat right after the beat writes the chest over before the next take
    H, hive, eco, v = setup()
    ECO.draw(hive, "plates", 9.0)
    ran = H.logi.after_beat(hive)
    got = batch(H, v)
    with Alarms():
        tick(H)
        H.s.tick_n += 100                                  # (a chest never held open at a tick: booked at the pass)
        H.logi.step(0.05)
    check(ran is True and got == 1 and near(ECO.stock_of(hive, "plates"), 0.0) and lg_of(hive)["owed"] == {}
          and not eco["stats"].get("looted_short") and near(eco["stats"]["looted"]["plates"], 1.0),
          "with after_beat right after the beat (WP-30's call) chest 1 offers the 1 plate left before the next "
          "tick's messages: 1 taken, 1 debited, nothing owed")

    # a scripted client opening, taking all and shutting every tick, the beat's draws on the pass ticks
    def scripted(after):
        H, hive = rig()
        eco = hive["eco"]
        Interact(H)
        v = [tuple(c) for c in hive["a"]["vaults"]]
        eco["stock"]["plates"] = 20.0
        hall(H, hive)
        H.s.tick_n = 10000
        taken, peak = 0, 0.0
        with Alarms():
            for i in range(1000):
                H.s.tick_n += 1
                taken += batch(H, v)
                H.logi.step(0.05)
                if i % 20 == 0:
                    ECO.draw(hive, "plates", 3.0)          # (consumption above production)
                    if after:
                        H.logi.after_beat(hive)
                if i % 7 == 3:
                    ECO.put(hive, "plates", 20.0 / 7.0)
                peak = max(peak, _fin_owed(hive))
            for i in range(300):                           # (the client stops; production goes on)
                H.s.tick_n += 1
                H.logi.step(0.05)
                if i % 7 == 3:
                    ECO.put(hive, "plates", 20.0 / 7.0)
        st = eco["stats"]
        g = lambda k: st.get(k, {}).get("plates", 0.0)    # noqa: E731
        return taken, g("looted"), g("looted_short"), g("looted_paid"), _fin_owed(hive), peak
    a, b = scripted(False), scripted(True)
    check(a[2] > 0 and near(a[0], a[1]) and near(a[2], a[3]) and a[4] == 0.0 and a[5] <= 32
          and near(b[0], b[1]) and b[2] == 0.0,
          "a scripted client racing every pass for 50 s: %d plates taken, every one booked; %.1f outran a draw - "
          "all paid back (%.1f), none still owed, never more than %.0f owed at once - nothing made from nothing; with "
          "after_beat: %d taken, none outran" % (a[0], a[2], a[3], a[5], b[0]))
    # every kind of thing the router moves out of the hoard can be owed: banked, used up by the hive, then taken from
    # the chest that still shows it - each under its own stock, and a save and a load keep every one
    H, hive = rig()
    eco = hive["eco"]
    v = [tuple(c) for c in hive["a"]["vaults"]]
    eco["stock"]["salt"] = eco["stock"]["gel"] = 0.0       # (room for them under their caps)
    hive["money"], hive["vault_q"] = 0.0, []
    L.hoard_add(hive, [I.make("chitin_plate", 2), I.make("neural_silk", 3), I.make("salt", 2), I.make("hollow_gel", 5),
                       I.make("gem_ruby", 2), I.make("gem_topaz", 1, geode=1), I.make("coin_purse", 1, coins=7.5),
                       I.make("bread", 3), I.make("wood_pickaxe", 1), I.make("bandage", 2)], "store")
    hall(H, hive)
    H.logi.mirror(hive)                                    # (chest 4 shows them all)
    moved = L.hoard_route(hive, 100)
    want = {"plates": 2.0, "silk": 3.0, "salt": 2.0, "gel": 1.0, "gems": 2.0, "geodes": 1.0, "money": 7.5, "food": 3.0,
            "tools": 1.0, "medicine": 2.0}
    for res in want:
        ECO.draw(hive, res, 1000.0)                        # (the hive uses it all up)
    take_all(tile_of(H, v[4]))
    with Alarms():
        H.logi.mirror(hive)
    owed = dict(lg_of(hive)["owed"])
    hive["eco"]["logi"] = json.loads(json.dumps(eco["logi"]))
    check(len(moved) == 10 and hive["vault_q"] == [] and owed == want and lg_of(hive)["owed"] == want,
          "ten things the router banked and the hive used up, taken from the chest that still showed them: each owed "
          "under its own stock (%s), and a save and a load keep every one" % owed)
    # D3 under what is owed: lumen owed is paid only above the care reserve
    H, hive = rig()
    eco = hive["eco"]
    v = [tuple(c) for c in hive["a"]["vaults"]]
    HS.fill(H, hive, 6, kinds=("berth", "cradle"))
    res = ECO.care_reserve(hive)
    hive["lumen"], eco["power"]["lumen_f"] = int(math.floor(res)) + 40, 0.0
    hall(H, hive)
    H.logi.mirror(hive)
    H.s.player.open = {"kind": "container", "pos": list(v[1])}
    ECO.draw(hive, "lumen", ECO.lumen_total(hive) - (res - 0.5), care=True)
    got = take_all(tile_of(H, v[1]), "lumen_cell")
    with Alarms():
        H.logi.mirror(hive)
    o1, b1 = dict(lg_of(hive)["owed"]), ECO.lumen_total(hive)
    ECO.put(hive, "lumen", 20.0)
    H.logi.beat(hive, H.now() + 1.0)
    o2, b2 = dict(lg_of(hive)["owed"]), ECO.lumen_total(hive)
    ECO.put(hive, "lumen", 20.0)
    H.logi.beat(hive, H.now() + 2.0)
    b3 = ECO.lumen_total(hive)
    check(got == 32 and o1 == {"lumen": 32.0} and near(b1, res - 0.5) and near(b2, res) and near(o2["lumen"], 12.5)
          and near(b3, res + 7.5) and lg_of(hive)["owed"] == {} and "lumen" not in eco["debt"],
          "D3 with lumen owed: 32 cells taken in the tick care drew the battery under its reserve - all owed, the "
          "battery stays %.2f; 20 cells charged: the %.2f above the reserve paid, the battery back at the reserve "
          "(%.2f still owed); 20 more: the rest paid, the battery %.2f = the reserve + 7.5"
          % (b1, b1 + 20.0 - b2, o2.get("lumen", 0.0), b3))


def _fin_owed(hive):
    return float(L._st(hive)["owed"].get("plates", 0.0))


@guarded
def sec_identity():
    """A hoard thing has an identity and cannot be owed as goods are (the third fix's finding 3): one that another hand
    takes - a lure, take(hive, "bait") - while a chest still offers it, or before the player's own take of it is
    booked, is gone twice.  What the hand-offs close: after_beat right after the beat the chest held open; a take booked
    as it is made - the mirror run before the player's move, the chest up to date, and after it - that chest and the
    one opened, emptied and shut within one batch of messages; the mirror run as the player breaks a vault open what
    it spills."""
    def setup(held):
        H, hive = rig()
        Interact(H)
        hive["vault_q"] = []
        L.hoard_add(hive, [I.make("ring_gold", 1)], "raid", owner="w1")
        L.hoard_route(hive, 5)                             # (sorted: a lure's bait)
        hall(H, hive)
        H.s.tick_n = 10000
        H.logi.step(0.05)                                  # (the pass: chest 4 offers the ring)
        c = tuple(hive["a"]["vaults"][4])
        H.s.player.open = {"kind": "container", "pos": list(c)}
        if held:
            tick(H)
        return H, hive, c

    def lure(hive):
        out = []
        L.take(hive, "bait", 1, "lure", out=out)
        return [s.get("owner") for s in out]

    def move(H, hive, c):                                  # (the player's move with the hook round it)
        H.logi.mirror(hive)
        got = take_all(tile_of(H, c), "ring_gold")
        H.logi.mirror(hive)
        return got
    with Alarms():
        H, hive, c = setup(True)                           # held open: the beat's lure, after_beat, the next messages
        a = (lure(hive), H.logi.after_beat(hive), take_all(tile_of(H, c), "ring_gold"))
        H, hive, c = setup(True)                           # held open: the beat's lure, the next messages with the hook
        b = (lure(hive), move(H, hive, c))
        H, hive, c = setup(False)                          # one batch: open, take, shut with the hook; a lure 1 s later
        got = move(H, hive, c)
        H.s.player.open = None
        tick(H, 20)
        d = (got, lure(hive), len(hive["vault_q"]))
        H, hive, c = setup(True)                           # broken open: what it showed spilled, the mirror; a lure
        spilled = take_all(tile_of(H, c), "ring_gold")
        H.s.world.blocks[c] = 0
        H.s.world.tiles.pop(c)
        H.logi.mirror(hive)
        e = (spilled, lure(hive), len(hive["vault_q"]))
    check(a == (["w1"], True, 0),
          "a ring in chest 4 held open, taken by a lure in the hive's beat: after_beat writes the chest over before "
          "the next tick's messages - the ring is handed out once (the lure's %s, after_beat ran %s, the player's %d)"
          % a)
    check(b == (["w1"], 0) and d == (1, [], 0),
          "the mirror run round the player's move (the hook handed to interact): in the held chest the lure's ring is "
          "offered no longer (the player's %d); taken and the chest shut within one batch, it is booked as it is taken "
          "(the player's %d) - a lure a second later finds none (%s)" % (b[1], d[0], d[1]))
    check(e == (1, [], 0),
          "chest 4 broken open, the mirror run as it breaks (the manager's on_block_broken, a hand-off): the ring it "
          "spilled (%d) is booked at once - the beat's lure in that tick finds none (%s)" % e[:2])


@guarded
def sec_post():
    """One goods capsule in the tube at a time (the verifier's burst finding): a backlog at deck 2's gullet leaves a
    capsule a ride - one fx a capsule - and out of sight the closed form sends one a ride too."""
    HS.standin_kind("sx_pump", slots=4, deck=(1,), makes={"pneuma": 0.042}, draw=0.004)
    try:
        H, hive = rig()
        HS.device(H, hive, "sx_pump", deck=1)
        eco = hive["eco"]
        lg = lg_of(hive)
        eco["line"]["pneuma"] = 1.0
        st = {s["name"]: s for s in hive["a"]["stations"]}
        dock = st["spine_d2"]["dock"]
        H.s.player.pos = [dock[0] + 2.0, dock[1], dock[2]]
        L.gullet_put(hive, 2, {"n": {"plates": 3000.0}, "q": []})
        H.s.app.sent.clear()
        now = H.now()
        r0 = H.logi.beat(hive, now)
        fx0 = [m for m in H.s.app.sent if m.get("kind") == "hollow_capsule"]
        r1 = H.logi.beat(hive, now + 1.0)
        r8 = H.logi.beat(hive, now + 8.0)
        fx8 = [m for m in H.s.app.sent if m.get("kind") == "hollow_capsule"]
        check(r0["launched"] == 1 and r0["crates"] == L.CAPSULE_CRATES and len(fx0) == 1 and fx0[0]["dur"] == 8.0
              and r1["launched"] == 0 and r8["arrived"] == 1 and r8["launched"] == 1 and len(fx8) == 2
              and near(lg["gullet"][1]["n"]["plates"], 3000.0 - 2 * L.CAPSULE_CRATES * L.CRATE_N)
              and near(eco["line"]["pneuma"], 1.0 - 2 * L.CAPSULE_CRATES * L.CRATE_PNEUMA),
              "3000 plates wait at deck 2's gullet: one goods capsule (%d crates, one fx) leaves, the next only when "
              "it is up 8 s later - one capsule in the tube" % L.CAPSULE_CRATES)
        H.s.player.pos = list(FAR)
        r = H.logi.beat(hive, now + 8.0 + 90.0)
        check(r["arrived"] == 1 and r["launched"] == 11 and r["crates"] == 11 * L.CAPSULE_CRATES,
              "out of sight a 90 s beat sends a capsule a ride, closed form (%d capsules)" % r["launched"])
        # a long beat while the player watches the station (a lag, a load): only a capsule still riding is seen - at
        # most one fx a deck, for the rest of its ride (the re-verifier's finding D: the burst back on a long beat)
        seen = []
        for span in (8.0, 60.0, 400.0):
            H, hive = rig()
            HS.device(H, hive, "sx_pump", deck=1)
            hive["eco"]["line"]["pneuma"] = 1.0
            H.s.player.pos = [dock[0] + 2.0, dock[1], dock[2]]
            L.gullet_put(hive, 2, {"n": {"plates": 3000.0}, "q": []})
            now = H.now()
            H.logi.beat(hive, now)
            H.s.app.sent.clear()
            r = H.logi.beat(hive, now + span)
            fx = [m for m in H.s.app.sent if m.get("kind") == "hollow_capsule"]
            riding = [c for c in lg_of(hive)["fly"] if c["eta"] > now + span]
            seen.append((r["launched"], [m["dur"] for m in fx], [round(c["eta"] - now - span, 3) for c in riding]))
        check([s[1] for s in seen] == [[8.0], [4.0], []] and all(s[1] == s[2] for s in seen)
              and seen[1][0] == 7 and seen[2][0] > 7,
              "a watched beat of 8, 60, 400 s: one fx for the one capsule still riding, its dur the rest of its ride, "
              "none for the capsules already up (launched, durs, rides left: %s)" % (seen,))
    finally:
        HS.forget_kind("sx_pump")


@guarded
def sec_sweeps():
    """A gen-2 hive's step (the verifier's step-cost finding): the sweeps are worked out once (static plan data) and
    the items on its lines are gathered in one pass (no ents.near a line a tick) - the same items as the sweeps."""
    import random
    H, hive = rig()
    watch(H)
    calls = {"sweeps": 0, "near": 0}
    real_sw, real_near = H.logi.sweeps, H.s.entities.near

    def sw(h):
        calls["sweeps"] += 1
        return real_sw(h)

    def nr(pos, r):
        calls["near"] += 1
        return real_near(pos, r)
    H.logi.sweeps, H.s.entities.near = sw, nr
    rnd = random.Random(11)
    for _ in range(300):
        H.s.entities.drop(I.make("rope", 1), (rnd.uniform(-20, 110), rnd.uniform(20, 70), rnd.uniform(-40, 60)))
    cells = hive["a"]["belts"] + [g["a"] for g in hive["a"]["gullets"]]
    for _ in range(40):
        c = rnd.choice(cells)
        H.s.entities.drop(I.make("rope", 1), (c[0] + rnd.uniform(-6, 7), c[1] + rnd.uniform(-3, 5),
                                              c[2] + rnd.uniform(-6, 7)))
    geo = H.logi._geom(hive)
    want = set()
    for ctr, rad in real_sw(hive):
        want |= {e.id for e in real_near(ctr, rad)}
    got = {e.id for e in H.logi._gather(H.s.entities, geo)}
    for _ in range(40):
        H.s.tick_n += 1
        H.logi.step(0.05)
    check(got == want and calls["sweeps"] == 1 and calls["near"] == 0,
          "a gen-2 hive's step: sweeps worked out once in 40 ticks (%d), the line items gathered in one pass (%d "
          "ents.near calls), the same %d items as the sweeps find" % (calls["sweeps"], calls["near"], len(want)))


@guarded
def sec_junk_hoard():
    H, hive = rig()
    hive["vault_q"] = [5, "x", {"k": 3}, {"k": "rope", "n": "2"}, None, {"k": "bread", "n": 2}]
    from sentient.core import errors
    nerr = len(errors._seen)
    rt = L.hoard_route(hive, 10)
    rows = L.chest_rows(hive, 8)
    n_h = L.stock_items(hive, "hoard")
    out = []
    got = L.take(hive, "rope", 5, "x", out)
    L.hoard_add(hive, [I.make("rope", 1), "junk", {"k": None}], "raid")
    check(len(errors._seen) == nerr and [r["k"] for r in rt] == ["bread"] and n_h == 2 and got == 2
          and [it for r in rows[4:] for it in r] == [{"k": "rope", "n": 2}],
          "junk stacks in a saved hoard are passed over: the router, the chests, stock_items, take and hoard_add work on "
          "the real ones")


@guarded
def sec_junk():
    H, hive = rig()
    hive["eco"]["logi"] = {"t": float("nan"), "gullet": "x", "line": [None, {"n": {"plates": float("inf")}, "q": 3}],
                           "fly": [{"eta": "x"}, {"eta": H.now() - 1, "d": 9, "goods": {"n": {"plates": float("nan"),
                                                                                              "silk": 2.0},
                                                                                        "q": [{"k": 3}, {"k": "rope", "n": "2"}]}}],
                           "sorted": -5, "shown": "y", "gems_q": {"gem_ruby": float("nan"), "gem_topaz": 2},
                           "tt": {"a": float("nan"), "b": 3}, "haul": "z", "line_t": [float("inf")], "seq": "q"}
    from sentient.core import errors
    nerr = len(errors._seen)
    s0 = ECO.stock_of(hive, "silk")
    hall(H, hive)
    r = H.logi.beat(hive, H.now())
    H.logi.mirror(hive)
    lg = lg_of(hive)
    blob = json.dumps(lg, allow_nan=False)
    check(len(errors._seen) == nerr and r["arrived"] == 1 and near(ECO.stock_of(hive, "silk"), s0 + 2.0)
          and lg["gems_q"] == {"gem_topaz": 2} and lg["sorted"] == 0 and isinstance(blob, str),
          "a junk save (NaN, Infinity, wrong types) is made sane: the good capsule unloads, nothing raises, the state "
          "saves as plain JSON")
    hive["eco"]["logi"] = {"owed": {"plates": float("nan"), "nope": 3, "silk": -2, "gems": 2.0, "salt": 1e300,
                                    "resin": "x"}}
    check(lg_of(hive)["owed"] == {"gems": 2.0, "salt": L.UNITS_MAX},
          "a junk save's owed goods: only stocks, finite, positive, at most %g (%s)" % (L.UNITS_MAX, lg_of(hive)["owed"]))
    # ... and only what a take from a chest can owe: never the hive's own counters (its reach, its faces, its crowns),
    # which the next beat would "pay" out of them
    H4, h4 = rig()
    h4["reach"], h4["faces"], h4["money"] = 0.8, 5, 50.0
    crowns = ECO.stock_of(h4, "crowns")
    h4["eco"]["logi"] = {"owed": {k: 0.5 for k in K.STOCKS}}
    kept = set(lg_of(h4)["owed"])
    H4.logi.beat(h4, H4.now() + 1.0)
    check(kept == {"plates", "silk", "lumen", "serum", "ichor", "haem", "bloom", "salt", "resin", "designs", "clotsilk",
                   "gel", "gems", "geodes", "money", "food", "tools", "medicine"}
          and near(h4["reach"], 0.8) and h4["faces"] == 5 and near(ECO.stock_of(h4, "crowns"), crowns) and crowns > 0
          and near(h4["money"], 49.5),
          "a junk save owing every stock there is keeps the hive's goods, its purse and its stores, never its reach, "
          "faces or crowns: a beat later it has reach %.2f, %d faces, %.1f crowns (0.80, 5, %.1f before); the purse paid "
          "its half coin (%.1f)" % (h4["reach"], h4["faces"], ECO.stock_of(h4, "crowns"), crowns, h4["money"]))
    hive["eco"]["logi"] = {"gullet": [{}, {"n": {"plates": 1e12}, "q": [{"k": "rope", "n": 1e15}]}, {}], "t": H.now()}
    t0 = time.time()
    r = H.logi.beat(hive, H.now() + 1.0)
    took = time.time() - t0
    lg = lg_of(hive)
    left = lg["gullet"][1]["n"].get("plates", 0.0)
    check(r["launched"] == 1 and r["crates"] == L.CAPSULE_CRATES and took < 0.5 and 0 < left <= L.UNITS_MAX,
          "absurd counts in a save are bounded (%g plates left); a beat sends one capsule (%d crates) up the tube "
          "(%.3f s)" % (left, r["crates"], took))
    hive["eco"]["logi"] = {"gullet": [{}, {"n": {"plates": 1e12}, "q": []}, {}], "t": H.now() - 5000.0,
                           "gwait": [None, H.now() - 5000.0, None], "post": [None, "x", None]}
    t0 = time.time()
    r = H.logi.beat(hive, H.now())
    took = time.time() - t0
    check(r["crates"] == L.CRATES_BEAT and r["launched"] == L.CRATES_BEAT // L.CAPSULE_CRATES and took < 0.5,
          "a game day's catch-up sends a capsule a ride, at most %d crates in one beat (%d capsules, %.3f s)"
          % (L.CRATES_BEAT, r["launched"], took))
    H2, h2 = rig()
    keys = sorted(k for k in I.ITEMS if k.startswith("gem_"))
    h2["eco"]["logi"] = {"gems_q": dict({k: 1e300 for k in keys}, junk_key=5, gem_nothing=7)}
    h2["eco"]["stock"]["gems"] = 0.0
    t0 = time.time()
    n_r = L.stock_items(h2, "gem_ruby")
    took = time.time() - t0
    check(took < 0.2 and n_r == 0 and L._mix(h2, "gems") == {} and lg_of(h2)["gems_q"] == {},
          "a junk save with every stone at 1e300 and no gems left: cut to nothing at once (%d keys, %.3f s); keys that "
          "are no stone dropped" % (len(keys), took))
    for val in (1e7, 1e300):
        H2, h2 = rig()
        h2["eco"]["logi"] = {"gems_q": {"gem_ruby": val, "gem_topaz": 3}}
        h2["eco"]["stock"]["gems"] = 9.0
        hall(H2, h2)
        t0 = time.time()
        n_r = L.stock_items(h2, "gem_ruby")
        H2.logi.mirror(h2)
        took = time.time() - t0
        mix = L._mix(h2, "gems")
        check(took < 0.2 and n_r == 6 and mix == {"gem_ruby": 6, "gem_topaz": 3},
              "a junk save's stones' mix (ruby x %g) costs nothing and is cut to the stock, the commonest first (%s, "
              "%.3f s)" % (val, mix, took))
    H3, h3 = rig()
    h3["vault_q"] = []
    t0 = time.time()
    n_in = L.hoard_add(h3, [{"k": "rope", "n": 1e9}, {"k": "ring_gold", "n": 1e9}], "raid")
    took = time.time() - t0
    check(took < 0.2 and len(h3["vault_q"]) == L.Q_MAX and all(s["k"] == "ring_gold" for s in h3["vault_q"])
          and n_in <= 2 * L.Q_MAX * 64,
          "hoard_add of a caller's absurd count: at most %d stacks of it (the oldest past that lost), no hang "
          "(%.3f s)" % (L.Q_MAX, took))


@guarded
def sec_junk_tile():
    """A vault tile's own record (tile["mir"], saved with the world) holding junk - a sig that is no JSON or no item's,
    a count that is no count, a record that is no list - never wedges the mirror (the re-verifier's finding E): the
    record is taken as what the chest holds - nothing booked (read as never written, the goods the chest mirrors
    would be banked a second time) - and put right, and every other chest is mirrored as before."""
    from sentient.core import errors
    rope = L._sig(I.make("rope", 1))
    entries = (["not json", 3], ["[1, 2]", 2], ['{"n": 1}', 1], ['"str"', 1], ["null", 1], ['{"k":"rope","n":2}', 2],
               ['{ "k": "rope" }', 1], [5, 1], [rope, 0], [rope, "x"], [rope, float("nan")], [rope, 1e9])
    records = ("x", {"a": 1}, 7)
    cases = ([(2, "add", e) for e in entries] + [(2, "set", r) for r in records]
             + [(1, "add", ["not json", 3]), (1, "add", [rope, -2]), (1, "set", "x"),
                (1, "set", [['{ "k": "chitin_plate" }', 10]])])     # (chest 1's own plates under a sig written otherwise)
    bad = []
    for ci, how, junk in cases:
        H, hive = rig()
        eco = hive["eco"]
        v = [tuple(c) for c in hive["a"]["vaults"]]
        eco["stock"]["plates"] = 10.0
        hall(H, hive)
        H.s.tick_n = 10000
        H.logi.step(0.05)
        t = tile_of(H, v[ci])
        t["mir"] = (list(t.get("mir") or []) + [junk]) if how == "add" else junk
        eco["stock"]["plates"] = 15.0                     # (a stock rose: chest 1 wants writing at the pass)
        n0, st0 = len(errors._seen), dict(eco["stock"])
        with Alarms() as al:
            try:
                H.logi.mirror(hive)
                H.logi.mirror(hive)
                err = None
            except Exception as e:
                err = "%s: %s" % (type(e).__name__, e)
        tb = tile_of(H, v[ci])
        ok = (err is None and len(errors._seen) == n0 and L._mir_of(tb) == L._sigs(tb["inv"]) and al.calls == []
              and eco["stock"] == st0 and not eco.get("stats", {}).get("looted")
              and inv_count(tile_of(H, v[1]), "chitin_plate") == 15)
        if not ok:
            bad.append((ci, junk, err, eco["stock"].get("plates")))
    check(not bad, "a junk record in a vault tile (%d kinds, in chest 2 and in chest 1 over its 10 plates) never wedges "
                   "the mirror: nothing booked or raised, no goods banked twice, the record put right and chest 1 "
                   "written with the 15 plates (%s)" % (len(cases), bad[:2]))
    # the chest the player holds open with a junk record: put right at the next tick, not at the next pass
    H, hive = rig()
    v = [tuple(c) for c in hive["a"]["vaults"]]
    hall(H, hive)
    H.s.tick_n = 10000
    H.logi.step(0.05)
    H.s.player.open = {"kind": "container", "pos": list(v[1])}
    tick(H)
    tile_of(H, v[1])["mir"] = "junk"
    tick(H)
    check(L._mir_of(tile_of(H, v[1])) == L._sigs(tile_of(H, v[1])["inv"]),
          "a junk record in the chest the player holds open is put right at the next tick")
    # a junk save's shown record: a sig that names no item is dropped, a broken vault's spill books the rest
    H, hive = rig()
    hive["eco"]["logi"] = {"shown": [{}, {"not json": 3, "[1]": 1, rope: 2}]}
    lg = lg_of(hive)
    check(lg["shown"][1] == {rope: 2}, "a junk save's shown record keeps only what names an item (%s)" % lg["shown"])
    H, hive = rig()
    v = [tuple(c) for c in hive["a"]["vaults"]]
    hall(H, hive)
    H.logi.mirror(hive)
    lg = lg_of(hive)
    lg["shown"][2] = {"not json": 3}
    H.s.world.blocks[v[2]] = 0
    n0 = len(errors._seen)
    try:
        H.logi.mirror(hive)
        err = None
    except Exception as e:
        err = "%s: %s" % (type(e).__name__, e)
    check(err is None and len(errors._seen) == n0 and lg["shown"][2] == {},
          "a broken vault whose shown record names no item spills nothing to book and raises nothing (%s)" % err)


def main():
    clock = HS.SuiteClock()
    from sentient.core import errors
    nerr = len(errors._seen)
    for sec in (sec_v1, sec_trays, sec_belts, sec_gullets, sec_capsules, sec_mirror, sec_stale, sec_unread,
                sec_reserve_rise, sec_owed, sec_identity, sec_hoard, sec_api, sec_v2_paths, sec_post, sec_sweeps,
                sec_journey, sec_junk_hoard, sec_junk, sec_junk_tile):
        sec()
    check(len(errors._seen) == nerr, "nothing went wrong (%s)" % list(errors._seen)[nerr:][:2])
    clock.judge(check, 3.0)
    if FAILS:
        print("\n%d FAILED" % len(FAILS))
        for f in FAILS:
            print("  - " + f)
        sys.exit(1)
    print("\nALL OK")


if __name__ == "__main__":
    main()
