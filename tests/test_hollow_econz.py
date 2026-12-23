"""The economy closer of phase I-C (plan WP-ECONZ) on stand-ins: no world, a few seconds.

  Z1  the per-beat scope (economy.scope) and the device table kept from beat to beat never go stale: a device grown
      within an open scope is read at once (its banks in the caps, its make in _modelled), one broken within it drops
      out at once (the caps kept with the broken flags they were built on), a record replaced under its id, a device's
      kind or deck changed, a registry row replaced or the rows cleared all build the table again, invalidate() makes
      the next read check it whole; occupancy is read live (made() inside a scope follows a woman put in); and the
      kept table is the same object beat after beat while nothing changed (what the scope saves); the kept tables let
      a dropped hive go, and a hive held once - as manager.hives holds each - keeps its table while another's is built
  Z2  the ledger's clock rules within a beat (plan WP-ECONZ (b), (d)): decks 1 and 2 lit again through the trunk
      TRUNK_BACK_H after deck 3 and they stood so, at the same clock time in beats of 1, 20 and 120 s and in one beat
      of a game day; a deck gone dark mid-beat has its women moved DARK_GRACE_H after, at the same clock time at
      every beat size; the care kinds let go the moment the battery runs dry (its clock time the same at 20 s, 120 s
      and one-day beats) - and so within a dark deck's grace too (the cells dry before DARK_GRACE_H is out: let go
      then, in a lit pen once the grace is out); the heat line follows who works where at her ETA (a woman landing
      in a heat maker mid-beat, or leaving it: the deck's heat the same at beats of 1, 20 and 120 s) and where the
      dark deck's moves took its women (a care kind's women to the free cradles of a lit deck at the grace's end)
  Z3  plan WP-ECONZ (c): past the care reserve, with every lit pen full, the women let out of the cold care devices
      go to the warmth of a lit pen all the same (past its room) - none left loose on a dark deck
  Z4  plan WP-ECONZ (f): levels_msg's belt is logistics.belt_speed (0 under torque 0.3); needs() counts the goods in
      a gullet, on a belt and in a capsule (logistics.pipeline) in its 0.8 x pipe
  Z5  SHED's way back up at DIM_BACK (the band's hysteresis): a deck held at 0.3 by its own band cycles between 0.3
      and DIM_BACK at the same clock times at every beat size, a handful of events, no guard note
  Z6  plan WP-ECONZ (c): past the care reserve a spring-held comfort ward on a dark deck lets its women go to warmth
      once its halls are cold (the heat's crossing of COMFORT_HEAT, the cells' dry moment), warm halls keep them; in
      the world she is set down with a Keeper's order to a lit pen
  Z9  plan WP-ECONZ (c), the repair's own rules: a care kind's woman in the world on a dark deck whose cells run dry
      inside its grace gets her Keeper's order to a lit pen at the dry time itself; past the reserve a Cocoon (a growth
      kind that holds without power - neither care nor comfort) keeps its woman while the spring-held ward beside it
      lets go; every pen at its room, the woman in the world is still ordered to a lit pen
  Z10 audit D3 within the beat: the care reserve the window keeps follows who is where at each moment - a woman moved
      into a care place counts from her ETA, so the battery's other discharge stops at the reserve her care adds then
      (the cells left the same at beats of 1, 20 and 120 s, whether they reach the reserve before she comes or after)
  Z7  plan WP-ECONZ (a), the uses: the stocks' demand and the care draws (gel) over the hours each woman was where she
      was and, for a powered kind, while its deck let it work: the same at beats of 1, 20 and 120 s
  Z8  plan WP-ECONZ (a), the makes: what a maker adds to a stored line (charge, sap) or the cisterns (water) is over
      the hours each woman worked it - one moved in late makes from her ETA, one moved out until it - and what her
      deck's power let it do at each moment (a powered shed-1 maker idle from its deck's crossing into SHED, a shed-3
      one at the bank / 0.6 as a DIM bank falls; a cradle - a care kind - by its care fed, until its cells ran dry):
      the same made at beats of 1, 20 and 120 s

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_econz.py
"""
import copy
import math
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import hollowstand as HS                                    # noqa: E402
from sentient.hollow import background as BG               # noqa: E402
from sentient.hollow import beat2                          # noqa: E402
from sentient.hollow import cantor as CANTOR               # noqa: E402
from sentient.hollow import economy as ECO                 # noqa: E402
from sentient.hollow import kindspec as KS                 # noqa: E402

FAILS = []
GH = ECO.GAME_HOUR
DAY = ECO.GAME_DAY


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


class Frozen:
    """The v1 Cantor's decisions held off (its dice would move women: the ledger's own rules are under test)."""
    def __enter__(self):
        self.saved = CANTOR.decide
        CANTOR.decide = lambda *a, **kw: None
        return self

    def __exit__(self, *a):
        CANTOR.decide = self.saved


STANDINS = {
    "zx_gen": dict(slots=0, holds=False, deck=(3,), shed=None, makes={"power": 0.4}, needs_power=False),
    "zx_store": dict(slots=1, deck=(2,), shed=3, draw=0.01, makes={"haem": 0.5}, stores={"haem": 7.0}),
    "zx_heavy": dict(slots=2, deck=(2,), shed=4, draw=0.5),
    "zx_furnace": dict(slots=1, deck=(2,), shed=None, needs_power=False, makes={"heat": 0.8}),
    "zx_warm": dict(slots=1, deck=(2,), shed=None, needs_power=False, heat=0.5),
    "zx_seat": dict(slots=1, deck=(1,), shed=None, needs_power=False),
    "zx_dimgen": dict(slots=0, holds=False, deck=(3,), shed=None, makes={"power": 0.2615}, needs_power=False),
    "zx_knit": dict(slots=1, deck=(1,), shed=1, draw=0.04),
    "zx_springward": dict(slots=4, deck=(1,), shed=4, needs_power=False, heat=0.002, session={"kind": "hold"}),
    "zx_saltgen": dict(slots=0, holds=False, deck=(3,), shed=None, makes={"power": 2.0}, needs_power=False),
    "zx_salter": dict(slots=1, deck=(3,), shed=None, needs_power=False, eats={"salt": 3.0}),
    "zx_knitsalt": dict(slots=1, deck=(1,), shed=1, draw=0.05, eats={"salt": 3.0}),
    "zx_charger": dict(slots=1, deck=(3,), shed=None, needs_power=False, makes={"charge": 0.5}),
    "zx_sapper": dict(slots=1, deck=(3,), shed=None, needs_power=False, makes={"sap": 0.5}),
    "zx_yoke": dict(slots=1, deck=(3,), shed=None, needs_power=False, makes={"water": 5.0}),
    "zx_knitcharge": dict(slots=1, deck=(1,), shed=1, draw=0.05, makes={"charge": 0.5}),
    "zx_dimcharge": dict(slots=1, deck=(1,), shed=3, draw=0.05, makes={"charge": 0.5}),
    "zx_tonecharge": dict(slots=1, deck=(3,), shed=None, needs_power=False, makes={"charge": 0.5}, mult=("tone",)),
    "zx_tonesalt": dict(slots=1, deck=(3,), shed=None, needs_power=False, eats={"salt": 1.0}, mult=("tone",)),
}
COMFORT = ("zx_springward",)        # (a comfort kind's stand-in, as the Shelf Ward: its springs hold without power)
_COMFORT0 = []


def register():
    for key, row in STANDINS.items():
        HS.standin_kind(key, **row)
    _COMFORT0[:] = [ECO.COMFORT_KINDS]
    ECO.COMFORT_KINDS = tuple(ECO.COMFORT_KINDS) + COMFORT


def forget():
    for key in STANDINS:
        HS.forget_kind(key)
    if _COMFORT0:
        ECO.COMFORT_KINDS = _COMFORT0.pop()


def plan_hive(n=0, kinds=None, seed=5):
    """The plan's small hive (its v1-kind devices, its pens) with n women held out of the world in `kinds`."""
    H = HS.stand_h()
    hive = HS.v2_hive(H)
    ids = HS.fill(H, hive, n, seed=seed, kinds=kinds or HS.FILL_ORDER) if n else []
    return H, hive, ids


def bare_hive(devs, lumen=12):
    """A v2 hive with only the devices named: [(kind, deck, women held)] -> (H, hive, [devices])."""
    from sentient.hollow import devices as D
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=[])
    hive["size"], hive["doctrine"], hive["lumen"] = "small", "labor", lumen
    out, k = [], 0
    for i, (kind, deck, n) in enumerate(devs):
        kd = D.KINDS.get(kind)
        dev = HS.device(H, hive, kind, deck=deck, i=100 + i, slots=max(n, kd.slots if kd is not None else 1))
        for s in range(n):
            w = HS.woman(H, "z%d_%d" % (i, k), seed=7000 + k)
            assert HS.hold_out(H, hive, dev, w, s) is None
            k += 1
        out.append(dev)
    return H, hive, out


class _Mark:
    """Something a weak reference can watch (a hive's dict cannot be watched itself)."""


# ====================================================================== Z1 the scope never goes stale
@guarded
def sec_scope():
    print("-- Z1 the per-beat scope and the kept device table never go stale")
    H, hive, d = bare_hive([("zx_gen", 3, 0), ("berth", 1, 1), ("cradle", 2, 0)])
    # a device grown within an open scope: its banks in the caps and its make in _modelled at once
    with ECO.scope(hive):
        cap0 = ECO.cap_of(hive, "haem")
        made0 = ECO._modelled(hive, "haem")
        dev = HS.device(H, hive, "zx_store", deck=2, i=300)
        cap1 = ECO.cap_of(hive, "haem")
        made1 = ECO._modelled(hive, "haem")
        # ... and broken within it: out of the caps and the makers at once (the caps kept with the broken flags)
        dev["broken"] = True
        cap2 = ECO.cap_of(hive, "haem")
        made2 = ECO._modelled(hive, "haem")
        dev["broken"] = False
        cap3 = ECO.cap_of(hive, "haem")
    check(abs(cap1 - cap0 - 7.0) < 1e-9 and not made0 and made1 and abs(cap2 - cap0) < 1e-9 and not made2
          and abs(cap3 - cap1) < 1e-9,
          "Z1: a device grown within an open scope is read at once (haem cap %.1f -> %.1f, made here %s -> %s); broken "
          "within it, out at once (cap %.1f, made %s), mended, back (%.1f)" % (cap0, cap1, made0, made1, cap2, made2,
                                                                               cap3))
    # a record replaced under its id, a kind changed, a deck changed, between two scopes: the table built again
    with ECO.scope(hive):
        t1 = ECO._tab(hive)
        draws1 = sum(len(x) for x in t1.draw)
    old = hive["devices"][dev["id"]]
    new = copy.deepcopy(old)
    new["stores_note"] = "replaced"
    hive["devices"][dev["id"]] = new
    with ECO.scope(hive):
        t2 = ECO._tab(hive)
        rec_ok = any(dv is new for dv, sp in t2.devs) and not any(dv is old for dv, sp in t2.devs)
        new["broken"] = True
        cap_new = ECO.cap_of(hive, "haem")
        new["broken"] = False
    berth = d[1]
    berth["deck"] = 2
    with ECO.scope(hive):
        t3 = ECO._tab(hive)
        deck_ok = any(dv is berth for dv, sp in t3.deck[1]) and not any(dv is berth for dv, sp in t3.deck[0])
    berth["deck"] = 1
    # ... and so with a record in the set that has no deck (a save's junk: same() checks record by record then)
    hive["devices"]["h1:zjunk"] = {"id": "h1:zjunk", "kind": "zx_nosuchkind"}
    with ECO.scope(hive):
        tj = ECO._tab(hive)
    berth["deck"] = 2
    with ECO.scope(hive):
        tk = ECO._tab(hive)
        junk_ok = tj.kd is None and tk is not tj and any(dv is berth for dv, sp in tk.deck[1])
    berth["deck"] = 1
    del hive["devices"]["h1:zjunk"]
    deck_ok = deck_ok and junk_ok
    check(t2 is not t1 and rec_ok and abs(cap_new - cap0) < 1e-9 and t3 is not t2 and deck_ok and draws1 >= 2,
          "Z1: a record replaced under its id between beats - the table built again on the new record (its broken flag "
          "read: cap %.1f); a device's deck changed - built again, the device on its new deck" % cap_new)
    # a registry row replaced, the rows cleared: the table and the caps built again
    with ECO.scope(hive):
        t4 = ECO._tab(hive)
        c4 = ECO.cap_of(hive, "haem")
    saved = KS.SPECS["zx_store"]
    KS.SPECS["zx_store"] = dict(saved, stores={"haem": 11.0})
    try:
        with ECO.scope(hive):
            t5 = ECO._tab(hive)
            c5 = ECO.cap_of(hive, "haem")
    finally:
        KS.SPECS["zx_store"] = saved
    ECO._ROWS.clear()
    with ECO.scope(hive):
        t6 = ECO._tab(hive)
        c6 = ECO.cap_of(hive, "haem")
    check(t5 is not t4 and abs(c5 - c4 - 4.0) < 1e-9 and t6 is not t5 and abs(c6 - c4) < 1e-9,
          "Z1: a registry row replaced (the stand-in's banks 7 -> 11: cap %.1f -> %.1f), and back with the rows cleared "
          "(%.1f): the table built again each time" % (c4, c5, c6))
    # invalidate() within a scope: the next read checks the kept table whole (a record replaced inside the beat)
    with ECO.scope(hive):
        t7 = ECO._tab(hive)
        rep = copy.deepcopy(hive["devices"][berth["id"]])
        hive["devices"][berth["id"]] = rep
        same_before = ECO._tab(hive) is t7                  # (within a scope only the device set is checked ...)
        ECO.invalidate(hive)
        t8 = ECO._tab(hive)                                 # (... invalidate: checked whole, built again)
        rep_ok = any(dv is rep for dv, sp in t8.devs)
    check(same_before and t8 is not t7 and rep_ok,
          "Z1: invalidate() within a scope (beat2 after growth) makes the next read check the kept table whole - a "
          "record replaced inside the beat is read")
    # occupancy is read live: made() inside a scope follows a woman put in
    H2, hive2, d2 = bare_hive([("zx_gen", 3, 0), ("zx_store", 2, 0)])
    st = d2[1]
    hive2["eco"]["stock"]["haem"] = 0.0
    with ECO.scope(hive2):
        m0 = ECO.made(H2, hive2, st, "haem", 1.0)
        w = HS.woman(H2, "zz1", seed=77)
        HS.hold_out(H2, hive2, st, w, 0)
        m1 = ECO.made(H2, hive2, st, "haem", 1.0)
    check(m0 == 0.0 and m1 > 0.4,
          "Z1: occupancy is read live inside a scope - made() of an empty press %.2f, with a woman put in %.2f" % (m0,
                                                                                                                  m1))
    # the kept table: the same object beat after beat while nothing changed; a new one after a device is grown
    H3, hive3, ids3 = plan_hive(n=10)
    with Frozen():
        HS.run(H3, hive3, 60.0, dt=20.0)
        a = ECO._TABS.get(id(hive3), (None, None))[1]
        HS.run(H3, hive3, 60.0, dt=20.0)
        b = ECO._TABS.get(id(hive3), (None, None))[1]
        HS.device(H3, hive3, "berth", deck=1, i=999)
        HS.run(H3, hive3, 20.0, dt=20.0)
        c = ECO._TABS.get(id(hive3), (None, None))[1]
    check(a is not None and a is b and c is not b and any(dv["id"].endswith(":999") for dv, sp in c.devs),
          "Z1: the device table is kept from beat to beat while nothing changed (the same object over 3 far beats) and "
          "built again when a device is grown (the new berth in it)")
    # the kept tables never keep a dropped hive alive (a world reloaded): let go when the next table is built; a hive
    # still held keeps its table; forget() lets every one go
    import gc
    import weakref
    live = HS.stand_h()                                     # (a hive the game still holds)
    H4, hv4, d4 = bare_hive([("zx_gen", 3, 0), ("berth", 1, 1)])
    with ECO.scope(hv4):
        tab4 = ECO._tab(hv4)
    gone = []
    for k in range(4):
        Hk, hk, dk = bare_hive([("zx_gen", 3, 0), ("berth", 1, 1), ("cradle", 2, 0)])
        with Frozen():
            Hk.s.clock.t += 20.0
            ECO.settle(Hk, hk, 20.0, Hk.now())
        mark = hk["_zmark"] = _Mark()                       # (a mark in each: freed with its hive)
        gone.append(weakref.ref(mark))
        del Hk, hk, dk, mark
    gc.collect()
    H5, hv5, d5 = bare_hive([("zx_gen", 3, 0), ("berth", 1, 1)])
    with ECO.scope(hv5):
        ECO._tab(hv5)                                       # (a new table built: the dropped hives' let go)
    gc.collect()
    freed = sum(1 for r in gone if r() is None)
    kept4 = ECO._TABS.get(id(hv4), (None, None))
    with ECO.scope(hv4):
        same4 = ECO._tab(hv4) is tab4
    ECO.forget()
    check(freed == len(gone) and kept4[0] is hv4 and same4 and not ECO._TABS and live is not None,
          "Z1: the kept device tables let a dropped hive go (%d of %d dropped hives' records freed once the next table "
          "was built), keep a hive still held (its table the same object), and forget() lets every one go (%d kept "
          "after it)" % (freed, len(gone), len(ECO._TABS)))
    held_once_case()


def held_once_case():
    """Two hives held by nothing but their world's hive table - one reference each, as manager.hives holds every hive
    (and logistics' step loops over it without a list) - read in turn outside a scope (a kind's put, a panel's loot):
    each keeps its device table while the other's is built and read (no table built again, no hive's table thrown
    away for being held once)."""
    Hw = HS.stand_h()
    HS.v2_hive(Hw, hid="h1", at=(0, 60, 0))
    HS.v2_hive(Hw, hid="h2", at=(2000, 60, 0))
    ids = {hid: id(Hw.hives[hid]) for hid in ("h1", "h2")}
    builds = [0]
    init0 = ECO._Tab.__init__

    def counted(self, hive):
        builds[0] += 1
        return init0(self, hive)
    ECO._Tab.__init__ = counted
    first, same = {}, True
    try:
        for i in range(4):
            for hid in ("h1", "h2"):
                ECO.cap_of(Hw.hives[hid], "salt")               # (the hive named only for the call: one reference)
                tab = ECO._TABS.get(ids[hid], (None, None))[1]
                first.setdefault(hid, tab)
                same = same and tab is not None and tab is first[hid]
    finally:
        ECO._Tab.__init__ = init0
    other = ECO._TABS.get(ids["h1"], (None, None))[1]
    check(builds[0] == 2 and same and other is first["h1"],
          "Z1: two hives held once each (as manager.hives holds them), read in turn outside a scope: %d device tables "
          "built in 8 reads (one each) - neither hive's table thrown away for being held by its world alone" % builds[0])
    ECO.forget()


# ====================================================================== Z2 the ledger's clock rules
def trunk_case(dt, secs=2.0 * GH):
    """Decks 1 and 2 dark since 10 s before the start, deck 3 lit 20 s before it (its generator runs): when each is
    lit again, at beats of dt."""
    H, hive, d = bare_hive([("zx_gen", 3, 0), ("berth", 1, 0), ("cradle", 2, 0)], lumen=30)
    pw = hive["eco"]["power"]
    t0 = H.now()
    pw["failed"] = [True, True, False]
    pw["fail_t"] = [round(t0 - 10.0, 1), round(t0 - 10.0, 1), None]
    pw["lit_t"] = [0.0, 0.0, round(t0 - 20.0, 1)]
    pw["bank"] = [0.04, 0.04, 0.9]
    with Frozen():
        left = secs
        while left > 1e-9:
            step = min(dt, left)
            H.s.clock.t += step
            beat2.run(H, hive, step, H.now())
            left -= step
    return [None if pw["failed"][i] else round(pw["lit_t"][i] - t0, 1) for i in range(2)]


def grace_case(dt):
    """Deck 2 going dark seconds in (nothing generating, no cells, its bank at 0.0515) with two women in its berth and
    two free berths on deck 1, lit (its bank full): when the deck went dark and when each woman was moved (background.put_at
    at its clock time), at beats of dt."""
    H, hive, d = bare_hive([("berth", 2, 2), ("berth", 1, 0), ("berth", 1, 0)], lumen=0)
    pw = hive["eco"]["power"]
    pw["bank"] = [1.0, 0.0515, 1.0]
    t0 = H.now()
    who = [o for o in d[0]["occ"] if o]
    puts = {}
    saved = BG.put_at

    def put_at(H_, hive_, nid, dev, slot, t, *a, **kw):
        why = saved(H_, hive_, nid, dev, slot, t, *a, **kw)
        if why is None and dev in (d[1], d[2]):
            puts.setdefault(nid, round(t - t0, 2))      # (her move at its clock time: background.put_at)
        return why
    BG.put_at = put_at
    try:
        with Frozen():
            left = 1.0 * GH
            while left > 1e-9:
                step = min(dt, left)
                H.s.clock.t += step
                beat2.run(H, hive, step, H.now())
                left -= step
    finally:
        BG.put_at = saved
    fail = pw["fail_t"][1]
    moved = {nid: puts.get(nid) for nid in who if any(nid in (dv["occ"] or ()) for dv in (d[1], d[2]))}
    return (round(fail - t0, 2) if fail is not None else None), moved


def dry_case(dt):
    """D6's dark hive (decks failing at once, the reserve plus a cell): when the cells ran dry and when the care kinds'
    women were let out (the settle's "out"), at beats of dt."""
    H, hive, ids = plan_hive(n=18, kinds=("cradle", "berth", "frame"))
    hive["eco"]["power"]["bank"] = [0.06, 0.06, 0.06]
    hive["lumen"] = int(math.ceil(ECO.care_reserve(hive))) + 1
    hive["eco"]["power"]["lumen_f"] = 0.0
    care0 = {o for dv in hive["devices"].values() if (ECO.row(dv["kind"]) or {}).get("care") for o in dv["occ"] if o}
    t0 = H.now()
    outs, dry = {}, None
    with Frozen():
        left = 8.0 * GH
        while left > 1e-9:
            step = min(dt, left)
            H.s.clock.t += step
            sm = beat2.run(H, hive, step, H.now()) or {}
            for nid, t in (sm.get("out") or {}).items():
                outs.setdefault(nid, t)
            if dry is None and hive["eco"]["power"].get("dry_t") is not None:
                dry = hive["eco"]["power"]["dry_t"]
            left -= step
    lets = sorted(round(outs[n] - t0, 1) for n in care0 if n in outs)
    return (round(dry - t0, 1) if dry is not None else None), lets, len(care0)


def grace_dry_case(dt):
    """Every deck dark since 1 s before the start and cells for about 4 s of the care kinds' draw (so the battery runs
    dry well inside DARK_GRACE_H): when it ran dry, when each care kind's woman was let out (the settle's "out") and
    where each is a game hour on, at beats of dt."""
    H, hive, ids = plan_hive(n=18, kinds=("cradle", "berth", "frame"))
    pw = hive["eco"]["power"]
    t0 = H.now()
    pw["failed"] = [True, True, True]
    pw["fail_t"] = [round(t0 - 1.0, 1)] * 3
    pw["bank"] = [0.04, 0.04, 0.04]
    ECO._set_lumen(hive, ECO.care_reserve(hive) * 4.0 / (ECO.RESERVE_H * GH))
    care0 = {o for dv in hive["devices"].values() if (ECO.row(dv["kind"]) or {}).get("care") for o in dv["occ"] if o}
    lit = {p["id"] for p in hive["pens"] if int(p.get("deck", 1)) - 1 < 0}     # (the surface pens: always lit)
    outs, dry = {}, None
    with Frozen():
        left = 1.0 * GH
        while left > 1e-9:
            step = min(dt, left)
            H.s.clock.t += step
            sm = beat2.run(H, hive, step, H.now()) or {}
            for nid, t in (sm.get("out") or {}).items():
                outs.setdefault(nid, t)
            if dry is None and pw.get("dry_t") is not None:
                dry = pw["dry_t"]
            left -= step
    mgr = H.s.npcs
    warm = sum(1 for nid in care0 if ((mgr.index.get(nid) or {}).get("taken") or {}).get("stage") == "pen"
               and ((mgr.index.get(nid) or {}).get("taken") or {}).get("pen") in lit)
    lets = sorted(round(outs[n] - t0, 2) for n in care0 if n in outs)
    return (round(dry - t0, 2) if dry is not None else None), lets, len(care0), warm


def cradle_case(dt):
    """Deck 2 going dark seconds in with two women in its cradle (a comfort kind: its warmth wanted), the care reserve
    in the cells, two free cradles on deck 1: where the women are a game hour on and each deck's heat then, at beats
    of dt (the dark deck's moves at the grace's end change who wants the warmth where)."""
    H, hive, d = bare_hive([("cradle", 2, 2), ("cradle", 1, 0), ("cradle", 1, 0)], lumen=0)
    pw = hive["eco"]["power"]
    pw["bank"] = [1.0, 0.0515, 1.0]
    ECO._set_lumen(hive, math.ceil(ECO.care_reserve(hive)))
    who = [o for o in d[0]["occ"] if o]
    with Frozen():
        left = 1.0 * GH
        while left > 1e-9:
            step = min(dt, left)
            H.s.clock.t += step
            beat2.run(H, hive, step, H.now())
            left -= step
    moved = sum(1 for nid in who if any(nid in (dv["occ"] or ()) for dv in (d[1], d[2])))
    return moved, [round(x, 5) for x in hive["eco"]["line"]["heat"]], pw["failed"][1]


def heat_case(dt, leave=False):
    """A woman landing in deck 2's heat maker 30 s in (leave: leaving it for deck 1 then), its heat wanted by a worked
    device beside it: deck 2's heat 120 s on, at beats of dt - and whether her move landed."""
    H, hive, d = bare_hive([("zx_furnace", 2, 1 if leave else 0), ("zx_warm", 2, 1), ("zx_seat", 1, 0 if leave else 1)])
    fur, warm, seat = d
    nid = next(o for o in (fur if leave else seat)["occ"] if o)
    t0 = H.now()
    m = BG.move(H, hive, nid, (seat if leave else fur)["id"], why="z2", now=t0)
    if not isinstance(m, dict):
        return None, m
    m["eta"] = round(t0 + 30.0, 1)
    with Frozen():
        left = 120.0
        while left > 1e-9:
            step = min(dt, left)
            H.s.clock.t += step
            beat2.run(H, hive, step, H.now())
            left -= step
    return round(hive["eco"]["line"]["heat"][1], 5), nid in ((seat if leave else fur)["occ"] or ())


@guarded
def sec_clock():
    print("-- Z2 the ledger's clock rules within a beat: the trunk, a dark deck's grace, the battery run dry")
    got = {dt: trunk_case(dt) for dt in (1.0, 20.0, 120.0, DAY)}
    want = round(-10.0 + ECO.TRUNK_BACK_H * GH, 1)
    check(all(v == [want, want] for v in got.values()),
          "Z2: decks 1 and 2 lit again through the trunk TRUNK_BACK_H after deck 3 and they stood so - at %.1f s in "
          "beats of 1, 20 and 120 s and in one beat of a game day (%s)" % (want, got))
    g = {dt: grace_case(dt) for dt in (1.0, 20.0, 120.0)}
    fails = {dt: v[0] for dt, v in g.items()}
    ok = all(v[0] is not None for v in g.values())
    if ok:
        f1 = g[1.0][0]
        ok = all(abs(v[0] - f1) <= 0.05 for v in g.values()) and all(
            len(v[1]) == 2 and all(t is not None and abs(t - (v[0] + ECO.DARK_GRACE_H * GH)) <= 0.05
                                   for t in v[1].values()) for v in g.values())
    check(ok, "Z2: deck 2 dark mid-beat and its two women moved to deck 1's berths DARK_GRACE_H after, at the same clock "
              "times in beats of 1, 20 and 120 s (dark at %s s; moved at %s)" % (fails, {dt: v[1] for dt, v in g.items()}))
    r = {dt: dry_case(dt) for dt in (20.0, 120.0, DAY)}
    d20 = r[20.0][0]
    ok = d20 is not None and all(v[0] is not None and abs(v[0] - d20) <= 1.0 for v in r.values()) and all(
        len(v[1]) == v[2] and v[1] and all(abs(t - v[0]) <= 1.0 for t in v[1]) for v in r.values())
    check(ok, "Z2: the battery runs dry at the same clock time in beats of 20 and 120 s and of a game day (%s s) and the "
              "care kinds' %d women are let out that moment (%s)"
          % ({dt: v[0] for dt, v in r.items()}, r[20.0][2], {dt: (v[1][:1] + v[1][-1:]) for dt, v in r.items()}))
    q = {dt: grace_dry_case(dt) for dt in (1.0, 20.0, GH)}
    grace = -1.0 + ECO.DARK_GRACE_H * GH
    q1 = q[1.0][0]
    ok = q1 is not None and q1 < grace - 2.0 and all(
        v[0] is not None and abs(v[0] - q1) <= 0.05 and v[2] >= 10 and len(v[1]) == v[2]
        and all(abs(t - v[0]) <= 0.05 for t in v[1]) and v[3] == v[2] for v in q.values())
    check(ok, "Z2: the battery run dry inside the dark decks' grace (at %s s, the grace out at %.1f s): the care kinds' "
              "women let out that moment, not at the grace's end, at beats of 1 and 20 s and in one beat of the game "
              "hour (let out at %s), all in a lit pen once the grace is out (%s of %s)"
          % ({dt: v[0] for dt, v in q.items()}, grace, {dt: sorted(set(v[1])) for dt, v in q.items()},
             {dt: v[3] for dt, v in q.items()}, q1 is not None and q[1.0][2]))
    for leave in (False, True):
        hv = {dt: heat_case(dt, leave) for dt in (1.0, 20.0, 120.0)}
        h1 = hv[1.0][0]
        ok = h1 is not None and all(v[0] is not None and v[1] is True and abs(v[0] - h1) <= 2e-4 for v in hv.values())
        check(ok, "Z2: a woman %s deck 2's heat maker 30 s in: the deck's heat 120 s on the same at beats of 1, 20 and "
                  "120 s - the heat target read at her ETA, never from the beat's start (%s)"
              % ("leaving" if leave else "landing in", hv))
    cv = {dt: cradle_case(dt) for dt in (1.0, 20.0, 120.0)}
    c1 = cv[1.0][1]
    ok = all(v[0] == 2 and v[2] is True and all(abs(a - b) <= 2e-3 for a, b in zip(v[1], c1)) for v in cv.values())
    check(ok, "Z2: deck 2 dark, its cradle's two women moved to deck 1's free cradles at the grace's end: each deck's heat a "
              "game hour on the same at beats of 1, 20 and in one beat of the game hour - the heat target read again "
              "after the dark deck's moves (moved, heat per deck: %s)" % {dt: v[:2] for dt, v in cv.items()})


# ====================================================================== Z3 warmth past the reserve
@guarded
def sec_warmth():
    print("-- Z3 past the care reserve, every lit pen full: the women to the warmth of a lit pen all the same")
    H, hive, ids = plan_hive(n=18, kinds=("cradle", "berth", "frame"))
    from sentient.hollow import pen_room
    lit = [p for p in hive["pens"] if int(p.get("deck", 1)) - 1 < 0]        # (the surface pens: always lit)
    k = 0
    for pen in hive["pens"]:
        while len(pen["occ"]) < pen_room(pen):
            pen["occ"].append("filler%d" % k)                 # (every pen full before the dark)
            k += 1
    hive["eco"]["power"]["bank"] = [0.06, 0.06, 0.06]
    hive["lumen"] = int(math.ceil(ECO.care_reserve(hive))) + 1
    hive["eco"]["power"]["lumen_f"] = 0.0
    care0 = {o for dv in hive["devices"].values() if (ECO.row(dv["kind"]) or {}).get("care") for o in dv["occ"] if o}
    with Frozen():
        HS.run(H, hive, 9.0 * GH, dt=120.0)
    mgr = H.s.npcs
    where = {}
    for nid in care0:
        tk = (mgr.index.get(nid) or {}).get("taken") or {}
        if tk.get("stage") == "pen":
            pen = next((p for p in hive["pens"] if p["id"] == tk.get("pen")), None)
            where[nid] = "lit pen" if pen in lit else "dark pen"
        elif tk.get("dev"):
            where[nid] = "held"
        else:
            where[nid] = tk.get("stage") or "?"
    over = max(len(p["occ"]) - pen_room(p) for p in lit)
    check(len(care0) >= 10 and all(v == "lit pen" for v in where.values()) and over > 0,
          "Z3: once the reserve was spent the care kinds' %d women went to a lit pen though every pen was full (the "
          "fullest lit pen %d past its room) - %s" % (len(care0), over,
                                                     sorted(set(where.values()))))


# ====================================================================== Z5 SHED's way back up (the band's hysteresis)
def shed_case(dt, secs=12.0 * GH):
    """A deck whose supply lies between its need in SHED and in DIM - the trunk's 0.25 pu (a stand-in generator on deck
    3) against deck 1's 0.05 + five shed-1 knitters' 0.2 in DIM (0.05 in SHED: they idle) and the other decks' 0.05
    each -, no cells, deck 1's bank just over 0.3, at beats of dt: the ledger window's events, deck 1's band changes
    (clock time, band), its bank's range once it first reached 0.3, the banks at the end, whether the window's event
    guard noted anything."""
    from sentient.core import errors
    H, hive, d = bare_hive([("zx_dimgen", 3, 0)] + [("zx_knit", 1, 1)] * 5, lumen=0)
    pw = hive["eco"]["power"]
    pw["bank"] = [0.305, 1.0, 1.0]
    pw["lumen_f"] = 0.0
    t0 = H.now()
    fires, changes, rng, notes = [0], [], [9.0, -9.0], []
    saved_fire, saved_note = ECO._Window._fire, errors.note

    def fire(self, *a, **kw):
        fires[0] += 1
        was = self.band[0]
        got = saved_fire(self, *a, **kw)
        if self.band[0] != was:
            changes.append((round(self.t - t0, 2), self.band[0]))
        if changes:
            rng[0], rng[1] = min(rng[0], self.bank[0]), max(rng[1], self.bank[0])
        return got

    def note(key, text, *a, **kw):
        notes.append(text)
        return saved_note(key, text, *a, **kw)
    ECO._Window._fire, errors.note = fire, note
    beats = 0
    try:
        with Frozen():
            left = secs
            while left > 1e-9:
                step = min(dt, left)
                H.s.clock.t += step
                beat2.run(H, hive, step, H.now())
                beats += 1
                left -= step
    finally:
        ECO._Window._fire, errors.note = saved_fire, saved_note
    return {"beats": beats, "events": fires[0], "changes": changes, "range": [round(x, 6) for x in rng],
            "bank": [round(b, 5) for b in pw["bank"]], "band": list(pw["band"]), "notes": notes}


@guarded
def sec_shed():
    print("-- Z5 SHED's way back up: a deck at the SHED/DIM boundary, its supply between the two needs")
    got = {dt: shed_case(dt) for dt in (1.0, 20.0, 120.0)}
    c1 = got[1.0]["changes"]
    same = all(len(v["changes"]) == len(c1) and all(a[1] == b[1] and abs(a[0] - b[0]) <= 0.5
                                                    for a, b in zip(v["changes"], c1)) for v in got.values())
    bounded = all(v["events"] <= 3 * v["beats"] + 2 * len(v["changes"]) + 4 for v in got.values())
    cycle = len(c1) >= 3 and [b for _, b in c1[:3]] == ["shed", "dim", "shed"]
    band_ok = all(ECO.BAND_LO["dim"] - 1e-6 <= v["range"][0] and v["range"][1] <= ECO.DIM_BACK + 1e-6
                  for v in got.values())
    ends = all(all(abs(a - b) <= 2e-4 for a, b in zip(v["bank"], got[1.0]["bank"])) and v["band"] == got[1.0]["band"]
               for v in got.values())
    check(same and bounded and cycle and band_ok and ends and not any(v["notes"] for v in got.values()),
          "Z5: a deck held at 0.3 by its own band (SHED idles its knitters and the bank climbs, DIM runs them and it "
          "falls) cycles between 0.3 and DIM_BACK %.2f - its shed kinds stopped at 0.3, started again at %.2f - at the "
          "same clock times in beats of 1, 20 and 120 s (%s), a bounded number of window events (%s for %s beats), "
          "no guard note, the same banks at the end (%s)"
          % (ECO.DIM_BACK, ECO.DIM_BACK, {dt: v["changes"][:4] for dt, v in got.items()},
             {dt: v["events"] for dt, v in got.items()}, {dt: v["beats"] for dt, v in got.items()},
             {dt: (v["bank"], v["range"]) for dt, v in got.items()}))


# ====================================================================== Z6 a spring-held comfort ward past the reserve (c)
def spring_case(dt, warm=False, world=False, secs=2.0 * GH, heat0=0.9, dark_s=GH, full=False, cocoon=False):
    """A comfort kind that holds without power (the Shelf Ward's springs: power_fail never opens it) with three women on
    deck 1, every deck dark for a game hour already, the cells dry, each deck's heat 0.9 and nothing making heat - so the
    halls cool toward 0 and cross COMFORT_HEAT at 120 ln(0.9 / 0.7) = 30.2 s; warm: a furnace that needs no power keeps
    them warm (its worker held on deck 2); world: one of the three in the world; full: every pen at its room before
    the dark; cocoon: a Cocoon beside the ward on deck 1 with a woman in it (a growth kind that holds without power -
    neither care nor comfort).  At beats of dt: when each woman was let out (the settle's "out"), where each is at the
    end, the orders for the one in the world (and the room of the pen each names), the Cocoon's woman still held."""
    devs = [("zx_springward", 1, 3 - (1 if world else 0)), ("zx_furnace", 2, 1 if warm else 0)]
    if cocoon:
        devs.append(("cocoon", 1, 1))
    H, hive, d = bare_hive(devs, lumen=0)
    ward = d[0]
    if world:
        w = HS.woman(H, "zw_world", seed=7700)
        H.s.npcs.active[w.id] = w
        HS.hold_in(H, hive, ward, w, 2)
    if full:
        from sentient.hollow import pen_room
        k = 0
        for pen in hive["pens"]:
            while len(pen["occ"]) < pen_room(pen):
                pen["occ"].append("zfill%d" % k)           # (every pen at its room before the dark)
                k += 1
    coc = [o for o in d[2]["occ"] if o] if cocoon else []
    who = [o for o in ward["occ"] if o]
    pw = hive["eco"]["power"]
    t0 = H.now()
    pw["failed"] = [True, True, True]
    pw["fail_t"] = [round(t0 - dark_s, 1)] * 3
    pw["bank"] = [0.04, 0.04, 0.04]
    pw["lumen_f"] = 0.0
    hive["eco"]["line"]["heat"] = [heat0] * 3
    outs = {}
    with Frozen():
        left = secs
        while left > 1e-9:
            step = min(dt, left)
            H.s.clock.t += step
            sm = beat2.run(H, hive, step, H.now()) or {}
            for nid, t in (sm.get("out") or {}).items():
                outs.setdefault(nid, round(t - t0, 2))
            left -= step
    lit = {p["id"] for p in hive["pens"] if int(p.get("deck", 1)) - 1 < 0}     # (the surface pens: always lit)
    where = {}
    for nid in who:
        tk = (H.s.npcs.index.get(nid) or {}).get("taken") or {}
        where[nid] = ("held" if nid in (ward["occ"] or ()) else "lit pen" if tk.get("pen") in lit else
                      tk.get("stage") or "?")
    orders = [o for o in hive.get("orders") or () if o.get("id") == "zw_world"]
    from sentient.hollow import pen_room
    rooms = {p["id"]: pen_room(p) for p in hive["pens"]}
    return {"out": outs, "where": where, "orders": orders, "lit": lit, "rooms": rooms,
            "heat": [round(x, 4) for x in hive["eco"]["line"]["heat"]],
            "cocoon": [nid for nid in coc if nid in (d[2]["occ"] or ())] if cocoon else None, "coc0": coc}


@guarded
def sec_spring():
    print("-- Z6 past the care reserve a spring-held comfort ward lets its women go to warmth once its halls are cold")
    cross = round(120.0 * math.log(0.9 / ECO.COMFORT_HEAT), 2)
    got = {dt: spring_case(dt, secs=DAY if dt >= DAY else 2.0 * GH) for dt in (1.0, 20.0, 120.0, DAY)}
    ok = all(len(v["out"]) == 3 and all(abs(t - cross) <= 0.05 for t in v["out"].values())
             and all(x == "lit pen" for x in v["where"].values()) for v in got.values())
    check(ok, "Z6: every deck dark, the cells dry, the halls cooling: the spring-held ward's women let out the moment the "
              "heat crosses %.1f (%.2f s in) - at beats of 1, 20 and 120 s and in one beat of a game day (%s) - and "
              "every one in a lit pen (%s): none left in an unpowered comfort place on a cold dark deck"
          % (ECO.COMFORT_HEAT, cross, {dt: sorted(set(v["out"].values())) for dt, v in got.items()},
             {dt: sorted(set(v["where"].values())) for dt, v in got.items()}))
    warm = {dt: spring_case(dt, warm=True) for dt in (20.0, 120.0)}
    check(all(not v["out"] and all(x == "held" for x in v["where"].values()) and min(v["heat"]) >= ECO.COMFORT_HEAT
              for v in warm.values()),
          "Z6: the same dark hive with its halls kept warm (a furnace that needs no power, heat %s): the ward keeps its "
          "women past the reserve - the comfort rule is warmth, and they have it (%s)"
          % ({dt: v["heat"] for dt, v in warm.items()}, {dt: sorted(set(v["where"].values())) for dt, v in warm.items()}))
    # the halls cold inside the dark decks' grace (dark 1 s before, the heat at 0.72: 0.7 crossed 3.4 s in, the grace out
    # at 11.5 s): let out at the crossing - the window's own let-out, not the grace's end - and in a lit pen after it
    c2 = round(120.0 * math.log(0.72 / ECO.COMFORT_HEAT), 2)
    gv = {dt: spring_case(dt, heat0=0.72, dark_s=1.0) for dt in (1.0, 20.0, 120.0)}
    check(all(len(v["out"]) == 3 and all(abs(t - c2) <= 0.05 for t in v["out"].values())
              and all(x == "lit pen" for x in v["where"].values()) for v in gv.values()),
          "Z6: the halls cold inside the dark decks' grace (0.7 crossed %.2f s in, the grace out at %.1f s): let out at "
          "the crossing at beats of 1, 20 and 120 s (%s), in a lit pen once the grace is out (%s)"
          % (c2, -1.0 + ECO.DARK_GRACE_H * GH, {dt: sorted(set(v["out"].values())) for dt, v in gv.items()},
             {dt: sorted(set(v["where"].values())) for dt, v in gv.items()}))
    # the dark decks' pass by itself (beat2's dark_moves after the settle): a woman still held in the cold spring-held
    # ward past the reserve is let out to a lit pen; warm halls, or cells still there for its lamps, keep her
    res = {}
    for case, heat, lumen in (("cold, dry", 0.2, 0), ("warm, dry", 0.9, 0), ("cold, cells", 0.2, 3)):
        H, hive, d = bare_hive([("zx_springward", 1, 2)], lumen=lumen)
        pw = hive["eco"]["power"]
        pw["failed"] = [True, True, True]
        pw["fail_t"] = [round(H.now() - GH, 1)] * 3
        pw["bank"], pw["lumen_f"] = [0.04] * 3, 0.0
        pw["care"] = [0.004, 0.0, 0.0]              # (the dark deck's care load as the settle published it)
        hive["eco"]["line"]["heat"] = [heat] * 3
        ECO.dark_moves(H, hive, H.now())
        res[case] = sum(1 for o in d[0]["occ"] if o)
    check(res == {"cold, dry": 0, "warm, dry": 2, "cold, cells": 2},
          "Z6: the dark decks' pass by itself lets a cold spring-held ward's women out past the reserve and keeps them "
          "while its halls are warm or its lamps have cells (held after it: %s)" % res)
    wv = {dt: spring_case(dt, world=True) for dt in (20.0, 120.0)}
    ok = all(len(v["orders"]) == 1 and v["orders"][0].get("why") == "dark" and v["orders"][0].get("prio") == 3
             and str(v["orders"][0].get("to", "")).startswith("pen:") and v["orders"][0]["to"][4:] in v["lit"]
             and v["where"].get("zw_world") != "held" for v in wv.values())
    check(ok, "Z6: the one of them in the world is set down out of the cold niche with a Keeper's order to a lit pen "
              "(why dark, prio 3): %s" % {dt: v["orders"] for dt, v in wv.items()})


# ================================================================ Z9 who is ordered where, and who keeps her place (c)
def dry_order_case(dt):
    """A care kind's woman in the world (a cradle on deck 1), every deck dark since 1 s before the start and cells for
    about 4 s of the cradle's draw: the battery runs dry well inside the dark decks' grace (out at 11.5 s).  At beats of
    dt over 30 clock s: when the cells ran dry, the Keeper's orders for her [(their clock time, to, why, prio)] - s
    from the start -, the lit pens, and whether she is out of the cradle."""
    H, hive, d = bare_hive([("cradle", 1, 0)], lumen=0)
    cr = d[0]
    w = HS.woman(H, "zw_care", seed=7710)
    H.s.npcs.active[w.id] = w
    HS.hold_in(H, hive, cr, w, 0)
    pw = hive["eco"]["power"]
    t0 = H.now()
    pw["failed"] = [True, True, True]
    pw["fail_t"] = [round(t0 - 1.0, 1)] * 3
    pw["bank"] = [0.04, 0.04, 0.04]
    pw["lumen_f"] = 0.0
    sp = ECO.row("cradle")
    ECO._set_lumen(hive, (sp["draw"] + sp["idle"]) * (4.0 / GH) / ECO.CELL_E)
    dry = None
    with Frozen():
        left = 30.0
        while left > 1e-9:
            step = min(dt, left)
            H.s.clock.t += step
            beat2.run(H, hive, step, H.now())
            if dry is None and pw.get("dry_t") is not None:
                dry = round(pw["dry_t"] - t0, 2)
            left -= step
    lit = {p["id"] for p in hive["pens"] if int(p.get("deck", 1)) - 1 < 0}     # (the surface pens: always lit)
    orders = [(round(_num(o.get("t")) - t0, 1), o.get("to"), o.get("why"), o.get("prio"))
              for o in hive.get("orders") or () if isinstance(o, dict) and o.get("id") == w.id]
    return dry, orders, lit, w.id not in (cr["occ"] or ())


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return float("nan")


@guarded
def sec_orders():
    print("-- Z9 past the care reserve: the Keeper's order at the dry time, every lit pen full, who keeps her place")
    grace = -1.0 + ECO.DARK_GRACE_H * GH
    got = {dt: dry_order_case(dt) for dt in (1.0, 20.0, 120.0)}
    ok = True
    for dt, (dry, orders, lit, out) in got.items():
        ok = ok and dry is not None and dry < grace - 2.0 and out and len(orders) == 1 \
            and abs(orders[0][0] - dry) <= 0.15 and orders[0][2] == "dark" and orders[0][3] == 3 \
            and str(orders[0][1]).startswith("pen:") and orders[0][1][4:] in lit
    check(ok, "Z9: a care kind's woman in the world on a dark deck whose cells run dry inside its grace (dry %s s in, "
              "the grace out at %.1f s): set down out of the cold cradle with her Keeper's order to a lit pen at the dry "
              "time itself - not at the grace's end - at beats of 1, 20 and 120 s (orders %s)"
          % (sorted(set(v[0] for v in got.values())), grace, {dt: v[1] for dt, v in got.items()}))
    cross = round(120.0 * math.log(0.9 / ECO.COMFORT_HEAT), 2)
    cv = {dt: spring_case(dt, cocoon=True) for dt in (1.0, 20.0, 120.0)}
    check(all(len(v["out"]) == 3 and all(abs(t - cross) <= 0.05 for t in v["out"].values())
              and all(x == "lit pen" for x in v["where"].values()) and v["coc0"] and v["cocoon"] == v["coc0"]
              for v in cv.values()),
          "Z9: past the reserve on the cold dark deck the spring-held ward's women go to lit pens at the crossing (%s) "
          "while the Cocoon beside it keeps its woman (%s held at the end): its warmth is its own shell's, a growth "
          "kind's - neither care nor comfort (a decision routed to WP-21 / WP-23) - so only comfort places let go"
          % ({dt: sorted(set(v["out"].values())) for dt, v in cv.items()},
             {dt: len(v["cocoon"] or ()) for dt, v in cv.items()}))
    fv = {dt: spring_case(dt, world=True, full=True) for dt in (1.0, 20.0, 120.0)}
    ok = all(len(v["orders"]) == 1 and v["orders"][0].get("why") == "dark" and v["orders"][0].get("prio") == 3
             and str(v["orders"][0].get("to", "")).startswith("pen:") and v["orders"][0]["to"][4:] in v["lit"]
             and v["where"].get("zw_world") != "held" for v in fv.values())
    check(ok, "Z9: every pen at its room before the dark: the woman in the world set down out of the cold niche is "
              "still ordered to a lit pen - past its room, warmth before the count (%s; rooms %s)"
          % ({dt: [o.get("to") for o in v["orders"]] for dt, v in fv.items()}, fv[20.0]["rooms"]))


# ====================================================================== Z10 the care reserve as the window stands (D3)
def reserve_case(dt, cells):
    """A woman moved (a pending move, her ETA ~163 s on) from a seat into an empty cradle (a care kind: its care load
    is what the reserve keeps) on a hive drawing its free cells for a non-care deficit (a heavy draw on deck 2, nothing
    generating), `cells` in the battery: the cells after 240 clock s at beats of dt, her ETA (s from the start), the
    reserve as the beat ends."""
    H, hive, d = bare_hive([("zx_seat", 1, 1), ("cradle", 2, 0), ("zx_heavy", 2, 1)], lumen=0)
    nid = d[0]["occ"][0]
    hive["eco"]["power"]["lumen_f"] = 0.0
    ECO._set_lumen(hive, cells)
    t0 = H.now()
    m = BG.move(H, hive, nid, d[1]["id"], why="z10", now=t0)
    eta = round(m["eta"] - t0, 2) if isinstance(m, dict) else None
    with Frozen():
        left = 240.0
        while left > 1e-9:
            step = min(dt, left)
            H.s.clock.t += step
            beat2.run(H, hive, step, H.now())
            left -= step
    return round(ECO.lumen_total(hive), 4), eta, round(hive["eco"]["power"]["reserve"], 4), nid in (d[1]["occ"] or ())


@guarded
def sec_reserve():
    print("-- Z10 the care reserve as the window stands: her care counts from the moment she is in the care place")
    got = {c: {dt: reserve_case(dt, c) for dt in (1.0, 20.0, 120.0)} for c in (7.0, 9.5)}
    ok = all(all(v[3] and v[1] is not None for v in g.values()) and max(v[0] for v in g.values()) -
             min(v[0] for v in g.values()) <= 2e-3 and min(v[2] for v in g.values()) > 0.5 for g in got.values())
    check(ok, "Z10: a woman moved into an empty cradle (her ETA %s s on) while the battery's free cells feed a non-care "
              "deficit: the other discharge stops at the reserve her care adds from her ETA, not from the beat's start "
              "and not never - the cells left after 240 s the same at beats of 1, 20 and 120 s, from 7 cells (they "
              "reach the reserve before she comes) and from 9.5 (after): %s"
          % (got[7.0][1.0][1], {c: {dt: v[0] for dt, v in g.items()} for c, g in got.items()}))


# ====================================================================== Z7 the stocks' demand over the beat (a)
def eat_case(dt, mode):
    """The salt a stock eater takes over 240 clock s at beats of dt.  mode "land": a woman moved (a pending move, her
    ETA 199 s on) from a seat that eats nothing into an eater that needs no power, the trunk full; mode "shed": a
    powered shed-1 eater held on deck 1 whose bank falls from 0.31 (nothing generating, no cells): it idles from the
    moment the deck crosses into SHED.  Returns (salt taken, her ETA or the crossing's clock time, s from the start)."""
    if mode == "land":
        H, hive, d = bare_hive([("zx_saltgen", 3, 0), ("zx_seat", 1, 1), ("zx_salter", 3, 0)], lumen=30)
        nid = d[1]["occ"][0]
        t0 = H.now()
        m = BG.move(H, hive, nid, d[2]["id"], why="z7", now=t0)
        when = round(m["eta"] - t0, 2) if isinstance(m, dict) else None
    elif mode == "leave":                               # (her tone weighs what the eater eats: x0.94)
        H, hive, d = bare_hive([("zx_saltgen", 3, 0), ("zx_seat", 1, 0), ("zx_tonesalt", 3, 1)], lumen=30)
        nid = d[2]["occ"][0]
        t0 = H.now()
        m = BG.move(H, hive, nid, d[1]["id"], why="z7", now=t0)
        when = round(m["eta"] - t0, 2) if isinstance(m, dict) else None
    else:
        H, hive, d = bare_hive([("zx_knitsalt", 1, 1)], lumen=0)
        hive["eco"]["power"]["bank"] = [0.31, 1.0, 1.0]
        hive["eco"]["power"]["lumen_f"] = 0.0
        t0 = H.now()
        when = None
    hive["eco"]["stock"]["salt"] = 9.0                  # (under its cap of 10: nothing spilled)
    with Frozen():
        left = 240.0
        while left > 1e-9:
            step = min(dt, left)
            H.s.clock.t += step
            beat2.run(H, hive, step, H.now())
            if mode == "shed" and when is None and hive["eco"]["power"]["band"][0] == "shed":
                when = "shed"
            left -= step
    return round(9.0 - hive["eco"]["stock"]["salt"], 4), when


def gel_case(dt):
    """A woman held in a frame (a powered, fed kind) on deck 1 whose bank falls from 0.16 into RELEASE (nothing
    generating, no cells), 240 clock s at beats of dt: the gel used (the care draw of the held in a fed kind) and when
    RELEASE let her go (clock s from the start)."""
    H, hive, d = bare_hive([("frame", 1, 1)], lumen=0)
    hive["eco"]["power"]["bank"] = [0.16, 1.0, 1.0]
    hive["eco"]["power"]["lumen_f"] = 0.0
    hive["eco"]["stock"]["gel"] = 8.0
    used0 = hive["eco"]["stats"]["used"].get("gel", 0.0)
    t0 = H.now()
    when = None
    with Frozen():
        left = 240.0
        while left > 1e-9:
            step = min(dt, left)
            H.s.clock.t += step
            sm = beat2.run(H, hive, step, H.now()) or {}
            for nid, t in (sm.get("out") or {}).items():
                when = round(t - t0, 2) if when is None else when
            left -= step
    return round(hive["eco"]["stats"]["used"].get("gel", 0.0) - used0, 5), when


@guarded
def sec_demand():
    print("-- Z7 the stocks' demand over the beat being settled: who was where, and while her deck let her work")
    land = {dt: eat_case(dt, "land") for dt in (1.0, 20.0, 120.0)}
    eta = land[1.0][1]
    want = 3.0 * (240.0 - eta) / GH if eta is not None else None
    check(want is not None and all(abs(v[0] - want) <= 1e-3 for v in land.values()),
          "Z7: a woman moved into a salt eater (her ETA %.0f s on): the salt taken over 240 s is 3.0 a game hour for the "
          "%.0f s she was there - %.3f - at beats of 1, 20 and 120 s alike (%s): never charged from the beat's start"
          % (eta or -1, 240.0 - (eta or 0), want or -1, {dt: v[0] for dt, v in land.items()}))
    lv = {dt: eat_case(dt, "leave") for dt in (1.0, 20.0, 120.0)}
    eta = lv[1.0][1]
    tone = ECO._tone_f("zx_tonesalt", {})
    want = 1.0 * tone * (eta or 0.0) / GH                  # (1.0 salt a game hour: well within the 9 in store)
    check(eta is not None and all(abs(v[0] - want) <= 1e-3 for v in lv.values()),
          "Z7: the woman in a salt eater (its units by her tone, x%.2f) moved out (her ETA %.0f s on): it eats until "
          "she goes, by her units - %.3f - at beats of 1, 20 and 120 s alike (%s): a place emptied within the beat eats "
          "for her hours there by her own units" % (tone, eta or -1, want, {dt: v[0] for dt, v in lv.items()}))
    cross = 0.01 / ((ECO.BASE["small"] + 0.05) * GH / ECO.TAU_P) * GH       # (0.31 -> 0.30 at 0.1 pu short)
    want = 3.0 * cross / GH
    shed = {dt: eat_case(dt, "shed") for dt in (1.0, 20.0, 120.0)}
    gel = {dt: gel_case(dt) for dt in (1.0, 20.0, 120.0)}
    t_rel = gel[1.0][1]
    want_g = ECO.GEL_FED * (t_rel or 0.0) / GH
    check(t_rel is not None and all(v[1] is not None and abs(v[1] - t_rel) <= 0.1 and abs(v[0] - want_g) <= 2e-4
                                    for v in gel.values()),
          "Z7: a woman held in a fed kind let go by RELEASE %.2f s in: the gel her care drew is hers for those seconds "
          "alone - %.4f - at beats of 1, 20 and 120 s alike (%s): the care draws' heads over the beat, not at its end"
          % (t_rel or -1, want_g, {dt: v for dt, v in gel.items()}))
    check(all(v[1] == "shed" and abs(v[0] - want) <= 5e-3 for v in shed.values()),     # (5e-3: 0.08 s - the bank is
          # published to 6 places each beat, and 1 s beats read it back 30 times before the crossing)
          "Z7: a powered shed-1 salt eater on a deck falling into SHED %.1f s in: salt for those %.1f s alone - %.3f - "
          "at beats of 1, 20 and 120 s alike (%s): idle from the crossing, not for the whole beat by its end"
          % (cross, cross, want, {dt: v[0] for dt, v in shed.items()}))


# ====================================================================== Z8 the settle's own makes over the beat (a)
def make_case(dt, kind, res, mode):
    """What a maker made of res (eco stats "made") over 240 clock s at beats of dt.  mode "land": a woman moved (a
    pending move, her ETA ~199 s on) from a seat that makes nothing into the maker, which needs no power; "leave": the
    woman in the maker moved to that seat (she makes until her ETA); "bank": the maker is powered, held on deck 1, whose
    bank falls from 0.31 (shed 1: idle from the moment it crosses into SHED) or from 0.5 (shed 3: it works on, at the
    bank / 0.6 as the bank falls), nothing generating and no cells.  Returns (made, her ETA in s from the start or
    None)."""
    if mode in ("land", "leave"):
        land = mode == "land"
        H, hive, d = bare_hive([("zx_saltgen", 3, 0), ("zx_seat", 1, 1 if land else 0), (kind, 3, 0 if land else 1)],
                               lumen=30)
        frm, to = (d[1], d[2]) if land else (d[2], d[1])
        nid = frm["occ"][0]
        t0 = H.now()
        m = BG.move(H, hive, nid, to["id"], why="z8", now=t0)
        when = round(m["eta"] - t0, 2) if isinstance(m, dict) else None
    else:
        H, hive, d = bare_hive([(kind, 1, 1)], lumen=0)
        hive["eco"]["power"]["bank"] = [0.31 if kind == "zx_knitcharge" else 0.5, 1.0, 1.0]
        hive["eco"]["power"]["lumen_f"] = 0.0
        when = None
    L = hive["eco"]["line"]
    if res in L and res != "water":
        L[res] = 0.0                                    # (room to fill: a stored line stops at 1)
    hive["eco"]["water_u"] = 0.0                        # (room to fill: the cisterns' cap)
    made0 = hive["eco"]["stats"]["made"].get(res, 0.0)
    with Frozen():
        left = 240.0
        while left > 1e-9:
            step = min(dt, left)
            H.s.clock.t += step
            beat2.run(H, hive, step, H.now())
            left -= step
    return round(hive["eco"]["stats"]["made"].get(res, 0.0) - made0, 4), when


def cradle_make_case(dt, secs_cells=100.0):
    """A woman held in a cradle (a care kind: it works as its care is fed) on deck 1 whose bank stands at 0.9 with
    nothing generating, and cells for secs_cells clock s of the cradle's care draw (None: plenty): the resin it made
    (eco stats "made") over 240 clock s at beats of dt, and when the cells ran dry (s from the start)."""
    H, hive, d = bare_hive([("cradle", 1, 1)], lumen=0)
    pw = hive["eco"]["power"]
    pw["bank"] = [0.9, 0.9, 0.9]
    pw["lumen_f"] = 0.0
    sp = ECO.row("cradle")
    ECO._set_lumen(hive, 20.0 if secs_cells is None else (sp["draw"] + sp["idle"]) * (secs_cells / GH) / ECO.CELL_E)
    made0 = hive["eco"]["stats"]["made"].get("resin", 0.0)
    t0 = H.now()
    dry = None
    with Frozen():
        left = 240.0
        while left > 1e-9:
            step = min(dt, left)
            H.s.clock.t += step
            beat2.run(H, hive, step, H.now())
            if dry is None and pw.get("dry_t") is not None:
                dry = round(pw["dry_t"] - t0, 2)
            left -= step
    return round(hive["eco"]["stats"]["made"].get("resin", 0.0) - made0, 5), dry


@guarded
def sec_makes():
    print("-- Z8 the settle's own makes over the beat being settled: who was where, what her deck's power let her do")
    for kind, res, r in (("zx_charger", "charge", 0.5), ("zx_sapper", "sap", 0.5), ("zx_yoke", "water", 5.0)):
        got = {dt: make_case(dt, kind, res, "land") for dt in (1.0, 20.0, 120.0)}
        eta = got[1.0][1]
        want = r * (240.0 - eta) / GH if eta is not None else None
        check(want is not None and all(abs(v[0] - want) <= 1e-3 * max(1.0, r) for v in got.values()),
              "Z8: a woman moved into a maker of %s (her ETA %.0f s on): it makes %.1f a game hour for the %.0f s she "
              "was there - %.3f - at beats of 1, 20 and 120 s alike (%s): never from the beat's start"
              % (res, eta or -1, r, 240.0 - (eta or 0), want or -1, {dt: v[0] for dt, v in got.items()}))
    lv = {dt: make_case(dt, "zx_tonecharge", "charge", "leave") for dt in (1.0, 20.0, 120.0)}
    eta = lv[1.0][1]
    tone = ECO._tone_f("zx_tonecharge", {})                 # (her tone factor: the place's per-head units)
    want = 0.5 * tone * (eta or 0.0) / GH
    check(eta is not None and all(abs(v[0] - want) <= 1e-3 for v in lv.values()),
          "Z8: the woman in a maker of charge (its units by her tone, x%.2f) moved out (her ETA %.0f s on): it makes "
          "until she goes, by her units - %.3f - at beats of 1, 20 and 120 s alike (%s): a place emptied within the beat "
          "makes for her hours there" % (tone, eta or -1, want, {dt: v[0] for dt, v in lv.items()}))
    k = (ECO.BASE["small"] + 0.05) / ECO.TAU_P              # (the bank's fall a clock s: the base load and her draw)
    cross = 0.01 / k                                        # (0.31 -> 0.30: SHED)
    want_s = 0.5 * cross / GH * ((0.31 + 0.30) / 2.0 / 0.6)
    sh = {dt: make_case(dt, "zx_knitcharge", "charge", "bank") for dt in (1.0, 20.0, 120.0)}
    check(all(abs(v[0] - want_s) <= 1e-3 for v in sh.values()),
          "Z8: a powered shed-1 maker of charge on a deck falling into SHED %.1f s in: it makes until the crossing at "
          "the bank / 0.6 - %.4f - at beats of 1, 20 and 120 s alike (%s): idle from the crossing, never by the beat's "
          "end for all of it" % (cross, want_s, {dt: v[0] for dt, v in sh.items()}))
    full = cradle_make_case(20.0, None)[0]                 # (its care fed all along: the resin of 240 s)
    cv = {dt: cradle_make_case(dt) for dt in (1.0, 20.0, 120.0)}
    t_dry = cv[1.0][1]
    want_c = full * (t_dry or 0.0) / 240.0
    check(t_dry is not None and full > 0 and all(v[1] is not None and abs(v[1] - t_dry) <= 0.1
                                                 and abs(v[0] - want_c) <= 2e-4 for v in cv.values()),
          "Z8: a cradle (a care kind: it works as its care is fed) on a lit deck with nothing generating and cells for "
          "%.0f s of its care: resin for those seconds alone - %.4f of %.4f for 240 s fed - at beats of 1, 20 and 120 s "
          "alike (%s): a care kind's make by its care fed at its clock times, not by its bank"
          % (t_dry or -1, want_c, full, {dt: v for dt, v in cv.items()}))
    b1 = 0.5 - k * 240.0
    want_d = 0.5 * 240.0 / GH * ((0.5 + b1) / 2.0 / 0.6)
    dm = {dt: make_case(dt, "zx_dimcharge", "charge", "bank") for dt in (1.0, 20.0, 120.0)}
    check(all(abs(v[0] - want_d) <= 1e-3 for v in dm.values()),
          "Z8: a powered maker of charge on a deck whose bank falls through DIM from 0.5 to %.3f: it makes at the bank "
          "/ 0.6 as it falls - %.4f - at beats of 1, 20 and 120 s alike (%s): the power factor over the beat, not the "
          "end's"
          % (b1, want_d, {dt: v[0] for dt, v in dm.items()}))


# ====================================================================== Z4 the belts and the goods in transit (f)
@guarded
def sec_logi():
    print("-- Z4 the belts' speed in the levels message; the goods in transit in the need vector")
    from sentient.hollow import logistics as LG
    H, hive, d = bare_hive([("zx_gen", 3, 0), ("berth", 1, 1)])
    L = hive["eco"]["line"]
    got = []
    for tq, rh in ((0.8, 0.6), (0.31, 1.0), (0.29, 1.0)):
        L["torque"], L["rhythm"] = tq, rh
        got.append((tq, rh, ECO.levels_msg(hive)["belt"], round(LG.belt_speed(hive), 3)))
    check(all(abs(b - s) <= 0.025 + 1e-9 for _, _, b, s in got) and got[2][2] == 0.0 and got[0][2] > got[1][2] > 0.0,
          "Z4: levels_msg's belt follows logistics.belt_speed - torque with the Lung's rhythm, 0 under torque 0.3 - "
          "(torque, rhythm, belt, belt_speed) %s" % got)
    H2, hive2, ids2 = plan_hive(n=6)
    hive2["eco"]["stock"]["plates"] = 0.0
    n0 = ECO.needs(H2, hive2).get("plates")
    lg = LG._st(hive2)
    lg["gullet"][1]["n"]["plates"] = 4.0
    n1 = ECO.needs(H2, hive2).get("plates")
    T = ECO._targets(hive2, ECO.occupancy(H2, hive2))["plates"]
    check(n0 is not None and n1 is not None and abs((n0 - n1) - 0.8 * 4.0 / T) < 1e-3,
          "Z4: goods waiting in a gullet count in the need vector's pipe (plates need %.3f -> %.3f: 0.8 x 4 of a "
          "target of %.1f)" % (n0, n1, T))


# ====================================================================== main
def main():
    t0 = time.time()
    from sentient.core import errors
    nerr = len(errors._seen)
    register()
    try:
        for sec in (sec_scope, sec_clock, sec_warmth, sec_shed, sec_spring, sec_orders, sec_reserve, sec_demand,
                    sec_makes, sec_logi):
            sec()
    finally:
        forget()
    check(len(errors._seen) == nerr, "nothing went wrong (%s)" % list(errors._seen)[nerr:][:2])
    dt = time.time() - t0
    check(dt < 20.0, "the suite ran in %.2f s (< 20 s)" % dt)
    if FAILS:
        print("\n%d FAILED" % len(FAILS))
        for f in FAILS:
            print("  - " + f)
        sys.exit(1)
    print("\nALL OK")


if __name__ == "__main__":
    main()
