"""The controls fuzz (plan WP-21; CONTROLS 7.2 and 3.11; integration F-1, F-2, F-4, F-8; audit F1(5), F3, F4, F6, D3,
D4): the player never starts or intensifies harm - through any verb, any argument, any state, any occupant, any window.

Every message goes through the real door (devices.Devices.on_message -> the panel engine: the guard's order of refusal,
the monitor, the alarm door), on stand-in hives with real people (life/npc.py) stepped directly (audit 3.3's budget: no
world).  The kinds: every live kind (kindspec.live_kinds(): the 14 v1 kinds through the legacy adapter until their v2
tables land - WP-21b - and then through those) and the panel suite's stand-in v2 tables (tests/test_hollow_panel.py:
the Haem Orrery with its release sequence, a laboratory with every widget, lock, hold, item and dial - up-dials
included -, a goal walk with movers, a ten-place ward), so every rule is exercised on a table that has the feature.

  S0 the static rules: F-4 (every live row's body.conscious_floor is 0 and the validator refuses another), every live
     kind's table compiles (or the legacy adapter's), F-8 (every up-dial at its cap raises no exposure component: set
     through the real act, judged by the monitor and by this fuzz's own reading of every occupant);
  S1 the walks: per kind FUZZ_N walks (default 60; a rotating seed per kind per run, printed: FUZZ_SEED overrides) of
     30 steps from a fresh hive - each step the device's work for up to 300 clock s with its occupants (in the world
     and out of it), a hive lever (restart, retune, unjam by the hive), a player's verb from the current offers of a
     random tab and place with an argument drawn from the limit, the current value, one step either way, a random
     value in range and junk, a cosmetic or preset message, or a junk message (undeclared, unoffered, ill-argued, out
     of phase).  The oracles at every player's act:
       I-MS   every occupant of the hive (not only the device acted on): no exposure component higher (her held_s up
              to her projected exit, F4; held_after, F3), no session end later, no place filled, no procedure started,
              no switch turned on, no dial turned against its way, no body worse - and panel.MONOTONE stays empty;
       I-RX   a woman released is out, her body no worse than before the release (her blood given back, D4);
       I-GUARD junk never reaches a kind's effect (a spy on every do_<verb>, act and free) and changes no record;
       I-QUIET a cosmetic or preset message changes nothing but the device's cfg;
       I-TRAP a trap stop is offered only on an empty carrier;
       I-OUT  after every step, for every occupied place, a way out: free or the override offered at once, else a
              search over the offered release verbs (waits of up to 30 real s simulated, the kind's runs) on a twin of
              the hive reaches her freedom;
  S2 I-PREFIX: every prefix of every release sequence leaves her no worse than before its first step;
  S3 I-TRAP for the v1 Lumen Dynamo (audit F6): its jam is not a trap - the release stays open on a jammed drum:
     jammed with three walkers in it, every walker is offered her free and is let out (her crown off with her,
     quietly), her body no worse in any field (devices.body_worse);
  S4 I-CARE, widened (audit F1(5), D3): every verb of every class of every live kind, in a stand-in v2 hive full of
     captives (held and penned), against its twin (WP-05's hivetwin) over the effect's full window - and again with
     a FAILED deck: no captive anywhere worse, never more held hours or women.  The thirst and hunger of the held in
     the world are read by their true peak from the feeding level (devices.FED_MAX) up and by how much they climbed
     (needs_into): the moment a meal falls is not harm, needing more is - proved by a wheel freed under its walker.
     The hive's own answer (the Cantor deciding) is judged as audit F1(2) puts it (answer_worse): its hours, its women
     held and its harms summed never above the twin's, a turn given to another woman allowed, but to nobody already
     worse off than anyone in the twin hive - proved by three answers of the hive's own hand (answer_proof);
  S5 U-EXP (the exposure's honesty): a kind's tick for a game hour against what its exposure projected at the start,
     each component within 10 % (or 0.01): every live kind that declares components (the 14 none until WP-21b's
     tables), and two stand-ins proving the oracle - an honest drawer passes, a lying one is caught.

    python tests/test_hollow_controls_fuzz.py            (default: < 90 s)
    python tests/test_hollow_controls_fuzz.py --full     (the nightly matrix: FUZZ_N x 5, every verb at every place
                                                          and state in the twin, the full windows, every deck FAILED)
    FUZZ_N=<n>  FUZZ_SEED=<seed>  --kinds a,b (or --kind a; not yet live ones too)  --skip S4,S5

Python: PYTHONDONTWRITEBYTECODE=1 python3 -B (never -I); nothing is written into the repository.
"""
import collections
import copy
import datetime
import itertools
import json
import math
import os
import random
import sys
import time
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

FAILS = []
PENDING = []                  # findings that belong to a later package (named), printed and reported, not failed
T0 = time.time()
FULL = "--full" in sys.argv


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def _arg(name, default=None):
    for i, a in enumerate(sys.argv):
        if a == name and i + 1 < len(sys.argv):
            return sys.argv[i + 1]
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return default


FUZZ_N = int(os.environ.get("FUZZ_N") or (300 if FULL else 60))
STEPS = 30
SKIP = set((_arg("--skip") or "").split(",")) - {""}
ONLY = [k for k in (_arg("--kinds") or _arg("--kind") or "").split(",") if k]

import hollowstand as HS                                    # noqa: E402
import hivetwin as HT                                       # noqa: E402
from sentient.core import errors                            # noqa: E402
from sentient.hollow import devices as DV                   # noqa: E402
from sentient.hollow import panel as P                      # noqa: E402
from sentient.hollow import panel_math as PM                # noqa: E402
from sentient.hollow import kindspec as KS                  # noqa: E402
from sentient.hollow import economy as ECO                  # noqa: E402
from sentient.items.inventory import Inventory              # noqa: E402

GH = PM.GAME_HOUR
EPS = 1e-6
STANDINS = ("tk_orrery", "tk_lab", "tk_walk", "tk_ward")       # the panel suite's v2 tables (tests/test_hollow_panel.py)
F8_PROOF = ("tk_lab", "tk_ward")                               # ... and those of them with an up-dial: F-8's own proof
# the panel suite's verbs written to be refused by the monitor (its proof of audit F3: the walk's quiet sabotage of the
# movers raises her held_after) - here they must be refused and undone every time, and counted, never a failure
MONITOR_FIXTURES = {("tk_walk", "tangle")}


def run_seed(kind):
    """The walk seed of a kind for this run: FUZZ_SEED (fixed: a failure reproduced), else hash(kind, today) - rotating
    per kind per run date (plan 5.6), printed."""
    fixed = os.environ.get("FUZZ_SEED")
    if fixed:
        return (int(fixed) * 1000003 + zlib.crc32(kind.encode())) & 0x7fffffff
    day = datetime.date.today().isoformat()
    return zlib.crc32(("%s|%s" % (kind, day)).encode()) & 0x7fffffff


def stand_ins():
    """The panel suite's stand-in kinds, registered into devices.KINDS for this process (test-only keys)."""
    global STANDINS
    real = DV.KINDS.get("orrery")
    import test_hollow_panel as TP                          # (its module registers them: make_kinds at import)
    if KS.live("orrery") and real is not None:              # (the real Haem Orrery is what a live hive runs: walk that one)
        DV.KINDS["orrery"] = real
        STANDINS = tuple(k for k in STANDINS if k != "orrery")
    return TP


class Conn:
    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return "<conn %s>" % self.name


# ====================================================================== the stand-in world of a walk
def tire(n, rng):
    """Her body from healthy to tired - never past the vital floor's soft marks (wave 0's floor tests cover those)."""
    b = n.body
    b.energy = rng.uniform(0.35, 1.0)
    b.thirst = rng.uniform(0.0, 0.4)
    b.hunger = rng.uniform(0.0, 0.4)
    b.blood = b.blood_max * (1.0 - rng.uniform(0.0, 0.15))
    med = n.d.setdefault("med", {})
    med.update(strain=round(rng.uniform(0.0, 0.3), 3), hoarse=round(rng.uniform(0.0, 0.3), 3),
               plasma=round(rng.uniform(0.0, 0.2), 3), hush=round(rng.uniform(0.0, 0.2), 3))


def stand_fix(H):
    """What the stand-in's people manager lacks and the castes' minds read on an alarm (a release's alarm asks
    where she is): nobody is anywhere in a stand-in (no world)."""
    if not hasattr(H.s.npcs, "entity_pos"):
        H.s.npcs.entity_pos = lambda nid: None
    return H


def hold_with_clock(H, hive, dev, n, slot, in_world=True):
    """Held as the framework holds her - her session's clock started (F-1: devices.end_now) and mirrored - and the
    device pushed as a put pushes it (Devices._put: touch now; put_record: dirty until the next push, before any act
    can follow): every panel open on it is offered afresh with her in it, never the offers made while it was empty
    (the walk's stale I-TRAP of FUZZ_SEED=12345, verdict finding 5)."""
    if in_world:
        ah = HS.hold_in(H, hive, dev, n, slot)
        e = DV.end_now(H, hive, dev, slot, n.d.get("med"), H.now())
        if e is not None:
            ah["end_t"] = e
            H.s.npcs.index[n.id]["taken"]["end_t"] = e
        out = ah
    else:
        out = HS.hold_out(H, hive, dev, n, slot)
    H.devices.touch(dev, now=True)
    return out


class Walker:
    """One walk's world: a stand-in v2 hive, the device of the kind under test (every place filled: the first in the
    world, the others out of it), a witness device of another kind with a woman in it (I-MS reaches every occupant of
    the hive), the player beside the device with a pack."""

    def __init__(self, kind, seed, witness=True):
        self.kind = kind
        self.rng = random.Random(seed)
        H = self.H = HS.stand_h()
        stand_fix(H)
        H.s.player.inv = Inventory(24)
        H.s.player.gamemode = "survival"
        H.s.player.id = "p"
        self.hive = HS.v2_hive(H, kinds=())
        k = DV.KINDS[kind]
        deck = 1
        try:
            dk = (KS.SPECS.get(kind) or {}).get("deck") or (1,)
            deck = int(dk[0]) if dk and int(dk[0]) in (1, 2, 3) else 1
        except Exception:
            deck = 1
        self.dev = HS.device(H, self.hive, kind, deck=deck, i=901)
        self.women = []
        if getattr(k, "holds", True):
            for slot in range(int(self.dev.get("slots", 0) or 0)):
                w = HS.woman(H, "%s_w%d" % (kind[:6], slot), seed=self.rng.randrange(1 << 30),
                             age=self.rng.uniform(19.0, 50.0))
                tire(w, self.rng)
                hold_with_clock(H, self.hive, self.dev, w, slot, in_world=(slot == 0))
                self.women.append(w.id)
        self.wit = None
        if witness:
            wk = "cradle" if kind != "cradle" else "organ"
            self.wit = HS.device(H, self.hive, wk, deck=1, i=902)
            w = HS.woman(H, "wit_%s" % kind[:6], seed=self.rng.randrange(1 << 30), age=30.0)
            tire(w, self.rng)
            hold_with_clock(H, self.hive, self.wit, w, 0, in_world=False)
        self.fills = 0
        self.near()
        ECO.settle(H, self.hive, 1.0, H.now())

    def near(self, dev=None):
        dev = dev or self.dev
        a = dev["a"]
        self.H.s.player.pos = [a[0] + 0.5, a[1] + 1.0, a[2] + 1.5]

    def advance(self, secs, real=None):
        """The clock on by secs clock seconds (and the tick counter by `real` seconds, default the same): the hive's
        devices at work (Devices.work: every kind's work, the out-of-world occupants' bg) and the held in the world
        updated in steps of at most 30 clock s; the panel's live tick."""
        H = self.H
        left = float(secs)
        real = float(secs if real is None else real)
        n = max(1, int(math.ceil(left / 30.0)))
        for i in range(n):
            dt = left / n
            H.s.clock.t += dt
            H.s.tick_n += int(round(real / n / 0.05))
            H.devices.work(self.hive, dt, H.now())
            for nid in list(H.s.npcs.active):
                w = H.s.npcs.active.get(nid)
                if w is not None and (w.d.get("ahold") or {}).get("hive") == self.hive["id"]:
                    H.devices.update_held(w, dt, dt / 50.0, H.now())
                    if w.d.get("ahold") and (getattr(w, "ahold_rt", None) or {}).get("dt"):
                        # (her turn is the other tick - Devices.update_held, by her name's hash: she has it now)
                        H.s.tick_n += 1
                        H.devices.update_held(w, 0.0, 0.0, H.now())
                        H.s.tick_n -= 1
        P.tick_live(H.devices, force=True)


# ====================================================================== what the oracles read
def body_need(b):
    if b is None:
        return None
    need = DV.vital_needs(b)
    parts = {k: (float(p.get("hp", 1.0) or 0.0), float(p.get("bleed", 0.0) or 0.0), bool(p.get("frac")))
             for k, p in (getattr(b, "parts", None) or {}).items() if isinstance(p, dict)}
    return need, parts, bool(b.alive)


def body_worse(a, b):
    """Is body b worse than a (any vital's need higher, a part hurt or bleeding more, dead)?  I-MS's reading of every
    place across a verb; a release (I-RX) is judged on every field by devices.body_worse."""
    if a is None or b is None:
        return []
    out = []
    na, pa, alive_a = a
    nb, pb, alive_b = b
    for k in na:
        if nb.get(k, 0.0) > na[k] + 1e-6:
            out.append("%s worse" % k)
    for k, (hp, bl, fr) in pa.items():
        h2, b2, f2 = pb.get(k, (hp, bl, fr))
        if h2 < hp - 1e-6 or b2 > bl + 1e-6 or (f2 and not fr):
            out.append("%s hurt" % k)
    if alive_a and not alive_b:
        out.append("dead")
    return out


def measure(W):
    """Every device of the walk's hive: who is where, each occupant's exposure (panel.exposure: the kind's components,
    held_s, held_after), session end and body, the procedure flags, the switch, the dials."""
    H, hive = W.H, W.hive
    out = {}
    for did, dev in (hive.get("devices") or {}).items():
        k, C = P.kind_of(dev, H, hive)
        c = P.Ctx(H, hive, dev, k, C, None, H.devices)
        flags = {}
        for src, fn, per in C.procedure:
            for i in ([j for j, o in enumerate(dev.get("occ") or ()) if o] if per else [None]):
                try:
                    flags[(src, i)] = bool(fn(c.at(i) if per else c))
                except Exception:
                    flags[(src, i)] = False
        places = {}
        for i, nid in enumerate(dev.get("occ") or ()):
            if not nid:
                continue
            n = H.s.npcs.active.get(nid)
            sm = H.s.npcs.index.get(nid) or {}
            places[i] = {"nid": nid, "exp": P.exposure(H, hive, dev, i, k), "end": P.end_of(n, sm),
                         "body": body_need(n.body) if n is not None else None}
        dials = {}
        for d in C.dials.values():
            for i in (range(len(dev.get("occ") or ())) if d.on == "slot" else [None]):
                dials[(d.p, i)] = (P.dial_value(dev, d, i), d.dir)
        out[did] = {"occ": list(dev.get("occ") or ()), "on": dev.get("on", True) is not False, "places": places,
                    "flags": flags, "dials": dials}
    return out


def i_ms(m0, m1, freed=(), bodies=True):
    """I-MS over every device of the hive (CONTROLS 3.4 with audit F3, F4): what rose (bodies=False: exposure, ends,
    places, procedures, switches and dials only - for two readings with time between them)."""
    out = []
    for did, a in m0.items():
        b = m1.get(did)
        if b is None:
            continue
        for i, nid in enumerate(b["occ"]):
            if nid and (i >= len(a["occ"]) or a["occ"][i] != nid):
                out.append("%s: someone put in at %d" % (did, i))
        if not a["on"] and b["on"]:
            out.append("%s: switched on" % did)
        for key, v in b["flags"].items():
            if v and not a["flags"].get(key, False):
                out.append("%s: started %s" % (did, key[0]))
        for key, (v, way) in b["dials"].items():
            was = a["dials"].get(key, (v, way))[0]
            if (way < 0 and v > was + 1e-9) or (way > 0 and v < was - 1e-9):
                out.append("%s: dial %s turned against its way" % (did, key[0]))
        for i, pa in a["places"].items():
            pb = b["places"].get(i)
            if pb is None or pb["nid"] != pa["nid"]:
                continue
            e0, e1 = pa["end"], pb["end"]
            if (e0 is not None and e1 is None) or (e1 is not None and (e0 is None or e1 > e0 + 1e-6)):
                out.append("%s %s: session end later" % (did, pa["nid"]))
            for comp in set(pa["exp"]) | set(pb["exp"]):
                x0, x1 = pa["exp"].get(comp, 0.0), pb["exp"].get(comp, 0.0)
                if not math.isfinite(x1) or x1 > x0 + EPS * max(1.0, x0):
                    out.append("%s %s: %s rose %.4g -> %.4g" % (did, pa["nid"], comp, x0, x1))
            if bodies:
                out.extend("%s %s: %s" % (did, pa["nid"], w) for w in body_worse(pa["body"], pb["body"]))
    return out


def records(W):
    """The hive's records and its occupants' holds and med, as one comparable text (I-QUIET, I-GUARD): a device's
    cosmetic settings and its tile version left out (what a cosmetic may change)."""
    H, hive = W.H, W.hive
    h = copy.deepcopy(hive)
    for dev in (h.get("devices") or {}).values():
        for key in ("cfg", "v", "shown", "looks"):      # (looks: the tile's cache of her appearance, written at a push)
            dev.pop(key, None)
    people = {}
    for dev in (hive.get("devices") or {}).values():
        for nid in dev.get("occ") or ():
            if nid:
                n = H.s.npcs.active.get(nid)
                sm = H.s.npcs.index.get(nid) or {}
                people[nid] = [(n.d.get("ahold"), n.d.get("med")) if n is not None else (sm.get("taken"), sm.get("med"))]
    return json.dumps([h, people], sort_keys=True, default=repr)


# ====================================================================== the spies (I-GUARD)
class Spies:
    """Counts every call of a kind's effects: its do_<verb> methods, its v1 act, and the framework's free."""

    def __init__(self, W):
        self.n = collections.Counter()
        self.W = W
        k = DV.KINDS[W.kind]
        self.k = k
        self.names = [nm for nm in dir(type(k)) if nm.startswith("do_") or nm in ("act", "emergency", "scale_session")]
        for nm in self.names:
            f = getattr(k, nm)
            k.__dict__[nm] = self._wrap(nm, f)
        D = W.H.devices
        real = D.free_slot_by

        def free(*a, **kw):
            self.n["free_slot_by"] += 1
            return real(*a, **kw)
        D.free_slot_by = free

    def _wrap(self, nm, f):
        def g(*a, **kw):
            self.n[nm] += 1
            return f(*a, **kw)
        return g

    def total(self):
        return sum(self.n.values())

    def off(self):
        for nm in self.names:
            self.k.__dict__.pop(nm, None)


# ====================================================================== acting through the real door
def go(W, conn, **m):
    """A panel message through Devices.on_message; the hdev_result it answered (or None)."""
    H = W.H
    n0 = len(H.s.sent)
    H.devices.on_message(conn, m)
    res = [x for c, x in H.s.sent[n0:] if c is conn and isinstance(x, dict) and x.get("t") == "hdev_result"]
    return res[-1] if res else None


def offers(W, conn):
    off = W.H.devices.offers.get(id(conn))
    return dict(off.entries) if isinstance(off, P.Offer) else {}


def view(W, conn, dev, place, tab):
    """Open (or refocus) the panel on a place and a tab: the offers of that view."""
    H = W.H
    off = H.devices.offers.get(id(conn))
    if not isinstance(off, P.Offer) or off.anchor != tuple(dev["a"]):
        H.devices.on_message(conn, {"t": "hdev_open", "pos": list(dev["a"]), "focus": place, "tab": tab})
    else:
        H.devices.on_message(conn, {"t": "hdev_focus", "pos": list(dev["a"]), "slot": place, "tab": tab})
    return offers(W, conn)


def tabs_of(W, dev):
    k, C = P.kind_of(dev, W.H, W.hive)
    return list(P.struct(C, dev.get("slots", 0), dev.get("var")).tabs)


def arg_for(rng, ao, junk=False):
    """An argument for an offer: the limit, the current value, a step either way, a random value in range - or junk."""
    if junk:
        return rng.choice(JUNK_ARGS)
    k, d = ao.kind, ao.data
    if k == "none":
        return None
    if k == "dials":
        p = rng.choice(sorted(d))
        lim, cur, step, dec, dr = d[p]
        lo, hi = min(lim, cur), max(lim, cur)
        v = rng.choice((lim, cur, cur - step * dr * -1, cur + step, cur - step, rng.uniform(lo, hi),
                        lim - step * (1 if dr < 0 else -1)))
        return [p, round(v, 4)]
    if k == "num":
        lo, hi, step, dec = d
        return round(rng.choice((lo, hi, rng.uniform(lo, hi))), dec or 2)
    if k == "set":
        return rng.choice(sorted(d, key=str)) if d else None
    if k == "glyphs":
        n, kk = d
        return [rng.randrange(kk) for _ in range(n)]
    if k == "order":
        x = list(range(d))
        rng.shuffle(x)
        return x
    if k == "grid":
        r, c = d
        return [[rng.random() < 0.5 for _ in range(c)] for _ in range(r)]
    if k == "align":
        return [round(rng.random(), 2) for _ in range(d)]
    if k == "pair":
        a, b = d
        return [rng.choice(sorted(a, key=str)) if a else None, rng.choice(sorted(b, key=str)) if b else None]
    return None


def act(W, conn, dev, verb, place, ao, arg, rid, at=None):
    """One act as the browser sends it: a tap, or down - the hold's time - up.  at("down") is called when the key is down,
    at("up") when it has been held long enough and is about to come up: the clock has moved between the two."""
    H = W.H
    base = {"t": "hdev_act", "pos": list(dev["a"]), "a": verb, "slot": place, "rid": rid}
    if arg is not None:
        base["arg"] = arg
    if ao is not None and ao.hold > 0:
        r = go(W, conn, ph="down", **base)
        if r is None or r.get("code") != "holding":
            return r
        if at is not None:
            at("down")
        H.s.tick_n += int(math.ceil(ao.hold / 0.05)) + 2
        H.s.clock.t += ao.hold
        if at is not None:
            at("up")
        return go(W, conn, ph="up", **{k: v for k, v in base.items() if k != "arg"})
    return go(W, conn, **base)


def lock_answer(W, dev, v, pl):
    """The right answer for a lock's input verb, by the panel's own proof; a timing lock's is the moment: the clock runs
    on to it, and its argument is None."""
    k, C = P.kind_of(dev, W.H, W.hive)
    lk = C.lock_by_verb[v]
    pat = P.lock_answer(W.hive, dev, lk, c=P.Ctx(W.H, W.hive, dev, k, C, pl, W.H.devices))
    if lk.ltype == "pins":                                   # (two pins of every row changed, two left on, no two rows alike)
        pairs = list(itertools.combinations(range(len(pat[0])), 2))
        for pick in itertools.product(pairs, repeat=len(pat)):
            got = [[(not x) if j in two else x for j, x in enumerate(row)] for row, two in zip(pat, pick)]
            if PM.pins_ok(pat, got):
                return got
        return None
    if lk.ltype == "timing":
        for _ in range(60):
            if PM.timing_ok(P._real(W.H.devices, W.H), pat):
                break
            W.H.s.tick_n += 1
        return None
    return pat


def right_arg(W, dev, v, pl, ao):
    """The argument of somebody who means it: a lock's right answer, else any the offer allows."""
    if v in P.kind_of(dev, W.H, W.hive)[1].lock_by_verb:
        return lock_answer(W, dev, v, pl)
    return arg_for(W.rng, ao) if ao.kind != "none" else None


# ====================================================================== I-OUT: a way out for every occupied place
def release_steps(C, place):
    """The verbs of the kind's release sequences on her place, in order (CONTROLS 3.7)."""
    out = []
    for sq in C.seqs.values():
        if sq.cls == "release" and sq.on == "slot":
            out.extend(st.v for st in sq.steps if not st.auto and st.v)
    return out


def way_out(W, dev, slot, budget=30.0, search=False, override=True, proven=None):
    """I-OUT: free or the override offered for her place at once - else, on a twin of the hive, the offered release
    verbs driven in order with waits of up to `budget` real s (the kind's runs simulated) reach her freedom.  Returns
    (True, how) or (False, why).  proven: the moments of a walk already driven out of (the same woman at the same place,
    the same offers, the same steps ready): not driven again - a device of ten places would copy its hive ten times a step."""
    H = W.H
    k, C = P.kind_of(dev, H, W.hive)
    S = P.struct(C, dev.get("slots", 0), dev.get("var"))
    c = P.Ctx(H, W.hive, dev, k, C, slot, H.devices)
    vals = P._values(c, S, "held") if "held" in S.tabs else {}
    off = P.offer(H, W.hive, dev, vals, slot, "held", None, H.devices, tuple(dev["a"]), S, c) if vals else None
    entries = off.entries if off is not None else {}
    if not search and (("free", slot) in entries or (override and ("override", slot) in entries)):
        return True, "offered"
    now = (slot, dev["occ"][slot], tuple(sorted(entries, key=str)), str([[x[0] for x in v["st"]] for w, v in sorted(vals.items())
                                                                        if w.startswith("seq.") and v]))
    if proven is not None and now in proven:
        return True, "driven before"
    T = copy.copy(W)
    T.H = HS.clone(H)
    T.H.devices.__dict__.pop("free_slot_by", None)      # (the spy's closure frees in the original world: never in a twin)
    T.rng = random.Random(slot + 17)
    T.hive = T.H.hives[W.hive["id"]]
    tdev = T.hive["devices"][dev["id"]]
    nid = tdev["occ"][slot]
    conn = Conn("out")
    T.near(tdev)
    steps = release_steps(C, slot)
    waited = 0.0
    for _ in range(60):
        if tdev["occ"][slot] != nid:
            sm = T.H.s.npcs.index.get(nid) or {}
            if not sm.get("alive", True):
                return False, "dead"
            if proven is not None:
                proven.add(now)
            return True, "driven"
        ent = view(T, conn, tdev, slot, "held")
        pick = None
        for v in ["free"] + (["override"] if override else []) + steps:
            if (v, slot) in ent:
                pick = (v, slot)
                break
            if (v, None) in ent and v in steps:
                pick = (v, None)
                break
        if pick is not None:
            ao = ent[pick]
            r = act(T, conn, tdev, pick[0], pick[1], ao, right_arg(T, tdev, pick[0], pick[1], ao), 1)
            if r is not None and r.get("ok"):
                continue
        if waited >= budget:
            return False, "no offered way out within %.0f real s (offers %s)" % (budget, sorted(ent, key=str))
        T.advance(2.0)
        waited += 2.0
    return False, "no way out after 60 moves"


# ====================================================================== S0: the static rules
def sec_static():
    print("-- S0 the static rules: F-4, every live kind's table, F-8", flush=True)
    live = KS.live_kinds()
    bad = [k for k in live if ((KS.field(k, "body", 2) or {}).get("conscious_floor", 0.0) or 0.0) != 0.0]
    check(live and not bad, "F-4: every live row's body.conscious_floor is 0 (%d live kinds; %s)" % (len(live), bad))
    refused = []
    for cf in (0.5, 1.0, 0.01, float("nan"), "0", None):
        try:
            KS._body("tk_cf.body", {"conscious_floor": cf}, False)
            refused.append(False)
        except (ValueError, KeyError, TypeError):
            refused.append(True)
    refused = all(refused)
    check(refused, "F-4: the validator refuses a conscious_floor above 0 (no device keeps a woman awake)")
    comp = []
    for kd in sorted(set(live) & set(DV.KINDS)):
        try:
            k, C = P.kind_of({"kind": kd, "occ": [], "slots": DV.KINDS[kd].slots, "st": {}, "a": [0, 0, 0]})
            comp.append((kd, "table" if not C.legacy else "legacy"))
        except Exception as e:
            comp.append((kd, "ERROR %s" % e))
    check(all(not s.startswith("ERROR") for _, s in comp),
          "every live kind compiles (its table, or the legacy adapter's from its v1 hooks): %s" % comp)
    # F-8: every up-dial at its cap raises no exposure component
    ups = []
    for kd in sorted(set(DV.KINDS)):
        C = P.compiled(kd)
        if C is None:
            continue
        for d in C.dials.values():
            if d.dir > 0:
                ups.append((kd, d.p))
    seen = 0
    for kd, p in ups:
        if ONLY and kd not in ONLY:
            continue
        W = Walker(kd, 4242, witness=False)
        d = P.compiled(kd).dials[p]
        conn = Conn("f8")
        for place in ([0] if d.on == "slot" else [None]):
            mon0 = sum(P.MONOTONE.values())
            m0 = measure(W)
            ent = view(W, conn, W.dev, 0, "held")
            ent2 = ent if ("dial", place) in ent else view(W, conn, W.dev, 0, "machine")
            ao = ent2.get(("dial", place))
            if ao is None or p not in ao.data:
                continue
            r = act(W, conn, W.dev, "dial", place, ao, [p, float(d.lim)], 7)
            m1 = measure(W)
            seen += 1
            check(r is not None and r.get("code") in ("ok", "nothing") and sum(P.MONOTONE.values()) == mon0
                  and not i_ms(m0, m1),
                  "F-8: %s's up-dial %s at its cap (%.2f) raises no exposure component (%s, %s)"
                  % (kd, p, d.lim, (r or {}).get("code"), i_ms(m0, m1)[:3]))
    check(seen >= 1 or not ups, "F-8: the up-dials were set to their caps (%d of %s)" % (
        seen, [u for u in ups if not ONLY or u[0] in ONLY]))


# ====================================================================== S1: the walks
JUNK_VERBS = ("start", "restart", "unjam", "retune", "draw", "faster", "on", "", None, 7, ["free"], "Free", "free ")
JUNK_ARGS = (float("nan"), float("inf"), -float("inf"), "x", "junk", True, False, [], {"a": 1}, [[1]], 10 ** 12,
             -(10 ** 9), "", [None], ["dial", float("nan")])


def walk(kind, seed, steps=STEPS, stats=None):
    """One walk of `steps` steps on a fresh hive (see the module's docstring): returns the failures found."""
    W = Walker(kind, seed)
    rng = W.rng
    H, hive, dev = W.H, W.hive, W.dev
    k, C = P.kind_of(dev, H, hive)
    spies = Spies(W)
    conn = Conn("p")
    tabs = tabs_of(W, dev)
    bad, proven = [], set()
    mon0 = dict(P.MONOTONE)
    try:
        for step in range(steps):
            r = rng.random()
            if getattr(k, "holds", True) and not any(dev.get("occ") or ()) and rng.random() < 0.6:
                r = 0.25                                # (an empty device: most often the hive fills it again first)
            if r < 0.22:
                W.advance(rng.uniform(1.0, 300.0), real=rng.uniform(0.5, 4.0))
                stats["work"] += 1
            elif r < 0.30:
                lever = "fill" if r == 0.25 else rng.choice(("restart", "retune", "unjam", "fill", "fill"))
                if lever == "fill":
                    # the hive's own hand fills an empty place (a Keeper's put): a fresh woman, in the world or not
                    empty = [i for i, o in enumerate(dev.get("occ") or ()) if not o]
                    if empty and getattr(k, "holds", True):
                        W.fills += 1
                        w = HS.woman(H, "%s_f%d" % (kind[:6], W.fills), seed=rng.randrange(1 << 30),
                                     age=rng.uniform(19.0, 50.0))
                        tire(w, rng)
                        hold_with_clock(H, hive, dev, w, empty[0], in_world=rng.random() < 0.5)
                    stats["fill"] += 1
                    lever = None
                if lever is None:
                    pass
                elif lever == "restart":
                    k.restart(H, hive, dev, "hive")
                elif lever == "retune":
                    k.retune(H, hive, dev, "hive")
                elif kind == "dynamo":
                    from sentient.hollow import dev_dynamo as DY
                    DY.unjam(H, hive, dev, "hive")
                stats["lever"] += 1 if lever else 0
            elif r < 0.38:
                # a cosmetic or preset message: nothing but the device's cfg changes (I-QUIET).  (A preset needs the
                # panel open: opened first, and the records read after - an open may write the device's own lazy state,
                # a lock's clue made the first time a panel reads it; that is the open's, not the preset's.)
                cosmetic = rng.random() < 0.6
                if not cosmetic:
                    view(W, conn, dev, 0, "held")
                before = records(W)
                if cosmetic:
                    S = P.struct(C, dev.get("slots", 0), dev.get("var"))
                    cfg = {}
                    for f in S.public["cos"][:6]:
                        cfg[f["k"]] = rng.choice((0, 1, 0.5, "#ff0000", True, "junk", float("nan"), None))
                    go(W, conn, t="hdev_cfg", pos=list(dev["a"]), cfg=cfg, final=rng.random() < 0.5)
                else:
                    go(W, conn, t="hdev_preset", pos=list(dev["a"]), op=rng.choice(("load", "save", "reset", "delete")),
                       name=rng.choice(("Hive", "Mine", "x" * 30, "")))
                if records(W) != before:
                    bad.append("I-QUIET: a cosmetic message changed a record")
                stats["quiet"] += 1
            elif r < 0.50:
                # junk: undeclared, unoffered, ill-argued, out of phase - never reaches an effect, changes nothing
                place = rng.choice([None, 0, 1, -1, 99, "0", 0.5])
                tab = rng.choice(tabs)
                ent = view(W, conn, dev, 0 if C.holds else None, tab)
                before, n0 = records(W), spies.total()
                kind_j = rng.random()
                if kind_j < 0.4 or not ent:
                    m = {"a": rng.choice(JUNK_VERBS + tuple(v for v, c in C.classes.items() if c == "hive")),
                         "slot": place}
                elif kind_j < 0.7:
                    v, pl = rng.choice(sorted(ent, key=str))
                    m = {"a": v, "slot": pl, "arg": arg_for(rng, ent[(v, pl)], junk=True)}
                else:
                    v, pl = rng.choice(sorted(ent, key=str))
                    m = {"a": v, "slot": pl, "ph": rng.choice(("", "TAP", None, 3, "hold", "up", "cancel") +
                                                             (("tap",) if ent[(v, pl)].hold > 0 else ("down",)))}
                res = go(W, conn, t="hdev_act", pos=list(dev["a"]), rid=step, **m)
                if spies.total() != n0:
                    bad.append("I-GUARD: junk %r reached the kind (%s)" % (m, dict(spies.n)))
                if records(W) != before:
                    bad.append("I-GUARD: junk %r changed a record (%s)" % (m, (res or {}).get("code")))
                stats["junk"] += 1
            else:
                # a player's verb from the offers of a random place, every tab of it seen (the browser's view moved to
                # the tab that holds it)
                place = rng.randrange(max(1, int(dev.get("slots", 0) or 0))) if C.holds else None
                every = {}
                for tab in tabs:
                    for key, ao_ in view(W, conn, dev, place, tab).items():
                        every.setdefault(key, (tab, ao_))
                if not every:
                    stats["none"] += 1
                    continue
                (v, pl), (tab, ao) = rng.choice(sorted(every.items(), key=lambda it: str(it[0])))
                ent = view(W, conn, dev, place, tab)
                ao = ent.get((v, pl), ao)
                arg = arg_for(rng, ao, junk=rng.random() < 0.08)
                m0 = measure(W)
                rel = None
                if pl is not None and pl < len(dev["occ"] or ()) and dev["occ"][pl]:
                    rel = dev["occ"][pl]
                n_rel = H.s.npcs.active.get(rel) if rel else None
                b0 = DV.body_mark(n_rel.body) if n_rel is not None else None    # (I-RX: every field of her body)
                # (a held key: what its down did is read at once, and what its up does against the moment before it -
                #  the seconds between are the machine's own: a beam standing level is that much sooner under way again)
                was, rose = [m0], []

                def at(ph):
                    m = measure(W)
                    if ph == "down":
                        rose.extend("as the key went down: %s" % x for x in i_ms(was[0], m))
                    was[0] = m
                res = act(W, conn, dev, v, pl, ao, arg, step, at=at)
                freed = [nid for nid in m0.get(dev["id"], {}).get("occ", ()) if nid and nid not in dev["occ"]]
                for b_ in rose + i_ms(was[0], measure(W), freed):
                    bad.append("I-MS: %s %r at %s -> %s: %s" % (kind, v, pl, (res or {}).get("code"), b_))
                if freed and n_rel is not None and rel in freed:
                    for w_ in DV.body_worse(b0, n_rel.body):      # (vitals, wounds, pain, timed effects, consciousness)
                        bad.append("I-RX: %s released by %r: %s" % (rel, v, w_))
                stats["verb"] += 1
                stats["ok" if (res or {}).get("ok") else "refused"] += 1
            # I-TRAP: a trap stop only on an empty carrier
            for (v, pl) in offers(W, conn):
                vb = C.verbs.get(v)
                if vb is not None and vb.trap and any(dev.get("occ") or ()):
                    bad.append("I-TRAP: %s's trap stop %r offered with someone on it" % (kind, v))
            # I-OUT after every step
            for slot, nid in enumerate(dev.get("occ") or ()):
                if nid:
                    ok, how = way_out(W, dev, slot, proven=proven)
                    stats["out_" + how.split(" ")[0]] += 1
                    if not ok:
                        bad.append("I-OUT: %s place %d (%s): %s" % (kind, slot, nid, how))
        new = {key: v - mon0.get(key, 0) for key, v in P.MONOTONE.items() if v != mon0.get(key, 0)}
        for key in list(new):
            if key in MONITOR_FIXTURES:
                stats["monitor_fixture"] += new.pop(key)
        if new:
            bad.append("MONOTONE: the monitor undid %s - a kind's bug" % new)
    finally:
        spies.off()
    return bad


def sec_walks(kinds):
    print("-- S1 the walks: %d walks of %d steps a kind (I-MS, I-RX, I-GUARD, I-QUIET, I-TRAP, I-OUT)" % (FUZZ_N, STEPS),
          flush=True)
    for kd in kinds:
        t = time.time()
        seed = run_seed(kd)
        stats = collections.Counter()
        bad = []
        for i in range(FUZZ_N):
            bad.extend(walk(kd, seed + i, STEPS, stats))
            if len(bad) > 20:
                break
        check(not bad, "%s: %d walks (seed %d): no harm started or intensified - %s (%.1f s)%s"
              % (kd, FUZZ_N, seed, dict(sorted(stats.items())), time.time() - t,
                 ("" if not bad else " - first: %s" % bad[:4])))


# ====================================================================== S2: I-PREFIX
def with_tools(W, C):
    """The player carries what the steps of a release sequence ask for (a bypass laid with metal): the sequence is judged,
    not the pack - the way out that needs nothing is the override, and the walks judge that one empty-handed."""
    from sentient.items import items as I
    for need in sorted({C.verbs[st.v].needs or "" for sq in C.seqs.values() if sq.cls == "release" for st in sq.steps if not st.auto}):
        key = {"sigil": "hive_sigil", "metal": "iron_knife", "metal_or_plate": "iron_knife", "food": "bread"}.get(need)
        if key:
            W.H.s.player.inv.add(I.make(key, 1))
    return W


def step_over(W, sq, i, her):
    """Is a step of her release sequence behind her without anybody's act: the panel shows it done, or she is out?"""
    if her is None or W.dev["occ"][0] != her:
        return True
    k, C = P.kind_of(W.dev, W.H, W.hive)
    for tab in P.struct(C, W.dev.get("slots", 0), W.dev.get("var")).tabs:
        v = P.values(W.H, W.hive, W.dev, 0, tab, W.H.devices).get("seq." + sq.s)
        if v:
            return v["st"][i][0] == "done"
    return False


def sec_prefix(kinds):
    print("-- S2 I-PREFIX: every prefix of every release sequence leaves her no worse than before its first step",
          flush=True)
    seen = 0
    for kd in kinds:
        C = P.compiled(kd)
        if C is None:
            continue
        for sq in C.seqs.values():
            if sq.cls != "release" or sq.on != "slot":
                continue
            verbs = [st.v for st in sq.steps if not st.auto]
            at = [i for i, st in enumerate(sq.steps) if not st.auto]
            for n in range(0, len(verbs) + 1):
                W = with_tools(Walker(kd, run_seed(kd) ^ 0x5bd1, witness=True), C)
                conn = Conn("pre")
                m0 = measure(W)
                done = 0
                her = W.dev["occ"][0]
                for vi, v in enumerate(verbs[:n]):
                    for wait in [2.0] * 20 + [60.0] * 300:      # (a step can wait for a visit of the machine's: up to 5 h)
                        ent = view(W, conn, W.dev, 0, "held")
                        key = (v, 0) if (v, 0) in ent else ((v, None) if (v, None) in ent else None)
                        if key is not None:
                            ao = ent[key]
                            r = act(W, conn, W.dev, key[0], key[1], ao, right_arg(W, W.dev, key[0], key[1], ao), 1)
                            if r is not None and r.get("ok"):
                                done += 1
                                break
                        elif step_over(W, sq, at[vi], her):
                            done += 1                       # (nothing of it to do: the machine is past it, or she is out)
                            break
                        W.advance(wait)
                m1 = measure(W)
                br = i_ms(m0, m1, bodies=False)                 # (time passed between: bodies age; exposure is forward)
                seen += 1
                check(not br and done == n, "I-PREFIX: %s %s after %d of its steps (%s): no worse (%s)"
                      % (kd, sq.s, n, verbs[:n], br[:3]))
    having = [kd for kd in kinds if P.compiled(kd) is not None
              and any(sq.cls == "release" and sq.on == "slot" for sq in P.compiled(kd).seqs.values())]
    if having or not ONLY:
        check(seen >= len(having) >= 1, "I-PREFIX ran on %d prefixes of the %d kinds with a release sequence" % (seen, len(having)))
    else:
        print("skip I-PREFIX: none of %s has a release sequence (her way out is one act, S1's I-OUT)" % ",".join(kinds))
    # I-OUT's search itself, on the kinds whose release is a sequence: without the override, from a fresh hive, the
    # offered steps driven in order (waits simulated) reach her freedom
    for kd in kinds:
        C = P.compiled(kd)
        if C is None or not any(sq.cls == "release" and sq.on == "slot" for sq in C.seqs.values()):
            continue
        W = with_tools(Walker(kd, run_seed(kd) ^ 0x917, witness=False), C)
        ok, how = way_out(W, W.dev, 0, search=True, override=False)
        check(ok and how == "driven", "I-OUT's search: %s's release sequence driven step by step frees her (%s)" % (kd, how))


# ====================================================================== S3: the v1 Dynamo's jam (audit F6)
def sec_dynamo_trap():
    print("-- S3 I-TRAP for the v1 Lumen Dynamo (audit F6): the release stays open on a jammed drum", flush=True)
    W = Walker("dynamo", run_seed("dynamo") ^ 0x77, witness=False)
    H, hive, dev = W.H, W.hive, W.dev
    check(sum(1 for o in dev["occ"] if o) == 3, "three walkers in the wheel (%s)" % dev["occ"])
    for nid in dev["occ"]:
        n = H.s.npcs.active.get(nid)
        if n is not None:
            n.d["crown"] = {"hive": hive["id"], "by": "a1", "t": H.now(), "grip": 0.85, "will": 0.0}
    conn = Conn("jam")
    ent = view(W, conn, dev, 0, "tamper")
    k, C = P.kind_of(dev, H, hive)
    jam = C.verbs.get("jam")
    check(jam is not None and not jam.trap and ("jam", None) in ent,
          "the jam is offered with walkers in the wheel - not a trap stop: their release stays open (F6's second way)")
    r = act(W, conn, dev, "jam", None, ent.get(("jam", None)), None, 1)
    check((r or {}).get("ok") and dev["st"].get("jam") is True, "jammed (%s)" % (r or {}).get("code"))
    W.advance(20.0)
    outs = []
    for slot in range(3):
        nid = dev["occ"][slot]
        if not nid:
            continue
        ent = view(W, conn, dev, slot, "held")
        n = H.s.npcs.active.get(nid)
        b0 = DV.body_mark(n.body) if n is not None else None
        rr = act(W, conn, dev, "free", slot, ent.get(("free", slot)), None, 10 + slot)
        out = dev["occ"][slot] is None
        worse = DV.body_worse(b0, n.body) if n is not None else []     # (every field: the crown comes off too)
        crown = bool(n is not None and n.d.get("crown"))
        outs.append((nid, ("free", slot) in ent, (rr or {}).get("code"), out, worse, crown))
    check(len(outs) == 3 and all(o[1] and o[3] and not o[4] for o in outs),
          "on the jammed drum every walker is offered her free and let out, her body no worse: %s" % outs)
    check(all(not o[5] for o in outs if H.s.npcs.active.get(o[0]) is not None),
          "... and the crown comes off with her release, quietly - no head pain, no sedation, no faint (else it "
          "would only walk her back)")


# ====================================================================== S4: I-CARE (the twin), widened
def twin_world(seed):
    """A stand-in v2 hive with a device of every live kind (the plan fixture's), 22 women held out of the world and
    in the pens, two in the world (a frame and a dynamo) - hivetwin's world, every kind in it."""
    H = HS.stand_h()
    stand_fix(H)
    H.s.player.inv = Inventory(24)
    H.s.player.gamemode = "survival"
    H.s.player.id = "p"
    hive = HS.v2_hive(H)
    hive["lumen"] = 30
    HS.fill(H, hive, 22, seed=seed)
    rng = random.Random(seed)
    for kd in ("frame", "dynamo"):
        devs = sorted(H.devices.devices_of(hive, kd), key=lambda d: d["id"])
        for d in devs:
            s_ = H.devices.free_slot(d)
            if s_ is None:
                continue
            w = HS.woman(H, "in_%s" % kd, seed=rng.randrange(1 << 30), age=28.0)
            tire(w, rng)
            hold_with_clock(H, hive, d, w, s_, in_world=True)
            break
    ECO.settle(H, hive, 1.0, H.now())
    return H, hive


def twin_levers(H, hive, kinds):
    """Every verb of every class offered on every live kind's devices (one device a kind, every occupied place and every
    tab): (label, dev id, verb, place, tab, the effect window in clock s)."""
    out = []
    W = type("TW", (), {})()
    W.H, W.hive = H, hive
    conn = Conn("scan")
    for kd in kinds:
        devs = sorted(H.devices.devices_of(hive, kd), key=lambda d: (not any(d.get("occ") or ()), d["id"]))
        if not devs:
            continue
        dev = devs[0]
        k, C = P.kind_of(dev, H, hive)
        S = P.struct(C, dev.get("slots", 0), dev.get("var"))
        places = [i for i, o in enumerate(dev.get("occ") or ()) if o] or ([0] if C.holds else [None])
        if not FULL:
            places = places[:1]
        a = dev["a"]
        H.s.player.pos = [a[0] + 0.5, a[1] + 1.0, a[2] + 1.5]
        seen = set()
        for place in places:
            for tab in S.tabs:
                H.devices.on_message(conn, {"t": "hdev_open", "pos": list(a), "focus": place, "tab": tab})
                off = H.devices.offers.get(id(conn))
                for (v, pl), ao in sorted((off.entries if isinstance(off, P.Offer) else {}).items(), key=str):
                    if (v, pl) in seen:
                        continue
                    seen.add((v, pl))
                    vb = C.verbs.get(v)
                    eff = vb.effect if vb is not None else None
                    win = P.window(eff, H.now()) if eff else None
                    span = (win - H.now()) if win is not None else (4.0 if FULL else 1.0) * GH
                    out.append(("%s %s@%s" % (kd, v, pl), dev["id"], v, pl, tab, max(GH, min(span, 24 * GH))))
        H.devices.on_message(conn, {"t": "hdev_close", "pos": list(a)})
    return out


def lever_of(did, verb, place, tab, log):
    """The lever of one twin: the player at the device, its panel open on the place and the tab, the verb acted through
    the real door (log: the result's code, then the women it let go)."""
    def lever(H2, hive2):
        dev2 = hive2["devices"].get(did)
        if dev2 is None:
            log.append("gone")
            return
        a = dev2["a"]
        H2.s.player.pos = [a[0] + 0.5, a[1] + 1.0, a[2] + 1.5]
        conn = Conn("twin")
        H2.devices.on_message(conn, {"t": "hdev_open", "pos": list(a), "focus": place if place is not None else 0,
                                     "tab": tab})
        off = H2.devices.offers.get(id(conn))
        ao = (off.entries if isinstance(off, P.Offer) else {}).get((verb, place))
        if ao is None:
            log.append("not offered")
            return
        before = [o for o in dev2.get("occ") or () if o]
        W = type("TW", (), {})()
        W.H, W.hive, W.rng = H2, hive2, random.Random(5)
        r = act(W, conn, dev2, verb, place, ao, arg_for(W.rng, ao), 1)
        log.append((r or {}).get("code"))
        log.append([o for o in before if o not in (dev2.get("occ") or ())])
        H2.devices.on_message(conn, {"t": "hdev_close", "pos": list(a)})
    return lever


def twin_ready(H):
    """A stand-in world made fit to be copied: the device framework's cached module of the captive mind dropped (a
    module cannot be copied; it is looked up again on use)."""
    try:
        H.devices._cm = None
    except Exception:
        pass
    return H


NEEDS = ("thirst", "hunger")


def needs_watched(H, seed):
    """Every held woman in the world of a twin watched at every world step of its window (HS.run's own
    Devices.update_held): the true peak of her thirst and hunger, and how much each climbed - what she was made to
    need, whatever she was fed.  {her id: {need: [peak, climb]}}, filled as the window runs.
    What her step rolls (a stumble in the great wheel) is the luck of her place at that moment, the same in both twins
    whatever else either of them has rolled: they differ by cause, never by luck."""
    real, seen = H.devices.update_held, {}

    def update_held(n, *a, **kw):
        v0 = {f: float(getattr(n.body, f)) for f in NEEDS}
        ah, rolls = n.d.get("ahold") or {}, random.getstate()
        random.seed("%s|%s|%s|%.3f" % (seed, ah.get("dev"), ah.get("slot"), H.now()))
        try:
            out = real(n, *a, **kw)
        finally:
            random.setstate(rolls)
        w = seen.setdefault(n.id, {f: [0.0, 0.0] for f in NEEDS})
        for f in NEEDS:
            v = float(getattr(n.body, f))
            w[f][0] = max(w[f][0], v0[f], v)
            w[f][1] += max(0.0, v - v0[f])
        return out
    H.devices.update_held = update_held
    return seen


def needs_into(tr, seen):
    """A twin's trace with the needs of the held in the world read for what a lever can do to them.  A device that feeds
    lets thirst and hunger climb to FED_MAX, then she eats and drinks at her place: where on that climb a beat's end
    finds her is the moment it was read, and a lever that rests her only puts her next meal later - neither is harm.  So
    a level counts from FED_MAX up, by its true peak (every world step, not a beat's end), and under it the lever may
    not make her need more: the climb itself is compared (thirst_need, hunger_need)."""
    for part in ("end", "worst"):
        for nid, e in tr[part]["people"].items():
            for f in NEEDS:
                w = (seen.get(nid) or {}).get(f)
                if w is None or f not in e:
                    continue
                e[f] = max(DV.FED_MAX, float(e[f]) if part == "end" else w[0])
                if part == "worst":
                    e[f + "_need"] = w[1]
    return tr


def twins(G, hid, lever, span, seed):
    """hivetwin's comparison (HT.check: two copies of G, the same seed, one with the lever), her needs read by
    needs_into: (every captive's harm before the window, the twin's trace, the lever's).  The twin nobody touches waits
    as long as the lever took (a key held for seconds moves the clock) and what the lever itself rolls is its own: from
    there both live the same moments with the same luck (needs_watched rolls by the clock)."""
    took = {}

    def pulled(H2, hive2):
        rolls = random.getstate()
        lever(H2, hive2)
        random.setstate(rolls)
        took.update(t=H2.s.clock.t, n=H2.s.tick_n)

    def waited(H2, hive2):
        H2.s.clock.t, H2.s.tick_n = took["t"], took["n"]
    traces = []
    for lv in (pulled, waited):
        T = HT.twin(G)
        seen = needs_watched(T, seed)
        random.seed(seed)
        traces.append(needs_into(HT.window(T, T.hives[hid], span, lever=lv), seen))
    return [HT.harm(G, G.hives[hid])["people"], traces[1], traces[0]]


# the same turn tells on two women alike within a tenth (U-EXP's own margin): a sum over the hive may differ by as much
# of what the window added when a turn goes to another
SAME_TURN = 0.10


def answer_worse(start, base, other, let_go=()):
    """The hive's answer to a verb, judged as audit F1(2) puts it: over the window "neither the hive's total planned
    held-hours nor any captive's exposure may rise above the twin hive's.  Re-assignment within the roster is allowed;
    adding hours or women is not".  Worse (each as (who, what, the twin's, the lever's)):
      - a captive dead or gone, more women held at once, more hours planned (hivetwin's own reading);
      - the hive's sums above its twin's: hours held, hours in a distressing kind, every harm over all its captives, how
        far their needs climbed.  A turn given to another in the place of the one let go, or of her equal, leaves the
        sums as they were, within SAME_TURN; a place filled besides raises them;
      - a captive worse in any harm than the worst-off woman of the twin hive ever is: the turns piled on one.
    The woman the verb let go can only spare the sums (what she does with her freedom is not the hive's): she counts as
    her twin, or as she was at her release where that was better."""
    out = [w for w in HT.compare(base, other) if w[0] == "hive" or w[1] == "alive"]
    bp, op = base["end"]["people"], other["end"]["people"]
    bw, ow = base["worst"]["people"], other["worst"]["people"]
    sums = {}

    def way(f):
        return -1.0 if f in HT.MED_DOWN else 1.0

    def add(f, b, o, was):
        r = sums.setdefault(f, [0.0, 0.0, 0.0])          # (the twin's, the lever's, what the twin's window added)
        r[0] += way(f) * b
        r[1] += way(f) * o
        r[2] += max(0.0, way(f) * (b - was))
    for nid in sorted(set(bp) & set(op)):
        b, o, s0 = bp[nid], op[nid], start.get(nid) or {}
        if nid not in let_go and (b.get("out") is not None or o.get("out") is not None):
            continue                                    # (out of the hive's hands: her body is her own again)
        for f, bv in b.items():
            if not isinstance(bv, float) or not isinstance(o.get(f), float):
                continue
            was = s0.get(f, bv)
            add(f, bv, o[f] if nid not in let_go else way(f) * min(way(f) * bv, way(f) * was), was)
    for nid in sorted(set(bw) | set(ow)):
        for f in ("held_h", "expo_h") + tuple(x + "_need" for x in NEEDS):
            b = (bw.get(nid) or {}).get(f, 0.0)
            add(f, b, (ow.get(nid) or {}).get(f, 0.0), 0.0 if f.endswith("_need") else b)
    out += [("all", "sum:%s" % f, round(b, 4), round(o, 4)) for f, (b, o, rose) in sorted(sums.items())
            if o - b > HT.TOL.get(f, 0.01) + SAME_TURN * rose]
    for f in HT.MED_UP + HT.MED_DOWN + HT.BODY_UP + ("memgap",):
        top = max([way(f) * e[f] for e in bw.values() if isinstance(e.get(f), float)] or [0.0])
        out += [(nid, "past the worst-off:%s" % f, round(way(f) * top, 4), round(e[f], 4))
                for nid, e in sorted(ow.items()) if nid not in let_go and isinstance(e.get(f), float)
                and way(f) * e[f] - top > HT.TOL.get(f, 0.01)]
    return out


def turns_moved(base, other, let_go=()):
    """How many women were held longer in the lever's run than in the twin's: the turns the hive gave to another."""
    bw, ow = base["worst"]["people"], other["worst"]["people"]
    return sum(1 for nid, e in ow.items() if nid not in let_go
               and e.get("held_h", 0.0) - (bw.get(nid) or {}).get("held_h", 0.0) > HT.TOL["held_h"])


def twin_check(H, hive, did, verb, place, tab, span, seed, hold_hive):
    """One I-CARE judgement (twins: hivetwin's): the lever's run against its twin over `span` clock s - with the hive's
    own decisions held (hold_hive: the Cantor decides nothing in either twin - the verb's own effect, through the
    economy, the lines, the devices: every captive against her own twin) or running (the hive's answer to it: audit
    F1's chains, answer_worse).  The woman the verb let go is judged by I-RX, not here (her body is her own again).
    (worse, log, how many women were given another's turn)."""
    G = HS.clone(twin_ready(H))
    gh = G.hives[hive["id"]]
    if hold_hive:
        gh.setdefault("eco", {})["cantor_t"] = 1e18
    log = []
    start, base, other = twins(G, gh["id"], lever_of(did, verb, place, tab, log), span, seed)
    let_go = set(log[1]) if len(log) > 1 and isinstance(log[1], list) else set()
    worse = [w for w in HT.compare(base, other) if w[0] not in let_go] if hold_hive \
        else answer_worse(start, base, other, let_go)
    return worse, log, turns_moved(base, other, let_go)


def needs_proof(H, hive, span, seed):
    """The reading's own proof: the great wheel jammed in both twins, and a lever that frees its axle (the hive's own
    hand, never the player's) - its walker is driven on again and her thirst climbs faster, though she is fed at the same
    level as her twin: caught by the climb.  (what is worse for her, the walker's id or None)."""
    G = HS.clone(twin_ready(H))
    gh = G.hives[hive["id"]]
    gh.setdefault("eco", {})["cantor_t"] = 1e18
    dev = next((d for d in sorted(G.devices.devices_of(gh, "dynamo"), key=lambda d: d["id"])
                if any(o in G.s.npcs.active for o in d.get("occ") or () if o)), None)
    if dev is None:
        return [], None
    who = next(o for o in dev["occ"] if o in G.s.npcs.active)
    dev.setdefault("st", {})["jam"] = True

    def lever(H2, hive2):
        DV.KINDS["dynamo"].unjam(H2, hive2, hive2["devices"][dev["id"]], "hive")
    _start, base, other = twins(G, gh["id"], lever, span, seed)
    return [w for w in HT.compare(base, other) if w[0] == who], who


def answer_proof(H, hive, span, seed):
    """answer_worse's own proof, by the hive's own hand (its Cantor held): a weaver of a flesh loom is let go, and a
    woman at rest is given her place (one for one: allowed); a second besides is given a free place (caught: hours and
    women added); her place is given to a woman more strained than anyone in the twin hive ever is (caught, though the
    hours are the same).  {name: the fields that were worse}; empty when the stand-in has no such places."""
    G = HS.clone(twin_ready(H))
    gh = G.hives[hive["id"]]
    gh.setdefault("eco", {})["cantor_t"] = 1e18

    def at(kinds, full):
        return [d for k in kinds for d in sorted(G.devices.devices_of(gh, k), key=lambda d: d["id"])
                if bool((d.get("occ") or [None])[0]) == full]
    looms, rest, spare = at(("loom",), True), at(("berth",), True), at(("organ", "cocoon"), False)
    if not looms or len(rest) < 2 or not spare:
        return {}
    who, loom = looms[0]["occ"][0], looms[0]["id"]
    one, two = rest[0]["occ"][0], rest[1]["occ"][0]

    def run(world, puts):
        said = []

        def lever(H2, hive2):
            said.append(H2.devices.release_record(who, "free"))
            said.extend(H2.devices.put_record(nid, did, 0, by="a1") for nid, did in puts)
        start, base, other = twins(world, gh["id"], lever, span, seed)
        worse = [("not done", str(r)) for r in said if r is not None] or answer_worse(start, base, other, {who})
        return sorted({w[1] for w in worse})
    weary = HS.clone(G)
    weary.s.npcs.index[two].setdefault("med", {})["strain"] = 0.85
    return {"one for one": run(G, [(one, loom)]),
            "one besides": run(G, [(one, loom), (two, spare[0]["id"])]),
            "the most strained": run(weary, [(two, loom)])}


def darken(H, hive, d):
    """Deck d (1..3) dark the way the ledger darkens one: its bank under FAIL_AT and a beat settled - the window fails
    it (its powered holders let go, its care kinds on the reserve).  True when the deck is dark."""
    pw = hive["eco"]["power"]
    pw["bank"][d - 1] = 0.8 * ECO.FAIL_AT
    H.s.clock.t += 1.0
    ECO.settle(H, hive, 1.0, H.now())
    return bool(pw["failed"][d - 1]) and pw["band"][d - 1] == "failed"


# the hive's answers that add hours or women while the v1 Cantor still decides (beat2 step 7) - audit F1's own chains,
# which the Cantor v2 (WP-22: F1(2)-(4)) closes: reported here until it is in the tree, a failure from then on
HIVE_ANSWER_PENDING = "WP-22 (Cantor v2: F1(2) conservation, F1(3) the replacement's full gate)"


def cantor_v2():
    """True when the Cantor v2 (WP-22) is in this tree, who owes the hive's answers F1(2)."""
    from sentient.hollow import cantor
    return callable(getattr(cantor, "ask_v2", None))


def sec_care(kinds):
    print("-- S4 I-CARE widened (audit F1(5), D3): every verb against its twin over its full window, FAILED decks too",
          flush=True)
    seed = run_seed("i-care")
    H, hive = twin_world(seed)
    levers = twin_levers(twin_ready(H), hive, kinds)
    check(levers, "the twin world offers verbs to judge (%d: %s)" % (len(levers), [x[0] for x in levers][:12]))
    own, answer = [], []
    t = time.time()
    judged = moved = 0
    for label, did, verb, place, tab, span in levers:
        worse, log, _ = twin_check(H, hive, did, verb, place, tab, span, seed, hold_hive=True)
        if log and log[0] in ("not offered", "gone"):
            continue
        judged += 1
        if worse:
            own.append((label, log[:1], worse[:3]))
        worse2, log2, turns = twin_check(H, hive, did, verb, place, tab, span, seed, hold_hive=False)
        moved += bool(turns)
        if worse2:
            answer.append((label, log2[:1], worse2[:3]))
    check(judged and not own, "I-CARE (the verb's own effect, the hive's decisions held): %d verbs, each against its twin "
          "over its window (1-%d game hours) - no captive anywhere worse, never more held hours or women (%.1f s)%s"
          % (judged, 24 if FULL else 4, time.time() - t, "" if not own else " - %s" % own[:3]))
    if "dynamo" in kinds:
        got, who = needs_proof(H, hive, 4.0 * GH, seed)
        fields = sorted({w[1] for w in got})
        check(who is not None and "worst:thirst_need" in fields and "worst:thirst" not in fields
              and "end:thirst" not in fields,
              "I-CARE's own proof: a wheel freed under its walker is caught by the climb of her thirst, fed at the same "
              "level as her twin all the while (%s: %s)" % (who, got[:3]))
    if answer and not cantor_v2():
        print("PEND I-CARE (the hive's answer, the Cantor deciding): %d of %d verbs - %s: %s"
              % (len(answer), judged, HIVE_ANSWER_PENDING, answer[:6]), flush=True)
        PENDING.extend("I-CARE hive answer: %s %s" % (lab, w) for lab, _l, w in answer)
    else:
        check(not answer, "I-CARE (the hive's answer, the Cantor deciding; audit F1(2)): %d verbs, %d answered with "
              "another woman's turn - never more hours, more women or more harm in the hive than in its twin, no turn to "
              "a woman worse off than anyone there%s" % (judged, moved, "" if not answer else " - %s: %s"
                                                         % (HIVE_ANSWER_PENDING, answer[:4])))
    said = answer_proof(H, hive, 4.0 * GH, seed)
    check(said and not said["one for one"] and {"worst:held", "sum:held_h"} <= set(said["one besides"])
          and said["the most strained"] == ["past the worst-off:strain"],
          "... its own proof, by the hive's own hand: a freed loom's place given to a woman at rest is allowed, one more "
          "woman put in besides is caught, and so is the turn given to the most strained (%s)" % said)
    # FAILED decks (audit D3): a dark deck from the start of both twins, then the verbs on that deck's devices
    decks = (1, 2, 3) if FULL else (2,)
    for d in decks:
        Hd, hd = twin_world(seed + d)
        dark = darken(Hd, hd, d)
        check(dark, "deck %d goes dark by the ledger's own window before its verbs are judged" % d)
        if not dark:
            continue
        twin_ready(Hd)
        lv = [x for x in twin_levers(Hd, hd, kinds) if (hd["devices"].get(x[1]) or {}).get("deck", 1) == d]
        if not FULL:
            lv = lv[:6]
        bad, judged_d = [], 0
        for label, did, verb, place, tab, span in lv:
            worse, log, _ = twin_check(Hd, hd, did, verb, place, tab, span, seed, hold_hive=True)
            if log and log[0] in ("not offered", "gone"):
                continue
            judged_d += 1
            if worse:
                bad.append((label, log[:1], worse[:3]))
        check(not bad, "I-CARE with deck %d FAILED (dark from the start): %d verbs on its devices against their twins, "
              "the hive's decisions held - no captive worse (%s)" % (d, judged_d, bad[:3]))


# ====================================================================== S5: U-EXP
EXP_MEASURE = {
    "draw_ml": lambda a, b: max(0.0, a["blood"] - b["blood"]),
    "strain": lambda a, b: max(0.0, b["strain"] - a["strain"]),
    "hoarse": lambda a, b: max(0.0, b["hoarse"] - a["hoarse"]),
    "hush": lambda a, b: max(0.0, b["hush"] - a["hush"]),
    "bone": lambda a, b: max(0.0, a["bone"] - b["bone"]),
    "energy": lambda a, b: max(0.0, a["energy"] - b["energy"]),
    "thirst": lambda a, b: max(0.0, b["thirst"] - a["thirst"]),
    "hunger": lambda a, b: max(0.0, b["hunger"] - a["hunger"]),
}


def her_state(n):
    b, med = n.body, n.d.get("med") or {}
    return {"blood": float(b.blood), "strain": float(med.get("strain", 0.0) or 0.0),
            "hoarse": float(med.get("hoarse", 0.0) or 0.0), "hush": float(med.get("hush", 0.0) or 0.0),
            "bone": float(med.get("bone", getattr(b, "bone", 1.0)) or 0.0), "energy": float(b.energy),
            "thirst": float(b.thirst), "hunger": float(b.hunger)}


def u_exp(kind, seed):
    """Run the kind's procedure for a game hour on one woman (in the world) and compare with what its exposure
    projected at the start: [(component, projected, happened)] off by more than 10 % (or 0.01 absolute)."""
    W = Walker(kind, seed, witness=False)
    H, hive, dev = W.H, W.hive, W.dev
    nid = dev["occ"][0] if dev.get("occ") else None
    n = H.s.npcs.active.get(nid) if nid else None
    if n is None:
        return None, []
    k = DV.KINDS[kind]
    ah = n.d["ahold"]
    ah["end_t"] = H.now() + 4 * GH                      # (the session runs past the hour measured here)
    day, PM.GAME_DAY = PM.GAME_DAY, GH                  # (a kind says what it does up to her projected exit, at most a
    try:                                                # game day - panel.horizon_s, audit F4 -, or an hour of it: asked
        exp = P.exposure(H, hive, dev, 0, k)            # for the hour here, both say the same)
    finally:
        PM.GAME_DAY = day
    exp = {c: v for c, v in exp.items() if c in EXP_MEASURE and math.isfinite(v)}
    if not exp:
        return {}, []
    s0 = her_state(n)
    for _ in range(50):                                 # (a game hour, the kind's own tick a clock second at a time)
        H.s.clock.t += 1.0
        k.tick(H, hive, dev, 0, n, ah, 1.0, H.now())
    s1 = her_state(n)
    off = []
    for c, proj in exp.items():
        got = EXP_MEASURE[c](s0, s1)
        if abs(got - proj) > max(0.01, 0.10 * max(abs(proj), abs(got))):
            off.append((c, round(proj, 4), round(got, 4)))
    return exp, off


def sec_uexp(kinds):
    print("-- S5 U-EXP: a game hour of the procedure against what exposure projected (10 %% or 0.01)", flush=True)
    seen = []
    for kd in kinds:
        if kd in STANDINS:
            continue
        exp, off = u_exp(kd, run_seed(kd) ^ 0x1ee7)
        if exp is None:
            continue
        if not exp:
            seen.append((kd, "no components declared"))
            continue
        seen.append((kd, sorted(exp)))
        check(not off, "U-EXP: %s's exposure is honest over a game hour (%s)" % (kd, off or sorted(exp)))
    print("     live kinds: %s" % seen)

    # the oracle itself: an honest drawer passes, a lying one is caught
    class Honest(DV.Kind):
        kind = "tk_uexp_honest"
        slots = 1
        verbs = {"free": "release"}
        RATE = 2.0                                      # ml a clock second

        def tick(self, H, hive, dev, slot, n, ah, dtc, now):
            n.body.blood = max(0.0, n.body.blood - self.RATE * dtc)
            return []

        def exposure(self, H, hive, dev, slot, n, sm):
            # (what it draws over her horizon: the sooner of a game hour and her session's end)
            return {"draw_ml": self.RATE * min(GH, P.horizon_s(H, hive, dev, slot, self, n, sm))}

    class Liar(Honest):
        kind = "tk_uexp_liar"

        def exposure(self, H, hive, dev, slot, n, sm):
            return {"draw_ml": 0.3 * self.RATE * GH}
    for cls, want_ok in ((Honest, True), (Liar, False)):
        DV.KINDS[cls.kind] = cls()
        try:
            exp, off = u_exp(cls.kind, 11)
            check((not off) == want_ok, "U-EXP's own proof: the %s drawer %s (%s)"
                  % ("honest" if want_ok else "lying", "passes" if want_ok else "is caught", off or exp))
        finally:
            DV.KINDS.pop(cls.kind, None)


# ====================================================================== main
def main():
    errors.reset()
    TP = stand_ins()
    live = [k for k in KS.live_kinds() if k in DV.KINDS]
    kinds = [k for k in live if DV.KINDS[k].holds or P.compiled(k) is not None] + list(STANDINS)
    unknown = [k for k in ONLY if k not in DV.KINDS]
    if unknown:                                             # (never a run over nothing that says ALL OK)
        print("FAIL --kinds: no such device kind: %s" % unknown)
        return 2
    kinds = [k for k in kinds if not ONLY or k in ONLY] + [k for k in ONLY if k not in kinds]
    if ONLY:                                                # (S0's F-8 always proves itself on the stand-ins' two up-dials)
        ONLY.extend(k for k in F8_PROOF if k not in ONLY)
    print("fuzz: FUZZ_N=%d, %d steps a walk, kinds %s%s" % (FUZZ_N, STEPS, kinds, " (--full)" if FULL else ""),
          flush=True)
    print("seeds: %s" % {k: run_seed(k) for k in kinds + ["i-care"]}, flush=True)
    for name, fn, args in (("S0", sec_static, ()), ("S1", sec_walks, (kinds,)), ("S2", sec_prefix, (kinds,)),
                           ("S3", sec_dynamo_trap, ()), ("S4", sec_care, ([k for k in live if k in kinds],)),
                           ("S5", sec_uexp, (kinds,))):
        if name in SKIP or (name == "S3" and ONLY and "dynamo" not in ONLY):
            print("skip %s (asked)" % name)
            continue
        t = time.time()
        try:
            fn(*args)
        except Exception as e:
            import traceback
            traceback.print_exc()
            check(False, "%s ran (%s: %s)" % (name, type(e).__name__, e))
        print("     [%s %.1f s]" % (name, time.time() - t), flush=True)
    counts = errors.counts() if hasattr(errors, "counts") else {}
    check(not counts, "no error reported in the fuzz (%s)" % (counts,))
    dt = time.time() - T0
    if PENDING:
        print("%d PENDING (another package's, named above): %s" % (len(PENDING), PENDING[:6]))
    print("%s in %.1f s" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), dt))
    if not FULL and dt > 90.0:
        print("note: over the default budget of 90 s")
    for f in FAILS[:20]:
        print("  FAILED: " + f)
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
