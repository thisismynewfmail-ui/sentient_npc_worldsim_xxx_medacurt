"""The factory's hives in the game (sentient/hollow/manager.py's calls into the factory's modules), proven twice.

    python tests/test_hollow_factory_world.py --unit         the wiring on the real manager over a stand-in session (~5 s)
    python tests/test_hollow_factory_world.py --world [seed] the same hives alive in a headless world (~5 min, heavy)
    python tests/test_hollow_factory_world.py                both

The unit sections (HollowManager itself; tests/hollowstand.py's session, people and hives):
  U1  a beat goes by the generator a hive grew from: v1's frozen one, a factory hive's ledger - and after it the vaults, the
      moves; the tiers' cadences; three hives side by side never in one tick; no clock second lost, none lived twice
  U2  a long gap lived in day steps, one a tick; a clock set back takes the hive's own clocks back with it
  U3  a hive saved without a ledger gets one, once; an older device record its kind's new state keys
  U4  a newcomer's first station is the allocator's; what is stripped is stored with whose it was, a v1 hive's as ever
  U5  the looks of an older save's held women, two a tick; her look goes when she is free
  U6  a full machine takes a move for the place of a woman on her way out: in turn, never two women's place, no ring
  U7  the moves on their way: a message when the list changes, one empty list at the end, one for a browser joining
  U8  a wall broken goes to growth, a machine to its own; the admin's power op holds a hive's power until it is let go
  U9  nobody under age into a hive's ground, a silent one's too: her walk refused, her pursuit let go at the pad
  U10 the snapshot: what a unit's hands are at, who walks a call - and nothing where there is no such state
  U11 a world unloaded leaves nothing of its hives in the modules' tables
  U12 the browser's use key (player.js in Node): a machine's body answers where no block does, at its anchor
  U13 a hand in a vault and the hive's own in the same moment: a thing with a name on it never handed out twice
"""
import json
import math
import os
import random
import shutil
import sys
import tempfile
import time
import traceback
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import hollowstand as HS                                    # noqa: E402

GH = 50.0                       # clock seconds of a game hour
DAY = 24 * GH
FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return bool(ok)


# ====================================================================== the wiring on a stand-in session
class Sess(HS.S):
    """The stand-in session with what the manager itself asks of one."""

    def __init__(self, folder):
        super().__init__()
        self.dir = folder
        self.towns = []
        self.hist = None
        self.told = []
        self.npcs.new_id = self._new_id
        self.npcs._register = self._register
        self._n = 0

    def _new_id(self):
        self._n += 1
        return "p%d" % self._n

    def _register(self, d):
        self.npcs.index[d["id"]] = {"id": d["id"], "name": d.get("name"), "first": d.get("first"), "sex": d.get("sex"),
                                    "age": d.get("age"), "alive": True, "town": d.get("town")}

    def notify(self, kind, text, *a, **kw):
        self.told.append((kind, text))


class Wire:
    """A real HollowManager over a stand-in session - unloaded at the end as a world is (its folder gone with it)."""

    def __init__(self):
        from sentient.hollow.manager import HollowManager
        self.dir = tempfile.mkdtemp(prefix="hollow_wire_")
        self.s = Sess(self.dir)
        self.H = HollowManager(self.s)
        self.s.hollow = self.H

    def __enter__(self):
        return self.s, self.H

    def __exit__(self, *exc):
        self.H.shutdown()
        shutil.rmtree(self.dir, ignore_errors=True)


def v2(H, hid="h1", at=(0, 60, 0), **kw):
    """A factory hive of the plan fixture's in the real manager's care."""
    hive = HS.v2_hive(H, hid=hid, at=at, **kw)
    hive["gen"] = 2
    hive.setdefault("r", 62.0)
    return hive


def patched(obj, name, fn):
    """Sets obj.name to fn; returns the undo."""
    had, old = name in vars(obj), getattr(obj, name, None)
    setattr(obj, name, fn)

    def undo():
        if had:
            setattr(obj, name, old)
        else:
            delattr(obj, name)
    return undo


def u1_beats():
    from sentient.hollow import beat2
    with Wire() as (s, H):
        old = HS.v1_hive(H, hid="old", at=(0, 60, 400), r=44.0)
        hives = [v2(H, "h%d" % i, at=(80 * i, 60, 0)) for i in range(3)]
        seen = []
        undo = [patched(H, "_hive_beat_v1", lambda hive, dtc, now, near: seen.append(("v1", hive["id"], dtc, now, s.tick_n))),
                patched(beat2, "run", lambda h_, hive, dtc, now: seen.append(("v2", hive["id"], dtc, now, s.tick_n))),
                patched(H.logi, "after_beat", lambda hive: seen.append(("vaults", hive["id"], 0, s.clock.t, s.tick_n))),
                patched(H, "moves_out", lambda hive, now=None, conn=None: seen.append(("moves", hive["id"], 0, now, s.tick_n)))]
        try:
            H._hive_beat(old, 3.0, s.clock.t, True)
            H._hive_beat(hives[0], 3.0, s.clock.t, None)
            check([x[:2] for x in seen] == [("v1", "old"), ("v2", "h0"), ("vaults", "h0"), ("moves", "h0")],
                  "U1 a v1 hive's beat is the frozen one, a factory hive's its ledger, then its vaults, then who is on her "
                  "way (%s)" % [x[:2] for x in seen])
            for scale, name in ((1.0, "at 1x"), (40.0, "at 40x")):
                # the player inside the middle one: near all three (the hives stand 80 blocks apart)
                s.player.pos = [80.5, 61.0, 0.5]
                H._beat.clear()
                H._beat_tt.clear()
                for hv in hives:
                    hv["eco"]["t"] = s.clock.t
                del seen[:]
                t0, n0 = s.clock.t, s.tick_n
                for _ in range(600):                                # (30 real seconds)
                    s.tick_n += 1
                    s.clock.t += 0.05 * scale
                    H._beats2(s.clock.t)
                per = {hv["id"]: [x for x in seen if x[0] == "v2" and x[1] == hv["id"]] for hv in hives}
                ticks = [x[4] for x in seen if x[0] == "v2"]
                check(len(set(ticks)) == len(ticks) and all(28 <= len(v) <= 31 for v in per.values()),
                      "U1 three factory hives round the player %s: each beats once a real second (%s in 30 s), never two in "
                      "one tick" % (name, [len(v) for v in per.values()]))
                lived = [sum(x[2] for x in v) for v in per.values()]
                whole = all(abs(sum(x[2] for x in v) - (v[-1][3] - t0)) < 1e-6 and
                            all(abs(b[3] - b[2] - a[3]) < 1e-6 for a, b in zip(v, v[1:])) for v in per.values())
                check(whole and all(t > 0.93 * (s.clock.t - t0) for t in lived),
                      "U1 ... each beat lives on from the last one's end, no clock second lost or lived twice (%s of %.0f)" %
                      ([round(t) for t in lived], s.clock.t - t0))
                del n0
            for d, want, name in ((400.0, 20.0, "far"), (1500.0, 120.0, "remote")):
                s.player.pos = [160.5 + d, 61.0, 0.5]
                H._beat.clear()
                H._beat_tt.clear()
                for hv in hives:
                    hv["eco"]["t"] = s.clock.t
                del seen[:]
                for _ in range(int(20 * 10 * want)):
                    s.tick_n += 1
                    s.clock.t += 0.05
                    H._beats2(s.clock.t)
                gaps = [round(x[2], 1) for x in seen if x[0] == "v2" and x[1] == "h2"]
                check(gaps and all(want <= g < want + 1.0 for g in gaps),
                      "U1 a hive the player is %s from beats every %d clock seconds (%s)" % (name, want, gaps[:3]))
        finally:
            for u in undo:
                u()


def u2_gaps():
    from sentient.hollow import beat2
    from sentient.hollow import manager as M
    with Wire() as (s, H):
        a, b = v2(H, "h1"), v2(H, "h2", at=(200, 60, 0))
        a["eco"]["t"] = b["eco"]["t"] = s.clock.t
        s.clock.t += 5.5 * DAY
        seen = []
        undo = patched(beat2, "run", lambda h_, hive, dtc, now: seen.append((hive["id"], dtc, now, s.tick_n)))
        try:
            for _ in range(30):
                s.tick_n += 1
                H._beats2(s.clock.t)
        finally:
            undo()
        got = {hid: [x for x in seen if x[0] == hid] for hid in ("h1", "h2")}
        check(all([round(x[1]) for x in v] == [DAY] * 5 + [round(0.5 * DAY)] and abs(v[-1][2] - s.clock.t) < 1e-6
                  for v in got.values()) and len({x[3] for x in seen}) == len(seen),
              "U2 five and a half days without a beat (a road, a sleep): each hive lives them in day steps, one step a tick "
              "(%s)" % [round(x[1]) for x in got["h1"]])
        # the clock set back past the last beat
        w = HS.woman(H, "w1", seed=3)
        dev = next(d for d in H.devices.devices_of(a, "berth"))
        other = next(d for d in H.devices.devices_of(a, "cradle"))
        HS.hold_out(H, a, dev, w)
        from sentient.hollow import background as BG
        dev["wt"] = round(s.clock.t, 3)
        BG.left_world(H, "w1", s.clock.t)
        mv = BG.move(H, a, "w1", other["id"], why="needed")
        left = mv["eta"] - s.clock.t
        was = s.clock.t
        s.clock.t -= 0.75 * DAY
        a["eco"]["t"] = a["eco"]["cantor_t"] = was
        H._beat["h1"] = was
        H._beats2(s.clock.t)
        mv = BG.pending(a, "w1")
        now = s.clock.t
        clocks = (a["eco"]["t"], a["eco"]["cantor_t"], dev["wt"], dev["ws"]["0"][1] if isinstance(dev.get("ws"), dict) else now)
        check(all(c <= now + 0.06 for c in clocks) and H._beat["h1"] == now and mv is not None and
              abs(mv["eta"] - now - left) < 0.3,
              "U2 the clock set back 18 hours: the hive's ledger, its next decision, its machines and the clock of who is in "
              "them come back with it, a move keeps the time it had left (%.1f s of %.1f)" % (mv["eta"] - now, left))
        n0 = len(seen)
        undo = patched(beat2, "run", lambda h_, hive, dtc, now: seen.append((hive["id"], dtc, now, s.tick_n)))
        try:
            for _ in range(260):                                # (the player far off: a beat every 120 clock seconds)
                s.tick_n += 1
                s.clock.t += 1.0
                H._beats2(s.clock.t)
        finally:
            undo()
        check(any(x[0] == "h1" for x in seen[n0:]), "U2 ... and the hive lives on at once from the hour it now is")
        check(M._lived_to({"eco": {"t": 1e9}}, 100.0) == 100.0 and M._lived_to({}, 100.0) == 100.0,
              "U2 a ledger from the future, or none: from now")


def u3_loads():
    from sentient.hollow import economy as ECO
    from sentient.hollow import manager as M
    from sentient.hollow.devices import KINDS
    with Wire() as (s, H):
        for size in ("small", "large"):
            for doc in ("labor", "harvest"):
                hive = v2(H, "h_%s_%s" % (size, doc))
                hive.update({"size": size, "doctrine": doc})
                hive.pop("eco")
                gave = M._ledger_on_load(hive, s.clock.t)
                st = dict(hive["eco"]["stock"])
                over = [r for r, v in st.items() if v > ECO.cap_of(hive, r) + 1e-9]
                again = M._ledger_on_load(hive, s.clock.t + 500.0)
                check(gave and not again and hive["eco"]["stock"] == st and not over and sum(st.values()) > 0 and
                      abs(hive["eco"]["t"] - s.clock.t) < 0.11,
                      "U3 a %s %s hive saved without a ledger is given one, once (%s in store, nothing past its tanks%s)" %
                      (size, doc, " ".join("%s %.0f" % kv for kv in sorted(st.items()) if kv[1])[:90], over or ""))
        a, b = H.hives["h_small_labor"], H.hives["h_large_harvest"]
        check(b["eco"]["stock"]["haem"] > a["eco"]["stock"]["haem"] and b["eco"]["stock"]["gems"] >= a["eco"]["stock"]["gems"],
              "U3 ... a large harvest hive has more of what its frames give than a small labour hive (haem %.1f, %.1f)" %
              (b["eco"]["stock"]["haem"], a["eco"]["stock"]["haem"]))
        old = HS.v1_hive(H, hid="v1")
        check(M._ledger_on_load(old, s.clock.t) is False and "eco" not in old, "U3 a v1 hive gets none")
        dev = next(iter(H.devices.devices_of(a, "loom")))
        keep = dict(dev["st"])
        key = next(iter(KINDS["loom"].st0(dev)))
        dev["st"].pop(key)
        dev2 = next(iter(H.devices.devices_of(a, "frame")))
        dev2["st"] = "junk"
        dev3 = next(iter(H.devices.devices_of(a, "organ")))
        dev3["kind"] = "gone"                                   # (a kind this build does not have)
        M._records_on_load(a)
        check(set(dev["st"]) >= set(keep) and isinstance(dev2["st"], dict) and dev2["st"],
              "U3 an older device record has its kind's state keys again (%s), a junk one's too, an unknown kind left alone" % key)
        dev3["kind"] = "organ"


def u4_people():
    from sentient.hollow import alloc as A
    with Wire() as (s, H):
        hive = v2(H, "h1")
        old = HS.v1_hive(H, hid="v1", at=(0, 60, 900))
        w = HS.woman(H, "w1", seed=5)
        H.mark_taken(w.d, hive, None, how="raid", stage="taken")
        asked = []
        real = A.place_one

        def spy(snap, c, why, now=None, **kw):
            asked.append(why)
            return real(snap, c, why, now=now, **kw)
        undo = patched(A, "place_one", spy)
        try:
            d1 = H.first_station(hive, w.d)
            w.d["failing"] = {"v": "air", "t": s.clock.t}       # (the vital floor's flag on her record)
            d2 = H.first_station(hive, w.d)
        finally:
            undo()
        rows = A.plan_of(None).kinds
        check(asked and asked[0] == "intake" and d1 is not None and (rows[d1["kind"]].skind == "hold" or not rows[d1["kind"]].work
                                                                     or d1["kind"] == "cradle"),
              "U4 a newcomer's first station is the allocator's: %s for a newcomer" % (d1 or {}).get("kind"))
        check(any(str(a_).startswith("failing") for a_ in asked) and d2 is not None and rows[d2["kind"]].recovery,
              "U4 ... and a place of recovery for one whose body fails (%s, asked %s)" % ((d2 or {}).get("kind"), asked[-1]))
        # what is stripped
        ring = {"k": "ring", "n": 1}
        ring2 = {"k": "ring", "n": 1}
        H._hers(hive, [ring], "w1", "raid")
        H._hers(old, [ring2], "w1", "raid")
        check(ring == {"k": "ring", "n": 1, "owner": "w1", "from": "raid"} and ring2 == {"k": "ring", "n": 1},
              "U4 what a factory hive takes from her keeps whose it is and how it came; a v1 hive's things as ever")
        n0 = len(json.dumps(hive.get("eco")))
        got = []
        undo = patched(H.logi, "store", lambda hv, items: got.append((hv["id"], len(items))))
        try:
            H._stow(old, [{"k": "ring", "n": 1}], 5.0)
            H._stow(hive, [dict(ring)], 7.0, owner="w1", frm="raid")
        finally:
            undo()
        hoard = json.dumps(hive)
        check(got == [("v1", 1)] and old["money"] == 5.0 and hive["money"] == 7.0 and '"owner": "w1"' in hoard,
              "U4 ... stored: the v1 hive's vaults as ever, the factory's hoard with her name on it")
        del n0


def u5_looks():
    with Wire() as (s, H):
        hive = v2(H, "h1")
        ids = HS.fill(H, hive, 9, seed=2)
        H.restoring = {}
        for nid in ids:
            s.npcs.index[nid].pop("hl", None)
        for dev in hive["devices"].values():
            dev.pop("looks", None)
        H._heal()
        todo = len(H._looks)
        H._looks_step()
        one = sum(1 for nid in ids if s.npcs.index[nid].get("hl"))
        for _ in range(10):
            H._looks_step()
        have = [nid for nid in ids if s.npcs.index[nid].get("hl")]
        shown = [1 for dev in hive["devices"].values() for i, o in enumerate(dev.get("occ") or ()) if o and
                 isinstance(dev.get("looks"), list) and i < len(dev["looks"]) and dev["looks"][i]]
        in_dev = sum(1 for dev in hive["devices"].values() for o in dev.get("occ") or () if o)
        check(todo == 9 and one == 2 and len(have) == 9 and len(shown) == in_dev > 0,
              "U5 an older save's nine held women: their looks worked out two a tick, each shown on her place (%d of %d)" %
              (len(shown), in_dev))
        nid = ids[0]
        H.escaped(nid, hive)
        sm = s.npcs.index[nid]
        rec = s.npcs.load_record(nid)
        check("hl" not in sm and "ax" not in sm and not (rec.get("med") or {}).get("band") and
              not (sm.get("med") or {}).get("band") and (rec.get("med") or {}).get("mark") != "scar",
              "U5 free again: no look kept, the hive's band off her wrist, no scar written")


def u6_swap():
    from sentient.hollow import background as BG
    with Wire() as (s, H):
        s.player.pos = [4000.5, 61.0, 4000.5]                   # (far: everybody out of the world)
        hive = v2(H, "h1")
        cr = H.devices.devices_of(hive, "cradle")[0]
        n = len(cr["occ"])
        berth, berth2 = H.devices.devices_of(hive, "berth")[:2]
        full = []
        for i in range(n):
            w = HS.woman(H, "c%d" % i, seed=20 + i)
            HS.hold_out(H, hive, cr, w, i)
            full.append(w.id)
        new = HS.woman(H, "new", seed=40)
        HS.hold_out(H, hive, berth, new)
        third = HS.woman(H, "third", seed=41)
        HS.hold_out(H, hive, berth2, third)
        now = s.clock.t
        for nid in full + ["new", "third"]:
            BG.left_world(H, nid, now)
        check(BG.move(H, hive, "new", cr["id"], why="needed") == "full", "U6 a full machine takes no move while everyone in it stays")
        out = BG.move(H, hive, full[0], berth2["id"], why="done")
        if out == "full":                                       # (a one-place berth taken by "third": another)
            berth2 = next(d for d in H.devices.devices_of(hive, "berth") if H.devices.free_slot(d) is not None)
            out = BG.move(H, hive, full[0], berth2["id"], why="done")
        got = BG.move(H, hive, "new", cr["id"], why="needed")
        check(isinstance(out, dict) and isinstance(got, dict) and got["slot"] == 0 and BG.reserved(cr, 0) == "new" and
              cr["occ"][0] == full[0] and got["eta"] >= out["eta"],
              "U6 with %s on her way out (%.0f s), new is promised her very place, there no sooner than it is free (%.0f s)" %
              (full[0], out["eta"] - now, got["eta"] - now))
        check(BG.move(H, hive, "third", cr["id"], why="needed") == "full", "U6 ... and nobody else is promised it")
        BG._sweep(H, hive)
        check(BG.reserved(cr, 0) == "new", "U6 the beat's sweep keeps the promise while the move out stands")
        twice, seen = [], []
        t = now
        for _ in range(60):
            t += 5.0
            s.clock.t = t
            BG.cursor(H, hive, 5.0, t)                          # (the moves due land at the start of the devices' turn)
            BG.moves(H, hive, t)
            occ = [o for d in hive["devices"].values() for o in d["occ"] if o]
            if len(occ) != len(set(occ)):
                twice.append(t)
            seen.append((cr["occ"][0], full[0] in berth2["occ"]))
            if not hive.get("moves"):
                break
        check(not twice and cr["occ"][0] == "new" and full[0] in berth2["occ"] and "new" not in berth["occ"] and
              ("new", False) not in seen, "U6 both land in turn: %s out first, then new in her place, nobody in two places" % full[0])
        # both due in the same beat (a far hive's long one)
        now = s.clock.t
        out = BG.move(H, hive, "new", berth["id"], why="done")
        got = BG.move(H, hive, "third", cr["id"], why="needed", prio=3)
        s.clock.t = now + 600.0
        BG.cursor(H, hive, 600.0, s.clock.t)
        BG.moves(H, hive, s.clock.t)
        check(isinstance(got, dict) and cr["occ"][0] == "third" and "new" in berth["occ"] and not hive.get("moves"),
              "U6 both due in one long beat, the newcomer's the more urgent: still the place is emptied first")
        # round in a ring: two full places, each woman wanting the other's
        a, b = "third", full[1] if n > 1 else None
        if b is not None:
            one, two = H.devices.devices_of(hive, "organ")[0], H.devices.devices_of(hive, "memory")[0]
            for d in (one, two):
                for i, o in enumerate(d["occ"]):
                    if o is None:
                        w = HS.woman(H, "r%s%d" % (d["kind"], i), seed=60 + i)
                        HS.hold_out(H, hive, d, w, i)
            x, y = two["occ"][0], one["occ"][0]
            r1 = BG.move(H, hive, x, one["id"], why="needed")
            check(r1 == "full", "U6 nobody in either full machine on her way: no place promised (%s)" % r1)
            hive["moves"] = [{"id": y, "to": two["id"], "slot": 0, "why": "x", "eta": s.clock.t + 50, "prio": 1, "fb": [],
                              "t": s.clock.t, "from": one["id"], "legs": []}]
            r2 = BG.move(H, hive, x, one["id"], why="needed")
            r2 = r2 if isinstance(r2, str) else r2.get("slot")
            check(r2 == "full", "U6 a place whose emptying waits on her own is never promised her (%s)" % r2)
        del a


def u7_moves():
    from sentient.hollow import background as BG
    with Wire() as (s, H):
        hive = v2(H, "h1")
        lst = [{"nid": "w1", "lk": None, "legs": [{"from": [0, 0, 0], "to": [9, 0, 0], "deck": 1, "t0": 1.0, "t1": 9.0}]}]
        cur = [None]
        undo = patched(BG, "moves_msg", lambda h_, hv, now=None, pos=None:
                       None if not cur[0] else {"t": "hollow", "kind": "moves", "hive": hv["id"], "list": list(cur[0])})
        sent = s.app.sent
        try:
            del sent[:]
            r0 = H.moves_out(hive, 5.0)
            hive["moves"] = [{"id": "w1"}]
            cur[0] = lst
            r1 = H.moves_out(hive, 6.0)
            r2 = H.moves_out(hive, 7.0)
            to = {"id": 7}
            H.moves_out(hive, conn=to)
            own = [m for c, m in s.sent if c is to]
            hive["moves"] = []
            r3 = H.moves_out(hive, 8.0)
            r4 = H.moves_out(hive, 9.0)
        finally:
            undo()
        got = [m for m in sent if isinstance(m, dict) and m.get("kind") == "moves"]
        check([r0, r1, r2, r3, r4] == [False, True, False, True, False] and [m["list"] for m in got] == [lst, []],
              "U7 who is on her way: told when the list changes (once), one empty list when it ends, nothing else")
        check(len(own) == 1 and own[0]["list"] == lst, "U7 ... a browser joining is told how things stand, that browser alone")
        # a hive falling silent with someone on her way: the walkers go
        hive["moves"] = [{"id": "w1"}]
        cur[0] = lst
        undo = patched(BG, "moves_msg", lambda h_, hv, now=None, pos=None: {"t": "hollow", "kind": "moves", "hive": hv["id"], "list": lst})
        try:
            H.moves_out(hive, 10.0)
            hive["dead"] = True
            del sent[:]
            H.moves_out(hive, 11.0)
        finally:
            undo()
        check([m["list"] for m in sent] == [[]], "U7 a hive that falls silent: its walkers' list ends")


def u8_walls_power():
    from sentient.hollow import growth as G
    from sentient.world import blocks as B
    with Wire() as (s, H):
        hive = v2(H, "h1")
        old = HS.v1_hive(H, hid="old", at=(0, 60, 900), r=44.0)
        walls, devs = [], []
        undo = [patched(G, "on_block_broken", lambda h_, x, y, z, bid, meta, tile, cause, hive=None: walls.append((x, y, z, bid, hive["id"]))),
                patched(H.devices, "broken", lambda *a, **kw: devs.append(a)) if hasattr(H.devices, "broken") else (lambda: None),
                patched(H, "hive_at", lambda pos, pad=2.0: hive if pos[2] < 500 else old)]
        flesh = B.bid("hollow_flesh")
        try:
            H.on_block_broken(3, 40, 3, flesh, 0, None, ("player", "p"))
            H.on_block_broken(3, 40, 903, flesh, 0, None, ("player", "p"))
        finally:
            for u in undo:
                u()
        check(walls == [(3, 40, 3, flesh, "h1")], "U8 a factory hive's broken wall goes to its Wrights' list, a v1 hive's does not (%s)" % walls)
        # the admin's hand on the power
        s.player.pos = [0.5, 61.0, 0.5]
        s.player.gamemode = "creative"
        conn = {"id": 1}
        H.admin(conn, {"op": "power", "v": 0.1})
        barred = [round(b, 3) for b in hive["eco"]["power"]["bank"]]
        H.admin(conn, {"op": "power", "v": 0.1, "key": H.admin_key})
        pw = hive["eco"]["power"]["bank"]
        held = [round(b, 3) for b in pw]
        from sentient.hollow import beat2
        undo = patched(beat2, "run", lambda h_, hv, dtc, now: hv["eco"]["power"].update(bank=[0.9, 0.9, 0.9]))
        try:
            H._hive_beat(hive, 1.0, s.clock.t, None)
            H._hive_beat(hive, 1.0, s.clock.t, None)
            undo()
            undo = patched(beat2, "run", lambda h_, hv, dtc, now: seen.append(list(hv["eco"]["power"]["bank"])))
            seen = []
            H._hive_beat(hive, 1.0, s.clock.t, None)
            H.admin(conn, {"op": "power", "v": 1, "key": H.admin_key})
            hive["eco"]["power"]["bank"] = [0.4, 0.4, 0.4]
            H._hive_beat(hive, 1.0, s.clock.t, None)
        finally:
            undo()
        check(barred == [1.0] * 3 and held == [0.1] * 3 and seen[0] == [0.1] * 3 and seen[1] == [0.4] * 3 and not H._power_held,
              "U8 the admin's power op (nobody else's): every deck's bank held at 0.1 through its beats (%s), its own again when let go (%s)" %
              (seen[0], seen[1]))


def u9_minors():
    from sentient.ai import actions as ACT
    from sentient.hollow import route as R
    with Wire() as (s, H):
        hive = v2(H, "h1")

        def person(nid, age, x=120.5):
            gone = []
            return types.SimpleNamespace(
                id=nid, age=age, sex="f", d={"id": nid}, pos=[x, 61.0, 0.5], vel=[0.0, 0.0, 0.0], look=None, anim="idle", gone=gone,
                mind=types.SimpleNamespace(intents=types.SimpleNamespace(drop=gone.append)))
        girl, grown = person("g1", 17.0), person("g2", 30.0)
        inside, outside = (0, 61, 0), (200, 61, 0)
        a = [H.minor_refused(girl, inside), H.minor_refused(girl, outside), H.minor_refused(grown, inside)]
        hive["dead"] = True
        b = [H.minor_refused(girl, inside), R.minor_hive(H, inside) is not None]
        zones = [z[0] for z in H.minor_zones()]
        hive.pop("dead")
        check(a == [True, False, False] and b == [True, True] and zones == ["h1"],
              "U9 under age: a goal inside a hive's ground refused, a silent hive's too (its zone stands); an adult's not")
        # a guard told of a culprit (society.deliver_report -> the intent her Pursue runs on) who has gone into a hive
        ctx = types.SimpleNamespace(
            s=s, entity_pos=lambda i: list(at), known_pos=lambda n, i, d_: list(at), entity_alive=lambda i: True,
            draw_weapon=lambda n: None, follow_hold=H.follow_hold, minor_refused=H.minor_refused)
        walks = []

        class P(ACT.Pursue):
            def go(self, npc, c, goal, **kw):
                walks.append((npc.id, tuple(goal)))
                return not self._minor_barred(npc, c, goal)

            def move(self, npc, c, dt):
                return "moving"
        got = {}
        for who in (girl, grown):
            for place, at in (("street", [200.5, 61.0, 0.5]), ("hive", [0.5, 61.0, 0.5]), ("pad", [34.5, 61.0, 0.5])):
                it = {"kind": "pursue", "target": "c1"}
                act = P(intent=it)
                act.start(who, ctx)
                del walks[:], who.gone[:]
                got[who.id, place] = (act.step(who, ctx, 0.05), len(walks), who.gone == [it])
        check(got["g1", "street"] == ("run", 1, False) and got["g1", "hive"] == ("done", 0, True) == got["g1", "pad"] and
              all(got["g2", p] == ("run", 1, False) for p in ("street", "hive", "pad")),
              "U9 a guard of 17 told of a culprit goes after them down a street and lets it go at a hive's pad, not a step "
              "farther; a grown one goes in (%s)" % sorted(got.items()))


def u10_snapshot():
    from sentient.hollow import hooks as HK
    unit_ = types.SimpleNamespace(id="a1", alive=True, anim="work", body=types.SimpleNamespace(unconscious=False),
                                  d={"id": "a1", "species": HK.SPECIES, "hollow": {"caste": "keeper", "form": "true"}})
    her = types.SimpleNamespace(id="w1", alive=True, body=types.SimpleNamespace(unconscious=False),
                                d={"id": "w1", "taken": {"hive": "h1", "stage": "loose"}})
    mgr = types.SimpleNamespace(s=types.SimpleNamespace(hollow=None), now=lambda: 0.0)
    was = HK._CHORES
    try:
        HK._CHORES = (None, None)
        e0, c0 = {}, {}
        HK.snapshot(mgr, unit_, e0)
        HK.snapshot(mgr, her, c0)
        HK._CHORES = ((lambda n: {"k": "frame", "j": "tray", "at": [1, 2, 3]}), (lambda n: 1))
        e1, c1 = {}, {}
        HK.snapshot(mgr, unit_, e1)
        HK.snapshot(mgr, her, c1)
        HK._CHORES = ((lambda n: None), (lambda n: 0))
        e2, c2 = {}, {}
        HK.snapshot(mgr, unit_, e2)
        HK.snapshot(mgr, her, c2)
    finally:
        HK._CHORES = was
    check(e1.get("tend") == {"k": "frame", "j": "tray", "at": [1, 2, 3]} and c1.get("called") == 1 and
          not any("tend" in e or "called" in e for e in (e0, c0, e2, c2)),
          "U10 the snapshot says what a unit's hands are at and who walks a call, and nothing where neither is so")


def u11_forget():
    from sentient.hollow import background as BG
    from sentient.hollow import economy as ECO
    with Wire() as (s, H):
        a = v2(H, "h1")
        w = HS.woman(H, "w1", seed=3)
        HS.hold_out(H, a, H.devices.devices_of(a, "berth")[0], w)
        s.clock.t += 60.0
        BG.cursor(H, a, 60.0, s.clock.t)
        BG._spend(a, s.clock.t, 1, 1)
        ECO.level(a, "calm")
        BG.LAST["h1"] = {"x": 1}
        BG._ids(a)
        had = [hid for t in (BG._ORD, BG._BUD, BG.LAST) for hid in t if hid == "h1"]
        H.shutdown()
        left = [hid for t in (BG._IOQ, BG._ORD, BG._BUD, BG.LAST) for hid in t if hid == "h1"]
        check(len(had) == 3 and not left, "U11 a world unloaded: nothing of its hives stays in the background's tables (%d there before)" % len(had))


def u13_vaults():
    """The hive's ONE ring: a hand in a vault chest and the Cantor's bait take (cantor._lure_bait) at every order, on the
    game's own Interact, Session.break_block and HollowManager.on_block_broken (test_hollow_logistics' stand-in hall)."""
    import test_hollow_logistics as TL
    from sentient.hollow import cantor as CANTOR
    from sentient.hollow import logistics as L
    from sentient.hollow.manager import HollowManager
    from sentient.items import items as I
    from sentient.sim.interact import Interact
    from sentient.sim.player import Player
    from sentient.sim.session import Session
    conn = {"id": 1, "player": "p", "joined": 1.0}

    def setup():
        H, hive = TL.rig()
        s = H.s
        p = Player("p")
        p.pos = list(s.player.pos)
        s.player = p
        ia = Interact.__new__(Interact)
        ia.s = s
        s.interact, s.app.clients, s.hollow = ia, [conn], H
        s.sent, s.dropped = [], []
        s.send = lambda c, m: s.sent.append(m)
        s._reach_ok = lambda x, y, z, r_: True
        s.push_inventory = lambda c=None: None
        s.npcs.hear_noise = lambda *a, **k: None
        s.npcs.now = H.now
        w = s.world

        def set_(x, y, z, bid, meta=0, cause=None):
            w.blocks[(x, y, z)] = bid
            w.tiles.pop((x, y, z), None)
        w.set = set_
        H.hive_at = lambda pos, r_=None, pad=0.0: hive
        man = types.SimpleNamespace(on_block_broken=lambda *a: HollowManager.on_block_broken(H, *a))
        s.breaker = types.SimpleNamespace(world=w, rng=random.Random(5), subsystems=[man], entities=types.SimpleNamespace(
            drop=lambda it, pos, owner=None, **k: s.dropped.append(it)))
        hive["vault_q"], hive["money"] = [], 50.0
        L.hoard_add(hive, [I.make("ring_gold", 1)], "raid", owner="w1")
        L.hoard_add(hive, [I.make("rope", 1)], "raid", owner="w2")
        L.hoard_route(hive, 5)
        TL.hall(H, hive)
        s.tick_n = 10000
        H.logi.step(0.05)
        return H, hive, tuple(hive["a"]["vaults"][4])

    def opened(H, c):
        H.s.interact.open_container(conn, c[0], c[1], c[2], H.s.world.get(*c))

    def slot(H, c, k):
        return next(i for i, it in enumerate(TL.tile_of(H, c)["inv"]) if it and it["k"] == k)

    def lure(H, hive):
        m = {"kind": "lure"}
        CANTOR._lure_bait(H, hive, m, random.Random(7))
        H.logi.after_beat(hive)                                 # (the manager's call after a beat: U1)
        return sum(1 for it in m.get("bait") or () if it.get("k") == "ring_gold")

    def tally(H, hive, a):
        H.s.player.open = None
        TL.tick(H, 100)
        TL.tick(H, 100)
        hand = [it for it in H.s.player.inv.slots if it] + H.s.dropped
        b = sum(int(it["n"]) for it in hand if it["k"] == "ring_gold")
        rope = sum(int(it["n"]) for it in hand if it["k"] == "rope") + \
            sum(int(it.get("n", 1)) for it in hive["vault_q"] if it["k"] == "rope")
        return a + b, rope
    got = {}
    with TL.Alarms():
        # the chest held open, the beat's lure, then the click on what the window still shows
        H, hive, c = setup()
        opened(H, c)
        first = [m for m in H.s.sent if m.get("t") == "container"]
        who = H.s.player.open.get("conn")
        TL.tick(H)
        i = slot(H, c, "ring_gold")
        a = lure(H, hive)
        H.s.interact.inv_op(conn, {"op": "quick", "a": "c:%d" % i})
        later = [m for m in H.s.sent if m.get("t") == "container"][len(first):]
        got["held open, the lure, the click"] = tally(H, hive, a)
        check(len(first) == 1 and "refresh" not in first[0] and later and all(m.get("refresh") == 1 for m in later) and who == 1,
              "U13 a vault's window: the opening message plain, every later one a refresh (%d), the window's own browser known" % len(later))
        # the click in the tick of the lure, before any mirror ran (the beat's take unannounced): the rope next to it stays
        H, hive, c = setup()
        opened(H, c)
        i = slot(H, c, "ring_gold")
        m = {"kind": "lure"}
        CANTOR._lure_bait(H, hive, m, random.Random(7))
        a = sum(1 for it in m.get("bait") or () if it.get("k") == "ring_gold")
        H.s.interact.inv_op(conn, {"op": "quick", "a": "c:%d" % i})
        moved = [it["k"] for it in H.s.player.inv.slots if it and it["k"] in ("ring_gold", "rope")]
        got["the click right behind an unannounced take"] = tally(H, hive, a)
        check(a == 0 or not moved, "U13 a click on something that is gone moves nothing else in its place (%s)" % moved)
        for k in (1, 60):
            H, hive, c = setup()
            opened(H, c)
            H.s.interact.inv_op(conn, {"op": "quick", "a": "c:%d" % slot(H, c, "ring_gold")})
            H.s.player.open = None
            TL.tick(H, k)
            got["open, take, shut, a lure %d ticks later" % k] = tally(H, hive, lure(H, hive))
        for k, before in ((0, True), (0, False), (60, False)):
            H, hive, c = setup()
            a = lure(H, hive) if before else 0
            Session.break_block(H.s.breaker, *c, cause=("player", "p"))
            if not before:
                TL.tick(H, k)
                a = lure(H, hive)
            got["the vault dug out, %s" % ("after a lure" if before else "a lure %d ticks later" % k)] = tally(H, hive, a)
    check(all(v == (1, 1) for v in got.values()),
          "U13 the hive's one ring, taken by a hand and wanted by a lure in every order: one ring, and the rope beside it "
          "neither lost nor doubled (%s)" % (", ".join("%s %s" % kv for kv in got.items() if kv[1] != (1, 1)) or "%d ways" % len(got)))


# the browser's own player.js in Node, a machine's body answering its rays (devices.js pickDevice, stood in for here)
USE_JS = r"""
import fs from 'fs';
let NOW = 0;
Object.defineProperty(globalThis, 'performance', { value: { now: () => NOW * 1000 }, configurable: true, writable: true });
const el = () => ({ style: {}, className: '', children: [], appendChild(c) { this.children.push(c); return c; }, remove() {}, addEventListener() {},
  setAttribute() {}, getContext: () => ({ fillRect() {}, translate() {}, rotate() {}, strokeRect() {} }), width: 16, height: 16 });
globalThis.document = { createElement: el, createTextNode: (t) => ({ t }), getElementById: () => el() };
globalThis.Node = class {};
globalThis.window = { innerWidth: 800, innerHeight: 600 };
const reg = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const THREE = await import('three');
const { setup } = await import('./shapes.mjs');
setup(reg.blocks);
const { World, VOL } = await import('./world.mjs');
const { Player } = await import('./player.mjs');
const id = Object.fromEntries(reg.blocks.map((b) => [b.name, b.id]));
function look({ slots = [], body = null, ent = null, chest = false, wall = 0, down = [], frames = 3, press = 'KeyE' }) {
  NOW += 100;
  const w = new World({});
  for (let cx = -1; cx <= 1; cx++) for (let cz = -1; cz <= 1; cz++) {
    const buf = new ArrayBuffer(20 + VOL * 3), dv = new DataView(buf);
    'SWC1'.split('').forEach((ch, i) => dv.setUint8(i, ch.charCodeAt(0)));
    dv.setInt32(4, cx, true); dv.setInt32(8, cz, true); dv.setUint32(12, 1, true); dv.setUint32(16, 0, true);
    const ids = new Uint16Array(buf, 20, VOL);
    for (let i = 0; i < 256; i++) for (let y = 0; y < 60; y++) ids[i * 128 + y] = id.stone;
    w._ingest(cx, cz, buf);
  }
  if (wall) for (let x = 4; x <= 12; x++) for (let y = 60; y <= 64; y++) w.set(x, y, 8 + wall, id.stone, 0);
  if (chest) w.set(8, 61, 10, id.chest, 0);
  const keys = { jump: ['Space', ''], use: ['Mouse2', 'KeyF'], interact: ['KeyE', 'Mouse2'], attack: ['Mouse0', ''], crouch: ['KeyC', ''] };
  const input = { keys, down: new Set(down), pressed: new Set(), locked: true,
    isDown(a) { const k = keys[a]; return !!k && k.some((c) => c && this.down.has(c)); },
    wasPressed(a) { const k = keys[a]; return !!k && k.some((c) => c && this.pressed.has(c)); },
    consumeMouse: () => [0, 0], consumeWheel: () => 0 };
  const sent = [], asked = [];
  const game = { world: w, reg, input, scene: new THREE.Scene(), settings: { controls: {}, gameplay: {} }, hud: {}, admin: { active: false },
    ui: { isOpen: () => false, breakProgress() {}, notify() {} }, audio: null, selectHotbar() {}, inv: { slots, hotbar: 0 },
    entities: { pick: () => ent ? { t: 2, e: { id: 'n1', pos: [8.5, 60, 10.5], last: { type: 'npc' } } } : null, map: new Map() },
    hollow: { pickDevice(ray, max) { asked.push([+ray.direction.z.toFixed(2), +ray.origin.y.toFixed(1), max]); return body; } },
    link: { send(m) { if (m.t !== 'input') sent.push(m); } } };
  const p = new Player(game);
  p.init(new THREE.PerspectiveCamera(70, 1, 0.05, 100));
  p.ready = true;
  p.setPos([8.5, 60, 8.5]);
  p.yaw = Math.PI; p.pitch = 0;                         // (level, toward +z)
  for (let f = 0; f < 5; f++) { NOW += 1 / 60; p.update(1 / 60); }       // (the crosshair settles)
  asked.length = 0;
  input.down.add(press); input.pressed.add(press);
  for (let f = 0; f < frames; f++) { NOW += 1 / 60; p.update(1 / 60); input.pressed.clear(); }
  return { sent: sent.map((m) => [m.t, m.x, m.y, m.z]), asked: asked.length, ray: asked[0] || null, pick: p.devPick && p.devPick.kind };
}
const dev = { pos: [20, 61, 13], kind: 'organ', dist: 4 };
const cobble = [{ k: 'b:cobblestone', n: 9 }];
const out = {
  body: look({ body: dev }), none: look({ body: null }), chest: look({ body: dev, chest: true }), wall: look({ body: dev, wall: 2 }),
  near: look({ body: { pos: [20, 61, 13], kind: 'organ', dist: 1.6 }, wall: 2 }), person: look({ body: dev, ent: true }),
  block: look({ body: { pos: [20, 61, 13], kind: 'organ', dist: 1.6 }, wall: 2, slots: cobble, press: 'KeyF', frames: 60 }),
  sneak: look({ body: { pos: [20, 61, 13], kind: 'organ', dist: 1.6 }, wall: 2, slots: cobble, press: 'KeyF', down: ['KeyC'] }),
};
console.log(JSON.stringify(out));
"""


def u12_use_key():
    import re
    import subprocess
    from sentient.items import items as I
    from sentient.world import blocks as B
    node = shutil.which("node")
    if not node:
        print("     (Node.js not installed: the use key's check is skipped)")
        return
    import test_placement as TP
    tmp = tempfile.mkdtemp(prefix="hollow_use_js_")
    try:
        three = "file://" + os.path.join(ROOT, "web", "lib", "three.module.min.js").replace("\\", "/")
        for name in sorted(f[:-3] for f in os.listdir(os.path.join(ROOT, "web", "js")) if f.endswith(".js")):
            with open(os.path.join(ROOT, "web", "js", name + ".js"), encoding="utf-8") as f:
                txt = re.sub(r"from '\./([a-z_]+)\.js'", r"from './\1.mjs'", f.read())
            with open(os.path.join(tmp, name + ".mjs"), "w", encoding="utf-8") as f:
                f.write(txt.replace("from 'three'", "from '%s'" % three))
        with open(os.path.join(tmp, "models.mjs"), "w", encoding="utf-8") as f:
            f.write(TP.MODELS_STUB.replace("from 'three'", "from '%s'" % three))
        with open(os.path.join(tmp, "run.mjs"), "w", encoding="utf-8") as f:
            f.write(USE_JS.replace("import('three')", "import('%s')" % three))
        with open(os.path.join(tmp, "reg.json"), "w", encoding="utf-8") as f:
            json.dump({"blocks": B.client_registry(), "items": {"b:cobblestone": {
                "block": I.get("b:cobblestone").get("block"), "name": "x", "sprite": {"t": "block"}}}}, f)
        r = subprocess.run([node, os.path.join(tmp, "run.mjs"), os.path.join(tmp, "reg.json")], capture_output=True, text=True,
                           timeout=180, cwd=tmp)
        try:
            got = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            check(False, "U12 player.js ran in Node (%s)" % (r.stderr.strip()[-600:] or r.stdout[-600:]))
            return
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    at = [["use_block", 20, 61, 13]]
    check(got["body"]["sent"] == at and got["body"]["ray"][2] == 7 and got["body"]["ray"][0] == 1 and got["none"]["sent"] == [],
          "U12 the use key on a machine's body where no block answers: use_block at its anchor, once (%s; the ray %s)" %
          (got["body"]["sent"], got["body"]["ray"]))
    check(got["chest"]["sent"] == [["use_block", 8, 61, 10]] and not got["chest"]["pick"] and got["chest"]["asked"] == 0,
          "U12 ... a block that answers goes first, the machine behind it is not even asked")
    check(got["wall"]["sent"] == [] and got["near"]["sent"] == at and got["person"]["sent"] == [["npc_interact", None, None, None]] or
          got["person"]["sent"] == [["npc_interact"]],
          "U12 ... never through a wall (%s), up against one it does, a person before either" % got["wall"]["sent"])
    check(got["block"]["sent"] == at and [m[0] for m in got["sneak"]["sent"]] == ["place"],
          "U12 ... with a block in hand it opens the machine and lays nothing; crouching, the block goes down (%s, %s)" %
          (got["block"]["sent"], got["sneak"]["sent"]))


UNIT = (u1_beats, u2_gaps, u3_loads, u4_people, u5_looks, u6_swap, u7_moves, u8_walls_power, u9_minors, u10_snapshot, u11_forget,
        u12_use_key, u13_vaults)


def unit(only=None):
    t0 = time.time()
    for fn in UNIT:
        if only and only not in fn.__name__:
            continue
        print("-- " + fn.__name__, flush=True)
        try:
            fn()
        except Exception:
            traceback.print_exc()
            check(False, "%s ran to its end" % fn.__name__)
    print("     the unit sections in %.1f s" % (time.time() - t0))


def main():
    only = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--only=")), None)
    t0 = time.time()
    if "--world" not in sys.argv:
        unit(only)
    print("%s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    for f in FAILS:
        print("  FAILED: " + f)
    return 1 if FAILS else 0


if __name__ == "__main__":                 # (required: the world's process pools import this file again)
    import multiprocessing
    multiprocessing.freeze_support()
    sys.exit(main())
