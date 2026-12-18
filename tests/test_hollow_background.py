"""The background simulation on stand-ins (economy_minds.md 9 and 11's B1-B4, B6; plan.md WP-17's acceptance; audit 2 #5,
D6's background part and 3.4's unit part): no world, under 20 s.

  B1   the tiers: near within the hive's bounds + 60 blocks, far within 1,000, remote beyond; their cadences (and the
       Cantor's decisions at them), the ambient and social switches; the slice sizes; every device worked at least every
       20 clock s near; growth and junk handled
  B2   the cursor: a game day of 1 s beats in slices = the same day with every device worked every beat (WP-05's stub)
       within 1 % - every stock, device output and session, the banks and lines, and the women's bodies; and where the
       stub itself is off (the v1 loom's and Dynamo's strain, rounded to 1e-4 at every 1 s call) the slices keep the
       closed form
  EQ   the same rules near, far and remote: one hive, its moves scripted alike, a game day at 1 s (sliced), 20 s and
       120 s beats - the same stocks, outputs and bodies (1 % far; 1 % remote but the banks, which wait one beat of the
       ledger: 0.05), the same women in the same places, the same staffing, every move done within one beat of its ETA;
       and the remote hive has lived its day (nothing frozen)
  B3   the I/O queue: at most 4 loads and 4 writes a hive a beat (counted on the records themselves), by priority then
       age, a key once; queued moves keep their slot reserved (nobody else's move gets it) until done; a failing woman's
       mending goes through it; the allocator's bg budget a decision
  B4   pending moves: the ETA the sum of the legs (1 s a block, 30 s a deck); she stays in her old place until it, is in
       the new one at the first beat after, the old one freed in the same step; her body's clock exact across the move
       (no gap, no overlap); she comes into the world first -> an order for a Keeper with the legs left (5.8's prio rule);
       refusals (a minor, a man, not the hive's, the dead, full, failing to a working kind, the cap, one a captive); never
       onto a dark deck (D3) - the fallbacks, else she stays; orders for women out of the world adopted as moves
  MSG  the moves message (audit 2 #5): its shape; the legs on the player's deck within 72 m, none walked, none of a woman
       in the world; plain JSON; None when nothing is to be drawn
  D6   one-day steps at the remote tier for three days, then every woman brought back into the world (catch_up): nothing
       past a stop, no vital past a hard mark, nobody dead; care first at every step size: a dark hive with nothing
       generating keeps its wards' women on the care reserve at a one-day step as at 20 s steps
  B6   the near beat of a large stand-in hive (the small plan's devices x3 and stand-in factory kinds: 261 devices, 110
       women, the player inside): <= 3 ms mean, <= 8 ms max; the cursor's slice <= 1 ms; the far beat <= 4 ms mean,
       <= 12 ms max (best of three runs: the machine is shared)

The large hive is a stand-in until generator v2 is on the trunk (MG1): see runs/wp17/report.md for re-measuring B6 on a
real large v2 hive.

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_background.py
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

import hollowstand as HS                                    # noqa: E402
from sentient.hollow import background as BG               # noqa: E402
from sentient.hollow import beat2                          # noqa: E402
from sentient.hollow import cantor as CANTOR               # noqa: E402
from sentient.hollow import devices as D                   # noqa: E402
from sentient.hollow import economy as ECO                 # noqa: E402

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


# ====================================================================== stand-in factory kinds (as a D-wave writes one)
class Bx(D.Kind):
    """A factory kind: its work() puts what it makes through ECO.made/ECO.put over the time it is given (integration
    3.1's pattern), its bg moves her body in closed form, exact at any step (no rounding), and keeps her clock: LOG[nid]
    lists every (from, to, device) span the background worked her."""
    slots = 2
    pose = "bx"
    RATE = 0.02                                     # strain a game hour, out of the world
    LOG = {}

    def work(self, H, hive, dev, dtc, now):
        sp = ECO.row(dev.get("kind")) or {}
        for res in sp.get("makes") or {}:
            q = ECO.made(H, hive, dev, res, dtc / GH)
            if q > 0:
                ECO.put(hive, res, q, dev)
        st = dev.setdefault("st", {})
        st["run"] = st.get("run", 0.0) + dtc
        return False

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med = sm.setdefault("med", {})
        med["strain"] = min(1.0, float(med.get("strain", 0.0)) + self.RATE * dtc / GH)
        Bx.LOG.setdefault(nid, []).append((now - dtc, now, dev.get("id")))


def register():
    HS.standin_kind("bx_press", cls=type("BxPress", (Bx,), {}), slots=2, deck=(2,), shed=None, needs_power=False,
                    makes={"plates": 0.25})


def forget():
    HS.forget_kind("bx_press")


class Frozen:
    """The Cantor's decisions held off (the background's rules isolated from the v1 Cantor's dice; WP-22's allocator
    decides deterministically)."""
    def __enter__(self):
        self.saved = CANTOR.decide
        CANTOR.decide = lambda *a, **kw: None
        return self

    def __exit__(self, *a):
        CANTOR.decide = self.saved


class Stub:
    """WP-05's stub cursor: every device every beat (Devices.work) - the reference of B2."""
    def __enter__(self):
        self.saved = BG.cursor
        BG.cursor = lambda H, hive, dtc, now: H.devices.work(hive, dtc, now)
        return self

    def __exit__(self, *a):
        BG.cursor = self.saved


class Meter:
    """The record loads and writes of the stand-in's people, counted where they happen (NPCs.load_record, _write)."""
    def __init__(self, H):
        self.mgr = H.s.npcs
        self.loads = self.writes = 0

    def __enter__(self):
        lf, wf = self.mgr.load_record, self.mgr._write

        def load(nid):
            self.loads += 1
            return lf(nid)

        def write(d):
            self.writes += 1
            return wf(d)
        self.mgr.load_record, self.mgr._write = load, write
        return self

    def __exit__(self, *a):
        del self.mgr.load_record
        del self.mgr._write

    def reset(self):
        got = (self.loads, self.writes)
        self.loads = self.writes = 0
        return got


# ====================================================================== hives
EXTENT = [-19, -17, 78, 73]                         # the plan meta's extent (local = world: the stand-in sits at 0,60,0)


def small_hive(n=30, seed=5, kinds=None, extra=()):
    """The plan's small labour hive (its v1-kind devices), four stand-in presses on deck 2, its bounds, n women held out
    of the world in the first free places of `kinds`, then any `extra` devices (empty)."""
    H = HS.stand_h()
    hive = HS.v2_hive(H)
    hive["bounds"] = list(EXTENT)
    for i in range(4):
        HS.device(H, hive, "bx_press", deck=2, i=700 + i)
    ids = HS.fill(H, hive, n, seed=seed, kinds=kinds or (HS.FILL_ORDER + ("bx_press",)))
    for j, (kind, deck) in enumerate(extra):
        HS.device(H, hive, kind, deck=deck, i=800 + j)       # (empty: places for the moves)
    return H, hive, ids


def large_plan(copies=3, dx=130):
    p = HS.load_plan()
    devs = []
    for r in range(copies):
        for spec in p["devices"]:
            s = copy.deepcopy(spec)
            if r:
                s["id"] = "%s~%d" % (spec["id"], r)
                s["a"] = [spec["a"][0] + dx * r, spec["a"][1], spec["a"][2]]
                if s.get("stand"):
                    s["stand"] = [spec["stand"][0] + dx * r, spec["stand"][1], spec["stand"][2]]
            devs.append(s)
    p["devices"] = devs
    p["size"] = "large"
    p["extent"] = [EXTENT[0], EXTENT[1], EXTENT[2] + dx * (copies - 1), EXTENT[3]]
    return p


def large_hive(n=110, seed=9, presses=24):
    """A large stand-in hive (the small plan's devices x3 - 237 of the v1 kinds - and `presses` stand-in factory kinds:
    261 devices) with n women held out of the world: the B-cost target's hive until generator v2's large plans are on the
    trunk (MG1)."""
    H = HS.stand_h()
    plan = large_plan()
    hive = HS.v2_hive(H, plan=plan)
    hive["bounds"] = list(plan["extent"])
    for i in range(presses):
        HS.device(H, hive, "bx_press", deck=2, i=900 + i)
    ids = HS.fill(H, hive, n, seed=seed, kinds=HS.FILL_ORDER + ("bx_press",))
    return H, hive, ids


def held_in(H, hive):
    return {did: [o for o in dev.get("occ") or ()] for did, dev in hive["devices"].items()}


def where(H, nid):
    tk = (H.s.npcs.index.get(nid) or {}).get("taken") or {}
    return tk.get("dev")


# ====================================================================== snapshots and comparisons
SKIP_MED = ("bl_t", "t", "st", "draw_t", "chk", "mt")            # (clock stamps, not amounts)


def snap(H, hive, ids):
    """Every number a day of the hive leaves: stocks, lines, banks, lumen, stats, each device's outputs and sessions, each
    woman's body record (sm["med"]) - keyed by category."""
    out = {}
    eco = hive["eco"]
    for k, v in eco["stock"].items():
        out["stock." + k] = v
    for k, v in eco["line"].items():
        if isinstance(v, list):
            for i, x in enumerate(v):
                out["line.%s.%d" % (k, i)] = x
        else:
            out["line." + k] = v
    for i, b in enumerate(eco["power"]["bank"]):
        out["bank.%d" % i] = b
    out["lumen.cells"] = ECO.lumen_total(hive)
    for did, dev in hive["devices"].items():
        st = dev.get("st") or {}
        out["out." + did] = float(dev.get("out", 0) or 0) + float(st.get("gem", 0) or 0) + float(st.get("grow", 0) or 0)
        if dev.get("prog"):
            out["out.%s.made" % did] = float(sum(dev["prog"])) + float(dev.get("made", 0) or 0)
        for s in dev.get("sess") or ():
            if isinstance(s, dict):
                out["sess.%s.%s" % (did, s.get("nid"))] = float(s.get("p", 0) or 0)
    for nid in ids:
        sm = H.s.npcs.index.get(nid) or {}
        for k, v in (sm.get("med") or {}).items():
            if isinstance(v, (int, float)) and not isinstance(v, bool) and k not in SKIP_MED:
                out["med.%s.%s" % (nid, k)] = float(v)
    return out


ABS = {"bank": 0.01, "line": 0.01, "med": 0.01, "lumen": 0.05}


def worst(X, Y, cats=None, rel=0.01, abs_=None):
    """The worst disagreement between two snapshots per category: (category, key, x, y, score) where score <= 1 means
    within `rel` of the larger, or within the category's absolute floor (abs_ or ABS)."""
    floors = dict(ABS, **(abs_ or {}))
    by = {}
    for k, a in X.items():
        c = k.split(".")[0]
        if cats and c not in cats:
            continue
        b = float(Y.get(k, 0.0))
        d = abs(a - b)
        score = d / max(rel * max(abs(a), abs(b)), floors.get(c, 1e-9))
        if c not in by or score > by[c][4]:
            by[c] = (c, k, a, b, score)
    return sorted(by.values(), key=lambda e: -e[4])


def fmt(ws, n=3):
    return "; ".join("%s %.4g vs %.4g" % (k, a, b) for c, k, a, b, s in ws[:n])


# ====================================================================== B1 the tiers
@guarded
def sec_b1():
    print("-- B1 the tiers, their cadences, the slices")
    H, hive, ids = small_hive(n=0)
    x0, z0, x1, z1 = EXTENT
    P = H.s.player

    def at(x, z):
        P.pos = [x + 0.0, 61.0, z + 0.0]
        return BG.tier(H, hive)
    cases = [((30, 30), "near"), ((x1 + 59.5, 30), "near"), ((x1 + 60.5, 30), "far"), ((x0 - 999.5, 30), "far"),
             ((x0 - 1000.5, 30), "remote"), ((x1 + 40, z1 + 40), "near"), ((x1 + 45, z1 + 45), "far"),
             ((30, z0 - 2000), "remote"), ((x1 + 700, z1 + 700), "far"), ((x1 + 708, z1 + 708), "remote")]
    got = [(p, want, at(*p)) for p, want in cases]
    check(all(w == g for _, w, g in got), "B1: near within the bounds + 60 blocks, far within 1,000, remote beyond, by "
          "the horizontal distance to the bounds (%s)" % ", ".join("%s:%s" % (p, g) for p, w, g in got))
    P.pos = [hive["x"] + 0.5, hive["y"] - 30.0, hive["z"] + 0.5]
    deep = BG.tier(H, hive)
    nb = dict(hive)
    nb.pop("bounds")
    nb["half"] = 40
    P.pos = [nb["x"] + 101.0, 61.0, nb["z"]]
    t_half = BG.tier(H, nb)
    nb.pop("half")
    t_half0 = BG.tier(H, nb)
    P.pos = [float("nan"), 61.0, 0.0]
    t_nan = BG.tier(H, hive)
    saved = H.s.player
    H.s.player = None
    t_none = BG.tier(H, hive)
    H.s.player = saved
    check(deep == "near" and t_half == "far" and t_half0 == "near" and t_nan == "far" and t_none == "far",
          "B1: the decks below count (%s); a record without bounds: its half (%s 61 past it) or 64 round its centre "
          "(%s); no player to measure from: far (%s, %s)" % (deep, t_half, t_half0, t_nan, t_none))
    # the cadences, the Cantor's decisions at them (beat2's CANTOR_EVERY), due(), the switches
    spacing = {}
    for t in BG.TIERS:
        every = BG.every(t)
        ct, k = -1e18, []
        for i in range(int(round(2400 / every))):
            now = (i + 1) * every
            if now - ct >= beat2.CANTOR_EVERY:
                ct = now
                k.append(now)
        spacing[t] = (k[-1] - k[0]) / (len(k) - 1)
    check(BG.EVERY == {"near": 1.0, "far": 20.0, "remote": 120.0}
          and all(abs(spacing[t] - BG.CANTOR_AT[t]) < 1e-9 for t in BG.TIERS),
          "B1: a beat every 1 / 20 / 120 clock s near / far / remote, and beat2's Cantor then decides every %s clock s "
          "(ECONOMY 9.1: 30 / 40 / 120)" % " / ".join("%g" % spacing[t] for t in BG.TIERS))
    sw = []
    for x, want in ((30, "near"), (x1 + 500, "far"), (x1 + 5000, "remote")):
        P.pos = [x, 61.0, 30.0]
        sw.append((BG.tier(H, hive), BG.ambient_on(H, hive), BG.social_mode(H, hive), BG.due(H, hive, 100.0, 99.0),
                   BG.due(H, hive, 100.0, 81.0), BG.due(H, hive, 100.0, -21.0), BG.due(H, hive, 100.0, None)))
    check(sw == [("near", True, "full", True, True, True, True), ("far", False, "bg", False, False, True, True),
                 ("remote", False, "off", False, False, True, True)],
          "B1: the ambient record near only, social life full / background / off (rumours and plans frozen); due() "
          "by the tier's cadence (%s)" % sw)
    # the slices: ceil(N x dtc / 20) devices a beat in a stable round-robin, all of them at dtc >= 20
    P.pos = [4000.5, 61.0, 4000.5]
    devs = hive["devices"]
    n = len(devs)
    t = H.now()
    for dev in devs.values():
        dev["wt"] = t
    last = {did: t for did in devs}
    gaps, sizes = [], []
    for i in range(60):
        t += 1.0
        H.s.clock.t = t
        sizes.append(BG.cursor(H, hive, 1.0, t))
        for did, dev in devs.items():
            if dev["wt"] != last[did]:
                gaps.append(dev["wt"] - last[did])
                last[did] = dev["wt"]
    starved = max(t - v for v in last.values())
    want = int(math.ceil(n / BG.CURSOR_FULL))
    t += 20.0
    H.s.clock.t = t
    far_n = BG.cursor(H, hive, 20.0, t)
    t += 120.0
    H.s.clock.t = t
    remote_n = BG.cursor(H, hive, 120.0, t)
    all_now = all(abs(dev["wt"] - t) < 1e-6 for dev in devs.values())
    check(set(sizes) == {want} and max(gaps) <= BG.CURSOR_FULL + 1e-6 and starved <= BG.CURSOR_FULL
          and far_n == n and remote_n == n and all_now,
          "B1: a near beat works ceil(%d / 20) = %d devices (%s), each again within %.0f clock s (longest wait %.0f s); a "
          "far beat (%d) and a remote one (%d) work all %d" % (n, want, sorted(set(sizes)), BG.CURSOR_FULL, max(gaps),
                                                              far_n, remote_n, n))
    # growth: a device built meanwhile is worked within a round, its clock from its making; a v1 hive keeps its way
    t += 1.0
    H.s.clock.t = t
    new = HS.device(H, hive, "berth", deck=1, i=990)
    new["t"] = round(t - 0.5, 1)
    seen = None
    for i in range(25):
        t += 1.0
        H.s.clock.t = t
        BG.cursor(H, hive, 1.0, t)
        if seen is None and new.get("wt", 0) >= t - 1e-6:
            seen = (i + 1, new["wt"])
    v1 = HS.v1_hive(H, hid="v1")
    HS.device(H, v1, "berth", deck=1, i=991)
    HS.device(H, v1, "cradle", deck=1, i=992)
    worked_v1 = BG.cursor(H, v1, 1.0, t)
    junk = BG.cursor(H, hive, float("nan"), t) + BG.cursor(H, hive, -5.0, t) + BG.cursor(H, None, 1.0, t)
    check(seen is not None and seen[0] <= 21 and worked_v1 == 2 and junk == 0,
          "B1: a device grown meanwhile is in the cursor's round within %s beats; a v1 hive's devices all worked every "
          "beat (%d); a junk dtc or record works nothing (%d)" % (seen and seen[0], worked_v1, junk))


# ====================================================================== B2 the cursor = every device every beat
def run_day(H0, dt, secs=DAY, stub=False, beat=None, ids=()):
    H = HS.clone(H0)
    hive = H.hives["h1"]
    t0 = time.perf_counter()
    with Frozen():
        if stub:
            with Stub():
                HS.run(H, hive, secs, dt=dt, beat=beat)
        else:
            HS.run(H, hive, secs, dt=dt, beat=beat)
    BG.flush(H, hive, H.now())
    return H, hive, snap(H, hive, ids), time.perf_counter() - t0


@guarded
def sec_b2():
    print("-- B2 the cursor: a game day of slices = every device worked every beat")
    kinds = ("bx_press", "frame", "cocoon", "organ", "memory", "echo", "cradle", "berth")
    H0, hive0, ids = small_hive(n=26, kinds=kinds)
    n = len(hive0["devices"])
    Ha, hva, A, ta = run_day(H0, 1.0, ids=ids)
    Hb, hvb, B, tb = run_day(H0, 1.0, stub=True, ids=ids)
    ws = worst(A, B, rel=0.01)
    made = A["stock.plates"] - hive0["eco"]["stock"]["plates"]
    check(all(w[4] <= 1.0 for w in ws) and made > 10,
          "B2: a game day of 1 s beats, %d of %d devices a beat, = every device every beat within 1 %% - %d values "
          "(stocks, outputs, sessions, banks, lines, bodies); worst: %s (%.1f plates made; %.2f s vs %.2f s)"
          % (int(math.ceil(n / BG.CURSOR_FULL)), n, len(A), fmt(ws), made, ta, tb))
    # where the stub is off: the loom's and the Dynamo's strain, rounded to 1e-4 at each 1 s call, lose the drift's
    # fraction; the slices keep the closed form ((0.05 - 0.2 / 24) a game hour on the loom)
    H1, hive1, ids1 = small_hive(n=30, seed=5)
    loom = sorted(H1.devices.devices_of(hive1, "loom"), key=lambda d: d["id"])[0]
    nid = loom["occ"][0]
    hrs = 600.0 / GH
    exact = (0.05 - 0.2 / 24.0) * hrs
    got = []
    for stub in (False, True):
        H = HS.clone(H1)
        with Frozen():
            if stub:
                with Stub():
                    HS.run(H, H.hives["h1"], 600.0, dt=1.0)
            else:
                HS.run(H, H.hives["h1"], 600.0, dt=1.0)
        BG.flush(H, H.hives["h1"], H.now())
        got.append(H.s.npcs.index[nid]["med"]["strain"])
    check(abs(got[0] - exact) <= 0.01 * exact and abs(got[1] - exact) > 0.02 * exact,
          "B2: on the loom the slices keep the closed form (strain %.4f, exact %.4f after %.0f gh); the stub's 1 s calls "
          "lose the drift's fraction to the loom's rounding (%.4f) - why B2 compares the kinds the stub gets right"
          % (got[0], exact, hrs, got[1]))


# ====================================================================== EQ near, far and remote
EQ_EXTRA = (("cradle", 1), ("cradle", 1), ("berth", 1), ("berth", 1), ("bx_press", 2))
EQ_KINDS = ("bx_press", "frame", "loom", "cocoon", "organ", "memory", "echo", "dynamo", "cradle", "berth")
FAR_ABS = {"bank": 0.01, "line": 0.01, "lumen": 0.1, "med": 0.005}
REMOTE_ABS = {"bank": 0.05, "line": 0.05, "lumen": 1.0, "med": 0.03}


def eq_script(H, hive):
    """Five moves the same in every run: (seconds after the start, nid, the device): a frame's woman to a spare cradle,
    a loom's to the other, a berth's down to a press on deck 2, a cocoon's to a spare berth, a press's up to the other."""
    devs = hive["devices"]
    spare = sorted(d for d in devs if ":8" in d)

    def first(kind):
        return sorted((d for d in H.devices.devices_of(hive, kind) if any(d["occ"])), key=lambda d: d["id"])[0]
    cradles = [d for d in spare if ":cradle:" in d]
    berths = [d for d in spare if ":berth:" in d]
    press = [d for d in spare if ":bx_press:" in d][0]
    held_press = [d for d in sorted(H.devices.devices_of(hive, "bx_press"), key=lambda d: d["id"]) if d["occ"][0]][0]
    return [(150.0, [o for o in first("frame")["occ"] if o][0], cradles[0]),
            (400.0, [o for o in first("loom")["occ"] if o][0], cradles[1]),
            (600.0, [o for o in first("berth")["occ"] if o][0], press),
            (800.0, [o for o in first("cocoon")["occ"] if o][0], berths[0]),
            (950.0, held_press["occ"][0], berths[1])]


def run_eq(H0, dt, script, ids):
    H = HS.clone(H0)
    hive = H.hives["h1"]
    t0 = H.now()
    todo = sorted(script)
    log = {"plan": {}, "done": {}, "staff": {}}

    def beat(H_, hv, dtc, now):
        while todo and t0 + todo[0][0] <= now + 1e-9:
            t_off, nid, to = todo.pop(0)
            m = BG.move(H_, hv, nid, to, why="script", prio=1, now=t0 + t_off)
            log["plan"][nid] = m
        beat2.run(H_, hv, dtc, now)
        for dev in hv["devices"].values():
            k = dev["kind"]
            log["staff"][k] = log["staff"].get(k, 0.0) + dtc * sum(1 for o in dev.get("occ") or () if o)
        for t_off, nid, to in script:
            if nid not in log["done"] and where(H_, nid) == to:
                log["done"][nid] = now
    with Frozen():
        HS.run(H, hive, DAY, dt=dt, beat=beat)
    BG.flush(H, hive, H.now())
    return H, hive, snap(H, hive, ids), log


@guarded
def sec_eq():
    print("-- EQ the same rules near, far and remote over a game day")
    H0, hive0, ids = small_hive(n=30, kinds=EQ_KINDS, extra=EQ_EXTRA)
    script = eq_script(H0, hive0)
    start = snap(H0, hive0, ids)
    t0 = time.perf_counter()
    runs = {t: run_eq(H0, BG.EVERY[t], script, ids) for t in BG.TIERS}
    took = time.perf_counter() - t0
    near, far, remote = (runs[t][2] for t in BG.TIERS)
    wf = worst(near, far, rel=0.01, abs_=FAR_ABS)
    wr = worst(near, remote, rel=0.01, abs_=REMOTE_ABS)
    check(all(w[4] <= 1.0 for w in wf),
          "EQ: near (1 s beats, sliced) = far (20 s) over a game day with five moves: every stock, output and session "
          "within 1 %%, the banks and lines within 0.01, the cells within 0.1, the bodies within 0.005 - %d values; "
          "worst: %s" % (len(near), fmt(wf)))
    check(all(w[4] <= 1.0 for w in wr),
          "EQ: near = remote (120 s): every stock, output and session within 1 %%; the power ledger within 0.05 (banks, "
          "lines) and 1 cell, the bodies within 0.03 - the ledger reads the occupancy and the Dynamo's turn of the beat "
          "before, and the beat's drift (beat2's step 9) follows a woman's place by the beat: 120 s; worst: %s"
          % fmt(wr))
    places = [held_in(*runs[t][:2]) for t in BG.TIERS]
    staff = [runs[t][3]["staff"] for t in BG.TIERS]
    sd = max(abs(staff[i][k] - staff[0][k]) / max(staff[0][k], 1.0) for i in (1, 2) for k in staff[0])
    check(places[0] == places[1] == places[2] and sd <= 0.10,
          "EQ: the same women in the same places at the end; the staffing of every kind within 10 %% (B-EQ) - worst "
          "%.2f %%" % (100 * sd))
    late = []
    for t in BG.TIERS:
        lg = runs[t][3]
        for t_off, nid, to in script:
            m = lg["plan"].get(nid)
            done = lg["done"].get(nid)
            late.append((t, nid, None if not isinstance(m, dict) or done is None else done - m["eta"]))
    ok = all(d is not None and -1e-6 <= d <= BG.EVERY[t] + 1e-6 for t, nid, d in late)
    etas = [round(runs["near"][3]["plan"][nid]["eta"] - runs["near"][3]["plan"][nid]["t"], 1) for _, nid, _ in script]
    check(ok, "EQ: every move done at the first beat at or after its ETA at each tier (legs %s clock s; late by at "
              "most %s)" % (etas, {t: round(max(d for tt, _, d in late if tt == t), 1) for t in BG.TIERS}))
    lived = [k for k in ("stock.plates", "out.made") if k in remote]
    grew = remote["stock.plates"] - start["stock.plates"]
    moved = sum(1 for k in remote if k.startswith("med.") and abs(remote[k] - start.get(k, 0.0)) > 0.01)
    check(grew > 10 and moved >= 20 and len(runs["remote"][3]["done"]) == len(script),
          "EQ: the remote hive lived its day - %.1f plates made, %d body values moved, %d of %d moves done (not "
          "frozen); the three runs took %.2f s" % (grew, moved, len(runs["remote"][3]["done"]), len(script), took))


# ====================================================================== main
def main():
    t0 = time.time()
    from sentient.core import errors
    nerr = len(errors._seen)
    register()
    try:
        for sec in SECTIONS:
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


SECTIONS = (sec_b1, sec_b2, sec_eq)

if __name__ == "__main__":
    main()
