"""The holding framework's shared ground (package KITD): the faults the builders of the 33 machines found under them, each
proved by a check that failed before its repair.  No world: the stand-in H of tests/hollowstand.py.

    blood       what a release gives back out of the world reaches her body (Devices._body_told)
    absence     however short she was out of the world, what her place did to her is hers (Devices.her_clock, _come_back)
    doors       no machine takes anyone hollow.takeable refuses (put, put_record, a move, alloc's plan)
    looks       a new machine carries its kind's declared colours, a save's the ones it lacks (devices.own_looks)
    crown       every way out of a crowned kind takes the crown off, to its owner, and logs why (Devices._crown_off)
    places      a kind's slot_ok gives a place of a role of its own to whom it is for, by every hand
    husk        a kind whose module does not load is a dead husk that says so, once (devices.Husk)
    junk        a save may hold anything: every saved field put to junk, and the load goes on (heal_device, heal_hold)
    rules       a rule true of a new machine by a missing key, its tile's too, is refused; dev.p.<dial> and world can be read
    sight       an exit or an entry that asks what the Cantor cannot see of a machine is said in the log (kindspec.out_of_sight)
    touches     no row and no class names an intimate or unknown part (kindspec.TOUCHABLE)
    recovery    a hive is offered recovery of its own generator (kindspec.recovery_for)
    aptitudes   an aptitude the Cantor has not is refused at the row; a wrong row leaves a stub, and the others go on
    first_import  any dev_ module may be the first of the Hollow anyone imports
    small       lower_end never rounds up; devices.REFUSED keeps its words by kind
    last_word   no tick after session_done; a session capped by volume alone is refused
    long_step   a held body steps BODY_STEP at most, whatever time was saved up
    core        the vital floor sees the core's heat and cold: no step, no band, no absence takes her past a hard mark
    forgotten   background.forget lets go of a hive, or of the whole world

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_kept.py [section ...]
"""
import contextlib
import copy
import importlib
import io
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
from sentient.core import errors                    # noqa: E402
from sentient.hollow import devices as D            # noqa: E402
from sentient.hollow import kindspec as K           # noqa: E402

FAILS = []
SECTIONS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return ok


def section(fn):
    """A section of the suite: an exception in it is a failure of its own, never the end of the run."""
    def run():
        random.seed(20261223)
        errors.reset()
        D.GUARDED.clear()
        try:
            fn()
        except Exception as e:
            import traceback
            traceback.print_exc()
            check(False, "%s ran (%s: %s)" % (fn.__name__, type(e).__name__, e))
    SECTIONS.append((fn.__name__, run))
    return fn


def said(fn, *a):
    """(what fn returned, what it wrote to the log)."""
    out = io.StringIO()
    with contextlib.redirect_stderr(out), contextlib.redirect_stdout(out):
        r = fn(*a)
    return r, out.getvalue()


# ====================================================================== the stand-in's world: in, out and back
def step(H, dt, scale=1.0):
    """dt real seconds of the server at a clock of `scale`: everyone held in the world updated ten times a second."""
    H.s.clock.scale = scale
    for _ in range(int(round(dt * 20))):
        H.s.tick_n += 1
        H.s.clock.t += 0.05 * scale
        for n in list(H.s.npcs.active.values()):
            if n.d.get("ahold"):
                H.devices.update_held(n, 0.05, 0.05 * scale / 50.0, H.now())


def leave(H, n):
    """Out of the world as the game does it: her record written, the index brought up to it, the person gone."""
    H.s.npcs.index[n.id]["med"] = dict(n.d.get("med") or {})
    H.s.npcs._write(n.to_json())
    H.s.npcs.active.pop(n.id, None)
    H.devices.held.discard(n.id)


def come(H, nid):
    from sentient.life.npc import NPC
    n = NPC(H.s.npcs.load_record(nid))
    n.state, n.next_perceive = "active", 1e18
    H.s.npcs.active[nid] = n
    return n


def beat(H, hive, secs, every):
    """secs clock seconds pass out of the world, the hive's devices worked every `every`."""
    left = float(secs)
    while left > 1e-9:
        d = min(every, left)
        H.s.clock.t += d
        H.devices.work(hive, d, H.now())
        left -= d


def place(kind="basin", cls=None, gen=2, slots=2, **row):
    """(H, hive, a device of a stand-in kind) - forget_kind(kind) when done."""
    HS.standin_kind(kind, cls, slots=slots, holds=True, capacity=True, pose=kind, gen=(gen,), **row)
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=()) if gen == 2 else HS.v1_hive(H)
    return H, hive, HS.device(H, hive, kind, slots=slots)


def person(H, nid="w", seed=3, world=True, **kw):
    n = HS.woman(H, nid, seed=seed, **kw)
    if world:
        H.s.npcs.active[nid] = n
    return n


# ====================================================================== a machine whose one rate can be read off her
class Basin(D.Kind):
    """Holds 300 ml of her blood and gives it back; strain +0.2 a game hour, the same arithmetic in both worlds."""
    slots = 2
    warmth = 0.9
    RATE, CAP, ML = 0.2, 0.9, 300.0

    def st0(self, dev):
        return {"full": 0.0}

    def _strain(self, med, dtc):
        med["strain"] = min(self.CAP, float(med.get("strain") or 0.0) + self.RATE * dtc / D.GAME_HOUR)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        self._strain(n.d.setdefault("med", {}), dtc)
        return []

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        self._strain(sm.setdefault("med", {}), dtc)

    def fill(self, H, dev, slot, n):
        from sentient.hollow import dev_cradle as DC
        n.body.blood -= self.ML
        dev["proc"] = {"ml": {str(slot): self.ML}}
        DC.mirror(n, DC.med_of(n), H.now())

    def give_back(self, H, hive, dev, slot, nid, n):
        from sentient.hollow import dev_cradle as DC
        ml = (dev.get("proc") or {}).get("ml", {}).pop(str(slot), 0.0)
        if ml and n is not None:
            n.body.blood = min(n.body.blood_max, n.body.blood + ml)
        elif ml:
            med = DC.sm_med(H.s.npcs.index[nid])
            loss = DC.blood_now(med, H.now())
            DC.blood_mark(med, max(0.0, loss - ml / med["bmax"]), H.now())
        return ml


@section
def blood():
    for how in ("freed", "bound", "power"):
        H, hive, dev = place("basin", type("Basin1", (Basin,), {}))
        k = D.KINDS["basin"]
        n = person(H)
        H.devices.put(n, dev["id"])
        n.body.blood = 0.9 * n.body.blood_max
        k.fill(H, dev, 0, n)
        step(H, 1.2)
        was = n.body.blood
        leave(H, n)
        beat(H, hive, 10.0, 10.0)
        H.devices.release_record("w", how, by="p" if how == "freed" else None)
        w = come(H, "w")
        check(abs(w.body.blood - was - k.ML) < 0.006 * w.body.blood_max,
              "let out of the world (%s): the %d ml the machine held are in her body on her return (%.0f -> %.0f ml)"
              % (how, k.ML, was, w.body.blood))
        HS.forget_kind("basin")
    # moved on out of the world: her blood goes with her, and the next place's return does not lose it
    H, hive, dev = place("basin", type("Basin2", (Basin,), {}))
    d2 = HS.device(H, hive, "basin", slots=2)
    k = D.KINDS["basin"]
    n = person(H)
    H.devices.put(n, dev["id"])
    n.body.blood = 0.9 * n.body.blood_max
    k.fill(H, dev, 0, n)
    was = n.body.blood
    leave(H, n)
    check(H.devices.put_record("w", d2["id"], how="transfer") is None, "moved to the next machine out of the world")
    w = come(H, "w")
    check(abs(w.body.blood - was - k.ML) < 0.006 * w.body.blood_max,
          "moved on out of the world: what the first machine held is in her body (%.0f -> %.0f ml)" % (was, w.body.blood))
    HS.forget_kind("basin")
    # what a frame drew of her out of the world is as true of a body let out there as of one that comes back into the world
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=())
    ends = []
    for i, freed in enumerate((False, True)):
        fr = HS.device(H, hive, "frame", slots=1)
        n = person(H, "f%d" % i, seed=5)
        H.devices.put(n, fr["id"])
        step(H, 1.2)
        leave(H, n)
    beat(H, hive, 100.0, 20.0)
    H.devices.release_record("f1", "freed", by="p")
    for i in (0, 1):
        n = come(H, "f%d" % i)
        if n.d.get("ahold"):
            H.devices.update_held(n, 0.05, 0.001, H.now())
        ends.append(n.body.blood_loss)
    check(abs(ends[0] - ends[1]) < 0.02 and ends[1] <= 0.33,
          "a frame's draw out of the world: the same loss whether she is let out there or comes back in it (%.3f, %.3f)"
          % tuple(ends))
    check(errors.counts() == {}, "blood: no error in any of it %s" % errors.counts())


@section
def absence():
    rows = []
    for scale in (1.0, 20.0):
        for secs in (0.4, 3.0, 8.0, 17.0, 24.0, 26.0, 90.0):
            for every in (1.0, 12.0, 1e9):
                got = []
                for away in (False, True):
                    H, hive, dev = place("basin", type("Basin3", (Basin,), {}))
                    n = person(H)
                    H.devices.put(n, dev["id"], end_t=None)
                    step(H, 1.5, scale)
                    if away:
                        leave(H, n)
                        if every > 1e8:
                            H.s.clock.t += secs          # (back before any beat came round)
                        else:
                            beat(H, hive, secs, every)
                        n = come(H, "w")
                    else:
                        step(H, secs / scale, scale)     # (the same time in the world)
                    step(H, 2.5, scale)
                    got.append((n.d["med"]["strain"] - Basin.RATE * 0.0, H.now()))
                    HS.forget_kind("basin")
                (a, ta), (b, tb) = got
                # (the clock's own ticks: a real second's work may still wait to be done in either life)
                slack = Basin.RATE * (abs(ta - tb) + 1.1 * scale) / D.GAME_HOUR
                rows.append((abs(a - b) <= slack + 1e-6, scale, secs, every, round(a, 4), round(b, 4)))
    bad = [r[1:] for r in rows if not r[0]]
    check(not bad, "near and far are one life for every length of absence (%d of them, 0.4 to 90 clock s, beats of 1 and 12 s "
          "or none at all): %s" % (len(rows), bad[:4] or "ok"))
    # a real kind whose own tick never looks at the index: the loom
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=())
    dev = HS.device(H, hive, "loom", slots=1)
    hive["eco"]["power"]["bank"] = [1.0] * 3
    n = person(H)
    H.devices.put(n, dev["id"])
    step(H, 3.0)
    leave(H, n)
    beat(H, hive, 24.0, 12.0)
    far = H.s.npcs.index["w"]["med"]["strain"]
    w = come(H, "w")
    step(H, 1.3)
    check(w.d["med"]["strain"] >= far - 1e-6, "the loom: 24 clock s of work out of the world are still hers a second after "
          "her return (%.4f, %.4f)" % (far, w.d["med"]["strain"]))
    # nothing is told twice: a woman just put in, one never away, one whose world never stopped
    H, hive, dev = place("basin", type("Basin4", (Basin,), {"calls": []}))
    k = D.KINDS["basin"]
    k.catch_up = lambda *a, **kw: k.calls.append(a[6])
    n = person(H)
    H.devices.put(n, dev["id"])
    step(H, 3.0, 60.0)
    check(k.calls == [], "a woman just put in has been nowhere: no catch_up, at 60 x too (%s)" % k.calls)
    leave(H, n)
    beat(H, hive, 10.0, 5.0)
    step(H, 0.0)
    come(H, "w")
    step(H, 0.2)
    check(len(k.calls) == 1 and 9.0 <= k.calls[0] <= 72.0, "back after 10 clock s: told once, how long (%s)" % k.calls)
    HS.forget_kind("basin")
    # an older save's hold keeps no clock of hers: nothing of it is worked twice
    H, hive, dev = place("basin", type("Basin5", (Basin,), {}))
    n = person(H)
    H.devices.put(n, dev["id"])
    step(H, 1.5)
    leave(H, n)
    sm = H.s.npcs.index["w"]
    sm["med"]["strain"] = 0.4
    for key in ("clk", "inw"):
        sm["taken"].pop(key, None)
    H.s.clock.t += 500.0
    w = come(H, "w")
    H.devices.update_held(w, 0.05, 0.001, H.now())
    check(abs(w.d["med"]["strain"] - 0.4) < 1e-6, "an older save: the index is taken over as it stands, nothing added (%.4f)"
          % w.d["med"]["strain"])
    HS.forget_kind("basin")
    # her session's end stops the time worked for her on the way back, and its goal is met once
    H, hive, dev = place("basin", type("Basin6", (Basin,), {"ends": []}))
    k = D.KINDS["basin"]
    k.session_done = lambda *a, **kw: k.ends.append(a[-1])
    k.session_s = lambda *a, **kw: 10.0
    n = person(H)
    H.devices.put(n, dev["id"])
    step(H, 1.2)
    leave(H, n)
    H.s.clock.t += 20.0
    w = come(H, "w")
    step(H, 1.2)
    check(w.d["med"]["strain"] <= Basin.RATE * 10.1 / D.GAME_HOUR and len(k.ends) == 1,
          "back past her session's end: worked up to it and no further, its end met once (%.4f, %d)"
          % (w.d["med"]["strain"], len(k.ends)))
    HS.forget_kind("basin")
    check(errors.counts() == {}, "absence: no error in any of it %s" % errors.counts())


@section
def doors():
    """No machine takes anyone hollow.takeable refuses: every door of the framework, in the world and out of it, taken
    already or not - and the same woman without it goes in."""
    from sentient.hollow import alloc as A
    from sentient.hollow import background as BG
    from sentient.hollow import takeable, takeable_id
    word = "not one it takes"
    due = {"t0": 0.0, "due": 1e9}
    kinds = [k for k, v in sorted(D.KINDS.items()) if v.holds and 2 in K.SPECS[k]["gen"]]
    wrong = []
    for kind in kinds:
        for world in (True, False):
            for taken in (True, False):
                for barred in (True, False):
                    H = HS.stand_h()
                    hive = HS.v2_hive(H, kinds=())
                    dev = HS.device(H, hive, kind)
                    n = person(H, world=world)
                    if taken:
                        H.mark_taken(n.d, hive, "a1", how="grab", stage="taken")
                    if barred:
                        n.body.pregnant = dict(due)
                    H.s.npcs._write(n.to_json())
                    if world:
                        why = H.devices.put(n, dev["id"], None, "a1")
                    else:
                        why = H.devices.put_record("w", dev["id"], None, by="a1")
                    if (why == word) != barred or (barred and any(dev["occ"])):
                        wrong.append((kind, world, taken, barred, why))
    check(not wrong, "put and put_record refuse her at each of the %d kinds, taken already or not, and take her otherwise: %s"
          % (len(kinds), wrong[:4] or "ok"))
    check(word in D.Devices.REFUSALS, "the refusal has its words for the player")
    H, hive, dev = place("basin")
    n = person(H, world=False)
    sm = H.s.npcs.index["w"]
    H.mark_taken(sm, hive, "a1", how="grab", stage="taken")
    sm["ax"] = "captive"
    check(BG._refuse(H, hive, "w", sm, dev) is None, "a move out of the world is planned for one it may take")
    sm["preg"] = dict(due)
    check(BG._refuse(H, hive, "w", sm, dev) == word and BG.move(H, hive, "w", dev["id"], "x", 1, (), H.now()) is not None
          and not hive.get("moves"), "and none for one it may not")
    check(not takeable(sm) and not takeable_id(H.s.npcs, "w") and not takeable(None) and not takeable({"sex": "f"}),
          "takeable: what cannot be read is refused")
    # nor anyone who is not dressed: whoever a hive holds wears her clothes (it never touches them)
    sm.pop("preg", None)
    rec = H.s.npcs.load_record("w")
    rec.setdefault("body", {}).pop("pregnant", None)
    worn, got = rec["outfit"], []
    for wears in (worn, {k: v for k, v in worn.items() if k in ("hat", "feet_inner", "feet_outer")}, {}, worn):
        rec["outfit"] = wears
        H.s.npcs._write(rec)
        got.append(takeable_id(H.s.npcs, "w"))
    check(got == [True, False, False, True], "takeable: a woman in her clothes, never one without them (%r)" % got)
    HS.forget_kind("basin")
    # the Cantor's plan: she is nobody it plans a machine for; one a machine holds already is still cared for
    def plan(**kw):
        c = dict({"nid": "w", "sex": "f", "age": 30.0, "alive": True, "med": {}, "st": "pen"}, **kw)
        return "w" in A._Decision({"now": 0.0, "cands": [c], "devices": []}, None, random.Random(1)).by_nid
    check(plan() and not plan(preg=due) and plan(preg=due, dev="d1", st="sess"),
          "alloc plans nothing for her from a pen, and still cares for one a machine holds")


@section
def looks():
    """A new machine carries its kind's declared colours; an older save's gets the ones it lacks and keeps its own."""
    from sentient.hollow import panel as P
    from sentient.hollow import panel_math as PM

    def kind():
        return type("Lamp", (D.Kind,), {"controls": P.Controls(
            cos=[P.Cos("haze", "color", "Haze", "#c9a8e8"), P.Cos("ember", "range", "Glow", 0.5, lo=0.0, hi=1.0, step=0.05)])})
    HS.standin_kind("lamp", kind(), slots=1, holds=True, pose="lamp")
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=())
    spec = {"id": "lamp:1", "kind": "lamp", "a": [3, 0, 3], "f": 0, "slots": 1, "deck": 1, "hall": "hall"}
    move = lambda x, y, z: (x, y + 60, z)                                      # noqa: E731
    dev = H.devices.make(hive, spec, move, 0)
    want = PM.cos_default(P.compiled("lamp").cos_fields)
    check(bool(want) and dev["cfg"] == want == H.devices.tile(hive, dev)["cfg"],
          "a new machine carries its declared colours, in its record and on its tile (%s)" % dev["cfg"])
    check(dev["v"] > 1, "and they are newer than the stamp's bare tile, so a chunk that arrives shows them")
    for old, new in (({}, want), (None, want), (7, want), ({"ember": 0.9}, dict(want, ember=0.9)),
                     (dict(want, haze="#102030"), dict(want, haze="#102030"))):
        d = dict(copy.deepcopy(dev), cfg=old, v=5)
        hive["devices"][d["id"]] = d
        H.devices.dirty.clear()
        H.devices.index_hive(hive)
        check(d["cfg"] == new and (d["id"] in H.devices.dirty) == (d["cfg"] != old), "a save's machine with cfg %r: %r" % (old, d["cfg"]))
    HS.forget_kind("lamp")
    # the first generator's kinds, table or none, are drawn as they always were
    v1 = [k for k in sorted(D.KINDS) if 1 in K.SPECS[k]["gen"]]
    got = {k: H.devices.make(hive, dict(spec, kind=k, id=k + ":1"), move, 0) for k in v1}
    check(len(v1) == 14 and all(d["cfg"] == {} and d["v"] == 1 for d in got.values()),
          "the %d kinds of the first generator: their looks as before" % len(v1))
    check(errors.counts() == {}, "looks: no error in any of it %s" % errors.counts())


@section
def crown():
    """Whatever lets her go from a crowned kind, the crown comes off with her, to whom it belongs, and the log says why."""
    from sentient.hollow import holds as HOLDS
    from sentient.hollow import economy as ECO
    kinds = [k for k in D.CROWNED if D.KINDS[k].holds]
    ways = ("freed", "rescued", "bound", "floor", "power", "gone", "admin", "capture")
    bad = []
    for kind in kinds:
        for why in ways:
            for world in (True, False):
                H = HS.stand_h()
                hive = HS.v2_hive(H, kinds=())
                dev = HS.device(H, hive, kind)
                n = person(H)
                H.devices.put(n, dev["id"], None, "a1")
                if not n.d.get("crown"):
                    bad.append((kind, why, world, "never crowned"))
                    continue
                n.d.setdefault("captive", {}).update(b=0.9, frantic=0.5)
                stock, inv = ECO.stock_of(hive, "crowns"), len(H.s.player.inv.slots)
                by = "p" if why == "freed" else None
                if world:
                    m0 = D.body_mark(n.body)
                    H.devices.release(n, why, by=by)
                    d, worse = n.d, D.body_worse(m0, n.body)
                else:
                    leave(H, n)
                    H.devices.release_record("w", why, by=by)
                    d, worse = H.s.npcs.load_record("w"), None
                back = ECO.stock_of(hive, "crowns") - stock
                got = len(H.s.player.inv.slots) - inv
                log = [e["text"] for e in H.events if "crown" in e["text"]] if hasattr(H, "events") else None
                kept = why not in D.CROWN_OFF_WITH
                ok = not d.get("ahold") and not d.get("crown") and not worse and d["captive"]["b"] <= 0.6 and \
                    "crown" not in ((d.get("hollow_scar") or {}).get("kinds") or ()) and \
                    back == (1 if kept else 0) and got == (1 if why == "freed" else 0) and \
                    (len(log) == 1 and D.CROWN_WHY[why] in log[0] if kept else not log)
                if not ok:
                    bad.append((kind, why, world, bool(d.get("crown")), d["captive"].get("b"), back, got, worse, log))
    check(not bad, "%s: out by %s, in the world and out of it - the crown off once, no scar, her belief let go (the mind's own 0.6 at most), to the hand that "
          "freed her or into the hive's stock, and the reason in the log: %s" % (kinds, ", ".join(ways), bad[:3] or "ok"))
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=())
    a, b = HS.device(H, hive, "loom"), HS.device(H, hive, "loom", i=9)
    n = person(H)
    H.devices.put(n, a["id"], None, "a1")
    H.devices.put(n, b["id"], None, "a1")
    check(n.d["ahold"]["dev"] == b["id"] and bool(n.d.get("crown")), "moved on to another crowned kind she wears it still")
    leave(H, n)
    H.devices.put_record("w", a["id"], None, by="a1")
    rec = H.s.npcs.load_record("w")
    check(rec["ahold"]["dev"] == a["id"] and bool(rec.get("crown")) and ECO.stock_of(hive, "crowns") == ECO.STOCK0["crowns"] and
          not [e for e in H.events if "crown" in e["text"]], "and out of the world: nothing counted, nothing logged")
    bad = []
    for gen in (2, 1):
        for kind in kinds:
            for how in ("put", "transfer", "record"):
                H = HS.stand_h()
                hive = HS.v2_hive(H, kinds=()) if gen == 2 else HS.v1_hive(H)
                a, b = HS.device(H, hive, kind), HS.device(H, hive, "frame", i=9)
                n = person(H)
                H.devices.put(n, a["id"], None, "a1")
                n.d.setdefault("captive", {}).update(b=0.9, frantic=0.5)
                stock, m = ECO.stock_of(hive, "crowns"), len(H.events)
                if how == "record":
                    leave(H, n)
                    r, d = H.devices.put_record("w", b["id"], None, by="a1"), H.s.npcs.load_record("w")
                else:
                    r, d = getattr(H.devices, how)(n, b["id"], None, "a1"), n.d
                log = [e["text"] for e in H.events[m:] if "crown" in e["text"]]
                ok = r is None and d["ahold"]["dev"] == b["id"] and not d.get("crown") and d["captive"]["b"] == 0.9 and \
                    ECO.stock_of(hive, "crowns") == stock + (gen == 2) and "crown" not in ((d.get("hollow_scar") or {}).get("kinds") or ()) and \
                    (len(log) == 1 and D.CROWN_WHY.get("moved", "?") in log[0] if gen == 2 else not log)
                if not ok:
                    bad.append((gen, kind, how, r, bool(d.get("crown")), d["captive"].get("b"), ECO.stock_of(hive, "crowns") - stock, log))
    check(not bad, "moved on to a kind that needs none, in the world and out of it, it comes off, into a factory hive's stock, "
          "once, and its log says so (the first hives count none); that she is held she knows still: %s" % (bad[:3] or "ok"))
    H = HS.stand_h()
    hive = HS.v1_hive(H)
    n = person(H)
    H.devices.put(n, HS.device(H, hive, "loom")["id"], None, "a1")
    m = len(H.events)
    H.devices.release(n, "power")
    check(not n.d.get("crown") and len(H.events) == m, "in a hive of the first kind it comes off too, and its log is as it always was")
    check(errors.counts() == {}, "crown: no error in any of it %s" % errors.counts())


@section
def places():
    """A place with a role of its own: only those its kind's slot_ok lets have it are given it, by every hand."""
    from sentient.hollow import alloc as A
    from sentient.hollow import background as BG
    asked = []

    def slot_ok(self, hive, dev, slot, sm):
        """Place 0 is anybody's, place 1 a mender's."""
        asked.append((hive is not None and hive.get("id"), slot, sm is not None))
        return slot == 0 or bool(sm and (sm.get("skills") or {}).get("healing", 0.0) > 0.5)
    H, hive, dev = place("ward", type("Ward", (D.Kind,), {"slot_ok": slot_ok}))
    a, b, m = (person(H, i, seed=k, world=False) for k, i in enumerate("abm"))
    for i in "abm":
        sm = H.s.npcs.index[i]
        sm.update(ax="captive", taken={"hive": hive["id"], "stage": "taken"},
                  skills={"healing": 0.9 if i == "m" else 0.0})
    check([H.devices.free_slot(dev, i) for i in "abm"] == [0, 0, 0] and H.devices.free_slot(dev) == 0, "all free: the first, for each of them")
    check(H.devices.put_record("a", dev["id"], None) is None and dev["occ"] == ["a", None], "the first is taken")
    got = [(H.devices.free_slot(dev, i), BG.free_slot(dev, i, hive, H.s.npcs.index[i])) for i in ("b", "m", None) if i] + \
        [(H.devices.free_slot(dev), BG.free_slot(dev, None, hive))]
    check(got == [(None, None), (1, 1), (None, None)], "the mender's place is given to a mender alone, in the world and out of it (%s)" % got)
    check(H.devices.put_record("b", dev["id"], None) == "full" and BG.move(H, hive, "b", dev["id"], "x", 1, (), H.now()) == "full",
          "anyone else is told it is full")
    mv = BG.move(H, hive, "m", dev["id"], "x", 1, (), H.now())
    check(isinstance(mv, dict) and mv["slot"] == 1, "and a move for the mender is given it")
    BG.cancel(H, hive, "m")
    check(all(x[0] == hive["id"] for x in asked), "the hook is always asked with its hive")

    def open_places(n):
        snap = {"now": 0.0, "hive": hive, "cands": [], "devices": [{"id": dev["id"], "kind": "ward", "deck": 1, "slots": 2, "free": n}],
                "kinds": dict(K.SPECS)}
        return sum(p[3] for p in A._Decision(snap, None, random.Random(1)).free.get("ward") or ())
    check(open_places(1) == 0, "alloc counts no place its plan may not fill (%s)" % open_places(1))
    dev["occ"][0] = None
    check(open_places(2) == 1, "and the one it may (%s)" % open_places(2))
    HS.forget_kind("ward")
    H, hive, dev = place("ward")
    check(H.devices.free_slot(dev) == 0 and BG.free_slot(dev) == 0 and open_places(2) == 2, "a kind without the hook: any place, as before")
    HS.forget_kind("ward")
    H, hive, dev = place("ward", type("Ward2", (D.Kind,), {"slot_ok": lambda self, *a: 1 / 0}))
    r, _ = said(H.devices.free_slot, dev)
    check(r is None and errors.counts(), "a hook that raises gives no place away, and is reported")
    HS.forget_kind("ward")


@section
def husk():
    """A kind whose module does not load: a dead husk under its name, said once; its records kept, whoever it held let go."""
    from sentient.hollow import background as BG
    from sentient.hollow import panel as P
    row, kind = K.SPECS["lung"], D.KINDS["lung"]
    live = row["live"]
    try:
        for was_live in (True, False):
            HS.standin_kind("lung", slots=2, holds=True, capacity=True, pose="lung")
            K.SPECS["lung"]["live"] = was_live
            H = HS.stand_h()
            hive = HS.v2_hive(H, kinds=())
            dev = HS.device(H, hive, "lung", slots=2)
            a, b = person(H, "a"), person(H, "b", seed=4)
            H.devices.put(a, dev["id"])
            H.devices.put(b, dev["id"])
            dev["proc"], dev["st"] = {"breath": 3.0}, {"kept": 1}
            leave(H, b)
            saved = json.loads(json.dumps(dev))
            D.KINDS.pop("lung")
            errors.reset()
            errors._notes.clear()
            _, out = said(D.load_kinds)
            _, again = said(D.load_kinds)
            k = D.KINDS.get("lung")
            check(k is not None and isinstance(k, D.Husk) and out.count("HUSK") == 1 and "dev_" in out and not again,
                  "the husk is registered and said once, by its file: %r" % out.strip()[:120])
            check(not K.live("lung"), "no hive builds another")
            H.devices.index_hive(hive)
            step(H, 0.3)
            for f in (lambda: H.devices.work(hive, 1.0, H.now()), lambda: BG.work_one(H, hive, dev, H.now() + 1.0)):
                f()
            rec = H.s.npcs.load_record("b")
            check(not a.d.get("ahold") and not rec.get("ahold") and dev["occ"] == [None, None] and
                  H.s.npcs.index["b"]["taken"].get("stage") == "loose", "whoever a save has in it is let go, in the world and out of it")
            why = (H.devices.put(person(H, "c", seed=5), dev["id"]), H.devices.put_record("b", dev["id"], None))
            check(why == ("it holds nobody", "it holds nobody"), "and it takes nobody (%s, %s)" % why)
            check(H.devices.tile(hive, dev)["kind"] == "lung" and P.compiled("lung") is None and
                  (dev["proc"], dev["st"]) == (saved["proc"], saved["st"]), "it is still drawn, and its records wait for the module")
            check(errors.counts() == {}, "husk: no error in any of it %s" % errors.counts())
            HS.forget_kind("lung")
    finally:
        K.SPECS["lung"], D.KINDS["lung"] = row, kind
        row["live"] = live
    # the row may speak of what only the class has: a session its own session_s ends, a dial of its table
    ses = {"kind": "session", "cap_vol": {"ml": 300.0}}
    chore = {"job": "tend", "caste": ("drone",), "when": [["dev.p.rate", "<", 0.5]], "w": 1.0, "dur": 4.0, "needs": {}, "fn": "tend"}
    whole = type("Whole", (D.Kind,), {"controls": P.Controls(dials=[P.Dial("rate", "Rate", 0.0, 1.0, 0.1, 0.6)]),
                                      "session_s": lambda self, *a: 600.0})
    for what, more in (("capped by volume alone", {"session": ses}), ("with a chore that reads a dial", {"chores": [chore]}),
                       ("with both", {"session": ses, "chores": [chore]})):
        HS.standin_kind("zzz", type("Whole", (whole,), {}), slots=1, holds=True, pose="zzz", **more)
        K.SPECS["zzz"]["live"] = True
        try:
            said(lambda: D.register(type("Whole", (whole,), {"kind": "zzz"})))
            D.KINDS.pop("zzz")
            errors._notes.clear()
            _, out = said(D.load_kinds)
            check(isinstance(D.KINDS.get("zzz"), D.Husk) and out.count("HUSK") == 1 and not K.live("zzz"),
                  "a live kind %s, its module broken: a husk, and the import goes on" % what)
        except Exception as e:
            check(False, "a live kind %s, its module broken, stops the import: %s" % (what, e))
        finally:
            HS.forget_kind("zzz")
    # and should one not even make a husk, the others do
    real = D._husk
    for k_ in ("yyy", "zzz"):
        HS.standin_kind(k_, slots=1, holds=True, pose=k_)
        D.KINDS.pop(k_)

    def breaks(k_):
        if k_ == "yyy":
            raise ValueError("no husk for it")
        return real(k_)
    D._husk = breaks
    try:
        said(D.load_kinds)
        check(isinstance(D.KINDS.get("zzz"), D.Husk) and "yyy" not in D.KINDS and errors.counts(), "one that makes no husk is reported, the next one stands")
    except Exception as e:
        check(False, "one that makes no husk stops the rest: %s" % e)
    finally:
        D._husk = real
        HS.forget_kind("yyy")
        HS.forget_kind("zzz")


JUNK = (None, True, 5, -3, 1e300, float("nan"), float("inf"), "x", "", [], [None], ["x", 0, 0, 0], [[1, 2]], {}, {"x": "y"}, {"0": [1]})


@section
def junk():
    """A save may hold anything: every field of a hive's device table, of a device and of a held woman's record put to
    junk, one by one - the load goes on, the machine works or is left out, and she can always be let go."""
    from sentient.life.npc import NPC

    def scene(kind):
        H = HS.stand_h()
        hive = HS.v2_hive(H, kinds=())
        dev = HS.device(H, hive, kind)
        n = person(H)
        H.devices.put(n, dev["id"], None, "a1")
        step(H, 1.2)
        leave(H, n)
        return H, hive, dev

    def live(H, hive, did, world):
        """The load and what follows it: the lookups, the tile, a beat, her in the world a second, and out."""
        H.devices.index_hive(hive)
        dev = hive["devices"].get(did)
        if dev is not None:
            json.dumps(H.devices.tile(hive, dev))
            json.dumps(H.devices.state(hive, dev))
        H.devices.work(hive, 20.0, H.now())
        if world:
            n = NPC(H.s.npcs.load_record("w"))
            n.state, n.next_perceive = "active", 1e18
            H.s.npcs.active["w"] = n
            step(H, 1.3)
            H.devices.release(n, "freed", by="p")            # (nobody held: nothing happens)
            left, at = n.d.get("ahold"), n.pos
        else:
            H.devices.release_record("w", "freed", by="p")
            left, at = H.s.npcs.load_record("w").get("ahold"), H.s.npcs.load_record("w")["pos"]
        assert not left, "she is still held"
        assert all(isinstance(c, (int, float)) and math.isfinite(c) for c in at), "she is nowhere"
        assert dev is None or "w" not in dev["occ"], "her place still has her"
        sm = H.s.npcs.index["w"]
        assert (sm.get("taken") or {}).get("stage") != "held", "the index still has her held"

    def fuzz(what, of, fields, kinds):
        bad, count = [], 0
        for ki, kind in enumerate(kinds):
            for fi, key in enumerate(fields(kind)):
                for vi, v in enumerate(JUNK):
                    for world in (True, False):
                        if "all" not in sys.argv and (vi + fi + ki) % len(kinds) != 0 or (vi + ki) % 2 == world and "all" not in sys.argv:
                            continue                # (each field and value at one kind, in the world or out: `all` runs every one)
                        errors.reset()
                        H, hive, dev = scene(kind)
                        did, count = dev["id"], count + 1
                        of(H, hive, dev)[key] = copy.deepcopy(v)
                        try:
                            _, out = said(live, H, hive, did, world)
                            if errors.counts():
                                bad.append((kind, key, v, world, sorted(errors.counts())[:2]))
                        except Exception as e:
                            bad.append((kind, key, v, world, "%s: %s" % (type(e).__name__, e)))
        errors.reset()
        check(not bad, "%s: %d loads with one field junk, nothing raised or reported, she is let go each time: %d bad %s"
              % (what, count, len(bad), bad[:6] or "ok"))
    kinds = ("frame", "cradle", "loom")
    H, hive, dev = scene("frame")
    fuzz("the hive's lookups", lambda H, hive, dev: hive, lambda k: ("consoles", "devices"), ("frame",))
    fuzz("a saved device", lambda H, hive, dev: dev, lambda k: sorted(set(scene(k)[2]) | {"res", "ws", "wt", "tray", "g", "hub", "walk"}), kinds)
    rec = lambda H: H.s.npcs.records["w"]                                      # noqa: E731
    fuzz("her record", lambda H, hive, dev: rec(H), lambda k: ("ahold", "med", "taken", "crown", "captive"), kinds)
    fuzz("her hold", lambda H, hive, dev: rec(H)["ahold"], lambda k: sorted(rec(scene(k)[0])["ahold"]), kinds)
    fuzz("her med record", lambda H, hive, dev: rec(H)["med"], lambda k: sorted(rec(scene(k)[0])["med"]), kinds)
    fuzz("her index entry", lambda H, hive, dev: H.s.npcs.index["w"], lambda k: ("taken", "med"), kinds)
    fuzz("her place on the index", lambda H, hive, dev: H.s.npcs.index["w"]["taken"],
         lambda k: sorted(scene(k)[0].s.npcs.index["w"]["taken"]), kinds)
    # a sound record is left exactly as it is
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=())
    changed = []
    for i, kind in enumerate(sorted(D.KINDS)):
        spec = {"id": kind + ":1", "kind": kind, "a": [i, 0, 3], "f": 1, "slots": max(0, D.KINDS[kind].slots), "deck": 1, "hall": "hall"}
        dev = json.loads(json.dumps(H.devices.make(hive, spec, lambda x, y, z: (x, y + 60, z), 0)))
        was = copy.deepcopy(dev)
        if not D.heal_device(dev["id"], dev) or dev != was:
            changed.append((kind, [k for k in dev if dev.get(k) != was.get(k)]))
    check(not changed, "a sound record of every one of the %d kinds is not touched: %s" % (len(D.KINDS), changed or "ok"))


def _refused(fn, *a, **kw):
    """The message a check refuses with, or None."""
    try:
        fn(*a, **kw)
    except ValueError as e:
        return str(e)
    return None


@section
def rules():
    """What a row's rules may say: nothing that a bare machine satisfies by a key it has not; the dials; the world."""
    from sentient.hollow import panel as P

    def row(when, **kw):
        c = {"job": "tend", "caste": ("drone",), "when": when, "w": 1.0, "dur": 4.0, "needs": {}, "fn": "tend"}
        return HS_K(chores=[c], **kw)

    def HS_K(**kw):
        try:
            HS.standin_kind("ruled", type("Ruled", (D.Kind,), {"st0": lambda self, dev: {"w": 0.1}}),
                            slots=1, holds=True, pose="ruled", st={"w": 0.1}, **kw)
        finally:
            HS.forget_kind("ruled")
    traps = ([["dev.proc.stopped", "is", False]], [["dev.proc.stopped", "!=", True]], [["dev.proc.mode", "not in", ["a", "b"]]],
             [["dev.proc.stopped", "is", False], ["dev.broken", "is", False], ["hive.stock.plates", ">=", 1]],
             {"any": [[["dev.occ", ">", 0]], [["dev.proc.stopped", "is", False]]]}, [["dev.proc.x", "==", None]])
    got = [_refused(row, r) for r in traps]
    check(all(m and "just made" in m for m in got), "a rule that is TRUE of a new machine by a missing key is refused, and told why: %s"
          % [r for r, m in zip(traps, got) if not m])
    good = ([["dev.proc.stopped", "is", True]], [["dev.st.on", "is", False], ["dev.broken", "is", False]],
            [["dev.occ", ">", 0], ["dev.proc.carried", "is", False]], [["dev.tray.hands", ">=", 1], ["dev.proc.fresh", "is", False]],
            [["dev.st.w", "!=", 0.5]], [], None)
    got = [(r, _refused(row, r)) for r in good]
    check(not any(m for _, m in got), "and the sound ones pass, those beside a clause a new machine fails too: %s" % [g for g in got if g[1]])
    bad = [[["dev.proc.x", "is", False]], ("rest",), "over"]
    check(_refused(HS_K, exit=[tuple(bad)]) and _refused(HS_K, stops=[bad[0]]), "an exit and a stop are held to it too")
    ctx = K.context(dev={"st": {}}, hive={})
    both = lambda r, c: (K.test(r, c), K.compile_rule(r)(c))                   # noqa: E731
    check(both([["dev.st.on", "is", False]], ctx) == (False, False) and
          both([["dev.st.on", "is", False]], K.context(dev={"st": {"on": False}})) == (True, True),
          "a tile that does not say `on` is of a machine that runs")
    # the world
    body = {"energy": 0.5}
    w = [["world", "==", 0]]
    calm = {"any": [[["world", "==", 0]], [["mind.fear", "<", 0.4]]]}
    check(both(w, K.context()) == (True, True) and both(w, K.context(body=body)) == (False, False) and
          both([["world", ">=", 1]], K.context(body=body, mind={})) == (True, True), "world: 1 with her body there to be read, else 0")
    check(both(calm, K.context()) == (True, True) and both(calm, K.context(body=body, mind={"fear": 0.9})) == (False, False) and
          both(calm, K.context(body=body, mind={"fear": 0.1})) == (True, True), "an entry rule can ask her fear only where it can be known")
    check(_refused(HS_K, entry=calm) is None, "and a row may say so")
    # the dials
    dial = P.Dial("rate", "Rate", 0.0, 1.0, 0.1, 0.6)
    cls = type("Dialled", (D.Kind,), {"controls": P.Controls(dials=[dial])})
    chore = {"job": "tend", "caste": ("drone",), "when": [["dev.p.rate", "<", 0.5]], "w": 1.0, "dur": 4.0, "needs": {}, "fn": "tend"}
    HS.standin_kind("dialled", cls, slots=1, holds=True, pose="dialled", chores=[chore])
    r = [["dev.p.rate", "<", 0.5]]
    at = [both(r, K.context(dev={"kind": "dialled", "slots": 1, "p": p})) for p in ({}, {"rate": 0.3}, {"rate": 0.6}, None)]
    check(at == [(False, False), (True, True), (False, False), (False, False)], "a rule reads the dial as it is set, else the hive's setting (%s)" % at)
    check(both([["dev.p.rate", ">", 0.5]], K.context(dev={"kind": "dialled", "p": {}})) == (True, True), "(the hive's own 0.6 where nobody moved it)")
    HS.forget_kind("dialled")
    chore = dict(chore, when=[["dev.p.rats", "<", 0.5]])
    m = _refused(HS.standin_kind, "dialled", cls, slots=1, holds=True, pose="dialled", chores=[chore])
    HS.forget_kind("dialled")
    check(m and "rats" in m, "a dial the table has not is refused at registration: %s" % m)
    # the tile: a key the row names and the kind's st0 leaves out is missing on every new machine
    base = {"slots": 1, "holds": True, "pose": "tiled", "st": {"reed": 0.1}}
    kinds = {"left out": type("Tiled", (D.Kind,), {"st0": lambda self, dev: {"on": True}}),
             "set": type("Tiled", (D.Kind,), {"st0": lambda self, dev: {"on": True, "reed": False}}),
             "lost": type("Tiled", (D.Kind,), {"st0": lambda self, dev: {"reed": dev["sc"][0]}})}
    got = {}
    for how, c in kinds.items():
        for r in ([["dev.st.reed", "is", False]], [["dev.st.reed", "!=", 1]], [["dev.st.reed", "not in", [1, 2]]],
                  [["dev.st.reed", ">=", 1]], [["dev.st.reed", "is", False], ["dev.occ", ">", 0]]):
            got[how, json.dumps(r)] = _refused(HS.standin_kind, "tiled", c, chores=[dict(chore, when=r)], **base)
            HS.forget_kind("tiled")
    bad = [r for (how, r), m in got.items() if how == "left out" and m]
    check(len(bad) == 3 and all("just made" in m for m in got.values() if m),
          "a rule true of a new machine by a tile key its st0 leaves out is refused at registration (%s)" % bad)
    check(not [k for k, m in got.items() if m and k[0] != "left out"],
          "one its st0 sets passes, and so does a kind whose st0 needs a real place: %s" % [k for k, m in got.items() if m])
    gone = [[["dev.st.reed", "is", False]], ("rest",), "over"]
    m = [_refused(HS.standin_kind, "tiled", kinds["left out"], **dict(base, **kw)) for kw in
         ({"exit": [tuple(gone)]}, {"stops": [gone[0]]}) if not HS.forget_kind("tiled")]
    HS.forget_kind("tiled")
    check(all(m), "an exit and a stop are held to the tile too: %s" % m)


@section
def sight():
    """What the Cantor can see of a machine: an exit or an entry that asks more is said in the log, by its name."""
    from sentient.hollow import alloc as A, cantor as CA
    H, hive, dev = place()
    rec = CA._devices_snap(H, hive)[0]
    full = dict(dev, on=False, jam=True, fault=True, broken=True, slots=3, deck=2, wear=0.7, out=1, tray={"haem": 4},
                st={"rec": 2.0}, proc={"restless": 2.0}, p={"rate": 0.9}, occ=["a", "b"], svc_t=0.0, p_low=True)
    shown = {f: full[f] for f in rec if f in full and f not in ("free", "hall")}
    read = lambda p, d: K._getter(p)({"dev": d, "now": 9e5})                   # noqa: E731
    paths = ["dev." + k for k in K.DEV_DEFAULTS] + ["dev.st.rec", "dev.proc.restless", "dev.tray.haem"]
    seen = sorted(p[4:] for p in paths if read(p, full) == read(p, shown) and read(p, full) != read(p, {}))
    check(seen == sorted(K.CANTOR_DEV), "the Cantor's record holds what kindspec says it does (%s)" % seen)
    row = dict(slots=1, holds=True, pose="stand", st={"rec": 0.0})
    cls = type("Blind", (D.Kind,), {"st0": lambda self, dev: {"rec": 0.0}})

    def grown(name, **kw):                                 # (live, without the thirty fields a live row must give)
        HS.standin_kind(name, cls, **kw)
        K.SPECS[name]["live"] = True
        D.register(cls)
    ex = lambda *r: [(list(r), ("rest",), "over")]                             # noqa: E731
    says = {}
    for name, kw in (("proc", {"exit": ex(["dev.proc.restless", ">=", 1.0])}), ("tile", {"exit": ex(["dev.st.rec", ">=", 1.0])}),
                     ("any", {"exit": ex({"any": [[["med.hoarse", ">", 0.5]], [["dev.wear", ">", 0.5]]]})}),
                     ("entry", {"entry": [["dev.on", "is", True]]}),
                     ("sound", {"exit": ex(["med.hoarse", ">=", 0.6], ["dev.broken", "is", True]),
                                "entry": [["held_h", ">=", 2.0], ["hive.power", ">", 0.1], ["notes.calm", ">", 0.2]]})):
        says[name] = said(lambda: grown("blind_" + name, **dict(row, **kw)))[1]
        HS.forget_kind("blind_" + name)
    want = {"proc": "exit[0] asks dev.proc.restless", "tile": "exit[0] asks dev.st.rec", "any": "exit[0] asks dev.wear",
            "entry": "entry asks dev.on"}
    check(all(says[k].count("cannot see it") == 1 and "blind_%s: %s" % (k, w) in says[k] for k, w in want.items()),
          "a live kind's exit or entry on what the Cantor cannot see is said, by name: %s" % says)
    check("cannot see it" not in says["sound"], "and one on her record, the hive or a broken machine is not: %r" % says["sound"])


@section
def touches():
    """The hard rule at the door: no row and no class names an intimate part, or one the body does not know."""
    from sentient.life.body import PARTS
    check(set(K.TOUCHABLE) == {p for p, v in PARTS.items() if not v[5]} == {p for p in PARTS if D.touchable(p)},
          "the registry's list is the body's own, less the intimate parts")
    body = {"fed": True, "warmth": 0.9, "exertion": 0.0, "stasis": False, "posture": "seated"}
    never = ("chest", "pelvis", "buttocks", "breast", "groin", "genitals", "torso", "l_wrist", "", "Chest", 5, None)
    for part in never:
        m = _refused(HS.standin_kind, "touchy", slots=1, holds=True, pose="touchy", body=dict(body, touches=((part, "pressure", 0.2),)))
        HS.forget_kind("touchy")
        check(bool(m), "a row that touches %r is refused: %s" % (part, (m or "")[:90]))
        m2 = _refused(HS.standin_kind, "touchy", slots=1, holds=True, pose="touchy", v2={"body": dict(body, touches=((part, "cold", 0.2),))})
        HS.forget_kind("touchy")
        cls = type("Touchy", (D.Kind,), {"touches": ((part, "pressure", 0.2),)})
        m3 = _refused(HS.standin_kind, "touchy", cls, slots=1, holds=True, pose="touchy")
        HS.forget_kind("touchy")
        check(bool(m2) and bool(m3), "... in a factory hive's own view of the row, and on the class itself")
    m = _refused(HS.standin_kind, "touchy", slots=1, holds=True, pose="touchy", body=dict(body, touches=(("l_forearm", "pressure", 0.2), ("back", "warmth", 0.1))))
    HS.forget_kind("touchy")
    check(m is None, "the others pass")
    bad = [(k, t) for k, v in D.KINDS.items() for t in (v.touches or ()) if t[0] not in K.TOUCHABLE]
    check(not bad, "none of the %d kinds touches one %s" % (len(D.KINDS), bad))


@section
def recovery():
    """A hive is offered recovery only of its own generator."""
    row, was = K.SPECS["arbour"], K.SPECS["arbour"]["live"]
    try:
        row["live"] = True
        rec, row["recovery"] = row["recovery"], {"prio": 0, "treats": ("blood", "water"), "vitals": ()} if not row["recovery"] else row["recovery"]
        for need in (None,) + tuple(K.VITALS):
            v1, v2 = K.recovery_for(need, 1), K.recovery_for(need, 2)
            check(all(1 in K.SPECS[k]["gen"] for k in v1) and v1 == ("cradle", "berth"), "gen 1, %s: %s" % (need, v1))
            if need in (None, "blood"):
                check("arbour" in v2, "gen 2, %s: %s" % (need, v2))
        row["recovery"] = rec
    finally:
        row["live"] = was


@section
def aptitudes():
    """A row naming an aptitude the Cantor has not is refused at its own door, and only it."""
    from sentient.hollow import alloc as A
    fit = {"apt": (("skill.crafts", 1.0), ("low.med.hush", 0.5)), "hist": ()}
    ok = lambda t: _refused(HS.standin_kind, "apt", slots=1, holds=True, pose="apt", fit={"apt": ((t, 1.0),)})   # noqa: E731
    for t in ("skilz.crafts", "low.skilz", "skill.", "rest", "low.low.calm", "low."):
        m = ok(t)
        HS.forget_kind("apt")
        check(bool(m), "an aptitude %r is refused: %s" % (t, (m or "")[:110]))
    for t in ("calm", "low.rested", "skill.crafts", "low.med.hush", "hands.x", "body.energy", "ledger.sap", "med.grade.apex"):
        m = ok(t)
        HS.forget_kind("apt")
        try:
            A._check_apt("t", t)
        except ValueError as e:
            m = m or "the allocator: %s" % e
        check(m is None, "%s passes, here and at the allocator (%s)" % (t, m))
    check(set(K.APT_PREFIX) == set(A._APT_PREFIX) - {"low."} and set(K.APT_NAMES) == set(A._APT_NAMES), "the two lists are one")
    raw = dict(importlib.import_module("sentient.hollow.kspec.loom").ROW)
    raw["fit"] = {"apt": (("skilz.crafts", 1.0),)}
    row = K._row("loom", raw)
    check(row["live"] is False and row["block"] == K.SPECS["loom"]["block"] and row["key"] == "loom" and not row["fit"],
          "a wrong row leaves a stub, not live, on its own block")
    was = K.SPECS["loom"]
    try:
        K.SPECS["loom"] = row
        A._Plan({k: dict(r, **(r["v2"] or {})) for k, r in K.SPECS.items() if r["live"]})
        check("loom" not in K.recovery_for(None, 2), "and the allocator's tables are built without it")
    except Exception as e:
        check(False, "the allocator's tables beside a wrong row: %r" % (e,))
    finally:
        K.SPECS["loom"] = was
    check(_refused(K._row, "loom", {k: v for k, v in raw.items() if k != "block"}), "(without its block nothing can stand in: raised)")


@section
def first_import():
    """Any module of a kind may be the first of the Hollow anyone imports."""
    import subprocess
    code = ("import sys; import sentient.hollow.%s as M; import sentient.hollow.devices as D, sentient.hollow.kindspec as K; "
            "k = '%s'; print(len(D.KINDS), sum(isinstance(v, D.Husk) for v in D.KINDS.values()), sum(not r['live'] for r in K.SPECS.values()), "
            "all(sys.modules[type(v).__module__].__dict__ is next((f.__globals__ for f in vars(type(v)).values() if hasattr(f, '__globals__') "
            "and f.__module__ == type(v).__module__), sys.modules[type(v).__module__].__dict__) for v in D.KINDS.values()), "
            "M is sys.modules[M.__name__] and all(m.__name__ != M.__name__ or m is M for m in list(sys.modules.values()) if hasattr(m, '__name__')))")
    want = None
    for name in ("devices", "dev_basic", "dev_cradle", "dev_frame", "dev_memory", "dev_tally"):
        r = subprocess.run([sys.executable, "-B", "-c", code % (name, name)], cwd=ROOT, capture_output=True, text=True, timeout=120)
        got = r.stdout.strip().splitlines()[-1:] if r.returncode == 0 else [r.stderr.strip()[-200:]]
        want = want or got
        check(got == want and got[0].endswith("True True") and got[0].split()[1] == "0",
              "%s first: kinds, husks, not live, each kind of the module everyone sees: %s" % (name, got))


@section
def small():
    """The end of a session is never put later by its rounding; one kind's junk never fills another's count."""
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=())
    dev = HS.device(H, hive, "frame")
    n = person(H)
    H.devices.put(n, dev["id"], None, "a1")
    bad = []
    tk = H.s.npcs.index["w"]["taken"]
    for i in range(400):
        n.d["ahold"]["end_t"] = tk["end_t"] = 1e9
        t = 5000.0 + i * 0.0373
        got = D.lower_end(H, "w", t)
        if not (t - 0.1001 < got <= t + 1e-6) or n.d["ahold"]["end_t"] != got or tk["end_t"] != got:
            bad.append((t, got))
    check(not bad, "an end lowered to t is at t or a tenth before it, in her hold and the index: %d bad %s" % (len(bad), bad[:3]))
    was = dict(D.REFUSED)
    try:
        D.REFUSED.clear()
        for i in range(3000):
            H.devices._refused(D.KINDS["frame"], "junk%d" % i, "unknown")
        H.devices._refused(D.KINDS["loom"], "crush", "unknown")
        got = [k for k in D.REFUSED if k[0] == "loom"]
        check(got == [("loom", "crush", "unknown")], "a word refused at the loom is counted by name, whatever the frame was sent: %s" % got)
        check(sum(D.REFUSED.values()) == 3001 and len(D.REFUSED) < 100, "and every refusal is counted, in %d words" % len(D.REFUSED))
    finally:
        D.REFUSED.clear()
        D.REFUSED.update(was)


@section
def last_word():
    """session_done is the last a kind's procedure hears of her: nothing it empties is filled again after it."""
    log = []

    class Emptied(D.Kind):
        def session_s(self, H, hive, dev, slot, med):
            return 20.35

        def tick(self, H, hive, dev, slot, n, ah, dtc, now):
            log.append(("tick", round(dtc, 2)))
            pr = dev.setdefault("proc", {})
            pr["cup"] = pr.get("cup", 0.0) + dtc

        def session_done(self, H, hive, dev, slot, nid, n, sm, now):
            log.append(("done", round(dev.setdefault("proc", {}).get("cup", 0.0), 1)))
            dev["proc"]["cup"] = 0.0
    HS.standin_kind("emptied", Emptied, slots=1, holds=True, pose="emptied")
    try:
        for scale in (1.0, 7.0):
            del log[:]
            H = HS.stand_h()
            hive = HS.v2_hive(H, kinds=())
            dev = HS.device(H, hive, "emptied")
            n = person(H)
            H.devices.put(n, dev["id"], None, "a1")
            for _ in range(int(60 / scale)):
                step(H, 1.0, scale=scale)
            at = [i for i, x in enumerate(log) if x[0] == "done"]
            check(len(at) == 1 and at[0] == len(log) - 1 and dev["proc"]["cup"] == 0.0,
                  "clock x%g: done once, no tick after it, the cup empty (%s, then %s)" % (scale, log[-2:], dev["proc"]["cup"]))
            check(abs(log[-1][1] - 20.35) < 0.35, "... and all her work was in the cup by then (%s of 20.35 s)" % (log[-1:],))
    finally:
        HS.forget_kind("emptied")
    try:
        HS.standin_kind("vols", slots=1, holds=True, pose="vols", session={"kind": "session", "cap_vol": {"ml": 300.0}})
        K.SPECS["vols"]["live"] = True                          # (a stub's module may be empty yet; a live kind's not)
        m = _refused(D.register, type("Vols", (D.Kind,), {"kind": "vols"}))
        check(m and "session_s" in m, "a live kind capped by volume alone, and no session_s: refused, for it would never end (%s)" % m)
        m = _refused(D.register, type("Vols", (D.Kind,), {"kind": "vols", "session_s": lambda self, H, hive, dev, slot, med: 100.0}))
        check(m is None, "with one it passes (%s)" % m)
    finally:
        HS.forget_kind("vols")


@section
def long_step():
    """No body leaves its band in one step, however much time was saved up (a walk that ended in a fever of 43 C)."""
    from sentient.life import body as BD
    tick0, seen, most = BD.Body.tick, [], getattr(D, "BODY_STEP", 10.0)

    def tick(self, dt, env, *a, **kw):
        r = tick0(self, dt, env, *a, **kw)
        seen.append((dt, self.temp, self.alive))
        return r
    worked = [k for k, r in K.SPECS.items() if r["live"] and r["holds"] and not r["body"]["stasis"]]
    BD.Body.tick = tick
    try:
        for kind in worked:
            for par in (0, 1):
                H = HS.stand_h()
                hive = HS.v2_hive(H, kinds=())
                dev = HS.device(H, hive, kind)
                n = person(H)
                H.devices.put(n, dev["id"], None, "a1")
                step(H, 1.2)
                if not n.d.get("ahold"):
                    continue
                n.ahold_rt["par"] = par
                del seen[:]
                for _ in range(40):                          # (each on the tick her parity skips, and a clock that runs fast)
                    H.s.tick_n += 2
                    H.s.clock.scale = 600.0
                    H.s.clock.t += 0.05 * 600.0
                    if n.d.get("ahold"):
                        H.devices.update_held(n, 0.05, 0.6, H.now())
                ran = sum(x[0] for x in seen)
                top = max([x[0] for x in seen] or [0.0])
                hot = max([x[1] for x in seen] or [37.0])
                ok = seen and top <= most + 1e-6 and hot <= HARD[1] and all(x[2] for x in seen) and n.alive
                if not ok or par == 1:
                    check(ok, "%s, parity %d: %d steps, %.0f clock s, the longest %.1f s, the hottest %.2f C" % (kind, par, len(seen), ran, top, hot))
        # the worst a step can do, over every exertion and dress - and what one saved-up step of 1000 s does
        def worst(secs, cold=False):
            out = []
            for i in range(41):
                for w in (0.0, 0.5, 0.9, 1.3, 1.6, 2.0, 3.0):
                    b = BD.Body(sex="f", age=30.0)
                    b.temp = 35.9 if cold else 37.7
                    tick0(b, secs, dict(D.HIVE_ENV, warmth=w, exertion=i / 40.0), secs / 50.0)
                    out.append(b.temp)
            return min(out) if cold else max(out)
        check(worst(most) < 39.0 and worst(most, True) > 34.0, "from the band's edges, one step of BODY_STEP at any exertion, "
              "in any dress: %.2f C at most, %.2f at least" % (worst(most), worst(most, True)))
        check(worst(1000.0) > 43.0, "(a step of 1000 s would reach %.2f C)" % worst(1000.0))
        # hot, exerted, wrapped up; and cold
        b = BD.Body(sex="f", age=30.0)
        b.temp, b.adrenaline = 37.7, 1.0
        tick0(b, most, dict(D.HIVE_ENV, warmth=2.0, exertion=1.0), most / 50.0)
        check(b.temp <= HARD[1], "the hottest work, one step of BODY_STEP: %.2f C" % b.temp)
        b.temp = 35.9
        tick0(b, most, dict(D.HIVE_ENV, warmth=0.0, exertion=0.0, temp_c=-10.0), most / 50.0)
        check(b.temp >= HARD[0], "the coldest: %.2f C" % b.temp)
    finally:
        BD.Body.tick = tick0


HARD = (37.0 - D.FLOOR["cold"][2], 37.0 + D.FLOOR["heat"][2])      # 34.0, 40.5: past these a working machine holds nobody


@contextlib.contextmanager
def watched(seen):
    """Every step of a held body goes into seen: (its seconds, the core after it, alive)."""
    from sentient.life import body as BD
    tick0 = BD.Body.tick

    def tick(self, dt, env, *a, **kw):
        r = tick0(self, dt, env, *a, **kw)
        seen.append((dt, self.temp, self.alive))
        return r
    BD.Body.tick = tick
    try:
        yield tick0
    finally:
        BD.Body.tick = tick0


@section
def core():
    """The vital floor sees the core's heat and cold: the guard before a step, the band a row may ask for, an absence."""
    from sentient.items import clothing as C
    from sentient.life import body as BD
    top = getattr(D, "BODY_STEP", 1e9)

    def body(t, adr=0.0, **kw):
        b = BD.Body(sex="f", age=30.0)
        b.temp, b.adrenaline = t, adr
        for k, v in kw.items():
            setattr(b, k, v)
        return b
    got = [D.lethal_step(body(t), 10.0, 0.0) for t in (42.95, 28.05, 37.0, 35.5, 39.0)]
    check(got == ["heat", "cold", None, None, None], "a step from the lethal line of heat or cold is seen, a sound one passes (%s)" % got)
    got = (D.lethal_step(body(37.7, 0.17), 476.0, 0.08), D.lethal_step(body(35.9), 476.0, 0.0))
    check(got == ("heat", "cold"), "and a step so long that its drift would reach one (%s, %s)" % got)
    check(not [1 for e in range(11) for a in (0.0, 0.5, 1.0) for w in (0.0, 1.0) for t in (35.5, 39.0)
               if D.lethal_step(body(t, a, wet=w), 10.0, e / 10.0)], "no step of ten seconds from any band is ever refused for it")
    # what the guard reckons with is never less than what the body does
    short, lo, hi = [], 99.0, 0.0
    drift = getattr(D, "temp_drift", lambda *a: (0.0, 0.0))
    for secs in (10.0, 60.0, 476.0):
        for ex in (0.0, 0.08, 0.1, 0.3, 0.55, 1.0):
            for warm in (0.0, 0.9, 1.37, 1.94, 3.0):
                for adr in (0.0, 0.17, 0.5, 1.0):
                    for wet in (0.0, 1.0):
                        for t in (35.5, 37.2, 39.0):
                            b = body(t, adr, wet=wet, energy=0.0)
                            b.effects.append(["sedation", 1.0, 900.0])
                            up, down = drift(b, secs, ex)
                            b.tick(secs, dict(D.HIVE_ENV, warmth=warm, exertion=ex), secs / 50.0)
                            if not min(t - down, 36.6) - 1e-6 <= b.temp <= max(t + up, 37.5) + 1e-6:
                                short.append((secs, ex, warm, adr, wet, t, round(b.temp, 2), round(up, 2), round(down, 2)))
                            if secs == 10.0:
                                lo, hi = min(lo, b.temp), max(hi, b.temp)
    check(not short, "the drift it reckons with is never less than the body's own (%s)" % short[:3])
    check(HARD[0] <= lo and hi <= HARD[1], "from the edges of the widest band a row may ask for, worn out, sedated, soaked, at any work, in "
          "any dress, one step stays inside the hard marks: %.2f to %.2f C" % (lo, hi))
    for band in ((34.0, 37.7), (35.0, 37.7), (35.9, 39.5), (35.9, 41.0)):
        try:
            HS.standin_kind("oven", slots=1, holds=True, pose="oven", body={"fed": True, "temp_band": band})
            check(False, "a row whose band reaches the floor's soft marks is refused %s" % (band,))
        except Exception as e:
            check("temp_band" in str(e), "a row whose band reaches the floor's soft marks is refused %s: %s" % (band, str(e)[:90]))
        HS.forget_kind("oven") if "oven" in K.SPECS else None

    def oven(ex, warm, band=None, **hooks):
        row = {"fed": True, "warmth": warm, "exertion": ex, "stasis": False, "posture": "seated"}
        if band:
            row["temp_band"] = band
        cls = type("Oven", (D.Kind,), dict(hooks, warmth=warm, exertion=ex))
        HS.standin_kind("oven", cls, slots=1, holds=True, pose="oven", body=row)
        H = HS.stand_h()
        hive = HS.v2_hive(H, kinds=())
        dev = HS.device(H, hive, "oven")
        n = person(H)
        H.devices.put(n, dev["id"], None, "a1")
        return H, hive, dev, n

    def run(H, n, dt, scale):
        H.s.tick_n += 1
        H.s.clock.scale = scale
        H.s.clock.t += dt * scale
        if n.d.get("ahold"):
            H.devices.update_held(n, dt, dt * scale / 50.0, H.now())

    def saved_up(H, n, secs, scale, adr=None):
        """secs clock seconds, half of them on the tick her parity skips."""
        if not n.d.get("ahold"):
            return
        n.ahold_rt["par"] = H.s.tick_n & 1
        for _ in range(2):
            if adr is not None:
                n.body.adrenaline = adr
            run(H, n, secs / 2.0 / scale, scale)
    # the Vigil's scene: a woman standing still in a dress of 1.37, a little afraid, 476 clock s saved up at 60 x
    worn, real = [], C.outfit_warmth
    try:
        C.outfit_warmth = lambda outfit: 1.37
        for ex in (0.08, 0.1):
            for adr in (0.0, 0.07, 0.17):
                H, hive, dev, n = oven(ex, 0.9)
                run(H, n, 0.05, 1.0)
                run(H, n, 0.05, 1.0)
                n.body.temp = 37.2
                seen = []
                with watched(seen):
                    for _ in range(4):
                        saved_up(H, n, 476.0, 60.0, adr)
                worn.append((ex, adr, round(max([x[1] for x in seen] or [99.0]), 2), n.alive and bool(n.d.get("ahold"))))
                HS.forget_kind("oven")
    finally:
        C.outfit_warmth = real
    check(all(x[2] <= HARD[1] and x[3] for x in worn), "476 clock s saved up at 60 x, exertion 0.08 and 0.1, a dress of 1.37: held, alive, "
          "the hottest %.2f C (%s)" % (max(x[2] for x in worn), worn))
    # the guard by itself: with no bound on the step she is let go before it, never dead in the machine
    was = getattr(D, "BODY_STEP", None)
    env = D.HIVE_ENV
    try:
        D.BODY_STEP = 1e9
        for what, ex, warm, adr in (("hot", 1.0, 1.37, 1.0), ("cold", 0.0, 0.0, 0.0)):
            D.HIVE_ENV = env if what == "hot" else dict(env, temp_c=-40.0)
            H, hive, dev, n = oven(ex, warm)
            run(H, n, 0.05, 1.0)
            run(H, n, 0.05, 1.0)
            n.body.effects.append(["sedation", 1.0, 9000.0]) if what == "cold" else None
            seen = []
            with watched(seen):
                for _ in range(4):
                    saved_up(H, n, 1000.0, 60.0, adr)
            temps = [x[1] for x in seen] or [37.0]
            check(n.alive and not n.d.get("ahold") and (n.d.get("failing") or {}).get("v") == ("heat" if what == "hot" else what) and HARD[0] <= min(temps) and max(temps) <= HARD[1],
                  "%s, a step of 1000 s and no BODY_STEP: the guard lets her go before it (%d steps, %.2f to %.2f C, failing: %s)"
                  % (what, len(seen), min(temps), max(temps), n.d.get("failing")))
            HS.forget_kind("oven")
    finally:
        D.HIVE_ENV = env
        if was is None:
            del D.BODY_STEP
        else:
            D.BODY_STEP = was
    # the widest band a row may ask for, near and far, a long absence, 60 x; and a kind whose own code pushes the core too
    lim = getattr(K, "TEMP_LIMITS", (34.0, 39.5))
    bad, n_steps = [], 0
    for what, ex, warm, push in (("hot", 1.0, 3.0, 0.0), ("cold", 0.0, 0.0, 0.0), ("heating", 0.55, 3.0, 9.0), ("chilling", 0.0, 0.0, -9.0)):
        def tick(self, H, hive, dev, slot, n, ah, dtc, now, push=push):
            n.body.temp += push
            return []

        def catch_up(self, H, hive, dev, slot, n, ah, dtc, now, push=push):
            n.body.temp += push
        for par in (0, 1):
            for far in (None, 20.0, 40 * D.GAME_HOUR):
                H, hive, dev, n = oven(ex, warm, lim, **({"tick": tick, "catch_up": catch_up} if push else {}))
                run(H, n, 0.05, 1.0)
                n.body.temp = lim[1] if warm else lim[0]
                n.body.wet = 0.0 if warm else 1.0
                if far:
                    leave(H, n)
                    beat(H, hive, far, 20.0)
                    if not H.s.npcs.load_record("w").get("ahold"):
                        bad.append((what, far, "let go out of the world"))
                        HS.forget_kind("oven")
                        continue
                    n = come(H, "w")
                seen, held = [], []
                with watched(seen):
                    for i in range(30):
                        n.body.adrenaline = 1.0 if warm else 0.0
                        run(H, n, 476.0 / 60.0 if i % 7 == par else 0.05, 60.0)
                        held.append(n.body.temp)
                n_steps += len(seen)
                temps = [x[1] for x in seen] + held
                if not n.alive or not seen or min(temps) < HARD[0] - 1e-6 or max(temps) > HARD[1] + 1e-6 or max(x[0] for x in seen) > top + 1e-6 or \
                        (bool(n.d.get("ahold")) == bool(push)):
                    bad.append((what, par, far, len(seen), round(min(temps), 2), round(max(temps), 2), n.alive, bool(n.d.get("ahold")), n.d.get("failing")))
                HS.forget_kind("oven")
    check(not bad, "the widest band %s, hot and cold, near, 20 s and 40 game hours away, at 60 x: never past %s C in %d steps; a machine "
          "that pushes her to a hard mark loses her to the floor: %s" % (lim, HARD, n_steps, bad[:4] or "ok"))
    said_ = [k for k in errors._notes if isinstance(k, tuple) and k[0] == "hollow-death-in-device"]
    check(errors.counts() == {} and not said_, "core: no error, no death said %s %s" % (errors.counts(), said_))


@section
def forgotten():
    """background.forget lets go of all it keeps of a hive, or of every one, and a hive forgotten alive goes on."""
    import gc
    import weakref
    from sentient.hollow import background as BG

    class Rec(dict):                                         # (a dict that can be watched)
        __slots__ = ("__weakref__",)

    def beaten(hid):
        H = HS.stand_h()
        hive = Rec(HS.v2_hive(H, kinds=("frame", "loom")))
        hive["id"] = hid
        H.hives = {hid: hive}
        BG.io(H, hive, "k", lambda: None)
        BG.cursor(H, hive, 20.0, H.now())
        return H, hive
    kept = (BG._ORD, BG._IOQ, BG._BUD, BG.LAST)
    BG.forget()
    H, hive = beaten("ha")
    H2, other = beaten("hb")
    check(all("ha" in k for k in kept[1:]) and BG.queued(hive) == 1, "a hive beaten is kept (%s)" % [sorted(k) for k in kept])
    BG.forget("ha")
    BG.forget("ha")
    check(not any("ha" in k for k in kept) and BG.queued(other) == 1, "forget(hid): that one only, however often")
    BG.cursor(H, hive, 20.0, H.now() + 20.0)
    check(BG.io(H, hive, "k", lambda: None) and BG.io_step(H, hive, H.now() + 40.0) == 1, "forgotten alive, it goes on")
    ref = weakref.ref(hive)
    del H, hive
    gc.collect()
    held = ref() is not None
    BG.forget()
    BG.forget()
    try:
        from sentient.hollow import economy as ECO
        ECO.forget()
    except Exception:
        pass
    gc.collect()
    check(not any(kept) and ref() is None, "forget(): nothing kept, and the record leaves memory (held before: %s)" % held)


def main():
    want = [a for a in sys.argv[1:] if a != "all"]
    t0 = time.time()
    for name, run in SECTIONS:
        if not want or name in want:
            print("== " + name)
            run()
    print("\n%d failure(s)  (%.1f s)" % (len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
