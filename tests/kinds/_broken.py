"""Broken copies of the kinds, for tests/test_hollow_kind.py --self-test: each is one fault a device package could make, and
the check that has to turn red for it - a check that stays green over its fault proves nothing.

A case is (check, kind, the fault, what the red line says, how it is broken).  How: a dict of
    methods(base) -> {name: method}   a subclass of the kind's class with these methods in place of its own
    row    {field: value}             the row says this instead (value may be fn(old value))
    whole  how                        what the unbroken copy is (default: the kind as it is)
    patch  [(module, name, value)]    one name of the framework replaced (a fault the kinds are guarded from by the engine)
    file   module                     instead of the kind's tests/kinds/<key>.py
SOUND holds the other half: copies that are out of the ordinary and right, on which the check may not turn red.
Everything is put back after the case.  The kinds are the 14 old ones (and a stub where none of them has the thing): the faults
wrap whatever the kind does, so they stay faults when its module is rewritten."""
import types

from . import CM, D, ECO, GH, KS, LG
from sentient.life import body as LB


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


def _spinner(f=lambda v: v):
    """A loom that gives its silk to the ledger as a factory kind does (its tray, the belts); f: what becomes of what lies in
    the tray after every beat, and nobody says so."""
    def make(base):
        def work(self, H, hive, dev, dtc, now):
            dev["st"]["on"] = True                          # (the switch: an old loom's says that somebody works at it)
            LG.put(hive, "silk", ECO.made(H, hive, dev, "silk", dtc / GH), dev)
            tray = dev.setdefault("tray", {})
            tray["silk"] = f(float(tray.get("silk") or 0.0))
            return True
        return {"work": work}
    return make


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
    ("U2", "organ", "it wears her voice past the row's cap", r"rose to .* its cap is 0.3", {"methods": tick(add("hoarse", 0.6)), "row": {
        "med": lambda m: dict(m, hoarse=dict(m["hoarse"], **{"in": 0.66, "cap": 0.3}))}}),
    ("U3", "loom", "it bleeds her and never stops", r"died|put back|blood", {"methods": tick(_bleed)}),
    ("U4", "loom", "a word of its row is never sent", r"never reached anyone", {"methods": _mute}),
    ("U4", "loom", "it sends a word its row does not have", r"it sends 'nonsense'", {"methods": tick(_stray)}),
    ("U5", "cradle", "its resin is no thing of the game", r"goes out as", {"patch": [
        (LG, "ITEM_OF", lambda old: dict(old, resin=("no_such_thing", 1.0)))]}),
    ("U5", "loom", "its tray has no end", r"its tray holds", {"methods": _spinner(lambda v: v + 40.0), "whole": {"methods": _spinner()}}),
    ("U5", "cradle", "it sends an fx no browser draws", r"names hollow_broken_copy", {"methods": tick(_nobody_draws_it), "says": "hollow_broken_copy"}),
    ("U6", "frame", "its verbs are answered and nothing happens", r"halt .*answered, and changes nothing", {
        "methods": lambda base: {"act": lambda self, *a, **kw: True}, "patch": [(ECO, "sabotage", lambda old: lambda *a, **kw: True)]}),
    ("U6", "cradle", "looking at it writes on its record", r"changed|changes|refus", {"methods": _vals_write}),
    ("U7", "loom", "the snapshot has a key only while she is worn", r"snap gives", {"methods": _snap(
        lambda n: {"zz": 1} if n.body.energy < 0.4 else {})}),
    ("U7", "loom", "the snapshot has a number that is none", r"nan|finite", {"methods": _snap(lambda n: {"zz": float("nan")})}),
    ("U7", "loom", "its panel numbers are there only while she is in the world", r"only in the world", {"methods": _vitals}),
    ("U8", "loom", "a long step out of the world is not the short ones", r"strain", {"methods": bg(_jump)}),
    ("U9", "loom", "it reads her record at every step out of the world", r"the kind itself reads [1-9]", {"methods": bg(_reads)}),
    ("U-E", "cradle", "it makes a fifth more than its row says", r"resin: .*off by \+20", {"methods": _units(1.2)}),
    ("U-E", "loom", "its tray leaks", r"^silk: .*off by -", {"methods": _spinner(lambda v: 0.97 * v), "whole": {"methods": _spinner()}}),
    ("U-E", "lung", "it breathes as well on a dark deck", r"on a SHED deck: pneuma", {"methods": _BRIGHT}),
    ("U-E", "dynamo", "it drives her on past its own stop", r"she still makes", {"row": {"stops": [[["body.energy", "<", 0.5]]]}}),
    ("U-E", "vine", "it drinks half of what its row says", r"of water a game hour.*off by", {"methods": lambda base: {
        "eco_units": lambda self, hive, dev, res, occ: 0.5 if res == "water" else 1.0}}),
    ("U-W", "loom", "her will never reaches it", r"changes nothing", {"methods": _deaf}),
    ("U-W", "loom", "its row names a factor its code has not", r"reads says x", {"row": {
        "mind": lambda m: dict(m, reads={"resist": "her hands slowed (x (1 - 0.05 resist))"})}}),
    ("U-C", "cocoon", "its restart says yes and does nothing", r"still to be done", {"methods": _asleep}),
    ("U-C", "cocoon", "its restart takes a plate its row does not name", r"plates", {"methods": _greedy}),
    ("U-C", "cocoon", "anybody's hand does its chores", r"the player did it", {"patch": [(D, "hive_hand", lambda old: lambda H, hive, by: True)]}),
    ("U-M", "loom", "a mode of its mind that nothing ever brings on", r"never reached by her own scores.*reckon", {"patch": [
        (CM, "KIND_MODES", lambda old: dict(old, loom=tuple(old["loom"]) + ("reckon",)))]}),
    ("G1", "loom", "it is said to touch her where nothing may", r"intimate", {"methods": lambda base: {"touches": ((INTIMATE, "pressure", 0.2),)}}),
    ("G4", "loom", "it takes whoever it is given", r"is refused by put", {"patch": [(D, "target_ok", lambda old: lambda *a, **kw: True)]}),
    ("G5", "loom", "it keeps a garment of hers", r"dressed as she came", {"methods": _keeps_a_garment}),
    ("OWN", "loom", "a check of its own that does not hold", r"what only a loom does", {"file": _own((False, "what only a loom does"))}),
    ("OWN", "loom", "a check of its own that breaks", r"the check broke: KeyError", {"file": _own(breaks=True)}),
    ("OWN", "loom", "no check of its own", r"checks nothing", {"file": _own()}),
]
_SILK = {"makes": lambda m: {"silk": m["silk"]}}
# (check, kind, what is out of the ordinary, how): right all the same
SOUND = [
    ("U2", "loom", "her head aches as the row says", {"methods": _aches(0.12), "row": {"med": _HEAD}}),
    ("U5", "loom", "it hands its silk on by its tray", {"methods": _spinner(), "row": _SILK}),
    ("U-E", "loom", "it hands its silk on by its tray", {"methods": _spinner(), "row": _SILK}),
    ("U-E", "loom", "it works an hour and rests a quarter, at the row's rate over a session", {"methods": _rests(1.0, 0.25), "row": _SILK}),
]
