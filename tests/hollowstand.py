"""The stand-in Hollow (plan.md WP-05): a session with no world, the real Devices and their index, a clock, a logger, the
real Logistics (trays and the hoard, no chunks loaded), people made by life/npc.make_npc, and a v2 hive grown from a
build_hive2 plan meta without its grid - tests/data/plan_meta_small.json (factory-gen's small labour hive, trimmed),
until MG1 brings hive_gen2 to the trunk.  Grown from wave 0's stand-in in tests/test_hollow_safety.py.  Imported by the
economy suite, the twin harness (tests/hivetwin.py), the harness tool (tools/hollow_economy.py) and later packages'
suites (their additions go in their own files).

    stand_h()                                 a stand-in H: H.s (clock, npcs, player far away, no world), H.devices,
                                              H.logi, H.hives, H.events - HollowManager's own helpers where they need
                                              nothing more (mark_taken, log, captives_of, pens, first_station, escaped)
    load_plan(path=None)                      the plan meta fixture
    trim_plan(plan)                           a build_hive2 plan as the fixture keeps it: PLAN_KEYS only, plain JSON
                                              (tuple keys as strings, tuples as lists, sets sorted)
    v2_hive(H, plan=None, hid="h1", at=(0, 60, 0), kinds=None)
                                              a v2 hive record from the plan (devices of the live kinds, as the game
                                              builds them - or of `kinds` - with their deck and hall; pens;
                                              economy.init_eco)
    v1_hive(H, hid="h1", doctrine="labor", **kw)   a v1 hive record (no "gen", no "eco"), the stand-in's own
    device(H, hive, kind, deck=1, slots=None, i=None, a=None)   one more device record (a stand-in kind's too)
    woman(H, nid, seed=1, age=30.0, sex="f", med=None)          a person (NPC) with her record and index mirror
    hold_out(H, hive, dev, n, slot=None)      held out of the world (put_record): None, or the refusal
    hold_in(H, hive, dev, n, slot=0)          held in the world, as the framework leaves her
    fill(H, hive, n, seed=1, kinds=None)      n women held out of the world in the first free places of `kinds`
    standin_kind(key, cls=None, **row)        a test kind: a KindSpec row (kindspec._K, leniently: live False) and a
                                              Kind registered in devices.KINDS; forget_kind(key) removes it
    run(H, hive, secs, dt=50.0, world_dt=1.0) the clock on: beat2.run every dt clock seconds, the held in the world
                                              updated every world_dt between beats

Python is run as PYTHONDONTWRITEBYTECODE=1 python3 -B (never -I); nothing here writes into the repository.
"""
import contextlib
import copy
import json
import os
import random
import statistics
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True

PLAN_PATH = os.path.join(ROOT, "tests", "data", "plan_meta_small.json")
# the keys of a build_hive2 plan the fixture keeps (the grid, the tiles, the routing and the stamping data dropped):
# what the stand-in, the economy and the later packages' stand-in suites read
PLAN_KEYS = ("alcoves", "box", "capacity", "counts", "d", "decks", "devices", "doctrine", "doors", "extent", "gate",
             "gen", "gullet", "gullets", "half", "nexus", "pad", "pens", "radius", "reserved", "seed", "size",
             "skinvat", "skirt", "stations", "tanks", "vaults", "w")


# ====================================================================== the command line
def kinds_asked(argv=None):
    """The kinds named on a suite's command line, `--kind <key>[,<key>]` (or --kinds, or with "="), in order; [] without
    the flag. The flag given with nothing after it, or with a key that is no kind of the Hollow's: the run stops with the reason,
    never one that checked nothing and says all is well."""
    argv = sys.argv[1:] if argv is None else argv
    out = []
    for i, a in enumerate(argv):
        flag, eq, val = a.partition("=")
        if flag in ("--kind", "--kinds"):
            val = val if eq else "".join(argv[i + 1:i + 2])
            out += [k for k in val.split(",") if k and k not in out]
            if not val or val.startswith("-"):
                sys.exit("%s needs a kind's key" % flag)
    if out:
        from sentient.hollow import kindspec as KS
        bad = [k for k in out if k not in KS.BLOCK_ORDER]
        if bad:
            sys.exit("--kind: no such kind: %s" % ", ".join(bad))
    return out


# ====================================================================== the clock
# a time bound in milliseconds of the processor, on a machine other suites run on too: Pace does a fixed piece of work (1500
# of 9000 scattered rows read: dicts, floats, bits, a sort - what a decision or a beat is made of, over as much memory)
# beside what is measured. A machine that is slower now is slower at that as well - measured: a decision takes 1.33 to 1.60
# times this work, whether the machine is quiet or runs five other suites - and the bound goes with it: a slow machine never
# fails a bound, slow code does. PACE_MS: the work on the quiet machine the bounds were set on.
PACE_MS = 1.8
_ROWS, _AT = [], [0]


def _fixed_work():
    if not _ROWS:
        rng = random.Random(3)
        _ROWS.extend({"k": "k%d" % i, "v": float(i), "st": {"a": i, "b": [i, i + 1]}, "need": {"n%d" % j: rng.random() for j in range(6)},
                      "m": 1 << (i % 60)} for i in range(9000))
        rng.shuffle(_ROWS)
    s = _AT[0]
    _AT[0] = (s + 1500) % 9000
    m, best = 0, []
    for d in _ROWS[s:s + 1500]:
        x, q = 0.0, d["need"]
        for k in ("n0", "n2", "n4"):
            v = q.get(k, 0.0)
            x += v * 0.5 if v < 0.7 else 0.1
        m |= d["m"] & (m ^ 0xffff)
        a = d["st"]["a"]
        if x > 0.3 and a & 3:
            best.append((x, a))
    best.sort()
    return best[-1]


class Pace:
    """tick() between the things measured (about two milliseconds each); quiet(ms): milliseconds measured among those
    ticks as the quiet machine would have taken them; slow(): how many times slower than it this one is, never under 1;
    bound(ms): a limit for something measured beside few ticks (a whole suite), as it stands on this machine now."""

    def __init__(self, ticks=0):
        self.ms = []
        _fixed_work()                                  # (its rows made, outside any clock)
        self.tick(ticks)

    def tick(self, n=1):
        for _ in range(n):
            c0 = time.process_time()
            _fixed_work()
            self.ms.append((time.process_time() - c0) * 1000.0)

    def quiet(self, ms):
        return ms * PACE_MS / max(1e-6, statistics.median(self.ms))

    def slow(self):
        return max(1.0, statistics.median(self.ms) / PACE_MS) if self.ms else 1.0

    def bound(self, ms):
        return ms * self.slow()

    def worst(self):
        """... at the slowest tenth of its ticks: for a maximum, which a stray pause of a busy machine lifts as it does these."""
        return max(1.0, sorted(self.ms)[-max(1, len(self.ms) // 10)] / PACE_MS) if self.ms else 1.0


class SuiteClock:
    """A suite's own time: made as it starts, judged as it ends - the processor's seconds, as a quiet machine would have
    spent them (its children's too - Node, a second interpreter - where asked)."""

    def __init__(self):
        self.pace, self.t0, self.c0, self.k0 = Pace(8), time.time(), time.process_time(), self.kids()

    @staticmethod
    def kids():
        t = os.times()                                 # (the children that have ended and were waited for)
        return t.children_user + t.children_system

    def judge(self, check, limit, what="the suite", extra=0.0, children=False):
        dt, dc = time.time() - self.t0, time.process_time() - self.c0 - extra
        if children:
            dc += self.kids() - self.k0
        self.pace.tick(8)
        return check(dc < self.pace.bound(limit), "%s ran in %.2f s of the processor (< %g s on a quiet machine, this one %.2f times as "
                     "slow; %.2f s by the clock on the wall)" % (what, dc, limit, self.pace.slow(), dt))


# the same for what a suite runs in Node: its script has /*NODE_PACE*/ where these belong; cpu() in milliseconds, slowOf([yard(), ...])
NODE_PACE = r"""// the processor's milliseconds, not the wall's; and a fixed piece of arithmetic beside what is measured: a machine other
// suites run on is slower at both, and a bound goes with it (as Pace does for the server's suites)
const cpu = () => { const u = process.cpuUsage(); return (u.user + u.system) / 1000; };
const YA = new Float64Array(64).map((_, i) => 0.1 + i / 64);
const yard = () => { const t0 = cpu(); for (let r = 0; r < 12000; r++) YA[r & 63] = 0.5 + Math.sin(YA[(r * 7) & 63] + r) * 0.4; return cpu() - t0; };
const slowOf = (yt) => { yt.sort((a, b) => a - b); return Math.max(1, +(yt[yt.length >> 1] / YARD_MS).toFixed(2)); };
const YARD_MS = 0.25;                       // the middle of yard()'s times on a quiet machine
"""


# ====================================================================== the session
class App:
    def __init__(self):
        self.sent = []

    def broadcast(self, m):
        self.sent.append(m)
        if len(self.sent) > 400:
            del self.sent[:200]


class Clock:
    def __init__(self, t=5000.0):
        self.t = t
        self.scale = 1.0


class Inv:
    def __init__(self):
        self.slots = []

    def add(self, item):
        self.slots.append(dict(item))
        return None


class PBody:
    alive = True


class Player:
    def __init__(self, pos=(4000.5, 61.0, 4000.5)):
        self.id = "p"
        self.pos = list(pos)                    # (far from every stand-in hive: its beat is a far one)
        self.body = PBody()
        self.inv = Inv()


class World:
    """Nothing loaded: devices push nothing, the vaults take nothing (the hoard keeps it all)."""
    def get(self, x, y, z):
        return None

    def get_meta(self, x, y, z):
        return 0

    def get_tile(self, x, y, z):
        return None

    def update_tile(self, *a, **kw):
        return False


class Entities:
    def near(self, *a, **kw):
        return []

    def drop(self, *a, **kw):
        return None

    def remove(self, *a, **kw):
        return None


class NPCs:
    def __init__(self):
        self.active, self.index, self.records = {}, {}, {}
        self.brains, self.engaged = {}, {}
        self.rng = random.Random(1)
        self.said = []

    def load_record(self, nid):
        if nid in self.active:
            return self.active[nid].d
        r = self.records.get(nid)
        return json.loads(json.dumps(r)) if r is not None else None

    def _write(self, d):
        self.records[d["id"]] = json.loads(json.dumps(d))

    def _note_loose(self, nid, pos):
        pass

    def sync_record(self, n):
        pass

    def _death(self, n, cause):
        n.state = "dead"
        n.body.alive = False
        n.body.cause_of_death = cause

    def say(self, n, text):
        self.said.append((n.id, text))

    def shout(self, n, text, kind="shout"):
        self.said.append((n.id, text))

    def hear_noise(self, *a, **kw):
        pass

    def name_of(self, nid):
        return (self.index.get(nid) or {}).get("name", nid)

    def _need_ctx(self, n):
        return {}

    def _perceive(self, n, now):
        pass

    def _feel(self, n, ev, now):
        pass


class S:
    def __init__(self):
        self.app = App()
        self.clock = Clock()
        self.npcs = NPCs()
        self.player = Player()
        self.world = World()
        self.entities = Entities()
        self.chunk_hooks = []
        self.tick_n = 0
        self.view_distance = 7
        self.sent = []
        self.pushed_inv = 0
        self.seed = 77
        self.meta = {}
        self.town_by_id = {}

    def send(self, conn, m):
        self.sent.append((conn, m))

    def push_inventory(self, conn=None):
        self.pushed_inv += 1

    def notify(self, *a, **kw):
        pass


def _manager_class():
    from sentient.hollow.manager import HollowManager
    from sentient.hollow import devices as D
    from sentient.hollow.logistics import Logistics

    class StandH:
        """The hive's manager as the devices, the economy and the v1 Cantor see it - nothing of the world."""
        mark_taken = HollowManager.mark_taken
        unhook = HollowManager.unhook
        log = HollowManager.log
        units_of = HollowManager.units_of
        captives_of = HollowManager.captives_of
        hive_of = HollowManager.hive_of
        capacity_of = HollowManager.capacity_of
        pen_capacity = HollowManager.pen_capacity
        pen_for = HollowManager.pen_for
        pen_put_record = HollowManager.pen_put_record
        pen_of = HollowManager.pen_of
        first_station = HollowManager.first_station
        escaped = HollowManager.escaped
        intake_record = HollowManager.intake_record

        def __init__(self):
            self.s = S()
            self.s.hollow = self
            self.hives = {}
            self.events = []
            self.freed = []
            self.watch = None
            self.ships = None
            self.devices = D.Devices(self)
            self.logi = Logistics(self)

        def now(self):
            return self.s.clock.t

        def name_of(self, nid):
            return self.s.npcs.name_of(nid)

        def strip(self, n, by=None, why="contact", hive=None):
            return 0

        def strip_record(self, rec):
            return [], 0.0

        def deposit(self, hive, items, money=0.0, why="haul"):
            self.logi.store(hive, items)

        def on_freed(self, hive, nid, by, dev=None):
            self.freed.append((nid, by))

        def town(self, tid):
            return None
    return StandH


def stand_h():
    """A stand-in H (see the module's docstring)."""
    return _manager_class()()


# ====================================================================== the hive
def load_plan(path=None):
    """The plan meta fixture (a build_hive2 plan without its grid, trimmed): a fresh copy every call."""
    with open(path or PLAN_PATH) as f:
        return json.load(f)


def _plain(x):
    if isinstance(x, dict):
        return {k if isinstance(k, str) else str(k): _plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_plain(v) for v in x]
    if isinstance(x, (set, frozenset)):
        return sorted((_plain(v) for v in x), key=repr)
    if x is None or isinstance(x, (bool, int, str)):
        return x
    if isinstance(x, float):
        return x if x == x and x not in (float("inf"), float("-inf")) else None
    return str(x)


def trim_plan(plan):
    """A build_hive2 plan as the fixture keeps it: only PLAN_KEYS (its grid, tiles and columns - dicts keyed by tuples -
    and the routing data dropped), as plain JSON (keys strings, tuples lists, sets sorted), so it saves, loads and
    grows a stand-in hive exactly as tests/data/plan_meta_small.json does."""
    return json.loads(json.dumps(_plain({k: plan[k] for k in PLAN_KEYS if k in (plan or {})})))


def _base_record(hid, seed, doctrine, size, at):
    return {"id": hid, "name": "the stand-in hive %s" % hid, "seed": seed, "doctrine": doctrine, "size": size,
            "x": at[0], "y": at[1], "z": at[2], "rot": 0, "power": 1.0, "lumen": 12, "alarm": 0.0, "reach": 0.6,
            "devices": {}, "units": [], "captives": [], "orders": [], "pens": [], "stands": [], "cantor": None,
            "stats": {"gems": 0, "geodes": 0, "parts": 0, "taken": 0, "freed": 0}, "lures": {}, "faces": 0, "known": {},
            "known_places": {}, "missions": [], "a": {}, "money": 0.0}


def v2_hive(H, plan=None, hid="h1", at=(0, 60, 0), kinds=None):
    """A v2 hive record from a plan meta: devices of the kinds a hive builds (the live ones, as manager._record2 takes them,
    and this process's stand-ins) - or of `kinds`, live or not -, each with its deck and hall from its spec (ECONOMY
    1.3), the pens, the vaults; economy.init_eco.  Indexed in H.devices."""
    from sentient.hollow import devices as D
    from sentient.hollow import economy as ECO
    from sentient.hollow import kindspec as KS
    plan = plan if plan is not None else load_plan()
    ox, oy, oz = at

    def to_world(x, y, z):
        return x + ox, y + oy, z + oz
    hive = _base_record(hid, int(plan.get("seed", 7)), plan.get("doctrine", "labor"), plan.get("size", "small"), at)
    want = set(kinds) if kinds is not None else None
    for spec in plan.get("devices") or ():
        k = spec.get("kind")
        if k in ("pen", "stand") or k not in D.KINDS or not (k in want if want is not None else KS.live(k) or k in _SAVED):
            continue
        dev = H.devices.make(hive, spec, to_world, 0)
        dev["deck"] = int(spec.get("deck", 1))
        dev["hall"] = spec.get("hall") or spec.get("room")
        hive["devices"][dev["id"]] = dev
    for pen in plan.get("pens") or ():
        hive["pens"].append({"id": "%s:%s" % (hid, pen.get("id")), "deck": int(pen.get("deck", 1)),
                             "cells": [list(to_world(*c)) for c in pen.get("cells") or ()],
                             "door": list(to_world(*pen["door"])) if pen.get("door") else None,
                             "surface": bool(pen.get("surface")), "occ": []})
    hive["a"]["vaults"] = [list(to_world(*c)) for c in plan.get("vaults") or ()]
    hive["a"]["gullet"] = list(to_world(*plan["gullet"])) if plan.get("gullet") else None
    hive["a"]["belts"] = []
    ECO.init_eco(hive, plan, now=H.now())
    H.hives[hid] = hive
    H.devices.index_hive(hive)
    return hive


def first_kinds():
    """The fourteen the Hollow began with (a row of generator 1).  A suite that proves a mechanism on a hive of a known make
    asks v2_hive for these: what the factory's machines add to a hive - pneuma of a Lung, a Relay's nerve, the Heart's flow -
    is then not in its sums, however many of them are live."""
    from sentient.hollow import kindspec as KS
    return tuple(k for k in KS.BLOCK_ORDER if 1 in KS.SPECS[k]["gen"])


@contextlib.contextmanager
def lives(on=()):
    """Within: the fourteen and the factory kinds `on` are live, whatever the registry says today - a hive neither plans nor
    grows another."""
    from sentient.hollow import kindspec as KS
    first = set(first_kinds())
    saved = {k: r for k, r in KS.SPECS.items() if k not in first and k not in _SAVED}
    try:
        for k, r in saved.items():
            if r["live"] != (k in on):
                KS.SPECS[k] = dict(r, live=k in on)
        yield
    finally:
        for k, r in saved.items():
            if k in KS.SPECS:
                KS.SPECS[k] = r


def v1_hive(H, hid="h1", doctrine="labor", size="small", at=(0, 60, 0), **kw):
    """A v1 hive record (no "gen", no "eco"): the stand-in's own, its devices added with device()."""
    hive = _base_record(hid, 77, doctrine, size, at)
    hive.update(kw)
    H.hives[hid] = hive
    H.devices.index_hive(hive)
    return hive


_SEQ = [0]


def device(H, hive, kind, deck=1, slots=None, i=None, a=None, **extra):
    """One more device record (any kind with a Kind in devices.KINDS, a stand-in kind's included): its deck and hall."""
    from sentient.hollow import devices as D
    k = D.KINDS.get(kind)
    if i is None:
        _SEQ[0] += 1
        i = _SEQ[0]
    a = list(a) if a else [hive["x"] + 3 * (i % 40), hive["y"] - 14 - 11 * (max(1, deck) - 1), hive["z"] + 3 * (i // 40)]
    n = int(slots if slots is not None else (k.slots if k is not None else 1))
    dev = {"id": "%s:%s:%d" % (hive["id"], kind, i), "kind": kind, "a": a, "f": 0, "stand": [a[0], a[1], a[2] - 1],
           "room": "hall", "hall": "hall", "slots": n, "occ": [None] * n, "cfg": {}, "st": {}, "on": True, "v": 1,
           "out": 0, "t": round(H.now(), 1), "deck": deck}
    if k is not None:
        dev["st"] = k.st0(dev)
        dev["body"] = [[a[0] + 0.5, a[1] + 0.06, a[2] + 0.5, 0.0] for _ in range(n)]
    dev.update(extra)
    hive["devices"][dev["id"]] = dev
    H.devices.index_hive(hive)
    return dev


# ====================================================================== people
def woman(H, nid, seed=1, age=30.0, sex="f", med=None):
    """A person (life/npc.make_npc), her record written and her index mirror made (alive, out of the world until held
    in it).  Returns the NPC."""
    from sentient.life.npc import make_npc, NPC
    d = make_npc(random.Random(seed), nid, None, None, sex=sex, age=age)
    d["med"] = {"plasma": 0.0, "bone": 1.0, "hush": 0.0, "strain": 0.0, "hoarse": 0.0, "memgap": [], "mark": None}
    if med:
        d["med"].update(med)
    n = NPC(d)
    n.state = "active"
    n.next_perceive = 1e18                     # (held still: the stand-in perceives nothing)
    H.s.npcs.index[nid] = {"id": nid, "name": d["name"], "first": d["first"], "sex": d["sex"], "age": d["age"],
                           "alive": True, "med": dict(d["med"]), "pos": [0.5, 60.0, 0.5]}
    H.s.npcs._write(d)
    H.s.npcs._people = getattr(H.s.npcs, "_people", {})
    H.s.npcs._people[nid] = n
    return n


def npc_of(H, nid):
    return H.s.npcs.active.get(nid) or getattr(H.s.npcs, "_people", {}).get(nid)


def hold_out(H, hive, dev, n, slot=None):
    """Held out of the world (put_record's way: her record and the index).  None, or the refusal."""
    nid = n if isinstance(n, str) else n.id
    H.s.npcs.active.pop(nid, None)
    if not isinstance(n, str):
        H.s.npcs._write(n.d)
    return H.devices.put_record(nid, dev["id"], slot, by="a1", how="keeper")


def hold_in(H, hive, dev, n, slot=0):
    """Held in the world, as the framework leaves her (record, device, index): returns her hold record."""
    now = H.now()
    n.d["ahold"] = {"dev": dev["id"], "kind": dev["kind"], "slot": slot, "by": "a1", "hive": hive["id"],
                    "t": round(now, 1), "last": round(now, 1), "how": "keeper",
                    "at": [dev["a"][0] + 0.5, dev["a"][1] + 0.06, dev["a"][2] + 0.5], "yaw": 0.0, "m": "enter"}
    tk = {"hive": hive["id"], "stage": "held", "mark": None, "t": now - 2400.0}
    n.d["taken"] = tk
    dev["occ"][slot] = n.id
    H.s.npcs.active[n.id] = n
    sm = H.s.npcs.index[n.id]
    sm.update({"ax": "captive", "pinned": True, "taken": dict(tk, dev=dev["id"], slot=slot)})
    if n.id not in hive["captives"]:
        hive["captives"].append(n.id)
    return n.d["ahold"]


FILL_ORDER = ("berth", "cradle", "frame", "loom", "cocoon", "organ", "memory", "echo", "dynamo")


def fill(H, hive, n, seed=1, kinds=None, prefix="w"):
    """n women (seeded, adult) held out of the world in the first free places of `kinds` (FILL_ORDER), the rest in the
    pens.  Returns their ids."""
    rng = random.Random(seed)
    order = tuple(kinds) if kinds else FILL_ORDER
    out = []
    for i in range(n):
        nid = "%s%d" % (prefix, i)
        w = woman(H, nid, seed=rng.randrange(1 << 30), age=rng.uniform(19.0, 48.0))
        placed = False
        for kind in order:
            for dev in sorted(H.devices.devices_of(hive, kind), key=lambda d: d["id"]):
                if H.devices.free_slot(dev) is not None and hold_out(H, hive, dev, w) is None:
                    placed = True
                    break
            if placed:
                break
        if not placed:
            pen = H.pen_for(hive)
            if pen is not None:
                H.mark_taken(H.s.npcs.records[nid], hive, "a1", how="raid", stage="pen")
                H.pen_put_record(hive, pen, nid)
        out.append(nid)
    return out


# ====================================================================== stand-in kinds
_BLOCK_ID = [900]
_SAVED = {}                                     # key -> (the row, the Kind) a stand-in replaced (forget_kind puts them back)


def standin_kind(key, cls=None, **row):
    """A test kind for this process: its KindSpec row through kindspec._K (live False: validated leniently; the economy
    reads any row a device names) and a Kind in devices.KINDS (cls, or a plain one with the row's slots and pose).
    Returns the row."""
    from sentient.hollow import kindspec as KS
    from sentient.hollow import devices as D
    _BLOCK_ID[0] += 1
    holds = bool(row.get("holds", (row.get("slots", 1) or 0) > 0))
    fields = dict(key=key, name="Stand-in %s" % key, noun="the %s" % key, describe="A stand-in kind for a test.",
                  gen=(2,), tier="A", module="dev_%s" % key, deck=(1,), hall=("hall",),
                  block={"id": _BLOCK_ID[0], "label": "Stand-in %s %d" % (key, _BLOCK_ID[0]), "shape": "cube",
                         "rgb": (40, 40, 40), "light": 4},
                  slots=1 if holds else 0, holds=holds, capacity=holds, pose=key if holds else None, st={})
    fields.update(row)
    if not fields.get("holds"):
        fields["capacity"] = False
    spec = KS._K(**fields)
    if key not in _SAVED:
        _SAVED[key] = (KS.SPECS.get(key), D.KINDS.get(key))
    KS.SPECS[key] = spec
    if cls is None:
        attrs = {"kind": key, "slots": spec["slots"], "pose": spec["pose"] or key, "holds": spec["holds"],
                 "capacity": spec["capacity"], "needs_power": spec["needs_power"], "draw": 0.0,
                 "verbs": dict(spec["verbs"]) or {"free": "release"}, "recovery": bool(spec.get("recovery")),
                 "stasis": bool((spec.get("body") or {}).get("stasis"))}
        cls = type("Standin_%s" % key, (D.Kind,), attrs)
    else:
        cls.kind = key
    D.register(cls)
    return spec


def forget_kind(key):
    """A stand-in kind removed - and whatever row or Kind it replaced put back."""
    from sentient.hollow import kindspec as KS
    from sentient.hollow import devices as D
    row, kind = _SAVED.pop(key, (None, None))
    if row is not None:
        KS.SPECS[key] = row
    else:
        KS.SPECS.pop(key, None)
    if kind is not None:
        D.KINDS[key] = kind
    else:
        D.KINDS.pop(key, None)


# ====================================================================== the clock
def run(H, hive, secs, dt=50.0, world_dt=1.0, beat=None):
    """The clock on for secs clock seconds: beat2.run every dt (or `beat`(H, hive, dtc, now)), and between beats every
    held woman in the world updated (Devices.update_held) every world_dt."""
    from sentient.hollow import beat2
    beat = beat or beat2.run
    left = float(secs)
    while left > 1e-9:
        step = min(dt, left)
        inw = [nid for nid in H.s.npcs.active if (H.s.npcs.active[nid].d.get("ahold") or {}).get("hive") == hive["id"]]
        if inw and world_dt:
            t = 0.0
            while t < step - 1e-9:
                w = min(world_dt, step - t)
                H.s.tick_n += 1
                H.s.clock.t += w
                for nid in inw:
                    n = H.s.npcs.active.get(nid)
                    if n is not None and n.d.get("ahold"):
                        H.devices.update_held(n, w, w / 50.0, H.now())
                t += w
        else:
            H.s.clock.t += step
            H.s.tick_n += 1
        beat(H, hive, step, H.now())
        left -= step


def clone(H):
    """A deep copy of a stand-in world (the twin harness)."""
    return copy.deepcopy(H)
