"""The per-kind contract: one KindSpec row per Hollow device kind, validated at import (the factory design:
economy_minds.md 4.1-4.3 with integration.md 3.1's amendments; plan.md WP-03, 0.3 and 0.4).

Every kind declares in one place what it is (identity, block, placement), what it holds and how (slots, pose, body,
touches), what it makes and eats, its sessions, exits, entry gate and its own stops (a small predicate DSL), its chores,
its verbs and their effects, its mind (MindSpec), its share of the ambient record and its doctrine weights.  The rows
are plain data, one module a kind: sentient/hollow/kspec/<key>.py holds `ROW = dict(...)` and imports nothing;
kspec/__init__.py lists the kinds in block order (`KINDS`).  This module imports nothing of the game (it carries its own
copies of the few shared numbers - GAME_HOUR, the doctrines, the verb classes - and tests/test_hollow_registry.py
proves they agree), so a test, a tool or the browser harness can load it without a world.

    SPECS[k] / spec(k)          the validated row (spec(k): KeyError for an unknown kind - never silently empty)
    live(k), live_kinds()       a kind comes online by its row's `live` flag (plan 0.4): hives build only live kinds
    test(rule, ctx)             the DSL interpreter;  compile_rule(rule) -> f(ctx), the same answer from closures (cached)
    field(k, name, gen)         a field as a hive of generator `gen` reads it (a gen-1-and-2 kind's `v2` overrides)
    exit_rules, entry_rule      the Cantor's exits [(rule, to, why)] and the entry gate, per generator
    recovery_for(need, gen)     where a failing woman or a Cantor exit goes (wave 0's RECOVERY, derived)
    rested, first_station_v1, first_order_v1, doctrine_wants, prefill_fav, staff_v1, crown_order, fallback_for (gen 1)
                                the v1 tables and decisions, reproduced exactly (tests/fixtures/cantor_v1.py: R-11)
    CROWNED, kinds_making, kinds_with_hook, store_kinds, mend_kinds, staff_sources, machines, flags
                                what the other kind-naming sites read (economy_minds.md 4.5), derived from the rows
    draw_kinds, DRAW_RULE, drawn_today   the daily draw budget: one draw a game day a woman, every draw kind (audit D6)
    tone_day(k, gen)            what a game day in this kind does to her muscle tone (economy_minds.md 8.3)
    chores_for, chore_score, flow_graph, WILL_READS, will, worst_need, fallback_for (gen 2)
    dump()                      every row normalised to JSON (tools/dump_kindspec.py writes it)

The DSL (economy_minds.md 4.3).  A rule is a list of clauses, ANDed; a clause is [path, op, value]; {"any": [rule, ...]}
ORs rules (and may stand where a clause stands); None or [] always holds.  ops: < <= > >= == != in, "not in", and
"is" (truthiness: ["med.voice", "is", True]).  == != in and "not in" compare as JSON does: True and False equal only
themselves, never 1 or 0 (["dev.st.on", "==", False] is v1's `st.get("on") is False`).  A path names one value of the
context ctx = {"med", "body", "mind",
"ah", "dev", "hive", "taken", "idx", "notes", "ledger", "held_h", "now", "rng", "waive"} (context() builds one):
  * every path is declared in PATHS (an exact path) or under one of PREFIXES (an open namespace: ah.*, dev.st.*, ...);
    a rule naming any other path is refused by the validator, so every row is checked at import;
  * a missing value reads as the path's documented default (med.hb 0, med.tone 0.8, med.bone 1 ...); an ordered
    comparison of a value that is not a finite number reads the default instead (junk reads as the default);
  * body.* and mind.* are her live body and feelings - in the world only: with no body (out of the world) a clause on
    them is False, whatever its op;
  * "roll" draws ctx["rng"].random() when (and only when) its clause is evaluated - short-circuited left to right, so a
    rule draws exactly as many numbers as the v1 code it replaces (no rng: 1.0, nothing is rolled under);
  * a clause whose path is in ctx["waive"] holds (F-11: a purged cradle waives med.hush).

Validation (_K(**fields), at import): an unknown field, DSL path, op, resource, verb class (VERB_CLASSES + ("hive",)),
effect key (integration 3.9's grammar), posture, session kind or caste is a ValueError naming the kind and the field;
body.conscious_floor must be 0.0 (F-4); a pose tuple must hold one pose a slot; a live row is checked strictly (every
field a kind needs, every field a holding kind needs), a stub leniently (identity, placement, block, slots, pose, tier,
st - plan 0.4, WP-31).
"""
import importlib
import json
import math
import re
import sys

GAME_HOUR = 50.0                    # clock seconds a game hour (== sentient.life.memory.GAME_HOUR: tested)
GAME_DAY = 24.0 * GAME_HOUR
NEVER_H = 1.0e9                     # "hours since" something that never happened

# ====================================================================== vocabulary
DOCTRINES = ("harvest", "labor", "archive", "transport", "choir")     # == sentient.hollow.DOCTRINES (tested)
SIZES = ("small", "medium", "large")
TIERS = ("A", "B", "C", "old")      # old: the 14 kinds of the first hives (v1)
GENS = (1, 2)                       # hive generators (hive["gen"]): 1 the frozen v1 hives, 2 the factory
DECKS = (0, 1, 2, 3)                # 0 the surface, 1-3 the factory's decks (integration N-1)
SHAPES = ("cube", "carpet", "stool", "chair", "chain")                # an anchor block's shape (blocks.py)
VERB_CLASSES = ("info", "care", "sabotage", "release", "loot", "cosmetic")   # == devices.VERB_CLASSES (tested)
HIVE_VERB = "hive"                  # a verb the hive's own hand uses (restart, unjam ...): never a player's
CLASSES = VERB_CLASSES + (HIVE_VERB,)
POSTURES = ("standing", "seated", "reclined", "lying", "curled", "walking", "working", "free")
SESSION_KINDS = ("session", "shift", "stay", "pass", "appointment", "hold", "transit")
CASTES = ("cantor", "mask", "pilot", "seeker", "reaper", "keeper", "wright", "sentinel", "drone")   # == hollow.CASTES
MULT = ("rhythm", "perfusion", "tone", "anatomy", "hands", "upgrade", "calm", "heat", "fault", "grip")   # ECONOMY 2.7
ADJACENT = (None, "row", "ring", "tier", "pair", "string")
MIND_CLASSES = ("resisting", "urgent", "quiet")
BANDS = ("full", "dim", "shed", "release", "failed")                  # a deck's power band, best first (ECONOMY 2.5)
GENERIC_ST = ("on", "fault", "broken", "gr", "clue")                  # tile keys every kind may publish (N-7)
# the 32 documented hold.m modes (docs/hollow.md; poses.js MODES): every new internal mode maps onto one of these
DOC_MODES = ("struggle", "panic", "plead", "call", "defiant", "endure", "watch", "talk", "sag", "despair", "doze", "limp",
             "engaged", "dream", "faint", "count", "claustro", "listen", "shield", "drift", "relive", "haze", "calm", "hum",
             "break", "speak", "silence", "work", "resist", "walk", "slump", "terror")
# what a recovery kind treats (its recovery row's "treats"): the vital floor's six vitals, then the Cantor's exits' needs
VITALS = ("blood", "water", "food", "air", "cold", "heat")            # == devices.FLOOR's keys (tested)
NEEDS = VITALS + ("plasma", "hb", "plt", "strain", "energy", "hoarse", "injury", "bone")
# the 33 kinds of the factory (selection.md, plan Appendix B, in block order 563-595): a row's exit may name one before
# its row exists (WP-31 writes the stubs); kspec/__init__.py lists them once they do
FACTORY_KEYS = ("carousel", "tally", "shelfward", "censer", "carillon", "lavage", "drover", "consoler", "mimic", "lexicon",
                "ignition", "lung", "orrery", "spinneret", "thorn", "bellows", "bloom", "orchard", "arbour", "inmost",
                "lattice", "murmur", "galvanic", "stepmill", "galley", "yoke", "palate", "somnarium", "mindseye",
                "mirrorhands", "throatway", "vigil", "ganglion")
# the parts of her a device may touch (docs/hollow.md, the hard rules): life/body.PARTS' names but those it marks as never
# to be touched - this module reads nothing of the game, so test_hollow_kept.py holds the two together
TOUCHABLE = ("head", "neck", "abdomen", "back", "l_upper_arm", "r_upper_arm", "l_forearm", "r_forearm", "l_hand", "r_hand",
             "l_thigh", "r_thigh", "l_shin", "r_shin", "l_foot", "r_foot")
# the anchor blocks' ids (audit 3.2; world/blocks.py), each run in KINDS order: the OLD_KINDS kinds of the first hives from
# FIRST_ID, the factory's from FACTORY_ID - apart, for the androids' blocks came between and ids never move
OLD_KINDS = 14
FIRST_ID = 472                      # berth
FACTORY_ID = 563                    # carousel

# resources (integration 3.6): the lines, the stocks, the knowledge - every makes / eats / stores / tray key is one
LINES = ("sap", "pneuma", "water", "charge", "brine", "torque", "rhythm", "flow", "temper", "nerve", "calm", "heat",
         "light", "mainspring", "power")
STOCKS = ("haem", "clotsilk", "ichor", "serum", "towndust", "bloom", "salt", "resin", "designs", "gel", "food", "plates",
          "silk", "gems", "geodes", "crowns", "tools", "medicine", "lumen", "faces", "reach", "money", "hoard")
KNOWLEDGE = ("reflex", "anatomy", "mimic", "lexicon", "reckon", "hands", "gel_q", "home", "designs_p", "seen", "ledger",
             "grade", "census", "known", "known_places", "lures", "voices")
RESOURCES = LINES + STOCKS + KNOWLEDGE
_RES = frozenset(RESOURCES)
CAP_VOL = _RES | {"ml"}             # a session's volume cap: a resource's units, or ml of her blood drawn (the frame)
SAB_FLOOR = {"sap": 0.2, "flow": 0.2, "rhythm": 0.3}                 # line_zero's floor (else 0): integration 3.9
STALE = ("ledger", "lexicon", "designs", "hands", "reel", "home", "reading", "voice", "face", "alloc")

# her lasting med record (n.d["med"] in the world, sm["med"] out of it) and each field's documented default
MED_DEFAULTS = {
    "plasma": 0.0, "bone": 1.0, "hush": 0.0, "strain": 0.0, "hoarse": 0.0, "voice": False, "mark": None, "memgap": [],
    "tone": 0.8, "hb": 0.0, "plt": 0.0, "titre": 0.0, "dose": {}, "mob": {}, "draw_t": None, "grade": {}, "band": None,
    "calls": {},
}
GRADES = ("build", "stamina", "voice", "nerve", "mind")
BODY_DEFAULTS = {                   # her live body (life/body.py Body), in the world only
    "blood_loss": 0.0, "consciousness": 1.0, "hr": 70.0, "sys_bp": 118.0, "spo2": 98.0, "temp": 37.0, "energy": 1.0,
    "hunger": 0.15, "thirst": 0.15, "nausea": 0.0, "pain": 0.0, "sedation": 0.0, "dehyd": 0.0, "starve": 0.0,
    "hygiene": 0.9, "bone": 1.0, "stamina": 1.0, "unconscious": False,
    "bleeding": 0.0, "head_pain": 0.0, "fracture": False,             # (derived: total bleed, the head's pain, any break)
}
DEV_DEFAULTS = {                    # the device record (hive["devices"][id])
    "on": True, "jam": False, "fault": False, "broken": False, "slots": 1, "deck": 1, "wear": 0.0, "up": 0, "out": 0,
    "p_low": False,                 # a dial below the hive's setting (the panel engine keeps it: G-8's service)
    "occ": 0, "free": 0, "sab": False, "svc_h": NEVER_H, "mask": False,   # (derived: occupied, free, a sabotage record,
}                                                                     #  hours since the last service, a face growing)
HIVE_DEFAULTS = {                   # the hive record
    "alarm": 0.0, "power": 1.0, "lumen": 0, "doctrine": None, "size": None, "gen": 1, "reach": 0.5, "faces": 0,
    "money": 0.0,
    "pw": 1.0, "band": 0,           # (derived: the device's deck bank and its band index in BANDS - F-7's deck_index)
    "walls": 0,                     # (derived: the broken walls waiting to be mended - eco["growth"]["walls"], G-19)
}
TAKEN_KEYS = ("read", "voice", "stage", "how", "hive", "mark")       # her taken record (taken.*) / the index's (idx.*)


def _paths():
    p = {}
    for k, v in MED_DEFAULTS.items():
        if k not in ("dose", "mob", "grade", "draw_t", "memgap", "calls"):
            p["med." + k] = v
    p.update({"med.draw_h": NEVER_H, "med.calls": 0.0, "med.memgap": 0, "med.marrow": 0.0,
              "med.dose.n": 0, "med.dose.bar": False, "med.dose.h": NEVER_H,
              "med.mob.n": 0, "med.mob.bar": False, "med.mob.days": NEVER_H})
    for g in GRADES:
        p["med.grade." + g] = 0.5   # (the population mean until she is graded)
    for k, v in BODY_DEFAULTS.items():
        p["body." + k] = v
    for k, v in DEV_DEFAULTS.items():
        p["dev." + k] = v
    for k, v in HIVE_DEFAULTS.items():
        p["hive." + k] = v
    for k in TAKEN_KEYS:
        p["taken." + k] = None
        p["idx." + k] = None
    p.update({"held_h": 0.0, "now": 0.0, "roll": 1.0,
              "world": 0,                       # (1: she is in the world, her body there to be read; 0: out of it, or nobody)
              "dev.st.on": True, "dev.st.fault": False, "dev.st.broken": False})      # (a tile that does not say: it runs)
    return p


PATHS = _paths()                    # every exact path -> its default
PREFIXES = {                        # open namespaces -> the default of any key under them
    "ah.": 0.0,                     # her hold record (n.d["ahold"]): the kind's own counters and flags
    "mind.": 0.0,                   # her feelings (n.mind.emotions), in the world only
    "dev.st.": None,                # the tile's published state (checked against the row's own st keys)
    "dev.proc.": None,              # the kind's private process (dev["proc"])
    "dev.p.": None,                 # the dials (dev["p"])
    "dev.tray.": 0,                 # the trays (dev["tray"][res]; res checked)
    "hive.line.": 0.0,              # hive["eco"]["line"][line] (per-deck lines at the device's deck; line checked)
    "hive.stock.": 0.0,             # hive["eco"]["stock"][res] (lumen: hive["lumen"]; res checked)
    "notes.": 0.0,                  # the hive's notes on her (hive["notes"][nid])
    "ledger.": None,                # her ledger entry (hive["ledger"][nid]; ledger.g.<grade>)
}
DIAL = None                         # (devices sets it: panel.dial(dev, name, slot) - what a dev.p.<dial> path reads)
_WORLD_ONLY = ("body", "mind")
OPS = ("<", "<=", ">", ">=", "==", "!=", "in", "not in", "is")
_ORDERED = ("<", "<=", ">", ">=")
_NAME = re.compile(r"^[a-z_][a-z0-9_]*$")
_PATH = re.compile(r"^[a-z_][a-z0-9_]*(\.[a-z_][a-z0-9_]*)*$")


# ====================================================================== small helpers
def _fin(v):
    """A finite real number (bools are not numbers here), else None."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    return v if math.isfinite(v) else None


def _get(obj, key, dflt=None):
    if obj is None:
        return dflt
    if isinstance(obj, dict):
        return obj.get(key, dflt)
    return getattr(obj, key, dflt)


def _hours_since(t, now, per=GAME_HOUR):
    t, now = _fin(t), _fin(now)
    if t is None or now is None:
        return NEVER_H
    return max(0.0, (now - t) / per)


def deck_index(dev):
    """The deck a device draws power and lines from, 0..2 (F-7: the surface and a v1 device read deck 1).  A deck that
    is no deck - missing, a word, NaN, an infinity (json.loads reads `Infinity` from a save) - reads deck 1 too: junk
    reads as the default, it never raises."""
    try:
        d = int(_get(dev, "deck", 1) or 1)
    except (TypeError, ValueError, OverflowError):
        d = 1
    return max(1, min(3, d)) - 1


def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


# ====================================================================== the DSL: path resolution
_MISSING = object()                 # a body or feeling clause out of the world: the clause is False


def _med_derived(name, med, ctx):
    now = ctx.get("now")
    if name == "draw_h":
        return _hours_since(_get(med, "draw_t"), now)
    if name == "calls":
        calls = _get(med, "calls")
        vals = [_fin(v) for v in calls.values()] if isinstance(calls, dict) else []
        vals = [v for v in vals if v is not None]
        return max(vals) if vals else 0.0
    if name == "memgap":
        g = _get(med, "memgap")
        return len(g) if isinstance(g, (list, tuple)) else 0
    if name == "marrow":
        mob = _get(med, "mob")
        t = _fin(_get(mob, "t")) if isinstance(mob, dict) else None
        n = _fin(now)
        if t is None or n is None:
            return 0.0
        return clamp((n - t) / (48.0 * GAME_HOUR))
    raise KeyError(name)


def _getter(path):
    """A function ctx -> the raw value of this path (or its default; _MISSING for a world-only path out of the world).
    ValueError for a path that is not declared."""
    fn = _GETTERS.get(path)
    if fn is None:
        fn = _GETTERS[path] = _make_getter(path)
    return fn


_GETTERS = {}


def path_default(path):
    if path in PATHS:
        return PATHS[path]
    for pre, d in PREFIXES.items():
        if path.startswith(pre) and len(path) > len(pre):
            return d
    raise ValueError("unknown DSL path %r" % (path,))


def _make_getter(path):
    if not isinstance(path, str) or not _PATH.match(path):
        raise ValueError("unknown DSL path %r" % (path,))
    dflt = path_default(path)                  # (raises for an unknown path)
    parts = path.split(".")
    root = parts[0]
    if root in ("held_h", "now"):
        return lambda ctx, r=root, d=dflt: ctx.get(r, d)
    if root == "world":
        return lambda ctx: 1 if ctx.get("body") is not None else 0
    if root == "roll":
        def roll(ctx):
            rng = ctx.get("rng")
            return rng.random() if rng is not None else 1.0
        return roll
    if root == "med":
        if parts[1] in ("draw_h", "calls", "memgap", "marrow") and len(parts) == 2:
            return lambda ctx, n=parts[1]: _med_derived(n, ctx.get("med"), ctx)
        if parts[1] == "dose" and parts[2] == "h":
            return lambda ctx: _hours_since(_get(_get(ctx.get("med"), "dose"), "t"), ctx.get("now"))
        if parts[1] == "mob" and parts[2] == "days":
            return lambda ctx: _hours_since(_get(_get(ctx.get("med"), "mob"), "last"), ctx.get("now"), GAME_DAY)
        if len(parts) == 3:                    # med.dose.n, med.grade.nerve ...
            def sub(ctx, a=parts[1], b=parts[2], d=dflt):
                inner = _get(ctx.get("med"), a)
                return _get(inner, b, d) if isinstance(inner, dict) else d
            return sub
        return lambda ctx, k=parts[1], d=dflt: _get(ctx.get("med"), k, d)
    if root == "body":
        k = parts[1]

        def body(ctx, k=k, d=dflt):
            b = ctx.get("body")
            if b is None:
                return _MISSING
            if k == "bleeding":
                tb = getattr(b, "total_bleed", None)
                if callable(tb):
                    return tb()
                ps = _get(b, "parts")
                return sum((_fin(_get(p, "bleed", 0.0)) or 0.0) for p in ps.values()) if isinstance(ps, dict) else d
            if k == "head_pain":
                ps = _get(b, "parts")
                return _get(ps.get("head"), "pain", d) if isinstance(ps, dict) else d
            if k == "fracture":
                ps = _get(b, "parts")
                return any(bool(_get(p, "frac", False)) for p in ps.values()) if isinstance(ps, dict) else d
            if k == "blood_loss" and isinstance(b, dict) and "blood_loss" not in b:
                bl, bm = _fin(b.get("blood")), _fin(b.get("blood_max"))
                return 1.0 - bl / bm if bl is not None and bm else d
            return _get(b, k, d)
        return body
    if root == "mind":
        def feel(ctx, k=parts[1], d=dflt):
            m = ctx.get("mind")
            return _MISSING if m is None else _get(m, k, d)
        return feel
    if root == "ah":
        return lambda ctx, k=".".join(parts[1:]), d=dflt: _get(ctx.get("ah"), k, d)
    if root == "dev":
        k = parts[1]
        if k == "p" and len(parts) == 3:            # (a dial: as it is set, the hive's setting where nobody moved it)
            def turned(ctx, b=parts[2]):
                dv = ctx.get("dev")
                if DIAL is None or not isinstance(dv, dict):
                    return _get(_get(dv, "p"), b)
                return DIAL(dv, b, _get(ctx.get("ah"), "slot"))
            return turned
        if k in ("st", "proc", "tray") and len(parts) == 3:
            def sub(ctx, a=k, b=parts[2], d=dflt):
                inner = _get(ctx.get("dev"), a)
                return _get(inner, b, d) if isinstance(inner, dict) else d
            return sub

        def dev(ctx, k=k, d=dflt):
            dv = ctx.get("dev")
            if dv is None:
                return d
            if k in ("occ", "free"):
                occ = _get(dv, "occ")
                held = sum(1 for o in occ if o) if isinstance(occ, (list, tuple)) else 0
                if k == "occ":
                    return held
                n = _fin(_get(dv, "slots", 1))
                return max(0, int(n) - held) if n is not None else 0
            if k == "sab":
                return bool(_get(dv, "sab"))
            if k == "mask":
                return bool(_get(dv, "mask"))
            if k == "svc_h":
                return _hours_since(_get(dv, "svc_t"), ctx.get("now"))
            return _get(dv, k, d)
        return dev
    if root == "hive":
        k = parts[1]
        if k in ("line", "stock") and len(parts) == 3:
            def eco(ctx, a=k, b=parts[2], d=dflt):
                hv = ctx.get("hive")
                if a == "stock" and b == "lumen":
                    return _get(hv, "lumen", d)
                e = _get(hv, "eco")
                v = _get(_get(e, a), b, d) if isinstance(e, dict) else d
                if isinstance(v, (list, tuple)):              # (a per-deck line: the device's deck)
                    i = deck_index(ctx.get("dev"))
                    v = v[i] if i < len(v) else d
                return v
            return eco

        def hive(ctx, k=k, d=dflt):
            hv = ctx.get("hive")
            if k == "walls":
                w = _get(_get(_get(hv, "eco"), "growth"), "walls")
                return len(w) if isinstance(w, (list, tuple)) else d
            if k in ("pw", "band"):
                pw = _get(_get(hv, "eco"), "power")
                seq = _get(pw, "bank" if k == "pw" else "band") if isinstance(pw, dict) else None
                i = deck_index(ctx.get("dev"))
                if isinstance(seq, (list, tuple)) and i < len(seq):
                    v = seq[i]
                    return (BANDS.index(v) if v in BANDS else d) if k == "band" else v
                return _get(hv, "power", d) if k == "pw" else d
            return _get(hv, k, d)
        return hive
    if root in ("taken", "idx", "notes"):
        return lambda ctx, r=root, k=".".join(parts[1:]), d=dflt: _get(ctx.get(r), k, d)
    if root == "ledger":
        def led(ctx, rest=tuple(parts[1:]), d=dflt):
            v = ctx.get("ledger")
            for k in rest:
                if not isinstance(v, dict):
                    return d
                v = v.get(k)
            return d if v is None else v
        return led
    raise ValueError("unknown DSL path %r" % (path,))


# ====================================================================== the DSL: test() (the interpreter)
def _eq(x, w):
    """Equality as JSON has it: a bool equals only a bool (True is not 1, False is not 0 - or None)."""
    if isinstance(x, bool) or isinstance(w, bool):
        return isinstance(x, bool) and isinstance(w, bool) and x is w
    try:
        return bool(x == w)
    except Exception:
        return False


def _cmp(op, x, value, dflt):
    """One clause's comparison (the interpreter's: compile_rule builds its own from _OPF - the two must agree)."""
    if op in _ORDERED:
        v = _fin(x)
        if v is None:
            v = _fin(dflt)
            if v is None:
                return False
        if op == "<":
            return v < value
        if op == "<=":
            return v <= value
        if op == ">":
            return v > value
        return v >= value
    if op == "==":
        return _eq(x, value)
    if op == "!=":
        return not _eq(x, value)
    if op == "in":
        return any(_eq(x, w) for w in value)
    if op == "not in":
        return not any(_eq(x, w) for w in value)
    if op == "is":
        return bool(x) is bool(value)
    raise ValueError("unknown DSL op %r" % (op,))


def _is_clause(c):
    return isinstance(c, (list, tuple)) and len(c) == 3 and isinstance(c[0], str)


def test(rule, ctx):
    """Does the rule hold in this context?  (None or []: yes.)  ctx: see context()."""
    if rule is None:
        return True
    if isinstance(rule, dict):
        return any(test(r, ctx) for r in rule["any"])
    waive = ctx.get("waive") or ()
    for c in rule:
        if isinstance(c, dict):
            if not test(c, ctx):
                return False
            continue
        path, op, value = c
        if path in waive:
            continue
        x = _getter(path)(ctx)
        if x is _MISSING:
            return False
        if not _cmp(op, x, value, path_default(path)):
            return False
    return True


# ====================================================================== the DSL: compile_rule() (closures, cached)
def _ordered(fn):
    def op(x, value, dflt):
        v = _fin(x)
        if v is None:
            v = _fin(dflt)
            if v is None:
                return False
        return fn(v, value)
    return op


_OPF = {
    "<": _ordered(lambda v, w: v < w), "<=": _ordered(lambda v, w: v <= w),
    ">": _ordered(lambda v, w: v > w), ">=": _ordered(lambda v, w: v >= w),
    "==": lambda x, w, d: _eq(x, w), "!=": lambda x, w, d: not _eq(x, w),
    "in": lambda x, w, d: any(_eq(x, y) for y in w), "not in": lambda x, w, d: not any(_eq(x, y) for y in w),
    "is": lambda x, w, d: bool(x) is bool(w),
}
_COMPILED = {}


def _canon(rule):
    """The rule as JSON-ready lists (its cache key and its dump form)."""
    if rule is None:
        return None
    if isinstance(rule, dict):
        return {"any": [_canon(r) for r in rule["any"]]}
    out = []
    for c in rule:
        if isinstance(c, dict):
            out.append(_canon(c))
        else:
            v = c[2]
            out.append([c[0], c[1], list(v) if isinstance(v, (list, tuple)) else v])
    return out


def _build(rule):
    if rule is None:
        return lambda ctx: True
    if isinstance(rule, dict):
        subs = tuple(_build(r) for r in rule["any"])
        return lambda ctx: any(f(ctx) for f in subs)
    fns = []
    for c in rule:
        if isinstance(c, dict):
            fns.append(_build(c))
            continue
        path, op, value = c
        get, opf, dflt = _getter(path), _OPF[op], path_default(path)
        if op in ("in", "not in"):
            value = tuple(value)

        def clause(ctx, path=path, get=get, opf=opf, value=value, dflt=dflt):
            w = ctx.get("waive")
            if w and path in w:
                return True
            x = get(ctx)
            if x is _MISSING:
                return False
            return opf(x, value, dflt)
        fns.append(clause)
    fns = tuple(fns)
    if not fns:
        return lambda ctx: True
    if len(fns) == 1:
        return fns[0]
    return lambda ctx: all(f(ctx) for f in fns)


def compile_rule(rule):
    """The rule as a closure f(ctx) -> bool, equal to test(rule, ctx) on every context; validated once and cached by its
    JSON form (audit 3.4: the allocator's gates are compiled, not interpreted).  ValueError for an invalid rule."""
    try:
        key = json.dumps(_canon(rule), sort_keys=True)
    except Exception as e:                    # (a malformed clause, a value JSON cannot hold)
        check_rule(rule, "compile_rule")      # (names what is wrong) ...
        raise ValueError("kindspec compile_rule: not a rule %r (%s)" % (rule, e)) from None
    fn = _COMPILED.get(key)
    if fn is None:
        check_rule(rule, "compile_rule")
        fn = _COMPILED[key] = _build(rule)
    return fn


def context(med=None, body=None, mind=None, ah=None, dev=None, hive=None, taken=None, idx=None, notes=None, ledger=None,
            held_h=0.0, now=0.0, rng=None, waive=None):
    """A DSL context.  body and mind only for a woman in the world (out of it, clauses on them are False)."""
    return {"med": med, "body": body, "mind": mind, "ah": ah, "dev": dev, "hive": hive, "taken": taken, "idx": idx,
            "notes": notes, "ledger": ledger, "held_h": held_h, "now": now, "rng": rng, "waive": waive}


# ====================================================================== validation
class _Bad(ValueError):
    pass


def _fail(where, msg):
    raise _Bad("kindspec %s: %s" % (where, msg))


def _of_bare(rule, dev=None):
    """(does the rule hold of a machine that has only just been made, does it hold there by a key nobody has written yet)
    - judged by its clauses on the device alone, the others taken as true: they are the hive's or hers, and change.
    dev: that machine's record as its kind makes it, tile and all; None: the row alone is known, and of the tile only
    that the row names its keys."""
    if isinstance(rule, dict):
        got = [_of_bare(r, dev) for r in rule["any"]]
        return any(h for h, _ in got), any(h and b for h, b in got)
    bare = False
    for c in rule or ():
        if isinstance(c, dict):
            h, b = _of_bare(c, dev)
        elif c[0].startswith("dev."):
            x = 0 if c[0] == "dev.free" else _getter(c[0])({"dev": dev or {}})  # (an empty record: every key missing)
            h = c[0] == "dev.free" or _cmp(c[1], x, c[2], path_default(c[0]))
            b = h and x is None and c[0].startswith(("dev.proc.",) if dev is None else ("dev.proc.", "dev.st."))
        else:
            continue
        if not h:
            return False, False
        bare = bare or b
    return True, bare


def dials_read(row):
    """The dials a row's rules read: the names of every dev.p.<dial> path in it (devices.register holds them against the
    kind's table)."""
    out = set()

    def walk(v):
        if isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif _is_clause(v) and v[0].startswith("dev.p."):
            out.add(v[0][len("dev.p."):])
        elif isinstance(v, (list, tuple)):
            for x in v:
                walk(x)
    walk([row[k] for k in ("exit", "entry", "stops", "chores", "v2")])
    return out


CANTOR_DEV = ("on", "jam", "fault", "broken", "slots", "deck")       # what an exit can read of a machine (cantor._devices_snap)


def out_of_sight(row):
    """What a row's exit and entry rules ask that the Cantor cannot see, a sentence each.  She decides by a small record
    of each machine (alloc's snapshot: CANTOR_DEV) and lets a woman in with no machine in hand at all: a clause on its
    process, its tile, a tray, its wear or a dial reads a default there, whatever the machine holds, so it never fires,
    or always does.  (devices.register says it in the log.)"""
    out = []

    def walk(v, where, seen):
        if isinstance(v, dict):
            for x in v["any"]:
                walk(x, where, seen)
        elif _is_clause(v):
            if v[0].startswith("dev.") and v[0][4:] not in seen:
                out.append("%s asks %s" % (where, v[0]))
        else:
            for x in v or ():
                walk(x, where, seen)
    for view, b in (("", row), ("v2.", row["v2"])):
        for i, e in enumerate(b.get("exit") or ()):
            walk(e[0], view + "exit[%d]" % i, CANTOR_DEV)
        walk(b.get("entry"), view + "entry", ())
    return out


def check_born(row, dev):
    """check_open once more, over every such rule of a row, on the machine as its kind makes it (devices.register: dev
    carries the tile Kind.st0 gives it): a tile key the row names and st0 leaves out is as missing as any other."""
    for view, b in (("", row), (".v2", row["v2"])):
        where = row["key"] + view
        for i, e in enumerate(b.get("exit") or ()):
            check_open(e[0], "%s.exit[%d].rule" % (where, i), dev)
        for i, r in enumerate(b.get("stops") or ()):
            check_open(r, "%s.stops[%d]" % (where, i), dev)
        for i, c in enumerate(b.get("chores") or ()):
            check_open(c["when"], "%s.chores[%d].when" % (where, i), dev)


def check_open(rule, where, dev=None):
    """Refuse the rule that a bare machine satisfies by a key its kind has not written yet: `is False`, `!=` and `not in`
    are TRUE of a missing key (nothing is not the word it is compared with), so such a chore stood open on every new
    machine, such an exit let everyone go at once.  (A dial is never missing: DIAL; one no table has is devices.register's
    to refuse.)  Beside a clause that is false of a new, empty machine (dev.occ > 0,
    a tray with something in it) the same words are sound, and pass."""
    if rule is not None and _of_bare(rule, dev)[1]:
        _fail(where, "true of a machine just made: 'is False', '!=' and 'not in' hold for a dev.proc key, or a dev.st key "
              "its st0 leaves out, that is not there yet.  Let st0 set it, write the key the other way round (['dev.proc.stopped', 'is', True]), or set beside it a "
              "clause a new machine fails: %r" % (rule,))
    return rule


def check_rule(rule, where, st_keys=None):
    """Validate a DSL rule (paths, ops, values, shape); returns it unchanged.  st_keys: the row's own tile keys, which
    a dev.st.* path must name (with the generic ones)."""
    if rule is None:
        return rule
    if isinstance(rule, dict):
        if set(rule) != {"any"} or not isinstance(rule["any"], (list, tuple)) or not rule["any"]:
            _fail(where, "an 'any' rule must be {'any': [rule, ...]} with at least one rule: %r" % (rule,))
        for r in rule["any"]:
            if not isinstance(r, (list, tuple, dict)):
                _fail(where, "an 'any' holds rules, not %r" % (r,))
            check_rule(r, where, st_keys)
        return rule
    if not isinstance(rule, (list, tuple)):
        _fail(where, "a rule is a list of clauses or {'any': [...]}, not %r" % (rule,))
    for c in rule:
        if isinstance(c, dict):
            check_rule(c, where, st_keys)
            continue
        if not _is_clause(c):
            _fail(where, "a clause is [path, op, value], not %r" % (c,))
        path, op, value = c
        try:
            path_default(path)
            if not _PATH.match(path):
                raise ValueError("unknown DSL path %r" % (path,))
        except ValueError as e:
            _fail(where, str(e))
        if op not in OPS:
            _fail(where, "unknown DSL op %r in %r" % (op, c))
        if op in _ORDERED and _fin(value) is None:
            _fail(where, "%r compares with a number, not %r" % (op, value))
        if op in ("in", "not in") and not isinstance(value, (list, tuple)):
            _fail(where, "%r needs a list, not %r" % (op, value))
        if op == "is" and not isinstance(value, bool):
            _fail(where, "'is' needs True or False, not %r" % (value,))
        if isinstance(value, float) and not math.isfinite(value):
            _fail(where, "a clause's value must be finite: %r" % (c,))
        segs = path.split(".")
        if segs[0] == "dev" and len(segs) == 3 and segs[1] == "tray" and segs[2] not in _RES:
            _fail(where, "unknown DSL path %r (no resource %r)" % (path, segs[2]))
        if segs[0] == "hive" and len(segs) == 3 and segs[1] == "stock" and segs[2] not in STOCKS:
            _fail(where, "unknown DSL path %r (no stock %r)" % (path, segs[2]))
        if segs[0] == "hive" and len(segs) == 3 and segs[1] == "line" and segs[2] not in LINES:
            _fail(where, "unknown DSL path %r (no line %r)" % (path, segs[2]))
        if segs[0] in ("dev", "med", "body", "hive") and len(segs) > 3 \
                or segs[0] in ("ah", "mind", "notes", "taken", "idx") and len(segs) != 2:
            _fail(where, "unknown DSL path %r" % (path,))
        scalars = value if op in ("in", "not in") else [value]
        for x in scalars:
            if not (x is None or isinstance(x, (str, bool, int)) or isinstance(x, float) and math.isfinite(x)):
                _fail(where, "a clause compares with plain values (a word, a number, True, False, None): %r" % (c,))
        if st_keys is not None and segs[0] == "dev" and segs[1] == "st" and segs[2] not in st_keys \
                and segs[2] not in GENERIC_ST:
            _fail(where, "%r: the row publishes no tile key %r (st)" % (path, segs[2]))
    return rule


def _str(where, v, empty=False):
    if not isinstance(v, str) or (not empty and not v.strip()):
        _fail(where, "a string is needed, not %r" % (v,))
    return v


def _name(where, v):
    if not isinstance(v, str) or not _NAME.match(v):
        _fail(where, "a lower-case name is needed, not %r" % (v,))
    return v


def _num(where, v, lo=None, hi=None):
    if _fin(v) is None:
        _fail(where, "a finite number is needed, not %r" % (v,))
    if lo is not None and v < lo or hi is not None and v > hi:
        _fail(where, "%r is out of %s..%s" % (v, lo, hi))
    return float(v) if isinstance(v, float) else v


def _bool(where, v):
    if not isinstance(v, bool):
        _fail(where, "True or False is needed, not %r" % (v,))
    return v


def _tup(where, v, each, empty=True):
    if not isinstance(v, (list, tuple)):
        _fail(where, "a tuple is needed, not %r" % (v,))
    if not v and not empty:
        _fail(where, "an empty tuple")
    return tuple(each("%s[%d]" % (where, i), x) for i, x in enumerate(v))


def _dict(where, v, keyf, valf, keys=None):
    if not isinstance(v, dict):
        _fail(where, "a dict is needed, not %r" % (v,))
    if keys is not None:
        bad = sorted(str(k) for k in v if k not in keys)
        if bad:
            _fail(where, "unknown key(s) %s (known: %s)" % (", ".join(bad), ", ".join(keys)))
    return {keyf("%s key" % where, k): valf("%s.%s" % (where, k), x) for k, x in v.items()}


def _res(where, k):
    if k not in _RES:
        _fail(where, "unknown resource %r" % (k,))
    return k


def _one_of(choices):
    def f(where, v):
        if v not in choices:
            _fail(where, "%r is not one of %s" % (v, ", ".join(str(c) for c in choices)))
        return v
    return f


_EFFECT_FIXED = ("stop", "jam", "break", "false_sum", "shift_cut", "-", "(step)", "take:hoard", "take:tray")


def check_effect(where, e):
    """An effect key of integration 3.9's grammar.  take:<item>:<n> takes n units (a whole number, 1 or more) or, with
    the letter n, every unit ready - up to the verb's own limit (CONTROLS' `does`: the Thorn's vials up to 3, the
    Bellows' up to 2), as integration 2.2 writes it for those vials and the Galvanic's tap."""
    if not isinstance(e, str):
        _fail(where, "an effect key is a string, not %r" % (e,))
    if e in _EFFECT_FIXED:
        return e

    def amount(x, zero=False):          # a finite number of hours or units (0 allowed where `zero`)
        v = float(x)
        return math.isfinite(v) and (v >= 0 if zero else v > 0)
    p = e.split(":")
    try:
        if p[0] == "line_zero" and len(p) == 3:
            line, _, at = p[1].partition("@")
            if line in LINES and at in ("", "deck", "dev") and amount(p[2], zero=True):
                return e
        elif p[0] == "nerve_zero" and len(p) == 3:
            if p[1] in ("1", "2", "3", "@deck") and amount(p[2], zero=True):
                return e
        elif p[0] == "stock_spoil" and len(p) == 3:
            if p[1] in _RES and (p[2] in ("all", "tray", "flask", "session") or amount(p[2])):
                return e
        elif p[0] == "stale" and len(p) == 2:
            if p[1] in STALE:
                return e
        elif p[0] == "lockout" and len(p) == 2:
            if amount(p[1]):
                return e
        elif p[0] == "freeze" and len(p) == 3 and p[1] == "census":
            if amount(p[2]):
                return e
        elif p[0] == "take" and len(p) == 3:
            if _NAME.match(p[1]) and (p[2] == "n" or int(p[2]) >= 1):
                return e
    except (TypeError, ValueError):
        pass
    _fail(where, "unknown effect key %r (integration 3.9)" % (e,))


def _block(where, v):
    b = _dict(where, v, _str, lambda w, x: x, keys=("id", "label", "shape", "rgb", "light"))
    if set(b) != {"id", "label", "shape", "rgb", "light"}:
        _fail(where, "a block row needs id, label, shape, rgb and light")
    rgb = _tup(where + ".rgb", b["rgb"], lambda w, x: _num(w, x, 0, 255))
    if len(rgb) != 3 or not all(isinstance(c, int) for c in rgb):
        _fail(where + ".rgb", "three integers 0-255")
    if not isinstance(b["id"], int) or isinstance(b["id"], bool) or b["id"] < 0:
        _fail(where + ".id", "a block id is a non-negative integer")
    if not isinstance(b["light"], int) or isinstance(b["light"], bool) or not 0 <= b["light"] <= 15:
        _fail(where + ".light", "a light level is an integer 0-15")
    return {"id": b["id"], "label": _str(where + ".label", b["label"]), "shape": _one_of(SHAPES)(where + ".shape", b["shape"]),
            "rgb": rgb, "light": b["light"]}


def _pose(where, v):
    if v is None or isinstance(v, str):
        return v if v is None else _name(where, v)
    return _tup(where, v, _name, empty=False)


# how far a kind's temp_band may reach: half a degree inside the vital floor's soft marks (devices.FLOOR: under 35.0, over
# 39.5), so that no step of a held body from its edge - worn out, sedated, soaked - passes a hard mark (34.0, 40.5)
TEMP_LIMITS = (35.5, 39.0)
_BODY_KEYS = ("fed", "warmth", "exertion", "temp_band", "touches", "stasis", "conscious_floor", "posture")
BODY_FILL = {"fed": True, "warmth": 0.9, "exertion": 0.08, "temp_band": (35.9, 37.7), "touches": (), "stasis": False,
             "conscious_floor": 0.0}


def _touch(where, t):
    if not isinstance(t, (list, tuple)) or len(t) != 3:
        _fail(where, "a touch is (part, kind, intensity), not %r" % (t,))
    if t[0] not in TOUCHABLE:
        _fail(where, "no device touches %r: a touch is on one of %s (the hard rule: no other part, and none "
              "the body does not know)" % (t[0], ", ".join(TOUCHABLE)))
    return (_name(where, t[0]), _name(where, t[1]), _num(where, t[2], 0.0, 1.0))


def _body(where, v, strict):
    if v is None:
        return None
    b = _dict(where, v, _str, lambda w, x: x, keys=_BODY_KEYS)
    if strict:
        miss = [k for k in _BODY_KEYS if k not in b]
        if miss:
            _fail(where, "a live holding kind's body declares %s" % ", ".join(miss))
    out = dict(BODY_FILL)
    out.update(b)
    out["fed"] = _bool(where + ".fed", out["fed"])
    out["warmth"] = _num(where + ".warmth", out["warmth"], 0.0, 3.0)
    out["exertion"] = _num(where + ".exertion", out["exertion"], 0.0, 1.0)
    band = _tup(where + ".temp_band", out["temp_band"], lambda w, x: _num(w, x, *TEMP_LIMITS))
    if len(band) != 2 or band[0] >= band[1]:
        _fail(where + ".temp_band", "(low, high) with low < high, not %r" % (out["temp_band"],))
    out["temp_band"] = band
    out["touches"] = _tup(where + ".touches", out["touches"], _touch)
    out["stasis"] = _bool(where + ".stasis", out["stasis"])
    cf = out["conscious_floor"]
    if _fin(cf) is None or cf != 0.0:
        _fail(where + ".conscious_floor", "must be 0.0: no device keeps a woman awake (F-4), not %r" % (cf,))
    out["conscious_floor"] = 0.0
    if "posture" in out:
        out["posture"] = _one_of(POSTURES)(where + ".posture", out["posture"])
    else:
        out["posture"] = None
    return out


def _session(where, v):
    if v is None:
        return None
    s = _dict(where, v, _str, lambda w, x: x, keys=("kind", "cap_h", "min_h", "cap_vol"))
    if "kind" not in s:
        _fail(where, "a session names its kind")
    out = {"kind": _one_of(SESSION_KINDS)(where + ".kind", s["kind"])}
    if s.get("cap_h") is not None:
        out["cap_h"] = _num(where + ".cap_h", s["cap_h"], 0.0)
    if s.get("min_h") is not None:
        out["min_h"] = _num(where + ".min_h", s["min_h"], 0.0)
    if s.get("cap_vol") is not None:
        out["cap_vol"] = _dict(where + ".cap_vol", s["cap_vol"], lambda w, k: _one_of(sorted(CAP_VOL))(w, k),
                               lambda w, x: _num(w, x, 0.0))
    return out


def _to(where, v):
    """An exit's destinations: kind keys, or ("@wants", default kinds...) - the doctrine's wants (resolve_to)."""
    t = _tup(where, v, lambda w, x: x if x == "@wants" else _name(w, x), empty=False)
    if "@wants" in t[1:]:
        _fail(where, "'@wants' may only lead the destinations")
    return t


_WHY = re.compile(r"^[a-z][a-z _:-]*$")


def _exit(where, v, st_keys):
    def one(w, e):
        if not isinstance(e, (list, tuple)) or len(e) != 3:
            _fail(w, "an exit is (rule, to, why), not %r" % (e,))
        if not isinstance(e[2], str) or not _WHY.match(e[2]):
            _fail(w + ".why", "a short reason in words (the order's why), not %r" % (e[2],))
        return (check_open(check_rule(e[0], w + ".rule", st_keys), w + ".rule"), _to(w + ".to", e[1]), e[2])
    return list(_tup(where, v, one))


def _rules(where, v, st_keys):
    return list(_tup(where, v, lambda w, r: check_open(check_rule(r, w, st_keys), w)))


def _recovery(where, v):
    if v is None:
        return None
    r = _dict(where, v, _str, lambda w, x: x, keys=("treats", "prio", "rates"))
    out = {"treats": _tup(where + ".treats", r.get("treats", ()), _one_of(NEEDS), empty=False),
           "prio": _num(where + ".prio", r.get("prio", 3), 1, 3), "rates": {}}
    if not isinstance(out["prio"], int):
        _fail(where + ".prio", "an integer 1-3")
    out["rates"] = _dict(where + ".rates", r.get("rates", {}), lambda w, k: _one_of(tuple(MED_DEFAULTS))(w, k),
                         lambda w, x: _num(w, x))
    return out


def _medrow(where, v):
    def key(w, k):
        if isinstance(k, str) and (k in MED_DEFAULTS or k.startswith("body.") and k[5:] in BODY_DEFAULTS
                                   or k.startswith("ah.") and _NAME.match(k[3:])):
            return k
        _fail(w, "unknown med field %r (med fields, body.<field>, ah.<key>)" % (k,))

    def val(w, x):
        d = _dict(w, x, _str, lambda w2, y: _num(w2, y), keys=("in", "cap"))
        if "in" not in d:
            _fail(w, "a med row is {'in': rate a game hour, 'cap': its limit}")
        return d
    return _dict(where, v, key, val)


# what an aptitude term may name (the Cantor's allocator reads them: alloc.py's own list is held to this one by
# test_hollow_kept.py), each also as low.<name>
APT_PREFIX = ("med.grade.", "ledger.", "med.", "body.", "mind.", "skill.", "hands.", "study.")
APT_NAMES = ("calm", "rested", "stale.ledger")


def _fit(where, v):
    f = _dict(where, v, _str, lambda w, x: x, keys=("apt", "hist"))
    out = {}
    if "apt" in f:
        def term(w, t):
            if not isinstance(t, (list, tuple)) or len(t) != 2 or not isinstance(t[0], str) or not _PATH.match(t[0]):
                _fail(w, "an aptitude term is (name, weight), not %r" % (t,))
            n = t[0][4:] if t[0].startswith("low.") else t[0]
            if n not in APT_NAMES and not any(n.startswith(p) and len(n) > len(p) for p in APT_PREFIX):
                _fail(w, "the Cantor knows no aptitude %r: one of %s, or a name under %s (low.<any of them>: the less of it "
                      "the better)" % (t[0], ", ".join(APT_NAMES), ", ".join(APT_PREFIX)))
            return (t[0], _num(w, t[1]))
        out["apt"] = _tup(where + ".apt", f["apt"], term)
    if "hist" in f:
        out["hist"] = _tup(where + ".hist", f["hist"], _name)
    return out


_CHORE_KEYS = ("job", "caste", "when", "w", "dur", "anim", "needs", "fn", "unseen_h", "claim", "ttl", "boost", "score")
CHORE_FILL = {"dur": 4.0, "anim": "work", "needs": {}, "unseen_h": None, "claim": "dev", "ttl": 60.0, "boost": None,
              "score": None}


def _chore(where, v, st_keys):
    c = _dict(where, v, _str, lambda w, x: x, keys=_CHORE_KEYS)
    for k in ("job", "caste", "when", "w", "fn"):
        if k not in c:
            _fail(where, "a ChoreSpec needs %s" % k)
    out = dict(CHORE_FILL)
    out.update(c)
    out["job"] = _name(where + ".job", out["job"])
    out["caste"] = _tup(where + ".caste", out["caste"], _one_of(CASTES), empty=False)
    out["when"] = check_open(check_rule(out["when"], where + ".when", st_keys), where + ".when")
    out["w"] = _num(where + ".w", out["w"], 0.0)
    if out["dur"] is not None:
        out["dur"] = _num(where + ".dur", out["dur"], 0.0)
    out["anim"] = _name(where + ".anim", out["anim"])
    out["needs"] = _dict(where + ".needs", out["needs"], _res, lambda w, x: _num(w, x, 0.0))
    if not isinstance(out["fn"], str) or not re.match(r"^[a-z_][a-z0-9_]*(\.[a-z_][a-z0-9_]*)?$", out["fn"]):
        _fail(where + ".fn", "a hook name (or module.function), not %r" % (out["fn"],))
    if out["unseen_h"] is not None:
        out["unseen_h"] = _num(where + ".unseen_h", out["unseen_h"], 0.0)
    if not isinstance(out["claim"], str) or not re.match(r"^(dev|slot|hive(:[a-z_]+)?)$", out["claim"]):
        _fail(where + ".claim", "dev, slot or hive[:<job>], not %r" % (out["claim"],))
    out["ttl"] = _num(where + ".ttl", out["ttl"], 0.0)
    if out["boost"] is not None:
        b = _dict(where + ".boost", out["boost"], _str, lambda w, x: x, keys=("when", "w"))
        out["boost"] = {"when": check_rule(b.get("when"), where + ".boost.when", st_keys),
                        "w": _num(where + ".boost.w", b.get("w"), 0.0)}
    if out["score"] is not None:              # {caste: (base, a tend)}: that caste's score is base + a tend x tend
        def ab(w, x):
            t = _tup(w, x, lambda w2, y: _num(w2, y, 0.0, 10.0))
            if len(t) != 2:
                _fail(w, "a caste's score is (base, a tend), not %r" % (x,))
            return t
        out["score"] = _dict(where + ".score", out["score"], _one_of(out["caste"]), ab)
    return out


def _chores(where, v, st_keys):
    out = list(_tup(where, v, lambda w, c: _chore(w, c, st_keys)))
    jobs = [c["job"] for c in out]
    if len(set(jobs)) != len(jobs):
        _fail(where, "a job is declared twice: %s" % jobs)
    return out


_MIND_KEYS = ("modes", "hm", "spec", "class", "scores", "events", "will", "reads", "readers", "bg", "context", "words",
              "pains", "persona", "body_text", "lines", "branch", "line_kind")


# the names a mind's row may use (captive_mind.SPEC, its _gaze, NPCManager.shout and life/mind.EMOTIONS read them: anything else
# would be accepted and do nothing - tests/test_hollow_registry.py keeps these and theirs the same)
MIND_SIGNS = {"struggle": "struggle", "panic": "panic", "plead": "plead", "call": "call", "muffled": "call", "endure": "endure",
              "watch": "watch", "count": "count", "watch_gems": "watch", "dizzy": "sag", "faint": "faint", "cold": "endure",
              "despair": "despair", "dream": "dream", "wake": "panic", "claustro": "claustro", "listen": "listen", "numb": "drift",
              "work": "work", "resist": "resist", "weep": "despair", "whisper": "talk", "slump": "slump", "shield": "shield",
              "relive": "relive", "drift": "drift", "haze": "haze", "calm": "calm", "wake_panic": "panic", "doze": "doze", "hum": "hum",
              "break": "break", "breathless": "sag", "walk": "walk", "stumble": "resist", "collapse": "faint", "terror": "terror",
              "speak": "speak", "silence": "silence", "rage": "struggle"}      # a shared mode -> the hold.m its signs show
MIND_OWN = {"talk": "the player speaking to her", "limp": "her unconscious"}   # the framework's own modes, never a kind's
MIND_GAZES = ("alien", "human", "dart", "down", "up", "fellow", "player")
MIND_SHOUTS = ("call", "help")
MIND_FEELINGS = ("joy", "sadness", "anger", "fear", "disgust", "surprise", "shame", "embarrassment", "affection", "trust",
                 "boredom", "curiosity", "pride", "guilt", "jealousy", "loneliness", "contentment", "discomfort", "anxiety",
                 "grief", "gratitude", "hope")     # life/mind.EMOTIONS, written out (this module loads nothing of the game),
#                                                    less "attraction": no machine of the hive has a row for that
MIND_FILL = ("noun", "town", "kin")                # what a memory's text may ask for: %(noun)s, %(town)s, %(kin)s


def _no_percent(where, text, fills=()):
    """A text that is filled with %: every % is one of the fills or a doubled one (a bare one would cost her the second)."""
    rest = text.replace("%%", "")
    for f in fills:
        rest = rest.replace(f, "")
    if "%" in rest:
        _fail(where, "a bare %% in %r: write it out ('a twentieth') or double it; only %s may stand there"
              % (text, " ".join(fills) or "%%"))
    return text


def _spec_row(where, r):
    if not isinstance(r, (list, tuple)) or len(r) != 6:
        _fail(where, "a SPEC row is (sg, sa, ey, (gap low, high) or None, gaze or None, shout or None), not %r" % (r,))
    sg, sa, ey = (_num(where, x, 0.0, 1.0) for x in r[:3])
    gap = None if r[3] is None else _tup(where + ".gap", r[3], lambda w, x: _num(w, x, 0.0))
    if gap is not None and len(gap) != 2:
        _fail(where, "a line gap is (low, high)")
    gaze = None if r[4] is None else _one_of(MIND_GAZES)(where + ".gaze", r[4])
    shout = None if r[5] is None else _one_of(MIND_SHOUTS)(where + ".shout", r[5])
    return (sg, sa, ey, gap, gaze, shout)


def _event(where, e):
    if not isinstance(e, (list, tuple)) or len(e) != 5:
        _fail(where, "an event is (mode or None, seconds, line key or None, [(feeling, amount, why)], memory or None)")
    mode = None if e[0] is None else _name(where + ".mode", e[0])
    secs = _num(where + ".secs", e[1], 0.0)
    line = None if e[2] is None else _str(where + ".line", e[2])
    if line is not None and (line.count("%s") > 1 or "%" in line.replace("%s", "")):
        _fail(where + ".line", "a line key holds one %%s at most (her kind), not %r" % (line,))

    def feel(w, f):
        if not isinstance(f, (list, tuple)) or len(f) not in (2, 3):
            _fail(w, "a feeling is (emotion, amount[, why]), not %r" % (f,))
        return tuple([_one_of(MIND_FEELINGS)(w, f[0]), _num(w, f[1], -1.0, 1.0)] + ([_str(w, f[2])] if len(f) == 3 else []))
    feels = _tup(where + ".feel", e[3], feel)
    mem = None
    if e[4] is not None:
        if not isinstance(e[4], (list, tuple)) or len(e[4]) != 3:
            _fail(where + ".memory", "a memory is (text, valence, importance)")
        text = _no_percent(where + ".memory", _str(where, e[4][0]), tuple("%%(%s)s" % f for f in MIND_FILL))
        mem = (text, _num(where, e[4][1], -1.0, 1.0), _num(where, e[4][2], 0.0, 1.0))
    return (mode, secs, line, feels, mem)


def _mind(where, v):
    if v is None:
        return None
    m = _dict(where, v, _str, lambda w, x: x, keys=_MIND_KEYS)
    if "modes" not in m:
        _fail(where, "a MindSpec names its modes")
    out = {"modes": _tup(where + ".modes", m["modes"], _name, empty=False)}
    modes = set(out["modes"])
    out["hm"] = _dict(where + ".hm", m.get("hm", {}), _name, _one_of(DOC_MODES))
    out["spec"] = _dict(where + ".spec", m.get("spec", {}), _name, _spec_row)
    out["class"] = _dict(where + ".class", m.get("class", {}), _name, _one_of(MIND_CLASSES))
    out["scores"] = None if m.get("scores") is None else _name(where + ".scores", m["scores"])
    out["events"] = _dict(where + ".events", m.get("events", {}), _name, _event)
    out["will"] = _dict(where + ".will", m.get("will", {}), _name, _name)
    flags = set(out["will"].values())
    out["reads"] = _dict(where + ".reads", m.get("reads", {}), _name, _str)
    out["readers"] = _dict(where + ".readers", m.get("readers", {}), _name,
                           lambda w, x: x if isinstance(x, str) and re.match(r"^[A-Za-z_][A-Za-z0-9_.]*$", x)
                           else _fail(w, "a function name, not %r" % (x,)))
    out["bg"] = _dict(where + ".bg", m.get("bg", {}), _name, lambda w, x: _num(w, x, 0.0, 1.0))
    out["context"] = _tup(where + ".context", m.get("context", ()), _one_of(tuple(MED_DEFAULTS)))
    out["words"] = _dict(where + ".words", m.get("words", {}), _name, _str)
    for k in ("pains", "persona", "body_text", "branch", "line_kind"):
        out[k] = None if m.get(k) is None else _name(where + "." + k, m[k])
    out["lines"] = _tup(where + ".lines", m.get("lines", ()), _name)
    ev_modes = {e[0] for e in out["events"].values() if e[0]}
    for k in out["will"]:
        if k not in modes:
            _fail(where + ".will", "the will mode %r is not one of the kind's modes" % (k,))
    for t in ("reads", "readers", "bg"):
        for k in out[t]:
            if k not in flags:
                _fail(where + "." + t, "%r is not one of the kind's will flags %s" % (k, sorted(flags)))
    for t in ("hm", "spec", "class", "words"):
        for k in out[t]:
            if k not in modes and k not in ev_modes:
                _fail(where + "." + t, "%r is not one of the kind's modes" % (k,))
    for mode in out["modes"] + tuple(sorted(ev_modes - modes)):
        what = where + (".modes" if mode in modes else ".events")
        if mode in MIND_OWN:
            _fail(what, "the mode name %r is the framework's own (%s): %s" % (
                mode, MIND_OWN[mode], "call it 'whisper', or 'answer' with hm 'talk'" if mode == "talk" else "a kind never sets it"))
        h = out["hm"].get(mode) or MIND_SIGNS.get(mode) or (mode if mode in DOC_MODES else None)
        if mode not in out["spec"] and h not in MIND_SIGNS.values():
            _fail(what, "the mode %r has no signs%s: give it a row in spec%s" % (
                mode, "" if h is None else " (no shared mode shows hold.m %r)" % h, " and an hm" if h is None else ""))
        if h is None:
            _fail(what, "the mode %r is shown as nothing: name its hold.m in hm" % (mode,))
    if out["branch"] not in (None, "v1"):
        _fail(where + ".branch", "None or 'v1'")
    return out


def _social(where, v):
    s = _dict(where, v, _str, lambda w, x: x, keys=("adjacent", "range", "channel"))
    return {"adjacent": _one_of(ADJACENT)(where + ".adjacent", s.get("adjacent")),
            "range": _num(where + ".range", s.get("range", 0.0), 0.0),
            "channel": None if s.get("channel") is None else _name(where + ".channel", s["channel"])}


def _amb(where, v):
    a = _dict(where, v, _str, lambda w, x: x, keys=("sight", "adds"))
    return {"sight": _bool(where + ".sight", a.get("sight", False)), "adds": _tup(where + ".adds", a.get("adds", ()), _name)}


def _doctrine(where, v):
    d = _dict(where, v, _str, lambda w, x: x, keys=("wants", "gate"))
    return {"wants": _dict(where + ".wants", d.get("wants", {}), _one_of(DOCTRINES), lambda w, x: _num(w, x, 0.0, 3.0)),
            "gate": None if d.get("gate") is None else _name(where + ".gate", d["gate"])}


def _alien(where, v):
    if v is None:
        return None
    t = _tup(where, v, _str)
    if len(t) != 2:
        _fail(where, "(alien name, its translation)")
    return t


def _makes(where, v):
    def key(w, k):
        return k if k == "_how" else _res(w, k)

    def val(w, x):
        return x if isinstance(x, str) and _NAME.match(x) else _num(w, x, 0.0)
    out = _dict(where, v, key, val)
    if isinstance(out.get("_how"), (int, float)):
        _fail(where + "._how", "a hook name")
    for k, x in out.items():
        if k != "_how" and isinstance(x, str):
            _fail(where + "." + k, "a rate is a number")
    return out


_REQ = object()
# field -> (default, checker(where, value, row) -> normalised value).  Order: the dump's and the docs'.
FIELDS = {
    "key": (_REQ, lambda w, v, r: _name(w, v)),
    "name": (_REQ, lambda w, v, r: _str(w, v)),
    "label": (None, lambda w, v, r: _str(w, v if v is not None else r.get("name"))),
    "noun": (_REQ, lambda w, v, r: _str(w, v)),
    "describe": (_REQ, lambda w, v, r: _str(w, v, empty=True)),
    "alien": (None, lambda w, v, r: _alien(w, v)),
    "gen": (_REQ, lambda w, v, r: tuple(sorted(set(_tup(w, v, _one_of(GENS), empty=False))))),
    "tier": (_REQ, lambda w, v, r: _one_of(TIERS)(w, v)),
    "module": (_REQ, lambda w, v, r: v if isinstance(v, str) and re.match(r"^dev_[a-z_]+$", v)
               else _fail(w, "dev_<name>, not %r" % (v,))),
    "hooks": ((), lambda w, v, r: _tup(w, v, _name)),
    "deck": (_REQ, lambda w, v, r: _tup(w, v, _one_of(DECKS), empty=False)),
    "hall": (_REQ, lambda w, v, r: _tup(w, v, _name, empty=False)),
    "block": (_REQ, lambda w, v, r: _block(w, v)),
    "slots": (_REQ, lambda w, v, r: v if isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= 64
              else _fail(w, "an integer 0-64, not %r" % (v,))),
    "holds": (_REQ, lambda w, v, r: _bool(w, v)),
    "capacity": (_REQ, lambda w, v, r: _bool(w, v)),
    "pose": (_REQ, lambda w, v, r: _pose(w, v)),
    "crowned": (False, lambda w, v, r: _bool(w, v)),
    "recovery": (None, lambda w, v, r: _recovery(w, v)),
    "care": (False, lambda w, v, r: _bool(w, v)),
    "passage": (False, lambda w, v, r: _bool(w, v)),
    "free_label": ("Unfasten her", lambda w, v, r: _str(w, v)),
    "free_s": (2.0, lambda w, v, r: _num(w, v, 0.0, 60.0)),
    "med_drift": (False, lambda w, v, r: _bool(w, v)),
    "draw": (0.0, lambda w, v, r: _num(w, v, 0.0, 1.0)),
    "idle": (0.0, lambda w, v, r: _num(w, v, 0.0, 1.0)),
    "needs_power": (True, lambda w, v, r: _bool(w, v)),
    "shed": (3, lambda w, v, r: None if v is None else _num(w, v, 1, 5) if isinstance(v, int)
             else _fail(w, "None or an integer 1-5")),
    "makes": ({}, lambda w, v, r: _makes(w, v)),
    "eats": ({}, lambda w, v, r: _dict(w, v, _res, lambda w2, x: _num(w2, x, 0.0))),
    "stores": ({}, lambda w, v, r: _dict(w, v, _res, lambda w2, x: _num(w2, x, 0.0))),
    "heat": (0.0, lambda w, v, r: _num(w, v, 0.0)),
    "mult": ((), lambda w, v, r: _tup(w, v, _one_of(MULT))),
    "tray": ({}, lambda w, v, r: _dict(w, v, _res, lambda w2, x: x if isinstance(x, int) and x >= 0
                                       else _fail(w2, "a tray holds a whole number"))),
    "st": (_REQ, lambda w, v, r: _dict(w, v, _name, lambda w2, x: _num(w2, x, 0.0))),
    "session": (None, lambda w, v, r: _session(w, v)),
    "exit": ([], lambda w, v, r: _exit(w, v, _st_keys(r))),
    "entry": (None, lambda w, v, r: check_rule(v, w, _st_keys(r))),
    "fit": ({}, lambda w, v, r: _fit(w, v)),
    "med": ({}, lambda w, v, r: _medrow(w, v)),
    "stops": ([], lambda w, v, r: _rules(w, v, _st_keys(r))),
    "body": (None, lambda w, v, r: _body(w, v, bool(r.get("live")) and bool(r.get("holds")))),
    "chores": ([], lambda w, v, r: _chores(w, v, _st_keys(r))),
    "verbs": ({}, lambda w, v, r: _dict(w, v, _name, _one_of(CLASSES))),
    "effects": ({}, lambda w, v, r: _dict(w, v, _name, check_effect)),
    "harsh": ({"on": "up"}, lambda w, v, r: _dict(w, v, _name, _one_of(("up", "down")))),
    "mind": (None, lambda w, v, r: _mind(w, v)),
    "social": ({"adjacent": None, "range": 0.0, "channel": None}, lambda w, v, r: _social(w, v)),
    "amb": ({"sight": False, "adds": ()}, lambda w, v, r: _amb(w, v)),
    "doctrine": ({"wants": {}, "gate": None}, lambda w, v, r: _doctrine(w, v)),
    "live": (False, lambda w, v, r: _bool(w, v)),
    "distressing": (False, lambda w, v, r: _bool(w, v)),
    "v2": ({}, None),               # (checked below: overrides of other fields for gen-2 hives)
}
_V2_NEVER = ("key", "name", "gen", "tier", "module", "block", "live", "v2", "slots", "holds", "capacity", "pose")
# a stub (live False) must give these; a live row gives every field of STRICT (and STRICT_HOLDING when it holds)
LENIENT = ("key", "name", "noun", "describe", "gen", "tier", "module", "deck", "hall", "block", "slots", "holds",
           "capacity", "pose", "st")
STRICT = LENIENT + ("label", "hooks", "crowned", "care", "draw", "idle", "needs_power", "shed", "makes", "eats", "stores",
                    "heat", "mult", "tray", "verbs", "effects", "chores", "amb", "doctrine", "distressing", "live")
STRICT_HOLDING = ("recovery", "passage", "free_label", "free_s", "med_drift", "session", "exit", "entry", "fit", "med",
                  "stops", "body", "mind", "social", "harsh")


def _st_keys(r):
    st = r.get("st")
    return tuple(st) if isinstance(st, dict) else ()


def _K(**fields):
    """One validated KindSpec row (economy_minds.md 4.1): an unknown field, path, resource, class ... is a ValueError;
    a missing field takes its default; a live row is checked strictly, a stub leniently (plan 0.4)."""
    where = "%s" % (fields.get("key", "?"),)
    unknown = sorted(k for k in fields if k not in FIELDS)
    if unknown:
        _fail(where, "unknown field(s) %s" % ", ".join(unknown))
    live = fields.get("live", False) is True
    need = STRICT + (STRICT_HOLDING if fields.get("holds") is True else ()) if live else LENIENT
    miss = [k for k in need if k not in fields]
    if miss:
        _fail(where, "a %s row must declare %s" % ("live" if live else "stub", ", ".join(miss)))
    row = {}
    for f, (dflt, chk) in FIELDS.items():
        if f == "v2":
            continue
        v = fields[f] if f in fields else (None if dflt is _REQ else _copy(dflt))
        row[f] = chk("%s.%s" % (where, f), v, fields)
    row["v2"] = {}
    v2 = fields.get("v2") or {}
    if not isinstance(v2, dict):
        _fail(where + ".v2", "a dict of field overrides")
    if v2 and row["gen"] != (1, 2):
        _fail(where + ".v2", "only a kind of both generators (gen (1, 2)) overrides fields for gen-2 hives")
    for f, v in v2.items():
        if f not in FIELDS or f in _V2_NEVER:
            _fail(where + ".v2", "%r cannot be overridden for gen-2 hives" % (f,))
        merged = dict(fields)
        merged[f] = v
        row["v2"][f] = FIELDS[f][1]("%s.v2.%s" % (where, f), v, merged)
    _cross(where, row, live)
    return row


def _copy(v):
    return json.loads(json.dumps(v)) if isinstance(v, (dict, list)) else v


def _cross(where, row, strict):
    """The checks between fields of one row."""
    if row["holds"]:
        if row["slots"] < 1:
            _fail(where + ".slots", "a kind that holds has a slot")
        if not row["pose"]:
            _fail(where + ".pose", "a kind that holds has a pose")
    else:
        if row["slots"] != 0 or row["capacity"]:
            _fail(where + ".slots", "a fixture (holds False) has no slots and no capacity")
    if isinstance(row["pose"], tuple) and len(row["pose"]) != row["slots"]:
        _fail(where + ".pose", "one pose a slot: %d poses for %d slots" % (len(row["pose"]), row["slots"]))
    views = [row, dict(row, **row["v2"])] if row["v2"] else [row]
    for b in views:
        for v in b["effects"]:
            if v not in b["verbs"]:
                _fail(where + ".effects", "an effect for the undeclared verb %r" % (v,))
    if not strict:
        return
    if row["gen"] == (2,) and row["alien"] is None:
        _fail(where + ".alien", "a live factory kind names its alien designation (CONTROLS 2.4's header)")
    for i, b in enumerate(views):                    # (a gen-2 hive's view too: an override never drops what is needed)
        w = where + (".v2" if i else "")
        if b["holds"]:
            if b["session"] is None or b["body"] is None or b["mind"] is None:
                _fail(w, "a live holding kind declares its session, body and mind")
            if b["body"]["posture"] is None:
                _fail(w + ".body.posture", "a live holding kind declares its posture")
            if b["verbs"].get("free") != "release":
                _fail(w + ".verbs", "every holding kind offers 'free' (release)")
        elif b["body"] is not None or b["session"] is not None or b["mind"] is not None:
            _fail(w, "a fixture holds nobody: no body, session or mind")


# ====================================================================== the registry
SPECS = {}                          # kind -> its row (its file's; a table never writes into it)
BLOCK_ORDER = ()                    # the kinds in block-id order: FIRST_ID, FIRST_ID + 1, ... (never reordered: pinned)
_INDEX = {}


def _row(key, raw):
    """A kind's row; a wrong one is refused aloud, and only it: what stands in for it is a stub of its required fields
    (the block, the name, the form), not live - no hive builds one, and the other kinds and the Cantor go on.  Without
    even those the blocks' ids would shift: that is raised."""
    try:
        return _K(**raw)
    except Exception as e:
        from ..core import errors                       # (only here: this module needs nothing of the game)
        errors.report("a Hollow device kind's row is refused: %s" % key)
        errors.note(("hollow-row", key), "[hollow] %s IS LEFT OUT: its row (sentient/hollow/kspec/%s.py) is wrong - %s"
                    % (key, key, e))
        return _K(**dict({f: v for f, v in raw.items() if f in FIELDS and FIELDS[f][0] is _REQ}, live=False))


def block_id(i):
    """The id of the anchor block of the kind at place i of kspec.KINDS."""
    return FIRST_ID + i if i < OLD_KINDS else FACTORY_ID + i - OLD_KINDS


def _load():
    from .kspec import KINDS as order
    rows = {}
    for key in order:
        mod = importlib.import_module("%s.kspec.%s" % (__package__, key))
        row = _row(key, getattr(mod, "ROW"))
        if row["key"] != key:
            _fail(key, "kspec/%s.py holds the row of %r" % (key, row["key"]))
        rows[key] = row
    for i, key in enumerate(order):
        bid = rows[key]["block"]["id"]
        want = block_id(i)
        if bid != want:
            _fail(key + ".block.id", "%d, but the kinds take ids in kspec.KINDS order: %d" % (bid, want))
    known = set(rows) | set(FACTORY_KEYS)
    for key, row in rows.items():
        for e in list(row["exit"]) + list(row["v2"].get("exit") or []):
            for k in e[1]:
                if k != "@wants" and k not in known:
                    _fail(key + ".exit", "no kind %r to exit to" % (k,))
    labels = [r["block"]["label"] for r in rows.values()]
    if len(set(labels)) != len(labels):
        _fail("registry", "two kinds share a block label")
    SPECS.clear()
    SPECS.update(rows)
    _INDEX.clear()
    _INDEX.update({k: i for i, k in enumerate(order)})
    globals()["BLOCK_ORDER"] = tuple(order)
    _derive()


def spec(k):
    """The kind's row - KeyError for an unknown kind (never silently empty)."""
    try:
        return SPECS[k]
    except KeyError:
        raise KeyError("no Hollow device kind %r in the KindSpec registry" % (k,)) from None


def live(k):
    """Does a hive build this kind (its row's live flag; False for anything that is not a kind)?"""
    r = SPECS.get(k)
    return bool(r and r["live"])


def live_kinds():
    return tuple(k for k in BLOCK_ORDER if SPECS[k]["live"])


def field(k, name, gen):
    """A field of a kind as a hive of generator `gen` reads it (hive["gen"]: 1 or 2 - no default, so no caller reads a
    v1 hive's kind as a factory's or the other way round): a gen-1-and-2 kind's v2 override in a gen-2 hive, else the
    row's own value.  A row's own value is what a v1 hive reads, and `v2` holds only what a factory hive reads
    differently.  Of the economy's fields a v1 hive reads makes alone, and only what its code makes: the beat's power
    and reach (kinds_making(res, 1): the dynamo's 0.35 a walker, the organ's 0.15 a voice), the loom's part shares
    (dev_loom.PARTS), the frame's gems and lumen, the cocoon's geodes, the memory loom's knowledge, the echo's voices.
    Where a v1 hive reads nothing - eats, stores, heat, mult and tray, and the makes no v1 code makes (the cradle's
    resin, the dynamo's heat, the vine's gel) - the row holds the factory's value."""
    r = spec(k)
    if gen == 2 and name in r["v2"]:
        return r["v2"][name]
    return r[name]


def exit_rules(kind, gen=1):
    """The Cantor's exits for a woman in this kind: [(rule, to, why)] in order (the first that holds decides)."""
    return field(kind, "exit", gen)


def entry_rule(kind, gen=1):
    """The kind's entry gate (a DSL rule, None: anyone fit to be held) in a hive of generator `gen`."""
    return field(kind, "entry", gen)


def session_of(kind, gen=1):
    return field(kind, "session", gen)


def labour(kind, gen=1):
    """Is this kind forced labour: worked under the crown, or by the shift?"""
    return kind in SPECS and (bool(field(kind, "crowned", gen)) or (field(kind, "session", gen) or {}).get("kind") == "shift")


def resolve_to(to, doctrine, gen=1):
    """An exit's destinations as kind keys: ("@wants", default...) is the doctrine's wants, else the defaults (as v1's
    DOCTRINE_WANTS.get(doctrine, default))."""
    if to and to[0] == "@wants":
        w = doctrine_wants(doctrine, gen)
        return tuple(w) if w else tuple(to[1:])
    return tuple(to)


# ====================================================================== derived tables
CROWNED = ()                        # kinds only a crowned woman works (devices.CROWNED: R-10)
WILL_READS = {}                     # kind -> {will flag: the function of its module that reads it} (R-5)
REST_MARKS = {}                     # rested()'s named marks besides kinds' gates: "show", "recovered", "staff"

# The v1 tables, kept exactly (the hives of generator 1 decide as they always have: R-11's fixture compares).
V1 = {
    # cantor.DOCTRINE_WANTS: where rested stock goes (a kind twice: tried twice, as v1's _free_dev does)
    "wants": {"harvest": ("frame", "cocoon", "frame", "organ", "memory", "loom", "berth"),
              "labor": ("loom", "dynamo", "frame", "organ", "memory", "berth"),
              "archive": ("memory", "echo", "frame", "organ", "berth"),
              "transport": ("berth", "frame", "organ", "memory", "loom"),
              "choir": ("organ", "frame", "memory", "cradle", "berth")},
    # manager._prefill: the doctrine's kinds get two of every round
    "fav": {"harvest": ("frame", "cocoon"), "labor": ("loom", "dynamo"), "archive": ("memory", "echo", "berth"),
            "transport": ("berth",), "choir": ("organ", "cradle")},
    # manager.first_station: the doctrine's first stations (berth for any other doctrine) ...
    "first": {"harvest": ("frame", "cocoon", "berth"), "labor": ("berth", "frame"), "archive": ("memory", "echo", "berth"),
              "transport": ("berth", "frame"), "choir": ("organ", "berth")},
    "first_default": ("berth",),
    "first_hush": (("cradle",), 0.3),   # ... after these (a Hush Cradle) for a woman whose hush is under the mark
    # cantor._staff: in order, the kinds whose empty places are filled with a rested woman (the roll only past the
    # doctrine, as v1's `or`)
    "staff": (("dynamo", {"any": [[["hive.power", "<", 0.95]], [["hive.lumen", "<", 8]]]}),
              ("loom", {"any": [[["hive.doctrine", "==", "labor"]], [["roll", "<", 0.25]]]})),
    # gallery._rested: fit to be shown on a stand (her med; the caller adds the body's checks).  v1 reads each field as
    # float(med.get(f, d) or d), so a bone of 0 reads as whole (1.0): the "any" keeps that - unreachable, as bone is
    # 0.6..1 (life.body.bone_density, the cocoon's floor) - and the v1 gallery decides exactly as before
    "show": [["med.plasma", "<", 0.2], ["med.strain", "<", 0.3], ["med.hoarse", "<", 0.5],
             {"any": [[["med.bone", ">", 0.8]], [["med.bone", "==", 0]]]}],
    "low_power": 0.6,               # holds._work_devs: under this the wheel is filled before the looms
    # alien_mind._wright's "a machine looked over" (inspect): every device with a stand but these - the Hollow's own
    # furniture, not machines (machines())
    "not_machines": ("rest", "nexus"),
}


def _derive():
    global CROWNED, WILL_READS
    CROWNED = tuple(k for k in BLOCK_ORDER if SPECS[k]["crowned"])
    WILL_READS = {k: dict(SPECS[k]["mind"]["readers"]) for k in BLOCK_ORDER if SPECS[k]["mind"]}
    REST_MARKS.clear()
    REST_MARKS["show"] = V1["show"]
    cr = SPECS.get("cradle")
    rec = [e[0] for e in (cr["exit"] if cr else ()) if e[2] == "rested"]
    if rec:
        REST_MARKS["recovered"] = rec[0]            # (the Hush Cradle's v1 "rested" exit: hush 0.35 and the rest)
    staff = []                                      # (cantor._rested: the staffed kinds' gates, each clause once)
    for k, _ in V1["staff"]:
        for c in (SPECS[k]["entry"] or []) if k in SPECS else ():
            if c not in staff:
                staff.append(c)
    REST_MARKS["staff"] = staff
    for k, rule in V1["staff"]:
        compile_rule(rule)
    compile_rule(V1["show"])


# Where the order of economy_minds.md 8.2 is not the rows' own prio, in a factory hive: a fever goes to the Hush Cradle
# before the Orchard (sedated, she cools to the halls' band), and lost blood to the Mending Arbour only while a part of
# her still bleeds, and then there first - closed, the Orchard gives it back.  (need, kind) -> its rank for that need
RECOVERY_RANK = {("heat", "cradle"): 0, ("blood", "arbour"): 9, ("bleeding", "arbour"): 0}


def recovery_for(need=None, gen=1, bleeding=False):
    """Where a failing woman (or a Cantor exit for `need`) goes: the live kinds whose recovery row treats it, best
    first (prio, then block order; RECOVERY_RANK's exceptions in a factory hive - bleeding: a part of her bleeds).  need
    None: every recovery kind; "vital": every one that treats one of the floor's vitals (a failing body whose vital
    nobody names: never a place that only rests the tired).  Only kinds a hive of generator `gen` has: in a v1 hive this
    is wave 0's RECOVERY, the Hush Cradle then the Transport Rack, for every vital."""
    out = []
    for k in BLOCK_ORDER:
        if not SPECS[k]["live"] or gen not in SPECS[k]["gen"]:
            continue
        r = field(k, "recovery", gen)
        if not r or not (need is None or need in r["treats"] or (need == "vital" and set(r["treats"]) & set(VITALS))):
            continue
        rank = r["prio"]
        if gen == 2:
            rank = RECOVERY_RANK.get(("bleeding" if need == "blood" and bleeding else need, k), rank)
        out.append((rank, _INDEX[k], k))
    return tuple(k for _, _, k in sorted(out))


def crown_order(power):
    """holds._work_devs: the crowned kinds in the order the crown fills them - the power makers first when the hive's
    power is under V1["low_power"] (v1: the wheel), else the others first (v1: the looms).  power: what v1 reads,
    hive.get("power", 1.0) - a hive without one is not low.  As in v1's float(power or 0.0), a falsy power (None, 0,
    "") reads 0 and is low; a value that is no number at all (where v1 raised) is not low."""
    kinds = [k for k in CROWNED if SPECS[k]["live"]]
    makers = [k for k in kinds if "power" in SPECS[k]["makes"]]
    rest = [k for k in kinds if k not in makers]
    try:
        low = float(power or 0.0) < V1["low_power"]
    except (TypeError, ValueError):
        low = False
    return tuple(makers + rest) if low else tuple(rest + makers)


def rested(med, for_kinds=(), purged=False, gen=1, body=None, now=None):
    """Is she fit for every one of `for_kinds` - each a kind (its entry gate for generator `gen`) or a mark of
    REST_MARKS ("staff": cantor._rested's limits, "show": gallery._rested's, "recovered": the Hush Cradle's v1 rested
    exit)?  purged: her cradle vapour was purged during this stay - the hush mark is waived (F-11).  body: her live
    body, for gates that read it (None: out of the world).  now: the clock - a factory hive's draw kinds are gated by
    the daily draw budget too (drawn_today: a draw whose hour nobody can tell for want of a clock counts as today's)."""
    ctx = {"med": med if isinstance(med, dict) else {}, "body": body, "waive": ("med.hush",) if purged else None,
           "now": now}
    for k in for_kinds:
        rule = REST_MARKS[k] if k in REST_MARKS else entry_rule(k, gen)
        if rule and not compile_rule(rule)(ctx):
            return False
        if gen == 2 and drawn_today(k, med, now):
            return False
    return True


def first_station_v1(doctrine):
    """manager.first_station's doctrine list (v1): where a newcomer is sent first, in order."""
    return V1["first"].get(doctrine, V1["first_default"])


def first_order_v1(med, doctrine, failing=False):
    """v1's whole first-station order (manager.first_station before its free-slot search): recovery only for a failing
    body; else a Hush Cradle first under the hush mark, then the doctrine's list."""
    if failing:
        return recovery_for(None, 1)
    calm, mark = V1["first_hush"]
    h = _fin((med if isinstance(med, dict) else {}).get("hush", 0.0))
    return (tuple(calm) if (h if h is not None else 0.0) < mark else ()) + first_station_v1(doctrine)


def doctrine_wants(doctrine, gen=1):
    """Where the hive wants its rested stock (v1: cantor.DOCTRINE_WANTS exactly - None for an unknown doctrine, the
    caller's default then).  Gen 2: the live holding kinds the doctrine weights above 1 (doctrine.wants), heaviest
    first - never a recovery kind (ECONOMY 5.3)."""
    if gen != 2:
        return V1["wants"].get(doctrine)
    out = []
    for k in BLOCK_ORDER:
        r = SPECS[k]
        w = field(k, "doctrine", 2)["wants"].get(doctrine, 1.0)
        if r["live"] and r["holds"] and r["capacity"] and w > 1.0 and not field(k, "recovery", 2) and 2 in r["gen"]:
            out.append((-w, _INDEX[k], k))
    return tuple(k for _, _, k in sorted(out)) or None


def prefill_fav(doctrine, gen=1, counts=None):
    """manager._prefill's favourites: v1 exactly; gen 2 - the doctrine's wanted kinds, the most built first (counts:
    plan["counts"]), then the tier-A holding kinds (ECONOMY 4.5)."""
    if gen != 2:
        return V1["fav"].get(doctrine, ())
    counts = counts or {}
    wanted = list(doctrine_wants(doctrine, 2) or ())
    wanted.sort(key=lambda k: (-int(counts.get(k, 0) or 0), _INDEX[k]))
    tier_a = [k for k in BLOCK_ORDER if SPECS[k]["live"] and SPECS[k]["tier"] == "A" and SPECS[k]["holds"]
              and SPECS[k]["capacity"] and 2 in SPECS[k]["gen"] and k not in wanted]
    return tuple(wanted + tier_a)


def staff_v1(hive, rng=None):
    """cantor._staff's wants, in order: [kind, ...] (the roll drawn only as v1 draws it)."""
    ctx = {"hive": hive, "rng": rng}
    return [k for k, rule in V1["staff"] if compile_rule(rule)(ctx)]


def kinds_making(res, gen):
    """The live kinds whose makes names this resource in a hive of generator `gen` (registry order): reach -> the
    organ, power -> the dynamo (manager._hive_beat's makers in both generators; the v2 economy's producers, ECONOMY
    4.5).  gen has no default, as in field(): a v1 hive's makers are not a factory's."""
    return tuple(k for k in BLOCK_ORDER if SPECS[k]["live"] and gen in SPECS[k]["gen"] and res in field(k, "makes", gen))


DRAW_MED = ("plasma", "hb", "plt")


# The daily draw budget (audit D6): a woman is drawn at most once a game day, whichever machine draws - the frame, the
# Orrery, the Spinneret, the Thorn's press, the Bellows, the Bloom: every kind of draw_kinds().  Each deficit a draw
# leaves (plasma, her haemoglobin, her platelets) stays under its own stop, but no gate of one kind reads what another
# has just taken; the budget is on the woman.  Her last draw is med.draw_t, a clock time: the framework stamps it while a
# kind's procedure raises one of DRAW_MED, in the world and out of it (devices._drew) - no kind keeps it, none can
# forget it.  A factory hive's allocator holds every draw kind's gate to DRAW_RULE (alloc.DRAW_RULE, the same clause:
# tested), rested() above does, and a draw kind takes nobody drawn within the day (devices.Devices._refuse).
DRAW_GAP_H = 24.0
DRAW_RULE = [["med.draw_h", ">=", DRAW_GAP_H]]


def draws(kind):
    """Does this kind draw her blood or plasma: does its med row raise plasma, hb or plt, in either generator?  (A kind
    without a row - a test's own - draws nothing the registry knows of.)"""
    r = SPECS.get(kind)
    if r is None:
        return False
    rows = [r["med"]] + ([r["v2"]["med"]] if "med" in r["v2"] else [])
    return any((_fin((m.get(f) or {}).get("in")) or 0.0) > 0 for m in rows for f in DRAW_MED)


def draw_kinds():
    """The kinds that draw her blood or plasma, in block order - the per-woman daily draw budget covers them all."""
    return tuple(k for k in BLOCK_ORDER if draws(k))


def drawn_today(kind, med, now=None):
    """Would this kind draw her a second time within a game day (the budget's one question)?  False for a kind that
    draws nothing and for a woman never drawn; now None (nobody has a clock): any draw she remembers counts."""
    t = _fin((med if isinstance(med, dict) else {}).get("draw_t"))
    if t is None or not draws(kind):
        return False
    return _fin(now) is None or (now - t) / GAME_HOUR < DRAW_GAP_H


TONE_STILL, TONE_WORK = -0.1, -0.02      # her muscle tone, a game day: held still in a machine; at labour


def tone_day(kind, gen=1):
    """What a game day in this kind does to her muscle tone by itself (economy_minds.md 8.3): a machine that holds her
    still wastes it, labour hardly (a crowned woman's, one walking or working at a station), stasis not at all; nor does
    the drift touch it in a kind that moves it itself (its row's med or its recovery rates name tone: the Drover trains
    it).  None for a kind without a row: the outside rate."""
    if kind not in SPECS:
        return None
    body = field(kind, "body", gen) or {}
    if body.get("stasis") or "tone" in (field(kind, "med", gen) or {}):
        return 0.0
    r = _fin(((field(kind, "recovery", gen) or {}).get("rates") or {}).get("tone"))
    if r is not None:
        return 0.0 if r > 0 else r * 24.0       # (a recovery kind's own rate is a game hour's)
    return TONE_WORK if field(kind, "crowned", gen) or body.get("posture") in ("walking", "working") else TONE_STILL


# where a med need points the recovery choice (the worst first): a field's share of its v1 exit mark
_NEED_MARKS = (("plasma", 0.55, "plasma"), ("hb", 0.25, "hb"), ("plt", 0.35, "plt"), ("strain", 0.85, "strain"),
               ("hoarse", 0.85, "hoarse"))


def worst_need(med):
    """Her worst med need (a NEEDS key) by its share of the exit mark that moves her, or None when nothing is past half."""
    med = med if isinstance(med, dict) else {}
    best = None
    for f, mark, need in _NEED_MARKS:
        v = _fin(med.get(f, MED_DEFAULTS[f]))
        if v is not None and v / mark >= 0.5 and (best is None or v / mark > best[0]):
            best = (v / mark, need)
    b = _fin(med.get("bone", 1.0))
    if b is not None and (1.0 - b) / 0.28 >= 0.5 and (best is None or (1.0 - b) / 0.28 > best[0]):
        best = ((1.0 - b) / 0.28, "bone")
    return best[1] if best else None


def fallback_for(med, order=None, doctrine=None, gen=1, body=None, failing=False, now=None):
    """Where a Keeper leading her goes when the order's device is gone or full (alien_actions.HollowLead's fallbacks,
    alien_mind._bg_orders' and _dest_for's station): the kinds in order - the caller takes the first with a free place.
    failing: her body is failing (devices.failing: True, or the vital's name).

    gen 1: exactly the v1 order (manager.first_station's: first_order_v1) - the hives of generator 1 behave as before.
    gen 2 (economy_minds.md 4.5, condition-aware): a failing body to the recovery kinds for that vital only; else the
    order's own fallbacks (its `fb`: her exit's destinations), else the recovery kinds treating her worst need - then
    the doctrine's first stations whose entry gate she passes (never a draw for a drained woman, nor a second one
    within a game day: drawn_today, by the clock now)."""
    if gen != 2:
        return tuple(first_order_v1(med, doctrine, bool(failing)))
    if failing:
        return recovery_for(failing if failing in VITALS else "vital", 2)
    fb = [k for k in (order.get("fb") or ()) if isinstance(k, str)] if isinstance(order, dict) else []
    if not fb:
        need = worst_need(med)
        if need is not None:
            fb = list(recovery_for(need, 2))
    for k in first_station_v1(doctrine):
        if k not in fb and (k not in SPECS or rested(med, (k,), gen=2, body=body, now=now)):
            fb.append(k)
    return tuple(fb)


def will(ah, flag, bg=0.0):
    """A will flag as the device reads it (economy_minds.md 7.1, 7.4): her hold record's value in the world (0..1),
    the kind's background constant `bg` out of it (ah None).  One call site a flag (R-5 greps for it)."""
    if ah is None:
        return bg
    v = _fin(_get(ah, flag, 0.0))
    return clamp(v) if v is not None else 0.0


def flags(kind, gen=1):
    """update_held's situation flags from the posture (economy_minds.md 4.5): sitting in a seat or a reclined chair;
    working at a station, or crowned (v1: the loom both, the memory loom sitting, the wheel working); lies - her body
    already at rest (lying, curled), so a faint shows as rest, not a collapse (devices.Devices._update_held's anim: v1
    the berth and the cradle)."""
    p = (field(kind, "body", gen) or {}).get("posture")
    return {"sitting": p in ("seated", "reclined"), "working": p == "working" or bool(field(kind, "crowned", gen)),
            "lies": p in ("lying", "curled")}


def kinds_with_hook(hook, gen=1):
    """The live kinds whose row names this hook, in registry order: the sites that call a kind's extension by name read
    it here - serve: the feeders (the crown's vine task, the framework's meal for a held woman), bowl: the Keepers'
    feeding, intake: the Maw, speak: the Cantor's dais, rest: the rest niches, start: the skin vat, ..."""
    return tuple(k for k in BLOCK_ORDER if SPECS[k]["live"] and gen in SPECS[k]["gen"] and hook in field(k, "hooks", gen))


def store_kinds(gen=1):
    """The kinds that keep a woman in store - a session of kind "hold" (v1: the Transport Rack's berth; the factory's
    Shelf Ward): the gallery takes its specimens from them, a Keeper "stores" her there (the choir_store line), and
    cantor._rested takes a worker from them first."""
    return tuple(k for k in BLOCK_ORDER if SPECS[k]["live"] and gen in SPECS[k]["gen"] and SPECS[k]["holds"]
                 and (field(k, "session", gen) or {}).get("kind") == "hold")


def mend_kinds(gen=1):
    """The recovery kinds that mend her (her clock runs: not stasis), best first: a failing woman in a pen or in a
    stasis berth goes to these (cantor._stock - v1: the Hush Cradle)."""
    return tuple(k for k in recovery_for(None, gen) if not (field(k, "body", gen) or {}).get("stasis"))


def staff_sources(gen=1):
    """Where cantor._rested looks for a woman fit to work, best first (its score: the index here, plus her strain): the
    stores, then the menders (a recovered woman) - v1: the berth, then the cradle."""
    st = store_kinds(gen)
    return st + tuple(k for k in mend_kinds(gen) if k not in st)


def machines(gen=1):
    """The kinds a Wright looks over (alien_mind._wright's inspect): every live kind but the Hollow's own furniture
    (V1["not_machines"]: the rest niche, the Cantor's dais)."""
    return tuple(k for k in BLOCK_ORDER if SPECS[k]["live"] and gen in SPECS[k]["gen"] and k not in V1["not_machines"])


def chore_score(chore, caste, tend):
    """A caste's score for an open chore (economy_minds.md 6.2): w x (0.6 + 0.6 tend) - or the chore's own score for
    that caste, base + a tend x tend (v1's Drone at a loom's tray: 0.8 + 0.3 tend).  tend: the unit's drive, 0..1."""
    t = _fin(tend)
    t = 0.5 if t is None else t
    own = (chore.get("score") or {}).get(caste)
    if own:
        return own[0] + own[1] * t
    return chore["w"] * (0.6 + 0.6 * t)


GENERIC_CHORES = (                  # appended to every kind in a gen-2 hive (economy_minds.md R6, integration G-8)
    {"job": "repair", "caste": ("wright",), "when": [["dev.fault", "is", True]], "w": 1.3, "dur": 6.0, "anim": "work",
     "needs": {"clotsilk": 1, "plates": 1}, "fn": "repair", "unseen_h": 1.0, "claim": "dev", "ttl": 60.0, "boost": None},
    {"job": "regrow", "caste": ("wright",), "when": [["dev.broken", "is", True]], "w": 1.2, "dur": 20.0, "anim": "work",
     "needs": {"bloom": 1, "clotsilk": 2}, "fn": "regrow", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0, "boost": None},
    {"job": "service", "caste": ("wright",),
     "when": {"any": [[["dev.p_low", "is", True]], [["dev.sab", "is", True]], [["dev.svc_h", ">=", 48.0]]]},
     "w": 0.5, "dur": 6.0, "anim": "work", "needs": {}, "fn": "service", "unseen_h": 4.0, "claim": "dev", "ttl": 60.0,
     "boost": {"when": [["dev.sab", "is", True]], "w": 0.9}},
)
REPAIR_PLUS = {"gems": ("dynamo", "galvanic", "ignition", "vigil", "orrery"),
               "silk": ("ganglion", "lattice", "mindseye", "mirrorhands", "memory", "vigil")}


def acts_of(kind):
    """(verbs, effects) of a kind: its compiled table's where its class has one (panel.compile_controls: the framework's own
    among them), else its row's."""
    dv = sys.modules.get(__package__ + ".devices")
    k = getattr(dv, "KINDS", {}).get(kind)
    if getattr(k, "controls", None) is not None:
        return dict(k.verbs), dict(k.effects)
    return field(kind, "verbs", 2) or {}, field(kind, "effects", 2) or {}


def chores_for(kind, gen=1):
    """The kind's ChoreSpecs in a hive of generator `gen`: its own (gen 2: with its v2 overrides) and, in a gen-2 hive,
    the generic repair and regrow - and service for a kind with a sabotage verb or dials (G-8)."""
    own = [dict(c) for c in field(kind, "chores", gen)]
    if gen != 2:
        return own
    jobs = {c["job"] for c in own}
    verbs = acts_of(kind)[0]
    for c in GENERIC_CHORES:
        if c["job"] in jobs:
            continue
        if c["job"] == "service" and not ("dial" in verbs or "sabotage" in verbs.values()):
            continue
        c = json.loads(json.dumps(c))
        if c["job"] == "repair":
            for res, ks in REPAIR_PLUS.items():
                if kind in ks:
                    c["needs"][res] = 1
        own.append(c)
    return own


def flow_graph(tier="A", *, gen):
    """The resource <-> kind graph of makes and eats (economy_minds.md 2.12) in a hive of generator `gen` (no default,
    as in field()): {"makes": {res: kinds}, "eats": {res: kinds}} over the kinds such a hive builds - the tier's and
    the 14 old ones (tier None: every tier)."""
    g = {"makes": {}, "eats": {}}
    for k in BLOCK_ORDER:
        if gen not in SPECS[k]["gen"] or (tier is not None and SPECS[k]["tier"] not in (tier, "old")):
            continue
        for side in ("makes", "eats"):
            for res in field(k, side, gen):
                if res != "_how":
                    g[side].setdefault(res, []).append(k)
    return g


# ====================================================================== the dump (R-12, G-13)
def normalise(v):
    """v as JSON would give it back: tuples as lists, every dict key a string (ValueError for a key that is not)."""
    if isinstance(v, dict):
        out = {}
        for k, x in v.items():
            if not isinstance(k, str):
                raise ValueError("kindspec: a non-string key %r cannot be dumped" % (k,))
            out[k] = normalise(x)
        return out
    if isinstance(v, (list, tuple)):
        return [normalise(x) for x in v]
    if isinstance(v, float) and not math.isfinite(v):
        raise ValueError("kindspec: a non-finite number cannot be dumped")
    return v


def dump():
    """Every row, normalised to JSON (json.loads(json.dumps(dump())) == dump()): what tools/dump_kindspec.py writes,
    and what the browser's registry tests read (integration G-13)."""
    return {k: normalise(SPECS[k]) for k in BLOCK_ORDER}


_load()
