"""Every player-facing string the device panel engine sends (CONTROLS 6.1, 2.7, 2.11-2.14, 3.6-3.9; integration 3.4;
audit 2 #4), in one place the word scans read (tests/test_hollow_words.py scans this module; tests/test_hollow_panel.py
scans every table the engine builds).

    RESULT[code], OK, COUNTED       the answers to an act (hdev_result) and which of them the guard counts
    TEXT[key]                       the engine's other lines (holds, finds, presets, the open panel's notices)
    WHY[key], NEED[need]            the shared reasons a control is disabled or an act refused
    PHRASES[key], TAPS[key]         the fixed lists the player's words reach a held woman by (never free text)
    TABS, TAB_ORDER, STATES, POWER  tab labels and icons, the state and power lamps' words and tones
    LABELS[id]                      the framework's widget labels (header, held, hive, tamper, find)
    FAIL_WORDS                      the vital floor's vitals in words (wave 0's, moved from devpanel.js)
    LOOKS[key]                      the labels and tips of panel.LOOKS_COMMON (audit 2 #4)
    OVERLOAD, OVERRIDE              the framework sequence's and verb's labels (CONTROLS 3.6, 3.7)
    DONE[(kind, verb)]              the line an act answers with ("*" for the framework's own verbs); done()
    LOG[(kind, key)]                telemetry templates with named fields ({hb}, {name}); log_text()
    describe(kind), label(kind)     a kind's describe line and name: its KindSpec row (one truth), else the kind's own
    held_words(s), ago_words(s)     game time in words

The kinds' own DONE and LOG lines live in their per-kind text modules (sentient/hollow/klines/<key>.py, plan 0.3):
load_klines() merges every module named in klines/__init__.py's KINDS (validated: keys of the module's own kind only,
plain one-line strings, templates whose fields are plain names) and runs once at import; with no klines package yet it
loads nothing.  Pure: nothing of the game is imported but the KindSpec registry (itself import-free) on first use.
"""
import importlib
import string

# ---------------------------------------------------------------------------------------------------- act answers
# code -> text (CONTROLS 2.7).  `ok` answers with the verb's own DONE line, `precondition` with the verb's why, `wrong`
# with the lock's own line; these are the fallbacks.
RESULT = {
    "ok": "Done.",
    "holding": "Hold it...",
    "cancelled": "You let go.",
    "stale": "The panel had changed: look again.",
    "bad": "That cannot be set so.",
    "refused": "Nothing happens.",
    "precondition": "Not now.",
    "hold_short": "You let go too soon.",
    "need_item": "You lack what that needs.",
    "cooldown": "Not yet.",
    "wrong": "A dry clack: the tumblers fall back.",
    "locked_out": "It will not turn again yet.",
    "nothing": "Nothing changes.",
    "full": "Your pack is full.",
    "busy": "Something else is under your hand.",
}
OK = frozenset(("ok", "holding"))                    # the codes answered with ok: true
COUNTED = frozenset(("stale", "bad", "refused"))     # refusals the guard counts (devices.REFUSED, steps 1-5 of 3.3)

TEXT = {
    "changed": "The panel changed under your hand.",
    "closer": "Step closer to it.",
    "far": "She is beyond your sight.",
    "far_doing": "beyond your sight",
    "found": "Found {n}.",
    "found_none": "Nobody answers to that.",
    "two_letters": "Type at least two letters.",
    "query_bad": "Use plain letters, at most 32.",
    "kin_of": "kin of {name}",
    "seen": "seen {ago}",
    "preset_builtin": "That name belongs to a built-in preset.",
    "preset_kind_max": "You can keep 8 presets for each kind.",
    "preset_all_max": "You can keep 64 presets in all.",
    "preset_name": "A preset's name is 1 to 24 plain characters.",
    "preset_saved": "Preset saved.",
    "preset_deleted": "Preset deleted.",
    "preset_loaded": "Preset loaded.",
    "preset_unknown": "There is no preset of that name.",
    "reset": "Every look back to the hive's own.",
    "fuse": "Stand clear.",
    "fuse_dropped": "Someone is in it: the governor drops back.",
    "overloaded": "The governor bursts: the machine is broken.",
    "dash": "-",
    "log_unknown": "The device marked a change.",
}

# ---------------------------------------------------------------------------------------------------- reasons
WHY = {
    "empty_place": "Nobody is held there.",
    "occupied": "Only with nobody in it.",
    "trap": "Only with nobody on it.",
    "circuit": "Only with her circuit closed.",
    "reserve": "The hive keeps that for its captives' care.",
    "broken": "It is broken.",
    "first": "{label} first.",
    "not_yet": "Not yet.",
    "at_limit": "It turns no further that way.",
    "lock_out": "It will not turn again yet.",
    "lock_open": "It is already open.",
    "fuse": "The fuse is burning.",
    "latched": "The hive must reset it.",
    "far": "She is beyond your sight.",
    "nothing_left": "There is nothing to take.",
    "no_rows": "Search first.",
    "cap": "Not again so soon.",
    "no_choice": "There is nothing to choose now.",
    "choice_gone": "That is no longer there to choose.",
    "no_ledger": "This hive keeps nothing it would reach.",
}
NEED = {
    "sigil": "You need a hive sigil.",
    "metal": "You need a metal tool.",
    "metal_or_plate": "You need a metal tool or a chitin plate.",
    "food": "You carry no food.",
}

# ---------------------------------------------------------------------------------------------------- the player's words
PHRASES = {
    "help": "Help is coming.",
    "hold": "Hold on - not much longer.",
    "name": "Remember your name.",
    "look": "Your people are looking for you.",
    "breathe": "Breathe slowly. You are not alone.",
}
TAPS = {
    "hope": "Long, short, long: hope.",
    "together": "Three short: together.",
    "wait": "Two long: wait.",
}

# ---------------------------------------------------------------------------------------------------- tabs, lamps
TABS = {
    "held": ("Held", "body"),
    "machine": ("Machine", "gears"),
    "hive": ("Hive", "hive"),
    "tamper": ("Tamper", "warn"),
    "looks": ("Looks", "appearance"),
    "find": ("Find", "search"),
}
TAB_ORDER = ("held", "machine", "hive", "tamper", "looks", "find")
# the device state lamp h.state (CONTROLS 2.4): state -> (word, tone)
STATES = {
    "run": ("working", 0),
    "idle": ("idle", 0),
    "eased": ("eased", 1),
    "halted": ("halted", 1),
    "jammed": ("jammed", 2),
    "stilled": ("stilled", 1),
    "capped": ("capped", 1),
    "fault": ("fault", 2),
    "broken": ("broken", 3),
}
# the deck's power band h.power (ECONOMY 2.5): band -> (word, tone)
POWER = {
    "full": ("power full", 0),
    "dim": ("power dim", 1),
    "shed": ("power shed", 2),
    "release": ("power releasing", 3),
    "failed": ("power failed", 3),
}
FAIL_WORDS = {"blood": "blood loss", "water": "thirst", "food": "hunger", "air": "breath", "cold": "cold", "heat": "fever"}

LABELS = {
    "h.state": "State",
    "h.power": "Power",
    "h.who": "Held",
    "who.name": "Name",
    "who.for": "Held for",
    "who.doing": "Doing",
    "slots": "Places",
    "vit": "Vitals",
    "toll": "Load on her",
    "mode": "Doing",
    "lines": "Lines",
    "lines.res": "Line",
    "lines.way": "Way",
    "lines.lv": "Level",
    "makes": "makes",
    "eats": "eats",
    "alarm": "Alarm",
    "alarm.mark": "a woman freed",
    "log": "Telemetry",
    "find": "Census",
    "legacy.st": "Machine state",
    "legacy.vit": "Readings",
    "legacy.k": "Reading",
    "legacy.v": "Value",
}

# ---------------------------------------------------------------------------------------------------- the Looks
# panel.LOOKS_COMMON (audit 2 #4): what every kind's Looks tab offers besides its own fields - all of it what the player
# sees or hears, read by the browser alone (never a body, a mind or perception); pulses within the light rule.
LOOKS = {
    "lk_hue": ("Light hue", "The colour of its lamps and glands - what you see."),
    "lk_light": ("Light intensity", "How bright its lamps glow - what you see. Changes ease in; nothing flashes."),
    "lk_pulse": ("Glow pulse rate", "How fast its glow swells and fades, at most twice a second and never a flash."),
    "lk_haze": ("Haze density", "How thick its haze looks to you, never more than the device's own."),
    "lk_membrane": ("Membrane translucency", "How much its membranes let you see through them."),
    "lk_vein": ("Vein colour", "The colour of the veins and conduits it shows you."),
    "lk_sparks": ("Spark density", "How many sparks and motes drift about it - what you see."),
    "lk_hum": ("Machine sound (what you hear)", "How loud its machinery is to you; she hears what she hears."),
    "lk_hall": ("Hall lights from its console", "How brightly the hall lamps near it glow for you."),
}

# ---------------------------------------------------------------------------------------------------- framework verbs
OVERLOAD = {
    "seq": "Overload it",
    "ov_open": "Open the governor housing",
    "ov_push": "Push the governor past its stop",
    "fuse": "Stand clear",
}
OVERRIDE = "Trip the restraints"           # the override's label when a kind names none (each kind names its own)
FREE = "Unfasten her"                      # free's label when a kind names none
DIAL = "dial"

# DONE: (kind, verb) -> the line an act answers with; "*" holds the framework's lines.  The kinds' own come from klines.
DONE = {
    ("*", "dial"): "It turns, and the machine eases.",
    ("*", "override"): "The restraints spring open with a clatter; she is out.",
    ("*", "ov_open"): "The housing comes away; the governor lies bare.",
    ("*", "ov_push"): "The governor grinds past its stop. Stand clear.",
    ("*", "free"): "She is free of it.",
    ("*", "free_all"): "Every one of them is free of it.",
    ("*", "phrase"): "She hears you.",
    ("*", "tap"): "She feels it through the plate.",
    ("*", "take"): "You take it.",
    # the Harvest Frame
    ("frame", "dial"): "The pumps slow; the pull in her arms eases.",
    ("frame", "halt"): "The pumps stop; the lines hang still in her arms.",
    ("frame", "rinse"): "The gland tips and lets go: her blood runs back down the lines, warm.",
    ("frame", "free"): "The clamps open rib by rib; she steps down on her own feet.",
    ("frame", "choke"): "Its feed is pinched shut. Nothing will set here until a Wright clears it.",
    ("frame", "gem"): "It comes away from the gland half grown, still warm.",
    ("frame", "override"): "The clamps spring; the gland gives back what it held and she is out.",
    # the Transport Rack
    ("berth", "wake"): "The mist thins. Behind the glass her eyes begin to move.",
    ("berth", "free"): "The lid sighs up; cold mist rolls out over the rail, and her with it.",
    ("berth", "drain"): "Its charge runs out into the rack. No mist will rise in it now.",
    # the Hush Cradle
    ("cradle", "purge"): "The sweetness thins and drifts off from under the canopy. She draws one clean breath, and another.",
    ("cradle", "free"): "The cords let the bed down. She slides off its padded edge, warm and unsteady.",
    ("cradle", "resin"): "It peels from the cords in one sticky, sweet-smelling sheet.",
    # the Lithic Cocoon
    ("cocoon", "dial"): "The amber pales. It draws more slowly of her now.",
    ("cocoon", "water"): "She drinks it down to the last drop, and leans her head back.",
    ("cocoon", "score"): "The bands are cut half through: shins, hips, arms. Already the resin beads in the cuts.",
    ("cocoon", "free"): "The bands crack and fall. She steps down from the shell; what was ripe on it falls with her.",
    ("cocoon", "geode"): "It comes away with a crack she feels in her back.",
    ("cocoon", "sour"): "The amber clouds and goes grey. It will take nothing of anyone now.",
    # the Labor Loom
    ("loom", "dial"): "The shuttle slows, and her hands with it.",
    ("loom", "rest"): "The sleeves slacken. Her hands lie open on the bone.",
    ("loom", "still"): "The tendrils stop in the middle of a stitch and let her hands lie.",
    ("loom", "crown"): "Its spines draw in, one after another. She blinks: her hands are her own.",
    ("loom", "free"): "The sleeves slide off her arms. She turns her hands over as if they were new.",
    ("loom", "snap"): "It goes with a dry crack; the tendrils hang loose over the bench.",
    ("loom", "tray"): "You tip out what her hands made, warm still.",
    ("loom", "override"): "The sleeves spring open, the crown drops dead in your hands, and she is out.",
    ("dynamo", "dial"): "The great wheel leans slower; their steps shorten with it.",
    ("dynamo", "brake"): "The pawls drop one after another, and the wheel runs down, sighing.",
    ("dynamo", "crown"): "Its spines draw in, one after another. She sways, and stands on her own feet.",
    ("dynamo", "free"): "She steps over the rim, on to ground that does not move.",
    ("dynamo", "jam"): "The axle jams with a crack of bone; the great wheel shudders to a stop.",
    ("dynamo", "override"): "The pawls slam home, the crown drops dead in your hands, and she is over the rim.",
    ("memory", "dial"): "The threads of light slow on her hair.",
    ("memory", "still"): "The filaments dim one after another. Over her the cloud begins to empty.",
    ("memory", "free"): "The halo lifts off her hair and folds up into the dark. Her eyes find you.",
    ("memory", "scramble"): "Your hand goes through the light: roofs, roads and faces run into each other, into noise.",
    ("echo", "dial"): "The bell's ringing dulls, as if snow had fallen in it.",
    ("echo", "free"): "The bell lifts off her. She says one word, quietly, to hear that it is hers.",
    ("echo", "reed"): "The reed splits with a small dry sound. What the bell keeps now is a rattle.",
    ("vine", "bowl"): "The pod folds, and grey-green gel fills the bowl. It smells of nothing at all.",
    ("skinvat", "spoil"): "The fluid clouds. What had a brow and a mouth in it lets go of both.",
    ("rest", "foul"): "The niche goes dull and sour. Nothing will mend in there tonight.",
    ("nexus", "smear"): "Under your sleeve the glyphs run into one another. Its next word will come out wrong.",
    ("maw", "stay"): "The band stays open on its hook. The arch will let her by without it.",
    ("maw", "free"): "The ribs give. She is out from under them, both hands her own.",
    ("maw", "back"): "It comes up out of the crop, cold and dry. It was hers.",
    ("maw", "jaw"): "Something turns in the hinge, and the ribs stop half shut.",
    ("organ", "rest"): "The plate loosens. The hum goes out of her, and she breathes for herself.",
    ("organ", "water"): "She drinks. For a moment nothing hums in her.",
    ("organ", "free"): "The clasps let go of her back; behind her the chord drops a voice and breaks.",
    ("organ", "crack"): "The pipe splits from mouth to crown with a groan.",
}
DONE_CLASS = {
    "care": "It eases.",
    "release": "It gives.",
    "sabotage": "It is done.",
    "loot": "You take it.",
    "info": "Noted.",
    "cosmetic": "Done.",
}
# LOG: (kind, key) -> a template; "*" the framework's own telemetry.
LOG = {
    ("*", "dial"): "A dial was turned down to {v}",
    ("*", "dial_up"): "A dial was turned up to {v}",
    ("*", "freed"): "{name} was let out",
    ("*", "override"): "The restraints were tripped",
    ("*", "fuse"): "The governor is past its stop",
    ("*", "fuse_dropped"): TEXT["fuse_dropped"],
    ("*", "broken"): "The machine broke",
    ("*", "lock_out"): "A lock refused three tries",
    ("*", "lock_open"): "A lock was opened",
    ("*", "ov_open"): "The governor housing was opened",
}

_KEY_OK = frozenset(string.ascii_lowercase + string.digits + "_")
TEXT_MAX = 140                              # a DONE line or a log template (a panel result line's worth)


def _is_key(s):
    return isinstance(s, str) and 0 < len(s) <= 40 and s[0].isalpha() and s[0].islower() and set(s) <= _KEY_OK


def fields_of(template):
    """The named fields of a template, in order; ValueError for anything but plain {name} fields."""
    out = []
    for _lit, name, spec, conv in string.Formatter().parse(template):
        if name is None:
            continue
        if not _is_key(name) or spec or conv:
            raise ValueError("a template field must be a plain {name}: %r in %r" % (name, template))
        out.append(name)
    return out


def _fmt_num(v):
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        if v != v or v in (float("inf"), float("-inf")):
            return TEXT["dash"]
        if abs(v - round(v)) < 1e-9:
            return str(int(round(v)))
        return ("%.2f" % v).rstrip("0").rstrip(".")
    return None


def render(template, params):
    """A template with its fields filled (numbers plainly, anything missing as a dash; never str.format's own
    attribute or index access)."""
    out = []
    for lit, name, _spec, _conv in string.Formatter().parse(template):
        out.append(lit)
        if name is None:
            continue
        v = (params or {}).get(name)
        s = _fmt_num(v)
        if s is None:
            s = v if isinstance(v, str) else TEXT["dash"]
        out.append(s[:60])
    return "".join(out)


def numbers_of(template, params):
    """The numbers of a log entry for its glyph line, in the template's field order (names and words carry none)."""
    out = []
    for name in fields_of(template):
        v = (params or {}).get(name)
        if isinstance(v, (int, float)) and not isinstance(v, bool) and v == v and abs(v) != float("inf"):
            out.append(v)
    return out


def done(kind, verb, cls=None):
    """The line an act on kind's verb answers with: the kind's own, the framework's, the class's, "Done."."""
    return DONE.get((kind, verb)) or DONE.get(("*", verb)) or DONE_CLASS.get(cls) or RESULT["ok"]


def log_text(kind, key, params=None):
    t = LOG.get((kind, key)) or LOG.get(("*", key))
    if t is None:
        return TEXT["log_unknown"]               # (never a raw key shown as words)
    return render(t, params)


def log_template(kind, key):
    return LOG.get((kind, key)) or LOG.get(("*", key))


# ---------------------------------------------------------------------------------------------------- words for time
def held_words(secs, hour=50.0):
    """Game time in words from clock seconds (a game hour is `hour` clock s): "under a minute", "12 min", "1 h 20 min",
    "2 days 3 h" - the Display Stand's held-for, in the game's own hours."""
    try:
        s = float(secs)
    except (TypeError, ValueError):
        return TEXT["dash"]
    if s != s or s < 0.0:
        return TEXT["dash"]
    mins = int(s / hour * 60.0 + 1e-9)
    if mins < 1:
        return "under a minute"
    if mins < 60:
        return "%d min" % mins
    h, m = divmod(mins, 60)
    if h < 24:
        return "%d h" % h if m == 0 else "%d h %d min" % (h, m)
    d, h = divmod(h, 24)
    return ("%d day" % d if d == 1 else "%d days" % d) + ("" if h == 0 else " %d h" % h)


def ago_words(secs, hour=50.0):
    """How long ago, in game time: "just now", "seen 12 min ago" style words (without "seen")."""
    w = held_words(secs, hour)
    if w == TEXT["dash"]:
        return w
    if w == "under a minute":
        return "just now"
    return w + " ago"


# ---------------------------------------------------------------------------------------------------- a kind's words
def _row(kind):
    try:
        from . import kindspec
        return kindspec.SPECS.get(kind)
    except Exception:
        return None


def describe(kind, fallback=""):
    """A kind's describe line: its KindSpec row's (the one truth, word-scanned there), else the kind's own."""
    r = _row(kind)
    d = r.get("describe") if r else None
    return d if isinstance(d, str) and d else (fallback if isinstance(fallback, str) else "")


def label(kind, fallback=""):
    r = _row(kind)
    d = (r.get("label") or r.get("name")) if r else None
    return d if isinstance(d, str) and d else (fallback if isinstance(fallback, str) and fallback else kind)


def alien(kind, fallback=None):
    """(name, translation) of a factory kind's alien designation (its KindSpec row), else the fallback."""
    r = _row(kind)
    a = r.get("alien") if r else None
    if a is None:
        a = fallback
    if isinstance(a, dict):
        a = (a.get("name"), a.get("tr"))
    if isinstance(a, (tuple, list)) and len(a) == 2 and all(isinstance(x, str) and x for x in a):
        return (a[0], a[1])
    return None


# ---------------------------------------------------------------------------------------------------- the klines loader
KLINES = ()                                 # the kinds whose text modules were merged


def _check_kline(mod_key, table, what):
    if table is None:
        return {}
    if not isinstance(table, dict):
        raise ValueError("klines/%s.py: %s must be a dict" % (mod_key, what))
    out = {}
    for k, v in table.items():
        if not (isinstance(k, tuple) and len(k) == 2 and k[0] == mod_key and _is_key(k[1])):
            raise ValueError("klines/%s.py: %s key %r must be (%r, <key>)" % (mod_key, what, k, mod_key))
        if not isinstance(v, str) or not v.strip() or len(v) > TEXT_MAX or "\n" in v:
            raise ValueError("klines/%s.py: %s[%r] must be one plain line of at most %d characters" % (mod_key, what, k, TEXT_MAX))
        if what == "LOG":
            fields_of(v)
        out[k] = v
    return out


def load_klines(package=None, kinds=None):
    """Merge the DONE and LOG tables of every per-kind text module named in klines/__init__.py's KINDS (plan 0.3) into
    DONE and LOG.  Returns the kinds merged.  No klines package (before WP-24 writes it): nothing.  A module that breaks
    the rules is a ValueError naming it (as the KindSpec rows are checked at import)."""
    global KLINES
    pkg = package or (__package__ + ".klines")
    try:
        root = importlib.import_module(pkg)
    except ImportError:
        return ()
    names = kinds if kinds is not None else getattr(root, "KINDS", ())
    if not isinstance(names, (tuple, list)):
        raise ValueError("klines/__init__.py: KINDS must be a tuple of kind keys")
    done_new, log_new = {}, {}
    for key in names:
        if not _is_key(key):
            raise ValueError("klines/__init__.py: %r is not a kind key" % (key,))
        mod = importlib.import_module("%s.%s" % (pkg, key))
        done_new.update(_check_kline(key, getattr(mod, "DONE", None), "DONE"))
        log_new.update(_check_kline(key, getattr(mod, "LOG", None), "LOG"))
    DONE.update(done_new)
    LOG.update(log_new)
    KLINES = tuple(KLINES) + tuple(k for k in names if k not in KLINES)
    return tuple(names)


def all_strings():
    """Every player-facing string of this module (the word scans read them all)."""
    out = list(RESULT.values()) + list(TEXT.values()) + list(WHY.values()) + list(NEED.values())
    out += list(PHRASES.values()) + list(TAPS.values()) + [v[0] for v in TABS.values()]
    out += [v[0] for v in STATES.values()] + [v[0] for v in POWER.values()] + list(FAIL_WORDS.values())
    out += list(LABELS.values()) + [x for v in LOOKS.values() for x in v] + list(OVERLOAD.values())
    out += [OVERRIDE, FREE] + list(DONE.values()) + list(DONE_CLASS.values()) + list(LOG.values())
    return out


for _t in LOG.values():                     # the framework's own templates are checked like the kinds'
    fields_of(_t)


def load_each(package=None):
    """load_klines for every kind of klines.KINDS, each for itself (what runs at import, as captive_mind does it): a module
    that breaks the rules costs its own kind its panel words, said once in the log with the reason, and never keeps the game
    from starting.  Returns the kinds merged.  (load_klines itself raises: that is what the suites call.)"""
    pkg, got = package or (__package__ + ".klines"), []
    try:
        names = tuple(getattr(importlib.import_module(pkg), "KINDS", ()))
    except ImportError:
        return ()
    except Exception:
        from ..core import errors
        errors.report("the Hollow: the factory kinds' panel words")
        return ()
    for key in names:
        try:
            got += load_klines(package=pkg, kinds=(key,))
        except Exception as e:
            from ..core import errors
            why = "%s: %s" % (type(e).__name__, e)
            errors.note(("panel_text", key, why), "[hollow] the kind %r goes without its own panel words (klines/%s.py): %s" % (key, key, why))
    return tuple(got)


load_each()
