"""What the ledger does, measured on stand-ins (read only; run from a tree's root): facts for docs/hollow.md's "Lines"
bullet and its paragraph on the kept device tables.

  lines()     each instantaneous line 120 clock s after someone lands in its maker 30 s in (temper: the alarm raised
              30 s in), at beats of 1, 20 and 120 s, beside what "its target read as the beat ends, moved toward from
              the beat's start" gives in the 120 s beat
  unmade()    each line a game day on in a hive where no device makes it
  reads()     the clock times within one 120 s beat at which the heat target is read
  dropped()   whether a dropped hive's kept device table is let go: never beaten, settled only, beaten by beat2
"""
import gc
import math
import os
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import hollowstand as HS                                    # noqa: E402
import test_hollow_econz as Z                               # noqa: E402  (its stand-in helpers; nothing runs on import)
from sentient.hollow import background as BG                # noqa: E402
from sentient.hollow import beat2                           # noqa: E402
from sentient.hollow import economy as ECO                  # noqa: E402

KINDS = {
    "zy_torque": dict(slots=1, deck=(3,), shed=None, needs_power=False, makes={"torque": 0.9}),
    "zy_rhythm": dict(slots=4, deck=(3,), shed=None, needs_power=False, makes={"rhythm": 1.0}),
    "zy_heart": dict(slots=1, deck=(3,), shed=None, needs_power=False, makes={"flow": 1.0, "temper": 1.0}),
    "zy_nerve": dict(slots=1, deck=(3,), shed=None, needs_power=False, makes={"nerve": 1.0}),
    "zy_calm": dict(slots=1, deck=(3,), shed=None, needs_power=False, makes={"calm": 0.9}),
}
# (the economy suite's own stand-in of the String, tests/test_hollow_economy.py)
KINDS["galvanic"] = dict(slots=4, deck=(3,), shed=None, draw=0.0, makes={"power": 0.075, "heat": 0.05},
                         eats={"salt": 0.02, "water": 0.1}, stores={"lumen": 20.0}, mult=("rhythm", "grip"))
LINES = ("torque", "rhythm", "flow", "temper", "nerve", "calm", "heat")


def setup():
    Z.register()
    for k, row in KINDS.items():
        HS.standin_kind(k, **row)


def teardown():
    for k in KINDS:
        HS.forget_kind(k)
    Z.forget()


def _get(hive, line, d):
    v = hive["eco"]["line"][line]
    return float(v[d] if isinstance(v, list) else v)


def _beats(H, hive, secs, dt, at=None, fn=None):
    """secs of beats of dt; fn called when the clock reaches `at` (with a beat longer than that: before its settle, as
    an event inside the beat stands in the record when the beat is settled)."""
    left, t = float(secs), 0.0
    while left > 1e-9:
        step = min(dt, left)
        if fn is not None and t + step > at - 1e-9 and (t >= at - 1e-9 or t + step > at + 1e-9):
            fn()
            fn = None
        H.s.clock.t += step
        beat2.run(H, hive, step, H.now())
        t += step
        left -= step


def line_case(line, dt):
    """(the line at the start, 120 s on)."""
    if line == "temper":
        H, hive, d = Z.bare_hive([("zy_heart", 3, 1)])
        x0 = _get(hive, line, 0)

        def raise_alarm():
            hive["alarm"] = 1.0
        with Z.Frozen():
            _beats(H, hive, 120.0, dt, 30.0, raise_alarm)
        return x0, _get(hive, line, 0)
    if line == "heat":
        H, hive, d = Z.bare_hive([("zx_furnace", 2, 0), ("zx_warm", 2, 1), ("zx_seat", 1, 1)])
        dk = 1
    elif line == "rhythm":
        H, hive, d = Z.bare_hive([("zy_rhythm", 3, 3), ("zx_warm", 2, 0), ("zx_seat", 1, 1)])
        d[0]["slots"] = 4
        while len(d[0]["occ"]) < 4:
            d[0]["occ"].append(None)
            d[0]["body"].append(list(d[0]["body"][0]))
        dk = 2
    else:
        H, hive, d = Z.bare_hive([("zy_heart" if line == "flow" else "zy_" + line, 3, 0), ("zx_warm", 2, 0),
                                  ("zx_seat", 1, 1)])
        dk = 2
    maker, _, seat = d
    x0 = _get(hive, line, dk)
    nid = next(o for o in seat["occ"] if o)
    t0 = H.now()
    m = BG.move(H, hive, nid, maker["id"], why="docz", now=t0)
    assert isinstance(m, dict), (line, m)
    m["eta"] = round(t0 + 30.0, 1)
    with Z.Frozen():
        _beats(H, hive, 120.0, dt)
    assert nid in maker["occ"], (line, "she did not land")
    return x0, _get(hive, line, dk)


def want_of(line):
    """The line's target once she is there: one beat of a game day (10 time constants of the slowest), which ends on it."""
    if line == "temper":
        return 0.2 + 0.8 * 1.0 / 2.0
    dk = 1 if line == "heat" else 2
    kind = {"heat": "zx_furnace", "flow": "zy_heart"}.get(line, "zy_" + line)
    H, hive, d = Z.bare_hive([(kind, 2 if line == "heat" else 3, 4 if line == "rhythm" else 1),
                              ("zx_warm", 2, 1 if line == "heat" else 0), ("zx_seat", 1, 0)])
    with Z.Frozen():
        _beats(H, hive, ECO.GAME_DAY, ECO.GAME_DAY)
    return _get(hive, line, dk)


def lines():
    out = {}
    for line in LINES:
        got = {dt: line_case(line, dt) for dt in (1.0, 20.0, 120.0)}
        x0 = got[120.0][0]
        want = want_of(line)
        tau = ECO.TAU[line]
        rule = x0 + (want - x0) * (1.0 - math.exp(-120.0 / tau))           # (read as the beat ends, moved from its start)
        out[line] = {"x0": x0, "want": want, "tau": tau, "got": {dt: v[1] for dt, v in got.items()}, "rule": rule}
    return out


def unmade():
    """Each line a game day on where no device makes it: nobody anywhere; and with a woman in a kind that needs heat."""
    out = {}
    for name, devs in (("empty", [("berth", 1, 0), ("berth", 2, 0), ("berth", 3, 0)]),
                       ("a cradle in use on deck 2", [("berth", 1, 0), ("cradle", 2, 1), ("berth", 3, 0)])):
        H, hive, d = Z.bare_hive(devs, lumen=400)
        with Z.Frozen():
            _beats(H, hive, ECO.GAME_DAY, 20.0)
        out[name] = {k: ([round(x, 4) for x in v] if isinstance(v, list) else round(v, 4))
                     for k, v in hive["eco"]["line"].items()}
    return out


def brine(coil):
    """The brine line a game day on where no device makes it, with and without a String built (nobody in it)."""
    H, hive, d = Z.bare_hive([("berth", 1, 0), ("berth", 3, 0)] + ([("galvanic", 3, 0)] if coil else []), lumen=400)
    with Z.Frozen():
        _beats(H, hive, ECO.GAME_DAY, 20.0)
    return _get(hive, "brine", 0)


def temper():
    """The temper line a game day on: {(alarm held at, women in the Heart): value} - what it follows."""
    out = {}
    for alarm in (0.0, 1.0):
        for n in (0, 1):
            H, hive, d = Z.bare_hive([("zy_heart", 3, n), ("berth", 1, 0)], lumen=400)
            with Z.Frozen():
                for _ in range(60):
                    hive["alarm"] = alarm
                    H.s.clock.t += 20.0
                    ECO.settle(H, hive, 20.0, H.now())
            out[(alarm, n)] = round(_get(hive, "temper", 0), 3)
    return out


def callers():
    """Every call in sentient/ that lets the kept tables or the background's records go (none on this trunk): real calls,
    not the docstrings that speak of them."""
    import ast
    out = []
    for r, _, fs in os.walk(os.path.join(ROOT, "sentient")):
        for f in fs:
            if not f.endswith(".py"):
                continue
            p = os.path.join(r, f)
            src = open(p, encoding="utf-8").read()
            if "forget(" not in src and "_IOQ" not in src and "_BUD" not in src:
                continue
            for n in ast.walk(ast.parse(src)):
                hit = False
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute):
                    v = n.func.value
                    name = v.id if isinstance(v, ast.Name) else v.attr if isinstance(v, ast.Attribute) else ""
                    hit = (n.func.attr == "forget" and name in ("economy", "ECO", "E", "background", "BG")) or (
                        n.func.attr in ("clear", "pop", "popitem") and name in ("_IOQ", "_BUD"))
                elif isinstance(n, ast.Delete):
                    hit = any(isinstance(x, ast.Name) and x.id in ("_IOQ", "_BUD") for y in n.targets for x in ast.walk(y))
                if hit:
                    out.append("%s:%d" % (os.path.relpath(p, ROOT), n.lineno))
    return sorted(out)


def broken():
    """{line: (as it stood, a game day after its only maker broke, a game day with that maker whole and empty)}."""
    out = {}
    for line, kind in (("torque", "zy_torque"), ("flow", "zy_heart"), ("sap", "zx_sapper"), ("charge", "zx_charger")):
        got = []
        for brk in (True, False):
            H, hive, d = Z.bare_hive([(kind, 3, 0), ("berth", 1, 0)], lumen=400)
            d[0]["broken"] = brk
            x0 = _get(hive, line, 0)
            with Z.Frozen():
                _beats(H, hive, ECO.GAME_DAY, 20.0)
            got.append(round(_get(hive, line, 0), 4))
        out[line] = (round(x0, 4), got[0], got[1])
    return out


def reads(kind="dynamo", walkers=3):
    """The clock times (s into one 120 s beat) at which the window reads the heat target: a wheel at work (its turns), a
    woman landing in a kind that needs heat at 30 s, one landing in a kind that has nothing to do with heat at 50 s."""
    H, hive, d = Z.bare_hive([(kind, 3, walkers), ("zx_warm", 2, 0), ("zx_seat", 1, 1), ("zx_seat", 1, 1), ("berth", 2, 0)],
                             lumen=100)
    t0 = H.now()
    for seat, to, eta in ((d[2], d[1], 30.0), (d[3], d[4], 50.0)):
        nid = next(o for o in seat["occ"] if o)
        m = BG.move(H, hive, nid, to["id"], why="docz", now=t0)
        assert isinstance(m, dict), m
        m["eta"] = round(t0 + eta, 1)
    times, hsum = [], ECO._Window._hsum

    def logged(self):
        times.append(round(self.t - self.t0, 2))
        return hsum(self)
    ECO._Window._hsum = logged
    try:
        with Z.Frozen():
            _beats(H, hive, 120.0, 120.0)
    finally:
        ECO._Window._hsum = hsum
    return times


def _kept(hid):
    return any((ent[0] or {}).get("id") == hid for ent in ECO._TABS.values())


def dropped(how):
    """A hive read, then dropped by everything that holds it as the game does; another hive's table built after it.
    Returns (its table is still kept, the background still holds its record, ... after economy.forget(), ... and after
    the queue and the budget are cleared too and one more table built)."""
    ECO.forget()
    for t in (BG._IOQ, BG._BUD, BG._ORD):
        t.clear()
    H = HS.stand_h()
    hive = HS.v2_hive(H, hid="gone")
    if how == "beat2":
        for _ in range(3):
            H.s.clock.t += 20.0
            beat2.run(H, hive, 20.0, H.now())
    elif how == "settle":
        H.s.clock.t += 20.0
        ECO.settle(H, hive, 20.0, H.now())
    else:
        ECO.cap_of(hive, "salt")
    H.hives.clear()                                         # (as the game drops hives: the world unloaded, its manager
    del H, hive                                             #  and its hive table gone; no hive is ever removed alone)
    gc.collect()

    def other(hid):
        h = HS.stand_h()
        hv = HS.v2_hive(h, hid=hid)
        ECO.cap_of(hv, "salt")
        return h
    keep = [other("next")]
    a = (_kept("gone"), "gone" in BG._IOQ or "gone" in BG._BUD)
    ECO.forget()
    b = (_kept("gone"), "gone" in BG._IOQ or "gone" in BG._BUD)
    # as a reload of the same world: the same hive id, a new record beaten once
    ECO.forget()
    def marked():
        return (any(ent[0].get("docz") for ent in ECO._TABS.values()),
                any(bool((e or {}).get("hive", {}).get("docz")) for e in BG._IOQ.values())
                or any(bool(e[3].get("docz")) for e in BG._BUD.values()))
    if how == "beat2" and (BG._IOQ.get("gone") or {}).get("hive") is not None:
        old = BG._IOQ["gone"]
        rec = old["hive"]
        rec["docz"] = True
        with ECO.scope(rec):
            ECO._tab(rec)
        del old, rec
        H2 = HS.stand_h()
        hv2 = HS.v2_hive(H2, hid="gone")
        keep.append(H2)
        H2.s.clock.t += 20.0
        n0 = marked()
        beat2.run(H2, hv2, 20.0, H2.now())
        gc.collect()
        keep.append(other("third"))
        n1 = marked()
        c = (n0, n1)
    else:
        c = None
    return a, b, c


if __name__ == "__main__":
    setup()
    try:
        print("each instantaneous line 120 s after someone lands 30 s in (temper: the alarm raised 30 s in)")
        for k, v in lines().items():
            print("  %-7s from %.4f to %.4f, tau %3.0f: beats of 1 s %.5f, 20 s %.5f, 120 s %.5f | read as the beat ends, from its start: %.5f"
                  % (k, v["x0"], v["want"], v["tau"], v["got"][1.0], v["got"][20.0], v["got"][120.0], v["rule"]))
        print("no device makes it, a game day on (founding values %s)" % ECO.LINE0)
        for k, v in unmade().items():
            print("  %s: %s" % (k, v))
        print("brine a game day on, no maker: %.4f; a String built: %.4f" % (brine(False), brine(True)))
        print("a line whose only maker is broken (before, a day after, with it whole and empty):", broken())
        print("the heat target read at (s into one 120 s beat):", reads())
        print("a dropped hive's kept table: (still kept, still held by the background) after another table is built; "
              "after forget(); a reload under the same id: tables of that id before / after its first beat")
        for how in ("read only", "settle", "beat2"):
            print("  %-9s %s" % (how, dropped(how)))
    finally:
        teardown()
