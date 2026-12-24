"""Growth, repair and decline of a v2 hive (plan.md WP-16; economy_minds.md 3 with integration N-7, N-17, P-1, G-19, 3.5
and R6's chore rows; audit A5): the stand-ins (no world, < 5 s) and one world (W1-W5 ~20 s; W6 walks a failing hive's
women out for real, a minute or two more).

  U1  wear: (0.3 + 0.7 x activity) x (1 + 0.5 x (1 - rhythm)) / (12 x 24) a game hour, x2 on a deck failed a game day;
      closed form - one game day in one beat = 24 beats of 50 s = 1200 beats of 1 s, sliced (every fault, repair, break
      and regrowth at the same moment, the same materials spent); the slices look at every device at least every 20 s;
      one clot-silk for two repairs due seconds apart: the one due first, whatever the beats
  U2  a fault: at wear 1 (the exact moment inside the beat), shown on the tile (st.fault), economy.mult x0.5 (within its
      0.6..1.4 clamp), a repair chore open; no second fault while one stands
  U3  repair: unseen (another deck than the player's, or far) with a Wright and the materials, 1 gh after the fault -
      clot-silk 1 + plates 1 (+ a gem for the glass and coil kinds, + neural silk for the neural), all or nothing; wear
      back to 0; never in the player's sight (the world's Wright's chore), never without a Wright, waiting while the
      materials are short and done at once when they come
  U4  broken: a fault left 2 game days breaks the device (off, st.broken); a woman in it is let go and placed at once -
      out of the world into a free place of her kind, a failing one to recovery, none free to a pen; in the world with
      a Keeper's order (prio 3) - never left in a broken machine
  U5  regrowth: unseen 2 gh after the break, bloom 1 + clot-silk 2; st.gr 0 -> 1 over half a game day; then new (on,
      wear 0, upgrades and flaw gone, its state fresh, the anchor put back by place_blocks); a v1 hive stays broken
  U6  the plan: the persistent bottleneck over the remembered needs of what a kind makes; live kinds only (a non-live
      kind's alcove never grows); the cap len(hive["grown"]) 4/6/8; 2 a kind, grown and queued counted; the queue 2; a
      design names any growable kind, the hive's own plan only built kinds at x1.5 plates and silk; nothing it cannot
      hold the materials of (the bloom cap) - a wait
  U6w the Works' kinds that make nothing: another Ossuary Stack or Decanter when what it keeps lies full, never when the
      hive is short of it; another Shunt while ways stand (ways.need); nothing of it remembered while none is live
  U7  the growth queue: paid all at once, the grow chore 4 gh after (unseen), a game day of work while the hive has a
      Wright, the bud steps (send_bud), manager.grow_device at the end, the hollow_grow effect for a browser near; the
      queue's shape is what manager.plan_msg's buds read ({slot, gr}); closed form over the beat's length; materials
      short at one beat and there at the next: paid at that beat's end
  U8  upgrades: a design and a plate, dev["up"] + 1 (2 at most), output x1.1 a step where the row names it; a spoiled
      design's flaw: the device faults 2-5 game days later and the designer's note counts it
  U9  walls: a broken hive block remembered (a seal-door's two halves; never a device anchor, never the hive's own
      edit; 64 at most), mended unseen 2 gh after with a plate through place_blocks, never onto a person
  U10 decline and dormancy: the decline flags; no units an hour after the crew was seen -> the hive fails: every woman
      let go of what held her (a device in and out of the world, a pen - out of the world she steps out of its fallen
      door -, a gallery stand through s.displays, a crown), devices off, no escape told and no alarm yet; out of the
      world each walks out (her legs' time to before the gate) and is free there, in the world each is free once out
      of its walls; silent (dead) only after the last; its crew back while it fails: it stirs; no captives and nothing
      at work 3 game days -> silent at once; a record that never had a crew never falls silent
  U11 junk: junk records healed (the queue, the walls, NaN clocks and wear); a v1 hive is never touched; NaN and negative
      beats; the chores' specs for the chore index (WP-23) agree with the effects
  W1  a growth of a v1 kind into a growth slot in a loaded chunk: the record, its blocks and tile at once, the bud steps
      to a browser on 0.05 steps, the hollow_grow effect, the slot no longer a bud in the plan message
  W2  ... into a saved chunk not loaded: the writes queued (hive["edits"]) and made when the chunk loads
  W3  regrowth in the world: the player breaks a device's anchor; unseen, the hive regrows it - the anchor back as a
      tracked write with a Wright's cause, the record new, its tile pushed
  W4  a wall the player broke is remembered and mended unseen with a Wright's cause
  W5  a device breaking under a woman in the world: let go, a Keeper's order for her (prio 3)
  W6  its crew dead with women in it in the world (a pen, a deck-3 device, a gallery stand), by day, the player before
      its gate: it fails - every woman let go, every seal-door in the world fallen - the three (and most of the rest)
      walk out on their own feet and are free out of its walls within W6_SECS, nobody dies; any still in it then is
      kept by her own mind (grieving, hiding...), never by a door - a captive's walk out exists from where she is - and
      it is still failing; set down before its gate she is free, and with the last it falls silent, its marker greyed

    python tests/test_hollow_growth.py [--unit | --world] [seed] [--keep]

Python is run as PYTHONDONTWRITEBYTECODE=1 python3 -B (never -I); the world goes in a fresh temporary folder (TMPDIR).
"""
import copy
import json
import math
import os
import random
import shutil
import sys
import tempfile
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


import hollowstand as HS                                    # noqa: E402
from sentient.hollow import growth as G                      # noqa: E402
from sentient.hollow import economy as ECO                   # noqa: E402
from sentient.hollow import kindspec as K                    # noqa: E402
from sentient.hollow import hive_gen2 as G2                  # noqa: E402
from sentient.hollow import stamp as ST                      # noqa: E402
from sentient.world import blocks as B                       # noqa: E402

GH, DAY = K.GAME_HOUR, K.GAME_DAY
FAR = [4000.5, 61.0, 4000.5]                                 # (the stand-in player: far from every hive - unseen)
_PLAN = {}


# ====================================================================== the stand-ins
def small_plan():
    """A real small plan (build_hive2, trimmed as the fixture is) - its growth slots carry their specs."""
    if "p" not in _PLAN:
        _PLAN["p"] = HS.trim_plan(G2.build_hive2(7, "labor", "small"))
    return copy.deepcopy(_PLAN["p"])


def stand(wrights=2, women=0, kinds=("frame", "berth"), plan=None, seed=1):
    """A stand-in H and a v2 hive (the fixture plan, or `plan`) with `wrights` Wrights and `women` held out of the
    world; H.plans holds its plan, H.grow_device / place_blocks / send_bud are the record-only stand-ins below."""
    H = HS.stand_h()
    hive = HS.v2_hive(H, plan=plan, kinds=HS.first_kinds())
    H.plans = {hive["id"]: plan if plan is not None else HS.load_plan()}
    for i in range(wrights):
        add_unit(H, hive, "wr%d" % i, "wright")
    ids = HS.fill(H, hive, women, kinds=kinds, seed=seed) if women else []
    H.writes, H.buds = [], []
    H.place_blocks = lambda hv, writes, by=None: H.writes.extend([dict(w, by=by) for w in writes]) or \
        {"now": len(writes), "queued": 0, "stamp": 0}
    H.send_bud = lambda hv, aid, gr: H.buds.append((aid, round(gr, 4)))
    H.grow_device = lambda hv, slot, kind=None, by=None: grow_device(H, hv, slot, kind, by)
    H.broadcast_hives = lambda: None
    return H, hive, ids


def add_unit(H, hive, nid, caste):
    H.s.npcs.index[nid] = {"id": nid, "alive": True, "hcaste": caste, "ax": "unit"}
    hive["units"].append(nid)


def grow_device(H, hive, slot, kind=None, by=None):
    """manager.grow_device's record part (its validation, hive["grown"], the plan meta, Devices.make, index_hive): the
    world suite runs the real one."""
    if hive.get("gen") != 2 or hive.get("dead"):
        return None
    pm = H.plans.get(hive["id"])
    if any(isinstance(g, dict) and g.get("slot") == slot for g in hive.get("grown") or ()):
        return None
    al = next((a for a in pm.get("alcoves") or () if a.get("id") == slot), None)
    if al is None:
        return None
    if al.get("spec") is not None:
        if kind not in (None, al["spec"]["kind"]):
            return None
        spec, kind = al["spec"], al["spec"]["kind"]
    else:
        if kind not in (al.get("kinds") or ()):
            return None
        spec = G2.grown_spec(al, kind)
    from sentient.hollow.devices import KINDS
    if kind not in KINDS or not K.live(kind) or B.HOLLOW_DEVICE.get(kind) is None:
        return None
    hive.setdefault("grown", []).append({"slot": slot, "kind": kind, "t": round(H.now(), 1)})
    pm["alcoves"] = [a for a in pm["alcoves"] if a is not al]
    pm.setdefault("devices", []).append(spec)
    to_world, rot = ST.transform(hive, pm)
    dev = H.devices.make(hive, spec, to_world, rot)
    hive["devices"][dev["id"]] = dev
    H.devices.index_hive(hive)
    H.grown_by = getattr(H, "grown_by", []) + [by]
    return dev


def run(H, hive, secs, step=50.0):
    t = 0.0
    while t < secs - 1e-9:
        d = min(step, secs - t)
        H.s.clock.t += d
        t += d
        G.step(H, hive, d, H.now())


def dev_of(hive, kind, i=0, occupied=None):
    ds = sorted((d for d in hive["devices"].values() if d["kind"] == kind and
                 (occupied is None or bool(any(d.get("occ") or ())) == occupied)), key=lambda d: d["id"])
    return ds[i] if len(ds) > i else None


def bloom_store(H, hive):
    """A stand-in Root Bloom's store (bloom 3 more in the cap): the factory's bloom kind is not live yet."""
    if "gb_bloom" not in K.SPECS:
        HS.standin_kind("gb_bloom", stores={"bloom": 3.0}, slots=0, holds=False)
    return HS.device(H, hive, "gb_bloom", deck=2)


def events(H):
    return [e["text"] for e in H.events]


# ====================================================================== U1 wear and the closed form
def race(step, off, order):
    """Two devices (by their order among the ids) crossing wear 1 off clock s apart - B at +30 s, A at +30 s + off -
    with one clot-silk for their unseen repairs (due an hour after each fault): (A mended, B mended) after 2 gh."""
    H, hive, ids = stand(wrights=1, women=0)
    G.flush(H, hive, H.now())
    G.step(H, hive, 1.0, H.now())
    names = sorted(hive["devices"])
    A, B = hive["devices"][names[order[0]]], hive["devices"][names[order[1]]]
    for d in hive["devices"].values():
        d["wear"] = 0.0
    hive["eco"]["stock"]["clotsilk"] = 1.0
    ctx = {"rhythm": ECO.level(hive, "rhythm"), "dark": set()}
    for dev, at in ((B, 30.0), (A, 30.0 + off)):
        dev["wear"] = 1.0 - G._rate(ctx, dev) * at / GH
        dev["gt"] = H.now()
    run(H, hive, 2 * GH, step)
    return bool(A.get("rep_t")), bool(B.get("rep_t"))


def u1_wear():
    H, hive, ids = stand(women=2)
    G.step(H, hive, 1.0, H.now())                          # (growth starts keeping the hive's time)
    idle = dev_of(hive, "berth", occupied=False)
    held = next(d for d in hive["devices"].values() if any(d.get("occ") or ()))
    idle["wear"], held["wear"] = 0.0, 0.0
    w0 = {d["id"]: d.get("wear", 0.0) for d in (idle, held)}
    run(H, hive, GH, 10.0)
    G.flush(H, hive, H.now())
    rh = ECO.level(hive, "rhythm")
    want_idle = 0.3 * (1 + 0.5 * (1 - rh)) / (12 * 24)
    want_held = 1.0 * (1 + 0.5 * (1 - rh)) / (12 * 24)
    got_i = idle["wear"] - w0[idle["id"]]
    got_h = held["wear"] - w0[held["id"]]
    check(abs(got_i - want_idle) < 1e-5 and abs(got_h - want_held) < 1e-5,
          "U1 wear a game hour: idle %.6f (want %.6f), held %.6f (want %.6f; rhythm %.2f)" %
          (got_i, want_idle, got_h, want_held, rh))
    # a deck failed a game day wears x2
    d = K.deck_index(idle)
    hive["eco"]["decline"]["dark_t"][d] = 30.0
    a = idle["wear"]
    run(H, hive, GH, 10.0)
    G.flush(H, hive, H.now())
    check(abs((idle["wear"] - a) - 2 * want_idle) < 1e-5, "U1 on a deck dark a game day: x2 (%.6f)" % (idle["wear"] - a))
    hive["eco"]["decline"]["dark_t"][d] = 0.0
    # the slices: a near beat looks at ceil(N / 20) devices, every device within 20 clock s
    n = len(hive["devices"])
    seen = {}
    for i in range(40):
        H.s.clock.t += 1.0
        before = {k: v.get("gt") for k, v in hive["devices"].items()}
        G.step(H, hive, 1.0, H.now())
        looked = [k for k, v in hive["devices"].items() if v.get("gt") != before[k]]
        for k in looked:
            seen.setdefault(k, []).append(H.now())
        if i == 5:
            per = len(looked)
    gaps = [b - a for ts in seen.values() for a, b in zip(ts, ts[1:])]
    check(per == int(math.ceil(n / 20.0)) and len(seen) == n and max(gaps) <= 20.0 + 1e-6,
          "U1 slices: %d of %d devices a 1 s beat, every device looked at, the longest gap %.0f s (<= 20)" %
          (per, n, max(gaps)))

    # the closed form: one beat of a game day = 24 x 50 s = 1200 x 1 s (sliced)
    def day(step):
        H, hive, ids = stand(wrights=1, women=4)
        devs = sorted(hive["devices"].values(), key=lambda d: d["id"])
        for i, d in enumerate(devs[:14]):
            d["wear"] = 0.955 + 0.0035 * i             # (eight faults spread over the day: more than the clot-silk)
        loom = dev_of(hive, "loom", 2)
        loom["broken"], loom["broken_t"], loom["on"] = True, H.now(), False
        G.step(H, hive, 0.5, H.now() + 0.5)
        H.s.clock.t += 0.5
        run(H, hive, DAY, step)
        G.flush(H, hive, H.now())
        snap = {d["id"]: (d.get("wear", 0.0), bool(d.get("fault")), d.get("fault_t"), d.get("rep_t"),
                          bool(d.get("broken")), d.get("t")) for d in hive["devices"].values()}
        st = {r: round(ECO.stock_of(hive, r), 6) for r in ("clotsilk", "plates", "bloom", "gems", "silk")}
        return snap, st, G.view(hive)["faults"]

    def same(x, y):
        """Two devices' days alike: the wear within 1e-6, every moment within a millisecond, the flags equal."""
        if (x[1], x[4]) != (y[1], y[4]) or abs(x[0] - y[0]) > 1e-6:
            return False
        return all((p is None) == (q is None) and (p is None or abs(p - q) < 1e-3) for p, q in zip(x[2:], y[2:])
                   if not isinstance(p, bool))
    a, b, c = day(DAY), day(50.0), day(1.0)
    diff = [k for k in a[0] if not (same(a[0][k], b[0][k]) and same(a[0][k], c[0][k]))]
    races = []
    for order in ((0, 20), (5, 40), (30, 2)):
        for off in (1.0, 3.0, 7.0):
            races.append((order, off, race(2 * GH, off, order), race(1.0, off, order)))
    bad = [r for r in races if not (r[2] == r[3] == (False, True))]
    check(not bad, "U1 one clot-silk, two unseen repairs due seconds apart: the one due first is mended, in one beat "
          "of 2 gh and in 1 s beats alike - the materials go by the chores' order, not the slices' (%d cases, "
          "differing %s)" % (len(races), bad[:2]))
    nf = sum(1 for v in a[0].values() if v[3] is not None)
    waiting = len(a[2])
    check(not diff and a[1] == b[1] == c[1] and nf >= 4 and waiting >= 2,
          "U1 closed form: one beat of a game day = 24 x 50 s = 1200 x 1 s - every device's wear, fault, repair and "
          "regrowth moments alike (%d repaired, %d still waiting for clot-silk, %d differ: %s), the materials left %s" %
          (nf, waiting, len(diff), [(k, a[0][k], b[0][k], c[0][k]) for k in diff[:2]], a[1]))


# ====================================================================== U2-U3 faults and repairs
def u2_fault():
    H, hive, ids = stand(wrights=0, women=1, kinds=("frame",))
    frame = next(d for d in hive["devices"].values() if d["kind"] == "frame" and any(d.get("occ") or ()))
    m0 = ECO.mult(hive, frame)
    frame["wear"] = 0.999
    rate = G._rate({"rhythm": ECO.level(hive, "rhythm"), "dark": set()}, frame)
    t0 = H.now()
    run(H, hive, 2 * GH, 50.0)
    want_t = t0 + 0.001 / rate * GH
    m1 = ECO.mult(hive, frame)
    tile = H.devices.state(hive, frame)
    check(frame.get("fault") and abs(frame["fault_t"] - want_t) < 0.01 and frame["wear"] == 1.0,
          "U2 the frame faults at wear 1, at the moment it crossed (%.2f, want %.2f)" % (frame.get("fault_t", -1), want_t))
    check(tile["st"].get("fault") == 1, "U2 shown on the tile: st.fault 1 (%s)" % tile["st"])
    check(abs(m1 - max(0.6, 0.5 * m0)) < 1e-6, "U2 economy.mult x0.5 within its 0.6..1.4 clamp (%.3f -> %.3f)" % (m0, m1))
    check((frame.get("ch_t") or {}).get("repair") == frame["fault_t"], "U2 a repair chore open from the fault (%s)" %
          frame.get("ch_t"))
    ft = frame["fault_t"]
    run(H, hive, 2 * GH, 50.0)
    check(frame["fault_t"] == ft and G.view(hive)["faults"] == [frame["id"]], "U2 no second fault while one stands")
    return frame


def u3_repair():
    # unseen, a Wright, the materials: 1 gh after the fault; the materials taken all at once
    H, hive, ids = stand(wrights=1, women=0)
    loom = dev_of(hive, "loom")
    loom["wear"] = 1.0 - 1e-9
    s0 = {r: ECO.stock_of(hive, r) for r in ("clotsilk", "plates", "gems", "silk")}
    run(H, hive, 10.0, 10.0)
    ft = loom.get("fault_t")
    run(H, hive, 2 * GH, 10.0)
    s1 = {r: ECO.stock_of(hive, r) for r in s0}
    check(ft is not None and loom.get("rep_t") == round(ft + GH, 3) and not loom.get("fault") and loom["wear"] < 0.01,
          "U3 repaired unseen 1 gh after the fault (fault %s, repair %s), the wear back to 0 (%.4f)" %
          (ft, loom.get("rep_t"), loom["wear"]))
    check(s0["clotsilk"] - s1["clotsilk"] == 1 and s0["plates"] - s1["plates"] == 1 and s0["gems"] == s1["gems"]
          and s0["silk"] == s1["silk"], "U3 ... clot-silk 1 and a chitin plate 1 taken (%s -> %s)" % (s0, s1))
    check(G.needs_of("repair", {"kind": "dynamo"}) == {"clotsilk": 1, "plates": 1, "gems": 1} and
          G.needs_of("repair", {"kind": "memory"}) == {"clotsilk": 1, "plates": 1, "silk": 1} and
          G.needs_of("repair", {"kind": "vigil"}) == {"clotsilk": 1, "plates": 1, "gems": 1, "silk": 1} and
          G.needs_of("regrow") == {"bloom": 1, "clotsilk": 2} and G.needs_of("wall") == {"plates": 1} and
          G.needs_of("apply") == {"designs": 1, "plates": 1} and G.needs_of("grow") == {},
          "U3 the chores' materials (R6): repair + a gem (glass, coil) + neural silk (neural); regrow, wall, apply, grow")
    dyn = dev_of(hive, "dynamo")
    if dyn is not None:
        g0 = ECO.stock_of(hive, "gems")
        dyn["wear"] = 1.0 - 1e-9
        run(H, hive, 2 * GH, 50.0)
        check(not dyn.get("fault") and dyn.get("rep_t") and g0 - ECO.stock_of(hive, "gems") == 1,
              "U3 the dynamo's repair takes a gem too (%s -> %s)" % (g0, ECO.stock_of(hive, "gems")))
    # in the player's sight (same deck, near): the hive's own hand waits - the world's Wright's chore
    H, hive, ids = stand(wrights=1)
    loom = dev_of(hive, "loom")
    H.s.player.pos = [loom["a"][0] + 2.5, loom["a"][1] + 0.1, loom["a"][2] + 0.5]
    loom["wear"] = 1.0 - 1e-9
    run(H, hive, 3 * GH, 50.0)
    seen_wait = loom.get("fault") and not loom.get("rep_t")
    H.s.player.pos = [loom["a"][0] + 2.5, loom["a"][1] + 30.0, loom["a"][2] + 0.5]    # (right above it: another deck)
    run(H, hive, 100.0, 50.0)
    check(seen_wait and not loom.get("fault") and loom.get("rep_t") is not None,
          "U3 never in the player's sight (3 gh near on its deck: still faulted); from another deck right above it, done")
    # no Wright: never; materials short: waits, done at once when they come (stamped at that beat)
    H, hive, ids = stand(wrights=0)
    loom = dev_of(hive, "loom")
    loom["wear"] = 1.0 - 1e-9
    run(H, hive, 3 * GH, 50.0)
    check(loom.get("fault") and not loom.get("rep_t"), "U3 no Wright in the hive: no unseen repair")
    H, hive, ids = stand(wrights=1)
    loom = dev_of(hive, "loom")
    hive["eco"]["stock"]["clotsilk"] = 0.0
    loom["wear"] = 1.0 - 1e-9
    p0 = ECO.stock_of(hive, "plates")
    run(H, hive, 3 * GH, 50.0)
    p1 = ECO.stock_of(hive, "plates")
    waited = loom.get("fault") and not loom.get("rep_t") and p1 == p0
    hive["eco"]["stock"]["clotsilk"] = 3.0
    t_back = H.now()
    run(H, hive, 50.0, 50.0)
    check(waited and not loom.get("fault") and loom.get("rep_t") == round(t_back, 3) and
          p1 - ECO.stock_of(hive, "plates") == 1,
          "U3 clot-silk short: the fault waits, nothing taken (plates %s -> %s), mended in the beat the clot-silk came "
          "(%s, at %s)" % (p0, p1, loom.get("rep_t"), t_back))
    # the effect called by the chore index (WP-23's chores.do): True only on a fault
    H, hive, ids = stand()
    loom = dev_of(hive, "loom")
    ok0 = G.repair(H, hive, loom, "wr0")
    loom["fault"], loom["fault_t"] = True, H.now()
    ok1 = G.repair(H, hive, loom, "wr0")
    check(not ok0 and ok1 and not loom["fault"] and loom["wear"] == 0.0, "U3 repair(): False with no fault, True on one")


# ====================================================================== U4-U5 broken, regrowth
def u4_broken():
    H, hive, ids = stand(wrights=0, women=3, kinds=("frame",))
    frames = sorted((d for d in hive["devices"].values() if d["kind"] == "frame"), key=lambda d: d["id"])
    a = next(d for d in frames if any(d.get("occ") or ()))
    nid = next(o for o in a["occ"] if o)
    a["wear"] = 1.0 - 1e-9
    run(H, hive, 50.0, 50.0)
    ft = a["fault_t"]
    run(H, hive, 2 * DAY + 100.0, 300.0)
    tile = H.devices.state(hive, a)
    where = (H.s.npcs.index[nid].get("taken") or {}).get("dev")
    check(a.get("broken") and abs(a["broken_t"] - (ft + 2 * DAY)) < 1e-3 and a.get("on") is False and
          tile["st"].get("broken") == 1, "U4 a fault left two game days breaks it (fault %.1f, broken %.1f), off, st.broken" %
          (ft, a.get("broken_t", -1)))
    check(not any(a.get("occ") or ()) and where not in (None, a["id"]) and
          hive["devices"][where]["kind"] == "frame", "U4 its woman let go and placed at once in another frame (%s)" % where)
    # a failing woman goes to recovery; none free -> a pen
    H, hive, ids = stand(wrights=0, women=1, kinds=("frame",))
    a = next(d for d in hive["devices"].values() if d["kind"] == "frame" and any(d.get("occ") or ()))
    nid = next(o for o in a["occ"] if o)
    H.s.npcs.index[nid]["failing"] = True
    a["fault"], a["fault_t"] = True, H.now() - 2 * DAY + 10.0
    run(H, hive, 50.0, 50.0)
    where = (H.s.npcs.index[nid].get("taken") or {}).get("dev")
    check(a.get("broken") and where and hive["devices"][where]["kind"] in K.mend_kinds(2),
          "U4 a failing woman to recovery (%s)" % (hive["devices"].get(where) or {}).get("kind"))
    H, hive, ids = stand(wrights=0, women=1, kinds=("frame",))
    a = next(d for d in hive["devices"].values() if d["kind"] == "frame" and any(d.get("occ") or ()))
    nid = next(o for o in a["occ"] if o)
    for d in hive["devices"].values():                 # (whichever kinds are live: a ward's shelf would take her too)
        if d is not a:
            d["on"] = False
    a["fault"], a["fault_t"] = True, H.now() - 2 * DAY + 10.0
    run(H, hive, 50.0, 50.0)
    pens = [p["id"] for p in hive["pens"] if nid in p["occ"]]
    check(a.get("broken") and pens and (H.s.npcs.index[nid].get("taken") or {}).get("stage") == "pen",
          "U4 no place free: a pen (%s)" % pens)
    # in the world: let go there, a Keeper's order for her (prio 3, why broken)
    H, hive, ids = stand(wrights=0)
    a = dev_of(hive, "frame")
    n = HS.woman(H, "wi", seed=3)
    HS.hold_in(H, hive, a, n, 0)
    a["fault"], a["fault_t"] = True, H.now() - 2 * DAY + 10.0
    run(H, hive, 50.0, 50.0)
    o = [x for x in hive.get("orders") or () if x.get("id") == "wi"]
    check(a.get("broken") and not n.d.get("ahold") and o and o[0]["prio"] == 3 and o[0]["why"] == "broken" and
          o[0]["to"] != a["id"], "U4 a woman in the world: let go there and a Keeper's order for her (%s)" % o)


def u5_regrow():
    H, hive, ids = stand(wrights=1)
    loom = dev_of(hive, "loom")
    loom["up"] = 2
    loom["flaw"] = {"t": H.now() + 9 * DAY, "by": "x"}
    loom["broken"], loom["broken_t"], loom["on"] = True, H.now(), False
    b0, c0 = ECO.stock_of(hive, "bloom"), ECO.stock_of(hive, "clotsilk")
    t0 = H.now()
    run(H, hive, 2 * GH + 0.25 * DAY, 50.0)
    mid = (loom.get("st") or {}).get("gr")
    rg = dict(loom.get("regrow") or {})
    check(rg.get("t0") == round(t0 + 2 * GH, 3) and abs((mid or 0) - 0.5) < 0.01 and
          b0 - ECO.stock_of(hive, "bloom") == 1 and c0 - ECO.stock_of(hive, "clotsilk") == 2,
          "U5 regrowth started unseen 2 gh after the break (%s), bloom 1 + clot-silk 2 taken; st.gr %.3f half way" %
          (rg.get("t0"), mid or -1))
    run(H, hive, 0.25 * DAY + 100.0, 50.0)
    st = loom.get("st") or {}
    check(not loom.get("broken") and loom.get("on") and loom.get("wear", 1) < 0.01 and loom.get("up") == 0 and
          "flaw" not in loom and "gr" not in st and loom.get("t") == round(t0 + 2 * GH + 0.5 * DAY, 3),
          "U5 new at %.1f (want %.1f): on, wear %.4f, up %s, flaw gone, its state fresh (%s)" %
          (loom.get("t", -1), t0 + 2 * GH + 0.5 * DAY, loom.get("wear", -1), loom.get("up"), sorted(st)))
    anchors = [w for w in H.writes if w["cell"] == loom["a"] and w["bid"] == B.HOLLOW_DEVICE["loom"]]
    check(anchors and anchors[-1]["tile"] is None and anchors[-1]["by"] == "wr0",
          "U5 its anchor put back through place_blocks, a Wright's cause (%s)" % anchors[-1:])
    # a v1 hive keeps broken forever
    H1 = HS.stand_h()
    h1 = HS.v1_hive(H1)
    d1 = HS.device(H1, h1, "loom")
    d1["broken"] = True
    snap = json.dumps(h1, sort_keys=True)
    for i in range(30):
        H1.s.clock.t += 600.0
        G.step(H1, h1, 600.0, H1.now())
    check(json.dumps(h1, sort_keys=True) == snap, "U5 a v1 hive: step touches nothing (broken forever)")


# ====================================================================== U6-U7 the plan and the growth queue
def u6_plan():
    plan = small_plan()
    H, hive, ids = stand(plan=plan, women=4)
    g = G._g(hive)
    hive["eco"]["stock"].update({"bloom": 3.0, "plates": 30.0, "silk": 10.0, "gems": 5.0})
    g["need"] = {"gems": 0.9, "lumen": 0.8, "plates": 0.7, "silk": 0.7, "geodes": 0.2}
    e = G.plan(H, hive, H.now())
    check(e is None and (g.get("plan") or {}).get("what") == "wait" and not g["queue"] and not g["can"],
          "U6 the bloom cap under three (no Root Bloom): no growth planned - '%s'" % (g.get("plan") or {}).get("text"))
    bloom_store(H, hive)
    e = G.plan(H, hive, H.now())
    al = next((a for a in plan["alcoves"] if a["id"] == (e or {}).get("slot")), None)
    check(e is not None and al is not None and e["kind"] in ("loom", "frame") and K.live(e["kind"]) and g["can"],
          "U6 with a Root Bloom's store: the bottleneck's kind queued - %s in %s ('%s')" %
          ((e or {}).get("kind"), (e or {}).get("slot"), (g.get("plan") or {}).get("text")))
    check(set(e) >= {"slot", "kind", "t", "paid", "gr"} and e["gr"] == 0.0,
          "U6 the queue entry carries the slot and gr manager.plan_msg's buds read (%s)" % sorted(e))
    from sentient.hollow.manager import HollowManager
    e["gr"] = 0.37
    prog = HollowManager._growth_progress(hive)
    e["gr"] = 0.0
    check(prog.get(e["slot"]) == 0.35, "U6 ... and the plan message reads its progress (%s)" % prog)
    e2 = G.plan(H, hive, H.now())
    e3 = G.plan(H, hive, H.now())
    check(e2 is not None and e3 is None and len(g["queue"]) == 2, "U6 at most two queued (%d)" % len(g["queue"]))
    # live kinds only: a non-live kind's alcove is never queued (every shell here takes only factory kinds)
    shells = [a for a in plan["alcoves"] if a.get("spec") is None]
    check(shells and all(not K.live(k) for a in shells for k in a["kinds"]) and
          all(q["slot"] not in {a["id"] for a in shells} for q in g["queue"]),
          "U6 a non-live kind is never grown (%d shells of factory kinds left alone)" % len(shells))
    # ... and once it is live, and the hive has built one or holds a design, its shell is an alcove like any other
    kind = next((k for a in shells for k in a["kinds"] if G._growable(k) or (K.SPECS[k].get("makes") and k in G._kinds())), None)
    if kind is not None:
        H, hive, ids = stand(plan=small_plan(), women=4)
        g = G._g(hive)
        bloom_store(H, hive)
        hive["eco"]["stock"].update({"bloom": 3.0, "plates": 30.0, "silk": 10.0, "gems": 5.0, "designs": 1.0})
        g["need"] = {r: 0.9 for r in K.SPECS[kind]["makes"]}
        row, K.SPECS[kind] = K.SPECS[kind], dict(K.SPECS[kind], live=True)
        try:
            e = G.plan(H, hive, H.now())
        finally:
            K.SPECS[kind] = row
        check(e is not None and e["kind"] == kind and e["design"], "U6 a factory kind that is live is grown in its alcove by a design (%s: %s)" % (kind, e))
    # a live alcove kind made non-live is never planned either
    H, hive, ids = stand(plan=small_plan(), women=4)
    g = G._g(hive)
    bloom_store(H, hive)
    hive["eco"]["stock"].update({"bloom": 3.0, "plates": 30.0, "silk": 10.0, "gems": 5.0})
    g["need"] = {"gems": 0.9, "lumen": 0.8, "plates": 0.7, "silk": 0.7, "geodes": 0.9}
    saved = {k: K.SPECS[k] for k in ("frame", "loom", "cocoon")}
    try:
        for k in saved:
            K.SPECS[k] = dict(saved[k], live=False)
        e = G.plan(H, hive, H.now())
    finally:
        K.SPECS.update(saved)
    check(e is None and not g["queue"], "U6 the same alcoves with their kinds not live: nothing planned")
    # the cap: len(hive["grown"]), 4 in a small hive; CAP_GROW 2 a kind
    H, hive, ids = stand(plan=small_plan(), women=4)
    g = G._g(hive)
    bloom_store(H, hive)
    hive["eco"]["stock"].update({"bloom": 3.0, "plates": 30.0, "silk": 10.0, "gems": 5.0})
    g["need"] = {"gems": 0.9, "lumen": 0.8, "plates": 0.7, "silk": 0.7}
    hive["grown"] = [{"slot": "x%d" % i, "kind": "berth", "t": 0} for i in range(4)]
    e = G.plan(H, hive, H.now())
    check(e is None and G.CAP["small"] == 4 and (G.CAP["medium"], G.CAP["large"]) == (6, 8),
          "U6 the cap: 4 grown in a small hive - nothing more (4/6/8)")
    hive["grown"] = [{"slot": "y%d" % i, "kind": "loom", "t": 0} for i in range(2)]
    e = G.plan(H, hive, H.now())
    check(e is not None and e["kind"] != "loom", "U6 two looms grown already: the next is no loom (%s)" % (e or {}).get("kind"))
    # grown and queued both count against the kind's cap: one loom grown and one queued - the next is no loom
    H, hive, ids = stand(plan=small_plan(), women=4)
    g = G._g(hive)
    bloom_store(H, hive)
    hive["eco"]["stock"].update({"bloom": 9.0, "plates": 60.0, "silk": 20.0, "gems": 9.0})
    g["need"] = {"lumen": 0.95, "plates": 0.2, "silk": 0.2, "gems": 0.1}
    hive["grown"] = [{"slot": "x:loom", "kind": "loom", "t": 0}]
    picks = [(G.plan(H, hive, H.now()) or {}).get("kind") for _ in range(3)]
    queued = [q["kind"] for q in g["queue"]]
    run(H, hive, 4 * GH + DAY + 200.0, 50.0)
    looms = sum(1 for x in hive["grown"] if x.get("kind") == "loom")
    check(picks[0] == "loom" and queued.count("loom") == 1 and looms == G.CAP_GROW,
          "U6 one loom grown and one queued: the next is no loom (plans %s, queued %s; %d looms grown a day on, "
          "cap %d)" % (picks, queued, looms, G.CAP_GROW))
    # without a design: only kinds built, x1.5 plates and silk; with one: the design's cost and any growable kind
    c_own, c_des = G._cost(hive, False), G._cost(hive, True)
    check(c_own == {"bloom": 3, "plates": 9, "silk": 3, "core": 1} and
          c_des == {"bloom": 3, "plates": 6, "silk": 2, "core": 1, "designs": 1},
          "U6 the costs: the hive's own plan %s, with a design %s" % (c_own, c_des))
    # under the bottleneck's threshold: nothing
    H, hive, ids = stand(plan=small_plan(), women=4)
    g = G._g(hive)
    bloom_store(H, hive)
    g["need"] = {"gems": 0.1, "lumen": 0.1, "plates": 0.1, "silk": 0.1}
    check(G.plan(H, hive, H.now()) is None, "U6 needs under the threshold (%.2f): no growth" % G.BOTTLENECK)


def u6_works():
    """The Works' kinds that make nothing (the Ossuary Stacks, the Decanter, the Shunt): what makes a hive grow another."""
    import importlib
    import types
    import sentient.hollow as HL
    works = tuple(G.ANSWERS)
    kept = sorted({r for rs in G.STORES.values() for r in rs})
    odd = [k for k in works if k not in K.WORKS_KEYS or G._makes(k)] + [r for r in kept if r not in K.STOCKS]
    bare = {"doctrine": None, "eco": {"growth": {"need": {}}}}
    check(works == ("stacks", "decanter", "shunt") and not odd and G._score(bare, "rest", 3) == 0.0,
          "U6w the kinds that make nothing and are wanted all the same: the Works' three; what the stores keep are stocks (%s)" %
          (odd or ", ".join(kept)))
    rows, stands = {k: K.SPECS[k] for k in works}, [0.0]
    try:                                                    # (the ways themselves, where they are in the tree: their need is set here)
        WAYS = importlib.import_module("sentient.hollow.ways")
        own = WAYS.need
    except ImportError:
        WAYS, own = types.ModuleType("sentient.hollow.ways"), None
        sys.modules["sentient.hollow.ways"] = HL.ways = WAYS
    WAYS.need = lambda hive: stands[0]

    def hive_at(fill, live=True):
        """A hive whose stores of what the Works keep stand at `fill` of their caps, its needs sampled for the first time."""
        for k in works:
            K.SPECS[k] = dict(rows[k], live=live)
        H, hive, ids = stand(plan=small_plan(), women=4)
        for r in kept:
            hive["eco"]["stock"][r] = fill * ECO.cap_of(hive, r)
        G._g(hive)                                          # (the beat's own first step: the record healed)
        G._sample_needs(H, hive, H.now())
        return H, hive, {k: round(G._score(hive, k, 3), 4) for k in works}

    try:
        H, hive, none = hive_at(1.0, live=False)
        mem = G._g(hive)["need"]
        check(mem and not [r for r in mem if r.startswith("room:") or r == "ways"] and set(none.values()) == {0.0},
              "U6w while none of them is live a hive remembers nothing of it (its %d needs are the ledger's)" % len(mem))
        at = {f: hive_at(f)[2] for f in (0.0, 0.5, G.ROOM_FROM, 0.9, 1.0)}
        check(all(at[f]["stacks"] == at[f]["decanter"] == 0.0 for f in (0.0, 0.5, G.ROOM_FROM)) and
              all(abs(at[0.9][k] - 0.6) < 1e-3 and at[1.0][k] == 1.0 for k in G.STORES),
              "U6w a store is wanted when what it keeps lies full: 0 up to %.2f of the caps, %.2f at 0.9, %.2f at them" %
              (G.ROOM_FROM, at[0.9]["stacks"], at[1.0]["stacks"]))
        short = G._g(hive_at(0.0)[1])["need"]
        lack = {r: short[r] for r in kept if short.get(r, 0.0) > 0.0}
        check(max(lack.values(), default=0.0) > 0.9, "U6w ... and the empty hive was short of them all the same, its other needs say (%s)" % lack)
        stands[0] = 0.7
        w = hive_at(0.5)[2]
        stands[0] = 0.0
        H, hive, _ = hive_at(0.5)
        G._g(hive)["need"]["ways"] = 0.7
        H.s.clock.t += G.NEED_TAU
        G._sample_needs(H, hive, H.now())
        left = G._score(hive, "shunt", 3)
        check(w == {"stacks": 0.0, "decanter": 0.0, "shunt": 0.7} and abs(left - 0.7 * math.exp(-1.0)) < 1e-3,
              "U6w another Shunt is wanted while ways stand (0.7), and that is forgotten as they run (%.3f after %.1f game days)" %
              (left, G.NEED_TAU / DAY))
        # the plan itself: an alcove that takes any of the three, a design in stock
        got = {}
        for fill in (0.0, 1.0):
            H, hive, _ = hive_at(fill)
            pm, g = H.plans[hive["id"]], G._g(hive)
            pm["alcoves"] = [dict(next(a for a in pm["alcoves"] if a.get("spec") is None), kinds=list(works))]
            bloom_store(H, hive)
            hive["eco"]["stock"].update({"bloom": 3.0, "plates": 60.0, "silk": 60.0, "gems": 5.0, "designs": 1.0})
            g["need"] = {r: x for r, x in g["need"].items() if r in {n for ns in G.ANSWERS.values() for n in ns}}
            e = G.plan(H, hive, H.now()) or {}
            got[fill] = e.get("kind") if e.get("slot") == pm["alcoves"][0]["id"] else None
        check(got == {0.0: None, 1.0: "stacks"},
              "U6w a hive whose stores run over plans another wall of bays, one with empty stores plans none (%s)" % got)
        # a standing Stacks with its stores full, a design in stock: it neither takes the upgrade nor holds back a growth
        got = []
        for free in (False, True):
            H, hive, _ = hive_at(1.0)
            bay = HS.device(H, hive, "stacks", deck=3)
            pm, g = H.plans[hive["id"]], G._g(hive)
            pm["alcoves"] = [a for a in pm["alcoves"] if free and (a.get("spec") or {}).get("kind") == "loom"]
            bloom_store(H, hive)
            hive["eco"]["stock"].update({"bloom": 3.0, "plates": 60.0, "silk": 60.0, "gems": 5.0, "designs": 1.0})
            g["need"] = dict({"room:" + r: 1.0 for r in kept}, plates=0.5)
            e = G.plan(H, hive, H.now()) or {}
            got.append((e.get("kind"), "grown" if e.get("slot") else "upgraded" if e.get("dev") else None, bay["id"] != e.get("dev")))
        check(got[0] == ("loom", "upgraded", True) and got[1] == ("loom", "grown", True),
              "U6w an upgrade lifts what a device makes: a standing Stacks with full stores takes no design and holds back no growth (%s)" % got)
    finally:
        K.SPECS.update(rows)
        if own is not None:
            WAYS.need = own
        else:
            del sys.modules["sentient.hollow.ways"], HL.ways


def u7_queue():
    plan = small_plan()
    H, hive, ids = stand(plan=plan, women=4)
    g = G._g(hive)
    bloom_store(H, hive)
    hive["eco"]["stock"].update({"bloom": 3.0, "plates": 30.0, "silk": 10.0, "gems": 5.0, "designs": 0.0})
    g["need"] = {"gems": 0.9, "lumen": 0.8, "plates": 0.7, "silk": 0.7}
    e = G.plan(H, hive, H.now())
    slot, kind = e["slot"], e["kind"]
    s0 = {r: ECO.stock_of(hive, r) for r in ("bloom", "plates", "silk", "gems")}
    t0 = H.now()
    run(H, hive, 50.0, 50.0)
    s1 = {r: ECO.stock_of(hive, r) for r in s0}
    check(e["paid"] and {r: s0[r] - s1[r] for r in s0} == {"bloom": 3, "plates": 9, "silk": 3, "gems": 1},
          "U7 paid all at once (the hive's own plan): %s" % {r: s0[r] - s1[r] for r in s0})
    run(H, hive, 4 * GH, 50.0)
    check(e.get("t0") is not None and abs(e["t0"] - (e["paid_t"] + 4 * GH)) < 1e-6 and e.get("by") == "wr0",
          "U7 the grow chore 4 gh after the payment, the hive's Wright (%s at %s, paid %s)" %
          (e.get("by"), e.get("t0"), e.get("paid_t")))
    n_dev = len(hive["devices"])
    run(H, hive, DAY + 100.0, 50.0)
    grown = [x for x in hive.get("grown") or () if x.get("slot") == slot]
    newdev = hive["devices"].get("%s:%s" % (hive["id"], slot))
    steps = sorted({round(math.floor(gr / 0.05 + 1e-9) * 0.05, 2) for a, gr in H.buds if a == slot})
    check(grown and newdev is not None and newdev["kind"] == kind and len(hive["devices"]) == n_dev + 1 and
          all(q["slot"] != slot for q in g["queue"]),
          "U7 a game day of work later: grown (%s, %s) - the record made, the entry gone" % (slot, kind))
    check(steps == [round(k * 0.05, 2) for k in range(21)], "U7 the bud steps reach send_bud: %d of 21 (%s .. %s)" %
          (len(steps), steps[:2], steps[-2:]))
    check(newdev is not None and abs(newdev["t"] - (e["t0"] + DAY)) < 1e-3 and newdev.get("gt") == H.now(),
          "U7 the device from the moment it was done (%.1f, want %.1f), worn from then" %
          ((newdev or {}).get("t", -1), e["t0"] + DAY))
    # the effect for a browser near: the player within 128 m of the alcove (on another deck: the growth unseen)
    plan = small_plan()
    H, hive, ids = stand(plan=plan, women=4)
    g = G._g(hive)
    bloom_store(H, hive)
    hive["eco"]["stock"].update({"bloom": 3.0, "plates": 30.0, "silk": 10.0, "gems": 5.0})
    al = next(a for a in plan["alcoves"] if (a.get("spec") or {}).get("kind") == "frame")
    to_world, rot = ST.transform(hive, plan)
    wa = list(to_world(*al["a"]))
    H.s.player.pos = [wa[0] + 3.5, wa[1] + 20.0, wa[2] + 0.5]
    g["queue"].append({"slot": al["id"], "kind": "frame", "t": H.now(), "paid": False, "paid_t": None, "t0": None,
                       "gr": 0.0, "gr_t": None, "by": None, "design": False, "flaw": None})
    H.s.app.sent.clear()
    run(H, hive, 4 * GH + DAY + 100.0, 50.0)
    fx = [m for m in H.s.app.sent if m.get("t") == "fx" and m.get("kind") == "hollow_grow"]
    check(fx and fx[0]["k"] == "frame" and fx[0]["pos"] == [wa[0] + 0.5, wa[1] + 0.5, wa[2] + 0.5] and
          fx[0]["regrow"] is False, "U7 the hollow_grow effect for a browser near (%s)" % fx[:1])
    words = " ".join(events(H)).lower()
    check("burl" in words and "husk" in words and "caul" not in words, "U7 the bud is a chitin burl and a husk that "
          "cracks open in the hive's log (audit A5)")
    # nobody walled in: someone standing in the slot - the growth waits, done when it is clear
    plan = small_plan()
    H, hive, ids = stand(plan=plan, women=4)
    g = G._g(hive)
    bloom_store(H, hive)
    hive["eco"]["stock"].update({"bloom": 3.0, "plates": 30.0, "silk": 10.0, "gems": 5.0})
    al = next(a for a in plan["alcoves"] if (a.get("spec") or {}).get("kind") == "loom")
    to_world, rot = ST.transform(hive, plan)
    wa = list(to_world(*al["a"]))
    n = HS.woman(H, "stand_in", seed=5)
    n.pos = [wa[0] + 0.5, wa[1] + 0.05, wa[2] + 0.5]
    H.s.npcs.active["stand_in"] = n
    g["queue"].append({"slot": al["id"], "kind": "loom", "t": H.now(), "paid": False, "paid_t": None, "t0": None,
                       "gr": 0.0, "gr_t": None, "by": None, "design": False, "flaw": None})
    run(H, hive, 4 * GH + DAY + 100.0, 50.0)
    blocked = not any(x.get("slot") == al["id"] for x in hive.get("grown") or ())
    H.s.npcs.active.pop("stand_in", None)
    run(H, hive, 100.0, 50.0)
    check(blocked and any(x.get("slot") == al["id"] for x in hive.get("grown") or ()),
          "U7 someone standing in the slot: the growth waits (done once it is clear)")

    # closed form: the growth's moments the same whatever the beats
    def grow(step):
        plan = small_plan()
        H, hive, ids = stand(plan=plan, women=4)
        g = G._g(hive)
        bloom_store(H, hive)
        hive["eco"]["stock"].update({"bloom": 3.0, "plates": 30.0, "silk": 10.0, "gems": 5.0})
        al = next(a for a in plan["alcoves"] if (a.get("spec") or {}).get("kind") == "loom")
        g["queue"].append({"slot": al["id"], "kind": "loom", "t": H.now(), "paid": False, "paid_t": None, "t0": None,
                           "gr": 0.0, "gr_t": None, "by": None, "design": False, "flaw": None})
        run(H, hive, 2 * DAY, step)
        G.flush(H, hive, H.now())
        d = hive["devices"].get("%s:%s" % (hive["id"], al["id"]))
        return d and (d["t"], round(d.get("wear", 0), 6))
    a, b, c = grow(DAY), grow(50.0), grow(2.0)
    check(a and a == b == c, "U7 closed form: the grown device's making moment and wear - one-day beats %s, 50 s %s, "
          "2 s %s" % (a, b, c))
    # its bloom short at one beat and there at the next: paid at that beat's end, never back at its start (the time
    # the bloom came inside the beat is not known; nothing is paid before it was there)
    plan = small_plan()
    H, hive, ids = stand(plan=plan, women=4)
    g = G._g(hive)
    bloom_store(H, hive)
    al = next(a for a in plan["alcoves"] if (a.get("spec") or {}).get("kind") == "loom")
    hive["eco"]["stock"].update({"bloom": 0.0, "plates": 30.0, "silk": 10.0, "gems": 5.0})
    g["queue"].append({"slot": al["id"], "kind": "loom", "t": H.now(), "paid": False, "paid_t": None, "t0": None,
                       "gr": 0.0, "gr_t": None, "by": None, "design": False, "flaw": None})
    run(H, hive, 0.5 * DAY, 0.5 * DAY)
    short = not g["queue"][0].get("paid") and g["queue"][0].get("short")
    hive["eco"]["stock"]["bloom"] = 3.0
    run(H, hive, 0.5 * DAY, 0.5 * DAY)
    e = g["queue"][0]
    check(short and e.get("paid") and e.get("paid_t") == round(H.now(), 3) and "short" not in e,
          "U7 the bloom short at one beat, there at the next: paid at that beat's end (%s; the beat %.0f..%.0f)" %
          (e.get("paid_t"), H.now() - 0.5 * DAY, H.now()))


# ====================================================================== U8 upgrades and flaws
def u8_upgrade():
    H, hive, ids = stand(women=4)
    g = G._g(hive)
    hive["eco"]["stock"]["designs"] = 2.0
    loom = dev_of(hive, "loom")
    g["flaws"].append({"by": "w0", "t": H.now()})
    g["up"].append({"dev": loom["id"], "kind": "loom", "t": H.now(), "by": None})
    p0 = ECO.stock_of(hive, "plates")
    t0 = H.now()
    run(H, hive, 2 * GH + 50.0, 50.0)
    fl = loom.get("flaw") or {}
    check(loom.get("up") == 1 and ECO.stock_of(hive, "designs") == 1.0 and p0 - ECO.stock_of(hive, "plates") == 1 and
          not g["up"], "U8 an upgrade unseen 2 gh after it was planned: up 1, a design and a plate taken")
    check(fl.get("by") == "w0" and 2 * DAY <= fl["t"] - (t0 + 2 * GH) <= 5 * DAY + 1,
          "U8 the spoiled design's flaw on the device: due %.2f game days on" % ((fl.get("t", 0) - t0 - 2 * GH) / DAY))
    # the flaw surfaces as a fault at its time; her note counts it (the Cantor's history, 5.11)
    for d in hive["devices"].values():
        if d is not loom:
            d["wear"] = 0.0
    run(H, hive, fl["t"] - H.now() + 20.0, 600.0)
    check(loom.get("fault") and loom.get("fault_t") == round(fl["t"], 3) and "flaw" not in loom and
          (hive["notes"].get("w0") or {}).get("flaw") == 1,
          "U8 the flaw surfaced as a fault at its time (%s, due %s), her note counts it (%s)" %
          (loom.get("fault_t"), fl.get("t"), hive["notes"].get("w0")))
    # the effect: 2 at most; output x1.1 a step where the row names the upgrade (economy.mult)
    H, hive, ids = stand()
    loom = dev_of(hive, "loom")
    r = [G.upgrade(H, hive, loom, "wr0") for _ in range(3)]
    check(r == [True, True, False] and loom["up"] == 2, "U8 upgrade(): twice, not a third time (%s)" % r)
    sp = dict(ECO.row("loom"))
    sp["mult"] = ("upgrade",)
    loom["fault"] = False
    m = ECO.mult(hive, loom, sp)
    check(abs(m - 1.2) < 1e-9, "U8 two upgrades: x1.2 in economy.mult where the row names the upgrade (%.3f)" % m)
    # the plan upgrades the bottleneck's busiest device when its kind cannot grow
    H, hive, ids = stand(women=4)
    g = G._g(hive)
    hive["eco"]["stock"]["designs"] = 1.0
    g["need"] = {"plates": 0.9, "silk": 0.9, "lumen": 0.9}
    H.plans[hive["id"]] = dict(H.plans[hive["id"]], alcoves=[])
    u = G.plan(H, hive, H.now())
    check(u is not None and "dev" in u and hive["devices"][u["dev"]]["kind"] == "loom" and (g.get("plan") or {}).get(
        "what") == "upgrade", "U8 no alcove for the bottleneck's kind, a design waiting: its busiest device is upgraded "
          "(%s)" % (u or {}).get("dev"))


# ====================================================================== U9 walls
def u9_walls():
    H, hive, ids = stand(wrights=1)
    bone, door = B.bid("hollow_bone"), B.bid("hollow_door")
    x, y, z = hive["x"] + 5, hive["y"] - 14, hive["z"] + 5
    r1 = G.on_block_broken(H, x, y, z, bone, 0, None, ("player", "p"), hive=hive)
    r2 = G.on_block_broken(H, x + 1, y, z, B.HOLLOW_DEVICE["frame"], 0, None, ("player", "p"), hive=hive)
    r3 = G.on_block_broken(H, x + 2, y + 1, z, door, 16 | 2, None, ("player", "p"), hive=hive)
    r4 = G.on_block_broken(H, x + 3, y, z, bone, 0, None, ("hollow", "x"), hive=hive)
    r5 = G.on_block_broken(H, x + 4, y, z, B.bid("stone"), 0, None, ("player", "p"), hive=hive)
    walls = hive["eco"]["growth"]["walls"]
    cells = sorted(tuple(w["cell"]) for w in walls)
    check(r1 and not r2 and r3 and not r4 and not r5 and cells == sorted([(x, y, z), (x + 2, y + 1, z), (x + 2, y, z)]) and
          {(w["cell"][1], w["meta"]) for w in walls if w["bid"] == door} == {(y + 1, 18), (y, 2)},
          "U9 remembered: a bone wall, both halves of a seal-door; never a device anchor, the hive's own edit, stone")
    p0 = ECO.stock_of(hive, "plates")
    run(H, hive, 2 * GH - 60.0, 50.0)
    early = len(H.writes)
    run(H, hive, 120.0, 50.0)
    put = sorted(tuple(w["cell"]) for w in H.writes)
    check(early == 0 and put == cells and p0 - ECO.stock_of(hive, "plates") == 3 and not walls and
          all(w["by"] == "wr0" for w in H.writes), "U9 mended unseen 2 gh after: through place_blocks, a plate each, a "
          "Wright's cause (%d writes)" % len(H.writes))
    # never onto a person; at most 64 remembered
    H, hive, ids = stand(wrights=1)
    G.on_block_broken(H, x, y, z, bone, 0, None, ("player", "p"), hive=hive)
    H.s.player.pos = [x + 0.5, y + 0.05, z + 0.5]
    H.s.player.pos[0] += 200.0                         # (far, so unseen ...)
    n = HS.woman(H, "inwall", seed=2)
    n.pos = [x + 0.5, y + 0.05, z + 0.5]                # (... but someone stands in the cell)
    H.s.npcs.active["inwall"] = n
    run(H, hive, 3 * GH, 50.0)
    waited = not H.writes
    H.s.npcs.active.pop("inwall", None)
    run(H, hive, 60.0, 60.0)
    check(waited and len(H.writes) == 1, "U9 someone in the cell: it waits; mended once the cell is clear")
    for i in range(80):
        G.on_block_broken(H, x + i, y + 5, z, bone, 0, None, ("player", "p"), hive=hive)
    walls = hive["eco"]["growth"]["walls"]
    check(len(walls) == 64 and walls[-1]["cell"][0] == x + 79, "U9 at most 64 remembered, the oldest forgotten (%d)" %
          len(walls))
    H2, h2, _ = stand(wrights=1)
    G.on_block_broken(H2, x, y, z, bone, 0, None, ("player", "p"), hive=h2)
    h2["eco"]["stock"]["plates"] = 0.0
    run(H2, h2, 3 * GH, 50.0)
    check(not H2.writes and len(h2["eco"]["growth"]["walls"]) == 1, "U9 no plate: the wall waits")
    check(G.wall(H2, h2, None, "wr0") and len(H2.writes) == 1, "U9 wall(): the chore's effect puts the oldest back")


# ====================================================================== U10 decline and dormancy
class FakeStands:
    """The session's gallery stands (s.displays) as far as a failing hive's letting go uses them."""

    def __init__(self, H):
        self.H, self.released = H, []

    def release(self, n, why, by=None, conn=None, col=None):
        self.released.append((n.id, why))
        n.d.pop("display", None)
        (self.H.s.npcs.index.get(n.id) or {}).pop("display", None)
        return True

    def release_record(self, nid, why, cell=None):
        self.released.append((nid, why))
        rec = self.H.s.npcs.records.get(nid) or {}
        rec.pop("display", None)
        (self.H.s.npcs.index.get(nid) or {}).pop("display", None)
        return True


def walls_of(hive, r=40.0):
    """A stand-in H.inside: within r of the hive's centre (horizontally)."""
    return lambda hv, pos, pad=0.0: math.hypot(pos[0] - hv["x"], pos[2] - hv["z"]) <= r + pad


def u10_decline():
    H, hive, ids = stand(wrights=1, women=6, kinds=("frame", "berth"))
    H.s.displays = FakeStands(H)
    H.inside = walls_of(hive, 90.0)
    penned = HS.woman(H, "penned", seed=7)
    H.mark_taken(H.s.npcs.records["penned"], hive, "a1", how="raid", stage="pen")
    pen = H.pen_for(hive)
    c0 = pen["cells"][0]
    pen["door"], pen["outside"] = [c0[0], c0[1], c0[2] - 1], [c0[0], c0[1], c0[2] - 2]    # (the fixture's pens: none)
    H.pen_put_record(hive, pen, "penned")
    inw = HS.woman(H, "inworld", seed=8)
    HS.hold_in(H, hive, dev_of(hive, "berth", occupied=False), inw, 0)
    stood = HS.woman(H, "stood", seed=9)                 # (on one of its gallery stands, in the world)
    H.mark_taken(stood.d, hive, "a1", how="raid", stage="gallery")
    stood.d["display"] = {"at": [hive["x"] + 3, hive["y"], hive["z"] + 3], "by": "a1", "t": H.now()}
    H.s.npcs.index["stood"].update({"ax": "captive", "taken": dict(stood.d["taken"])})
    H.s.npcs.active["stood"] = stood
    stood.pos = [hive["x"] + 3.5, hive["y"] + 0.1, hive["z"] + 3.5]
    inw.pos = [hive["x"] + 6.5, hive["y"] - 13.9, hive["z"] + 6.5]
    crowned = HS.woman(H, "crowned", seed=10)            # (loose under a crown, in the world)
    H.mark_taken(crowned.d, hive, "a1", how="raid", stage="loose")
    crowned.d["crown"] = {"by": "a1", "will": 0.2, "grip": 0.8, "t": H.now()}
    H.s.npcs.index["crowned"].update({"ax": "captive", "taken": dict(crowned.d["taken"])})
    H.s.npcs.active["crowned"] = crowned
    crowned.pos = [hive["x"] + 8.5, hive["y"] + 0.1, hive["z"] + 2.5]
    run(H, hive, 100.0, 50.0)
    dec = hive["eco"]["decline"]
    check(dec.get("crew") and not dec.get("dormant") and dec.get("leaderless"),
          "U10 the crew seen; a Wright and no Cantor or Keeper: leaderless %s" % dec.get("leaderless"))
    hive["eco"]["growth"]["queue"].append({"slot": "x", "kind": "frame", "t": H.now(), "paid": True, "paid_t": H.now(),
                                           "t0": None, "gr": 0.0, "gr_t": None, "by": None, "design": False,
                                           "flaw": None})
    hive["orders"] = [{"id": ids[0], "to": dev_of(hive, "frame")["id"], "why": "test", "t": H.now(), "prio": 1}]
    H.s.npcs.index["wr0"]["alive"] = False
    run(H, hive, GH - 100.0, 50.0)
    still = not dec.get("failing") and not hive.get("dead")
    ev0 = len(H.events)
    run(H, hive, 150.0, 50.0)
    women = ids + ["penned", "inworld", "stood", "crowned"]
    mgr = H.s.npcs
    orders_gone = not hive.get("orders")
    in_dev = [d["id"] for d in hive["devices"].values() if any(d.get("occ") or ())]
    in_pen = [p["id"] for p in hive["pens"] if p.get("occ")]
    stages = {n: ((mgr.active[n].d if n in mgr.active else mgr.records.get(n) or {}).get("taken") or {}).get("stage")
              for n in women}
    check(still and dec.get("failing") is not None and not hive.get("dead") and not dec.get("dormant"),
          "U10 no units an hour after the crew was seen: the hive fails - not silent while its women are in it")
    check(not in_dev and not in_pen and set(stages.values()) == {"loose"} and not inw.d.get("ahold") and
          ("stood", "gone") in H.s.displays.released and not stood.d.get("display") and not crowned.d.get("crown"),
          "U10 ... every woman let go of what held her - devices in and out of the world, a pen, a gallery stand "
          "(s.displays), a crown - each loose in it (stages %s; devices %s, pens %s, stands %s)" %
          (sorted(set(stages.values())), in_dev, in_pen, H.s.displays.released))
    out = (mgr.records.get("penned") or {}).get("pos")
    po = pen.get("outside")
    check(out and po and [int(math.floor(out[0])), int(math.floor(out[1])), int(math.floor(out[2]))] == list(po),
          "U10 ... out of the world the penned woman stands outside her pen's fallen door (%s, the door's outside %s)" %
          (out, po))
    words = [e["text"] for e in H.events[ev0:]]
    check(not any(d.get("on") for d in hive["devices"].values()) and not hive["eco"]["growth"]["queue"] and
          any("falters" in w for w in words) and not any("got away" in w for w in words) and hive.get("alarm") == 0.0,
          "U10 ... its devices off, its growth dropped; its log says why ('falters'), nobody is said to have got away "
          "yet and no alarm is raised (%s)" % words[-2:])
    # the old beat still runs without a crew: its Cantor's staffing (or an order made before) puts one back out of
    # the world - the next beat lets her go again, and an order made meanwhile is dropped
    back = HS.hold_out(H, hive, dev_of(hive, "berth", occupied=False), ids[1])
    hive["orders"] = [{"id": ids[2], "to": dev_of(hive, "frame")["id"], "why": "test", "t": H.now(), "prio": 1}]
    held_back = ((mgr.index.get(ids[1]) or {}).get("taken") or {}).get("stage")
    run(H, hive, 50.0, 50.0)
    regone = back is None and held_back == "held" and not hive.get("orders") and \
        ((mgr.index.get(ids[1]) or {}).get("taken") or {}).get("stage") == "loose" and \
        not (mgr.records.get(ids[1]) or {}).get("ahold") and \
        not any(ids[1] in (d.get("occ") or ()) for d in hive["devices"].values())
    check(orders_gone and regone,
          "U10 ... its Keepers' orders dropped (nobody to carry them out); one put back in a device out of the world (as "
          "the old beat's Cantor still does without a crew) is let go again at the next beat, an order made meanwhile "
          "dropped (put back %s, stage then %s)" % (back, held_back))
    # out of the world they walk out (their legs' time to before the gate), then are free; in it, on their own feet
    run(H, hive, 600.0, 50.0)
    off = [n for n in women if n not in mgr.active]
    gone = [n for n in off if not (mgr.index.get(n) or {}).get("taken") and
            ((mgr.records.get(n) or {}).get("was_taken") or {}).get("why") == "dormant"]
    spot = G._out_spot(H, hive)
    at = [n for n in gone if (mgr.records.get(n) or {}).get("pos") == [round(v, 2) for v in spot]]
    inside = [n for n in women if n in mgr.active and (mgr.index.get(n) or {}).get("taken")]
    check(len(gone) == len(off) and len(at) == len(off) and sorted(inside) == ["crowned", "inworld", "stood"] and
          not hive.get("dead"),
          "U10 ... out of the world each walks out and is free before its gate (%d of %d); the three in the world, "
          "inside its walls, are still its loose captives - and it is not silent while they are in it" %
          (len(gone), len(off)))
    for n in ("inworld", "stood"):
        mgr.active[n].pos = [hive["x"] + 130.5, hive["y"] + 0.1, hive["z"] + 0.5]   # (out of its walls on her feet)
    run(H, hive, 50.0, 50.0)
    part = not hive.get("dead") and not (mgr.index.get("inworld") or {}).get("taken") and \
        (mgr.index.get("crowned") or {}).get("taken")
    mgr.active["crowned"].pos = [hive["x"] - 130.5, hive["y"] + 0.1, hive["z"] + 0.5]
    run(H, hive, 50.0, 50.0)
    lost = hive["stats"].get("lost", 0)
    got = sum(1 for e in H.events if "got away" in e["text"])
    check(part and hive.get("dead") and dec.get("dormant") and dec.get("why") == "no units" and not hive["captives"] and
          not H.captives_of(hive),
          "U10 ... out of its walls a woman in the world is free (nobody of it is left to bring her back); with the "
          "last one gone it falls silent (%s)" % dec.get("why"))
    check(lost == len(women) and got == len(women) and hive.get("alarm") == 0.0,
          "U10 ... each counted lost and said to have got away once, when she did (%d lost, %d lines), no alarm" %
          (lost, got))
    snap = json.dumps(hive, sort_keys=True)
    run(H, hive, 2 * DAY, 600.0)
    check(json.dumps(hive, sort_keys=True) == snap, "U10 a dormant hive: the beat does nothing more")
    # the crew back (an admin's) while it fails: it stirs - no longer failing, its machines running again, the doors it
    # let fall to mend
    H, hive, ids = stand(wrights=1, women=2)
    H.inside = walls_of(hive, 90.0)
    devs = hive["devices"]
    spare = sorted(i for i, d in devs.items() if not any(d.get("occ") or ()) and ECO.running(d))
    stopped, hurt = spare[:2]
    idle = next(i for i in spare[2:] if devs[i]["kind"] not in ECO.V1_ACTIVE)
    devs[idle]["occ"] = []                          # (a fixture: no places, at work as long as it runs)
    devs[stopped]["on"] = False                     # (off before the fall: not the fall's to undo)
    run(H, hive, 100.0, 50.0)
    ran = {i for i, d in devs.items() if ECO.running(d)}
    H.s.npcs.index["wr0"]["alive"] = False
    run(H, hive, GH + 100.0, 50.0)
    dec = hive["eco"]["decline"]
    failing = dec.get("failing") is not None
    still = not any(ECO.running(d) for d in devs.values())
    devs[hurt]["broken"] = True                     # (its anchor broken while it lay still)
    w0, t_fail = devs[idle]["wear"], devs[idle]["gt"]
    run(H, hive, 2 * GH, 50.0)
    dec["fell"] = [{"cell": [hive["x"] + 1, hive["y"] - 14, hive["z"] + 1], "meta": 34}]
    hive["doors"] = {"door:1": {"slack": True, "fell": True}, "door:2": {"slack": True}}
    H.s.npcs.index["wr0"]["alive"] = True
    run(H, hive, 100.0, 50.0)                       # (the beat it stirs in, and one of growth's own after it)
    now_on = {i for i, d in devs.items() if ECO.running(d)}
    worn, most = devs[idle]["wear"] - w0, G.WEAR_IDLE * G._PER_GH * 1.5 * (H.now() - t_fail) / GH
    most += G._PER_GH * 1.5 * 50.0 / GH             # (and at work the beat after)
    check(still and stopped not in ran and now_on == ran - {hurt} and "off" not in dec and
          devs[hurt].get("on") is False and devs[stopped].get("on") is False,
          "U10 its crew back while it fails: the %d machines its fall stopped run again (%d do); one off before it "
          "stays off, one broken meanwhile waits for its regrowth" % (len(ran), len(now_on)))
    check(0.0 < worn <= most + 1e-9,
          "U10 ... the hours it stood still wore a fixture only as one standing still (%.6f, at most %.6f)" %
          (worn, most))
    walls = hive["eco"]["growth"]["walls"]
    check(failing and dec.get("failing") is None and not hive.get("dead") and
          [w["cell"] for w in walls] == [[hive["x"] + 1, hive["y"] - 14, hive["z"] + 1]] and
          walls[0]["bid"] == B.bid("hollow_door") and hive["doors"] == {"door:1": {}, "door:2": {"slack": True}},
          "U10 its crew back while it fails: it stirs - no longer failing, the seal-doors it let fall walls to mend, "
          "only the slack it gave them taken back")
    # no captives and nothing at work for 3 game days: silent at once (nobody to let go)
    H, hive, ids = stand(wrights=1)
    run(H, hive, 3 * DAY - 60.0, 600.0)
    alive = not hive.get("dead")
    run(H, hive, 120.0, 60.0)
    check(alive and hive.get("dead") and hive["eco"]["decline"]["why"] == "no captives and nothing at work" and
          hive["eco"]["decline"].get("failing") is None,
          "U10 no captives and nothing at work 3 game days: dormant at once (%s)" % hive["eco"]["decline"].get("why"))
    # a record that never had a crew (a stand-in) never falls silent - not even empty and idle; captives under 10 %
    # of its places for 3 days: hungry
    H, hive, ids = stand(wrights=0)
    run(H, hive, 4 * DAY, 600.0)
    idle_ok = not hive.get("dead") and hive["eco"]["decline"]["idle_t"] == 0.0
    H, hive, ids = stand(wrights=0, women=1)
    run(H, hive, 4 * DAY, 600.0)
    check(idle_ok and not hive.get("dead") and hive["eco"]["decline"]["hungry"],
          "U10 never a crew: never silent (no captives and nothing at work 4 days, or one captive); one captive in %d "
          "places 3 days: the takings speed up (hungry)" % H.capacity_of(hive))


# ====================================================================== U11 junk, v1, the chores' specs
def u11_junk():
    H, hive, ids = stand(wrights=1)
    g = hive["eco"]["growth"]
    g.update({"queue": [None, {"x": 1}, {"slot": "grow:none", "gr": float("nan")}, "junk"], "walls": [None, {"cell": "x"}],
              "up": ["x"], "flaws": None, "need": [], "wear_t": float("nan"), "plan_t": "x", "need_t": float("inf")})
    loom = dev_of(hive, "loom")
    loom["wear"], loom["gt"] = float("nan"), "junk"
    err0 = len(H.events)
    try:
        run(H, hive, 200.0, 50.0)
        G.step(H, hive, float("nan"), H.now())
        G.step(H, hive, -5.0, H.now())
        G.step(H, hive, 1e9, H.now() + 1.0)
        ok = True
    except Exception:
        traceback.print_exc()
        ok = False
    check(ok and g["queue"] == [] and g["walls"] == [] and isinstance(g["need"], dict) and 0.0 <= loom["wear"] <= 1.0,
          "U11 junk healed: the queue %s, the walls %s, NaN wear %.4f, junk clocks" % (g["queue"], g["walls"], loom["wear"]))
    # a v1 hive: nothing; view {} for it
    H1 = HS.stand_h()
    h1 = HS.v1_hive(H1)
    HS.device(H1, h1, "frame")
    snap = json.dumps(h1, sort_keys=True)
    G.step(H1, h1, 600.0, H1.now() + 600.0)
    G.flush(H1, h1)
    check(json.dumps(h1, sort_keys=True) == snap and G.view(h1) == {} and
          not G.on_block_broken(H1, 0, 50, 0, B.bid("hollow_bone"), 0, None, ("player", "p"), hive=h1),
          "U11 a v1 hive: step, flush and on_block_broken change nothing; view {}")
    # the ChoreSpecs for the chore index (WP-23): each fn is this module's effect, its needs are needs_of's
    ok = all(callable(getattr(G, c["fn"], None)) and c["needs"] == G.needs_of(job) and c["unseen_h"] == G.UNSEEN_H[job]
             and c["caste"] == ("wright",) for job, c in G.CHORES.items())
    check(ok and set(G.CHORES) == {"repair", "regrow", "grow", "wall", "apply"} and
          G.CHORES["repair"]["when"] == [["dev.fault", "==", True]] and G.CHORES["regrow"]["when"] == [["dev.broken", "==", True]],
          "U11 the chores' specs (R6, G-19): repair, regrow, grow, wall, apply - their effects and materials")
    for c in G.CHORES.values():
        if c["when"]:
            K.compile_rule(c["when"])
    check(True, "U11 the chores' when clauses compile in the registry's DSL")


UNIT = (("U1 wear", u1_wear), ("U2 fault", u2_fault), ("U3 repair", u3_repair), ("U4 broken", u4_broken),
        ("U5 regrowth", u5_regrow), ("U6 the plan", u6_plan), ("U6w the Works' kinds that make nothing", u6_works),
        ("U7 the growth queue", u7_queue),
        ("U8 upgrades", u8_upgrade), ("U9 walls", u9_walls), ("U10 decline", u10_decline), ("U11 junk", u11_junk))


def unit():
    clock = HS.SuiteClock()
    for name, fn in UNIT:
        print("-- " + name, flush=True)
        try:
            with HS.lives():        # (the sums of these sections are of the fourteen's hive; U6 has a factory kind live itself)
                fn()
        except Exception:
            traceback.print_exc()
            check(False, "%s: the checks ran to the end" % name)
    clock.judge(check, 5.0, "the stand-in sections")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seed = int(args[0]) if args else 4242
    t0 = time.time()
    if "--world" not in sys.argv:
        unit()
    if "--unit" not in sys.argv:
        world(seed, keep="--keep" in sys.argv)
    print("%s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    for f in FAILS:
        print("  FAILED: " + f)
    return 1 if FAILS else 0


# ====================================================================== the world (W1-W5)
class FakeWS:
    """A browser that keeps what it is sent (broadcasts come as text)."""

    def __init__(self):
        self.sent = []

    def send_json(self, m):
        self.sent.append(m)

    def send_text(self, t):
        if t.startswith(('{"t":"ents"', '{"t":"hud"')):
            return
        try:
            self.sent.append(json.loads(t))
        except ValueError:
            pass
        if len(self.sent) > 6000:
            del self.sent[:3000]

    def of(self, t, kind=None):
        return [m for m in self.sent if isinstance(m, dict) and m.get("t") == t and (kind is None or m.get("kind") == kind)]


def ticks(s, n):
    for _ in range(n):
        s._tick(0.05)


def load_round(s, x, z, r=1, wait=60):
    w = s.world
    cx, cz = int(x) >> 4, int(z) >> 4
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            w.request(cx + dx, cz + dz)
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            w.wait_chunk(cx + dx, cz + dz, wait)


def unload(w, key):
    """A chunk dropped from memory as unload_far drops it (a touched one saved first)."""
    from sentient.persist import writer
    c = w.chunks.get(key)
    if c is None:
        return
    if c.touched and c.dirty:
        writer.write_bytes(w._chunk_path(*key), c.to_save())
        c.dirty = False
    with w.lock:
        w.chunks.pop(key, None)
        w.payload_cache.pop(key, None)
    w.nav_cache.pop(key, None)


def saved(w, key):
    from sentient.persist import writer
    path = w._chunk_path(*key)
    return os.path.exists(path) or writer.pending(path) is not None


def found_v2(s, H, doctrine, size, seed):
    p = s.player
    towns = sorted([t for t in s.towns if not t.get("destroyed")], key=lambda t: math.hypot(t["x"] - p.pos[0], t["z"] - p.pos[2]))
    for i, t in enumerate(towns[:12]):
        h = H.found_hive(t, random.Random(seed + i), doctrine, size)
        if h is not None:
            return h
    return None


def beat(X, secs, n=1):
    """n growth beats over secs clock seconds in all (the clock moved with them; the world ticked a little after)."""
    s, H, h = X.s, X.H, X.h
    for _ in range(n):
        s.clock.t += secs / n
        G.step(H, h, secs / n, s.clock.t)


def above(X, cell, dy=None):
    """The player on the surface right over a cell of the hive (another deck than a hall's: unseen by the hive)."""
    h = X.h
    X.s.player.pos = [cell[0] + 0.5, float(h["y"]) + 2.0 if dy is None else cell[1] + dy, cell[2] + 0.5]


def queue(h, slot, kind, t):
    """A growth queued as the daily plan queues one (the world's bloom cap is under three without a Root Bloom: the
    plan itself is U6's)."""
    G._g(h)["queue"].append({"slot": slot, "kind": kind, "t": round(t, 1), "paid": False, "paid_t": None, "t0": None,
                             "gr": 0.0, "gr_t": None, "by": None, "design": False, "flaw": None})


def w1_loaded(X):
    s, H, h, w = X.s, X.H, X.h, X.s.world
    plan = H.plans[h["id"]]
    to_world, rot = ST.transform(h, plan)
    slots = [a for a in plan["alcoves"] if K.live((a.get("spec") or {}).get("kind"))]
    if not check(len(slots) >= 2, "W1 %s has growth slots of live kinds (%d)" % (h["id"], len(slots))):
        return
    seen_keys, pick = set(), []
    for al in slots:
        wa = list(to_world(*al["a"]))
        k = (wa[0] >> 4, wa[2] >> 4)
        if k not in seen_keys:
            seen_keys.add(k)
            pick.append((al, wa))
    X.slots = pick
    al, wa = pick[0]
    kind = al["spec"]["kind"]
    bid = B.HOLLOW_DEVICE[kind]
    above(X, wa)
    load_round(s, wa[0], wa[2], r=1)
    for _ in range(400):
        if not H.stamper.queue:
            break
        ticks(s, 2)
    ticks(s, 5)
    hits = []
    w.listeners.append(lambda x, y, z, b, m, c: hits.append(((x, y, z), b, c)))
    X.ws.sent.clear()
    queue(h, al["id"], kind, s.clock.t)
    beat(X, 4 * GH + 60.0, 6)                           # (paid, then the grow chore 4 gh after: unseen from the surface)
    e = next((q for q in h["eco"]["growth"]["queue"] if q["slot"] == al["id"]), {})
    started = e.get("t0") is not None and e.get("paid")
    beat(X, DAY, 48)                                   # (a game day of work in 25 s beats: every 0.05 step crossed)
    dev = h["devices"].get("%s:%s" % (h["id"], al["id"]))
    ticks(s, 3)
    t = w.get_tile(*wa)
    w.listeners.pop()
    check(started and dev is not None and dev["kind"] == kind and {"slot": al["id"], "kind": kind} ==
          {k: v for k, v in (h["grown"][-1]).items() if k != "t"},
          "W1 a growth of a %s into %s (a loaded chunk, the player on the surface over it): paid, started, its record and "
          "hive['grown']" % (kind, al["id"]))
    check(w.get(*wa) == bid and t and t.get("type") == "hdev" and t.get("dev") == (dev or {}).get("id"),
          "W1 ... its blocks and tile in the world at once (block %s, tile %s)" % (w.get(*wa), (t or {}).get("dev")))
    wr = [c for (c3, b, c) in hits if list(c3) == wa and b == bid]
    check(wr and wr[-1][0] == "npc" and wr[-1][1] in H.units_of(h, "wright"),
          "W1 ... written as a Wright's tracked edit (%s)" % (wr[-1:],))
    buds = [m["gr"] for m in X.ws.of("hollow", "bud") if m.get("id") == al["id"]]
    check(buds == [round(k * 0.05, 2) for k in range(21)],
          "W1 the bud steps to the browser on 0.05 steps: %d (%s .. %s)" % (len(buds), buds[:2], buds[-2:]))
    fx = [m for m in X.ws.of("fx", "hollow_grow")]
    check(fx and fx[-1]["k"] == kind and fx[-1]["regrow"] is False, "W1 the hollow_grow effect (%s)" % fx[-1:])
    states = [m for m in X.ws.of("hdev_state") if dev and m.get("pos") == dev["a"]]
    check(states and al["id"] not in {b["id"] for b in H.plan_msg(h)["buds"]},
          "W1 its tile pushed (hdev_state x%d); the slot no longer a bud in the plan message" % len(states))


def w2_saved(X):
    s, H, h, w = X.s, X.H, X.h, X.s.world
    if len(getattr(X, "slots", ())) < 2:
        check(False, "W2 a second growth slot in another chunk")
        return
    al, wa = X.slots[1]
    kind = al["spec"]["kind"]
    bid = B.HOLLOW_DEVICE[kind]
    key = (wa[0] >> 4, wa[2] >> 4)
    above(X, wa)                                       # (the player over it while it loads: the ticks waiting for the
    load_round(s, wa[0], wa[2], r=0)                   # stamper never drop it as too far from her - any world seed)
    for _ in range(400):
        if not H.stamper.queue:
            break
        ticks(s, 2)
    c = w.chunks.get(key)
    if c is not None:
        c.touched = True                               # (a chunk once changed: saved, never stamped again)
        c.dirty = True
    X.s.player.pos = [wa[0] + 0.5 + 400.0, float(h["y"]) + 2.0, wa[2] + 0.5]       # (far away: unseen, not loaded)
    unload(w, key)
    if not check(key not in w.chunks and saved(w, key), "W2 the slot's chunk %s saved and not loaded" % (key,)):
        return
    queue(h, al["id"], kind, s.clock.t)
    beat(X, 4 * GH + DAY + 120.0, 12)
    dev = h["devices"].get("%s:%s" % (h["id"], al["id"]))
    q = [e for e in h.get("edits") or () if (e["cell"][0] >> 4, e["cell"][2] >> 4) == key]
    check(dev is not None and key not in w.chunks and any(e["cell"] == wa and e["bid"] == bid for e in q),
          "W2 a growth into a saved chunk not loaded: its record, its writes queued in hive['edits'] (%d)" % len(q))
    load_round(s, wa[0], wa[2], r=0)
    ticks(s, 3)
    t = w.get_tile(*wa)
    left = [e for e in h.get("edits") or () if (e["cell"][0] >> 4, e["cell"][2] >> 4) == key]
    check(w.get(*wa) == bid and t and t.get("dev") == (dev or {}).get("id") and not left,
          "W2 ... made when the chunk loads: block %s, tile %s, nothing left queued (%d)" % (w.get(*wa), (t or {}).get("dev"),
                                                                                         len(left)))


def w3_regrow(X):
    s, H, h, w = X.s, X.H, X.h, X.s.world
    devs = sorted((d for d in h["devices"].values() if d["kind"] in ("frame", "loom", "cocoon") and not any(d.get("occ") or ())
                   and not d.get("broken")), key=lambda d: d["id"])
    if not check(devs, "W3 an empty v1 device to break"):
        return
    dev = devs[0]
    a = list(dev["a"])
    bid = B.HOLLOW_DEVICE[dev["kind"]]
    above(X, a)
    load_round(s, a[0], a[2], r=1)
    ticks(s, 5)
    if not check(w.get(*a) == bid, "W3 %s's anchor in the world (%s)" % (dev["id"], w.get(*a))):
        return
    s.break_block(a[0], a[1], a[2], cause=("player", s.player.id), tool=None, actor_pos=s.player.pos)
    broke = dev.get("broken") and w.get(*a) in (0, None) or (dev.get("broken") and not B.SOLID[w.get(*a) or 0])
    hits = []
    w.listeners.append(lambda x, y, z, b, m, c: hits.append(((x, y, z), b, c)))
    X.ws.sent.clear()
    beat(X, 2 * GH + 30.0, 4)
    rg = dict(dev.get("regrow") or {})
    beat(X, 0.5 * DAY + 60.0, 8)
    ticks(s, 3)
    w.listeners.pop()
    wr = [c for (c3, b, c) in hits if list(c3) == a and b == bid]
    st = [m for m in X.ws.of("hdev_state") if m.get("pos") == a]
    check(broke and rg.get("t0") is not None, "W3 the player broke %s's anchor: broken; the hive started its regrowth "
          "unseen (%s)" % (dev["id"], rg))
    check(not dev.get("broken") and dev.get("on") and w.get(*a) == bid and wr and wr[-1][0] == "npc",
          "W3 regrown: the anchor back as a Wright's tracked edit (%s), the record new, on" % (wr[-1:],))
    check(st and "broken" not in (st[-1]["tile"].get("st") or {}),
          "W3 its tile pushed without st.broken (hdev_state x%d)" % len(st))
    fx = [m for m in X.ws.of("fx", "hollow_grow") if m.get("regrow")]
    check(fx, "W3 the hollow_grow effect of a regrowth (%s)" % fx[-1:])


def w4_wall(X):
    s, H, h, w = X.s, X.H, X.h, X.s.world
    al, wa = X.slots[0]
    cell = None
    for dy in range(0, 4):
        for dx in range(-6, 7):
            for dz in range(-6, 7):
                c = (wa[0] + dx, wa[1] + dy, wa[2] + dz)
                b = w.get(*c)
                if b in (B.bid("hollow_bone"), B.bid("hollow_carapace"), B.bid("hollow_flesh")):
                    cell = c
                    break
            if cell:
                break
        if cell:
            break
    if not check(cell is not None, "W4 a wall of the hive by the first slot"):
        return
    bid, meta = w.get(*cell), w.get_meta(*cell)
    above(X, cell)
    s.break_block(cell[0], cell[1], cell[2], cause=("player", s.player.id), tool=None, actor_pos=s.player.pos)
    # (the manager's on_block_broken hands a v2 hive's broken blocks to growth from WP-30 on; here the test does)
    G.on_block_broken(H, cell[0], cell[1], cell[2], bid, meta, None, ("player", s.player.id))
    gone = w.get(*cell) != bid
    hits = []
    w.listeners.append(lambda x, y, z, b, m, c: hits.append(((x, y, z), b, c)))
    p0 = ECO.stock_of(h, "plates")
    beat(X, 2 * GH + 60.0, 4)
    w.listeners.pop()
    wr = [c for (c3, b, c) in hits if c3 == cell and b == bid]
    check(gone and w.get(*cell) == bid and wr and wr[-1][0] == "npc" and p0 - ECO.stock_of(h, "plates") == 1 and
          not h["eco"]["growth"]["walls"], "W4 the wall the player broke at %s mended unseen, a Wright's tracked edit (%s), "
          "a plate" % (list(cell), wr[-1:]))


def w5_women(X):
    s, H, h, w = X.s, X.H, X.h, X.s.world
    mgr = s.npcs
    held = []
    for dev in sorted(h["devices"].values(), key=lambda d: d["id"]):
        for slot, nid in H.devices.occupants(dev):
            if dev["kind"] in ("frame", "berth", "loom", "cocoon", "cradle"):
                held.append((dev, nid))
    if not check(held, "W5 women held in the hive (%d)" % len(held)):
        return
    dev, nid = held[0]
    above(X, dev["a"])
    load_round(s, dev["a"][0], dev["a"][2], r=1)
    n = H.activate(nid)
    ticks(s, 2)
    inw = n is not None and (n.d.get("ahold") or {}).get("dev") == dev["id"]
    cs = h["eco"]["stock"]["clotsilk"]
    h["eco"]["stock"]["clotsilk"] = 0.0                 # (no clot-silk: nothing mends the fault before it breaks)
    dev["fault"], dev["fault_t"] = True, s.clock.t - 2 * DAY + 5.0
    beat(X, 30.0, 1)
    h["eco"]["stock"]["clotsilk"] = cs
    o = [x for x in h.get("orders") or () if x.get("id") == nid]
    check(inw and dev.get("broken") and n is not None and not n.d.get("ahold") and o and o[0]["prio"] == 3 and
          o[0]["why"] == "broken", "W5 %s broke under %s in the world: let go there, a Keeper's order for her (%s; in the "
          "world held %s, broken %s, held after %s)" % (dev["id"], nid, o[:1], inw, dev.get("broken"),
                                                        (n.d.get("ahold") if n is not None else None)))


W6_SECS = 420.0                 # world seconds the women of a failing hive have to walk out of it (deck 3 to the gate:
                                # ~2 minutes on their own feet, 1.5-2.7 minutes seen; the loop ends with the last)


def w6_dormant(X):
    """Its crew dies with women in it, in the world (one shut in a pen, one in a deck-3 device, one on a gallery stand,
    the rest wherever they are): the hive fails - every woman let go, every seal-door in the world fallen - and they
    walk out on their own feet (the captive mind's way to the gate); out of its walls each is free; whoever is still in
    it after W6_SECS stays by her own mind with a way out open to her; it falls silent only after the last."""
    s, H, h, w = X.s, X.H, X.h, X.s.world
    mgr = s.npcs
    from sentient.hollow import gallery as GAL
    from sentient.hollow import route as ROUTE
    held = [(d, nid) for d in sorted(h["devices"].values(), key=lambda d: d["id"])
            for slot, nid in H.devices.occupants(d) if nid not in mgr.active]
    pens = [p for p in h.get("pens") or () if p.get("cells") and p.get("door")]
    stands = [tuple(int(v) for v in c) for c in h.get("stands") or ()]
    if not check(len(held) >= 3 and pens and stands, "W6 women held out of the world (%d), pens (%d), stands (%d)" %
                 (len(held), len(pens), len(stands))):
        return
    # by day, nothing of the night about (a night stalker in its courtyard frightens women - and kills them - where
    # nothing of the hive does: the world's danger, not this section's; at night they curl up till morning): from
    # the next 06:00 (night is 18:15-05:45) - with W6_SECS the walk ends by 17:30
    from sentient.sim import clock as CLK
    if not 6.0 <= s.clock.hour < 6.5:
        df = s.clock.day_float
        six = math.floor(df) + 0.25
        s.clock.t = ((six if six >= df else six + 1.0) - 0.25) * CLK.DAY_SECONDS
    for c in list((getattr(getattr(s, "creatures", None), "items", None) or {}).values()):
        if getattr(c, "transient", False) and getattr(c, "temper", None) in ("undead", "hostile"):
            c.left = True                              # (gone off out of the world at its next step)
    # A: shut in a pen, in the world
    pen = pens[0]
    dev_a, nid_a = held[0]
    H.devices.release_record(nid_a, "transfer")
    H.pen_put_record(h, pen, nid_a)
    c0 = pen["cells"][0]
    X.s.player.pos = [c0[0] + 6.5, float(c0[1]) + 0.1, c0[2] + 0.5]
    load_round(s, c0[0], c0[2], r=2)
    ticks(s, 5)
    na = H.activate(nid_a)
    # B: in a device on deck 3, in the world
    dev_b, nid_b = next(((d, n) for d, n in held[1:] if int(d.get("deck", 1) or 1) == 3), held[1])
    load_round(s, dev_b["a"][0], dev_b["a"][2], r=1)
    nb = H.activate(nid_b)
    # C: on a gallery stand, in the world (as a Keeper sets her there)
    dev_c, nid_c = next((d, n) for d, n in held[2:] if n != nid_b)
    load_round(s, stands[0][0], stands[0][2], r=1)
    load_round(s, dev_c["a"][0], dev_c["a"][2], r=1)
    nc = H.activate(nid_c)
    ticks(s, 3)
    placed = None
    if nc is not None:
        placed, _why = GAL.place(H, h, nc, stands[0], (H.units_of(h, "wright") or H.units_of(h))[0])
    ticks(s, 3)
    set_up = na is not None and nb is not None and nc is not None and placed is not None and \
        bool(nc.d.get("display")) and H.pen_at(h, na.pos) is pen
    # the player in the courtyard (every deck below out of her sight); the crew seen, then dead
    X.s.player.pos = [h["x"] + 0.5, float(h["y"]) + 2.0, h["z"] + 0.5]
    load_round(s, h["x"], h["z"], r=4)
    ticks(s, 10)
    beat(X, 30.0, 1)
    women = list(H.captives_of(h))
    for u in list(h.get("units") or ()):
        n = mgr.active.get(u)
        if n is not None:
            mgr._death(n, "test")
        if u in mgr.index:
            mgr.index[u]["alive"] = False
    X.ws.sent.clear()
    said = []                                          # (the manager keeps only its last 60 log lines)
    real_log = H.log
    H.log = lambda text, hive=None, kind="hollow": (said.append(text), real_log(text, hive, kind))[1]
    beat(X, GH + 60.0, 3)
    dec = h["eco"]["decline"]
    door = B.bid("hollow_door")
    cells = [c for c in G._door_cells(h) if (c[0] >> 4, c[2] >> 4) in w.chunks]
    standing = [c for c in cells if w.get(*c) == door]
    sap = [d["id"] for d in (h.get("a") or {}).get("doors") or ()]
    slack = all(((h.get("doors") or {}).get(i) or {}).get("slack") for i in sap)
    in_dev = [d["id"] for d in h["devices"].values() if any(d.get("occ") or ())]
    in_pen = [p["id"] for p in h["pens"] if p.get("occ")]
    check(set_up and dec.get("failing") is not None and not h.get("dead") and len(women) >= 3,
          "W6 its crew dead an hour, %d women in it (one in a pen, one in %s on deck %s, one on a stand - all three in "
          "the world): it fails, not silent while they are in it" % (len(women), dev_b["id"], dev_b.get("deck")))
    check(not in_dev and not in_pen and not nc.d.get("display") and cells and not standing and slack,
          "W6 ... every woman let go (devices %s, pens %s, the stand %s) and every one of its seal-doors in the world "
          "fallen (%d of %d door cells still standing), their states slack" %
          (in_dev, in_pen, bool(nc.d.get("display")), len(standing), len(cells)))
    # the player waits before its gate (whoever hails her walks out to her) - where a woman walked out of the world is
    # set down: a place a body can stand, out of its walls
    from sentient.ai import nav as NAV
    spot = G._out_spot(H, h)
    ok = NAV.node_ok(w, *(int(math.floor(v)) for v in spot))
    check(bool(ok) and ok[1] >= NAV.STAND_H and abs(ok[0] - spot[1]) < 0.1 and not G._within(H, h, spot),
          "W6 ... before its gate, where a woman walked out of the world stands: a place a body can stand, out of its "
          "walls (%s: %s)" % ([round(v, 2) for v in spot], ok))
    X.s.player.pos = [spot[0], spot[1] + 0.1, spot[2]]
    t0 = s.clock.t
    freed, died = {}, {}

    def watch():
        # free: no longer the hive's (H.escaped took her off its captives); dead: and what of
        for nid in women:
            if nid in freed or nid in died:
                continue
            if not (mgr.index.get(nid) or {}).get("alive"):
                o = mgr.active.get(nid)
                died[nid] = (round(s.clock.t - t0), getattr(getattr(o, "body", None), "cause_of_death", None))
            elif nid not in (h.get("captives") or ()):
                freed[nid] = round(s.clock.t - t0)
    while s.clock.t - t0 < W6_SECS and len(freed) + len(died) < len(women):
        ticks(s, 20)
        G.step(H, h, 1.0, s.clock.t)
        watch()
    abc = {k: freed.get(v) for k, v in (("pen", nid_a), ("deck 3", nid_b), ("stand", nid_c))}
    why = {}
    for nid in freed:
        rec = mgr.active[nid].d if nid in mgr.active else mgr.load_record(nid) or {}
        r = (rec.get("was_taken") or {}).get("why")
        why[r] = why.get(r, 0) + 1
    for nid, (t, cause) in sorted(died.items()):
        b = getattr(mgr.active.get(nid), "body", None)
        print("     W6 %s died %s s in: %s (%s)" % (nid, t, cause, {k: round(float(getattr(b, k, 0) or 0), 2) for k in (
            "hunger", "thirst", "starve", "dehyd", "temp", "spo2", "blood_loss")} if b is not None else None), flush=True)
    # the women still in it after W6_SECS: kept by their own minds (hiding, fleeing...), never by a door - the hive's
    # router plans each of them a captive's walk (no key) from where she stands below to before its gate, the plain
    # search one from its courtyard (no door to open on the way)
    late = {}
    for nid in women:
        if nid in freed or nid in died:
            continue
        o = mgr.active.get(nid)
        sm = mgr.index.get(nid) or {}
        pos = list(o.pos) if o is not None else sm.get("pos")
        way = None
        goal = [int(math.floor(v)) for v in spot]
        try:
            way = ROUTE.plan_route(H, h, pos, goal, dict(ROUTE.CAPTIVE, age=o.age if o is not None else 30)) or \
                NAV.find_path(w, [int(math.floor(v)) for v in pos], goal, max_nodes=40000, near=2.0,
                              can_open_doors=False)
        except Exception:
            traceback.print_exc()
        cur = getattr(mgr.brains.get(nid), "current", None)
        thr = getattr(cur, "threat", None) or (getattr(cur, "kw", None) or {}).get("threat")
        late[nid] = (getattr(cur, "name", None), way is not None, [round(v) for v in pos] if pos else None,
                     (mgr.name_of(thr) if thr in mgr.index else
                      getattr(getattr(getattr(s, "creatures", None), "get", lambda _x: None)(thr), "species", thr))
                     if thr is not None else None, (H.pen_at(h, pos) or {}).get("id") if pos else None)
    # (free out of its walls - "dormant" - or, one already far off, by the beat's own 140 m - "escaped")
    check(all(v is not None for v in abc.values()) and set(why) <= {"dormant", "escaped"} and why.get("dormant", 0) >= 3,
          "W6 ... each walked out on her own feet and was free out of its walls - from the pen, from deck 3, from the "
          "stand at %s s; %d of %d women free within %.0f s (%s)" % (abc, len(freed), len(women), W6_SECS, why))
    check(not died, "W6 ... none of them died (%s)" % died)
    check(len(freed) * 3 >= len(women) * 2 and all(v[1] for v in late.values()) and
          (not late or (dec.get("failing") is not None and not h.get("dead"))),
          "W6 ... the rest free to go: each still in it has a way out, a captive's walk to its gate with no door between "
          "(%s: doing, a way out, at, from, in a pen) - and the hive is still failing while one is" % (late,))
    check(not any(v[4] for v in late.values()),
          "W6 ... none of them left standing in a pen whose door fell (an open pen is no pen: she runs for the gate) - %s"
          % ([(k, v[4]) for k, v in late.items() if v[4]],))
    # the last of them set down before its gate (as anyone carried out of it): the next beat frees her; with the last it
    # falls silent
    for nid in late:
        o = mgr.active.get(nid)
        if o is not None:
            mgr.teleport_near(o, spot)
        else:
            sm = mgr.index.get(nid) or {}
            sm["pos"], sm["pos_valid"] = list(spot), True
    ticks(s, 2)
    G.step(H, h, 1.0, s.clock.t)
    watch()
    if not h.get("dead"):
        for nid in G._women(H, h):
            sm = mgr.index.get(nid) or {}
            print("     W6 still its own: %s (counted at first %s, in the world %s, taken %s, ax %s, at %s)" %
                  (nid, nid in women, nid in mgr.active, sm.get("taken"), sm.get("ax"), sm.get("pos")), flush=True)
        print("     W6 its log since: %s" % [x for x in said if "got away" not in x], flush=True)
    del H.log
    for nid in late:
        if nid not in freed and nid not in died:
            o = mgr.active.get(nid)
            pos = list(o.pos) if o is not None else (mgr.index.get(nid) or {}).get("pos")
            print("     W6 %s set down at %s (the spot %s): within its walls %s, a captive %s" %
                  (nid, [round(v, 1) for v in pos or ()], [round(v, 1) for v in spot], G._within(H, h, pos),
                   nid in (h.get("captives") or ())), flush=True)
    hl = [m for m in X.ws.of("hollow", "hives")]
    alive = [x.get("alive") for m in hl[-1:] for x in m.get("list") or () if x.get("id") == h["id"]]
    check(len(freed) + len(died) == len(women) and h.get("dead") and dec.get("dormant") and dec.get("failing") is None
          and not any(d.get("on") for d in h["devices"].values()) and alive == [False],
          "W6 ... with the last of them out of its walls (%d set down there) it fell silent - dead %s, its devices off, "
          "its marker greyed (alive %s; %d hive lists sent)" % (len(late), h.get("dead"), alive, len(hl)))
    got = sum(1 for x in said if "got away" in x)
    first = next((i for i, x in enumerate(said) if "falters" in x), None)
    check(got == len(freed) and first is not None and all("got away" not in x for x in said[:first]),
          "W6 ... each got away once in its log (%d of %d), after the failing was told (line %s)" %
          (got, len(freed), first))


WORLD = (("W1 a growth in a loaded chunk", w1_loaded), ("W2 a growth in a saved chunk", w2_saved),
         ("W3 regrowth", w3_regrow), ("W4 a wall", w4_wall), ("W5 women", w5_women),
         ("W6 dormancy in the world", w6_dormant))


def world(seed, keep=False):
    """The world sections (W1-W5) - see the module's docstring."""
    from sentient.app import App
    from sentient.core import errors
    from sentient.persist import writer

    class X:
        pass
    errors.reset()
    data = tempfile.mkdtemp(prefix="hollow_growth_")
    t0 = time.time()
    app = None
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings["gameplay"]["autosave_minutes"] = 0
        ok, d = app.new_world({"name": "Growth", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "off"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        if not check(ok and not app.job.get("error"), "a world (%s)" % (app.job.get("error") or "%.0f s" % (time.time() - t0))):
            return
        s = app.session
        s.stop()
        ws = FakeWS()
        conn = app.connect(ws)
        s._handle(conn, {"t": "join", "mature": True})
        X.app, X.s, X.ws, X.H = app, s, ws, s.hollow
        load_round(s, s.player.pos[0], s.player.pos[2], 2)
        s.player.body.immortal = True
        ticks(s, 40)
        X.h = found_v2(s, X.H, "harvest", "medium", 11)
        if not check(X.h is not None and int(X.h.get("gen", 1)) == 2, "a v2 hive founded (%s, %.0f s)" %
                     ((X.h or {}).get("id"), time.time() - t0)):
            return
        ECO.init_eco(X.h, X.H.plans[X.h["id"]], s.clock.t)
        X.h["eco"]["stock"].update({"bloom": 8.0, "plates": 60.0, "silk": 30.0, "gems": 8.0, "clotsilk": 12.0})
        check(X.H.units_of(X.h, "wright"), "the hive has Wrights (%d)" % len(X.H.units_of(X.h, "wright")))
        ticks(s, 10)
        for name, fn in WORLD:
            print("-- " + name, flush=True)
            try:
                fn(X)
            except Exception:
                traceback.print_exc()
                check(False, "%s: the checks ran to the end" % name)
        check(not errors.counts(), "no error in the game loop or growth (%s)" % (errors.counts(),))
        check(time.time() - t0 < 240.0, "the world sections in %.0f s (< 240 s: W6 walks the women out for real)" %
              (time.time() - t0))
    finally:
        try:
            if app is not None:
                app.unload()
        except Exception:
            traceback.print_exc()
        writer.flush()
        if keep:
            print("     the world is kept in %s" % data)
        else:
            shutil.rmtree(data, ignore_errors=True)


if __name__ == "__main__":                 # (required: the world's process pools import this file again)
    import multiprocessing
    multiprocessing.freeze_support()
    sys.exit(main())
