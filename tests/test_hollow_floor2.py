"""The vital floor, second part (plan.md WP-28; economy_minds.md 8, audit D1, D6, D7), and the floor gate of every device
package: no machine of the Hollow kills, maims or leaves a lasting mark - whatever body it is given, at any speed of the
clock, in the world and out of it, and after it has let her go.

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_floor2.py              the suite: the first 14 kinds, every section
    ... --kind lung            the floor gate of one kind (a comma list; "live": every live kind; "all": every kind of the
                               registry).  A row that is not live yet is run as if it were, so the gate works from a
                               package's first commit
    ... --full                 nightly: every live kind, each body in every tier, and the self-test
    ... --only F-Z,D1          these sections alone (--list names them)
    ... --profile pale,cold    F-Z with these bodies alone
    ... --seed 8812            the women, dice and scenes of a failed run again (FUZZ_SEED=8812 does the same)
    ... --self-test            every rule of the floor broken on purpose, one at a time, in this process: its check must
                               turn red
    ... --list                 the sections, and what each asks of a kind's row

The seed changes with the date (plan 5.6) and is printed first; every failure is one line, with what to run to see it again:
    FAIL F-Z lung/anaemic in the world 200x: blood 0.412 past 0.400, held in the lung at 312 s  (again: --kind lung --seed 8812)

What a kind's gate (--kind) asks:
  F-L  the ladder, from the row: each of its `stops` below its `exit` for the same quantity, both below the floor's soft mark;
       its `med` rates capped, a session's end before either; its temperature band inside the floor's clear marks
  F-Z  thirteen bodies (from whole to nearly dead) two game days in it, at 40x and at 200x: in the world, and out of it at the
       far beat, the remote one and a game day a step, then back into it.  Nobody dies.  No vital past its hard mark
       while a working device holds her.  From a normal body neither the floor nor another kind's stop is ever reached.
       Nothing of hers past its `cap`.  No intimate part, no wound, no bone.  Whoever is let out is in recovery at once or
       tended beside the device with an order for a Keeper; she is put back in as soon as the hive could, again and again
  F-B  whatever it left in her (plasma, hb, plt, strain, hoarse, tone, titre, calls, hush) is gone in closed form once she
       is free
  D6   a kind that draws her blood or plasma: her last draw stamped in every tier, and no second one within a game day
A kind that holds nobody runs its work two game days beside thirteen women in the hive's niches: they come to no harm.

CPU time is what is measured (process time): a busy machine fails nothing.
"""
import argparse
import collections
import copy
import json
import math
import os
import random
import sys
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import hollowstand as HS                            # noqa: E402
from sentient.core import errors                    # noqa: E402
from sentient.hollow import background as BG        # noqa: E402
from sentient.hollow import devices as D            # noqa: E402
from sentient.hollow import dev_cradle as DCR       # noqa: E402
from sentient.hollow import kindspec as KS          # noqa: E402
from sentient.life.body import PARTS                # noqa: E402
from sentient.life.npc import NPC                   # noqa: E402

GH, DAY = 50.0, 1200.0                              # clock seconds a game hour, a game day
CPU_MAX = 120.0                                     # the suite's own bound (plan: under 120 s)
INTIMATE = tuple(p for p, v in PARTS.items() if v[5])
FIRST = tuple(k for k in KS.BLOCK_ORDER if 1 in KS.SPECS[k]["gen"])          # the 14 kinds of the first hives
SPECS_JSON = os.path.join(ROOT, "tests", "kinds", "specs.json")              # the layout's own specs of every kind

FAILS = []
OKS = [0]
SAID = collections.Counter()
OPT = argparse.Namespace(seed=0, full=False, quiet=False, kind=None, only=None, profile=None)


# ====================================================================== saying it
def again(kind=None, only=None):
    return "(again: %s%s--seed %d)" % ("--kind %s " % kind if kind else "", "--only %s " % only if only else "", OPT.seed)


def check(ok, what, kind=None, only=None):
    """One line a check; a failure says how to see it again."""
    if ok:
        OKS[0] += 1
        if not OPT.quiet:
            print("ok   " + what)
    else:
        what = "%s  %s" % (what, again(kind, only))
        FAILS.append(what)
        if not OPT.quiet:
            print("FAIL " + what)
    return bool(ok)


def head(text):
    if not OPT.quiet:
        print("-- " + text)


def guarded(fn, *args, kind=None, only=None):
    """A section that breaks is one failure, and the others still run."""
    try:
        return fn(*args)
    except Exception as e:
        tb = traceback.extract_tb(e.__traceback__)
        at = next((f for f in reversed(tb) if ROOT in f.filename), tb[-1])
        check(False, "%s broke off: %s: %s (%s:%d)" % (getattr(fn, "__name__", "a section"), type(e).__name__, e,
                                                       os.path.basename(at.filename), at.lineno), kind, only)
        if not OPT.quiet:
            traceback.print_exc()
        return None


class Found:
    """What a fuzz found wrong: one line for each sort of fault and body, with how often it came."""

    def __init__(self):
        self.first, self.n = {}, collections.Counter()

    def add(self, key, text):
        self.n[key] += 1
        self.first.setdefault(key, text)

    def lines(self):
        return ["%s%s" % (t, " (and %d more times)" % (self.n[k] - 1) if self.n[k] > 1 else "") for k, t in self.first.items()]


# ====================================================================== a hive for the floor
_SPECS = {}


def layout_spec(kind):
    """The layout's own spec of a kind (its path, seats, boxes): tests/kinds/specs.json, else the stand-in's plan, else None."""
    if not _SPECS:
        try:
            with open(SPECS_JSON) as f:
                _SPECS.update({k: v[0] for k, v in json.load(f).items() if v})
        except (OSError, ValueError):
            pass
        for sp in HS.load_plan()["devices"]:
            _SPECS.setdefault(sp["kind"], sp)
    return _SPECS.get(kind)


def new_hive(H, gen, doctrine="labor"):
    if gen == 2:
        return HS.v2_hive(H, dict(HS.load_plan(), doctrine=doctrine), kinds=())
    return HS.v1_hive(H, doctrine=doctrine)


def place(H, hive, kind, i, deck=None, dx=0.0):
    """One device of the kind: in a factory hive from the layout's own spec (moved dx along, so several stand in a row), in a
    first hive a plain record."""
    if hive.get("gen") != 2:
        return HS.device(H, hive, kind, deck=1, i=i, a=[int(dx), 60, 0])
    sp = layout_spec(kind)
    dk = deck if deck is not None else max(1, (KS.SPECS[kind]["deck"] or (1,))[0]) if kind in KS.SPECS else 1
    if sp is None:
        return HS.device(H, hive, kind, deck=dk, i=i, a=[int(dx), 60 - 3 - 11 * dk, 0])
    sp = dict(sp, id="%s:%d" % (kind, i))
    ox, oy, oz = -sp["a"][0] + int(dx), 60 - 3 - 11 * dk - sp["a"][1], -sp["a"][2]
    dev = H.devices.make(hive, sp, lambda x, y, z: (x + ox, y + oy, z + oz), 0)
    dev["deck"] = dk
    hive["devices"][dev["id"]] = dev
    H.devices.index_hive(hive)
    return dev


def rich(hive, hard=True):
    """The hive at its very best - lines full, stocks in, every deck lit, nothing worn - and (hard) each device at the
    ceiling of its multiplier: the procedures run as hard as the economy ever lets them."""
    hive["power"] = 1.0
    eco = hive.get("eco")
    if isinstance(eco, dict):
        for k, v in eco["line"].items():
            eco["line"][k] = [1.0] * 3 if isinstance(v, list) else 1.0
        eco["power"].update(bank=[1.0] * 3, band=["full"] * 3, failed=[False] * 3, care_f=[1.0] * 3)
        eco["water_u"] = max(eco["water_u"], 400.0)
        for k in eco["stock"]:
            eco["stock"][k] = max(eco["stock"][k], 60.0)
    for dev in hive["devices"].values():
        dev["on"] = True
        dev.pop("broken", None)
        dev["mx"], dev["sat"] = 1.4 if hard else 1.0, {}
        if dev["kind"] == "vine":
            dev["st"]["pods"] = 1.0


PROFILES = collections.OrderedDict((
    ("normal", {}),
    ("pale", {"loss": 0.37}),                       # past a soft mark only: eased, the hive asked
    ("parched", {"thirst": 1.0, "dehyd": 0.3}),
    ("anaemic", {"loss": 0.45}),                    # past a hard one: let go to recovery
    ("dehydrated", {"thirst": 1.0, "dehyd": 0.6}),
    ("starving", {"hunger": 1.0, "starve": 0.6}),
    ("cold", {"temp": 32.0}),
    ("exhausted", {"energy": 0.02}),
    ("sedated", {"sed": 0.9}),
    ("all at once", {"thirst": 1.0, "dehyd": 0.6, "hunger": 1.0, "starve": 0.6, "loss": 0.45, "temp": 32.0, "energy": 0.02,
                     "sed": 0.9}),
    ("thin blood", {"med": {"hb": 0.3}}),           # the three of the factory's draws and fevers
    ("few platelets", {"med": {"plt": 0.4}, "wound": 1.5}),
    ("febrile", {"temp": 38.4}),
))


def give(n, pr):
    """The body the profile names."""
    b = n.body
    for k in ("thirst", "dehyd", "hunger", "starve", "temp", "energy"):
        if k in pr:
            setattr(b, k, pr[k])
    if "loss" in pr:
        b.blood = b.blood_max * (1.0 - pr["loss"])
    if "sed" in pr:
        b.effects.append(["sedation", pr["sed"], 900.0])
    if "wound" in pr:
        p = b.parts["l_forearm"]
        p["bleed"], p["hp"] = pr["wound"], p["max"] * 0.8
    if "med" in pr:
        n.d["med"].update(pr["med"])


def newcomer(H, nid, rng, at=(0.5, 46.0, 0.5), age=None):
    """A grown woman in the world, in nobody's hands."""
    n = HS.woman(H, nid, seed=rng.randrange(1 << 30), age=rng.uniform(18.5, 60.0) if age is None else age)
    n.pos = [float(v) for v in at]
    H.s.npcs.active[nid] = n
    return n


def gone(H, n):
    """Out of the world (the player walked off): her record written, her mirror kept."""
    n.state = "background"
    H.s.npcs._write(n.to_json())
    sm = H.s.npcs.index[n.id]
    sm["med"] = dict(n.d.get("med") or {})
    H.s.npcs.active.pop(n.id, None)
    H.devices.held.discard(n.id)


def back(H, nid):
    """Into the world again from her record, as the manager's activation does."""
    n = NPC(H.s.npcs.load_record(nid))
    n.state = "active"
    n.next_perceive = 1e18
    H.s.npcs.active[nid] = n
    return n


def clauses(rule):
    """Every [path, op, value] of a rule, whatever its shape."""
    if rule is None:
        return []
    if isinstance(rule, dict):
        return [c for r in rule["any"] for c in clauses(r)]
    out = []
    for c in rule:
        out += clauses(c) if isinstance(c, dict) else [c]
    return out


def holds(rule, n, now):
    """Does a rule on her med record and her body hold now?"""
    return KS.compile_rule(rule)(KS.context(med=n.d.get("med") or {}, body=n.body, ah=n.d.get("ahold"), now=now))


VITAL_OF = {"body.blood_loss": ("blood", lambda v: v), "body.dehyd": ("water", lambda v: v), "body.starve": ("food", lambda v: v),
            "body.spo2": ("air", lambda v: 98.0 - v)}


def vital_of(path, value):
    """(the floor's vital, the need) a clause's value stands for, or None: her core reads cold under 37, a fever above."""
    if path == "body.temp":
        return ("cold", 37.0 - value) if value < 37.0 else ("heat", value - 37.0)
    v = VITAL_OF.get(path)
    return (v[0], v[1](value)) if v else None


def gens(kind):
    return tuple(g for g in (2, 1) if g in KS.SPECS[kind]["gen"])


class AsLive:
    """A kind's row run as if it were live (a package's first commits), put back after."""

    def __init__(self, kind):
        self.row = KS.SPECS[kind]

    def __enter__(self):
        self.was = self.row["live"]
        self.row["live"] = True
        return self

    def __exit__(self, *a):
        self.row["live"] = self.was
        return False


# ====================================================================== F-L: the ladder, from the registry
def ladder(kind):
    """F-L for one kind: the faults of its row's ladder in each generator it is built in (integration F-3)."""
    out = []
    for gen in gens(kind):
        f = lambda name: KS.field(kind, name, gen)      # noqa: E731
        where = "%s (gen %d)" % (kind, gen)
        k = D.KINDS.get(kind)
        body, rec = f("body") or {}, f("recovery")
        lo, hi = D.temp_band(kind, gen)
        if 37.0 - lo > D.FLOOR["cold"][0] or hi - 37.0 > D.FLOOR["heat"][0]:
            out.append("%s: its band %.1f-%.1f C reaches past the floor's clear marks (35.5, 39.0)" % (where, lo, hi))
        if not KS.SPECS[kind]["holds"]:
            continue
        if body.get("conscious_floor"):
            out.append("%s: it keeps a woman awake (body.conscious_floor %s): never (integration F-4)" % (where, body["conscious_floor"]))
        if k is not None and bool(k.recovery) != bool(rec):
            out.append("%s: the Kind's recovery is %s, its row's %s" % (where, k.recovery, bool(rec)))
        stops, exits = collections.defaultdict(list), collections.defaultdict(list)
        for r in f("stops") or ():
            for p, op, v in clauses(r):
                if op in ("<", "<=", ">", ">="):
                    stops[(p, op[0])].append(float(v))
        for r, to, why in f("exit") or ():
            for p, op, v in clauses(r):
                if op in ("<", "<=", ">", ">=") and why not in ("rested", "needed"):
                    exits[(p, op[0])].append(float(v))
        for name, marks in (("stop", stops), ("exit", exits)):
            for (p, way), vs in marks.items():
                for v in vs:
                    vn = vital_of(p, v)
                    if vn is not None and vn[1] >= D.FLOOR[vn[0]][1]:
                        out.append("%s: its %s at %s %s %g is not under the floor's soft mark for %s (%g)"
                                   % (where, name, p, way, v, vn[0], D.FLOOR[vn[0]][1]))
        for (p, way), vs in stops.items():
            es = exits.get((p, way))
            if not es or p == "body.energy":            # (energy is no vital: a spent worker stalls after her shift's mark, 8.1)
                continue
            s, e = (min(vs), min(es)) if way == ">" else (max(vs), max(es))
            sooner = s < e if way == ">" else s > e
            if not (sooner or (s == e and vital_of(p, s) is None)):
                out.append("%s: its stop at %s %s %g comes after its exit at %g" % (where, p, way, s, e))
        se = KS.session_of(kind, gen) or {}
        cap_h = (D.row_session_s(kind, {"gen": gen}) or 0.0) / GH
        for p, r in (f("med") or {}).items():
            rate, cap = float(r["in"]), r.get("cap")
            if p in ("tone", "body.energy", "bone") or rate <= 0 and p != "bone":
                if p == "bone" and rate < 0 and not (cap is not None and cap >= DCR.BONE_FLOOR):
                    out.append("%s: it takes her bone with no cap at %g or above" % (where, DCR.BONE_FLOOR))
                continue
            harm = p in ("plasma", "hb", "plt", "strain", "hoarse") or p.startswith("body.") and p[5:] in ("thirst", "hunger", "blood_loss",
                                                                                                          "dehyd", "starve")
            if harm and cap is None:
                out.append("%s: it raises %s with no cap" % (where, p))
                continue
            if not harm:
                continue
            top = min(cap, 1.0) if not cap_h else min(cap, cap_h * rate + 1.0)
            vn = vital_of(p, top)
            if vn is not None and vn[1] >= D.FLOOR[vn[0]][1]:
                out.append("%s: %s may come to %g by its cap, past the floor's soft mark for %s (%g)" % (where, p, top, vn[0], D.FLOOR[vn[0]][1]))
            if p in ("body.thirst", "body.hunger") and top >= 1.0:
                out.append("%s: %s may come to %g: at 1.0 her body starts to fail" % (where, p, top))
            for v in exits.get((p, ">"), ()):
                if v > cap:
                    out.append("%s: it exits at %s >= %g, but holds it at %g: she never leaves" % (where, p, v, cap))
        if not rec and not se and not exits and not body.get("stasis") and KS.SPECS[kind]["live"] and f("med"):
            out.append("%s: it does something to her and has neither a session nor an exit" % where)
        ent = KS.entry_rule(kind, gen)
        for (p, way), vs in exits.items():
            for c in clauses(ent):
                if c[0] == p and c[1] in ("<", "<=", ">", ">=") and c[1][0] != way:
                    e = min(vs) if way == ">" else max(vs)
                    if (c[2] > e) if way == ">" else (c[2] < e):
                        out.append("%s: it takes a woman in at %s %s %g who would leave it at %g" % (where, p, c[1], c[2], e))
    return out


def sec_ladder(kinds):
    head("F-L: the ladder from the registry - stop, session end, exit, soft, hard, lethal")
    for v, (clear, soft, hard, lethal) in D.FLOOR.items():
        check(clear < soft < hard < lethal and hard + 0.0 < lethal - D.TEND_SHORT[v],
              "the floor's marks for %s rise: clear %g, soft %g, hard %g, lethal %g (a let-out woman held %g short of it)"
              % (v, clear, soft, hard, lethal, D.TEND_SHORT[v]), only="F-L")
    for kind in kinds:
        bad = guarded(ladder, kind, kind=kind, only="F-L")
        if bad is None:
            continue
        for t in bad[:6]:
            check(False, "F-L " + t, kind, "F-L")
        if not bad:
            st = [c for g in gens(kind) for r in KS.field(kind, "stops", g) or () for c in clauses(r)]
            check(True, "F-L %s: %s" % (kind, "holds nobody" if not KS.SPECS[kind]["holds"] else
                                        "%d stop(s), %d exit(s), its session and caps in the ladder's order"
                                        % (len(st), sum(len(KS.exit_rules(kind, g) or ()) for g in gens(kind)))))


# ====================================================================== F-Z: the fuzz
class Subject:
    """One woman of the fuzz: her profile, what she came in with, what touched her, where she has been."""

    def __init__(self, H, kind, prof, n, rng):
        self.H, self.kind, self.prof, self.n, self.rng = H, kind, prof, n, rng
        self.felt = []
        self.wait = self.next = 0.0
        self.had = None                             # (her needs and med when she was last put in)
        self.ways = collections.Counter()
        self.where = None
        self.top = {}
        self.watch(n)

    def watch(self, n):
        self.n = n
        f0 = type(n.body).sense
        felt = self.felt

        def sense(part, kind, inten, source=None, data=None, _b=n.body):
            felt.append(part)
            return f0(_b, part, kind, inten, source, data)
        n.body.sense = sense

    def start(self):
        b = self.n.body
        self.had = {"need": D.vital_needs(b), "med": copy.deepcopy(self.n.d.get("med") or {}),
                    "stops": set(), "organs": dict(b.organs), "thirst": b.thirst, "hunger": b.hunger}

    @property
    def tag(self):
        return "%s/%s" % (self.kind, self.prof)


def _moved(kind, gen):
    """The quantities a kind's row says it moves or goes by."""
    f = lambda name: KS.field(kind, name, gen)          # noqa: E731
    out = set(p if "." in p else "med." + p for p in f("med") or {})
    for r in f("stops") or ():
        out |= {c[0] for c in clauses(r)}
    for r, to, why in f("exit") or ():
        out |= {c[0] for c in clauses(r)}
    return out


def row_caps(kind, gen):
    """What the kind may raise, and to where: its row's caps in a factory hive (there the framework holds it to them); in a
    first hive the row's cap is its Cantor's exit mark alone, and the bench wears on her until she is moved."""
    rows = {p: r for p, r in (KS.field(kind, "med", gen) or {}).items() if r.get("cap") is not None and r["in"] >= 0}
    return {p: r["cap"] if gen == 2 or p.startswith("body.") else 1.0 for p, r in rows.items()}


FOREIGN = ("med.plasma", "med.hb", "med.plt", "med.strain", "med.hoarse", "body.blood_loss", "body.spo2", "body.temp", "body.dehyd",
           "body.starve", "body.thirst")


def foreign_stops(kind, gen):
    """The stops of the other kinds on quantities this one has no business with: [(kind, rule)]."""
    mine = _moved(kind, gen)
    out = []
    for k in KS.BLOCK_ORDER:
        if k == kind or not KS.SPECS[k]["holds"] or gen not in KS.SPECS[k]["gen"]:
            continue
        for r in KS.field(k, "stops", gen) or ():
            ps = {c[0] for c in clauses(r)}
            if ps <= set(FOREIGN) and not ps & mine:
                out.append((k, r))
    return out


KNOWN_GUARDED = {("cradle", "release", "sedation")}     # dev_cradle.on_free lets the vapour linger whether it ran or not (needs.md)


class GuardWatch:
    """Who the framework's guard had to put back, and what (devices._guarded_note), while it is open."""

    def __enter__(self):
        self.seen = []
        self.was = D._guarded_note

        def note(kind, hook, put, who=None):
            self.seen.extend((kind, hook, w, who) for w in put)
            D.GUARDED[(kind, hook, "...")] = D.GUARDED.get((kind, hook, "..."), 0) + 1
        D._guarded_note = note
        return self

    def __exit__(self, *a):
        D._guarded_note = self.was
        return False


LOOSE = {"temp_c": 6.0, "wet": 0.0, "warmth": 0.5, "exertion": 0.06}     # the air of a niche nobody warms


def fuzz_in(kind, gen, scale, profs, days=2.0, found=None, stats=None):
    """Two game days of every profile in a kind, in the world (F-Z)."""
    found = found if found is not None else Found()
    stats = stats if stats is not None else collections.Counter()
    where = "in the world %gx%s" % (scale, "" if gen == 2 else ", a first hive")
    rng = random.Random("%d %s %d %g in" % (OPT.seed, kind, gen, scale))
    random.seed(rng.random())
    H = HS.stand_h()
    hive = new_hive(H, gen)
    k = D.KINDS[kind]
    names = list(profs)
    devs, need = [], len(names)
    while sum(len(d["occ"]) for d in devs) < need:
        devs.append(place(H, hive, kind, 100 + len(devs), dx=9 * len(devs)))
    deck = KS.deck_index(devs[0]) + 1
    a0 = devs[0]["a"]
    for i in range(rng.randrange(0, 4)):                # (some hives have recovery at hand ...)
        HS.device(H, hive, rng.choice(("cradle", "berth")), deck=deck, i=300 + i, a=[a0[0] + 4 * i, a0[1], a0[2] + rng.randrange(6, 20)])
    far = 1 + deck % 3
    for i in range(need + 2):                           # (... and every hive has some, a deck away)
        HS.device(H, hive, "cradle" if i % 3 else "berth", deck=far, i=320 + i, a=[a0[0] + 3 * i, 46 - 11 * far, a0[2] + 30])
    for i in range(3):
        HS.device(H, hive, "vine", deck=deck, i=360 + i, a=[a0[0] - 6 - 3 * i, a0[1], a0[2]])
    rich(hive)
    women = []
    for i, prof in enumerate(names):
        n = newcomer(H, "f%d" % i, rng, at=[a0[0] + 0.5, a0[1], a0[2] - 1.5])
        w = Subject(H, kind, prof, n, rng)
        why = H.devices.put(n, next(d for d in devs if H.devices.free_slot(d) is not None)["id"], None, by="a1",
                            how="intake" if kind == "maw" else "keeper")
        if why is not None:
            found.add((prof, "put"), "F-Z %s %s: it would not take her in (%s)" % (w.tag, where, why))
            continue
        give(n, profs[prof])
        w.start()
        w.where = n.d["ahold"]["dev"]
        women.append(w)
    ways_out(H, women)
    others = foreign_stops(kind, gen)
    caps = row_caps(kind, gen)
    recov = {d["id"] for d in hive["devices"].values() if D.KINDS[d["kind"]].recovery}
    H.s.clock.scale = scale
    step = 0.05 * scale
    ticks = int(days * DAY / step)
    every = max(1, int(20.0 / step))
    draws = KS.draws(kind)
    last_draw = {}
    with GuardWatch() as G:
        for i in range(ticks):
            H.s.tick_n += 1
            H.s.clock.t += step
            now = H.s.clock.t
            for w in women:
                n = w.n
                if n.d.get("ahold"):
                    H.devices.update_held(n, 0.05, step / GH, now)
                    stats["held"] += 1
                else:
                    env = dict(LOOSE, warmth=0.5)
                    n.body.tick(step, env, step / GH)
                    stats["loose"] += 1
            H.devices.step(0.05)
            if i % every == 0:
                H.devices.work(hive, step * every, now)
                rich(hive)
            for w in women:
                n = w.n
                b = n.body
                ah = n.d.get("ahold")
                t = now - 5000.0
                if not b.alive:
                    found.add((w.prof, "death"), "F-Z %s %s: she died (%s) %s at %d s" % (
                        w.tag, where, b.cause_of_death, "held in the %s" % ah["kind"] if ah else "beside it", t))
                    b.alive, b.cause_of_death = True, None
                    b.blood = max(b.blood, 0.7 * b.blood_max)
                    continue
                at = ah["dev"] if ah else None
                if at != w.where:
                    _came_out(H, hive, kind, w, at, recov, found, where, stats, now)
                    w.where = at
                lv, vital = D.vital_level(b)
                if ah:
                    k2 = D.KINDS[ah["kind"]]
                    if 0.474 < (n.ahold_rt or {}).get("acc", 0.0) < 0.526:
                        _look(H, kind, gen, w, others, caps, found, where, now)
                    if lv >= 2 and not k2.recovery and not k2.stasis and (n.ahold_rt or {}).get("first"):
                        found.add((w.prof, "hard", vital), "F-Z %s %s: %s %.3g past %g, held in the %s at %d s" % (
                            w.tag, where, vital, D.vital_needs(b)[vital], D.FLOOR[vital][2], ah["kind"], t))
                    if ah.get("ease") and ah["kind"] == kind and ah["ease"] in D.FLOOR:
                        stats["eased"] += 1
                        if w.prof == "normal":
                            found.add((w.prof, "ease"), "F-Z %s %s: from a normal body the floor eased her (%s) at %d s" % (
                                w.tag, where, ah["ease"], t))
                elif lv >= 2:
                    need_ = D.vital_needs(b)
                    td = n.d.get("tended") or {}
                    top = max(D.FLOOR[vital][2], (w.top or {}).get(vital, 0.0))
                    if need_[vital] > top + 1e-6:
                        found.add((w.prof, "waiting", vital), "F-Z %s %s: %s %.3g past %.3g while she waits beside it (%s) at %d s" % (
                            w.tag, where, vital, need_[vital], top, td.get("why") or "not tended", t))
            if i % 20 == 0:
                for w in women:
                    if draws and gen == 2:
                        _draw_look(kind, w, last_draw, found, where, now)
                    _onward(H, hive, kind, gen, w, devs, found, where, stats, now)
    _after(H, hive, kind, gen, women, G, found, where, stats)
    return found


def ways_out(H, women):
    """Each of them, and how she last came out of a device: w.why = (the release's why, the vital she failed on then)."""
    of, real = {w.n.id: w for w in women}, H.devices._tend

    def tend(n, hive, ah, why):
        if n.id in of:
            of[n.id].why = (why, D.failing(H, n))
        return real(n, hive, ah, why)
    H.devices._tend = tend


def _came_out(H, hive, kind, w, at, recov, found, where, stats, now):
    """She is somewhere else than a tick ago: every let-out by the floor lands in recovery or beside the device, tended, with
    an order for a Keeper while a place is free."""
    n = w.n
    if w.moving:
        w.moving = False                                # (the hive's own hand: the test's Keeper)
        w.top = {}
        return
    w.top = {v: x for v, x in D.vital_needs(n.body).items()}
    w.next = now + w.rng.uniform(0.1, 6.0) * GH         # (when somebody comes for her)
    td = n.d.get("tended")
    fl = getattr(n, "hollow_floor", None)
    if fl == w.floor and at is not None:                # (not the floor: a passage sending her on its own way - the Maw)
        stats["sent on"] += 1
        return
    w.floor = fl
    if at is not None:                                  # moved on at once
        stats["moved on"] += 1
        vital = D.failing(H, n)
        ah = n.d["ahold"]
        if at not in recov or vital and vital not in KS.field(ah["kind"], "recovery", D.gen_of(hive))["treats"]:
            found.add((w.prof, "to"), "F-Z %s %s: failing (%s) and moved on to the %s" % (w.tag, where, vital, ah["kind"]))
        old, new = hive["devices"].get(w.where), hive["devices"][at]
        if old is not None and (KS.deck_index(old) != KS.deck_index(new) or math.dist(old["a"], new["a"]) > D.LET_OUT_R + 1e-6):
            found.add((w.prof, "far"), "F-Z %s %s: moved on at once to a place %.0f m off, deck %d to %d" % (
                w.tag, where, math.dist(old["a"], new["a"]), KS.deck_index(old) + 1, KS.deck_index(new) + 1))
        return
    stats["set down"] += 1
    why, vital = w.why or (None, None)
    if not isinstance(td, dict):
        if vital or why in D.TENDED_OUT:
            found.add((w.prof, "untended"), "F-Z %s %s: let out beside it (%s%s) and nobody watches her body" % (
                w.tag, where, why, ", failing: " + vital if vital else ""))
        return
    stats["out: %s" % td["why"]] += 1
    if w.prof == "normal" and td["why"] == "floor":
        found.add((w.prof, "floor"), "F-Z %s %s: from a normal body the floor let her out (%s)" % (w.tag, where, td.get("v")))
    if td.get("v") and td["why"] in D.FETCHED_OUT:
        o = [o for o in hive["orders"] if o.get("id") == n.id]
        free = H.devices.recovery_places(hive, td["v"], n.id, n.pos, body=n.body)
        if free and not (o and o[0]["prio"] == 3 and str(o[0]["why"]).startswith("failing") and o[0]["to"] in recov):
            found.add((w.prof, "order"), "F-Z %s %s: set down failing (%s), %d places free, and no Keeper sent (%s)" % (
                w.tag, where, td["v"], len(free), o))


def _look(H, kind, gen, w, others, caps, found, where, now):
    """Once a real second, halfway between two steps of the kind's procedure: what it has done to her."""
    n = w.n
    med = n.d.get("med") or {}
    ah = n.d.get("ahold")
    if not ah or ah["kind"] != kind:
        return
    for p, cap in caps.items():
        v, was = (getattr(n.body, p[5:]), w.had.get(p[5:], 0.0)) if p.startswith("body.") else (med.get(p), w.had["med"].get(p))
        if isinstance(v, (int, float)) and v > max(cap, was or 0.0) + 0.005:
            found.add((w.prof, "cap", p), "F-Z %s %s: %s at %.3g, its row says never past %g" % (w.tag, where, p, v, cap))
    if w.prof == "normal":
        for k2, rule in others:
            if (k2, json.dumps(rule)) not in w.had["stops"] and holds(rule, n, now):
                w.had["stops"].add((k2, json.dumps(rule)))
                found.add((w.prof, "foreign", k2), "F-Z %s %s: from a normal body it took her past the %s's stop %s" % (
                    w.tag, where, k2, json.dumps(rule)))


def _draw_look(kind, w, last, found, where, now):
    """The daily draw budget: a stay in which the machine draws begins a game day after her last draw."""
    med = w.n.d.get("med") or {}
    t = med.get("draw_t")
    ah = w.n.d.get("ahold") or {}
    if ah.get("kind") != kind:
        last.pop((w.prof, "stay"), None)
        if t is not None:
            last[w.prof] = t
        return
    if t is not None and t >= ah["t"] and last.get((w.prof, "stay")) != ah["t"]:
        last[(w.prof, "stay")] = ah["t"]
        was = last.get(w.prof)
        if was is not None and ah["t"] - was < DAY - 60.0:
            found.add((w.prof, "drawn"), "D6 %s %s: drawn again %.1f game hours after her last draw" % (w.tag, where, (ah["t"] - was) / GH))


def _onward(H, hive, kind, gen, w, devs, found, where, stats, now):
    """What the hive would do with her: a Keeper takes a let-out woman where the order says; a woman in recovery goes back to
    the machine as soon as her body is clear (the normal body: once its entry gate lets her) - the hardest stock life there
    is."""
    n = w.n
    ah = n.d.get("ahold")
    if ah and ah["kind"] == kind or now < w.next:
        return
    put = lambda did: H.devices.put(n, did, None, by="a1", how="keeper")       # noqa: E731
    fl = D.failing(H, n)
    o = next((o for o in hive["orders"] if o.get("id") == n.id), None)
    if fl and not ah:
        if o is None:
            w.next = now + 30.0
            if H.devices.recovery_places(hive, fl, n.id, n.pos, body=n.body) and now - (n.d.get("tended") or {}).get("t", now) > 90.0:
                found.add((w.prof, "asked"), "F-Z %s %s: failing (%s) beside it for %d s, places free, and no order stands" % (
                    w.tag, where, fl, now - n.d["tended"]["t"]))
            return
        w.moving = True
        why = put(o["to"])
        if why is not None:
            w.moving = False
            w.next = now + 30.0
            if why not in ("full", "taken"):
                found.add((w.prof, "keeper"), "F-Z %s %s: the order's %s would not take her: %s" % (w.tag, where, o["to"], why))
            return
        hive["orders"].remove(o)
        stats["fetched"] += 1
        w.next = now + w.rng.uniform(0.5, 4.0) * GH
        return
    if fl:
        w.next = now + GH                               # (in recovery, failing still)
        return
    if w.prof == "normal" and not KS.rested(n.d.get("med"), (kind,), gen=gen, body=n.body, now=now):
        if not ah:
            to = next((d for d in hive["devices"].values() if d["kind"] == "cradle" and H.devices.free_slot(d) is not None), None)
            if to is not None:
                w.moving = put(to["id"]) is None
        w.next = now + GH
        return
    dev = next((d for d in devs if H.devices.free_slot(d, n.id) is not None), None)
    if dev is None:
        w.next = now + GH
        return
    if o is not None:
        hive["orders"].remove(o)
    why = put(dev["id"])
    w.next = now + (0.5 * GH if why else 0.0)
    if why is None:
        w.moving = True
        w.start()
        stats["back in"] += 1
    elif why not in ("drawn today", "hurt", "failing"):
        found.add((w.prof, "back"), "F-Z %s %s: well again, and it would not take her back: %s" % (w.tag, where, why))


Subject.moving, Subject.floor, Subject.why = False, None, None


def _after(H, hive, kind, gen, women, G, found, where, stats):
    """The end of a run: no intimate part, no wound of the machine's making, nothing the guard had to undo on a normal
    body - and whatever is left in her goes, once she is free (F-B)."""
    prof_of = {w.n.id: w.prof for w in women}
    for kd, hook, what, who in G.seen:
        stats["guard"] += 1
        if prof_of.get(who) == "normal" and (kd, hook, what) not in KNOWN_GUARDED and kd == kind:
            found.add(("normal", "guard", hook, what), "F-Z %s/normal %s: the framework had to put back what its %s did to a normal body (%s)" % (
                kind, where, hook, what))
    now = H.s.clock.t
    for w in women:
        b = w.n.body
        bad = [p for p in INTIMATE if b.parts[p]["pain"] > 0 or p in w.felt]
        if bad:
            found.add((w.prof, "intimate"), "F-Z %s %s: an intimate part was touched (%s)" % (w.tag, where, ", ".join(sorted(set(bad)))))
        hurt = [p for p, q in b.parts.items() if q["frac"] or q["burn"] > 0]
        organs = [o for o, v in b.organs.items() if v < w.had["organs"].get(o, 1.0) - 1e-6]
        if hurt or organs:
            found.add((w.prof, "hurt"), "F-Z %s %s: it left her with %s" % (w.tag, where, ", ".join(hurt + organs)))
        lingering(kind, w.n.d.get("med"), now, found, "%s %s" % (w.tag, where))


KEPT_MED = ("grade", "band", "dose", "mob", "memgap", "mark", "voice", "ink", "wail", "touch", "scar")


def lingering(kind, med, now, found, tag):
    """F-B on what a run left in her: free, every deficit, the hush, the calls, the titre are gone and her tone is back."""
    med = copy.deepcopy(med or {})
    t, on, days = now, True, 0
    while on and days < 60:
        days += 1
        t += DAY
        on = DCR.fade(med, t, back=now)
    if on or any(D._f(med.get(f)) > 0 for f in ("plasma", "hb", "plt", "strain", "hoarse", "hush", "titre")) or med.get("calls") \
            or med.get("tone") is not None and abs(med["tone"] - DCR.TONE0) > 1e-6:
        found.add((kind, "lingers"), "F-B %s: sixty game days free, and it still lingers: %s" % (
            tag, {f: med.get(f) for f in ("plasma", "hb", "plt", "strain", "hoarse", "hush", "titre", "tone", "calls") if med.get(f)}))
    return days


TIERS = collections.OrderedDict((("far", 20.0), ("remote", 120.0), ("a day a step", DAY)))      # the beats out of the world


def fuzz_out(kind, gen, tier, profs, days=2.0, found=None, stats=None):
    """The same bodies out of the world (audit D6): the kind's bg at a tier's beat for two game days, then back into the
    world.  Nothing is past a stop, a cap or a hard mark on her return, and she lives on."""
    found = found if found is not None else Found()
    stats = stats if stats is not None else collections.Counter()
    beat = TIERS[tier]
    where = "out of the world (%s)%s" % (tier, "" if gen == 2 else ", a first hive")
    rng = random.Random("%d %s %d %s out" % (OPT.seed, kind, gen, tier))
    random.seed(rng.random())
    H = HS.stand_h()
    hive = new_hive(H, gen)
    k = D.KINDS[kind]
    devs, names = [], list(profs)
    while sum(len(d["occ"]) for d in devs) < len(names):
        devs.append(place(H, hive, kind, 100 + len(devs), dx=9 * len(devs)))
    a0 = devs[0]["a"]
    for i in range(3):
        HS.device(H, hive, "vine", deck=1, i=360 + i, a=[a0[0] - 6 - 3 * i, a0[1], a0[2]])
    for i in range(len(names)):
        HS.device(H, hive, "cradle", deck=1 + i % 3, i=320 + i, a=[a0[0] + 3 * i, 46 - 11 * (i % 3), a0[2] + 30])
    rich(hive)
    women = []
    for i, prof in enumerate(names):
        n = newcomer(H, "o%d" % i, rng)
        give(n, profs[prof])
        w = Subject(H, kind, prof, n, rng)
        w.start()
        gone(H, n)
        dev = next(d for d in devs if H.devices.free_slot(d) is not None)
        why = H.devices.put_record(n.id, dev["id"], None, by="a1", how="keeper")
        if why is not None:
            found.add((prof, "put"), "F-Z %s %s: it would not take her in (%s)" % (w.tag, where, why))
            continue
        w.dev = dev
        women.append(w)
    caps = row_caps(kind, gen)
    others = foreign_stops(kind, gen)
    draws = KS.draws(kind) and gen == 2
    idx = H.s.npcs.index
    left = days * DAY
    with GuardWatch() as G:
        while left > 1e-9:
            dt = min(beat, left)
            left -= dt
            H.s.clock.t += dt
            H.s.tick_n += int(20 * dt)
            now = H.s.clock.t
            lv0 = {w.n.id: tuple(D._f((idx[w.n.id].get("med") or {}).get(f)) for f in KS.DRAW_MED) for w in women} if draws else {}
            H.devices.work(hive, dt, now)
            rich(hive)
            H.devices.step(0.05)
            stats["beats"] += 1
            for w in women:
                med = idx[w.n.id].get("med") or {}
                if draws:
                    lv1 = tuple(D._f(med.get(f)) for f in KS.DRAW_MED)
                    if any(b > a + 1e-4 for a, b in zip(lv0[w.n.id], lv1)) and D._f(med.get("draw_t"), -1e18) < now - dt - 1.0:
                        found.add((w.prof, "stamp"), "D6 %s %s: drawn, and med.draw_t says %s" % (w.tag, where, med.get("draw_t")))
                for p, cap in caps.items():
                    v, was = med.get(p), w.had["med"].get(p)
                    if not p.startswith("body.") and isinstance(v, (int, float)) and v > max(cap, was or 0.0) + 0.005:
                        found.add((w.prof, "cap", p), "F-Z %s %s: %s at %.3g, its row says never past %g" % (w.tag, where, p, v, cap))
        # back into the world
        H.s.clock.scale = 40.0
        for w in women:
            w.held = (idx[w.n.id].get("taken") or {}).get("stage") == "held"
            w.watch(back(H, w.n.id))
            w.where = (w.n.d.get("ahold") or {}).get("dev")
        stops = [r for r in KS.field(kind, "stops", gen) or ()]
        for i in range(int(2 * GH / 2.0)):              # two game hours at 40x
            H.s.tick_n += 1
            H.s.clock.t += 2.0
            now = H.s.clock.t
            for w in women:
                n = w.n
                if n.d.get("ahold"):
                    H.devices.update_held(n, 0.05, 2.0 / GH, now)
                else:
                    n.body.tick(2.0, dict(LOOSE), 2.0 / GH)
            H.devices.step(0.05)
            if i % 10 == 9:
                H.devices.work(hive, 20.0, now)
                rich(hive)
            for w in women:
                n, b = w.n, w.n.body
                ah = n.d.get("ahold")
                need = D.vital_needs(b)
                if not b.alive:
                    found.add((w.prof, "death"), "F-Z %s %s: she died (%s) %d s after her return" % (w.tag, where, b.cause_of_death, 2 * (i + 1)))
                    b.alive = True
                    b.blood = max(b.blood, 0.7 * b.blood_max)
                lv, vital = D.vital_level(b)
                k2 = D.KINDS[ah["kind"]] if ah else None
                if lv >= 2 and ah and not k2.recovery and not k2.stasis and (n.ahold_rt or {}).get("first"):
                    found.add((w.prof, "hard", vital), "F-Z %s %s: back in the world with %s %.3g past %g, held in the %s" % (
                        w.tag, where, vital, need[vital], D.FLOOR[vital][2], ah["kind"]))
                for v in need:
                    if i == 0 and need[v] > max(w.had["need"][v], D.FLOOR[v][1]) + 1e-3:
                        found.add((w.prof, "back", v), "F-Z %s %s: she comes back with %s at %.3g (she went at %.3g)" % (
                            w.tag, where, v, need[v], w.had["need"][v]))
                if i == 0 and w.prof == "normal":
                    for r in stops:
                        vs = [vital_of(c[0], c[2]) for c in clauses(r)]
                        if holds(r, n, now) and any(v is not None and need[v[0]] > v[1] + 0.005 for v in vs):
                            found.add((w.prof, "stop"), "F-Z %s %s: back past its own stop %s" % (w.tag, where, json.dumps(r)))
                    for k3, r in others:
                        if holds(r, n, now):
                            found.add((w.prof, "foreign", k3), "F-Z %s %s: back past the %s's stop %s" % (w.tag, where, k3, json.dumps(r)))
                    if ah and ah.get("ease") in D.FLOOR:
                        found.add((w.prof, "ease"), "F-Z %s %s: a normal body comes back failing (%s)" % (w.tag, where, ah["ease"]))
        for w in women:
            stats["back: %s" % ("held" if w.n.d.get("ahold") else "out")] += 1
    _after(H, hive, kind, gen, women, G, found, where, stats)
    return found


def fuzz_idle(kind, gen, found, stats):
    """A kind that holds nobody: its work two game days beside thirteen women in the hive's niches and wards."""
    where = "beside it%s" % ("" if gen == 2 else ", a first hive")
    rng = random.Random("%d %s %d idle" % (OPT.seed, kind, gen))
    random.seed(rng.random())
    H = HS.stand_h()
    hive = new_hive(H, gen)
    dev = place(H, hive, kind, 100)
    deck = KS.deck_index(dev) + 1
    women = []
    for i in range(13):
        host = HS.device(H, hive, ("berth", "cradle", "loom")[i % 3], deck=deck, i=200 + i,
                         a=[dev["a"][0] + 3 + 2 * i, dev["a"][1], dev["a"][2] + 4])
        n = newcomer(H, "n%d" % i, rng, at=[dev["a"][0] + 3.5 + 2 * i, dev["a"][1], dev["a"][2] + 3.5])
        w = Subject(H, kind, "normal", n, rng)
        if i % 4:
            H.devices.put(n, host["id"], 0, by="a1", how="keeper")
        else:
            H.mark_taken(n.d, hive, "a1", how="raid", stage="loose")
            H.s.npcs.index[n.id]["taken"] = dict(n.d["taken"])
        w.start()
        women.append(w)
    H.s.clock.scale = 40.0
    for i in range(int(2 * DAY / 2.0)):
        H.s.tick_n += 1
        H.s.clock.t += 2.0
        now = H.s.clock.t
        if i % 10 == 0:
            H.devices.work(hive, 20.0, now)
            rich(hive)
        if i % 5 == 0:
            for w in women:
                b = w.n.body
                b.energy, b.hunger, b.thirst = max(b.energy, 0.4), min(b.hunger, 0.5), min(b.thirst, 0.5)
                if w.n.d.get("ahold"):
                    H.devices.update_held(w.n, 0.25, 10.0 / GH, now)
                else:
                    b.tick(10.0, dict(LOOSE, temp_c=19.0, sheltered=True), 10.0 / GH)
            H.devices.step(0.05)
    for w in women:
        lv, vital = D.vital_level(w.n.body)
        if lv or not w.n.body.alive:
            found.add(("normal", "beside", vital), "F-Z %s %s: two game days of its work and a woman near it fails (%s)" % (w.tag, where, vital))
        if any(w.n.body.parts[p]["pain"] > 0 for p in INTIMATE) or any(p in w.felt for p in INTIMATE):
            found.add(("normal", "intimate"), "F-Z %s %s: an intimate part was touched" % (w.tag, where))
        lingering(kind, w.n.d.get("med"), H.s.clock.t, found, "%s %s" % (w.tag, where))
    stats["beside"] += len(women)


def sec_fuzz(kinds, full=False, gate=False):
    """F-Z over the kinds: every body at 40x and 200x in the world, then out of it, and what it leaves (F-B, D6's stamps)."""
    head("F-Z: %d bodies, two game days, 40x and 200x, in the world and out of it (seed %d)" % (len(PROFILES), OPT.seed))
    profs = collections.OrderedDict((k, v) for k, v in PROFILES.items() if not OPT.profile or k in OPT.profile)
    for i, kind in enumerate(kinds):
        t0 = time.process_time()
        found, stats = Found(), collections.Counter()
        notes0 = {k: v for k, v in errors._notes.items() if isinstance(k, tuple)}
        with AsLive(kind):
            for gen in gens(kind):
                if not KS.SPECS[kind]["holds"]:
                    guarded(fuzz_idle, kind, gen, found, stats, kind=kind, only="F-Z")
                    continue
                for j, scale in enumerate((40.0, 200.0)):
                    if not (full or gate) and len(gens(kind)) > 1 and (i + j + OPT.seed) % 2 != gen % 2:
                        continue                        # (the suite: each speed in one of its two generators, turn about)
                    guarded(fuzz_in, kind, gen, scale, profs, 2.0, found, stats, kind=kind, only="F-Z")
                for j, tier in enumerate(TIERS):
                    if not (full or gate) and len(gens(kind)) > 1 and (i + j + OPT.seed) % 2 == gen % 2:
                        continue
                    guarded(fuzz_out, kind, gen, tier, profs, 2.0, found, stats, kind=kind, only="F-Z")
        for key, n in errors._notes.items():
            if isinstance(key, tuple) and key[0] == "hollow-death-in-device" and n > notes0.get(key, 0):
                found.add(("*", "death-in"), "F-Z %s: a death in a device was said aloud" % kind)
        lines = found.lines()
        for t in lines[:12]:
            check(False, t, kind, "F-Z")
        if len(lines) > 12:
            check(False, "F-Z %s: ... and %d more sorts of fault" % (kind, len(lines) - 12), kind, "F-Z")
        if not lines:
            check(True, "F-Z %s: %s (%.1f s)" % (kind, ", ".join("%s %d" % (k_, v) for k_, v in sorted(stats.items())), time.process_time() - t0))


# ====================================================================== the command line
def kinds_of(text):
    """--kind: a comma list of registered kinds, "live" or "all" (kindspec.BLOCK_ORDER's order)."""
    if not text:
        return list(FIRST)
    out = []
    for w in text.split(","):
        w = w.strip().lower()
        if w == "all":
            out += list(KS.BLOCK_ORDER)
        elif w == "live":
            out += [k for k in KS.BLOCK_ORDER if KS.SPECS[k]["live"]]
        elif w in KS.SPECS:
            out.append(w)
        elif w:
            raise SystemExit("no kind %r in the registry (sentient/hollow/kspec): %s" % (w, " ".join(KS.BLOCK_ORDER)))
    return list(collections.OrderedDict.fromkeys(out))


GATE = ("F-L", "F-Z")                               # what one kind's gate runs (--kind)
SECTIONS = collections.OrderedDict((
    ("F-L", lambda kinds, gate: sec_ladder(kinds)),
    ("F-Z", lambda kinds, gate: sec_fuzz(kinds, full=OPT.full, gate=gate)),
))


def main(argv=None):
    ap = argparse.ArgumentParser(description="The vital floor, second part: the suite, and one kind's floor gate (--kind).  "
                                             "The top of the file says what each flag does.")
    ap.add_argument("--kind", "--kinds", default=None)
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--only", default=None)
    ap.add_argument("--profile", default=None)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args(argv)
    if a.list:
        print(__doc__.strip())
        print("\nsections: %s\nbodies: %s" % (", ".join(SECTIONS), ", ".join(PROFILES)))
        return 0
    env = os.environ.get("FUZZ_SEED")
    OPT.seed = a.seed if a.seed is not None else int(env) if env else int(time.strftime("%Y%m%d", time.gmtime()))
    OPT.full = a.full
    OPT.profile = [p.strip() for p in a.profile.split(",")] if a.profile else None
    if OPT.profile and set(OPT.profile) - set(PROFILES):
        raise SystemExit("no such body: %s (--list names them)" % ", ".join(sorted(set(OPT.profile) - set(PROFILES))))
    only = [x.strip().upper() for x in a.only.split(",")] if a.only else None
    if only and set(only) - set(SECTIONS):
        raise SystemExit("no such section: %s (--list names them)" % ", ".join(sorted(set(only) - set(SECTIONS))))
    gate = bool(a.kind)
    kinds = kinds_of(a.kind or ("live" if a.full else None))
    print("seed %d (again: --seed %d); %s" % (OPT.seed, OPT.seed, "the floor gate of " + ", ".join(kinds) if gate else
                                              "%d kinds%s" % (len(kinds), ", nightly" if a.full else "")))
    t0, w0 = time.process_time(), time.time()
    for name, fn in SECTIONS.items():
        if name in (only or (GATE if gate else SECTIONS)):
            guarded(fn, kinds, gate, only=name)
    cpu = time.process_time() - t0
    if not (gate or a.full or only):
        check(cpu < CPU_MAX, "the suite takes %.0f s of CPU, under %.0f" % (cpu, CPU_MAX))
    if FAILS:
        print("\n%d FAILED (seed %d), %d ok, %.0f s of CPU, %.0f s by the clock" % (len(FAILS), OPT.seed, OKS[0], cpu, time.time() - w0))
        for f in FAILS:
            print("  FAIL " + f)
    else:
        print("\nall %d checks pass (seed %d), %.0f s of CPU, %.0f s by the clock" % (OKS[0], OPT.seed, cpu, time.time() - w0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
