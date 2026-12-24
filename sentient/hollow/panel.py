"""The device panel v2's engine (CONTROLS 2-3 and 6.1; integration 3.4, P-3, F-5, F-6, F-8, F-14; audit F1(1), F3, F4,
D3 and 2 #4): a library the device framework routes the panel messages to (devices.py, WP-21), tested on stand-ins
first (tests/test_hollow_panel.py).

What it is made of:

* **Declarations** each kind writes its controls in (CONTROLS 3.2): Wd (widget builders: 30 types), Dial (a one-way
  dial), Verb (a player's verb with its safety class, precondition, effect, hold, cooldown, items, alarm), Step and
  Seq (sequences are state, not counters), Lock (five glyph-lock types with deterministic patterns), Cos (a cosmetic
  field), Alarm, ArgSpec, and Controls (the table).  compile_controls(cls) checks a table at registration (ids, classes,
  steps, dial limits, every string's length, the light rule, a way out for every holding kind) - a bad table is a
  ValueError naming the kind - and derives the kind's verb classes (wave 0's Kind.verbs) and effect keys
  (Kind.effects).  The kind's KindSpec row is never written: it declares the same verbs and effects itself, and the
  per-kind gate (tests/test_hollow_panel_kind.py) fails a row that says less or other than its table.  A kind without
  a table gets one from its v1 hooks (the legacy adapter, CONTROLS 2.16), so there is one renderer for every kind.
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
CHIPS_MAX = 12                 # the choices of one row of chips
CHOICES_MAX = 64               # the choices a verb accepts (more than twelve: keys of the kind's own, one a choice)
LIST_MAX = 12
LOG_MAX = 16
SPEC_MAX = 16384              # bytes of the largest spec (CONTROLS 2.6)
LIVE_MAX = 1536               # bytes of a live message (every one of the 33 factory kinds, all places taken, is under it: 1510 at most)
VALUES_MS = 0.3               # ms of CPU a pass over an open panel's values may take, twice a second (values_budget) ...
VALUES_PLACES = 4             # ... for a kind of up to so many places
VALUES_MS_PLACE = 0.02        # and for each further one: the slot map reads every woman (0.013 ms each measured, 10 places) and the
#                               kind's vals() runs once a place
HOLD_MIN, HOLD_MAX = 0.5, 5.0     # real s of a hold-to-confirm
OVERRIDE_HOLD = 3.0
PHRASE_CD = 60.0              # clock s between two phrases (or taps) of one verb at one device (CONTROLS 2.14)
PHRASE_CAP = 6                # phrases (or taps) of one verb at one device a game hour (CONTROLS 2.14)
OV_OPEN_HOLD, OV_PUSH_HOLD = 1.0, 3.0
FUSE_S = 5.0                  # clock s of the overload's fuse
OV_FOUND = 0.05               # an open governor housing found by the hive's service
OVERLOAD_ALARM = 0.15
OVERRIDE_ALARM = 0.05
MASS_ALARM = 0.10             # each woman after the first of a mass release (CONTROLS 3.7: 0.35 + 0.10 (n - 1))
HELD_BOUND = 0.5 * PM.GAME_HOUR   # F3: at end_t + this with no move the restraints open (the framework's bound)
LOCK_TRIES, LOCK_OUT_S = 3, 30.0
LABEL_MAX, TIP_MAX, ID_MAX = 40, 140, 24
VERB_CLASSES = ("info", "care", "sabotage", "release", "loot", "cosmetic")
HIVE_VERB = "hive"
CLASSES = VERB_CLASSES + (HIVE_VERB,)
FRAMEWORK = {"dial": "care", "override": "release", "ov_open": "sabotage", "ov_push": "sabotage"}
FRAMEWORK_EFFECTS = {"override": "stop", "ov_open": "(step)", "ov_push": "break"}
# Wave 0's rule (devices.register: a verb named for harm - devices.HARM_WORDS, the whole name or any word of it - is
# never a player's) holds for every class.  CONTROLS' own tables name five device parts with those words, each only in
# the classes below (checked against controls.json: lock, clamp, seal1/seal2 release; seal, drain, bleed sabotage):
PART_WORDS = {"lock": ("release",), "clamp": ("release",), "seal": ("release", "sabotage"), "drain": ("sabotage",),
              "bleed": ("sabotage",)}
# ... and the hive's own levers (CONTROLS 3.1 and its R7 list) are never a player's verb, whatever their class
HIVE_LEVERS = ("restart", "unjam", "retune", "rekey", "rebalance", "rethread", "unbind", "regrow", "refill", "resume",
               "start")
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
         "readout", "list", "lamp", "dial", "button", "chips", "toggle", "phrases", "seq", "lock", "tray", "find", "face", "bones",
         "pins", "strip", "series", "ring", "note")
LAYOUTS = ("ring6", "row3", "row4", "row6", "strip4", "tier10", "series8", "rows2x4", "pair")
WAVES = ("breath", "beat", "tremor", "sine")
# what a bones diagram may draw (CONTROLS 2.4: "limb bones and the skull only: never the torso, never an outline"):
# an allow-list - the body's limb parts (life/body.py), whole limbs, and the skull
BONE_PARTS = ("skull", "head", "l_arm", "r_arm", "l_leg", "r_leg", "l_upper_arm", "r_upper_arm", "l_forearm",
              "r_forearm", "l_hand", "r_hand", "l_thigh", "r_thigh", "l_shin", "r_shin", "l_foot", "r_foot")
VEINS = ("haem", "plasma", "silk", "ichor", "heat", "sap", "water", "pneuma", "nerve", "power", "torque", "calm")
VIT_DEFAULT = ("hr", "bp", "spo2", "temp", "pain", "stress", "con")
CONFIRMS = ("none", "arm", "hold")
SOUND_WORDS = ("volume", "sound", "loudness", "hum", "peal", "beat", "noise")
PULSE_MAX = 2.0               # Hz: no cosmetic pulses faster (the light rule)
MONOTONE = {}                 # (kind, verb) -> acts the monitor undid (CONTROLS 3.10; the tests fail on any)
UNMEASURED = "unmeasured"     # exposure's mark of a measurement the kind could not make (its exposure() raised or gave
                              # no dict): math.inf, so the monitor fails closed - never "nothing measured, nothing rose"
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
        r = PM.round_d(v, dec)                         # (Infinity and NaN come back as they are)
        return r if math.isfinite(r) else None
    if isinstance(v, (list, tuple)):
        return [q(x, dec) for x in v][:256]
    if isinstance(v, dict):
        return {str(k): q(x, dec) for k, x in list(v.items())[:128]}
    return None


def values_budget(places):
    """Milliseconds of CPU one pass over an open panel of a kind of so many places may take (the suites hold it)."""
    return VALUES_MS + VALUES_MS_PLACE * max(0, int(places or 0) - VALUES_PLACES)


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
    def chips(a, label=None, w=None, tip=None, confirm=None, labels=None):
        """A row of choices for a verb whose argument the player picks live (ArgSpec.pick, num, keys, needs="food"; two
        rows for a pair, labels=(first, second)): each chip sends the verb with its value."""
        return _w(w or "a." + a, "chips", label, None, tip, None, None, a=a, confirm=confirm,
                  labels=list(labels) if labels else None, _ref=("verb", a))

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
    time unchanged.  effect: what turning it does, in words - the line the player reads when it has turned (a kind's
    klines DONE[(kind, "dial")] wins)."""

    def __init__(self, p, label, unit="", hive=1.0, lim=0.0, step=0.05, dir=-1, on="device", apply="plain", dec=None,
                 effect="", when=None, tip=None):
        self.p, self.label, self.unit, self.hive, self.lim, self.step = p, label, unit, hive, lim, step
        self.dir, self.on, self.apply, self.effect, self.when, self.tip = dir, on, apply, effect, when, tip
        self.dec = PM.cos_dec({"step": step}) if dec is None else dec


class ArgSpec:
    """What an act's argument may be (CONTROLS 3.2): none, num(lo, hi, step, dec), pick(fn: c -> the allowed values,
    computed live), glyphs(n, k), order(n), grid(r, c), align(n), pair(fa, fb).

    A pick's fn (and each of a pair's) answers a list, the first 12 of it shown as chips and offered: a value (a string or
    a whole number), or [value, label], or [value, label, on] - on: it is so now, lit.  A bare value is shown by the name
    of the person it is the id of, else as it is written.  A num's chips are its steps (12 at most, evenly over them)."""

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
    """What a kind's do_<verb> may answer: done (code "ok", its own text if given), with items it hands over ([{"k": item,
    "n": count}] or whole item records; a verb of any class: they go into the pack once the monitor has passed the act,
    and a pack without room refuses the whole act).  changed=False: nothing changed - its text is the answer, and nothing
    is used up, logged or waited for."""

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
    source of the h.state lamp's key; variant: refused (a device's variants are tabs=f(var)); slotmap: {"layout", "fields": [(k, label, fmt, src)], "names"}; states: lamp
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
    if head == "line" and dot:
        line, _, at = rest.partition("@")
        if not _NAME.match(line) or at not in ("", "deck"):
            _fail(kind, where, "line.%s: a line, then only @deck" % rest)
        return lambda c: _line(c, line, bool(at))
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
        self._all = None
        self._args = {}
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
        if self._all is None:
            return Ctx(self.H, self.hive, self.dev, self.k, self.C, slot, self.D, self.by, self.conn)
        c = self._all.get(slot)
        if c is None:
            c = self._all[slot] = Ctx(self.H, self.hive, self.dev, self.k, self.C, slot, self.D, self.by, self.conn)
            c._all = self._all
        return c

    def shared(self):
        """One context a place for a whole reading of the device (a pass of its values and offers): the kind's vals()
        run once a place, whatever its predicates read.  Never where something acts between two reads: an act has its
        own contexts, made after it."""
        self._all = {self.slot: self}
        return self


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
        self.keyed = set()                             # (verbs with keys of the kind's own, one a choice)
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


def _name_words(v):
    """The words of a verb name, split as wave 0's devices.harm_word splits them (draw_more, turnOn, seal1 -> seal)."""
    spaced = "".join((" " + ch) if ch.isupper() and i and v[i - 1].islower() else ch for i, ch in enumerate(v)).lower()
    return [w for w in "".join(ch if ch.isalpha() else " " for ch in spaced).split() if w]


def harm_name(v, cls):
    """Is `v` named for harm as a player's verb of class `cls` (wave 0's rule for every class, CONTROLS 3.1)?  True
    when the name is, or holds as a word, one of the hive's levers (HIVE_LEVERS), or when devices.harm_word flags it
    for any word but the device parts CONTROLS names in that class (PART_WORDS) - "lock" opens a release, "lock_more"
    and a sabotage "lock" do not pass.  True for anything that is not a name (fails closed); WP-21's register() demotes
    a table's verbs by this, never by the bare harm_word (which would take CONTROLS' own clamp and drain)."""
    if not isinstance(v, str) or not v.strip():
        return True
    whole = v.strip().lower()
    words = _name_words(v)
    if whole in HIVE_LEVERS or any(w in HIVE_LEVERS for w in words):
        return True
    DV = _dv()
    if not DV.harm_word(v):
        return False
    harm = {w for w in words if w in DV.HARM_WORDS} | ({whole} if whole in DV.HARM_WORDS else set())
    if not harm:
        return True                                    # (wave 0 calls it harm and no word says why: fail closed)
    return any(cls not in PART_WORDS.get(w, ()) for w in harm)


def _framework_verb(v, label=None, on="device", **kw):
    return Verb(v, FRAMEWORK.get(v, "release"), on=on, label=label, **kw)


def compile_controls(cls, write_spec=None):
    """Check a kind's `controls` table and derive what the framework reads (CONTROLS 3.2): cls.verbs (wave 0's class
    map: every declared verb, "dial" with dials, "override" and the overload's two when opted in, the hive's own as
    "hive"), cls.effects (verb -> integration 3.9's key), cls.procedure, and the compiled table (cls._pv2) with its
    structure built once for the kind's places.  The KindSpec row stays what its file says: who wants a live kind's verbs
    and effects asks the kind (cls.verbs, cls.effects), and a verb the row does name has the class its table gives it.
    A bad table raises TableError (a ValueError) naming the kind and the field.  (write_spec: read no more; the row was
    once written over, and the registry's dump then differed from its file.)"""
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
    return C


def _compile(cls, t, kind, holds, legacy=False):
    C = Compiled(kind, cls, t, legacy=legacy)
    C.holds = holds
    slots = int(getattr(cls, "slots", 1) or 0)
    if t.variant is not None:
        _fail(kind, "variant", "nothing reads it: give tabs= a function of the variant (tabs=lambda var: {...}), and the "
              "device its dev['var']")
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
        if vb.cls == "info":
            _fail(kind, where, "looking is no act (CONTROLS 0): no info verb - show the value in a widget (Wd.readout, "
                  "meter, list, note, ...)")
        if vb.cls == "cosmetic":
            _fail(kind, where, "looks are no act (CONTROLS 0): no cosmetic verb - declare the setting in cos=[Cos(...)], "
                  "its ready-made sets in presets=, the common ones' defaults in looks=")
        if vb.take is not None:
            _fail(kind, where + ".take", "nothing reads it: name what a loot verb hands over with gives=(item, n), with "
                  "effect='take:<item>:<n>', 'take:tray' or 'take:hoard', or with Done(items=[...]) from its do_")
        try:
            named = harm_name(vb.v, vb.cls)
        except Exception:
            named = True
        if named:
            _fail(kind, where, "a %s verb named for harm or for one of the hive's levers (devices.HARM_WORDS, "
                  "CONTROLS 3.1): never a player's verb - only the device's lock, clamp and seal (release) and its "
                  "seal, drain and bleed (sabotage) may be named so" % vb.cls)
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
            # CONTROLS 2.14's limits for every phrase and tap, a table may only be stricter: 60 clock s at the device
            # (whichever place: _cd_key), at most 6 a game hour
            vb.cd = max(vb.cd, PHRASE_CD)
            vb.cap_gh = PHRASE_CAP if vb.cap_gh is None else min(vb.cap_gh, PHRASE_CAP)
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
        if vb.effect == "break" and vb.needs not in ("empty", "safe_circuit"):
            _fail(kind, where + ".needs", "a break only with the device empty or her circuit safe: needs='empty' or "
                  "'safe_circuit' (CONTROLS 3.5, integration 3.9)")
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
        if vb.do is None and vb.fx is None and vb.effect is None and vb.gives is None and vb.opens is None \
                and vb.draws is None:
            _fail(kind, where, "no effect: give it do (or a do_%s method), fx, effect, gives or draws" % vb.v)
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
        if d.effect:
            _str(kind, where + ".effect", d.effect, TIP_MAX - 1)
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
        C.verbs["override"] = _framework_verb("override", t.override, on="slot", hold=OVERRIDE_HOLD, confirm="hold")
        # (no noise from its down: CONTROLS 2.8's noisy holds are a crown's prising and the overload's push - the
        # override's clatter is raised once, by _do_override, when the restraints spring)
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
                if _chooses(C.verbs[st.v]):
                    _fail(kind, "seq %s" % sq.s, "the step %r takes an argument the player chooses, and a step has no "
                          "chips: give the choice a verb of its own before it" % (st.v,))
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
            if lk.on == "slot" and sv.on != "slot":
                _fail(kind, where + ".sigil", "a lock per place is opened at its place: its sigil's verb on='slot'")
            sv.opens = lk.l
        if vb.on != lk.on and vb.on != "device":
            _fail(kind, where, "the lock and its verb act on the same place")
        C.locks[lk.l] = lk
        C.lock_by_verb[lk.verb] = lk
    for vb in C.verbs.values():
        if vb.opens is not None and vb.opens not in C.locks:
            _fail(kind, "verb %s.opens" % vb.v, "no lock %r" % vb.opens)
    # I-OUT, statically (CONTROLS 3.7): free with no precondition, or the last step of a release sequence on her
    # place, or an override - a way out for every occupied place; and no step of her way out that can never be ready
    # while she is held (verdict 6: it needs the device empty, it is a trap stop - an empty carrier only - or it needs a
    # safe circuit the kind has no word on: _safe_circuit's default is the device empty)
    if holds:
        fr = C.verbs["free"]
        hook = callable(getattr(cls, "safe_circuit", None))

        def dead(vb):
            if vb.needs == "empty":
                return "needs the device empty"
            if vb.trap:
                return "is a trap stop, offered only on an empty carrier"
            if vb.needs == "safe_circuit" and not hook:
                return "needs a safe circuit the kind has no safe_circuit to vouch for while she is in it"
            return None
        if dead(fr):
            _fail(kind, "verb free", "her free %s - never offered while she is held: no way out (I-OUT)" % dead(fr))
        for sq in C.seqs.values():
            if sq.cls != "release" or sq.on != "slot":
                continue
            for i, st in enumerate(sq.steps):
                vb = C.verbs.get(st.v) if not st.auto else None
                if vb is not None and dead(vb):
                    _fail(kind, "seq %s step %d" % (sq.s, i + 1), "a step of her release (%s) that %s - never ready "
                          "while she is held: a dead end (I-OUT)" % (st.v, dead(vb)))
        if not (fr.when is None or C.override is not None or any(
                sq.cls == "release" and sq.on == "slot" and not sq.steps[-1].auto and sq.steps[-1].v == "free"
                for sq in C.seqs.values())):
            _fail(kind, "verb free", "no way out: free has a precondition, but no release sequence ends in it and "
                  "there is no override (I-OUT)")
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
    for vb in C.verbs.values():
        if vb.arg is not None and vb.arg.kind in ("glyphs", "order", "grid", "align") and vb.v not in C.lock_by_verb:
            _fail(kind, "verb %s.arg" % vb.v, "an answer of kind %s is a lock's, and no lock has this verb" % vb.arg.kind)
    # --- toll, vitals, lamps
    if kind in PM.IN:
        C.toll_kind = kind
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
            elif src is None and name in ("temp", "energy", "thirst", "hunger"):
                # (her body's: a kind's own reading of that name - the bath's temperature - is not hers)
                C.toll_src[name] = (lambda nm: (lambda c: _vital(c, nm)))(name)
            elif src is None:
                C.toll_src[name] = (lambda nm: (lambda c: c.v[nm]))(name)
            else:
                C.toll_src[name] = compile_src(src, C, kind, "toll.%s" % name)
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


def _scope_of(src, C=None):
    """A widget's scope from its source: her place's own values (s., med., vit., ah., ledger., an on-slot dial's p.)
    show the focused place; anything else the device."""
    if isinstance(src, str):
        h, _, rest = src.partition(".")
        if h in ("s", "med", "vit", "ah", "ledger"):
            return "slot"
        if h == "p" and C is not None and getattr(C.dials.get(rest), "on", None) == "slot":
            return "slot"
        if h.startswith("pm:") and any(_scope_of(a.strip(), C) == "slot" for a in re.split(r"[(),]", src[3:]) if a.strip()):
            return "slot"
    if isinstance(src, dict) and any(_scope_of(x, C) == "slot" for x in src.values()):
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
        scope = w.get("scope") or _scope_of(src, self.C)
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
                if part not in BONE_PARTS:
                    self.fail(where, "a bones diagram draws limb bones and the skull only (never the torso): %r is "
                              "none of %s" % (part, ", ".join(BONE_PARTS)))

    # --- declared things as widgets
    def verbw(self, vb, tab, w=None):
        w = w or {}
        ty = w.get("type") or ("phrases" if vb.fx in ("phrase", "tap") else "button")
        if ty == "button" and w.get("arg") is None and _chooses(vb):
            ty = "chips"                               # (a plain key would send no argument, and be refused every time)
        if ty == "chips" and not _chooses(vb):
            self.fail("widget %s" % (w.get("w") or "a." + vb.v), "chips choose an argument: %r takes none that is chosen" % vb.v)
        if ty == "toggle" and _chooses(vb):
            self.fail("widget %s" % (w.get("w") or "a." + vb.v), "a latch sends no argument: Wd.chips(%r)" % vb.v)
        if ty in ("toggle", "phrases", "tray") and vb.hold:
            self.fail("widget %s" % (w.get("w") or "a." + vb.v), "a %s is not held: %r needs a key (Wd.button) or no "
                      "hold" % (ty, vb.v))
        if ty == "button" and w.get("hold") and float(w["hold"]) != float(vb.hold or 0.0):
            self.fail("widget %s" % (w.get("w") or "a." + vb.v), "the hold is the verb's own: Verb(%r, hold=...)" % vb.v)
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
                self.C.keyed.add(vb.v)
        elif ty == "chips":
            out["confirm"], out["hold"] = w.get("confirm") or vb.confirm, float(vb.hold or 0.0)
            if vb.arg is not None and vb.arg.kind == "pair":
                out["two"] = [str(x) for x in (w.get("labels") or ("Which", "Where"))][:2]
                for x in out["two"]:
                    _str(self.kind, "widget %s.labels" % wid, x)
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
        if lk.ltype != "align":                        # (its wrong answers before it seizes; an align lock never does)
            out["tries"] = int(lk.tries)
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
    if vb.opens is not None and vb.opens in C.locks:
        return C.locks[vb.opens].tab or "tamper"          # (a sigil's way past a lock sits beside the lock)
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
            _fail(C.kind, "tabs", "%r is no tab of the kind's own (held, machine, hive, tamper, find): put what belongs "
                  "together into a Wd.section of one of them" % (tid,))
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
    occ = [o for o in (dev.get("occ") or ()) if o]
    eco = _eco()                                        # (an empty loom rests with its tile off: idle, never halted)
    if dev.get("on", True) is False or (st.get("on") is False and (occ or eco is None or not eco.usable(dev))):
        return "halted"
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
    return {"v": q(PM.pace(c.C.toll_kind, x), 2), "x": q(x, 3)}


def _calm(row):
    """[lo, hi) of a vitals row's readings that are nothing to speak of (its bands of tone 0)."""
    lo, out = -math.inf, None
    for up, tone, _word in PM.BANDS[PM.BAND_ALIAS.get(row, row)]:
        hi = math.inf if up is None else up
        if tone == 0:
            out = (out[0], hi) if out is not None else (lo, hi)
        lo = hi
    return out


_HER_ROWS = tuple((r,) + _calm(r) for r in ("hr", "bp", "spo2", "temp", "blood", "pain", "stress", "energy", "thirst", "hunger"))


def _sleeps(c):
    """Does she sleep: is her mode shown as dozing or dreaming (its hold.m, through the row's hm) with her eyes shut?  By
    the mode, not by its words; a niche's "rest" lies down like a sleeper, with her eyes open."""
    rt = getattr(c.n, "ahold_rt", None) or {}
    m, sign = rt.get("cm") or c.ah.get("m"), rt.get("mode")
    if sign not in ("doze", "dream") and (sign or not m):
        return False                                   # (nearly everybody, every push: asked first, and cheaply)
    try:
        from . import captive_mind as CM
        kd = c.ah.get("kind") or c.C.kind
        sign = sign or CM._hm(kd, m)
        if sign not in ("doze", "dream"):
            return False
        return CM._spec(kd, m if m and CM._hm(kd, m) == sign else sign)[3] <= 0.05
    except Exception:
        return False


def _her_tone(c):
    """The tone of a place's card: how SHE is, not how hard the machine works.  3 (critical) only where the vital floor
    is at work on her or a vital is past its hard mark; past a soft one 2; else the worst of her readings, at most 2;
    4 (asleep) when she sleeps and nothing worse than tired, thirsty or the like is the matter (the tired are the ones
    who sleep).  Out of the world nobody reads her: 0."""
    if _failing(c):
        return 3
    n = c.n
    if n is None:
        return 0
    try:
        lvl = _dv().vital_level(n.body)[0]
    except Exception:
        lvl = 0
    if lvl:
        return 3 if lvl == 2 else 2
    tone, b = 0, n.body
    try:
        now = (b.hr, b.sys_bp, b.spo2, b.temp, b.blood / max(1.0, b.blood_max), b.pain, getattr(n.mind, "stress", 0.0), b.energy,
               b.thirst, b.hunger)                     # (_vital's readings, _HER_ROWS' order: every place, every push)
    except Exception:
        now = ()
    for (r, lo, hi), v in zip(_HER_ROWS, now):
        if not lo <= v < hi:
            w = PM.band(r, v)
            tone = max(tone, min(2, w[0])) if w is not None else tone
    return 4 if tone <= 1 and _sleeps(c) else tone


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
        tone = _her_tone(ci)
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
    if why is None and e.wd.get("arg") is not None and vb.arg is not None and vb.v not in C.lock_by_verb \
            and not arg_check(_args_now(cp, vb), e.wd["arg"])[0]:
        why = T.WHY["choice_gone"]                     # (a key of the kind's own, and its choice is none now)
    out = {"en": why is None, "why": why, "cd": q(_cd_left(cp, vb, place), 0)}
    if ty == "chips":
        two = vb.arg is not None and vb.arg.kind == "pair"
        out["c"] = choices(cp, vb, 0, quiet=why is not None)
        if two:
            out["c2"] = choices(cp, vb, 1, quiet=why is not None)
        if why is None and not (out["c"] and (out["c2"] if two else True)):
            out["en"], out["why"] = False, T.NEED["food"] if vb.needs == "food" else T.WHY["no_choice"]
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
    c = Ctx(H, hive, dev, k, C, focus, D).shared()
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
LEDGER_FX = ("line_zero", "nerve_zero", "stock_spoil", "stale", "lockout", "false_sum", "freeze", "shift_cut")


def _no_ledger(hive, key):
    """Is `key` an effect on the hive's ledger, in a hive that keeps none (a v1 hive)?"""
    if not isinstance(key, str) or key.split(":")[0] not in LEDGER_FX:
        return False
    f = getattr(_eco(), "is_v2", None)
    return callable(f) and not f(hive)


def _safe_circuit(c):
    f = getattr(c.k, "safe_circuit", None)
    if callable(f):
        try:
            return bool(f(c.H, c.hive, c.dev))
        except Exception:
            errors.report("a Hollow device: safe_circuit", who=c.dev.get("id"))
            return False
    return c.empty


def _take_of(key):
    """(item, n) of an effect key take:<item>:<n> (integration 3.6, 3.9; "n", every unit ready, counts as at least
    one), else None."""
    p = key.split(":") if isinstance(key, str) else ()
    if len(p) != 3 or p[0] != "take":
        return None
    if p[2] == "n":
        return p[1], 1
    try:
        return p[1], max(1, int(p[2]))
    except ValueError:
        return None


def _res_of(vb):
    """What a verb takes from the hive's care stocks: its draws, and the stock behind the item it gives - by gives= or
    by its effect key take:<item>:<n> alone (verdict 7: both name the item; the larger counts)."""
    out = dict(vb.draws or {})
    takes = {}
    for it in (tuple(vb.gives) if vb.gives is not None else None, _take_of(vb.effect)):
        if it is not None:
            takes[it[0]] = max(takes.get(it[0], 0), it[1])
    for item, n in takes.items():
        for r, x in ITEM_RES.get(item, {}).items():
            out[r] = out.get(r, 0.0) + x * n
    return out


def reserve_ok(hive, res, n):
    """May a player's verb take n of a care resource (CONTROLS 3.8 with audit D3's lumen)?  Only while the stock stays
    at or above the hive's care reserve and the hive owes no care debt in it - the economy's word (reserve_ok, else its
    view), else the record's; when nothing says what the reserve is, never."""
    eco = _eco()
    if eco is not None:
        f = getattr(eco, "reserve_ok", None)
        if callable(f):
            try:
                return bool(f(hive, res, n))
            except Exception:
                errors.note(("panel-eco", "reserve_ok"), "[hollow] panel: economy.reserve_ok failed: refused")
                return False
        so, ro = getattr(eco, "stock_of", None), getattr(eco, "reserve_of", None)
        if callable(so) and callable(ro) and isinstance(hive.get("eco"), dict):
            try:
                debt = _walk(hive.get("eco"), ("debt", res))
                if _fin(debt) and debt > 0:
                    return False
                return float(so(hive, res)) - float(n) >= float(ro(hive, res)) - 1e-9
            except Exception:
                errors.note(("panel-eco", "reserve_of"), "[hollow] panel: economy.reserve_of failed: refused")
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
        if lk is not None and _lock_is(c, lk)[0] == "open":
            return T.WHY["lock_open"]
    if vb.do is None and vb.fx in (None, "none") and vb.opens is None and _no_ledger(c.hive, vb.effect):
        return T.WHY["no_ledger"]                      # (its ledger effect is all it is: nothing would happen)
    for r, n in _res_of(vb).items():
        if r in CARE_RESERVE and not reserve_ok(c.hive, r, n):
            return T.WHY["reserve"]
    if vb.cap_gh is not None and c.D is not None:
        if _cap_used(c, vb) >= vb.cap_gh:
            return T.WHY["cap"]
    if vb.when is not None:
        return _pred_why(vb.when, c, "verb %s" % vb.v)
    return None


def _cd_key(dev, vb, place):
    """A cooldown's key (CONTROLS 3.2: per device and place; a phrase or a tap per device - 2.14 - so the women of
    one device are not spoken to one after another in the same second)."""
    return (dev.get("id"), vb.v, None if vb.fx in ("phrase", "tap") else place)


def _cd_left(c, vb, place):
    if c.D is None or not vb.cd:
        return 0.0
    until = _rt(c.D).cd.get(_cd_key(c.dev, vb, place))
    return max(0.0, float(until) - c.now) if _fin(until) else 0.0


def _cap_used(c, vb):
    dq = _rt(c.D).cap.get((c.dev.get("id"), vb.v))
    if not dq:
        return 0
    while dq and dq[0] < c.now - PM.GAME_HOUR:
        dq.popleft()
    return len(dq)


# ====================================================================== glyph locks (CONTROLS 2.10)
def lock_key(lock, place=None):
    """What a lock is kept by - its epoch, its tries, its open state, its pattern: a device's lock its own id, a lock
    per place (on="slot": ten niches, ten locks - 4.1.3) its id and the place's number, "grille:3"."""
    return "%s:%d" % (lock.l, place if isinstance(place, int) else 0) if lock.on == "slot" else lock.l


def lock_epoch(dev, key):
    """How often the hive has re-keyed a lock (key: lock_key's).  A place's lock without a count of its own has its
    device's: a hive saved when the places of a device shared one lock keeps its count."""
    locks = dev.get("locks") or {}
    v = locks.get(key)
    if v is None and isinstance(key, str) and ":" in key:
        v = locks.get(key.split(":", 1)[0])
    return int(v) if isinstance(v, int) and not isinstance(v, bool) else 0


def lock_answer(hive, dev, lock, epoch=None, c=None, place=None):
    """The lock's pattern from the hive's seed (never stored, never re-rolled): panel_math.lock_pattern; a pins lock's
    is the original rows (the kind's).  A lock per place: `place`'s, else the context's (its focused place), else the
    first."""
    if place is None and c is not None:
        place = c.slot
    key = lock_key(lock, place)
    ep = lock_epoch(dev, key) if epoch is None else epoch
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
    return PM.lock_pattern(hive.get("seed", 0), str(dev.get("id")), key, ep, lock.ltype, lock.n, lock.k)


def _lockrt(D, dev, key, epoch):
    if D is None:
        return None
    lr = D.lockrt
    k2 = (dev.get("id"), key)
    r = lr.get(k2)
    if not isinstance(r, dict) or r.get("ep") != epoch:
        r = lr[k2] = {"ep": epoch, "tries": 0, "until": 0.0, "open": False}
    return r


def _lock_is(c, lk):
    """(shut / open / out, real s left, its runtime record) of a lock at the context's place."""
    key = lock_key(lk, c.slot)
    r = _lockrt(c.D, c.dev, key, lock_epoch(c.dev, key))
    left = 0.0
    if r is not None:
        if r["until"] > c.rt:
            left = r["until"] - c.rt
        elif r["tries"] >= lk.tries:
            r["tries"] = 0
    return "out" if left > 0 else ("open" if r is not None and r["open"] else "shut"), left, r


def lock_open(D, dev, lk, place=None):
    """A lock thrown open without its riddle (a sigil's way past it): open, its tries and its lock-out gone."""
    key = lock_key(lk, place)
    r = _lockrt(D, dev, key, lock_epoch(dev, key))
    if r is not None:
        r["open"], r["tries"], r["until"] = True, 0, 0.0


def lock_is_open(H, dev, lid, place=None):
    """Does a lock stand open now - its riddle solved or a sigil shown, not re-keyed since?  A kind's own reader (a key bar
    that creeps back, a grille that may rise).  lid: the lock's id or a lock_key ("grille:3"); a lock per place by its id
    alone, without `place`: does any stand open."""
    name = str(lid)
    keys = [name]
    if ":" not in name:
        keys += ["%s:%d" % (name, i) for i in ([place] if isinstance(place, int) else range(int(dev.get("slots") or 0)))]
    lr = getattr(getattr(H, "devices", None), "lockrt", None) or {}
    for key in keys:
        r = lr.get((dev.get("id"), key))
        if isinstance(r, dict) and r.get("open") and r.get("ep") == lock_epoch(dev, key):
            return True
    return False


def lock_state(c, lk):
    """The lock widget's value: {st, tries, until (real s left), clue, t0}.  st: shut (its input is offered), open, out
    (locked out), none - shut, but nobody can work it now (a place's lock while nobody is held there, or its verb's own
    `when`): no live control, `why` says why, and at an empty place no clue either (a dash)."""
    if lk.on == "slot" and not c.nid:
        return {"st": "none", "tries": 0, "until": 0.0, "clue": None, "t0": None, "why": T.WHY["empty_place"]}
    st, left, r = _lock_is(c, lk)
    why = None
    if st == "shut":
        why = why_not(c, c.C.verbs[lk.verb], c.slot if lk.on == "slot" else None)
        if why is not None:
            st = "none"
    pat = lock_answer(c.hive, c.dev, lk, None, c)
    v = {"st": st, "tries": r["tries"] if r is not None else 0, "until": q(left, 1), "clue": q(pat, 3), "t0": None}
    if lk.ltype == "timing":
        v["t0"] = q(pat, 3)
    if why is not None:
        v["why"] = why
    return v


def clue_st(H, hive, dev):
    """{lock id: clue} for the tile's st.clue (integration N-7): what the device in the world draws, the same as the
    panel's (the composite's three indices, the pulse order, the timing origin, the drum's rows, the align targets); a
    lock per place has a list, one clue a place."""
    try:
        k, C = kind_of(dev, H, hive)
    except KeyError:
        return {}
    if not C.locks:
        return {}
    c = Ctx(H, hive, dev, k, C, 0 if C.holds else None, None)
    out = {}
    for lid, lk in C.locks.items():
        if lk.on == "slot":                             # (only a pins lock reads the place itself)
            out[lid] = [q(lock_answer(hive, dev, lk, None, c.at(i) if lk.ltype == "pins" else c, i), 3)
                        for i in range(int(dev.get("slots") or 0))]
        else:
            out[lid] = q(lock_answer(hive, dev, lk, None, c), 3)
    return out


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


def rekey(H, hive, dev, lid, place=None):
    """The hive re-keys a lock (CONTROLS 2.10, 3.9): epoch + 1 - a new pattern, a new clue - its tries, its lock-out and
    its open state gone with the old epoch.  When the hive finds it forced (alarm.found), or from the kind's own work()
    as a new round begins (a fresh reel, a mended part): the browsers hear it within a push's time, an open panel shows
    the new clue.  Not from a do_<verb>: a player's own act does not shut the lock he has just opened.
    lid: a lock's id or a lock_key ("grille:3"); a lock per place named by its id alone is re-keyed at `place`, or at
    every place.  The new epoch; None for a lock the kind has not (said once)."""
    try:
        C = kind_of(dev, H, hive)[1]
    except KeyError:
        return None
    name, _, at = str(lid).partition(":")
    lk = C.locks.get(name)
    if lk is None:
        errors.note(("panel-rekey", dev.get("kind"), str(lid)), "[hollow] panel: %s has no lock %r to re-key"
                    % (dev.get("kind"), lid))
        return None
    locks = dev.get("locks")
    if not isinstance(locks, dict):
        locks = dev["locks"] = {}
    if at.isdigit():
        place = int(at)
    if lk.on != "slot":
        keys = [name]
    elif isinstance(place, int):
        keys = [lock_key(lk, place)]
    else:
        keys = [name] + [k for k in locks if k.startswith(name + ":")]
    new = [lock_epoch(dev, k) + 1 for k in keys]
    locks.update(zip(keys, new))
    try:
        if ensure_clues(H, hive, dev):
            H.devices.touch(dev)
    except Exception:
        errors.report("a Hollow device: a re-keyed lock's clue", who=dev.get("id"))
    return new[0]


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
    DV = _dv()
    for x in acts:
        if isinstance(x, dict) and isinstance(x.get("a"), str) and x["a"] != "free" and \
                classes.get(x["a"]) in VERB_CLASSES and classes.get(x["a"]) not in ("info", "cosmetic") and \
                _NAME.match(x["a"]) and x["a"] not in FRAMEWORK and x["a"] not in [y[0] for y in keep] and \
                not DV.harm_word(x["a"]) and not harm_name(x["a"], classes[x["a"]]):
            # (wave 0's rule as register() keeps it for a v1 kind - no device-part names - even for one that came in
            # some other way: a v1 verb named for harm is never offered)
            keep.append((x["a"], str(x.get("label") or x["a"])[:LABEL_MAX], classes[x["a"]]))
    try:
        # (no device - the player's saved presets cleaned at a load: the kind's fields as a blank record reads them, so
        #  a preset's own keys are kept, never dropped for want of a device)
        fields = k.fields(H, hive, dev if dev is not None else {"cfg": {}, "st": {}}) or []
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


# ====================================================================== runtime state on D (integration F-14: not saved)
class _RT:
    """The engine's own runtime dicts beside the ones CONTROLS names on Devices: cooldowns, rate caps, find rates,
    fuses, the live clock."""

    def __init__(self):
        self.cd = {}                # (dev id, verb, place) -> clock time it is offered again
        self.cap = {}               # (dev id, verb) -> deque of clock times it was used (cap_gh)
        self.finds = {}             # id(conn) -> deque of real times
        self.fuses = set()          # dev ids with an overload fuse burning
        self.t_live = -1e9
        self.t_trace = {}           # (dev id, w, place) -> real time of the last sample
        self.log_n = {}             # dev id -> the highest log number taken back with an undone act (never used again)


def _rt(D):
    r = getattr(D, "pv2", None)
    if r is None:
        r = _RT()
        D.pv2 = r
        for name in ("sent", "holding", "traces", "logs", "lockrt", "by_console", "panels", "offers"):
            if not isinstance(getattr(D, name, None), dict):
                setattr(D, name, {})
    return r


def _cell(pos):
    try:
        c = (int(pos[0]), int(pos[1]), int(pos[2]))
        return c if all(abs(v) < 1 << 30 for v in c) else None
    except (TypeError, ValueError, IndexError, KeyError, OverflowError):
        return None


def _alive(p):
    try:
        return bool(p.body.alive)
    except Exception:
        return False


def _near(p, cell, r):
    try:
        return math.dist((cell[0] + 0.5, cell[1] + 0.5, cell[2] + 0.5), tuple(p.pos)) <= r
    except Exception:
        return False


def _at(D, cell):
    """(hive, dev) of an anchor or a console cell (CONTROLS 2.3: D.by_console, LAYOUT's console cells)."""
    try:
        hive, dev = D.at(cell)
    except Exception:
        hive, dev = None, None
    if dev is None:
        did = (getattr(D, "by_console", None) or {}).get(tuple(cell))
        if did is not None:
            try:
                hive, dev = D.get(did)
            except Exception:
                hive, dev = None, None
    return hive, dev


def _rid(v):
    return v if isinstance(v, int) and not isinstance(v, bool) and abs(v) < 2 ** 31 else None


def _send(D, conn, m):
    try:
        D.s.send(conn, m)
    except Exception:
        errors.report("a Hollow device panel: a message to the browser")


def _count_refused(D, k, a, why):
    f = getattr(D, "_refused", None)
    if callable(f):
        f(k, a, why)
        return
    word = (a if isinstance(a, str) else repr(a))[:40]
    key = (getattr(k, "kind", "?"), word, why)
    REFUSED[key] = REFUSED.get(key, 0) + 1


def _result(D, conn, cell, rid, a, slot, code, text=None, need=None, prog=None):
    m = {"t": "hdev_result", "pos": list(cell), "rid": rid, "a": (a if isinstance(a, str) else "")[:40], "slot": slot,
         "ok": code in T.OK, "code": code, "text": text if isinstance(text, str) and text else T.RESULT[code]}
    if need is not None and _fin(need):
        m["need"] = PM.round_d(max(0.0, float(need)), 2)
    if prog is not None and _fin(prog):
        m["prog"] = PM.round_d(PM.clamp(prog, 0.0, 1.0), 2)
    _send(D, conn, m)
    return m


def _refuse(D, conn, cell, k, a, slot, rid, code, why):
    """A refusal at steps 1-5 of the guard: counted (devices.REFUSED), answered, and nothing else - the kind is never
    reached."""
    _count_refused(D, k, a, why)
    return _result(D, conn, cell, rid, a, slot, code)


# ====================================================================== argument checks (CONTROLS 3.3 step 4)
def _intlike(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, float) and math.isfinite(v) and v == int(v):
        return int(v)
    return None


def arg_check(entry, arg):
    """Does an act's argument fit its offer?  (ok, the clean argument) - pure; junk of every shape (NaN, Infinity,
    booleans as numbers, strings as numbers, nested lists) is refused."""
    try:
        return _arg_check(entry, arg)
    except Exception:
        return False, None


def _arg_check(entry, arg):
    k, d = entry.kind, entry.data
    if k == "none":
        return arg is None, None
    if k == "num":
        lo, hi, step, dec = d
        x = PM.num(arg)
        if x is None or x < lo - 1e-9 or x > hi + 1e-9:
            return False, None
        if step:
            r = (x - lo) / step
            if abs(r - round(r)) > 1e-6:
                return False, None
        return True, PM.round_d(x, dec)
    if k == "dials":
        if not isinstance(arg, (list, tuple)) or len(arg) != 2 or not isinstance(arg[0], str) or arg[0] not in d:
            return False, None
        x = PM.num(arg[1])
        if x is None:
            return False, None
        lim, _cur, _step, _dec, dr = d[arg[0]]
        eps = 1e-9 * max(1.0, abs(lim))
        if (dr < 0 and x < lim - eps) or (dr > 0 and x > lim + eps):
            return False, None                     # (past the limit: bad; the wrong side of now is judged at receipt)
        return True, (arg[0], x)
    if k == "set":
        if isinstance(arg, str) and arg in d:
            return True, arg
        i = _intlike(arg)
        if i is not None and i in d:
            return True, i
        return False, None
    if k == "glyphs":
        n, kk = d
        if not isinstance(arg, (list, tuple)) or len(arg) != n:
            return False, None
        out = [_intlike(x) for x in arg]
        if any(x is None or not 0 <= x < kk for x in out):
            return False, None
        return True, out
    if k == "order":
        if not isinstance(arg, (list, tuple)) or len(arg) != d:
            return False, None
        out = [_intlike(x) for x in arg]
        if any(x is None for x in out) or sorted(out) != list(range(d)):
            return False, None
        return True, out
    if k == "grid":
        r, c = d
        g = PM._bools(arg, r, c)
        return (g is not None), g
    if k == "align":
        if not isinstance(arg, (list, tuple)) or len(arg) != d:
            return False, None
        out = [PM.num(x) for x in arg]
        if any(x is None or not 0.0 <= x <= 1.0 for x in out):
            return False, None
        return True, out
    if k == "pair":
        a, b = d
        if not isinstance(arg, (list, tuple)) or len(arg) != 2:
            return False, None
        ok_a, x = _arg_check(ArgOffer("set", a), arg[0])
        ok_b, y = _arg_check(ArgOffer("set", b), arg[1])
        return (ok_a and ok_b), [x, y]
    return False, None


# ====================================================================== offers (CONTROLS 3.3)
def _food_keys(p):
    out = set()
    try:
        from ..items import items as I
        for s in p.inv.slots:
            if s:
                d = I.get(s["k"])
                if d and d.get("cat") == "food":
                    out.add(s["k"])
    except Exception:
        pass
    return frozenset(out)


def _chooses(vb):
    """Is the verb's argument one the player chooses on its control (chips), rather than a phrase, a lock's answer, a
    tray's row or a find row's band?"""
    if vb.on == "row" or vb.fx in ("phrase", "tap"):
        return False
    return vb.needs == "food" or (vb.arg is not None and vb.arg.kind in ("pick", "num", "pair", "keys"))


def _value_ok(x):
    return isinstance(x, (str, int)) and not isinstance(x, bool)


def choices(c, vb, part=0, quiet=False, most=CHIPS_MAX):
    """The chips of a verb's argument now: [[value, label, on (1/0)], ...], at most `most`, no value twice (part: the
    first or the second of a pair).  quiet: the verb is not offered - a choice that cannot be read then is no error."""
    a = vb.arg
    kind = "food" if vb.needs == "food" else a.kind if a is not None else None
    raw = ()
    if kind == "food":
        raw = sorted(_food_keys(c.player))
    elif kind == "keys":
        raw = [[x, T.PHRASES.get(x) or T.TAPS.get(x) or x.replace("_", " ").capitalize()] for x in a.data]
    elif kind == "num":
        lo, hi, step, dec = a.data
        n = int(math.floor((hi - lo) / step + 1e-9)) if step else CHIPS_MAX - 1
        at = range(n + 1) if n < CHIPS_MAX else sorted({int(round(i * n / (CHIPS_MAX - 1.0))) for i in range(CHIPS_MAX)})
        raw = [[PM.round_d(lo + i * (step or (hi - lo) / n), dec), None] for i in at] if n > 0 else [[PM.round_d(lo, dec), None]]
    elif kind in ("pick", "pair"):
        try:
            raw = (a.data if kind == "pick" else a.data[part])(c) or ()
        except Exception:
            if not quiet:
                errors.report("a Hollow device panel: the choices of %s" % vb.v, who=c.dev.get("id"))
    out, seen = [], set()
    for x in raw if isinstance(raw, (list, tuple, set, frozenset, dict, range)) else ():
        value, label, on = (list(x) + [None, None])[:3] if isinstance(x, (list, tuple)) and x else (x, None, None)
        if not (_value_ok(value) or kind == "num") or (type(value), value) in seen:
            continue
        seen.add((type(value), value))
        if not isinstance(label, str) or not label.strip():
            label = _choice_label(c, kind, value)
        out.append([value, label.strip()[:40], 1 if on else 0])
        if len(out) >= most:
            break
    return out


def _most(c, vb):
    """How many choices the verb accepts: the chips the player is shown, or as many as the kind has keys for."""
    return CHOICES_MAX if vb.v in c.C.keyed else CHIPS_MAX


def _choice_label(c, kind, value):
    if kind == "num":
        return ("%g" % value)
    if not isinstance(value, str):
        return str(value)
    if kind == "food":
        from ..items import items as I
        return str((I.get(value) or {}).get("name") or value.replace("_", " ").capitalize())
    try:
        if value in c.H.s.npcs.index or value in c.H.s.npcs.active:
            return str(c.H.name_of(value) or "Someone")
    except Exception:
        pass
    return value.replace("_", " ")


def _arg_offer(c, vb, e=None, val=None):
    hold = float(vb.hold or 0.0)
    lk = c.C.lock_by_verb.get(vb.v)
    if lk is not None and vb.opens is None:
        if lk.ltype == "match":
            return ArgOffer("glyphs", (lk.n, lk.k), hold)
        if lk.ltype == "order":
            return ArgOffer("order", lk.n, hold)
        if lk.ltype == "pins":
            return ArgOffer("grid", (lk.rows, lk.cols), hold)
        if lk.ltype == "align":
            return ArgOffer("align", lk.n, hold)
        return ArgOffer("none", None, hold)
    if e is not None and e.wd.get("type") == "tray":
        return ArgOffer("set", frozenset(r["i"] for r in (val or ()) if isinstance(r, dict) and r.get("en")), hold)
    if vb.needs == "food":
        return ArgOffer("set", frozenset(x[0] for x in choices(c, vb, most=_most(c, vb))), hold)
    a = vb.arg
    if a is None:
        return ArgOffer("none", None, hold)
    if a.kind == "num":
        lo, hi, step, dec = a.data
        return ArgOffer("num", (float(lo), float(hi), float(step) if step else None, int(dec)), hold)
    if a.kind == "keys":
        return ArgOffer("set", frozenset(a.data), hold)
    if a.kind == "pick":
        return ArgOffer("set", frozenset(x[0] for x in choices(c, vb, most=_most(c, vb))), hold)
    if a.kind == "pair":
        return ArgOffer("pair", tuple(frozenset(x[0] for x in choices(c, vb, i, most=_most(c, vb))) for i in (0, 1)), hold)
    return ArgOffer(a.kind, a.data, hold)


def _args_now(c, vb):
    """The verb's argument rule for its own keys: read once a pass, however many keys the verb has."""
    if c._all is None:
        return _arg_offer(c, vb)
    ao = c._args.get(vb.v)
    if ao is None:
        ao = c._args[vb.v] = _arg_offer(c, vb)
    return ao


def offer(H, hive, dev, vals, focus, tab, rows=None, D=None, cell=None, S=None, c=None):
    """The Offer for a browser's view (CONTROLS 3.3): exactly the enabled verbs it can see - its buttons, toggles,
    phrases and trays whose value says en, the ready steps of its sequences, the shut locks' inputs, the dials that can
    move (with their safe sweep), the last find page's row verbs - each with its argument rule and hold."""
    k, C = kind_of(dev, H, hive)
    if S is None:
        S = struct(C, dev.get("slots", 0), dev.get("var"))
    focus, tab = view_of(C, S, dev, focus, tab)
    if c is None:
        c = Ctx(H, hive, dev, k, C, focus, D).shared()
    entries = {}
    dials = {}
    for w in S.view[tab]:
        e = S.index[w]
        val = vals.get(w)
        if e.kind == "verb":
            vb = C.verbs.get(e.ref)
            if vb is None:
                continue
            place = focus if vb.on in ("slot", "pair") else None
            cp = c if place == c.slot else c.at(place)
            if e.wd["type"] == "tray":
                if val:
                    ao = _arg_offer(cp, vb, e, val)
                    if ao.data:
                        entries[(vb.v, place)] = ao
            elif isinstance(val, dict) and val.get("en"):
                entries[(vb.v, place)] = _arg_offer(cp, vb, e, val)
        elif e.kind == "dial":
            d = C.dials[e.ref]
            if isinstance(val, dict) and val.get("en"):
                place = focus if d.on == "slot" else None
                cur = dial_value(dev, d, place)
                dials.setdefault(place, {})[d.p] = (float(d.lim), cur, float(d.step), int(d.dec), int(d.dir))
        elif e.kind == "seq":
            sq = C.seqs[e.ref]
            place = focus if sq.on == "slot" else None
            cp = c if place == c.slot else c.at(place)
            sts = (val or {}).get("st") or []
            for i, st in enumerate(sq.steps):
                if i < len(sts) and sts[i][0] == "ready" and not st.auto:
                    vb = C.verbs.get(st.v)
                    if vb is not None:
                        entries[(vb.v, place)] = _arg_offer(cp, vb)
        elif e.kind == "lock":
            lk = C.locks[e.ref]
            if isinstance(val, dict) and val.get("st") == "shut":
                place = focus if lk.on == "slot" else None
                cp = c if place == c.slot else c.at(place)
                vb = C.verbs.get(lk.verb)
                if vb is not None:                      # (shut: lock_state asked why_not; none: nobody can work it)
                    entries[(vb.v, place)] = _arg_offer(cp, vb)
    for place, ds in dials.items():
        entries[("dial", place)] = ArgOffer("dials", ds, 0.0)
    if rows and C.find:
        for a in C.find["acts"]:
            ok = frozenset(r["band"] for r in rows if a in (r.get("acts") or ()))
            if ok:
                entries[(a, None)] = ArgOffer("set", ok, float(C.verbs[a].hold or 0.0))
    return Offer(cell if cell is not None else dev["a"], S.sig, focus, tab, entries, rows)


# ====================================================================== the spec and the panel's life (CONTROLS 2.1-2.3)
def _presets_list(p, C):
    out = [{"name": n, "builtin": True, "cfg": dict(cfg)} for n, cfg in C.presets.items()]
    own = ((getattr(p, "hdev_presets", None) or {}).get(C.kind) or {}) if p is not None else {}
    if isinstance(own, dict):
        for n in sorted(own):
            if isinstance(own[n], dict) and n not in C.presets:
                cfg, _ = PM.clean_cos(C.cos_fields, own[n], None)
                out.append({"name": n, "builtin": False, "cfg": cfg})
    return out


def _alien_of(k, kind):
    a = T.alien(kind, getattr(k, "alien", None))
    if a is None:
        return None
    return {"name": a[0], "tr": a[1], "g": PM.glyph_word(a[0])}


def _build(D, conn, hive, dev, cell, focus=0, tab="held", rows=None):
    """The hdev_open message and its Offer, from one pass of values."""
    H = D.H
    k, C = kind_of(dev, H, hive)
    S = struct(C, dev.get("slots", 0), dev.get("var"))
    focus, tab = view_of(C, S, dev, focus, tab)
    if C.locks:
        try:
            ensure_clues(H, hive, dev)
        except Exception:
            errors.report("a Hollow device panel: the lock clues", who=dev.get("id"))
    if _fin((dev.get("ov") or {}).get("fuse")):
        _rt(D).fuses.add(dev.get("id"))
    c = Ctx(H, hive, dev, k, C, focus, D).shared()
    vals = _values(c, S, tab)
    off = offer(H, hive, dev, vals, focus, tab, rows, D, cell, S, c)
    kind = C.kind
    cfg, _ = PM.clean_cos(C.cos_fields, None, dev.get("cfg"))
    m = {"t": "hdev_open", "pv": PV, "pos": list(cell), "sig": S.sig, "kind": kind, "dev": dev.get("id"),
         "label": T.label(kind, getattr(k, "label", kind)), "alien": _alien_of(k, kind),
         "describe": T.describe(kind, getattr(k, "describe", "")), "hive": hive.get("name"),
         "slots": int(dev.get("slots", 0) or 0) if C.holds else 0, "focus": focus, "tab": tab,
         "head": S.public["head"], "tabs": S.public["tabs"], "cos": S.public["cos"], "cfg": cfg,
         "presets": _presets_list(D.s.player, C), "vals": vals, "rt": PM.round_d(c.rt, 2),
         "v": int(dev.get("v", 1) or 1), "refresh": False}
    return m, off, vals


def spec(H, hive, dev, conn=None, focus=0, tab="held", D=None, cell=None):
    """The hdev_open message for a device (CONTROLS 2.3)."""
    D = D if D is not None else H.devices
    m, _off, _v = _build(D, conn, hive, dev, cell if cell is not None else tuple(dev["a"]), focus, tab)
    return m


def send_open(D, conn, cell, first=False, focus=None, tab=None, reopen=False):
    """Open (or send again) a device's panel for a browser: from 7 m of the cell it was opened from (a reopen after a
    reconnect: 9 m, else hdev_close); records the panel and its offers and the values sent.  Returns the message."""
    rt = _rt(D)
    cell = tuple(cell)
    hive, dev = _at(D, cell)
    if dev is None:
        if reopen:
            _send(D, conn, {"t": "hdev_close", "pos": list(cell)})
        return None
    p = D.s.player
    if not _alive(p) or not _near(p, cell, PANEL_R if reopen else OPEN_R):
        if reopen:
            _send(D, conn, {"t": "hdev_close", "pos": list(cell)})
        else:
            _send(D, conn, {"t": "notify", "kind": "info", "text": T.TEXT["closer"]})
        return None
    old = D.offers.get(id(conn))
    if focus is None and isinstance(old, Offer) and old.anchor == cell:
        focus = old.focus
    if tab is None and isinstance(old, Offer) and old.anchor == cell:
        tab = old.tab
    if tab is None:
        tab = "held"
    rows = old.rows if isinstance(old, Offer) and old.anchor == cell else None
    held = D.holding.get(id(conn))
    if held is not None and tuple(held.get("cell") or ()) != cell:
        _drop_hold(D, conn, T.TEXT["changed"])
    try:
        m, off, vals = _build(D, conn, hive, dev, cell, focus, tab, rows)
    except Exception:
        errors.report("a Hollow device panel: building the spec", who=dev.get("id"))
        return None
    m["refresh"] = not first
    D.panels[id(conn)] = [conn, cell]
    D.offers[id(conn)] = off
    D.sent[id(conn)] = _cache_of(vals, off)
    _check_hold(D, conn, off)
    _send(D, conn, m)
    return m


def _cache_of(vals, off):
    cache = {"_focus": off.focus, "_tab": off.tab, "_sig": off.sig}
    for w, v in vals.items():
        cache[w] = _cursor(v) if _incremental(v) else v
    return cache


def _incremental(v):
    return isinstance(v, dict) and "all" in v and isinstance(v["all"], list)


def _cursor(v):
    """What the cache keeps of a log or a spark: how far the browser has it."""
    if "n" in v:
        return ("n", v["n"])
    a = v["all"]
    return ("log", a[-1].get("n") if a and isinstance(a[-1], dict) else -1)


def close(D, conn, send=True, cell=None):
    """A panel closes (walked off, the device gone, death, the browser's Close): its offers and any hold dropped."""
    _rt(D)
    pan = D.panels.pop(id(conn), None)
    D.offers.pop(id(conn), None)
    D.sent.pop(id(conn), None)
    _drop_hold(D, conn, T.RESULT["cancelled"] if send else None)
    if send:
        pos = cell if cell is not None else (pan[1] if pan else None)
        if pos is not None:
            _send(D, conn, {"t": "hdev_close", "pos": list(pos)})


def _drop_hold(D, conn, text):
    rec = D.holding.pop(id(conn), None)
    if rec is not None and text is not None:
        _result(D, conn, rec["cell"], rec.get("rid"), rec["a"], rec["slot"], "cancelled", text)
    return rec


def _check_hold(D, conn, off):
    """A hold whose verb the device no longer offers is cancelled ("The panel changed under your hand.")."""
    rec = D.holding.get(id(conn))
    if rec is None:
        return
    if tuple(rec["cell"]) != tuple(off.anchor) or (rec["a"], rec["slot"]) not in off.entries:
        _drop_hold(D, conn, T.TEXT["changed"])


PANEL_MESSAGES = ("hdev_open", "hdev_focus", "hdev_act", "hdev_cfg", "hdev_preset", "hdev_find", "hdev_close")


def on_message(D, conn, msg):
    """The panel v2 messages (CONTROLS 2.1), on the game thread: True when handled.  A malformed pos is swallowed;
    every message but hdev_close and a preset's delete needs the player alive and within 9 m of the cell, else it is
    ignored."""
    if not isinstance(msg, dict):
        return False
    t = msg.get("t")
    if t not in PANEL_MESSAGES:
        return False
    _rt(D)
    try:
        if t == "hdev_preset" and msg.get("op") == "delete":
            preset(D, conn, _cell(msg.get("pos")), msg)
            return True
        cell = _cell(msg.get("pos"))
        if t == "hdev_close":
            pan = D.panels.get(id(conn))
            if pan is not None and (cell is None or tuple(pan[1]) == cell):
                close(D, conn, send=False)
            return True
        if cell is None:
            return True
        if t == "hdev_open":
            send_open(D, conn, cell, first=not msg.get("reopen"), focus=msg.get("focus"), tab=msg.get("tab")
                      if isinstance(msg.get("tab"), str) else None, reopen=msg.get("reopen") is True)
            return True
        p = D.s.player
        if not _alive(p) or not _near(p, cell, PANEL_R):
            return True
        if t == "hdev_act":
            act(D, conn, msg)
        elif t == "hdev_focus":
            focus(D, conn, cell, msg)
        elif t == "hdev_cfg":
            cfg(D, conn, cell, msg)
        elif t == "hdev_preset":
            preset(D, conn, cell, msg)
        elif t == "hdev_find":
            find(D, conn, cell, msg)
    except Exception:
        errors.report("a Hollow device panel: %s" % t)
    return True


def focus(D, conn, cell, msg):
    """hdev_focus {pos, slot, tab}: the view changed - the offers replaced and the newly visible values sent (a junk
    place or tab keeps the current one)."""
    off = D.offers.get(id(conn))
    if not isinstance(off, Offer) or off.anchor != tuple(cell):
        return None
    hive, dev = _at(D, cell)
    if dev is None:
        return None
    k, C = kind_of(dev, D.H, hive)
    S = struct(C, dev.get("slots", 0), dev.get("var"))
    f = verb_slot(msg.get("slot")) if "slot" in msg else off.focus
    n = int(dev.get("slots", 0) or 0)
    if f is None or not (C.holds and 0 <= f < n):
        f = off.focus
    t = msg.get("tab")
    if not isinstance(t, str) or t not in S.tabs:
        t = off.tab
    return _live(D, conn, tuple(cell), force=True, focus=f, tab=t)


# ====================================================================== an act (CONTROLS 2.7, 2.8, 3.3)
PHASES = ("tap", "down", "up", "cancel")


def act(D, conn, msg):
    """hdev_act {pos, a, slot, arg, ph, rid}: the guard's order of refusal, then the precondition at receipt, items,
    cooldown, lock and effect, the monotone-safety monitor, the alarm and the sabotage record, the result and a live
    update.  Returns the hdev_result sent (None when the message was not answered: no device, too far, dead)."""
    rt = _rt(D)
    cell = _cell(msg.get("pos"))
    if cell is None:
        return None
    hive, dev = _at(D, cell)
    pan = D.panels.get(id(conn))
    if dev is None:
        if pan is not None and tuple(pan[1]) == cell:
            close(D, conn)
        return None
    p = D.s.player
    if not _alive(p) or not _near(p, cell, PANEL_R):
        return None
    try:
        k, C = kind_of(dev, D.H, hive)
    except KeyError:
        return None
    a = msg.get("a")
    a_ = a if isinstance(a, str) else ""
    slot = verb_slot(msg.get("slot"))
    rid = _rid(msg.get("rid"))
    ph = msg.get("ph", "tap") if "ph" in msg else "tap"
    # 1. not declared (any other word, another kind's, the hive's own)
    if not isinstance(a, str) or C.classes.get(a_) not in VERB_CLASSES:
        return _refuse(D, conn, cell, k, a, slot, rid, "refused", "not a declared player's verb")
    # 2. no panel of this device open on this connection
    off = D.offers.get(id(conn))
    if not isinstance(off, Offer) or off.anchor != cell:
        return _refuse(D, conn, cell, k, a_, slot, rid, "stale", "no panel of this device open")
    # 3. not offered (disabled, not ready, another place, another tab)
    entry = off.entries.get((a_, slot))
    if entry is None:
        return _refuse(D, conn, cell, k, a_, slot, rid, "stale", "not offered")
    # 4. a bad argument
    clean = None
    if ph not in ("up", "cancel"):                      # (an up or a cancel works on what its down was given)
        ok, clean = arg_check(entry, msg.get("arg"))
        if not ok:
            return _refuse(D, conn, cell, k, a_, slot, rid, "bad", "bad arg")
    # 5. a hold out of order
    if not isinstance(ph, str) or ph not in PHASES:
        return _refuse(D, conn, cell, k, a_, slot, rid, "refused", "hold out of order")
    hold = entry.hold
    if ph == "tap":
        if hold > 0:
            return _refuse(D, conn, cell, k, a_, slot, rid, "refused", "hold out of order")
        return _run(D, conn, cell, hive, dev, k, C, a_, slot, clean, rid)
    if ph == "down":
        if hold <= 0:
            return _refuse(D, conn, cell, k, a_, slot, rid, "refused", "hold out of order")
        if D.holding.get(id(conn)) is not None:
            return _result(D, conn, cell, rid, a_, slot, "busy")
        vb = C.verbs[a_] if a_ != "dial" else None
        c = Ctx(D.H, hive, dev, k, C, slot, D, p.id, conn)
        code, text = _precondition(c, vb, a_, slot, clean)
        if code is None:
            code, text = _need_item(c, vb, clean)[:2]
        if code is not None:
            return _result(D, conn, cell, rid, a_, slot, code, text)
        D.holding[id(conn)] = {"dev": dev["id"], "cell": cell, "a": a_, "slot": slot, "arg": clean, "t0": c.rt,
                               "need": hold, "rid": rid}
        if vb is not None and vb.noise is not None:
            pos = _dev_pos(dev)
            nz = AL._noise(vb.noise)
            AL.noise(D.H, pos, nz[1], nz[0], p.id)
            try:
                from .dev_cradle import fx
                if not AL.hidden(D.H, p.id):
                    fx(D.H, {"t": "fx", "kind": "hollow_hold_noise", "pos": pos, "a": a_, "noise": nz[1]}, pos)
            except Exception:
                errors.report("a Hollow device panel: a hold's noise")
        return _result(D, conn, cell, rid, a_, slot, "holding", need=hold)
    rec = D.holding.get(id(conn))
    if rec is None or rec["dev"] != dev["id"] or rec["a"] != a_ or rec["slot"] != slot:
        return _refuse(D, conn, cell, k, a_, slot, rid, "refused", "hold out of order")
    D.holding.pop(id(conn), None)
    if ph == "cancel":
        return _result(D, conn, cell, rid, a_, slot, "cancelled")
    if not PM.hold_ok(_real(D, D.H) - rec["t0"], rec["need"]):
        return _result(D, conn, cell, rid, a_, slot, "hold_short")
    return _run(D, conn, cell, hive, dev, k, C, a_, slot, rec["arg"], rid)


def _row_of(D, conn, hive, band):
    """A find row as it is now: the page's row for the band, its census record read again."""
    off = D.offers.get(id(conn))
    row = None
    for r in (getattr(off, "rows", None) or ()):
        if isinstance(r, dict) and r.get("band") == band:
            row = dict(r)
            break
    if row is None:
        row = {"band": band}
    rec = (hive.get("census") or {}).get(band) if isinstance(hive.get("census"), dict) else None
    row["_rec"] = rec if isinstance(rec, dict) else {}
    row["_nid"] = row["_rec"].get("nid")
    return row


def _dev_pos(dev):
    a = dev.get("a") or (0, 0, 0)
    return [a[0] + 0.5, a[1] + 0.5, a[2] + 0.5]


def _step_ready(c, C, a, place):
    """A sequence step's verb at receipt: ready in some sequence of its place (None), or the why of the first."""
    why = None
    for sq in C.seqs.values():
        sp = place if sq.on == "slot" else None
        if sp != place:
            continue
        for i, st in enumerate(sq.steps):
            if st.v == a and not st.auto:
                states = seq_states(sq, c.v)
                if states[i][0] == "ready":
                    return None
                why = why or states[i][1] or T.WHY["not_yet"]
    return why or T.WHY["not_yet"]


def _precondition(c, vb, a, place, arg):
    """Step 6: the state at receipt (it may have changed since the offer).  (code, text) or (None, None)."""
    C = c.C
    if a == "dial":
        p, _v = arg if isinstance(arg, tuple) else (None, None)
        d = C.dials.get(p)
        if d is None or (d.on == "slot") != (place is not None):
            return "bad", None
        v = _v_dial(c, Entry("d." + p, {}, "", "dial", p))
        if not v["en"] and v["why"] != T.WHY["at_limit"]:
            return "precondition", v["why"]
        return None, None
    why = why_not(c, vb, place)
    if why is None and a in C.step_verbs and not _placed_alone(C, c, a):
        why = _step_ready(c, C, a, place)
    if why is None:
        lk = C.lock_by_verb.get(a)
        if lk is not None and vb.opens is None and _lock_is(c, lk)[0] == "open":
            why = T.WHY["lock_open"]
    if why is None and vb.arg is not None and vb.arg.kind in ("pick", "pair") and a not in C.lock_by_verb \
            and not arg_check(_arg_offer(c, vb), arg)[0]:
        why = T.WHY["choice_gone"]                     # (the panel's chips are a moment old: the choice is made on what is)
    return ("precondition", why) if why is not None else (None, None)


def _placed_alone(C, c, a):
    try:
        S = struct(C, c.dev.get("slots", 0), c.dev.get("var"))
    except Exception:
        return False
    return any(e.kind == "verb" and e.ref == a for e in S.index.values())


# ---------------------------------------------------------------------- items (CONTROLS 3.8)
def _is_metal(key):
    try:
        from ..items import items as I
        d = I.get(key)
    except Exception:
        return False
    if not d:
        return False
    tags = d.get("tags") or ()
    return "metal" in tags or (d.get("cat") in ("tool", "weapon") and any(t in tags for t in METALS))


def _find_key(inv, pred):
    for s in getattr(inv, "slots", ()) or ():
        if s and pred(s["k"]):
            return s["k"]
    return None


def _need_item(c, vb, arg):
    """Step 7: the item the verb needs: (code, text, what to use up) or (None, None, None)."""
    if vb is None or vb.needs not in ("sigil", "metal", "metal_or_plate", "food"):
        return None, None, None
    inv = getattr(c.player, "inv", None)
    if inv is None:
        return "need_item", T.NEED[vb.needs], None
    if vb.needs == "sigil":
        ok = _find_key(inv, lambda k: k == "hive_sigil") is not None
        return (None, None, None) if ok else ("need_item", T.NEED["sigil"], None)
    if vb.needs == "metal":
        ok = _find_key(inv, _is_metal) is not None
        return (None, None, None) if ok else ("need_item", T.NEED["metal"], None)
    if vb.needs == "metal_or_plate":
        key = _find_key(inv, lambda k: k == "chitin_plate") or _find_key(inv, _is_metal)
        return (None, None, key) if key else ("need_item", T.NEED["metal_or_plate"], None)
    key = arg if isinstance(arg, str) and _find_key(inv, lambda k: k == arg) else None
    return (None, None, key) if key else ("need_item", T.NEED["food"], None)


def _can_add(inv, insts):
    try:
        import copy as _c
        from ..items.inventory import Inventory
        test = Inventory(inv.size, _c.deepcopy(inv.slots))
        return all(test.add(dict(i)) is None for i in insts)
    except Exception:
        try:
            return all(inv.can_add(dict(i)) for i in insts)
        except Exception:
            return True


def _make_items(items):
    out = []
    try:
        from ..items import items as I
    except Exception:
        I = None
    for it in items or ():
        if isinstance(it, dict) and isinstance(it.get("k"), str):
            n = int(it.get("n", 1) if it.get("n", 1) is not None else 1)
            if n < 1:
                continue                               # (none of them is none)
            if set(it) <= {"k", "n"} and I is not None:
                out.append(I.make(it["k"], n))
            else:
                out.append(dict(it))
    return out


def _push_inv(D, conn):
    try:
        D.s.push_inventory(conn)
    except Exception:
        pass


# ---------------------------------------------------------------------- lasting effects (integration 3.9)
def window(key, now):
    """The clock time a sabotage effect's window ends (audit F1(1)'s expiry), or None: until the hive undoes it."""
    if not isinstance(key, str):
        return None
    p = key.split(":")
    try:
        if p[0] in ("line_zero", "nerve_zero", "freeze") and len(p) == 3:
            h = float(p[2])
        elif p[0] == "lockout" and len(p) == 2:
            h = float(p[1])
        else:
            return None
    except ValueError:
        return None
    return now + h * PM.GAME_HOUR if h > 0 and math.isfinite(h) else None


def apply_effect(H, hive, dev, key, by, arg=None):
    """A verb's lasting effect through the economy (ECO.sabotage; the economy raises no alarm: F-5); without it, the
    device's own part of stop, jam and break.  arg: what the player picked, for a key that asks for it (`@deck`: the
    deck, 1..3 - the vein he cut; without one it is the device's own).  Returns the economy's answer, or a dict of what
    was done."""
    if not isinstance(key, str) or key in ("-", "(step)") or key.startswith("take:"):
        return {"ok": True, "eff": key}
    eco = _eco()
    if eco is not None and callable(getattr(eco, "sabotage", None)):
        try:
            return eco.sabotage(H, hive, dev, key, by, arg=arg)
        except Exception:
            errors.report("a Hollow device panel: a sabotage effect", who=dev.get("id"))
            return {"ok": False, "eff": key}
    st = dev.get("st")
    if not isinstance(st, dict):
        st = dev["st"] = {}
    if key in ("stop", "jam", "break"):
        st["on"] = False
        proc = dev.get("proc")
        if not isinstance(proc, dict):
            proc = dev["proc"] = {}
        proc["stopped"] = True
        if key == "jam":
            dev["jam"] = True
        if key == "break":
            dev["broken"] = True
            dev["on"] = False
        return {"ok": True, "eff": key}
    errors.note(("panel-effect", key.split(":")[0]), "[hollow] panel: no economy to apply %s (the device keeps its state)"
                % key.split(":")[0])
    return {"ok": True, "eff": key}


def _eco_word(c, vb, r):
    """What the economy's answer to a verb's effect means for the act: (None, None) - it stands -, or (code, why): the
    act is refused and put back whole.  In a hive with no ledger an effect on the ledger has nothing to work on: the act
    stands on what the kind's own do has done (without one it was not offered: why_not)."""
    if not isinstance(r, dict) or r.get("ok") is not False:
        return None, None
    if vb.do is not None and _no_ledger(c.hive, vb.effect):
        return None, None
    why = r.get("why")
    if why == "occupied":
        return "precondition", T.WHY["occupied"]
    if _no_ledger(c.hive, vb.effect):
        return "precondition", T.WHY["no_ledger"]
    if why is None:                                    # (it raised: apply_effect has reported it)
        return "refused", None
    errors.note(("panel-effect-no", c.C.kind, vb.v), "[hollow] panel: the economy refused %r of %s's %r: %s" % (
        vb.effect, c.C.kind, vb.v, why))
    return "nothing", None


def _give(D, conn, c, insts):
    """The items of a loot act into the pack (room checked by _loot), after the monitor passed the act - an act it
    undoes hands nothing over (the device keeps them: verdict 5)."""
    inv = getattr(c.player, "inv", None)
    if inv is None or not insts:
        return
    left = [inv.add(dict(i)) for i in insts]
    _push_inv(D, conn)
    if any(x for x in left):
        errors.note(("panel-loot-left", c.C.kind), "[hollow] panel: a loot did not all fit after the room check")


def _loot(D, conn, c, vb, place, arg, done_items=None):
    """A loot verb: the item(s) it would hand over, taken from the device or the hive's stocks - ("ok", None, items),
    the pack's room checked ("full" when it cannot hold them: nothing taken).  The items go into the pack only after
    the monitor's verdict (_give, in _run)."""
    p = c.player
    inv = getattr(p, "inv", None)
    key = vb.effect
    eco = _eco()
    if done_items is not None:
        insts = _make_items(done_items)
    elif eco is not None and callable(getattr(eco, "take_loot", None)) and key:
        try:
            r = eco.take_loot(D.H, c.hive, c.dev, key, c.by, dry=True)
        except Exception:
            errors.report("a Hollow device panel: a loot's dry run", who=c.dev.get("id"))
            r = None
        if not isinstance(r, dict) or not r.get("ok"):
            return "precondition", T.WHY["nothing_left"], None
        insts = _make_items(r.get("items"))
    elif vb.gives is not None:
        insts = _make_items([{"k": vb.gives[0], "n": vb.gives[1]}])
    else:
        return "nothing", None, None
    if not insts:
        return "precondition", T.WHY["nothing_left"], None
    if inv is None or not _can_add(inv, insts):
        return "full", None, None
    if done_items is None and eco is not None and callable(getattr(eco, "take_loot", None)) and key:
        try:
            r = eco.take_loot(D.H, c.hive, c.dev, key, c.by)
        except Exception:
            errors.report("a Hollow device panel: a loot", who=c.dev.get("id"))
            return "nothing", None, None
        if not isinstance(r, dict) or not r.get("ok"):
            return "precondition", T.WHY["nothing_left"], None
        insts = _make_items(r.get("items"))
        if not _can_add(inv, insts):
            return "full", None, None
    return "ok", None, insts


# ---------------------------------------------------------------------- steps 6-10 and the monitor
def _run(D, conn, cell, hive, dev, k, C, a, place, arg, rid):
    H = D.H
    p = D.s.player
    rt = _rt(D)
    vb = C.verbs.get(a)
    c = Ctx(H, hive, dev, k, C, place, D, p.id, conn)
    if vb is not None and vb.on == "row":
        c.row = _row_of(D, conn, hive, arg)            # (a row verb is judged on the row's state now)
    # 6. the precondition, now
    code, text = _precondition(c, vb, a, place, arg)
    if code is not None:
        return _result(D, conn, cell, rid, a, place, code, text)
    # 7. items
    code, text, use = _need_item(c, vb, arg)
    if code is not None:
        return _result(D, conn, cell, rid, a, place, code, text)
    # 8. cooldown
    if vb is not None:
        left = _cd_left(c, vb, place)
        if left > 0:
            return _result(D, conn, cell, rid, a, place, "cooldown", need=left)
    # 9. a lock's answer
    rt0 = _runtime0(D, dev)
    forced = []
    lock_text = None
    lk = C.lock_by_verb.get(a)
    if lk is not None and vb.opens is None:
        code, text, need, arg = lock_try(D, c, lk, arg)
        if code is not None:
            return _result(D, conn, cell, rid, a, place, code, text, need=need)
        forced.append(lock_key(lk, place))
        lock_text = lk.ok_text
    if vb is not None and C.locks.get(vb.opens) is not None:
        forced.append(lock_key(C.locks[vb.opens], place))
    # 10. the effect, watched by the monitor (CONTROLS 3.10)
    try:
        m0 = _measure(c)
        snap = dict(_snapshot(c, vb), rt=rt0)
    except Exception:                                  # (nothing done yet: what cannot be measured is not acted on)
        errors.report("a Hollow device panel: measuring before %s" % a, who=dev.get("id"))
        _runtime_back(D, dev, rt0)
        return _result(D, conn, cell, rid, a, place, "refused")
    try:
        code, text, extra = _effect(D, conn, c, vb, a, place, arg)
    except Exception:
        errors.report("a Hollow device panel: the effect of %s" % a, who=dev.get("id"))
        _restore(c, snap)
        return _result(D, conn, cell, rid, a, place, "refused")
    try:
        breach = _breaches(c, m0, _measure(c))
    except Exception:                                  # (fails closed: an act whose result cannot be measured is undone)
        errors.report("a Hollow device panel: measuring after %s" % a, who=dev.get("id"))
        breach = ["her state not measurable after the act"]
    if breach:
        key = (C.kind, a)
        MONOTONE[key] = MONOTONE.get(key, 0) + 1
        freed = code == "ok" and (a in ("free", "override") or (vb is not None and vb.fx in ("free", "free_all")))
        errors.note(("hollow-monotone", C.kind, a), "[hollow] the player's %r on %s raised %s: %s - the kind's bug "
                    "(counted in panel.MONOTONE)" % (a, C.kind, ", ".join(breach), "her release stands (nobody is put "
                                                    "back)" if freed else "undone and refused"))
        if not freed:
            _restore(c, snap)
            return _result(D, conn, cell, rid, a, place, "refused")
        # (a release that happened stands - she is out and nobody is put back in: answered as done, its alarm raised,
        # the panel updated, as any release; the count above is the kind's bug, which the tests fail on)
    if code != "ok":
        _restore(c, snap)                              # (whatever the word for it: what was not done leaves nothing)
        if code == "bad":
            _count_refused(D, k, a, "bad arg")
        return _result(D, conn, cell, rid, a, place, code, text)
    # after: the items handed over, cooldown, the items used, the alarm, the sabotage record, the tile, the answer, live
    if isinstance(extra, dict) and extra.get("items"):
        _give(D, conn, c, extra["items"])
    now = c.now
    if vb is not None and vb.cd:
        rt.cd[_cd_key(dev, vb, place)] = now + vb.cd
    if vb is not None and vb.cap_gh:
        rt.cap.setdefault((dev.get("id"), a), collections.deque()).append(now)
    if use is not None:
        try:
            p.inv.remove(use, 1)
            _push_inv(D, conn)
        except Exception:
            errors.report("a Hollow device panel: an item used")
    if vb is not None:
        _after_alarm(D, c, vb, a, forced)
    try:
        D.touch(dev, now=True)
    except Exception:
        pass
    res = _result(D, conn, cell, rid, a, place, "ok", text or lock_text or T.done(C.kind, a, (vb.cls if vb else "care")))
    on_push(D, dev)
    return res


def _after_alarm(D, c, vb, a, forced):
    H, hive, dev, by = D.H, c.hive, c.dev, c.by
    pos = _dev_pos(dev)
    al = vb.alarm
    if al is not None and (al.now > 0 or al.noise is not None):
        AL.raise_alarm(H, hive, al.why, al.now, by, pos=pos, noise=al.noise)
    found = al.found if al is not None else 0.0
    eff = vb.effect if vb.cls == "sabotage" else None
    if vb.v == "ov_open":
        eff, found = "(step)", max(found, OV_FOUND)
    lk_found = max([C_lock.found for C_lock in (c.C.locks.get(x.split(":", 1)[0]) for x in forced)
                    if C_lock is not None] or [0.0])
    if vb.cls == "sabotage" or found > 0 or forced:
        # (every sabotage leaves its record - a cracked housing, a step of a sequence abandoned halfway - for the hive
        # to find, with who did it and the effect's window: audit F1(1); a loot or a lock with a found level too)
        AL.record(H, hive, dev, a, by, lv=max(found, lk_found), fx=eff if eff not in ("-",) else None,
                  until=window(eff, c.now), lk=forced)


def _effect(D, conn, c, vb, a, place, arg):
    """The effect of an act: the framework's own verbs, then the kind's do, its lasting effect and its loot.  Returns
    (code, text, extra)."""
    H, hive, dev, C = c.H, c.hive, c.dev, c.C
    by = c.by
    if a == "dial":
        return _do_dial(D, c, arg)
    if a == "override":
        return _do_override(D, conn, c, place)
    if a == "ov_open":
        ov = dev.get("ov") if isinstance(dev.get("ov"), dict) else {}
        ov.update({"open": True, "t": round(c.now, 1)})
        dev["ov"] = ov
        log(D, dev, "ov_open")
        return "ok", None, None
    if a == "ov_push":
        ov = dev.get("ov") if isinstance(dev.get("ov"), dict) else {}
        ov.update({"fuse": round(c.now + FUSE_S, 1), "by": by})
        dev["ov"] = ov
        _rt(D).fuses.add(dev.get("id"))
        log(D, dev, "fuse")
        return "ok", None, None
    items = None
    text = None
    if vb.fx in ("phrase", "tap"):
        # her mind's next tick reads the event (captive_mind); the kind's own do, when it has one, answers it at once
        if c.n is None:
            return "precondition", T.WHY["far"], None
        c.n.d.setdefault("ahold", {})["phrase_ev" if vb.fx == "phrase" else "tap_ev"] = arg
        text = T.done(C.kind, a) if (C.kind, a) in T.DONE else T.DONE[("*", vb.fx)]
    if vb.do is not None:
        f = vb.do if callable(vb.do) else getattr(c.k, vb.do, None)
        if f is None:
            return "refused", None, None
        r = f(H, hive, dev, place, arg, by, conn)
        if isinstance(r, str) and r:
            return "precondition", r[:TIP_MAX], None
        if r is False:
            return "nothing", None, None
        if isinstance(r, Done):
            if r.code != "ok":
                return (r.code if r.code in T.RESULT else "nothing"), r.text, None
            if not r.changed:
                return "nothing", r.text, None
            text, items = r.text or text, r.items
    given = None
    if items is not None and vb.cls != "loot":         # (a loot verb's go through _loot: the room checked there)
        given = _make_items(items)
        inv = getattr(c.player, "inv", None)
        if given and (inv is None or not _can_add(inv, given)):
            return "full", None, None                  # (before she is let out: a full pack refuses the whole act)
    out = 0
    if vb.fx == "free":
        if not D.free_slot_by(hive, dev, place, by, conn):
            return "nothing", None, None
        out = 1
    elif vb.fx == "free_all":
        # (a mass release: every occupant freed, the alarm 0.35 + 0.10 (n - 1) - the first woman's the single release's,
        #  every later one's MASS_ALARM - one on_alarm("freed") a woman, through the one door: CONTROLS 3.7, 3.9)
        for i, o in enumerate(list(dev.get("occ") or ())):
            if o and D.free_slot_by(hive, dev, i, by, conn, level=None if out == 0 else MASS_ALARM):
                out += 1
        if not out:
            return "nothing", None, None
    extra = {"items": given} if given else None        # (handed over by _run once the monitor has passed the act)
    if vb.cls == "loot":
        code, why, got = _loot(D, conn, c, vb, place, arg, items)
        if code != "ok":
            return code, why, None
        extra = {"items": got}                         # (handed over by _run once the monitor has passed the act)
    elif vb.effect is not None:
        # (only a pick says where: a number or a lock's answer names no deck)
        r = apply_effect(H, hive, dev, vb.effect, by, arg if vb.arg is not None and vb.arg.kind == "pick" else None)
        if not out:                                    # (she is out: that stands, whatever the economy says)
            code, why = _eco_word(c, vb, r)
            if code is not None:
                return code, why, None
    if vb.draws:
        _draw(hive, vb.draws)
    if vb.opens is not None:
        lk = C.locks.get(vb.opens)
        if lk is not None:
            lock_open(D, dev, lk, place)
            log(D, dev, "lock_open")
    return "ok", text, extra


def _draw(hive, draws):
    eco = _eco()
    for r, n in draws.items():
        if eco is not None and callable(getattr(eco, "draw", None)) and isinstance(hive.get("eco"), dict):
            try:
                eco.draw(hive, r, n, care=False)
                continue
            except Exception:
                errors.report("a Hollow device panel: a draw from the care reserve")
        if r == "lumen":
            cur = int(hive["lumen"]) if _fin(hive.get("lumen")) else 0
            hive["lumen"] = max(0, cur - int(math.ceil(n)))
        else:
            st = _walk(hive.get("eco"), ("stock",))
            if isinstance(st, dict) and _fin(st.get(r)):
                st[r] = max(0.0, float(st[r]) - n)


def _do_dial(D, c, arg):
    """A dial judged twice (CONTROLS 3.3): the safe sweep at receipt, the step and the decimals - never against its
    direction; a scale_session dial rescales what is left of her session's yield (her end time unchanged)."""
    p, value = arg
    d = c.C.dials[p]
    place = c.slot if d.on == "slot" else None
    cur = dial_value(c.dev, d, place)
    new = PM.dial_take(value, cur, d.lim, d.dir, d.step, d.dec)
    if new is None:
        return "bad", None, None
    if new == cur:
        return "nothing", None, None
    _dial_set(c.dev, d, place, new)
    if d.apply == "scale_session":
        c.k.scale_session(c.H, c.hive, c.dev, place, p, cur, new)
    _p_low(c.dev, c.C)
    log(D, c.dev, "dial" if d.dir < 0 else "dial_up", v=new)
    own = d.effect.strip() if d.effect and (c.C.kind, "dial") not in T.DONE else ""
    return "ok", (own[:1].upper() + own[1:] + ("" if own[-1:] in ".!?" else ".")) if own else None, None


def _do_override(D, conn, c, place):
    """Override (CONTROLS 3.7): the kind's fast safe stop (every step's effect at once, as a power loss does), then
    free; loud; the device left stopped until a Wright restarts it."""
    H, hive, dev = c.H, c.hive, c.dev
    f = getattr(c.k, "emergency", None)
    if callable(f):
        f(H, hive, dev, place)
    if not D.free_slot_by(hive, dev, place, c.by, conn):
        return "nothing", None, None
    apply_effect(H, hive, dev, "stop", c.by)
    AL.raise_alarm(H, hive, "noise", OVERRIDE_ALARM, c.by, pos=_dev_pos(dev), noise=("clatter", 0.6))
    AL.record(H, hive, dev, "override", c.by, lv=0.0, fx="stop")      # (who left it stopped: audit F1(1))
    log(D, dev, "override")
    return "ok", None, None


def lock_try(D, c, lk, arg):
    """Step 9: a lock's answer (CONTROLS 2.10).  (None, None, None, the argument the effect gets) when right - the lock
    opens, its tries reset; (wrong) with the lock's line; (locked_out, need) after the third wrong (30 real s, a dry
    clack heard within 16 m)."""
    key = lock_key(lk, c.slot)
    r = _lockrt(D, c.dev, key, lock_epoch(c.dev, key))
    if r["until"] > c.rt:
        return "locked_out", None, r["until"] - c.rt, arg
    pat = lock_answer(c.hive, c.dev, lk, None, c)
    if lk.ltype == "align":
        return None, None, None, PM.align_quality(pat, arg)
    if lk.ltype == "timing":
        right = PM.timing_ok(c.rt, pat)
    elif lk.ltype == "pins":
        right = pat is not None and PM.pins_ok(pat, arg)
    else:
        right = PM.lock_ok(lk.ltype, pat, arg)
    if right:
        r["open"], r["tries"] = True, 0
        log(D, c.dev, "lock_open")
        return None, None, None, arg
    r["tries"] += 1
    if r["tries"] >= lk.tries:
        r["until"] = c.rt + float(lk.lock_s)
        AL.noise(c.H, _dev_pos(c.dev), 0.15, "clack", c.by)
        log(D, c.dev, "lock_out", tone=1)
        return "locked_out", None, float(lk.lock_s), arg
    return "wrong", lk.bad_text, None, arg


# ---------------------------------------------------------------------- the monotone-safety monitor (3.4, 3.10)
def end_of(n, sm):
    """Her session's end (ah["end_t"] in the world, the index's taken.end_t out of it): None with no end_t at all (no
    session clock: a hold kind); math.inf for an end_t that is there but not a finite time (NaN, infinity, words,
    None) - an unbounded hold, which the monitor reads as the latest end there is (it fails closed)."""
    ah = n.d.get("ahold") if n is not None else (sm or {}).get("taken")
    if not isinstance(ah, dict) or "end_t" not in ah:
        return None
    v = ah.get("end_t")
    return float(v) if _fin(v) else math.inf


def exit_of(H, hive, dev, slot, k, n, sm):
    """(end_t, the projected exit) of the woman in slot: her session's end, and the sooner of it and the kind's
    projected finish of a goal session (Kind.exit_t, audit F4); (None, None) with no session clock."""
    end = end_of(n, sm)
    if end is None:
        return None, None
    exit_t = end
    g = getattr(k, "exit_t", None)
    if callable(g):
        try:
            x = g(H, hive, dev, slot, n, sm)
            if _fin(x):
                exit_t = min(end, float(x))
        except Exception:
            errors.report("a Hollow device: exit_t", who=dev.get("id"))
    return end, exit_t


def horizon_s(H, hive, dev, slot, k=None, n=None, sm=None):
    """The horizon a kind's exposure integrates over (audit F4: up to her projected exit, not one game hour ahead):
    clock s from now to the projected exit, at most a game day; 0 with no session clock (a hold kind: what it does to
    her is per hour held, which no verb lengthens)."""
    if k is None:
        k = _dv().KINDS.get(dev.get("kind"))
    if n is None and sm is None:
        occ = dev.get("occ") or []
        nid = occ[slot] if 0 <= slot < len(occ) else None
        n = H.s.npcs.active.get(nid) if nid else None
        sm = (H.s.npcs.index.get(nid) or {}) if nid else {}
    end, exit_t = exit_of(H, hive, dev, slot, k, n, sm)
    if exit_t is None:
        return 0.0
    return min(max(0.0, exit_t - float(H.now())), PM.GAME_DAY)


def span_s(H, hive, dev, slot, k=None, n=None, sm=None, most=None):
    """The clock seconds a kind's exposure() runs its procedure ahead over: the sooner of a game hour (`most`) and her
    projected exit - the whole hour where she has no session clock (what a hold kind does to her is per hour held).  So
    a verb that shortens her stay or slows its procedure always lowers what it reads, and none can raise it unseen."""
    most = float(PM.GAME_HOUR if most is None else most)
    if k is None:
        k = _dv().KINDS.get(dev.get("kind"))
    if n is None and sm is None:
        occ = dev.get("occ") or []
        nid = occ[slot] if isinstance(slot, int) and 0 <= slot < len(occ) else None
        n = H.s.npcs.active.get(nid) if nid else None
        sm = (H.s.npcs.index.get(nid) or {}) if nid else {}
    exit_t = exit_of(H, hive, dev, slot, k, n, sm)[1]
    if exit_t is None:
        return most
    return min(most, max(0.0, exit_t - float(H.now())))


def exposure(H, hive, dev, slot, k=None, now=None):
    """What the device will do to the woman in `slot` (CONTROLS 3.4 with audit F3 and F4): the kind's exposure
    components (known ones, >= 0) and the framework's two - held_s, the time still to hold her up to her projected exit
    (F4: a goal session's projected finish, Kind.exit_t, when it comes before end_t; capped at a game day), and
    held_after, her time held past that exit (F3: the kind's own projection when it gives one - a mover reserved, a
    capsule's wait - else what the framework's bound leaves).  {} for an empty place.

    A measurement that cannot be made reads as the worst there is, never as nothing (the monitor fails closed): a
    component the kind gives as no finite number (NaN, infinity, words, a bool) is math.inf, and a kind's exposure()
    that raises or answers no dict gives UNMEASURED = math.inf beside the framework's own."""
    occ = dev.get("occ") or []
    nid = occ[slot] if 0 <= slot < len(occ) else None
    if not nid:
        return {}
    if k is None:
        k = _dv().KINDS.get(dev.get("kind"))
    npcs = H.s.npcs
    n = npcs.active.get(nid)
    sm = npcs.index.get(nid) or {}
    now = float(H.now()) if now is None else now
    out = {}
    f = getattr(k, "exposure", None)
    if callable(f):
        try:
            raw = f(H, hive, dev, slot, n, sm)
        except Exception:
            errors.report("a Hollow device: exposure", who=dev.get("id"))
            raw = _MISSING
        if raw is None:
            raw = {}
        if not isinstance(raw, dict):
            out[UNMEASURED] = math.inf
            raw = {}
        for comp, v in raw.items():
            if comp in PM.EXPOSURE:
                out[comp] = max(0.0, float(v)) if _fin(v) else math.inf
    end, exit_t = exit_of(H, hive, dev, slot, k, n, sm)
    if end is None:
        out.setdefault("held_s", 0.0)
        out.setdefault("held_after", 0.0)
        return out
    if not math.isfinite(exit_t):                     # (an end that is no time: held as long as anything is counted)
        out["held_s"] = PM.GAME_DAY
        out.setdefault("held_after", HELD_BOUND)
        return out
    out["held_s"] = min(max(0.0, exit_t - now), PM.GAME_DAY)
    if "held_after" not in out:
        out["held_after"] = max(0.0, exit_t + HELD_BOUND - max(now, exit_t))
    return out


def _measure(c):
    """Everything the monitor holds an act to, for the device: its places (who, exposure, session end, body), its
    procedure flags, its switch and its dials."""
    H, hive, dev, k, C = c.H, c.hive, c.dev, c.k, c.C
    occ = list(dev.get("occ") or ())
    places = {}
    DV = _dv()
    for i, nid in enumerate(occ):
        if not nid:
            continue
        n = H.s.npcs.active.get(nid)
        sm = H.s.npcs.index.get(nid) or {}
        places[i] = {"nid": nid, "exp": exposure(H, hive, dev, i, k, c.now), "end": end_of(n, sm),
                     "body": DV.body_mark(n.body) if n is not None else None}
    flags = {}
    for src, fn, per in C.procedure:
        if per:
            for i in places:
                try:
                    flags[(src, i)] = bool(fn(c.at(i)))
                except Exception:
                    flags[(src, i)] = False
        else:
            try:
                flags[(src, None)] = bool(fn(c))
            except Exception:
                flags[(src, None)] = False
    dials = {}
    for d in C.dials.values():
        if d.on == "slot":
            for i in range(len(occ)):
                dials[(d.p, i)] = dial_value(dev, d, i)
        else:
            dials[(d.p, None)] = dial_value(dev, d, None)
    return {"occ": occ, "on": dev.get("on", True) is not False, "places": places, "flags": flags, "dials": dials,
            "broken": bool(dev.get("broken"))}


def _breaches(c, m0, m1):
    out = []
    o0, o1 = m0["occ"], m1["occ"]
    for i, nid in enumerate(o1):
        if nid and (i >= len(o0) or o0[i] != nid):
            out.append("someone put in")
            break
    if not m0["on"] and m1["on"]:
        out.append("switched on")
    if m1["broken"] and not m0["broken"] and any(m1["occ"]) and not _safe_circuit(c):
        out.append("broken with her inside")          # (CONTROLS 3.5: a break only empty, or with her circuit safe)
    for key, v in m1["flags"].items():
        if v and not m0["flags"].get(key, False):
            out.append("started %s" % key[0])
    for key, v in m1["dials"].items():
        d = c.C.dials[key[0]]
        was = m0["dials"].get(key, v)
        if (d.dir < 0 and v > was + 1e-9) or (d.dir > 0 and v < was - 1e-9):
            out.append("dial %s against its way" % key[0])
    for i, a in m0["places"].items():
        b = m1["places"].get(i)
        if b is None or b["nid"] != a["nid"]:
            continue                                   # (freed or moved: judged on the others)
        e0, e1 = a["end"], b["end"]
        if (e0 is not None and e1 is None) or (e1 is not None and (e0 is None or e1 > e0 + 1e-6)):
            out.append("her session end later")        # (a later end, an end taken away, or one that is no time)
        for comp in set(a["exp"]) | set(b["exp"]):
            x0, x1 = a["exp"].get(comp, 0.0), b["exp"].get(comp, 0.0)
            if not math.isfinite(x1):                  # (fails closed: what cannot be measured after may have risen)
                out.append("her exposure not measurable" if comp == UNMEASURED else "%s unbounded" % comp)
            elif x1 > x0 + 1e-6 * max(1.0, x0):
                out.append("%s rose" % comp)
        n = c.H.s.npcs.active.get(a["nid"])
        if n is not None and a["body"] is not None:
            put = _dv().hold_marks(n.body, a["body"], hard=False)
            out.extend("her %s worse" % w for w in put)
    return out


HIVE_KNOWN = ("census", "ledger", "vault_q")     # the hive's knowledge and hoard (integration 3.6): what a sabotage
                                                # or a loot verb reaches besides the device and the economy record


def _copy2(x):
    """A two-level copy of the census, the ledger or the hoard (each record copied, the values inside it shared): it
    puts back what an effect does to them - a record's keys set (dim, silent, t), records added, taken or dropped -
    at a thirtieth of a deep copy's cost (0.04 ms for 120 + 120 + 200 records)."""
    if isinstance(x, dict):
        return {k: (dict(v) if isinstance(v, dict) else list(v) if isinstance(v, list) else v) for k, v in x.items()}
    if isinstance(x, list):
        return [dict(v) if isinstance(v, dict) else list(v) if isinstance(v, list) else v for v in x]
    return copy.deepcopy(x)


def _snapshot(c, vb=None):
    """What an act the monitor undoes puts back: the device record, every occupant's hold and med, the hive's economy
    record (stocks, lines, study), its battery and its alarm; for a sabotage or a loot verb (the classes whose effects
    reach the hive's knowledge and hoard: a census row dimmed, a ledger entry clouded, a hoard item taken) also its
    census, ledger and hoard (HIVE_KNOWN); and the player's pack, which a kind's do_<verb> may have reached into (what
    the framework itself hands over goes in after the verdict: _give)."""
    occs = {}
    for nid in [o for o in (c.dev.get("occ") or ()) if o]:
        n = c.H.s.npcs.active.get(nid)
        sm = c.H.s.npcs.index.get(nid) or {}
        if n is not None:
            occs[nid] = ("n", copy.deepcopy(n.d.get("ahold")), copy.deepcopy(n.d.get("med")))
        else:
            occs[nid] = ("sm", copy.deepcopy(sm.get("taken")), copy.deepcopy(sm.get("med")))
    hive = c.hive
    snap = {"dev": copy.deepcopy(c.dev), "occs": occs, "eco": copy.deepcopy(hive.get("eco")),
            "pack": _pack0(c.player), "lumen": hive.get("lumen"), "has_eco": "eco" in hive, "alarm": hive.get("alarm", _MISSING)}
    if vb is None or vb.cls in ("sabotage", "loot") or vb.on == "row":
        snap["known"] = {key: _copy2(hive[key]) if key in hive else _MISSING for key in HIVE_KNOWN}
    return snap


def _pack0(p):
    slots = getattr(getattr(p, "inv", None), "slots", None)
    return copy.deepcopy(slots) if isinstance(slots, list) else None


def _runtime0(D, dev):
    """What an act writes about the device outside its record, before the act: its telemetry ring and its locks' runtime
    (a lock the right answer has opened)."""
    did = dev.get("id")
    ring = D.logs.get(did)
    return {"log": list(ring) if ring is not None else [],
            "locks": {key: dict(r) for key, r in D.lockrt.items() if key[0] == did and isinstance(r, dict)}}


def _runtime_back(D, dev, rt0):
    """The act did not happen: its log lines are gone (their numbers are not used again: a browser may have seen them)
    and a lock it opened is as it was."""
    did = dev.get("id")
    ring = D.logs.get(did)
    if ring and list(ring) != rt0["log"]:
        _rt(D).log_n[did] = max(_rt(D).log_n.get(did, -1), ring[-1]["n"])
        ring.clear()
        ring.extend(rt0["log"])
    for key in [k for k in D.lockrt if k[0] == did]:
        if key in rt0["locks"]:
            D.lockrt[key].clear()
            D.lockrt[key].update(rt0["locks"][key])
        else:
            D.lockrt.pop(key)


def _restore(c, snap):
    dev = c.dev
    v = dev.get("v")
    dev.clear()
    dev.update(snap["dev"])
    if snap.get("rt") is not None:
        _runtime_back(c.D, dev, snap["rt"])
    inv = getattr(c.player, "inv", None)
    if snap.get("pack") is not None and inv is not None and inv.slots != snap["pack"]:
        inv.slots[:] = snap["pack"]                    # (each thing back in its own place)
        inv.version = getattr(inv, "version", 0) + 1
        _push_inv(c.D, c.conn)
    for nid, (where, ah, med) in snap["occs"].items():
        if where == "n":
            n = c.H.s.npcs.active.get(nid)
            if n is not None:
                for key, val in (("ahold", ah), ("med", med)):
                    if val is None:
                        n.d.pop(key, None)
                    elif isinstance(n.d.get(key), dict):
                        n.d[key].clear()
                        n.d[key].update(val)
                    else:
                        n.d[key] = val
        else:
            sm = c.H.s.npcs.index.get(nid)
            if sm is not None:
                for key, val in (("taken", ah), ("med", med)):
                    if val is None:
                        sm.pop(key, None)
                    else:
                        sm[key] = val
    if snap["has_eco"]:
        if isinstance(c.hive.get("eco"), dict) and isinstance(snap["eco"], dict):
            c.hive["eco"].clear()
            c.hive["eco"].update(snap["eco"])
        else:
            c.hive["eco"] = snap["eco"]
    else:
        c.hive.pop("eco", None)
    c.hive["lumen"] = snap["lumen"] if snap["lumen"] is not None else c.hive.get("lumen")
    if snap["alarm"] is _MISSING:
        c.hive.pop("alarm", None)
    else:
        c.hive["alarm"] = snap["alarm"]
    for key, val in (snap.get("known") or {}).items():
        if val is _MISSING:
            c.hive.pop(key, None)
        elif isinstance(val, dict) and isinstance(c.hive.get(key), dict):
            c.hive[key].clear()
            c.hive[key].update(val)
        elif isinstance(val, list) and isinstance(c.hive.get(key), list):
            c.hive[key][:] = val
        else:
            c.hive[key] = val
    if v != dev.get("v") and c.D is not None:          # (the act had shown its state already: shown again as it is)
        dev["v"] = v
        try:
            c.D.touch(dev, now=True)
        except Exception:
            errors.report("a Hollow device panel: showing an undone act", who=dev.get("id"))


# ====================================================================== live values (CONTROLS 2.6)
def tick_live(D, real_now=None, force=False):
    """From Devices.step (WP-21) every 0.5 real s: the overload fuses, the sparkline rings, and for every open panel
    the values its browser sees that changed (hdev_live) - a panel whose player walked beyond 9 m, died, or whose device
    is gone is closed.  Returns how many live messages went out."""
    rt = _rt(D)
    real = _real(D, D.H) if real_now is None else float(real_now)
    if not force and real - rt.t_live < LIVE_EVERY - 1e-9:
        return 0
    rt.t_live = real
    try:
        tick_fuses(D)
    except Exception:
        errors.report("a Hollow device panel: the overload fuses")
    try:
        sample_traces(D, real)
    except Exception:
        errors.report("a Hollow device panel: the sparkline rings")
    p = D.s.player
    sent = 0
    for key, (conn, cell) in list(D.panels.items()):
        hive, dev = _at(D, cell)
        if dev is None or not _alive(p) or not _near(p, cell, PANEL_R):
            close(D, conn)
            continue
        try:
            if _live(D, conn, tuple(cell)) is not None:
                sent += 1
        except Exception:
            errors.report("a Hollow device panel: a live update", who=dev.get("id"))
    return sent


def on_push(D, dev):
    """A device changed (Devices.push, or an act): its open panels are updated at once."""
    _rt(D)
    for key, (conn, cell) in list(D.panels.items()):
        hive, d2 = _at(D, cell)
        if d2 is dev or (d2 is not None and d2.get("id") == dev.get("id")):
            try:
                _live(D, conn, tuple(cell))
            except Exception:
                errors.report("a Hollow device panel: a push", who=dev.get("id"))


def _delta(v, cur):
    """A log's or a spark's change since the browser's cursor: ({"add": new} or {"all": ...}, the new cursor), or
    (None, cursor) when nothing is new."""
    a = v["all"]
    if "n" in v:
        total = v["n"]
        if not isinstance(cur, tuple) or cur[0] != "n":
            return {"all": a}, ("n", total)
        new = total - cur[1]
        if new <= 0:
            return None, cur
        return ({"add": a[-new:]} if new <= len(a) else {"all": a}), ("n", total)
    last = a[-1].get("n", -1) if a and isinstance(a[-1], dict) else -1
    if not isinstance(cur, tuple) or cur[0] != "log":
        return {"all": a}, ("log", last)
    new = [x for x in a if isinstance(x, dict) and x.get("n", -1) > cur[1]]
    if not new:
        return None, cur
    return {"add": new}, ("log", last)


def _live(D, conn, cell, force=False, focus=None, tab=None):
    off = D.offers.get(id(conn))
    if not isinstance(off, Offer) or off.anchor != cell:
        return None
    hive, dev = _at(D, cell)
    if dev is None:
        return None
    k, C = kind_of(dev, D.H, hive)
    S = struct(C, dev.get("slots", 0), dev.get("var"))
    f = off.focus if focus is None else focus
    t = off.tab if tab is None else tab
    if S.sig != off.sig:
        return send_open(D, conn, cell, first=False, focus=f, tab=t)
    f, t = view_of(C, S, dev, f, t)
    c = Ctx(D.H, hive, dev, k, C, f, D).shared()
    vals = _values(c, S, t)
    new_off = offer(D.H, hive, dev, vals, f, t, off.rows, D, cell, S, c)
    D.offers[id(conn)] = new_off
    _check_hold(D, conn, new_off)
    cache = D.sent.get(id(conn))
    if not isinstance(cache, dict):
        cache = {}
    if cache.get("_focus") != f:
        for w, e in S.index.items():
            if e.scope == "slot":
                cache.pop(w, None)
    out = {}
    for w, v in vals.items():
        if _incremental(v):
            d, mark = _delta(v, cache.get(w))
            if d is not None:
                out[w] = d
            cache[w] = mark
        elif cache.get(w, _MISSING) != v:
            out[w] = v
            cache[w] = v
    changed_view = (f, t) != (cache.get("_focus"), cache.get("_tab"))
    cache["_focus"], cache["_tab"], cache["_sig"] = f, t, S.sig
    D.sent[id(conn)] = cache
    if not out and not force and not changed_view:
        return None
    m = {"t": "hdev_live", "pos": list(cell), "sig": S.sig, "v": int(dev.get("v", 1) or 1),
         "rt": PM.round_d(c.rt, 2), "focus": f, "tab": t, "vals": out}
    _send(D, conn, m)
    return m


def sample_traces(D, real):
    """The sparkline rings (CONTROLS 2.6): every device within 32 m of the player samples its spark widgets every
    `every` real s into a runtime ring (so a panel opens with history); beyond 48 m a ring is dropped."""
    rt = _rt(D)
    tr = D.traces
    p = D.s.player
    try:
        px, pz = float(p.pos[0]), float(p.pos[2])
    except Exception:
        return
    for did in list(tr):
        hive, dev = D.get(did) if hasattr(D, "get") else (None, None)
        if dev is None or (dev["a"][0] + 0.5 - px) ** 2 + (dev["a"][2] + 0.5 - pz) ** 2 > TRACE_DROP ** 2:
            tr.pop(did, None)
    for cell, did in list((getattr(D, "by_cell", None) or {}).items()):
        if (cell[0] + 0.5 - px) ** 2 + (cell[2] + 0.5 - pz) ** 2 > TRACE_R ** 2:
            continue
        hive, dev = D.get(did)
        if dev is None:
            continue
        C = compiled(dev.get("kind"))
        if C is None:
            continue
        S = struct(C, dev.get("slots", 0), dev.get("var"))
        sparks = [e for e in S.index.values() if e.kind == "spark" and e.src is not None]
        if not sparks:
            continue
        k = _dv().KINDS.get(dev.get("kind"))
        whole = Ctx(D.H, hive, dev, k, C, None, D).shared()
        for e in sparks:
            places = [None] if e.scope != "slot" else [i for i, o in enumerate(dev.get("occ") or ()) if o]
            for pl in places:
                key = (did, e.w, pl)
                if real - rt.t_trace.get(key, -1e9) < float(e.wd.get("every", 1.0)) - 1e-9:
                    continue
                rt.t_trace[key] = real
                try:
                    v = q(e.src(whole.at(pl)), e.dec)
                except Exception:
                    v = None
                ring = tr.setdefault(did, {}).setdefault((e.w, pl), {"d": collections.deque(maxlen=int(e.wd.get(
                    "n", 60))), "n": 0})
                ring["d"].append(v)
                ring["n"] += 1


def log(D, dev, key, tone=0, **params):
    """Devices.log (CONTROLS 2.13): a telemetry entry {t, g, text, tone, n} - the glyph line of its key and numbers,
    its translation from panel_text.LOG - into the device's runtime ring (16) and so to every open panel's next live
    message.  Params: names, places and numbers only.  Logs are not saved."""
    _rt(D)
    kind = dev.get("kind")
    tpl = T.log_template(kind, key)
    nums = T.numbers_of(tpl, params) if tpl else []
    ring = D.logs.get(dev.get("id"))
    if ring is None:
        ring = D.logs[dev.get("id")] = collections.deque(maxlen=LOG_MAX)
    n = max(ring[-1]["n"] if ring else -1, _rt(D).log_n.get(dev.get("id"), -1)) + 1
    try:
        now = float(D.H.now())
    except Exception:
        now = 0.0
    e = {"t": PM.round_d(now, 1), "g": PM.glyph_line(key, nums), "text": T.log_text(kind, key, params),
         "tone": tone if tone in (0, 1, 2, 3) else 0, "n": n}
    ring.append(e)
    return e


def logged(H, dev, key, tone=0, **params):
    """A kind's own line in its device's log (Devices.log), from any of its hooks: her name as first_name gives it, places,
    items and numbers only; its words are the kind's Controls(logs={key: template}).  Nothing with no device manager."""
    f = getattr(getattr(H, "devices", None), "log", None)
    return f(dev, key, tone, **params) if callable(f) else None


def first_name(who):
    """The name a log line calls her by: her given name (who: an NPC, her index mirror or record, or her id)."""
    nm = getattr(who, "name", None) or (who.get("name") if isinstance(who, dict) else who if isinstance(who, str) else None)
    return (str(nm or "").split() or ["someone"])[0][:40]


def tick_fuses(D):
    """The overload's fuse (CONTROLS 3.6): 5 clock s after the governor is pushed past its stop, a device still empty
    breaks (ECONOMY's broken state; sparks and a shriek, no flash; a bang heard; alarm +0.15); anyone put in meanwhile
    and the governor drops back - nothing breaks."""
    rt = _rt(D)
    H = D.H
    try:
        now = float(H.now())
    except Exception:
        return
    for did in list(rt.fuses):
        hive, dev = D.get(did)
        ov = dev.get("ov") if dev is not None else None
        if not isinstance(ov, dict) or not _fin(ov.get("fuse")):
            rt.fuses.discard(did)
            continue
        if any(dev.get("occ") or ()):
            ov.pop("fuse", None)
            rt.fuses.discard(did)
            log(D, dev, "fuse_dropped")
            D.touch(dev, now=True)
            on_push(D, dev)
            continue
        if now < float(ov["fuse"]):
            continue
        by = ov.get("by")
        ov.pop("fuse", None)
        rt.fuses.discard(did)
        r = apply_effect(H, hive, dev, "break", by)
        if isinstance(r, dict) and r.get("ok") is False:       # (refused: it did not break, and nothing says it did)
            log(D, dev, "fuse_dropped")
            D.touch(dev, now=True)
            on_push(D, dev)
            continue
        pos = _dev_pos(dev)
        if not AL.hidden(H, by):
            try:
                from .dev_cradle import fx
                fx(H, {"t": "fx", "kind": "hollow_overload", "pos": pos}, pos)
            except Exception:
                errors.report("a Hollow device panel: the overload's sparks")
        AL.raise_alarm(H, hive, "noise", OVERLOAD_ALARM, by, pos=pos, noise=("bang", 1.0))
        log(D, dev, "broken", tone=3)
        D.touch(dev, now=True)
        on_push(D, dev)


# ====================================================================== find (CONTROLS 2.11)
def _fold(s):
    return "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch)).casefold()


def _town_name(H, tid):
    try:
        t = (H.s.town_by_id or {}).get(tid)
        return t.get("name") if isinstance(t, dict) else None
    except Exception:
        return None


def census_rows(H, hive, q_, by, D=None):
    """The census rows matching a query (only what the bands report: hive["census"]): by name, by town, or the kin of
    a name ("find the family of Mara Holt")."""
    cz = hive.get("census")
    if not isinstance(cz, dict):
        return []
    idx = H.s.npcs.index
    try:
        now = float(H.now())
    except Exception:
        now = 0.0
    fq = _fold(q_)
    out = []
    for band, rec in cz.items():
        if not isinstance(rec, dict):
            continue
        nid = rec.get("nid")
        sm = idx.get(nid) or {}
        name = str(sm.get("name") or rec.get("name") or nid or band)
        town = _town_name(H, sm.get("town")) or ""
        note = None
        if by == "name":
            ok = fq in _fold(name)
        elif by == "town":
            ok = bool(town) and fq in _fold(town)
        else:
            ok = False
            for kid in list(sm.get("kin") or []) + ([sm.get("partner")] if sm.get("partner") else []):
                kn = (idx.get(kid) or {}).get("name") if isinstance(kid, str) else None
                if kn and fq in _fold(str(kn)):
                    ok, note = True, T.TEXT["kin_of"].format(name=str(kn)[:40])
                    break
        if not ok:
            continue
        place = None
        did = rec.get("dev")
        if did and D is not None:
            _h, d2 = D.get(did)
            if d2 is not None:
                place = T.label(d2.get("kind"), getattr(_dv().KINDS.get(d2.get("kind")), "label", d2.get("kind")))
        pos = rec.get("pos") or []
        t = rec.get("t")
        row = {"id": str(band), "band": str(band), "name": name[:60], "town": town[:60],
               "tone": 5 if rec.get("dim") or rec.get("silent") else 0, "deck": rec.get("deck"),
               "place": place, "ago": T.TEXT["seen"].format(ago=T.ago_words(now - float(t))) if _fin(t) else None,
               "pos": [q(pos[0], 1), q(pos[2], 1)] if isinstance(pos, (list, tuple)) and len(pos) >= 3 else None,
               "acts": [], "_rec": rec, "_nid": nid}
        if note:
            row["note"] = note
        out.append(row)
    out.sort(key=lambda r: (_fold(r["name"]), r["band"]))
    return out


def _own_hook(k, name):
    """A kind's own hook - defined by its class, not by the framework's Kind (whose defaults the engine knows)."""
    f = getattr(type(k), name, None)
    try:
        base = getattr(_dv().Kind, name, None)
    except Exception:
        base = None
    if f is None or f is base:
        return None
    return getattr(k, name)


def find(D, conn, cell, msg):
    """hdev_find {pos, q, by, page, rid} (CONTROLS 2.11): at most 4 a real second; the query stripped, at most 32
    printable characters, name and town at least two letters; 10 rows a page sorted by name; each row offers the row
    verbs its state allows (the offers gain them).  Answers hdev_found and hdev_result."""
    rt = _rt(D)
    rid = _rid(msg.get("rid"))
    hive, dev = _at(D, cell)
    off = D.offers.get(id(conn))
    if dev is None or not isinstance(off, Offer) or off.anchor != tuple(cell):
        _count_refused(D, None, "find", "no panel of this device open")
        return _result(D, conn, cell, rid, "find", None, "stale")
    k, C = kind_of(dev, D.H, hive)
    if not C.find:
        _count_refused(D, k, "find", "no find on this kind")
        return _result(D, conn, cell, rid, "find", None, "refused")
    real = _real(D, D.H)
    dq = rt.finds.setdefault(id(conn), collections.deque())
    while dq and dq[0] <= real - 1.0:
        dq.popleft()
    if len(dq) >= FIND_RATE:
        return _result(D, conn, cell, rid, "find", None, "busy")
    dq.append(real)
    qq, by, page = msg.get("q"), msg.get("by", "name"), msg.get("page", 0)
    page = _intlike(page) if page is not None else 0
    if not isinstance(qq, str) or by not in C.find["modes"] or page is None or page < 0 or page > 1000:
        _count_refused(D, k, "find", "bad arg")
        return _result(D, conn, cell, rid, "find", None, "bad")
    qq = qq.strip()
    if len(qq) > FIND_Q_MAX or not qq.isprintable():
        _count_refused(D, k, "find", "bad arg")
        return _result(D, conn, cell, rid, "find", None, "bad", T.TEXT["query_bad"])
    if by in ("name", "town") and len(qq) < 2:
        return _result(D, conn, cell, rid, "find", None, "precondition", T.TEXT["two_letters"])
    rows = None
    f = _own_hook(k, "find")
    try:
        if f is not None:
            rows = f(D.H, hive, dev, qq, by, page)      # (a kind's own find: the Shelf Ward reads its gallery)
        if rows is None:
            rows = census_rows(D.H, hive, qq, by, D)
    except Exception:
        errors.report("a Hollow device panel: a find", who=dev.get("id"))
        rows = []
    rows = [r for r in (rows or []) if isinstance(r, dict) and isinstance(r.get("band"), str)]
    total = len(rows)
    pages = max(1, (total + FIND_PAGE - 1) // FIND_PAGE)
    page = min(page, pages - 1)
    rows = rows[page * FIND_PAGE:(page + 1) * FIND_PAGE]
    c = Ctx(D.H, hive, dev, k, C, None, D, D.s.player.id, conn)
    for r in rows:
        c.row = r
        r["acts"] = [a for a in C.find["acts"] if why_not(c, C.verbs[a], None) is None]
    c.row = None
    pub = [{kk: vv for kk, vv in r.items() if not kk.startswith("_")} for r in rows]
    off.rows = pub
    for key in [x for x in off.entries if x[0] in C.find["acts"]]:
        off.entries.pop(key, None)
    for a in C.find["acts"]:
        ok = frozenset(r["band"] for r in pub if a in r["acts"])
        if ok:
            off.entries[(a, None)] = ArgOffer("set", ok, float(C.verbs[a].hold or 0.0))
    _send(D, conn, {"t": "hdev_found", "pos": list(cell), "rid": rid, "q": qq, "by": by, "page": page, "pages": pages,
                    "total": total, "rows": pub})
    return _result(D, conn, cell, rid, "find", None, "ok",
                   T.TEXT["found"].format(n=total) if total else T.TEXT["found_none"])


# ====================================================================== cosmetics and presets (CONTROLS 2.12)
def clean_cfg(C, raw, cur):
    """v2 clean_cfg: exactly the declared keys (missing ones at their defaults); a message of more than 32 keys changes
    nothing (panel_math.clean_cos, the Display Stand's rules)."""
    cfg, _ = PM.clean_cos(C.cos_fields, raw, cur)
    return cfg


def cfg(D, conn, cell, msg):
    """hdev_cfg {pos, cfg, final}: the device's looks (dev["cfg"] only - never a body, a mind or perception)."""
    hive, dev = _at(D, cell)
    if dev is None:
        return False
    raw = msg.get("cfg")
    if not isinstance(raw, dict) or len(raw) > PM.CFG_KEYS_MAX:
        return False
    k, C = kind_of(dev, D.H, hive)
    new = clean_cfg(C, raw, dev.get("cfg"))
    if new != dev.get("cfg"):
        dev["cfg"] = new
        try:
            D.touch(dev, now=bool(msg.get("final")))
        except Exception:
            pass
        return True
    return False


def _store(p):
    st = getattr(p, "hdev_presets", None)
    if not isinstance(st, dict):
        st = {}
        try:
            p.hdev_presets = st
        except Exception:
            pass
    return st


def _kind_C(D, kind, dev=None, hive=None):
    if dev is not None:
        return kind_of(dev, D.H, hive)[1]
    C = compiled(kind)
    if C is None:
        k = _dv().KINDS.get(kind)
        C = legacy_controls(k, D.H, None, None) if k is not None else None
    return C


def preset(D, conn, cell, msg):
    """hdev_preset {pos, op load / save / delete / reset, name}: the built-in presets of the kind and the player's own
    (at most 8 a kind, 64 in all; a built-in name refused).  Answers hdev_presets {kind, list}."""
    op = msg.get("op")
    hive, dev = _at(D, cell) if cell is not None else (None, None)
    kind = dev.get("kind") if dev is not None else msg.get("kind")
    if not isinstance(kind, str):
        return None
    C = _kind_C(D, kind, dev, hive)
    if C is None:
        return None
    p = D.s.player
    store = _store(p)
    mine = store.get(kind) if isinstance(store.get(kind), dict) else {}
    name = PM.preset_name(msg.get("name"))
    note = None
    if op == "delete":
        if name is not None and name in mine:
            mine.pop(name)
            note = T.TEXT["preset_deleted"]
    elif dev is None or op not in ("load", "save", "reset"):
        return None
    elif op == "reset":
        dev["cfg"] = PM.cos_default(C.cos_fields)
        D.touch(dev, now=True)
        note = T.TEXT["reset"]
    elif op == "load":
        src = C.presets.get(name) if name is not None else None
        if src is None and name is not None:
            src = mine.get(name)
        if src is None:
            note = T.TEXT["preset_unknown"]
        else:
            dev["cfg"] = clean_cfg(C, src, dev.get("cfg"))
            D.touch(dev, now=True)
    elif op == "save":
        total = sum(len(v) for v in store.values() if isinstance(v, dict))
        if name is None:
            note = T.TEXT["preset_name"]
        elif name in C.presets:
            note = T.TEXT["preset_builtin"]
        elif name not in mine and len(mine) >= PM.PRESET_KIND_MAX:
            note = T.TEXT["preset_kind_max"]
        elif name not in mine and total >= PM.PRESET_ALL_MAX:
            note = T.TEXT["preset_all_max"]
        else:
            mine[name] = clean_cfg(C, dev.get("cfg"), dev.get("cfg"))
            store[kind] = mine
            note = T.TEXT["preset_saved"]
    if mine:
        store[kind] = mine
    else:
        store.pop(kind, None)
    if note:
        _send(D, conn, {"t": "notify", "kind": "info", "text": note})
    m = {"t": "hdev_presets", "kind": kind, "list": _presets_list(p, C)}
    _send(D, conn, m)
    return m


def clean_hdev_presets(raw):
    """The player's own presets as saved (sim/player.py from_dict, WP-21): unknown kinds dropped, names cleaned (a
    built-in's name dropped), at most 8 a kind and 64 in all, each cfg cleaned by its kind's fields."""
    out = {}
    if not isinstance(raw, dict):
        return out
    total = 0
    try:
        kinds = _dv().KINDS
    except Exception:
        kinds = {}
    for kind in sorted(x for x in raw if isinstance(x, str)):
        k = kinds.get(kind)
        presets = raw[kind]
        if k is None or not isinstance(presets, dict):
            continue
        C = compiled(k) or legacy_controls(k, None, None, None)
        for name in sorted(x for x in presets if isinstance(x, str)):
            nm = PM.preset_name(name)
            if nm != name or nm in C.presets or not isinstance(presets[name], dict):
                continue
            if len(out.get(kind, {})) >= PM.PRESET_KIND_MAX or total >= PM.PRESET_ALL_MAX:
                break
            out.setdefault(kind, {})[nm] = clean_cfg(C, presets[name], None)
            total += 1
    return out
