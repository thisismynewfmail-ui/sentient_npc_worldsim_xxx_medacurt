"""What a device kind's own checks are written with (plan.md WP-31): tests/kinds/<key>.py's `ctx`, and the beds, women,
panels and chores the per-kind runner's generic checks (tests/test_hollow_kind.py) are made of too.

A kind's file has one function, `checks(ctx) -> [(ok, what), ...]` (or records with ctx.check / ctx.near and returns
ctx.results), and may have
    REACH = {name: fn(bed, her, t)}   how to bring on an event word, a mode, an fx or "verb:<verb>" that the generic scenes
                                      do not reach, or "U2" / "U2:<field>", what U2's women need for the field to move
                                      (fn is called before every real second, t of them since she was put in)
    def world(ctx, w)                 its own checks in the real session of --world

    ctx.bed(...)      a stand-in factory hive (tests/hollowstand.py: the real Devices, economy, panel engine, logistics and
                      captive mind, no world) with the kind's device in it, made by the real Devices.make from the layout's
                      own spec (tests/kinds/specs.json: every kind and variant as hive_gen2 places them)
    Bed               put, fill, leave, come, let_out; run, far, wait; line, bank, band, stock, tray, made, used, learned, gained,
                      goods, carry, rate, free; act, offers, panel, sequence, release, effect, equip; chores, open_chores, do;
                      twin, state, diff, snap, tile, events, fx
    Her               a woman in it: .n .body .med .ah .sm .mode .m .feel .said .memories .events .set .pin .unpin
    Panel             an open panel: .msg .vals .labels .offers .act .focus .live .close

The whole interface, with examples: docs (testing.md "a kind's own checks"), and runs/wp31r/interface.md while the factory
is being built.  Everything is seeded (ctx.seed, FUZZ_SEED): the same seed gives the same women and the same dice.
Nothing here writes into the repository.
"""
import copy
import importlib
import inspect
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
ROOT = os.path.dirname(TESTS)
for _p in (ROOT, TESTS):
    if _p not in sys.path:
        sys.path.insert(0, _p)
sys.dont_write_bytecode = True

import hollowstand as HS                                    # noqa: E402
from sentient.core import errors                            # noqa: E402
from sentient.hollow import devices as D                    # noqa: E402
from sentient.hollow import economy as ECO                  # noqa: E402
from sentient.hollow import kindspec as KS                  # noqa: E402
from sentient.hollow import logistics as LG                 # noqa: E402
from sentient.hollow import panel as P                      # noqa: E402
from sentient.hollow import captive_mind as CM              # noqa: E402
from sentient.items import items as I                       # noqa: E402
from sentient.life import mind as LM                        # noqa: E402
from sentient.life.npc import NPC                           # noqa: E402

GH, DAY = 50.0, 1200.0                  # a game hour and a game day, clock seconds
CARE = ("vine", "cradle", "berth")      # what feeds and what mends: wanted in any bed where someone may be let out failing
WAYS = ("panel", "freed", "rescued", "transfer", "dark", "broken", "floor", "bound", "record")   # every way out
SPECS_PATH = os.path.join(HERE, "specs.json")
OPEN_CUT = 0.3                          # ml a second: a cut that is still open when the machine next looks at her (a scratch of 0.01 has clotted)
FRAMEWORK_SNAP = ("k", "m", "sg", "sa", "ey", "at", "f", "s")       # the snapshot's own hold fields (Devices.snap)


def _quiet_refusals(was):
    """errors.note without the panel's refusals (devices._refused): the checks refuse on purpose, by the hundred."""
    def note(key, *a, **kw):
        if isinstance(key, tuple) and key and key[0] == "hollow-verb":
            return False
        return was(key, *a, **kw)
    return note


errors.note = _quiet_refusals(errors.note)


# ====================================================================== the ledger's counts, unrounded
# economy._stat and logistics._stat keep their running totals to four places, rounded at every beat: over an hour of short
# beats a small rate drifts by per cents.  The same amounts are added up here as they come, for the hives of beds only.
_TALLY = {}                             # id(eco) -> {("made" | "used" | "spill" | "lost", resource): amount}


def _counted(was, key_of, spill):
    def stat(book, key, res, amount):
        t = _TALLY.get(id(key_of(book)))
        if t is not None:
            k = (spill if key == "spill" else key, res)
            t[k] = t.get(k, 0.0) + amount
        return was(book, key, res, amount)
    stat.was = was
    return stat


def _learned(was):
    def learn(hive, key, amount, sub=None):
        t = _TALLY.get(id(hive.get("eco")))
        if t is not None and isinstance(amount, (int, float)):
            for k in ((key,) if sub is None else (key, "%s:%s" % (key, sub))):
                t[("learned", k)] = t.get(("learned", k), 0.0) + amount
        return was(hive, key, amount, sub)
    learn.was = was
    return learn


if not hasattr(ECO.learn, "was"):
    ECO.learn = _learned(ECO.learn)
if not hasattr(ECO._stat, "was"):
    ECO._stat = _counted(ECO._stat, lambda eco: eco, "spill")
    LG._stat = _counted(LG._stat, lambda hive: hive["eco"], "lost")     # (what a full tray let fall: never "made")


# ====================================================================== the stand-in, completed
class People(HS.NPCs):
    """The stand-in's people with their record reads and writes counted, and a place for everyone in the world."""
    night = False

    def is_night(self):
        return self.night

    def load_record(self, nid):
        if nid not in self.active:
            self.io["loads"] += 1
            self._whose("loads")
        return super().load_record(nid)

    def _write(self, d):
        self.io["writes"] += 1
        self._whose("writes")
        super()._write(d)

    def _whose(self, what):
        """Counted for the kind when its own module asked for the record, not a door of the framework's on its way."""
        f = sys._getframe(2) if self.own_files else None
        while f is not None:
            name = f.f_code.co_filename
            if name in self.own_files:
                self.io["own_" + what] += 1
                return
            if os.path.basename(name) in ("devices.py", "manager.py", "cantor2.py", "beat2.py"):
                return
            f = f.f_back

    def entity_pos(self, eid):
        if eid == self.player.id:
            return list(self.player.pos)
        n = self.active.get(eid)
        return list(n.pos) if n is not None else None

    def shout(self, n, text, kind="shout"):
        self.said.append((n.id, text))
        n.speech = text

    def say(self, n, text):
        self.said.append((n.id, text))
        n.speech = text


def own_files(k):
    """The files a kind's own code stands in: its module's, and whatever its class's functions were written in."""
    cls = type(k)
    out = {getattr(sys.modules.get(cls.__module__), "__file__", None)}
    out |= {f.__code__.co_filename for f in vars(cls).values() if hasattr(f, "__code__")}
    return frozenset(out - {None})


class Air(HS.App):
    """Every broadcast kept (hollowstand's keeps the last 400)."""

    def broadcast(self, m):
        self.sent.append(m)


class Ground(HS.Entities):
    """What was dropped on the floor."""

    def drop(self, item, pos, *a, **kw):
        self.items.append(dict(item))
        return None


class SpyMind:
    """The captive mind as the framework calls it (Devices.CM), listening: every word a device sends her is noted; quiet:
    her mind does nothing (no feelings, no modes, no will - the flags stay as they are pinned, else 0)."""

    def __init__(self, bed, quiet):
        self.bed = bed
        self.quiet = quiet

    def tick(self, H, n, hive, dev, k, ah, rt, dtc, now, evs):
        for w in list(evs or ()) + list(rt.get("ev") or ()):
            self.bed.events.append((round(now, 2), n.id, w))
        for key, w in (("phrase_ev", "phrase"), ("tap_ev", "tap")):         # (the mind makes these two itself: captive_mind._tick)
            if isinstance(ah.get(key), str):
                self.bed.events.append((round(now, 2), n.id, (w, ah[key])))
        if self.quiet:
            rt["ev"] = []
            return None
        got = CM.tick(H, n, hive, dev, k, ah, rt, dtc, now, evs)
        f = rt.get("force")
        self.bed.minds.append((round(now, 2), n.id, rt.get("cm"), rt.get("mode"), bool(f and f[0] == rt.get("cm")), bool(n.body.unconscious)))
        return got

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        if self.__dict__.get("quiet") and name in ("face", "step", "on_enter", "on_transfer", "on_release", "on_release_record",
                                                   "on_return", "on_touch", "spoke"):
            return _nothing
        return getattr(CM, name)


def _nothing(*a, **kw):
    return None


def _manager():
    """hollowstand's stand-in manager with the real strip, stow and freeing of HollowManager (they need no world)."""
    from sentient.hollow.manager import HollowManager as HM
    base = HS._manager_class()

    class KindH(base):
        strip = HM.strip
        strip_record = HM.strip_record
        _stow = HM._stow
        deposit = HM.deposit
        on_freed = HM.on_freed
        town = HM.town
        learn_town = HM.learn_town
    return KindH


# where the hive's women are from, and whom they left there (out of the world, alive, grown)
TOWN = {"id": "t1", "name": "Alder Fold", "x": 940, "z": -410, "y": 64, "r": 46, "style": "timber"}
KIN = (("k0", "Maren", "mother", 24.0), ("k1", "Ilse", "sister", 2.0))


_CLS = []


def stand_h():
    """hollowstand.stand_h(), with what the per-kind checks need counted and kept."""
    from sentient.items.inventory import Inventory
    if not _CLS:
        _CLS.append(_manager())
    H = _CLS[0]()
    s = H.s
    s.npcs.__class__ = People
    s.npcs.io = {"loads": 0, "writes": 0, "own_loads": 0, "own_writes": 0}
    s.npcs.own_files = ()
    s.npcs.player = s.player
    s.app.__class__ = Air
    s.entities.__class__ = Ground
    s.entities.items = []
    s.player.inv = Inventory(24)
    s.player.gamemode = "survival"
    s.player.id = "p"
    s.towns = [dict(TOWN)]
    s.town_by_id[TOWN["id"]] = s.towns[0]
    return H


# ====================================================================== the layout's specs
_SPECS = {}


def specs(kind):
    """The layout's own specs of a kind (one a variant), as sentient/hollow/hive_gen2.py places them: tests/kinds/specs.json."""
    if not _SPECS:
        try:
            with open(SPECS_PATH, encoding="utf-8") as f:
                _SPECS.update(json.load(f))
        except (OSError, ValueError):
            _SPECS["_"] = "missing"
    return copy.deepcopy(_SPECS.get(kind) or [])


def gather_specs(seeds=(7,), doctrines=("labor", "archive", "transport"), sizes=("small", "medium", "large")):
    """What specs.json holds, from the generator itself: for every kind one spec for each (variant, places, deck)."""
    from sentient.hollow import hive_gen2 as G
    out = {}
    for size in sizes:
        for doc in doctrines:
            for seed in seeds:
                for d in G.build_hive2(seed, doc, size)["devices"]:
                    if d["kind"] in ("pen", "stand"):
                        continue
                    e = {k: v for k, v in d.items() if k not in ("parts", "kinds")}
                    lst = out.setdefault(d["kind"], [])
                    key = (str(e.get("var")), e.get("slots"), e.get("deck"))
                    if all((str(x.get("var")), x.get("slots"), x.get("deck")) != key for x in lst):
                        lst.append(e)
    return json.loads(json.dumps({k: out[k] for k in sorted(out)}))


def write_specs(path=SPECS_PATH):
    """specs.json written afresh (test_hollow_kind.py --respec): after the generator's tables changed."""
    got = gather_specs()
    lines = []
    for k, lst in got.items():
        lines.append(' %s: [\n  %s]' % (json.dumps(k), ",\n  ".join(json.dumps(e, sort_keys=True) for e in lst)))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("{\n" + ",\n".join(lines) + "\n}\n")
    return got


# ====================================================================== women
# What a hive's people are like when they come to a machine.  Every field is a body field (life/body.py), a med field
# (kindspec.MED_DEFAULTS), a feeling (life/mind.py), a trait of hers (tags, stats), or one of: age, mass, fitness,
# blood_loss, days (since she was taken), hope.
PROFILES = {
    "rested": dict(energy=0.95, hunger=0.15, thirst=0.15, tone=1.0, fear=0.25, days=2.0),
    "fresh": dict(energy=0.8, hunger=0.3, thirst=0.3, fear=0.9, anxiety=0.6, days=0.05),
    "worst": dict(age=62.0, mass=44.0, fitness=0.05, energy=0.12, hunger=0.44, thirst=0.44, blood_loss=0.29, bone=0.66,
                  strain=0.8, hoarse=0.8, plasma=0.5, hb=0.22, plt=0.3, tone=0.2, temp=36.0, nausea=0.3, fear=1.0,
                  anxiety=1.0, sadness=0.6, days=9.0),
    "drained": dict(energy=0.5, blood_loss=0.25, plasma=0.45, hb=0.2, plt=0.25, thirst=0.4, fear=0.4, days=5.0),
    "spent": dict(energy=0.12, strain=0.6, tone=0.4, hunger=0.4, thirst=0.4, fear=0.2, days=6.0),
    "strained": dict(energy=0.5, strain=0.8, days=5.0),
    "hoarse": dict(energy=0.6, hoarse=0.8, days=5.0),
    "thin": dict(energy=0.6, bone=0.68, days=20.0),
    "old": dict(age=66.0, fitness=0.2, energy=0.7),
    "calm": dict(energy=0.9, fear=0.0, hush=0.3, calm=0.9, days=4.0),
    "angry": dict(energy=0.9, anger=0.9, fear=0.1, courage=0.9, willpower=0.9, days=1.0),
    "hurt": dict(energy=0.6, hunger=0.3, thirst=0.3, fear=0.5, days=1.0, frac="l_forearm", wound="r_shin"),
}
_BODY = ("energy", "hunger", "thirst", "temp", "nausea", "sedation", "adrenaline", "stamina", "hygiene", "consciousness",
         "spo2", "hr", "sys_bp", "dehyd", "starve", "bladder", "immune", "wet", "stimulant", "toxin", "bac")
_TAGS = ("proud", "anxious", "calm", "kind", "shy", "outgoing", "curious", "disciplined", "intellectual", "aggressive",
         "cheerful", "pious", "rebellious", "stubborn", "empathetic")
_STATS = ("courage", "willpower", "self_control")
_MED = tuple(k for k, v in KS.MED_DEFAULTS.items() if isinstance(v, float))


class Her:
    """A woman of a bed: the same handle whether she is in the world or out of it."""

    def __init__(self, bed, nid):
        self.bed, self.nid = bed, nid

    def __repr__(self):
        return "<%s in %s>" % (self.nid, (self.dev or {}).get("id") or "no device")

    # -- where and who
    @property
    def n(self):
        """The NPC (None out of the world)."""
        return self.bed.H.s.npcs.active.get(self.nid)

    @property
    def sm(self):
        return self.bed.H.s.npcs.index[self.nid]

    @property
    def rec(self):
        """Her record: the live one in the world, the stored one out of it."""
        n = self.n
        return n.d if n is not None else self.bed.H.s.npcs.records.get(self.nid)

    @property
    def body(self):
        """Her live body (None out of the world: it is frozen in her record)."""
        return getattr(self.n, "body", None)

    @property
    def med(self):
        """Her med: the record's in the world, the index mirror's out of it."""
        n = self.n
        return n.d.setdefault("med", {}) if n is not None else self.sm.setdefault("med", {})

    @property
    def ah(self):
        """Her hold record (None when nothing holds her)."""
        return (self.rec or {}).get("ahold")

    @property
    def dev(self):
        for dev in self.bed.hive["devices"].values():
            if self.nid in dev["occ"]:
                return dev
        return None

    @property
    def slot(self):
        dev = self.dev
        return dev["occ"].index(self.nid) if dev is not None else None

    @property
    def held(self):
        return self.dev is not None

    @property
    def alive(self):
        n = self.n
        return bool(n.alive) if n is not None else bool(self.sm.get("alive"))

    # -- her mind
    @property
    def mode(self):
        """Her mind's own mode (the kind's: "panic", "falter" ...)."""
        return (getattr(self.n, "ahold_rt", None) or {}).get("cm")

    @property
    def m(self):
        """The snapshot's hold.m (one of the documented modes)."""
        return (getattr(self.n, "ahold_rt", None) or {}).get("mode")

    def feel(self, name):
        n = self.n
        if name == "hope":
            return float((getattr(n, "hollow_cm", None) or {}).get("hope") or 0.0)
        return float(n.mind.emotions.get(name, 0.0)) if n is not None else 0.0

    @property
    def said(self):
        return [t for nid, t in self.bed.H.s.npcs.said if nid == self.nid]

    @property
    def memories(self):
        n = self.n
        return [m.get("text", "") for m in n.mind.memories] if n is not None else []

    @property
    def events(self):
        return [w for _, nid, w in self.bed.events if nid == self.nid]

    # -- changing her
    def set(self, **kw):
        """Set her once: body fields, med fields, feelings, traits, or anything the kind keeps in her hold (ah).  A name that is
        one of the kind's will flags is the flag; the feeling of the same name is feel_<name>.  What is pinned is held at the new
        value from now on."""
        n = self.n
        b = self.body
        flags = self.bed.flags
        held = self.bed.pins.get(self.nid)
        if held and held is not kw:
            held.update({k: v for k, v in kw.items() if k in held})
        for key, v in kw.items():
            if key == "blood_loss":
                if b is not None:
                    b.blood = b.blood_max * (1.0 - float(v))
            elif key == "bleeding":
                if b is not None:                    # (all of it from one cut)
                    for part in b.parts.values():
                        part["bleed"] = 0.0
                    b.parts["l_forearm"]["bleed"] = max(float(v), OPEN_CUT) if v > 0 else 0.0
            elif key == "bone":
                if b is not None:
                    b.bone = float(v)
                self.med["bone"] = float(v)
            elif key == "days":
                tk = (self.rec or {}).get("taken")
                if isinstance(tk, dict):
                    tk["t"] = self.bed.now - float(v) * DAY
            elif key in flags and self.ah is not None:
                self.ah[key] = v                     # (a will flag of the kind's own; the feeling of that name: feel_<name>)
            elif key in ("hope", "feel_hope"):
                if n is not None:
                    CM._cm(n)["hope"] = float(v)
            elif key in ("frac", "wound", "burn"):
                for part in ((v,) if isinstance(v, str) else v or ()):
                    if b is not None:
                        _hurt(b.parts[part], key)
            elif key in ("age", "mass", "fitness"):
                if key == "age":
                    for d in (self.rec, self.sm):
                        if d is not None:
                            d["age"] = float(v)
                    if n is not None:
                        n.age = float(v)
                if b is not None:
                    setattr(b, key, float(v))
                    if key == "mass":
                        loss = b.blood_loss
                        b.blood_max = 70.0 * float(v)
                        b.blood = b.blood_max * (1.0 - loss)
            elif key in _STATS:
                if n is not None:
                    n.stats[key] = float(v)
            elif key in _TAGS:
                if n is not None:
                    n.tags[key] = float(v)
            elif key in _MED or key in KS.MED_DEFAULTS:
                self.med[key] = copy.deepcopy(v)
            elif key in LM.EMOTIONS or (key.startswith("feel_") and key[5:] in LM.EMOTIONS):
                if n is not None:
                    n.mind.emotions[key[5:] if key.startswith("feel_") else key] = float(v)
            elif key in _BODY:
                if b is not None:
                    setattr(b, key, float(v))
                    if key == "sedation":            # (the body reads its timed effects afresh every tick)
                        b.effects = [e for e in b.effects if e[0] != "sedation"] + [["sedation", float(v), 1e9]]
            elif self.ah is not None:
                self.ah[key] = v
            else:
                raise KeyError("%s is no field of a body, a med record, a feeling or a trait (and nothing holds her)" % key)
        if n is not None and isinstance(self.sm.get("med"), dict):
            self.sm["med"] = dict(self.med)
        return self

    def pin(self, **kw):
        """Hold values of hers at every tick of the device (a will flag above all) until unpin()."""
        self.bed.pins.setdefault(self.nid, {}).update(kw)
        return self.set(**kw)

    def unpin(self, *names):
        d = self.bed.pins.get(self.nid) or {}
        for k in names or list(d):
            d.pop(k, None)
        return self


def _hurt(part, how):
    """One of her limbs as she came with it: broken, cut (dressed, no longer bleeding) or burnt."""
    part["hp"] = min(part["hp"], part["max"] * 0.6)
    part["pain"] = max(part["pain"], 0.35)
    if how == "frac":
        part["frac"] = True
    elif how == "wound":
        part["bleed"], part["dressed"], part["infect"] = 0.0, True, max(part["infect"], 0.1)
    else:
        part["burn"] = max(part["burn"], 0.3)


class Refused(AssertionError):
    """A put the framework refused (its word is .why)."""

    def __init__(self, why):
        super().__init__("the hive's put was refused: %s" % why)
        self.why = why


# ====================================================================== the panel
class Conn:
    def __init__(self, name="p"):
        self.name = name

    def __repr__(self):
        return "<conn %s>" % self.name


class Did:
    """What came of one act: ok, code, text, and the messages it sent."""

    def __init__(self, ok, code="", text="", msg=None, sent=()):
        self.ok, self.code, self.text, self.msg, self.sent = bool(ok), code, text, msg, list(sent)

    def __bool__(self):
        return self.ok

    def __repr__(self):
        return "<%s %s %r>" % ("ok" if self.ok else "refused", self.code, self.text)


class Panel:
    """The device's panel, open for the player who stands beside it, through the real door (Devices.on_message)."""

    def __init__(self, bed, dev=None, slot=None, tab=None, conn=None):
        self.bed, self.conn, self.dev = bed, conn or Conn(), dev or bed.dev
        self.rid = 0
        bed.beside(self.dev)
        m = {"t": "hdev_open", "pos": list(self.dev["a"])}
        if slot is not None:
            m["focus"] = slot
        if tab is not None:
            m["tab"] = tab
        self._send(m)

    def _send(self, m):
        H = self.bed.H
        n0 = len(H.s.sent)
        H.devices.on_message(self.conn, m)
        return [x for c, x in H.s.sent[n0:] if c is self.conn and isinstance(x, dict)]

    def _last(self, t):
        for c, x in reversed(self.bed.H.s.sent):
            if c is self.conn and isinstance(x, dict) and x.get("t") == t:
                return x
        return None

    @property
    def msg(self):
        """The last hdev_open."""
        return self._last("hdev_open")

    def live(self):
        """The changed values since (hdev_live), asked for now."""
        P.tick_live(self.bed.D, force=True)
        return self._last("hdev_live")

    @property
    def vals(self):
        out = dict((self.msg or {}).get("vals") or {})
        lv = self._last("hdev_live")
        if lv is not None:
            out.update(lv.get("vals") or {})
        return out

    @property
    def tabs(self):
        k, C = P.kind_of(self.dev, self.bed.H, self.bed.hive)
        return list(P.struct(C, self.dev.get("slots", 0), self.dev.get("var")).tabs)

    @property
    def offers(self):
        """{(verb, place): ArgOffer} of the view that is open (place None: a verb of the whole device)."""
        off = self.bed.D.offers.get(id(self.conn))
        return dict(off.entries) if isinstance(off, P.Offer) else {}

    @property
    def labels(self):
        """Every label the open view shows."""
        out = []

        def walk(x):
            if isinstance(x, dict):
                for k, v in x.items():
                    if k in ("label", "name", "text", "title", "tip", "why") and isinstance(v, str):
                        out.append(v)
                    else:
                        walk(v)
            elif isinstance(x, list):
                for v in x:
                    walk(v)
        walk(self.msg or {})
        return out

    def focus(self, slot=None, tab=None):
        m = {"t": "hdev_focus", "pos": list(self.dev["a"]), "slot": slot}
        if tab is not None:
            m["tab"] = tab
        self._send(m)
        return self

    def raw(self, verb, slot=None, arg=None, ph=None):
        """One hdev_act exactly as given: the answer (Did)."""
        self.rid += 1
        m = {"t": "hdev_act", "pos": list(self.dev["a"]), "a": verb, "slot": slot, "rid": self.rid}
        if arg is not None:
            m["arg"] = arg
        if ph is not None:
            m["ph"] = ph
        got = self._send(m)
        for x in reversed(got):
            if x.get("t") == "hdev_result":
                return Did(x.get("ok"), x.get("code") or "", x.get("text") or "", x, got)
        return Did(False, "no answer", "", None, got)

    def find(self, verb, slot=None):
        """The view (tab) on which the verb is offered at that place, opened: (place, ArgOffer) or None."""
        for tab in [None] + self.tabs:
            if tab is not None:
                self.focus(slot, tab)
            ent = self.offers
            for place in ((slot, None) if slot is not None else (None,) + tuple(range(len(self.dev.get("occ") or ())))):
                if (verb, place) in ent:
                    return place, ent[(verb, place)]
        for ent in self.found(verb):
            if (verb, None) in ent:
                return None, ent[(verb, None)]
        return None

    def found(self, verb):
        """The offers after a search for each woman of the census, for a verb that stands on the rows of the device's find
        (hdev_find: at most four in a real second)."""
        bed = self.bed
        find = P.kind_of(self.dev, bed.H, bed.hive)[1].find
        if not find or verb not in find["acts"]:
            return
        for rec in list((bed.hive.get("census") or {}).values()):
            sm = bed.H.s.npcs.index.get(rec.get("nid")) or {}
            name = str(sm.get("name") or rec.get("name") or "")[:32].strip()
            if len(name) >= 2:
                bed.wait(0.3)
                self._send({"t": "hdev_find", "pos": list(self.dev["a"]), "q": name, "by": "name", "page": 0, "rid": self.rid})
                yield self.offers

    def act(self, verb, slot=None, arg=None):
        """The player's hand on a verb: found on whatever tab offers it, held as long as it asks."""
        got = self.find(verb, slot)
        if got is None:
            return Did(False, "not offered", "")
        place, ao = got
        if arg is None:
            lk = P.kind_of(self.dev, self.bed.H, self.bed.hive)[1].lock_by_verb.get(verb)
            arg = self.answer(lk, place) if lk is not None else an_arg(ao) if ao.kind != "none" else None
        if ao.hold > 0:
            r = self.raw(verb, place, arg, "down")
            if r.code != "holding":
                return r
            self.bed.wait(ao.hold + 0.1)
            return self.raw(verb, place, None, "up")
        return self.raw(verb, place, arg)

    def answer(self, lk, place=None):
        """The right answer to a lock of the device (what the clue shows a patient player); a timing lock's is a moment:
        this waits for it and gives None."""
        from sentient.hollow import panel_math as PM
        k, C = P.kind_of(self.dev, self.bed.H, self.bed.hive)
        c = P.Ctx(self.bed.H, self.bed.hive, self.dev, k, C, place, self.bed.D, self.bed.H.s.player.id, self.conn)
        pat = P.lock_answer(self.bed.hive, self.dev, lk, None, c)
        if lk.ltype == "timing":
            for _ in range(400):
                if PM.timing_ok(self.bed.H.s.tick_n * 0.05, pat):
                    break
                self.bed._real(0.05)
            return None
        if lk.ltype == "pins":
            return other_pins(pat)
        return copy.deepcopy(pat)

    def close(self):
        self._send({"t": "hdev_close", "pos": list(self.dev["a"])})


def other_pins(rows):
    """A grid of pins the drum lock takes (panel_math.pins_ok: every row two pins or more from what it was, two or more in it,
    no two rows alike), flat; None when the rows are none."""
    from sentient.hollow import panel_math as PM
    if not rows:
        return None
    nc = len(rows[0])
    grid = []
    for i, row in enumerate(rows):
        was = [bool(x) for x in row]
        for m in range(1 << nc):                            # (from this row's own place on: near rows get different answers)
            got = [bool(((m + 7 * i) % (1 << nc)) >> j & 1) for j in range(nc)]
            if sum(got) >= 2 and sum(a != b for a, b in zip(got, was)) >= 2 and got not in grid:
                grid.append(got)
                break
    flat = [x for row in grid for x in row]
    return flat if PM.pins_ok(rows, flat) else None


def an_arg(ao, rng=None):
    """A plain argument an offer accepts: the limit it allows (a dial its gentle end), a number of its range, a whole set
    member, an order, a grid - what a player's hand could send first."""
    k, d = ao.kind, ao.data
    if k == "dials":
        p = sorted(d)[0]
        lim, cur, step, dec, dr = d[p]
        return [p, round(lim, 4)]
    if k == "num":
        return round(d[1], d[3] or 2)
    if k == "set":
        return sorted(d, key=str)[0] if d else None
    if k == "glyphs":
        return [0] * d[0]
    if k == "order":
        return list(range(d))
    if k == "grid":
        return [[False] * d[1] for _ in range(d[0])]
    if k == "align":
        return [0.5] * d
    if k == "pair":
        a, b = d
        return [sorted(a, key=str)[0] if a else None, sorted(b, key=str)[0] if b else None]
    return None


# ====================================================================== the bed
# the lines at which every multiplier of ECONOMY 2.7 is 1.0 (rhythm 0.85 + 0.25 L, calm 0.8 + 0.2 L, heat 0.6 + 0.4 L,
# grip 0.85 + 0.15 nerve; perfusion reads 0.5 while nothing makes haem), and the rest of the ledger well supplied
NOMINAL = {"torque": 1.0, "sap": 1.0, "water": 1.0, "pneuma": 1.0, "rhythm": 0.6, "flow": 1.0, "temper": 0.3, "charge": 1.0,
           "brine": 1.0, "heat": 1.0, "nerve": 1.0, "calm": 1.0}
BAND_MID = {"full": 1.0, "dim": 0.45, "shed": 0.22, "release": 0.1, "failed": 0.0}


class Bed:
    """A stand-in factory hive with one device of the kind in it (ctx.bed)."""
    BY = "a1"                               # by whose hand its women are put in

    def __init__(self, ctx, kind=None, var=None, others=(), mind=True, near=True, nominal=True, size="small",
                 doctrine="labor", gen=2, slots=None):
        self.ctx = ctx
        self.kind = kind or ctx.kind
        self.k = D.KINDS[self.kind]
        self.flags = frozenset(will_flags(self.kind))
        self.gen = gen
        self.halted = False
        self.events = []                    # (clock, nid, word): every word that was sent to one of them
        self.minds = []                     # (clock, nid, her mode, its hold.m, an event forced it, she was unconscious): every tick of a mind
        self.pins = {}                      # nid -> {field: value} held at every tick of the device
        self.holds = {}                     # what the bed holds of the ledger: "line:sap" / "bank:1" / "stock:haem" -> value
        self.women = {}
        self.others = {}
        self.panels = []
        self._n = 0
        self._frac = 0.0                    # (real seconds not yet a whole tick of 0.05)
        self.beat_h = 0.0
        H = self.H = stand_h()
        H.s.npcs.own_files = own_files(self.k)          # (whose reads and writes of a record are the kind's own)
        if gen == 2:
            plan = dict(HS.load_plan(), size=size, doctrine=doctrine)
            self.hive = HS.v2_hive(H, plan, kinds=())
        else:
            self.hive = HS.v1_hive(H, doctrine=doctrine, size=size)
        self.dev = self.device(self.kind, var=var, slots=slots)
        for i, k in enumerate(others):
            self.others[k] = self.device(k)
        H.devices._cm = SpyMind(self, not mind)
        if near:
            self.come_near()
        self.t0 = self.now
        self.tally = {}                     # what the ledger counted since the bed was made, unrounded (_counted)
        self._goods0 = {}
        if gen == 2:
            _TALLY[id(self.hive["eco"])] = self.tally
            if nominal:
                self.nominal()
            with _HeldLines(self):
                ECO.settle(H, self.hive, 0.0, self.now)
            self._hold_ledger()
            self._goods0 = {r: self.goods(r) for r in KS.STOCKS}

    # -- the record
    @property
    def D(self):
        return self.H.devices

    @property
    def now(self):
        return self.H.s.clock.t

    @property
    def eco(self):
        return self.hive.get("eco") or {}

    @property
    def sent(self):
        return self.H.s.app.sent

    @property
    def io(self):
        return dict(self.H.s.npcs.io)

    @property
    def items(self):
        """Every item that left the device as a thing: dropped on the floor, or stored in the hoard (hive["vault_q"])."""
        out = [dict(x) for x in self.H.s.entities.items]
        out += [dict(x) for x in self.hive.get("vault_q") or ()]
        return out

    def device(self, kind, var=None, deck=None, slots=None, **extra):
        """One more device, made by the real Devices.make from the layout's own spec of that kind (its variant `var`, a
        value or an index; its deck)."""
        got = specs(kind)
        spec = None
        if var is not None:
            spec = next((s for s in got if s.get("var") == var), None)
            if spec is None and isinstance(var, int) and 0 <= var < len(got):
                spec = got[var]
            if spec is None:
                raise KeyError("no variant %r of %s in the layout (%s)" % (var, kind, [s.get("var") for s in got]))
        elif deck is not None:
            spec = next((s for s in got if s.get("deck") == deck), None)
        if spec is None:
            spec = got[0] if got else None
        if spec is None:
            row = KS.SPECS.get(kind) or {}
            dk = (row.get("deck") or (1,))[0]
            spec = {"kind": kind, "a": [6, -3 - 11 * max(1, dk), 6], "f": 0, "stand": [6, -3 - 11 * max(1, dk), 5], "deck": dk,
                    "hall": (row.get("hall") or ("hall",))[0], "room": (row.get("hall") or ("hall",))[0]}
        self._n += 1
        spec = dict(spec, id="%s:%d" % (kind, self._n))
        if deck is not None:
            spec["deck"] = deck
        if slots is not None:
            spec["slots"] = slots
        if self.gen != 2:
            for key in ("deck", "hall", "var", "sc", "fp"):
                spec.pop(key, None)
        ox, oy, oz = self.hive["x"], self.hive["y"], self.hive["z"]
        dev = self.D.make(self.hive, spec, lambda x, y, z: (x + ox, y + oy, z + oz), 0)
        if self.gen == 2:
            dev["svc_t"] = round(self.now, 1)       # (serviced as it was made: chores.refresh dates a machine that has no date)
        dev.update(extra)
        self.hive["devices"][dev["id"]] = dev
        self.D.index_hive(self.hive)
        if self.gen == 2:
            ECO.invalidate(self.hive)
        return dev

    def other(self, kind):
        return self.others[kind]

    # -- the player
    def beside(self, dev=None):
        dev = dev or self.dev
        st = dev.get("stand") or dev["a"]
        a = dev["a"]
        p = [st[0] + 0.5, st[1] + 0.0, st[2] + 0.5]
        if (p[0] - a[0] - 0.5) ** 2 + (p[1] - a[1]) ** 2 + (p[2] - a[2] - 0.5) ** 2 > 36.0:
            p = [a[0] + 0.5, a[1] + 0.0, a[2] + 1.5]
        self.H.s.player.pos = p

    def come_near(self):
        """The player beside the device: its fx are sent, nothing is done unseen."""
        self.beside()

    def away(self):
        """The player far off: the hive's work there goes unseen."""
        self.H.s.player.pos = [4000.5, 61.0, 4000.5]

    def equip(self, *keys):
        """The player's pack filled with what the panels' verbs may ask for (panel.NEEDS): a sigil, metal, a plate, food - and
        `keys`."""
        for key in ("hive_sigil", "iron_ingot", "iron_sword", "chitin_plate", "bread", "apple", "lumen_cell") + keys:
            if I.get(key) is not None:
                self.H.s.player.inv.add(I.make(key, 4 if I.stack_size(key) > 3 else 1))
        return self

    # -- women
    def woman(self, who="rested", **over):
        """One of the hive's captives, in the world and in no device (seeded, an adult)."""
        prof = dict(PROFILES[who])
        prof.update(over)
        i = len(self.women)
        nid = "w%d" % i
        rng = self.ctx.rng("woman:%s:%d" % (who, i))
        age = float(prof.pop("age", rng.uniform(20.0, 46.0)))
        sex = prof.pop("sex", "f")
        n = HS.woman(self.H, nid, seed=rng.randrange(1 << 30), age=age, sex=sex)
        for k in ("tone",):
            n.d["med"].setdefault(k, KS.MED_DEFAULTS[k])
        self.H.s.npcs.active[nid] = n
        n.pos = [self.hive["x"] + 0.5, self.hive["y"] + 1.0, self.hive["z"] + 0.5]
        self._at_home(n, age)
        self.H.mark_taken(n.d, self.hive, "a1", how="raid", stage="loose")
        her = self.women[nid] = Her(self, nid)
        her.set(**prof)
        if who == "rested" and "woman" in self.ctx.reach:
            self.ctx.reach["woman"](self, her, 0.0)
            her.set(**{k: v for k, v in over.items() if k != "sex"})      # (what she was made with, no field of hers)
        b = n.body
        b.consciousness = 1.0
        n.stats.setdefault("courage", 0.5)
        return her

    def _at_home(self, n, age):
        """Where she is from, her mother and her sister there, and a place she remembers."""
        idx = self.H.s.npcs.index
        n.d["town"] = idx[n.id]["town"] = TOWN["id"]
        n.d["knows_towns"] = [TOWN["id"]]
        fam = n.d.setdefault("family", {})
        for key, first, what, older in KIN:
            kid = "%s_%s" % (key, n.id)
            last = str(n.d.get("name") or "").split(" ")[-1]
            idx[kid] = {"id": kid, "name": "%s %s" % (first, last), "first": first, "sex": "f", "age": age + older, "alive": True,
                        "town": TOWN["id"], "pos": [TOWN["x"], TOWN["y"], TOWN["z"]], "med": {}}
            if what == "mother":
                fam["mother"] = kid
            else:
                fam["siblings"] = [kid]
            n.mind.adjust(kid, like=0.8, familiarity=0.9, trust=0.7)
            n.mind.rel[kid]["kin"] = "mother" if what == "mother" else "sibling"
        n.mind.remember(self.now - 40 * DAY, "landmark", "the old mill below the weir", None, [TOWN["x"] + 80.0, 63.0, TOWN["z"] + 30.0],
                        0.4, 0.5, tags=["site"], place="mill")

    def try_put(self, who="rested", slot=None, dev=None, out=False, by=None, how="keeper", end_t=None, **over):
        """put(), giving the refusal's word (None: she is in; .last is she)."""
        by = by or self.BY
        her = who if isinstance(who, Her) else self.woman(who, **over)
        if isinstance(who, Her) and over:
            her.set(**over)
        self.last = her
        dev = dev or self.dev
        if out:
            self._to_record(her)
            why = self.D.put_record(her.nid, dev["id"], slot, by=by, how=how, end_t=end_t)
        else:
            if her.n is None:
                self.come(her)
            why = self.D.put(her.n, dev["id"], slot, by=by, how=how, end_t=end_t)
        if why is None:
            self._on_file(her)
        return why

    def _on_file(self, her):
        """What a hive knows of a woman it has graded (hive["ledger"], economy_minds.md 1.3): the population's middle, read now."""
        led = self.hive.get("ledger")
        if isinstance(led, dict) and her.nid not in led:
            med = her.med
            led[her.nid] = dict({k: float(med.get(k, KS.MED_DEFAULTS.get(k)) or 0.0) for k in ("hb", "plt", "plasma", "titre", "tone", "hush")},
                                bt="O", marrow=1.0, hyg=0.8, g=dict({k: 0.5 for k in KS.GRADES}, c=1.0), t=round(self.now, 1), sus=False)

    def put(self, who="rested", slot=None, dev=None, out=False, by=None, how="keeper", end_t=None, **over):
        """A woman into the device by the framework's own door: Devices.put (out: put_record).  Returns Her."""
        with self._registry():
            why = self.try_put(who, slot, dev, out, by, how, end_t, **over)
        if why is not None:
            raise Refused(why)
        return self.last

    def fill(self, who="rested", n=None, out=False, **over):
        """Every free place of the device her kind has for her (or n of them): a list of women ([] for a machine that holds nobody).
        A place it keeps for somebody else (Kind.slot_ok: the healer's stool is not for the hurt) stays free."""
        hers = []
        while self.k.holds and (n is None or len(hers) < n):
            free = [i for i, o in enumerate(self.dev["occ"]) if not o]
            if not free or hers and not any(D.slot_ok(self.hive, self.dev, i, hers[0].sm) for i in free):
                break
            hers.append(self.put(who, out=out, **over))
        return hers

    def _to_record(self, her):
        n = her.n
        if n is None:
            return
        n.state = "background"
        d = n.to_json()
        sm = her.sm
        sm["med"] = dict(n.d.get("med") or {})
        self.H.s.npcs.active.pop(her.nid, None)
        self.D.held.discard(her.nid)
        HS.NPCs._write(self.H.s.npcs, d)                # (the game's own release of the person: not the device's I/O)

    def leave(self, her):
        """Out of the world (the player walked off): her body and mind frozen in her record, held all the while."""
        self._to_record(her)
        return her

    def come(self, her):
        """Back into the world from her record (NPCManager.activate's way)."""
        if her.n is None:
            rec = HS.NPCs.load_record(self.H.s.npcs, her.nid)
            n = NPC(rec)
            n.state = "active"
            n.next_perceive = 1e18
            self.H.s.npcs.active[her.nid] = n
            if not (n.d.get("ahold") and self.D.get(n.d["ahold"].get("dev"))[1] is not None):
                n.d.pop("ahold", None)
        return her

    def let_out(self, her, way="freed"):
        """Out of the device by one of WAYS, through the framework's own path.  True when she is out of it."""
        dev, slot, n = her.dev, her.slot, her.n
        H, hive = self.H, self.hive
        with self._registry():
            if way == "panel":
                self.release(her)
            elif way == "freed":
                self.D.free_slot_by(hive, dev, slot, "p", Conn())
            elif way == "rescued":
                self.D.free_slot_by(hive, dev, slot, "friend")
            elif way == "transfer":
                to = next((d for d in hive["devices"].values() if d is not dev and D.KINDS[d["kind"]].holds and
                           self.D.free_slot(d) is not None), None)
                to = to or self.device("berth" if self.kind != "berth" else "cradle")
                (self.D.transfer(n, to["id"], None, self.BY) if n is not None
                 else self.D.put_record(her.nid, to["id"], None, by=self.BY))
            elif way == "dark":
                self.D.power_fail(hive, [dev])
            elif way == "broken":
                a = dev["a"]
                self.D.on_block_broken(a[0], a[1], a[2], None, 0, None, "test")
            elif way == "floor":
                b = her.body
                b.blood = b.blood_max * 0.59            # (past the floor's hard mark for blood: Devices._floor lets her go)
                self._bodies(0.05)
            elif way == "bound":
                if n is not None:
                    n.d["ahold"]["end_t"] = self.now - D.HELD_BOUND - 1.0
                    self.H.s.npcs.index[her.nid].setdefault("taken", {})["end_t"] = n.d["ahold"]["end_t"]
                    self.run(2.0, hive=None)
                else:
                    her.sm["taken"]["end_t"] = self.now - D.HELD_BOUND - 1.0
                    self.far(1.0)
            elif way == "record":
                self._to_record(her)
                self.D.release_record(her.nid, "freed", "p")
            else:
                raise KeyError(way)
        return dev is None or her.nid not in dev["occ"]

    # -- time
    def _registry(self):
        return _Halted(self) if self.halted else _NOOP

    def _real(self, secs):
        """Real seconds on the tick counter (twenty ticks a second)."""
        self._frac += secs / 0.05
        whole = int(self._frac + 1e-9)
        self._frac -= whole
        self.H.s.tick_n += whole

    def wait(self, real):
        """Real seconds pass and the clock hardly moves (a hold, a cooldown)."""
        self._real(float(real) + 0.05)
        self.H.s.clock.t += 0.01
        P.tick_live(self.D, force=True)

    def _held_here(self):
        act = self.H.s.npcs.active
        return [n for n in list(act.values()) if (n.d.get("ahold") or {}).get("hive") == self.hive["id"]]

    def _bodies(self, dt):
        """One body step of dt clock seconds for every woman held in the world."""
        s = self.H.s
        real = dt / s.clock.scale
        now = s.clock.t
        for n in self._held_here():
            pin = self.pins.get(n.id)
            if not pin:
                self.D._update_held(n, real, now)
                continue
            self.women[n.id].set(**pin)
            with _Pinned(self.women[n.id], pin):
                self.D._update_held(n, real, now)

    def _beat(self, dtc, mode):
        H, hive = self.H, self.hive
        self.beat_h = dtc / GH                  # (how long the beat about to be settled was, game hours)
        self._hold_ledger()
        if mode == "full":
            from sentient.hollow import beat2
            beat2.run(H, hive, dtc, self.now)
        else:
            if self.gen == 2:
                with _HeldLines(self):
                    ECO.settle(H, hive, dtc, self.now)
                self._hold_ledger()
            self.D.work(hive, dtc, self.now)
        self._hold_ledger()

    def run(self, secs, scale=1.0, step=None, every=None, hive="work", until=None):
        """The clock on by secs clock seconds: the women in the world by Devices._update_held in steps of `step` clock
        seconds (the device's tick once a real second: `scale` clock seconds), the hive every `every` clock seconds
        ("work": the settle, every device's work, bg of the women out of the world; "full": beat2.run; None).  until(bed):
        stop when it is true.  Returns until's answer (False when it never was)."""
        clock = self.H.s.clock
        was = clock.scale
        try:
            for _ in self._walk(secs, scale, step, every, hive):
                if until is not None and until(self):
                    return True
        finally:
            clock.scale = was
        return False

    def _walk(self, secs, scale=1.0, step=None, every=None, hive="work"):
        """run(), one step at a time."""
        clock = self.H.s.clock
        clock.scale = float(scale)
        end = clock.t + float(secs)
        inw = bool(self._held_here())
        if step is None:
            step = max(0.5 * scale, 0.5) if inw else secs
        if every is None:
            every = max(1.0, step) if inw else 20.0
        beat_t = clock.t
        due = clock.t + every
        while clock.t < end - 1e-9:
            dt = min(step, end - clock.t)
            if hive:
                dt = min(dt, due - clock.t)
            clock.t += dt
            self._real(dt / scale)
            with self._registry():
                self._bodies(dt)
                if hive and (clock.t >= due - 1e-9 or clock.t >= end - 1e-9):
                    self._beat(clock.t - beat_t, hive)
                    beat_t = clock.t
                    due = clock.t + every
                if self.panels:
                    P.tick_live(self.D)
            yield dt

    def far(self, secs, steps=1):
        """Only this device's work and the bg of its women out of the world, over secs clock seconds in `steps` equal steps
        (no ledger, no other device)."""
        H, hive, dev = self.H, self.hive, self.dev
        act, idx = H.s.npcs.active, H.s.npcs.index
        dt = float(secs) / steps
        t0 = self.now
        with self._registry():
            k = D.KINDS[self.kind]
            for i in range(steps):
                H.s.clock.t = t0 + dt * (i + 1)
                now = H.s.clock.t
                k.work(H, hive, dev, dt, now)
                for slot, nid in list(self.D.occupants(dev)):
                    if nid not in act:
                        k.bg(H, hive, dev, slot, nid, idx[nid], dt, now)
        self._real(secs)

    # -- the ledger
    def nominal(self):
        """Every multiplier 1.0, the banks full, every stock well supplied - and held so."""
        made = set(KS.field(self.kind, "makes", 2))
        for k, v in NOMINAL.items():
            if k not in made:
                self.line(k, v)
        self.holds["perfusion"] = 0.5           # (the middle of its factor, x 1.0 - as in a hive with no Orrery; free("perfusion") lets the bank tell)
        for d in (1, 2, 3):
            self.bank(1.0, deck=d)
        eats = {}
        for dev in self.hive["devices"].values():
            eats.update(KS.field(dev["kind"], "eats", 2))
        for res in list(eats) + ["gel", "lumen"]:
            if res in KS.STOCKS and res not in made and res not in ECO.SELF_DRAWN:
                self.stock(res, max(4.0, 0.6 * _cap(self.hive, res)))

    def _hold_ledger(self, only=None):
        """The held lines, banks and stocks put back where they are held (only: these lines alone)."""
        if self.gen != 2:
            return
        eco = self.eco
        for key, v in self.holds.items():
            what, _, name = key.partition(":")
            if only is not None and (what != "line" or name.partition("@")[0] not in only):
                continue
            if what == "line":
                line, _, d = name.partition("@")
                if line == "water":
                    eco["water_u"] = v * _water_cap(self.hive)
                    eco["line"]["water"] = v
                elif d:
                    eco["line"][line][int(d) - 1] = v
                else:
                    eco["line"][line] = v
            elif what == "bank":
                _set_bank(eco, int(name) - 1, v)
            elif what == "stock":
                if name == "lumen":
                    ECO._set_lumen(self.hive, v)
                else:
                    eco["stock"][name] = v
        if only is None:
            self.hive["power"] = round(sum(eco["power"]["bank"]) / 3.0, 4)      # (as power_settle leaves it for v1's readers)

    def free(self, *names):
        """These are no longer held: lines, "bank", stocks, "perfusion"."""
        for key in list(self.holds):
            what, _, name = key.partition(":")
            if name.partition("@")[0] in names or what in names:
                self.holds.pop(key)

    def _deck(self, deck):
        return int(deck) if deck is not None else ECO.deck_index(self.dev) + 1

    def line(self, name, v=None, deck=None):
        """A line, read (0..1) or set and held (a per-deck line at the device's deck, or `deck`)."""
        if v is None:
            L = self.eco["line"].get(name)
            return float(L[self._deck(deck) - 1]) if isinstance(L, list) else float(L)
        if name in ECO.DECKED:
            for d in ((deck,) if deck is not None else (1, 2, 3)):
                self.holds["line:%s@%d" % (name, d)] = float(v)
        else:
            self.holds["line:" + name] = float(v)
        self._hold_ledger()
        return v

    def bank(self, v=None, deck=None):
        """The deck's power bank (0..1), read or set and held; its band follows it."""
        d = self._deck(deck)
        if v is None:
            return float(self.eco["power"]["bank"][d - 1])
        self.holds["bank:%d" % d] = float(v)
        self._hold_ledger()
        return v

    def band(self, name=None, deck=None):
        """The deck's band, read or set and held ("full" "dim" "shed" "release" "failed")."""
        if name is None:
            return self.eco["power"]["band"][self._deck(deck) - 1]
        self.bank(BAND_MID[name], deck)
        return name

    def stock(self, res, v=None):
        """The hive's bank of a stock, read or set and held."""
        if v is None:
            return float(ECO.stock_of(self.hive, res))
        self.holds["stock:" + res] = float(v)
        self._hold_ledger()
        return v

    def tray(self, res, v=None, dev=None):
        """The device's tray of a product, read or set once."""
        t = (dev or self.dev).setdefault("tray", {})
        if v is not None:
            t[res] = v
        return float(t.get(res, 0.0) or 0.0)

    def made(self, res):
        """What the ledger has counted as made of it since the bed was made (unrounded; goods in a tray are not in yet)."""
        return self.tally.get(("made", res), 0.0)

    def used(self, res):
        return self.tally.get(("used", res), 0.0)

    def learned(self, key, sub=None):
        """What was given to economy.learn for a knowledge value since the bed was made (its level itself: bed.eco["study"])."""
        return self.tally.get(("learned", key if sub is None else "%s:%s" % (key, sub)), 0.0)

    def goods(self, res):
        """Everything of a stock the hive has or ever had since the bed was made: banked, in trays, on the belts, in gullets
        and capsules, lying about as items, and used, spilled or paid on a debt."""
        eco, t = self.eco, self.tally
        out = float(ECO.stock_of(self.hive, res)) + t.get(("used", res), 0.0) + t.get(("spill", res), 0.0) + t.get(("lost", res), 0.0)
        out += t.get(("debt", res), 0.0) - float((eco.get("debt") or {}).get(res, 0.0) or 0.0)
        out += float(LG.pipeline(self.hive).get(res, 0.0) or 0.0) + self.racked(res)
        for it in self.items:
            pr = LG.product(it)
            if pr is not None and pr[0] == res:
                out += pr[1] * float(it.get("n", 1) or 1)
        return out

    def gained(self, res):
        """What the hive has gained of a stock since the bed was made, wherever it is now (for a stock that is held: what
        the ledger counted, and the trays)."""
        if "stock:" + res in self.holds:
            return self.made(res) + self.tally.get(("lost", res), 0.0) + float(LG.pipeline(self.hive).get(res, 0.0) or 0.0) + self.racked(res)
        return self.goods(res) - self._goods0.get(res, 0.0)

    def racked(self, res):
        """Flasks of a fluid that stand in the machines' own racks: the goods post carries none of them (logistics.pipeline leaves
        them out), a Wright cuts them."""
        if res not in getattr(LG, "FLUIDS", ()):
            return 0.0
        return sum(float((d.get("tray") or {}).get(res, 0.0) or 0.0) for d in self.hive["devices"].values())

    def carry(self, gh=1.0):
        """The goods post for gh game hours (Logistics.beat): trays to the gullets, capsules, crates home."""
        for _ in range(max(1, int(round(gh * GH / 10.0)))):
            self.H.s.clock.t += 10.0
            self._real(10.0)
            self._hold_ledger()
            self.H.logi.beat(self.hive, self.now)

    def rate(self):
        """economy.rate of the device as this beat left it."""
        return ECO.rate(self.hive, self.dev)

    # -- the panel
    def window(self, dev=None, slot=None, tab=None):
        """A panel opened (panel() keeps it in the bed's own list, its changes sent as the bed runs)."""
        return Panel(self, dev, slot, tab)

    def panel(self, slot=None, tab=None, dev=None):
        p = self.window(dev, slot, tab)
        self.panels.append(p)
        return p

    def act(self, verb, slot=None, arg=None, dev=None):
        """The player's hand on a verb of the panel (the panel opened for it and closed after)."""
        p = self.window(dev, slot)
        try:
            with self._registry():
                return p.act(verb, slot, arg)
        finally:
            p.close()

    def offers(self, slot=None, dev=None):
        """{(verb, place): ArgOffer} over every tab of the panel, focused on a place."""
        p = self.window(dev, slot)
        out = {}
        for tab in p.tabs:
            p.focus(slot, tab)
            out.update(p.offers)
        p.close()
        return out

    def sequence(self, seq, slot=None, wait=60.0, until=None, did=None):
        """A sequence of the panel (its key, or a Seq) worked through as a player would: whatever step is ready done, the
        waits it asks for waited (up to `wait` real seconds, the hive running), until no step is left - or until() is true.
        did: a dict that is given {verb: Did} as they come.  The verbs done, in order."""
        with self._registry():
            return self._sequence(self.dev, seq, slot, wait, until, did)

    def _sequence(self, dev, seq, slot, wait, until, did):
        k, C = P.kind_of(dev, self.H, self.hive)
        seqs = [C.seqs[seq] if isinstance(seq, str) else seq] if seq is not None else \
            [sq for sq in C.seqs.values() if sq.cls == "release" and sq.on == "slot"]
        steps = [st.v for sq in seqs for st in sq.steps if st.v and not st.auto]
        first = ["free"] if seq is None else []
        p = self.window(dev, slot)
        out, waited = [], 0.0
        try:
            for _ in range(80):
                if until is not None and until():
                    return out
                done = False
                for v in first + steps:
                    if v in out and v not in first and until is None:
                        continue
                    if p.find(v, slot) is not None:
                        got = p.act(v, slot)
                        if did is not None:
                            did[v] = got
                        if got:
                            done = True
                            out.append(v)
                            break
                if done:
                    continue
                if waited >= wait or (until is None and set(steps) <= set(out)):
                    return out
                self.run(1.0, hive="work")
                self._real(1.0)
                waited += 2.0
            return out
        finally:
            p.close()

    def release(self, her, wait=60.0, did=None):
        """The whole release as the panel offers it: its sequence's steps in order, the waits it asks for, or the kind's plain
        `free`.  True when she is out."""
        dev, slot = her.dev, her.slot
        if dev is None:
            return True
        with self._registry():
            self._sequence(dev, None, slot, wait, lambda: her.nid not in dev["occ"], did)
        return her.nid not in dev["occ"]

    # -- effects and chores
    def effect(self, key, arg=None, by="p"):
        """A sabotage or loot effect without the panel: an effect key (integration 3.9) or one of the kind's own verbs."""
        key = dict(KS.field(self.kind, "effects", 2) or {}, **(getattr(self.k, "effects", None) or {})).get(key, key)
        with self._registry():
            if key.startswith("take:"):
                return ECO.take_loot(self.H, self.hive, self.dev, key, by, now=self.now)
            return ECO.sabotage(self.H, self.hive, self.dev, key, by, self.now, arg)

    def unit(self, caste="wright"):
        """One of the hive's own of a caste (its id: hive_hand takes it), added to the hive when it has none."""
        got = self.H.units_of(self.hive, caste)
        if got:
            return got[0]
        nid = "u_%s" % caste
        self.H.s.npcs.index[nid] = {"id": nid, "alive": True, "hcaste": caste, "ax": "unit", "name": "one of the hive"}
        self.hive["units"].append(nid)
        return nid

    def chores(self):
        """The ChoreSpecs of the kind in a factory hive, {job: spec}."""
        CH = chores_module()
        if CH is not None:
            return {c.job: c.spec for c in CH.specs(self.kind, self.gen)}
        return {c["job"]: c for c in KS.chores_for(self.kind, self.gen)}

    def rule_ctx(self, slot=None):
        """The rule context of the device (kindspec.context), as the hive's chores and exits read it (a roll always falls)."""
        her = None
        occ = self.dev["occ"]
        if slot is not None and occ[slot]:
            her = self.women.get(occ[slot])
        if her is None:
            return KS.context(dev=self.dev, hive=self.hive, now=self.now, waive=("roll",))
        n, ah = her.n, her.ah
        notes = self.hive.get("notes") if isinstance(self.hive.get("notes"), dict) else {}
        return KS.context(med=her.med, body=n.body if n is not None else None, mind=n.mind.emotions if n is not None else None, ah=ah,
                          dev=self.dev, hive=self.hive, taken=(her.rec or {}).get("taken"), idx=her.sm.get("taken"),
                          notes=notes.get(her.nid) or {}, held_h=max(0.0, self.now - float((ah or {}).get("t") or self.now)) / GH,
                          now=self.now, waive=("roll",))

    def holds_true(self, rule, slot=None):
        """Does a rule of the row hold now - of the woman at `slot`, or of anyone in it, or of the machine alone?"""
        occ = [i for i, o in enumerate(self.dev["occ"]) if o] if slot is None else [slot]
        return any(KS.test(rule, self.rule_ctx(i)) for i in occ + ([None] if slot is None else []))

    def meet(self, rule, slot=None):
        """Things changed until a rule of the row holds (a chore's `when`, a stop, an exit): the machine, the hive, the woman
        in it (one is put in when the rule is about her).  Returns the clauses it could not bring about ([]: it holds)."""
        for alt in (rule["any"] if isinstance(rule, dict) else [rule]):
            for _ in range(3):                      # (a woman put in for one clause may start the machine another wants stopped)
                for c in alt or ():
                    if isinstance(c, dict):
                        self.meet(c, slot)
                    elif not self.holds_true([c], slot):
                        _meet(self, c[0], _just(c[1], c[2]), slot)
                if self.holds_true(alt, slot):
                    return []
        alt = rule["any"][0] if isinstance(rule, dict) else rule
        return [c for c in alt or () if not self.holds_true(c if isinstance(c, dict) else [c], slot)] or [alt]

    def open_chores(self):
        """The jobs open at the device now."""
        CH = chores_module()
        if CH is not None:
            return list(CH.refresh(self.H, self.hive, self.dev, self.now))
        return [job for job, spec in self.chores().items() if _open(self, spec)]

    def stock_for(self, job):
        """What the job is done with: its materials in the bank (well over the reserves), a Mask where a face is to be grown."""
        if job == "skin":
            self.unit("mask")
        for res, n in self.chores()[job]["needs"].items():
            self.holds.pop("stock:" + res, None)
            if res == "lumen":
                ECO._set_lumen(self.hive, 30.0)
            elif res == "water":                            # (the cisterns' line, not a stock)
                self.holds.pop("line:water", None)
                self.eco["water_u"] = _water_cap(self.hive)
                self.eco["line"]["water"] = 1.0
            else:
                self.eco["stock"][res] = max(float(self.eco["stock"].get(res, 0.0)), 12.0 + float(n))
                self.eco["debt"].pop(res, None)

    def do(self, job, by=None, **kw):
        """One of the hive's own does the job (its first caste's unit, or `by`).  True when its effect was done.  kw: what the
        job is done with (chores.do passes it on); a Mask is brought for a face to grow on."""
        spec = self.chores()[job]
        who = by if by is not None else self.unit(spec["caste"][0])
        with self._registry():
            return do_chore(self, spec, who, **kw)

    # -- twins and states
    def twin(self, halted=False):
        """A deep copy of the whole of it (halted: the kind's tick, ease, work and bg do nothing in the copy)."""
        t = object.__new__(Bed)
        memo = {id(self.ctx): self.ctx, id(self.k): self.k, id(self): t}
        t.__dict__.update(copy.deepcopy({k: v for k, v in self.__dict__.items() if k != "panels"}, memo))
        t.panels = []
        t.halted = bool(halted)
        if self.gen == 2:
            _TALLY[id(t.hive["eco"])] = t.tally
        return t

    def words(self):
        """Every event word that reached anyone."""
        return {w for _, _, w in self.events if isinstance(w, str)}

    def fx(self, name=None):
        """The fx messages sent ({"t": "fx", "kind": ...}), all or of one kind."""
        return [m for m in self.sent if isinstance(m, dict) and m.get("t") == "fx" and (name is None or m.get("kind") == name)]

    def snap(self, her):
        """Her hold as the snapshot carries it."""
        with self._registry():
            return self.D.snap(her.n)

    def tile(self, dev=None):
        """The device's whole published tile (Devices.state)."""
        return self.D.state(self.hive, dev or self.dev)

    def state(self):
        """The hive's records and its women's (cosmetics, looks and the tile's version left out), to compare with diff()."""
        return copy.deepcopy(records(self))

    def diff(self, a, b=None):
        """The paths that changed since state() gave `a`: ["dev.st.flow 0.0 -> 1.0", ...]."""
        return paths(a, records(self) if b is None else b)


def together(beds, secs, scale=1.0, step=None, every=None, hive="work", seed=0, before=None, after=None):
    """Several beds through the same time, step by step, with the same dice at every step: twins differ only by what was
    made different.  before(i): called before step i of all of them; after(i): after it (True: stop there)."""
    was = [b.H.s.clock.scale for b in beds]
    walks = [b._walk(secs, scale, step, every, hive) for b in beds]
    i = 0
    try:
        while True:
            if before is not None:
                before(i)
            done = 0
            for w in walks:
                random.seed(seed * 1000003 + i)
                done += next(w, None) is None
            i += 1
            if done or (after is not None and after(i)):
                return i
    finally:
        for b, w in zip(beds, was):
            b.H.s.clock.scale = w


class _Pinned:
    """While her device is worked its kind finds a pinned woman as she is pinned: the body's own step, just before, has reckoned
    her pulse, her blood pressure and the like anew."""

    def __init__(self, her, pin):
        self.her, self.pin = her, {k: v for k, v in pin.items() if k != "bleeding"}    # (opened in here, the guard would blame the kind)
        dev = her.dev
        self.k = D.KINDS.get(dev["kind"]) if dev is not None else None
        self.was = {}

    def _first(self, fn):
        def hook(H, hive, dev, slot, n, *a, **kw):
            if getattr(n, "id", None) == self.her.nid and n.d.get("ahold"):
                self.her.set(**self.pin)
            return fn(H, hive, dev, slot, n, *a, **kw)
        return hook

    def __enter__(self):
        for name in ("tick", "ease") if self.k is not None else ():
            if name in self.k.__dict__:
                self.was[name] = self.k.__dict__[name]
            setattr(self.k, name, self._first(getattr(self.k, name)))
        return self

    def __exit__(self, *a):
        for name in ("tick", "ease") if self.k is not None else ():
            self.k.__dict__.pop(name, None)
        if self.k is not None:
            self.k.__dict__.update(self.was)
        return False


class _HeldLines:
    """While a bed's ledger is settled, the lines it holds are held where the multipliers read them too (the settle moves
    heat, calm, rhythm and nerve toward what the hive makes before it reads them), and so is the perfusion."""
    LINES = ("heat", "calm", "rhythm", "nerve")

    def __init__(self, bed):
        self.bed = bed
        self.raw, self.perf = getattr(ECO, "_mult_raw", None), getattr(ECO, "_perfusion", None)

    def __enter__(self):
        bed, raw, perf = self.bed, self.raw, self.perf
        if raw is not None:
            def held(hive, *a, **kw):
                if hive is bed.hive:
                    bed._hold_ledger(self.LINES)
                return raw(hive, *a, **kw)
            ECO._mult_raw = held
        if perf is not None and "perfusion" in bed.holds:
            ECO._perfusion = lambda hive, *a, **kw: bed.holds["perfusion"] if hive is bed.hive else perf(hive, *a, **kw)
        return self

    def __exit__(self, *a):
        if self.raw is not None:
            ECO._mult_raw = self.raw
        if self.perf is not None:
            ECO._perfusion = self.perf
        return False


class _Nothing:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


_NOOP = _Nothing()


class _Halted:
    """While a halted twin moves, its kind's hooks do nothing (devices.KINDS holds one Kind a key: swapped, put back)."""

    def __init__(self, bed):
        self.kind = bed.kind
        self.was = None

    def __enter__(self):
        self.was = D.KINDS[self.kind]
        cls = type("Halted", (type(self.was),), {"tick": lambda *a, **kw: [], "ease": lambda *a, **kw: [], "work": lambda *a, **kw: False,
                                                 "bg": lambda *a, **kw: None})
        h = object.__new__(cls)
        h.__dict__.update(self.was.__dict__)
        D.KINDS[self.kind] = h
        return self

    def __exit__(self, *a):
        D.KINDS[self.kind] = self.was
        return False


class as_live:
    """`with as_live(kind) as lacks:` - a kind whose row is not live, run as if it were (in this process, until the block ends).
    lacks: what kindspec would still ask of the row before it may be live ("": nothing; None: it is live)."""

    def __init__(self, kind):
        self.kind = kind
        self.row = KS.SPECS.get(kind)
        self.was = self.row is None or bool(self.row["live"])

    def _set(self, on):
        self.row["live"] = on
        KS._derive()
        ECO._ROWS.clear()
        CM.load_minds([self.kind])

    def __enter__(self):
        if self.was:
            return None
        lacks = ""
        try:
            mod = importlib.import_module("sentient.hollow.kspec." + self.kind)
            KS._K(**dict(mod.ROW, live=True))
        except (ValueError, KeyError, TypeError, ImportError) as e:
            lacks = str(e)
        self._set(True)
        return lacks

    def __exit__(self, *a):
        if not self.was:
            self._set(False)
        return False


def _just(op, v):
    """A value that just satisfies a clause (a hair inside it: 1 - 0.9 is less than 0.1)."""
    if op in (">=", "<=") and isinstance(v, float) and v:
        return v + (1e-6 if op == ">=" else -1e-6) * max(1.0, abs(v))
    if op == ">":
        return v + 1 if isinstance(v, int) else v + max(0.01, 0.02 * abs(v))
    if op == "<":
        return v - 1 if isinstance(v, int) and v >= 1 else v - max(0.01, 0.02 * abs(v))
    if op == "!=":
        return not v if isinstance(v, bool) else v + 1 if _num(v) else "another" if isinstance(v, str) else 1
    if op == "in":
        return v[0]
    if op == "not in":
        return None
    return v


def _meet(bed, path, x, slot):
    """One path of the rule language given a value (kindspec's PATHS and PREFIXES)."""
    dev, hive, now = bed.dev, bed.hive, bed.now
    seg = path.split(".")
    root, name, rest = seg[0], seg[1] if len(seg) > 1 else "", seg[2] if len(seg) > 2 else None
    if root == "dev":
        if name in ("occ", "free"):
            want = int(x) if name == "occ" else int(dev["slots"]) - int(x)
            held = sum(1 for o in dev["occ"] if o)
            if bed.k.holds and want > held:
                bed.fill(n=want - held)
            for i, o in enumerate(dev["occ"]):
                if o and sum(1 for y in dev["occ"] if y) > want:
                    bed.let_out(bed.women[o])
        elif name == "svc_h":
            dev["svc_t"] = now - float(x) * GH - 1.0
        elif name == "sab":
            dev["sab"] = {"grit": {"t": now, "by": "p", "lv": 0.05, "eff": "stop", "lk": []}} if x else {}
        elif name in ("jam", "fault", "broken"):
            if name == "jam" and x:
                bed.effect("jam")
            dev[name] = bool(x)
            if name != "jam":
                dev[name + "_t"] = now
        elif rest is not None:
            if (name, rest, bool(x)) in (("st", "on", False), ("proc", "stopped", True)):
                bed.effect("stop")                  # (every mark the engine's own stop leaves, not this one alone)
            C = P.compiled(dev["kind"]) if name == "p" else None
            d = dev.setdefault(name, {})
            if C is not None and rest in C.dials and C.dials[rest].on == "slot":
                d[rest] = [x] * int(dev["slots"])   # (a dial of every place)
            elif isinstance(d, dict):
                d[rest] = x
        else:
            dev[name] = x
        ECO.invalidate(hive)
        return
    if root == "hive":
        if name == "line":
            bed.line(rest, float(x))
        elif name == "stock":
            bed.holds.pop("stock:" + rest, None)
            if rest == "lumen":
                ECO._set_lumen(hive, float(x))
            elif rest in ECO.HIVE_COUNTERS:
                hive[rest] = x
            else:
                bed.eco["stock"][rest] = float(x)
        elif name == "walls":
            w = bed.eco.setdefault("growth", {}).setdefault("walls", [])
            while len(w) < x:
                w.append({"cell": [int(hive["x"]) + len(w), int(hive["y"]), int(hive["z"])], "bid": 1, "meta": 0, "t": now})
        elif name == "pw":
            bed.bank(float(x))
        elif name == "band":
            bed.band(KS.BANDS[int(x)])
        elif name == "power":
            for d in (1, 2, 3):
                bed.bank(float(x), deck=d)
        else:
            hive[name] = x
        return
    if root in ("now", "roll"):
        return
    occ = [o for o in dev["occ"] if o]
    nid = dev["occ"][slot] if slot is not None else occ[0] if occ else None
    her = bed.women.get(nid) if nid else (bed.put("rested") if bed.k.holds else None)
    if her is None:
        return
    if root == "world":
        bed.come(her) if x else bed.leave(her)
        return
    med = her.med
    if root == "held_h":
        if her.ah is not None:
            her.ah["t"] = now - float(x) * GH - 1.0
    elif root == "med":
        if name == "draw_h":
            med["draw_t"] = now - float(x) * GH - 1.0
        elif name == "calls":
            med["calls"] = {"mark": x}
        elif name == "memgap":
            med["memgap"] = [{"who": "k0", "until": now + DAY} for _ in range(int(x))]
        elif name == "marrow":
            med["mob"] = dict(med.get("mob") or {}, t=now - 48.0 * GH * float(x) - 1.0)
        elif name in ("dose", "mob") and rest in ("h", "days"):
            d = med[name] = dict(med.get(name) or {})
            d["t" if rest == "h" else "last"] = now - float(x) * (GH if rest == "h" else DAY) - 1.0
        elif rest is not None:
            med[name] = dict(med.get(name) or {}, **{rest: x})
        else:
            her.set(**{name: x})
        if her.n is not None:
            her.sm["med"] = dict(med)
    elif root == "body" and her.body is not None:
        b = her.body
        if name == "head_pain":
            b.parts["head"]["pain"] = float(x)
        elif name == "fracture":
            if x:
                her.set(frac="l_forearm")
        elif name == "unconscious":
            b.unconscious = bool(x)
            b.consciousness = 0.1 if x else 1.0
        else:
            her.set(**{name: x})
    elif root == "mind" and her.n is not None:
        her.n.mind.emotions[name] = float(x)
    elif root == "ah" and her.ah is not None:
        her.ah[name] = x
    elif root in ("taken", "idx"):
        for d in ((her.rec or {}).get("taken"), her.sm.get("taken")):
            if isinstance(d, dict):
                d[name] = x
    elif root == "notes":
        hive.setdefault("notes", {}).setdefault(her.nid, {})[name] = x


def will_flags(kind):
    """The kind's will flags: what her own modes set in her hold (mind.will; for an old kind captive_mind's table)."""
    will = (KS.field(kind, "mind", 2) or {}).get("will") or {}
    return sorted(set(will.values()) | set(getattr(CM, "WILL_OF", {}).get(kind) or ()))


# ====================================================================== small ledger helpers
def _cap(hive, res):
    try:
        return float(ECO.cap_of(hive, res) or 0.0)
    except Exception:
        return 10.0


def _water_cap(hive):
    try:
        return float(ECO.cap_of(hive, "water") or ECO.WATER_CAP0)
    except Exception:
        return float(ECO.WATER_CAP0)


def _set_bank(eco, d, v):
    pw = eco["power"]
    pw["bank"][d] = v
    band = ECO.band_of(v)
    pw["band"][d] = band
    pw["failed"][d] = band == "failed"
    pw["care_f"][d] = 1.0
    if band != "failed":
        pw["fail_t"][d] = None


# ====================================================================== the hive's chores
def chores_module():
    """sentient/hollow/chores.py when the game has it (WP-23), else None."""
    try:
        from sentient.hollow import chores as CH
        return CH
    except ImportError:
        return None


def _open(bed, spec):
    """Is a chore to be done at the device now, by its rule alone (economy_minds.md 6.1; a broken machine has only its
    regrowth, and none while it regrows)?"""
    dev = bed.dev
    if bool(dev.get("broken")) != (spec["job"] == "regrow") or isinstance(dev.get("regrow"), dict):
        return False
    return any(KS.test(spec["when"], bed.rule_ctx(i)) for i in [None] + [i for i, o in enumerate(dev["occ"]) if o])


def do_chore(bed, spec, by, **kw):
    """A ChoreSpec done by `by` (a unit's id, "hive" for the unseen hand): chores.do when the game has it, else as
    economy_minds.md 6.1 has it - the hive's hand only, open, every material there or nothing, the kind's hook (or
    growth's), the materials spent when it was done."""
    CH = chores_module()
    H, hive, dev = bed.H, bed.hive, bed.dev
    if spec["job"] == "skin":
        kw.setdefault("mask", bed.unit("mask"))
    if CH is not None:
        CH.refresh(H, hive, dev, bed.now)
        return bool(CH.do(H, hive, dev, spec["job"], by, now=bed.now, **kw))
    if not D.hive_hand(H, hive, by) or not _open(bed, spec):
        return False
    for res, n in spec["needs"].items():
        if ECO.stock_of(hive, res) + 1e-9 < n:
            return False
    fn = getattr(D.KINDS[bed.kind], spec["fn"], None)
    own = fn is not None and getattr(type(D.KINDS[bed.kind]), spec["fn"], None) is not getattr(D.Kind, spec["fn"], None)
    got = _generic_chore(bed, spec, by) if not own or spec["fn"] == "service" else None
    if own:
        takes = inspect.signature(fn).parameters
        give = dict(kw, by=by, now=bed.now, mask_nid=kw.get("mask"))
        if not any(p.kind is p.VAR_KEYWORD for p in takes.values()):
            give = {k: v for k, v in give.items() if k in takes}
        got = fn(H, hive, dev, **give) or got
    ok = got is True or (isinstance(got, (list, tuple, dict)) and bool(got))
    if ok:
        if isinstance(got, (list, tuple)):
            H.logi.store(hive, [x for x in got if isinstance(x, dict)])
        elif isinstance(got, dict):
            LG.gullet_put(hive, int(dev.get("deck", 1) or 1), got)
        for res, n in spec["needs"].items():
            ECO.draw(hive, res, n)
    return ok


def _generic_chore(bed, spec, by):
    """growth's own repair and regrow, and the service (the holds lifted, the dials back): until chores.py has them."""
    from sentient.hollow import growth as GR
    H, hive, dev, now = bed.H, bed.hive, bed.dev, bed.now
    if spec["job"] == "repair":
        return bool(GR.repair(H, hive, dev, by, now))
    if spec["job"] == "regrow":
        return bool(GR.regrow_start(H, hive, dev, by, now))
    if spec["job"] == "service":
        ECO.mend(hive, dev, now)
        D.KINDS[bed.kind].retune(H, hive, dev, by)
        dev["svc_t"] = round(now, 1)
        dev["sab"] = {}
        dev["p_low"] = False
        return True
    if spec["job"] in ("restart", "unjam"):
        ECO.resume(dev, by, hive=hive)
        return True
    if spec["job"] in ("collect", "scrape"):
        return LG.collect(hive, dev) or False
    if spec["job"] == "crown":
        return ECO.put(hive, "crowns", 1, None) > 0
    raise NotImplementedError("no hook %r of %s, and the generic one is in chores.py (WP-23), which the game does not have yet" % (
        spec["fn"], bed.kind))


# ====================================================================== states compared
COSMETIC = ("cfg", "v", "shown", "looks", "g", "tell")


def records(bed):
    """The hive and its women as plain JSON data (what an act may change), cosmetics left out, and the clues a panel publishes
    when it is opened (st.clue: panel.ensure_clues, from the hive's seed)."""
    H, hive = bed.H, bed.hive
    h = {k: v for k, v in hive.items() if k != "devices"}
    h["devices"] = {i: {k: v for k, v in dev.items() if k not in COSMETIC} for i, dev in hive["devices"].items()}
    for dev in h["devices"].values():
        if isinstance(dev.get("st"), dict) and "clue" in dev["st"]:
            dev["st"] = {k: v for k, v in dev["st"].items() if k != "clue"}
    people = {}
    for nid, her in bed.women.items():
        n = her.n
        rec = her.rec or {}
        sm = {k: v for k, v in (H.s.npcs.index.get(nid) or {}).items() if k in ("med", "taken", "failing", "alive")}
        people[nid] = {"med": rec.get("med"), "hold": rec.get("ahold"), "taken": rec.get("taken"), "sm": sm, "crown": rec.get("crown"),
                       "body": n.body.to_json() if n is not None else rec.get("body")}
    return json.loads(json.dumps({"hive": h, "women": people}, default=repr))


def paths(a, b, at="", out=None, tol=0.0):
    """Every path at which two JSON values differ: ["dev.st.on True -> False", ...]."""
    out = [] if out is None else out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            p = "%s.%s" % (at, k) if at else str(k)
            if k not in a:
                out.append("%s (new) %s" % (p, _short(b[k])))
            elif k not in b:
                out.append("%s (gone) %s" % (p, _short(a[k])))
            else:
                paths(a[k], b[k], p, out, tol)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            paths(x, y, "%s[%d]" % (at, i), out, tol)
    elif _num(a) and _num(b):
        if abs(a - b) > tol:
            out.append("%s %.6g -> %.6g" % (at, a, b))
    elif a != b:
        out.append("%s %s -> %s" % (at, _short(a), _short(b)))
    return out


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _short(v, n=60):
    s = json.dumps(v, default=repr)
    return s if len(s) <= n else s[:n - 3] + "..."


# ====================================================================== the context
class Ctx:
    """What checks(ctx) is given (the module's docstring; runs/wp31r/interface.md)."""
    GH, DAY, CARE, WAYS, PROFILES = GH, DAY, CARE, WAYS, PROFILES

    def __init__(self, kind, seed=1, world=None, reach=None):
        """reach: the REACH of the kind's own file, for the runner's scenes: its "bed" is done to every bed as it is made, its
        "woman" to every rested woman before she is put in."""
        self.reach = {k: v for k, v in (reach or {}).items() if k in ("bed", "woman")}
        self.kind = kind
        self.seed = int(seed)
        self.world = world
        self.results = []
        self.k = D.KINDS.get(kind)
        self.sp = KS.SPECS.get(kind)
        self.made = []                          # every bed made (the runner reads what they saw)

    def field(self, name):
        """A field of the row as a factory hive reads it."""
        return KS.field(self.kind, name, 2)

    def rng(self, tag=""):
        """A random.Random of the run's seed, the kind and `tag`: the same for the same seed, whatever ran before."""
        return random.Random(zlib.crc32(("%s|%s|%s" % (self.seed, self.kind, tag)).encode()))

    def check(self, ok, what):
        self.results.append((bool(ok), str(what)))
        return bool(ok)

    def near(self, what, got, want, rel=0.02, tol=0.0):
        """got within max(tol, rel x |want|) of want: recorded with both numbers and how far off."""
        try:
            got, want = float(got), float(want)
            off = got - want
            ok = math.isfinite(got) and abs(off) <= max(tol, rel * abs(want)) + 1e-12
            allowed = max(tol, rel * abs(want))
            return self.check(ok, "%s: got %.6g, want %.6g (off by %+.4g, allowed %.4g)" % (what, got, want, off, allowed))
        except (TypeError, ValueError):
            return self.check(False, "%s: got %r, want %r" % (what, got, want))

    def bed(self, **kw):
        """A new stand-in factory hive with the kind's device in it (Bed)."""
        random.seed(self.rng("bed").randrange(1 << 30))
        b = Bed(self, **kw)
        self.made.append(b)
        if "bed" in self.reach:
            self.reach["bed"](b)
        return b

    def beds(self, n, **kw):
        """n identical beds: the same women, the same dice."""
        return [self.bed(**kw) for _ in range(n)]

    def specs(self):
        """The layout's specs of the kind, one a variant."""
        return specs(self.kind)

    # -- the source and the browser
    def source(self):
        """The text of the kind's own module."""
        with open(os.path.join(ROOT, "sentient", "hollow", "dev_%s.py" % self.kind), encoding="utf-8") as f:
            return f.read()

    def js(self, which="kind"):
        """The text of a client file: "kind", "pose", or a path under web/js."""
        name = {"kind": "hollow/kind_%s.js" % self.kind, "pose": "hollow/pose_%s.js" % self.kind}.get(which, which)
        with open(os.path.join(ROOT, "web", "js", *name.split("/")), encoding="utf-8") as f:
            return f.read()

    def node(self, script, data=None, timeout=60):
        """An ES module run in Node on a copy of web/js (three.js resolved; imports './js/hollow/...'); DATA is `data`.  Its
        last line of output, JSON, is returned; None when Node is not installed (say so, do not fail)."""
        node = shutil.which("node") or ("/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else None)
        if not node:
            return None
        tmp = _js_copy()
        run = os.path.join(tmp, "run_%s_%d.mjs" % (self.kind, len(self.results)))
        with open(run, "w", encoding="utf-8") as f:
            f.write("const DATA = %s;\n%s" % (json.dumps(data), script))
        r = subprocess.run([node, run], capture_output=True, text=True, timeout=timeout, cwd=tmp)
        try:
            return json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            raise AssertionError("the script gave no JSON line: %s" % ((r.stderr or r.stdout).strip()[-1500:]))


_JS = []


def _js_copy():
    """web/js copied once for this process with three.js resolved; removed at exit."""
    if not _JS:
        import atexit
        tmp = tempfile.mkdtemp(prefix="hollow_kind_js_")
        atexit.register(shutil.rmtree, tmp, True)
        three = "file://" + os.path.join(ROOT, "web", "lib", "three.module.min.js").replace("\\", "/")
        src = os.path.join(ROOT, "web", "js")
        for base, _, names in os.walk(src):
            to = os.path.join(tmp, "js", os.path.relpath(base, src))
            os.makedirs(to, exist_ok=True)
            for name in names:
                if name.endswith(".js"):
                    with open(os.path.join(base, name), encoding="utf-8") as f:
                        txt = re.sub(r"from\s+(['\"])three\1", "from '%s'" % three, f.read())
                    with open(os.path.join(to, name), "w", encoding="utf-8") as f:
                        f.write(txt)
        with open(os.path.join(tmp, "package.json"), "w") as f:
            f.write('{"type": "module"}')
        _JS.append(tmp)
    return _JS[0]
