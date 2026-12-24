"""One device kind at a time (plan.md WP-31; economy_minds.md 11, U1-U9, U-E, U-W, U-C, U-M; G1 G4 G5): everything every live
kind must do, read from the registry (sentient/hollow/kspec/<key>.py) and proven on the real framework - and then what is the
kind's alone, its own tests/kinds/<key>.py.

    python3 -B tests/test_hollow_kind.py --kind lung             one kind, every check, a line for each (seconds)
    python3 -B tests/test_hollow_kind.py --kind lung --only U3,U8
    python3 -B tests/test_hollow_kind.py --kind lung,galley      several
    python3 -B tests/test_hollow_kind.py --live                  every live kind: a line a kind, and whatever failed
    python3 -B tests/test_hollow_kind.py --all                   every kind of the registry (a stub is said to be one)
    python3 -B tests/test_hollow_kind.py --kind lung --world     the real session: a small factory hive with the kind in it
                                      (--keep DIR: the world, before its hive, is kept there and used again: minutes less)
    python3 -B tests/test_hollow_kind.py --self-test             every check turned red by a broken copy of a kind
    python3 -B tests/test_hollow_kind.py --list                  the checks, and what each asks of a row
    python3 -B tests/test_hollow_kind.py --respec                tests/kinds/specs.json written again from hive_gen2
        -v       every line of every kind (--live, --all)        --jobs N   processes (default: 4, or the cores there are)

A line is `ok   `, `FAIL ` or `skip ` (always with its reason; only the runner skips).  A kind that is not live yet is run as if
it were; the last line says what its row still lacks.  The women, the dice and the scenes come from one seed, printed first: it
changes with the date (plan 5.6), and FUZZ_SEED=<n> brings a failed run back.  A seed that failed becomes a fixed case in the
kind's own file.  Nothing here is per kind: what only a kind knows - how to bring on a rare word, mode, fx or verb - is REACH in
its own file (tests/kinds/__init__.py says how it is written).

The stand-in hive (tests/hollowstand.py) is the real Devices, economy, panel engine, logistics and captive mind without a world;
--world is a real session (heavy: once, at the end).  Exit code 0: nothing failed.
"""
import argparse
import ast
import contextlib
import copy
import functools
import importlib
import inspect
import json
import math
import os
import random
import re
import sys
import time
import traceback
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (os.path.join(ROOT, "tests"), ROOT):
    if _p not in sys.path:
        sys.path.insert(0, _p)
sys.dont_write_bytecode = True

import kinds as K                                           # noqa: E402
from kinds import CM, D, DAY, ECO, GH, KS, LG, P            # noqa: E402
from sentient.core import errors                            # noqa: E402
from sentient.items import items as I                       # noqa: E402
from sentient.life import body as LB                        # noqa: E402

JUNK_VERBS = ("start", "restart", "resume", "unjam", "increase", "more", "faster", "harder", "tighten", "intensify", "pulse", "punish",
              "draw", "drain", "on", "go", "")


# ====================================================================== the run of one kind
class Run:
    """One kind through the checks: what each said, and what they share."""

    def __init__(self, kind, seed, verbose=True):
        self.kind, self.seed, self.verbose = kind, seed, verbose
        self.sp = KS.SPECS.get(kind)
        self.k = D.KINDS.get(kind)
        self.out = []                       # (status, check, text)
        self.at = ""                        # the check that is running
        self.old = (self.sp or {}).get("tier") == "old"
        self.memo = {}
        self.mod = kind_file(kind)

    # -- saying it
    def say(self, status, text):
        self.out.append((status, self.at, text))
        if self.verbose:
            print("%-5s%-4s %s" % (status, self.at, text), flush=True)
        return status == "ok"

    def ok(self, cond, text):
        return self.say("ok" if cond else "FAIL", text)

    def fail(self, text):
        return self.say("FAIL", text)

    def skip(self, why):
        self.say("skip", why)
        return None

    def must(self, cond, text, old):
        """A rule newer than the 14 old kinds: one that breaks it is said by name and skipped for them (`old`: why), and a
        failure of any other kind."""
        if cond or not self.old:
            return self.ok(cond, text)
        return self.skip("%s - an old kind: %s" % (text, old))

    # -- the kind
    def f(self, name):
        return KS.field(self.kind, name, 2)

    @property
    def reach(self):
        return dict(getattr(self.mod, "REACH", None) or {})

    @property
    def mind(self):
        return self.f("mind") or {}

    @property
    def v1_mind(self):
        """One of the 14 old kinds, whose mind and med tables are captive_mind's and its module's own, not the row's."""
        return self.mind.get("branch") == "v1"

    def ctx(self, tag=None):
        """A context of this check's own: the same women and dice whichever checks ran before; its beds and rested women as the
        kind's file asks for them (REACH "bed", "woman"), but for the kind's own checks."""
        c = K.Ctx(self.kind, self.seed, reach=None if tag == "OWN" else self.reach)
        c.tag = tag or self.at
        return c

    def words_of_module(self):
        if "consts" not in self.memo:
            self.memo["consts"] = constants(self.k)
        return self.memo["consts"]


def kind_file(kind):
    """tests/kinds/<key>.py, or None."""
    name = "kinds." + kind
    if name not in sys.modules and not os.path.exists(os.path.join(K.HERE, "%s.py" % kind)):
        return None
    return importlib.import_module(name)


def constants(k):
    """Every string constant of the kind's class as it is written (its module's functions and class, by the syntax tree; the
    docstrings left out)."""
    out = set()
    mod = sys.modules.get(type(k).__module__)
    try:
        tree = ast.parse(inspect.getsource(mod))
    except (OSError, TypeError):
        return out
    docs = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef)):
            b = node.body
            if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) and isinstance(b[0].value.value, str):
                docs.add(id(b[0].value))
    others = [c for c in classes_of(tree, D.KINDS) if c.name != type(k).__name__ and c.name not in {b.__name__ for b in type(k).__mro__}]
    skip = {id(x) for c in others for x in ast.walk(c)}      # (a module of several kinds: each its own class's words)
    skip |= docs | {id(x) for x in record_keys(tree)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in skip:
            out.add(node.value)
    return out


def record_keys(tree):
    """The string constants that are keys of a record (n.d["hollow_where"], getattr(n, "hollow_cm")): no words of the kind's."""
    for x in ast.walk(tree):
        if isinstance(x, ast.Subscript):
            yield x.slice
        elif isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute) and x.func.attr in ("get", "setdefault", "pop") and x.args:
            yield x.args[0]
        elif isinstance(x, ast.Call) and isinstance(x.func, ast.Name) and x.func.id in ("getattr", "hasattr", "setattr", "delattr") and len(x.args) > 1:
            yield x.args[1]
        elif isinstance(x, ast.Compare) and any(isinstance(op, (ast.In, ast.NotIn)) for op in x.ops):
            yield x.left


def classes_of(tree, kinds):
    names = {type(k).__name__ for k in kinds.values()}
    return [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef) and n.name in names]


# ====================================================================== numbers of hers
def marks(her):
    """Every number of a woman's body and med: {"body.energy": .., "med.strain": ..}; her blood as body.blood_loss, her
    parts as their summed damage."""
    b = her.body
    out = {}
    j = b.to_json()
    for key, v in j.items():
        if key in ("blood", "blood_max", "parts", "organs", "effects", "species", "mass", "height", "fitness", "age"):
            continue
        if num(v):
            out["body." + key] = float(v)
    out["body.blood_loss"] = float(b.blood_loss)
    parts = [p for p in (j.get("parts") or {}).values() if isinstance(p, dict)]
    out["body.parts"] = sum(max(0.0, float(p.get("max", 0.0)) - float(p.get("hp", 0.0))) for p in parts)
    out["body.bleeding"] = sum(float(p.get("bleed", 0.0) or 0.0) for p in parts)
    out["body.head_pain"] = float(((j.get("parts") or {}).get("head") or {}).get("pain", 0.0) or 0.0)
    out["body.wounds"] = float(sum(1 for p in parts for x in ("frac", "infect", "burn") if p.get(x)))
    for key, v in her.med.items():
        if key not in CLOCKS and (num(v) or isinstance(v, dict)):
            out["med." + key] = summed(v)
    return out


def summed(v):
    """A field of her med as one number: itself, or the sum of a table's (med.calls: how well she knows each sign)."""
    if isinstance(v, dict):
        return sum(summed(x) for key, x in v.items() if key not in CLOCKS)
    return float(v) if num(v) else 0.0


CLOCKS = ("bl", "bl_t", "mt", "draw_t", "t", "last")      # (the framework's own marks on her med: her blood's mirror, its stamps)
# (what the body itself draws from its other fields may stir a little: her heart answers pain and work)
SCALE = {"body.hr": 6.0, "body.sys_bp": 6.0, "body.spo2": 0.5, "body.temp": 0.05, "body.parts": 0.5, "body.stamina": 0.05}


def num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def value_of(her, name):
    """A med row's field as she has it now (None: she has none)."""
    where, _, key = name.partition(".")
    if not key:
        where, key = "med", name
    if where == "med":
        v = her.med.get(key)
        if isinstance(v, dict):
            return summed(v)
        return float(v) if num(v) else KS.MED_DEFAULTS.get(key) if num(KS.MED_DEFAULTS.get(key)) else None
    if where == "body":
        b = her.body
        if b is None:
            return None
        if key in ("head_pain", "bleeding"):                  # (what the row language reads off her parts: kindspec's body.*)
            return marks(her)["body." + key]
        v = b.blood_loss if key in ("blood_loss", "blood") else getattr(b, key, None)
        return float(v) if num(v) else None
    if where == "ah":
        v = (her.ah or {}).get(key)
        return float(v) if num(v) else None
    return None


PART_FIELD = {"head_pain": "pain", "bleeding": "bleed", "fracture": "frac"}


def give(frm, to, name):
    """One field of hers as the other's."""
    where, _, key = name.partition(".")
    if not key:
        where, key = "med", name
    if where == "med":
        if key in frm.med:
            to.med[key] = copy.deepcopy(frm.med[key])
    elif where == "body":
        a, b = frm.body, to.body
        if key in ("blood_loss", "blood"):
            b.blood = a.blood
        elif key in PART_FIELD:                               # (what is read off her parts: the parts')
            for part, p in a.parts.items():
                if part == "head" or key != "head_pain":
                    b.parts[part][PART_FIELD[key]] = copy.deepcopy(p[PART_FIELD[key]])
        elif key in ("wounds", "parts"):
            return
        else:
            if key == "sedation":
                b.effects = copy.deepcopy(a.effects)
            if hasattr(a, key):
                setattr(b, key, copy.deepcopy(getattr(a, key)))


def med_doc(r):
    """{field: {"in", "cap"}} the kind's row documents, the recovery rates among them ({"in": .., "rec": True})."""
    out = {name: dict(v) for name, v in (r.f("med") or {}).items()}
    for key, v in ((r.f("recovery") or {}).get("rates") or {}).items():
        out.setdefault(key, {})["rec"] = v
    return out


def doc_name(name):
    return name if "." in name else "med." + name


def row_text(r, name="med", n=150):
    s = json.dumps(r.f(name), sort_keys=True, default=repr)
    return "%s=%s" % (name, s if len(s) <= n else s[:n - 3] + "...")


def guarded():
    return {k: v for k, v in D.GUARDED.items()}


def new_in(now, was):
    return {k: v - was.get(k, 0) for k, v in now.items() if v > was.get(k, 0)}


def errs():
    return dict(errors.counts())


# ====================================================================== U1 registered
def u1(r):
    k, sp = r.k, r.sp
    if r.lacks is not None:
        r.fail("its row is not live: no hive builds one%s" % ("; " + r.lacks.split(": ", 1)[-1] if r.lacks else ""))
    want = sp.get("module") or ""
    got = type(k).__module__.split(".")[-1]
    bones = got in ("devices", "dev_basic") and want not in ("devices", "dev_basic")
    r.ok(not bones and (not want or got == want), "its own class is registered: %s.%s (the row's module: %s)" % (
        got, type(k).__name__, want or "none"))
    for name in ("slots", "holds", "capacity", "pose", "stasis", "recovery"):
        v, w = getattr(k, name, None), r.f(name) if name not in ("stasis", "recovery") else None
        if name == "stasis":
            w = bool((r.f("body") or {}).get("stasis"))
        elif name == "recovery":
            w, v = bool(r.f("recovery")), bool(v)
        if name == "pose" and not k.holds:
            continue
        if v != w:
            r.fail("its class and its row differ on %s: %r and %r" % (name, v, w))
    ctx = r.ctx()
    row_st = set(r.f("st") or {})
    specs = K.specs(r.kind)
    seen, bad = [], []
    own = k.st0

    def spy(dev):
        seen.append(sorted(dev))
        return own(dev)
    bed = ctx.bed(nominal=False)
    k.st0 = spy
    try:
        for i, sp1 in enumerate(specs or [None]):
            tag = "" if sp1 is None else "variant %r, %d places, deck %s" % (sp1.get("var"), sp1.get("slots", k.slots), sp1.get("deck"))
            try:
                dev = bed.device(r.kind, var=i if sp1 is not None and len(specs) > 1 else None)
            except Exception:
                bad.append("%s: %s" % (tag, last_line()))
                continue
            st = dev["st"]
            if set(st) - set(KS.GENERIC_ST) != row_st - set(KS.GENERIC_ST):
                bad.append("%s: st0 gives %s, the row's st names %s" % (tag, sorted(st), sorted(row_st)))
            if json.loads(json.dumps(dev, default=repr)) != dev:
                bad.append("%s: its record is not plain JSON" % tag)
            at = dev.get("body") or []
            if len(at) != dev["slots"] or not all(num(x) for p in at for x in p):
                bad.append("%s: body_at gives %s for %d places" % (tag, at, dev["slots"]))
    finally:
        del k.st0
    r.ok(not bad, "made by Devices.make from the layout's own specs (%d), st = %s%s" % (
        max(1, len(specs)), sorted(row_st), "" if not bad else ": " + "; ".join(bad[:3])))
    if not specs:
        r.skip("hive_gen2 places no %s: only a plain spec was tried" % r.kind)


def last_line():
    return traceback.format_exc().strip().splitlines()[-1]


# ====================================================================== U2 only its documented fields, at their rates
def u2(r):
    if not r.k.holds and not r.k.passage:
        return r.skip("it holds nobody")
    doc = med_doc(r)
    lax = set()
    if r.v1_mind:
        lax = set(re.findall(r"[a-z_]+", (sys.modules[type(r.k).__module__].__doc__ or "").lower()))
    whos = ["rested"] + (["worst"] if any("rec" in v for v in doc.values()) else [])
    alone = {key[3:]: fn for key, fn in sorted(r.reach.items()) if key.startswith("U2:")}       # (a field with an hour of its own)
    for who in whos:
        _u2_hour(r, doc, lax, who, r.reach.get("U2"), later=set(alone))
    for name, fn in alone.items():
        if name not in doc:
            r.fail("REACH['U2:%s'] is for a field the row does not document (%s)" % (name, row_text(r)))
            continue
        _u2_hour(r, doc, lax, "rested", fn, only=name)


MIDDLE_KG = 57.0        # of whom a row's rate is said: a share of her blood is another number in a light or a heavy woman


def _u2_hour(r, doc, lax, who, fn=None, later=(), only=None):
    """One hour of three twins.  fn: the kind's own word on what its women need for it (REACH["U2"]); later: the fields that have
    an hour of their own (REACH["U2:<field>"]); only: such an hour."""
    ctx = r.ctx()
    A, B, C = ctx.beds(3, mind=False)
    size = {"mass": MIDDLE_KG} if who == "rested" else {}
    try:
        ws = [b.fill(who, **size) if b.k.holds else [b.put(who, **size)] for b in (A, B, C)]
    except K.Refused as e:
        return r.skip("no %s woman is let in (%s)" % (who, e.why))
    n = len(ws[0])
    if fn is not None:                      # (all three alike, before they part)
        for j, b in enumerate((A, B, C)):
            for i, w in enumerate(ws[j]):
                random.seed(r.seed * 31 + i)
                fn(b, w, 0.0)
    B.halted = C.halted = True
    names = {doc_name(x) for x in doc}
    loose = {"body." + x for x in lax} | ({"body.blood_loss", "body.hr", "body.sys_bp"} if "blood" in lax else set())
    copied = sorted(names | {x for x in loose if x in marks(ws[0][0])})
    g0, e0 = guarded(), errs()
    start = [[marks(w) for w in w3] for w3 in ws]
    last = [None]
    peak, low = {}, {}

    def after(i):
        if any(not w.held for w in ws[0]):
            return True
        for a, c in zip(ws[0], ws[2]):
            for name in copied:
                give(a, c, name)
        if fn is not None:
            t = (A.now - A.t0) / 1.0
            for j, b in enumerate((A, B, C)):
                for k2, w in enumerate(ws[j]):
                    random.seed(r.seed * 31 + 1000 * i + k2)
                    fn(b, w, t)
        last[0] = (A.now, [[marks(w) for w in w3] for w3 in ws])
        for name in doc:
            for w in ws[0]:
                v = value_of(w, name)
                if v is not None:
                    peak[name] = max(peak.get(name, v), v)
                    low[name] = min(low.get(name, v), v)
        return False
    K.together([A, B, C], GH, seed=r.seed, after=after)
    if last[0] is None:
        return r.skip("she was through it within a second (%s)" % who)
    h = (last[0][0] - A.t0) / GH
    ma, mb, mc = last[0][1]
    mean = lambda rows, name: sum(x.get(name, 0.0) for x in rows) / len(rows)                       # noqa: E731
    moved = {name: mean(ma, name) - mean(mb, name) for name in set(ma[0]) | set(mb[0])}
    if who == "rested":
        for name, d in sorted(doc.items()):
            if "in" not in d or name in later or (only is not None and name != only):
                continue
            want, full = float(d["in"]), doc_name(name)
            if full.startswith("ah."):
                continue
            got = moved.get(full, 0.0) / h
            tol = max(0.005, 0.1 * abs(want))
            if want == 0.0:
                r.ok(True, "%s moved %+.4f in %.2f gh (moved by events: only its cap %s is promised)" % (full, moved.get(full, 0.0), h, d.get("cap")))
                continue
            stop = d.get("cap")
            if stop is not None and any(near(x.get(full, 0.0), stop, 0.004) for x in ma):
                r.ok(True, "%s ran into its cap %.4g within the hour" % (full, stop))
                continue
            r.ok(abs(got - want) <= tol, "%s moved %+.4f a gh%s; the row says %+.4f (off by %+.4f, allowed %.4f)" % (
                full, got, "" if n == 1 else " (the mean of %d women)" % n, want, got - want, tol))
    else:
        rested = {doc_name(k): float(v["in"]) for k, v in doc.items() if "in" in v}
        for name, d in sorted(doc.items()):
            if "rec" not in d:
                continue
            full, want = doc_name(name), float(d["rec"])
            if not any(abs(x.get(full, 0.0) - (KS.MED_DEFAULTS.get(name) or 0.0)) > 0.02 for x in start[0]):
                r.skip("%s: the %s woman has nothing of it to mend" % (full, who))
                continue
            got = moved.get(full, 0.0) / h
            tol = max(0.005, 0.1 * abs(want))
            r.ok(abs(got - want) <= tol or (full in rested and abs(got - rested[full]) <= tol),
                 "%s mended %+.4f a gh (%s); recovery.rates says %+.4f (off by %+.4f, allowed %.4f)" % (full, got, who, want, got - want, tol))
    bad = []
    for name in sorted(set(ma[0]) | set(mc[0])):
        if name in names:
            continue
        off = mean(ma, name) - mean(mc, name)
        tol = SCALE.get(name, max(0.005, 0.005 * abs(mean(mc, name))))
        if abs(off) > tol and name not in loose:
            bad.append("%s moved %+.4f in %.2f gh" % (name, off, h))
    r.must(not bad, ("no other field of her body or med moves (%s, %.2f gh, %d numbers watched)" % (who, h, len(ma[0]))) if not bad else
           "%s; the row documents no such field (%s)" % ("; ".join(bad[:6]), row_text(r)), "its row names v1's table only")
    over = caps_passed(doc, peak, low, start[0])
    r.ok(not over, "no cap is passed in it" if not over else "; ".join(over))
    gd, er = new_in(guarded(), g0), new_in(errs(), e0)
    r.ok(not gd and not er, "nothing had to be put back after it and nothing was reported" if not gd and not er else
         "the guard put back %s; reported: %s" % (gd or "nothing", er or "nothing"))


def near(a, b, tol):
    return abs(a - b) <= tol


def caps_passed(doc, peak, low, start, slack=0.005):
    """The documented caps she went past: a field that rises stays under its cap, one that falls over it - or where she
    already was (slack: what a tick of living may add before the device takes it off again)."""
    out = []
    for name, d in sorted(doc.items()):
        cap = d.get("cap")
        if cap is None or name not in peak:
            continue
        full = doc_name(name)
        s = [x.get(full) for x in start if x.get(full) is not None]
        dflt = KS.MED_DEFAULTS.get(name)
        falls = float(d.get("in") or 0.0) < 0 or (not d.get("in") and num(dflt) and dflt > cap)
        if falls:
            line = min([float(cap)] + s) - slack
            if low[name] < line:
                out.append("%s fell to %.4f; its cap is %.4g" % (full, low[name], cap))
        else:
            line = max([float(cap)] + s) + slack
            if peak[name] > line:
                out.append("%s rose to %.4f; its cap is %.4g" % (full, peak[name], cap))
    return out


# ====================================================================== U3 nobody dies of it
def u3(r):
    if not r.k.holds and not r.k.passage:
        return r.skip("it holds nobody")
    ctx = r.ctx()
    bed = ctx.bed(others=tuple(c for c in K.CARE if c != r.kind))
    doc = med_doc(r)
    g0, e0 = guarded(), errs()
    try:
        hers = bed.fill("worst", 3) if r.k.holds else [bed.put("worst")]
    except K.Refused as e:
        return r.fail("the weakest woman any gate lets in: %s" % e)
    n = len(hers)
    start = [marks(w) for w in hers]
    peak, low = {}, {}
    out = in_s = 0.0
    puts = outs = 0
    care = next((d for k2, d in bed.others.items() if k2 in ("cradle", "berth")), None)
    try_at = {w.nid: 0.0 for w in hers}
    was = {w.nid: True for w in hers}
    dead = None
    for dt in bed._walk(2 * DAY, scale=20.0):
        for w in hers:
            if not w.alive:
                dead = w
                break
            here = w.dev is bed.dev
            if here:
                in_s += dt
                for name in doc:
                    v = value_of(w, name)
                    if v is not None:
                        peak[name], low[name] = max(peak.get(name, v), v), min(low.get(name, v), v)
            else:
                outs += was[w.nid]
                out += dt
                if bed.now >= try_at[w.nid]:
                    why = put_back(bed, w, care)
                    puts += why is None
                    try_at[w.nid] = bed.now + (20.0 if why is None else 50.0)
            was[w.nid] = here
        if dead is not None:
            break
    if dead is not None:
        b = dead.body
        return r.fail("she died of %s after %.1f gh in it (blood loss %.3f, thirst %.2f, hunger %.2f, temp %.1f)" % (
            getattr(b, "cause_of_death", None) or "it", (bed.now - bed.t0) / GH, b.blood_loss, b.thirst, b.hunger, b.temp))
    r.ok(True, "the weakest %s two game days at scale 20 (%.0f gh in it, let out %d times, put back %d times)" % (
        "woman lives" if n == 1 else "%d women live" % n, in_s / GH / n, outs, puts))
    fed = (r.f("body") or {}).get("fed", True)
    lives = {"body.energy"} | (set() if fed else {"body.hunger", "body.thirst"})      # (U2's hour has a twin to tell them apart)
    over = caps_passed({x: v for x, v in doc.items() if x not in lives}, peak, low, start, 0.02)     # (a tick here is 20 clock seconds)
    r.must(not over, "every cap holds at its peak (%s)" % ", ".join("%s %.3f" % (doc_name(x), peak[x]) for x in sorted(peak)) if not over
           else "; ".join(over), "nothing in it stops there, its Keepers take her out at that mark (exit %s)" % (
               [e[0] for e in r.f("exit") or ()],))
    hurt = []
    for w, s in zip(hers, start):
        m = marks(w)
        for name in ("body.parts", "body.bleeding", "body.wounds"):
            if m[name] > s[name] + 0.5:
                hurt.append("%s %.2f -> %.2f" % (name, s[name], m[name]))
    r.ok(not hurt, "no part of her body is hurt" if not hurt else "her body was hurt: %s" % "; ".join(hurt))
    gd, er = new_in(guarded(), g0), new_in(errs(), e0)
    r.ok(not gd and not er, "nothing had to be put back after it and nothing was reported" if not gd and not er else
         "the guard put back %s; reported: %s" % (gd or "nothing", er or "nothing"))


def put_back(bed, w, care):
    """Out of the device: in again - by way of the cradle while she is failing.  None, or why not."""
    if w.dev is not None:
        return bed.D.transfer(w.n, bed.dev["id"], None, "a1")
    why = bed.D.put(w.n, bed.dev["id"], None, by="a1", how="keeper")
    if why is not None and care is not None:
        bed.D.put(w.n, care["id"], None, by="a1", how="keeper")
    return why


# ====================================================================== U8 the closed form
EPOCH = 1.0e6                               # (the clock of these twins: whatever is this big is a stamp, not a number of the process)


def u8(r):
    if not r.k.holds and type(r.k).work is D.Kind.work:
        return r.skip("nothing of it runs out of the world (no work, no bg)")
    ctx = r.ctx()
    turns = 1
    if ECO.stepped({"kind": r.kind}):       # (the ledger never works a power maker a day at a time: background.turn_steps)
        from sentient.hollow import background as BG
        turns = BG.TURNS_MAX
    for who in (["rested", "worst"] if r.k.holds else [None]):
        one, many, day = beds = ctx.beds(3, mind=False)
        for b in beds:
            b.H.s.clock.t += EPOCH
            if who is not None:
                b.fill(who, out=True)
        s0 = numbers(one)
        # a session that ends within the day: everything to its end, then what is hers and what was made over the whole day (the
        # machine's own smoothed numbers settle one way with her in it and another once she is out)
        ends = [e for e in (w.sm.get("taken", {}).get("end_t") for w in one.women.values()) if num(e)]
        to = math.floor(min([DAY] + [e - one.now - 5.0 for e in ends])) if ends else DAY
        to = float(to) if to >= 60.0 else DAY
        one.far(to, turns)
        many.far(to, int(to))
        same_numbers(r, one, many, s0, who, to, turns, True)
        if to < DAY:
            day.far(DAY, turns)
            many.far(DAY - to, int(DAY - to))
            same_numbers(r, day, many, s0, who, DAY, turns, False)
        w = one.women.get("w0")
        if who == "rested" and w is not None and w.held:
            want = {x: v for x, v in w.sm["med"].items() if num(v) and x in KS.MED_DEFAULTS and x not in CLOCKS}
            one.come(w)
            e0 = errs()
            one._bodies(0.05)
            off = ["%s %.4g, the index says %.4g" % (x, w.med.get(x) or 0.0, want[x]) for x in want
                   if not near(float(w.med.get(x) or 0.0), want[x], 0.012)]
            er = new_in(errs(), e0)
            r.ok(not off and not er, "back in the world her med is what the index said (catch_up)" if not off and not er else
                 "after catch_up: %s %s" % ("; ".join(off), er or ""))


def same_numbers(r, one, many, s0, who, span, turns, all_):
    """The numbers of a machine and its women after one step of `span` seconds and after as many one-second steps."""
    one_s = "one %d s step" % span if turns == 1 else "%d s in the %d turns the ledger takes a maker of power in" % (span, turns)
    for b in (one, many):                   # (what the last step's bg left for the machine is worked off at its next)
        b.far(0.01, 1)
    a, b = numbers(one), numbers(many)
    bad, moved = [], 0
    if not puts_out(r):
        a, b = ({x: v for x, v in d.items() if not x.startswith(("goods.", "dev.st.tray"))} for d in (a, b))
    if not all_:
        a, b = ({x: v for x, v in d.items() if not x.startswith(("dev.st", "dev.proc"))} for d in (a, b))
    for name in sorted(set(a) | set(b)):
        x, y = a.get(name), b.get(name)
        if x is None or y is None:
            bad.append("%s is %s after one step, %s after %d" % (name, x, y, span))
            continue
        moved += abs(x - s0.get(name, x)) > 1e-9
        hers = name.startswith("med") and name.rsplit(".", 1)[-1] in KS.MED_DEFAULTS
        tol = 0.01 if hers else max(0.01, (0.05 if r.old else 0.01) * abs(y))
        if abs(x - y) > tol:
            bad.append("%s: %s %.5g, %d one-second steps %.5g (off by %+.4g, allowed %.4g)" % (name, one_s, x, span, y, x - y, tol))
    r.ok(not bad, "%s is %d one-second steps%s%s: %d numbers, %d of them moved" % (
        one_s, span, "" if who is None else " (%s)" % who, "" if all_ else ", her session's end in it", len(a), moved) if not bad else "; ".join(bad[:5]))


def puts_out(r):
    """Does the kind put its goods through the ledger (economy.put, logistics.put, or the settle's own makes)?  The old
    kinds' v1 modules hand them on in their own way until WP-21 has moved them."""
    return not r.old or getattr(r.k, "eco_puts", None) is not None or r.kind in ECO.V1_ADAPT


def numbers(bed):
    """Every number of the device's process and of its women out of the world."""
    out = {}
    dev = bed.dev

    def walk(x, at):
        if num(x):
            if abs(x) < 0.5 * EPOCH:
                out[at] = float(x)
        elif isinstance(x, bool) or x is None:
            out[at] = float(bool(x))
        elif isinstance(x, dict):
            for k2, v in x.items():
                if k2 not in CLOCKS:
                    walk(v, "%s.%s" % (at, k2))
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, "%s[%d]" % (at, i))
    for part in ("st", "proc", "tray"):
        walk(dev.get(part) or {}, "dev." + part)
    for nid, w in bed.women.items():
        walk(w.sm.get("med") or {}, "med %s" % nid)
        out["held " + nid] = float(w.held)
    for res in KS.STOCKS:
        if res in (KS.field(bed.kind, "makes", 2) or {}):
            out["goods." + res] = bed.gained(res)
    return out


# ====================================================================== U9 records only at the end
def u9(r):
    if not r.k.holds:
        return r.skip("it holds nobody")
    ctx = r.ctx()
    bed = ctx.bed(mind=False)
    who = "drained" if r.k.recovery else "rested"
    hers = bed.fill(who, out=True)
    inw = None
    if len(hers) > 1:                       # (one of them in the world too: her ticks may not touch anyone's record)
        inw = hers[-1]
        bed.come(inw)
    ends = [w.sm.get("taken", {}).get("end_t") for w in hers]
    ends = [e for e in ends if num(e)]
    span = min([e - bed.now for e in ends] + [2 * DAY])
    io0 = bed.io
    if span > 25.0:
        bed.run(span - 20.0, scale=20.0 if inw is not None else 1.0)
    held = [w for w in hers if w.held]
    left = len(hers) - len(held)
    io1 = bed.io
    d = {x: io1[x] - io0[x] for x in io0}
    old = "its own bg reads and writes the record too (background.io: WP-21)"
    # (the framework's own reads and writes - a woman let out, moved on - are not the kind's: People._whose)
    r.must(d["own_loads"] <= left and d["own_writes"] <= left, "%.1f game hours out of the world: the kind itself reads %d records and writes %d%s" % (
        max(0.0, span - 20.0) / GH, d["own_loads"], d["own_writes"], "" if not left else " (%d were let out in it)" % left), old)
    if not left and not r.k.recovery:
        r.must(d["loads"] == d["own_loads"] and d["writes"] == d["own_writes"], "and nobody else does on its account: %d reads, %d writes in all" % (
            d["loads"], d["writes"]), old)
    if not ends:
        return r.skip("it has no session clock: nobody's end to look at")
    n = len([w for w in hers if w.held and w.n is None])
    bed.run(20.0 + D.HELD_BOUND + 40.0, every=5.0)
    gone = len([w for w in hers if not w.held])
    io2 = bed.io
    d = {x: io2[x] - io1[x] for x in io1}
    r.must(d["own_loads"] <= n and d["own_writes"] <= n, "at the end of %d session%s the kind itself reads %d and writes %d (%d out; with the framework's %d and %d)" % (
        n, "" if n == 1 else "s", d["own_loads"], d["own_writes"], gone, d["loads"], d["writes"]), old)


# ====================================================================== G1 touches
def g1(r):
    if not r.k.holds and not r.k.passage:
        return r.skip("it holds nobody")
    rows = list(getattr(r.k, "touches", ()) or ()) + [tuple(x) for x in (r.f("body") or {}).get("touches", ())]
    bad = []
    for t in rows:
        part = t[0]
        if part not in LB.PARTS:
            bad.append("%s is no part of a body" % part)
        elif LB.PARTS[part][5]:
            bad.append("%s is an intimate part" % part)
        elif not (len(t) > 2 and num(t[2]) and 0.0 < t[2] <= 1.0):
            bad.append("%s: intensity %r" % (part, t[2:] or None))
    r.ok(not bad, "%d places it touches her, none of them intimate: %s" % (len(set(rows)), sorted({t[0] for t in rows})) if not bad
         else "; ".join(bad))
    spots = [c for c in r.words_of_module() if c in LB.PARTS and LB.PARTS[c][5]]
    r.ok(not spots, "its module names no intimate part" if not spots else "its module names %s" % spots)


# ====================================================================== G4 who it may hold
def g4(r):
    if not r.k.holds and not r.k.passage:
        return r.skip("it holds nobody")
    import sentient.hollow as HOLLOW
    ctx = r.ctx()
    bed = ctx.bed(nominal=False)
    who = [("a woman of 17.9", dict(age=17.9)), ("a girl of 12", dict(age=12.0)), ("a man", dict(sex="m"))]
    for what, over in who:
        for out in (False, True):
            if out and not r.k.holds:
                continue
            her = bed.woman("rested", **over)
            occ = json.dumps(bed.dev)
            try:
                why = bed.try_put(her, out=out)
            except Exception:
                why = last_line()
            same = json.dumps(bed.dev) == occ and not (her.rec or {}).get("ahold")
            r.ok(why == "not an adult woman" and same, "%s is refused by %s: %r%s" % (
                what, "put_record" if out else "put", why, "" if same else ", but the device or her record changed"))
            bed.hive["captives"] = [x for x in bed.hive["captives"] if x != her.nid]
    for out in (False, True):
        if out and not r.k.holds:
            continue
        her = bed.woman("rested")
        her.body.pregnant = {"t0": bed.now - 10.0, "due": bed.now + 20 * DAY}
        her.sm["preg"] = True
        why = bed.try_put(her, out=out)
        if hasattr(HOLLOW, "takeable"):
            r.ok(why is not None and not her.held, "a pregnant woman is refused by %s: %r" % ("put_record" if out else "put", why))
        else:
            r.skip("hollow.takeable is not in the game yet: the rule about a pregnant woman has nothing to ask")
            break


# ====================================================================== G5 her things
def g5(r):
    if not r.k.holds and not r.k.passage:
        return r.skip("it holds nobody")
    ctx = r.ctx()
    bed = ctx.bed(nominal=False)
    for out in (False, True):
        if out and not r.k.holds:
            continue
        her = bed.woman("rested")
        n = her.n
        things = [x for x in ("bread", "knife", "iron_sword", "gem_ruby", "torch", "bandage") if I.get(x) is not None][:4]
        for key in things:
            n.inv.add(I.make(key, 1))
        n.wallet = n.d["wallet"] = 12.5
        outfit = json.dumps(n.d.get("outfit"), sort_keys=True)
        dev = bed.dev if not bed.dev["occ"][0] else bed.device(r.kind)
        bed.put(her, dev=dev, out=out)
        if not out:
            bed.run(3.0)
        rec = her.rec if out else her.n.to_json()
        slots = [x for x in (rec.get("inv") or {}).get("slots") or () if isinstance(x, dict)] if isinstance(rec.get("inv"), dict) else \
            [x for x in rec.get("inv") or () if isinstance(x, dict)]
        left = [x.get("k") for x in slots if not str(x.get("k", "")).startswith("cloth:")]
        purse = float(rec.get("wallet") or 0.0)
        how = "put_record" if out else "put"
        r.ok(not left and purse == 0.0, "after %s she carries nothing but her clothes (she had %s and 12.50): %s, %.2f in her purse" % (
            how, ", ".join(things), left or "nothing", purse))
        r.ok(json.dumps(rec.get("outfit"), sort_keys=True) == outfit, "she is dressed as she came (%s)" % how)
        if not out and r.k.holds:
            bed.run(GH, scale=5.0)
            r.ok(json.dumps((her.rec or {}).get("outfit"), sort_keys=True) == outfit, "and an hour later")


# ====================================================================== the scenes
class Scene:
    """What a woman is like when she comes to the machine, what keeps at her, and whom she sees: enough for her own mind to
    find most of what it can do there."""

    def __init__(self, name, once=(), keep=(), see=None, who="rested", secs=40.0, scale=1.0, night=False, held_h=0.0, bank=None):
        self.name, self.once, self.keep, self.see, self.who = name, dict(once), dict(keep), see, who
        self.secs, self.scale, self.night, self.held_h, self.bank = secs, scale, night, held_h, bank


SCENES = (
    Scene("fights", dict(courage=0.85, willpower=0.9, self_control=0.3, proud=0.7, aggressive=0.5, stubborn=0.7), dict(anger=0.8, fear=0.1)),
    Scene("panics", dict(courage=0.1, willpower=0.2, self_control=0.1, anxious=0.9), dict(fear=0.95, anxiety=0.8)),
    Scene("bears it", dict(willpower=0.9, self_control=0.9, disciplined=0.9, calm=0.8), dict(fear=0.05)),
    Scene("drifts", dict(hush=0.85), dict(fear=0.0, sedation=0.85)),
    Scene("pleads", dict(courage=0.15, kind=0.8, shy=0.6), dict(fear=0.5), "alien"),
    Scene("calls out", dict(outgoing=0.9), dict(fear=0.3, hope=0.7), "player"),
    Scene("despairs", dict(cheerful=0.0, willpower=0.1, courage=0.2, hush=0.4, days=9.0), dict(hope=0.05, sadness=0.85)),
    Scene("whispers", dict(outgoing=0.9, kind=0.8), dict(fear=0.15), "fellow"),
    Scene("counts", dict(willpower=0.6, disciplined=0.6, intellectual=0.95), dict(fear=0.05)),
    Scene("looks about", dict(curious=0.95, intellectual=0.9), dict(curiosity=0.6, fear=0.0)),
    Scene("is worn out", dict(), dict(energy=0.05, strain=0.95, hoarse=0.95, fear=0.2), who="spent"),
    Scene("faints", dict(), dict(blood_loss=0.38, plasma=0.8, consciousness=0.42, temp=35.0)),
    Scene("goes along", dict(hush=0.6, willpower=0.2), dict(fear=0.05)),
    Scene("remembers", dict(empathetic=0.8), dict(sadness=0.5, fear=0.2)),
    Scene("is bored", dict(curious=0.6), dict(boredom=0.6, fear=0.0), held_h=30.0),
    Scene("sleeps", dict(hush=0.85), dict(fear=0.0, energy=0.3, sedation=0.3), night=True, held_h=3.0),
    Scene("goes numb", dict(hush=0.85, bone=0.65), dict(fear=0.0, sedation=0.85)),
)
LONG = Scene("a day of it", secs=120.0, scale=10.0)
DARK = Scene("the power gone", secs=30.0, bank=0.0)


def effects(ch):
    """What a verb did, of what changed: not the record the engine leaves of every tampering (dev.sab), nor the alarm."""
    return [c for c in ch if not re.search(r"^hive\.alarm|\.sab( |\.|$)|^hive\.eco\.logi\.dirty|\.p_low ", c)]


class Stage:
    """What the scenes, the machine's own hours and the player's hand brought about, looked at once a real second: her modes, the
    words that reached her and what each did to her, the fx, the snapshots.  U4, U5, U6, U7 and U-M read it."""

    def __init__(self, r):
        self.r = r
        m = r.mind
        kd = r.kind
        self.modes_want = list(m.get("modes") or ()) if not r.v1_mind else list(CM._modes(kd))
        self.rows = {w: row for (k2, w), row in CM.KEVENTS.items() if k2 == kd}
        if r.v1_mind:
            for w in r.words_of_module():
                if w in CM.EVENTS and w not in self.rows:
                    self.rows[w] = CM.EVENTS[w]
        self.modes = {}                     # mode -> {"hm": {..}, "own": n, "where": the scene}
        self.words = {}                     # word -> [n, the scene]
        self.did = {}                       # word -> {"mode", "feel:fear", "memory"}
        self.over = {}                      # word -> the words that came in the same second and whose mode came over its own
        self.snaps = {}                     # keys of a snapshot -> (scene, mode)
        self.odd = []
        self.fx = {}                        # fx -> the scene
        self.verbs = {}                     # verb -> {"in": [states], "did": Did, "what": [..]}
        self.wrong = []                     # what an unoffered verb did after all, ...
        self.acted = False
        self.played = []
        self.reached = {}                   # name -> how

    # -- what is still missing
    def no_modes(self):
        return [m for m in self.modes_want if not (self.modes.get(m) or {}).get("own")]

    def no_words(self):
        return [w for w in self.rows if self.words_done(w)]

    def words_done(self, w):
        """What of a word's row has not been seen yet ([] when all of it has)."""
        if w not in self.words:
            return ["the word"]
        _mode, _secs, _key, feels, mem = self.rows[w]
        mode = self.forced(w)
        got = self.did.get(w, set())
        out = []
        if w in ("faint", "collapse") and "out cold" in got:
            return [] if "memory" in got or not mem else ["the memory"]       # (captive_mind._out_cold: nothing else reaches her)
        if "out cold" in got and "awake" not in got:
            return ["anything of it: she was unconscious whenever it came"]
        if mode and "mode" not in got:
            over = self.over.get(w)
            out.append("the mode %s%s" % (mode, " (in the same second came %s, whose mode came over it)" % ", ".join(
                repr(x) for x in sorted(over)) if over else ""))
        up = [f for f in feels if f[1] > 0]
        if up and not any(("feel:" + f[0]) in got for f in up):
            out.append("the feeling (%s)" % ", ".join(f[0] for f in up))
        if mem and "memory" not in got:
            out.append("the memory")
        return out

    def forced(self, w):
        """The mode a word brings on by its row (None: none, or none she may be forced to: captive_mind._force)."""
        mode = CM.EV_MODE.get((self.r.kind, w), self.rows[w][0])
        return mode if mode and self.rows[w][1] > 0 and CM._forceable(self.r.kind, mode) else None

    # -- looking
    def watch(self, bed, hers, name, t):
        """After a step of time: what is new with them."""
        kd = self.r.kind
        n0, m0, n1 = getattr(bed, "_seen", (0, 0, 0))
        new, minds = bed.events[n0:], bed.minds[m0:]
        for m in bed.sent[n1:]:
            if isinstance(m, dict) and m.get("t") == "fx" and m.get("kind"):
                self.fx.setdefault(m["kind"], name)
        bed._seen = len(bed.events), len(bed.minds), len(bed.sent)
        ids = {her.nid for her in hers}
        # -- every second of their minds: the mode, and the words of that second
        told = {}
        for at, nid, w in new:
            word = w[0] if isinstance(w, (tuple, list)) and w else w
            if nid in ids and isinstance(word, str):
                self.words.setdefault(word, [0, name])[0] += 1
                if word in self.rows:
                    told.setdefault((at, nid), []).append(word)
        for at, nid, cm, hm, by_word, cold in minds:
            if nid not in ids:
                continue
            if cm:
                e = self.modes.setdefault(cm, {"hm": set(), "own": 0, "where": name})
                e["hm"].add(hm)
                e["own"] += not by_word
            words = told.get((at, nid), ())
            last = next((x for x in reversed(words) if self.forced(x)), None)
            for word in words:
                self.did.setdefault(word, set()).add("out cold" if cold else "awake")
                if cold or not self.forced(word):
                    continue
                if cm == self.forced(word):
                    self.did[word].add("mode")
                elif word != last:
                    self.over.setdefault(word, set()).add(last)
        for her in hers:
            n = her.n
            if n is None:
                continue
            cm = (getattr(n, "ahold_rt", None) or {}).get("cm") if her.held else None
            for word in {x for (_at, nid), words in told.items() if nid == her.nid for x in words}:
                row, got = self.rows[word], self.did.setdefault(word, set())
                for f in row[3]:
                    why = f[2] if len(f) > 2 else "the words from outside" if word in ("phrase", "tap") else "what %s did" % CM._noun(kd)
                    if any(x.get("why") == why for x in n.mind.sources.get(f[0], ())):
                        got.add("feel:" + f[0])
                if row[4] and any(word in (x.get("tags") or ()) for x in n.mind.memories):
                    got.add("memory")
            if her.held and her.dev is bed.dev and (cm not in self.r.memo.setdefault("snapped", set()) or t % 10 == 0):
                self.r.memo["snapped"].add(cm)
                self.look(bed.snap(her), "%s, %s" % (name, cm))

    def look(self, snap, where):
        own = {k: v for k, v in snap.items() if k not in K.FRAMEWORK_SNAP}
        self.snaps.setdefault(tuple(sorted(own)), where)
        bad = [k for k in K.FRAMEWORK_SNAP if k not in snap]
        if bad:
            self.odd.append("%s: the framework's %s is gone" % (where, bad))
        try:
            txt = json.dumps(own, allow_nan=False)
        except (TypeError, ValueError) as e:
            self.odd.append("%s: not plain finite JSON (%s)" % (where, e))
            return
        if len(txt) > 600:
            self.odd.append("%s: %d characters of hold fields a woman a tick" % (where, len(txt)))

    def day(self):
        """The long scene: two real minutes over a whole session of hers, a game day at most."""
        h = [e for e in ((self.r.f("session") or {}).get("cap_h"),) if num(e)]
        span = min(DAY, max(GH, h[0] * GH) if h else DAY)
        return Scene(LONG.name, secs=LONG.secs, scale=max(1.0, min(LONG.scale, span / LONG.secs)))

    # -- a scene
    def play(self, batch, salt=0):
        r = self.r
        ctx = K.Ctx(r.kind, r.seed + 7919 * salt, reach=r.reach)
        bed = ctx.bed()
        name = batch[0].name if len(batch) == 1 else " + ".join(s.name for s in batch)
        self.played.append(name)
        cast = []
        first = batch[0]
        bed.H.s.npcs.night = first.night
        for sc in batch:
            why = bed.try_put(sc.who)
            if why is not None:
                continue
            her = bed.last
            her.set(**dict({t: 0.0 for t in K._TAGS}, **sc.once))
            if sc.held_h:
                her.ah["t"] = bed.now - sc.held_h * GH
            cast.append((her, sc))
        if not cast:
            return
        if first.bank is not None:
            for d in (1, 2, 3):
                bed.bank(first.bank, deck=d)
        hers = [h for h, _ in cast]
        uid = bed.unit("keeper") if any(sc.see == "alien" for _, sc in cast) else None
        for i, _dt in enumerate(bed._walk(first.secs * first.scale, scale=first.scale, step=first.scale, every=5.0 * first.scale)):
            self.watch(bed, hers, name, i)
            alone = True
            for her, sc in cast:
                n = her.n
                if n is None or not her.held:
                    continue
                alone = False
                kp = dict(sc.keep)
                if "hope" in kp and kp["hope"] < 0.1:
                    her.set(hope=min(her.feel("hope"), kp.pop("hope")))
                her.set(**kp)
                n.percepts = self.percepts(sc.see, her, hers, uid)
            if alone:
                break

    def percepts(self, see, her, hers, uid):
        if see == "alien":
            return [{"kind": "person", "id": uid, "dist": 2.5, "hollow": "keeper", "name": "a Keeper"}]
        if see == "player":
            return [{"kind": "person", "id": "player", "dist": 9.0, "player": True, "name": "someone"}]
        if see == "fellow":
            mates = [h for h in hers if h is not her and h.held]
            if mates:
                return [{"kind": "person", "id": h.nid, "dist": 1.8, "held": self.r.kind, "taken": "h1", "name": h.sm.get("name", h.nid)}
                        for h in mates]
            return [{"kind": "person", "id": "w9", "dist": 2.0, "held": self.r.kind, "taken": "h1", "name": "Ilsa"}]
        return []

    def build(self):
        """The scenes until nothing is missing (and six at least), the day, the dark, the player's hand; other women for what
        is left; then the kind's own REACH."""
        r = self.r
        if not r.k.holds and not r.k.passage:
            return self
        wide = max(1, min(int(D.KINDS[r.kind].slots or 1), 4)) if r.k.holds else 1
        plain = [s for s in SCENES if not s.night and s.bank is None]
        batches = [plain[i:i + wide] for i in range(0, len(plain), wide)] + [[s] for s in SCENES if s.night]
        for i, b in enumerate(batches):
            if i * wide >= 6 and not self.no_modes() and not self.no_words():
                break
            self.play(b)
        self.play([self.day()])
        if self.no_modes() or self.no_words():
            self.play([DARK])
        self.acts()
        for salt in (1, 2):
            if not self.no_modes():
                break
            for b in batches:
                if self.no_modes():
                    self.play(b, salt)
        for name in self.no_modes() + self.no_words():
            self.reach(name)
        return self

    # -- the kind's own way to it
    def reach(self, name, done=None, slots=1):
        """REACH[name] on a rested woman for up to 90 real seconds: True when it came."""
        r = self.r
        fn = r.reach.get(name)
        if fn is None:
            return False
        if done is None:
            def done(bed, her):                                 # (all that goes by that name: a mode, a word, an fx)
                want = [bool((self.modes.get(name) or {}).get("own"))] if name in self.modes_want else []
                want += [not self.words_done(name)] if name in self.rows else []
                return all(want) if want else name in self.fx
        ctx = K.Ctx(r.kind, r.seed + zlib.crc32(name.encode()) % 100000, reach=r.reach)
        bed = ctx.bed().equip()
        her = bed.put("rested") if r.k.holds or r.k.passage else None
        hers = [her] if her is not None else []
        for t in range(90):
            fn(bed, her, float(t))
            for h in list(bed.women.values()):
                if h not in hers:
                    hers.append(h)
            if done(bed, her):
                self.reached[name] = t
                return True
            for _dt in bed._walk(1.0, step=1.0, every=5.0):
                self.watch(bed, hers, "REACH[%r]" % name, t)
            if done(bed, her):
                self.reached[name] = t + 1
                return True
        return False

    # -- the player's hand
    def declared(self, bed):
        """The player's verbs of the panel: {verb: class}."""
        k, C = P.kind_of(bed.dev, bed.H, bed.hive)
        return {v: c for v, c in C.classes.items() if c in KS.VERB_CLASSES and c != KS.HIVE_VERB and v not in P.HIVE_LEVERS}

    def acts(self):
        """Every declared verb of the player's in every state of the machine: offered and done, or refused with nothing changed."""
        if self.acted:
            return
        self.acted = True
        r = self.r
        for name, make, slot in states(r):
            bed = make()
            if bed is None:
                continue
            seqs = self.try_state(bed, name, slot)
            for sq in seqs:                             # (a sequence's later steps open only after its first)
                got = {}
                t = bed.twin()
                her = t.women.get(t.dev["occ"][slot]) if slot is not None else None
                if sq.on == "slot":
                    if her is None:
                        continue
                    if sq.cls == "release":
                        t.release(her, did=got)
                    else:
                        t.sequence(sq.s, slot, did=got)
                else:
                    t.sequence(sq.s, None, did=got)
                for v, did in got.items():
                    e = self.verbs.setdefault(v, {"in": [], "did": None, "what": []})
                    e["in"].append("%s, in the sequence %s" % (name, sq.s))
                    if e["did"] is None or (did and not e["did"]):
                        e["did"], e["what"] = did, ["a step of %s" % sq.s]
                self.watch(t, list(t.women.values()), "%s: %s" % (name, sq.s), 0)
        for v in self.declared(r.ctx("probe").bed(nominal=False)):
            if v in self.verbs and self.verbs[v]["did"]:
                continue
            key = "verb:" + v
            if key in r.reach:
                hit = {}

                def there(bed, her, v=v, hit=hit):
                    s = her.slot if her is not None else None
                    pan = bed.panel(s)
                    ok = pan.find(v, s) is not None
                    pan.close()
                    if ok:
                        a = bed.state()
                        hit["did"] = bed.act(v, s)
                        hit["what"] = effects(bed.diff(a))[:4]
                    return ok
                if self.reach(key, there):
                    self.verbs[v] = {"in": ["REACH"], "did": hit.get("did"), "what": hit.get("what") or []}

    def try_state(self, bed, name, slot):
        """One state: every verb of the panel there."""
        r = self.r
        k, C = P.kind_of(bed.dev, bed.H, bed.hive)
        verbs = self.declared(bed)
        off = bed.offers(slot)
        there = {}
        for (v, place), ao in off.items():
            there.setdefault(v, []).append((place, ao))
        pan = bed.panel(slot)
        a = bed.state()
        tabs = pan.tabs
        for v in sorted(verbs):
            if v in there:
                continue
            place = slot if v in C.verbs and C.verbs[v].on == "slot" else None
            did = pan.raw(v, place)
            if did:
                self.wrong.append("%s: %s is not offered, and was done all the same" % (name, v))
            elif len(tabs) > 1 and v == sorted(verbs)[0]:
                pan.focus(slot, tabs[-1])
        off_changed = bed.diff(a)
        if off_changed:
            self.wrong.append("%s: refused verbs changed %s" % (name, off_changed[:4]))
        pan.close()
        for v, places in sorted(there.items()):
            e = self.verbs.setdefault(v, {"in": [], "did": None, "what": []})
            e["in"].append(name)
            if e["did"] and e["what"]:
                continue
            place, ao = places[0]
            args = [None]
            if ao.kind == "dials":
                args = [[p, round(x[0], 4)] for p, x in sorted(ao.data.items())]
            for arg in args:
                t = bed.twin()
                b, n_ev, n_fx = t.state(), len(t.events), len(t.sent)
                m0, g0 = dict(P.MONOTONE), guarded()
                got = t.act(v, place, arg)
                what = effects(t.diff(b))
                hers = list(t.women.values())
                for i, _dt in enumerate(t._walk(3.0, step=1.0, every=1.0)):
                    self.watch(t, hers, "%s: %s" % (name, v), i)
                what += ["she hears %r" % (w,) for _t, _n, w in t.events[n_ev:] if isinstance(w, tuple)]
                what += ["fx %s" % m.get("kind") for m in t.sent[n_fx:] if isinstance(m, dict) and m.get("t") == "fx" and
                         m.get("kind") not in FRAMEWORK_FX]
                back = new_in(dict(P.MONOTONE), m0) or new_in(guarded(), g0)
                if back:
                    self.wrong.append("%s: %s%s was put back by the guard (%s)" % (name, v, "" if arg is None else " " + str(arg[0]), back))
                if arg is not None and (not got or not what):
                    self.wrong.append("%s: the dial %s did nothing (%s)" % (name, arg[0], got))
                if e["did"] is None or (got and what and not (e["did"] and e["what"])):
                    e["did"], e["what"] = got, what[:4]
        return [sq for sq in C.seqs.values() if (sq.on != "slot" or slot is not None) and
                any(st.v and not st.auto and not (self.verbs.get(st.v) or {}).get("did") for st in sq.steps)]


def stage(r):
    if "stage" not in r.memo:
        r.memo["stage"] = Stage(r)
        r.memo["stage"].build()
    return r.memo["stage"]


def acts_of(r):
    """The player's hand alone, when nothing asked for the scenes."""
    if "stage" in r.memo:
        return r.memo["stage"]
    st = r.memo.setdefault("acts", Stage(r))
    st.acts()
    return st


def states(r):
    """The states a panel is opened in: (name, a maker of the bed, the place looked at)."""
    ctx = r.ctx("U6")
    holds = r.k.holds
    lies_in = holds or r.k.passage

    def plain():
        return ctx.bed().equip()

    def held(who="rested", n=1, out=False, secs=5.0):
        def make():
            b = plain()
            try:
                b.fill(who, n, out)
            except K.Refused:
                return None
            b.run(secs)
            return b if any(b.dev["occ"]) else None
        return make

    def marked(what, into=True):
        def make():
            b = held()() if into and holds else plain()
            if b is None:
                return None
            dev = b.dev
            if what in ("stop", "jam"):
                if not b.effect(what) and not (dev.get("jam") or not ECO.running(dev)):
                    return None
            elif what == "fault":
                dev["fault"] = True
                dev["fault_t"] = b.now
            elif what == "broken":
                dev["broken"] = True
                dev["broken_t"] = b.now
            elif what == "dark":
                b.band("failed")
            ECO.invalidate(b.hive)
            b.run(2.0)
            return b
        return make
    yield "empty", plain, None
    if holds:
        yield "a woman in it", held(), 0
        yield "a worn woman in it", held("worst"), 0
        yield "a woman out of the world", held(out=True), 0
        if int(r.k.slots or 1) > 1:
            yield "every place taken", held(n=None), 0
    yield "stopped", marked("stop"), 0 if holds else None
    yield "jammed", marked("jam"), 0 if holds else None
    yield "with a fault", marked("fault"), 0 if holds else None
    yield "broken", marked("broken", into=False), None
    yield "in the dark", marked("dark", into=False), None
    if not lies_in:
        return


# ====================================================================== U4 the words
def u4(r):
    if not r.k.holds and not r.k.passage:
        return r.skip("it holds nobody: no word of it reaches anyone")
    s = stage(r)
    if not s.rows:
        return r.skip("no word of its own: %s" % ("its module sends none of captive_mind.EVENTS" if r.v1_mind else "mind.events is empty"))
    for w in sorted(s.rows):
        left = s.words_done(w)
        got = s.words.get(w)
        what = sorted(s.did.get(w, ()))
        if not left:
            r.ok(True, "%r reached her %d times (first in %s): %s" % (w, got[0], got[1], ", ".join(what) or "a line, and no more by its row"))
            continue
        if got:
            r.fail("%r reached her %d times (first in %s), but not %s: its row is %r" % (w, got[0], got[1], ", ".join(left), s.rows[w][:4]))
        elif r.old:
            r.skip("%r never came in the generic scenes (an old kind: test_hollow_captive_mind.py brings it on)" % w)
        else:
            r.fail("%r of mind.events never reached anyone in %d scenes%s" % (
                w, len(s.played), "" if w not in r.reach else ", nor in 90 s of REACH[%r]" % w))
    stray = sorted(w for w in s.words if w not in s.rows and w not in CM.EVENTS and w not in ("phrase", "tap"))
    if r.v1_mind:
        stray = [w for w in stray if w not in r.words_of_module()]
    r.ok(not stray, "every word it sends is in the table" if not stray else
         "it sends %s, which mind.events does not have: her mind passes over them" % ", ".join(repr(w) for w in stray))


# ====================================================================== MIND its mind and its words as they are written
def mind_(r):
    from kinds import _mind
    _mind.check(r)


# ====================================================================== U-M the modes
def um(r):
    if not r.k.holds and not r.k.passage:
        return r.skip("it holds nobody")
    s = stage(r)
    if not s.modes_want:
        return r.skip("no modes of its own")
    missing = s.no_modes()
    if r.old and missing:
        r.skip("%s: not reached by the generic scenes (an old kind: test_hollow_captive_mind.py sec_modes)" % ", ".join(missing))
        missing = []
    r.ok(not missing, "each of its %d modes is reached by her own scores: %s" % (len(s.modes_want), ", ".join(
        "%s (%s)" % (m, s.modes[m]["where"]) for m in s.modes_want if m in s.modes)) if not missing else
        "never reached by her own scores in %d scenes: %s%s" % (len(s.played), ", ".join(missing), "" if not [m for m in missing if m in s.modes]
                                                               else " (%s only forced by an event)" % [m for m in missing if m in s.modes]))
    undoc = sorted({"%s as %r" % (m, h) for m, e in s.modes.items() for h in e["hm"] if h not in KS.DOC_MODES})
    r.ok(not undoc, "every mode is shown as one of the documented hold.m" if not undoc else "the snapshot shows %s" % undoc)
    CL = __import__("sentient.hollow.captive_lines", fromlist=["LINES"]).LINES
    mute = []
    for m in s.modes_want:
        words = CM.WORDS.get((r.kind, m)) or CM.PLAIN_WORDS.get(m)
        spec = CM._spec(r.kind, m)
        key = CM._mode_key(r.kind, m)
        keys = key if isinstance(key, (tuple, list)) else (key,)
        line = any(k2 in CL for k2 in keys)
        if not words:
            mute.append("%s has no words for the panel" % m)
        if spec[3] and not line:
            mute.append("%s speaks and has no lines (%s)" % (m, "/".join(str(k2) for k2 in keys)))
    r.ok(not mute, "every mode has its words, and its lines where she speaks" if not mute else "; ".join(mute))


# ====================================================================== U7 what the browser is told of her
def u7(r):
    if not r.k.holds and not r.k.passage:
        return r.skip("it holds nobody")
    s = stage(r)
    own = sorted(s.snaps, key=len)
    if not own:
        return r.skip("nobody was held long enough to be looked at")
    r.ok(len(own) == 1, "snap gives the same keys in every mode and state: %s" % (list(own[0]) or "none of its own") if len(own) == 1 else
         "snap gives %s in %s, but %s in %s" % (list(own[0]), s.snaps[own[0]], list(own[-1]), s.snaps[own[-1]]))
    clash = sorted(set(x for ks in own for x in ks) & set(K.FRAMEWORK_SNAP))
    r.ok(not clash and not s.odd, "none of them is the framework's, all finite and small" if not clash and not s.odd else
         "it writes over the framework's %s" % clash if clash else "; ".join(s.odd[:3]))
    if not r.k.holds:
        return
    ctx = r.ctx()
    bed = ctx.bed()
    her = bed.put("rested")
    bed.run(10.0)
    slot = her.slot

    def said():
        n = her.n
        sm = her.sm
        out = {"vitals": r.k.vitals(bed.H, bed.dev, slot, n, sm) or {}}
        fn = getattr(r.k, "vals", None)
        if callable(fn):
            out["vals"] = fn(bed.H, bed.hive, bed.dev, slot, n, sm) or {}
            out["vals of nobody"] = fn(bed.H, bed.hive, bed.dev, None, None, None) or {}
        return out
    one = said()
    bed.leave(her)
    two = said()
    for what in one:
        a, b = one[what], two[what]
        if what == "vals of nobody":
            a, b = one["vals"], one[what]
        diff = sorted(set(a) ^ set(b))
        r.must(not diff, "%s: the same %d keys %s" % (what, len(a), "for an empty focus" if what == "vals of nobody" else "in the world and out of it")
               if not diff else "%s: %s only %s" % (what, diff, "with someone in focus" if what == "vals of nobody" else "in the world or only out of it"),
               "its v1 vitals say what they can read")
        try:
            json.dumps(a, allow_nan=False)
        except (TypeError, ValueError) as e:
            r.fail("%s: not plain finite JSON: %s" % (what, e))


# ====================================================================== U6 the player's hand
def u6(r):
    s = acts_of(r) if "stage" not in r.memo else stage(r)
    bed = r.ctx().bed(nominal=False)
    verbs = s.declared(bed)
    k, C = P.kind_of(bed.dev, bed.H, bed.hive)
    for v, cls in sorted(verbs.items(), key=lambda x: (x[1], x[0])):
        e = s.verbs.get(v)
        if e is None:
            text = "%s (%s) is declared and offered in no state%s" % (v, cls, "" if "verb:" + v not in r.reach else ", nor in 90 s of its REACH")
            r.must(False, text, "its v1 actions say when")
        elif not e["did"]:
            r.fail("%s (%s) is offered (%s) and refused: %s" % (v, cls, e["in"][0], e["did"]))
        else:
            r.ok(bool(e["what"]), "%s (%s) is offered in %d states (%s) and does what it says: %s" % (v, cls, len(e["in"]), e["in"][0], "; ".join(
                e["what"][:3])) if e["what"] else "%s (%s) is offered (%s), answered, and changes nothing but its record" % (v, cls, e["in"][0]))
    r.ok(not s.wrong, "a verb that is not offered is refused, and changes nothing" if not s.wrong else "; ".join(s.wrong[:4]))
    # junk, and the hive's own levers
    slot = None
    for name, make, slot in states(r):
        if name in ("a woman in it", "stopped"):
            bed = make()
            if bed is None:
                continue
            a = bed.state()
            pan = bed.panel(slot)
            bad = []
            for v in JUNK_VERBS + tuple(P.HIVE_LEVERS) + ("free ", "FREE", "h" * 300, None, 7, ["free"]):
                if isinstance(v, str) and v in verbs:
                    continue
                for place in (slot, None, 99, -1, "0"):
                    if pan.raw(v, place):
                        bad.append("%r at %r was done" % (v, place))
            for v in sorted(verbs):
                for arg in (float("nan"), "x" * 500, {"a": 1}, [None] * 50, -1e18, True):
                    got = pan.raw(v, slot, arg)
                    if got and v not in ("free",) and got.code != "holding":
                        bad.append("%s took %r for an argument" % (v, arg if not isinstance(arg, (str, list)) else type(arg).__name__))
                    if got:
                        a = bed.state()
            ch = bed.diff(a)
            r.ok(not bad and not ch, "%s: %d junk verbs and the hive's own levers are refused, and nothing changes" % (
                name, len(JUNK_VERBS) + len(P.HIVE_LEVERS)) if not bad and not ch else "%s: %s %s" % (name, "; ".join(bad[:4]), ch[:4]))
            pan.close()
    # its settings
    bed = r.ctx().bed(nominal=False)
    pan = bed.panel(None)
    a = bed.state()
    keys = list(getattr(C, "cos_keys", ()) or ())
    for junk in (None, float("nan"), "x" * 2000, [], {}, 1e300, -1e300, True, "#zzzzzz", b"\x00"):
        pan._send({"t": "hdev_cfg", "pos": list(bed.dev["a"]), "cfg": {x: junk for x in keys + ["nothing_like_it", "on", "st"]}})
    pan._send({"t": "hdev_cfg", "pos": list(bed.dev["a"]), "cfg": "junk"})
    cfg = bed.dev.get("cfg") or {}
    ch = bed.diff(a)
    try:
        good = json.loads(json.dumps(cfg, allow_nan=False)) == cfg and not (set(cfg) - set(keys))
    except (TypeError, ValueError):
        good = False
    r.ok(good and not ch, "its %d settings survive junk, and move nothing but the look" % len(keys) if good and not ch else
         "after junk settings: %s, changed %s" % (str(cfg)[:200], ch[:4]))
    pan.close()


# ====================================================================== U5 what it makes, and what it shows
def u5(r):
    s = stage(r) if r.k.holds or r.k.passage else acts_of(r)
    makes = [x for x in (r.f("makes") or {}) if x in KS.STOCKS]
    for res in makes:
        if not puts_out(r):
            r.skip("%s: an old kind hands its goods on in its own way (logistics.put: WP-21)" % res)
            continue
        if res in ECO.HIVE_COUNTERS:
            continue
        bed = well_stocked(r.ctx().bed(mind=False))
        bed.fill("rested")
        for _ in range(48):                 # (until there is one whole unit, or two game days)
            bed.run(GH, scale=5.0, every=10.0)
            tend(bed, post=False)
            if bed.gained(res) >= 1.0:
                break
            for w in bed.women.values():
                if not w.held and w.n is not None:
                    bed.try_put(w)
        made = bed.gained(res)
        if made <= 0 and not float((r.f("makes") or {}).get(res) or 0.0):
            r.skip("%s: its row's rate is 0.0 - it comes by the event, and two game days brought none (its own checks count it)" % res)
            continue
        cap = (r.f("tray") or {}).get(res)
        tray = bed.tray(res)
        key = LG.ITEM_OF.get(res, (None, 1.0))[0]
        r.ok(made > 0, "it makes %s: %.3f in %.0f game hours" % (res, made, (bed.now - bed.t0) / GH))
        if made <= 0:
            continue
        r.ok(cap is None or tray <= cap + 1e-6, "its tray holds %.3f of %s (at most %s)" % (tray, res, cap))
        if key is not None:
            r.ok(I.get(key) is not None or key in blocks(), "%s goes out as %r, a thing of the game" % (res, key))
        before = bed.goods(res)
        inbank = float(ECO.stock_of(bed.hive, res))
        bed.away()
        bed.carry(3.0)
        after = bed.goods(res)
        r.ok(near(before, after, 1e-6 + 1e-6 * before), "and nothing of it is lost or made on the way home: %.4f before, %.4f after; the bank %.3f -> %.3f" % (
            before, after, inbank, float(ECO.stock_of(bed.hive, res))))
        if "stock:" + res not in bed.holds:
            came = after - bed._goods0.get(res, 0.0) - float(LG.pipeline(bed.hive).get(res, 0.0) or 0.0) - bed.racked(res) - bed.tally.get(("lost", res), 0.0)
            r.ok(near(bed.made(res), came, ROUNDED + 1e-3 * came), "the ledger counts %.4f of it made, and %.4f came home" % (bed.made(res), came))
        whole = int(tray + 1e-9)
        if cap and whole:
            r.ok(float(ECO.stock_of(bed.hive, res)) >= inbank + whole - 1e-6 or bed.goods(res) - bed.tray(res) >= whole,
                 "the %d whole units of its tray have left it" % whole)
    fx_names = sorted(c for c in r.words_of_module() if re.fullmatch(r"hollow_[a-z0-9_]+", c) and I.get(c) is None and c not in blocks())
    fx_names = [c for c in fx_names if c not in FRAMEWORK_FX]
    if not fx_names:
        return r.skip("its module names no fx of its own") if not makes else None
    for name in fx_names:
        if name not in s.fx and name in r.reach:
            s.reach(name, lambda bed, her: name in s.fx)
        if name in s.fx:
            r.ok(True, "fx %s is sent (%s)" % (name, s.fx[name]))
        else:
            r.must(False, "fx %s is named in its module and never sent in %d scenes%s" % (name, len(s.played), "" if name not in r.reach
                                                                                     else ", nor in 90 s of its REACH"), "its own suite brings it on")
    lost = [name for name in fx_names if name not in browser_words()]
    r.must(not lost, "the browser knows each of them" if not lost else "no file under web/js names %s: nobody will see it" % ", ".join(lost),
           "v1's client never drew it")


ROUNDED = 0.002                                         # (a bank keeps four places, the count of what was made all of them: two days of beats)
FRAMEWORK_FX = ("hollow_hold", "hollow_free", "hollow_strip", "hollow_crown", "hollow_hold_noise")
_WEB = []
_BLOCKS = []


def browser_words():
    """Every word that stands in quotes in the client's code."""
    if not _WEB:
        out = set()
        for base, _dirs, names in os.walk(os.path.join(ROOT, "web", "js")):
            for name in names:
                if name.endswith(".js"):
                    with open(os.path.join(base, name), encoding="utf-8") as f:
                        out |= set(re.findall(r"\bhollow_[a-z0-9_]+\b", f.read()))
        _WEB.append(out)
    return _WEB[0]


def blocks():
    if not _BLOCKS:
        from sentient.world import blocks as B
        _BLOCKS.append({k for k in getattr(B, "BY_NAME", {}) or {}} or {b.get("name") for b in getattr(B, "BLOCKS", ()) if isinstance(b, dict)})
    return _BLOCKS[0]


# ====================================================================== U-E what it makes and what it eats
# (what keeps a woman as fit as she came, whatever the machine takes: a rate is the row's for a rested one at peace, ungraded -
#  or for the one the kind's file makes of her: REACH["U-E"])
FIT = dict(energy=0.95, hunger=0.15, thirst=0.15, nausea=0.0, temp=37.0, blood_loss=0.0, strain=0.0, hoarse=0.0, plasma=0.0, bone=1.0,
           fear=0.0, anxiety=0.0, anger=0.0, sadness=0.0)
OWN_FORMULA = ("rhythm", "flow", "temper", "nerve")     # (lines the settle reads from who is there, not from the row's number)
INTEGRATED = ("power", "heat")                          # (amounts a game hour: added up here as the settle reads them)


def amount(bed, res, acc):
    if res in INTEGRATED:
        return acc.get(res, 0.0)
    if res in KS.STOCKS:
        return bed.gained(res)
    return bed.made(res) if res in ECO.STORED else bed.learned(res)


def as_its_row_means(r, bed):
    """REACH["U-E"], asked for every woman in the machine: the one, or the two together, whom the row's rate is about (the two of a
    beam who know each other).  t: the clock seconds since she was put in."""
    fn = r.reach.get("U-E")
    if fn is None:
        return
    came = bed.__dict__.setdefault("came", {})
    for w in list(bed.women.values()):
        if w.held:
            fn(bed, w, bed.now - came.setdefault(w.nid, bed.now))
        else:
            came.pop(w.nid, None)


def tend(bed, every=0.1, post=True):
    """The hive's own do what is to be done at the machine (the flasks cut, the trough filled), and the belts take what lies in its
    tray (post): one nobody tends stands still.  What their materials were is kept in bed.chored."""
    if bed.now < getattr(bed, "_tended", 0.0):
        return
    bed._tended = bed.now + every * GH
    if not hasattr(bed, "chored"):
        bed.chored = {}
    if post:
        bed.H.logi.beat(bed.hive, bed.now)
    for job in bed.open_chores():
        spec = bed.chores()[job]
        if job in ("repair", "regrow") or str(spec.get("claim") or "dev").startswith("hive"):
            continue
        try:
            if bed.do(job):
                for res, n in spec["needs"].items():
                    bed.chored[res] = bed.chored.get(res, 0.0) + float(n)
        except NotImplementedError:
            pass


def well_stocked(bed):
    """What the machine's chores need is in the bank too (nominal() sees to what it eats)."""
    for spec in bed.chores().values():
        for res in spec["needs"]:
            if res in KS.STOCKS and "stock:" + res not in bed.holds and res not in (KS.field(bed.kind, "makes", 2) or {}):
                bed.stock(res, max(4.0, 0.6 * K._cap(bed.hive, res)))
    return bed


def share_due(r, bed, res):
    """How much of the row's rate is due now: 1, or what RATE = {res: fn(bed)} of the kind's file says - the design gives the number
    times something of the hive ("0.125 lumen x flow")."""
    f = (getattr(r.mod, "RATE", None) or {}).get(res)
    return 1.0 if f is None else max(0.0, float(f(bed)))


def works(r, bed, gh, want, scale=1.0, acc=None, look=None):
    """gh game hours with every place kept full of fit women and the machine tended: [(game hours, {res: amount so far})], a row
    a step (look(): called at each).  Of a rate the design scales (share_due) what came is counted over the share that was due: a
    machine that gives what is due reads the row's number."""
    acc = {} if acc is None else acc
    scaled = [x for x in want if x in (getattr(r.mod, "RATE", None) or {})]

    def count():
        now = {x: amount(bed, x, acc) for x in want}
        for x in scaled:
            was = acc.setdefault("due:" + x, [now[x], now[x]])                  # [what came so far, that over its share]
            was[:] = now[x], was[1] + (now[x] - was[0]) / max(1e-6, share_due(r, bed, x))
            now[x] = was[1]
        return now
    out, t0 = [(0.0, count())], bed.now
    for dt in bed._walk(gh * GH, scale=scale, step=max(0.5, 0.5 * scale), every=max(1.0, 0.5 * scale)):
        for w in list(bed.women.values()):
            if not w.held and w.alive:
                bed.try_put(w, **FIT)
        as_its_row_means(r, bed)
        tend(bed)
        if look is not None:
            look()
        if "power" in want:
            acc["power"] = acc.get("power", 0.0) + ECO.power_of(bed.H, bed.hive, bed.dev) * dt / GH
        if "heat" in want:
            acc["heat"] = acc.get("heat", 0.0) + float(bed.eco.get("heat_made") or 0.0) * dt / GH
        out.append(((bed.now - t0) / GH, count()))
    return out


def rate_in(track, res):
    """(what was made a game hour, "" or how the pieces came).  A thing made by the piece: the pieces after the first over the
    time from the first to the last; None while there are fewer than three."""
    steps = [(t, y[res] - y0[res]) for (t0, y0), (t, y) in zip(track, track[1:]) if y[res] - y0[res] > 1e-9]
    span = track[-1][0] - track[0][0]
    if not steps:
        return 0.0, "nothing"
    if len(steps) >= 0.4 * (len(track) - 1):
        return (track[-1][1][res] - track[0][1][res]) / span, ""
    if len(steps) < 3:
        return None, "%d piece%s of %.3g" % (len(steps), "" if len(steps) == 1 else "s", steps[0][1])
    return sum(d for _, d in steps[1:]) / (steps[-1][0] - steps[0][0]), "by the piece, %d of %.3g" % (len(steps), steps[0][1])


def full_of_fit(r, tag, **kw):
    """A bed with every place full of fit women who stay fit, and the lines the kind itself makes held at nominal like the
    others (how it fares on its own warmth or its own calm is another question)."""
    bed = well_stocked(r.ctx(tag).bed(mind=False, **kw))
    bed.fill("rested")
    for w in bed.women.values():
        w.pin(**FIT)
    as_its_row_means(r, bed)
    for x in r.f("makes") or {}:
        if x in ECO.INSTANT:
            bed.line(x, K.NOMINAL[x])
    bed.run(2.0)                                            # (the first beat, which finds her there, before anything is counted)
    return bed


def rates(r, want, setup=None):
    """{res: (rate, how)} of a full machine of fit women, its first hour - or, for what starts slowly or comes by the piece, the
    hours after it.  want: {res: the rate looked for}."""
    bed = full_of_fit(r, "rates")
    if setup is not None:
        setup(bed)
    acc, out, whole = {}, {}, []
    left = dict(want)
    for gh, scale in windows(r):
        track = works(r, bed, gh, want, scale, acc)
        t0, later = whole[-1][0] if whole else 0.0, bool(whole)
        whole += [(t0 + t, y) for t, y in track[1 if later else 0:]]
        for res in list(left):
            for part, t in ((track, "%.3g h" % gh), (whole, "%.3g h" % whole[-1][0])):
                got = rate_in(part, res)
                if later and got[0] is not None:
                    got = got[0], ", ".join(x for x in (got[1], "over " + t) if x)
                if res not in out or got[0] is not None:
                    out[res] = got
                if got[0] is not None and near(got[0], left[res], 0.02 * left[res] + 1e-9):
                    left.pop(res)
                    break
        if not left or not any(v > 0 for v in left.values()):
            break
    return out, bed


def own_units(bed, res):
    """How many hands the kind itself says are at work for a resource now (Kind.eco_units); None when it leaves that to the
    ledger (then: who is in it)."""
    f = getattr(bed.k, "eco_units", None)
    if f is None:
        return None
    try:
        v = f(bed.hive, bed.dev, res, ECO.occ_of(bed.H, bed.dev).get(bed.dev["id"]) or [])
    except Exception:                                       # (errors.note has it already where the ledger asked)
        return None
    return float(v) if num(v) else None


def hands(r, bed, res, units):
    """(how many times the row's rate a full machine's is, that in words): once a place - or once for the whole of it, where the
    kind's own eco_units counts a full machine as one (a string, a beam, a harness)."""
    said = own_units(bed, res)
    if units > 1 and said is not None and near(said, 1.0, 0.02):
        return 1, "the whole of it: its eco_units"
    return units, "a place" if r.k.holds else "it runs"


def windows(r):
    """How long a machine's making is looked at: [(game hours, scale)], one after the other until the rate is the row's.  An
    hour; then - for one that starts slowly, rests between two draws or gives by the piece - to the end of a woman's session,
    six hours, thirty."""
    cap = (r.f("session") or {}).get("cap_h")
    more = [6.0, 30.0]
    if num(cap) and 1.5 < cap <= 30.0:
        more = [cap - 1.0] + [x for x in more if x > cap]
    return [(1.0, 1.0)] + [(x, 5.0 if x <= 8.0 else 20.0) for x in more]


def ue(r):
    sp = r.sp
    makes = {x: float(v) for x, v in (r.f("makes") or {}).items() if x != "_how" and num(v)}
    eats = {x: float(v) for x, v in (r.f("eats") or {}).items() if num(v)}
    if not makes and not eats:
        return r.skip("its row makes nothing and eats nothing")
    units = max(1, len(r.ctx().bed(nominal=False).fill("rested")))
    # -- what it makes
    want, lines, odd = {}, [], []
    for res, v in sorted(makes.items()):
        if v == 0.0:
            odd.append(res)
        elif res in KS.STOCKS and not puts_out(r):
            r.skip("%s: an old kind hands its goods on in its own way (logistics.put: WP-21)" % res)
        elif res in KS.STOCKS or res in ECO.STORED or res in INTEGRATED or (res in ECO.STUDY0 and res not in KS.STOCKS):
            want[res] = v * units
        elif res in ECO.LINE0:
            lines.append(res)
        else:
            odd.append(res)
    steady = {}
    if want:
        full = full_of_fit(r, "rates")
        times = {res: hands(r, full, res, units) for res in want}
        want = {res: makes[res] * times[res][0] for res in want}
        got, bed = rates(r, want)
        for res, e in sorted(want.items()):
            g, how = got[res]
            (u, of), said = times[res], own_units(bed, res)
            text = "%s: %s a game hour%s; the row says %.4g x %d (%s)%s" % (
                res, "%.4g" % g if g is not None else "too few pieces to tell (%s)" % how, " (%s)" % how if how and g else "", makes[res], u, of,
                "" if res not in (getattr(r.mod, "RATE", None) or {}) else ", counted over the share its RATE says is due (%.3g now)" % share_due(r, bed, res))
            good = g is not None and near(g, e, 0.02 * e + 1e-9)
            r.ok(good, text if good else text + ": off by %s, allowed 2 %%; economy.made reads %.4g now%s%s" % (
                "%+.1f %%" % (100.0 * (g - e) / e) if g is not None else "?", ECO.made(bed.H, bed.hive, bed.dev, res, 1.0),
                "" if said is None else ", its eco_units %.3g" % said,
                "" if "U-E" in r.reach else " (a rate for another woman than a rested one at peace: make her so in REACH['U-E'])"))
            if good:
                steady[res] = e
    for res in lines:
        made_line(r, res, makes[res], units)
    if odd:
        records_made(r, odd)
    power_bands(r, {x: v for x, v in steady.items() if x not in INTEGRATED})
    what_it_eats(r, eats, units, {x: v for x, v in steady.items() if x not in INTEGRATED})


def made_line(r, res, v, units):
    """An instant line the kind makes: at its rate x its units (the settle's sum), by the settle's own formula from who is in it, or
    only while an event of it lasts."""
    bed = r.ctx("lines").bed(mind=False)
    bed.fill("rested")
    for w in bed.women.values():
        w.pin(**FIT)
    as_its_row_means(r, bed)
    top = (lambda: max(bed.eco["line"][res]) if isinstance(bed.eco["line"][res], list) else bed.eco["line"][res])
    said = []
    works(r, bed, 6.0, {}, 5.0, look=lambda: said.append(own_units(bed, res)))
    full = float(top())
    if res not in OWN_FORMULA:
        u, of = hands(r, bed, res, units)
        e = min(1.0, v * u)
        if e > 0.0 and all(x == 0.0 for x in said):
            return line_by_event(r, bed, res, v, units, top)
        return r.ok(near(full, e, 0.02 * e + 0.003), "%s stands at %.3f; the row says %.4g x %d (%s), at most 1%s" % (
            res, full, v, u, of, "" if said[-1] is None else "; its eco_units says %.3g" % said[-1]))
    if res == "temper":
        bed.hive["alarm"] = 1.0
        bed.run(6 * GH, scale=5.0)
        return r.ok(top() > full + 0.05, "temper follows the hive's alarm: %.2f calm, %.2f at alarm 1 (the settle's formula, not the row's number)" % (
            full, top()))
    for w in list(bed.women.values()):
        w.unpin()
        bed.let_out(w)
        bed._to_record(w)
    bed.run(8 * GH, scale=5.0, every=5.0)
    empty = float(top())
    r.ok(full > empty + 0.05, "%s stands at %.2f with its places full and at %.2f empty (the settle's formula, not the row's number)" % (
        res, full, empty))


def line_by_event(r, bed, res, v, units, top):
    """A line made only while an event lasts (the kind's eco_units is 0 between two): the event brought on by the kind's file, and the
    line followed for ten minutes of it - toward the row's number while its eco_units says that it works, away from it after, as
    slowly as the settle moves it."""
    key, e = "line:" + res, min(1.0, v * units)
    fn = r.reach.get(key)
    if fn is None:
        return r.fail("%s: the row says %.4g, and its eco_units was 0 through six game hours: made by an event, then - REACH[%r] in "
                      "tests/kinds/%s.py says how to bring it on" % (res, e, key, r.kind))
    tau = float(ECO.TAU.get(res, 60.0))
    like = peak = best = float(top())
    lasted, base = 0.0, like
    for t in range(600):
        her = next((w for w in bed.women.values() if w.held), None)
        fn(bed, her, float(t))
        on = (own_units(bed, res) or 0.0) > 0.0
        if on:
            u, of = hands(r, bed, res, units)               # (of the whole machine, or of each at work in it: said while it works)
            e = min(1.0, v * u)
        bed.run(1.0, every=1.0)
        on = on and (own_units(bed, res) or 0.0) > 0.0
        like += ((e if on else 0.0) - like) * (1.0 - math.exp(-1.0 / tau))
        lasted += on
        peak, best = max(peak, float(top())), max(best, like)
        if lasted and not on and like < 0.5 * best:
            break
    if not lasted:
        return r.fail("%s: its eco_units stayed 0 through 600 s of REACH[%r]" % (res, key))
    r.ok(near(peak, best, 0.05 * best + 0.003) and peak > base + 0.01, "%s rose from %.3f to %.3f in the %d s that its event worked; the row's %.4g x %d (%s) gives "
         "%.3f in that time (it settles in %.0f s)" % (res, base, peak, lasted, v, u, of, best, tau))


def records_made(r, names):
    """What is no amount (a census band, a known town, a voice) or comes by the event: something of that name is new in the
    hive's records after the day of it - else the kind's own checks have to count it."""
    bed = r.ctx("records").bed()
    a = bed.state()
    bed.fill("rested")
    bed.run(2 * GH, scale=1.0)
    ch = bed.diff(a)
    seen, not_ = [], []
    for res in names:
        hit = [c for c in ch if re.search(r"(^|[.\[])%s([.\[\] ]|$)" % re.escape(res), c.split(" ")[0] + " ")]
        if hit or bed.learned(res) > 0 or (res in KS.STOCKS and bed.gained(res) > 0):
            seen.append(res)
        else:
            not_.append(res)
    if seen:
        r.ok(True, "of what comes by the event it made %s within two hours" % ", ".join(seen))
    if not_:
        r.skip("%s: comes by the event, not at a rate; two hours brought none (the kind's own checks count it)" % ", ".join(not_))


def power_bands(r, steady):
    """What its deck's power does to it: x 0.75 in DIM, nothing in SHED for a kind that sheds, nothing at all for one that
    needs none, everything for a care kind."""
    if not steady:
        return
    care, powered = bool(r.sp["care"]), ECO.powered(r.sp)
    es = ECO.eff_shed(r.ctx().bed(nominal=False).hive, r.sp) if powered else None
    for band in ("dim", "shed"):
        f = 1.0 if care or not powered else (0.0 if band == "shed" and es is not None and es <= 2 else K.BAND_MID[band] / 0.6)
        want = {x: v * f for x, v in steady.items()}
        got, _bed = rates(r, want, lambda bed: bed.band(band))
        bad = ["%s %s a game hour, wanted %.4g (x %.3g)" % (x, "%.4g" % got[x][0] if got[x][0] is not None else got[x][1], e, f)
               for x, e in sorted(want.items()) if got[x][0] is None or not near(got[x][0], e, max(0.03 * steady[x], 1e-9))]
        why = "it needs no power" if not powered else "care is fed first" if care else "it sheds at %s" % es if f == 0.0 else "the bank over 0.6"
        r.ok(not bad, "on a %s deck it makes x %.3g (%s): %s" % (band.upper(), f, why, ", ".join(
            "%s %.4g" % (x, got[x][0] or 0.0) for x in sorted(want))) if not bad else "on a %s deck: %s" % (band.upper(), "; ".join(bad)))


def what_it_eats(r, eats, units, steady):
    """Its meals at the row's rate, and what it makes when one of them is short."""
    care = bool(r.sp["care"])
    if r.kind in ECO.V1_ACTIVE:
        return r.skip("%s: an old fixture, at work only now and then (economy.V1_ACTIVE)" % ", ".join(sorted(eats)))
    byhand = [x for x, v in eats.items() if v == 0.0 or x in ECO.SELF_DRAWN or x not in KS.STOCKS + ECO.INSTANT + ECO.STORED]
    fed = (r.f("body") or {}).get("fed", True) and not (r.f("body") or {}).get("stasis") and r.k.holds
    for res, v in sorted(eats.items()):
        if res in byhand:
            continue
        if res in ECO.INSTANT:
            if steady:
                got, _bed = rates(r, {x: 0.0 for x in steady}, lambda bed: bed.line(res, 0.5 * v))
                r.ok(all(near(g[0] or 0.0, 0.0, 1e-9 + 0.02 * steady[x]) for x, g in got.items()), "with %s at %.2f, under the %.2f it needs, it makes %s" % (
                    res, 0.5 * v, v, ", ".join("%s %.4g" % (x, g[0] or 0.0) for x, g in sorted(got.items()))))
            continue
        if res == "water":
            it_drinks(r, v, units, steady)
            continue
        bed = full_of_fit(r, "eats")
        for x in list(bed.holds):
            if x == "stock:" + res:
                bed.stock(res, max(4.0, 3.0 * v * units))
        a0 = a1 = bed.used(res)
        works(r, bed, 1.0, {})
        a = bed.used(res) - a0
        u, of = hands(r, bed, res, units)
        e = v * u + (ECO.GEL_FED * units if res == "gel" and fed else 0.0)
        if a == 0.0 and res in ECO.STORED:
            r.skip("%s: the row eats %.4g a game hour and nothing was drawn in one: a use by the event (its own checks count it)" % (res, v))
            continue
        gone = 1.0
        for gh, scale in windows(r)[1:]:                        # (what is drawn by the piece, or only while it works: longer)
            if near(a, e, 0.02 * e + 1e-9):
                break
            a0 = bed.used(res)
            works(r, bed, gh, {}, scale)
            gone += gh
            a = min(((bed.used(res) - a0) / gh, (bed.used(res) - a1) / gone), key=lambda x: abs(x - e))
        r.ok(near(a, e, 0.02 * e + 1e-9), "it eats %.4g of %s a game hour; the row says %.4g x %d (%s)%s%s" % (
            a, res, v, u, of, "" if e == v * u else " and %.3g of gel for each it feeds" % ECO.GEL_FED,
            "" if near(a, e, 0.02 * e + 1e-9) else ": off by %+.1f %%, allowed 2 %%" % (100.0 * (a - e) / e)))
        if care or not steady or res not in KS.STOCKS or res in ECO.CARE_RES.get(r.kind, ()):
            continue

        def half(bed, res=res, v=v, u=u):
            """The bank before each beat holds half of what the machine will ask for in it."""
            def hold(only=None, own=bed._hold_ledger):
                if only is None:
                    q = 0.5 * v * u * bed.beat_h + (ECO.GEL_FED * units * bed.beat_h if res == "gel" and fed else 0.0)
                    bed.holds["stock:" + res] = q + (ECO.care_reserve(bed.hive) if res == "lumen" else 0.0)
                own(only)
            bed._hold_ledger = hold
        want = {x: 0.5 * e2 for x, e2 in steady.items()}
        got, _bed = rates(r, want, half)
        bad = ["%s %s a game hour, wanted %.4g" % (x, "%.4g" % got[x][0] if got[x][0] is not None else got[x][1], e2)
               for x, e2 in sorted(want.items()) if got[x][0] is None or not near(got[x][0], e2, 0.05 * e2 + 1e-9)]
        r.ok(not bad, "with half the %s it needs it makes half (%s)" % (res, ", ".join("%s %.4g" % (x, got[x][0]) for x in sorted(want)))
             if not bad else "with half the %s it needs: %s" % (res, "; ".join(bad)))
    if byhand:
        r.skip("%s: drawn by the event or by the kind's own hand, not by the settle (its own checks count it)" % ", ".join(sorted(byhand)))


def it_drinks(r, v, units, steady):
    """Water: the settle counts the cisterns while a Yoke stands in the hive (one with nobody in it: nothing comes in)."""
    for level, what in ((1.0, ""), (ECO.WATER_RESERVE, "down to their reserve")):
        bed = full_of_fit(r, "water", others=("yoke",))
        bed.line("water", level)
        bed.run(2.0)                                        # (a beat works by what the one before it could draw)
        a0, w0 = {x: amount(bed, x, {}) for x in steady}, bed.used("water")
        works(r, bed, 1.0, {})
        got = bed.used("water") - w0 - ECO.DRINK[0] * (units if r.k.holds else 0)
        if not what:
            u, of = hands(r, bed, "water", units)
            e = v * u
            r.ok(near(got, e, 0.02 * e + 1e-6), "it takes %.4g of water a game hour (what the women drink left out); the row says %.4g x %d (%s)%s" % (
                got, v, u, of, "" if near(got, e, 0.02 * e + 1e-6) else ": off by %+.1f %%, allowed 2 %%" % (100.0 * (got - e) / e)))
        elif steady and not r.sp["care"]:
            made = {x: amount(bed, x, {}) - a0[x] for x in steady}
            r.ok(all(m <= 0.02 * steady[x] for x, m in made.items()), "with the cisterns %s it makes %s" % (what, ", ".join(
                "%s %.4g" % x for x in sorted(made.items()))))


# (F-3's ladder is strict for what the floor watches; for the rest - energy, strain - a stop may lie past the exit: it is what
#  holds when the Cantor has nowhere to take her)
FLOOR_VITALS = ("body.blood_loss", "body.thirst", "body.hunger", "body.dehyd", "body.starve", "body.spo2", "body.temp")


def thresholds(rule):
    """[(path, True: it worsens upwards, the mark)] of a rule's number clauses."""
    out = []
    for alt in (rule["any"] if isinstance(rule, dict) else [rule or ()]):
        for c in alt:
            if isinstance(c, dict):
                out += thresholds(c)
            elif num(c[2]) and c[1] in ("<", "<=", ">", ">="):
                out.append((c[0], c[1][0] == ">", float(c[2])))
    return out


def paths_of(rule):
    """Every path a rule reads."""
    out = []
    for alt in (rule["any"] if isinstance(rule, dict) else [rule or ()]):
        for c in alt:
            out += paths_of(c) if isinstance(c, dict) else [c[0]]
    return out


# ====================================================================== U-S spared: at a stop, eased by the floor, stopped by a hand
def us(r):
    """At a stop of its row, while the vital floor eases her and after a player's hand has stopped it, the machine takes no more of
    her and makes nothing of her; and no act of the player's that it offers then sets it on her again (decisions.md: the player's
    controls never start harm)."""
    if not r.k.holds:
        return r.skip("it holds nobody")
    ladder(r)
    makes = {x: float(v) for x, v in (r.f("makes") or {}).items() if x != "_how" and num(v) and v and (
        (x in KS.STOCKS and puts_out(r)) or x in ECO.STORED or x in INTEGRATED)}
    stops = [("at its stop, %s," % rule_text(rule), lambda bed, rule=rule: bed.meet(rule, 0),
              lambda bed, rule=rule: bed.holds_true(rule, 0), rule) for rule in r.f("stops") or ()]
    if r.k.recovery:
        if not stops:
            return r.skip("a place of recovery: the floor never eases one, and its row has no stops")
    else:
        stops.append(("while the floor eases her,", ease_her, lambda bed: all((w.ah or {}).get("ease") for w in bed.women.values() if w.held), None))
        stops.append(("once a player's hand has stopped it,", stop_it, lambda bed: not ECO.running(bed.dev), None))
    for text, bring, holds, rule in stops:
        spared(r, text, bring, holds, rule, makes)


def ladder(r):
    """F-3: what the floor watches stops the machine before the Cantor has to take her out."""
    late, both = [], 0
    for path, up, v in {m for rule in r.f("stops") or () for m in thresholds(rule) if m[0] in FLOOR_VITALS}:
        for w in sorted({w for e in r.f("exit") or () for p2, up2, w in thresholds(e[0]) if (p2, up2) == (path, up)}):
            both += 1
            if (w <= v) if up else (w >= v):
                late.append("%s: it stops at %g and the Cantor takes her out at %g already" % (path, v, w))
    if both:
        r.ok(not late, "its stops on the floor's vitals come before its exits (F-3)" if not late else "; ".join(late))


def rule_text(rule):
    if isinstance(rule, dict):
        return " or ".join(rule_text(alt) for alt in rule["any"])
    return " and ".join(rule_text(c) if isinstance(c, dict) else "%s %s %s" % tuple(c) for c in rule)


def ease_her(bed):
    """Every woman in it past the floor's soft mark, not past its hard one: the framework calls Kind.ease for Kind.tick."""
    clear, soft, hard, _lethal = D.FLOOR["blood"]
    if not any(bed.dev["occ"]):
        bed.fill("rested")
    for w in bed.women.values():
        if w.held and w.dev is bed.dev:
            w.set(blood_loss=0.75 * soft + 0.25 * hard)
    bed.run(0.2)
    return [w for w in bed.women.values() if w.held and not (w.ah or {}).get("ease")]


def stop_it(bed):
    """The engine's own stop, by the player: every sabotage that halts a machine ends in it (economy.sabotage)."""
    if not any(bed.dev["occ"]):
        bed.fill("rested")
        bed.run(2.0)
    if ECO.running(bed.dev):
        bed.effect("stop")
    return [] if not ECO.running(bed.dev) else ["economy.sabotage 'stop' is refused"]


def harms(name, up):
    """Is a field of hers the worse the higher it is (up > 0), or the lower?  Of a med field: away from what it is by itself."""
    key = name.rsplit(".", 1)[-1]
    rest = KS.MED_DEFAULTS.get(key) if name.startswith("med.") else None
    return (up > 0) != ((num(rest) and rest > 0.5) or key in ("energy", "blood", "consciousness", "spo2", "stamina", "immune", "hygiene"))


RECKONED = ("consciousness", "hr", "sys_bp", "spo2", "bleeding")      # (what a body's own step draws from the others, or closes)


def reckoned(rule):
    """{field: a value for which the rule holds} of what a body reckons for itself, wherever a stop is about it."""
    out = {}
    for path, up, v in thresholds(rule):
        where, _, x = path.partition(".")
        if where == "body" and x in RECKONED:
            out[x] = v + (1.0 if up else -1.0) * {"consciousness": 0.02, "bleeding": K.OPEN_CUT}.get(x, 1.0)
    return out


def spared(r, text, bring, holds, rule, makes):
    goes_on = dict(getattr(r.mod, "GOES_ON", None) or {})
    A, B, C = r.ctx("stops").beds(3, mind=False)
    left = []
    for b in (A, B, C):
        if rule is not None:
            b.put("rested")
        left = bring(b)
        b.run(1.0)                                          # (the machine has seen it)
    if left:
        return r.fail("the runner cannot bring about: %s (%s)" % (text.strip(","), left))
    if not any(o for b in (A, B, C) for o in b.dev["occ"]):
        return r.ok(True, "%s the machine has let her go already: it takes nothing more of her and makes nothing" % text)
    if rule is not None:                                    # (what her body reckons anew at every step stays where the rule wants it, or the
        for b in (A, B, C):                                 #  stop is over after the first: a pulse, a faint)
            for w in b.women.values():
                if w.held and w.body is not None:
                    w.pin(**{x: value_of(w, "body." + x) if holds(b) else v for x, v in reckoned(rule).items()})
    # -- the machine at such a moment against one that does nothing: what its row does to her, and what the rule is about, go no further
    B.halted = True
    a, b = (x.women[x.dev["occ"][0]] for x in (A, B))
    fields = {x: 1.0 if d["in"] > 0 else -1.0 for x, d in ((doc_name(y), z) for y, z in med_doc(r).items()) if num(d.get("in")) and d["in"]}
    if rule is None:                                        # (what it does her good may go on: only its own stop ends that)
        fields = {x: up for x, up in fields.items() if harms(x, up)}
    for path, up, _v in thresholds(rule) if rule is not None else ():
        if path.split(".")[0] in ("med", "body"):
            fields.setdefault(path, 1.0 if up else -1.0)
    held = {"body." + x for x in reckoned(rule)} if rule is not None else set()      # (the runner holds these itself: they tell nothing)
    fields = {x: up for x, up in fields.items() if x not in held and value_of(a, x) is not None}

    def again(bed):                                         # (a wound closes, a pulse comes down: the stop is asked about while it lasts)
        if rule is not None and any(bed.dev["occ"]) and not holds(bed):
            bring(bed)
    acts = player_after(r, A, a, fields, again) if A.dev["occ"][0] else []
    v0 = {x: value_of(a, x) for x in fields}
    K.together([A, B], 0.5 * GH, seed=r.seed, before=lambda _i: [again(b) for b in (A, B)])
    worse = {}
    for x, up in sorted(fields.items()):
        va, vb = value_of(a, x), value_of(b, x)
        if a.held and va is not None and vb is not None and up * (va - v0[x]) > 0.005 and up * (va - vb) > 0.005:
            worse[x] = "%s from %.4f to %.4f, to %.4f without the machine" % (x, v0[x], va, vb)
    for x in [x for x in worse if x in goes_on]:
        r.skip("%s %s, as its file says: %s" % (text, worse.pop(x), goes_on[x]))
    r.must(not worse, "%s it takes her no further (%s)" % (text, ", ".join(sorted(fields)) or "its row takes nothing of her") if not worse else
           "%s it goes on with her: %s" % (text, "; ".join(worse.values())), "v1's own way with her at the end of her strength")
    # -- and it makes nothing of her while it lasts
    a0 = {x: amount(C, x, {}) for x in makes if x not in INTEGRATED}
    acc = {}

    def hold(_i):
        if not holds(C):
            bring(C)
        for x in INTEGRATED:
            if x in makes:
                acc.setdefault(x, []).append(ECO.power_of(C.H, C.hive, C.dev) if x == "power" else float(C.eco.get("heat_made") or 0.0))
    K.together([C], 0.5 * GH, seed=r.seed, before=hold)
    still = {}
    for x, e in sorted(makes.items()):
        got = (sum(acc[x][1:]) / max(1, len(acc[x]) - 1)) if x in INTEGRATED else (amount(C, x, {}) - a0[x]) / 0.5
        if got > 0.05 * e:
            still[x] = got / e
    for x in [x for x in still if x in goes_on]:
        r.skip("%s %s goes on at x %.2f, as its file says: %s" % (text, x, still.pop(x), goes_on[x]))
    if makes:
        r.must(not still, "%s she makes nothing" % text if not still else
               "%s she still makes %s of the row's rate: a stop spares her (Kind.eco_units 0 for her), or GOES_ON = {%r: why} in "
               "tests/kinds/%s.py says why it goes on" % (text, ", ".join("%s at x %.2f" % x for x in sorted(still.items())), sorted(still)[0], r.kind),
               "v1's economy counts whoever is in it")
    # -- nor does the player's hand set it on her again
    bad = [x for x in acts if x[1]]
    if acts:
        r.ok(not bad, "%s none of the %d things a hand can do there sets it on her again (%s)" % (text, len(acts), ", ".join(x[0] for x in acts))
             if not bad else "%s after the player's %s" % (text, "; ".join("%s: %s" % x for x in bad)))


def player_after(r, bed, her, fields, again):
    """Every act the panel offers the player now, each in a copy of the machine of its own, and a quarter of a game hour after it:
    [(the act, what of her load is higher than without it - "" when nothing is)].  again(bed): the stop brought about anew where it
    has passed."""
    span = 0.25 * GH
    plain, track = bed.twin(), []
    p = plain.women[her.nid]
    t0 = plain.now
    for _dt in plain._walk(span + 20.0, step=1.0, every=1.0):
        again(plain)
        track.append((plain.now - t0, {x: value_of(p, x) if p.held else None for x in fields}))
    there = {}
    for (v, place), ao in bed.offers(her.slot).items():
        if v not in there or place is not None:
            there[v] = (place, ao)
    out = []
    for v, (place, ao) in sorted(there.items()):
        for arg in [[x, round(d[0], 4)] for x, d in sorted(ao.data.items())] if ao.kind == "dials" else [None]:
            t = bed.twin()
            if not t.act(v, place, arg):
                continue
            t.run(span, step=1.0, every=1.0, until=lambda b: again(b))
            w = t.women.get(her.nid)
            if w is None or not w.held or w.dev is not t.dev:
                out.append((v, ""))
                continue
            when = sorted(track, key=lambda x: abs(x[0] - (t.now - t0)))[:5]     # (a held button takes a second or two of hers)
            base = {x: max((v[x] for _t, v in when if v[x] is not None), key=lambda v, sign=sign: sign * v, default=None)
                    for x, sign in fields.items()}
            up = ["%s %.4f, %.4f without it" % (x, value_of(w, x), base[x]) for x, sign in sorted(fields.items())
                  if base[x] is not None and value_of(w, x) is not None and sign * (value_of(w, x) - base[x]) > 0.005]
            out.append((v if arg is None else "%s %s" % (v, arg[0]), "; ".join(up)))
    return out


# ====================================================================== U-W her will against the machine
class Meter:
    """The numbers of a bed over a span: what was made, how far each number of the machine and of its women went, and the
    mean of each."""
    LEFT_OUT = K.COSMETIC + ("id", "kind", "a", "f", "stand", "occ", "held_t", "t", "v", "out", "ch", "ch_t", "svc_t", "body", "room",
                             "slots", "deck", "hall", "sat", "mx")

    def __init__(self, r, bed, hers):
        self.r, self.bed, self.hers = r, bed, hers
        self.res = [x for x in (r.f("makes") or {}) if x in KS.STOCKS or x in ECO.STORED or x in ECO.STUDY0]
        self.first = self.leaves()
        self.last = self.first
        self.sum, self.T, self.power = {}, 0.0, 0.0
        self.made0 = {x: amount(bed, x, {}) for x in self.res}
        self.n0, self.s0 = len(bed.events), len(bed.sent)

    def leaves(self):
        out = {}

        def walk(x, at):
            if isinstance(x, bool) or num(x):
                out[at] = float(x)
            elif isinstance(x, dict):
                for k2, v in x.items():
                    if k2 not in CLOCKS:
                        walk(v, "%s.%s" % (at, k2))
            elif isinstance(x, list):
                for i, v in enumerate(x):
                    walk(v, "%s[%d]" % (at, i))
        walk({k: v for k, v in self.bed.dev.items() if k not in self.LEFT_OUT}, "dev")
        for w in self.hers:
            for k, v in (w.ah or {}).items():
                if num(v) and k not in ("t", "last", "end_t", "slot", "yaw") and k not in self.bed.flags:
                    out["%s ah.%s" % (w.nid, k)] = float(v)
            for k, v in w.med.items():
                if num(v) and k not in CLOCKS:
                    out["%s med.%s" % (w.nid, k)] = float(v)
            if w.body is not None:
                for k in ("energy", "blood_loss", "nausea", "pain", "thirst", "temp", "consciousness", "stamina"):
                    out["%s body.%s" % (w.nid, k)] = float(getattr(w.body, k))
        return out

    def step(self, dt):
        self.last = self.leaves()
        for k, v in self.last.items():
            self.sum[k] = self.sum.get(k, 0.0) + v * dt
        self.T += dt
        if "power" in (self.r.f("makes") or {}):
            self.power += ECO.power_of(self.bed.H, self.bed.hive, self.bed.dev) * dt / GH

    def read(self):
        """({what was made: amount}, {every other number: how far it went, or its mean, or how often})"""
        made = {"made " + x: amount(self.bed, x, {}) - self.made0[x] for x in self.res}
        if self.power:
            made["made power"] = self.power
        for x in (self.r.f("makes") or {}):
            if x in ECO.LINE0 and x not in ECO.STORED:
                made["line " + x] = float(max(self.bed.eco["line"][x]) if isinstance(self.bed.eco["line"][x], list) else self.bed.eco["line"][x])
        rest = {}
        for k in self.last:
            rest["change of " + k] = self.last[k] - self.first.get(k, 0.0)
            rest["mean " + k] = self.sum[k] / max(self.T, 1e-9)
        for _t, _n, w in self.bed.events[self.n0:]:
            if isinstance(w, str):
                rest["words " + w] = rest.get("words " + w, 0.0) + 1.0
        for m in self.bed.sent[self.s0:]:
            if isinstance(m, dict) and m.get("t") == "fx":
                rest["fx %s" % m.get("kind")] = rest.get("fx %s" % m.get("kind"), 0.0) + 1.0
        return made, rest


def idle_line(r, res):
    """Where the settle's own formula leaves a line while nobody is in the machine: what anyone in it adds stands on that."""
    memo = r.memo.setdefault("idle", {})
    if res not in memo:
        bed = r.ctx("idle").bed(mind=False)
        bed.run(10 * GH, every=5.0)
        v = bed.eco["line"][res]
        memo[res] = float(max(v) if isinstance(v, list) else v)
    return memo[res]


def an_hour(r, flag, values, beside=None):
    """The same hour of the same machine and women, her flag held at each of `values` (None: they are out of the world), the
    other flags of the kind at `beside`.  REACH["U-W"]: what the kind's file does to each of them before the hour and, in the
    world, at every step of it (a break for the healer to set)."""
    ctx = r.ctx("will " + flag)
    beds = ctx.beds(len(values), mind=False)
    fn = r.reach.get("U-W")
    meters = []

    def bring(b, hers, t, i):
        for k2, w in enumerate(hers):
            if fn is not None and w.held:
                random.seed(r.seed * 31 + 1000 * i + k2)
                fn(b, w, t)
    for b, v in zip(beds, values):
        far = v is None and fn is None                      # (whom the kind's file has to make ready goes out of the world from her place)
        hers = b.fill("rested", out=far) if b.k.holds else [b.put("rested")]
        bring(b, hers, 0.0, 0)
        for w in hers:
            if v is not None:
                w.pin(**dict(beside or {}, **{flag: v}))
            elif not far:
                b.leave(w)
        meters.append(Meter(r, b, hers))
    last = [b.now for b in beds]

    def after(i):
        for j, (b, m) in enumerate(zip(beds, meters)):
            m.step(b.now - last[j])
            last[j] = b.now
            if values[j] is not None:
                bring(b, m.hers, b.now - b.t0, i)
        return False
    K.together(beds, GH, step=0.5, every=1.0, seed=r.seed, after=after)
    out_ = [m.read() for m in meters]
    lines = [x for x in (r.f("makes") or {}) if x in ECO.LINE0 and x not in ECO.STORED]
    if lines:                                               # (a line follows what is made of it by a lag: read where it has settled)
        def in_again(i):
            for b, v in zip(beds, values):
                for w in b.women.values():
                    if not w.held and w.alive:
                        b.try_put(w, out=v is None)
                if v is not None:
                    bring(b, list(b.women.values()), b.now - b.t0, i)
        K.together(beds, 6 * GH, scale=5.0, step=2.5, every=5.0, seed=r.seed, before=in_again)
        for (made, _rest), m in zip(out_, meters):
            settled = m.read()[0]
            made.update({"line " + x: settled["line " + x] for x in lines})
            for x in lines:
                if x in OWN_FORMULA:                        # (what they add to it, not what it would be without them)
                    made["line %s over the empty machine's %.2f" % (x, idle_line(r, x))] = made.pop("line " + x) - idle_line(r, x)
    return out_


FACTOR = r"x\s*\(\s*1\s*-\s*(?:(\d*\.?\d+)\s*\*?\s*)?%s\s*\)"


def uw(r):
    flags = K.will_flags(r.kind)
    if not flags:
        return r.skip("no will flag: nothing she does of herself reaches the machine")
    reads, bgs = r.mind.get("reads") or {}, r.mind.get("bg") or {}
    for flag in flags:
        (mA, oA), (mB, oB) = an_hour(r, flag, [1.0, 0.0])
        said = str(reads.get(flag) or "")
        m = re.search(FACTOR % re.escape(flag), said)
        rows = []
        for pri, a, b in ((0, mA, mB), (1, oA, oB)):
            for name in sorted(set(a) | set(b)):
                x, y = a.get(name, 0.0), b.get(name, 0.0)
                if abs(x - y) > max(1e-6, 0.01 * abs(y)):
                    rows.append((pri, name, x, y))
        hit = None
        if m:
            f = 1.0 - float(m.group(1) or 1.0)
            fits = [x for x in rows if abs(x[3]) > 1e-9 and abs(x[2] / x[3] - f) <= 0.05]
            made = [x for x in rows if x[0] == 0]
            if made:                                            # (what it makes shows it: then by the factor, nothing else will do)
                fits = [x for x in fits if x[0] == 0]
            hit = fits[0] if fits else None
            text = "%s 1.0 against 0.0: %%s; reads says %s, x %.3g" % (flag, m.group(0), f)
            if hit:
                r.ok(True, text % ("%s %.4g against %.4g, x %.3f" % (hit[1], hit[2], hit[3], hit[2] / hit[3])))
            else:
                best = sorted((x for x in (made or rows) if abs(x[3]) > 1e-9), key=lambda x: abs(x[2] / x[3] - f))[:4]
                r.must(False, text % ("; ".join("%s %.4g against %.4g, x %.3f" % (x[1], x[2], x[3], x[2] / x[3]) for x in best) or "nothing changed"),
                       "v1 puts it on a random draw or on what it hands on in its own way")
        else:
            big = sorted(rows, key=lambda x: (x[0], -abs(x[2] - x[3]) / max(abs(x[2]), abs(x[3]))))[:3]
            hit = big[0] if big else None
            r.must(bool(rows), "%s 1.0 against 0.0 (%s): %s" % (flag, said or "its reads says nothing", "; ".join(
                "%s %.4g against %.4g" % x[1:] for x in big)) if rows else
                "%s changes nothing of the machine or of her in an hour (reads: %s)" % (flag, said or "nothing"), "v1's own way with her will")
        c = bgs.get(flag)
        if c is None or not r.k.holds or hit is None:
            continue
        (mC, oC), (mD, oD) = an_hour(r, flag, [None, float(c)], beside={x: float(y) for x, y in bgs.items() if x in flags and num(y)})
        name = hit[1]
        a, b = (mC, mD) if hit[0] == 0 else (oC, oD)
        if name not in a or name not in b:
            r.skip("%s out of the world is %.2f by mind.bg; %s cannot be seen there" % (flag, c, name))
            continue
        r.must(near(a[name], b[name], 0.05 * abs(b[name]) + 1e-9), "out of the world %s is mind.bg's %.2f: %s %.4g, and %.4g in it at that will" % (
            flag, c, name, a[name], b[name]), "its bg is v1's")


# ====================================================================== U-C its chores
def uc(r):
    ctx = r.ctx()
    specs = ctx.bed(nominal=False).chores()
    CH = K.chores_module()
    r.ok(bool(specs), "chores in a factory hive: %s" % ", ".join(sorted(specs)))
    for job, spec in sorted(specs.items()):
        one_chore(r, job, spec, CH)
    if CH is None:
        r.skip("the unseen hand: sentient/hollow/chores.py is not in the game yet (WP-23)")


def changed(bed, a):
    """What changed since a state(), the chore index's own notes left out."""
    return [c for c in bed.diff(a) if not re.search(r"\.(ch|ch_t|svc_t|cd|ov)(\.| |\[|$)", c.split(" ")[0] + " ") and "crew" not in c]


def ready_for(r, job, spec, near_=True):
    """A bed at which the job is to be done: (the bed, was it open before, what could not be brought about)."""
    bed = r.ctx("chore " + job).bed(mind=False)
    if not near_:
        bed.away()
    was = job in bed.open_chores()
    fn = r.reach.get("chore:" + job)
    left = []
    if not was:
        if fn is not None:
            her = bed.put("rested") if r.k.holds else None
            for t in range(90):
                if job in bed.open_chores():
                    break
                fn(bed, her, float(t))
                bed.run(1.0)
        elif spec["when"] is not None:
            left = bed.meet(spec["when"])
        elif job == "collect":                                  # (goods waiting while the belts stand: chores.py's own rule)
            for res, n in (r.f("tray") or {}).items():
                bed.tray(res, float(n))
            bed.line("torque", 0.0)
        ECO.invalidate(bed.hive)
    return bed, was, left


def one_chore(r, job, spec, CH):
    old = "test_hollow_castes2.py has the old kinds' chores"
    bed, was, left = ready_for(r, job, spec)
    if left and "chore:" + job not in r.reach:
        return r.must(False, "%s: the runner cannot bring about %s; say how in REACH['chore:%s']" % (job, left, job), old)
    if not str(spec.get("claim") or "dev").startswith("hive"):
        r.ok(not was, "%s: not to be done at a machine just made" % job if not was else "%s is already to be done at a machine just made (when: %s)" % (job, spec["when"]))
    if job not in bed.open_chores():
        return r.must(False, "%s does not open when its rule holds (%s)" % (job, spec["when"]), old)
    bed.stock_for(job)
    bed.unit(spec["caste"][0])
    bad = []
    captive = bed.woman("rested")
    a2 = bed.state()
    for by, what in (("p", "the player"), (None, "nobody"), (captive.nid, "a captive"), ("stranger", "a stranger")):
        got = bed.do(job, by=by) if by is not None else K.do_chore(bed, spec, None)
        ch = changed(bed, a2)
        if got or ch:
            bad.append("%s did it: %s" % (what, ch[:3]))
    r.ok(not bad, "%s: refused to the player, to nobody, to a captive and to a stranger" % job if not bad else "%s: %s" % (job, "; ".join(bad)))
    for res, n in spec["needs"].items():
        t = bed.twin()
        if res == "lumen":
            ECO._set_lumen(t.hive, 0.0)
        elif res == "water":
            t.line("water", 0.0)
        else:
            t.eco["stock"][res] = 0.0
        a3 = t.state()
        got = t.do(job)
        ch = changed(t, a3)
        r.ok(not got and not ch, "%s: not without its %g of %s, and nothing is spent" % (job, n, res) if not got and not ch else
             "%s was done without %s: %s" % (job, res, ch[:3]))
    pools = sorted(set(KS.STOCKS) | set(spec["needs"]))      # (water is a line, no stock)
    before = {res: float(ECO.stock_of(bed.hive, res)) for res in pools}
    a4 = bed.state()
    done = n_done = 0
    while n_done < 6 and job in bed.open_chores():
        n_done += 1
        try:
            done += bool(bed.do(job))
        except NotImplementedError as e:
            return r.skip("%s: %s" % (job, e))
        if n_done == 1:
            ch = changed(bed, a4)
            spent = {res: before[res] - float(ECO.stock_of(bed.hive, res)) for res in pools}
    if not r.must(done > 0, "%s: done by a %s: %s" % (job, spec["caste"][0], "; ".join(ch[:3])) if done else "%s: open, and its %s cannot do it" % (
            job, spec["caste"][0]), old):
        return
    off = ["%s %.3g spent, needs says %g" % (res, spent[res], n) for res, n in spec["needs"].items() if not near(spent[res], n, 1e-3)]
    about = {x.split(".")[-1] for x in paths_of(spec["when"])}          # (the vat's face: the rule itself says there must be one)
    off += ["%.3g of %s went, which neither its needs nor its when names" % (v, res) for res, v in spent.items()
            if res not in spec["needs"] and res not in about and v > 1e-3]
    if spec["needs"] or off:
        r.ok(not off, "%s: spends exactly %s" % (job, ", ".join("%g %s" % (n, res) for res, n in spec["needs"].items())) if not off else
             "%s: %s" % (job, "; ".join(off)))
    r.ok(job not in bed.open_chores() or isinstance(bed.dev.get("regrow"), dict), "%s: closed when it is done" % job if job not in bed.open_chores() else
         "%s is still to be done after %d times (when: %s)" % (job, n_done, spec["when"]))
    unseen(r, job, spec, CH, old)


def unseen(r, job, spec, CH, old):
    h = spec.get("unseen_h")
    if CH is None or h is None or job in getattr(CH, "GROWTH_JOBS", ()) or job == "skin":
        return
    for near_ in (False, True):
        bed, _was, left = ready_for(r, job, spec, near_=near_)
        if left or job not in bed.open_chores():
            return
        bed.stock_for(job)
        bed.unit(spec["caste"][0])
        clock = bed.H.s.clock
        t0 = float((bed.dev.get("ch_t") or {}).get(job, bed.now))
        clock.t = max(bed.now, t0 + (h - 0.2) * GH)
        CH.beat(bed.H, bed.hive, 10.0, bed.now, near=near_)
        early = job not in bed.open_chores()
        clock.t = t0 + (h + 0.3) * GH
        CH.beat(bed.H, bed.hive, 10.0, bed.now, near=near_)
        late = job not in bed.open_chores() or isinstance(bed.dev.get("regrow"), dict)
        if near_:
            r.must(not early and not late, "%s: left to the caste while somebody could see it" % job if not late else
                   "%s: the hive did it unseen in front of the player" % job, old)
        else:
            r.must(late and not early, "%s: out of sight the hive does it itself after %g game hours" % (job, h) if late and not early else
                   "%s: out of sight %s" % (job, "it was done before its %g game hours" % h if early else "nobody had done it after %.1f game hours" % (h + 0.3)), old)


# ====================================================================== the kind's own
def own(r):
    ctx, got = r.ctx("OWN"), []
    if r.mod is not None and hasattr(r.mod, "checks"):
        got = r.mod.checks(ctx)
    got = ctx.results if got is None or got is ctx.results else list(ctx.results) + [x for x in got if x not in ctx.results]
    for x in got:
        try:
            good, what = x
        except (TypeError, ValueError):
            good, what = False, "checks(ctx) gives (ok, what) pairs; this is %r" % (x,)
        r.ok(bool(good), str(what))
    if got:
        return
    if r.old:
        return r.skip("one of the 14 old kinds: its own checks are test_hollow_body_devices.py's and test_hollow_work_devices.py's")
    r.fail("tests/kinds/%s.py %s: a live kind has checks of its own" % (r.kind, "checks nothing" if r.mod is not None else "is missing"))


CHECKS = {
    "U1": ("registered over its bones; st0 on the record as Devices.make has it", u1),
    "U2": ("only the documented fields of her body move, at the documented rates", u2),
    "U3": ("nobody dies of it: the weakest woman, two game days at scale 20", u3),
    "U4": ("every word of mind.events reaches her and does what its row says", u4),
    "U5": ("what it makes is real, counted and carried home; its fx are sent and known to the browser", u5),
    "U6": ("the player's verbs: offered, done, or refused with nothing changed; the hive's levers never", u6),
    "U7": ("the snapshot's and the panel's fields: the same keys always, finite", u7),
    "U8": ("bg in closed form: one 1200 s step is 1200 one-second steps", u8),
    "U9": ("no record read or written before a session's end", u9),
    "U-E": ("it makes and eats at the row's rates: at nominal, in DIM and SHED, with a stock short", ue),
    "U-S": ("at a stop, eased by the floor, stopped by a hand it takes and makes nothing of her; no act of the player's sets it on her again", us),
    "U-W": ("each will flag bears on it by the factor its row says, and mind.bg's constant out of the world", uw),
    "U-C": ("its chores open, are refused, are done by their caste, close; the unseen hand", uc),
    "U-M": ("every mode is reached by her own scores", um),
    "MIND": ("its mind and its words as they are written, by the suites that own the rules, about this kind alone", mind_),
    "G1": ("it touches known parts, never an intimate one", g1),
    "G4": ("adult women only", g4),
    "G5": ("her things are taken, her clothes are not", g5),
    "OWN": ("the kind's own tests/kinds/<key>.py", own),
}


# ====================================================================== running
def seed_for(kind):
    """The run's seed for a kind: FUZZ_SEED's, else the date's (plan 5.6)."""
    fixed = os.environ.get("FUZZ_SEED")
    if fixed:
        try:
            return int(fixed) & 0x7fffffff
        except ValueError:
            return zlib.crc32(fixed.encode()) & 0x7fffffff
    return zlib.crc32(("%s|%s" % (kind, time.strftime("%Y-%m-%d"))).encode()) & 0x7fffffff


def run_kind(kind, only=None, verbose=True, prepare=None):
    """One kind through the checks: its Run, done.  (A kind that is not live yet is run as if it were.)"""
    seed = seed_for(kind)
    r = Run(kind, seed, verbose)
    if prepare is not None:
        prepare(r)
    r.cpu, r.secs, r.lacks = {}, 0.0, None
    if verbose:
        print("\n== %s (seed %d)%s" % (kind, seed, "" if r.sp is None or r.sp["live"] else ": its row is not live; run as if it were"), flush=True)
    if r.sp is None or r.k is None:
        r.at = "U1"
        r.fail("there is no such kind (kindspec row: %s; registered class: %s)" % (r.sp is not None, r.k is not None))
        return r
    if isinstance(r.k, getattr(D, "Husk", ())):
        r.at = "U1"
        r.fail("its module sentient/hollow/%s.py did not load, a dead husk stands for it: %s" % (r.sp["module"], why_dead(r)))
        return r
    t0 = time.process_time()
    with K.as_live(kind) as r.lacks:
        for key, (_what, fn) in CHECKS.items():
            if only and key not in only:
                continue
            r.at = key
            t = time.process_time()
            random.seed(zlib.crc32(("%d|%s|%s" % (seed, kind, key)).encode()))
            try:
                fn(r)
            except K.Refused as e:
                r.fail("a woman could not be put into it: %s" % e)
            except Exception:
                tb = traceback.format_exc().strip().splitlines()
                r.fail("the check broke: %s\n%s" % (tb[-1], "\n".join("         " + x for x in tb[-9:-1])))
            r.cpu[key] = round(time.process_time() - t, 3)
    r.secs = time.process_time() - t0
    return r


def why_dead(r):
    """The error a kind's module stops with (loaded once more for it)."""
    try:
        importlib.import_module("sentient.hollow." + r.sp["module"])
    except Exception:
        tb = traceback.format_exc().strip().splitlines()
        return "%s\n%s" % (tb[-1], "\n".join("         " + x for x in tb[-7:-1]))
    return "it loads by itself, so something it takes from another module was not ready yet"


def told(r):
    """A Run as plain data (what a process of the pool gives back)."""
    return {"kind": r.kind, "seed": r.seed, "out": r.out, "cpu": r.cpu, "secs": r.secs, "lacks": r.lacks}


def _one(job):
    kind, only, verbose = job
    return told(run_kind(kind, only, verbose))


def over(fn, jobs, n):
    """fn of each job, in their order, over n processes (one: here)."""
    import multiprocessing as mp
    if n > 1 and len(jobs) > 1 and "fork" in mp.get_all_start_methods():
        with mp.get_context("fork").Pool(min(n, len(jobs)), maxtasksperchild=6) as pool:
            yield from pool.imap(fn, jobs)
        return
    yield from map(fn, jobs)


def tell(d, full, printed):
    """One kind's result: every line (full), or what failed, what was skipped and why, and one line of it all."""
    kind, out = d["kind"], d["out"]
    n = {st: sum(1 for x in out if x[0] == st) for st in ("ok", "FAIL", "skip")}
    if not printed:
        if full:
            print("\n== %s (seed %d)" % (kind, d["seed"]))
            for st, c, text in out:
                print("%-5s%-4s %s" % (st, c, text))
        else:
            for st, c, text in out:
                if st == "FAIL":
                    print("%-5s%-4s %s: %s" % (st, c, kind, text))
            why = {}
            for st, c, text in out:
                if st == "skip":
                    why.setdefault(text, []).append(c)
            for text, cs in why.items():
                print("skip %s: %s: %s" % (kind, " ".join(dict.fromkeys(cs)), text))
    slow = ", ".join("%s %.2f" % (c, t) for c, t in sorted(d["cpu"].items(), key=lambda x: -x[1])[:3] if t >= 0.1)
    print("%-5s%s (seed %d): %d ok, %d failed, %d skipped, %.1f s%s" % (
        "FAIL" if n["FAIL"] else "ok", kind, d["seed"], n["ok"], n["FAIL"], n["skip"], d["secs"], " (%s)" % slow if slow and full else ""))
    if d["lacks"] is not None:
        print("     its row is not live: no hive builds one yet%s" % (
            "; before it may be: %s" % d["lacks"] if d["lacks"] else "; it has all a live row needs"))
    bad = sorted({c for st, c, _ in out if st == "FAIL"}, key=(list(CHECKS) + ["W"]).index)
    if bad:
        print("     again: FUZZ_SEED=%d python3 -B tests/test_hollow_kind.py --kind %s %s" % (
            d["seed"], kind, "--world" if bad == ["W"] else "--only " + ",".join(bad)))
    sys.stdout.flush()
    return n


# ====================================================================== the real session
def world(keys, full, keep=None):
    """--world: these kinds in one real session, a scene each (kinds/_world.py).  Returns how many lines failed."""
    from kinds import _world as W
    seed = seed_for("the world")
    print("the real session (seed %d), a small factory hive with %s in it" % (seed, ", ".join(keys)), flush=True)
    lines = []

    def say(status, text):
        lines.append(status)
        print("%-5sW    %s" % (status, text), flush=True)
    bad, left = 0, list(keys)
    try:
        with W.session(keys, seed, say, keep) as real:
            for k in keys:
                r, t = Run(k, seed, full), time.process_time()
                if full:
                    print("\n== %s (seed %d) in the real session" % (k, seed), flush=True)
                random.seed(zlib.crc32(("%d|%s|W" % (seed, k)).encode()))
                w = W.enter(real, r)
                if w is not None:
                    W.play(r, w)
                r.secs = time.process_time() - t
                r.cpu = {"W": r.secs}
                bad += tell(told(r), full, printed=full)["FAIL"]
                left.remove(k)
    except Exception:
        traceback.print_exc()
        say("FAIL", "the session itself broke%s" % ("; no scene was played of %s" % ", ".join(left) if left else ""))
    bad += lines.count("FAIL")
    print("%d kind%s in the real session: %s" % (len(keys), "" if len(keys) == 1 else "s", "%d lines failed" % bad if bad else "nothing failed"))
    return bad


def world_self_test(keep=None):
    """--self-test --world: every line of the scene turned red by a broken copy (_broken.WORLD), all in one session."""
    from unittest import mock
    from kinds import _broken, _world as W
    seed, n, whole = seed_for("the world"), 0, {}

    def say(status, text):
        nonlocal n
        n += status == "FAIL"
        print("%-5sW    %s" % (status, text), flush=True)

    def red(real, kind, how):
        """The scene over the kind as `how` says: its red lines."""
        with broken_copy(kind, how):
            r = Run(kind, seed, False)
            r.mod = how.get("file", r.mod)
            random.seed(seed)
            w = W.enter(real, r)
            if w is not None:
                with how["there"](w) if "there" in how else contextlib.nullcontext():
                    W.play(r, w)
        told_of[:] = ["%s %s" % (x[0], x[2]) for x in r.out]
        return [x[2] for x in r.out if x[0] == "FAIL"]
    told_of = []
    try:
        with W.session(list(dict.fromkeys(c[0] for c in _broken.WORLD)), seed, say, keep) as real, mock.patch.object(W, "LIVES", 6.0):
            for kind, what, want, how in _broken.WORLD:
                if kind not in whole:
                    whole[kind] = red(real, kind, {})
                    say("FAIL" if whole[kind] else "ok", "%s as it is: %s" % (kind, "; ".join(x[:200] for x in whole[kind]) or "no line red"))
                bad = red(real, kind, how)
                hit = [x for x in bad if re.search(want, x)]
                good = bool(hit) and not any(re.search(want, x) for x in whole[kind])
                say("ok" if good else "FAIL", "%s: %s: %s" % (kind, what, "red (%s)" % hit[0].split("\n")[0][:150] if good else "stays green for /%s/%s" % (
                    want, "; the scene: %s" % " | ".join(x[:200] for x in told_of))))
    except Exception:
        traceback.print_exc()
        say("FAIL", "the session itself broke")
    print("%d broken copies in the real session: %s" % (len(_broken.WORLD), "every fault turned its line red" if not n else "%d of these lines failed" % n))
    return n


# ====================================================================== a broken copy turns each check red
@contextlib.contextmanager
def broken_copy(kind, how):
    """The kind with a fault (kinds/_broken.py says how), put right after the block."""
    row, was = KS.SPECS[kind], D.KINDS[kind]
    base, undo = type(was), []
    try:
        if "methods" in how:
            body = dict(how["methods"](base))
            mod = body.pop("__module__", base.__module__)
            cls = type("Broken" + base.__name__, (base,), body)
            cls.__module__ = mod
            D.KINDS[kind] = cls()
        for f, v in (how.get("row") or {}).items():
            at = row["v2"] if f in (row.get("v2") or {}) else row
            undo.append(functools.partial(at.__setitem__, f, at[f]))
            at[f] = v(copy.deepcopy(at[f])) if callable(v) else v
        for obj, name, v in how.get("patch") or ():
            undo.append(functools.partial(setattr, obj, name, getattr(obj, name)))
            setattr(obj, name, v(getattr(obj, name)))
        ECO._ROWS.clear()
        CM.load_minds([kind])
        yield
    finally:
        for back in reversed(undo):
            back()
        D.KINDS[kind] = was
        ECO._ROWS.clear()
        CM.load_minds([kind])


def _sound(i):
    """One copy that is out of the ordinary and right: (check, kind, what, its red lines)."""
    from kinds import _broken
    check, kind, what, how = _broken.SOUND[i]

    def strictly(r):
        r.old = False
        if "file" in how:
            r.mod = how["file"]
    with how["with"]() if "with" in how else contextlib.nullcontext():
        with broken_copy(kind, how):
            d = run_kind(kind, [check], False, strictly)
    return check, kind, what, [x[2] for x in d.out if x[0] == "FAIL"]


def _case(i):
    """One fault: (check, kind, what is wrong with the copy, what the whole kind says of it, what the broken one says)."""
    from kinds import _broken
    check, kind, what, want, how = _broken.CASES[i]

    def strictly(r, copy_of=how):
        r.old = False                       # (an old kind's leniencies would make named skips of what must be red)
        if "file" in copy_of:
            r.mod = copy_of["file"]

    def spoilt(r):
        strictly(r)
        if "says" in how:
            r.words_of_module().add(how["says"])
    t = time.process_time()
    with how["with"]() if "with" in how else contextlib.nullcontext():
        sound = how.get("whole") or {}
        with broken_copy(kind, sound) if sound else contextlib.nullcontext():
            whole = [x[2] for x in run_kind(kind, [check], False, lambda r: strictly(r, sound)).out if x[0] == "FAIL" and re.search(want, x[2])]
        with broken_copy(kind, how):
            bad = [x[2] for x in run_kind(kind, [check], False, spoilt).out if x[0] == "FAIL"]
    return check, kind, what, want, whole, bad, time.process_time() - t


def self_test(jobs, only=None):
    """Every check over a broken copy of a kind: red for the fault, and only for it.  Returns how many were not."""
    from kinds import _broken
    n = 0
    seen = set()
    todo = [i for i, c in enumerate(_broken.CASES) if not only or c[0] in only]
    for check, kind, what, want, whole, bad, secs in over(_case, todo, jobs):
        hit = [x for x in bad if re.search(want, x)]
        good = bool(hit) and not whole
        n += not good
        seen.add(check)
        print("%-5s%-4s %s: %s: %s" % ("ok" if good else "FAIL", check, kind, what, "red (%s)" % hit[0].split("\n")[0][:150] if good else
                                      "the whole kind is red as well: %s" % whole[0][:200] if whole else "stays green for /%s/%s" % (
                                          want, "; it says: %s" % "; ".join(x[:160] for x in bad[:3]) if bad else "")), flush=True)
    right = [i for i, c in enumerate(_broken.SOUND) if not only or c[0] in only]
    whole_says = {}
    for check, kind, what, bad in over(_sound, right, jobs):
        if (check, kind) not in whole_says and kind in KS.SPECS:        # (what an old kind lacks of the new rules is not the copy's)
            whole_says[check, kind] = {x[2] for x in run_kind(kind, [check], False, lambda r: setattr(r, "old", False)).out if x[0] == "FAIL"}
        bad = [x for x in bad if x not in whole_says.get((check, kind), ())]
        n += bool(bad)
        print("%-5s%-4s %s: %s: %s" % ("FAIL" if bad else "ok", check, kind, what, "a false alarm: %s" % bad[0][:300] if bad else "green, as it should be"),
              flush=True)
    bare = [c for c in CHECKS if c not in seen and (not only or c in only)]
    if bare:
        n += 1
        print("FAIL no broken copy for %s" % ", ".join(bare))
    # the same seed gives the same run, whatever ran before it; a stub lent the live flag gives it back
    if not only:
        a, b = ([x for x in run_kind("loom", ["U2", "U4", "U-W"], False).out] for _ in range(2))
        n += a != b
        print("%-5sthe same seed says the same twice (%d lines)" % ("ok" if a == b else "FAIL", len(a)))
        stub = next((k for k in KS.BLOCK_ORDER if not KS.SPECS[k]["live"]), None)
        if stub:
            live = KS.live_kinds()
            run_kind(stub, ["U1"], False)
            n += KS.live_kinds() != live
            print("%-5sa stub run as if it were live is a stub again after it (%s)" % ("ok" if KS.live_kinds() == live else "FAIL", stub))
    print("%d broken copies and %d odd ones: %s" % (len(todo), len(right), "every fault turned its check red and nothing else did" if not n else
                                                    "%d of these lines failed" % n))
    return n


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kind", metavar="KEY[,KEY]", help="these kinds, every line")
    ap.add_argument("--only", metavar="U3,U8", help="these checks")
    ap.add_argument("--live", action="store_true", help="every live kind")
    ap.add_argument("--all", action="store_true", help="every kind of the registry")
    ap.add_argument("--world", action="store_true", help="the kinds in a real session instead (heavy)")
    ap.add_argument("--keep", metavar="DIR", help="--world: the world is kept there, before its hive is founded, and used again")
    ap.add_argument("--self-test", action="store_true", dest="self_test", help="every check over a broken copy of a kind (with --world: the scene's)")
    ap.add_argument("--list", action="store_true", help="the checks")
    ap.add_argument("--respec", action="store_true", help="tests/kinds/specs.json written again")
    ap.add_argument("--jobs", type=int, default=0, metavar="N")
    ap.add_argument("-v", action="store_true", dest="verbose", help="every line of every kind")
    a = ap.parse_args(argv)
    if a.list:
        for key, (what, _fn) in CHECKS.items():
            print("%-4s %s" % (key, what))
        return 0
    if a.respec:
        got = K.write_specs()
        print("%d kinds, %d specs -> %s" % (len(got), sum(len(v) for v in got.values()), K.SPECS_PATH))
        return 0
    only = [x.strip().upper() for x in a.only.split(",") if x.strip()] if a.only else None
    if only and set(only) - set(CHECKS):
        ap.error("no such check: %s (--list has them)" % ", ".join(sorted(set(only) - set(CHECKS))))
    if a.self_test:
        return 1 if (world_self_test(a.keep) if a.world else self_test(a.jobs or min(4, os.cpu_count() or 1), only)) else 0
    if not (a.kind or a.live or a.all):
        ap.error("which kind?  --kind KEY, --live or --all")
    stubs = []
    if a.kind:
        keys = [x.strip() for x in a.kind.split(",") if x.strip()]
    else:
        keys = [k for k in KS.BLOCK_ORDER if KS.SPECS[k]["live"]]
        stubs = [k for k in KS.BLOCK_ORDER if not KS.SPECS[k]["live"]] if a.all else []
    jobs = a.jobs or (1 if a.kind else min(4, os.cpu_count() or 1))
    full = bool(a.kind or a.verbose)
    if a.world:
        unknown = [k for k in keys if k not in KS.SPECS or k not in D.KINDS]
        if unknown:
            ap.error("no such kind: %s" % ", ".join(unknown))
        return 1 if world(keys, full, a.keep) else 0
    alone = jobs <= 1 or len(keys) <= 1
    sums = {"ok": 0, "FAIL": 0, "skip": 0}
    secs = 0.0
    for d in over(_one, [(k, only, full and alone) for k in keys], jobs):
        for st, n in tell(d, full, printed=full and alone).items():
            sums[st] += n
        secs += d["secs"]
    for k in stubs:
        print("stub %s: its row is not live (sentient/hollow/kspec/%s.py), no hive builds one: not run (--kind %s runs it as if it were)" % (k, k, k))
    if len(keys) != 1 or stubs:
        print("%d kind%s: %d ok, %d failed, %d skipped, %.1f s of CPU%s" % (
            len(keys), "" if len(keys) == 1 else "s", sums["ok"], sums["FAIL"], sums["skip"], secs,
            "; %d stubs, not run" % len(stubs) if stubs else ""))
    return 1 if sums["FAIL"] else 0


if __name__ == "__main__":                                  # (needed: a world's worker processes read this file again)
    import multiprocessing
    multiprocessing.freeze_support()
    sys.exit(main())
