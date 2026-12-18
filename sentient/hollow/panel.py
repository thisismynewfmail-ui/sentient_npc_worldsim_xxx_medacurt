"""The device panel v2's engine (CONTROLS 2-3 and 6.1; integration 3.4, P-3, F-5, F-6, F-8, F-14; audit F1(1), F3, F4,
D3 and 2 #4): a library the device framework routes the panel messages to (devices.py, WP-21), tested on stand-ins
first (tests/test_hollow_panel.py).

What it is made of:

* **Declarations** each kind writes its controls in (CONTROLS 3.2): Wd (widget builders: 30 types), Dial (a one-way
  dial), Verb (a player's verb with its safety class, precondition, effect, hold, cooldown, items, alarm), Step and
  Seq (sequences are state, not counters), Lock (five glyph-lock types with deterministic patterns), Cos (a cosmetic
  field), Alarm, ArgSpec, and Controls (the table).  compile_controls(cls) checks a table at registration (ids, classes,
  steps, dial limits, every string's length, the light rule, a way out for every holding kind) - a bad table is a
  ValueError naming the kind - and derives the kind's verb classes (wave 0's Kind.verbs) and effect keys (written into
  its KindSpec row: one truth for the registry, the guard and the sync test).  A kind without a table gets one from its
  v1 hooks (the legacy adapter, CONTROLS 2.16), so there is one renderer for every kind.
* **The spec** (hdev_open, pv 2): the structure, cached per (kind, places, variant) and signed (sig: a CRC of the
  structure alone, the same in every process), plus the values the browser can see (the header, the visible tab, the
  focused place), each from a value source (integration 3.4: st. pr. s. p. tray. med. vit. ah. line. stock. study.
  ledger. census hive. fn: pm: - and dev., now, rt).  Live values (hdev_live) are the changed ones, twice a real second.
* **The guard** (CONTROLS 3.3): the offers (exactly the enabled verbs in view, with their arguments), then an act's
  order of refusal - not declared, no panel, not offered, bad argument, hold out of order (each counted, never reaching
  the kind) - then the precondition at receipt, items, cooldown, lock, effect.  Holds are timed on the server; dials are
  judged twice (at the offer and at receipt) and only ever move their safe way.
* **The monotone-safety monitor** (CONTROLS 3.4, 3.10; audit F3, F4): every act's effect is measured before and after
  over every occupied place of the device - every exposure component, `held_s` to the projected exit (F4: a goal
  session's finish, not one hour ahead) and `held_after` (F3: her time held past her session's end, which no verb may
  raise), occupancy, procedure flags, session ends, dials, her vitals - and an act that would raise any of them is
  undone and refused (MONOTONE counts it).
* **Sabotage, overload, release, items, the alarm** (CONTROLS 3.5-3.9; audit F1(1), D3): sabotage records with their
  attribution and effect window (alarm.record), the generic overload (a fused break, empty devices only), override
  (the fast safe stop and free), mass release, loot into the pack (a full pack keeps the item where it was), items a
  verb needs (a sigil, a metal tool, a plate, food), the care reserve (gel, water, salt, haem and lumen: never offered
  at or below it), every alarm through alarm.raise_alarm (creative mode: nothing).
* **Find, cosmetics, presets, logs, traces** (CONTROLS 2.6, 2.11-2.13): the census search with its row verbs; v2
  clean_cfg (exactly the declared keys), the Looks every kind gets (LOOKS_COMMON: what the player sees and hears, never a
  body, a mind or perception), built-in and personal presets; the telemetry log in glyphs with its translation; the
  sparkline rings.

Runtime state lives on the Devices object D (integration F-14: not saved): D.panels, D.offers (Offer per connection; an
Offer also reads as wave 0's (anchor, frozenset((verb, place))) pair), D.sent, D.holding, D.traces, D.logs, D.lockrt,
D.by_console, and D.pv2 (cooldowns, rate caps, find rates, fuses).  Saved device state it owns: dev["p"] (dials),
dev["locks"] (lock epochs), dev["sab"] (sabotage records, through alarm.py), dev["ov"] (an overload in progress),
dev["p_low"] (a dial off the hive's setting: the service chore's mark).

A place is the slot an act names: wave 0's verb_slot - a device-level verb is its own place (None), never slot 0's;
per-place widgets act on the focused place.
"""
import collections
import copy
import json
import math
import re
import unicodedata
import zlib

from ..core import errors
from . import panel_math as PM
from . import panel_text as T
from . import alarm as AL

PV = 2
PANEL_R = 9.0                 # metres: the panel stays open and takes acts within this of its reference cell
USE_R = 6.0
OPEN_R = USE_R + 1.0          # metres: it opens from this close (wave 0's USE_R + 1)
LIVE_EVERY = 0.5              # real s between two live ticks of an open panel
TRACE_R, TRACE_DROP = 32.0, 48.0
FIND_RATE = 4                 # finds a real second per connection
FIND_PAGE = 10
FIND_Q_MAX = 32
LIST_MAX = 12
LOG_MAX = 16
SPEC_MAX = 16384              # bytes of the largest spec (CONTROLS 2.6)
LIVE_MAX = 1536               # bytes of a live message
HOLD_MIN, HOLD_MAX = 0.5, 5.0     # real s of a hold-to-confirm
OVERRIDE_HOLD = 3.0
OV_OPEN_HOLD, OV_PUSH_HOLD = 1.0, 3.0
FUSE_S = 5.0                  # clock s of the overload's fuse
OV_FOUND = 0.05               # an open governor housing found by the hive's service
OVERLOAD_ALARM = 0.15
OVERRIDE_ALARM = 0.05
HELD_BOUND = 0.5 * PM.GAME_HOUR   # F3: at end_t + this with no move the restraints open (the framework's bound)
LOCK_TRIES, LOCK_OUT_S = 3, 30.0
LABEL_MAX, TIP_MAX, ID_MAX = 40, 140, 24
VERB_CLASSES = ("info", "care", "sabotage", "release", "loot", "cosmetic")
HIVE_VERB = "hive"
CLASSES = VERB_CLASSES + (HIVE_VERB,)
FRAMEWORK = {"dial": "care", "override": "release", "ov_open": "sabotage", "ov_push": "sabotage"}
FRAMEWORK_EFFECTS = {"override": "stop", "ov_open": "(step)", "ov_push": "break"}
FX = ("free", "free_all", "phrase", "tap", "none")
NEEDS = ("sigil", "metal", "metal_or_plate", "food", "empty", "safe_circuit")
METALS = ("copper", "bronze", "iron", "steel", "tin", "silver", "gold")
# the care reserve (CONTROLS 3.8 with audit D3's lumen): a player's verb that uses one of these draws as a non-care
# consumer and is offered only while the stock is above the hive's reserve and it owes no care debt in it
CARE_RESERVE = ("gel", "water", "salt", "haem", "lumen")
# what a loot item takes from the hive's stocks (integration 3.6): checked against the care reserve before it is offered
ITEM_RES = {"lumen_cell": {"lumen": 1.0}, "haem_flask": {"haem": 1.0}, "hollow_gel": {"gel": 0.2}, "salt": {"salt": 1.0},
            "drip_flask": {"gel": 0.2, "water": 0.3}, "home_gel": {"gel": 0.2}}
# never overloaded (CONTROLS 3.6): the care kinds, the Vine, the Palate, the Cocoon, the Heart and the Cantor's dais
NO_OVERLOAD = ("shelfward", "orchard", "arbour", "somnarium", "cradle", "berth", "vine", "palate", "cocoon", "inmost",
               "nexus")
TYPES = ("section", "slotmap", "gauge", "meter", "bars", "vitals", "spark", "wave", "curve", "flow", "map", "log",
         "readout", "list", "lamp", "dial", "button", "toggle", "phrases", "seq", "lock", "tray", "find", "face", "bones",
         "pins", "strip", "series", "ring", "note")
LAYOUTS = ("ring6", "row3", "row4", "row6", "strip4", "tier10", "series8", "rows2x4", "pair")
WAVES = ("breath", "beat", "tremor", "sine")
VEINS = ("haem", "plasma", "silk", "ichor", "heat", "sap", "water", "pneuma", "nerve", "power", "torque", "calm")
VIT_DEFAULT = ("hr", "bp", "spo2", "temp", "pain", "stress", "con")
CONFIRMS = ("none", "arm", "hold")
SOUND_WORDS = ("volume", "sound", "loudness", "hum", "peal", "beat", "noise")
PULSE_MAX = 2.0               # Hz: no cosmetic pulses faster (the light rule)
MONOTONE = {}                 # (kind, verb) -> acts the monitor undid (CONTROLS 3.10; the tests fail on any)
REFUSED = {}                  # (kind, verb, why) -> refusals counted here when D has no counter of its own
_ID = re.compile(r"^[a-z][a-z0-9_.]*$")
_NAME = re.compile(r"^[a-z][a-z0-9_]*$")
_MISSING = object()


class TableError(ValueError):
    pass


def _fail(kind, where, msg):
    raise TableError("panel table of %s, %s: %s" % (kind, where, msg))


# ====================================================================== small helpers
def _num(v, d=None):
    return PM.num(v, d)


def _fin(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(float(v))


def q(v, dec=2):
    """A value made JSON-safe and quantised to dec decimals (CONTROLS 2.5): non-finite numbers become None (the panel
    shows a dash), containers are walked, anything else that is not JSON is None."""
    if v is None or isinstance(v, (bool, str)):
        return v[:240] if isinstance(v, str) else v
    if isinstance(v, int):
        return v if abs(v) < 2 ** 53 else None
    if isinstance(v, float):
        if not math.isfinite(v):
            return None
        r = PM.round_d(v, dec)
        return r if math.isfinite(r) else None
    if isinstance(v, (list, tuple)):
        return [q(x, dec) for x in v][:256]
    if isinstance(v, dict):
        return {str(k): q(x, dec) for k, x in list(v.items())[:128]}
    return None


def jsize(o):
    return len(json.dumps(o, separators=(",", ":")))


def verb_slot(v):
    """An act's place as the guard compares it (wave 0's devices.verb_slot): an int slot, or None - a device-level verb's
    own place, never slot 0's.  Junk is None."""
    if v is None or isinstance(v, bool):
        return None
    try:
        f = float(v)
        return int(f) if f == int(f) and abs(f) < 1e6 else None
    except (TypeError, ValueError, OverflowError):
        return None


def _dv():
    from . import devices
    return devices


_ECO = []


def _eco():
    """The economy module (WP-05) when it exists - every economy read and effect goes through its API (economy_minds.md
    2.9); without it the engine reads the records and applies only the device's own state."""
    if not _ECO:
        try:
            from . import economy
            _ECO.append(economy)
        except ImportError:
            _ECO.append(None)
    return _ECO[0]


# ====================================================================== declarations
def _marks(marks):
    out = []
    for m in marks or ():
        if isinstance(m, dict):
            out.append({"v": m.get("v"), "label": m.get("label", ""), "tone": m.get("tone", 0)})
        else:
            v, lab, tone = (tuple(m) + (0,))[:3] if len(m) < 3 else tuple(m)[:3]
            out.append({"v": v, "label": lab, "tone": tone})
    return out


def _bands(bands):
    out = []
    for b in bands or ():
        if isinstance(b, dict):
            out.append({"lo": b.get("lo"), "hi": b.get("hi"), "tone": b.get("tone", 0)})
        else:
            lo, hi, tone = tuple(b)[:3]
            out.append({"lo": lo, "hi": hi, "tone": tone})
    return out


def _w(w, ty, label, src=None, tip=None, scope=None, g=None, **f):
    d = {"w": w, "type": ty, "label": label}
    if tip is not None:
        d["tip"] = tip
    if g is not None:
        d["g"] = list(g)
    if scope is not None:
        d["scope"] = scope
    for k, v in f.items():
        if v is not None:
            d[k] = v
    if src is not None:
        d["_src"] = src
    return d


def _rows3(rows):
    """[(k, label, src)] -> static rows [{"k", "label"}] and {k: src}."""
    out, src = [], {}
    for r in rows or ():
        if isinstance(r, dict):
            k, lab, s = r.get("k"), r.get("label", ""), r.get("src")
        else:
            k, lab, s = (tuple(r) + (None,))[:3]
        out.append({"k": k, "label": lab})
        if s is not None:
            src[k] = s
    return out, src


class Wd:
    """Widget builders (CONTROLS 2.4): plain dicts; `src` is the value source (2.5), kept on the server.  A widget's
    scope (the device, or the focused place) follows its source unless given."""

    @staticmethod
    def gauge(w, label, src=None, lo=0.0, hi=1.0, unit="", dec=2, marks=(), bands=(), needles=1, words=None, tip=None,
              scope=None, g=None, proj=None):
        return _w(w, "gauge", label, src, tip, scope, g, lo=lo, hi=hi, unit=unit, dec=dec, marks=_marks(marks),
                  bands=_bands(bands), needles=needles, words=words, proj=proj)

    @staticmethod
    def meter(w, label, src=None, lo=0.0, hi=1.0, unit="", dec=2, marks=(), words=None, tip=None, scope=None, g=None):
        return _w(w, "meter", label, src, tip, scope, g, lo=lo, hi=hi, unit=unit, dec=dec, marks=_marks(marks),
                  words=words)

    @staticmethod
    def bars(w, label, items, lo=0.0, hi=1.0, dec=2, tip=None, scope=None, g=None):
        rows, src = _rows3(items)
        return _w(w, "bars", label, src or None, tip, scope, g, items=rows, lo=lo, hi=hi, dec=dec)

    @staticmethod
    def vitals(w="vit", label=None, rows=VIT_DEFAULT, tip=None):
        return _w(w, "vitals", label or T.LABELS["vit"], None, tip, "slot", None, rows=list(rows))

    @staticmethod
    def spark(w, label, src, n=60, lo=0.0, hi=1.0, dec=2, every=1.0, marks=(), tip=None, scope=None, g=None):
        return _w(w, "spark", label, src, tip, scope, g, n=n, lo=lo, hi=hi, dec=dec, every=every, marks=_marks(marks))

    @staticmethod
    def wave(w, label, src, shape="breath", lo=0.0, hi=1.0, tip=None, scope=None, g=None):
        return _w(w, "wave", label, src, tip, scope, g, shape=shape, lo=lo, hi=hi)

    @staticmethod
    def curve(w, label, src, xlo=0.0, xhi=1.0, ylo=0.0, yhi=1.0, xunit="", yunit="", marks=(), tip=None, scope=None,
              g=None):
        return _w(w, "curve", label, src, tip, scope, g, xlo=xlo, xhi=xhi, ylo=ylo, yhi=yhi, xunit=xunit, yunit=yunit,
                  marks=_marks(marks))

    @staticmethod
    def flow(w, label, nodes, edges, src=None, tip=None, scope=None, g=None):
        return _w(w, "flow", label, src, tip, scope, g, nodes=list(nodes), edges=list(edges))

    @staticmethod
    def map(w, label, decks, nodes, edges, src=None, tip=None, g=None):
        return _w(w, "map", label, src, tip, None, g, decks=list(decks), nodes=list(nodes), edges=list(edges))

    @staticmethod
    def log(w="log", label=None, max=LOG_MAX):
        return _w(w, "log", label or T.LABELS["log"], None, None, "device", None, max=max)

    @staticmethod
    def readout(w, label, rows, tip=None, scope=None, g=None):
        rws, src = _rows3(rows)
        return _w(w, "readout", label, src or None, tip, scope, g, rows=rws)

    @staticmethod
    def list(w, label, cols, src=None, max=LIST_MAX, tip=None, scope=None, g=None):
        cs = [{"k": c[0], "label": c[1]} if not isinstance(c, dict) else dict(c) for c in cols]
        return _w(w, "list", label, src, tip, scope, g, cols=cs, max=max)

    @staticmethod
    def lamp(w, label, states, src=None, tip=None, scope=None, g=None):
        st = {k: [v[0], v[1]] for k, v in dict(states).items()}
        return _w(w, "lamp", label, src, tip, scope, g, states=st)

    @staticmethod
    def slotmap(w="slots", label=None, layout="row6", fields=(), names=None):
        rows, src = [], {}
        for f in fields or ():
            k, lab, fmt, s = (tuple(f) + (None, None))[:4] if not isinstance(f, dict) else (
                f.get("k"), f.get("label", ""), f.get("fmt"), f.get("src"))
            rows.append({"k": k, "label": lab, "fmt": fmt or ""})
            if s is not None:
                src[k] = s
        return _w(w, "slotmap", label or T.LABELS["slots"], src or None, None, "device", None, layout=layout,
                  fields=rows, names=list(names) if names else None)

    @staticmethod
    def button(a, label=None, w=None, confirm=None, hold=None, arg=None, tip=None):
        return _w(w or "a." + a, "button", label, None, tip, None, None, a=a, confirm=confirm, hold=hold, arg=arg,
                  _ref=("verb", a))

    @staticmethod
    def toggle(a, label=None, w=None, on="On", off="Off", latch=True, src=None, tip=None):
        return _w(w or "a." + a, "toggle", label, src, tip, None, None, a=a, on=on, off=off, latch=latch,
                  _ref=("verb", a))

    @staticmethod
    def phrases(a, label=None, w=None, items=None, tip=None):
        its = None
        if items is not None:
            its = []
            for i in items:
                if isinstance(i, str):
                    its.append({"k": i, "label": T.PHRASES.get(i) or T.TAPS.get(i) or i})
                else:
                    its.append({"k": i[0], "label": i[1]})
        return _w(w or "a." + a, "phrases", label, None, tip, None, None, a=a, items=its, _ref=("verb", a))

    @staticmethod
    def tray(a, label=None, w=None, cols=None, src=None, tip=None):
        cs = [{"k": c[0], "label": c[1]} for c in (cols or (("label", "Item"), ("n", "Count")))]
        return _w(w or "tray." + a, "tray", label, src, tip, None, None, a=a, cols=cs, _ref=("verb", a))

    @staticmethod
    def face(w, label, regions=("brow", "eyes", "mouth"), src=None, tip=None, scope=None):
        return _w(w, "face", label, src, tip, scope, None, regions=list(regions))

    @staticmethod
    def bones(w, label, parts, src=None, tip=None, scope=None):
        return _w(w, "bones", label, src, tip, scope, None, parts=list(parts))

    @staticmethod
    def pins(w, label, rows, cols, labels=None, src=None, tip=None):
        return _w(w, "pins", label, src, tip, None, None, rows=rows, cols=cols, labels=list(labels) if labels else None)

    @staticmethod
    def strip(w, label, n, labels=None, src=None, tip=None, scope=None):
        return _w(w, "strip", label, src, tip, scope, None, n=n, labels=list(labels) if labels else None)

    @staticmethod
    def series(w, label, n, labels=None, src=None, tip=None, scope=None):
        return _w(w, "series", label, src, tip, scope, None, n=n, labels=list(labels) if labels else None)

    @staticmethod
    def ring(w, label, n, labels=None, src=None, tip=None, scope=None):
        return _w(w, "ring", label, src, tip, scope, None, n=n, labels=list(labels) if labels else None)

    @staticmethod
    def note(w, label, src=None, tip=None, scope=None):
        return _w(w, "note", label, src, tip, scope, None)

    @staticmethod
    def section(w, label, kids, icon=None, open=True):
        return _w(w, "section", label, None, None, None, None, icon=icon, open=open, kids=list(kids))

    # placeholders: place a declared dial, sequence, lock or the find box where the table wants it
    @staticmethod
    def dial(p):
        return {"w": "d." + p, "type": "dial", "_ref": ("dial", p)}

    @staticmethod
    def seq(s):
        return {"w": "seq." + s, "type": "seq", "_ref": ("seq", s)}

    @staticmethod
    def lock(lid):
        return {"w": "lk." + lid, "type": "lock", "_ref": ("lock", lid)}


class Dial:
    """A one-way dial (CONTROLS 3.2, 3.4): framework-applied care.  dir -1 turns only down (toward lim, its floor), +1
    only up (toward lim, its cap); the player can never turn it back (a Wright's retune can).  on "slot": one value a
    place.  apply "scale_session": the kind's scale_session hook rescales what is left of her session's yield, her end
    time unchanged."""

    def __init__(self, p, label, unit="", hive=1.0, lim=0.0, step=0.05, dir=-1, on="device", apply="plain", dec=None,
                 effect="", when=None, tip=None):
        self.p, self.label, self.unit, self.hive, self.lim, self.step = p, label, unit, hive, lim, step
        self.dir, self.on, self.apply, self.effect, self.when, self.tip = dir, on, apply, effect, when, tip
        self.dec = PM.cos_dec({"step": step}) if dec is None else dec


class ArgSpec:
    """What an act's argument may be (CONTROLS 3.2): none, num(lo, hi, step, dec), pick(fn: c -> the allowed values,
    computed live), glyphs(n, k), order(n), grid(r, c), align(n), pair(fa, fb)."""

    def __init__(self, kind, data=None):
        self.kind, self.data = kind, data

    @staticmethod
    def num(lo, hi, step=None, dec=2):
        return ArgSpec("num", (lo, hi, step, dec))

    @staticmethod
    def pick(fn):
        return ArgSpec("pick", fn)

    @staticmethod
    def glyphs(n=3, k=6):
        return ArgSpec("glyphs", (n, k))

    @staticmethod
    def order(n=3):
        return ArgSpec("order", n)

    @staticmethod
    def grid(r=3, c=6):
        return ArgSpec("grid", (r, c))

    @staticmethod
    def align(n=2):
        return ArgSpec("align", n)

    @staticmethod
    def pair(fa, fb):
        return ArgSpec("pair", (fa, fb))

    @staticmethod
    def keys(*keys):
        """A fixed set of keys (a phrase or a tap list: panel_text's own)."""
        return ArgSpec("keys", tuple(keys))


class Alarm:
    """A verb's alarm (CONTROLS 3.9): now = the level raised at once, found = the level raised when the hive finds the
    sabotage, why = the minds' word, noise = (kind, loudness) heard where the device stands."""

    def __init__(self, now=0.0, found=0.0, why="noise", noise=None):
        self.now, self.found, self.why, self.noise = now, found, why, noise


class Verb:
    """A player's verb (CONTROLS 3.2).  cls: its safety class; on: "device", "slot" (the focused place), "row" (a find
    row) or "pair"; when(c) -> None or the why it is not offered; do: a kind method's name ("do_<v>" by default) or a
    callable (H, hive, dev, slot, arg, by, conn) -> None/True/Done (done), False (nothing changed) or a why; fx: a
    framework effect (free, free_all, phrase, tap, none); effect: its lasting effect's key (integration 3.9, through
    the economy); gives: (item, n) a loot verb puts in the pack; draws: {res: n} it takes from the hive's care stocks as
    a non-care consumer; hold: real s held to confirm; cd: clock s before it is offered again on that place; cap_gh: at
    most this many a game hour; needs: an item or a state (NEEDS); trap: a stop of a carrier people stand on - offered
    only on an empty one (CONTROLS 3.5); noise: (kind, loudness) heard from a hold's start; opens: the lock it opens
    (a sigil's way past a lock)."""

    def __init__(self, v, cls, on="device", label=None, when=None, do=None, arg=None, hold=0.0, cd=0.0, needs=None,
                 alarm=None, gives=None, take=None, effect=None, fx=None, tab=None, confirm=None, noise=None,
                 draws=None, trap=False, cap_gh=None, tip=None, opens=None, world=False):
        self.v, self.cls, self.on, self.label, self.when, self.do, self.arg = v, cls, on, label, when, do, arg
        self.hold, self.cd, self.needs, self.alarm, self.gives, self.take = hold, cd, needs, alarm, gives, take
        self.effect, self.fx, self.tab, self.confirm, self.noise, self.draws = effect, fx, tab, confirm, noise, draws
        self.trap, self.cap_gh, self.tip, self.opens, self.world = trap, cap_gh, tip, opens, world


class Step:
    """A sequence step (CONTROLS 2.9): v the verb that works it (None for an automatic wait); done(v) / ready(v) /
    run(v) / prog(v) predicates over the place's values; why: the interlock's reason."""

    def __init__(self, v, done, ready=None, run=None, prog=None, why=None, auto=False, label=None):
        self.v, self.done, self.ready, self.run, self.prog, self.why = v, done, ready, run, prog, why
        self.auto = bool(auto) or v is None
        self.label = label
        self.id = v if v is not None else None


class Seq:
    def __init__(self, s, cls, on="slot", label=None, steps=(), tab=None):
        self.s, self.cls, self.on, self.label, self.steps, self.tab = s, cls, on, label, list(steps), tab


class Lock:
    """A glyph lock (CONTROLS 2.10): ltype match / order / timing / pins / align; verb: the verb whose argument is the
    answer (its effect runs when the answer is right; an align lock is no gate - its quality is the argument);
    pins(c) -> the original rows of a pins lock; found: the level raised when the hive finds it forced."""

    def __init__(self, l, ltype, on="device", label=None, n=None, k=None, verb=None, ok_text=None, bad_text=None,
                 tries=LOCK_TRIES, lock_s=LOCK_OUT_S, sigil=None, pins=None, rows=3, cols=6, found=0.03, tab=None):
        self.l, self.ltype, self.on, self.label, self.verb = l, ltype, on, label, verb
        self.n = n if n is not None else (2 if ltype == "align" else 3)
        self.k = k if k is not None else 6
        self.ok_text, self.bad_text, self.tries, self.lock_s, self.sigil = ok_text, bad_text, tries, lock_s, sigil
        self.pins, self.rows, self.cols, self.found, self.tab = pins, rows, cols, found, tab


class Cos:
    """A cosmetic field (CONTROLS 2.12): color, swatch, range, check, enum.  Read by the browser alone."""

    def __init__(self, k, ctype, label, default, lo=None, hi=None, step=None, choices=None, tip=None, unit=None):
        self.k, self.ctype, self.label, self.default = k, ctype, label, default
        self.lo, self.hi, self.step, self.choices, self.tip, self.unit = lo, hi, step, choices, tip, unit

    def field(self):
        """The field as the spec's `cos` and panel_math.clean_cos read it."""
        f = {"k": self.k, "type": self.ctype, "label": self.label, "def": self.default}
        for a, b in (("lo", self.lo), ("hi", self.hi), ("step", self.step), ("list", self.choices),
                     ("tip", self.tip), ("unit", self.unit)):
            if b is not None:
                f[a] = list(b) if a == "list" else b
        return f


class Done:
    """What a kind's do_<verb> may answer: done (code "ok", its own text if given), with items it hands over."""

    def __init__(self, text=None, code="ok", items=None, changed=True):
        self.text, self.code, self.items, self.changed = text, code, items, changed


class ArgOffer:
    """An offered verb's argument rule (CONTROLS 3.3): kind none / num / dials / set / glyphs / order / grid / align /
    pair, data, and the hold it needs (real s; 0: a tap)."""
    __slots__ = ("kind", "data", "hold")

    def __init__(self, kind="none", data=None, hold=0.0):
        self.kind, self.data, self.hold = kind, data, float(hold or 0.0)

    def __eq__(self, o):
        return isinstance(o, ArgOffer) and (self.kind, self.data, self.hold) == (o.kind, o.data, o.hold)

    def __hash__(self):
        return hash((self.kind, self.hold))

    def __repr__(self):
        return "ArgOffer(%r, %r, %r)" % (self.kind, self.data, self.hold)


class Offer:
    """What one browser may do now (CONTROLS 3.3): the reference cell, the spec's sig, the view (focus, tab), the
    entries {(verb, place): ArgOffer} and the last find page's rows.  Reads as wave 0's (anchor, frozenset((verb,
    place))) pair too, so devices.verb_refusal's first three steps judge it unchanged."""
    __slots__ = ("anchor", "sig", "focus", "tab", "entries", "rows")

    def __init__(self, anchor, sig, focus, tab, entries, rows=None):
        self.anchor, self.sig, self.focus, self.tab = tuple(anchor), sig, focus, tab
        self.entries, self.rows = dict(entries), rows

    def __getitem__(self, i):
        return (self.anchor, frozenset(self.entries))[i]

    def __len__(self):
        return 2

    def __iter__(self):
        return iter((self.anchor, frozenset(self.entries)))


class Controls:
    """One kind's controls (CONTROLS 3.2, 4.x).  head: the kind's header widgets (its header gauge first); tabs: {tab:
    [widgets]} (held, machine, hive, tamper, find); dials, verbs, seqs, locks; cos and presets ({name: cfg}); logs
    ({key: template}); exposure: the components its Kind.exposure names; procedure: the sources whose truth means its
    procedure acts on someone (st.<k>, pr.<k>, s.<k>, dev.<k>; a bare key is st.<k>); override: its label (a kind with
    a multi-step release); overload: the generic break; find: True or {"modes", "acts"}; hive_verbs: the hive's own
    levers (declared "hive", never offered); toll: {load input: source} for panel_math.load(kind, x) (dials, now,
    end_t, held_for and power are found by name); vit: the vitals rows; looks: defaults over LOOKS_COMMON's; state: the
    source of the h.state lamp's key; slotmap: {"layout", "fields": [(k, label, fmt, src)], "names"}; states: lamp
    words of the kind's own states."""

    def __init__(self, head=None, tabs=None, dials=(), verbs=(), seqs=(), locks=(), cos=(), presets=None, logs=None,
                 exposure=(), procedure=(), override=None, overload=False, find=None, variant=None, hive_verbs=(),
                 toll=None, vit=None, looks=None, state=None, slotmap=None, states=None):
        self.head = list(head) if isinstance(head, (list, tuple)) else ([head] if head else [])
        self.tabs = tabs or {}
        self.dials, self.verbs, self.seqs, self.locks = list(dials), list(verbs), list(seqs), list(locks)
        self.cos, self.presets, self.logs = list(cos), dict(presets or {}), dict(logs or {})
        self.exposure, self.procedure = tuple(exposure), tuple(procedure)
        self.override, self.overload, self.find, self.variant = override, bool(overload), find, variant
        self.hive_verbs = tuple(hive_verbs)
        self.toll, self.vit, self.looks, self.state = dict(toll or {}), vit, dict(looks or {}), state
        self.slotmap, self.states = slotmap, dict(states or {})


def _looks_common():
    out = []
    spec = (("lk_hue", "color", "#5dff8a", {}),
            ("lk_light", "range", 0.6, {"lo": 0.0, "hi": 1.0, "step": 0.05}),
            ("lk_pulse", "range", 0.5, {"lo": 0.0, "hi": PULSE_MAX, "step": 0.1, "unit": "Hz"}),
            ("lk_haze", "range", 0.5, {"lo": 0.0, "hi": 1.0, "step": 0.05}),
            ("lk_membrane", "range", 0.5, {"lo": 0.0, "hi": 1.0, "step": 0.05}),
            ("lk_vein", "color", "#c0303a", {}),
            ("lk_sparks", "range", 0.5, {"lo": 0.0, "hi": 1.0, "step": 0.05}),
            ("lk_hum", "range", 0.7, {"lo": 0.0, "hi": 1.0, "step": 0.05}),
            ("lk_hall", "range", 0.5, {"lo": 0.0, "hi": 1.0, "step": 0.05}))
    for k, ty, d, kw in spec:
        lab, tip = T.LOOKS[k]
        out.append(Cos(k, ty, lab, d, tip=tip, **kw))
    return tuple(out)


# The Looks every kind gets in its Looks tab (audit 2 #4, like the Display Stand's Field section): light hue and
# intensity, glow pulse rate (at most 2 Hz: the light rule), haze density, membrane translucency, vein colour, spark
# density, the machine's sound "(what you hear)" and the hall's lighting from its console - all cosmetic (dev["cfg"]),
# read by the browser alone, never by a body, a mind or perception (I-QUIET); no Motion or Restraint analogue.  A kind
# sets its own defaults with Controls(looks={...}) and adds its own fields in cos.
LOOKS_COMMON = _looks_common()
LOOKS_KEYS = tuple(c.k for c in LOOKS_COMMON)


# ====================================================================== value sources (CONTROLS 2.5, integration 3.4)
def _walk(obj, keys):
    for k in keys:
        if isinstance(obj, dict):
            obj = obj.get(k)
        elif isinstance(obj, (list, tuple)):
            try:
                i = int(k)
            except ValueError:
                return None
            obj = obj[i] if 0 <= i < len(obj) else None
        else:
            return None
        if obj is None:
            return None
    return obj


def _place(dev, slot):
    """The place's own process state: dev["proc"]["s"][slot] (a list a place, or a dict keyed by the slot)."""
    s = (dev.get("proc") or {}).get("s")
    if slot is None or s is None:
        return {}
    if isinstance(s, list):
        r = s[slot] if 0 <= slot < len(s) else None
    elif isinstance(s, dict):
        r = s.get(str(slot), s.get(slot))
    else:
        r = None
    return r if isinstance(r, dict) else {}


def _med_default(k):
    try:
        from . import kindspec
        return kindspec.MED_DEFAULTS.get(k)
    except Exception:
        return None


VITAL_KEYS = PM.VITALS


def _vital(c, k):
    """A live body or mind value of the focused woman (None out of the world)."""
    n = c.n
    if n is None:
        return None
    try:
        b = n.body
        if k == "hr":
            return float(b.hr)
        if k == "bp":
            s = float(b.sys_bp)
            return [s, PM.dia_of(s)]
        if k == "spo2":
            return float(b.spo2)
        if k == "temp":
            return float(b.temp)
        if k == "pain":
            return float(b.pain)
        if k == "con":
            return float(b.consciousness)
        if k == "energy":
            return float(b.energy)
        if k == "thirst":
            return float(b.thirst)
        if k == "hunger":
            return float(b.hunger)
        if k == "blood":
            return float(b.blood) / max(1.0, float(b.blood_max))
        if k == "fear":
            em = getattr(n.mind, "emotions", None)
            return float(em.get("fear", 0.0)) if isinstance(em, dict) else None
        if k == "stress":
            return float(getattr(n.mind, "stress", 0.0))
    except Exception:
        return None
    return None


def _deck(dev):
    try:
        from . import kindspec
        return kindspec.deck_index(dev)
    except Exception:
        return 0


def power_at(hive, dev):
    """The device's deck bank (0..1): the economy's, else the hive's v1 power."""
    eco = _eco()
    if eco is not None and hasattr(eco, "power_at") and isinstance(hive.get("eco"), dict):
        try:
            return float(eco.power_at(hive, dev))
        except Exception:
            errors.note(("panel-eco", "power_at"), "[hollow] panel: economy.power_at failed; reading the hive's power")
    bank = _walk(hive.get("eco"), ("power", "bank"))
    if isinstance(bank, list) and bank:
        d = _deck(dev)
        v = bank[d] if 0 <= d < len(bank) else None
        if _fin(v):
            return float(v)
    v = hive.get("power", 1.0)
    return float(v) if _fin(v) else 1.0


def band_at(hive, dev):
    """The deck's power band (ECONOMY 2.5): the economy's, else from the bank (full >= 0.6, dim >= 0.3, shed >= 0.15,
    release >= 0.05, failed below)."""
    eco = _eco()
    if eco is not None and hasattr(eco, "band") and isinstance(hive.get("eco"), dict):
        try:
            b = eco.band(hive, dev)
            if b in T.POWER:
                return b
        except Exception:
            errors.note(("panel-eco", "band"), "[hollow] panel: economy.band failed; reading the bank")
    p = power_at(hive, dev)
    return "full" if p >= 0.6 else "dim" if p >= 0.3 else "shed" if p >= 0.15 else "release" if p >= 0.05 else "failed"


def _line(c, key, at):
    eco = _eco()
    if eco is not None and hasattr(eco, "level") and isinstance(c.hive.get("eco"), dict):
        try:
            return eco.level(c.hive, key, c.dev if at else None)
        except Exception:
            errors.note(("panel-eco", "level"), "[hollow] panel: economy.level failed; reading the record")
    v = _walk(c.hive.get("eco"), ("line", key))
    if isinstance(v, list):
        d = _deck(c.dev)
        v = v[d] if 0 <= d < len(v) else None
    return v


def _stock(hive, key):
    if key == "lumen":
        v = hive.get("lumen")
        f = _walk(hive.get("eco"), ("power", "lumen_f"))
        return (float(v) + (float(f) if _fin(f) else 0.0)) if _fin(v) else None
    return _walk(hive.get("eco"), ("stock", key))


def _census_n(hive):
    cz = hive.get("census")
    return len(cz) if isinstance(cz, dict) else 0


_PM_CALL = re.compile(r"^([a-z_][a-z0-9_]*)\((.*)\)(?:\.([a-z_][a-z0-9_]*))?$")


def _split_args(s):
    out, depth, cur = [], 0, []
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            out.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    last = "".join(cur).strip()
    if last or out:
        out.append(last)
    return out


def _call_pm(fn, args, key):
    try:
        r = fn(*args)
    except Exception:
        return None
    if key is not None:
        return r.get(key) if isinstance(r, dict) else None
    return r


def compile_src(s, C=None, kind="?", where="?"):
    """A value source (a string of CONTROLS 2.5 / integration 3.4, a number, or a callable c -> value) compiled to a
    function of the value context; a source it cannot read is a TableError naming the kind and the widget."""
    if s is None:
        return None
    if callable(s):
        f = s
        return lambda c: f(c)
    if isinstance(s, bool) or _fin(s):
        k0 = s
        return lambda c: k0
    if not isinstance(s, str) or not s.strip():
        _fail(kind, where, "a value source is a string, a number or a function, not %r" % (s,))
    s = s.strip()
    if s == "now":
        return lambda c: c.now
    if s == "rt":
        return lambda c: c.rt
    if s == "x":
        return lambda c: c.tollx()
    if s == "census":
        return lambda c: _census_n(c.hive)
    if len(s) >= 2 and s[0] == s[-1] == "'":
        lit = s[1:-1]
        return lambda c: lit
    try:
        f = float(s)
        if math.isfinite(f):
            return lambda c: f
    except ValueError:
        pass
    if s.startswith("fn:"):
        name = s[3:]
        if not _NAME.match(name):
            _fail(kind, where, "fn:%s is not a name" % name)
        return lambda c: c.fnv().get(name)
    if s.startswith("pm:"):
        m = _PM_CALL.match(s[3:].strip())
        if not m or m.group(1) not in PM.FUNCS:
            _fail(kind, where, "%s names no panel_math function call" % s)
        fn = PM.FUNCS[m.group(1)]
        args = [compile_src(a, C, kind, where) for a in _split_args(m.group(2))]
        key = m.group(3)
        return lambda c: _call_pm(fn, [a(c) for a in args], key)
    head, dot, rest = s.partition(".")
    if not dot or not rest or not all(_NAME.match(p) or p.isdigit() for p in rest.split(".")):
        _fail(kind, where, "unknown value source %r" % s)
    keys = tuple(rest.split("."))
    k0 = keys[0]
    if head == "st":
        return lambda c: _walk(c.dev.get("st"), keys)
    if head == "pr":
        return lambda c: _walk(c.dev.get("proc"), keys)
    if head == "s":
        return lambda c: _walk(_place(c.dev, c.slot), keys)
    if head == "tray":
        return lambda c: _walk(c.dev.get("tray"), keys)
    if head == "ah":
        return lambda c: _walk(c.ah, keys) if c.nid else None
    if head == "med":
        d0 = _med_default(k0)

        def med(c):
            if not c.nid:
                return None
            v = _walk(c.med, keys)
            return d0 if v is None and len(keys) == 1 else v
        return med
    if head == "vit":
        if k0 not in VITAL_KEYS or len(keys) != 1:
            _fail(kind, where, "vit.%s is no vital (%s)" % (rest, ", ".join(VITAL_KEYS)))
        return lambda c: _vital(c, k0)
    if head == "p":
        d = (C.dials.get(k0) if C is not None else None)
        if d is None:
            _fail(kind, where, "p.%s names no declared dial" % k0)
        return lambda c: dial_value(c.dev, d, c.slot)
    if head == "line":
        line, _, at = rest.partition("@")
        if at not in ("", "deck"):
            _fail(kind, where, "line.%s: only @deck may follow a line" % rest)
        return lambda c: _line(c, line, bool(at))
    if head == "stock":
        return lambda c: _stock(c.hive, k0)
    if head == "study":
        return lambda c: _walk(_walk(c.hive.get("eco"), ("study",)), keys)
    if head == "ledger":
        return lambda c: _walk((c.hive.get("ledger") or {}).get(c.nid), keys) if c.nid else None
    if head == "hive":
        if k0 == "alarm":
            return lambda c: c.hive.get("alarm", 0.0)
        if k0 == "power":
            return lambda c: power_at(c.hive, c.dev)
        if k0 == "band":
            return lambda c: band_at(c.hive, c.dev)
        if k0 == "shift":
            return lambda c: _walk(c.hive.get("eco"), ("shift",))
        _fail(kind, where, "hive.%s: only alarm, power, band, shift" % k0)
    if head == "dev":
        if k0 == "held":
            return lambda c: sum(1 for o in (c.dev.get("occ") or ()) if o)
        if k0 == "empty":
            return lambda c: not any(c.dev.get("occ") or ())
        if k0 == "occ":
            return lambda c: c.nid
        return lambda c: _walk(c.dev, keys)
    _fail(kind, where, "unknown value source %r" % s)


# ====================================================================== the value context
class Ctx:
    """What one pass of values (or one act) reads: the device, the focused place and the woman in it (in the world: her
    NPC; out of it: the index mirror), her hold record and med, the clocks; fnv() the kind's own values (Kind.vals),
    tollx() its load inputs, v the predicates' view."""

    def __init__(self, H, hive, dev, k, C, slot, D=None, by=None, conn=None):
        self.H, self.hive, self.dev, self.k, self.C, self.D = H, hive, dev, k, C, D
        self.slot = slot
        occ = dev.get("occ") or []
        self.nid = occ[slot] if isinstance(slot, int) and 0 <= slot < len(occ) and occ[slot] else None
        npcs = H.s.npcs
        self.n = npcs.active.get(self.nid) if self.nid else None
        self.sm = (npcs.index.get(self.nid) or {}) if self.nid else {}
        if self.n is not None:
            self.ah = self.n.d.get("ahold") or {}
            self.med = self.n.d.get("med") or {}
        else:
            self.ah = self.sm.get("taken") or {}
            self.med = self.sm.get("med") or {}
        try:
            self.now = float(H.now())
        except Exception:
            self.now = 0.0
        self.rt = _real(D, H)
        self._fn = None
        self._x = None
        self.v = VView(self)
        self.arg = None
        self.row = None
        self.by = by
        self.conn = conn
        self.player = getattr(H.s, "player", None)

    @property
    def empty(self):
        return not any(self.dev.get("occ") or ())

    def fnv(self):
        if self._fn is None:
            self._fn = {}
            f = getattr(self.k, "vals", None)
            if callable(f):
                try:
                    r = f(self.H, self.hive, self.dev, self.slot, self.n, self.sm)
                    if isinstance(r, dict):
                        self._fn = r
                except Exception:
                    errors.report("a Hollow device: the panel's values", who=self.dev.get("id"))
        return self._fn

    def tollx(self):
        if self._x is None:
            self._x = {}
            if self.C is not None:
                for name, fn in self.C.toll_src.items():
                    try:
                        self._x[name] = fn(self)
                    except Exception:
                        self._x[name] = None
        return self._x

    def at(self, slot):
        """The same context for another place."""
        return Ctx(self.H, self.hive, self.dev, self.k, self.C, slot, self.D, self.by, self.conn)


class VView:
    """The values a predicate reads (CONTROLS 2.9: the same the panel shows): v["bowl_ml"] looks in the kind's own
    values, the place's state, the device's process, its tile state, its dials and the record, in that order; a key
    with a dot or a colon is a value source; occ, empty, nid are the place's.  A missing value is None."""

    def __init__(self, c):
        self.c = c
        self._memo = {}

    def __getitem__(self, key):
        if key in self._memo:
            return self._memo[key]
        v = self._get(key)
        self._memo[key] = v
        return v

    def get(self, key, d=None):
        v = self[key]
        return d if v is None else v

    def __contains__(self, key):
        return self[key] is not None

    def _get(self, key):
        c = self.c
        if not isinstance(key, str):
            return None
        if "." in key or ":" in key:
            try:
                fn = _SRC_MEMO.get((key, id(c.C)))
                if fn is None:
                    fn = compile_src(key, c.C, getattr(c.k, "kind", "?"), "a predicate")
                    _SRC_MEMO[(key, id(c.C))] = fn
                return fn(c)
            except Exception:
                return None
        if key == "occ":
            return c.nid
        if key == "empty":
            return c.empty
        if key == "nid":
            return c.nid
        if key == "now":
            return c.now
        f = c.fnv()
        if key in f:
            return f[key]
        ps = _place(c.dev, c.slot)
        if key in ps:
            return ps[key]
        pr = c.dev.get("proc") or {}
        if key in pr:
            return pr[key]
        st = c.dev.get("st") or {}
        if key in st:
            return st[key]
        if c.C is not None and key in c.C.dials:
            return dial_value(c.dev, c.C.dials[key], c.slot)
        return c.dev.get(key)


_SRC_MEMO = {}


def _real(D, H):
    """Real seconds (the server's tick time: what the player's hands feel)."""
    try:
        if D is not None and hasattr(D, "_tt"):
            return float(D._tt())
        return float(H.s.tick_n) * 0.05
    except Exception:
        return 0.0


# ====================================================================== dials
def dial_value(dev, d, slot=None):
    """A dial's current setting (dev["p"]; one value a place for an on-slot dial), else the hive's setting."""
    v = (dev.get("p") or {}).get(d.p)
    if d.on == "slot":
        v = v[slot] if isinstance(v, list) and isinstance(slot, int) and 0 <= slot < len(v) else None
    f = PM.num(v)
    return float(d.hive) if f is None else f


def _dial_set(dev, d, slot, value):
    pd = dev.get("p")
    if not isinstance(pd, dict):
        pd = dev["p"] = {}
    if d.on == "slot":
        n = max(int(dev.get("slots", 1) or 1), (slot or 0) + 1)
        lst = pd.get(d.p)
        if not isinstance(lst, list) or len(lst) < n:
            lst = (list(lst) if isinstance(lst, list) else []) + [d.hive] * n
            lst = lst[:n]
        lst[slot] = value
        pd[d.p] = lst
    else:
        pd[d.p] = value


def dial(dev, p, slot=None, kind=None):
    """What a kind's procedure reads for its dial p (integration 1.5): the setting the player left, else the hive's."""
    C = compiled(kind or dev.get("kind"))
    d = C.dials.get(p) if C is not None else None
    if d is None:
        v = (dev.get("p") or {}).get(p)
        if isinstance(v, list):
            v = v[slot] if isinstance(slot, int) and 0 <= slot < len(v) else None
        return PM.num(v)
    return dial_value(dev, d, slot)


def _p_low(dev, C):
    low = False
    for d in C.dials.values():
        v = (dev.get("p") or {}).get(d.p)
        vals = v if isinstance(v, list) else [v]
        for x in vals:
            f = PM.num(x)
            if f is not None and abs(f - float(d.hive)) > 1e-9:
                low = True
    dev["p_low"] = low
    return low


def retune(H, hive, dev, by):
    """The hive's service puts every dial back to the hive's setting (a Wright; never the player).  True if any
    moved."""
    try:
        if not _dv().hive_hand(H, hive, by):
            return False
    except Exception:
        return False
    C = compiled(dev.get("kind"))
    if C is None or not isinstance(dev.get("p"), dict) or not dev["p"]:
        return False
    moved = bool(dev["p"])
    dev["p"] = {}
    dev["p_low"] = False
    return moved


# ====================================================================== compiling a table (CONTROLS 3.2, 3.11 I-DECL)
class Compiled:
    """A kind's table, checked and indexed: its verbs (the framework's among them), their classes and effects, dials,
    sequences, locks, cosmetic fields, presets, the toll's inputs; structs caches the structure per (places, variant)."""

    def __init__(self, kind, cls, table, legacy=False):
        self.kind, self.cls, self.table, self.legacy = kind, cls, table, legacy
        self.holds = bool(getattr(cls, "holds", True)) and int(getattr(cls, "slots", 1) or 0) > 0
        self.verbs, self.classes, self.effects = {}, {}, {}
        self.dials, self.seqs, self.locks, self.lock_by_verb = {}, {}, {}, {}
        self.step_verbs = set()
        self.cos, self.cos_fields, self.cos_keys = [], [], ()
        self.presets, self.logs = {}, {}
        self.exposure, self.procedure = (), []
        self.override, self.overload, self.find = None, False, None
        self.toll_kind, self.toll_src = None, {}
        self.vit, self.state_src, self.states = VIT_DEFAULT, None, {}
        self.slotmap = None
        self.structs = {}
        self.legacy_acts = {}


def _str(kind, where, v, mx=LABEL_MAX, empty=False):
    if not isinstance(v, str) or (not v.strip() and not empty) or len(v) > mx or "\n" in v:
        _fail(kind, where, "a plain line of 1-%d characters, not %r" % (mx, v))
    return v


def _n(kind, where, v, lo=None, hi=None):
    if not _fin(v):
        _fail(kind, where, "a finite number, not %r" % (v,))
    f = float(v)
    if (lo is not None and f < lo) or (hi is not None and f > hi):
        _fail(kind, where, "%r outside %s..%s" % (v, lo, hi))
    return f


def _check_alarm(kind, where, a):
    if a is None:
        return
    if not isinstance(a, Alarm):
        _fail(kind, where, "an Alarm")
    _n(kind, where + ".now", a.now, 0.0, 1.0)
    _n(kind, where + ".found", a.found, 0.0, 1.0)
    _str(kind, where + ".why", a.why)
    if a.noise is not None and AL._noise(a.noise) is None:
        _fail(kind, where + ".noise", "(kind, loudness 0..1), not %r" % (a.noise,))


def _framework_verb(v, label=None, on="device", **kw):
    return Verb(v, FRAMEWORK.get(v, "release"), on=on, label=label, **kw)


def compile_controls(cls, write_spec=True):
    """Check a kind's `controls` table and derive what the framework reads (CONTROLS 3.2): cls.verbs (wave 0's class
    map: every declared verb, "dial" with dials, "override" and the overload's two when opted in, the hive's own as
    "hive"), cls.effects (verb -> integration 3.9's key), cls.procedure, and the compiled table (cls._pv2) with its
    structure built once for the kind's places.  The KindSpec row's verbs and effects are written from it (one truth),
    unless write_spec is False.  A bad table raises TableError (a ValueError) naming the kind and the field."""
    t = getattr(cls, "controls", None)
    if t is None:
        return None
    kind = getattr(cls, "kind", None)
    if not isinstance(kind, str) or not _NAME.match(kind):
        raise TableError("panel table: a kind needs a key, not %r" % (kind,))
    if not isinstance(t, Controls):
        _fail(kind, "controls", "a panel.Controls table")
    holds = bool(getattr(cls, "holds", True)) and int(getattr(cls, "slots", 1) or 0) > 0
    C = _compile(cls, t, kind, holds)
    cls._pv2 = C
    cls.verbs = dict(C.classes)
    cls.effects = dict(C.effects)
    cls.procedure = tuple(s for s, _, _ in C.procedure)
    if write_spec:
        try:
            from . import kindspec
            row = kindspec.SPECS.get(kind)
            if row is not None:
                row["verbs"] = dict(C.classes)
                row["effects"] = dict(C.effects)
        except Exception:
            errors.report("the panel: writing a kind's verbs into its KindSpec row")
    return C


def _compile(cls, t, kind, holds, legacy=False):
    C = Compiled(kind, cls, t, legacy=legacy)
    C.holds = holds
    slots = int(getattr(cls, "slots", 1) or 0)
    # --- the hive's own levers
    hive_verbs = set()
    for v in t.hive_verbs:
        if not isinstance(v, str) or not _NAME.match(v):
            _fail(kind, "hive_verbs", "%r is not a verb name" % (v,))
        hive_verbs.add(v)
    # --- verbs
    for vb in t.verbs:
        if not isinstance(vb, Verb):
            _fail(kind, "verbs", "a panel.Verb, not %r" % (vb,))
        where = "verb %s" % vb.v
        if not isinstance(vb.v, str) or not _NAME.match(vb.v) or len(vb.v) > ID_MAX:
            _fail(kind, where, "a verb name ([a-z][a-z0-9_]*, at most %d)" % ID_MAX)
        if vb.v in C.verbs or vb.v in hive_verbs:
            _fail(kind, where, "declared twice")
        if vb.v in FRAMEWORK:
            _fail(kind, where, "the framework's own verb: declare dials, override=, overload= instead")
        if vb.cls not in VERB_CLASSES:
            _fail(kind, where, "class %r is none of %s" % (vb.cls, ", ".join(VERB_CLASSES)))
        if vb.cls in ("info", "cosmetic"):
            _fail(kind, where, "info and cosmetics are values, not verbs (CONTROLS 0): no %s verb" % vb.cls)
        if vb.cls == "care":
            try:
                if _dv().harm_word(vb.v):
                    _fail(kind, where, "a care verb named for harm (devices.HARM_WORDS)")
            except TableError:
                raise
            except Exception:
                pass
        if vb.on not in ("device", "slot", "row", "pair"):
            _fail(kind, where, "on must be device, slot, row or pair")
        if vb.on in ("slot", "pair") and not holds:
            _fail(kind, where, "a per-place verb on a kind that holds nobody")
        if vb.on == "row" and not t.find:
            _fail(kind, where, "a row verb needs the table's find")
        vb.label = _str(kind, where + ".label", vb.label if vb.label is not None else vb.v.replace("_", " ").capitalize())
        if vb.tip is not None:
            _str(kind, where + ".tip", vb.tip, TIP_MAX)
        h = _n(kind, where + ".hold", vb.hold or 0.0, 0.0, HOLD_MAX)
        if 0.0 < h < HOLD_MIN:
            _fail(kind, where + ".hold", "a hold lasts %s-%s real s" % (HOLD_MIN, HOLD_MAX))
        vb.hold = h
        vb.cd = _n(kind, where + ".cd", vb.cd or 0.0, 0.0, 1e6)
        if vb.cap_gh is not None and (not isinstance(vb.cap_gh, int) or isinstance(vb.cap_gh, bool) or vb.cap_gh < 1):
            _fail(kind, where + ".cap_gh", "a whole number of uses a game hour")
        if vb.needs is not None and vb.needs not in NEEDS:
            _fail(kind, where + ".needs", "one of %s" % ", ".join(NEEDS))
        _check_alarm(kind, where + ".alarm", vb.alarm)
        if vb.noise is not None and AL._noise(vb.noise) is None:
            _fail(kind, where + ".noise", "(kind, loudness 0..1)")
        if vb.confirm is not None and vb.confirm not in CONFIRMS:
            _fail(kind, where + ".confirm", "one of %s" % ", ".join(CONFIRMS))
        if vb.fx is not None and vb.fx not in FX:
            _fail(kind, where + ".fx", "one of %s" % ", ".join(FX))
        if vb.fx in ("phrase", "tap"):
            if vb.cls != "care" or vb.on != "slot":
                _fail(kind, where, "a phrase or a tap is care on her place")
            keys = T.PHRASES if vb.fx == "phrase" else T.TAPS
            if not isinstance(vb.arg, ArgSpec) or vb.arg.kind != "keys" or not vb.arg.data \
                    or not set(vb.arg.data) <= set(keys):
                _fail(kind, where + ".arg", "ArgSpec.keys of panel_text's %s" % ("PHRASES" if vb.fx == "phrase" else "TAPS"))
            vb.world = True
        if vb.gives is not None:
            if vb.cls != "loot":
                _fail(kind, where + ".gives", "only a loot verb gives an item")
            if not (isinstance(vb.gives, (tuple, list)) and len(vb.gives) == 2 and isinstance(vb.gives[0], str)
                    and _NAME.match(vb.gives[0]) and isinstance(vb.gives[1], int) and not isinstance(vb.gives[1], bool)
                    and vb.gives[1] >= 1):
                _fail(kind, where + ".gives", "(item key, a whole number >= 1)")
            vb.gives = (vb.gives[0], vb.gives[1])
            if vb.effect is None:
                vb.effect = "take:%s:%d" % vb.gives
        if vb.effect is not None:
            try:
                from . import kindspec
                kindspec.check_effect("%s.%s" % (kind, vb.v), vb.effect)
            except ValueError as e:
                _fail(kind, where + ".effect", str(e))
        if vb.draws is not None:
            if not isinstance(vb.draws, dict) or not vb.draws or any(
                    r not in CARE_RESERVE or not _fin(n) or n <= 0 for r, n in vb.draws.items()):
                _fail(kind, where + ".draws", "{one of %s: an amount > 0}" % ", ".join(CARE_RESERVE))
        if vb.arg is not None and not isinstance(vb.arg, ArgSpec):
            _fail(kind, where + ".arg", "a panel.ArgSpec")
        if vb.arg is not None and vb.arg.kind not in ("num", "pick", "keys", "glyphs", "order", "grid", "align", "pair"):
            _fail(kind, where + ".arg", "unknown argument kind %r" % (vb.arg.kind,))
        if vb.needs == "food" and vb.arg is not None:
            _fail(kind, where + ".arg", "a food verb's argument is the food carried (the framework offers it)")
        if vb.when is not None and not callable(vb.when):
            _fail(kind, where + ".when", "a function c -> None or the why")
        if vb.v == "free" and vb.fx is None and vb.do is None:
            vb.fx = "free"
        do = vb.do
        if isinstance(do, str):
            if not callable(getattr(cls, do, None)):
                _fail(kind, where + ".do", "the kind has no method %r" % do)
        elif do is not None and not callable(do):
            _fail(kind, where + ".do", "a method name or a function")
        elif do is None and callable(getattr(cls, "do_" + vb.v, None)):
            vb.do = "do_" + vb.v
        if vb.do is None and vb.fx is None and vb.effect is None and vb.gives is None and vb.opens is None:
            _fail(kind, where, "no effect: give it do (or a do_%s method), fx, effect or gives" % vb.v)
        if vb.tab is not None and vb.tab not in T.TABS:
            _fail(kind, where + ".tab", "one of %s" % ", ".join(T.TAB_ORDER))
        if vb.confirm is None:
            vb.confirm = "hold" if vb.hold > 0 else ("arm" if vb.cls == "release" else "none")
        if vb.confirm == "hold" and vb.hold <= 0:
            _fail(kind, where + ".confirm", "a hold needs hold= seconds")
        C.verbs[vb.v] = vb
        C.classes[vb.v] = vb.cls
        if vb.effect is not None:
            C.effects[vb.v] = vb.effect
    # free: every holding kind lets her out (I-OUT); declared by the table, or the framework's own
    if holds:
        fr = C.verbs.get("free")
        if fr is None:
            fr = Verb("free", "release", on="slot", label=getattr(cls, "free_label", None) or T.FREE, fx="free",
                      confirm="arm")
            C.verbs["free"] = fr
            C.classes["free"] = "release"
        elif fr.cls != "release" or fr.on != "slot":
            _fail(kind, "verb free", "free is release on her place")
    # --- dials
    for d in t.dials:
        if not isinstance(d, Dial):
            _fail(kind, "dials", "a panel.Dial")
        where = "dial %s" % d.p
        if not isinstance(d.p, str) or not _NAME.match(d.p) or len(d.p) > ID_MAX - 2 or d.p in C.dials:
            _fail(kind, where, "a unique dial name")
        _str(kind, where + ".label", d.label)
        if d.dir not in (-1, 1):
            _fail(kind, where + ".dir", "-1 (down only) or +1 (up only)")
        hv = _n(kind, where + ".hive", d.hive)
        lim = _n(kind, where + ".lim", d.lim)
        if (d.dir < 0 and lim > hv) or (d.dir > 0 and lim < hv):
            _fail(kind, where + ".lim", "the limit lies on the safe side of the hive's setting (%s %s %s)"
                  % (lim, "<=" if d.dir < 0 else ">=", hv))
        _n(kind, where + ".step", d.step, 1e-9)
        if d.on not in ("device", "slot") or (d.on == "slot" and not holds):
            _fail(kind, where + ".on", "device, or slot on a kind that holds")
        if d.apply not in ("plain", "scale_session"):
            _fail(kind, where + ".apply", "plain or scale_session")
        if d.apply == "scale_session" and not callable(getattr(cls, "scale_session", None)):
            _fail(kind, where + ".apply", "scale_session needs the kind's scale_session(H, hive, dev, slot, p, old, new)")
        if d.when is not None and not callable(d.when):
            _fail(kind, where + ".when", "a function")
        if d.tip is not None:
            _str(kind, where + ".tip", d.tip, TIP_MAX)
        if isinstance(d.unit, str) and d.unit.strip().lower() == "hz" and d.dir > 0 and lim > PULSE_MAX:
            _fail(kind, where, "no rate over %s Hz (the light rule)" % PULSE_MAX)
        C.dials[d.p] = d
    if C.dials:
        C.verbs["dial"] = _framework_verb("dial", T.DIAL, on="device")
        C.classes["dial"] = "care"
    # --- override and overload (framework verbs)
    if t.override is not None:
        if not holds:
            _fail(kind, "override", "only a kind that holds someone has an override")
        _str(kind, "override", t.override)
        C.override = t.override
        C.verbs["override"] = _framework_verb("override", t.override, on="slot", hold=OVERRIDE_HOLD, confirm="hold",
                                              noise=("clatter", 0.6))
        C.classes["override"] = "release"
        C.effects["override"] = FRAMEWORK_EFFECTS["override"]
    if t.overload:
        if kind in NO_OVERLOAD:
            _fail(kind, "overload", "a care kind, the vine, the palate, the cocoon, the heart and the dais are never "
                  "overloaded (CONTROLS 3.6)")
        C.overload = True
        C.verbs["ov_open"] = _framework_verb("ov_open", T.OVERLOAD["ov_open"], hold=OV_OPEN_HOLD, confirm="hold",
                                             needs="empty")
        C.verbs["ov_push"] = _framework_verb("ov_push", T.OVERLOAD["ov_push"], hold=OV_PUSH_HOLD, confirm="hold",
                                             needs="empty", noise=("whine", 0.5))
        C.classes.update(ov_open="sabotage", ov_push="sabotage")
        C.effects["ov_open"] = FRAMEWORK_EFFECTS["ov_open"]
        C.effects["ov_push"] = FRAMEWORK_EFFECTS["ov_push"]
    # --- sequences
    for sq in t.seqs:
        if not isinstance(sq, Seq):
            _fail(kind, "seqs", "a panel.Seq")
        where = "seq %s" % sq.s
        if not isinstance(sq.s, str) or not _NAME.match(sq.s) or sq.s in C.seqs or sq.s == "overload":
            _fail(kind, where, "a unique sequence name (overload is the framework's)")
        if sq.cls not in ("care", "sabotage", "release", "loot"):
            _fail(kind, where + ".cls", "care, sabotage, release or loot")
        if sq.on not in ("device", "slot") or (sq.on == "slot" and not holds):
            _fail(kind, where + ".on", "device, or slot on a kind that holds")
        sq.label = _str(kind, where + ".label", sq.label if sq.label is not None else sq.s.capitalize())
        if not sq.steps:
            _fail(kind, where, "a sequence has steps")
        ids = set()
        for i, st in enumerate(sq.steps):
            w2 = "%s step %d" % (where, i + 1)
            if not isinstance(st, Step):
                _fail(kind, w2, "a panel.Step")
            if not callable(st.done):
                _fail(kind, w2 + ".done", "a predicate v -> bool")
            for nm in ("ready", "run", "prog"):
                f = getattr(st, nm)
                if f is not None and not callable(f):
                    _fail(kind, w2 + "." + nm, "a predicate")
            if st.why is not None:
                _str(kind, w2 + ".why", st.why, TIP_MAX)
            if st.auto:
                st.id = st.id or "wait%d" % (i + 1)
                st.label = _str(kind, w2 + ".label", st.label if st.label is not None else T.WHY["not_yet"])
            else:
                vb = C.verbs.get(st.v)
                if vb is None:
                    _fail(kind, w2, "the step's verb %r is not declared (I-DECL)" % (st.v,))
                if vb.on in ("row", "pair"):
                    _fail(kind, w2, "a step's verb acts on the device or her place")
                if vb.on == "slot" and sq.on != "slot":
                    _fail(kind, w2, "a per-place step in a device sequence")
                st.label = _str(kind, w2 + ".label", st.label if st.label is not None else vb.label)
                C.step_verbs.add(st.v)
            if st.id in ids:
                _fail(kind, w2, "two steps named %r" % st.id)
            ids.add(st.id)
        sq.tab = sq.tab if sq.tab is not None else None
        if sq.tab is not None and sq.tab not in T.TABS:
            _fail(kind, where + ".tab", "a tab id")
        C.seqs[sq.s] = sq
    if C.overload:
        C.seqs["overload"] = Seq("overload", "sabotage", on="device", label=T.OVERLOAD["seq"], tab="tamper", steps=[
            Step("ov_open", done=lambda v: bool((v["ov"] or {}).get("open")) or bool(v["broken"]),
                 label=T.OVERLOAD["ov_open"]),
            Step("ov_push", done=lambda v: bool((v["ov"] or {}).get("fuse")) or bool(v["broken"]),
                 label=T.OVERLOAD["ov_push"]),
            Step(None, done=lambda v: bool(v["broken"]), run=lambda v: bool((v["ov"] or {}).get("fuse")),
                 prog=lambda v: _fuse_prog(v), label=T.OVERLOAD["fuse"], auto=True)])
        C.seqs["overload"].steps[2].id = "fuse"
        C.step_verbs.update(("ov_open", "ov_push"))
    # --- locks
    for lk in t.locks:
        if not isinstance(lk, Lock):
            _fail(kind, "locks", "a panel.Lock")
        where = "lock %s" % lk.l
        if not isinstance(lk.l, str) or not _NAME.match(lk.l) or lk.l in C.locks or len(lk.l) > ID_MAX - 3:
            _fail(kind, where, "a unique lock name")
        if lk.ltype not in PM.LOCK_TYPES:
            _fail(kind, where + ".ltype", "one of %s" % ", ".join(PM.LOCK_TYPES))
        vb = C.verbs.get(lk.verb)
        if vb is None or lk.verb in FRAMEWORK:
            _fail(kind, where + ".verb", "the lock's input verb %r is not declared (I-DECL)" % (lk.verb,))
        if lk.verb in C.lock_by_verb:
            _fail(kind, where + ".verb", "one lock a verb")
        if lk.on not in ("device", "slot") or (lk.on == "slot" and not holds):
            _fail(kind, where + ".on", "device, or slot on a kind that holds")
        lk.label = _str(kind, where + ".label", lk.label if lk.label is not None else vb.label)
        if lk.ltype == "match" and not (isinstance(lk.n, int) and 1 <= lk.n <= 6 and isinstance(lk.k, int) and 2 <= lk.k <= 6):
            _fail(kind, where, "a match lock turns 1-6 rings of 2-6 glyphs")
        if lk.ltype == "order" and not (isinstance(lk.n, int) and 2 <= lk.n <= 6):
            _fail(kind, where, "an order lock has 2-6 toggles")
        if lk.ltype == "align" and not (isinstance(lk.n, int) and 1 <= lk.n <= 4):
            _fail(kind, where, "an align lock has 1-4 rings")
        if lk.ltype == "pins":
            if not (isinstance(lk.rows, int) and isinstance(lk.cols, int) and 1 <= lk.rows <= 8 and 2 <= lk.cols <= 12):
                _fail(kind, where, "a pins lock is rows x cols (at most 8 x 12)")
            if not callable(lk.pins) and not callable(getattr(cls, "pins", None)):
                _fail(kind, where + ".pins", "a pins lock reads the original rows: pins=f(c) or the kind's pins()")
        if not isinstance(lk.tries, int) or isinstance(lk.tries, bool) or lk.tries < 1:
            _fail(kind, where + ".tries", "a whole number >= 1")
        _n(kind, where + ".lock_s", lk.lock_s, 1.0, 600.0)
        _n(kind, where + ".found", lk.found, 0.0, 1.0)
        for nm in ("ok_text", "bad_text"):
            if getattr(lk, nm) is not None:
                _str(kind, where + "." + nm, getattr(lk, nm), TIP_MAX)
        if lk.sigil is not None:
            sv = C.verbs.get(lk.sigil)
            if sv is None or sv.needs != "sigil":
                _fail(kind, where + ".sigil", "a declared verb that needs a sigil")
            sv.opens = lk.l
        if vb.on != lk.on and vb.on != "device":
            _fail(kind, where, "the lock and its verb act on the same place")
        C.locks[lk.l] = lk
        C.lock_by_verb[lk.verb] = lk
    for vb in C.verbs.values():
        if vb.opens is not None and vb.opens not in C.locks:
            _fail(kind, "verb %s.opens" % vb.v, "no lock %r" % vb.opens)
    # --- the classes the framework reads, and the hive's own
    for v in hive_verbs:
        if v in C.verbs:
            _fail(kind, "hive_verbs", "%r is a player's verb too" % v)
        C.classes[v] = HIVE_VERB
    # --- cosmetics (LOOKS_COMMON first, the kind's defaults over them; then the kind's own)
    for k in t.looks:
        if k not in LOOKS_KEYS:
            _fail(kind, "looks", "%r is not a common look (%s)" % (k, ", ".join(LOOKS_KEYS)))
    cos = [Cos(c0.k, c0.ctype, c0.label, t.looks.get(c0.k, c0.default), c0.lo, c0.hi, c0.step, c0.choices, c0.tip,
               c0.unit) for c0 in LOOKS_COMMON]
    for c1 in t.cos:
        if not isinstance(c1, Cos):
            _fail(kind, "cos", "a panel.Cos")
        if c1.k in LOOKS_KEYS:
            _fail(kind, "cos %s" % c1.k, "a common look: set its default with looks= instead")
        cos.append(c1)
    C.cos = cos
    C.cos_fields = _check_cos(kind, cos)
    C.cos_keys = tuple(f["k"] for f in C.cos_fields)
    # --- presets
    defaults = PM.cos_default(C.cos_fields)
    for name, cfg in t.presets.items():
        if PM.preset_name(name) != name:
            _fail(kind, "preset %r" % (name,), "a name of 1-24 plain characters")
        if not isinstance(cfg, dict) or not set(cfg) <= set(C.cos_keys):
            _fail(kind, "preset %s" % name, "a cfg of the kind's own cosmetic keys")
        full, _ = PM.clean_cos(C.cos_fields, cfg, defaults)
        for k, v in cfg.items():
            if full[k] != (v.lower() if isinstance(v, str) and v.startswith("#") else v):
                _fail(kind, "preset %s.%s" % (name, k), "%r is not a value the field takes" % (v,))
        C.presets[name] = full
    if not C.presets:
        C.presets["Hive"] = dict(defaults)
    if len(C.presets) > PM.PRESET_KIND_MAX:
        _fail(kind, "presets", "at most %d built-in presets" % PM.PRESET_KIND_MAX)
    # --- logs (the kind's telemetry templates: panel_text.LOG, beside its klines module's)
    for key, tpl in t.logs.items():
        if not isinstance(key, str) or not _NAME.match(key):
            _fail(kind, "logs", "%r is not a log key" % (key,))
        _str(kind, "log %s" % key, tpl, T.TEXT_MAX)
        try:
            T.fields_of(tpl)
        except ValueError as e:
            _fail(kind, "log %s" % key, str(e))
        C.logs[key] = tpl
        T.LOG.setdefault((kind, key), tpl)
    # --- exposure and procedure (I-MS)
    for e in t.exposure:
        if e not in PM.EXPOSURE:
            _fail(kind, "exposure", "%r is no exposure component (panel_math.EXPOSURE)" % (e,))
    C.exposure = tuple(t.exposure)
    for p in t.procedure:
        src = p if isinstance(p, str) and "." in p else ("st.%s" % p if isinstance(p, str) else p)
        if not isinstance(src, str) or src.split(".")[0] not in ("st", "pr", "s", "dev"):
            _fail(kind, "procedure", "%r: a st., pr., s. or dev. key whose truth means it acts on her" % (p,))
        C.procedure.append((src, compile_src(src, C, kind, "procedure"), src.startswith("s.")))
    if holds and C.procedure and not C.exposure:
        _fail(kind, "exposure", "a kind with a procedure says what it does to her (CONTROLS 6.1)")
    # --- find
    if t.find:
        f = t.find if isinstance(t.find, dict) else {}
        modes = tuple(f.get("modes") or ("name", "town", "kin"))
        if not set(modes) <= {"name", "town", "kin"}:
            _fail(kind, "find", "modes among name, town, kin")
        acts = tuple(f.get("acts") or tuple(v.v for v in C.verbs.values() if v.on == "row"))
        for a in acts:
            vb = C.verbs.get(a)
            if vb is None or vb.on != "row":
                _fail(kind, "find.acts", "%r is not a declared row verb" % (a,))
        C.find = {"modes": modes, "acts": acts}
    # --- toll, vitals, lamps
    if kind in PM.IN:
        C.toll_kind = kind
    tk = getattr(t, "toll_kind", None)
    for name, src in t.toll.items():
        if C.toll_kind is None or name not in PM.IN[C.toll_kind]:
            _fail(kind, "toll", "%r is no load input of %s (panel_math.IN)" % (name, kind))
    if C.toll_kind is not None:
        for name in PM.IN[C.toll_kind]:
            src = t.toll.get(name)
            if src is None:
                src = ("p.%s" % name if name in C.dials else "now" if name == "now" else "ah.end_t" if name == "end_t"
                       else "hive.power" if name == "power" else None)
            if name == "held_for" and src is None:
                C.toll_src[name] = lambda c: (c.now - float(c.ah.get("t"))) if _fin(c.ah.get("t")) else None
            elif src is None:
                C.toll_src[name] = (lambda nm: (lambda c: c.v[nm]))(name)
            else:
                C.toll_src[name] = compile_src(src, C, kind, "toll.%s" % name)
    del tk
    if t.vit is not None:
        if not t.vit or not set(t.vit) <= set(PM.VITALS):
            _fail(kind, "vit", "rows among %s" % ", ".join(PM.VITALS))
        C.vit = tuple(t.vit)
    if t.state is not None:
        C.state_src = compile_src(t.state, C, kind, "state")
    for st, wt in t.states.items():
        if not _NAME.match(str(st)) or not isinstance(wt, (tuple, list)) or len(wt) != 2 or wt[1] not in (0, 1, 2, 3):
            _fail(kind, "states", "{state: (word, tone 0-3)}")
        _str(kind, "states.%s" % st, wt[0])
    C.states = dict(T.STATES, **{k: tuple(v) for k, v in t.states.items()})
    C.slotmap = t.slotmap
    # --- the structure for the kind's own places (built now so a bad widget fails at registration)
    struct(C, slots if holds else 0, None)
    return C


def _fuse_prog(v):
    ov = v["ov"] or {}
    t1 = ov.get("fuse")
    if not _fin(t1):
        return 0.0
    now = v["now"]
    return PM.clamp(1.0 - (float(t1) - (now if _fin(now) else 0.0)) / FUSE_S, 0.0, 1.0)


def _check_cos(kind, cos):
    out, seen = [], set()
    for c in cos:
        where = "cos %s" % c.k
        if not isinstance(c.k, str) or not _NAME.match(c.k) or c.k in seen or len(c.k) > ID_MAX:
            _fail(kind, where, "a unique key")
        seen.add(c.k)
        if c.ctype not in PM.COS_TYPES:
            _fail(kind, where, "type one of %s" % ", ".join(PM.COS_TYPES))
        _str(kind, where + ".label", c.label)
        if c.tip is not None:
            _str(kind, where + ".tip", c.tip, TIP_MAX)
        low = c.label.lower()
        if any(re.search(r"\b%s\b" % w, low) for w in SOUND_WORDS) and "(what you hear)" not in low:
            _fail(kind, where + ".label", "a sound is what the player hears: say '(what you hear)' (CONTROLS 0 #10)")
        f = c.field()
        if c.ctype == "range":
            lo, hi = _n(kind, where + ".lo", c.lo), _n(kind, where + ".hi", c.hi)
            if not lo < hi:
                _fail(kind, where, "lo < hi")
            if c.step is not None:
                _n(kind, where + ".step", c.step, 1e-9)
            pulse = (isinstance(c.unit, str) and c.unit.strip().lower() == "hz") or "pulse" in c.k
            if pulse and hi > PULSE_MAX:
                _fail(kind, where, "no cosmetic pulses faster than %s Hz (the light rule)" % PULSE_MAX)
        if c.ctype in ("swatch", "enum") and not c.choices:
            _fail(kind, where, "a %s lists its choices" % c.ctype)
        got, _ = PM.clean_cos([f], {c.k: c.default}, None)
        want = c.default.lower() if isinstance(c.default, str) and c.ctype in ("color", "swatch") else c.default
        if c.ctype == "range" and _fin(c.default):
            want = PM.round_d(PM.clamp(c.default, c.lo, c.hi), PM.cos_dec(f))
        if got.get(c.k) != want or (c.ctype == "range" and not (c.lo <= c.default <= c.hi)):
            _fail(kind, where + ".default", "%r is not a value the field takes" % (c.default,))
        out.append(f)
    return out


def compiled(kind_or_cls):
    """The compiled table of a kind (its key, class or instance), or None (no table: the legacy adapter)."""
    k = kind_or_cls
    if isinstance(k, str):
        try:
            k = _dv().KINDS.get(k)
        except Exception:
            k = None
    if k is None:
        return None
    C = getattr(k, "_pv2", None)
    if C is None and getattr(k, "controls", None) is not None:
        C = compile_controls(type(k) if not isinstance(k, type) else k)
    return C


# ====================================================================== the structure and its signature (CONTROLS 2.3)
class Entry:
    """One widget of a structure: its public dict, its tab ("head" for the header), its value function, what it works
    (a verb, a dial, a sequence, a lock) and its scope."""
    __slots__ = ("w", "wd", "tab", "val", "kind", "ref", "scope", "dec", "src", "place")

    def __init__(self, w, wd, tab, kind="src", ref=None, scope="device"):
        self.w, self.wd, self.tab, self.kind, self.ref, self.scope = w, wd, tab, kind, ref, scope
        self.val, self.dec, self.src, self.place = None, 2, None, None


class Struct:
    __slots__ = ("key", "slots", "var", "public", "sig", "index", "view", "tabs", "size")


_LAYOUT_OF = {2: "pair", 3: "row3", 4: "row4", 6: "row6", 8: "series8", 10: "tier10"}


def sig_of(structure):
    """The signature of a structure (CONTROLS 2.3): "%08x" of the CRC-32 of its canonical JSON - the same in every
    process and unchanged by any value."""
    s = json.dumps(structure, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return "%08x" % (zlib.crc32(s.encode("ascii")) & 0xffffffff)


def _public(wd):
    out = {}
    for k, v in wd.items():
        if k.startswith("_"):
            continue
        if k == "kids":
            v = [_public(x) for x in v]
        out[k] = v
    return out


def struct(C, slots, var=None):
    """The kind's static structure for a device of `slots` places and variant `var` (cached): a Struct with the
    public spec parts (head, tabs, cos), its sig and the widget index."""
    key = (int(slots or 0), var)
    S = C.structs.get(key)
    if S is None:
        S = _build_struct(C, key[0], var)
        C.structs[key] = S
    return S


def _scope_of(src):
    if isinstance(src, str):
        h = src.split(".")[0].split(":")[0]
        if h in ("s", "med", "vit", "ah", "ledger"):
            return "slot"
    if isinstance(src, dict) and any(_scope_of(x) == "slot" for x in src.values()):
        return "slot"
    return "device"


class _Builder:
    def __init__(self, C, slots, var):
        self.C, self.slots, self.var = C, slots, var
        self.holds = C.holds and slots > 0
        self.index = collections.OrderedDict()
        self.placed = set()
        self.kind = C.kind

    def fail(self, where, msg):
        _fail(self.kind, where, msg)

    def add(self, e):
        if e.w in self.index:
            self.fail("widget %s" % e.w, "two widgets share this id")
        if not isinstance(e.w, str) or not _ID.match(e.w) or len(e.w) > ID_MAX:
            self.fail("widget %r" % (e.w,), "an id [a-z][a-z0-9_.]* of at most %d" % ID_MAX)
        self.index[e.w] = e
        return e

    # --- the kind's widgets
    def widget(self, wd, tab):
        if not isinstance(wd, dict) or "type" not in wd or "w" not in wd:
            self.fail("tab %s" % tab, "a widget (panel.Wd), not %r" % (wd,))
        ref = wd.get("_ref")
        if ref is not None:
            what, name = ref
            if what == "dial":
                d = self.C.dials.get(name)
                if d is None:
                    self.fail("widget d.%s" % name, "no dial %r is declared" % name)
                self.placed.add(ref)
                return self.dial(d, tab)
            if what == "seq":
                sq = self.C.seqs.get(name)
                if sq is None:
                    self.fail("widget seq.%s" % name, "no sequence %r is declared" % name)
                self.placed.add(ref)
                return self.seq(sq, tab)
            if what == "lock":
                lk = self.C.locks.get(name)
                if lk is None:
                    self.fail("widget lk.%s" % name, "no lock %r is declared" % name)
                self.placed.add(ref)
                return self.lock(lk, tab)
            if what == "verb":
                vb = self.C.verbs.get(name)
                if vb is None or name in ("dial",):
                    self.fail("widget %s" % wd.get("w"), "its verb %r is not declared (I-DECL)" % (name,))
                self.placed.add(ref)
                return self.verbw(vb, tab, dict(wd))
        w = dict(wd)
        ty = w.get("type")
        if ty not in TYPES:
            self.fail("widget %s" % w.get("w"), "type %r is none of the 30" % (ty,))
        if ty in ("dial", "seq", "lock", "button", "toggle", "phrases", "tray"):
            self.fail("widget %s" % w["w"], "declare a %s (Dial, Seq, Lock, Verb) and place it with Wd.%s" % (ty, ty))
        _str(self.kind, "widget %s.label" % w["w"], w.get("label"))
        if w.get("tip") is not None:
            _str(self.kind, "widget %s.tip" % w["w"], w["tip"], TIP_MAX)
        if ty == "section":
            kids = [self.widget(x, tab) for x in w.get("kids") or ()]
            w["kids"] = kids
            if w.get("icon") is None:
                w.pop("icon", None)
            w["g"] = PM.glyph_word(w["label"])
            self.add(Entry(w["w"], w, tab, "section"))
            return w
        src = w.pop("_src", None)
        scope = w.get("scope") or _scope_of(src)
        if scope not in ("device", "slot") or (scope == "slot" and not self.holds):
            self.fail("widget %s.scope" % w["w"], "device, or slot on a kind that holds")
        w["scope"] = scope
        self.check_fields(w)
        e = self.add(Entry(w["w"], w, tab, "src", scope=scope))
        e.dec = int(w.get("dec", 2)) if _fin(w.get("dec", 2)) else 2
        if ty in ("readout", "bars"):
            srcs = src or {}
            keys = [r["k"] for r in (w.get("rows") or w.get("items") or ())]
            for k in keys:
                if not isinstance(k, str) or not _NAME.match(k):
                    self.fail("widget %s" % w["w"], "row key %r" % (k,))
            e.src = {k: compile_src(srcs.get(k), self.C, self.kind, "widget %s.%s" % (w["w"], k)) for k in keys}
            e.kind = "rows"
        elif ty == "slotmap":
            self.fail("widget %s" % w["w"], "the slot map is the framework's (Controls(slotmap=...))")
        elif ty in ("vitals", "log", "find"):
            self.fail("widget %s" % w["w"], "the %s widget is the framework's" % ty)
        elif ty == "spark":
            e.kind = "spark"
            e.src = compile_src(src, self.C, self.kind, "widget %s" % w["w"])
        else:
            e.src = compile_src(src, self.C, self.kind, "widget %s" % w["w"])
        return w

    def check_fields(self, w):
        ty, where = w["type"], "widget %s" % w["w"]
        if ty in ("gauge", "meter", "spark", "wave"):
            lo, hi = _n(self.kind, where + ".lo", w.get("lo", 0.0)), _n(self.kind, where + ".hi", w.get("hi", 1.0))
            if not lo < hi:
                self.fail(where, "lo < hi")
        for m in w.get("marks") or ():
            if m.get("tone") not in (0, 1, 2, 3) or not _fin(m.get("v")):
                self.fail(where + ".marks", "(value, label, tone 0-3)")
            _str(self.kind, where + ".marks", m.get("label") or "-")
        for b in w.get("bands") or ():
            if b.get("tone") not in (0, 1, 2, 3):
                self.fail(where + ".bands", "(lo, hi, tone 0-3)")
        if ty == "wave" and w.get("shape") not in WAVES:
            self.fail(where + ".shape", "one of %s" % ", ".join(WAVES))
        if ty == "flow":
            for ed in w.get("edges") or ():
                if not isinstance(ed, dict) or ed.get("res") not in VEINS:
                    self.fail(where + ".edges", "{id, a, b, res: one of %s}" % ", ".join(VEINS))
        if ty == "lamp":
            for st, wt in (w.get("states") or {}).items():
                if not isinstance(wt, list) or len(wt) != 2 or wt[1] not in (0, 1, 2, 3):
                    self.fail(where + ".states", "{state: (word, tone)}")
                _str(self.kind, where + ".states", wt[0])
        if ty == "list" and not (isinstance(w.get("max"), int) and 1 <= w["max"] <= 64):
            self.fail(where + ".max", "1-64 rows")
        if ty in ("strip", "series", "ring") and not (isinstance(w.get("n"), int) and 1 <= w["n"] <= 32):
            self.fail(where + ".n", "1-32 cells")
        if ty == "bones":
            for part in w.get("parts") or ():
                if not isinstance(part, str) or any(x in part for x in ("torso", "chest", "pelvis", "hip")):
                    self.fail(where + ".parts", "limb bones and the skull only (never the torso)")

    # --- declared things as widgets
    def verbw(self, vb, tab, w=None):
        w = w or {}
        ty = w.get("type") or ("phrases" if vb.fx in ("phrase", "tap") else "button")
        wid = w.get("w") or ("a." + vb.v)
        scope = "slot" if vb.on in ("slot", "pair") else "device"
        out = {"w": wid, "type": ty, "a": vb.v, "label": w.get("label") or vb.label, "cls": vb.cls, "scope": scope}
        if w.get("tip") or vb.tip:
            out["tip"] = w.get("tip") or vb.tip
        if ty == "button":
            out["confirm"] = w.get("confirm") or vb.confirm
            out["hold"] = float(w.get("hold") or vb.hold or 0.0)
            if w.get("arg") is not None:
                out["arg"] = w["arg"]
        elif ty == "toggle":
            out["on"], out["off"], out["latch"] = w.get("on", "On"), w.get("off", "Off"), bool(w.get("latch", True))
        elif ty == "phrases":
            items = w.get("items")
            if items is None:
                keys = vb.arg.data if isinstance(vb.arg, ArgSpec) and vb.arg.kind == "keys" else ()
                table = T.TAPS if vb.fx == "tap" else T.PHRASES
                items = [{"k": k, "label": table.get(k, k)} for k in keys]
            for it in items:
                if it["k"] not in T.PHRASES and it["k"] not in T.TAPS:
                    self.fail("widget %s" % wid, "a phrase or tap key of panel_text, not %r" % (it["k"],))
            out["items"] = items
        elif ty == "tray":
            if vb.cls != "loot":
                self.fail("widget %s" % wid, "a tray takes loot")
            out["cols"] = w.get("cols") or [{"k": "label", "label": "Item"}, {"k": "n", "label": "Count"}]
        _str(self.kind, "widget %s.label" % wid, out["label"])
        e = self.add(Entry(wid, out, tab, "verb", vb.v, scope))
        if ty in ("tray", "toggle"):
            src = w.get("_src")
            e.src = compile_src(src, self.C, self.kind, "widget %s" % wid) if src is not None else None
        self.placed.add(("verb", vb.v))
        return out

    def dial(self, d, tab):
        lo, hi = min(float(d.hive), float(d.lim)), max(float(d.hive), float(d.lim))
        scope = "slot" if d.on == "slot" else "device"
        out = {"w": "d." + d.p, "type": "dial", "label": d.label, "p": d.p, "unit": d.unit, "lo": lo, "hi": hi,
               "step": d.step, "dec": d.dec, "dir": d.dir, "hive": d.hive, "lim": d.lim, "scope": scope}
        if d.tip:
            out["tip"] = d.tip
        self.add(Entry(out["w"], out, tab, "dial", d.p, scope))
        self.placed.add(("dial", d.p))
        return out

    def seq(self, sq, tab):
        scope = "slot" if sq.on == "slot" else "device"
        steps = []
        for st in sq.steps:
            vb = self.C.verbs.get(st.v) if not st.auto else None
            steps.append({"id": st.id, "a": st.v if not st.auto else None, "label": st.label,
                          "hold": float(vb.hold) if vb is not None else 0.0, "auto": bool(st.auto)})
        out = {"w": "seq." + sq.s, "type": "seq", "s": sq.s, "cls": sq.cls, "label": sq.label, "scope": scope,
               "steps": steps}
        self.add(Entry(out["w"], out, tab, "seq", sq.s, scope))
        self.placed.add(("seq", sq.s))
        for st in sq.steps:
            if not st.auto:
                self.placed.add(("step", st.v))
        return out

    def lock(self, lk, tab):
        scope = "slot" if lk.on == "slot" else "device"
        out = {"w": "lk." + lk.l, "type": "lock", "l": lk.l, "ltype": lk.ltype, "n": lk.n, "k": lk.k, "a": lk.verb,
               "label": lk.label, "scope": scope}
        if lk.ltype == "pins":
            out["rows"], out["cols"] = lk.rows, lk.cols
        self.add(Entry(out["w"], out, tab, "lock", lk.l, scope))
        self.placed.add(("lock", lk.l))
        self.placed.add(("verb", lk.verb))
        return out

    def fw(self, w, ty, label, tab, kind, scope="device", **f):
        out = {"w": w, "type": ty, "label": label, "scope": scope}
        out.update(f)
        self.add(Entry(w, out, tab, kind, None, scope))
        return out


def _auto_tab(C, holds, vb):
    if vb.tab:
        return vb.tab
    if vb.cls in ("care", "release"):
        return "held" if holds else "machine"
    if vb.cls == "sabotage":
        return "tamper"
    return "machine"


def _build_struct(C, slots, var):
    B = _Builder(C, slots, var)
    t = C.table
    holds = B.holds
    head = [B.fw("h.state", "lamp", T.LABELS["h.state"], "head", "state",
                 states={k: [v[0], v[1]] for k, v in C.states.items()}),
            B.fw("h.power", "lamp", T.LABELS["h.power"], "head", "power",
                 states={k: [v[0], v[1]] for k, v in T.POWER.items()})]
    for wd in (t.head if t is not None else ()):
        head.append(B.widget(wd, "head"))
    if holds:
        head.append(B.fw("h.who", "readout", T.LABELS["h.who"], "head", "who", scope="slot",
                         rows=[{"k": "name", "label": T.LABELS["who.name"]}, {"k": "for", "label": T.LABELS["who.for"]},
                               {"k": "doing", "label": T.LABELS["who.doing"]}]))
    tabs_t = (t.tabs(var) if callable(t.tabs) else t.tabs) if t is not None else {}
    for tid in tabs_t:
        if tid not in T.TABS or tid in ("looks",):
            _fail(C.kind, "tabs", "%r is no tab of the kind's own (held, machine, hive, tamper, find)" % (tid,))
        if tid == "held" and not holds:
            _fail(C.kind, "tabs", "a kind that holds nobody has no Held tab")
    tabs = collections.OrderedDict((tid, []) for tid in T.TAB_ORDER)
    if holds:
        if slots > 1:
            sm = C.slotmap or {}
            fields, fsrc = [], {}
            for f in sm.get("fields") or ():
                k, lab, fmt, s = (tuple(f) + (None, None))[:4]
                fields.append({"k": k, "label": lab, "fmt": fmt or ""})
                fsrc[k] = s
            out = B.fw("slots", "slotmap", T.LABELS["slots"], "held", "slotmap", layout=sm.get("layout") or
                       _LAYOUT_OF.get(slots, "row6"), n=slots, fields=fields, names=sm.get("names"))
            if out["layout"] not in LAYOUTS:
                _fail(C.kind, "slotmap.layout", "one of %s" % ", ".join(LAYOUTS))
            B.index["slots"].src = {k: compile_src(s, C, C.kind, "slotmap.%s" % k) for k, s in fsrc.items()
                                    if s is not None}
            tabs["held"].append(out)
        tabs["held"].append(B.fw("vit", "vitals", T.LABELS["vit"], "held", "vitals", scope="slot", rows=list(C.vit)))
        if C.toll_kind is not None:
            tabs["held"].append(B.fw("toll", "gauge", T.LABELS["toll"], "held", "toll", scope="slot", lo=0, hi=1,
                                     unit="", dec=2, marks=[], bands=[], needles=1, words="load", proj=C.toll_kind))
        tabs["held"].append(B.fw("mode", "note", T.LABELS["mode"], "held", "mode", scope="slot"))
    for tid, lst in tabs_t.items():
        for wd in lst or ():
            tabs[tid].append(B.widget(wd, tid))
    # what the table did not place: dials, verbs, sequences, locks, override, overload, find
    for d in C.dials.values():
        if ("dial", d.p) not in B.placed:
            tabs["held" if holds and (slots == 1 or d.on == "slot") else "machine"].append(B.dial(d, "held" if holds and (
                slots == 1 or d.on == "slot") else "machine"))
    order = []
    for sq in C.seqs.values():
        if sq.s != "overload" and ("seq", sq.s) not in B.placed:
            order.append(("seq", sq))
    for vb in C.verbs.values():
        if vb.v in FRAMEWORK or vb.on == "row" or vb.v in C.step_verbs or vb.v in C.lock_by_verb:
            continue
        if ("verb", vb.v) in B.placed:
            continue
        order.append(("verb", vb))
    rank = {"care": 0, "seq": 1, "release": 2, "sabotage": 3, "loot": 4}
    order.sort(key=lambda it: (rank["seq"] if it[0] == "seq" and it[1].cls == "release" else rank.get(it[1].cls, 5)))
    for what, it in order:
        if what == "seq":
            tid = it.tab or ("held" if holds and it.cls in ("care", "release") else "tamper" if it.cls == "sabotage"
                             else "machine")
            tabs[tid].append(B.seq(it, tid))
        else:
            tid = _auto_tab(C, holds, it)
            if tid == "held" and not holds:
                tid = "machine"
            tabs[tid].append(B.verbw(it, tid))
    for lk in C.locks.values():
        if ("lock", lk.l) not in B.placed:
            tid = lk.tab or "tamper"
            tabs[tid].append(B.lock(lk, tid))
    if C.override is not None and ("verb", "override") not in B.placed:
        tabs["held"].append(B.verbw(C.verbs["override"], "held"))
    if C.overload:
        tabs["tamper"].append(B.seq(C.seqs["overload"], "tamper"))
    tabs["hive"][0:0] = [
        B.fw("lines", "list", T.LABELS["lines"], "hive", "lines", cols=[
            {"k": "res", "label": T.LABELS["lines.res"]}, {"k": "way", "label": T.LABELS["lines.way"]},
            {"k": "lv", "label": T.LABELS["lines.lv"]}], max=LIST_MAX),
        B.fw("alarm", "meter", T.LABELS["alarm"], "hive", "alarm", lo=0, hi=1, unit="", dec=2,
             marks=[{"v": 0.35, "label": T.LABELS["alarm.mark"], "tone": 2}]),
        B.fw("log", "log", T.LABELS["log"], "hive", "log", max=LOG_MAX)]
    if C.find:
        tabs["find"].append(B.fw("find", "find", T.LABELS["find"], "find", "find", modes=list(C.find["modes"]),
                                 acts=list(C.find["acts"])))
    keep = []
    for tid, lst in tabs.items():
        if tid == "held" and not holds:
            continue
        if tid in ("tamper", "find") and not lst:
            continue
        lab, icon = T.TABS[tid]
        keep.append({"id": tid, "label": lab, "icon": icon, "kids": lst})
    pub = {"head": [_public(w) for w in head],
           "tabs": [{"id": x["id"], "label": x["label"], "icon": x["icon"], "kids": [_public(w) for w in x["kids"]]}
                    for x in keep],
           "cos": [dict(f) for f in C.cos_fields]}
    S = Struct()
    S.key, S.slots, S.var = (slots, var), slots, var
    S.public = pub
    S.sig = sig_of({"pv": PV, "kind": C.kind, "slots": slots, "head": pub["head"], "tabs": pub["tabs"],
                    "cos": pub["cos"]})
    S.index = B.index
    S.tabs = tuple(x["id"] for x in keep)
    S.view = {}
    for tid in S.tabs:
        S.view[tid] = tuple(w for w, e in B.index.items() if e.tab in ("head", tid))
    S.size = jsize(pub)
    for e in B.index.values():
        e.val = _valfn(C, e)
    return S


# ====================================================================== values (CONTROLS 2.5, 2.6)
def _txt(v, dec=2):
    if v is None:
        return None
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, (int, float)):
        f = q(float(v), dec)
        if f is None:
            return None
        return ("%d" % f) if dec == 0 or float(f).is_integer() else ("%." + str(dec) + "f") % f
    if isinstance(v, str):
        return v[:80]
    return None


def _failing(c):
    e = c.ah.get("ease") if c.nid else None
    return e if isinstance(e, str) and e else None


def _doing(c):
    if not c.nid:
        return None
    if c.n is None:
        return T.TEXT["far_doing"]
    rt = getattr(c.n, "ahold_rt", None) or {}
    mode = rt.get("mode") or c.ah.get("m") or "enter"
    try:
        from . import captive_mind
        w = captive_mind.mode_words(c.n, mode)
        return w[:80] if isinstance(w, str) else str(mode)
    except Exception:
        return str(mode)


def _v_src(c, e):
    return q(e.src(c), e.dec) if e.src is not None else None


def _v_rows(c, e):
    out = {}
    ty = e.wd["type"]
    for k, fn in e.src.items():
        v = fn(c) if fn is not None else None
        out[k] = q(v, e.dec) if ty == "bars" else _txt(v, e.dec) if not isinstance(v, str) else v[:80]
    return out


def _v_state(c, e):
    C = c.C
    if C.state_src is not None:
        try:
            s = C.state_src(c)
            if s in C.states:
                return s
        except Exception:
            pass
    f = getattr(c.k, "lamp", None)
    if callable(f):
        try:
            s = f(c.H, c.hive, c.dev)
            if s in C.states:
                return s
        except Exception:
            pass
    dev = c.dev
    st = dev.get("st") or {}
    if dev.get("broken") or st.get("broken"):
        return "broken"
    if dev.get("fault") or st.get("fault"):
        return "fault"
    if dev.get("jam") or st.get("jam") is True:
        return "jammed"
    if dev.get("on", True) is False or st.get("on") is False:
        return "halted"
    occ = [o for o in (dev.get("occ") or ()) if o]
    for nid in occ:
        n = c.H.s.npcs.active.get(nid)
        ah = (n.d.get("ahold") if n is not None else ((c.H.s.npcs.index.get(nid) or {}).get("taken"))) or {}
        if ah.get("ease"):
            return "eased"
    return "run" if occ else "idle"


def _v_power(c, e):
    return band_at(c.hive, c.dev)


def _v_who(c, e):
    if not c.nid:
        return None
    name = c.n.name if c.n is not None else (c.sm.get("name") or c.nid)
    t0 = c.ah.get("t")
    out = {"name": str(name)[:60], "for": T.held_words(c.now - float(t0)) if _fin(t0) else T.TEXT["dash"],
           "doing": _doing(c)}
    fl = _failing(c)
    if fl:
        out["failing"] = T.FAIL_WORDS.get(fl, fl)
    return out


_VIT_DEC = {"hr": 0, "spo2": 0, "temp": 1}


def _v_vitals(c, e):
    if not c.nid or c.n is None:
        return None
    out = {}
    for r in e.wd["rows"]:
        v = _vital(c, r)
        out[r] = [q(v[0], 0), q(v[1], 0)] if r == "bp" and isinstance(v, list) else q(v, _VIT_DEC.get(r, 2))
    fl = _failing(c)
    out["failing"] = T.FAIL_WORDS.get(fl, fl) if fl else None
    return out


def _v_toll(c, e):
    if not c.nid:
        return None
    x = c.tollx()
    return {"v": q(PM.load(c.C.toll_kind, x), 2), "x": q(x, 3)}


def _v_mode(c, e):
    return _doing(c)


def _v_lines(c, e):
    try:
        from . import kindspec
        gen = 2 if c.hive.get("gen", 1) == 2 else 1
        if c.C.kind not in kindspec.SPECS:
            return []
        makes = kindspec.field(c.C.kind, "makes", gen) or {}
        eats = kindspec.field(c.C.kind, "eats", gen) or {}
        lines = set(kindspec.LINES)
    except Exception:
        return []
    rows = []
    for way, tab in (("makes", makes), ("eats", eats)):
        for res in sorted(tab):
            if res in lines:
                lv = _line(c, res, res in ("heat", "nerve", "calm"))
                txt = ("%d%%" % int(round(float(lv) * 100))) if _fin(lv) else T.TEXT["dash"]
            else:
                lv = _stock(c.hive, res)
                txt = _txt(lv, 1) if _fin(lv) else T.TEXT["dash"]
            rows.append({"res": res, "way": T.LABELS[way], "lv": txt})
    return rows[:LIST_MAX]


def _v_alarm(c, e):
    return q(c.hive.get("alarm", 0.0), 2)


def _v_log(c, e):
    D = c.D
    logs = getattr(D, "logs", None) if D is not None else None
    ring = logs.get(c.dev.get("id")) if isinstance(logs, dict) else None
    return {"all": [dict(x) for x in ring] if ring else []}


def _v_spark(c, e):
    D = c.D
    tr = getattr(D, "traces", None) if D is not None else None
    ring = (tr.get(c.dev.get("id")) or {}).get((e.w, c.slot if e.scope == "slot" else None)) if isinstance(tr, dict) else None
    if ring is None:
        v = _v_src(c, e)
        return {"all": [v] if v is not None else [], "n": 1 if v is not None else 0}
    return {"all": list(ring["d"]), "n": ring["n"]}


def _v_slotmap(c, e):
    occ = c.dev.get("occ") or []
    out = []
    try:
        towns = getattr(c.H.s, "town_by_id", None) or {}
    except Exception:
        towns = {}
    idx = c.H.s.npcs.index
    for i in range(e.wd["n"]):
        nid = occ[i] if i < len(occ) else None
        if not nid:
            out.append(None)
            continue
        ci = c if i == c.slot else c.at(i)
        fl = _failing(ci)
        tone = 3 if fl else 0
        if not fl and c.C.toll_kind is not None:
            b = PM.band("load", PM.load(c.C.toll_kind, ci.tollx()))
            tone = b[0] if b else 0
        f = {}
        for k, fn in (e.src or {}).items():
            try:
                f[k] = q(fn(ci), 2)
            except Exception:
                f[k] = None
        tid = ci.sm.get("town")
        town = (towns.get(tid) or {}).get("name") if isinstance(towns, dict) else None
        kin = []
        for kid in list(ci.sm.get("kin") or [])[:4] + ([ci.sm.get("partner")] if ci.sm.get("partner") else []):
            nm = (idx.get(kid) or {}).get("name") if isinstance(kid, str) else None
            if nm:
                kin.append(str(nm)[:40])
        name = ci.n.name if ci.n is not None else (ci.sm.get("name") or nid)
        out.append({"name": str(name)[:60], "tone": tone, "f": f, "fail": T.FAIL_WORDS.get(fl, fl) if fl else None,
                    "town": town if isinstance(town, str) else None, "kin": kin[:4]})
    return out


def _v_verb(c, e):
    C = c.C
    vb = C.verbs[e.ref]
    place = c.slot if vb.on in ("slot", "pair") else None
    cp = c if place == c.slot else c.at(place)
    why = why_not(cp, vb, place)
    ty = e.wd["type"]
    if ty == "tray":
        rows = []
        raw = e.src(cp) if e.src is not None else None
        for r in (raw if isinstance(raw, (list, tuple)) else ())[:LIST_MAX]:
            if isinstance(r, dict) and isinstance(r.get("i"), (int, str)) and not isinstance(r.get("i"), bool):
                row = {k: q(r.get(k), 2) for k in ("i", "k", "label", "n", "note") if k in r}
                row["en"] = why is None
                if why is not None:
                    row["note"] = why
                rows.append(row)
        return rows
    out = {"en": why is None, "why": why, "cd": q(_cd_left(cp, vb, place), 0)}
    if ty == "toggle":
        try:
            out["on"] = bool(e.src(cp)) if e.src is not None else False
        except Exception:
            out["on"] = False
    return out


def _v_dial(c, e):
    d = c.C.dials[e.ref]
    place = c.slot if d.on == "slot" else None
    cp = c if place == c.slot else c.at(place)
    cur = dial_value(c.dev, d, place)
    rng = PM.dial_range(cur, d.lim, d.dir) or [cur, cur]
    why = None
    if d.on == "slot" and not cp.nid:
        why = T.WHY["empty_place"]
    elif c.dev.get("broken"):
        why = T.WHY["broken"]
    elif rng[0] == rng[1]:
        why = T.WHY["at_limit"]
    elif d.when is not None:
        why = _pred_why(d.when, cp, "dial %s" % d.p)
    return {"cur": q(cur, d.dec), "range": [q(rng[0], d.dec), q(rng[1], d.dec)], "en": why is None, "why": why}


def _v_seq(c, e):
    sq = c.C.seqs[e.ref]
    place = c.slot if sq.on == "slot" else None
    cp = c if place == c.slot else c.at(place)
    if sq.on == "slot" and not cp.nid:
        return {"st": [["locked", T.WHY["empty_place"], 0.0] for _ in sq.steps]}
    st = seq_states(sq, cp.v)
    for i, s in enumerate(sq.steps):
        if st[i][0] == "ready" and not s.auto:
            vb = c.C.verbs.get(s.v)
            why = why_not(cp, vb, place) if vb is not None else T.WHY["not_yet"]
            if why is not None:
                st[i] = ["locked", why, 0.0]
    return {"st": st}


def _v_lock(c, e):
    lk = c.C.locks[e.ref]
    place = c.slot if lk.on == "slot" else None
    cp = c if place == c.slot else c.at(place)
    return lock_state(cp, lk)


_FW_VAL = {"state": _v_state, "power": _v_power, "who": _v_who, "vitals": _v_vitals, "toll": _v_toll,
           "mode": _v_mode, "lines": _v_lines, "alarm": _v_alarm, "log": _v_log, "slotmap": _v_slotmap,
           "verb": _v_verb, "dial": _v_dial, "seq": _v_seq, "lock": _v_lock, "rows": _v_rows, "spark": _v_spark}


def _valfn(C, e):
    if e.kind in ("section", "find"):
        return None
    if e.kind == "src":
        return _v_src if e.src is not None else None
    return _FW_VAL.get(e.kind)


def _pred(f, arg, where):
    try:
        return f(arg)
    except Exception:
        errors.note(("hollow-panel-pred", where), "[hollow] a panel predicate failed (%s): read as false" % where)
        return _MISSING


def _pred_why(f, c, where):
    """A `when` predicate's answer: None (offered) or a why; a predicate that fails never enables anything."""
    r = _pred(f, c, where)
    if r is _MISSING:
        return T.RESULT["precondition"]
    if r is None or r is True:
        return None
    if isinstance(r, str) and r:
        return r[:TIP_MAX]
    return T.RESULT["precondition"]


def seq_states(seq, v):
    """[[state, why, prog]] a step (CONTROLS 2.9): done if done(v); else run if run(v) (a process the step before
    started is still going); else ready if every earlier step is done and ready(v); else locked - with its own why, or
    "<the first step not done> first."  Nothing is stored: the states are the device's."""
    out = []
    first = None
    for i, st in enumerate(seq.steps):
        where = "%s.%s" % (seq.s, st.id)
        d = _pred(st.done, v, where)
        if d is not _MISSING and d:
            out.append(["done", None, 1.0])
            continue
        running = False
        if st.run is not None:
            r = _pred(st.run, v, where)
            running = r is not _MISSING and bool(r)
        elif st.auto:
            running = first is None
        if running:
            p = _pred(st.prog, v, where) if st.prog is not None else 0.0
            out.append(["run", None, PM.round_d(PM.clamp(p if p is not _MISSING else 0.0, 0.0, 1.0), 2)])
            first = first or st
            continue
        ok = first is None and not st.auto
        if ok and st.ready is not None:
            r = _pred(st.ready, v, where)
            ok = r is not _MISSING and bool(r)
        if ok:
            out.append(["ready", None, 0.0])
        else:
            why = st.why
            if why is None:
                why = T.WHY["first"].format(label=first.label) if first is not None else T.WHY["not_yet"]
            out.append(["locked", why, 0.0])
        first = first or st
    return out


def values(H, hive, dev, focus=0, tab="held", D=None, ws=None):
    """The values of every widget the browser can see (CONTROLS 2.5-2.6): the header, the visible tab, the focused
    place - each quantised, JSON-safe; ws: only these widget ids."""
    k, C = kind_of(dev, H, hive)
    S = struct(C, dev.get("slots", 0), dev.get("var"))
    focus, tab = view_of(C, S, dev, focus, tab)
    c = Ctx(H, hive, dev, k, C, focus, D)
    return _values(c, S, tab, ws)


def _values(c, S, tab, ws=None):
    out = {}
    for w in (ws if ws is not None else S.view[tab]):
        e = S.index.get(w)
        if e is None or e.val is None:
            continue
        try:
            out[w] = e.val(c, e)
        except Exception:
            errors.report("a Hollow device panel: the value of %s" % w, who=c.dev.get("id"))
            out[w] = None
    return out


def view_of(C, S, dev, focus, tab):
    """The view a browser asked for, made valid: a focused place of the device (None when it holds nobody) and one of
    its tabs."""
    n = int(dev.get("slots", 0) or 0)
    if C.holds and n > 0:
        f = verb_slot(focus)
        focus = f if f is not None and 0 <= f < n else 0
    else:
        focus = None
    if tab not in S.tabs:
        tab = S.tabs[0]
    return focus, tab


def kind_of(dev, H=None, hive=None):
    """(the kind, its compiled table): its own table, else the legacy adapter's from its v1 hooks."""
    try:
        k = _dv().KINDS.get(dev.get("kind"))
    except Exception:
        k = None
    if k is None:
        raise KeyError("no device kind %r" % (dev.get("kind"),))
    C = compiled(k)
    if C is None:
        C = legacy_controls(k, H, hive, dev)
    return k, C


# ====================================================================== offerable now? (CONTROLS 3.3, 3.5, 3.8)
def _safe_circuit(c):
    f = getattr(c.k, "safe_circuit", None)
    if callable(f):
        try:
            return bool(f(c.H, c.hive, c.dev))
        except Exception:
            errors.report("a Hollow device: safe_circuit", who=c.dev.get("id"))
            return False
    return c.empty


def _res_of(vb):
    out = dict(vb.draws or {})
    if vb.gives is not None:
        for r, n in ITEM_RES.get(vb.gives[0], {}).items():
            out[r] = out.get(r, 0.0) + n * vb.gives[1]
    return out


def reserve_ok(hive, res, n):
    """May a player's verb take n of a care resource (CONTROLS 3.8 with audit D3's lumen)?  Only while the stock stays
    at or above the hive's care reserve and the hive owes no care debt in it - the economy's word (reserve_ok, else its
    view), else the record's; when nothing says what the reserve is, never."""
    eco = _eco()
    if eco is not None and isinstance(hive.get("eco"), dict):
        f = getattr(eco, "reserve_ok", None)
        if callable(f):
            try:
                return bool(f(hive, res, n))
            except Exception:
                errors.note(("panel-eco", "reserve_ok"), "[hollow] panel: economy.reserve_ok failed: refused")
                return False
    v = None
    if eco is not None and callable(getattr(eco, "view", None)) and isinstance(hive.get("eco"), dict):
        try:
            v = eco.view(hive)
        except Exception:
            v = None
    if not isinstance(v, dict):
        v = hive.get("eco") if isinstance(hive.get("eco"), dict) else None
    if v is None:
        return False
    stock = _walk(v, ("stock", res))
    if res == "lumen" and stock is None:
        stock = _stock(hive, "lumen")
    reserve = _walk(v, ("reserve", res))
    debt = _walk(v, ("debt", res))
    if not _fin(stock) or not _fin(reserve):
        return False
    if _fin(debt) and debt > 0:
        return False
    return float(stock) - float(n) >= float(reserve) - 1e-9


def why_not(c, vb, place=None):
    """Why a verb is not offered on this place now (None: it is) - the framework's rules, then the kind's `when`."""
    dev = c.dev
    if vb.on in ("slot", "pair") and not c.nid:
        return T.WHY["empty_place"]
    if dev.get("broken") and vb.cls not in ("loot", "release"):
        return T.WHY["broken"]
    if vb.trap and not c.empty:
        return T.WHY["trap"]
    if vb.needs == "empty" and not c.empty:
        return T.WHY["occupied"]
    if vb.needs == "safe_circuit" and not _safe_circuit(c):
        return T.WHY["circuit"]
    if vb.world and c.n is None:
        return T.WHY["far"]
    if vb.opens is not None:
        lk = c.C.locks.get(vb.opens)
        if lk is not None and lock_state(c, lk)["st"] == "open":
            return T.WHY["lock_open"]
    for r, n in _res_of(vb).items():
        if r in CARE_RESERVE and not reserve_ok(c.hive, r, n):
            return T.WHY["reserve"]
    if vb.cap_gh is not None and c.D is not None:
        if _cap_used(c, vb) >= vb.cap_gh:
            return T.WHY["cap"]
    if vb.when is not None:
        return _pred_why(vb.when, c, "verb %s" % vb.v)
    return None


def _cd_left(c, vb, place):
    if c.D is None or not vb.cd:
        return 0.0
    until = _rt(c.D).cd.get((c.dev.get("id"), vb.v, place))
    return max(0.0, float(until) - c.now) if _fin(until) else 0.0


def _cap_used(c, vb):
    dq = _rt(c.D).cap.get((c.dev.get("id"), vb.v))
    if not dq:
        return 0
    while dq and dq[0] < c.now - PM.GAME_HOUR:
        dq.popleft()
    return len(dq)


# ====================================================================== glyph locks (CONTROLS 2.10)
def lock_epoch(dev, lid):
    v = (dev.get("locks") or {}).get(lid, 0)
    return int(v) if isinstance(v, int) and not isinstance(v, bool) else 0


def lock_answer(hive, dev, lock, epoch=None, c=None):
    """The lock's pattern from the hive's seed (never stored, never re-rolled): panel_math.lock_pattern; a pins lock's
    is the original rows (the kind's)."""
    ep = lock_epoch(dev, lock.l) if epoch is None else epoch
    if lock.ltype == "pins":
        if c is None:
            return None
        f = lock.pins if callable(lock.pins) else None
        try:
            if f is not None:
                return f(c)
            return c.k.pins(c.H, c.hive, c.dev, lock.l)
        except Exception:
            errors.report("a Hollow device: a pins lock's rows", who=dev.get("id"))
            return None
    return PM.lock_pattern(hive.get("seed", 0), str(dev.get("id")), lock.l, ep, lock.ltype, lock.n, lock.k)


def _lockrt(D, dev, lid, epoch):
    if D is None:
        return None
    lr = D.lockrt
    key = (dev.get("id"), lid)
    r = lr.get(key)
    if not isinstance(r, dict) or r.get("ep") != epoch:
        r = lr[key] = {"ep": epoch, "tries": 0, "until": 0.0, "open": False}
    return r


def lock_state(c, lk):
    """The lock widget's value: {st: shut / open / out, tries, until (real s left), clue, t0}."""
    ep = lock_epoch(c.dev, lk.l)
    r = _lockrt(c.D, c.dev, lk.l, ep)
    left = 0.0
    if r is not None:
        if r["until"] > c.rt:
            left = r["until"] - c.rt
        elif r["tries"] >= lk.tries:
            r["tries"] = 0
    st = "out" if left > 0 else ("open" if r is not None and r["open"] else "shut")
    pat = lock_answer(c.hive, c.dev, lk, ep, c)
    v = {"st": st, "tries": r["tries"] if r is not None else 0, "until": q(left, 1), "clue": q(pat, 3), "t0": None}
    if lk.ltype == "timing":
        v["t0"] = q(pat, 3)
    return v


def clue_st(H, hive, dev):
    """{lock id: clue} for the tile's st.clue (integration N-7): what the device in the world draws, the same as the
    panel's (the composite's three indices, the pulse order, the timing origin, the drum's rows, the align targets)."""
    try:
        k, C = kind_of(dev, H, hive)
    except KeyError:
        return {}
    if not C.locks:
        return {}
    c = Ctx(H, hive, dev, k, C, 0 if C.holds else None, None)
    return {lid: q(lock_answer(hive, dev, lk, None, c), 3) for lid, lk in C.locks.items()}


def ensure_clues(H, hive, dev):
    """Write the clues into the device's published state (st.clue) when they differ; True when they did."""
    cl = clue_st(H, hive, dev)
    if not cl:
        return False
    st = dev.get("st")
    if not isinstance(st, dict):
        st = dev["st"] = {}
    if st.get("clue") != cl:
        st["clue"] = cl
        return True
    return False


def rekey(H, hive, dev, lid):
    """The hive re-keys a forced lock (CONTROLS 2.10, 3.9): epoch + 1 - a new pattern, a new clue - its tries and its
    open state gone with the old epoch."""
    locks = dev.get("locks")
    if not isinstance(locks, dict):
        locks = dev["locks"] = {}
    locks[lid] = lock_epoch(dev, lid) + 1
    try:
        if ensure_clues(H, hive, dev):
            H.devices.touch(dev, now=True)
    except Exception:
        errors.report("a Hollow device: a re-keyed lock's clue", who=dev.get("id"))
    return locks[lid]


# ====================================================================== the legacy adapter (CONTROLS 2.16)
def _legacy_when(k, a):
    def when(c):
        try:
            acts = k.actions(c.H, c.hive, c.dev, getattr(c.player, "id", None)) or []
        except Exception:
            return T.RESULT["precondition"]
        for x in acts:
            if isinstance(x, dict) and x.get("a") == a:
                return None if x.get("enabled", True) is not False else (str(x.get("why") or T.WHY["not_yet"]))[:TIP_MAX]
        return T.WHY["not_yet"]
    return when


def _legacy_do(k, a):
    def do(H, hive, dev, slot, arg, by, conn):
        D = H.devices
        mark = D._act_mark(dev) if hasattr(D, "_act_mark") else None
        ok = False
        try:
            ok = k.act(H, hive, dev, a, None, by, conn)
        finally:
            if mark is not None and hasattr(D, "_act_kept"):
                D._act_kept(k, hive, dev, a, mark)        # (wave 0's guard round a v1 kind's own code, kept)
        return True if ok else False
    return do


def _legacy_rows_st(c):
    st = c.dev.get("st") or {}
    rows = []
    for key in sorted(st, key=str):
        v = st[key]
        if isinstance(v, (dict, list)):
            continue
        rows.append({"k": str(key)[:24], "v": _txt(v, 2) if not isinstance(v, str) else v[:40]})
    return rows[:LIST_MAX]


def _legacy_rows_vit(c):
    if not c.nid:
        return []
    f = getattr(c.k, "vitals", None)
    try:
        d = f(c.H, c.dev, c.slot, c.n, c.sm) if callable(f) else {}
    except Exception:
        d = {}
    rows = []
    for key in sorted(d or {}, key=str):
        v = d[key]
        if isinstance(v, (dict, list)):
            continue
        rows.append({"k": str(key)[:24], "v": _txt(v, 2) if not isinstance(v, str) else v[:40]})
    return rows[:LIST_MAX]


def _legacy_cos(k, fields):
    out = []
    try:
        dflt = {f.get("k"): f.get("value") for f in (k.fields(None, None, {"cfg": {}, "st": {}}) or ())
                if isinstance(f, dict)}
    except Exception:
        dflt = {}
    for f in fields:
        if not isinstance(f, dict) or not isinstance(f.get("k"), str) or f["k"] in LOOKS_KEYS:
            continue
        ty = f.get("type")
        lab = str(f.get("label") or f["k"])[:LABEL_MAX]
        d = dflt.get(f["k"], f.get("value"))
        if ty == "range":
            lo, hi = PM.num(f.get("min"), 0.0), PM.num(f.get("max"), 1.0)
            if hi <= lo:
                continue
            st = PM.num(f.get("step"), 0.05)
            d = PM.clamp(PM.num(d, lo), lo, hi)
            out.append(Cos(f["k"], "range", lab, PM.round_d(d, PM.cos_dec({"step": st})), lo=lo, hi=hi, step=st))
        elif ty == "check":
            out.append(Cos(f["k"], "check", lab, bool(d)))
        elif ty == "color":
            out.append(Cos(f["k"], "color", lab, d.lower() if isinstance(d, str) and PM._is_color(d) else "#5dff8a"))
    return out


def legacy_controls(k, H=None, hive=None, dev=None):
    """A v2 table for a kind without one, from its v1 hooks (CONTROLS 2.16): the header (state, power, who); Held: the
    vitals, its vitals() as readings, free for the focused place (confirm by a second click); Machine: its st as
    readings (keys sorted, numbers to 2 decimals); Tamper: every other action its actions() offers, with the class wave
    0 declared; Looks: its fields() as cosmetics, beside LOOKS_COMMON.  It never invents a verb: only what actions()
    offers and Kind.verbs declares a player's.  Cached per (actions, fields)."""
    kind = getattr(k, "kind", "?")
    classes = dict(getattr(k, "verbs", None) or {})
    viewer = None
    try:
        viewer = H.s.player.id if H is not None else None
    except Exception:
        pass
    try:
        acts = k.actions(H, hive, dev, viewer) or [] if dev is not None else []
    except Exception:
        acts = []
    keep = []
    for x in acts:
        if isinstance(x, dict) and isinstance(x.get("a"), str) and x["a"] != "free" and \
                classes.get(x["a"]) in VERB_CLASSES and classes.get(x["a"]) not in ("info", "cosmetic") and \
                _NAME.match(x["a"]) and x["a"] not in FRAMEWORK and x["a"] not in [y[0] for y in keep]:
            keep.append((x["a"], str(x.get("label") or x["a"])[:LABEL_MAX], classes[x["a"]]))
    try:
        fields = k.fields(H, hive, dev) or [] if dev is not None else []
    except Exception:
        fields = []
    fkey = tuple((f.get("k"), f.get("type"), str(f.get("label")), f.get("min"), f.get("max"), f.get("step"))
                 for f in fields if isinstance(f, dict))
    key = (tuple(keep), fkey)
    cache = k.__dict__.setdefault("_pv2_legacy", {})
    C = cache.get(key)
    if C is not None:
        return C
    holds = bool(getattr(k, "holds", True)) and int(getattr(k, "slots", 1) or 0) > 0
    verbs = [Verb(a, cls, on="device", label=lab, when=_legacy_when(k, a), do=_legacy_do(k, a),
                  confirm="arm" if cls == "release" else "none") for a, lab, cls in keep]
    tabs = {"machine": [Wd.list("legacy.st", T.LABELS["legacy.st"], cols=(("k", T.LABELS["legacy.k"]),
                                                                          ("v", T.LABELS["legacy.v"])),
                                src=_legacy_rows_st, scope="device")],
            "tamper": [Wd.button(a) for a, _l, _c in keep]}
    if holds:
        tabs["held"] = [Wd.list("legacy.vit", T.LABELS["legacy.vit"], cols=(("k", T.LABELS["legacy.k"]),
                                                                             ("v", T.LABELS["legacy.v"])),
                                src=_legacy_rows_vit, scope="slot")]
    t = Controls(tabs=tabs, verbs=verbs, cos=_legacy_cos(k, fields))
    C = _compile(type(k), t, kind, holds, legacy=True)
    for v, c in classes.items():
        C.classes.setdefault(v, c)
    cache.clear()                                  # (one shape at a time: the cache never grows)
    cache[key] = C
    return C
