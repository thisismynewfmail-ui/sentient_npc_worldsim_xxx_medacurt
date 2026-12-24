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
  U7  the moves on their way: a message when the list changes, one empty list at the end, one for a browser joining; the
      levels when they change, the belts' speed among them
  U8  a wall broken goes to growth, a machine to its own; the admin's power op holds a hive's power until it is let go
  U9  nobody under age into a hive's ground, a silent one's too: her walk refused, her pursuit let go at the pad
  U10 the snapshot: what a unit's hands are at, who walks a call - and nothing where there is no such state
  U11 a world unloaded leaves nothing of its hives in the modules' tables
  U12 the browser's use key (player.js in Node): a machine's body answers where no block does, at its anchor
  U13 a hand in a vault and the hive's own in the same moment: a thing with a name on it never handed out twice
  U14 nobody left between two places out of the world: a session's end foreseen, a pen where no bed is free (a lit one,
      with room), a loose captive met on the halls' round - and who is not
  U15 a move the hive's people have not the legs for goes out of the world - never one the player can see, one whose
      Keeper is by her, one who rides the hive's tube - and lands between two beats, no hive's stuck move in the way of
      another's; the Cantor moves as many women an hour in a hive far off as in one the player walks through
  U16 what a hive has learned of faces, on its Masks: the tell, for the suspicious and for the browser; a v1 hive's as ever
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
        self.npcs.release = self._release
        self._n = 0

    def _new_id(self):
        self._n += 1
        return "p%d" % self._n

    def _register(self, d):
        self.npcs.index[d["id"]] = {"id": d["id"], "name": d.get("name"), "first": d.get("first"), "sex": d.get("sex"),
                                    "age": d.get("age"), "alive": True, "town": d.get("town")}

    def _release(self, nid):
        """npcs.release: out of the world, her record written, the index keeping what the hive did with her."""
        n = self.npcs.active.pop(nid, None)
        if n is None:
            return
        n.state = "background"
        self.npcs._write(n.d)
        sm = self.npcs.index[nid]
        sm["pos"], sm["pos_valid"] = list(n.pos), True
        ah = n.d.get("ahold")
        if ah and isinstance(sm.get("taken"), dict):
            sm["taken"] = dict(sm["taken"], stage="held", dev=ah["dev"], slot=ah["slot"], end_t=ah.get("end_t"))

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
        from sentient.persist import writer
        self.H.shutdown()
        writer.flush()                                              # (what it wrote is written before its folder goes)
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
        a, c, b = (H.hives[k]["eco"]["stock"] for k in ("h_small_labor", "h_small_harvest", "h_large_harvest"))
        check(b["gems"] > c["gems"] > a["gems"] and a["plates"] > c["plates"],
              "U3 ... each more of what its own lines make, a large one more of it than a small one (gems: labour %.1f, harvest %.1f, "
              "a large harvest %.1f; plates: labour %.1f, harvest %.1f)" % (a["gems"], c["gems"], b["gems"], a["plates"], c["plates"]))
        a = H.hives["h_small_labor"]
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
    from sentient.hollow import manager as M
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
        M._hers(hive, [ring], "w1", "raid")
        M._hers(old, [ring2], "w1", "raid")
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
        # the levels: told when they change, the belts' speed of the moment among them (its treads' pace in the browser)
        from sentient.hollow import logistics as LOGI
        hive = v2(H, "h2", at=(400, 60, 0))
        s.player.pos = [400.5, 47.0, 0.5]
        H._plans_out.add("h2")

        def told(torque):
            hive["eco"]["line"]["torque"] = torque
            del sent[:]
            H._levels_t = -1e9
            H._browser_step(s.player)
            return [m for m in sent if isinstance(m, dict) and m.get("kind") == "levels" and m.get("hive") == "h2"], LOGI.belt_speed(hive)
        (a, va), (b, _v), (c, vc) = told(1.0), told(1.0), told(0.1)
        check(len(a) == 1 and not b and len(c) == 1 and va > 0.0 and abs(a[0]["belt"] - va) <= 0.026 and c[0]["belt"] == vc == 0.0,
              "U7 a factory's levels go out when they change, the belts' speed among them: %.2f blocks a second, still when the "
              "line shaft stands (%s)" % (va, [m.get("belt") for m in a + c]))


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
        w.tile_changed = lambda x, y, z: True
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
const { World, VOL, H } = await import('./world.mjs');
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
    for (let i = 0; i < 256; i++) for (let y = 0; y < 60; y++) ids[i * H + y] = id.stone;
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


def u14_between():
    from sentient.hollow import background as BG, cantor as C, devices as D
    from sentient.core import errors
    with Wire() as (s, H):
        errors.reset()
        s.player.pos = [4000.5, 61.0, 4000.5]                   # (remote: everybody out of the world; a decision every 120 s)
        hive = v2(H, "h1")
        eco = hive["eco"]
        pens = hive["pens"]
        check(len(pens) >= 2 and all(p.get("cells") and "deck" in p for p in pens), "U14 the hive has pens, each knows its deck")
        for i, caste in enumerate(("keeper", "keeper", "sentinel")):
            s.npcs.index["u%d" % i] = {"id": "u%d" % i, "alive": True, "ax": "unit", "hcaste": caste}
            hive["units"].append("u%d" % i)
        organs = H.devices.devices_of(hive, "organ")
        ws = []
        for i, dev in enumerate(organs[:3]):
            w = HS.woman(H, "w%d" % i, seed=70 + i)
            HS.hold_out(H, hive, dev, w)
            ws.append((w.id, dev))
        now = s.clock.t

        def ends(nid, t):
            s.npcs.index[nid]["taken"]["end_t"] = t
            s.npcs.records[nid]["ahold"]["end_t"] = t
        # foreseen: before a decision, the sessions that end before the next one are asked for - no other
        (a, da), (b, db), (c, dc) = ws
        ends(a, now + 100.0)
        ends(b, now + 125.0)
        ends(c, now + 900.0)
        cs = eco.setdefault("cantor", {})
        eco["cantor_t"] = now - 10.0
        n0 = BG.foresee(H, hive, now)
        eco["cantor_t"] = now - 30.0
        n1 = BG.foresee(H, hive, now)
        ask = dict((eco.get("cantor") or {}).get("ask") or {})
        check(n0 == 0 and n1 == 1 and ask.get(a) == "done" and b not in ask and c not in ask,
              "U14 before a decision the session that ends before the next one is asked for, and that one alone (%d, %d, %s)" % (n0, n1, ask))
        # no bed for her: a pen, once the Cantor has decided - fetched at her session's end, not before
        cs = eco["cantor"]
        cs["t"] = now - 40.0
        r0 = BG.turned_away(H, hive, now)
        cs["t"] = round(now, 1)
        r1 = BG.turned_away(H, hive, now)
        m = BG.pending(hive, a)
        check(r0 == 0 and r1 == 1 and isinstance(m, dict) and str(m["to"]).startswith("pen:") and m["slot"] is None and
              BG.pending(hive, b) is None and BG.pending(hive, c) is None and a not in cs.get("ask", {}),
              "U14 after the decision that found her no bed she is on her way to a pen; nobody else is (%s)" % (m and m["to"]))
        check(m["eta"] >= now + 100.0 - 0.1 and abs(m["legs"][-1]["t1"] - m["eta"]) < 0.2 and m["legs"][0]["t0"] >= now - 0.1,
              "U14 ... led away so that she is there at her session's end, no sooner (%.0f s on; the end %.0f s on)" % (m["eta"] - now, 100.0))
        check(BG.turned_away(H, hive, now) == 0, "U14 ... asked twice she is not sent twice")
        bounds = []
        rel = H.devices.release_record
        undo = patched(H.devices, "release_record", lambda nid, why, by=None, conn=None:
                       (bounds.append(nid) if why == "bound" else None, rel(nid, why, by, conn))[1])
        try:
            t = now
            for _ in range(60):
                t += 5.0
                s.clock.t = t
                BG.cursor(H, hive, 5.0, t)
                if not hive.get("moves"):
                    break
        finally:
            undo()
        tk = s.npcs.index[a]["taken"]
        pen = next((p for p in pens if a in p["occ"]), None)
        check(pen is not None and tk.get("stage") == "pen" and tk.get("pen") == pen["id"] and a not in da["occ"] and not bounds and
              "ahold" not in s.npcs.records[a] and (s.npcs.records[a].get("taken") or {}).get("stage") == "pen",
              "U14 ... and is shut in it: out of the machine %.0f s after her end, never set down beside it (%s)" % (t - now - 100.0, tk))
        # which pen: near, lit, with room - and when it fills up on her way, another
        lit = pens[0]
        full = pens[1]
        for p in pens:
            p["deck"] = 2
        lit["deck"] = 0
        eco["power"]["failed"] = [False, True, False]
        got = BG._pen_for(hive, [hive["x"], hive["y"] - 20, hive["z"]])
        check(got is lit, "U14 with deck 2 dark the pen of a deck with power is chosen (%s)" % (got or {}).get("id"))
        eco["power"]["failed"] = [False, False, False]
        mv = BG.to_pen(H, hive, b, "done", 2, now=s.clock.t)
        full = next(p for p in pens if "pen:" + str(p["id"]) == mv["to"])
        occ0 = list(full["occ"])
        from sentient.hollow import pen_room
        full["occ"] = occ0 + ["x%d" % i for i in range(pen_room(full) + 1)]
        s.clock.t = mv["eta"] + 1.0
        BG.cursor(H, hive, 1.0, s.clock.t)
        in_ = next((p for p in pens if b in p["occ"]), None)
        check(in_ is not None and in_ is not full, "U14 the pen filled up while she was led there: the next one took her")
        full["occ"] = occ0
        # loose out of the world: met on the round, by hands that are there
        H.devices.release_record(c, "power")
        n = BG.catch(H, hive, s.clock.t)
        m = BG.pending(hive, c)
        wait = max(BG.ROUND_MIN, BG.ROUND_S / 3.0)
        check(n == 1 and isinstance(m, dict) and m.get("loose") and m["legs"][0]["t0"] >= s.clock.t + wait - 0.2,
              "U14 a captive loose in the halls out of the world is met on the round (after %.0f s, three hands), then led to a pen" % wait)
        check(BG.catch(H, hive, s.clock.t) == 0, "U14 ... once")
        t = s.clock.t
        while hive.get("moves") and t < s.clock.t + 1200.0:
            t += 5.0
            BG.cursor(H, hive, 5.0, t)
        s.clock.t = t
        check(any(c in p["occ"] for p in pens) and s.npcs.index[c]["taken"].get("stage") == "pen", "U14 ... and shut in it")
        d = HS.woman(H, "w9", seed=90)
        HS.hold_out(H, hive, organs[0], d)
        H.devices.release_record("w9", "power")
        sm = s.npcs.index["w9"]
        at = list(sm["pos"])
        r = []
        sm["pos"] = [hive["x"] + 300.0, hive["y"], hive["z"]]
        r.append(BG.catch(H, hive, t))
        sm["pos"] = at
        sm["tended"] = {"t": t}
        r.append(BG.catch(H, hive, t))
        sm.pop("tended")
        for i in range(3):
            s.npcs.index["u%d" % i]["alive"] = False
        r.append(BG.catch(H, hive, t))
        s.npcs.index["u0"]["alive"] = True
        sm["age"] = 17.0
        r.append(BG.catch(H, hive, t))
        sm["age"] = 30.0
        check(r == [0, 0, 0, 0] and BG.pending(hive, "w9") is None,
              "U14 ... not one who got out past the walls, one the vital floor tends, one nobody is left to meet, nor anyone "
              "under age (%s)" % r)
        check(BG.catch(H, hive, t) == 1, "U14 ... that same woman, grown and in the halls, with one Keeper left: met")
        # an order to a pen for a woman out of the world is such a move; an unknown pen's lands in another
        BG.cancel(H, hive, "w9")
        e = HS.woman(H, "w10", seed=91)
        HS.hold_out(H, hive, organs[1], e)
        hive["orders"] = [{"id": "w10", "to": "pen:%s" % pens[-1]["id"], "why": "x", "t": t}, {"id": "w10", "to": "pen", "why": "y", "t": t}]
        BG.adopt(H, hive, t)
        m = BG.pending(hive, "w10")
        check(isinstance(m, dict) and str(m["to"]).startswith("pen:") and [o["to"] for o in hive["orders"]] == ["pen"],
              "U14 an order to a pen by its id becomes her move, one to \"a pen\" stays the hive's own way")
        hive["orders"] = []
        check(not errors.counts(), "U14 no error on the way (%s)" % (errors.counts(),))
        # the crown stays at the loom she leaves for a pen
        loom = H.devices.devices_of(hive, "loom")[0]
        f = HS.woman(H, "w11", seed=92)
        HS.hold_out(H, hive, loom, f)
        crowned = bool(s.npcs.records["w11"].get("crown"))
        mv = BG.to_pen(H, hive, "w11", "done", 2, now=t)
        s.clock.t = mv["eta"] + 1.0
        BG.cursor(H, hive, 1.0, s.clock.t)
        check(crowned and not s.npcs.records["w11"].get("crown") and any("w11" in p["occ"] for p in pens),
              "U14 a crowned worker led to a pen leaves the crown at her loom")
        del C, D


def u15_pace():
    from sentient.hollow import background as BG
    from sentient.hollow import manager as M
    with Wire() as (s, H):
        hive = v2(H, "h1")
        s.player.pos = [0.5, 47.0, 0.5]
        near, far, third = H.devices.devices_of(hive, "organ")[:3]
        berth = H.devices.devices_of(hive, "berth")[0]
        sight = set()
        g = types.SimpleNamespace(rooms={}, room_at=lambda pos: None)
        undo = [patched(H, "_sight", lambda hv, p: (g, 1, set())),
                patched(H, "_in_sight", lambda hv, p, pos, *a: tuple(pos) in sight),
                patched(H, "inside", lambda hv, pos, pad=0.0: True)]

        def there(nid, dev, seed, end=None):
            w = HS.woman(H, nid, seed=seed)
            HS.hold_in(H, hive, dev, w)
            w.pos = [dev["a"][0] + 0.5, dev["a"][1] + 0.1, dev["a"][2] + 0.5]
            if end is not None:
                w.d["ahold"]["end_t"] = end
            return w
        try:
            now = s.clock.t
            a = there("a", near, 5)
            hive["orders"] = [{"id": "a", "to": berth["id"], "why": "rested", "t": now}]
            sight.add(tuple(a.pos))
            r = [H._keep_pace(hive, s.player, now + dt) for dt in (0.0, 5000.0)]
            check(r == [0, 0] and "a" in s.npcs.active and len(hive["orders"]) == 1,
                  "U15 an order for someone the player can see is the hive's people's to carry out, however long they take")
            sight.clear()
            s.clock.t = now
            r = H._keep_pace(hive, s.player, now)
            m = BG.pending(hive, "a")
            walk = (m["eta"] - now) if m else -1.0
            check(r == 1 and "a" not in s.npcs.active and isinstance(m, dict) and m["to"] == berth["id"] and walk > 1.0 and
                  not hive["orders"] and near["occ"][0] == "a",
                  "U15 one for a woman out of the player's sight goes by the walk itself (%.0f s), she in her machine till then" % walk)
            # she stays out of the world till she is there - unless the player comes to where she is
            sm = s.npcs.index["a"]
            on = lambda: [nid for d, nid, pos in H.activation_order(s.player) if nid == "a"]       # noqa: E731
            sm["pos"], sm["pos_valid"] = [1.5, 47.0, 1.5], True
            gone = on()
            sight.add((1.5, 47.0, 1.5))
            back = on()
            sight.clear()
            check(gone == [] and back == ["a"], "U15 ... she comes back into the world only there, or where the player finds her")
            # one riding the hive's own tube (WP-23's capsules: order["via"]) is left to her ride
            v = there("v", H.devices.devices_of(hive, "echo")[0], 14)
            hive["orders"] = [{"id": "v", "to": berth["id"], "why": "rested", "t": now - 900.0, "via": "h1:station", "ride": now - 5.0}]
            r = H._keep_pace(hive, s.player, now)
            check(r == 0 and "v" in s.npcs.active and hive["orders"], "U15 a captive riding the hive's tube is never taken out of the world")
            hive["orders"] = []
            H.devices.release(v, "power")
            v.d["taken"]["freed"] = now                 # (out of the checks that follow: a hand's own rescue)
            # it lands in a tick between two beats, and the next beat's ledger is told when
            n0 = [H._land_between(now + walk - 1.0), H._land_between(now + walk + 0.5)]
            seen = BG._between(hive)
            check(n0 == [False, True] and "a" in berth["occ"] and near["occ"][0] is None and not hive["moves"] and
                  len(seen) == 1 and abs(seen[0][0] - m["eta"]) < 0.2 and seen[0][1:4] == (near["id"], berth["id"], "a") and
                  on() == ["a"], "U15 ... and lands on time between two beats, the next one's ledger told when (%s)" % (seen,))
            # a Keeper who has taken it up is waited for: past the walk by KEEPER_LATE, past her session's end by END_LATE
            k = HS.woman(H, "k", seed=6)
            k.pos = [a.pos[0] + 40.0, a.pos[1], a.pos[2]]
            s.npcs.active["k"] = k
            there("b", far, 7)
            there("c", third, 8, end=now + 400.0)
            pen = "pen:%s" % hive["pens"][0]["id"]
            hive["orders"] = [{"id": "b", "to": pen, "why": "x", "t": now, "by": "k", "bt": now},
                              {"id": "c", "to": pen, "why": "done", "t": now, "by": "k", "bt": now}]

            def at(dt):
                for o in hive["orders"]:
                    o["bt"] = now + dt
                s.clock.t = now + dt
                return H._keep_pace(hive, s.player, now + dt)
            r = [at(0.0)]
            est = hive["orders"][0]["eta"] - now
            r += [at(est + M.KEEPER_LATE - 1.0)]
            k.pos = [far["a"][0] + 5.0, far["a"][1], far["a"][2]]
            r += [at(est + M.KEEPER_LATE + 1.0)]
            k.pos = [far["a"][0] + 400.0, far["a"][1], far["a"][2]]
            r += [at(est + M.KEEPER_LATE + 2.0), at(400.0 + M.END_LATE - 1.0), at(400.0 + M.END_LATE + 1.0)]
            check(r == [0, 0, 0, 1, 0, 1] and "b" not in s.npcs.active and "c" not in s.npcs.active,
                  "U15 a Keeper on his way to her is waited for %.0f s past the walk, beside her always, past a session's end "
                  "%.0f s (%s)" % (M.KEEPER_LATE, M.END_LATE, r))
            # loose, out of sight: only at a fast clock, never one a hand has freed
            d = there("d", H.devices.devices_of(hive, "memory")[0], 9)
            H.devices.release(d, "bound")
            t = s.clock.t = s.clock.t + 1000.0
            r = [H._keep_pace(hive, s.player, t + dt) for dt in (0.0, 100.0)]
            s.clock.scale = 10.0
            d.d["taken"]["freed"] = t
            r += [H._keep_pace(hive, s.player, t + dt) for dt in (200.0, 300.0)]
            d.d["taken"].pop("freed")
            r += [H._keep_pace(hive, s.player, t + dt) for dt in (400.0, 410.0, 430.0)]
            check(r == [0, 0, 0, 0, 0, 0, 1] and "d" not in s.npcs.active,
                  "U15 one the hive's own clock let go is met by the clock too when it runs fast - at the common pace, or freed "
                  "by a hand, she is the world's (%s)" % r)
        finally:
            for u in undo:
                u()
        # one hive's move that cannot land yet never keeps another hive's waiting
        v2(H, "h2", at=(0, 60, 700))
        asked = []
        undo = [patched(BG, "next_due", lambda hv, t: {"h1": 5.0, "h2": 9.0}[hv["id"]]),
                patched(BG, "land_between", lambda h_, hv, t: (asked.append(hv["id"]), hv["id"] == "h2")[1])]
        for hv in H.hives.values():
            hv["moves"] = [{"id": "x"}]
        try:
            r = H._land_between(s.clock.t)
        finally:
            for u in undo:
                u()
        check(r and asked == ["h1", "h2"], "U15 one hive's move that cannot land yet does not keep the next one's waiting (%s)" % asked)
        H.hives.pop("h2")
        # the budget a decision has out of the world: as much an hour at every distance
        per_h = []
        hive["moves"] = []
        for at_ in ([0.5, 47.0, 0.5], [600.5, 61.0, 0.5], [3000.5, 61.0, 0.5]):
            s.player.pos = at_
            per_h.append(BG.io_moves(H, hive) * GH / BG.CANTOR_AT[BG.tier(H, hive)])
        check(max(per_h) - min(per_h) < 0.01 and per_h[0] >= 10.0,
              "U15 the Cantor may move as many women an hour in a hive near, far and remote (%s)" % [round(x, 1) for x in per_h])


def u16_faces():
    from sentient.hollow import hooks as K
    with Wire() as (s, H):
        hive = v2(H, "h1")
        old = HS.v1_hive(H, hid="old", at=(0, 60, 400), r=44.0)
        m = HS.woman(H, "m", seed=9, sex="m")
        m.d["species"] = "hollow"
        m.d["hollow"] = {"form": "mask", "caste": "mask", "hive": "h1", "mask": {"integrity": 0.5}}
        s.npcs.active["m"] = m
        hive["units"].append("m")
        pc0, look0 = {}, K.appearance(m, {})["mask"]["tell"]
        K.percept(s.npcs, a_witness(H), m, pc0)
        r0 = H._face_learned(m, hive)
        hive["eco"]["study"]["mimic"] = 1.0
        r1 = H._face_learned(m, hive)
        r2 = H._face_learned(m, hive)
        pc1 = {}
        K.percept(s.npcs, a_witness(H), m, pc1)
        look1 = K.appearance(m, {})["mask"]["tell"]
        check([r0, r1, r2] == [False, True, False] and pc0["mask"] == 0.5 and pc1["mask"] == 0.3,
              "U16 a hive that has learned all there is of faces: its Mask's tell x0.6 to whoever looks at it (%s, %s)" % (pc0, pc1))
        check(abs(look1 - round(look0 * 0.6, 2)) <= 0.011, "U16 ... and in the browser (%.2f, %.2f)" % (look0, look1))
        n = HS.woman(H, "n", seed=10, sex="m")
        n.d["species"] = "hollow"
        n.d["hollow"] = {"form": "mask", "caste": "mask", "hive": "old", "mask": {"integrity": 1.0}}
        check(not H._face_learned(n, old) and "mimic" not in n.d["hollow"]["mask"] and K.appearance(n, {})["mask"]["tell"] == 0.15,
              "U16 a v1 hive's Mask as it always was")


def a_witness(H):
    return H.s.npcs.active.get("wit") or HS.woman(H, "wit", seed=99)


def u12_use_key():
    """The server's half first: a machine's anchor out of a hand's reach (its body hangs or stands metres from it)."""
    from sentient.sim.interact import Interact
    from sentient.world import blocks as B
    with Wire() as (s, H):
        ia = Interact.__new__(Interact)
        ia.s = s
        asked = []
        undo = patched(H.devices, "open_panel", lambda conn, cell, **k: asked.append(tuple(cell)))
        s.world.get = lambda x, y, z: {(5, 60, 5): B.HOLLOW_DEVICE["cradle"], (6, 60, 5): B.bid("chest")}.get((x, y, z))
        s._reach_ok = lambda x, y, z, r: math.dist((x + 0.5, y + 0.5, z + 0.5), (s.player.pos[0], s.player.pos[1] + 1.62, s.player.pos[2])) <= r
        s.player.body.alive = True
        try:
            for y in (58.0, 53.0, 40.0):                        # (near it; its anchor out of reach; far off)
                s.player.pos = [5.5, y, 6.5]
                ia.use_block({"id": 1}, {"x": 5, "y": 60, "z": 5, "face": 1})
                if y < 55.0:
                    ia.use_block({"id": 1}, {"x": 6, "y": 60, "z": 5, "face": 1})
        finally:
            undo()
        check(asked == [(5, 60, 5), (5, 60, 5)], "U12 the server: a machine whose anchor is past a hand's reach is left to its own "
              "panel's reach (it opens, or says to step closer), one far off and any other block are not (%s)" % (asked,))
    use_key_js()


def use_key_js():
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
        for sub in ("", "weapons", "android", "kit", "far", "fauna", "folk"):
            src, to = os.path.join(ROOT, "web", "js", sub), os.path.join(tmp, sub)
            os.makedirs(to, exist_ok=True)
            for name in sorted(f for f in os.listdir(src) if f.endswith(".js")):
                with open(os.path.join(src, name), encoding="utf-8") as f:
                    txt = re.sub(r"(from|import) '(\.\.?/[a-z0-9_/]+)\.js'", r"\1 '\2.mjs'", f.read())
                with open(os.path.join(to, name[:-3] + ".mjs"), "w", encoding="utf-8") as f:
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
        u12_use_key, u13_vaults, u14_between, u15_pace, u16_faces)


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


# ====================================================================== the hives alive in a world
SPECS = (("small", "labor"), ("large", "harvest"), ("medium", "choir"))     # what the world holds, in the order founded
FAST = 40.0                     # the clock of the two game days (as asleep)
STAFF, STOCK = 0.10, 0.15       # how near the twins must be: the share of a hive's women at work, a stock's share of its cap
LOOSE = 0.10                    # ... and the share of its women it may leave loose in its halls, in the mean of a day
NEAR_MS, FAR_MS = 8.0, 12.0     # B6 (economy_minds.md 9.2): one beat of a hive the player is in, of one far off


class Ws:
    """A browser's socket: what the Hollow told it, by kind; everything else counted."""

    def __init__(self):
        self.sent, self.n = [], {}

    def send_json(self, m):
        k = "%s:%s" % (m.get("t"), m.get("kind")) if m.get("t") == "hollow" else str(m.get("t"))
        self.n[k] = self.n.get(k, 0) + 1
        if m.get("t") in ("hollow", "fx") or k == "error":
            self.sent.append(m)

    def send_text(self, t):
        if t.startswith(('{"t":"ents"', '{"t":"hud"')):
            return
        try:
            self.send_json(json.loads(t))
        except ValueError:
            pass

    def of(self, kind):
        return [m for m in self.sent if m.get("t") == "hollow" and m.get("kind") == kind]


def only_live(want):
    """The kinds the hives of this run build: v1's fourteen ("v1", the suite's own measure), every row that is live
    ("all": with the factory's own packages merged), or v1's and those named ("lung,galley")."""
    from sentient.hollow import kindspec as KS
    v1 = {k for k, r in KS.SPECS.items() if 1 in (r.get("gen") or ())}
    if want == "all":
        return sorted(KS.live_kinds())
    keep = v1 | {k for k in str(want or "").split(",") if k in KS.SPECS}
    for k, r in KS.SPECS.items():
        if r.get("live") and k not in keep:
            r["live"] = False                                       # (this process alone)
    return sorted(KS.live_kinds())


class Run:
    """A world loaded in a headless game, somebody in it: ticked here, never by its own thread (not even in the moment
    between its load and the join: what was saved can be compared with what is loaded)."""

    def __init__(self, data):
        from sentient.app import App
        from sentient.sim.session import Session
        Session.start = lambda sess: None                           # (this process's worlds alone)
        self.data = data
        self.app = App(ROOT, data)
        self.app.settings["llm"]["enabled"] = False
        self.app.settings["gameplay"]["autosave_minutes"] = 0
        self.name = None

    def _wait(self, what):
        while not (self.app.job.get("done") or self.app.job.get("error")):
            time.sleep(0.05)
        if self.app.job.get("error"):
            raise RuntimeError("%s: %s" % (what, self.app.job["error"]))

    def new(self, seed):
        self.app.new_world({"name": "Factory", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "off"}})
        self._wait("a new world")
        return self._join()

    def load(self):
        self.name = sorted(os.listdir(os.path.join(self.data, "saves")))[0]
        self.app.load_world(self.name)
        self._wait("the world loaded")
        return self._join()

    def _join(self):
        self.s = self.app.session
        self.s.stop()
        self.ws = Ws()
        self.conn = self.app.connect(self.ws)
        self.s._handle(self.conn, {"t": "join", "mature": True})
        p = self.s.player
        p.body.immortal = True
        p.gamemode, p.fly = "creative", True
        self.H = self.s.hollow
        self.H.met = True                                           # (nobody has to be told what they are here)
        return self

    def unload(self):
        from sentient.persist import writer
        self.app.unload()
        writer.flush()

    def ticks(self, n, each=None):
        ms = []
        for i in range(n):
            if each is not None:
                each(i)
            c = time.thread_time()
            self.s._tick(0.05)
            ms.append(1000.0 * (time.thread_time() - c))
        return ms

    def around(self, x, z, r):
        w, cx, cz = self.s.world, int(x) >> 4, int(z) >> 4
        cells = [(cx + dx, cz + dz) for dx in range(-r, r + 1) for dz in range(-r, r + 1)]
        for c in cells:
            w.request(*c)
        for c in cells:
            w.wait_chunk(c[0], c[1], 90)


def tour(h):
    """Standing cells on every deck of a hive, top to bottom and back - what the player is flown over."""
    out = []
    for pts in h["a"].get("spawn_by_deck") or ():
        pts = [p for p in pts if p]
        out += pts[::max(1, len(pts) // 4)][:4]
    return [[c[0] + 0.5, c[1] + 0.4, c[2] + 0.5] for c in out]


def flight(run, way, speed=8.0):
    """each(i) that flies the player along the way at speed blocks a second, on and on."""
    st = {"k": 0}

    def each(i):
        p, to = run.s.player, way[st["k"] % len(way)]
        d = math.dist(p.pos, to)
        if d < 0.5:
            st["k"] += 1
            return
        f = min(1.0, speed * 0.05 / d)
        p.pos = [p.pos[j] + (to[j] - p.pos[j]) * f for j in range(3)]
        p.vel = [0.0, 0.0, 0.0]
    return each


class Ledger:
    """What a hive's hours look like, a sample every game hour or so - and what must hold in every one of them."""

    def __init__(self, H, hive):
        self.H, self.id = H, hive["id"]
        self.rows, self.bad, self.failing = [], {}, {}

    def note(self, what, why):
        self.bad.setdefault(what, []).append(why)

    def sample(self):
        from sentient.hollow import devices as D, economy as ECO, kindspec as KS
        H = self.H
        h, idx, now = H.hives[self.id], H.s.npcs.index, H.now()
        women = [n for n in h["captives"] if (idx.get(n) or {}).get("alive")]
        if len(women) < len(h["captives"]):
            self.note("dead", [n for n in h["captives"] if n not in women])
        work = rest = 0
        for dev in h["devices"].values():
            n = sum(1 for o in dev.get("occ") or () if o)
            if n and (dev["kind"] in KS.store_kinds(2) or getattr(D.KINDS[dev["kind"]], "recovery", False)):
                rest += n
            else:
                work += n
            for o in dev.get("occ") or ():
                if o and not getattr(D.KINDS[dev["kind"]], "recovery", False) and D.failing(H, o):
                    t0 = self.failing.setdefault((o, dev["id"]), now)
                    if now - t0 > 2 * GH:
                        self.note("failing", "%s in %s for %.1f h" % (o, dev["id"], (now - t0) / GH))
        v = ECO.view(h)
        young = float(h["eco"].get("t") or 0.0) <= float(h.get("founded") or 0.0) + 0.2      # (no beat yet: its founding stocks)
        for k, x in v["stock"].items():
            cap = v["cap"].get(k)
            if not math.isfinite(x) or x < -1e-6 or (cap is not None and not young and x > cap + 1e-6):
                self.note("stock", "%s %.3f of %s" % (k, x, cap))
        fb = v["fb"]
        for line, under, flag in (("water", 0.25, "water"), ("torque", 0.3, "wheel"), ("pneuma", 0.3, "walk"), ("sap", 0.25, "crank")):
            if ECO._modelled(h, line) and v["line"][line] < under and flag not in fb:
                self.note("line", "%s %.2f without %s" % (line, v["line"][line], flag))
        if any(v["failed"]) and "blackstart" not in fb:
            self.note("line", "a deck dark, nobody at the starter")
        self.rows.append({"t": now, "women": len(women), "work": work, "rest": rest,
                          "pen": sum(len(p.get("occ") or ()) for p in h["pens"]),
                          "loose": sum(1 for n in women if ((idx[n].get("taken") or {}).get("stage")) == "loose"),
                          "stock": v["stock"], "cap": v["cap"], "bank": v["bank"], "failed": sum(1 for f in v["failed"] if f)})

    def mean(self, key, hours, sub=None):
        t1 = self.rows[-1]["t"]
        xs = [(r[key][sub] if sub is not None else r[key] / max(1.0, r["women"])) for r in self.rows if r["t"] > t1 - hours * GH]
        return sum(xs) / max(1, len(xs))

    def line(self):
        r = self.rows[-1]
        return "%d women: %d at work, %d resting, %d penned, %d loose; decks %s; gel %.1f haem %.1f power cells %.0f" % (
            r["women"], r["work"], r["rest"], r["pen"], r["loose"], [round(b, 2) for b in r["bank"]], r["stock"].get("gel", 0.0),
            r["stock"].get("haem", 0.0), r["stock"].get("lumen", 0.0))


def timed_beats(run):
    """Every factory hive's beat timed in the thread's CPU time, by the tier it beat at: {"near": [ms], "far": [ms]}."""
    from sentient.hollow import background as BG
    H, got = run.H, {}
    beat = H._hive_beat

    def fn(hive, dtc, now, near):
        t = BG.tier(H, hive)
        c = time.thread_time()
        try:
            return beat(hive, dtc, now, near)
        finally:
            got.setdefault(t, []).append(1000.0 * (time.thread_time() - c))
    H._hive_beat = fn
    return got, lambda: H.__dict__.pop("_hive_beat", None)


def a_day(run, books, hours, where=None, scale=FAST):
    """hours of the world at `scale`: the player flown over a hive's decks (its id), or left where they stand; the books
    kept.  Returns the ticks' CPU times."""
    s, H = run.s, run.H
    each = None
    if where is not None:
        h = H.hives[where]
        way = tour(h)
        s.player.pos = list(way[0])
        run.around(h["x"], h["z"], 5)
        each = flight(run, way)
    s.clock.scale = scale
    ms = []
    t1 = s.clock.t + hours * GH
    while s.clock.t < t1 - 1e-6:
        ms += run.ticks(10, each)
        for b in books:
            b.sample()
    s.clock.scale = 1.0
    return ms


def beside(run, hive, size, doctrine, seed, reach=896, tries=40):
    """F6's "hive here" on the nearest ground round a hive that takes one of this size - the town spacing is the roll's own
    rule, everything else (water, roads, sites, the rock over its halls, the other hives) holds here too.  Its record,
    or None."""
    from sentient.hollow import hive_gen2 as G2, site as SITE
    s, H = run.s, run.H
    ext, edge = G2.EXTENT_BOX[size], s.wm.size - 200
    spots = sorted((math.hypot(dx, dz), hive["x"] + dx, hive["z"] + dz) for dx in range(-reach, reach + 1, 32)
                   for dz in range(-reach, reach + 1, 32))
    for _d, x, z in spots:
        if not (200 <= x <= edge and 200 <= z <= edge) or \
                all(SITE.features_reason(s, x, z, turn, ext, list(H.hives.values())) for turn in range(4)):
            continue                                    # (the cheap half of the site's own check; the whole of it follows)
        h = H.found_hive(None, random.Random(seed), doctrine, size, at=(x, z), why="admin")
        if h is not None:
            return h
        tries -= 1
        if tries <= 0:
            break
    return None


def aside(H, r0=280.0, r1=900.0):
    """A place out of every hive's nearness and within the far tier of all of them, if there is one."""
    hs = list(H.hives.values())
    best = None
    for h in hs:
        for i in range(24):
            for r in (r0, 420.0, 600.0):
                x, z = h["x"] + r * math.cos(i * math.pi / 12), h["z"] + r * math.sin(i * math.pi / 12)
                d = [math.hypot(x - o["x"], z - o["z"]) for o in hs]
                if min(d) >= r0 - 1.0 and max(d) <= r1 and (best is None or max(d) < best[0]):
                    best = (max(d), x, z)
    if best is None:
        return None
    return [best[1], max(h["y"] for h in hs) + 40.0, best[2]]


def state_of(H, h):
    """What a save must bring back: who is where, on her way, what is in stock, what grows."""
    idx = H.s.npcs.index
    return json.loads(json.dumps({
        "occ": {d["id"]: list(d.get("occ") or ()) for d in h["devices"].values()}, "pens": {p["id"]: sorted(p.get("occ") or ()) for p in h["pens"]},
        "women": {n: [(idx[n].get("taken") or {}).get(k) for k in ("stage", "dev", "slot", "end_t")] for n in h["captives"]},
        "moves": h.get("moves") or [], "orders": h.get("orders") or [], "stock": h["eco"]["stock"], "bank": h["eco"]["power"]["bank"],
        "queue": h["eco"]["growth"].get("queue") or [], "grown": h.get("grown") or [], "line": h["eco"]["line"], "t": h["eco"]["t"]}))


def world(seed=4242, live="v1", keep=False):
    """The factory's hives in a real world: founded, lived through two game days with the player flying over the decks -
    saved and loaded in the middle - and the same two days with nobody near."""
    from sentient.core import errors
    from sentient.hollow import background as BG
    from sentient.hollow import growth as G
    kinds = only_live(live)
    errors.reset()
    t0 = time.time()
    c0 = time.process_time()
    data = tempfile.mkdtemp(prefix="hollow_factory_")
    twin = data + "_twin"
    run = None

    def stamp(what):
        print("     %s (%.0f s, %.0f s of CPU)" % (what, time.time() - t0, time.process_time() - c0), flush=True)
    try:
        print("-- W1 founded through the real path (the hives' kinds: %d)" % len(kinds), flush=True)
        run = Run(data).new(seed)
        s, H = run.s, run.H
        stamp("a world of seed %d" % seed)
        p = s.player
        run.around(p.pos[0], p.pos[2], 2)
        run.ticks(20)
        towns = sorted((t for t in s.towns if not t.get("destroyed")), key=lambda t: math.hypot(t["x"] - p.pos[0], t["z"] - p.pos[2]))
        ids, cpu, first = {}, [], None
        for i, (size, doctrine) in enumerate(SPECS):
            c = time.thread_time()
            if not ids:                                 # (the first as the world's own roll does it: beside a town)
                h = next((h for h in (H.found_hive(t, random.Random(seed + j), doctrine, size) for j, t in enumerate(towns[:14]))
                          if h is not None), None)
            else:
                h = beside(run, first, size, doctrine, seed + 100 * i)
            cpu.append(time.thread_time() - c)
            if h is None:
                break
            first = first or h
            ids[size] = h["id"]
        apart = [round(math.hypot(a["x"] - b["x"], a["z"] - b["z"])) for a in H.hives.values() for b in H.hives.values()
                 if a["id"] < b["id"]]
        if not check(len(ids) == 3 and max(apart) <= 900, "W1 a small factory hive beside a town, a large and a medium one grown "
                     "near it (%s, %s blocks apart)" % (ids, apart)):
            return
        stamp("founded in %s s of CPU" % [round(x, 1) for x in cpu])
        for size, hid in ids.items():
            h = H.hives[hid]
            cap, n = H.capacity_of(h), len(h["captives"])
            held = sum(1 for d in h["devices"].values() for o in d.get("occ") or () if o)
            check(h.get("gen") == 2 and isinstance(h.get("eco"), dict) and all("deck" in q for q in h["pens"]) and
                  0.30 <= n / max(1, cap) <= 0.50 and held + sum(len(q["occ"]) for q in h["pens"]) == n and len(h["units"]) >= 8,
                  "W1 the %s one (%s, %s): its ledger opened, %d women of %d places, %d in its machines, %d units" %
                  (size, hid, h["doctrine"], n, cap, held, len(h["units"])))
        # a growth in hand in the small hive, in an alcove whose kind it can grow: paid for (three flasks of bloom are more
        # than a hive without a Root Bloom can hold: with v1's kinds alone it would save for them for ever), not yet begun
        small, large = H.hives[ids["small"]], H.hives[ids["large"]]
        al = next((a for a in H.plans[small["id"]]["alcoves"] if (a.get("spec") or {}).get("kind") in kinds), None)
        if check(al is not None, "W1 the small hive has an alcove for one of the kinds it builds"):
            G._g(small)["queue"].append({"slot": al["id"], "kind": al["spec"]["kind"], "t": round(s.clock.t, 1), "paid": True,
                                         "paid_t": round(s.clock.t, 1), "t0": None, "gr": 0.0, "gr_t": None, "by": None,
                                         "design": False, "flaw": None})
        t_start = s.clock.t
        off = aside(H)
        p.pos = list(off) if off is not None else [large["x"] + 1200.0, large["y"] + 40.0, large["z"]]
        run.ticks(5)
        run.unload()
        run = None
        shutil.copytree(data, twin)

        print("-- W2 two game days at %dx with the player over the decks, a save and a load between them" % FAST, flush=True)
        run = Run(data).load()
        s, H = run.s, run.H
        books = {hid: Ledger(H, H.hives[hid]) for hid in ids.values()}
        beats, undo = timed_beats(run)
        told = {}

        def keep_told():
            for k, n in run.ws.n.items():
                told[k] = told.get(k, 0) + n
        ms = a_day(run, books.values(), 24.0, ids["large"])
        stamp("day one, over the large hive's decks: %s" % books[ids["large"]].line())
        undo()
        seen_moves = run.ws.of("moves")
        keep_told()
        p = s.player
        before = {hid: state_of(H, H.hives[hid]) for hid in ids.values()}
        t_save = s.clock.t
        run.unload()
        run = Run(data).load()
        s, H = run.s, run.H
        after = {hid: state_of(H, H.hives[hid]) for hid in ids.values()}
        lost = [(hid, k) for hid in ids.values() for k in before[hid] if before[hid][k] != after[hid][k]]
        check(abs(s.clock.t - t_save) < 1.0 and not lost,
              "W2 saved and loaded in the middle: everybody where she was or on her way, the ledger, the growth as they were (%s)" % (lost,))
        for b in books.values():
            b.H = H
        ms2 = a_day(run, books.values(), 24.0, ids["small"])
        seen_moves += run.ws.of("moves")
        buds = [m for m in run.ws.of("bud")]
        keep_told()
        stamp("day two, over the small hive's decks: %s" % books[ids["small"]].line())
        all_ms = sorted(ms + ms2)
        print("     a tick: %.1f ms of CPU in the mean, %.0f at the 99th of a hundred, %.0f the longest" %
              (sum(all_ms) / len(all_ms), all_ms[int(0.99 * (len(all_ms) - 1))], all_ms[-1]))
        for size, hid in ids.items():
            b = books[hid]
            check(not b.bad, "W2 the %s hive's ledger through both days: every stock within its cap, no line down without its "
                  "fallback, nobody dead, nobody held failing (%s)" % (size, {k: v[:3] for k, v in b.bad.items()}))
            dark = sum(1 for r in b.rows if r["failed"])
            check(dark <= 0.2 * len(b.rows), "W2 ... its decks lit (%d of %d samples with one dark)" % (dark, len(b.rows)))
            check(b.mean("loose", 24.0) <= LOOSE, "W2 ... its women held, resting, on their way or in a pen, not left in the corridors "
                  "(%.0f %% loose in the mean of the second day)" % (100 * b.mean("loose", 24.0)))
        names = {"hollow:plan": "the plan", "hollow:levels": "the levels", "hollow:moves": "who is on her way", "hollow:bud": "a bud's growth"}
        check(all(told.get(k) for k in names), "W2 the browser was told: %s" % ", ".join("%s %d" % (v, told.get(k, 0)) for k, v in names.items()))
        ends = [m for m in seen_moves if not m.get("list")]
        full = [m for m in seen_moves if m.get("list")]
        check(full and ends and all(set(x) >= {"nid", "legs"} for m in full for x in m["list"]),
              "W2 ... the walks near them (%d lists), and an empty one when they end (%d)" % (len(full), len(ends)))
        h = H.hives[ids["small"]]
        if al is not None:
            dev = h["devices"].get("%s:%s" % (h["id"], al["id"]))
            from sentient.world import blocks as B
            wa = dev["a"] if dev else None
            if wa:
                run.around(wa[0], wa[2], 1)
                run.ticks(3)
            check(dev is not None and dev["kind"] == al["spec"]["kind"] and any(g.get("slot") == al["id"] for g in h.get("grown") or ()) and
                  s.world.get(*wa) == B.HOLLOW_DEVICE[dev["kind"]],
                  "W2 a %s has grown in its alcove (%s), its body in the world; its bud told in %d steps" %
                  (al["spec"]["kind"], al["id"], len({m.get("gr") for m in buds if m.get("id") == al["id"]})))
        short = {hid: H.hives[hid]["eco"]["stats"].get("looted_short") for hid in ids.values()}
        check(not any(short.values()), "W2 no vault ever offered what the hive no longer had (%s)" % short)

        print("-- W3 three factory hives side by side at the common pace: what a beat costs", flush=True)
        rounds, pace = [], HS.Pace(8)                   # (how fast this machine is meanwhile: a slow one fails no bound)
        for k in range(3):
            h = H.hives[ids["large"]]
            way = tour(h)
            s.player.pos = list(way[k % len(way)])
            if not k:
                run.around(h["x"], h["z"], 4)
            beats, undo = timed_beats(run)
            fly = flight(run, way, 3.0)
            run.ticks(500, lambda i: (fly(i), pace.tick() if i % 20 == 0 else None))
            undo()
            rounds.append({t: (sum(v) / len(v), max(v), len(v)) for t, v in beats.items()})
            if max((v[1] for t, v in rounds[-1].items() if t == "near"), default=0) <= pace.bound(NEAR_MS) and \
                    max((v[1] for t, v in rounds[-1].items() if t != "near"), default=0) <= pace.bound(FAR_MS):
                break
        best = min(rounds, key=lambda r: r.get("near", (0, 0, 0))[1])
        print("     a beat (mean, longest ms of CPU, how many): %s" % [{t: (round(v[0], 1), round(v[1], 1), v[2]) for t, v in r.items()} for r in rounds])
        slow = "on a quiet machine, this one %.2f times as slow" % pace.slow()
        check(best.get("near", (0, 1e9, 0))[2] >= 20 and best["near"][1] <= pace.bound(NEAR_MS),
              "W3 the hive the player is in: a beat of %.1f ms at the longest (<= %.0f %s)" % (best.get("near", (0, 1e9))[1], NEAR_MS, slow))
        rest = [min(r[t][1] for r in rounds if t in r) for t in sorted({t for r in rounds for t in r}) if t != "near"]
        check(rest and max(rest) <= pace.bound(FAR_MS), "W3 the others: %s ms (<= %.0f %s)" % ([round(x, 1) for x in rest], FAR_MS, slow))
        check(not errors.counts(), "W3 nothing went wrong so far (%s)" % (errors.counts(),))
        t_end = t_start + 48 * GH
        run.unload()
        run = None

        print("-- W4 the same two days with nobody near", flush=True)
        run = Run(twin).load()
        s, H = run.s, run.H
        check(off is not None and {BG.tier(H, H.hives[hid]) for hid in ids.values()} == {"far"},
              "W4 the player stands off, every hive far (%s)" % sorted(BG.tier(H, H.hives[hid]) for hid in ids.values()))
        other = {hid: Ledger(H, H.hives[hid]) for hid in ids.values()}
        a_day(run, other.values(), 24.0)
        day1 = {hid: list(b.rows) for hid, b in other.items()}
        a_day(run, other.values(), 24.0)
        stamp("two days away: %s" % other[ids["large"]].line())
        for size, hid, day in (("large", ids["large"], 1), ("small", ids["small"], 2)):
            a, b = Ledger(H, H.hives[hid]), Ledger(H, H.hives[hid])
            n1 = len(day1[hid])
            a.rows = books[hid].rows[:n1] if day == 1 else books[hid].rows
            b.rows = day1[hid] if day == 1 else other[hid].rows
            x, y = a.mean("work", 18.0), b.mean("work", 18.0)
            check(abs(x - y) <= STAFF, "W4 the %s hive on the day the player flew over it: %.0f %% of its women at work, %.0f %% of its "
                  "twin's nobody watched (within %.0f)" % (size, 100 * x, 100 * y, 100 * STAFF))
            off_by = {}
            for k, cap in a.rows[-1]["cap"].items():
                if cap and k in a.rows[-1]["stock"]:
                    u, v = a.mean("stock", 6.0, k) / cap, b.mean("stock", 6.0, k) / cap
                    if abs(u - v) > STOCK:
                        off_by[k] = (round(u, 2), round(v, 2))
            check(not off_by, "W4 ... every stock within %.0f %% of its cap of the twin's (%s)" % (100 * STOCK, off_by))
        for size, hid in ids.items():
            b = other[hid]
            check(not b.bad and b.mean("loose", 24.0) <= LOOSE, "W4 the %s hive left alone keeps every rule too, %.0f %% of its women loose in the "
                  "mean (%s)" % (size, 100 * b.mean("loose", 24.0), {k: v[:3] for k, v in b.bad.items()}))
        check(s.clock.t >= t_end - 1.0 and not errors.counts(), "W4 nothing went wrong (%s)" % (errors.counts(),))
    except Exception:
        traceback.print_exc()
        check(False, "the world sections ran to their end")
    finally:
        try:
            if run is not None:
                run.unload()
        except Exception:
            traceback.print_exc()
        stamp("the world sections")
        for d in (data, twin):
            if keep:
                print("     kept: %s" % d)
            else:
                shutil.rmtree(d, ignore_errors=True)


def main():
    only = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--only=")), None)
    t0 = time.time()
    if "--world" not in sys.argv:
        unit(only)
    if "--unit" not in sys.argv and not only:
        seed = next((int(a) for a in sys.argv[1:] if a.lstrip("-").isdigit()), 4242)
        world(seed, next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--live=")), "v1"), "--keep" in sys.argv)
    print("%s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    for f in FAILS:
        print("  FAILED: " + f)
    return 1 if FAILS else 0


if __name__ == "__main__":                 # (required: the world's process pools import this file again)
    import multiprocessing
    multiprocessing.freeze_support()
    sys.exit(main())
