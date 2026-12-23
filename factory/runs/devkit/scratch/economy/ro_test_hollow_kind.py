"""One device kind at a time (plan.md WP-31; economy_minds.md 11, U1-U9, U-E, U-W, U-C, U-M; G1 G4 G5): everything every live
kind must do, read from the registry (sentient/hollow/kspec/<key>.py) and proven on the real framework - and then what is the
kind's alone, its own tests/kinds/<key>.py.

    python3 -B tests/test_hollow_kind.py --kind lung             one kind, every check, a line for each (seconds)
    python3 -B tests/test_hollow_kind.py --kind lung --only U3,U8
    python3 -B tests/test_hollow_kind.py --kind lung,galley      several
    python3 -B tests/test_hollow_kind.py --live                  every live kind: a line a kind, and whatever failed
    python3 -B tests/test_hollow_kind.py --all                   every kind of the registry (a stub is said to be one)
    python3 -B tests/test_hollow_kind.py --kind lung --world     the real session: a small factory hive with the kind in it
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
import copy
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
        """A context of this check's own: the same women and dice whichever checks ran before."""
        c = K.Ctx(self.kind, self.seed)
        c.tag = tag or self.at
        return c

    def words_of_module(self):
        if "consts" not in self.memo:
            self.memo["consts"] = constants(self.k)
        return self.memo["consts"]


def kind_file(kind):
    """tests/kinds/<key>.py, or None."""
    path = os.path.join(K.HERE, "%s.py" % kind)
    if not os.path.exists(path):
        return None
    import importlib
    return importlib.import_module("kinds." + kind)


def constants(k):
    """Every string constant of the kind's class as it is written (its module's functions and class, by the syntax tree; the
    docstrings left out)."""
    import inspect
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
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs and id(node) not in skip:
            out.add(node.value)
    return out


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
    out["body.wounds"] = float(sum(1 for p in parts for x in ("frac", "infect", "burn") if p.get(x)))
    for key, v in her.med.items():
        if num(v) and key not in CLOCKS:
            out["med." + key] = float(v)
    return out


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
        return float(v) if num(v) else KS.MED_DEFAULTS.get(key) if num(KS.MED_DEFAULTS.get(key)) else None
    if where == "body":
        b = her.body
        if b is None:
            return None
        v = b.blood_loss if key in ("blood_loss", "blood") else getattr(b, key, None)
        return float(v) if num(v) else None
    if where == "ah":
        v = (her.ah or {}).get(key)
        return float(v) if num(v) else None
    return None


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
        elif key in ("bleeding", "wounds", "parts", "head_pain", "fracture"):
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


def _u2_hour(r, doc, lax, who, fn=None, later=(), only=None):
    """One hour of three twins.  fn: the kind's own word on what its women need for it (REACH["U2"]); later: the fields that have
    an hour of their own (REACH["U2:<field>"]); only: such an hour."""
    ctx = r.ctx()
    A, B, C = ctx.beds(3, mind=False)
    try:
        ws = [b.fill(who) if b.k.holds else [b.put(who)] for b in (A, B, C)]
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
    n = min(int(bed.dev["slots"]), 3)
    doc = med_doc(r)
    g0, e0 = guarded(), errs()
    hers = []
    for _ in range(n):
        why = bed.try_put("worst")
        if why is not None:
            r.fail("the weakest woman any gate lets in was refused: %r" % why)
            return
        hers.append(bed.last)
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
    over = caps_passed(doc, peak, low, start, 0.02)              # (a tick here is 20 clock seconds of thirst)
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
    one_s = "one 1200 s step" if turns == 1 else "a day in the %d turns the ledger takes a maker of power in" % turns
    for who in (["rested", "worst"] if r.k.holds else [None]):
        one, many = ctx.beds(2, mind=False)
        for b in (one, many):
            b.H.s.clock.t += EPOCH
            if who is not None:
                b.fill(who, out=True)
        s0 = numbers(one)
        one.far(DAY, turns)
        many.far(DAY, int(DAY))
        for b in (one, many):               # (what the last step's bg left for the machine is worked off at its next)
            b.far(0.01, 1)
        a, b = numbers(one), numbers(many)
        bad, moved = [], 0
        if not puts_out(r):
            a, b = ({x: v for x, v in d.items() if not x.startswith("goods.")} for d in (a, b))
        for name in sorted(set(a) | set(b)):
            x, y = a.get(name), b.get(name)
            if x is None or y is None:
                bad.append("%s is %s after one step, %s after 1200" % (name, x, y))
                continue
            moved += abs(x - s0.get(name, x)) > 1e-9
            hers = name.startswith("med") and name.rsplit(".", 1)[-1] in KS.MED_DEFAULTS
            tol = 0.01 if hers else max(0.01, (0.05 if r.old else 0.01) * abs(y))
            if abs(x - y) > tol:
                bad.append("%s: %s %.5g, 1200 one-second steps %.5g (off by %+.4g, allowed %.4g)" % (name, one_s, x, y, x - y, tol))
        r.ok(not bad, "%s is 1200 one-second steps%s: %d numbers, %d of them moved" % (
            one_s, "" if who is None else " (%s)" % who, len(a), moved) if not bad else "; ".join(bad[:5]))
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
    own = "its own bg reads and writes the record too (background.io: WP-21)"
    r.must(d["loads"] <= left and d["writes"] <= left, "%.1f game hours out of the world: %d record reads, %d writes%s" % (
        max(0.0, span - 20.0) / GH, d["loads"], d["writes"], "" if not left else " (%d were let out in it)" % left), own)
    if not ends:
        return r.skip("it has no session clock: nobody's end to look at")
    n = len([w for w in hers if w.held and w.n is None])
    bed.run(20.0 + D.HELD_BOUND + 40.0, every=5.0)
    gone = len([w for w in hers if not w.held])
    io2 = bed.io
    d = {x: io2[x] - io1[x] for x in io1}
    r.must(d["loads"] <= n and d["writes"] <= n, "at the end of %d session%s: %d reads, %d writes (%d out)" % (
        n, "" if n == 1 else "s", d["loads"], d["writes"], gone), own)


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
        mode, secs, key, feels, mem = self.rows[w]
        mode = CM.EV_MODE.get((self.r.kind, w), mode)
        got = self.did.get(w, set())
        out = []
        if w in ("faint", "collapse") and "out cold" in got:
            return [] if "memory" in got or not mem else ["the memory"]       # (captive_mind._out_cold: nothing else reaches her)
        if mode and CM._forceable(self.r.kind, mode) and "mode" not in got:
            out.append("the mode %s" % mode)
        up = [f for f in feels if f[1] > 0]
        if up and not any(("feel:" + f[0]) in got for f in up):
            out.append("the feeling (%s)" % ", ".join(f[0] for f in up))
        if mem and "memory" not in got:
            out.append("the memory")
        return out

    # -- looking
    def watch(self, bed, hers, name, t):
        """After a step of time: what is new with them."""
        kd = self.r.kind
        n0 = getattr(bed, "_seen_ev", 0)
        new = bed.events[n0:]
        bed._seen_ev = len(bed.events)
        n1 = getattr(bed, "_seen_fx", 0)
        for m in bed.sent[n1:]:
            if isinstance(m, dict) and m.get("t") == "fx" and m.get("kind"):
                self.fx.setdefault(m["kind"], name)
        bed._seen_fx = len(bed.sent)
        for her in hers:
            n = her.n
            if n is None:
                continue
            rt = getattr(n, "ahold_rt", None) or {}
            cm = rt.get("cm") if her.held else None
            if cm:
                e = self.modes.setdefault(cm, {"hm": set(), "own": 0, "where": name})
                e["hm"].add(rt.get("mode"))
                f = rt.get("force")
                if not (f and f[0] == cm):
                    e["own"] += 1
            for _t, nid, w in new:
                if nid != her.nid:
                    continue
                word = w[0] if isinstance(w, (tuple, list)) and w else w
                if not isinstance(word, str):
                    continue
                self.words.setdefault(word, [0, name])[0] += 1
                row = self.rows.get(word)
                if row is None:
                    continue
                got = self.did.setdefault(word, set())
                if n.body.unconscious:
                    got.add("out cold")
                mode = CM.EV_MODE.get((kd, word), row[0])
                if mode and cm == mode:
                    got.add("mode")
                for f in row[3]:
                    why = f[2] if len(f) > 2 else "what %s did" % CM._noun(kd)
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
        ctx = K.Ctx(r.kind, r.seed + 7919 * salt)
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
            def done(bed, her):
                return name in self.modes and name in self.modes_want and self.modes[name]["own"] or (
                    name in self.rows and not self.words_done(name)) or name in self.fx
        ctx = K.Ctx(r.kind, r.seed + zlib.crc32(name.encode()) % 100000)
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
                        hit["what"] = bed.diff(a)[:4]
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
        a = bed.state()
        pan = bed.panel(slot)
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
                what = t.diff(b)
                hers = list(t.women.values())
                for i, _dt in enumerate(t._walk(3.0, step=1.0, every=1.0)):
                    self.watch(t, hers, "%s: %s" % (name, v), i)
                what += ["she hears %r" % (w,) for _t, _n, w in t.events[n_ev:] if isinstance(w, tuple)]
                what += ["fx %s" % m.get("kind") for m in t.sent[n_fx:] if isinstance(m, dict) and m.get("t") == "fx"]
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
            for _ in range(n):
                if b.try_put(who, out=out) is not None:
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
            yield "every place taken", held(n=int(ctx.bed(nominal=False).dev["slots"])), 0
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
                e["what"][:3])) if e["what"] else "%s (%s) is offered (%s), answered, and changes nothing" % (v, cls, e["in"][0]))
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
        bed = r.ctx().bed(mind=False)
        bed.fill("rested")
        for _ in range(48):                 # (until there is one whole unit, or two game days)
            bed.run(GH, scale=5.0, every=10.0)
            if bed.gained(res) >= 1.0:
                break
            for w in bed.women.values():
                if not w.held and w.n is not None:
                    bed.try_put(w)
        made = bed.gained(res)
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


# ====================================================================== the kind's own
def own(r):
    m = r.mod
    if m is None:
        if r.sp.get("tier") == "old":
            return r.skip("one of the 14 old kinds: its own checks are test_hollow_body_devices.py's and test_hollow_work_devices.py's")
        return r.fail("there is no tests/kinds/%s.py" % r.kind)
    ctx = r.ctx("OWN")
    try:
        got = m.checks(ctx) if hasattr(m, "checks") else []
    except Exception:
        for line in traceback.format_exc().strip().splitlines()[-6:]:
            ctx.results.append((False, "it broke: " + line.strip()))
        got = ctx.results
    got = ctx.results if got is None or got is ctx.results else list(ctx.results) + [x for x in got if x not in ctx.results]
    n = 0
    for x in got:
        try:
            good, what = x
        except (TypeError, ValueError):
            good, what = False, "checks(ctx) gives (ok, what) pairs; this is %r" % (x,)
        n += 1
        r.ok(bool(good), str(what))
    if not n:
        if r.sp.get("tier") == "old":
            return r.skip("one of the 14 old kinds: its own checks are test_hollow_body_devices.py's and test_hollow_work_devices.py's")
        if r.sp.get("live"):
            return r.fail("tests/kinds/%s.py checks nothing: a live kind has checks of its own" % r.kind)
        r.skip("tests/kinds/%s.py is still a stub" % r.kind)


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
    "U-M": ("every mode is reached by her own scores", um),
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


def run_kind(kind, only=None, verbose=True):
    """One kind: its Run, done."""
    seed = seed_for(kind)
    if verbose:
        print("\n== %s (seed %d)" % (kind, seed), flush=True)
    r = Run(kind, seed, verbose)
    t0 = time.process_time()
    if r.sp is None or r.k is None:
        r.at = "U1"
        r.fail("there is no such kind (kindspec row: %s; registered class: %s)" % (r.sp is not None, r.k is not None))
        return r
    r.cpu = {}
    for key, (what, fn) in CHECKS.items():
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
            r.fail("the check broke: %s" % tb[-1])
            for line in tb[-9:-1]:
                print("         " + line, flush=True)
        r.cpu[key] = round(time.process_time() - t, 3)
    r.secs = time.process_time() - t0
    return r


def last_words(r, only):
    """How to have a failed run again."""
    bad = sorted({c for s, c, _ in r.out if s == "FAIL"}, key=list(CHECKS).index)
    if bad:
        print("     again: FUZZ_SEED=%d python3 -B tests/test_hollow_kind.py --kind %s --only %s" % (r.seed, r.kind, ",".join(bad)))


def main(argv=None):
    ap = argparse.ArgumentParser(add_help=True, description=__doc__.split("\n\n")[0])
    ap.add_argument("--kind")
    ap.add_argument("--only")
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--respec", action="store_true")
    ap.add_argument("-v", action="store_true", dest="verbose")
    a = ap.parse_args(argv)
    if a.list:
        for key, (what, _fn) in CHECKS.items():
            print("%-4s %s" % (key, what))
        return 0
    if a.respec:
        got = K.write_specs()
        print("%d kinds, %d specs -> %s" % (len(got), sum(len(v) for v in got.values()), K.SPECS_PATH))
        return 0
    only = [x.strip().upper() for x in a.only.split(",")] if a.only else None
    keys = [x.strip() for x in a.kind.split(",")] if a.kind else [k for k in KS.BLOCK_ORDER if a.all or KS.SPECS[k]["live"]]
    fails = 0
    for key in keys:
        r = run_kind(key, only, verbose=bool(a.kind) or a.verbose)
        n = {s: sum(1 for x in r.out if x[0] == s) for s in ("ok", "FAIL", "skip")}
        fails += n["FAIL"]
        if not (a.kind or a.verbose):
            for s, c, text in r.out:
                if s != "ok":
                    print("%-5s%-4s %s: %s" % (s, c, key, text))
        print("%s: %d ok, %d failed, %d skipped, %.2f s of CPU %s" % (key, n["ok"], n["FAIL"], n["skip"], r.secs, r.cpu))
        last_words(r, only)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
