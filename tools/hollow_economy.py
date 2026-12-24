"""The factory's balance harness (economy_minds.md 10; plan.md WP-29, on WP-05's skeleton): a headless v2 hive run for
game days on the real registry and on the game's own code that runs out of the world, read against ECONOMY 10.2's targets
- the tuning instrument of every device wave (plan 2.0, "the wave's harness rule") and of the integration (WP-Z1).

    PYTHONDONTWRITEBYTECODE=1 python3 -B tools/hollow_economy.py --size large --doctrine labor --days 30 --seed 3 \\
            --out /tmp/.../eco [--scenario steady|decline|surge|blackout:3|no_heart|sabotage:<kind>:<effect>:<day>|wounds|all]
            [--dt 50] [--rule auto|wave|full|short] [--as-live KINDS|wave1..wave6|all] [--tier far|remote]
            [--legs estimate|router] [--no-h13] [--no-twin] [--strict] [--plain]
    ... --wave 1 --out /tmp/.../eco [--days 10] [--seeds 3] [--jobs 1] [--force]
    ... --matrix --out /tmp/.../eco [--sizes a,b] [--doctrines a,b] [--seeds 1,2,3] [--scenarios steady,decline|all]
            [--days 30] [--h13] [--jobs 1] [--force]

WHAT RUNS.  The plan of a hive as the generator lays it, founded by the manager's own prefill (0.38-0.45 of its places, a
surge's 0.60) with real women and crew, in a world with nothing in it but four towns of women to take; then a beat every
--dt clock seconds as the game's loop makes them for a hive nobody is near: beat2.run (the ledger, the Cantor's decisions,
the moves, growth and wear, the missions, the background's hours) and the logistics after it.  Nothing is stood in for
but the world, the clock and - with --legs estimate - the router's leg times; what the tool listens to it never changes.
The dice are seeded: the same arguments make the same run, to the last figure, under any hash seed.

WHAT DECIDES.  Every number of 10.2 is measured and shown; a star marks those that decide under the rule:
    wave    the rule of a wave (plan 2.0): no dead end, H1's debts, H5 (no deck dark, letting go <= 1 %), H7, H12, H13, the
            scenario's own cascade - what a factory with half its kinds must already keep
    full    every target (WP-Z1); auto is this once all 33 kinds are live, a wave's until then
    short   tests/test_hollow_balance.py's: a run of days, too short for shares of a month
--wave N is all of a wave's rule in one table, what its closer runs (WP-Dn.Z): a labour and a harvest hive of every size
with their step runs, the wave's own scenarios in a small and a large one; it exits 1 when a check that decides is short.
A line no live kind makes must stand on its founding value and nobody may ask for it (H6.founding); a stock whose later
user is not live yet is told apart (H2.wait, "who will use it is not live yet").  E0 counts the errors the game's code
reported, D0 the dead ends of the live kinds' graph.  H13 runs a steady cell again, at its own step and at 20 s, with other
dice: twice each, and five times when something seems apart then - so that chance alone calls nobody's machine unsteady.

THE PAGE.  The hours as small bars (a bank's and a line's worst in each mark, a stock's mean), what was made, used and
spilled a game hour, the moves and why they were made, the machines wanted that stood empty and the gate that kept the
women out of each, the missions; then every check that is short with its number, its bound, the first moment it went wrong
and what stood behind it then; the checks that are met; what went wrong first; and what changed against the run of the
same cell it replaces in --out - so: change a number, run again, read the last line.

THE FILES, never inside a repository: <out>/eco_<size>_<doctrine>_<seed>_<scenario>.json (everything but the hours: each
check with its value, bound, pass, first moment and why), .csv (a row a game hour: the banks and bands, every line, stock
and debt, the women by kind, the moves wanted and made, the orders and their age), .txt (the page).  A matrix adds
matrix.txt (a line a cell, the worst cell of every check) and matrix.json, and keeps the cells it finds made by the same
code with the same arguments: a stopped one goes on where it was.

THE SCENARIOS of 10.4 pull their lever on its day through the game's own ways (a verb's effects from the kind's own row,
cantor.heart_stop, a bank emptied, women gone) and are read for the cascade they must show (S.*), and against a twin: the
same hive with the same dice and no lever - over the effect's hours neither the hive's planned held hours nor any
woman's own may rise above the twin's (audit F1(2)).  The day a lever falls on is stepped finely, so that a cut of an hour
is seen whole.  wounds is the audit's F1(6): the hive's fighters mend for a day, and its ichor target must not rise for
it.  One whose kind is not live is skipped, and says so.

LATE (H9.late) are the hours a woman due out in a rush lost because no mover was free - not those she waited for a place
to go to, or was past moving. LOOSE (H12.loose) are the women set down beside their machines because their session was
long over and nobody had come (audit F3): the page draws them, counts those taken up again, and names the first who
stood a day in the halls. TORN (H12.mend) are the machines that wore through or broke and stand so because a part to
mend them with is not there: with nobody live who makes it a hive lives on what it was founded with, and falls still
when that is gone. GROUNDED (H10.grounded) are the missions a hive planned and gave up after a day of waiting for a dose
at home. A machine a shift's roster staffs tells what kept the women out of it at each change of the shift, one the
wants staff at each decision.

--as-live KINDS runs kinds that are not live yet on their registry rows alone (what they make and eat, their places,
entry, power; wave2: those of the first two waves), the gaps their builders have still to fill - her session, its gate,
its exits, its rates - as the designs have them (tests/data/registry47_model.json): the balance a wave will leave, before
its devices are written.  It is not the game as it is, and says so."""
import argparse
import contextlib
import copy
import csv
import hashlib
import json
import math
import os
import pickle
import random
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import hollowstand as HS                                    # noqa: E402

SIZES = ("small", "medium", "large")
DOCTRINES = ("harvest", "labor", "archive", "transport", "choir")
GH, DAY = 50.0, 1200.0                  # clock seconds a game hour, a game day (day 0 begins at 06:00)
CREW = {                                # ECONOMY 6.4's crews
    "small": {"cantor": 1, "mask": 1, "pilot": 1, "seeker": 1, "reaper": 2, "keeper": 6, "wright": 5, "sentinel": 3,
              "drone": 4},
    "medium": {"cantor": 1, "mask": 2, "pilot": 1, "seeker": 2, "reaper": 3, "keeper": 9, "wright": 7, "sentinel": 5,
               "drone": 5},
    "large": {"cantor": 1, "mask": 3, "pilot": 2, "seeker": 2, "reaper": 4, "keeper": 12, "wright": 9, "sentinel": 7,
              "drone": 6}}
FILL = (0.38, 0.45)                     # the v2 prefill, a share of the capacity (10.1)
SURGE = 0.60
N_TOWNS, POOL = 4, 6                    # the towns round the hive and the women out of doors in each (refilled)
TIER_OFF = {"far": 850.0, "remote": 1600.0}     # the player this far past the hive's bounds (ships fly by time past 700)


# ====================================================================== paths and plans
def refuse_inside(path):
    """An --out inside the repository is refused (plan 5.4): the tool never writes there - its own checkout, nor any
    other git work tree (the main checkout, a worktree: any folder on the way up that holds a .git)."""
    out = os.path.realpath(os.path.abspath(path))
    root = os.path.realpath(ROOT)
    if os.path.commonpath([out, root]) == root:
        return True
    p = out
    while True:
        if os.path.exists(os.path.join(p, ".git")):
            return True
        up = os.path.dirname(p)
        if up == p:
            return False
        p = up


def plan_for(size, doctrine, seed, G=None):
    """The plan meta: build_hive2's (G: the generator module, hive_gen2) trimmed as the fixture is (hollowstand.trim_plan:
    its tuple-keyed grid, tiles and columns dropped, plain JSON) - or None, None."""
    if G is None:
        try:
            from sentient.hollow import hive_gen2 as G
        except Exception:
            return None, None
    return HS.trim_plan(G.build_hive2(seed, doctrine, size, blocks=False)), "build_hive2"


class _Sealed(BaseException):
    """The generator stopped where its halls are sealed (the builder is args[0])."""


LATER = {"seg_extra": dict, "spawn_by_deck": lambda: [[], [], [], []], "patrols": lambda: [[], [], [], []]}


def quick_plan(size, doctrine, seed):
    """The plan as the generator has it once its halls are sealed (hive_gen2.build up to Hive2.seal) - every device,
    alcove, pen, door, station, tank, vault, room and belt line, laid out by the generator's own _assemble; the passes
    after it (the lights, the walk through every cell, the people's spots, the tubes) are left out: a fifth of the
    time, and nothing a hive out of the world reads.  Its radius is taken from the devices' and stations' places
    instead of the walk's cells.  The whole plan when the generator has no such step any more."""
    from sentient.hollow import hive_gen2 as G
    try:
        real = G.HB.Hive2.seal
    except AttributeError:
        return G.build_hive2(seed, doctrine, size, blocks=False), "build_hive2"

    def stop(h, *a, **kw):
        raise _Sealed(h)
    G.HB.Hive2.seal = stop
    t0 = time.time()
    try:
        G.build(seed, doctrine, size)
        return G.build_hive2(seed, doctrine, size, blocks=False), "build_hive2"
    except _Sealed as e:
        h = e.args[0]
    finally:
        G.HB.Hive2.seal = real
    for k in ("seg_extra", "segments", "portals", "links", "tubes", "zones", "posts", "patrols", "spawn_by_deck"):
        if not hasattr(h, k):
            setattr(h, k, LATER.get(k, list)())
    cells = [tuple(d["stand"]) for d in h.devices if d.get("stand")]
    cells += [tuple(st["stand"]) for st in h.stations if st.get("stand")]
    return G._assemble(h, cells, False, t0), "build_hive2 up to the sealed halls"


_PLANS = {}


def plan_of(size, doctrine, seed, legs="estimate"):
    """A cell's plan, its own copy: (plan, where it came from).  The last few are kept - H13's runs, the scenarios of a
    cell and its other seeds of dice stand on the same one, and making it is a third of a short run."""
    from sentient.hollow import hive_gen2 as G, kindspec as KS
    key = (size, doctrine, seed, legs == "router", KS.live_kinds())
    if key not in _PLANS:
        got = ((G.build_hive2(seed, doctrine, size, blocks=False), "build_hive2 (its graph routes the legs)")
               if legs == "router" else quick_plan(size, doctrine, seed))
        while len(_PLANS) >= 8:
            del _PLANS[next(iter(_PLANS))]
        _PLANS[key] = pickle.dumps(got, pickle.HIGHEST_PROTOCOL)
    return pickle.loads(_PLANS[key])


DESIGN = os.path.join(ROOT, "tests", "data", "registry47_model.json")    # the 47 kinds' rows as designed (the allocator's suite)
GAPS = ("session", "entry", "exit", "stops", "fit", "recovery", "med")   # what a stub's row leaves to its builder


def _design_gaps(kind):
    """{field: value} of what a stub's row leaves out - her session, its gate, its exits, its rates - as the designs have
    it (integration 2.1-2.3, economy_minds R1-R8), through the registry's own checks; {} for a kind they do not name, and
    for one whose builder has written her session (then an empty field says nothing is there, not that it is missing)."""
    from sentient.hollow import kindspec as KS
    if not _MODEL:
        with open(DESIGN, encoding="utf-8") as f:
            _MODEL.update(json.load(f)["kinds"])
    row, d = KS.SPECS[kind], _MODEL.get(kind) or {}
    if row["session"]:
        return {}
    return {f: KS.FIELDS[f][1]("%s.%s (design)" % (kind, f), copy.deepcopy(d[f]), dict(row, **d)) for f in GAPS if d.get(f)
            and not row[f]}


_MODEL = {}


def _row_work(H, hive, dev, dtc, now):
    """A stub at work by its row alone: what it makes for the bank, put there as every kind's own work() will (economy.
    made's contract; the lines, the cisterns and the power are the settle's, read from the row already)."""
    from sentient.hollow import economy as ECO, logistics as LG
    if ECO.running(dev):
        for res in (ECO.row(dev["kind"]) or {}).get("makes") or ():
            if res not in ECO.LINE0 and res not in ("power", "water"):
                q = ECO.made(H, hive, dev, res, dtc / GH)
                if q > 0:
                    LG.put(hive, res, q, dev)
    return False


def _row_bg(self, H, hive, dev, slot, nid, sm, dtc, now):
    """What a stub does to a woman out of the world, by its row's rates alone (med: a rate a game hour up to its cap; her
    body and her hold are not read out there).  Her session's end is the framework's (devices._session_bg)."""
    from sentient.hollow import kindspec as KS
    med = sm.setdefault("med", {})
    for what, r in KS.field(self.kind, "med", 2).items():
        if "." not in what:
            v, cap = float(med.get(what) or KS.MED_DEFAULTS.get(what) or 0.0), r.get("cap")
            to = v + r["in"] * dtc / GH
            if cap is not None:
                to = min(to, max(v, cap)) if r["in"] > 0 else max(to, min(v, cap))
            med[what] = round(min(1.0, max(0.0, to)), 4)


@contextlib.contextmanager
def as_live(kinds):
    """These kinds live while it lasts.  A stub's row has the design's own numbers for what it makes and eats, its places
    and its power; what it leaves to its builder - how long a session is, who may enter, who leaves, what an hour in it
    does to her - is read from the designs' own table (DESIGN), and its class works by its row: so the balance a wave will
    leave can be read, and its rows tuned, before its devices are written.  Whatever a builder has written is used as it
    is.  A run under it is no run of the game as it is: its result, its files' names and its page say so."""
    import types
    from sentient.hollow import devices as DV, kindspec as KS
    was = {k: KS.SPECS[k]["live"] for k in kinds}
    if was:
        DV.load_kinds()
    stubs = [k for k in was if not was[k]]
    gaps = {k: _design_gaps(k) for k in stubs}
    kept = {k: {f: KS.SPECS[k][f] for f in g} for k, g in gaps.items()}
    own = []                                            # (kind's instance, name): what is put on it for the while
    try:
        for k in stubs:
            KS.SPECS[k].update(gaps[k])
            c = DV.KINDS.get(k)
            if c is None:
                continue
            if type(c).work is DV.Kind.work:
                c.work = _row_work
                own.append((c, "work"))
            if getattr(type(c).bg, "__wrapped__", type(c).bg) is DV.Kind.bg:
                c.bg = types.MethodType(DV._session_bg(_row_bg), c)
                own.append((c, "bg"))
            if "recovery" in gaps[k]:                   # (a class keeps a copy of its row: dev_basic.from_spec)
                c.recovery = gaps[k]["recovery"]
                own.append((c, "recovery"))
        for k in was:
            KS.SPECS[k]["live"] = True
        yield tuple(k for k in KS.BLOCK_ORDER if k in was and not was[k])
    finally:
        for c, name in own:
            delattr(c, name)
        for k, v in was.items():
            KS.SPECS[k]["live"] = v
        for k, fs in kept.items():
            KS.SPECS[k].update(fs)


# ====================================================================== the hive's world
class _NoDisk:
    """core.writer as the manager's constructor sees it here: there is no world folder to keep the tools API's key in."""
    def __getattr__(self, name):
        return lambda *a, **kw: None


class Patch:
    """Names of the game's modules replaced for a while, put back whatever happens."""
    def __init__(self):
        self.saved = []

    def set(self, obj, name, value):
        self.saved.append((obj, name, getattr(obj, name)))
        setattr(obj, name, value)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        while self.saved:
            obj, name, v = self.saved.pop()
            setattr(obj, name, v)
        return False


_CLOTHES = {}


def _wardrobe(real):
    """clothing.wardrobe_for as a founding of the harness asks for it: one wardrobe a sex and a people, chosen by the
    game once and given to all of them (half of what making a person costs; nobody sees them, nothing here reads it)."""
    def wardrobe_for(rng, sex, tags, profession, culture, *a, **kw):
        w = _CLOTHES.get((sex, culture))
        if w is None:
            w = _CLOTHES[(sex, culture)] = json.dumps(real(random.Random(1), sex, tags, profession, culture, *a, **kw))
        return json.loads(w)
    return wardrobe_for


_CLS = {}


def _classes():
    """The stand-in session's classes (made once, after the game's modules are there): the real HollowManager on a
    session with no world, no disk and no browser."""
    if _CLS:
        return _CLS
    from sentient.sim.clock import Clock
    from sentient.sim.npcs import NPCManager as N
    from sentient.hollow import manager as M

    class Registry(HS.NPCs):
        """Everyone's index, kept by the game's own code (new_id, the summary, the register, who is away from home); the
        records in memory as the JSON the game writes: what a save loses is lost here too."""
        new_id, _summary, _register, _note_loose = N.new_id, N._summary, N._register, N._note_loose
        now, is_night, entity_pos, entity_alive = N.now, N.is_night, N.entity_pos, N.entity_alive

        def __init__(self, s):
            super().__init__()
            self.s, self.next_id = s, 1
            self.by_town, self.convos, self.loose, self.displayed, self.captives = {}, {}, set(), set(), set()

        def _write(self, d):
            dd = dict(d)
            dd.pop("phen", None)                        # (worked out of the genome again on load: as NPCManager._write)
            self.records[d["id"]] = json.dumps(dd)

        def load_record(self, nid):
            if nid in self.active:
                return self.active[nid].d
            r = self.records.get(nid)
            return json.loads(r) if r is not None else None

    class Director:
        def __init__(self):
            self.n = 0

        def post(self, *a, **kw):
            self.n += 1

    class Session(HS.S):
        def __init__(self, seed):
            super().__init__()
            self.seed, self.dir = seed, os.devnull       # (no folder: nothing is saved)
            self.running = False                        # (ticked by its caller: what founding spreads over ticks is done at once)
            self.clock = Clock(0.0)
            self.npcs = Registry(self)
            self.world.chunks, self.world.listeners = {}, []
            self.towns, self.town_by_id, self.creatures = [], {}, {}
            self.director, self.hist, self.explorers, self.wm = Director(), None, None, None
            self.meta = {"world_options": {"hollow": "sometimes"}}
            self.player.party, self.player.favorite_npc, self.player.leash = [], None, None

    class Hollow(M.HollowManager):
        """The game's manager as it is - founding, people, prefill, takings, the intake, growth, escapes - but for the
        blocks: nothing is loaded and nothing saved, so what a hive builds is only counted."""
        def __init__(self, s):
            with Patch() as p:
                p.set(M, "writer", _NoDisk())
                super().__init__(s)
            self.rolled = self.met = True
            self.blocks = 0

        def place_blocks(self, hive, writes, by=None):
            self.blocks += len(writes or ())
            return {"now": 0, "queued": 0, "stamp": len(writes or ())}

        def _stamp_more(self, hive, writes):
            pass

        def send_bud(self, hive, alcove_id, gr):
            return False
    _CLS.update(Registry=Registry, Session=Session, Hollow=Hollow)
    return _CLS


class World:
    """One hive and what stands round it: the manager H, the hive's record, the towns and their women, the player far
    away - founded by the game's own code (manager._new_record, _make_record, _people, _prefill; economy.init_eco until
    the founding calls it) with ECONOMY 6.4's crew and a prefill of `share` of the capacity."""

    def __init__(self, size, doctrine, seed, share, plan, tier="far", pool=POOL):
        from sentient.core.rng import hash64
        from sentient.hollow import economy as ECO, manager as M
        from sentient.life import npc as NP
        C = _classes()
        self.rng = random.Random(hash64(seed, "harness", size, doctrine))
        self.s = s = C["Session"](int(hash64(seed, "harness session") % 2000000000))
        self.H = H = s.hollow = C["Hollow"](s)
        self.share, self.pool = share, pool
        rot = self.rng.randrange(4)
        site = {"x": 0, "z": 0, "y": 64, "rot": rot, "hidden": True}
        self._towns(float(plan["half"]))
        hid = "h1"
        H.next_id["hive"] = 2
        hive = self.hive = H._new_record(hid, seed, doctrine, size, site, s.towns[0], "harness", 2)
        H.plans[hid] = plan
        H._make_record(hive, plan, 2)
        if not ECO.is_v2(hive):
            ECO.init_eco(hive, plan, now=H.now())
        H.hives[hid] = hive
        H.devices.index_hive(hive)
        with Patch() as p:
            p.set(M, "CREW", CREW)
            for name in ("PREFILL", "PREFILL2"):        # (a factory hive's own share, once the manager has one)
                if hasattr(M, name):
                    p.set(M, name, (share, share))
            p.set(NP.C, "wardrobe_for", _wardrobe(NP.C.wardrobe_for))
            H._people(hive, self.rng, s.towns[0])
            H._prefill(hive, self.rng, s.towns[0])
        self.cap = H.capacity_of(hive)
        self.women0 = list(hive["captives"])
        if len(self.women0) < 0.5 * share * self.cap:
            raise RuntimeError("the hive was founded with %d women in %d places, its prefill is %d" % (
                len(self.women0), self.cap, round(share * self.cap)))
        ex = hive["bounds"]
        s.player.pos = [ex[2] + 1.0 + TIER_OFF[tier], 65.0, (ex[1] + ex[3]) / 2.0]
        self.refill()

    def _towns(self, half):
        """The town the hive grew beside (110-260 blocks past its edge: site.py) and others down the roads."""
        rng = self.rng
        for i in range(N_TOWNS):
            r = rng.uniform(38.0, 60.0)
            d = half + r + (rng.uniform(110.0, 260.0) if i == 0 else rng.uniform(420.0, 1300.0))
            a = rng.uniform(0.0, math.tau)
            t = {"id": "t%d" % (i + 1), "name": ("Ashwell", "Birchford", "Coldmere", "Dunmoor")[i % 4], "x": int(d * math.cos(a)),
                 "z": int(d * math.sin(a)), "r": round(r, 1), "culture": "hearth", "destroyed": False, "type": "village"}
            self.s.towns.append(t)
            self.s.town_by_id[t["id"]] = t

    def refill(self):
        """Every town keeps `pool` women out of doors (the game's own travellers, adults): one taken is one more on the
        road tomorrow."""
        from sentient.hollow import units as U
        from sentient.life import npc as NP
        mgr = self.s.npcs
        for t in self.s.towns:
            free = [n for n in mgr.by_town.get(t["id"], ()) if not mgr.index[n].get("ax") and mgr.index[n].get("alive")]
            if len(free) >= self.pool:
                continue
            with Patch() as p:
                p.set(NP.C, "wardrobe_for", _wardrobe(NP.C.wardrobe_for))
                for _ in range(self.pool - len(free)):
                    nid = mgr.new_id()
                    d = U.make_traveller(self.rng, nid, t, None)
                    a, r = self.rng.uniform(0.0, math.tau), self.rng.uniform(0.0, t["r"])
                    d["pos"], d["state"] = [t["x"] + r * math.cos(a), 65.0, t["z"] + r * math.sin(a)], "background"
                    mgr._register(d)
                    mgr.index[nid].update({"pos": list(d["pos"]), "pos_valid": True})
                    mgr._write(d)

    def now(self):
        return self.s.clock.t

    def gone(self, nid, why="freed", away=False):
        """One of the hive's women gone from it: out of her device by the framework's own door, then free - away: out of
        this country too, where no mission finds her again."""
        self.H.devices.release_record(nid, why, by=self.s.player.id)
        self.H.escaped(nid, self.hive, why=why)
        if away:
            for t, ids in self.s.npcs.by_town.items():
                if nid in ids:
                    self.s.npcs.by_town[t] = type(ids)(x for x in ids if x != nid)


# ====================================================================== the scenarios (ECONOMY 10.4)
SCENARIOS = ("steady", "decline", "surge", "blackout:3", "no_heart", "sabotage:stepmill:jam:5", "sabotage:lung:still:5",
             "sabotage:inmost:bleed:5", "sabotage:galley:relief:5", "wounds")       # (wounds: the audit's F1(6), plan D4 and Z1)
FIGHTERS = ("sentinel", "reaper")
# 10.4's names are the designs' step-by-step levers (controls.md: "Still the lung" ends in valve3): the effect keys their
# last step has - read from the kind's own row where it names the line, these until it does
EFFECTS = {("lung", "still"): ("line_zero:pneuma:2", "line_zero:rhythm:2"), ("inmost", "bleed"): ("line_zero:flow:2",),
           ("galley", "relief"): ("line_zero:sap:1",), ("stepmill", "jam"): ("jam",)}
GONE_DAY, GONE_SHARE = 10.0, 0.25       # decline: a quarter of the women gone on day 10
AFTER_DAYS = 2.0                        # a lever waits for its own day when the run goes on this long after it
FINE = 10.0                             # clock s a beat while an effect of an hour or two lasts (Run.step)


class Scenario:
    """One of 10.4's scenarios by name: may it run on the kinds live today, what it does and when, what it must show."""

    def __init__(self, text, days):
        self.text = text = (text or "steady").strip()
        p = text.split(":")
        self.kind, self.days, self.dev, self.keys, self.deck, self.bad = p[0], float(days), None, (), None, None
        day = None
        if self.kind == "blackout" and len(p) <= 2:
            self.deck = int(p[1]) if len(p) == 2 and p[1].isdigit() else 3
            self.bad = None if self.deck in (1, 2, 3) else "a deck is 1, 2 or 3"
            day = 5.0
        elif self.kind == "sabotage" and len(p) >= 3:
            tail = len(p) > 3 and p[-1].replace(".", "", 1).isdigit()
            self.dev, self.eff = p[1], ":".join(p[2:-1] if tail else p[2:])
            day = float(p[-1]) if tail else 5.0
        elif self.kind == "no_heart" and len(p) == 1:
            self.dev, day = "inmost", 5.0
        elif self.kind == "wounds" and len(p) == 1:
            self.dev, day = "bellows", 5.0
        elif self.kind == "decline" and len(p) == 1:
            day = GONE_DAY
        elif text not in ("steady", "surge"):
            self.bad = "no such scenario (%s)" % ", ".join(SCENARIOS)
        # (a run too short for its day: a quarter of the way in - a third for the decline -, so that the answer is seen)
        self.at = None if day is None else DAY * (day if self.days >= day + AFTER_DAYS else min(
            day, self.days / (3.0 if self.kind == "decline" else 4.0)))
        self.done_t, self.note, self.end_t = None, None, None
        self.hurt, self.pace, self.cut = [], [], 0      # (wounds: who, and how fast they mended; no_heart: how many fell)

    def skip(self):
        """Why this scenario cannot run today (its kind is not live yet), or None."""
        from sentient.hollow import kindspec as KS
        if self.dev is None or self.bad:
            return None
        if not KS.live(self.dev):
            return "%s: %s is not live yet" % (self.text, _noun(self.dev))
        if self.kind == "sabotage":
            fx = KS.field(self.dev, "effects", 2) or {}
            if isinstance(fx.get(self.eff), str):
                ks = (fx[self.eff],)                    # (a verb of its row)
            else:                                       # (a lever of several steps, or an effect key as it is)
                ks = tuple(next((v for v in fx.values() if k.startswith("line_zero:") and v.startswith(
                    k.rsplit(":", 1)[0] + ":")), k) for k in EFFECTS.get((self.dev, self.eff), (self.eff,)))
            for k in ks:
                try:
                    KS.check_effect("sabotage", k)
                except ValueError:
                    self.bad = "%s has no effect %r (its row's: %s)" % (self.dev, self.eff, ", ".join(sorted(fx)) or "-")
                    return None
            self.keys = ks
        return None

    def due(self, t):
        return self.at is not None and self.done_t is None and t >= self.at - 1e-6

    def window(self):
        """The clock time the lever's own effect ends (a jam's, a blackout's: two game hours on)."""
        return self.end_t or self.done_t + 2 * GH

    def fire(self, w, t):
        """The lever, at its moment - through the game's own doors, the player's hand behind it (F1(1)'s tags)."""
        from sentient.hollow import economy as ECO
        H, hive, eco = w.H, w.hive, w.hive["eco"]
        by = w.s.player.id
        self.done_t = t
        if self.kind == "blackout":
            eco["power"]["bank"][self.deck - 1] = 0.0
            self.note = "deck %d's bank emptied" % self.deck
        elif self.kind == "sabotage":
            devs = sorted(H.devices.devices_of(hive, self.dev), key=lambda d: d["id"])
            got = [ECO.sabotage(H, hive, d, k, by, t) for d in devs for k in self.keys]
            hrs = [float(k.split(":")[2]) for k in self.keys if k.startswith("line_zero:") and k.count(":") >= 2]
            self.end_t = t + max(hrs) * GH if hrs else None
            self.note = "%s on %d of %s (%s)%s" % (self.eff, len(devs), self.dev, ", ".join(self.keys), "" if all(
                g["ok"] for g in got) else " - refused: %s" % sorted({str(g["why"]) for g in got if not g["ok"]}))
        elif self.kind == "no_heart":
            cut = [o for d in H.devices.devices_of(hive, self.dev) for o in d.get("occ") or () if o]
            for nid in cut:
                w.gone(nid)
            self.cut = len(cut)
            self.note = "%d heart%s cut down without a handover" % (len(cut), "" if len(cut) == 1 else "s") if cut else (
                "no heart to cut down: her place stood empty")
        elif self.kind == "wounds":
            at = w.s.npcs.index
            self.hurt = sorted(u for u in hive["units"] if (at.get(u) or {}).get("hcaste") in FIGHTERS)
            self.end_t = t + DAY
            self.note = "%d of its fighters wounded, a day of mending each" % len(self.hurt)
        elif self.kind == "decline":
            ids = list(hive["captives"])
            w.rng.shuffle(ids)
            for nid in ids[:int(round(len(ids) * GONE_SHARE))]:
                w.gone(nid, away=True)                  # (no takings: nor of those who got away)
            self.end_t = t + DAY
            self.note = "%d of %d women gone" % (int(round(len(ids) * GONE_SHARE)), len(ids))

    def after(self, w, dt):
        """What the lever goes on doing after a beat: the wounded mend, by the door every mending takes (cantor.mend)."""
        from sentient.hollow import cantor as CT
        if self.hurt and self.done_t < w.now() <= self.end_t + 1e-6:
            for u in self.hurt:
                self.pace.append(CT.mend(w.H, w.hive, w.s.npcs.index.get(u), dt, w.now()))


def _noun(kind):
    return {"inmost": "the Inmost Heart", "stepmill": "the Stair", "lung": "the Lung", "galley": "the Galley",
            "bellows": "the Ichor Bellows"}.get(kind, "the " + kind)


# ====================================================================== listening to the game
class Listening:
    """The game's own functions listened to while a run goes - they answer as they do in the game, and nothing here draws
    from its dice or touches its records: the allocator and its exits, the moves posted, the floor's asks, the decks'
    power window.

    And the background's I/O at a longer beat: the game's hive out of sight beats every background.EVERY seconds with
    IO_LOADS and IO_WRITES records a beat; a harness beat of --dt seconds stands for dt / EVERY of them, so it may land
    that many times more moves, and background.io_moves' moves a decision (IO_MOVES) go with the time between two
    decisions the same way.  What the game never scales - how many moves may be under way at once - is left as it is."""

    def __init__(self, dt, tier, wide=True):
        self.m, self.wide, self.deep, self.p = None, int(wide), False, Patch()
        self.dt, self.tier, self.kd, self.io, self.ran = dt, tier, 1.0, None, 0

    def pace(self, dt):
        """The beat to come stands for so many of the game's own."""
        from sentient.hollow import background as BG
        k = max(1.0, dt / float(BG.EVERY[self.tier]))
        self.kd = max(1.0, dt / float(BG.CANTOR_AT[self.tier]))
        BG.IO_LOADS, BG.IO_WRITES = int(round(self.io["IO_LOADS"] * k)), int(round(self.io["IO_WRITES"] * k))

    def __enter__(self):
        from sentient.hollow import alloc as AL, background as BG, cantor as CT, economy as ECO
        p, me = self.p, self
        allocate, exit_move, settle, ask = AL.allocate, AL._exit_move, ECO.power_settle, CT.ask_v2
        move, io_moves, rosters = BG.move, BG.io_moves, AL.rosters
        io = self.io = {n: getattr(BG, n) for n in ("IO_LOADS", "IO_WRITES", "IO_MOVES")}

        def allocate_(snap, now=None, rng=None, D=None):
            m = me.m
            if m is None or me.deep:
                return allocate(snap, now, rng, D=D)
            m.refused = {}
            if D is None or D.snap is not snap:
                D = AL._Decision(snap, now, rng)
            moves = allocate(snap, now, rng, D=D)
            short = 0
            bg = int(((snap or {}).get("movers") or {}).get("bg", 0) or 0)
            out = sum(1 for x in moves if x.via == "bg" and x.prio < 3) >= bg
            me.ran += 1 if out else 0
            if me.wide and out and me.ran % me.wide == 0:
                # (the movers ran out: what would she have asked for with enough of them?  Her own dice, a new decision)
                me.deep = True
                try:
                    big, dice = dict(snap, movers={"world": 0, "calls": 0, "bg": 100000}), random.Random(0)
                    short = me.wide * max(0, len(allocate(big, now, dice, D=AL._Decision(big, now, dice))) - len(moves))
                finally:
                    me.deep = False
            m.decided(now, short, out)
            try:
                # (a finished session no need took goes to rest after the needs: she and her mover were there to be asked)
                m.unstaffed(D, snap, now, bg, [x for x in moves if x.why != "done" or (D.by_nid.get(x.nid) or {}).get(
                    "st") != "done"])
            except Exception as e:                      # (it reads the allocator from within: the run goes on, the page says so)
                m.blind = m.blind or "%s: %s" % (type(e).__name__, e)
            return moves

        def rosters_(snap, rng=None, now=None):
            ro = rosters(snap, rng, now)
            if me.m is not None:
                try:
                    me.m.shift(ro, snap, me.m.w.now())
                except Exception as e:
                    me.m.blind = me.m.blind or "%s: %s" % (type(e).__name__, e)
            return ro

        def exit_move_(D, budget, moves, moved, prio, nid, to, why, c):
            had = me.m is None or me.deep or D.via(c, budget) is not None
            ok = exit_move(D, budget, moves, moved, prio, nid, to, why, c)
            if me.m is not None and not me.deep and nid not in moved:
                me.m.refused[nid] = (prio, why, tuple(to), "no place" if had else "no mover")
            return ok

        def settle_(H, hive, *a, **kw):
            win = settle(H, hive, *a, **kw)
            if me.m is not None:
                me.m.power(win)
            return win

        def ask_(H, hive, dev, nid, why="failing"):
            if me.m is not None and str(why or "failing").startswith("failing"):
                me.m.asked(nid, why, dev)
            return ask(H, hive, dev, nid, why)

        def move_(*a, **kw):
            r = move(*a, **kw)
            if me.m is not None and isinstance(r, dict) and "eta" in r:
                me.m.posted(r)
            return r

        def io_moves_(H, hive):
            now_ = BG.IO_WRITES, BG.IO_MOVES
            BG.IO_WRITES, BG.IO_MOVES = io["IO_WRITES"], int(round(io["IO_MOVES"] * me.kd))
            try:
                n = io_moves(H, hive)
            finally:
                BG.IO_WRITES, BG.IO_MOVES = now_
            if me.m is not None:
                me.m.offer = n
            return n
        for mod, name, fn in ((AL, "allocate", allocate_), (AL, "_exit_move", exit_move_), (AL, "rosters", rosters_),
                              (ECO, "power_settle", settle_),
                              (CT, "ask_v2", ask_), (BG, "move", move_), (BG, "io_moves", io_moves_)):
            p.set(mod, name, fn)
        for n in ("IO_LOADS", "IO_WRITES"):             # (put back at the end; pace sets them beat by beat)
            p.set(BG, n, io[n])
        self.pace(self.dt)
        return self

    def __exit__(self, *a):
        return self.p.__exit__(*a)


# ====================================================================== the meter
BANDS = ("full", "dim", "shed", "release", "failed")
LINE_OK = {"torque": (0.3, 0.80), "sap": (0.5, 0.85), "water": (0.25, 0.95), "pneuma": (0.3, 0.90)}  # H6: >=, of hours
FB_OF = {"torque": ("wheel", 0.3), "water": ("water", 0.25), "pneuma": ("walk", 0.3), "sap": ("crank", 0.25)}


def _short(w, nid):
    """A woman's place in a word: the device's own id without the hive's."""
    did = ((w.s.npcs.index.get(nid) or {}).get("taken") or {}).get("dev") or "no device"
    return "%s in %s" % (nid, did.split(":", 1)[-1])


class Meter:
    """What a run measured: a row a game hour (the CSV), means over the time, counts, and the first moment each thing
    went wrong with what stood behind it then."""
    # why a place stands empty when no gate says it (alloc._needs: a pair is sent while want x fit >= THRESHOLD, and the
    # want falls by DIMINISH with every woman sent, by RESERVE_X for draws while the recovery places are short; alloc.
    # rosters: whoever fits at all, as far as there are places free when the shift begins)
    WORDS = ("nobody free to go", "no mover left", "a poor fit for those who may", "barred, or together no one passes",
             "enough sent for one decision", "draws kept back: few recovery places free", "one may, not sent yet",
             "no place free as the shift began", 
             "no two of those who may are tied", "a woman alone at each beam", "only one who may")

    def __init__(self, w, dt):
        from sentient.hollow import economy as ECO
        self.w, self.dt, self.T, self.cpu, self.worst = w, dt, 0.0, 0.0, 0.0
        self.rows, self.hour, self.first, self.mean = [], {}, {}, {}
        self.band = [{b: 0.0 for b in BANDS} for _ in range(3)]
        self.active, self.sat, self.full = {}, {}, {}   # kind -> gh at work; (kind, res) -> [sat x gh, gh]; res -> level / cap
        self.debt = {}                                  # res -> [oldest age seen (gh), most owed, gh owed]
        self.floor, self.failing, self.asks = [], set(), {}
        self.refused, self.offer, self.late, self.long = {}, 0, {}, {}
        self.wait, self.t_wait = {}, 0.0    # nid -> [gh due out, prio, why, to, what she waits for, gh lost to the movers]
        self.n = {k: 0 for k in ("decisions", "ran out", "offered", "made", "short", "landed", "dosed", "undosed", "planned",
                                 "flown", "loose", "met", "lapsed")}
        self.most = 0                                   # the most moves under way at once
        self.trip, self.why, self.seen, self.plan = [0.0, 0, 0.0], {}, {}, None     # (plan: the launch waited for)
        self.down, self.dorm = {}, None
        # nid -> her last place; -> [gh loose since, let go where]; the longest (gh)
        self.was, self.adrift, self.alone = {}, {}, 0.0
        self.torn, self.unmended = {}, 0.0              # machine -> gh since when no part is there to mend it; the longest (gh)
        self.heirs = []                                     # (the gh the Heart stood empty with a free woman who may be it)
        # kind -> [gh wanted with places left, women x gh asked, {why}, by a roster, [gh, want, fit] when that was poor, sent]
        self.empty, self.gate, self.t_dec = {}, {}, None
        self.near = {}                                      # a kind worked by two -> the closest tie of those who might
        self.short = {}                                     # what this shift's roster could not fill: kind -> refusals' answer
        self.tag, self.hand, self.still = (), {}, 0.0       # the tags of the last decision; tag -> gh; gh nobody was sent for them
        self.blind = None                                   # why the gates could not be read, if they could not
        self.caps = {}                                      # (the last beat's)
        self.stats0 = copy.deepcopy(w.hive["eco"]["stats"])
        self.stock0 = {k: ECO.stock_of(w.hive, k) for k in ECO.caps(w.hive)}
        self.taken0, self.lost0 = w.hive["stats"].get("taken", 0), w.hive["stats"].get("lost", 0)
        self.modelled = {k: ECO._modelled(w.hive, k) for k in ECO.LINE0}
        self.cls = {}

    # ---------------------------------------------------------------- small helpers
    def wrong(self, key, gh, why):
        """The first moment a thing went wrong and what stood behind it (why: a text, or a function asked only then)."""
        if key not in self.first:
            self.first[key] = (round(gh, 2), why() if callable(why) else why)

    def add(self, name, v, h):
        e = self.mean.get(name)
        if e is None:
            e = self.mean[name] = [0.0, 0.0, v, v]
        e[0] += v * h
        e[1] += h
        e[2], e[3] = min(e[2], v), max(e[3], v)

    def avg(self, name, d=0.0):
        e = self.mean.get(name)
        return e[0] / e[1] if e and e[1] > 0 else d

    def count(self, name, n=1):
        self.n[name] += n
        self.hour[name] = self.hour.get(name, 0) + n

    def kind_class(self, kind, sp):
        """hold (the ward: a berth, a niche), recovery, or work (a fixture: None)."""
        c = self.cls.get(kind, 0)
        if c == 0:
            hold = ((sp["session"] or {}).get("kind")) == "hold"
            c = self.cls[kind] = None if not sp["slots"] else "hold" if hold else "recovery" if sp["recovery"] else "work"
        return c

    # ---------------------------------------------------------------- what the game told (Listening)
    def power(self, win):
        """The decks' bands over the beat as the ledger timed them (economy._Window.btl): every crossing at its time."""
        for d in range(3):
            tl = win.btl[d]
            for i, (t, band, failed) in enumerate(tl):
                b = "failed" if failed else band
                s = max(0.0, (tl[i + 1][0] if i + 1 < len(tl) else win.t1) - t)
                self.band[d][b] += s / GH
                if s > 0 and b != "full":
                    self.wrong("bank:%d" % (d + 1), t / GH, lambda: self.why_power(d))
                    if b in ("failed", "release"):
                        self.wrong("%s:%d" % (b, d + 1), t / GH, lambda: self.why_power(d))

    def decided(self, now, short, out):
        """A decision made: short - the moves more movers would have been sent to do; out - it used every one it had."""
        gh = now / GH
        q = ((self.w.hive["eco"].get("cantor") or {}).get("shq") or {}).get("q") or ()
        self.n["decisions"] += 1
        self.n["ran out"] += 1 if out else 0
        self.count("offered", self.offer)
        self.count("short", short + len(q))
        for nid in [x for x in self.wait if x not in self.refused]:
            del self.wait[nid]
        for nid, (prio, why, to, what) in self.refused.items():
            e = self.wait.setdefault(nid, [gh, prio, why, to, "", 0.0])
            if e[4] == "no mover":          # (a woman who waits for a place is not late for want of a mover)
                e[5] += gh - self.t_wait
            e[1:5] = [prio, why, to, what]
        self.t_wait = gh

    def unstaffed(self, D, snap, now, bg, moves=()):
        """The kinds wanted that still have places after a decision (moves, of the bg it had), and what kept the women who
        could have gone: the game's own gates, clause by clause (alloc._Need) - so that who tunes sees why a machine
        stands empty."""
        from sentient.hollow import alloc as AL
        left = bg - sum(1 for x in moves if x.via == "bg")
        h = (now - self.t_dec) / GH if self.t_dec is not None else self.dt / GH
        self.t_dec, self.gate, self.tag = now, {}, tuple(sorted(D.tags)) if D.tagged else ()
        for k, got in self.short.items():
            self.lack(k, got, h, True)
        for k in D.plan.hearts:
            if any(q[3] > 0 for q in D.free.get(k, ())):
                self.heartless(D, k, now, h)
        if D.tagged:                                    # (F1(1): while the player's hand is on it nobody is sent to work)
            self.still += h
            for t in self.tag:
                self.hand[t] = self.hand.get(t, 0.0) + h
            if self.still > 24.0:
                self.wrong("still", now / GH, lambda: "%s still tagged: while a tag lasts nobody is sent to any machine" % (
                    " and ".join(self.tag)))
            return
        want = snap.get("wants")
        if not isinstance(want, dict):
            needs = snap.get("needs")
            want = AL.wants(needs if isinstance(needs, dict) else AL.need_vector(D.levels), snap)
        want = {k: w for k, w in want.items() if w >= AL.THRESHOLD and any(q[3] > 0 for q in D.free.get(k, ()))}
        gone, sent = {x.nid for x in moves}, {}
        for k in D.plan.pairs if not D.rosters else ():
            if k in want:
                self.lack(k, self.unpaired(D, D.plan.kinds[k], gone, left), h)
        want = {k: w for k, w in want.items() if D.plan.kinds[k].greedy}
        if not want:
            return
        for x in moves:
            sent[x.kind] = sent.get(x.kind, 0) + 1
        N = AL._Need(D, [c for c in AL.top_candidates(D) if c.get("nid") not in gone])
        back = self.kept_back(D, moves, gone)
        for k in want:
            self.lack(k, self.refusals(D, N, D.plan.kinds[k], left, want[k], sent.get(k, 0), back), h)

    def unpaired(self, D, kd, gone, left):
        """refusals' answer for a kind worked by two (cantor._plan_pairs: the beams with both ends free take the best tied
        pair of those its gate passes, never one woman): the gate's clauses for those it turns away, and for the others
        that no two of them care for each other enough (alloc.PAIR_TIE; the closest tie there was is kept)."""
        from sentient.hollow import alloc as AL, cantor as CT
        if not any(q[3] >= 2 for q in D.free.get(kd.key, ())):
            return 0, {self.WORDS[9]: 1.0}, 0, None
        may = [c for c in D.women if c.get("nid") not in gone and CT._ready(D, c) and c.get("kind") not in D.plan.pairs]
        ok = [c for c in may if AL._work_ok(D, kd, c, D.ctx(c))]
        if len(ok) >= 2:
            at = {c.get("nid"): c for c in ok}          # (only who is named in another's ties or kin can be tied to her)
            near = max([AL.tie(a, at[n]) for a in ok for n in {*(a.get("ties") or ()), *(a.get("kin") or ())}
                        if n in at and at[n] is not a and AL.paired_ok(a, at[n])] or [0.0])
            self.near[kd.key] = max(near, self.near.get(kd.key, 0.0))
            if near >= AL.PAIR_TIE:                     # (a pair the movers could not take, or not sent yet)
                return len(may), {self.WORDS[1 if left < 2 else 6]: 1.0}, 0, None
        who, no, _, _ = self.refusals(D, AL._Need(D, [c for c in may if c not in ok]), kd, left)
        if len(ok) < 2:                                 # (one alone waits for another the gate lets by)
            return len(may), no if who else {self.WORDS[10 if ok else 0]: 1.0}, 0, None
        no = no if who else {}
        share = len(ok) / float(len(may))
        no = {t: v * (1.0 - share) for t, v in no.items()}
        no[self.WORDS[8]] = share
        return len(may), no, 0, None

    @staticmethod
    def kept_back(D, moves, gone):
        """The recovery reserve (alloc._needs): one more short draw would leave a woman out of hers with no place to rest."""
        from sentient.hollow import alloc as AL
        plan, till = D.plan, D.now + AL.RESERVE_H * GH
        free = sum(q[3] for k in plan.recovery if set(plan.kinds[k].treats) & set(AL.DRAW_NEEDS) for q in D.free.get(k, ()))
        due = sum(1 for x in moves if x.why.startswith("need:") and plan.kinds[x.kind].draw and (
            plan.kinds[x.kind].cap_h or 0.0) <= AL.RESERVE_H)
        for c in D.women:
            kd = plan.kinds.get(c.get("kind"))
            due += bool(kd is not None and kd.draw and c.get("st") in ("sess", "done") and c.get("nid") not in gone and (
                c.get("end_t") or 0.0) <= till)
        return due + 1 > free

    def refusals(self, D, N, kd, left, want=None, sent=0, back=False):
        """(how many women could have gone, {what kept them: the share of them}, how many went, (the want, the best fit of
        those who may) when that was too little) - alloc._Need's candidates before one kind, after `sent` were sent to it
        (want None: a shift's roster, which asks for no want)."""
        from sentient.hollow import alloc as AL
        (m, relax), no, who, poor = N.gate_mask(kd), {}, bin(N.elig).count("1"), None
        if not who:
            no[self.WORDS[0]] = 1.0
        elif m and want is None and kd.pair and D.psum(kd.key)[1]:
            no[self.WORDS[8]] = 1.0
        elif m and want is None:
            no[self.WORDS[7 if not D.psum(kd.key)[1] else 6 if N.fits(kd, m, relax)[0] else 2]] = 1.0
        elif m and left <= 0:
            no[self.WORDS[1]] = 1.0
        elif m:
            order, fits = N.fits(kd, m, relax)
            halls, decks = D.psum(kd.key)
            best = max([fits[i] * (N.move(i, halls, decks, AL._far(D)) or 0.0) for i in order[:16]] or [0.0])
            worth = want * best
            if worth < AL.THRESHOLD:
                no[self.WORDS[2]], poor = 1.0, (want, best)
            elif worth * AL.DIMINISH ** sent < AL.THRESHOLD:
                no[self.WORDS[4]] = 1.0
            else:
                no[self.WORDS[5 if back and kd.draw and worth * AL.DIMINISH ** sent * AL.RESERVE_X < AL.THRESHOLD else 6]] = 1.0
        else:
            # (each woman by the rule she is read by: as seen, or out of the world as nobody sees her)
            for some, rule in ((N.elig & ~N.dim, kd.entry), (N.elig & N.dim, kd.unseen)):
                for it in rule[1] if rule and rule[0] == "all" else (rule,) if rule else ():
                    out = some & ~(N.ev.clause(it) if type(it) is int else N.ev.mask(it))
                    if out:
                        t = "its other rule"
                        if type(it) is int:
                            path, op, v = D.plan.clauses[it][:3]
                            t = "%s %s %s" % (path.split(".", 1)[-1], op, _g(v) if isinstance(v, float) else v)
                        elif rule is kd.unseen and it == ("any", ()):
                            t = "it asks for what nobody sees of her out of the world"
                        no[t] = no.get(t, 0.0) + bin(out).count("1") / float(who)
            if kd.stops and N.elig & N.ev.mask(kd.stops):
                no["past its own stops"] = bin(N.elig & N.ev.mask(kd.stops)).count("1") / float(who)
            if not no:
                no[self.WORDS[3]] = 1.0
        return who, no, sent, poor

    def shift(self, ro, snap, now):
        """A shift begins (alloc.rosters; from the first Somnarium on it staffs labour, not the wants): the lines that ask
        for more women than the roster found, and what kept the others of the pool it looks in."""
        from sentient.hollow import alloc as AL
        self.short, N = {}, None
        on = {x for gs in ro["roster"].values() for g in gs for x in g}
        for k, want in ro["targets"].items():
            has = len(ro["roster"][k][ro["n"] % 3]) if k in ro["roster"] else 0
            if want > has:
                if N is None:
                    D = AL._Decision(snap, now, random.Random(0))
                    N = AL._Need(D, [c for c in D.shuffled if c.get("nid") not in on and c.get("st") in ("hold", "new", "done")
                                     and not c.get("appt")])
                self.short[k] = self.refusals(D, N, D.plan.kinds[k], 1)

    def heartless(self, D, k, now, h):
        """The Heart is empty: what keeps each woman from being the next one - the game's one gate for it (alloc.heart_fit),
        or a session of hers that is not over (cantor._ready: nobody is pulled out of one)."""
        from sentient.hollow import alloc as AL, cantor as CT
        kd, no = D.plan.kinds[k], {}
        fit = {id(c) for c in D.women if AL.heart_fit(D, kd, c)}
        free = any(id(c) in fit and CT._ready(D, c) for c in D.women)
        if free:
            self.heirs.append(now / GH)
            no[self.WORDS[6]] = 1.0
        for c in () if free else D.women:
            known = D.known_of(c)[0]
            nerve = known.get("nerve") if isinstance(known, dict) else None
            for t, bad in (("a session not over yet", id(c) in fit), ("nobody has graded her nerve", nerve is None),
                           ("nerve < %g" % AL.HEART_NERVE, nerve is not None and nerve < AL.HEART_NERVE),
                           ("strain > %g" % AL.HEART_STRAIN, ((c.get("med") or {}).get("strain") or 0.0) > AL.HEART_STRAIN),
                           ("held under two days", (c.get("held_h") or 0.0) < AL.HEART_HELD_H)):
                if bad:
                    no[t] = no.get(t, 0.0) + 1.0 / len(D.women)
        no = no or {self.WORDS[3 if D.women else 0]: 1.0}
        self.lack(k, (len(D.women), no, 0, None), h)
        self.wrong("heart", now / GH, lambda: "%s empty: %s" % (_noun(k), self.why_empty(k)))

    def lack(self, k, got, h, shift=False):
        """h game hours a kind stood wanted with places free (shift: by its shift's roster): refusals' answer on it."""
        self.gate[k] = who, no, sent, poor = got
        e = self.empty.setdefault(k, [0.0, 0.0, {}, shift, [0.0, 0.0, 0.0], 0])
        e[0] += h
        e[1] += who * h
        e[5] += sent
        for t, v in no.items():
            e[2][t] = e[2].get(t, 0.0) + v * h
        if poor:
            e[4] = [e[4][0] + h, e[4][1] + poor[0] * h, e[4][2] + poor[1] * h]

    def why_empty(self, k):
        """'nobody sent: energy > 0.7 refused 12 of 12' - from the last decision; '' when the kind was staffed."""
        who, no, sent, poor = self.gate.get(k, (0, None, 0, None))
        if not no:
            return "nobody sent: the player's hand is on %s" % " and ".join(self.tag) if self.tag else ""
        t, v = max(no.items(), key=lambda x: x[1])
        return "%s: %s%s" % ("%d sent, no more" % sent if sent else "nobody sent", t if not who or t in self.WORDS else
                             "%s refused %d of %d" % (t, round(v * who), who),
                             ", want %s x %s at best" % (_f(poor[0]), _f(poor[1])) if poor else "")

    def posted(self, r):
        self.count("made")
        h = max(0.0, (r["eta"] - r["t"]) / GH)
        self.trip = [self.trip[0] + h, self.trip[1] + 1, max(self.trip[2], h)]
        k = str(r.get("why") or "move").split(":")[0]
        self.why[k] = self.why.get(k, 0) + 1

    def asked(self, nid, why, dev):
        gh = self.w.now() / GH
        e = self.asks.get(nid)
        if e is None or gh - e[1] > 24.0:
            e = self.asks[nid] = [gh, gh, str(why), dev.get("kind"), 0]
        e[1], e[4] = gh, e[4] + 1

    # ---------------------------------------------------------------- a beat
    def beat(self, dt, cpu, landed=0):
        from sentient.hollow import economy as ECO
        w = self.w
        hive, eco = w.hive, w.hive["eco"]
        L, pw, st = eco["line"], eco["power"], eco["stats"]
        now = w.now()
        gh, h = now / GH, dt / GH
        hod = (gh + 6.0) % 24.0
        self.T += h
        self.cpu += cpu
        self.worst = max(self.worst, cpu)
        idx = w.s.npcs.index
        # the places: who is where, which producers run, how the consumers are fed
        occ, act, women = {}, set(), {"hold": 0, "recovery": 0, "work": 0}
        rec_free = rec_all = 0
        torn = {}
        for dev in hive["devices"].values():
            k = dev["kind"]
            if (dev.get("broken") or dev.get("fault")) and self.lacks(dev):
                t = torn[dev["id"]] = self.torn.get(dev["id"], gh)
                self.unmended = max(self.unmended, gh - t)
                if gh - t > 24.0:
                    self.wrong("torn", gh, lambda: self.why_torn(dev, t))
            sp = ECO.row(k)
            if sp is None:
                continue
            n = sum(1 for o in dev.get("occ") or () if o)
            c = self.kind_class(k, sp)
            if n:
                occ[k] = occ.get(k, 0) + n
                if c is not None:
                    women[c] += n
            if c == "recovery" and not dev.get("broken"):
                rec_all += len(dev.get("occ") or ())
                rec_free += len(dev.get("occ") or ()) - n
            if (n or not sp["slots"]) and (sp["makes"] or sp["eats"]) and ECO.running(dev) \
                    and ECO.power_factor(hive, dev, sp) > 0.0:
                if sp["makes"]:
                    act.add(k)
                for res, v in (dev.get("sat") or {}).items():
                    e = self.sat.setdefault((k, res), [0.0, 0.0])
                    e[0] += v * h
                    e[1] += h
                    if v < 0.85:
                        self.wrong("sat:%s:%s" % (k, res), gh, lambda: self.why_stock(res))
        self.torn = torn
        self.add("torn", len(torn), h)
        for k in act:
            self.active[k] = self.active.get(k, 0.0) + h
        pens = sum(len(p.get("occ") or ()) for p in hive.get("pens") or ())
        total = len(hive["captives"])
        women["hold"] += pens
        women["loose"] = max(0, total - women["hold"] - women["recovery"] - women["work"])
        for k, v in women.items():
            self.add("w:" + k, v, h)
        # (let go with nobody there to lead her on - a session long over, a deck gone dark - she stands loose in the halls)
        for nid in hive["captives"]:
            tk = (idx.get(nid) or {}).get("taken") or {}
            if tk.get("stage") != "loose":
                self.count("met", int(self.adrift.pop(nid, None) is not None))
                self.was[nid] = str(tk.get("dev") or tk.get("pen") or "?").split(":", 1)[-1]
                continue
            if nid not in self.adrift:
                self.adrift[nid] = [gh, self.was.get(nid, "?")]
                self.count("loose")
            t, place = self.adrift[nid]
            self.alone = max(self.alone, gh - t)
            if gh - t > 24.0:
                self.wrong("loose", gh, lambda: "%s, let go at %s at %.1f gh, still stands in the halls: %d of %d women do, %d "
                                                "of the %d let go so far were taken up again" % (
                                                    nid, place, t, len(self.adrift), total, self.n["met"], self.n["loose"]))
        self.adrift = {nid: e for nid, e in self.adrift.items() if nid in hive["captives"]}
        self.add("loose", len(self.adrift), h)
        self.add("women", total, h)
        if total:
            self.add("holding", women["hold"] / float(total), h)
        self.add("recovery", 1.0 - rec_free / float(rec_all) if rec_all else 0.0, h)
        self.add("rec_ok", 1.0 if not rec_all or rec_free >= 0.05 * rec_all - 1e-9 else 0.0, h)
        for k, n in occ.items():
            self.add("occ:" + k, n, h)
        # the banks and the lines
        for d in range(3):
            self.add("bank%d" % (d + 1), pw["bank"][d], h)
            self.add("bank50:%d" % (d + 1), 1.0 if pw["bank"][d] >= 0.5 else 0.0, h)
        self.add("need", sum(pw["need"]), h)
        self.add("gen", pw["gen"], h)
        self.add("lumen", ECO.lumen_total(hive), h)
        fb = eco.get("fb") or {}
        for k, v in L.items():
            for d, x in enumerate(v) if isinstance(v, list) else ((None, v),):
                self.add(k if d is None else "%s%d" % (k, d + 1), x, h)
        for k, (lo, share) in LINE_OK.items():
            if ECO._modelled(hive, k) and (k != "torque" or 6.0 <= hod < 22.0):
                self.add("ok:" + k, 1.0 if L[k] >= lo else 0.0, h)
                if L[k] < lo:
                    self.wrong("line:" + k, gh, lambda: self.why_line(k))
        for k, (flag, lo) in FB_OF.items():             # (H12: a line down with nothing in its place)
            if ECO._modelled(hive, k) and L[k] < lo and flag not in fb:
                self.down[k] = self.down.get(k, 0.0) + h
                self.wrong("down:" + k, gh, lambda: self.why_line(k))
        if any(pw["failed"]) and "blackstart" not in fb:
            self.down["power"] = self.down.get("power", 0.0) + h
            self.wrong("down:power", gh, "a deck dark and no black start flagged")
        # the stocks, the debts
        caps = ECO.caps(hive)
        for res, cap in caps.items():
            v = ECO.stock_of(hive, res)
            self.add("S:" + res, v, h)
            top = max(cap, self.caps.get(res, cap))     # (a vat that broke in this beat: the next settle spills what it held)
            r = v / top if top > 0 else 0.0
            if r > self.full.get(res, 0.0):
                self.full[res] = r
        self.caps = caps
        for res, v in (st.get("spill") or {}).items():
            if v - (self.stats0.get("spill") or {}).get(res, 0.0) > 1e-6:
                self.wrong("spill:" + res, gh, lambda: "%s at its cap of %s; %s" % (res, _g(caps.get(res, 0)),
                                                                                  self.why_stock(res)))
        for res, amt in eco["debt"].items():
            if amt and amt > 0:
                age = (now - float(eco["debt_t"].get(res, now))) / GH
                e = self.debt.setdefault(res, [0.0, 0.0, 0.0])
                e[:] = [max(e[0], age), max(e[1], amt), e[2] + h]
                self.wrong("debt:" + res, gh - age, lambda: "care short of %s; %s" % (res, self.why_stock(res)))
                if age > 24.0:
                    self.wrong("old:" + res, gh, lambda: "%s owed to care for a day: %s" % (res, self.why_stock(res)))
        # the floor: a body failing in the hive's hands
        fail = {nid for nid in hive["captives"] if (idx.get(nid) or {}).get("failing")}
        for nid in sorted(fail - self.failing):
            v = (idx[nid].get("failing") or {})
            v = v.get("v") or v.get("vital") if isinstance(v, dict) else v
            self.floor.append([round(gh, 2), nid, str(v)])
            self.wrong("floor", gh, lambda: "%s past the mark of %s" % (_short(w, nid), v))
        self.failing = fail
        for nid, e in self.asks.items():
            self.wrong("floor", e[0], lambda: "%s: %s asked for in a %s" % (nid, e[2], e[3]))
        # the movers: what waits, how long
        self.count("landed", landed)
        self.most = max(self.most, len(hive.get("moves") or ()))
        for nid, (since, prio, why, to, what, lost) in self.wait.items():
            age = gh - since
            lost += gh - self.t_wait if what == "no mover" else 0.0
            if prio >= 2 and lost > 2.0 and (nid, since) not in self.late:
                self.late[(nid, since)] = why
                self.wrong("late", gh, lambda: "%s due out (%s) since %.1f gh, no mover free for %.1f gh: %d under way" % (
                    _short(w, nid), why, since, lost, len(hive.get("moves") or ())))
            if why != "done" and age > 24.0 and (nid, since) not in self.long:
                self.long[(nid, since)] = why
                self.wrong("waiting", gh, lambda: "%s due out (%s) for a day: %s" % (_short(w, nid), why, what))
        old = 0.0
        for o in hive.get("orders") or ():
            old = max(old, (now - float(o.get("t", now))) / GH)
            if int(o.get("prio", 1) or 0) >= 2 and now - float(o.get("t", now)) > 2 * GH:
                self.late.setdefault((o.get("id"), o.get("t")), o.get("why"))
                self.wrong("late", gh, lambda: "an order for %s (%s) %.1f gh old" % (o.get("id"), o.get("why"), old))
        for m in hive.get("moves") or ():
            if int(m.get("prio", 1) or 0) >= 2 and now - float(m.get("eta", now)) > 2 * GH:
                self.late.setdefault((m["id"], m["t"]), m.get("why"))
                self.wrong("late", gh, lambda: "the move of %s (%s) not landed %.1f gh past its time" % (
                    m["id"], m.get("why"), (now - m["eta"]) / GH))
        # the missions
        home = {m.get("id") for m in hive.get("missions") or ()}
        for i, e in self.seen.items():                  # (planned, never out of the door, and given up: 5.9's day of waiting)
            if e["home"] and i not in home:
                e["home"] = False
                self.count("lapsed")
                self.wrong("lapsed", gh, lambda: "a %s given up at %.1f gh, planned at %.1f gh: no dose to leave with; serum %s" % (
                    e["kind"], gh, e["t"], self.why_stock("serum")))
        for m in hive.get("missions") or ():
            e = self.seen.setdefault(m.get("id"), {"kind": m.get("kind"), "t": round(gh, 1), "dosed": None})
            e["home"] = m.get("state") == "wait"
            if e["dosed"] is None and m.get("dosed") is not None:
                e["dosed"] = bool(m["dosed"])
                self.count("dosed" if m["dosed"] else "undosed")
                if not m["dosed"]:
                    self.wrong("dose", gh, lambda: "a %s left undosed: %s" % (m.get("kind"), self.why_stock("serum")))
            if m.get("kind") == "ufo" and not e.get("counted"):
                e["counted"] = True
                self.count("flown")
        lp = (eco.get("missions_v2") or {}).get("launch_plan")
        t = lp.get("t") if isinstance(lp, dict) else None
        if self.plan is not None and t != self.plan[0] and self.n["flown"] == self.plan[1]:
            self.wrong("launch", gh, self.why_grounded)
        if t is None:
            self.plan = None
        elif self.plan is None or t != self.plan[0]:
            self.plan = (t, self.n["flown"])
            self.count("planned")
        if hive.get("dead") and self.dorm is None:
            self.dorm = [round(gh, 2), total, len(hive.get("units") or ())]
        if int(gh + 1e-9) > int(gh - h + 1e-9) or h >= 1.0:
            self._row(gh, hod, hive, eco, occ, women, total, old, fb, caps)

    def _row(self, gh, hod, hive, eco, occ, women, total, old, fb, caps):
        from sentient.hollow import economy as ECO
        pw = eco["power"]
        r = {"t_gh": round(gh, 3), "day": round(gh / 24.0, 3), "hour": round(hod, 2)}
        for d in range(3):
            r["bank%d" % (d + 1)], r["band%d" % (d + 1)] = round(pw["bank"][d], 4), pw["band"][d]
            r["dark_h%d" % (d + 1)] = round(self.band[d]["failed"], 3)
        r.update(gen=round(pw["gen"], 4), need=round(sum(pw["need"]), 4), lumen=round(ECO.lumen_total(hive), 3))
        for k, v in eco["line"].items():
            for d, x in enumerate(v) if isinstance(v, list) else ((None, v),):
                r[k if d is None else "%s%d" % (k, d + 1)] = round(x, 4)
        for res in caps:
            r["S_" + res] = round(ECO.stock_of(hive, res), 3)
        for res, amt in eco["debt"].items():
            if amt:
                r["D_" + res] = round(amt, 4)
        r.update(women=total, holding=women["hold"], recovery=women["recovery"], working=women["work"],
                 loose=women["loose"], failing=len(self.failing), pending=len(hive.get("moves") or ()),
                 orders=len(hive.get("orders") or ()), oldest_order=round(old, 2),
                 exits_waiting=len(self.wait), oldest_exit=round(max([gh - e[0] for e in self.wait.values()] or [0.0]), 2),
                 missions=len(hive.get("missions") or ()), reach=round(float(hive.get("reach", 0.0)), 3),
                 alarm=round(float(hive.get("alarm", 0.0)), 3), fb=",".join(sorted(fb)))
        for k in ("offered", "made", "short", "landed", "dosed", "undosed", "lapsed", "planned", "flown"):
            r["moves_" + k if k in ("offered", "made", "short", "landed") else k] = self.hour.get(k, 0)
        for k in sorted(occ):
            r["occ_" + k] = occ[k]
        self.rows.append(r)
        self.hour = {}

    # ---------------------------------------------------------------- what stood behind it
    def lacks(self, dev):
        """What the hive has too little of to mend this machine: {part: how many it takes} (growth.needs_of; a Wright takes
        them all at once, above what is kept back)."""
        from sentient.hollow import economy as ECO, growth as GR
        if dev.get("broken") and isinstance(dev.get("regrow"), dict):
            return {}                                   # (paid for, growing back)
        hive = self.w.hive
        return {r: n for r, n in GR.needs_of("regrow" if dev.get("broken") else "repair", dev).items()
                if ECO.stock_of(hive, r) - ECO.reserve_of(hive, r) < n - 1e-9}

    def why_torn(self, dev, since):
        from sentient.hollow import economy as ECO
        return "%s %s, unmended since %.1f gh for want of %s; %d machines wait so" % (
            dev["id"].split(":", 1)[-1], "broken" if dev.get("broken") else "faulted", since, " and ".join(
                "%d %s (%s held, made by %s)" % (n, r, _g(ECO.stock_of(self.w.hive, r)), self.makers(r)) for r, n in sorted(
                    self.lacks(dev).items())), len(self.torn) or 1)

    def makers(self, res):
        """Who makes a resource now: 'dynamo 2/3 places (1 stopped)' - or nobody."""
        from sentient.hollow import economy as ECO
        by = {}
        for dev in self.w.hive["devices"].values():
            sp = ECO.row(dev["kind"])
            if sp is None or res not in (sp["makes"] or {}):
                continue
            e = by.setdefault(dev["kind"], [0, 0, 0, 0, set()])
            e[0] += 1
            e[1] += sum(1 for o in dev.get("occ") or () if o)
            e[2] += len(dev.get("occ") or ())
            e[3] += 0 if ECO.usable(dev) else 1                 # (a loom nobody works yet rests, it is not stopped)
            e[4] |= set(self.lacks(dev)) if dev.get("broken") or dev.get("fault") else set()
        return ", ".join("%s%s%s" % (
            "%s %d/%d places" % (k, e[1], e[2]) if e[2] else "%d %s" % (e[0], k), " (%d stopped%s)" % (
                e[3], ", no %s to mend with" % " and ".join(sorted(e[4])) if e[4] else "") if e[3] else "",
            " (%s)" % self.why_empty(k) if e[1] < e[2] and self.why_empty(k) else "") for k, e in sorted(by.items())) or "nobody"

    def why_power(self, d):
        from sentient.hollow import economy as ECO
        pw = self.w.hive["eco"]["power"]
        return "the decks draw %.2f pu (deck %d %.2f, care %.2f), %.2f made: %s; the battery %.1f cells (%.0f kept for " \
               "care)" % (sum(pw["need"]), d + 1, pw["need"][d], pw["care"][d], pw["gen"], self.makers("power"),
                          ECO.lumen_total(self.w.hive), ECO.care_reserve(self.w.hive))

    def why_line(self, k):
        return "%s %.2f: %s" % (k, self.w.hive["eco"]["line"][k], self.makers(k))

    def why_grounded(self):
        """Why the launch planned for tonight did not go."""
        from sentient.hollow import cantor as CT, economy as ECO
        v, most = ECO.level(self.w.hive, "charge"), max(ECO.LINE0["charge"], self.mean.get("charge", [0, 0, 0, 0.0])[3])
        if v >= CT.LAUNCH_CHARGE:
            return "the spire at %.2f, a launch takes %.2f: no pilot, no ship or no town" % (v, CT.LAUNCH_CHARGE)
        return "the spire at %.2f, a launch takes %.2f (%s; it has never stood over %.2f)" % (
            v, CT.LAUNCH_CHARGE, self.makers("charge") if ECO._modelled(self.w.hive, "charge") else
            "no live maker: its founding value", most)

    def why_stock(self, res):
        """made and used a gh so far, and by whom."""
        st = self.w.hive["eco"]["stats"]
        t = max(self.T, 1e-9)

        def rate(key):
            return ((st.get(key) or {}).get(res, 0.0) - (self.stats0.get(key) or {}).get(res, 0.0)) / t
        from sentient.hollow import economy as ECO
        return "%s held, %s a gh made (%s), %s used" % (_g(ECO.stock_of(self.w.hive, res)), _g(rate("made")),
                                                        self.makers(res), _g(rate("used")))


def _g(v):
    """A number in three figures."""
    v = float(v)
    return "%.0f" % v if abs(v) >= 100 else "%.1f" % v if abs(v) >= 9.95 else ("%.2f" % v).rstrip("0").rstrip(".")


# ====================================================================== a run
class Trace:
    """What a lever's scenario and its twin are compared by, a sample a beat from the lever on: the banks, the lines, who
    is held where - and F1(2)'s measures: the hive's planned held hours, each captive's hours held at work and in a
    distressing kind."""

    def __init__(self):
        self.t, self.held, self.expo, self.stop, self.then = [], {}, {}, None, None

    def lever(self, stop):
        """The lever pulled: her hours are counted from here to `stop` (gh), the end of its window."""
        self.held, self.expo, self.stop, self.then = {}, {}, stop, None

    def beat(self, w, h, landed):
        from hivetwin import PLAN_H
        from sentient.hollow import economy as ECO
        hive, eco = w.hive, w.hive["eco"]
        planned, dark, works, rate, runs, occ = 0.0, [0, 0, 0], [0, 0, 0], {}, {}, {}

        def cap_h(sp):
            sess = sp["session"] or {}
            return float(sess.get("cap_h") or PLAN_H.get(sess.get("kind"), 4.0))
        for dev in hive["devices"].values():
            sp = ECO.row(dev["kind"])
            if sp is None:
                continue
            here = [o for o in dev.get("occ") or () if o]
            occ[dev["kind"]] = occ.get(dev["kind"], 0) + len(here)
            if here or not sp["slots"]:
                r = ECO.rate(hive, dev) if ECO.running(dev) else 0.0
                rate[dev["kind"]] = max(rate.get(dev["kind"], 0.0), r)
            runs[dev["kind"]] = runs.get(dev["kind"], False) or ECO.usable(dev)
            if here and not sp["recovery"]:
                planned += cap_h(sp) * len(here)
                for o in here:
                    self.held[o] = self.held.get(o, 0.0) + h
                    if sp["distressing"]:
                        self.expo[o] = self.expo.get(o, 0.0) + h
            if here and ECO.powered(sp) and not sp["care"]:
                d = ECO.deck_index(dev)
                dark[d] += len(here)
                works[d] += len(here) if ECO.running(dev) and ECO.power_factor(hive, dev, sp) > 0.0 else 0
        due = {}
        for m in hive.get("moves") or ():
            k = (hive["devices"].get(m.get("to")) or {}).get("kind")
            sp = ECO.row(k)
            due[k] = due.get(k, 0) + 1
            if sp is not None and not sp["recovery"]:
                planned += cap_h(sp)
        pw = eco["power"]
        self.t.append({"gh": w.now() / GH, "planned": planned, "bank": list(pw["bank"]), "band": list(pw["band"]),
                       "line": {k: list(v) if isinstance(v, list) else v for k, v in eco["line"].items()},
                       "powered": dark, "works": works, "rate": rate, "runs": runs, "occ": occ, "due": due,
                       "fb": sorted(eco["fb"]),
                       "lumen": ECO.lumen_total(hive), "needs": ECO.needs(w.H, hive), "landed": landed / h,
                       "ichor": (ECO._targets(hive, {}).get("ichor"), ECO.stock_of(hive, "ichor")),
                       "women": len(hive["captives"]), "work": sum(works)})
        if self.stop is not None and self.then is None and w.now() / GH >= self.stop - 1e-6:
            self.then = dict(self.held), dict(self.expo)


class Run:
    """One hive through its days: the world, its scenario, its meter - and, for a lever, the twin taken the moment before
    it (F1(2)): the same world, women and dice, run on without it."""

    def __init__(self, w, sc, dt, seed, twin=True):
        self.w, self.sc, self.dt, self.seed, self.i, self.m = w, sc, dt, seed, 0, Meter(w, dt)
        self.tr = Trace()
        self.want = twin and sc.at is not None
        self.twin, self.fine = None, None
        self.refills = sc.kind != "decline"             # (decline: nobody left on the roads to take)

    def step(self):
        """The beat to come (clock s): --dt, and FINE while a lever's short effect lasts - a line cut for one hour is back
        before a beat of an hour ends, and neither a decision nor a sample would ever have seen it cut."""
        t = self.w.now()
        return min(self.dt, FINE) if self.fine and self.fine[0] - 1e-6 <= t < self.fine[1] - 1e-6 else self.dt

    def beat(self, listen):
        from sentient.core.rng import hash64
        from sentient.hollow import background as BG, beat2
        w = self.w
        H, hive, s = w.H, w.hive, w.s
        if self.sc.due(s.clock.t):
            if self.want:
                listen.m = None
                self.twin = copy.deepcopy(Side(w, self.i))
            t = s.clock.t
            self.sc.fire(w, t)
            stop = self.sc.window()
            self.tr.lever(stop / GH)
            if stop - t <= 2 * GH + 1e-6 and (self.sc.end_t or self.sc.kind == "blackout"):
                self.fine = (t, t + self.dt * math.ceil((stop - t) / self.dt + 1.0 - 1e-9))     # (and a beat after it)
        dt = self.step()
        listen.m = self.m
        listen.pace(dt)
        # (the game's dice from the seed and the beat: a run, its twin and a run at another step draw alike)
        random.seed(hash64(self.seed, "harness", int(round(s.clock.t))))
        s.clock.t += dt
        s.tick_n += int(round(dt * 20))
        now = s.clock.t

        def landed():
            return int((BG.LAST.get(hive["id"]) or {}).get("landed", 0) or 0)
        c0, n = time.process_time(), 0
        if not hive.get("dead"):
            if getattr(H, "lands_between", False):      # (what is due lands in the ticks between two beats: WP-30's loop)
                n = -landed()
                while BG.land_between(H, hive, now):
                    pass
                n += landed()
            if hasattr(H, "_hive_beat_v1"):             # (the manager's own beat of a factory hive: the same loop)
                H._hive_beat(hive, dt, now, None)
            else:
                beat2.run(H, hive, dt, now)
                H.logi.after_beat(hive)
            H.logi.beat(hive, now)                      # (the tick's logistics after it: the belts, the capsules, the trays)
        H.ships.step(dt)
        H.watch.step(dt)
        self.sc.after(w, dt)
        cpu = time.process_time() - c0
        n += landed()
        if self.refills:
            w.refill()
        if self.m is not None:
            self.m.beat(dt, cpu, n)
        if self.sc.at is not None and s.clock.t > self.sc.at - DAY:
            self.tr.beat(w, dt / GH, n)
        self.i += 1


class Side:
    """A world on its own (a run's twin): stepped with the same dice, only its trace kept."""

    def __init__(self, w, i):
        self.w, self.i = w, i


def run_cell(size, doctrine, seed, days, scenario="steady", dt=GH, tier="far", legs="estimate", rule="auto", twin=True,
             wide=True, keep=False, dice=0, live=()):
    """One cell: a hive founded, run through its days, read against the targets.  Returns its result (plain data):
    {"skipped": why} when its scenario's kind is not live yet.  wide: ask the allocator what more movers would have been
    given to do, every time they ran out (1), every so many times (n: each counted for n) or never (0) - it doubles those
    decisions; keep: leave the Run in it ("_run"); dice: other dice for the days of the same hive and women; live: kinds
    taken as live (as_live)."""
    with as_live(live) as taken:
        return _cell(size, doctrine, seed, days, scenario, dt, tier, legs, rule, twin, wide, keep, dice, taken)


def _cell(size, doctrine, seed, days, scenario, dt, tier, legs, rule, twin, wide, keep, dice, taken):
    from sentient.core import errors
    from sentient.hollow import background as BG, kindspec as KS
    sc = Scenario(scenario, days)
    res = {"size": size, "doctrine": doctrine, "seed": seed, "days": days, "dt": dt, "scenario": sc.text, "tier": tier,
           "legs": legs, "rule": rule_of(rule), "live": sorted(KS.live_kinds()), "as_live": list(taken)}
    why = sc.skip()
    if sc.bad:
        raise ValueError("%s: %s" % (sc.text, sc.bad))
    if why:
        return dict(res, skipped=why)
    c0 = time.process_time()
    plan, src = plan_of(size, doctrine, seed, legs)
    c1 = time.process_time()
    share = SURGE if sc.kind == "surge" else random.Random(seed).uniform(*FILL)
    nerr = dict((k, v["total"]) for k, v in errors._seen.items())
    random.seed(seed)
    w = World(size, doctrine, seed, share, plan, tier=tier, pool=0 if sc.kind == "decline" else POOL)
    if dice:
        from sentient.core.rng import hash64
        w.hive["seed"] = int(hash64(seed, "harness dice", dice) % 1000003)      # (the Cantor's own dice are its seed's)
    c2 = time.process_time()
    if BG.tier(w.H, w.hive) != tier:
        raise RuntimeError("the harness's player stands wrong: %s, not %s" % (BG.tier(w.H, w.hive), tier))
    run = Run(w, sc, dt, seed + 1000003 * dice, twin=twin)
    end = w.now() + days * DAY
    with Listening(dt, tier, wide=wide) as listen:
        while w.now() < end - 1e-6:
            run.beat(listen)
        side = None
        if run.twin is not None:
            # the twin: the same hive without the lever, through the lever's window
            side = Run(run.twin.w, Scenario("steady", days), dt, run.seed, twin=False)
            side.m, side.i, side.sc.at = None, run.twin.i, sc.done_t
            side.sc.done_t = sc.done_t                  # (nothing to pull; its beats and its roads are the run's)
            side.fine, side.refills = run.fine, run.refills
            side.tr.lever(sc.window() / GH)
            while side.w.now() < min(end, sc.window() + GH) - 1e-6:
                side.beat(listen)
    c3, n = time.process_time(), run.i
    err = ["%s in %s (x%d)" % (k[0], errors._where(k), v["total"] - nerr.get(k, 0)) for k, v in errors._seen.items()
           if v["total"] > nerr.get(k, 0)]
    res.update(plan=src, kinds=len(KS.BLOCK_ORDER), women0=len(w.women0), women=len(w.hive["captives"]), capacity=w.cap,
               share=round(share, 4), crew=len(w.hive["units"]), beats=n, errors=err, dead=bool(w.hive.get("dead")),
               devices=len(w.hive["devices"]), blocks=w.H.blocks,
               secs={"plan": round(c1 - c0, 3), "found": round(c2 - c1, 3), "run": round(c3 - c2, 3),
                     "beat_ms": round(1000.0 * run.m.cpu / max(1, n), 2), "beat_max_ms": round(1000.0 * run.m.worst, 2)})
    report(res, run, side)
    if keep:
        res["_run"], run.side = run, side
    return res


# ====================================================================== the targets (ECONOMY 10.2)
# the kinds of the design not live yet that will use what today's makers make (integration 2.3): until they are, a stock
# they would drink from may stand at its cap - said so, not failed.  A live kind's own row is read instead
SINKS_LATER = {
    "torque": ("carousel", "lavage", "drover", "ignition"), "sap": ("shelfward", "carillon", "throatway"),
    "pneuma": ("throatway",), "charge": ("galvanic",), "resin": ("censer",), "voices": ("consoler",),
    "gel": ("shelfward", "orchard"), "plates": ("throatway",), "geodes": ("arbour",), "clotsilk": ("arbour",),
    "medicine": ("arbour",), "ichor": ("spinneret", "bloom", "arbour"), "haem": ("orchard",), "towndust": ("thorn",),
    "salt": ("orrery", "orchard", "galvanic"), "food": ("palate",), "tools": ("mindseye",), "hoard": ("lexicon",),
    "water": ("lung", "bellows", "orchard", "galvanic", "palate", "vigil", "shelfward")}
WARDS_LATER = ("orchard", "arbour", "somnarium")            # the recovery kinds of the design not live yet (8.2)
# who uses or makes a resource beside the kinds (ECONOMY 2.2, 2.3, 2.12): all the time, or when there is occasion
USED = {"gel": "feeding", "water": "drinking", "lumen": "the battery", "ichor": "the units", "serum": "the missions",
        "power": "every powered kind", "reach": "the missions", "heat": "growth", "rhythm": "every output",
        "temper": "the castes", "nerve": "the crowns", "calm": "the minds", "light": "sight", "seen": "the Sentinels",
        "mainspring": "the grilles", "brine": "the trunk", "pneuma": "the capsules", "sap": "the doors", "flow": "heat",
        "torque": "the belts", "charge": "launches", "known": "the raids", "known_places": "the raids", "lures": "the Masks",
        "faces": "the Masks", "voices": "the lures", "money": "the Masks", "ledger": "the Cantor", "grade": "the Cantor",
        "census": "the Keepers", "reflex": "the Reapers", "anatomy": "every yield", "mimic": "the Masks", "gel_q": "feeding",
        "lexicon": "the Masks", "reckon": "the missions", "hands": "the looms", "home": "feeding", "hoard": "the Masks"}
SOMETIMES = {"plates": "repairs, growth", "silk": "crowns, repairs", "gems": "repairs, growth, bait", "geodes": "growth",
             "clotsilk": "repairs", "bloom": "growth", "designs": "growth", "crowns": "crowned work",
             "towndust": "the missions", "haem": "perfusion", "salt": "the brine", "resin": "the Censer", "food": "the Palate",
             "medicine": "the Arbour", "tools": "the Mindseye"}
MADE = {"crowns": "a Wright's chore", "brine": "a Wright's chore", "food": "the raids", "hoard": "searched pockets",
        "money": "searched pockets", "tools": "the hoard", "medicine": "the hoard", "towndust": "the missions home",
        "designs": "the Cantor's own plan"}
RULES = {                               # what decides (the rest is measured and shown): plan 2.0 and ECONOMY 11
    "wave": ("E0", "D0", "H1.debt", "H5.dark", "H5.release", "H7", "H12", "H13", "S"),
    "short": ("E0", "D0", "H1", "H2", "H4", "H5.half", "H6", "H7", "H9", "H12.loose", "H12.mend", "S")}


def rule_of(rule):
    """auto: the full targets once every kind of the factory is live, a wave's rule until then (plan 2.0)."""
    from sentient.hollow import kindspec as KS
    return rule if rule != "auto" else "full" if all(KS.live(k) for k in KS.FACTORY_KEYS) else "wave"


def decides(key, rule):
    if rule == "full":
        return key != "H5.half"
    return any(key == k or key.startswith(k + ".") for k in RULES[rule])


def report(res, run, side=None):
    """The run read against the targets: res["checks"] - each with its value, its bound, pass or short, whether it decides
    under the rule, on what basis (live, or a line on its fallback), the first moment it went wrong and why - and what
    was made, used, moved and taken."""
    from sentient.hollow import alloc as AL, economy as ECO, kindspec as KS
    m, w = run.m, run.w
    hive, eco = w.hive, w.hive["eco"]
    rule, T = res["rule"], max(m.T, 1e-9)
    small = res["size"] == "small"
    flow = KS.flow_graph(tier=None, gen=2)
    built = {}
    for dev in hive["devices"].values():
        built[dev["kind"]] = built.get(dev["kind"], 0) + 1
    makes = {r: [k for k in ks if k in built] for r, ks in flow["makes"].items()}
    eats = {r: [k for k in ks if k in built] for r, ks in flow["eats"].items()}
    wants = {r for k in KS.doctrine_wants(res["doctrine"], 2) or () for r in (ECO.row(k) or {}).get("makes") or ()}
    out = []

    def c(key, what, value, bound, ok, first=(), basis="live", info=False, later=(), **more):
        # (later: kinds of the design it waits for - the live-subset mode, plan 2.0: shown, and it does not decide)
        e = dict({"id": key.split(".")[0], "key": key, "what": what, "value": value, "bound": bound, "pass": bool(ok),
                  "decides": decides(key, rule) and not info and not later, "basis": "waits" if later else basis}, **more)
        if later:
            e["later"] = list(later)
        f = sorted((m.first[k] for k in first if k in m.first), key=lambda x: x[0])
        if f:
            e["first"], e["why"] = f[0]
        out.append(e)
        return e

    def d_(key, r):
        return (eco["stats"].get(key) or {}).get(r, 0.0) - (m.stats0.get(key) or {}).get(r, 0.0)
    caps = ECO.caps(hive)
    # (made: by the balance, end - start + used + spilled - some of the older kinds bank a cell or a part without booking
    # it as made, and what a stock was founded with over its cap is spilled at the first settle and was never made)
    tot = {r: {"booked": round(d_("made", r), 3), "used": round(d_("used", r), 3), "spill": round(d_("spill", r), 3),
               "start": round(m.stock0.get(r, 0.0), 3), "end": round(ECO.stock_of(hive, r), 3), "cap": round(caps[r], 2),
               "mean": round(m.avg("S:" + r), 3)} for r in caps}
    for t in tot.values():
        t["made"] = round(max(0.0, t["booked"], t["end"] - t["start"] + t["used"] + t["spill"]), 3)
    res["totals"] = tot
    # E0, D0: the code sound, the graph whole
    c("E0", "errors reported by the game's code", len(res["errors"]), "0", not res["errors"], why="; ".join(res["errors"][:3]))
    dead = ["%s: %s eats it, nobody makes it" % (r, ", ".join(ks)) for r, ks in sorted(eats.items()) if ks and not (
        makes.get(r) or r in MADE or r in ECO.LINE0 or r in ECO.STOCK0)]
    dead += ["%s: %s makes it, nobody uses it" % (r, ", ".join(ks)) for r, ks in sorted(makes.items()) if ks and not (
        eats.get(r) or r in USED or r in SOMETIMES or r in SINKS_LATER)]
    c("D0", "dead ends among the live makers and users", len(dead), "0", not dead, why="; ".join(dead[:3]))
    # H1: care never starved, the consumers fed
    old = max([e[0] for e in m.debt.values()] or [0.0])
    c("H1.debt", "the oldest care debt (gh)", round(old, 1), "<= 24", old <= 24.0,
      ["old:" + r for r in m.debt] if old > 24.0 else ["debt:" + r for r in m.debt],
      debts={r: [round(x, 3) for x in e] for r, e in m.debt.items()})
    fed = sorted((e[0] / e[1], k, r) for (k, r), e in m.sat.items() if e[1] > 0 and (makes.get(r) or r in MADE))
    if fed:
        v, k, r = fed[0]
        c("H1.fed", "the worst fed kind while it ran: %s, of its %s" % (k, r), round(v, 3), ">= 0.85", v >= 0.85,
          ["sat:%s:%s" % (k, r)], fed={"%s:%s" % (k_, r_): round(v_, 3) for v_, k_, r_ in fed})
    # H2: nothing runs away
    worst = max(m.full.items(), key=lambda x: x[1])
    c("H2.cap", "the fullest stock over its cap (%s)" % worst[0], round(worst[1], 3), "<= 1", worst[1] <= 1.0 + 1e-6)
    sp = {r: tot[r]["spill"] / tot[r]["made"] for r in tot if makes.get(r) and tot[r]["made"] > 1e-6}
    later = {r: [k for k in SINKS_LATER.get(r, ()) if not KS.live(k)] for r in tot}
    for key, rs in (("H2.spill", [r for r in sp if not later[r]]), ("H2.wait", [r for r in sp if later[r]])):
        if rs:
            r = max(rs, key=lambda r: sp[r] - (0.60 if r in wants else 0.25))
            most = 0.60 if r in wants else 0.25
            c(key, "spilled of what was made, the worst: %s%s" % (r, " (its doctrine's own)" if r in wants else ""), round(
                sp[r], 3), "<= %.2f" % most, sp[r] <= most + 1e-9, ["spill:" + r], later=later[r],
              spill={k: round(sp[k], 3) for k in rs if sp[k] > 0})
    # H3, H4: every maker at work, everything used
    act = sorted((m.active.get(k, 0.0) / T, k) for k in built if (ECO.row(k) or {}).get("makes"))
    if act:
        low = [(v, k) for v, k in act if v < (0.05 if KS.field(k, "tier", 2) in ("A", "old") else 0.03)]
        v, k = (low or act)[0]
        c("H3", "the least active maker (%s), a share of the hours" % k, round(v, 3), ">= 0.05", not low,
          active={k_: round(v_, 3) for v_, k_ in act})
    use = []
    for r in tot:
        if makes.get(r) and tot[r]["made"] > 1e-6:
            # (a row that eats it at 0.0 names a use of its own code's, on occasion: a cover shut, a crown worn out)
            steady = r in USED or any(((ECO.row(k) or {}).get("eats") or {}).get(r) for k in eats.get(r) or ())
            # (the short form, ECONOMY 11: what only fills its stock for the first time is not lost - of the rest)
            laid = max(0.0, tot[r]["end"] - tot[r]["start"]) if rule == "short" else 0.0
            v = tot[r]["used"] / max(1e-9, tot[r]["made"] - laid) if tot[r]["made"] - laid > 1e-6 else 1.0
            need = 0.30 if steady and not later[r] else 0.0
            use.append((v >= need if need else tot[r]["used"] > 0.0 or not steady or bool(later[r]), v, r, need, steady))
    if use:
        ok, v, r, need, steady = min(use, key=lambda x: (x[0], x[1] - x[3]))
        c("H4", "used of what was made%s, the least: %s%s" % (" and not laid up" if rule == "short" else "", r, "" if steady else
                                                             " (%s)" % SOMETIMES.get(r, "nobody yet")),
          round(v, 3), ">= 0.30" if need else "> 0" if steady else "-", ok, use={x[2]: round(x[1], 3) for x in use},
          waits={x[2]: later[x[2]] for x in use if later[x[2]]})
    # H5: the decks' power (a blackout's own dark is the lever's: read by its signature, it does not decide here)
    forced = run.sc.kind == "blackout"
    full = [m.band[d]["full"] / T for d in range(3)]
    b = 0.70 if small else 0.85
    c("H5.bank", "each deck's bank at 0.6 or more, of the hours", [round(x, 3) for x in full], ">= %.2f" % b, min(full) >= b,
      ["bank:%d" % (d + 1) for d in range(3) if full[d] < b] or ["bank:1", "bank:2", "bank:3"], info=forced)
    half = [m.avg("bank50:%d" % (d + 1)) for d in range(3)]
    c("H5.half", "each deck's bank at 0.5 or more, of the hours", [round(x, 3) for x in half], ">= 0.80", min(half) >= 0.80,
      ["bank:%d" % (d + 1) for d in range(3) if half[d] < 0.80], info=forced)
    dark = [m.band[d]["failed"] for d in range(3)]
    c("H5.dark", "deck-hours dark, deck by deck", [round(x, 2) for x in dark], "0", sum(dark) <= 1e-6,
      ["failed:%d" % (d + 1) for d in range(3)], info=forced)
    rel = [m.band[d]["release"] / T for d in range(3)]
    c("H5.release", "hours letting women go for want of power", [round(x, 3) for x in rel], "<= 0.01", max(rel) <= 0.01,
      ["release:%d" % (d + 1) for d in range(3)], info=forced)
    # H6: the lines with a live maker at their marks; the others on their founding values, asked for by nobody
    for k, (lo, share) in LINE_OK.items():
        if ("ok:" + k) in m.mean:
            v = m.avg("ok:" + k)
            c("H6." + k, "%s at %.2f or more%s, of the hours" % (k, lo, " by day" if k == "torque" else ""), round(v, 3),
              ">= %.2f" % share, v >= share, ["line:" + k])
    if ECO._modelled(hive, "rhythm"):
        c("H6.rhythm", "the mean rhythm", round(m.avg("rhythm"), 3), ">= 0.50", m.avg("rhythm") >= 0.5)
    if ECO._modelled(hive, "water"):
        c("H6.drink", "hours the drinking was short", round((m.debt.get("water") or [0, 0, 0.0])[2], 2), "0",
          not m.debt.get("water"), ["debt:water"])
    need = ECO.needs(w.H, hive)
    off, idle = [], []
    for k, v0 in ECO.LINE0.items():
        if ECO._modelled(hive, k) or m.modelled.get(k) or k == "brine" and ECO._strings(hive):
            continue                                    # (a live maker - or the brine, once a string of cells stands in it)
        idle.append(k)
        for d, x in enumerate(v0) if isinstance(v0, list) else ((None, v0),):
            e = m.mean.get(k if d is None else "%s%d" % (k, d + 1))
            if e and (abs(e[2] - x) > 1e-6 or abs(e[3] - x) > 1e-6) and k not in ("heat", "nerve", "calm"):
                off.append("%s moved %.2f..%.2f from its founding %.2f" % (k, e[2], e[3], x))
        if need.get(k):
            off.append("%s asked for (%.2f) with nobody to make it" % (k, need[k]))
    if idle and not (run.sc.kind == "sabotage" and off):
        c("H6.founding", "lines with no live maker off their founding values", len(off), "0", not off, basis="fallback",
          why="; ".join(off[:3]), lines=idle)
    # H7: no body past its marks in the hive's normal work
    n = len({x[1] for x in m.floor} | set(m.asks))
    c("H7", "women whose body failed in the hive's hands", n, "0", n == 0, ["floor"], floor=m.floor[:20])
    # H8, H9: the wards, the movers
    v = m.avg("rec_ok", 1.0)
    late = [k for k in WARDS_LATER if not KS.live(k)]
    c("H8.full", "hours the recovery places are at most 95 % full", round(v, 3), ">= 0.80", v >= 0.80, later=late,
      recovery=round(m.avg("recovery"), 3))
    c("H8.wait", "women due out for a body's reason and still waiting after a day", len(m.long), "0", not m.long, ["waiting"],
      later=late)
    n = m.n
    v = (n["made"] + n["short"]) / max(1.0, n["offered"])
    c("H9.load", "moves wanted over the moves the movers could take", round(v, 3), "<= 0.90", v <= 0.9, ["late"],
      per_gh={k: round(n[k] / T, 2) for k in ("offered", "made", "short", "landed")},
      trip_gh=[round(m.trip[0] / max(1, m.trip[1]), 2), round(m.trip[2], 2)])
    c("H9.late", "urgent moves more than 2 gh late", len(m.late), "0", not m.late, ["late"])
    # H10: the missions' serum and charge
    if makes.get("serum"):
        k = n["dosed"] + n["undosed"]
        c("H10.dosed", "missions that left with a dose", round(n["dosed"] / max(1, k), 3), ">= 0.70",
          not k or n["dosed"] >= 0.7 * k, ["dose"])
    else:
        c("H10.dosed", "no live press: the founding serum, doses left", tot["serum"]["end"], "-", True, basis="fallback",
          info=True)
    k = n["dosed"] + n["undosed"] + n["lapsed"]         # (the hive is patient: 5.9 - but a mission that waits for good is none)
    c("H10.grounded", "missions given up at home for want of a dose, of all planned", round(n["lapsed"] / max(1, k), 3),
      "<= 0.30", n["lapsed"] <= 0.3 * k, ["lapsed"], basis="live" if makes.get("serum") else "fallback",
      info=not makes.get("serum"))
    if makes.get("charge"):
        c("H10.flown", "planned launches flown", round(n["flown"] / max(1, n["planned"]), 3), ">= 0.70",
          not n["planned"] or n["flown"] >= 0.7 * n["planned"], ["launch"])
    else:
        # (a line with no live maker is there for its users on its founding value: a ship has to be able to go on it)
        c("H10.flown", "no live spire: launches planned and flown", [n["planned"], n["flown"]], "some", not n["planned"] or
          n["flown"] > 0, ["launch"], basis="fallback", info=True)
    # H11, H12
    v = m.avg("holding")
    c("H11", "the share of the women in the wards and pens", round(v, 3), "0.35-0.65", 0.35 <= v <= 0.65)
    stuck = {k: round(x, 2) for k, x in m.down.items()}
    slept = m.dorm is not None and m.dorm[1] > 0 and m.dorm[2] > 0
    c("H12", "hours of deadlock: a line down and nothing in its place, a debt past its day", round(sum(stuck.values()) + (
        max(0.0, old - 24.0)), 2), "0", not stuck and old <= 24.0 and not slept, ["down:" + k for k in stuck] + [
            "old:" + r for r in m.debt], stuck=stuck, dormant=m.dorm)
    c("H12.loose", "the longest a woman stood loose in the halls with nobody taking her up (gh)", round(m.alone, 1), "<= 24",
      m.alone <= 24.0, ["loose"])
    c("H12.mend", "the longest a machine stood torn with no part to mend it with (gh)", round(m.unmended, 1), "<= 24",
      m.unmended <= 24.0, ["torn"], waiting=sorted(m.torn))
    if run.sc.kind != "steady":
        signature(run, side, c)
    res["checks"] = out
    res["means"] = {k: [round(e[0] / e[1], 4), round(e[2], 4), round(e[3], 4)] for k, e in sorted(m.mean.items()) if e[1] > 0}
    res["moves"] = dict({k: n[k] for k in ("decisions", "ran out", "offered", "made", "short", "landed")}, why=m.why,
                        late=len(m.late), most=m.most,
                        trip_gh=[round(m.trip[0] / max(1, m.trip[1]), 2), round(m.trip[2], 2)])
    res["missions"] = dict({k: n[k] for k in ("dosed", "undosed", "lapsed", "planned", "flown")}, taken=hive["stats"].get(
        "taken", 0) - m.taken0, lost=hive["stats"].get("lost", 0) - m.lost0, known=len(hive.get("known") or {}),
        kinds={k: sum(1 for e in m.seen.values() if e["kind"] == k) for k in sorted({e["kind"] for e in m.seen.values()})})
    res["built"] = built
    res["blind"] = m.blind
    res["hand"] = dict({k: round(v, 1) for k, v in sorted(m.hand.items())}, still=round(m.still, 1)) if m.hand else {}
    res["loose"] = {"let go": m.n["loose"], "met": m.n["met"], "now": len(m.adrift), "longest_gh": round(m.alone, 2)}
    res["empty"] = {}
    for k, e in sorted(m.empty.items(), key=lambda x: -x[1][0]):
        h = max(e[0], 1e-9)
        res["empty"][k] = {"gh": round(e[0], 2), "asked": round(e[1] / h, 2), "sent": e[5], "shift": e[3], "why": {
            t: round(v / h, 3) for t, v in sorted(e[2].items(), key=lambda x: -x[1])}}
        if e[4][0] > 0.0:
            res["empty"][k].update(want=round(e[4][1] / e[4][0], 3), fit=round(e[4][2] / e[4][0], 3))
        if k in m.near:
            res["empty"][k]["tie"] = [round(m.near[k], 3), AL.PAIR_TIE]
    res["end"] = ECO.view(hive)
    res["events"] = [e["text"] for e in w.H.events][-30:]
    if run.sc.note:
        res["lever"] = {"gh": round(run.sc.done_t / GH, 2), "what": run.sc.note}
    res["first_wrong"] = first_wrong(out)
    res["rows"] = m.rows


def first_wrong(checks):
    """The first moment something went wrong that decides (else the first of the rest): {"gh", "key", "why"} or None."""
    for dec in (True, False):
        f = sorted((e["first"], e["key"], e.get("why")) for e in checks if not e["pass"] and e["decides"] == dec and "first" in e)
        if f:
            return {"gh": f[0][0], "key": f[0][1], "why": f[0][2], "decides": dec}
    return None


# what a lever on a kind's device must do to the kinds behind it (10.4): the most their rate may be while it lasts
BEHIND = {("stepmill", "jam"): (("carousel", 0.34), ("drover", 0.02), ("lavage", 0.02), ("ignition", 0.02))}


def signature(run, side, c):
    """What the scenario must show (ECONOMY 10.4), read from its trace: nothing here makes it happen.  A part whose kind
    is not live is left out."""
    from sentient.hollow import cantor as CT, economy as ECO, kindspec as KS
    sc, m, tr, w = run.sc, run.m, run.tr, run.w
    hive = w.hive
    if sc.kind == "surge":
        v = m.avg("holding")
        c("S.holding", "the share of the women in the wards and pens", round(v, 3), "<= 0.65", v <= 0.65)
        v = m.avg("rec_ok", 1.0)
        c("S.recovery", "hours the recovery places are at most 95 % full", round(v, 3), ">= 0.80", v >= 0.80)
        f0 = min(1.5, max(0.3, sum(FILL) / 2.0 / 0.7))
        f = CT._fill(w.H, hive)
        c("S.takings", "the gap between takings, x (0.5 + 0.5 fill), against a usual hive's", [round(0.5 + 0.5 * f, 3), round(
            0.5 + 0.5 * f0, 3)], "longer", f > f0)
        return
    if sc.done_t is None:
        c("S.lever", "the lever pulled", "never", "once", False)
        return
    t0 = sc.done_t / GH
    pre = [x for x in tr.t if x["gh"] <= t0 + 1e-6]
    post = [x for x in tr.t if x["gh"] > t0 + 1e-6]
    if not pre or not post:
        c("S.lever", "beats before and after the lever", [len(pre), len(post)], "some", False)
        return
    stop = sc.window() / GH

    def mean(xs, f):
        xs = [f(x) for x in xs]
        return sum(xs) / len(xs) if xs else 0.0

    def back(key, f, frm, what, within=24.0, first=()):
        """The first moment from frm on that f holds: gh after frm; short when it never does (a run that ends before the
        day is up only says so)."""
        hit = next((x["gh"] for x in post if x["gh"] >= frm - 1e-6 and f(x)), None)
        left = post[-1]["gh"] - frm
        v = round(hit - frm, 2) if hit is not None else "not in %.1f gh" % left
        c("S.back" + key, what, v, "<= %g gh" % within, hit is not None and hit - frm <= within or hit is None and left < within,
          first)
        return hit
    if sc.kind == "decline":
        c("S.takings", "women taken meanwhile", hive["stats"].get("taken", 0) - m.taken0, "0",
          hive["stats"].get("taken", 0) == m.taken0)
        a, b = (mean(xs, lambda x: x["work"] / max(1.0, x["women"])) for xs in (
            side.tr.t if side is not None else pre, [x for x in post if side is None or x["gh"] <= stop + 1e-6]))
        c("S.graded", "the share of the women at the machines in the day after the loss, and in a twin that lost nobody"
          if side is not None else "the share of the women at the machines after the loss, and before it",
          [round(b, 3), round(a, 3)], ">= half of it", b >= 0.5 * a)
        ok = m.dorm is None or not m.dorm[1] or not m.dorm[2]
        c("S.dormant", "dormant with people still in it", "no" if ok else m.dorm, "no", ok)
        return
    if sc.kind == "blackout":
        d = sc.deck - 1
        dark, h = [x for x in post if x["band"][d] == "failed"], m.band[d]["failed"]
        c("S.dark", "deck %d dark (gh)" % sc.deck, round(h, 2), "> 0", h > 0)
        if h > 0 and not dark:
            c("S.back", "deck %d lit again (gh)" % sc.deck, round(h, 2), "<= 24 gh", True)     # (within a beat)
        if dark:
            c("S.holds", "women left in its powered machines, and machines at work, in the dark", [
                max(x["powered"][d] for x in dark), max(x["works"][d] for x in dark)], "0, 0",
              not any(x["powered"][d] or x["works"][d] for x in dark))
            low = [min(x["bank"][e] for x in dark) for e in range(3) if e != d]
            was = [pre[-1]["bank"][e] for e in range(3) if e != d]
            c("S.others", "the other decks' banks and the battery's cells, before and at their lowest", [
                [round(x, 2) for x in was + [pre[-1]["lumen"]]], [round(x, 2) for x in low + [min(x["lumen"] for x in dark)]]],
              "lower", any(b < a - 1e-6 for a, b in zip(was + [pre[-1]["lumen"]], low + [min(x["lumen"] for x in dark)])))
            back("", lambda x: x["band"][d] != "failed", dark[0]["gh"], "deck %d lit again (gh)" % sc.deck)
    elif sc.kind == "no_heart":
        c("S.heart", "a heart in her place when the lever came", sc.cut, "1", sc.cut > 0, ["heart"])
        if not sc.cut:
            return                                      # (nothing was done to the hive: nothing more to read)
        c("S.flow", "the flow in the next hour", round(min(x["line"]["flow"] for x in post if x["gh"] <= t0 + 1.0 + 1e-6), 3),
          "<= 0.25", min(x["line"]["flow"] for x in post if x["gh"] <= t0 + 1.0 + 1e-6) <= 0.25)
        st = float(hive["eco"].get("stumble_t") or 0.0) / GH - t0
        c("S.stumble", "the Choir's decisions slowed (gh)", round(st, 2), "1 and a beat", 0.0 < st <= 1.0 + run.dt / GH + 1e-6)
        # (10.4's "within the next decision" - of those at which a woman who may be it is free: nobody is pulled out of a
        # session for it, and until somebody passes the gate the comfort lamps warm the wards - audit F1(3))
        hit = next((x["gh"] for x in post if x["occ"].get("inmost", 0) + x["due"].get("inmost", 0) > 0), None)
        frm = min([g for g in m.heirs if g > t0] + [hit or 1e9])
        frm = frm if frm < 1e9 else t0
        back(".chosen", lambda x: x["occ"].get("inmost", 0) + x["due"].get("inmost", 0) > 0, frm,
             "a new heart chosen, once a woman who may be it is free (%s gh after the stop)" % _g(round(frm - t0, 1)),
             CT.V2_STEP * CT.STUMBLE_X / GH + 2.0 * run.dt / GH, ("heart",))
        back(".heart", lambda x: x["occ"].get("inmost", 0) > 0, frm, "the new heart in her place, from then on (gh)", 6.0,
             ("heart",))
        back(".flow", lambda x: x["line"]["flow"] >= 0.5, t0, "the flow back at 0.5 (gh)", 24.0, ("heart",))
    elif sc.kind == "wounds":
        c("S.mend", "the wounded mended, x a body's own pace, at least and at most", [min(sc.pace), max(sc.pace)] if sc.pace else
          "nobody", "> 0", bool(sc.pace) and min(sc.pace) > 0)
        if side is not None:
            by, ks = {round(x["gh"], 3): x for x in side.tr.t}, KS.kinds_making("ichor", 2)
            two = [(x, by[round(x["gh"], 3)]) for x in post if x["gh"] <= stop + 1e-6 and round(x["gh"], 3) in by]
            v = max([(a["ichor"][0] or 0.0) - (b["ichor"][0] or 0.0) for a, b in two] or [0.0])
            c("S.target", "F1(6): the ichor target over its twin's, at most", round(v, 2), "0", bool(two) and v <= 1e-6)
            # (the chain the audit names - a fight, less ichor, more sessions for it - by the long way: what the mending
            # took from the surplus is not there when the hive's own use comes to it.  Shown; the target is what decides)
            v = max([(a["needs"].get("ichor", 0.0) - b["needs"].get("ichor", 0.0), b["ichor"][1] - a["ichor"][1]) for a, b in two]
                    or [(0.0, 0.0)])
            c("S.need", "the need of ichor over its twin's, at most, %s ml mended away" % _g(v[1]), round(v[0], 3), "<= 0.01",
              bool(two) and v[0] <= 0.01, info=True)
            v = max([sum(a["occ"].get(k, 0) + a["due"].get(k, 0) - b["occ"].get(k, 0) - b["due"].get(k, 0) for k in ks)
                     for a, b in two] or [0])
            c("S.seats", "F1(6): women at the ichor's makers or on the way there over its twin's, at most", v, "0",
              bool(two) and v <= 0)
    else:
        made = [r for r in (ECO.row(sc.dev) or {}).get("makes") or () if r in ECO.LINE0]
        lines = sorted({k.split(":")[1].partition("@")[0] for k in sc.keys if k.startswith("line_zero:")}) or made
        if not any(k.startswith("line_zero:") for k in sc.keys):
            off = [x for x in post if not x["runs"].get(sc.dev, True)]
            c("S.stopped", "%s stopped (beats)" % _noun(sc.dev), len(off), "> 0", bool(off))
            stop = back("", lambda x: x["runs"].get(sc.dev, True), t0, "%s running again, by a Wright's hand (gh)" % _noun(
                sc.dev)) or post[-1]["gh"]
        win = [x for x in post if x["gh"] <= stop + 1e-6] or post[:1]

        def lv(x, k):
            v = x["line"].get(k, 0.0)
            return min(v) if isinstance(v, list) else v
        for k in lines:
            v, was = min(lv(x, k) for x in win), mean(pre, lambda x: lv(x, k))
            fl = getattr(ECO, "SAB_FLOOR", {}).get(k, 0.0)
            if k in ("heat",):
                continue                                # (a dynamo's warmth: a share of its deck's)
            c("S.%s" % k, "%s at its lowest (before: %.2f)" % (k, was), round(v, 3), "<= %.2f" % (fl + 0.05), v <= fl + 0.05)
            if k in FB_OF:
                on = any(FB_OF[k][0] in x["fb"] for x in win)
                c("S.%s.fb" % k, "the aliens' own fallback (%s)" % FB_OF[k][0], "at work" if on else "never", "at work", on)
            if k in ("torque", "sap", "pneuma", "water", "rhythm"):
                a, n = mean(pre, lambda x: x["needs"].get(k, 0.0)), max(x["needs"].get(k, 0.0) for x in win)
                all_ = k == "torque"                    # (10.4: "the Cantor's torque need 1.0"; the others: it rises)
                c("S.%s.need" % k, "the Cantor's need of %s (before: %.2f)" % (k, a), round(n, 2), ">= 0.95" if all_ else
                  "more", n >= 0.95 if all_ else n > a + 1e-6 or n >= 0.95)
            back("." + k, lambda x: lv(x, k) >= 0.8 * was, stop, "%s back at 0.8 of what it was (gh)" % k)
        for k, most in BEHIND.get((sc.dev, sc.eff), ()):
            if KS.live(k) and any(k in x["runs"] for x in win):
                v = min(x["rate"].get(k, 0.0) for x in win)
                c("S.%s" % k, "%s's rate meanwhile" % _noun(k), round(v, 3), "<= %.2f" % most, v <= most)
        if (sc.dev, sc.eff) == ("lung", "still"):
            a, b = mean(pre, lambda x: x["landed"]), mean(win, lambda x: x["landed"])
            c("S.moves", "moves landed a gh, before and meanwhile", [round(a, 2), round(b, 2)], "fewer", b <= a)
        if (sc.dev, sc.eff) == ("inmost", "bleed"):
            for d in range(3):
                a, b = pre[-1]["line"]["heat"][d], min(x["line"]["heat"][d] for x in win)
                c("S.heat%d" % (d + 1), "deck %d's heat, before and at its lowest" % (d + 1), [round(a, 2), round(b, 2)], "lower",
                  b < a)
    if sc.kind == "sabotage":
        c("S.free", "nobody sent to work for the player's hand (gh)", round(m.still, 1), "<= 24", m.still <= 24.0, ("still",))
    if side is not None:
        # F1(2): over the lever's window the hive plans no more held hours than its twin, and no woman is held longer
        # at work or in a distressing kind than hers (the Cantor never makes up for the player's hand on the women)
        other = {round(x["gh"], 3): x["planned"] for x in side.tr.t}
        end = sc.window() / GH
        v = max([x["planned"] - other[round(x["gh"], 3)] for x in post if x["gh"] <= end + 1e-6 and round(x["gh"], 3) in other]
                or [0.0])
        c("S.F1.hours", "F1(2): the hive's planned held hours over its twin's, at most", round(v, 2), "<= 0.05", v <= 0.05)
        mine, hers = (x.then or (x.held, x.expo) for x in (tr, side.tr))        # (a run that ends before the window: to its end)
        for i, what in ((0, "held at work"), (1, "in a distressing kind")):
            a, b = mine[i], hers[i]
            most = max([(a.get(x, 0.0) - b.get(x, 0.0), x) for x in set(a) | set(b)] or [(0.0, "nobody")])
            c("S.F1.%s" % ("held", "expo")[i], "F1(2): one woman's hours %s over her twin's, at most (%s)" % (what, most[1]),
              round(most[0], 2), "<= 0.05", most[0] <= 0.05)


LOOKS = (2, 5)                          # H13: the runs at each step at a first look, and for what then seems apart
SURE = 2.5                              # how many standard errors of a difference are the dice's (more: one time in fifty)


def step_check(res, same, other):
    """H13: the means of the banks, the lines and the stocks (each a share of its cap) at another step within 5 % of their
    full scale.  One run's means wander with the dice, more than a step moves them in a small hive or a short run: so
    `same` are more runs at res's own step and `other` the runs at the other one - the same hive, women and scenario,
    other dice -, their averages are compared, and what the dice alone may make of the difference is not held against the
    step.  Few runs know their dice badly: under LOOKS[-1] of them no more than the bound itself is put down to them."""
    caps = {r: max(1e-9, t["cap"]) for r, t in res["totals"].items()}
    one, two, apart = [res] + list(same), list(other), []
    for k in res["means"]:
        if not (k.startswith("S:") or k.rstrip("123") in ("bank", "heat", "nerve", "calm") or k in (
                "torque", "sap", "water", "pneuma", "rhythm", "flow", "temper", "charge", "brine")):
            continue
        scale = caps.get(k[2:], 1.0) if k.startswith("S:") else 1.0
        a, b = ([r["means"].get(k, (0.0,))[0] / scale for r in rs] for rs in (one, two))
        ma, mb, free = sum(a) / len(a), sum(b) / len(b), len(a) + len(b) - 2
        var = (sum((x - ma) ** 2 for x in a) + sum((x - mb) ** 2 for x in b)) / free if free else 0.0
        dice = SURE * math.sqrt(var * (1.0 / len(a) + 1.0 / len(b)))
        dice = min(dice, 0.05) if len(two) < LOOKS[-1] else dice
        apart.append((round(max(0.0, abs(ma - mb) - dice), 4), k.replace("S:", ""), round(mb - ma, 4), round(dice, 4)))
    apart.sort(key=lambda x: (-x[0], -abs(x[2]), x[1]))
    v = apart[0] if apart else (0.0, "nothing", 0.0, 0.0)
    return {"id": "H13", "key": "H13", "what": "the means at %g s steps and at %g s (%d, %d runs): %s %s apart, up to %s by "
            "the dice" % (res["dt"], other[0]["dt"], len(one), len(two), v[1], _g(abs(v[2])), _g(v[3])),
            "value": round(v[0], 3), "bound": "<= 0.05", "pass": v[0] <= 0.05, "decides": decides("H13", res["rule"]),
            "basis": "live", "runs": [len(one), len(two)], "apart": [list(x) for x in apart if abs(x[2]) > 0.05]}


def step_runs(res, kw):
    """H13 of a steady cell (kw: its arguments): a first look at a few runs of each step, more dice for what seems apart
    in it, and only what still is called short.  Adds the check to the result, and returns it."""
    same, other, e = [], [], None
    for n in LOOKS:
        same += [run_cell(**dict(kw, dice=i, wide=False)) for i in range(len(same) + 1, n)]
        other += [run_cell(**dict(kw, dice=i, dt=20.0, wide=False)) for i in range(len(other), n)]
        e = step_check(res, same, other)
        if e["pass"]:
            break
    res["checks"].append(e)
    res["first_wrong"] = first_wrong(res["checks"])
    return e


# ====================================================================== the page, the files
BLOCKS, PLAIN = "\u2581\u2582\u2583\u2584\u2585\u2586\u2587\u2588", "_.:-=+*#"


def spark(vals, n, lo=0.0, hi=1.0, pick=min, marks=BLOCKS):
    """The values in at most n marks, each its share of them (pick: their worst, or their mean) from lo to hi."""
    vals = [v for v in vals if v is not None]
    if not vals:
        return " " * n
    k = min(n, len(vals))
    out = []
    for i in range(k):
        part = vals[i * len(vals) // k:max(i * len(vals) // k + 1, (i + 1) * len(vals) // k)]
        f = (pick(part) - lo) / (hi - lo) if hi > lo else 0.0
        out.append(marks[max(0, min(7, int(f * 8.0)))])
    return "".join(out).ljust(n)


def _mean(xs):
    return sum(xs) / float(len(xs))


def _f(v):
    """A value as the page shows it: .64, 1, 12.3, [.2 .3], a word."""
    if isinstance(v, (list, tuple)):
        return "[%s]" % " ".join(_f(x) for x in v)
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return str(v)
    t = _g(v)
    return t[1:] if t.startswith("0.") else "-" + t[2:] if t.startswith("-0.") else t


def _s(v):
    """A stock's or a rate's number in two figures."""
    v = float(v)
    return "%.0f" % v if abs(v) >= 9.95 else _f(round(v, 1) if abs(v) >= 1 else round(v, 2))


def when(gh):
    """A moment of the run on the hive's clock: day 1 23:12 (day 0 begins at 06:00)."""
    m = int(round((gh + 6.0) * 60.0))
    return "day %d %02d:%02d" % (m // 1440, m // 60 % 24, m % 60)


def page(res, width=118, plain=False):
    """The run on one screen: the hours as small bars, every check with its number and its bound, what went wrong first
    and why.  A star marks the checks that decide under the rule."""
    name = "hollow_economy  %s %s  seed %d  %s" % (res["size"], res["doctrine"], res["seed"], res["scenario"])
    if res.get("skipped"):
        return "%s\n  skipped: %s" % (name, res["skipped"])
    marks = PLAIN if plain else BLOCKS
    rows, tot, means = res["rows"], res["totals"], res["means"]
    n = 24
    step = max(1.0, len(rows) / float(n))
    ms, mv, H = res["missions"], res["moves"], max(1e-9, res["days"] * 24.0)
    out = ["%s  %g days at %g s, %s, legs: %s" % (name, res["days"], res["dt"], res["tier"], res["legs"]),
           "  rule: %s, %d of %d kinds live; founded in %.1f s, run in %.1f s, %.1f ms a beat (the longest %.0f)" % (
               res["rule"], len(res["live"]) - len(res["as_live"]), res["kinds"], res["secs"]["plan"] + res["secs"]["found"],
               res["secs"]["run"], res["secs"]["beat_ms"], res["secs"]["beat_max_ms"])]
    if res["as_live"]:
        out += _wrap("NOT THE GAME AS IT IS - taken as live by their rows alone, the gaps in them as designed: %s" % ", ".join(
            res["as_live"]), width, 2, 4)
    out.append("  women %d -> %d of %d places, crew %d, %d devices; taken %d, gone %d" % (
        res["women0"], res["women"], res["capacity"], res["crew"], res["devices"], ms["taken"], ms["lost"]))
    if res.get("lever"):
        out.append("  the lever at %.1f gh (%s): %s" % (res["lever"]["gh"], when(res["lever"]["gh"]), res["lever"]["what"]))
    out.append("  a mark is %.3g gh: a bank's or a line's worst, the others' mean; stocks: now/cap +made -used ~spilled a gh" % (
        step,))
    cells = []

    def line(label, key, m):
        cells.append("%-8s %s min %-3s avg %-3s now %s" % (label[:8], spark([r.get(key) for r in rows], n, marks=marks),
                                                           _f(m[1]), _f(m[0]), _f(rows[-1].get(key, 0.0)) if rows else "-"))
    for d in (1, 2, 3):
        line("bank %d" % d, "bank%d" % d, means["bank%d" % d])
    founding = next((e["lines"] for e in res["checks"] if e["key"] == "H6.founding"), [])
    for k in ("torque", "sap", "water", "pneuma", "rhythm", "flow", "temper", "charge", "brine"):
        if k not in founding and k in means:
            line(k, k, means[k])
    for k in ("heat", "nerve", "calm"):
        for d in (1, 2, 3):
            m = means.get("%s%d" % (k, d))
            if m and k not in founding and m[2] - m[1] > 0.02:
                line("%s %d" % (k, d), "%s%d" % (k, d), m)

    def group(label, key):
        cells.append("%-8s %s avg %s now %s" % (label, spark([r[key] / max(1.0, float(r["women"])) for r in rows], n, pick=_mean,
                                                            marks=marks), _s(_mean([r[key] for r in rows])), _s(rows[-1][key])))
    if rows:
        cells.append("%-8s %s now %d of %d" % ("women", spark([r["women"] for r in rows], n, 0, res["capacity"], _mean, marks),
                                               rows[-1]["women"], res["capacity"]))
        if res["loose"]["let go"]:
            cells.append("%-8s %s now %d; %d of %d met" % ("loose", spark([r["loose"] for r in rows], n, 0, max(
                r["women"] for r in rows), _mean, marks), res["loose"]["now"], res["loose"]["met"], res["loose"]["let go"]))
        group("wards", "holding")
        group("recovery", "recovery")
        group("machines", "working")
    quiet = []
    for r in sorted(tot, key=lambda r: (r != "lumen", r)):
        t = tot[r]
        if t["made"] + t["used"] + t["spill"] <= 1e-6:
            quiet.append("%s %s" % (r, _f(t["end"])))
            continue
        cells.append("%-8s %s %s/%s +%s -%s%s" % (r[:8], spark([x["S_" + r] for x in rows], n, 0, t["cap"], _mean, marks), _s(
            t["end"]), _s(t["cap"]), _s(t["made"] / H), _s(t["used"] / H), " ~" + _s(t["spill"] / H) if t["spill"] > 0 else ""))
    half = (width - 4) // 2
    for a in range(0, len(cells), 2):
        out.append(("  " + cells[a].ljust(half) + ("  " + cells[a + 1] if a + 1 < len(cells) else "")).rstrip())
    if founding:
        out += _wrap("no live maker, on their founding values: %s" % ", ".join(founding), width, 2, 6)
    if quiet:
        out += _wrap("stocks nothing touched: %s" % ", ".join(quiet), width, 2, 6)
    out += _wrap("moves a gh: %s wanted of %s the movers could take, %s landed; a trip %s gh (the longest %s), at most %d "
                 "under way; why: %s" % (_f((mv["made"] + mv["short"]) / H), _f(mv["offered"] / H), _f(mv["landed"] / H), _f(
                     mv["trip_gh"][0]), _f(mv["trip_gh"][1]), mv["most"], ", ".join("%s %d" % (k, v) for k, v in sorted(
                         mv["why"].items(), key=lambda x: -x[1])[:7]) or "-"), width, 2, 6)
    # (the makers of what a check is short of first: they are why)
    tell = " ".join(str(c.get("why")) for c in res["checks"] if not c["pass"])
    for k, e in sorted(res["empty"].items(), key=lambda x: " %s " % x[0] not in tell.replace("(", " "))[:5]:
        if e["gh"] >= 0.1 * H:
            more = {Meter.WORDS[2]: " (want %s x %s at best)" % (_f(e["want"]), _f(e["fit"])) if "want" in e else "",
                    Meter.WORDS[8]: " (the closest tie %s, a pair takes %s)" % tuple(_f(x) for x in e["tie"]) if "tie" in e else ""}
            out += _wrap("%s wanted%s with places free %s gh, %s women asked: %s" % (
                k, " by the shift" if e.get("shift") else "", _f(e["gh"]), _f(e["asked"]), ", ".join("%s %d %%%s" % (
                    t, round(100 * v), more.get(t, "")) for t, v in list(e["why"].items())[:3])), width, 2, 6)
    if res["hand"]:
        out += _wrap("the player's hand on it, nobody sent to work for %s gh: %s" % (_f(res["hand"]["still"]), ", ".join(
            "%s %s gh" % (k, _f(v)) for k, v in res["hand"].items() if k != "still")), width, 2, 6)
    if res["blind"]:
        out += _wrap("why a place stays empty cannot be read from alloc.py any more: %s" % res["blind"], width, 2, 6)
    out += _wrap("missions: %s; %d towns known; launches planned %d, flown %d; left dosed %d, undosed %d, given up at home for want of a dose %d" % (
        ", ".join("%s %d" % x for x in sorted(ms["kinds"].items())) or "none", ms["known"], ms["planned"], ms["flown"],
        ms["dosed"], ms["undosed"], ms["lapsed"]), width, 2, 6)
    good = []
    for e in sorted(res["checks"], key=lambda e: not e["decides"]):
        star = "*" if e["decides"] else " "
        if e["pass"]:
            good.append("%s%s %s (%s)" % ("*" if e["decides"] else "", e["key"], _f(e["value"]), e["bound"]))
            continue
        out.append(_cut("SHORT %s %-10s %s: %s (%s)" % (star, e["key"], e["what"], _f(e["value"]), e["bound"]), width))
        if "first" in e:
            out += _wrap("from %.1f gh (%s): %s" % (e["first"], when(e["first"]), e.get("why")), width, 14)
        elif e.get("why"):
            out += _wrap(e["why"], width, 14)
        if e.get("later"):
            out += _wrap("(who will use it is not live yet: %s)" % (", ".join(e["later"]) if isinstance(
                e["later"], list) else e["later"]), width, 14)
    if good:
        text = _wrap("  ".join(good), width, 8)
        out.append("ok    " + text[0].strip())
        out += text[1:]
    f = res.get("first_wrong")
    out += _wrap("first wrong: %s" % ("nothing" if not f else "%.1f gh (%s), %s%s: %s" % (
        f["gh"], when(f["gh"]), f["key"], "" if f["decides"] else " (it does not decide)", f["why"])), width, 0, 13)
    if res.get("changed"):
        out += _wrap(res["changed"], width, 0, 13)
    return "\n".join(_cut(x, width) for x in out)


def _cut(t, width):
    return t if len(t) <= width else t[:width - 3] + "..."


def _wrap(t, width, pad, hang=None):
    """The text in lines of at most width, broken between words (two spaces keep an item whole)."""
    hang = pad if hang is None else hang
    lines, cur = [], " " * pad
    for w in t.split("  ") if "  " in t else t.split(" "):
        sep = "" if not cur.strip() else "  " if "  " in t else " "
        if cur.strip() and len(cur) + len(sep) + len(w) > width:
            lines.append(cur)
            cur, sep = " " * hang, ""
        cur += sep + w
    return lines + [cur]


NAMES = {"w:hold": "women in the wards", "w:work": "women at the machines", "w:recovery": "women in recovery",
         "w:loose": "women between places", "recovery": "recovery places taken", "holding": "the wards' share"}


def changed(res, out):
    """What is different from the run of the same cell that this one replaces in out: the checks that turned, the means
    that moved the most (a stock's as a share of its cap).  "" when there is none to compare with."""
    try:
        with open(os.path.join(out, cell_name(res) + ".json")) as f:
            old = json.load(f)
        if old.get("skipped") or res.get("skipped") or old["days"] != res["days"]:
            return ""
        was = {e["key"]: e for e in old["checks"]}
        turned = ["%s %s (%s -> %s)" % (e["key"], "met" if e["pass"] else "short", _f(was[e["key"]]["value"]), _f(e["value"]))
                  for e in res["checks"] if e["key"] in was and was[e["key"]]["pass"] != e["pass"]]
        moved = []
        for k, (v, _, _) in res["means"].items():
            v0 = (old["means"].get(k) or (None,))[0]
            cap = (res["totals"].get(k[2:]) or {}).get("cap") or 1.0 if k.startswith("S:") else 1.0
            if k.startswith(("w:", "occ:")):
                cap = max(1.0, float(res["women0"]))
            if v0 is not None and abs(v - v0) / cap >= 0.02 and not k.startswith(("ok:", "bank50", "rec_ok")):
                moved.append((abs(v - v0) / cap, "%s %s -> %s" % (NAMES.get(k, k.replace("S:", "").replace("occ:", "in ")),
                                                                  _f(v0), _f(v))))
        moved.sort(reverse=True)
        code = old["cell"].rsplit(" ", 1)[-1]
    except (OSError, ValueError, KeyError, TypeError, IndexError):
        return ""
    text = "; ".join(turned + [t for _, t in moved[:10]] + (["%d more" % (len(moved) - 10)] if len(moved) > 10 else []))
    return "against the run it replaces (%s): %s" % ("the same code" if code == code_hash() else "code " + code,
                                                     text or "nothing moved by more than 0.02")


def cell_name(res):
    t = "eco_%s_%s_%d_%s" % (res["size"], res["doctrine"], res["seed"], res["scenario"].replace(":", "-"))
    t += ("" if res["dt"] == GH else "_dt%g" % res["dt"]) + ("" if res["tier"] == "far" else "_" + res["tier"])
    ks = res.get("as_live") or ()
    if ks:
        from sentient.hollow import kindspec as KS
        t += "_as-live-" + ("all" if all(k in ks or KS.live(k) for k in KS.BLOCK_ORDER) else "+".join(ks) if len(ks) <= 6 else
                            "%d-%s" % (len(ks), hashlib.sha1(" ".join(ks).encode()).hexdigest()[:6]))
    return t


_CODE = []


def code_hash():
    """The game's Hollow and this tool as they are now: a cell of the matrix made by other code is made again."""
    if not _CODE:
        h = hashlib.sha1()
        files = [os.path.join(d, f) for d, _, fs in os.walk(os.path.join(ROOT, "sentient", "hollow")) for f in fs]
        files += [os.path.join(ROOT, "sentient", "life", "npc.py"), os.path.join(ROOT, "tests", "hollowstand.py"), DESIGN,
                  os.path.abspath(__file__)]
        for f in sorted(files):
            if f.endswith((".py", ".json")):
                with open(f, "rb") as fh:
                    h.update(fh.read())
        _CODE.append(h.hexdigest()[:12])
    return _CODE[0]


def cell_key(res):
    return "%s days %g rule %s legs %s code %s" % (cell_name(res), res["days"], res["rule"], res["legs"], code_hash())


def write_cell(res, out):
    """<out>/eco_<size>_<doctrine>_<seed>_<scenario>.json (everything but the hours), .csv (a row a game hour) and .txt
    (the page).  Returns the JSON's path."""
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, cell_name(res))
    rows = res.get("rows") or []
    with open(path + ".json", "w") as f:
        json.dump(dict({k: v for k, v in res.items() if k != "rows" and not k.startswith("_")}, cell=cell_key(res)), f, indent=1,
                  sort_keys=True, default=str)
    if res.get("skipped"):
        return path + ".json"
    keys = []
    for r in rows:
        keys += [k for k in r if k not in keys]
    order = {k: i for i, k in enumerate(keys)}
    late = [k for k in keys if k.startswith(("D_", "occ_"))]
    keys = [k for k in keys if k not in late] + sorted(late, key=lambda k: (k[:2], k, order[k]))
    with open(path + ".csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, restval="")
        w.writeheader()
        w.writerows(rows)
    with open(path + ".txt", "w", encoding="utf-8") as f:
        f.write(page(res) + "\n")
    return path + ".json"


# ====================================================================== a wave's check (plan 2.0)
# the waves' kinds, and what a run of the ledger can show of their own scenarios (the plan's "wave scenario it must show";
# the rest of those are the browser's, the minds' or a kind's own suite's)
WAVES = {
    1: (("inmost", "lung", "galvanic", "stepmill", "galley", "throatway"),
        ("no_heart", "sabotage:inmost:bleed:5", "sabotage:lung:still:5", "sabotage:stepmill:jam:5",
         "sabotage:galley:relief:5", "blackout:3")),
    2: (("yoke", "somnarium", "palate", "orchard", "arbour", "vigil"), ("decline", "surge")),
    3: (("carousel", "tally", "shelfward", "carillon", "lavage", "drover"), ("sabotage:stepmill:jam:5", "blackout:1")),
    4: (("orrery", "spinneret", "thorn", "bellows", "bloom"), ("wounds",)),
    5: (("censer", "consoler", "murmur", "ganglion", "ignition"), ("blackout:3",)),
    6: (("lattice", "mimic", "lexicon", "mindseye", "mirrorhands"), ("surge",))}


def wave(n, out, days=10.0, seeds=(3,), live=(), force=False, jobs=1, say=print, **kw):
    """What the closer of wave n runs (WP-Dn.Z): a labour and a harvest hive of every size, H13's step runs with them, and
    the wave's own scenarios in a small and a large hive, under the wave's rule.  Returns (results, those short)."""
    from sentient.hollow import kindspec as KS
    kinds, own = WAVES[n]
    base = dict(kw, days=days, rule="wave", live=tuple(live))
    cells = [dict(base, size=a, doctrine=b, seed=c, scenario="steady") for a in SIZES for b in ("labor", "harvest")
             for c in seeds]
    cells += [dict(base, size=a, doctrine="labor", seed=seeds[0], scenario=s) for s in own for a in ("small", "large")]
    miss = [k for k in kinds if not KS.live(k) and k not in live]
    say("wave %d: %s%s" % (n, ", ".join(kinds), " - NOT LIVE YET: " + ", ".join(miss) if miss else ""))
    res = matrix(cells, out, force, jobs, True, say)
    bad = [r for r in res if any(e["decides"] and not e["pass"] for e in r.get("checks") or ())]
    keys = sorted({e["key"] for r in bad for e in r["checks"] if e["decides"] and not e["pass"]})
    ran = sum(not r.get("skipped") for r in res)
    say("wave %d: %s" % (n, "short in %d of %d cells: %s" % (len(bad), ran, ", ".join(keys)) if bad else
                         "every check that decides is met in all %d cells" % ran))
    return res, bad


# ====================================================================== the matrix
HS_ = ["H%d" % i for i in range(1, 14)] + ["S"]


def table_row(res):
    """A cell in a line: . met, s short but not deciding, X short and deciding, - not read here."""
    name = "%-6s %-9s %3d %-24s" % (res["size"], res["doctrine"], res["seed"], res["scenario"])
    if res.get("skipped"):
        return "%s skipped: %s" % (name, res["skipped"])
    mark = []
    for h in HS_:
        es = [e for e in res["checks"] if e["id"] == h and e["bound"] != "-"]
        bad = [e for e in es if not e["pass"]]
        mark.append("%3s" % ("-" if not es else "." if not bad else "X" if any(e["decides"] for e in bad) else "s"))
    m, H = res["means"], max(1e-9, res["days"] * 24.0)
    dark = next(sum(e["value"]) for e in res["checks"] if e["key"] == "H5.dark")
    return "%s %3d>%3d/%3d %4s %4s %4s %6s %5s %5s  %s" % (
        name, res["women0"], res["women"], res["capacity"], _f(m["bank1"][0]), _f(m["bank2"][0]), _f(m["bank3"][0]), _f(dark),
        _f(res["moves"]["landed"] / H), _f(m["holding"][0]) if "holding" in m else "-", "".join(mark))


HEAD = "%-6s %-9s %3s %-24s %11s %4s %4s %4s %6s %5s %5s  %s" % (
    "size", "doctrine", "sd", "scenario", "women/place", "bk1", "bk2", "bk3", "dark h", "mv/gh", "hold", "".join("%3s" % h[
        -2:].lstrip("H") for h in HS_))


def _job(kw, out, h13):
    """One cell of the matrix, made and written (in its own process under --jobs)."""
    res = run_cell(**kw)
    if h13 and res["scenario"] == "steady":
        step_runs(res, kw)
    write_cell(res, out)
    return {k: v for k, v in res.items() if k not in ("rows", "end", "events")}


def matrix(cells, out, force=False, jobs=1, h13=False, say=print):
    """Every cell of the list ({size, doctrine, seed, days, scenario, dt, tier, legs, rule, live}) - one made before by the
    same code with the same arguments is kept (its JSON says so), so a stopped matrix goes on where it was.  Prints a
    line a cell; writes matrix.txt and matrix.json.  Returns the results."""
    out_t = [HEAD]
    if any(kw.get("live") for kw in cells):
        out_t.insert(0, "NOT THE GAME AS IT IS - taken as live by their rows alone, the gaps in them as designed: %s" % ", ".join(
            sorted({k for kw in cells for k in kw.get("live") or ()})))
    for t in out_t:
        say(t)
    done, todo = {}, []
    for i, kw in enumerate(cells):
        with as_live(kw.get("live") or ()) as taken:
            probe = dict(kw, scenario=Scenario(kw["scenario"], kw["days"]).text, rule=rule_of(kw["rule"]), as_live=list(taken))
        try:
            with open(os.path.join(out, cell_name(probe) + ".json")) as f:
                old = json.load(f)
        except (OSError, ValueError):
            old = None
        fresh = old is not None and old.get("cell") == cell_key(probe) and (
            not h13 or old["scenario"] != "steady" or any(e["id"] == "H13" for e in old["checks"]))
        if fresh and not force:
            done[i] = old
        else:
            todo.append(i)

    def line(i, kept):
        t = table_row(done[i]) + ("  (kept)" if kept else "")
        out_t.append(t)
        say(t)
    for i in sorted(done):
        line(i, True)
    if jobs > 1 and len(todo) > 1:
        import concurrent.futures as CF
        import multiprocessing as MP
        with CF.ProcessPoolExecutor(max_workers=jobs, mp_context=MP.get_context("fork")) as ex:
            fut = {ex.submit(_job, cells[i], out, h13): i for i in todo}
            for f in CF.as_completed(fut):
                done[fut[f]] = f.result()
                line(fut[f], False)
    else:
        for i in todo:
            done[i] = _job(cells[i], out, h13)
            line(i, False)
    res = [done[i] for i in range(len(cells))]
    ran = [r for r in res if not r.get("skipped")]
    tail = ["", "%d cells, %d skipped; short, by check (* decides), the worst cell of each:" % (len(res), len(res) - len(ran))]
    keys = []
    for r in ran:
        keys += [e["key"] for e in r["checks"] if e["key"] not in keys]
    for k in keys:
        bad = [(r, e) for r in ran for e in r["checks"] if e["key"] == k and not e["pass"]]
        if bad:
            r, e = max(bad, key=lambda x: _far(x[1]))
            tail.append(_cut("  %s %-10s %d of %d  %s %s %d %s: %s: %s (%s)" % (
                "*" if e["decides"] else " ", k, len(bad), sum(1 for x in ran if any(y["key"] == k for y in x["checks"])),
                r["size"], r["doctrine"], r["seed"], r["scenario"], e["what"], _f(e["value"]), e["bound"]), 160))
            if e["decides"] and e.get("why"):
                tail.append(_cut("%27s%s%s" % ("", "from %.1f gh: " % e["first"] if "first" in e else "", e["why"]), 160))
    for t in tail:
        say(t)
    with open(os.path.join(out, "matrix.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(out_t + tail) + "\n")
    with open(os.path.join(out, "matrix.json"), "w") as f:
        json.dump(res, f, indent=1, sort_keys=True, default=str)
    return res


def _far(e):
    """How far a check is from its bound (to name the worst cell), as far as its numbers say."""
    v = e["value"]
    v = v if isinstance(v, (int, float)) else (min(v) if e["bound"].startswith(">=") else sum(v)) if isinstance(
        v, list) and v and all(isinstance(x, (int, float)) for x in v) else 0.0
    return -v if e["bound"].startswith(">=") else v


# ====================================================================== the command line
def _names(text, all_, what):
    """a,b,c or all -> the names, checked."""
    got = list(all_) if text in (None, "", "all") else [x.strip() for x in text.split(",") if x.strip()]
    bad = [x for x in got if x not in all_] if what != "scenario" else []
    if bad or not got:
        raise ValueError("no such %s: %s (%s)" % (what, ", ".join(bad) or text, ", ".join(all_)))
    return got


def main(argv=None):
    ap = argparse.ArgumentParser(description="The factory's balance harness (economy_minds.md 10): a hive run for game "
                                             "days, read against its targets.")
    ap.add_argument("--size", default="small", choices=SIZES)
    ap.add_argument("--doctrine", default="labor", choices=DOCTRINES)
    ap.add_argument("--days", type=float, default=None, help="game days (3; a wave's check 10, a matrix 30)")
    ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--out", required=True, help="a directory outside the repository")
    ap.add_argument("--scenario", default="steady", help="%s; or all: each of them, a line each" % ", ".join(SCENARIOS))
    ap.add_argument("--dt", type=float, default=GH, help="clock seconds a beat (50 = a game hour)")
    ap.add_argument("--rule", default="auto", choices=("auto", "wave", "full", "short"),
                    help="which checks decide: a wave's (plan 2.0), the full targets, the test's; auto: a wave's until "
                         "every kind is live")
    ap.add_argument("--tier", default="far", choices=("far", "remote"), help="how far away the player is")
    ap.add_argument("--legs", default="estimate", choices=("estimate", "router"),
                    help="the moves' ways: the hive's estimate, or the plan's own graph (a whole build)")
    ap.add_argument("--as-live", default="", metavar="KINDS",
                    help="kinds not live yet taken as live by their registry rows alone (a,b,c; wave2: those of the waves up "
                         "to it; all): the balance a wave will leave, before its devices are written")
    ap.add_argument("--no-h13", action="store_true", help="skip the runs at a 20 s step (steady runs)")
    ap.add_argument("--no-twin", action="store_true", help="skip a lever's twin run (F1(2))")
    ap.add_argument("--strict", action="store_true", help="exit 1 when a check that decides is short")
    ap.add_argument("--plain", action="store_true", help="the page in plain characters")
    ap.add_argument("--wave", type=int, choices=sorted(WAVES), help="a wave's whole check (plan 2.0) in one table; exits 1 "
                                                                    "when a check that decides is short")
    ap.add_argument("--matrix", action="store_true", help="sizes x doctrines x seeds x scenarios, a line a cell, resumed")
    ap.add_argument("--sizes", default="all")
    ap.add_argument("--doctrines", default="all")
    ap.add_argument("--seeds", default=None, help="(1,2,3; a wave's check 3)")
    ap.add_argument("--scenarios", default="steady")
    ap.add_argument("--h13", action="store_true", help="the matrix's steady cells at a 20 s step too")
    ap.add_argument("--jobs", type=int, default=1, help="cells made side by side")
    ap.add_argument("--force", action="store_true", help="make every cell again")
    args = ap.parse_args(argv)
    if refuse_inside(args.out):
        print("hollow_economy: --out %s is inside the repository - refused (write under a scratch directory)" % args.out,
              file=sys.stderr)
        return 2
    if args.days is None:
        args.days = 10.0 if args.wave else 30.0 if args.matrix else 3.0
    if not (args.days > 0 and 0 < args.dt <= DAY):
        print("hollow_economy: --days must be > 0 and --dt 0 < dt <= 1200", file=sys.stderr)
        return 2
    enc = (getattr(sys.stdout, "encoding", None) or "ascii").lower()
    plain = args.plain or "utf" not in enc
    from sentient.hollow import kindspec as KS
    try:
        want = args.as_live
        for n, (ks, _) in WAVES.items():
            want = ",".join([",".join(k for m in range(1, n + 1) for k in WAVES[m][0]) if x == "wave%d" % n else x
                             for x in want.split(",")])
        live = [k for k in _names(want, KS.FACTORY_KEYS, "kind") if not KS.live(k)] if want else []
        base = dict(days=args.days, dt=args.dt, tier=args.tier, legs=args.legs, rule=args.rule, live=tuple(live))
        seeds = [int(x) for x in (args.seeds or ("3" if args.wave else "1,2,3")).split(",")]
        os.makedirs(args.out, exist_ok=True)
        if args.wave:
            res, bad = wave(args.wave, args.out, args.days, seeds, tuple(live), args.force, args.jobs, dt=args.dt,
                            tier=args.tier, legs=args.legs)
            print("files: %s" % os.path.join(args.out, "matrix.txt"))
            return 1 if bad else 0
        if args.matrix or args.scenario == "all" or "," in args.scenario:
            if args.matrix:
                sizes, docs = _names(args.sizes, SIZES, "size"), _names(args.doctrines, DOCTRINES, "doctrine")
                scen = _names(args.scenarios, SCENARIOS, "scenario")
            else:
                sizes, docs, seeds, scen = [args.size], [args.doctrine], [args.seed], _names(args.scenario, SCENARIOS, "scenario")
            cells = [dict(base, size=a, doctrine=b, seed=c, scenario=d) for a in sizes for b in docs for c in seeds for d in scen]
            res = matrix(cells, args.out, args.force, args.jobs, args.h13)
            print("files: %s" % os.path.join(args.out, "matrix.txt"))
        else:
            kw = dict(base, size=args.size, doctrine=args.doctrine, seed=args.seed, scenario=args.scenario)
            r = run_cell(**dict(kw, twin=not args.no_twin))
            if r["scenario"] == "steady" and not args.no_h13 and args.dt != 20.0:
                step_runs(r, kw)
            res = [r]
            r["changed"] = changed(r, args.out)
            path = write_cell(r, args.out)
            print(page(r, plain=plain))
            print("files: %s" % (path if r.get("skipped") else path + " .csv .txt"))
    except ValueError as e:
        print("hollow_economy: %s" % e, file=sys.stderr)
        return 2
    short = [e for r in res for e in r.get("checks") or () if e["decides"] and not e["pass"]]
    return 1 if args.strict and short else 0


if __name__ == "__main__":
    sys.exit(main())
