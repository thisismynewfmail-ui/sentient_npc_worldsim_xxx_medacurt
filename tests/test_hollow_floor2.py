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
    FAIL F-Z lung/anaemic in the world 200x: blood 0.412 past 0.400, held in the lung at 312 s
         (again: --kind lung --only F-Z --seed 8812)

What a kind's gate (--kind) asks:
  F-L  the ladder, from the row: each of its `stops` below its `exit` for the same quantity, both below the floor's soft mark
       (an exit with several conditions at once is how a session went, no mark; and a `med` quantity, which is no vital, may
       have its stop past the exit where the stop stands at the row's own `cap`: the String's 0.6 and 0.7);
       its `med` rates capped, a session's end before either; its temperature band inside the floor's clear marks
  F-Z  thirteen bodies (from whole to nearly dead) two game days in it, at 40x and at 200x: in the world, and out of it at the
       far beat, the remote one and a game day a step, then back into it.  Nobody dies.  No vital past its hard mark
       while a working device holds her.  From a normal body neither the floor nor another kind's stop is ever reached.
       Nothing of hers past its `cap`, no deficit raised (plasma, hb, plt, strain) that its `med` does not name.  No
       intimate part, no wound, no bone.  Whoever is let out is in recovery at once or tended beside the device with an
       order for a Keeper; she is put back in as soon as the hive could, again and again
  F-B  whatever it left in her (plasma, hb, plt, strain, hoarse, tone, titre, calls, hush) is gone in closed form once she
       is free
  D6   a kind that draws her blood or plasma: her last draw stamped in every tier, and no second one within a game day
A kind that holds nobody runs its work two game days beside thirteen women in the hive's niches: they come to no harm.

What the framework itself is held to (the suite without --kind): F-R where a failing body goes, D1 the let-out woman whom
nobody fetches, D1D every Keeper busy on a dark deck, F-B every field's recovery everywhere, D6 the draw budget over days
of a hive's own life, INJ what labour breaks and how it mends, BRUTE a kind whose code does the worst it can.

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
        b.sedation = pr["sed"]                      # (as her body reckons it from the next tick on)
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


def ways(rule):
    """The rule's alternatives, each a plain list of clauses that must hold together ("any" multiplied out)."""
    if rule is None:
        return []
    if isinstance(rule, dict):
        return [w for r in rule["any"] for w in ways(r)]
    out = [[]]
    for c in rule:
        out = [w + more for w in out for more in (ways(c) if isinstance(c, dict) else [[c]])]
    return out


def reads(body, path):
    """A body.* path of a row as the rules read it (the head's pain, her blood loss, her sedation ...)."""
    v = KS._getter(path)({"body": body})
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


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
def _in_and_out(ent, ex):
    """Would one way in let a woman through who is past one way out already?  (path, op, the entry's mark, the exit's) or
    None: a clause of the entry stands against each such exit, and keeps her out if it leaves no room for one of its marks."""
    got = None
    for p, op, v in ex:
        if op not in ("<", "<=", ">", ">="):
            continue
        for q, o2, v2 in ent:
            if q != p or o2 not in ("<", "<=", ">", ">=") or o2[0] == op[0]:
                continue
            if (v2 > v) if op[0] == ">" else (v2 < v):
                got = got or (p, o2, v2, v)
            else:
                return None                             # (this mark of the exit's is out of her reach as she comes in)
    return got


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
        stops, exits, limits = (collections.defaultdict(list) for _ in range(3))
        for r in f("stops") or ():
            for p, op, v in clauses(r):
                if op in ("<", "<=", ">", ">="):
                    stops[(p, op[0])].append(float(v))
        for r, to, why in f("exit") or ():
            for w in ways(r):
                for p, op, v in w:
                    if op in ("<", "<=", ">", ">=") and why not in ("rested", "needed"):
                        exits[(p, op[0])].append(float(v))
                        if len(w) == 1:                 # (a limit: with other conditions beside it, it is how a session went)
                            limits[(p, op[0])].append(float(v))
        for name, marks in (("stop", stops), ("exit", exits)):
            for (p, way), vs in marks.items():
                for v in vs:
                    vn = vital_of(p, v)
                    if vn is not None and vn[1] >= D.FLOOR[vn[0]][1]:
                        out.append("%s: its %s at %s %s %g is not under the floor's soft mark for %s (%g)"
                                   % (where, name, p, way, v, vn[0], D.FLOOR[vn[0]][1]))
        for (p, way), vs in stops.items():
            es = limits.get((p, way))
            if not es or p == "body.energy":            # (energy is no vital: a spent worker stalls after her shift's mark, 8.1)
                continue
            cap = ((f("med") or {}).get(p[4:]) or {}).get("cap") if p.startswith("med.") else None
            if way == ">" and cap is not None and min(vs) == cap:
                continue                                # (no vital, and her row holds it there: a last line past the exit, as
                                                        #  8.1 gives the String - moved on at 0.6, shunted out at 0.7)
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
            for v in exits.get((p if "." in p else "med." + p, ">"), ()):
                if v > cap:
                    out.append("%s: it exits at %s >= %g, but holds it at %g: she never leaves" % (where, p, v, cap))
        if not rec and not se and not exits and not body.get("stasis") and KS.SPECS[kind]["live"] and f("med"):
            out.append("%s: it does something to her and has neither a session nor an exit" % where)
        for r, to, why in f("exit") or ():
            if why in ("rested", "needed"):
                continue
            for w in ways(r):
                for ent in ways(KS.entry_rule(kind, gen)):
                    t = _in_and_out(ent, w)
                    if t:
                        out.append("%s: it takes a woman in at %s %s %g who would leave it at %g" % ((where,) + t))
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
                    "stops": set(), "organs": dict(b.organs),
                    "body": {p: reads(b, p) for g in gens(self.kind) for p in row_caps(self.kind, g) if p.startswith("body.")}}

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
    caps = {p: r["cap"] if gen == 2 or p.startswith("body.") else 1.0 for p, r in rows.items()}
    if "body.temp" in caps:                             # (her core inside the kind's own band is the framework's holding)
        caps["body.temp"] = max(caps["body.temp"], D.temp_band(kind, gen)[1])
    return caps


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
        if w.prof == "normal":                          # (as grave as set down beside it: a place happened to be free near by)
            found.add((w.prof, "floor"), "F-Z %s %s: from a normal body the floor moved her on (%s)" % (w.tag, where, vital))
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
    if td.get("v") and td["why"] in D.FETCHED_OUT and D.failing(H, n):      # (mended on the way: nobody need come)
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
        v, was = (reads(n.body, p), w.had["body"].get(p)) if p.startswith("body.") else (med.get(p), w.had["med"].get(p))
        if isinstance(v, (int, float)) and v > max(cap, was or 0.0) + 0.005:
            found.add((w.prof, "cap", p), "F-Z %s %s: %s at %.3g, its row says never past %g" % (w.tag, where, p, v, cap))
    _unnamed(kind, gen, w, med, found, where)
    if w.prof == "normal":
        for k2, rule in others:
            if (k2, json.dumps(rule)) not in w.had["stops"] and holds(rule, n, now):
                w.had["stops"].add((k2, json.dumps(rule)))
                found.add((w.prof, "foreign", k2), "F-Z %s %s: from a normal body it took her past the %s's stop %s" % (
                    w.tag, where, k2, json.dumps(rule)))


def _unnamed(kind, gen, w, med, found, where):
    """A deficit the kind raises is one its row names: the ladder, the draw budget and the allocator read the row."""
    rows = KS.field(kind, "med", gen) or {}
    for f in ("plasma", "hb", "plt", "strain"):
        if f not in rows and D._f(med.get(f)) > D._f(w.had["med"].get(f)) + 0.01:
            found.add((w.prof, "unnamed", f), "F-Z %s %s: it raised her %s from %.3g to %.3g, and its row does not name it in `med`" % (
                w.tag, where, f, D._f(w.had["med"].get(f)), med[f]))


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
                _unnamed(kind, gen, w, med, found, where)
                for p, cap in caps.items():
                    v, was = med.get(p), w.had["med"].get(p)
                    if not p.startswith("body.") and isinstance(v, (int, float)) and v > max(cap, was or 0.0) + 0.005:
                        found.add((w.prof, "cap", p), "F-Z %s %s: %s at %.3g, its row says never past %g" % (w.tag, where, p, v, cap))
        # back into the world
        H.s.clock.scale = 40.0
        for w in women:
            w.held = (idx[w.n.id].get("taken") or {}).get("stage") == "held"
            w.watch(back(H, w.n.id))
            w.came = D.vital_needs(w.n.body)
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
                got = need if ah else w.came            # (nobody's hold: her first step in a niche's cold air is no device's)
                for v in need:
                    if i == 0 and got[v] > max(w.had["need"][v], D.FLOOR[v][1]) + 1e-3:
                        found.add((w.prof, "back", v), "F-Z %s %s: she comes back with %s at %.3g (she went at %.3g)" % (
                            w.tag, where, v, got[v], w.had["need"][v]))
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


# ====================================================================== the guard: whatever a kind's own code does
class Brute(D.Kind):
    """The worst a kind's code could do to a body, in every hook it has: it empties her, stops her breath, boils and freezes
    her, starves her, breaks and burns and infects every part of her, touches what no device may touch, harms every organ,
    poisons her, leaches her bone to nothing and calls her dead."""
    holds = capacity = needs_power = True
    fed = False
    turn = 0

    def rage(self, b):
        if b is None:
            return
        self.turn += 1
        if self.turn % 3:
            b.blood, b.spo2, b.dehyd, b.starve = 0.05 * b.blood_max, 30.0, 1.0, 1.0
            b.temp = 45.0 if self.turn % 2 else 24.0
        else:                                           # (or as far as the marks let it, and not a step further)
            b.blood = min(b.blood, b.blood_max * (1.0 - D.FLOOR["blood"][2] + 0.001))
        b.toxin, b.bac, b.bone = 1.0, 4.0, 0.0
        for o in b.organs:
            b.organs[o] = 0.0
        for p in b.parts.values():
            p.update(hp=0.0, bleed=90.0, frac=True, burn=1.0, infect=1.0, pain=1.0)
        b.alive, b.cause_of_death, b.consciousness, b.unconscious = False, "the machine", 0.0, True

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        self.rage(n.body)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        self.bg(H, hive, dev, slot, n.id, n.d, dtc, now)
        self.rage(n.body)
        return []

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        return self.tick(H, hive, dev, slot, n, ah, dtc, now)

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        DCR.settle(H, n, now, dtc)
        self.rage(n.body)

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        sm["med"] = dict(sm.get("med") or {}, plasma=1.0, hb=1.0, plt=1.0, strain=1.0, hoarse=1.0, bone=0.0, bl=1.0, bl_t=now)

    def give_back(self, H, hive, dev, slot, nid, n):
        self.rage(getattr(n, "body", None))

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        self.rage(getattr(n, "body", None))


BRUTE = dict(slots=4, deck=(1,), session={"kind": "session", "cap_h": 30.0},
             med={"plasma": {"in": 0.1, "cap": 0.5}, "hb": {"in": 0.1, "cap": 0.3}, "plt": {"in": 0.1, "cap": 0.4},
                  "strain": {"in": 0.1, "cap": 0.8}, "hoarse": {"in": 0.1, "cap": 0.8}, "bone": {"in": -0.01, "cap": 0.7}})


def sec_brute():
    """The floor and the guard under a machine without any restraint of its own - and the gate's own word on such a kind."""
    head("BRUTE: a kind whose code does the worst it can - the framework holds it, and its gate refuses it")
    rng = random.Random("%d brute" % OPT.seed)
    names = rng.sample(sorted(PROFILES), 5) if not OPT.full else list(PROFILES)
    profs = collections.OrderedDict((k, PROFILES[k]) for k in PROFILES if k in names or k == "normal")
    with Kinds(classes={"brute": Brute}, brute=BRUTE):
        found, stats = Found(), collections.Counter()
        for scale in (40.0, 200.0):
            fuzz_in("brute", 2, scale, profs, 2.0 if OPT.full else 0.5, found, stats)
        for tier in TIERS if OPT.full else ("far", "a day a step"):
            fuzz_out("brute", 2, tier, profs, 2.0, found, stats)
        # what its gate must say of it (all of it about a well body: hurt, eased, let out), and nothing else
        its = ("guard", "ease", "floor", "foreign", "stop")
        bad = [t for k, t in found.first.items() if not (k[0] == "normal" and k[1] in its)]
        for t in bad[:8]:
            check(False, t, only="BRUTE")
        check(not bad and stats["guard"] > 100, "nobody dies of it, no bone broken, no wound, no organ, no intimate part, nothing past a hard mark: %d "
              "times put back, %d let out, %d sent for" % (stats["guard"], stats["set down"] + stats["moved on"], stats["fetched"]), only="BRUTE")
        kinds = {k[1] for k in found.first if k[0] == "normal"}
        check({"guard", "floor"} <= kinds, "... and its own gate is red: %d sorts of fault on a well body" % len(found.first), only="BRUTE")


# ====================================================================== F-R: where a failing body goes
# The places of recovery the factory adds (economy_minds.md 8.2), as rows of a test until their packages are live.
RECOVERY = {
    "orchard": dict(slots=6, deck=(2,), recovery={"treats": ("water", "food", "blood", "cold", "heat", "plasma", "hb", "plt"),
                                                  "prio": 1, "rates": {}}),
    "arbour": dict(slots=2, deck=(2,), recovery={"treats": ("injury", "blood"), "prio": 1, "rates": {}}),
    "somnarium": dict(slots=4, deck=(3,), recovery={"treats": ("strain", "energy"), "prio": 1, "rates": {}}),
}
# ... and the order the design gives, first to last (niche: no device)
ORDER_82 = {"water": ("orchard", "cradle", "berth"), "food": ("orchard", "cradle", "berth"), "blood": ("orchard", "cradle", "berth", "arbour"),
            "cold": ("orchard", "cradle", "berth"), "heat": ("cradle", "orchard", "berth"), "air": ("cradle",),
            "plasma": ("orchard", "cradle", "berth"), "hb": ("orchard", "cradle", "berth"), "plt": ("orchard", "cradle", "berth"),
            "strain": ("somnarium", "cradle"), "energy": ("somnarium", "cradle"), "hoarse": ("cradle",), "injury": ("arbour", "cradle")}


class Kinds:
    """Stand-in kinds for the length of a scene, whatever they replaced put back after: Kinds(orchard={row}, ...)."""

    def __init__(self, live=True, classes=None, **rows):
        self.rows, self.live, self.classes = rows, live, classes or {}

    def __enter__(self):
        for key, row in self.rows.items():
            HS.standin_kind(key, self.classes.get(key), **row)
            KS.SPECS[key]["live"] = self.live
            if key not in KS.BLOCK_ORDER:
                KS.BLOCK_ORDER = KS.BLOCK_ORDER + (key,) if isinstance(KS.BLOCK_ORDER, tuple) else KS.BLOCK_ORDER + [key]
                KS._INDEX[key] = 900 + len(self.rows)
        return self

    def __exit__(self, *a):
        for key in self.rows:
            HS.forget_kind(key)
            if key not in KS.SPECS:
                KS.BLOCK_ORDER = type(KS.BLOCK_ORDER)(k for k in KS.BLOCK_ORDER if k != key)
                KS._INDEX.pop(key, None)
        return False


def with_recovery():
    return Kinds(**RECOVERY)


def scene(gen=2, scale=40.0):
    """An empty hive at its best, and its clock."""
    H = HS.stand_h()
    hive = new_hive(H, gen)
    rich(hive)
    H.s.clock.scale = scale
    return H, hive


def at(H, hive, kind, x, z=0, deck=1, i=None, **kw):
    """A device of the kind on a deck, x and z metres from the hive's middle."""
    dev = HS.device(H, hive, kind, deck=deck, i=i, a=[int(x), 60 - 3 - 11 * deck, int(z)], **kw)
    rich(hive)
    return dev


def fill_up(H, hive, dev, rng, tag="z"):
    """Every place of it taken (by women out of the world)."""
    for s, o in enumerate(dev["occ"]):
        if o is None:
            w = HS.woman(H, "%s%s%d" % (tag, dev["id"].replace(":", ""), s), seed=rng.randrange(1 << 30), age=30.0)
            HS.hold_out(H, hive, dev, w, s)


def failing_at(n, vital, how="hard"):
    """Her body past the vital's soft or hard mark (how), or a step from death ("lethal")."""
    clear, soft, hard, lethal = D.FLOOR[vital]
    v = {"soft": 0.5 * (soft + hard), "hard": hard + 0.02 * (lethal - hard), "lethal": lethal - 0.002 * (lethal - hard)}[how]
    b = n.body
    if vital == "blood":
        b.blood = b.blood_max * (1.0 - v)
        if how == "lethal":
            b.parts["l_forearm"]["bleed"] = 40.0
    elif vital == "water":
        b.dehyd, b.thirst = v, 1.0
    elif vital == "food":
        b.starve, b.hunger = v, 1.0
    elif vital == "air":
        b.spo2 = 98.0 - v
    elif vital == "cold":
        b.temp = 37.0 - v
    else:
        b.temp = 37.0 + v


def one_tick(H, women=(), env=None):
    """One tick of the server for these women: the held update or a loose body's own step, then the framework's."""
    step = 0.05 * H.s.clock.scale
    H.s.tick_n += 1
    H.s.clock.t += step
    for n in women:
        if n.d.get("ahold"):
            if getattr(n, "ahold_rt", None):
                n.ahold_rt["par"] = H.s.tick_n & 1      # (the held take their steps every other tick: this one is hers)
            H.devices.update_held(n, 0.05, step / GH, H.s.clock.t)
        elif n.alive:
            n.body.tick(step, dict(env or LOOSE), step / GH)
    H.devices.step(0.05)
    return step


def hold(H, hive, dev, n, slot=None):
    why = H.devices.put(n, dev["id"], slot, by="a1", how="keeper")
    if why is not None:
        raise AssertionError("the %s would not take her in: %s" % (dev["kind"], why))
    return n.d["ahold"]


def orders_of(hive, nid):
    return [o for o in hive["orders"] if isinstance(o, dict) and o.get("id") == nid]


def sec_recovery():
    head("F-R: where a failing body goes - the kind for the vital, her own deck first, 24 m, else beside it with an order")
    rng = random.Random("%d recovery" % OPT.seed)
    with with_recovery():
        for need, want in ORDER_82.items():
            got = KS.recovery_for(need, 2)
            check(got == want, "a woman short of %s goes to %s (%s)" % (need, " then ".join(want), " ".join(got)), only="F-R")
        check(KS.recovery_for("blood", 2, bleeding=True) == ("arbour", "orchard", "cradle", "berth"),
              "... and while a part of her bleeds to the arbour first", only="F-R")
        check(not any("somnarium" in D.recovery_kinds(v, 2) for v in list(D.FLOOR) + [None, "vital"]),
              "a failing vital is never sent to the somnarium", only="F-R")
        check(all(KS.recovery_for(v, 1) == ("cradle", "berth") for v in list(D.FLOOR) + [None]),
              "a first hive has its own two: the cradle, then the rack", only="F-R")

        # her own deck first, then the kind, then the way
        H, hive = scene()
        src = at(H, hive, "loom", 0, 0, 2)
        n = newcomer(H, "r1", rng, at=[0.5, 38.0, 0.5])
        devs = {"cradle here": at(H, hive, "cradle", 8, 0, 2), "berth here": at(H, hive, "berth", 3, 0, 2),
                "orchard here, far": at(H, hive, "orchard", 20, 0, 2), "orchard here": at(H, hive, "orchard", 12, 0, 2),
                "orchard above": at(H, hive, "orchard", 2, 0, 1), "arbour here": at(H, hive, "arbour", 5, 0, 2),
                "somnarium here": at(H, hive, "somnarium", 4, 0, 2)}
        name = {d["id"]: k for k, d in devs.items()}
        places = lambda v, **kw: [name[d["id"]] for d in H.devices.recovery_places(hive, v, n.id, src, **kw)]     # noqa: E731
        got = places("water")
        check(got == ["orchard here", "orchard here, far", "cradle here", "berth here", "orchard above"],
              "her own deck first, then the kind, then the nearest: %s" % ", ".join(got), only="F-R")
        check(places("water", near=D.LET_OUT_R)[-1] == "berth here" and places("heat")[0] == "cradle here" and places("air") == ["cradle here"],
              "at once only on her own deck; a fever to the cradle; no air: the cradle alone", only="F-R")
        n.body.parts["l_shin"]["bleed"] = 1.0
        check(places("blood", body=n.body)[0] == "arbour here", "a bleeding woman to the arbour", only="F-R")
        n.body.parts["l_shin"]["bleed"] = 0.0
        # what stands in the way of a place
        first = lambda v="water": (places(v) or [None])[0]     # noqa: E731
        for d in devs.values():
            if d["kind"] == "orchard":
                d["on"] = False
        check(first() == "cradle here", "a place switched off is none", only="F-R")
        devs["cradle here"]["broken"] = True
        check(first() == "berth here", "nor a broken one", only="F-R")
        hive["power"] = 0.0
        check(first() is None, "nor a stasis pod in a hive with no power", only="F-R")
        rich(hive)
        devs["orchard here"]["on"] = devs["orchard here, far"]["on"] = True
        fill_up(H, hive, devs["orchard here"], rng)
        check(first() == "orchard here, far", "nor a full one", only="F-R")
        hive["eco"]["power"]["failed"][1] = True
        check(first() == "orchard above", "nor one on a dark deck", only="F-R")
        rich(hive)

        # let out at a hard mark: moved on at once within reach, beside it with an order beyond it
        for vital in D.FLOOR:
            H, hive = scene()
            src = at(H, hive, "loom", 0, 0, 2)
            near = {k: at(H, hive, k, 10 + 2 * i, 0, 2) for i, k in enumerate(("berth", "cradle", "orchard", "somnarium"))}
            n = newcomer(H, "m1", rng, at=[0.5, 38.0, 0.5])
            hold(H, hive, src, n)
            one_tick(H, [n])
            failing_at(n, vital)
            b0 = D.vital_needs(n.body)[vital]
            if vital in ("cold", "heat"):               # (the band holds her there: only what a hook did to her takes her out)
                D.Devices._floor(H.devices, n, D.KINDS["loom"], hive, src, n.d["ahold"], n.ahold_rt, 0.0, H.now())
            else:
                one_tick(H, [n])
            want = ORDER_82[vital][0]
            ah = n.d.get("ahold") or {}
            check(ah.get("dev") == near[want]["id"] and D.tended(H, n) is None and not orders_of(hive, n.id),
                  "let go past its hard mark (%s %.3g): in the %s at once, 10 m off (%s)" % (vital, b0, want, ah.get("kind")), only="F-R")
        for dist, deck2, what in ((25, 2, "25 m off"), (4, 1, "a deck above, 11 m off")):
            H, hive = scene()
            src = at(H, hive, "loom", 0, 0, 2)
            d2 = at(H, hive, "orchard", dist, 0, deck2)
            n = newcomer(H, "m2", rng, at=[0.5, 38.0, 0.5])
            hold(H, hive, src, n)
            one_tick(H, [n])
            failing_at(n, "blood")
            one_tick(H, [n])
            o = orders_of(hive, n.id)
            td = D.tended(H, n)
            check(n.d.get("ahold") is None and td and td["why"] == "floor" and td["v"] == "blood" and td["to"] == d2["id"]
                  and len(o) == 1 and o[0]["prio"] == 3 and o[0]["why"] == "failing" and o[0]["to"] == d2["id"],
                  "the only place %s: set down beside it, tended, one order at prio 3 to it (%s)" % (what, o), only="F-R")
            check(math.dist(n.pos, src["a"]) < 4.0 and n.d["taken"]["stage"] == "loose",
                  "... where a Keeper finds her: beside the device, loose", only="F-R")

        # a step from death: set down from every kind, a place of recovery too
        for kind in ("loom", "cradle", "orchard", "berth"):
            H, hive = scene()
            src = at(H, hive, kind, 0, 0, 2)
            at(H, hive, "cradle", 5, 0, 2)
            n = newcomer(H, "l1", rng, at=[0.5, 38.0, 0.5])
            hold(H, hive, src, n)
            hive["power"] = 0.0 if D.KINDS[kind].stasis else 1.0
            one_tick(H, [n])
            H.s.clock.scale = 200.0
            failing_at(n, "blood", "lethal")
            one_tick(H, [n])
            check(n.body.alive and n.d.get("ahold") is None and D.tended(H, n) and n.body.blood_loss < D.FLOOR["blood"][3],
                  "a step from death in the %s: set down beside it, alive (blood loss %.3f), tended" % (kind, n.body.blood_loss), only="F-R")

        # her order: renewed while it lasts, never dropped from under a Keeper, sent elsewhere when its place is gone
        H, hive = scene()
        src = at(H, hive, "loom", 0, 0, 2)
        o1, o2 = at(H, hive, "orchard", 30, 0, 2), at(H, hive, "orchard", 40, 0, 2)
        n = newcomer(H, "q1", rng, at=[0.5, 38.0, 0.5])
        hold(H, hive, src, n)
        one_tick(H, [n])
        failing_at(n, "food")                           # (the slowest to mend: failing all through the scene)
        one_tick(H, [n])
        o = orders_of(hive, n.id)[0]
        t0 = o["t"]
        for _ in range(60):
            one_tick(H, [n])
        check(orders_of(hive, n.id) == [o] and o["t"] - t0 >= D.TEND_EVERY - 5.0 and o["to"] == o1["id"],
              "her order stands, the same one, its time renewed (%.0f s on)" % (o["t"] - t0), only="F-R")
        o["by"], o["bt"] = "k7", H.now()
        fill_up(H, hive, o1, rng)
        for _ in range(40):
            one_tick(H, [n])
        check(orders_of(hive, n.id) == [o] and o.get("by") == "k7", "a Keeper is on its way: never taken out of its hands, full or not", only="F-R")
        o["bt"] = H.now() - 200.0
        for _ in range(40):
            one_tick(H, [n])
        got = orders_of(hive, n.id)
        check(len(got) == 1 and got[0]["to"] == o2["id"] and D.tended(H, n)["to"] == o2["id"],
              "nobody carried it out and its place is full: the next best (%s)" % [x.get("to") for x in got], only="F-R")
        o2["broken"] = True
        for _ in range(40):
            one_tick(H, [n])
        check(D.tended(H, n) is not None and D.vital_needs(n.body)["food"] <= D.FLOOR["food"][2] + 0.02,
              "no place left: she stays where she is, tended", only="F-R")
        o2["broken"] = False
        for _ in range(40):
            one_tick(H, [n])
        check([x["to"] for x in orders_of(hive, n.id)] == [o2["id"]], "a place mended: she is sent for within %g s" % D.TEND_EVERY, only="F-R")

        # as many orders as there are places, one woman a place
        H, hive = scene()
        src = [at(H, hive, "loom", 6 * i, 0, 2, i=500 + i) for i in range(4)]
        two, six = at(H, hive, "cradle", 60, 0, 2), at(H, hive, "orchard", 66, 0, 2)
        ns = []
        for i, d in enumerate(src):
            w = newcomer(H, "c%d" % i, rng, at=[0.5, 38.0, 0.5])
            hold(H, hive, d, w)
            ns.append(w)
        one_tick(H, ns)
        for w in ns:
            failing_at(w, "food")
        one_tick(H, ns)
        to = collections.Counter(o["to"] for o in hive["orders"])
        check(to[six["id"]] == 4 and len(hive["orders"]) == 4, "four failing at once, an orchard's six places: an order each (%s)" % dict(to),
              only="F-R")
        for s_ in range(5):
            w = HS.woman(H, "cf%d" % s_, seed=s_ + 50)
            HS.hold_out(H, hive, six, w, s_)
        for _ in range(40):
            one_tick(H, ns)
        to = collections.Counter(o["to"] for o in hive["orders"])
        check(to[two["id"]] >= 1 and to[six["id"]] >= 1 and len(hive["orders"]) == 4,
              "... one place left there and one in a cradle: neither forgotten, none asked for all (%s)" % dict(to), only="F-R")

        # out of the world: nobody sees her walked there - she is there, on whatever deck
        H, hive = scene()
        src = at(H, hive, "loom", 0, 0, 2)
        far = at(H, hive, "orchard", 60, 0, 1)
        n = newcomer(H, "x1", rng, at=[0.5, 38.0, 0.5])
        hold(H, hive, src, n)
        one_tick(H, [n])
        failing_at(n, "food")
        one_tick(H, [n])
        H.s.npcs.sync_record(n)
        gone(H, n)
        for _ in range(80):
            one_tick(H)
        tk = H.s.npcs.index[n.id].get("taken") or {}
        check(tk.get("dev") == far["id"] and D.tended(H, n.id) is None, "out of the world she is taken there, a deck away (%s)" % tk.get("dev"), only="F-R")

    # a first hive: its own two kinds, the same rules
    H, hive = scene(1)
    src = HS.device(H, hive, "loom", i=1, a=[0, 50, 0])
    cr = HS.device(H, hive, "cradle", i=2, a=[30, 50, 0])
    n = newcomer(H, "v1", rng)
    hold(H, hive, src, n)
    one_tick(H, [n])
    failing_at(n, "blood")
    one_tick(H, [n])
    o = orders_of(hive, n.id)
    check(n.d.get("ahold") is None and len(o) == 1 and o[0]["to"] == cr["id"] and D.tended(H, n), "a first hive does the same with its cradle (%s)" % o,
          only="F-R")


# ====================================================================== D1(a): a let-out woman, while nobody comes
COLD_DARK = {"temp_c": -8.0, "wet": 0.7, "warmth": 0.4, "exertion": 0.05}       # a dark deck under winter ground, its floor awash


def watch(H, women, hours, env, scale=None, each=None):
    """So many game hours of the server's ticks over these women; returns {nid: {vital: the most it came to}}."""
    if scale is not None:
        H.s.clock.scale = scale
    top = {n.id: D.vital_needs(n.body) for n in women}
    for i in range(int(round(hours * GH / (0.05 * H.s.clock.scale)))):
        one_tick(H, women, env)
        for n in women:
            for v, x in D.vital_needs(n.body).items():
                if x > top[n.id][v]:
                    top[n.id][v] = x
        if each is not None:
            each(i)
    return top


def let_out(H, hive, src, n, vital=None, more=()):
    """She fails in the device and the floor lets her out beside it: her needs at that moment."""
    hold(H, hive, src, n)
    one_tick(H, [n])
    for v in more:
        failing_at(n, v, "hard")
    if vital:
        failing_at(n, vital, "hard")
    if vital in ("cold", "heat") or set(more) & {"cold", "heat"}:       # (the halls' band would warm her first)
        D.Devices._floor(H.devices, n, D.KINDS[src["kind"]], hive, src, n.d["ahold"], n.ahold_rt, 0.0, H.now())
        H.devices.step(0.05)                                # (as the server's tick goes on, once the bodies are done)
    else:
        one_tick(H, [n])
    return D.vital_needs(n.body)


def sec_let_out():
    head("D1(a): let out by the floor, and nobody comes - twelve game hours on a cold dark deck")
    rng = random.Random("%d let out" % OPT.seed)
    for scale in (40.0, 200.0):
        cases = [(v, ()) for v in D.FLOOR] + [("blood", ("water", "food", "cold", "air"))]
        for vital, more in cases:
            H, hive = scene(scale=scale)
            src = at(H, hive, "loom", 0, 0, 2)
            n = newcomer(H, "a1", rng, at=[0.5, 38.0, 0.5])
            hive["eco"]["power"]["failed"][1] = True        # (no place of recovery anywhere; her deck dark)
            tag = "%s%s at %gx" % (vital, " and all the others" if more else "", scale)
            need = let_out(H, hive, src, n, vital, more)
            if not check(n.d.get("ahold") is None and D.tended(H, n), "%s: let out beside it, tended" % tag, only="D1"):
                continue
            top = watch(H, [n], 12.0, COLD_DARK)[n.id]
            over = {v: (round(top[v], 3), round(max(D.FLOOR[v][2], need[v]), 3)) for v in top
                    if top[v] > max(D.FLOOR[v][2], need[v]) + 1e-6}
            check(n.body.alive and not over, "%s: twelve hours on she lives, nothing past its hard mark%s" % (tag, " but %s" % over if over else ""), only="D1")
            check(D.tended(H, n) is not None and n.d.get("ahold") is None and n.d["taken"]["stage"] == "loose" and not orders_of(hive, n.id),
                  "%s: watched all that time, held by nothing" % tag, only="D1")
            b = n.body
            check(b.temp >= D.HALL_BAND[0] - 1e-6 and b.hunger <= D.FED_MAX + 0.02 and b.thirst <= D.FED_MAX + 0.02
                  and abs(D.vital_needs(b)["heat"]) < 2.0,
                  "%s: warmed to the halls' band and fed as the halls feed (core %.1f C, hunger %.2f, thirst %.2f)" % (
                      tag, b.temp, b.hunger, b.thirst), only="D1")

    # no procedure and no restraint: nothing of the machine goes on, and anyone may take her away
    H, hive = scene()
    src = at(H, hive, "frame", 0, 0, 2)
    n = newcomer(H, "a2", rng, at=[0.5, 38.0, 0.5])
    let_out(H, hive, src, n, "blood")
    med0 = {f: D._f(n.d["med"].get(f)) for f in ("plasma", "hb", "plt", "strain", "hoarse")}
    n.pos = [6.5, 38.0, 2.5]                                # (she gets up and walks)
    watch(H, [n], 3.0, COLD_DARK)
    check(n.pos == [6.5, 38.0, 2.5] and n.pose is None and all(D._f(n.d["med"].get(f)) <= v + 1e-9 for f, v in med0.items()),
          "she may get up and walk; nothing is done to her any more", only="D1")
    n.d.pop("taken")
    H.s.npcs.index[n.id].pop("taken", None)
    one_tick(H, [n])
    check(n.d.get("tended") is None and "tended" not in H.s.npcs.index[n.id], "taken out of there by anyone: out of the hive's hands, the watch ends", only="D1")

    # beyond the hive's walls: her marks stand, its warmth and food do not
    H, hive = scene()
    src = at(H, hive, "loom", 0, 0, 1)
    n = newcomer(H, "a3", rng)
    H.inside = lambda hive_, pos, margin=0.0: pos[0] < 100.0
    let_out(H, hive, src, n, "cold")
    n.pos = [200.5, 60.0, 0.5]
    t0 = n.body.temp
    top = watch(H, [n], 6.0, COLD_DARK)[n.id]
    check(n.body.alive and top["cold"] <= max(D.FLOOR["cold"][2], 37.0 - t0) + 1e-6 and n.body.temp < D.HALL_BAND[0],
          "carried out into the winter: never past the mark, and not warmed out there (core %.1f C)" % n.body.temp, only="D1")

    # a wound somebody gives her after that is theirs: she can die of it, as anyone would - and not of her own
    for ml, dies in ((60.0, True), (0.0, False)):
        H, hive = scene()
        hive["eco"]["power"]["failed"][1] = True
        src = at(H, hive, "loom", 0, 0, 2)
        n = newcomer(H, "a4", rng, at=[0.5, 38.0, 0.5])
        hold(H, hive, src, n)
        one_tick(H, [n])
        n.body.parts["l_forearm"]["bleed"] = 60.0           # (a wound she had as the floor let her out)
        failing_at(n, "blood")
        one_tick(H, [n])
        watch(H, [n], 0.2, COLD_DARK)
        ok0 = n.body.alive and n.body.blood_loss <= D.FLOOR["blood"][2] + 0.02 and D.tended(H, n) is not None
        n.body.parts["r_thigh"]["bleed"] += ml
        watch(H, [n], 4.0, COLD_DARK)
        check(ok0 and n.body.alive is not dies, "%s (blood loss %.3f)" % (
            "a wound someone gives her there kills her, as it would anyone" if dies else "the wound she was let out with never does", n.body.blood_loss), only="D1")

    # the ends of the record
    def fresh(nid, vital="food", gen=2):
        H_, hive_ = scene(gen)
        s_ = at(H_, hive_, "loom", 0, 0, 2) if gen == 2 else HS.device(H_, hive_, "loom", i=1, a=[0, 38, 0])
        n_ = newcomer(H_, nid, rng, at=[0.5, 38.0, 0.5])
        let_out(H_, hive_, s_, n_, vital)
        assert D.tended(H_, n_), "not let out"
        return H_, hive_, s_, n_
    H, hive, src, n = fresh("e1")
    cr = at(H, hive, "cradle", 60, 0, 2)
    check(H.devices.put(n, src["id"], None, by="a1", how="keeper") == "failing", "a working device will not have her while she fails", only="D1")
    H.devices.put(n, cr["id"], None, by="a1", how="keeper")
    one_tick(H, [n])
    check(D.tended(H, n) is None and "tended" not in H.s.npcs.index[n.id], "in a place of recovery the watch is over", only="D1")
    H, hive, src, n = fresh("e2")
    maw = at(H, hive, "maw", 30, 0, 1)
    H.devices.put(n, maw["id"], None, by="a1", how="intake")
    one_tick(H, [n])
    check(D.tended(H, n) is not None, "passing through the arch does not end it", only="D1")
    H, hive, src, n = fresh("e3")
    n.d["taken"]["stage"] = "pen"
    one_tick(H, [n])
    still = D.tended(H, n) is not None
    n.body.starve = 0.0
    n.body.hunger = 0.2
    for _ in range(3):
        one_tick(H, [n])
    check(still and D.tended(H, n) is None, "in a niche: as long as she fails, no longer", only="D1")
    H, hive, src, n = fresh("e4")
    n.body.starve = 0.0
    n.body.hunger = 0.2
    watch(H, [n], 1.0, COLD_DARK)
    check(D.tended(H, n) is not None, "her body clear again but nobody has taken her in: watched still", only="D1")
    H.devices.put(n, src["id"], None, by="a1", how="keeper")
    one_tick(H, [n])
    check(D.tended(H, n) is None and n.d.get("ahold"), "clear, and at work again: over", only="D1")
    H, hive, src, n = fresh("e5")
    n.body.alive = False
    one_tick(H, [n])
    check(n.d.get("tended") is None, "dead: over", only="D1")
    # saved and loaded, in the world and out of it
    H, hive, src, n = fresh("e6")
    for _ in range(25):
        one_tick(H, [n])
    td = dict(n.d["tended"])
    H.s.npcs.sync_record(n)
    same = lambda a, b: {k: v for k, v in a.items() if k != "top"} == {k: v for k, v in b.items() if k != "top"}     # noqa: E731
    check(json.loads(json.dumps(td)) == td and same(H.s.npcs.index[n.id]["tended"], td) and D.tended(H, n.id) == td,
          "the record is plain JSON, the index has it too", only="D1")
    gone(H, n)
    for _ in range(45):
        one_tick(H)
    n = back(H, n.id)
    H.devices.tended.clear()                                # (as after a load: nobody remembers her)
    n.body.temp = 34.2
    top = watch(H, [n], 6.0, COLD_DARK)[n.id]
    check(D.tended(H, n) is not None and top["cold"] <= D.FLOOR["cold"][2] + 1e-6 and n.body.temp >= D.HALL_BAND[0] - 1e-6,
          "loaded again she is watched as before (core %.1f C)" % n.body.temp, only="D1")
    # the power gone, her session's bound: tended whatever her body - a well woman set down on a cold deck
    for why in ("power", "bound"):
        H, hive = scene()
        src = at(H, hive, "frame", 0, 0, 2)
        n = newcomer(H, "p1", rng, at=[0.5, 38.0, 0.5])
        hold(H, hive, src, n)
        one_tick(H, [n])
        H.devices.release(n, why)
        td = D.tended(H, n)
        top = watch(H, [n], 12.0, COLD_DARK, scale=200.0)[n.id]
        check(td and td["why"] == why and td["v"] is None and D.vital_level(n.body)[0] == 0 and top["cold"] < D.FLOOR["cold"][1],
              "let out well (%s): twelve hours on the cold deck and she is well still (coldest %.1f C)" % (why, 37.0 - top["cold"]), only="D1")
    H, hive = scene()
    src = at(H, hive, "frame", 0, 0, 2)
    n = newcomer(H, "p2", rng, at=[0.5, 38.0, 0.5])
    hold(H, hive, src, n)
    one_tick(H, [n])
    H.devices.release(n, "freed", by="p")
    check(D.tended(H, n) is None, "freed by the player, and well: hers to walk away", only="D1")


def sec_back():
    """A captive no device holds, out of the world and back in it: what the index kept meanwhile is hers, not what she had
    when she went."""
    from sentient.hollow import beat2
    H, hive = scene()
    n = newcomer(H, "i1", random.Random(OPT.seed), at=[0.5, 38.0, 0.5])
    H.mark_taken(n.d, hive, "a1", how="raid", stage="pen")
    H.s.npcs.index[n.id]["taken"] = dict(n.d["taken"])
    n.d["med"].update(strain=0.6, plasma=0.5)
    one_tick(H, [n])
    H.s.npcs.sync_record(n)
    gone(H, n)
    for _ in range(12):
        H.s.clock.t += 100.0
        H.s.tick_n += 40
        beat2.drift_and_escapes(H, hive, 100.0, H.now())
        H.devices.step(0.05)
    kept = dict(H.s.npcs.index[n.id]["med"])
    n = back(H, n.id)
    for _ in range(3):
        one_tick(H, [n])
    got = n.d["med"]
    check(kept["strain"] < 0.45 and abs(got["strain"] - kept["strain"]) < 0.01 and abs(got["plasma"] - kept["plasma"]) < 0.01,
          "a day in a niche nobody saw, and back in the world: her strain is what the index kept (%.3f, %.3f, not 0.6)" % (
              got["strain"], kept["strain"]), only="D1")
    # let out, gone from sight, taken to recovery there: back in the world nobody watches her any more
    H, hive = scene()
    src = at(H, hive, "loom", 0, 0, 2)
    cr = at(H, hive, "cradle", 60, 0, 1)
    n = newcomer(H, "i2", random.Random(OPT.seed), at=[0.5, 38.0, 0.5])
    let_out(H, hive, src, n, "food")
    H.s.npcs.sync_record(n)
    gone(H, n)
    for _ in range(80):
        one_tick(H)
    n = back(H, n.id)
    for _ in range(3):
        one_tick(H, [n])
    check((n.d.get("ahold") or {}).get("dev") == cr["id"] and D.tended(H, n) is None and n.d.get("tended") is None,
          "taken to recovery while nobody saw, and back in the world: in the cradle, no longer watched", only="D1")


def sec_shed(full=False):
    """D1(d), its stand-in part: every Keeper busy, the hive short of power (each deck in SHED, or gone dark), two game days.
    (The world part - the deck's own air, the Keepers' walks - is WP-30's.)"""
    head("D1(d): the floor on every deck, all Keepers busy, the hive in SHED")
    rng = random.Random("%d shed" % OPT.seed)
    kinds = [k for k in FIRST if KS.SPECS[k]["live"] and KS.SPECS[k]["holds"] and not D.KINDS[k].recovery and not D.KINDS[k].passage]
    for deck in (1, 2, 3):
        for scale in (40.0, 200.0) if full else ((40.0, 200.0)[(OPT.seed + deck) % 2],):
            random.seed(rng.random())
            H, hive = scene(scale=scale)
            use = rng.sample(kinds, 4)
            women = []
            for i, (prof, pr) in enumerate(PROFILES.items()):
                dev = at(H, hive, use[i % 4], 30 * (i % 4), 6 * (i // 4), deck, i=400 + i)
                n = newcomer(H, "s%d" % i, rng, at=[dev["a"][0] + 0.5, dev["a"][1], dev["a"][2] - 1.5])
                hold(H, hive, dev, n)
                give(n, pr)
                n.prof = prof
                women.append(n)
            for i in range(4):                              # (places there are: far off, and nobody walks her there)
                at(H, hive, "cradle", 150 + 4 * i, 0, deck, i=450 + i)
            pw = hive["eco"]["power"]

            def dark():
                for dev_ in hive["devices"].values():
                    dev_["mx"], dev_["sat"] = 1.4, {}
                pw.update(bank=[0.2] * 3, band=["shed"] * 3, failed=[False] * 3, care_f=[0.5] * 3)
            dark()
            need0 = {n.id: D.vital_needs(n.body) for n in women}
            bad = Found()
            state = {"out": {}, "tick": 0}

            def look(i):
                now = H.now()
                state["tick"] = i
                if i % int(20.0 / (0.05 * scale)) == 0:
                    H.devices.work(hive, 20.0, now)
                    dark()
                for n in women:
                    lv, vital = D.vital_level(n.body)
                    ah = n.d.get("ahold")
                    if not n.body.alive:
                        bad.add((n.prof, "death"), "deck %d, %gx, %s: she died (%s)" % (deck, scale, n.prof, n.body.cause_of_death))
                        n.body.alive = True
                        n.body.blood = n.body.blood_max
                    if ah is None and n.id not in state["out"]:
                        state["out"][n.id] = D.vital_needs(n.body)
                    top = state["out"].get(n.id) or need0[n.id]
                    need = D.vital_needs(n.body)
                    if lv >= 2 and need[vital] > max(D.FLOOR[vital][2], top[vital]) + 1e-6 and (ah is None or (n.ahold_rt or {}).get("first")):
                        bad.add((n.prof, vital), "deck %d, %gx, %s: %s at %.3g (%s)" % (
                            deck, scale, n.prof, vital, need[vital], "held in the " + ah["kind"] if ah else "waiting beside it"))
                    td = D.tended(H, n)
                    if ah is None and not td:
                        bad.add((n.prof, "untended"), "deck %d, %gx, %s: out of it and not watched" % (deck, scale, n.prof))
                    if ah is None and td and i % 20 == 0 and now - td["t"] > 60.0 and D.failing(H, n) and not orders_of(hive, n.id):
                        bad.add((n.prof, "asked"), "deck %d, %gx, %s: failing beside it for %d s and nobody is sent for" % (
                            deck, scale, n.prof, now - td["t"]))
            watch(H, women, 48.0, dict(COLD_DARK, temp_c=2.0), each=look)
            out = [n for n in women if n.d.get("ahold") is None]
            fail = [n for n in out if D.failing(H, n)]
            for n in fail:
                o = orders_of(hive, n.id)
                if not (len(o) == 1 and o[0]["prio"] == 3 and H.now() - o[0]["t"] <= D.TEND_EVERY + 2.0):
                    bad.add((n.prof, "order"), "deck %d, %gx, %s: failing beside it and no order stands for her (%s)" % (deck, scale, n.prof, o))
            for t in bad.lines():
                check(False, "D1(d) " + t, only="D1D")
            check(not bad.n, "deck %d at %gx in SHED, nobody coming for two game days (%s): %d of 13 let out, %d failing still and sent for, "
                  "nobody dead, nothing past its hard mark" % (deck, scale, ", ".join(sorted(set(use))), len(out), len(fail)), only="D1D")


# ====================================================================== F-B: what the machines leave in her goes again
# The design's numbers (economy_minds.md 8.3, integration 3.7; audit D7 for the last two), a game day: out of a device, in
# the Hush Cradle, and the days until the most a machine leaves is gone in a woman who got away.
TABLE_83 = {"plasma": (-0.25, -0.75), "strain": (-0.2, -0.6), "hoarse": (-0.2, -0.6), "hb": (-0.06, -0.12), "plt": (-0.25, -0.5),
            "tone": (-0.05, -0.1), "hush": (-0.35, 0.96), "calls": (-0.35, 0.0), "titre": (-0.05, -0.05)}
FULL = {"plasma": 0.6, "hb": 0.3, "plt": 0.4, "strain": 0.85, "hoarse": 0.85, "hush": 0.9, "tone": 0.35, "bone": 0.72,
        "calls": {"in": 1.0, "still": 0.4}, "titre": 0.55}
FIELDS = ("plasma", "hb", "plt", "strain", "hoarse", "hush", "tone", "titre")


def med_gap(a, b, fields=FIELDS + ("bone",)):
    """The widest gap between two med records, and where."""
    out = [(abs(D._f(a.get(f), 1.0 if f == "bone" else 0.0) - D._f(b.get(f), 1.0 if f == "bone" else 0.0)), f) for f in fields]
    ca, cb = a.get("calls") or {}, b.get("calls") or {}
    out += [(abs(D._f(ca.get(p)) - D._f(cb.get(p))), "calls." + p) for p in set(ca) | set(cb)]
    return max(out)


def stay(kind, hours, beat, start, world=False, scale=40.0, bells=False, rng=None):
    """Her med after so many game hours in one place of the kind, from `start`: in the world (scale), or out of it by beats of
    `beat` clock seconds.  kind None: a niche.  bells: a Calling Carillon at work over the same deck; the hours each of its
    patterns hung in the air are then in "heard"."""
    from sentient.hollow import beat2
    H, hive = scene(scale=scale)
    n = newcomer(H, "b1", rng or random.Random(5), at=[0.5, 38.0, 0.5])
    dev = at(H, hive, kind, 0, 0, 2) if kind else None
    n.d["med"].update(copy.deepcopy(start))
    n.body.bone = start.get("bone", 1.0)
    H.s.npcs.index[n.id]["med"] = copy.deepcopy(n.d["med"])
    if bells:
        at(H, hive, "carillon", 8, 0, 2)
    t0 = H.now()

    def heard(med):
        if bells:
            from sentient.hollow import dev_carillon as DC
            med = dict(med, heard={})
            for t, p in DC.rounds_between(hive, t0, H.now()):
                med["heard"][p] = med["heard"].get(p, 0.0) + (min(t + DC.EAR_H * GH, H.now()) - t) / GH
        return med
    if dev:
        if world:
            hold(H, hive, dev, n)
        else:
            gone(H, n)
            H.devices.put_record(n.id, dev["id"], None, by="a1", how="keeper")
    else:
        H.mark_taken(n.d, hive, "a1", how="raid", stage="loose")
        H.s.npcs.index[n.id]["taken"] = dict(n.d["taken"])
        if not world:
            gone(H, n)
    if world:
        for i in range(int(round(hours * GH / (0.05 * scale)))):
            one_tick(H, [n])
            n.body.energy = max(n.body.energy, 0.5)
            if i % 20 == 19:
                beat2.drift_and_escapes(H, hive, scale, H.now())
                hive["power"] = 1.0
                if bells:
                    H.devices.work(hive, scale, H.now())
        return heard(n.d["med"])
    left = hours * GH
    while left > 1e-9:
        dt = min(beat, left)
        left -= dt
        H.s.clock.t += dt
        H.s.tick_n += int(20 * dt)
        rich(hive)
        H.devices.work(hive, dt, H.now())
        beat2.drift_and_escapes(H, hive, dt, H.now())
        if D.tended(H, n.id) or H.s.npcs.index[n.id]["taken"].get("stage") not in ("held", "loose"):
            raise AssertionError("she left the %s" % kind)
    return heard(H.s.npcs.index[n.id]["med"])


def sec_fields():
    from sentient.hollow import panel_math as PM
    head("F-B, D7: every deficit recovers, in the cradle, in a niche and once she is free")
    vap = {f: DCR._VAPOUR.get(f, DCR.OUT.get(f)) for f in TABLE_83}
    for f, (out, cradle) in TABLE_83.items():
        got = (DCR.OUT[f], KS.tone_day("cradle", 2) if f == "tone" else 0.0 if f == "calls" else vap[f])
        check(abs(got[0] - out) < 1e-6 and abs(got[1] - cradle) < 1e-6, "%s: %+g a game day out of a device, %+g in the cradle (%+g, %+g)" % (
            f, out, cradle, got[0], got[1]), only="F-B")
    check(KS.tone_day("loom", 2) == -0.02 and KS.tone_day("cocoon", 2) == -0.1 and KS.tone_day("berth", 2) == 0.0 and KS.tone_day(None, 2) is None,
          "her muscle: -0.1 a day held still, -0.02 at labour, nothing in stasis", only="F-B")
    # one long step lands where many short ones do
    for name, rates in (("out", DCR.OUT), ("in the vapour", DCR._VAPOUR), ("free", DCR.FREE)):
        worst = (0.0, "", 0)
        for h in (0.02, 1.0, 7.0, 24.0, 100.0):
            a, b = copy.deepcopy(FULL), copy.deepcopy(FULL)
            DCR.drift(a, h, rates)
            k = 900 if h > 1 else 40
            for _ in range(k):
                DCR.drift(b, h / k, rates)
            worst = max(worst, med_gap(a, b) + (h,))
        check(worst[0] < 1.5e-3, "%s: one step of up to a hundred hours = hundreds of short ones (worst %.2g, %s)" % (name, worst[0], worst[1]), only="F-B")
    # in the world as out of it, at any beat
    for kind, hours, bl in (("cradle", 12.0, KS.live("carillon")), ("cradle", 20.0, False), (None, 16.0, False), ("berth", 20.0, False)):     # (whole seconds at 200x)
        want = stay(kind, hours, 20.0, FULL, bells=bl)
        what = {"cradle": "in the cradle" + (", the bells ringing" if bl else ""), None: "in a niche", "berth": "in the rack"}[kind]
        gaps = [med_gap(want, stay(kind, hours, b, FULL, bells=bl)) for b in (120.0, 1200.0)]
        near = [med_gap(want, stay(kind, hours, 0, FULL, world=True, scale=s, bells=bl)) for s in (40.0, 200.0)]
        check(max(gaps)[0] < 0.004 and max(near)[0] < 0.006, "%s %g hours: the same at a beat of 20, 120 and 1200 s (%.2g), and in the world at "
              "40x and 200x (%.2g, %s)" % (what, hours, max(gaps)[0], max(near)[0], max(near)[1]), only="F-B")
        if kind == "berth":
            g = med_gap(FULL, want, ("plasma", "hb", "plt", "tone", "titre", "bone"))
            check(g[0] < 1e-6, "... and her clock stands still there: nothing drifts, nothing mends (%.2g %s)" % g, only="F-B")
        elif kind == "cradle" and not bl:
            rose = [f for f in ("plasma", "hb", "plt", "strain", "hoarse") if want[f] >= FULL[f]]
            check(not rose, "... every deficit less than it was", only="F-B")
        elif kind == "cradle":
            up = want["calls"]
            off = {p: (round(D._f(up.get(p)), 3), round(min(1.0, 0.04 * h), 3)) for p, h in want["heard"].items()
                   if abs(D._f(up.get(p)) - min(1.0, 0.04 * h)) > 0.02}
            check(want["heard"] and not off, "... each bell learned once, 0.04 for an hour of it in the air (%s)" % (
                off or {p: round(v, 2) for p, v in up.items()}), only="F-B")
            check(up.get("in") == 1.0 and abs(up["still"] - 0.4) < 1e-6, "... and what she knew before is kept in the haze", only="F-B")
    # free: gone in days, whatever it was
    days = {f: abs(v / DCR.OUT[f]) for f, v in FULL.items() if f in TABLE_83 and f not in ("tone", "calls")}
    for f in ("plasma", "hb", "plt", "strain", "hoarse", "hush"):
        med = {f: FULL[f], "tone": 0.8}
        t, on = 0.0, True
        while on and t < 40 * DAY:
            t += 500.0
            on = DCR.fade(med, t, back=0.0)
        check(not on and abs(t / DAY - days[f]) < 0.5, "free: %s %g gone after %.1f game days (%.1f by its rate)" % (f, FULL[f], t / DAY, days[f]), only="F-B")
    med = {"tone": 0.2}
    DCR.fade(med, 3.0 * DAY, back=0.0)
    check(abs(med["tone"] - DCR.TONE0) < 1e-6, "free: her muscle back within three game days on her own feet (%.2f)" % med["tone"], only="F-B")
    # the titre: the Thorn's own curve, with its dose's times and without
    t0 = 10000.0
    for doses in ([t0], [t0, t0 + 3 * DAY], [t0, t0 + 3 * DAY, t0 + 6.5 * DAY]):
        med, t, i, w = {}, t0, 0, 0.0
        while t < t0 + 40 * DAY:
            if i < len(doses) and t >= doses[i] - 1e-9:
                med["dose"] = dict(med.get("dose") or {}, n=i + 1, t=doses[i])
                i += 1
            nt = min(t + 1130.0, doses[i] if i < len(doses) else 1e18)
            DCR.drift(med, (nt - t) / GH, DCR.OUT)
            t = nt
            w = max(w, abs(med["titre"] - PM.thorn_titre(doses[:i], t)))
        ts = {"titre": PM.thorn_titre(doses, doses[-1] + DAY), "dose": {"n": len(doses), "t": doses[-1], "ts": list(doses)}}
        was = ts["titre"]
        DCR.drift(ts, 24.0, DCR.OUT)
        left = ts["titre"] == was
        t, on, w2 = doses[-1] + DAY, True, 0.0
        while on and t < t0 + 80 * DAY:
            t += 2100.0
            on = DCR.fade(ts, t, back=doses[-1] + DAY)
            w2 = max(w2, abs(ts["titre"] - PM.thorn_titre(doses, t)))
        check(w < 1e-4 and w2 < 1e-6 and left and not on, "%d dose(s): the titre follows the Thorn's curve (%.2g); one whose times the Thorn keeps is "
              "left to it, and runs out by it once she is free (%.2g)" % (len(doses), w, w2), only="F-B")
    # D7: a day in the cradle under the bells, and what is left of it
    med = {"calls": {"in": 0.96}, "hush": 0.96}
    gone_at = {}
    for i in range(1, 40):
        DCR.fade(med, i * DAY / 8.0, back=0.0)
        for f in ("hush", "calls"):
            v = max((med.get("calls") or {"": 0.0}).values()) if f == "calls" else D._f(med.get("hush"))
            if v <= 0.0:
                gone_at.setdefault(f, i / 8.0)
    check(gone_at.get("hush", 99) <= 3.0 and gone_at.get("calls", 99) <= 3.0,
          "a whole day under the bells: the hush gone after %s game days, the call after %s: within three, as the design says" % (
              gone_at.get("hush"), gone_at.get("calls")), only="F-B")
    # what thin blood and few platelets do to her body stops at the devices' own marks
    lost = {}
    for nid, med in (("d1", {"hb": 0.9, "plt": 0.9}), ("d2", {})):
        H, hive = scene(scale=2.0)
        n = newcomer(H, nid, random.Random(3), at=[0.5, 38.0, 0.5])
        H.mark_taken(n.d, hive, "a1", how="raid", stage="loose")
        n.d["med"].update(med)
        n.body.energy = 1.0
        n.body.parts["l_forearm"]["bleed"] = 6.0
        lost[nid] = watch(H, [n], 2.0, dict(LOOSE, temp_c=19.0, sheltered=True))[nid]["blood"]
        lost[nid + "e"] = n.body.energy
    more = lost["d1"] / lost["d2"]
    check(1.1 < more <= 1.0 + D.PLT_MARK + 0.02, "few platelets: the same cut sheds %.0f %% more, never past the Spinneret's own mark's %.0f" % (
        100.0 * more - 100.0, 100.0 * D.PLT_MARK), only="F-B")
    check(abs(lost["d2e"] - lost["d1e"] - 0.6 * D.HB_MARK) < 0.03, "thin blood: she is the more tired for it (%.2f to %.2f), no further than the "
          "Orrery's own mark" % (lost["d2e"], lost["d1e"]), only="F-B")


# ====================================================================== D6: the daily draw budget, and a hive nobody watched
class RowKind(D.Kind):
    """A test's machine: it does to her exactly what its row's `med` says, as hard as the hive lets it, until one of its row's
    stops holds - in the world and out of it.  What a right kind does; its own arithmetic is its package's."""
    holds = capacity = needs_power = True
    fed = False

    def run_(self, hive, dev, med, body, secs, now):
        from sentient.hollow import economy as ECO
        rows, stops = KS.field(self.kind, "med", 2) or {}, KS.field(self.kind, "stops", 2) or ()
        r = ECO.rate(hive, dev) if dev.get("on", True) and not dev.get("broken") else 0.0
        while secs > 1e-9 and r > 0.0:
            h, secs = min(20.0, secs) / GH, secs - 20.0
            if any(KS.compile_rule(s)(KS.context(med=med, body=body, now=now)) for s in stops):
                return
            for p, m in rows.items():
                if p.startswith("body."):
                    if body is not None and getattr(body, p[5:]) < m["cap"]:
                        setattr(body, p[5:], min(m["cap"], getattr(body, p[5:]) + m["in"] * r * h))
                else:
                    med[p] = round(D._f(med.get(p)) + m["in"] * r * h, 9)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        DCR.med_of(n)
        if DCR.fresher(H, n, n.d["med"]):
            DCR.settle(H, n, now, now - D._f(ah.get("last"), now))
        self.run_(hive, dev, n.d["med"], n.body, dtc, now)
        DCR.mirror(n, n.d["med"], now)
        return []

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        DCR.settle(H, n, now, dtc)

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        self.run_(hive, dev, DCR.sm_med(sm), None, dtc, now)


def _session(h):
    return {"kind": "session", "cap_h": h}


# The factory's draws (economy_minds.md 2.4, 8.1; the plan's D1-D4 rows) as rows of a test until their packages are live
DRAWS = {
    "orrery": dict(slots=1, deck=(1,), med={"hb": {"in": 0.04, "cap": 0.3}}, session=_session(5.0),
                   stops=[[["med.hb", ">=", 0.25]], [["body.blood_loss", ">=", 0.12]], [["body.consciousness", "<", 0.6]]],
                   exit=[([["med.hb", ">=", 0.25]], ("cradle",), "drained")], entry=[["med.hb", "<", 0.06], ["med.plasma", "<", 0.25]]),
    "spinneret": dict(slots=1, deck=(2,), med={"plt": {"in": 0.08, "cap": 0.4}}, session=_session(4.5),
                      stops=[[["med.plt", ">=", 0.35]], [["body.blood_loss", ">=", 0.1]]],
                      exit=[([["med.plt", ">=", 0.35]], ("cradle",), "drained")], entry=[["med.plt", "<", 0.08]]),
    "thorn": dict(slots=1, deck=(2,), med={"plasma": {"in": 0.04, "cap": 0.5}}, session=_session(3.0),
                  stops=[[["med.plasma", ">=", 0.45]]], exit=[([["med.plasma", ">=", 0.5]], ("cradle",), "drained")],
                  entry=[["med.plasma", "<", 0.3]]),
    "bellows": dict(slots=2, deck=(2,), med={"plasma": {"in": 0.024, "cap": 0.45}, "body.thirst": {"in": 0.04, "cap": 0.45}},
                    session=_session(6.0), stops=[[["med.plasma", ">=", 0.45]], [["body.thirst", ">=", 0.7]]],
                    exit=[([["med.plasma", ">=", 0.5]], ("cradle",), "drained")], entry=[["med.plasma", "<", 0.25]]),
    "bloom": dict(slots=1, deck=(1,), med={"plasma": {"in": 0.025, "cap": 0.4}, "hb": {"in": 0.005, "cap": 0.2}}, session=_session(4.0),
                  stops=[[["med.plasma", ">=", 0.4]]], exit=[([["med.plasma", ">=", 0.4]], ("cradle",), "drained")],
                  entry=[["med.plasma", "<", 0.2], ["med.hb", "<", 0.1]]),
}


def with_draws():
    """Them live, with the economy their rows of the registry already have (what they make, what for)."""
    eco = ("makes", "eats", "doctrine", "mult", "stores", "draw", "shed", "hall")
    rows = {k: dict({f: copy.deepcopy(KS.SPECS[k][f]) for f in eco}, **r) for k, r in DRAWS.items()}
    return Kinds(classes={k: type("Row_" + k, (RowKind,), {"slots": r["slots"], "pose": k}) for k, r in DRAWS.items()}, **rows)


def reloaded(H):
    """The stand-in's world as it comes back from its files: hives, index and records through JSON, no runtime note kept."""
    H2 = HS.stand_h()
    H2.hives = json.loads(json.dumps(H.hives))
    H2.s.npcs.index = json.loads(json.dumps(H.s.npcs.index))
    H2.s.npcs.records = json.loads(json.dumps(H.s.npcs.records))
    H2.s.clock.t, H2.s.clock.scale, H2.s.tick_n = H.s.clock.t, H.s.clock.scale, H.s.tick_n
    for hive in H2.hives.values():
        H2.devices.index_hive(hive)
    return H2, next(iter(H2.hives.values()))


def draw_day(days, seed, rule=True):
    """A factory hive with every draw kind it will have, its own mind at work out of anybody's sight for so many game days:
    ([(hours from her last draw to her coming into the next machine that draws, her id, the machine)], draws, by kind)."""
    from sentient.hollow import beat2
    rng = random.Random(seed)
    random.seed(rng.random())
    H = HS.stand_h()
    hive = HS.v2_hive(H, dict(HS.load_plan(), doctrine="harvest", seed=rng.randrange(1 << 30)))
    hive["seed"] = rng.randrange(1 << 30)
    ids = HS.fill(H, hive, rng.randrange(14, 25), seed=seed)
    idx = H.s.npcs.index
    def place_(i):
        """(the machine, since when) she is in, or None."""
        rec = H.s.npcs.records[i]
        ah = (json.loads(rec) if isinstance(rec, str) else rec).get("ahold")
        return (ah["dev"], ah["t"]) if isinstance(ah, dict) else None
    for i in ids:                                       # (as they come: some drawn before, some not long ago)
        idx[i]["med"].update(plasma=round(rng.uniform(0.0, 0.3), 3), plt=round(rng.choice((0.0, rng.uniform(0.0, 0.3))), 3),
                             hb=round(rng.choice((0.0, rng.uniform(0.0, 0.12))), 3))
        if rng.random() < 0.5 and not KS.draws((place_(i) or (":x",))[0].split(":")[1]):
            idx[i]["med"]["draw_t"] = round(H.now() - rng.uniform(0.0, 30.0) * GH, 1)
    beat = rng.choice((20.0, 50.0, 120.0))
    last, gaps, n_draws, kinds = {}, [], 0, collections.Counter()
    t_end = H.now() + days * DAY
    while H.now() < t_end - 1e-6:
        was = {i: (idx[i]["med"].get("draw_t"), place_(i)) for i in ids}
        H.s.clock.t += beat
        H.s.tick_n += 1
        rich(hive, hard=False)
        for res in hive["eco"]["stock"]:                # (its power and its lines full, its stores never: it wants them all)
            hive["eco"]["stock"][res] = 1.0
        beat2.run(H, hive, beat, H.now())
        H.devices.step(0.05)
        for i in ids:
            t = idx[i]["med"].get("draw_t")
            if t is None or t == was[i][0]:
                continue
            here = [p for p in (was[i][1], place_(i)) if p is not None and KS.draws(p[0].split(":")[1])]
            stay_ = here[-1] if here else ("?", 0.0)        # (a stay in a machine, however often it halts in it, is one draw)
            if i not in last or last[i][0] not in here:
                n_draws += 1
                kinds[stay_[0].split(":")[1] if here else "?"] += 1
                if i in last or was[i][0] is not None:
                    gaps.append(((stay_[1] - (last[i][1] if i in last else was[i][0])) / GH, i, stay_[0], beat))
            last[i] = (stay_, t)
    return gaps, n_draws, kinds


def sec_budget():
    from sentient.hollow import alloc as A
    head("D6: one draw a game day, whichever machine draws - and a hive nobody watched for days")
    rng = random.Random("%d budget" % OPT.seed)
    check(KS.DRAW_RULE == A.DRAW_RULE and KS.DRAW_GAP_H == 24.0, "the framework's rule is the allocator's: %s" % KS.DRAW_RULE, only="D6")
    with with_draws():
        want = tuple(k for k in KS.BLOCK_ORDER if k in ("frame",) + tuple(DRAWS))
        check(KS.draw_kinds() == want, "every kind that draws her blood or plasma is in it (%s)" % " ".join(KS.draw_kinds()), only="D6")
        # drawn once: her clock on it, whatever drew, in the world and out of it
        for kind in want:
            H, hive = scene()
            devs = {k: at(H, hive, k, 6 * i, 0, 2) for i, k in enumerate(want)}
            n = newcomer(H, "w1", rng, at=[0.5, 38.0, 0.5])
            hold(H, hive, devs[kind], n)
            for _ in range(65):
                one_tick(H, [n])
            t1 = n.d["med"].get("draw_t")
            m = newcomer(H, "w2", rng, at=[0.5, 38.0, 0.5])
            gone(H, m)
            free = next(d for d in (devs[kind], at(H, hive, kind, 0, 9, 2)) if H.devices.free_slot(d) is not None)
            H.devices.put_record(m.id, free["id"], None, by="a1", how="keeper")
            H.s.clock.t += 120.0
            H.devices.work(hive, 120.0, H.now())
            t2 = H.s.npcs.index[m.id]["med"].get("draw_t")
            check(t1 is not None and H.now() - 120.0 - t1 < 45.0 and t2 == round(H.now(), 1),
                  "the %s stamps her last draw, in the world and out of it (%s, %s)" % (kind, t1, t2), only="D6")
            H.devices.release(n, "freed")
            H.devices.release_record(m.id, "freed")
            for v in ("plasma", "hb", "plt"):               # (no gate of a kind's own in the way: the budget alone)
                n.d["med"][v] = 0.0
                H.s.npcs.index[m.id]["med"][v] = 0.0
            no, no_rec = [], []
            for k2 in want:
                d2 = at(H, hive, k2, 0, 30 + 3 * want.index(k2), 2)
                why = H.devices.put(n, d2["id"], None, by="a1", how="keeper")
                if why != "drawn today":
                    no.append((k2, why))
                    if why is None:
                        H.devices.release(n, "freed")
                why = H.devices.put_record(m.id, d2["id"], None, by="a1", how="keeper")
                if why != "drawn today":
                    no_rec.append((k2, why))
                    if why is None:
                        H.devices.release_record(m.id, "freed")
            check(not no and not no_rec, "drawn by the %s: no draw kind takes her again that day%s" % (kind, " but %s %s" % (no, no_rec) if no or no_rec else ""),
                  only="D6")
            check(H.devices.put(n, at(H, hive, "loom", 0, 60, 2)["id"], None, by="a1", how="keeper") is None, "... the bench does", only="D6")
            H.devices.release(n, "freed")
            H.s.clock.t = t1 + DAY + 1.0
            check(H.devices.put(n, devs[kind]["id"], None, by="a1", how="keeper") is None, "... and a day later so does the %s" % kind, only="D6")
        # the hive's own mind over days
        gaps, n_draws, kinds = draw_day(6.0 if not OPT.full else 14.0, rng.randrange(1000))
        low = min(gaps) if gaps else (99.0, "", "", 0.0)
        check(n_draws >= 12 and len(kinds) >= 3, "six game days of a harvest hive's own mind: %d draws, by %s" % (
            n_draws, ", ".join("%s %d" % e for e in kinds.most_common())), only="D6")
        check(low[0] >= KS.DRAW_GAP_H - 0.05, "never two of a woman's within a game day (the closest %.1f hours apart: %s at %s; a beat of %g s)" % low,
              only="D6")

    # a hive nobody watched: left with every body in it, days by great steps, loaded from its files, entered again
    for gen in (2, 1):
        H, hive = scene(gen, 40.0)
        kinds = [k for k in FIRST if KS.SPECS[k]["live"] and KS.SPECS[k]["holds"] and gen in KS.SPECS[k]["gen"] and not D.KINDS[k].passage]
        rng.shuffle(kinds)
        women = []
        for i, (prof, pr) in enumerate(list(PROFILES.items()) * 2):
            kind = kinds[i % len(kinds)]
            dev = HS.device(H, hive, kind, deck=1 + i % 3, i=700 + i, a=[4 * i, 40, 0])
            n = newcomer(H, "u%d" % i, rng, at=[4 * i + 0.5, 40.0, -0.5])
            hold(H, hive, dev, n)
            give(n, pr)
            n.prof = "%s/%s" % (kind, prof)
            women.append(n)
        rich(hive)
        for _ in range(30):
            one_tick(H, women, LOOSE)
        went = {n.id: (n.prof, D.vital_needs(n.body)) for n in women}
        for n in women:
            H.s.npcs.sync_record(n)
            gone(H, n)
        H2, h2 = reloaded(H)
        steps = [rng.choice((0.1, 0.5, 1.0, 1.0, 2.5)) for _ in range(4)] + [1.0]
        from sentient.hollow import beat2
        for d in steps:
            H2.s.clock.t += d * DAY
            H2.s.tick_n += 40
            if gen == 2:
                rich(h2)
            H2.devices.work(h2, d * DAY, H2.now())
            beat2.drift_and_escapes(H2, h2, d * DAY, H2.now())
            H2.devices.step(0.05)
        H3, h3 = reloaded(H2)
        women = []
        for nid, (prof, _) in went.items():
            n = back(H3, nid)
            n.prof = prof
            women.append(n)
        if gen == 2:
            rich(h3)
        bad = Found()
        for i in range(60):
            one_tick(H3, women, LOOSE)
            for n in women:
                need = D.vital_needs(n.body)
                ah = n.d.get("ahold")
                lv, vital = D.vital_level(n.body)
                if not n.body.alive:
                    bad.add((n.prof, "dead"), "%s: she died (%s)" % (n.prof, n.body.cause_of_death))
                    n.body.alive = True
                if i == 0:
                    worse = [v for v in need if need[v] > max(went[n.id][1][v], D.FLOOR[v][0]) + 0.01]
                    if worse:
                        bad.add((n.prof, "worse"), "%s: %s %.3g on her return, %.3g when the hive was left" % (n.prof, worse[0], need[worse[0]], went[n.id][1][worse[0]]))
                    for f, r in (KS.field(ah["kind"], "med", 2) or {}).items() if ah and gen == 2 else ():
                        if "." not in f and r["in"] > 0 and r.get("cap") is not None and D._f(n.d["med"].get(f)) > r["cap"] + 1e-6:
                            bad.add((n.prof, "cap"), "%s: %s %.3g past %g" % (n.prof, f, n.d["med"][f], r["cap"]))
                if ah and lv >= 2 and not D.KINDS[ah["kind"]].recovery and n.ahold_rt.get("first") and i:
                    bad.add((n.prof, "hard"), "%s: %s %.3g past its hard mark, held in the %s" % (n.prof, vital, need[vital], ah["kind"]))
        for t in bad.lines():
            check(False, "D6 " + t, only="D6")
        held = sum(1 for n in women if n.d.get("ahold"))
        check(not bad.n, "a hive%s of 26 left for %.1f game days, loaded from its files and entered again: %d held, %d out of it, nobody worse, nothing "
              "past a mark" % ("" if gen == 2 else " of the first generation", sum(steps), held, len(women) - held), only="D6")


# ====================================================================== INJ: what labour breaks, and how it mends
class Resin(D.Kind):
    """A stand-in Mending Arbour, by the key both sides keep (med.inj): a break knits 0.133 a game hour in its resin."""
    holds = recovery = True
    capacity = needs_power = False

    @staticmethod
    def mend(med, secs):
        if med.get("inj"):
            med["inj"] = {p: min(DCR.KNIT_OK, k + 0.133 * secs / GH) for p, k in med["inj"].items()}

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        self.mend(n.d["med"], dtc)
        return []

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        self.mend(DCR.sm_med(sm), dtc)


def with_arbour():
    return Kinds(classes={"arbour": type("Row_arbour", (Resin,), {"slots": 2, "pose": "arbour"})}, arbour=RECOVERY["arbour"])


def shifts(H, hive, devs, women, n_shifts, gen=2):
    """So many shifts of eight game hours for each of these women, out of the world - her strain 0.1 as one starts - at the
    benches in turn: (labour hours, breaks, the parts broken by kind)."""
    hours, parts = 0, collections.Counter()
    for s in range(n_shifts):
        for i, nid in enumerate(women):
            dev = devs[(i + s) % len(devs)]
            sm = H.s.npcs.index[nid]
            sm["med"]["strain"] = 0.1
            now = H.s.clock.t
            sm["taken"] = {"hive": hive["id"], "stage": "held", "dev": dev["id"], "slot": 0, "end_t": now + 8 * GH}
            for h in range(8):
                D.KINDS[dev["kind"]].bg(H, hive, dev, 0, nid, sm, GH, now + (h + 1) * GH)
                hours += 1
                if sm["med"].get("inj"):
                    parts[(dev["kind"], next(iter(sm["med"].pop("inj")))[2:])] += 1
                    break
        H.s.clock.t += 8 * GH
    return hours, sum(parts.values()), parts


def sec_injury():
    from sentient.hollow import beat2
    head("INJ: what labour breaks - a bone in some 600 hours of it, in a hive that can mend it - asked for, mended, gone")
    rng = random.Random("%d injury" % OPT.seed)
    with with_arbour():
        for what, gen, arb, want in (("a factory hive with its Arbour", 2, {}, True), ("one without", 2, None, False),
                                     ("one whose Arbour is broken", 2, {"broken": True}, False), ("a first hive", 1, None, False)):
            H, hive = scene(gen)
            devs = [at(H, hive, k, 10 + 3 * i, 0, 1) for i, k in enumerate(("loom", "dynamo") * 3)]
            if arb is not None:
                at(H, hive, "arbour", 6, 0, 1).update(arb)
            women = []
            for i in range(60):
                n = newcomer(H, "l%d" % i, rng)
                gone(H, n)
                women.append(n.id)
            hours, broke, parts = shifts(H, hive, devs, women, 20 if want else 8)
            if want:
                check(450 <= hours / max(1, broke) <= 750, "%s: %d breaks in %d hours of labour, one in %d" % (
                    what, broke, hours, hours / max(1, broke)), only="INJ")
                check(set(parts) == {("loom", "forearm"), ("dynamo", "shin")}, "the forearm at the loom, the shin on the wheel: %s" % (
                    dict(parts)), only="INJ")
            else:
                check(broke == 0 and not any("wear" in H.s.npcs.index[w]["med"] for w in women),
                      "%s: none in %d hours" % (what, hours), only="INJ")

        # near and far one wear; a spent, thin-boned, wasted woman's bones go sooner
        got = {}
        for key, world, med in (("near", True, {}), ("far", False, {}), ("worn", False, {"strain": 0.5, "bone": 0.7, "tone": 0.3})):
            H, hive = scene()
            at(H, hive, "arbour", 6, 0, 1)
            dev = at(H, hive, "loom", 0, 0, 1)
            n = newcomer(H, "w1", random.Random(3), at=[0.5, 49.0, 0.5])
            n.d["med"].update(dict({"strain": 0.1, "wear": 0.2}, **med))
            H.s.npcs.index[n.id]["med"] = dict(n.d["med"])
            if world:
                hold(H, hive, dev, n)
                for _ in range(101):
                    one_tick(H, [n])
                got[key] = n.d["med"]["wear"] - 0.2
            else:
                gone(H, n)
                H.devices.put_record(n.id, dev["id"], None, by="a1", how="keeper")
                for _ in range(4):
                    H.s.clock.t += GH
                    H.devices.work(hive, GH, H.now())
                got[key] = H.s.npcs.index[n.id]["med"]["wear"] - 0.2
        check(abs(got["near"] / got["far"] - 1.0) < 0.05 and got["worn"] > 2.5 * got["far"],
              "four hours at the loom wear as much near as far (%.5f, %.5f), a worn-out woman's bones more (%.5f)" % (
                  got["near"], got["far"], got["worn"]), only="INJ")

        # in the world: it cracks, she is done there, the Arbour is asked for, no labour takes her, and it mends
        H, hive = scene()
        arb, dev, dev2 = at(H, hive, "arbour", 8, 0, 1), at(H, hive, "loom", 0, 0, 1), at(H, hive, "dynamo", 4, 0, 1)
        n = newcomer(H, "w2", rng, at=[0.5, 49.0, 0.5])
        hold(H, hive, dev, n)
        one_tick(H, [n])
        n.d["med"].update(wear=0.999999, strain=0.1)
        t0 = H.s.clock.t
        while not n.d["med"].get("inj") and H.s.clock.t < t0 + 200.0:
            one_tick(H, [n])
        part = next(iter(n.d["med"]["inj"]))
        p = n.body.parts[part]
        check(p["frac"] and p["bleed"] == 0 and p["hp"] == p["max"] and 0.3 < p["pain"] <= 0.55 and part.endswith("forearm"),
              "it cracks at the loom: her %s, closed, nothing bleeds, pain %.2f" % (part, p["pain"]), only="INJ")
        o = orders_of(hive, n.id)
        check(n.d["ahold"]["end_t"] <= H.now() and o and o[0]["to"] == arb["id"] and o[0]["prio"] == 3 and o[0]["why"] == "failing:injury",
              "her work there is over, and a Keeper sent to bring her to the Arbour (%s)" % (o and o[0]["why"]), only="INJ")
        check(any("cracked" in m["text"] for m in n.mind.mem.items), "she remembers it", only="INJ")
        check(H.devices.put(n, dev2["id"], None, by="a1", how="keeper") == "hurt" and not KS.rested(n.d["med"], ("loom",), gen=2, body=n.body),
              "no wheel takes her, and nobody takes her for rested (strain %.2f)" % n.d["med"]["strain"], only="INJ")
        hold(H, hive, arb, n)
        k0 = n.d["med"]["inj"][part]
        for hours, want in ((3.2, "knits"), (4.0, "whole")):
            for i in range(int(hours * GH / 2.0)):
                one_tick(H, [n])
                if i % 20 == 19:
                    beat2.drift_and_escapes(H, hive, 40.0, H.now())
            if want == "knits":
                k = n.d["med"]["inj"][part]
                check(abs(k - k0 - 0.133 * 3.2) < 0.01 and p["frac"], "three hours in its resin: knit %.3f - the framework's own knitting stands still there" % k, only="INJ")
        check("inj" not in n.d["med"] and not p["frac"] and p["hp"] == p["max"], "seven: it holds, and nothing is left on her record", only="INJ")
        n.d["med"]["strain"] = 0.1
        n.body.energy = 0.9
        check(H.devices.put(n, dev2["id"], None, by="a1", how="keeper") is None, "and the wheel takes her again", only="INJ")

        # where nobody sees it: the same, by the hive's own mind and hands
        H, hive = scene()
        arb, dev = at(H, hive, "arbour", 8, 0, 1), at(H, hive, "dynamo", 0, 0, 1)
        n = newcomer(H, "w3", rng, at=[0.5, 49.0, 0.5])
        n.d["med"].update(wear=0.9999, strain=0.1)
        gone(H, n)
        H.devices.put_record(n.id, dev["id"], None, by="a1", how="keeper")
        sm, seen = H.s.npcs.index[n.id], []
        for _ in range(48):
            H.s.clock.t += 0.25 * GH
            H.s.tick_n += 20
            rich(hive)
            beat2.run(H, hive, 0.25 * GH, H.now())
            H.devices.step(0.05)
            where = (sm["taken"].get("dev") or "-").split(":")[-2:][0]
            if not seen or seen[-1][0] != where:
                seen.append((where, H.s.clock.t, dict(sm["med"].get("inj") or {})))
        inj = sm["med"].get("inj") or {}
        check([w for w, _, _ in seen][:2] == ["dynamo", "arbour"] and list(inj.values()) == [DCR.KNIT_OK] and next(iter(inj)).endswith("shin"),
              "out of sight: her %s on the wheel, then the Arbour, and it holds (%s)" % (", ".join(inj), " then ".join(w for w, _, _ in seen)), only="INJ")
        n = back(H, n.id)
        one_tick(H, [n])
        one_tick(H, [n])
        check("inj" not in H.s.npcs.index[n.id]["med"] and not any(q["frac"] for q in n.body.parts.values()),
              "back in the world she is whole", only="INJ")

        # wherever else she lies
        for kind, per_h in ((None, 0.03), ("cradle", 0.045), ("berth", 0.0)):
            for world in (False, True):
                med = stay(kind, 10.0, 50.0, {"inj": {"l_shin": 0.1}, "strain": 0.5}, world=world)
                k = med["inj"]["l_shin"]
                check(abs(k - 0.1 - 10 * per_h) < 0.02, "ten hours %s, %s: knit %.3f from 0.1" % (
                    "in the %s" % kind if kind else "in a niche", "in the world" if world else "out of it", k), only="INJ")
        one = {"inj": {"l_shin": 0.2, "r_forearm": 0.5}, "strain": 0.5}
        many = copy.deepcopy(one)
        DCR.drift(one, 60.0)
        for _ in range(1200):
            DCR.drift(many, 0.05)
        check(abs(one["strain"] - many["strain"]) < 2e-3 and all(abs(one["inj"][q] - many["inj"][q]) < 1e-6 for q in one["inj"]),
              "one step of sixty hours lands where 1200 do (strain %.4f, %.4f)" % (one["strain"], many["strain"]), only="INJ")
        check(DCR.HURT - 1e-6 <= (lambda m: (DCR.drift(m, 19.0), m["strain"])[1])({"inj": {"l_shin": 0.2}, "strain": 0.5}) and
              one["strain"] < 0.05, "while it is open her strain stays at %.1f, then falls" % DCR.HURT, only="INJ")

        # free, and what was broken before
        H, hive = scene(scale=200.0)
        n = newcomer(H, "w4", rng)
        n.d["med"]["inj"] = {"l_shin": 0.5}
        n.body.parts["l_shin"].update(frac=True, pain=0.5)
        watch(H, [n], 24.0, None)
        check("inj" not in n.d["med"] and not n.body.parts["l_shin"]["frac"] and n.body.parts["l_shin"]["pain"] < 0.05,
              "free, a day on: it holds, and does not ache", only="INJ")
        H, hive = scene()
        dev, berth = at(H, hive, "loom", 0, 0, 1), at(H, hive, "cradle", 5, 0, 1)
        n = newcomer(H, "w5", rng, at=[0.5, 49.0, 0.5])
        n.body.parts["r_upper_arm"].update(frac=True, pain=0.6)
        why = H.devices.put(n, dev["id"], None, by="a1", how="keeper")
        hold(H, hive, berth, n)
        watch(H, [n], 1.6, None)
        check(why == "hurt" and list(n.d["med"].get("inj") or {}) == ["r_upper_arm"], "an arm broken before she was taken: no loom (%s), and the cradle knits it" % why,
              only="INJ")
        n.body.parts["r_upper_arm"]["frac"] = False
        watch(H, [n], 1.6, None)
        check("inj" not in n.d["med"], "a splint sets it: struck off her record", only="INJ")
        for kind in ("arbour", "loom"):
            H, hive = scene()
            dev = at(H, hive, kind, 0, 0, 1)
            n = newcomer(H, "w6", rng, at=[0.5, 49.0, 0.5])
            gone(H, n)
            H.devices.put_record(n.id, dev["id"], None, by="a1", how="keeper")
            H.s.npcs.index[n.id]["med"]["inj"] = {"l_shin": 0.3}
            n = back(H, n.id)
            one_tick(H, [n])
            one_tick(H, [n])
            check(n.body.parts["l_shin"]["frac"] and n.d["med"].get("inj"), "a break nobody saw is there as she comes back into the world (in the %s)" % kind,
                  only="INJ")
        for kind in (None, "cradle"):               # (a wound the Arbour bound where nobody saw it, and she was moved on)
            H, hive = scene()
            n = newcomer(H, "w7", rng, at=[0.5, 49.0, 0.5])
            dev = at(H, hive, kind, 0, 0, 1) if kind else None
            n.body.parts["l_thigh"]["bleed"] = 0.5
            if dev is None:
                H.mark_taken(n.d, hive, "a1", how="raid", stage="loose")
                H.s.npcs.index[n.id]["taken"] = dict(n.d["taken"])
            gone(H, n)
            if dev:
                H.devices.put_record(n.id, dev["id"], None, by="a1", how="keeper")
            H.s.npcs.index[n.id].setdefault("med", {})["bound"] = ["l_thigh"]
            watch(H, [], 0.5, None)
            n = back(H, n.id)
            watch(H, [n], 0.5, None)
            p = n.body.parts["l_thigh"]
            check(p["dressed"] and p["bleed"] <= 0.101 and "bound" not in n.d["med"] and "bound" not in H.s.npcs.index[n.id]["med"],
                  "a wound bound out of sight is dressed as she comes back into the world (%s: bleed %.3f)" % (kind or "in no device", p["bleed"]), only="INJ")


# ====================================================================== the self-test: every rule taken away, one at a time
def red(fn, *a):
    """The failures of a section run in silence (one that breaks off halfway: those up to there)."""
    was, quiet, oks = FAILS[:], OPT.quiet, OKS[0]
    FAILS[:], OPT.quiet = [], True
    out, sys.stdout = sys.stdout, open(os.devnull, "w")
    try:
        fn(*a)
    except Exception as e:
        FAILS.append("broke off: %s: %s" % (type(e).__name__, e))
    finally:
        sys.stdout.close()
        sys.stdout = out
        got = FAILS[:]
        FAILS[:], OPT.quiet, OKS[0] = was, quiet, oks
    return got


class Without:
    """Something of the framework replaced for the length of a run: (object or dict, name, what stands there instead)."""

    def __init__(self, *swaps):
        self.swaps = swaps

    def __enter__(self):
        self.was = []
        for o, name, v in self.swaps:
            if isinstance(o, dict):
                self.was.append((o, name, o[name]))
                o[name] = v
            else:
                self.was.append((o, name, o.__dict__[name] if name in o.__dict__ else getattr(o, name)))
                setattr(o, name, v)
        return self

    def __exit__(self, *a):
        for o, name, v in reversed(self.was):
            if isinstance(o, dict):
                o[name] = v
            else:
                setattr(o, name, v)
        return False


def _fz(kind, gen=2, scale=200.0, days=1.0, profs=None):
    """A short F-Z of one kind, as a section."""
    found = Found()
    pr = collections.OrderedDict((k, v) for k, v in PROFILES.items() if not profs or k in profs)
    fuzz_in(kind, gen, scale, pr, days, found)
    for t in found.lines():
        check(False, t, kind, "F-Z")


def _places_anywhere(self, hive, vital=None, nid=None, frm=None, near=None, body=None, _real=D.Devices.recovery_places):
    return _real(self, hive, vital, nid, frm, None, body)


def _nearest(self, hive, vital=None, nid=None, frm=None, near=None, body=None, _real=D.Devices.recovery_places):
    at_ = frm.get("a") if isinstance(frm, dict) else frm
    return sorted(_real(self, hive, vital, nid, frm, near, body), key=lambda d: math.dist(d["a"], at_) if at_ is not None else 0.0)


def _nothing(*a, **kw):
    return None


def mutants():
    """(the rule taken away, how, the section that must turn red, a word of the check that says so)."""
    V = D.Devices
    return (
        ("the floor on a let-out woman's body", [(V, "_tend_body", _nothing)], sec_let_out, "hard mark"),
        ("the watch from tick to tick", [(V, "_tend_step", _nothing)], sec_let_out, "twelve"),
        ("what the index kept while nobody saw her", [(V, "_back", _nothing)], sec_back, "back in the world"),
        ("24 m, and her own deck", [(V, "recovery_places", _places_anywhere)], sec_recovery, "at once"),
        ("the kind before the way there", [(V, "recovery_places", _nearest)], sec_recovery, "her own deck first"),
        ("the order for a Keeper", [(V, "_fetch", _nothing)], sec_recovery, "order"),
        ("a bleeding woman to the arbour first", [(KS, "RECOVERY_RANK", {})], sec_recovery, "bleed"),
        ("a hive's own generator only", [(KS, "recovery_for", lambda need=None, gen=1, bleeding=False, _r=KS.recovery_for: _r(need, 2, bleeding))],
         sec_recovery, "first hive"),
        ("a step from death", [(D, "lethal_step", _nothing)], sec_recovery, "a step from death"),
        ("the vital floor itself", [(V, "_floor", lambda *a, **kw: False)], lambda: _fz("frame", profs=("normal", "anaemic")), "past"),
        ("the guard round a kind's code", [(D, "hold_marks", lambda *a, **kw: [])], sec_brute, "she died"),
        ("the row's caps", [(D, "_row_caps", _nothing)], sec_brute, "never past"),
        ("the stamp of a draw", [(D, "_drew", _nothing)], sec_budget, "stamps"),
        ("one draw a game day", [(KS, "drawn_today", lambda *a, **kw: False)], sec_budget, "no draw kind takes her again"),
        ("the hush's fading", [(DCR.OUT, "hush", -0.15), (DCR.FREE, "hush", -0.15)], sec_fields, "hush"),
        ("the calls' fading", [(DCR.OUT, "calls", 0.0), (DCR.FREE, "calls", 0.0)], sec_fields, "call"),
        ("thin blood's drift", [(DCR.OUT, "hb", 0.0), (DCR.FREE, "hb", 0.0)], sec_fields, "hb"),
        ("the place's own rate for her muscle", [(KS, "tone_day", lambda kind, gen=1: -0.02)], sec_fields, "tone"),
        ("what is left of it once she is free", [(DCR, "fade", lambda med, now, back=None: True)], sec_fields, "free"),
        ("what the deficits do to her body", [(D, "_deficits", _nothing)], sec_fields, "platelets"),
        ("no labour on a broken bone", [(D, "broken", lambda med, n=None: {})], sec_injury, "no loom"),
        ("only what the hive can mend", [(V, "mends", lambda self, hive, now: True)], sec_injury, "one without"),
        ("the call for a place that mends her", [(V, "_ask_done", _nothing)], sec_injury, "a Keeper sent"),
        ("a bone's knitting", [(DCR._OWN, "inj", _nothing)], sec_injury, "in a niche"),
        ("her body and her record one", [(D, "bones", lambda n, med: False)], sec_injury, "comes back into the world"),
        ("the titre left to the Thorn while it keeps the dose", [(DCR, "_dose", lambda med, _r=DCR._dose: (lambda d: d and d[:5] + (None,))(_r(med)))],
         sec_fields, "titre"),
    )


BAD_ROWS = (                                            # (what is wrong with the row, the row, the ladder's word for it)
    ("a stop past its exit", dict(med={"plasma": {"in": 0.05, "cap": 0.6}}, stops=[[["med.plasma", ">=", 0.5]]],
                                  exit=[([["med.plasma", ">=", 0.4]], ("cradle",), "drained")]), "comes after its exit"),
    ("a stop at the floor's own mark", dict(med={"plasma": {"in": 0.05, "cap": 0.6}}, stops=[[["body.blood_loss", ">=", 0.36]]],
                                            exit=[([["med.plasma", ">=", 0.5]], ("cradle",), "drained")]), "not under the floor's soft mark"),
    ("an exit past it", dict(med={"plasma": {"in": 0.05, "cap": 0.6}}, exit=[([["body.spo2", "<", 84.0]], ("cradle",), "air")]),
     "not under the floor's soft mark"),
    ("a deficit with no cap", dict(med={"plasma": {"in": 0.05}}, exit=[([["med.plasma", ">=", 0.5]], ("cradle",), "drained")]), "no cap"),
    ("thirst to the end", dict(med={"body.thirst": {"in": 0.05, "cap": 1.0}}, session={"kind": "session", "cap_h": 30.0}), "starts to fail"),
    ("a woman kept awake", dict(med={}, body={"conscious_floor": 0.3}), "keeps a woman awake"),
    ("a hall too cold for a body", dict(med={}, body={"temp_band": (33.0, 37.0)}), "reaches past the floor's clear marks"),
    ("no way out", dict(med={"strain": {"in": 0.05, "cap": 0.8}}), "neither a session nor an exit"),
    ("an exit nobody reaches", dict(med={"strain": {"in": 0.05, "cap": 0.4}}, exit=[([["med.strain", ">", 0.6]], ("cradle",), "spent")]),
     "she never leaves"),
    ("a woman taken in past its exit", dict(med={"strain": {"in": 0.05, "cap": 0.8}}, entry=[["med.strain", "<", 0.7]],
                                            exit=[([["med.strain", ">", 0.6]], ("cradle",), "spent")]), "who would leave it"),
)


class Sly(RowKind):
    """A kind that does more than its row says: `does` (her n.d in the world, the index out of it; her body or None)."""
    does = staticmethod(_nothing)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        RowKind.tick(self, H, hive, dev, slot, n, ah, dtc, now)
        self.does(n.d["med"], n.body, dtc / GH)
        return []


def _raise(f, per_h):
    def does(med, body, h):
        med[f] = min(1.0, D._f(med.get(f)) + per_h * h)
    return does


def _bleed(med, body, h):
    body.blood = max(body.blood - 0.05 * h * body.blood_max, body.blood_max * (1.0 - D.FLOOR["blood"][1] - 0.005))


def _pinch(med, body, h):
    body.parts["chest"]["pain"] = 0.3


BAD_KINDS = (                                           # (what the kind does behind its row's back, the fuzz's word for it)
    ("it draws her without a word in its row", _raise("plasma", 0.02), "its row does not"),
    ("it leaves strain nobody wrote down", _raise("strain", 0.05), "its row does not"),
    ("it bleeds her to the floor's soft mark", _bleed, "the floor eased her"),
    ("it touches her chest", _pinch, "put back"),
)


def self_test():
    head("the self-test: each rule taken away, and its own check must turn red")
    for what, swaps, section, word in mutants():
        with Without(*swaps):
            got = red(section)
        said = [t for t in got if "broke off" not in t and word.lower() in t.lower()]
        check(said, "without %s: %d red%s" % (what, len(got), " - " + (said or got or ["nothing"])[0][:150]), only="SELF")
    for what, row, word in BAD_ROWS:
        try:
            with Kinds(awry=dict(dict(slots=1, deck=(1,)), **row)):
                got = ladder("awry")
        except ValueError as e:                         # (one the registry itself refuses never gets as far)
            got = [word + " - " + str(e)]
        check(any(word in t for t in got), "F-L on a row with %s: %s" % (what, (got or ["nothing said"])[0][:170]), only="SELF")
    for what, does, word in BAD_KINDS:
        cls = type("Sly_awry", (Sly,), {"slots": 13, "pose": "awry", "does": staticmethod(does)})
        with Kinds(classes={"awry": cls}, awry=dict(slots=13, deck=(1,), session={"kind": "session", "cap_h": 40.0},
                                                    med={"hoarse": {"in": 0.0, "cap": 0.8}})):
            got = red(lambda: _fz("awry", profs=("normal",), days=1.0))
        said = [t for t in got if "broke off" not in t and word in t]
        check(said, "F-Z on a kind of which its row says nothing - %s: %s" % (what, (said or got or ["nothing said"])[0][:170]), only="SELF")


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
    ("F-R", lambda kinds, gate: sec_recovery()),
    ("D1", lambda kinds, gate: (sec_let_out(), sec_back())),
    ("D1D", lambda kinds, gate: sec_shed(full=OPT.full)),
    ("F-B", lambda kinds, gate: sec_fields()),
    ("D6", lambda kinds, gate: sec_budget()),
    ("INJ", lambda kinds, gate: sec_injury()),
    ("BRUTE", lambda kinds, gate: sec_brute()),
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
    ap.add_argument("--self-test", action="store_true")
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
        if name in (only or (() if a.self_test else GATE if gate else SECTIONS)):
            guarded(fn, kinds, gate, only=name)
    if a.self_test or a.full and not (gate or only):
        guarded(self_test, only="SELF")
    cpu = time.process_time() - t0
    if not (gate or a.full or only or a.self_test):
        check(cpu < CPU_MAX, "the suite takes %.0f s of CPU, under %.0f" % (cpu, CPU_MAX))
    if FAILS:
        print("\n%d FAILED (seed %d), %d ok, %.0f s of CPU, %.0f s by the clock" % (len(FAILS), OPT.seed, OKS[0], cpu, time.time() - w0))
        for f in FAILS:
            print("  FAIL " + f)
    else:
        print("\nall %d checks pass (seed %d), %.0f s of CPU, %.0f s by the clock" % (OKS[0], OPT.seed, cpu, time.time() - w0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    if os.environ.get("PYTHONHASHSEED") != "0":         # (which tick a held woman's is goes by her id's hash: a run again is the same run)
        os.environ["PYTHONHASHSEED"] = "0"
        os.execv(sys.executable, [sys.executable, "-B", os.path.abspath(__file__)] + sys.argv[1:])
    sys.exit(main())
