"""Broken copies of the kinds, for tests/test_hollow_kind.py --self-test: each is one fault a device package could make, and
the check that has to turn red for it - a check that stays green over its fault proves nothing.

A case is (check, kind, the fault, what the red line says, how it is broken).  How: a dict of
    methods(base) -> {name: method}   a subclass of the kind's class with these methods in place of its own
    row    {field: value}             the row says this instead (value may be fn(old value))
    whole  how                        what the unbroken copy is (default: the kind as it is)
    patch  [(module, name, value)]    one name of the framework replaced (a fault the kinds are guarded from by the engine)
    file   module                     instead of the kind's tests/kinds/<key>.py
    with   fn() -> a context manager  what has to be there meanwhile (a demo kind in the registry)
SOUND holds the other half: copies that are out of the ordinary and right, on which the check may not turn red.
WORLD is (kind, the fault, what the red line says, how) for --self-test --world, each a scene of kinds/_world.py; there
    there  fn(w) -> a context manager  something done to the machine that stands in the world meanwhile
Everything is put back after the case.  The kinds are the 14 old ones (and a stub where none of them has the thing): the faults
wrap whatever the kind does, so they stay faults when its module is rewritten."""
import contextlib
import copy
import os
import shutil
import sys
import tempfile
import types

from . import CM, D, ECO, GH, KS, LG, P
from sentient.hollow import captive_lines as CL
from sentient.life import body as LB
from sentient.world import blocks as B


def _med(n):
    return n.d.setdefault("med", {})


def tick(extra):
    """The kind's own tick, and then extra(self, H, hive, dev, slot, n, ah, h, now) -> more event words or None."""
    def make(base):
        def tick_(self, H, hive, dev, slot, n, ah, dtc, now):
            evs = list(base.tick(self, H, hive, dev, slot, n, ah, dtc, now) or ())
            return evs + list(extra(H, hive, dev, slot, n, ah, dtc / GH, now) or ())
        return {"tick": tick_}
    return make


def bg(extra):
    def make(base):
        def bg_(self, H, hive, dev, slot, nid, sm, dtc, now):
            got = base.bg(self, H, hive, dev, slot, nid, sm, dtc, now)
            extra(H, hive, dev, slot, nid, sm, dtc, now)
            return got
        return {"bg": bg_}
    return make


def add(name, rate, until=1.0):
    def extra(H, hive, dev, slot, n, ah, h, now):
        med = _med(n)
        v = float(med.get(name) or 0.0)
        med[name] = min(max(until, v), v + rate * h)
    return extra


def _bleed(H, hive, dev, slot, n, ah, h, now):
    n.body.blood = max(0.0, n.body.blood - 900.0 * h)


def _stray(H, hive, dev, slot, n, ah, h, now):
    return ("nonsense",) if h > 0 else ()


def _nobody_draws_it(H, hive, dev, slot, n, ah, h, now):
    H.s.app.broadcast({"t": "fx", "kind": "hollow_broken_copy", "pos": list(dev["a"])})


def _deaf(base):
    """Her will never reaches the machine: every will flag is taken off her hold before the tick reads it."""
    def tick_(self, H, hive, dev, slot, n, ah, dtc, now):
        kept = {f: ah.pop(f) for f in list((KS.field(self.kind, "mind", 2) or {}).get("will", {}).values()) if f in ah}
        try:
            return base.tick(self, H, hive, dev, slot, n, ah, dtc, now)
        finally:
            ah.update(kept)
    return {"tick": tick_, "eco_units": lambda self, hive, dev, res, occ: float(len(occ))}


def _mute(base):
    def tick_(self, *a, **kw):
        base.tick(self, *a, **kw)
        return []
    return {"tick": tick_}


def _st0(base):
    return {"st0": lambda self, dev: dict(base.st0(self, dev), stray=1)}


def _snap(extra):
    def make(base):
        return {"snap": lambda self, H, dev, slot, n, ah: dict(base.snap(self, H, dev, slot, n, ah) or {}, **extra(n))}
    return make


def _vitals(base):
    return {"vitals": lambda self, H, dev, slot, n, sm: dict(base.vitals(self, H, dev, slot, n, sm) or {}, **({"here": 1} if n is not None else {}))}


def _vals_write(base):
    """The panel's reading counts itself on the device's record: looking is not free of consequence any more."""
    own = getattr(base, "vals", None)

    def vals(self, H, hive, dev, slot, n, sm):
        dev.setdefault("proc", {})["looked"] = dev.setdefault("proc", {}).get("looked", 0) + 1
        return own(self, H, hive, dev, slot, n, sm) if callable(own) else {}
    return {"vals": vals}


def _units(f):
    return lambda base: {"eco_units": lambda self, hive, dev, res, occ: f * (len(occ) if self.slots else 1)}


def _string(f=1.0):
    """A wheel whose row gives the rate of the whole string, however many walk in it (its eco_units says 1); f: what it says instead."""
    return lambda base: {"eco_units": lambda self, hive, dev, res, occ: f if occ else 0.0}


def _reads(H, hive, dev, slot, nid, sm, dtc, now):
    H.s.npcs.load_record(nid)


def _jump(H, hive, dev, slot, nid, sm, dtc, now):
    med = sm.setdefault("med", {})
    med["strain"] = min(1.0, float(med.get("strain") or 0.0) + (0.05 if dtc > 60.0 else 0.0))


def _asleep(base):
    return {"restart": lambda self, H, hive, dev, by=None, **kw: True}


def _greedy(base):
    def restart(self, H, hive, dev, by=None, **kw):
        ECO.draw(hive, "plates", 1.0)
        ECO.resume(dev, by, hive=hive)
        return True
    return {"restart": restart}


def _aches(rate):
    """Her head aches, rate a game hour (what the body lets fade of a pain in a second is made up for)."""
    def make(base):
        def tick(self, H, hive, dev, slot, n, ah, dtc, now):
            got = base.tick(self, H, hive, dev, slot, n, ah, dtc, now)
            p = n.body.parts["head"]
            p["pain"] = min(0.45, p["pain"] + rate * dtc / GH + (0.002 * dtc if p["pain"] > 0 else 0.0))
            return got
        return {"tick": tick}
    return make


_HEAD = lambda m: dict(m, **{"body.head_pain": {"in": 0.12, "cap": 0.5}})  # noqa: E731


def _rests(on, off):
    """A ledger-fed loom that works `on` game hours at a stretch and rests `off`, at the row's mean rate."""
    def make(base):
        def work(self, H, hive, dev, dtc, now):
            dev["st"]["on"] = True
            t0 = dev["proc"].setdefault("began", now - dtc)
            at = lambda t: (int((t - t0) / GH // (on + off)) * on + min(on, (t - t0) / GH % (on + off)))      # noqa: E731
            LG.put(hive, "silk", ECO.made(H, hive, dev, "silk", 1.0) * (at(now) - at(now - dtc)) * (on + off) / on, dev)
            return True
        return {"work": work}
    return make


def _keeps_a_garment(base):
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        got = base.on_enter(self, H, hive, dev, slot, n, ah, now)
        n.outfit = dict(list(n.outfit.items())[1:])
        return got
    return {"on_enter": on_enter}


def _spinner(f=lambda v: v, share=1.0):
    """A loom that gives its silk to the ledger as a factory kind does (its tray, the belts), this share of the row's rate; f: what
    becomes of what lies in the tray after every beat, and nobody says so."""
    def make(base):
        def work(self, H, hive, dev, dtc, now):
            dev["st"]["on"] = True                          # (the switch: an old loom's says that somebody works at it)
            LG.put(hive, "silk", share * ECO.made(H, hive, dev, "silk", dtc / GH), dev)
            tray = dev.setdefault("tray", {})
            tray["silk"] = f(float(tray.get("silk") or 0.0))
            return True
        return {"work": work}
    return make


def _flask(share=1.0):
    """A loom whose silk gathers in a flask of its own until a Wright cuts it down (a chore of the row, `cut`); share: how much
    of it the Wright's hands then hold."""
    def make(base):
        def work(self, H, hive, dev, dtc, now):
            dev["st"]["on"] = True
            pr = dev.setdefault("proc", {})
            pr["flask"] = float(pr.get("flask") or 0.0) + ECO.made(H, hive, dev, "silk", dtc / GH)
            return True

        def cut(self, H, hive, dev, by=None, **kw):
            n = float(dev["proc"].get("flask") or 0.0)
            if not D.hive_hand(H, hive, by) or n <= 0.0:
                return False
            dev["proc"]["flask"] = 0.0
            LG.put(hive, "silk", share * n, dev)
            return True
        return {"work": work, "cut": cut}
    return make


def _rack(share=1.0):
    """A loom whose work is flasks of blood drops: they stand in its own rack (its tray, which no belt empties: logistics.FLUIDS) until
    a Wright cuts whole ones down; share: how much of a flask reaches the bank."""
    def make(base):
        def work(self, H, hive, dev, dtc, now):
            dev["st"]["on"] = True
            tray = dev.setdefault("tray", {})
            tray["haem"] = float(tray.get("haem") or 0.0) + ECO.made(H, hive, dev, "haem", dtc / GH)
            dev.setdefault("proc", {})["flask"] = tray["haem"]
            return True

        def cut(self, H, hive, dev, by=None, **kw):
            whole = int(float((dev.get("tray") or {}).get("haem") or 0.0))
            if not D.hive_hand(H, hive, by) or whole < 1:
                return False
            dev["tray"]["haem"] -= whole
            dev["proc"]["flask"] = dev["tray"]["haem"]
            ECO.put(hive, "haem", share * whole, dev)
            return True
        return {"work": work, "cut": cut}
    return make


def _whole_flasks(v):
    v = _cut_row(v)
    v[-1]["when"] = [["dev.proc.flask", ">=", 1.0]]
    return v


_HAEM = {"makes": lambda m: {"haem": 5.8}, "mult": lambda m: ("perfusion",), "tray": lambda t: {"haem": 9}, "chores": _whole_flasks}


def _hums(f=1.0, whole=False):
    """A wheel that calms its deck while its hum lasts, a minute and a half once something has set it off (proc.hum: the clock
    seconds left of it) - as much for each who walks in it, or as much for all of them (whole); f: times what its row says."""
    def make(base):
        def eco_units(self, hive, dev, res, occ):
            n = f * (1.0 if whole else len(occ))
            return None if res != "calm" else n if float((dev.get("proc") or {}).get("hum") or 0.0) > 0.0 else 0.0

        def work(self, H, hive, dev, dtc, now):
            got = base.work(self, H, hive, dev, dtc, now)
            pr = dev.setdefault("proc", {})
            pr["hum"] = max(0.0, float(pr.get("hum") or 0.0) - dtc)
            return got
        return {"eco_units": eco_units, "work": work}
    return make


def _hum(bed, her, t):
    if t < 1.0:
        bed.dev.setdefault("proc", {})["hum"] = 90.0


_CALM = {"makes": lambda m: dict(m, calm=0.15)}


def _cut_row(v):
    """The loom's chores and `cut`, a row like its own collect."""
    v = copy.deepcopy(list(v))
    v.append(dict(copy.deepcopy(next(c for c in v if c["job"] == "collect")), job="cut", fn="cut", when=[["dev.proc.flask", ">=", 0.1]]))
    return v


def _table(rate):
    """It calls her, so and so often a game hour: the calls of the last day, a number a voice (a med field that is a table)."""
    def extra(H, hive, dev, slot, n, ah, h, now):
        calls = _med(n).setdefault("calls", {})
        calls["mother"] = float(calls.get("mother") or 0.0) + rate * h
    return tick(extra)


_CALLS = {"med": lambda m: dict(m, calls={"in": 0.06})}


def _only_pale(rate):
    """It draws on her plasma, from a woman who is short of blood alone."""
    def extra(H, hive, dev, slot, n, ah, h, now):
        if n.body.blood_loss > 0.05:
            med = _med(n)
            med["plasma"] = min(0.5, float(med.get("plasma") or 0.0) + rate * h)
    return tick(extra)


_PLASMA = {"med": lambda m: dict(m, plasma={"in": 0.05, "cap": 0.5})}


def _file(checks=((True, "of its own"),), **names):
    """A kind's own file with these names in it (REACH, GOES_ON)."""
    m = _own(*checks)
    for k, v in names.items():
        setattr(m, k, v)
    return m


def _spares(heed=("stop", "hand"), units=True, ease=False, driven=False, past=None):
    """The wheel as the rules want it: it leaves a woman alone at the row's stop (strain 0.5) and once a hand has stopped it, and
    counts on neither.  heed, units, ease, driven: the one rule a copy breaks.  past(body): a stop about her body beside it."""
    def still(dev, med):
        return ("stop" in heed and float((med or {}).get("strain") or 0.0) >= 0.5) or \
               ("hand" in heed and bool((dev.get("proc") or {}).get("stopped"))) or \
               ("stop" in heed and bool((dev.get("proc") or {}).get("past")))

    def make(base):
        def tick_(self, H, hive, dev, slot, n, ah, dtc, now):
            if driven and (dev.get("proc") or {}).get("driven"):
                add("strain", 0.3)(H, hive, dev, slot, n, ah, dtc / GH, now)
            if past is not None:
                dev.setdefault("proc", {})["past"] = bool(past(n.body))
            if still(dev, n.d.get("med")):
                ah["walking"] = False
                return []
            return base.tick(self, H, hive, dev, slot, n, ah, dtc, now)

        def eco_units(self, hive, dev, res, occ):
            return float(sum(1 for o in occ if not units or not (o["failing"] or still(dev, o["med"]))))

        def act(self, H, hive, dev, a, slot, by, conn):
            dev.setdefault("proc", {})["driven"] = driven
            return base.act(self, H, hive, dev, a, slot, by, conn)
        return dict({"tick": tick_, "eco_units": eco_units, "act": act}, **({"ease": tick_} if ease else {}))
    return make


_STOP = {"stops": [[["med.strain", ">=", 0.5]]]}


_PULSE = {"stops": [[["body.hr", ">", 130.0]]]}             # (what a body reckons anew at every step)
_BLEEDS = {"stops": [[["body.bleeding", ">", 0.0]]]}        # (what closes by itself)


def _spared(row=_STOP, past=None, **kw):
    return {"methods": _spares(past=past, **kw), "row": row, "whole": {"methods": _spares(past=past), "row": row}}


def _races(body):
    return body.hr > 130.0


def _open_cut(body):
    return any(p["bleed"] > 0.0 for p in body.parts.values())


def _twice_told(base):
    """Whenever it pulses her it sends another word of its own in the same breath."""
    def tick_(self, *a, **kw):
        evs = list(base.tick(self, *a, **kw) or ())
        return evs + ["slump"] * ("pulse" in evs)
    return {"tick": tick_}


# ---------------------------------------------------------------- the mind suite's demo kind: a factory kind whatever else is live
STRAND = "strand"


@contextlib.contextmanager
def strand():
    """tests/test_hollow_minds2.py's own kind, with a mind, lines and a will flag of its own, in the registry until the block ends."""
    import hollowstand as HS
    import test_hollow_minds2 as TM
    tables = [(t, dict(t)) for t in (CL.LINES, CL.THOUGHTS, CM.P_DEVICE, CM.PAINS)]
    merged = CL.KLINES, CM.KLINES
    TM.strand_kind()
    try:
        yield
    finally:
        CM.unload_mind(STRAND)
        HS.forget_kind(STRAND)
        for t, was in tables:
            t.clear()
            t.update(was)
        CL.KLINES, CM.KLINES = merged


@contextlib.contextmanager
def strand_with_files():
    """And a module and a row of its own on the disk, the row with a word no text of the Hollow may have."""
    import test_hollow_lines as TL
    tmp = tempfile.mkdtemp(prefix="strand_")
    m = types.ModuleType("kinds._dev_strand")
    m.__file__ = os.path.join(tmp, "sentient", "hollow", "dev_strand.py")
    os.makedirs(os.path.join(tmp, "sentient", "hollow", "kspec"))
    for name, text in ((m.__file__, '"""The ring."""\n'), (os.path.join(tmp, "sentient", "hollow", "kspec", "strand.py"),
                                                          'ROW = dict(key="strand", describe="A ring of %s seats.")\n' % TL.SEXUAL[0])):
        with open(name, "w", encoding="utf-8") as f:
            f.write(text)
    sys.modules[m.__name__] = m
    try:
        with strand():
            yield
    finally:
        sys.modules.pop(m.__name__, None)
        shutil.rmtree(tmp, ignore_errors=True)


def _mind(**kw):
    """The demo kind with fields of its mind row replaced."""
    return {"with": strand, "row": {"mind": lambda m: dict(m, **kw)}}


def _lines(f):
    """The demo kind with its lines altered: f(the table) -> what is new in it (None: a key that goes)."""
    def new(old):
        out = dict(old)
        for k, v in f(old).items():
            out.pop(k, None)
            if v is not None:
                out[k] = v
        return out
    return {"with": strand, "patch": [(CL, "LINES", new)]}


def _slang(old):
    import test_hollow_lines as TL
    first = old["strand.bell"]
    return {"strand.bell": first[:3] + [("That bell again, %s." % TL.MODERN[0], first[3][1])]}


def _own(*rows, **kw):
    m = types.ModuleType("kinds._own")
    if kw.get("breaks"):
        def checks(ctx):
            raise KeyError("a check with a fault of its own")
    else:
        def checks(ctx):
            return list(rows)
    m.checks = checks
    return m


INTIMATE = next(p for p, v in LB.PARTS.items() if v[5])         # (the body model's own flag; no kind may name one)

_SILK = {"makes": lambda m: {"silk": m["silk"]}}
# where the ledger's bank is, a machine that makes up for a dark deck with more hands
_BRIGHT = lambda base: {"eco_units": lambda self, hive, dev, res, occ: len(occ) * 0.6 / max(0.05, min(0.6, ECO.power_at(hive, dev)))}  # noqa: E731

CASES = [
    ("U1", "cradle", "its st0 gives a key its row does not name", "st0 gives", {"methods": _st0}),
    ("U1", "cradle", "it is registered over a bare class of the framework's", "its own class is registered", {"methods": lambda base: {
        "__module__": "sentient.hollow.dev_basic"}}),
    ("U1", "loom", "its class has three places and its row one", "differ on slots", {"methods": lambda base: {"slots": 3}}),
    ("U2", "loom", "it strains her at twice the row's rate", r"med.strain moved .*the row says", {"methods": tick(add("strain", 0.05))}),
    ("U2", "loom", "it takes something of her its row does not name", r"\bhb\b", {"methods": tick(add("hb", 0.04))}),
    ("U2", "loom", "it gives her a headache at twice the row's rate", r"body.head_pain moved .*off by \+", {
        "methods": _aches(0.24), "row": {"med": _HEAD}, "whole": {"methods": _aches(0.12), "row": {"med": _HEAD}}}),
    ("U2", "loom", "its calls, a table of numbers, at twice the row's rate", r"med\.calls moved .*off by \+", {"methods": _table(0.12), "row": _CALLS,
        "whole": {"methods": _table(0.06), "row": _CALLS}}),
    ("U2", "loom", "it draws on a pale woman alone, and nobody says so", r"med\.plasma", {"methods": _only_pale(0.05), "row": _PLASMA,
        "whole": {"methods": _only_pale(0.05), "row": _PLASMA, "file": _file(REACH={"woman": lambda bed, her, t: her.set(blood_loss=0.12)})}}),
    ("U2", "organ", "it wears her voice past the row's cap", r"rose to .* its cap is 0.3", {"methods": tick(add("hoarse", 0.6)), "row": {
        "med": lambda m: dict(m, hoarse=dict(m["hoarse"], **{"in": 0.66, "cap": 0.3}))}}),
    ("U3", "loom", "it bleeds her and never stops", r"died|put back|blood", {"methods": tick(_bleed)}),
    ("U4", "loom", "a word of its row is never sent", r"never reached anyone", {"methods": _mute}),
    ("U4", "loom", "it sends a word its row does not have", r"it sends 'nonsense'", {"methods": tick(_stray)}),
    ("U4", "loom", "a word whose mode another word of the same second comes over", r"'pulse'.*in the same second came 'slump'", {
        "methods": _twice_told}),
    ("U5", "cradle", "its resin is no thing of the game", r"goes out as", {"patch": [
        (LG, "ITEM_OF", lambda old: dict(old, resin=("no_such_thing", 1.0)))]}),
    ("U5", "loom", "its tray has no end", r"its tray holds", {"methods": _spinner(lambda v: v + 40.0), "whole": {"methods": _spinner()}}),
    ("U5", "cradle", "it sends an fx no browser draws", r"names hollow_broken_copy", {"methods": tick(_nobody_draws_it), "says": "hollow_broken_copy"}),
    ("U6", "frame", "its verbs are answered and nothing happens", r"halt .*answered, and changes nothing", {
        "methods": lambda base: {"act": lambda self, *a, **kw: True}, "patch": [(ECO, "sabotage", lambda old: lambda *a, **kw: True)]}),
    ("U6", "cradle", "looking at it writes on its record", r"proc\.looked", {"methods": _vals_write}),
    ("U7", "loom", "the snapshot has a key only while she is worn", r"snap gives", {"methods": _snap(
        lambda n: {"zz": 1} if n.body.energy < 0.4 else {})}),
    ("U7", "loom", "the snapshot has a number that is none", r"nan|finite", {"methods": _snap(lambda n: {"zz": float("nan")})}),
    ("U7", "loom", "its panel numbers are there only while she is in the world", r"only in the world", {"methods": _vitals}),
    ("U8", "loom", "a long step out of the world is not the short ones", r"strain", {"methods": bg(_jump)}),
    ("U9", "loom", "it reads her record at every step out of the world", r"the kind itself reads [1-9]", {"methods": bg(_reads)}),
    ("U-E", "cradle", "it makes a fifth more than its row says", r"resin: .*off by \+20", {"methods": _units(1.2)}),
    ("U-E", "loom", "its tray leaks", r"^silk: .*off by -", {"methods": _spinner(lambda v: 0.97 * v), "whole": {"methods": _spinner()}}),
    ("U-E", "lung", "it breathes as well on a dark deck", r"on a SHED deck: pneuma", {"methods": _BRIGHT}),
    ("U-E", "loom", "the Wright who cuts its flask down spills half", r"^silk: .*off by -", {"methods": _flask(0.5), "row": dict(_SILK, chores=_cut_row),
        "whole": {"methods": _flask(), "row": dict(_SILK, chores=_cut_row)}}),
    ("U-E", "dynamo", "half the rate its row gives the whole string", r"power: .*off by -", {"methods": _string(0.5), "whole": {"methods": _string()}}),
    ("U-E", "loom", "its file says that half of the rate is due, and it gives all of it", r"^silk: .*its RATE says .*off by \+", {
        "methods": _spinner(), "row": _SILK, "file": _file(RATE={"silk": lambda bed: 0.5}),
        "whole": {"methods": _spinner(share=0.5), "row": _SILK, "file": _file(RATE={"silk": lambda bed: 0.5})}}),
    ("U-E", "vine", "it drinks half of what its row says", r"of water a game hour.*off by", {"methods": lambda base: {
        "eco_units": lambda self, hive, dev, res, occ: 0.5 if res == "water" else 1.0}}),
    ("U-E", "loom", "a tenth of its rack is spilled as it is cut down", r"^haem: .*off by -", {"methods": _rack(0.9), "row": _HAEM,
        "whole": {"methods": _rack(), "row": _HAEM}}),
    ("U-E", "dynamo", "a line that only an event makes, and no word of how to bring it on", r"calm: .*REACH\['line:calm'\]", {
        "methods": _hums(), "row": _CALM, "whole": {"methods": _hums(), "row": _CALM, "file": _file(REACH={"line:calm": _hum})}}),
    ("U-E", "dynamo", "a line by an event at twice the row's number", r"^calm rose from", {
        "methods": _hums(2.0), "row": _CALM, "file": _file(REACH={"line:calm": _hum}),
        "whole": {"methods": _hums(), "row": _CALM, "file": _file(REACH={"line:calm": _hum})}}),
    ("U-S", "dynamo", "it walks her on at its own stop", r"at its stop, med\.strain >= 0\.5, it goes on with her: med\.strain", _spared(heed=("hand",))),
    ("U-S", "dynamo", "it counts on her at its own stop", r"at its stop, .* she still makes .*power", _spared(units=False)),
    ("U-S", "dynamo", "it walks her on while her heart races", r"at its stop, body\.hr > 130.*, it goes on with her: med\.strain", _spared(
        _PULSE, _races, heed=("hand",))),
    ("U-S", "dynamo", "it walks her on while a cut of hers is open", r"at its stop, body\.bleeding > 0.*, it goes on with her: med\.strain", _spared(
        _BLEEDS, _open_cut, heed=("hand",))),
    ("U-S", "dynamo", "eased by the floor, she is walked on", r"while the floor eases her, it goes on with her: med\.strain", _spared(ease=True)),
    ("U-S", "dynamo", "stopped by a hand, it runs on", r"a player's hand has stopped it, it goes on with her: med\.strain", _spared(heed=("stop",))),
    ("U-S", "dynamo", "at its stop the player's jam sets it on her again", r"at its stop, .* after the player's jam: med\.strain", _spared(driven=True)),
    ("U-S", "dynamo", "its stop lies past the mark at which the Cantor takes her out", r"the Cantor takes her out at", {"row": {
        "stops": [[["body.thirst", ">=", 0.6]]], "exit": lambda e: list(e) + [([["body.thirst", ">=", 0.5]], ("berth",), "spent")]}}),
    ("U-W", "loom", "her will never reaches it", r"changes nothing", {"methods": _deaf}),
    ("U-W", "loom", "its row names a factor its code has not", r"reads says x", {"row": {
        "mind": lambda m: dict(m, reads={"resist": "her hands slowed (x (1 - 0.05 resist))"})}}),
    ("U-C", "cocoon", "its restart says yes and does nothing", r"still to be done", {"methods": _asleep}),
    ("U-C", "cocoon", "its restart takes a plate its row does not name", r"plates", {"methods": _greedy}),
    ("U-C", "cocoon", "anybody's hand does its chores", r"the player did it", {"patch": [(D, "hive_hand", lambda old: lambda H, hive, by: True)]}),
    ("U-M", "loom", "a mode of its mind that nothing ever brings on", r"never reached by her own scores.*reckon", {"patch": [
        (CM, "KIND_MODES", lambda old: dict(old, loom=tuple(old["loom"]) + ("reckon",)))]}),
    ("MIND", STRAND, "its row names a line nobody wrote", r"test_hollow_minds2: no line hum", _mind(lines=("enter", "endure", "hum"))),
    ("MIND", STRAND, "a word of its row has no line", r"test_hollow_minds2: bell no line", _lines(lambda old: {"strand.bell": None})),
    ("MIND", STRAND, "three lines where four are asked", r"test_hollow_lines: .*short: .*strand\.bell", _lines(lambda old: {
        "strand.bell": old["strand.bell"][:3]})),
    ("MIND", STRAND, "a word of today in a line", r"test_hollow_lines: no modern slang.*strand\.bell", _lines(_slang)),
    ("MIND", STRAND, "lines no row names", r"mind\.lines does not name it", _lines(lambda old: {"strand.hum": list(old["strand.watch"])})),
    ("MIND", STRAND, "nobody says a word at the sight of it", r"no line 'sight\.strand'", _lines(lambda old: {"sight.strand": None})),
    ("MIND", STRAND, "a mode told in another machine's words", r"in the mode 'doze' she is .*another machine", _mind(
        modes=("endure", "falter", "whisper", "watch", "slump", "despair", "panic", "doze"))),
    ("MIND", STRAND, "a persona that does not speak to her", r"PERSONA begins", {"with": strand, "patch": [
        (CM, "P_DEVICE", lambda old: dict(old, strand="She sits" + old["strand"][len("You sit"):]))]}),
    ("MIND", STRAND, "a will flag under a name the framework keeps in her hold", r"the will flag 'slot' is a name the framework", _mind(
        will={"falter": "slot"}, reads={"slot": "x (1 - 0.35 slot)"}, bg={"slot": 0.15})),
    ("MIND", STRAND, "a will flag that is nothing out of the world", r"mind\.bg has no number for 'falter'", _mind(bg={})),
    ("MIND", STRAND, "a will flag nobody says the use of", r"mind\.reads does not say what 'falter'", _mind(reads={})),
    ("MIND", STRAND, "neighbours within reach, and none beside her", r"social\.adjacent None", {"with": strand, "row": {
        "social": lambda x: dict(x, adjacent=None)}}),
    ("MIND", STRAND, "a word in its files the Hollow may not use", r"kspec/strand\.py:1", {"with": strand_with_files, "methods": lambda base: {
        "__module__": "kinds._dev_strand"}, "whole": {}}),
    ("G1", "loom", "it is said to touch her where nothing may", r"intimate", {"methods": lambda base: {"touches": ((INTIMATE, "pressure", 0.2),)}}),
    ("G4", "loom", "it takes whoever it is given", r"is refused by put", {"patch": [(D, "target_ok", lambda old: lambda *a, **kw: True)]}),
    ("G4", "loom", "it takes a woman who carries a child", r"preg", {"patch": [(D, "takeable", lambda old: lambda *a, **kw: True)]}),
    ("G5", "loom", "it keeps a garment of hers", r"dressed as she came", {"methods": _keeps_a_garment}),
    ("OWN", "loom", "a check of its own that does not hold", r"what only a loom does", {"file": _own((False, "what only a loom does"))}),
    ("OWN", "loom", "a check of its own that breaks", r"the check broke: KeyError", {"file": _own(breaks=True)}),
    ("OWN", "loom", "no check of its own", r"checks nothing", {"file": _own()}),
]
# (check, kind, what is out of the ordinary, how): right all the same
SOUND = [
    ("U2", "loom", "her head aches as the row says", {"methods": _aches(0.12), "row": {"med": _HEAD}}),
    ("U5", "loom", "it hands its silk on by its tray", {"methods": _spinner(), "row": _SILK}),
    ("U-E", "loom", "it hands its silk on by its tray", {"methods": _spinner(), "row": _SILK}),
    ("U-E", "loom", "it works an hour and rests a quarter, at the row's rate over a session", {"methods": _rests(1.0, 0.25), "row": _SILK}),
    ("U-E", "loom", "it gives half while half is due, and its file says when", {"methods": _spinner(share=0.5), "row": _SILK, "file": _file(
        RATE={"silk": lambda bed: 0.5})}),
    ("U-E", "loom", "a Wright brings its silk down", {"methods": _flask(), "row": dict(_SILK, chores=_cut_row)}),
    ("U-E", "dynamo", "its row gives the rate of the whole string", {"methods": _string()}),
    ("U-E", "loom", "its flasks stand in its own rack until a Wright cuts them down", {"methods": _rack(), "row": _HAEM}),
    ("U-E", "dynamo", "its deck is calm only while it hums, and its file sets that off", {"methods": _hums(), "row": _CALM, "file": _file(
        REACH={"line:calm": _hum})}),
    ("U-E", "dynamo", "it hums as loud with one in it as with three", {"methods": _hums(whole=True), "row": {"makes": lambda m: dict(m, calm=0.45)},
                                                                     "file": _file(REACH={"line:calm": _hum})}),
    ("U-C", "cocoon", "its restart takes water from the cisterns", {"row": {"chores": lambda v: [
        dict(c, needs=dict(c["needs"], water=1.0)) if c["job"] == "restart" else c for c in v]}}),
    ("U2", "loom", "its calls are a table of numbers", {"methods": _table(0.06), "row": _CALLS}),
    ("U2", "loom", "it draws on a pale woman alone, and its file says so", {"methods": _only_pale(0.05), "row": _PLASMA, "file": _file(REACH={
        "woman": lambda bed, her, t: her.set(blood_loss=0.12)})}),
    ("U-S", "dynamo", "it leaves her alone wherever it should", {"methods": _spares(), "row": _STOP}),
    ("U-S", "dynamo", "it leaves her alone while her heart races", {"methods": _spares(past=_races), "row": _PULSE}),
    ("U-S", "dynamo", "it leaves her alone while a cut of hers is open", {"methods": _spares(past=_open_cut), "row": _BLEEDS}),
    ("U-S", "dynamo", "it goes on at its stop, and its file says why", {"methods": _spares(units=False), "row": _STOP, "file": _file(GOES_ON={
        "power": "the wheel runs on by its own weight", "heat": "and warms its axle"})}),
    ("MIND", STRAND, "a factory kind as it should be", {"with": strand}),
]


# ---------------------------------------------------------------- in the real session
def _raises(H, hive, dev, slot, n, ah, h, now):
    raise RuntimeError("a tick with a fault of its own")


def _shuts(H, hive, dev, slot, n, ah, h, now):
    for conn, _pos in list(H.devices.panels.values()):
        P.close(H.devices, conn)


def _nan(H, hive, dev, slot, nid, sm, dtc, now):
    sm.setdefault("med", {})["strain"] = float("nan")


def _far_off(base):
    def body_at(self, dev, slot, n=None):
        p, yaw = base.body_at(self, dev, slot, n)
        return [p[0] + 9.0, p[1], p[2]], yaw
    return {"body_at": body_at}


def _bites(base):
    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        if n is not None:
            n.body.blood = max(0.0, n.body.blood - 1500.0)
        return base.on_free(self, H, hive, dev, slot, nid, n, by, how)
    return {"on_free": on_free}


@contextlib.contextmanager
def _walled(w):
    """Its stand is a place inside the machine."""
    was, w.dev["stand"] = w.dev.get("stand"), list(w.dev["a"])
    try:
        yield
    finally:
        w.dev["stand"] = was


@contextlib.contextmanager
def _clenched(w):
    """What lets her out says so and does not."""
    w.D.free_slot_by = lambda *a, **kw: True
    try:
        yield
    finally:
        del w.D.free_slot_by


WORLD = [
    ("loom", "another machine's block stands at its anchor", r"stands block \d+, not its own", {"patch": [
        (B, "HOLLOW_DEVICE", lambda old: dict(old, loom=old["frame"]))]}),
    ("loom", "st0 gives a key its record has not", r"its record lacks stray", {"row": {"st": lambda st: dict(st, stray=0)}}),
    ("loom", "its stand is inside it", r"nobody can stand at its stand", {"there": _walled}),
    ("loom", "she is held nine metres off", r"\(9\.\d\d m from her place", {"methods": _far_off}),
    ("loom", "three kilobytes of her a tick", r"the browsers are told .*\(3\d\d\d bytes", {"methods": _snap(lambda n: {"zz": "x" * 3000})}),
    ("loom", "a panel of twenty kilobytes", r"its panel's spec is 2\d\d\d\d bytes", {"row": {"describe": "It hums. " * 2300}}),
    ("loom", "its tick closes the panel", r"closed under the player", {"methods": tick(_shuts)}),
    ("loom", "its tick breaks", r"\d+ x RuntimeError", {"methods": tick(_raises)}),
    ("dynamo", "its axle is freed in word alone", r"still open after it was done", {"methods": lambda base: {"unjam": lambda self, *a, **kw: True}}),
    ("dynamo", "nobody's hand frees its axle", r"refused to", {"methods": lambda base: {"unjam": lambda self, *a, **kw: False}}),
    ("loom", "out of the world her strain is no number", r"not finite: \['strain'\]", {"methods": bg(_nan)}),
    ("loom", "it says that she is free and keeps her", r"her release does not end", {"there": _clenched}),
    ("loom", "it bleeds her as she goes", r"guard put back what it did", {"methods": _bites}),
    ("loom", "a check of its own in the world that does not hold", r"world\(ctx, w\): what a loom does in the world", {"file": _file(
        world=lambda ctx, w: ctx.check(False, "what a loom does in the world"))}),
]
