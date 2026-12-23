"""The Breeder's settings and the maths it shares with the browser - pure: no game imports.

The Breeder is a large placeable machine (a player-only device, nothing to do with the Hollow): a male NPC sealed in a
canister and a female NPC held in a mechanical frame on the outside right, legs spread and bent so her crotch faces
out.  When it is switched on and both are in, it makes her pregnant using him as the other parent, carries the child for
Fertility Time, births it, rests a few moments, and starts again - an NPC creation machine.  The whole thing is unwanted
and humiliating for the woman in it.

Imported by sim/breeder.py (the machine) and mirrored line for line by web/js/breeder_pose.js (the panel and the pose):
the settings table SPEC and its cleaning rule clean_cfg (with the one rounding rule both languages compute bit for bit,
round_d), the pain a Fertility Time puts on her (faster is more painful), and the frame's fixed pose for her.

Adult content - including sexual content - is allowed here: the game carries an 18+ startup notice, and the people in
the machine are real bodies with real feelings.
"""
import math
import re

# ---------------------------------------------------------------------------------------------------- the settings
# key: ("f", lo, hi, default, decimals) | ("b", default) | ("c", default) | ("e", choices, default)
SPEC = {
    "fertility": ("f", 5.0, 600.0, 30.0, 1),       # seconds she stays pregnant (the child's time inside her); faster is more painful
    "pause":     ("f", 1.0, 120.0, 5.0, 1),        # seconds the machine rests between cycles (the "few moments")
    "running":   ("b", False),                     # the machine switched on (needs both a male and a female in it)
    "face":      ("f", 0.0, 359.9, 180.0, 1),      # compass deg the machine faces (0 north/-z, 90 east/+x); set when placed
    "color":     ("c", "#ff5d8f"),                 # the machine's accent light: the frame, the canister ring, the panel
}
KEYS = tuple(SPEC)            # SPEC order: the only keys ever looked up in a message
DEFAULTS = {k: (v[3] if v[0] == "f" else v[2] if v[0] == "e" else v[1]) for k, v in SPEC.items()}

# the panel's live keys (what a browser may change); face is set when the machine is placed and kept
PANEL_KEYS = ("fertility", "pause", "running")

# the frame's fixed pose for the woman (the machine holds her this way; not a user setting).  These are the display
# stand's pose units (arm/leg = 0..1 abduction, hip = the ankle-cuff forward/back offset that bends the hip, tilt = deg
# recline) so the existing displayPose maths can pose her: legs spread and bent, hips forward, leaning back so her
# crotch faces out toward the user.  The arms hang low and passive - she is not restrained by them, only held.
FEMALE_POSE = {"arm": 0.12, "leg": 0.92, "hip": 40.0, "tilt": 12.0, "slack": 0.25}
# the man in the canister: standing, hands low, no display pose (he just stands inside the glass)
MALE_POSE = {"arm": 0.05, "leg": 0.0, "hip": 0.0, "tilt": 0.0, "slack": 1.0}

# the pose envelope the display maths keeps the woman inside (mirrors display_cfg LEG_RAD/HIP_RANGE/TILT_MAX)
LEG_RAD = 0.50            # hip abduction at leg 1
HIP_RANGE, TILT_MAX = (-20.0, 45.0), 20.0

# ---------------------------------------------------------------------------------------------------- the cycle
# the machine's phases (the panel shows where it is)
PHASES = ("idle", "impregnate", "pregnant", "birth", "pause")
IMPREGNATE_S = 2.5        # the act itself, real seconds (the machine's own clock)
BIRTH_S = 3.0             # the birth, real seconds (the frame holds her through it)
CHILD_AGE = 18.0          # the machine takes adults only
MENU_REACH = 10.0         # the panel
PLACE_REACH = 16.0        # capsule J at the machine

# the pain a Fertility Time puts on her: faster is more painful.  At the default 30 s it is a steady ache; at the
# fastest (5 s) it is agony.  pain_for returns the stimulus intensity to the nervous system (0..1).
PAIN_BASE = 0.45          # the ache at the default 30 s
PAIN_REF = 30.0           # the Fertility Time PAIN_BASE is calibrated at
PAIN_MAX = 1.0


def pain_for(fertility):
    """The stimulus the machine drives through her at this Fertility Time (0..1): faster is more painful."""
    f = float(fertility) if isinstance(fertility, (int, float)) and not isinstance(fertility, bool) else DEFAULTS["fertility"]
    if f <= 0.0:
        f = DEFAULTS["fertility"]
    return min(PAIN_MAX, PAIN_BASE * (PAIN_REF / f))


# the comfort word for a felt pain (the panel's meter), same bands as the display stand
COMFORT_WORDS = [(0.15, "Tolerable"), (0.35, "Aching"), (0.60, "Painful"), (0.85, "Agonising"), (9.0, "Excruciating")]


def comfort_word(felt):
    for lim, w in COMFORT_WORDS:
        if felt < lim:
            return w
    return "Excruciating"


def comfort_band(felt):
    for i, (lim, _) in enumerate(COMFORT_WORDS):
        if felt < lim:
            return i
    return len(COMFORT_WORDS) - 1


_HEX = re.compile(r"#[0-9a-fA-F]{6}")


def _clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def round_d(v, d):
    """The one rounding rule Python and JS compute bit for bit (halves round up): floor(v * 10**d + 0.5) / 10**d."""
    return math.floor(v * 10 ** d + 0.5) / 10 ** d


def _num(v):
    """A finite number from a message, else None (booleans are not numbers; a huge integer is not finite)."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    try:
        v = float(v)
    except (OverflowError, ValueError):
        return None
    return v if math.isfinite(v) else None


def _py_mod360(v):
    m = v % 360.0
    if m < 0:
        m += 360.0
    return 0.0 if m == 0 else m


def _apply(out, raw):
    """Clean raw (anything) onto out (a clean cfg) in place; returns out.  Only the SPEC keys are looked up, in SPEC
    order - unknown keys are never even looked at."""
    if not isinstance(raw, dict):
        return out
    for k in KEYS:
        if k not in raw:
            continue
        v, sp = raw[k], SPEC[k]
        if sp[0] == "f":
            f = _num(v)
            if f is None:
                continue
            if k == "face":
                f = _py_mod360(f)
            f = _clamp(f, sp[1], sp[2])
            out[k] = round_d(f, sp[4])
        elif sp[0] == "b":
            out[k] = bool(v)
        elif sp[0] == "c":
            out[k] = v if isinstance(v, str) and _HEX.match(v) else sp[1]
        elif sp[0] == "e":
            if v in sp[1]:
                out[k] = v
    return out


def clean_cfg(raw, base=None):
    """(cfg, clamped_keys): a clean settings dict from raw, onto base (DEFAULTS by default).  clamped_keys lists the
    keys whose value actually changed (the panel's live-preview rule)."""
    base = base if isinstance(base, dict) else DEFAULTS
    out = dict(base)
    before = dict(out)
    _apply(out, raw)
    changed = [k for k in KEYS if out[k] != before[k]]
    return out, changed
