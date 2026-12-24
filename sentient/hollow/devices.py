"""The Hollow's devices: the framework every device kind plugs into (docs/hollow.md, "Devices" and "Device tiles").

A device is one anchor block (B.HOLLOW_DEVICE[kind]) in a hive, a record in its hive (hive["devices"][dev_id], below) that
holds who is in it and what it is doing, and a tile {"type": "hdev", ...} on the anchor that tells the browser what to draw.

A person held in a device is "in" it by her record (n.d["ahold"]) and by the device's record (dev["occ"][slot]); the two
are kept in step by this module and nothing else.  While she is held:

* her body is pinned exactly where the device holds it (Kind.body_at), every tick, whatever else happens;
* her body runs the device's physiology instead of the ordinary body tick: a stasis kind (the Transport Rack) freezes it
  as the Display Stand's field does; every other kind runs the body in the hive's air (a constant environment, the
  pre-existing heat dead-band clamped away) plus its own procedure (Kind.tick: a plasma draw, a mineral leach, labour...);
* her mind runs captive_mind (modes, feelings, lines, the face), her senses run as anyone's, and her brain runs one action,
  Held (gated by `ahold_ok` in Brain.switch, so nothing else - a touch, a guard's order, a chat act - can pull her out);
* far from the player (out of the world) the device runs on in the background: Kind.bg works on the index mirror
  (sm["med"]), Kind.work grows the device's outputs; on her return a catch-up (Kind.catch_up) settles the body.

Device record (hive["devices"][dev_id], world coordinates, saved in hollow.json):

    {"id": "h1:frame:3", "kind": "frame", "a": [x, y, z] anchor cell, "f": 0..3 facing, "stand": [x, y, z] where a Keeper
     stands to work it, "room": "hall", "slots": n, "occ": [nid | None] * n, "body": [[x, y, z, yaw] per slot],
     "cfg": {...cosmetic...}, "st": {...the kind's state, shown...}, "on": True, "v": 1, "out": 0, "t": founded}

Kinds are registered with @register (one instance each, KINDS[kind]); a kind is a set of hooks with safe defaults (Kind).
The thirteen kinds live in dev_*.py; captive_mind.py is the mind of anyone held in any of them.

The safety layer (docs/hollow.md "The safety layer") is the framework's, not any kind's: the verb guard (a player's panel
verb reaches a kind only if the kind declared it in a safe class - never one named for harm - and offered it in the panel
that browser was sent, and whatever it does that is harsher is put back), the vital floor (no device kills: eased past a
soft mark, let go to recovery past a hard one, never a step that could kill, and every hook that touches her body held to
the marks - never past a hard one, never a wound or a death), failing bodies kept out of working devices until clear, the
workers fed at their places, and the one door to a body part (never an intimate one).  The floor does not end at the
device: a woman it lets out - or the hive's failing power, or the end of her session with nobody to fetch her - is
`tended` where she lies (n.d["tended"], below) until the hive has her in a place of recovery, whoever frees her first.
And what a device leaves in her body for days (her med record) is the framework's to see back out of it: the drift in a
niche, the fade after her release (dev_cradle), one draw a game day a woman (kindspec.DRAW_RULE).
"""
import collections
import copy
import math
import random
import re

from ..core import errors
from ..core.rng import clamp
from ..world import blocks as B
from ..world.chunk import H as CHUNK_H
from ..items import clothing as C
from ..ai import nav
from ..ai import actions as A
from ..ai import situation as SIT
from ..ai import society as SOCIETY
from ..life.memory import GAME_HOUR, GAME_DAY
from . import target_ok, takeable, takeable_id, ADULT
from . import kindspec as KS                            # (the per-kind contract: imports nothing of the game)
from . import alarm as AL                               # (the one alarm door: imports nothing of the framework)
from . import panel as PANEL                            # (the panel v2 engine: reads this module lazily)
from . import panel_math as PM

DIRS = B.DIRS
PANEL_R = 9.0                 # an open device panel closes beyond this (metres from the anchor)
USE_R = 6.0                   # the player opens a device's panel from this close
PUSH_MIN = 1.2                # real seconds between two state pushes of one device (a change in between waits)
HIVE_ENV = {"temp_c": 19.0, "sheltered": True, "wet": 0.0, "raining": False}    # the air of the halls (warm, still)
FED_MAX = 0.45                # a feeding device keeps hunger and thirst below this
try:
    from ..life.body import PARTS as _BODY_PARTS
    _INTIMATE = {k: bool(v[5]) for k, v in _BODY_PARTS.items()}
except Exception:                                       # (unknown parts count as intimate: never touched)
    _INTIMATE = {}
CROWNED = KS.CROWNED          # forced labour: only a crowned woman works these (the rows' `crowned`: the loom, the wheel)
KINDS = {}

# ---------------------------------------------------------------------- the safety layer (docs/hollow.md "The safety layer")
# What a player's panel verb may be.  A kind declares every verb its panel can offer with its class (Kind.verbs); the
# framework passes an hdev_act on only for a verb the kind offered in the panel it last sent that browser (enabled, for that
# place) AND declared in one of these classes.  None of them starts, restarts or intensifies anything done to her:
#   info      it shows something (nothing changes)          care      eases her (rinse, warm, water, a slower rate)
#   sabotage  stops or breaks the device (halt, jam)        release   lets her out (free)
#   loot      takes what the device made (a tray, a gem)    cosmetic  its looks only
# The hive's own levers may be declared too, as "hive" (restart, unjam): named and known, never offered, never passed on.
# A class is the kind's own word, so the framework holds both ends: a verb named for harm (HARM_WORDS: any word of it, as
# "draw_more", "turn_on") is never a player's, whatever class it was given - register() makes it the hive's own and says
# so; and whatever a player's verb does, the framework undoes any part of it that is harsher (Devices._act_kept: nothing
# switched on, no lever of Kind.harsh moved the harsh way, nobody put in, no body worse in any vital, no wound).
VERB_CLASSES = ("info", "care", "sabotage", "release", "loot", "cosmetic")
HIVE_VERB = "hive"
HARM_WORDS = frozenset(("start", "restart", "resume", "unjam", "unstop", "increase", "raise", "more", "faster", "harder",
                        "deeper", "deepen", "stronger", "tighten", "intensify", "boost", "pulse", "punish", "shock", "draw",
                        "drain", "pump", "bleed", "leach", "squeeze", "crush", "on", "go", "load", "lock", "clamp", "seal",
                        "put", "insert"))
REFUSED = {}                  # (kind, verb, why) -> times a player's verb was refused (each logged once: errors.note)
REFUSED_WORDS = 40            # distinct (verb, why) counted apart for one kind; the rest under "..."
GUARDED = {}                  # (kind, hook, what) -> times the guard put back what a kind's code did (Devices: run_hook, _act_kept)

# The vital floor: no device kills.  Every body a device holds is watched for each way the body model can die in a step
# (life/body.py _check_death: blood loss past 0.5, oxygen under 50 %, the core under 28 C or over 43 C, starvation or
# dehydration at 1), as a need that rises toward its lethal line, with marks before it:
#   soft  - the procedure eases to idle (Kind.ease instead of Kind.tick) and the hive is asked to rotate her (cantor.ask);
#   hard  - she is let go to recovery: a free Hush Cradle, else a free Transport Rack berth (its stasis stops her clock),
#           else set down safely beside the device;
#   clear - (under soft) the ease ends;
#   and the lethal line itself, which no body step in a device may reach: a step that could carry a need to it is not
#   run in the device - she is set down first, whatever the kind.  A kind's own hooks are held to the marks as well
#   (run_hook, below: never past a hard mark in one call, never a wound, never a death).
# The marks lie past everything the kinds do in their normal work (their own stops come first: the frame stops at 0.32
# blood loss; fed kinds hold hunger and thirst under FED_MAX and dehydration and starvation at 0.2; the loom's and the
# wheel's workers are fed at their places from the Nutrient Vine; the halls hold the core at 35.9-37.7 C), so in a
# working hive they never trigger (tests/test_hollow_safety.py proves both: never in normal work, always before death).
FLOOR = {                     # vital: (clear, soft, hard, lethal) - on its own scale, more is worse
    "blood": (0.33, 0.36, 0.40, 0.50),     # blood loss (Body.blood_loss)
    "water": (0.15, 0.25, 0.50, 1.00),     # dehydration (Body.dehyd: it grows only at full thirst, 1/40 a game hour)
    "food":  (0.15, 0.25, 0.50, 1.00),     # starvation (Body.starve: at full hunger, 1/200 a game hour)
    "air":   (10.0, 13.0, 23.0, 48.0),     # oxygen: 98 - SpO2 % (soft under 85 %, hard under 75 %, lethal at 50 %)
    "cold":  (1.5, 2.0, 3.0, 9.0),         # degrees under 37 C (soft under 35, hard under 34, lethal at 28)
    "heat":  (2.0, 2.5, 3.5, 6.0),         # degrees over 37 C (soft over 39.5, hard over 40.5, lethal at 43)
}
# where a failing woman goes (Kind.recovery: these are never eased or let out) - the rows' `recovery` (economy_minds.md
# 8.2, integration F-3): kindspec.recovery_for(vital, gen), best first; in a hive of the first generator the Hush Cradle,
# then the Transport Rack, for every vital.  RECOVERY is that v1 list (manager.first_station still reads it: WP-30).
RECOVERY = KS.recovery_for(None, 1)
LET_OUT_R = 24.0              # m: how far, on her own deck, a failing woman is moved on to recovery at once in the world -
#                               the same hall or the next (economy_minds.md 8.2); farther she is set down, a Keeper sent
FED_BACK = 0.35               # a worker fed at her place eats until hunger and thirst are down to this (as at the basin)
FLOOR_WATCH = 2 * GAME_HOUR   # clock s after the floor lets her out in which a death is said aloud (hooks.on_death)
MEND_EVERY = GAME_HOUR        # clock s between two looks at a failing woman's record in a Hush Cradle out of the world


def harm_word(verb):
    """Is this verb named for harm (HARM_WORDS: the whole name or any word in it)?  Never a player's verb then."""
    if not isinstance(verb, str):
        return True
    v = verb.strip()
    spaced = "".join((" " + c) if c.isupper() and i and v[i - 1].islower() else c for i, c in enumerate(v)).lower()
    words = [w for w in "".join(c if c.isalpha() else " " for c in spaced).split() if w]       # (draw_more, turnOn, go-faster)
    return not v or v.lower() in HARM_WORDS or any(w in HARM_WORDS for w in words)


_TWICE = set()                # the dev_<kind> modules load_kinds loaded over a first import still under way


def register(cls):
    """Class decorator: one instance of a device kind, under its `kind`.

    A kind with a panel v2 table (cls.controls, CONTROLS 3.2) has it compiled here (panel.compile_controls: a bad table -
    a harm-named or lever-named verb in any class among the rest - raises panel.TableError, and the kind's module fails
    to load: its basic kind stays); its Kind.verbs is derived from the table.  Its declared verbs are then checked: one
    named for harm and declared a player's (any of VERB_CLASSES) becomes the hive's own - never offered, never passed on
    - and is said once (a kind's bug: name a player's verb for what it does to the device, as halt, jam).  "Named for
    harm" is panel.harm_name(verb, class) for a kind with a table (CONTROLS' own device parts - a release's lock, clamp
    and seal; a sabotage's seal, drain and bleed - are the only such names it may use) and wave 0's harm_word for a v1
    kind without one.  Its bg - its own, one it inherits from a base that was never registered, or Kind's own no-op - is
    held to her session's end (_session_bg: F-1, the session clock out of the world: her end, the ask, the bound),
    wrapped once on the registered class."""
    if getattr(cls, "__module__", None) in _TWICE:
        return cls                                      # (load_kinds: this module has been loaded whole meanwhile)
    kind = getattr(cls, "kind", "?")
    for t in getattr(cls, "touches", None) or ():
        if not touchable(t[0]):                         # (the hard rule, said at once: at run time it is only never done)
            raise ValueError("%s touches %r: no device touches a part outside kindspec.TOUCHABLE" % (kind, t[0]))
    C = PANEL.compile_controls(cls)                     # (raises on a bad table: the kind is refused at registration)
    row = KS.SPECS.get(kind)
    husk = bool(getattr(cls, "husk", False))            # (it stands for a class that did not load: the row's word on that
    #                                                      class - its dials, its session - cannot be held against it)
    lost = KS.dials_read(row) - set(C.dials if C is not None else ()) if row is not None and not husk else ()
    if lost:
        raise ValueError("%s's row reads dials its table has not: %s" % (kind, ", ".join(sorted(lost))))
    if row is not None and not husk and row["live"] and row["gen"] == (2,) and cls.session_s is Kind.session_s:
        ses = row["session"] or {}                      # (the Harvest Frame, older than the rule, stops by its own volume)
        if ses.get("cap_vol") and not ses.get("cap_h"):
            raise ValueError("%s's session is capped by volume alone and it has no session_s of its own: nothing would ever "
                             "end her session (Kind.session_s turns the volume into clock seconds)" % kind)
    if row is not None and not husk:
        KS.check_born(row, _newborn(cls, kind, row))    # (raises: a rule true by a tile key its st0 leaves out)
        blind = KS.out_of_sight(row) if row["live"] else ()
        if blind:
            errors.note(("hollow-out-of-sight", kind), "[hollow] %s: %s - the Cantor cannot see it, so it never fires, or "
                        "always does: ask med.*, notes.*, held_h or hive.* instead" % (kind, "; ".join(blind)))
    if C is not None:
        judge = lambda v, c: PANEL.harm_name(v, c)      # noqa: E731
    else:
        judge = lambda v, c: harm_word(v)               # noqa: E731
    verbs = dict(getattr(cls, "verbs", None) or {})
    bad = sorted(str(v) for v, c in verbs.items() if c in VERB_CLASSES and judge(v, c))
    if bad:
        for v in list(verbs):
            if str(v) in bad:
                verbs[v] = HIVE_VERB
        cls.verbs = verbs
        errors.note(("hollow-verb-declared", getattr(cls, "kind", "?")),
                    "[hollow] %s declares %s as a player's verb - named for harm: made the hive's own (never offered)"
                    % (getattr(cls, "kind", "?"), ", ".join(bad)))
    rb = getattr(cls, "bg", None)                   # (its own, an unregistered base's, or Kind's no-op: every one)
    if callable(rb) and not getattr(rb, "_session", False):
        cls.bg = _session_bg(rb)                    # (on this class only: Kind itself is never changed)
    KINDS[cls.kind] = cls()
    return cls


def _newborn(cls, kind, row):
    """The record of a machine of this kind just made, as far as a rule can read it: nobody in it, and the tile its st0
    gives.  None (nothing more is known than the row says) for an st0 that cannot do without a real place."""
    n = row["slots"]
    dev = {"id": "?", "kind": kind, "a": [0, 0, 0], "f": 0, "deck": 1, "slots": n, "occ": [None] * n, "cfg": {}, "st": {},
           "on": True, "proc": {}, "p": {}, "tray": {}}
    try:
        dev["st"] = cls().st0(dev)
    except Exception:
        return None
    return dev if isinstance(dev["st"], dict) else None


def _session_bg(fn):
    """A kind's bg held to the session clock out of the world (integration F-1, audit F3): her procedure runs only up to
    her session's end (sm["taken"]["end_t"]; a kind of recovery is never held to it - its stay is the care); past it
    nothing more is done to her, the hive is asked to move her on ("done") and, half a game hour on with no move, she is
    set down at the device's stand (Devices.session_out_bg).  Whoever calls the kind's bg - Devices.work, the background
    cursor - the rule is the same.  Nothing for a place she no longer holds.  Round each step of it the framework's own
    marks on her med record (_marked_bg): the place she lies in, the hour of her last draw."""
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        try:
            if not isinstance(sm, dict):
                return fn(self, H, hive, dev, slot, nid, sm, dtc, now)
            tk = sm.get("taken") if isinstance(sm.get("taken"), dict) else None
            if tk is not None:
                where = tk.get("dev")
                if (where is not None and where != (dev or {}).get("id")) or (where is None and tk.get("stage") == "loose"):
                    return None                         # (moved on or let go in this very turn: not here any more)
                tk["clk"], tk["inw"] = round(_num(now, 0.0), 3), False      # (her clock: worked up to here - _update_held)
            if getattr(self, "recovery", False):
                return _marked_bg(self, fn, H, hive, dev, slot, nid, sm, dtc, now)
            end = _session_end_bg(H, hive, dev, slot, nid, tk, now)
            if end is None:
                return _marked_bg(self, fn, H, hive, dev, slot, nid, sm, dtc, now)
            t0 = _num(now, 0.0) - max(0.0, _num(dtc, 0.0))
            out = None
            if t0 < end:
                out = _marked_bg(self, fn, H, hive, dev, slot, nid, sm, min(_num(dtc, 0.0), end - t0),
                                 min(_num(now, 0.0), end))
            if _num(now, 0.0) >= end:
                D = getattr(H, "devices", None)
                if D is not None and hasattr(D, "session_out_bg"):
                    D.session_out_bg(hive, dev, slot, nid, sm, now)
            return out
        except Exception:
            errors.report("a Hollow device: the session clock out of the world", who=nid)
            return None
    bg._session = True
    bg.__name__ = getattr(fn, "__name__", "bg")
    bg.__doc__ = getattr(fn, "__doc__", None)
    bg.__wrapped__ = fn
    return bg


# ---------------------------------------------------------------------- her med record: the framework's marks
# What a kind's procedure does to her med record is the kind's; three things about it no kind may get wrong are the
# framework's, set round every step of every kind, in the world (_update_held) and out of it (_marked_bg):
#   med["draw_t"]  the clock time of her last draw - of whatever machine: stamped while a kind of kindspec.draw_kinds()
#                  raises plasma, hb or plt.  The daily draw budget stands on it (audit D6: kindspec.DRAW_RULE).
#   its row's caps in a factory hive nothing its row's `med` names goes past the cap the row gives it (_row_caps).
#   med["tone_r"]  what a game day where she is held does to her muscle tone (kindspec.tone_day) - the drift
#                  (dev_cradle.drift) moves her tone at it wherever it runs; off again when she leaves the place.  Only
#                  in a factory hive: her tone starts there at kindspec's default; a hive of the first generator knows none.
#   med["inj_r"]   0 in a place that mends a broken bone itself (its row treats "injury": the Arbour's resin): the
#                  framework's own knitting stands still there.  Off with her, as tone_r.
def _draw_levels(med):
    return tuple(_f((med if isinstance(med, dict) else {}).get(f)) for f in KS.DRAW_MED)


def _drew(k, med, before, now, dtc):
    """Did the step of dtc clock seconds that ended at `now` draw her (_draw_levels before it)?  Then her last draw is
    now.  A kind that drifts her med itself (Kind.med_drift: the frame) has let it fall in the same step: a draw is what
    stands above that."""
    if not isinstance(med, dict):
        return False
    from . import dev_cradle as DCR
    days = max(0.0, _f(dtc)) / GAME_DAY if getattr(k, "med_drift", False) else 0.0
    for f, was, v in zip(KS.DRAW_MED, before, _draw_levels(med)):
        if v > max(0.0, was + DCR.OUT.get(f, 0.0) * days) + 2e-6:
            med["draw_t"] = round(_f(now), 1)
            return True
    return False


def _place(hive, dev, med):
    """Where she is held, on her med record: the place's rate for her muscle tone (see above)."""
    if gen_of(hive) < 2 or not isinstance(med, dict):
        return
    if med.get("tone") is None:
        med["tone"] = KS.MED_DEFAULTS["tone"]
    kind = (dev or {}).get("kind")
    r = KS.tone_day(kind, 2)
    if r is None:
        med.pop("tone_r", None)
    elif med.get("tone_r") != r:
        med["tone_r"] = r
    if med.get("inj") and "injury" in _treats(kind) and not getattr(KINDS.get(kind), "med_drift", False):
        med["inj_r"] = 0.0
    else:
        med.pop("inj_r", None)


def _treats(kind):
    """What a factory hive's kind treats (its row's `recovery`): ("blood", "injury" ...), or ()."""
    return (KS.field(kind, "recovery", 2) or {}).get("treats", ()) if kind in KS.SPECS else ()


def _row_levels(hive, dev, med):
    """What a factory hive's kind may move by its row (its med fields, body.* apart: the floor's and the feeding's), as it
    stands before a step of it: {field: value} - None in a hive of the first generator (its kinds stay as they were)."""
    kind = (dev or {}).get("kind")
    if gen_of(hive) < 2 or kind not in KS.SPECS:
        return None
    med = med if isinstance(med, dict) else {}
    return {f: med.get(f) for f in KS.field(kind, "med", 2) if "." not in f}


def _row_caps(kind, med, before):
    """The med half of the ladder (economy_minds.md 8.1; its row's `med` is the fuzz's bound): after a step, whatever its
    kind's own arithmetic did, no field its row names stands past the row's cap - or, past it already when the step
    began, past where it was."""
    if before is None or not isinstance(med, dict):
        return
    rows = KS.field(kind, "med", 2)
    for f, was in before.items():
        cap, v = rows[f].get("cap"), med.get(f)
        if cap is None or isinstance(v, bool) or not isinstance(v, (int, float)):
            continue
        was = was if isinstance(was, (int, float)) else None
        if rows[f]["in"] < 0:                       # (one it takes: her bone, down to its floor)
            low = cap if was is None else min(cap, was)
            if v < low:
                med[f] = low
        elif v > (cap if was is None else max(cap, was)):
            med[f] = cap if was is None else max(cap, was)


def _marked_bg(k, fn, H, hive, dev, slot, nid, sm, dtc, now):
    """One step of a kind's bg on her index mirror, the framework's marks round it: her tone's rate, her last draw, its
    row's caps."""
    med = sm.get("med")
    _place(hive, dev, med)
    kind = (dev or {}).get("kind")
    lv = _draw_levels(med) if KS.draws(kind) else None
    lim = _row_levels(hive, dev, med)
    toil = _toil(hive, dev, med)
    out = fn(k, H, hive, dev, slot, nid, sm, dtc, now)
    if lim:
        _row_caps(kind, sm.get("med"), lim)
    if lv is not None:
        _drew(k, sm.get("med"), lv, now, dtc)
    if toil is not None:
        _labour(H, hive, dev, nid, None, sm.get("med"), toil, dtc, now)
    return out


# ---------------------------------------------------------------------- what labour breaks, and how it mends
# A factory hive works its captives as hard as it can mend them: while a Mending Arbour of its own stands whole, the hours
# at a bench, a wheel, a tread, a beam (kindspec.labour) wear the bones that carry them.
#   med["wear"]    0..1, the tally of those hours.  MISHAP_H of them on an ordinary shift fill it (economy_minds.md: about
#                  one break in 600 labour hours); a spent woman's fill it sooner, thin bones and wasted muscle sooner still
#                  (_labour).  No dice: where hers starts is her own (her id), and what she has left could be reckoned.
#   med["inj"]     {part of a limb: how far it has knit}.  The tally full, the bone that does the work cracks - the forearm at
#                  a bench, the shin of one who walks: closed, nothing bleeds, nothing is out of its place.  From that moment
#                    * her session is over, and the hive is asked for a place that mends her ("failing:injury": _ask_done;
#                      kindspec.recovery_for - the Arbour, then a cradle);
#                    * no labour takes her ("hurt": _refuse, put_record), and she is nobody's idea of rested (dev_cradle.HURT),
#                      until the bone holds (KNIT_OK);
#                    * it knits wherever she lies, held or free (dev_cradle.drift: 27 game hours, 18 in the vapour; the
#                      Arbour does it in 6 and writes the record itself), and aches the less the further it has come.
#                  A bone she broke before - a fall, a fight - is taken down with the first look at her, and mends as well.
#                  Nothing of it lasts, and no kind can do it to her: a kind's own hook that breaks a bone is undone (hold_marks).
# Her body and her record are one (bones).  A hive of the first generator knows none of this.
MISHAP_H = 600.0              # labour hours to a break, on an ordinary shift (0: never)
MENDER = "arbour"
CRACK_ACHE = 0.5              # the part's pain as it goes


def _limb(part):
    """A part of an arm or a leg?"""
    return part[:2] in ("l_", "r_") and touchable(part)


def broken(med, n=None):
    """The bones of her limbs that do not hold: {part: how far knit} - her med record's, and in the world (n) any her body has
    that nobody has taken down yet."""
    from . import dev_cradle as DCR
    out = DCR.breaks(med)
    if n is not None:
        inj = med.get("inj") if isinstance(med, dict) and isinstance(med.get("inj"), dict) else {}
        out.update({name: 0.0 for name, p in body_parts(n.body) if p.get("frac") and _limb(name) and name not in inj})
    return out


BOUND_LEAVES = 0.2                  # what a dressing leaves of a wound's bleeding (the Arbour's own number)


def bones(n, med):
    """Her broken limbs kept one between her body (a part's "frac") and her med record (inj), in the world, once a second.
    The first look since she came into it the record is the later word: a bone that cracked where nobody saw, one that came
    to hold there.  From then on her body is: a break from elsewhere is taken down, one a splint has set is struck out.
    One that holds is over; one that knits aches less.  A limb whose wound was bound where nobody saw it (bound, the
    Mending Arbour's) is dressed, and struck off.  True when the record changed."""
    from . import dev_cradle as DCR
    tied = med.pop("bound", None)
    if isinstance(tied, list):
        for name, p in body_parts(n.body):
            if name in tied and _limb(name) and not p.get("dressed"):
                p["dressed"], p["bleed"] = True, BOUND_LEAVES * _f(p.get("bleed"))
    was = med.get("inj") if isinstance(med.get("inj"), dict) else {}
    parts = [(name, p) for name, p in body_parts(n.body) if _limb(name) and (p.get("frac") or name in was)]
    knew, n.bones = getattr(n, "bones", None), ()
    if not parts and not was:
        return tied is not None
    inj = {}
    for name, p in parts:
        k = _f(was.get(name))
        if name in was and k >= DCR.KNIT_OK - 1e-9:
            p["frac"] = False
            continue
        if name in was and not p.get("frac"):
            if knew is not None and name in knew:
                continue
            p["frac"] = True
        inj[name] = k
        if med.get("inj_r") is None:
            p["pain"] = min(_f(p.get("pain")), 1.0 - k / DCR.KNIT_OK)
    n.bones = tuple(inj)
    if inj == was:
        return tied is not None
    if inj:
        med["inj"] = inj
    else:
        med.pop("inj", None)
    return True


def _toil(hive, dev, med):
    """Her strain as a step of labour begins - None in a kind that is no labour, or a hive of the first generator."""
    if gen_of(hive) < 2 or not KS.labour((dev or {}).get("kind"), 2):
        return None
    return _f(med.get("strain")) if isinstance(med, dict) else 0.0


def _labour(H, hive, dev, nid, n, med, was, secs, now):
    """What `secs` clock seconds of labour ending at `now` did to the bones that do it (was: her strain as they began; n: her
    body, in the world).  With one broken there is no more of it."""
    if not isinstance(med, dict):
        return
    if broken(med, n):
        _unfit(H, hive, dev, nid, n, now)
        return
    from . import dev_cradle as DCR
    from . import economy as ECO
    D = getattr(H, "devices", None)
    if MISHAP_H <= 0 or secs <= 0 or D is None or not D.mends(hive, now):
        return
    if dev.get("broken") or dev.get("on", True) is False or dev.get("jam") or ECO.power_factor(hive, dev) <= 0.0:
        return                                      # (the machine stands: she only sits at it)
    spent = 0.5 * (was + _f(med.get("strain")))
    thin = max(0.0, 1.0 - _f(med.get("bone"), 1.0))
    slack = max(0.0, DCR.TONE0 - _f(med.get("tone"), DCR.TONE0))
    wear = _f(med.get("wear"), _frac(nid)) + secs / GAME_HOUR / MISHAP_H * (0.4 + 2.0 * spent) * (1.0 + 3.0 * thin) * (1.0 + slack)
    if wear >= 1.0:
        wear = 0.0
        _crack(H, hive, dev, nid, n, med, now)
    med["wear"] = round(wear, 9)


def _unfit(H, hive, dev, nid, n, now):
    """No more work with a broken bone: her session there ends now, and the hive is asked for a place that mends her."""
    lower_end(H, nid, now)
    rec = n.d.get("ahold") if n is not None else (H.s.npcs.index.get(nid) or {}).get("taken")
    H.devices._ask_done(hive, dev, nid, now, rec)


def _crack(H, hive, dev, nid, n, med, now):
    """The tally is full: the bone that does the work cracks."""
    from . import dev_cradle as DCR
    kind = dev["kind"]
    walks = (KS.field(kind, "body", 2) or {}).get("posture") == "walking"
    part = ("l_" if _frac("%s %d" % (nid, now // GAME_DAY)) < 0.5 else "r_") + ("shin" if walks else "forearm")
    med["inj"] = dict(med["inj"] if isinstance(med.get("inj"), dict) else {}, **{part: 0.0})
    med["strain"] = max(_f(med.get("strain")), DCR.HURT)
    word = ("left " if part[0] == "l" else "right ") + part[2:]
    noun = getattr(KINDS.get(kind), "noun", "the bench")
    if n is not None:
        bones(n, med)
        ache(n.body, part, CRACK_ACHE)
        sense(n.body, part, "pain", CRACK_ACHE, None, {"hollow": kind})
        H.devices.CM.remember(H, n, "The bone in my %s cracked at %s. It stopped for that, not for me" % (word, noun), -0.6, 0.6,
                              tags=("hurt",))
    H.log("%s's %s cracked at %s: no use to it until the bone holds." % (
        (H.s.npcs.index.get(nid) or {}).get("name") or nid, word, noun), hive.get("id"))
    _unfit(H, hive, dev, nid, n, now)


HB_MARK, PLT_MARK = 0.25, 0.35          # the Orrery's and the Spinneret's own stops: past them a deficit does no more


def _deficits(b, med, secs):
    """What the draws' deficits do to her body in the world, wherever she is, while they last (economy_minds.md 8.1) -
    bounded both ways: thin blood tires her (energy at most 1 - 0.6 hb, hb counted to the Orrery's stop) and few
    platelets let a wound bleed longer (its bleeding x (1 + plt), plt counted to the Spinneret's stop) - the share that
    adds never takes her blood loss past the vital floor's clear mark.  secs: the clock seconds this call stands for."""
    if not isinstance(med, dict) or b is None or not b.alive:
        return
    hb = _f(med.get("hb"))
    if hb > 0.0:
        b.energy = min(b.energy, 1.0 - 0.6 * min(hb, HB_MARK))
    plt = min(_f(med.get("plt")), PLT_MARK)
    if plt > 0.0 and secs > 0.0 and b.total_bleed() > 0.0:
        ml = 0.0
        for p in b.parts.values():                  # (what each wound sheds in that time as it clots: Body.tick's rates)
            clot = 0.06 if p.get("dressed") else 0.012
            ml += max(0.0, _f(p.get("bleed"))) * (1.0 - math.exp(-clot * secs)) / clot
        b.blood = max(min(b.blood, b.blood_max * (1.0 - FLOOR["blood"][0])), b.blood - ml * plt)


def _session_end_bg(H, hive, dev, slot, nid, tk, now):
    """Her session's end out of the world (the index mirror's taken.end_t), or None with no session clock.  An older
    save's mirror has none (audit 3.2): a kind with a session gets one lazily - a short grace from now, spread by her
    id - so a loaded world does not rotate everyone at once, and never 0."""
    if not isinstance(tk, dict):
        return None
    v = tk.get("end_t")
    if v is not None:
        f = _num(v, None)
        return f if f is not None else _num(now, 0.0)    # (an end that is no time: over now - fails toward her freedom)
    cap = session_s(H, hive, dev, slot, None)
    if cap is None:
        return None
    tk["end_t"] = round(_num(now, 0.0) + max(1.0, cap * (0.1 + 0.4 * _frac(nid or ""))), 1)
    return tk["end_t"]


# ---------------------------------------------------------------------- the one alarm door and the panel's counters
# (CONTROLS 3.9-3.10, integration F-5/F-6): re-exported for the kinds and the framework - every alarm a player's act
# raises goes through raise_alarm (nothing at all in creative mode), every sabotage record through alarm.record.
raise_alarm = AL.raise_alarm
found = AL.found
MONOTONE = PANEL.MONOTONE                           # (kind, verb) -> acts the monitor undid (the tests fail on any)
EXPOSURE = PM.EXPOSURE                              # the exposure components (CONTROLS 3.4)
HELD_BOUND = PANEL.HELD_BOUND                       # audit F3: at end_t + this with no move the restraints open
AWAY_MIN = 0.1                                      # clock s: less than this between two clocks of hers is rounding
DONE_EVERY = 30.0                                   # clock s between two "done" asks for a woman past her session's end
# the releases that take the crown off a loom's or a wheel's worker with her, and holds' quiet reason for each (decisions
# .md, Dec 19, WP-21a's amendment): freed through her device (the player's panel, a rescuer's pull) - "released"; set down
# at the stand by the session clock's bound (audit F3: the restraints open) - "bound".  Either way the crown comes off
# inert and her belief goes, with no prise: no head pain, no sedation, no scar, no alarm of its own.
CROWN_OFF_WITH = {"freed": "released", "rescued": "released", "bound": "bound"}
# Every other way out of a crowned kind takes it off as well (Devices._crown_off): the vital floor, a power that failed, a
# machine that is no more, an admin's hand - or it would walk a failing woman, or one the hive has no power to hold,
# straight back to work.  The hive takes that one back itself (a crown is a thing of its stock) and the reason is logged.
# Moved on to a kind that is not crowned work, the same ("moved": transfer, put_record).  Only these keep it on her: she
# goes on to another crowned kind, or she is dead.
CROWN_STAYS = ("transfer", "death")
CROWN_WHY = {"floor": "her body was failing", "power": "the power failed", "gone": "the machine is no more",
             "admin": "by an admin's hand", "capture": "drawn into a capsule", "moved": "she goes on to a place that needs none"}


def metal_tool(item):
    """Is this inventory item a metal tool (CONTROLS 3.8: tagged metal, or a tool or weapon of a metal)?"""
    key = item.get("key") if isinstance(item, dict) else item
    return isinstance(key, str) and PANEL._is_metal(key)


def sequence_release(kind):
    """Does this kind let a woman out by a sequence (CONTROLS 3.7: a release sequence on her place in its v2 table)?
    Then her NPC menu's "free" opens the device's panel on her place (hooks.menu: free_panel) and manager.free_person
    refuses a direct free.  A kind without a table (the legacy adapter's free, a click) never does; rescuers keep
    free_slot_by either way (the RX rule makes their pull safe)."""
    k = KINDS.get(kind) if isinstance(kind, str) else kind
    try:
        C = PANEL.compiled(k) if k is not None else None
    except Exception:
        return False
    return bool(C is not None and not C.legacy and any(
        sq.cls == "release" and sq.on == "slot" for sq in C.seqs.values()))


def kind_of(k):
    return KINDS.get(k)


def gen_of(hive):
    """The hive's generator as the registry reads it (kindspec.field's gen): 2 for a factory hive, else 1 (a v1 hive has
    no "gen"; junk reads as v1)."""
    try:
        return 2 if int((hive or {}).get("gen", 1) or 1) >= 2 else 1
    except (TypeError, ValueError, AttributeError):
        return 1


def held_flags(kind, gen=1):
    """update_held's situation flags of a woman held in this kind, from the registry's posture (economy_minds.md 4.5:
    kindspec.flags) - sitting (a seat, a reclined chair), working (a station, or crowned), lies (her body at rest: a
    faint shows as rest, not a collapse).  A kind with no row (a test's own) does none of them."""
    if kind in KS.SPECS:
        try:
            return KS.flags(kind, gen)
        except Exception:
            errors.report("a Hollow device: the held flags", who=kind)
    return {"sitting": False, "working": False, "lies": False}


def recovery_kinds(vital=None, gen=1, bleeding=False):
    """Where a failing woman goes, best first (integration F-3, economy_minds.md 8.2): the live kinds whose recovery row
    treats the vital (None: any of them) in a hive of generator `gen` - v1: the Hush Cradle, then the Transport Rack.
    bleeding: a part of her still bleeds."""
    try:
        return KS.recovery_for(vital if vital in KS.NEEDS else "vital", gen, bleeding)
    except Exception:
        errors.report("a Hollow device: the recovery kinds", who=str(vital))
        return RECOVERY


def _body_row(kind, gen=1):
    """The kind's KindSpec body (in a hive of generator gen), or None (a fixture, a kind without a row)."""
    if kind not in KS.SPECS:
        return None
    try:
        return KS.field(kind, "body", gen)
    except Exception:
        return None


HALL_BAND = (35.9, 37.7)      # the halls' warmth: the core held in this band (a kind's own body.temp_band replaces it)


def temp_band(kind, gen=1):
    """The core temperature band a held woman's body is kept in (integration F-9, ECONOMY R4): her kind's
    body.temp_band (the Thorn 35.9-38.5 under the floor's 39.5 soft mark, the Orchard 36.6-37.7), else the halls'.
    Never one that reaches past kindspec.TEMP_LIMITS, so near a soft mark that a step from its edge could pass a hard one."""
    b = _body_row(kind, gen)
    tb = (b or {}).get("temp_band")
    try:
        lo, hi = float(tb[0]), float(tb[1])
        if math.isfinite(lo) and math.isfinite(hi) and KS.TEMP_LIMITS[0] <= lo < hi <= KS.TEMP_LIMITS[1]:
            return lo, hi
    except (TypeError, ValueError, IndexError, KeyError):
        pass
    return HALL_BAND


def pose_of(k, slot=0):
    """The pose name of a slot (the snapshot's hold.k: integration P-5, CLIENT 5.4): the kind's pose, or its pose for
    that slot when the row gives one a slot (a tuple: the Arbour's arbour/healer)."""
    p = getattr(k, "pose", None) if not isinstance(k, str) else (KS.SPECS.get(k) or {}).get("pose")
    if isinstance(p, (tuple, list)):
        if not p:
            return None
        try:
            i = int(slot)
        except (TypeError, ValueError):
            i = 0
        return p[i] if 0 <= i < len(p) else p[0]
    return p


# ---------------------------------------------------------------------- the looks on the tile (integration G-1)
# CLIENT 4.1's grammar: "a:SKIN:HAIR:HL:TOP:SL:BOT:BK:SHOE:H:B:SEED" (~50 bytes a slot): her skin and hair colours, the
# hair's length, the colour over her torso and its sleeves, the colour over her hips and its length, her shoes, her
# height, build and seed - never anything but clothing and hair colours, height and build.  Derived exactly as the
# browser's lookOfApp derives it for a live woman (web/js/hollow/standins.js), so a stand-in and the live woman agree.
LOOK_RE = re.compile(r"^a(:[0-9a-f]{6}){2}:[0-3](:[0-9a-f]{6}):[0-2](:[0-9a-f]{6}):[0-2](:[0-9a-f]{6}):\d{3}:-?[0-3]"
                     r":\d{1,5}$")
_HEXCOL = re.compile(r"^#?([0-9a-fA-F]{6})$")
LOOK_DEFAULT = {"skin": "c9a27e", "hair": "3a2a1a", "top": "6b6458", "bot": "4a4038", "shoe": "2a2420"}
_DRESSY = ("dress", "robe", "gown")
_LONG = ("floor", "ankle", "shin")
_SHORT_DRESS = ("knee", "thigh")
_SHORTS = ("short", "hot", "mini", "knee")


def _jsround(v):
    return int(math.floor(v + 0.5))         # (as the browser's Math.round)


def _num(v, d):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return d
    return v if math.isfinite(v) else d


def hair_length(style):
    """0 cropped, 1 short, 2 shoulder, 3 long (CLIENT 4.1's table, as standins.js hairLength)."""
    s = style if isinstance(style, str) else ""
    if s.startswith("long_") or s == "hime" or "braid" in s:
        return 3
    if s.startswith("bob") or s in ("shoulder", "layered"):
        return 2
    if s in ("crew", "pixie", "buzz", "bald", "receding"):
        return 0
    return 1


def _col(inst):
    c = inst.get("col") if isinstance(inst, dict) else None
    m = _HEXCOL.match(c) if isinstance(c, str) else None
    return m.group(1).lower() if m else None


def _shape(inst):
    try:
        t = C.template_of(inst) if isinstance(inst, dict) else None
    except Exception:
        t = None
    sh = (t or {}).get("shape")
    return sh if isinstance(sh, dict) else {}


def _sleeves(sh):
    if sh.get("sleeveless"):
        return 0
    v = sh.get("sleeve", sh.get("sleeves"))
    if v == "none":
        return 0
    if v in ("short", "puff"):
        return 1
    return 2


def look_of_app(app):
    """The look string of an appearance (NPC.appearance(): CLIENT 4.1's server derivation)."""
    a = app if isinstance(app, dict) else {}
    o = a.get("outfit") if isinstance(a.get("outfit"), dict) else {}
    skin = _col({"col": a.get("skin")}) or LOOK_DEFAULT["skin"]
    hair = _col({"col": a.get("hair")}) or LOOK_DEFAULT["hair"]
    hs = a.get("hairstyle")
    hl = hair_length(hs.get("style") if isinstance(hs, dict) else None)
    top, sl = LOOK_DEFAULT["top"], 2
    for slot in ("jacket", "outer_top", "inner_top"):
        c = _col(o.get(slot))
        if c is not None:
            top, sl = c, _sleeves(_shape(o.get(slot)))
            break
    bot, bk = LOOK_DEFAULT["bot"], 0
    ot = o.get("outer_top")
    osh = _shape(ot)
    if _col(ot) is not None and (osh.get("kind") in _DRESSY or osh.get("length") in _LONG):
        bot, bk = _col(ot), (1 if osh.get("length") in _SHORT_DRESS else 2)
    else:
        ob = o.get("outer_bottom")
        bsh = _shape(ob)
        if _col(ob) is not None:
            bot = _col(ob)
            if bsh.get("kind") == "skirt":
                bk = 2 if bsh.get("length") in _LONG else 1
            elif bsh.get("kind") == "overalls":
                bk = 0
            else:
                bk = 1 if bsh.get("length") in _SHORTS else 0
        elif _col(o.get("inner_bottom")) is not None:
            bot = _col(o.get("inner_bottom"))
    shoe = _col(o.get("feet_outer")) or LOOK_DEFAULT["shoe"]
    h = min(200, max(140, _jsround(_num(a.get("h"), 1.65) * 100.0)))
    b = min(3, max(-3, _jsround(min(3.0, max(-3.0, (_num(a.get("fat"), 0.2) - 0.2) * 8.0 + _num(a.get("build"), 0.0))))))
    seed = int(abs(math.floor(_num(a.get("seed"), 0.0)))) % 100000
    return "a:%s:%s:%d:%s:%d:%s:%d:%s:%03d:%d:%d" % (skin, hair, hl, top, sl, bot, bk, shoe, h, b, seed)


def look_of(who):
    """Her look string - who: an NPC (her live appearance) or a saved record (an NPC made of it, once: the caller
    caches it in her index mirror, sm["hl"]).  None when it cannot be made."""
    try:
        if isinstance(who, dict):
            from ..life.npc import NPC
            who = NPC(copy.deepcopy(who))
        return look_of_app(who.appearance())
    except Exception:
        errors.report("a Hollow device: a look for the tile", who=getattr(who, "id", None) or str(type(who)))
        return None


# ---------------------------------------------------------------------- generator v2's device spec (layout.md 8.1)
# Devices.make moves every point of a spec v2 to the world as it moves the anchor `a` (cells), its facings by the hive's
# turn, its boxes re-normalised; the two given on half-cells as points (the carousel's wheel centre, the carillon's
# peal: the same physical place, whatever the turn); everything else of the spec is copied.
SPEC_CELL = ("hub", "hang", "spire", "gut", "mask_seat", "chute", "console3", "drum", "pile", "station")
SPEC_CELLS = ("path", "walk", "shaft", "racks")
SPEC_POINT = ("wheel", "peal")          # [x, y, z] or [x, y, z, r]: a point (r kept)
SPEC_MAP = ("gates",)                   # {name: cell}
SPEC_KEEP = ("deck", "hall", "var", "tier", "wall", "sp")
OCC_MAX = 16                            # a tile carries at most this many places (integration 3.8)
# The tile v2's lk and g (integration 3.8) ride on every tile - the chunk's copy, hdev_state, a join's send_states - once
# chunk.hdev_tile copies them into chunk payloads (sentient/world/chunk.py: no package's file; the hand-off
# runs/wp13/handoff_chunk_hdev_tile.patch sets this True with it).  Until then every tile is chunk.hdev_tile's fields, so
# a payload, a push and a join stay field for field the same, and Devices.state() gives the whole tile v2.
TILE_V2 = False


def _is_xyz(v):
    return isinstance(v, (list, tuple)) and len(v) >= 3 and all(isinstance(c, (int, float)) and not isinstance(c, bool)
                                                               for c in v[:3])


def _r3(v):
    """A coordinate: an int stays an int (a cell moved by whole cells), anything else rounded to the millimetre."""
    return v if isinstance(v, int) and not isinstance(v, bool) else round(float(v), 3)


_ECO = []


def _eco():
    """economy, imported late (the device framework is loaded before it)."""
    if not _ECO:
        from . import economy
        _ECO.append(economy)
    return _ECO[0]


# ---------------------------------------------------------------------- records versus the tile (integration F-14)
# dev["st"] holds only the published state (the row's st keys and the generic ones: KindSpec.st, GENERIC_ST); a kind's
# private process lives in dev["proc"], its dials in dev["p"], its lock epochs in dev["locks"], its sabotage records in
# dev["sab"], the places' looks in dev["looks"] - all saved.  An older record may keep a private key in st: it is read in
# both places (private) and moved on the first write (set_private); the tile never shows it (published).
RECORDS = ("proc", "p", "locks", "sab")


def shown_keys(kind):
    """The st keys a kind publishes (its row's st and the generic ones), or None for a kind without a row (all)."""
    row = KS.SPECS.get(kind)
    if row is None:
        return None
    return set(row.get("st") or ()) | set(KS.GENERIC_ST)


def published(dev):
    """The device's st as the browser is shown it: its published keys only (a copy)."""
    st = dev.get("st") if isinstance(dev.get("st"), dict) else {}
    keys = shown_keys(dev.get("kind"))
    return dict(st) if keys is None else {k: v for k, v in st.items() if k in keys}


KS.DIAL = PANEL.dial                    # (the rules' dev.p.<dial>: the dial as it is set, else the hive's setting)


def slot_ok(hive, dev, slot, sm=None):
    """May this free place be given to her?  The kind's optional hook slot_ok(hive, dev, slot, sm) -> bool, for a kind whose
    places are not all alike (the Mending Arbour's board and its healer's stool); a kind without it gives any place to
    anyone.  sm: her index entry (she may be out of the world: there is no body to read), or None when the hive plans with
    nobody named yet - is this one of the places its plan may count on filling?  Asked by every hand that looks for a
    place: Devices.free_slot, background.free_slot, alloc's count (shut_slots).  A hook that raises says no."""
    fn = getattr(KINDS.get((dev or {}).get("kind")), "slot_ok", None)
    if fn is None:
        return True
    try:
        return bool(fn(hive, dev, slot, sm))
    except Exception:
        errors.report("a Hollow device: whose place it is", who=(dev or {}).get("id"))
        return False


def shut_slots(hive, dev_id):
    """How many of a device's free places its kind keeps from the hive's plan (slot_ok with nobody named)."""
    dev = ((hive or {}).get("devices") or {}).get(dev_id) if isinstance(dev_id, str) else None
    if getattr(KINDS.get((dev or {}).get("kind")), "slot_ok", None) is None:
        return 0
    res = dev.get("res") if isinstance(dev.get("res"), list) else ()
    return sum(1 for i, o in enumerate(dev.get("occ") or ())
               if not o and (i >= len(res) or res[i] is None) and not slot_ok(hive, dev, i))


def own_looks(dev):
    """The machine's looks (dev["cfg"]) filled in from its kind's table where it has none or lacks a field: the declared
    colours, as the panel shows them and its reset sets them (panel_math.clean_cos) - so the browser never paints a machine
    in a default of its own that the first touch of a slider would change.  The kinds of the first generator are drawn as
    they always were (the row's gen); a kind without a table has nothing to fill in.  True when it changed anything."""
    try:
        kind = dev.get("kind")
        if 1 in ((KS.SPECS.get(kind) or {}).get("gen") or (1,)):
            return False
        C = PANEL.compiled(kind)
        if C is None or not C.cos_fields:
            return False
        cur = dev.get("cfg") if isinstance(dev.get("cfg"), dict) else {}
        full = PM.clean_cos(C.cos_fields, None, cur)[0]
        if not (set(full) - set(cur)):
            return False
        dev["cfg"] = full
        return True
    except Exception:
        errors.report("a Hollow device: its looks", who=(dev or {}).get("id"))
        return False


def stepped(dev, steps=None):
    """Has the published state moved enough since the browsers were last told (integration F-14: st published and
    stepped)?  steps: {key: the least change worth a push, 0 any change} - by default the kind's row's st (KindSpec.st,
    the same steps the kinds pass dev_cradle.shown).  Records what they are about to be told (dev["shown"])."""
    if steps is None:
        steps = (KS.SPECS.get(dev.get("kind")) or {}).get("st") or {}
    st = dev.get("st") if isinstance(dev.get("st"), dict) else {}
    last = dev.get("shown")
    if not isinstance(last, dict):
        last = dev["shown"] = {}
    moved = False
    for k, step in steps.items():
        v, w = st.get(k), last.get(k)
        num = isinstance(v, (int, float)) and isinstance(w, (int, float)) and not isinstance(v, bool) and not isinstance(w, bool)
        if (abs(v - w) >= step and v != w) if num else v != w:
            moved = True
    if moved:
        for k in steps:
            last[k] = st.get(k)
    return moved


def private(dev, key, dflt=None):
    """A private key of the kind's process: dev["proc"][key], else (an older record's) dev["st"][key], else dflt."""
    pr = dev.get("proc")
    if isinstance(pr, dict) and key in pr:
        return pr[key]
    st = dev.get("st")
    keys = shown_keys(dev.get("kind"))
    if isinstance(st, dict) and key in st and keys is not None and key not in keys:
        return st[key]
    return dflt


def set_private(dev, key, value):
    """Write a private key: into dev["proc"] (made on the first write), and out of st if an older record kept it there."""
    pr = dev.get("proc")
    if not isinstance(pr, dict):
        pr = dev["proc"] = {}
    pr[key] = value
    st = dev.get("st")
    keys = shown_keys(dev.get("kind"))
    if isinstance(st, dict) and key in st and keys is not None and key not in keys:
        st.pop(key, None)
    return value


def migrate_record(dev):
    """An older record brought to the split on its first write: every private key it kept in st moved to dev["proc"],
    the records the framework keeps made (empty), the looks a slot.  Returns the keys moved."""
    moved = []
    st = dev.get("st")
    keys = shown_keys(dev.get("kind"))
    if isinstance(st, dict) and keys is not None:
        for k in [k for k in st if k not in keys]:
            set_private(dev, k, st[k])
            moved.append(k)
    for k in RECORDS:
        if not isinstance(dev.get(k), dict):
            dev[k] = {}
    n = len(dev.get("occ") or ())
    lk = dev.get("looks")
    if not isinstance(lk, list):
        lk = dev["looks"] = []
    if len(lk) < n:
        lk.extend([None] * (n - len(lk)))
    elif len(lk) > n:
        del lk[n:]
    return moved


_MAPS = ("cfg", "proc", "p", "locks", "sab", "ws", "tray", "shown")    # a device's own dicts, where it has them


def _finite(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def slot_bodies(k, dev):
    """Where each place of a device holds a body: [[x, y, z, yaw], ...] (its blueprint's own cells for walkers, else its
    kind's body_at)."""
    out = []
    walk = dev.get("walk")
    for i in range(len(dev["occ"])):
        if isinstance(walk, list) and i < len(walk) and _is_xyz(walk[i]):
            c = walk[i]                                       # (the blueprint's own cells for the walkers)
            p, yaw = [c[0] + 0.5, c[1] + 0.0, c[2] + 0.5], yaw_of(dev["f"])
        else:
            p, yaw = k.body_at(dev, i)
        out.append([round(p[0], 3), round(p[1], 3), round(p[2], 3), round(yaw, 4)])
    return out


def heal_device(did, dev):
    """A saved device record made whole before anything reads it: every field the framework reads is the thing it takes it
    for, junk replaced by what a new device has there (a private process that is no record starts afresh; its published
    state by the kind's st0; where it holds a body, worked out again).  A sound record is not touched.  False: nothing of
    it can be used (no record at all, no kind, no place in the world) - the hive goes on without it."""
    if not isinstance(dev, dict) or not isinstance(dev.get("kind"), str):
        return False
    a = dev.get("a")
    if not _is_xyz(a) or not all(_finite(c) for c in a[:3]):
        return False
    k = KINDS.get(dev["kind"])
    if dev.get("id") != did:
        dev["id"] = did
    if len(a) != 3 or any(not isinstance(c, int) for c in a) or not isinstance(a, list):
        dev["a"] = [int(math.floor(c)) for c in a[:3]]
    if not _finite(dev.get("f")) or not isinstance(dev["f"], int):
        dev["f"] = int(dev["f"]) & 3 if _finite(dev.get("f")) else 0
    st = dev.get("stand")
    if not (st is None and "stand" not in dev) and not (_is_xyz(st) and all(_finite(c) for c in st[:3])):
        dev["stand"] = list(dev["a"])
    occ = dev.get("occ")
    n = dev.get("slots")
    if not _finite(n) or not 0 <= n <= 4096:
        n = len(occ) if isinstance(occ, (list, tuple)) else int(getattr(k, "slots", 1) or 0)
    n = int(n)
    seen = set()
    fit = []
    for o in occ if isinstance(occ, (list, tuple)) else ():
        ok = isinstance(o, str) and o and o not in seen
        fit.append(o if ok else None)
        if ok:
            seen.add(o)
    fit += [None] * (n - len(fit))
    if fit != occ:
        dev["occ"] = fit
    if dev.get("slots") != len(fit):
        dev["slots"] = len(fit)
    for key in _MAPS:
        if key in dev and not isinstance(dev[key], dict):
            if key in ("ws", "shown", "tray"):
                dev.pop(key)                        # (made when first needed)
            else:
                dev[key] = {}
    if not isinstance(dev.get("st"), dict):
        try:
            dev["st"] = k.st0(dev) if k is not None else {}
        except Exception:
            dev["st"] = {}
    if not isinstance(dev.get("v"), int) or isinstance(dev.get("v"), bool):
        dev["v"] = int(dev["v"]) if _finite(dev.get("v")) else 1
    for key in ("t", "out", "wt"):
        if key in dev and not _finite(dev[key]):
            if key == "wt":
                dev.pop(key)                        # (its work begins again from the next beat)
            else:
                dev[key] = 0
    lk = dev.get("looks")
    if "looks" in dev and not (isinstance(lk, list) and len(lk) == len(fit)):
        dev["looks"] = (list(lk) if isinstance(lk, list) else [])[:len(fit)]
        dev["looks"] += [None] * (len(fit) - len(dev["looks"]))
    if "res" in dev and not isinstance(dev["res"], list):
        dev.pop("res")
    body = dev.get("body")
    if k is not None and fit and not (isinstance(body, list) and len(body) >= len(fit) and all(
            isinstance(b, (list, tuple)) and len(b) >= 4 and all(_finite(c) for c in b[:4]) for b in body)):
        try:
            dev["body"] = slot_bodies(k, dev)
            dev.pop("g", None)                      # (the tile's geometry is made of it: again, when next shown)
        except Exception:
            errors.report("a Hollow device: where its places are", who=did)
            dev["body"] = [[dev["a"][0] + 0.5, dev["a"][1], dev["a"][2] + 0.5, 0.0] for _ in fit]
    elif not fit and body is not None and not isinstance(body, list):
        dev["body"] = []
    return True


_MED_NUM = ("plasma", "bone", "hush", "strain", "hoarse", "bl", "bl_t", "bmax", "mt", "draw", "draw_t",
            "hb", "plt", "tone", "tone_r", "titre", "wear", "inj_r", "ft")
_MED_MAP = ("calls", "dose", "mob", "grade", "inj")    # ... and the records in it


def heal_med(med):
    """Her med record with no junk where the framework reads a number (an absent key reads as its default everywhere)."""
    if not isinstance(med, dict):
        return {}
    for key in [key for key, v in med.items() if (key in _MED_NUM or isinstance(v, float)) and not _finite(v)
                or key in _MED_MAP and not isinstance(v, dict)]:
        med.pop(key)
    return med


def heal_hold(D, nid, d):
    """Her hold (d: her record, or n.d) made whole before anything reads it, from the device that has her (her index entry
    names it).  Without one that has her it names none: the held update lets her go ("gone")."""
    now = D._now()
    ah = d.get("ahold")
    if not isinstance(ah, dict):
        ah = d["ahold"] = {}
    slot, did = ah.get("slot"), ah.get("dev")
    hive, dev = D.get(did) if isinstance(did, str) else (None, None)
    if dev is not None and nid in dev["occ"]:
        ah["slot"] = dev["occ"].index(nid)          # (the place that has her is hers, whatever number her hold says)
    elif dev is None or not isinstance(slot, int) or isinstance(slot, bool) or slot < 0:
        tk = (D.s.npcs.index.get(nid) or {}).get("taken")
        did = tk.get("dev") if isinstance(tk, dict) else None
        hive, dev = D.get(did) if isinstance(did, str) else (None, None)
        if dev is not None and nid in dev["occ"]:
            ah["dev"], ah["slot"] = did, dev["occ"].index(nid)
        else:
            ah["dev"], ah["slot"], hive, dev = None, -1, None, None
    if dev is not None:
        ah["kind"], ah["hive"] = dev["kind"], hive["id"]
    elif not isinstance(ah.get("kind"), str):
        ah["kind"] = None
    for key in ("t", "last"):
        if not _finite(ah.get(key)):
            ah[key] = round(now, 1)
    for key in ("end_t", "sdone", "yaw"):
        if ah.get(key) is not None and not _finite(ah[key]) and not (key == "sdone" and isinstance(ah[key], bool)):
            ah.pop(key)
    at = ah.get("at")
    if not (_is_xyz(at) and all(_finite(c) for c in at[:3])) or not _finite(ah.get("yaw")):
        b = dev["body"][ah["slot"]] if dev is not None and ah["slot"] < len(dev.get("body") or ()) else None
        at = b[:3] if b else d.get("pos")
        ah["at"] = [round(float(c), 3) for c in at[:3]] if _is_xyz(at) else [0.0, 0.0, 0.0]
        ah["yaw"] = b[3] if b else 0.0
    if not isinstance(ah.get("m"), str):
        ah["m"] = "enter"
    for key in ("by", "how"):
        if ah.get(key) is not None and not isinstance(ah[key], str):
            ah[key] = None
    d["med"] = heal_med(d.get("med"))
    for key in ("taken", "crown", "captive"):
        if key in d and d[key] is not None and not isinstance(d[key], dict):
            d.pop(key)
    return ah


def _frac(key):
    """A stable fraction 0..1 of a key (zlib.crc32: the same every run)."""
    import zlib
    return (zlib.crc32(str(key).encode("utf-8")) & 0xffff) / 65535.0


def row_session_s(kind, hive):
    """A kind's session length from its KindSpec row (economy_minds.md 4.4 R3: cap_h game hours for a session, a pass,
    an appointment; a shift's 8 game hours by the roster), clock seconds - or None: no time cap (a hold, a stay without
    a cap, a volume-capped draw whose kind converts its cap itself, a kind without a row)."""
    if kind not in KS.SPECS:
        return None
    try:
        se = KS.session_of(kind, gen_of(hive)) or {}
    except Exception:
        return None
    if _num(se.get("cap_h"), 0.0) > 0:
        return float(se["cap_h"]) * GAME_HOUR
    if se.get("kind") == "shift":
        return 8.0 * GAME_HOUR
    return None


def session_s(H, hive, dev, slot, med=None):
    """The length of a session in this device, clock seconds, or None (no session clock): the kind's session_s hook
    (integration F-1; Kind.session_s's default reads its row: row_session_s) - a positive finite number, else None."""
    k = KINDS.get((dev or {}).get("kind"))
    fn = getattr(k, "session_s", None) if k is not None else None
    if not callable(fn):
        return row_session_s((dev or {}).get("kind"), hive)
    try:
        v = fn(H, hive, dev, slot, med)
        if v is None or isinstance(v, bool):
            return None
        v = float(v)
        return v if math.isfinite(v) and v > 0 else None
    except Exception:
        errors.report("a Hollow device: a session's length", who=(dev or {}).get("id"))
        return row_session_s((dev or {}).get("kind"), hive)


def session_end(D, hive, dev, slot, ah, now, nid=None):
    """Her session's end in the world (ah["end_t"]), reconciled with the index mirror's (taken.end_t: an end lowered
    while she was out of the world - only ever lowered, so the sooner of the two holds).  An older save's hold has none
    (audit 3.2): set lazily, on the first touch, to now plus what is left of her session (from her hold's start) -
    never 0 and never in the past: a woman held past her session's length gets a short grace, spread by her id, so a
    loaded save does not rotate everyone at once.  Returns ah["end_t"] or None (no session clock)."""
    if not isinstance(ah, dict):
        return None
    try:
        sm = D.s.npcs.index.get(nid) if nid else None
    except Exception:
        sm = None
    tk = (sm or {}).get("taken") if isinstance((sm or {}).get("taken"), dict) else None
    mine = tk is not None and tk.get("dev") == ah.get("dev") and tk.get("slot", ah.get("slot")) == ah.get("slot")
    if mine and tk.get("sdone") is not None and ah.get("sdone") is None:
        ah["sdone"] = tk["sdone"]                # (her session's end already met out of the world: session_done once)
    if ah.get("end_t") is not None:
        if mine and tk.get("end_t") is not None and _num(tk["end_t"], None) is not None \
                and _num(tk["end_t"], 0.0) < _num(ah["end_t"], math.inf):
            ah["end_t"] = round(_num(tk["end_t"], 0.0), 1)
        return ah["end_t"]
    cap = session_s(getattr(D, "H", None), hive, dev, slot, None)
    if cap is None:
        return None
    if mine and _num(tk.get("end_t"), None) is not None:
        ah["end_t"] = round(_num(tk["end_t"], 0.0), 1)
        return ah["end_t"]
    left = cap - max(0.0, _num(now, 0.0) - _num(ah.get("t"), _num(now, 0.0)))
    if left <= 0.0:
        left = cap * (0.1 + 0.4 * _frac(nid or ah.get("dev") or ""))
    ah["end_t"] = round(_num(now, 0.0) + max(1.0, left), 1)
    if mine:
        tk["end_t"] = ah["end_t"]
    return ah["end_t"]


def end_now(H, hive, dev, slot, med=None, now=None, end_t=None):
    """The session end a new session in this device starts with (integration F-1): now + session_s, or None with no
    session clock; `end_t` (an end she keeps from a re-assignment: alloc.Move.end_t) is never exceeded."""
    cap = session_s(H, hive, dev, slot, med)
    if cap is None:
        return None
    t = _num(now, 0.0) + cap
    kept = _num(end_t, None) if end_t is not None else None
    if kept is not None:
        t = min(t, max(_num(now, 0.0), kept))
    return round(t, 1)


def lower_end(H, nid, t, now=None):
    """Lower her session's end to `t` (never raise it: integration F-1's only ever lowered; audit F4: a care verb that
    slows a goal session ends it at the projected finish) - in her hold in the world, the index mirror and, out of the
    world, the record's hold when it is written next.  Returns the end now in force, or None (no clock, not held)."""
    f = _num(t, None)
    if f is None or not nid:
        return None
    f = math.floor(f * 10.0 + 1e-6) / 10.0          # (a tenth of a second, never up: an end asked for is never passed)
    try:
        npcs = H.s.npcs
    except Exception:
        return None
    n = npcs.active.get(nid)
    sm = npcs.index.get(nid) or {}
    out = None
    ah = n.d.get("ahold") if n is not None else None
    if isinstance(ah, dict) and ah.get("end_t") is not None:
        if f < _num(ah["end_t"], math.inf):
            ah["end_t"] = f
        out = ah["end_t"]
    tk = sm.get("taken") if isinstance(sm.get("taken"), dict) else None
    if tk is not None and tk.get("end_t") is not None:
        if f < _num(tk["end_t"], math.inf):
            tk["end_t"] = f
        out = tk["end_t"] if out is None else min(out, tk["end_t"])
    return out


SAY_MAX = 8                   # the social lines a device's panel shows (G-9)


def say_at(D, dev_id, name, key, t):
    """A line heard at a device (social life, the Lexicon's answers - integration G-9): runtime only."""
    q = D.say.get(dev_id)
    if q is None:
        q = D.say[dev_id] = collections.deque(maxlen=SAY_MAX)
    q.append({"t": round(_num(t, 0.0), 1), "name": name, "key": key})
    return q


def yaw_of(f):
    """The yaw that faces direction f (B.DIRS; a model faces -z at yaw 0: npcs.py turns people with atan2(-dx, -dz))."""
    dx, dz = DIRS[int(f) & 3]
    return math.atan2(-dx, -dz)


def _taken_mirror(sm, rec, hid, stage, **kw):
    """The index's mirror of a captive's taken record, rebuilt for a new stage without losing what the hive learned of her
    (read by the Memory Loom, her voice kept by the Echo Cistern, her home town)."""
    tk = dict(sm.get("taken") or {})
    for k in ("read", "voice", "town", "how", "t"):
        v = (rec.get("taken") or {}).get(k) if isinstance(rec, dict) else None
        if v is not None and k not in tk:
            tk[k] = v
    for k in ("dev", "slot", "pen", "stand", "end_t", "done_t", "sdone", "clk", "inw"):
        tk.pop(k, None)                         # (a place's own: her session's end belongs to the place she is in)
    tk.update({"hive": hid, "stage": stage})
    tk.update({k: v for k, v in kw.items() if not (k == "end_t" and v is None)})
    return tk


def hive_hand(H, hive, by):
    """May `by` work the hive's own levers on its devices (restart, unjam)?  The hive itself (by "hive": a kind's own
    unseen work) or one of its own - a unit of this hive, or one of the Hollow in the world; never the player, never
    anyone else, never nobody (None).  Every hive-only operation checks this (defence in depth: the panel's verb guard
    never lets the player's message reach them)."""
    if by is None:
        return False
    if by == "hive":
        return True
    try:
        if by == H.s.player.id:
            return False
    except Exception:
        pass
    if by in ((hive or {}).get("units") or ()):
        return True
    try:
        if by in (H.units_of(hive, "wright") or ()) or by in (H.units_of(hive) or ()):
            return True
    except Exception:
        pass
    try:
        from . import is_hollow
        u = H.s.npcs.active.get(by)
        return u is not None and is_hollow(u)
    except Exception:
        return False


def safe_verb(k, a):
    """Is `a` one of kind k's declared player verbs (its class in VERB_CLASSES)?  Anything undeclared, or declared as
    the hive's own, is not."""
    try:
        return isinstance(a, str) and (getattr(k, "verbs", None) or {}).get(a) in VERB_CLASSES
    except Exception:
        return False


def copy_val(v):
    return copy.deepcopy(v) if isinstance(v, (dict, list)) else v


def _lever(v):
    """A lever's value as a number (True 1, False and missing 0), or None when it is not one (a word, a list)."""
    if v is None or isinstance(v, bool):
        return 1.0 if v else 0.0
    if isinstance(v, (int, float)):
        return float(v) if v == v else None
    return None


def harsher(was, now, way):
    """Did a lever move its harsh way (Kind.harsh: "up" a rise - True over False, a number up; "down" a fall)?  A lever
    that is not a number (a word, a list) changed at all counts as harsher: nobody can say it is not."""
    if was == now:
        return False
    a, b = _lever(was), _lever(now)
    if a is None or b is None:
        return True
    return b > a if way != "down" else b < a


def verb_slot(v):
    """A panel action's place as the framework compares it: an occupant's slot (an int), or None - a device-level verb,
    its own place, never slot 0's (an offer of one never authorises the other).  Junk is None too."""
    if v is None or isinstance(v, bool):
        return None
    try:
        f = float(v)
        return int(f) if f == int(f) else None
    except (TypeError, ValueError, OverflowError):
        return None


# ---------------------------------------------------------------------- the body parts a device may touch
def touchable(part):
    """May a device touch this body part?  Known to the body and never intimate (body.PARTS: chest, pelvis and buttocks
    are; an unknown name counts as intimate) - docs/hollow.md, hard rules."""
    return isinstance(part, str) and not _INTIMATE.get(part, True)


def body_part(b, part):
    """The one door to a body part for device code: the part's record (a live Body's, or a saved body's dict) for a device
    to write - None for an intimate or unknown part.  Every direct part write in the Hollow's device code goes through
    this (or ache / sense / body_parts, below)."""
    if not touchable(part):
        return None
    parts = b.get("parts") if isinstance(b, dict) else getattr(b, "parts", None)
    p = parts.get(part) if isinstance(parts, dict) else None
    return p if isinstance(p, dict) else None


def body_parts(b):
    """(name, part) for every part a device may touch (a cradle's mending, a niche's)."""
    parts = b.get("parts") if isinstance(b, dict) else getattr(b, "parts", None)
    return [(k, p) for k, p in (parts or {}).items() if touchable(k) and isinstance(p, dict)]


def ache(b, part, level, add=False):
    """Pain in a part a device may touch: raised to at least `level` (add=True: by `level`), never past 1.  True if done."""
    p = body_part(b, part)
    if p is None:
        return False
    try:
        cur = float(p.get("pain", 0.0) or 0.0)
    except (TypeError, ValueError):
        cur = 0.0
    p["pain"] = round(min(1.0, cur + level if add else max(cur, level)), 4)
    return True


def sense(b, part, kind, intensity, source=None, data=None):
    """A touch she feels (Body.sense) - only on a part a device may touch.  True if felt."""
    if not touchable(part) or not hasattr(b, "sense"):
        return False
    b.sense(part, kind, intensity, source, data)
    return True


# ---------------------------------------------------------------------- the vital floor
def _f(v, d=0.0):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return d
    return v if v == v else d


def vital_needs(b):
    """Each vital's need (FLOOR's scales) for a body."""
    t = _f(getattr(b, "temp", 37.0), 37.0)
    return {"blood": clamp(_f(b.blood_loss)), "water": clamp(_f(getattr(b, "dehyd", 0.0))),
            "food": clamp(_f(getattr(b, "starve", 0.0))), "air": max(0.0, 98.0 - _f(getattr(b, "spo2", 98.0), 98.0)),
            "cold": max(0.0, 37.0 - t), "heat": max(0.0, t - 37.0)}


def vital_level(b):
    """(2, vital) past a hard mark, (1, vital) past a soft one, else (0, None) - the worst first."""
    need = vital_needs(b)
    worst = (0, None, 0.0)
    for k, (clear, soft, hard, lethal) in FLOOR.items():
        v = need[k]
        lvl = 2 if v >= hard else 1 if v >= soft else 0
        frac = v / lethal
        if lvl > worst[0] or (lvl == worst[0] and lvl and frac > worst[2]):
            worst = (lvl, k, frac)
    return worst[0], worst[1]


def vital_clear(b):
    """Every vital back under its clear mark."""
    need = vital_needs(b)
    return all(need[k] <= FLOOR[k][0] for k in FLOOR)


BODY_STEP = 10.0              # the longest step a held body takes, clock seconds: a fifth of a game hour (Devices._body)


def temp_drift(b, step, exertion=0.0):
    """(up, down) - the most degrees a body's core could rise and fall in one step of `step` clock seconds in the halls,
    by the body's own heat balance (life/body.tick: 0.0147 degrees a game hour a watt) on its worst terms: up, all the heat
    she makes stays in her, no sweat, and every infected part's fever; down, the halls' air on her with nothing on, as wet
    as she is, her vessels closed but no shiver and nothing made by work."""
    gh = max(0.0, step) / GAME_HOUR
    made = 80.0 + 600.0 * max(0.0, _f(exertion)) + 60.0 * max(0.0, _f(getattr(b, "adrenaline", 0.0)))
    parts = (getattr(b, "parts", None) or {}).values()
    fever = 0.002 * max(0.0, step) * sum(1 for p in parts if isinstance(p, dict) and _f(p.get("infect")) > 0.5)
    air = HIVE_ENV["temp_c"] * 0.5 + 9.0                  # (sheltered, as body.tick reads it)
    lost = (34.0 - air) * 24.0 * (1.0 + 1.5 * clamp(_f(getattr(b, "wet", 0.0)))) * 0.6
    return made * 0.0147 * gh + fever, max(0.0, lost - 80.0) * 0.0147 * gh


def lethal_step(b, step, exertion=0.0):
    """The vital one body step of `step` clock seconds could carry to its lethal line, else None - judged on the worst:
    bleeding on at its rate for the whole step, thirst and hunger at full at once, the oxygen falling straight to where
    the blood loss sends it, the core drifting all one way (temp_drift).  In a step of BODY_STEP no body drifts from its
    band to 28 or 43 C; in one some fifty times as long it does, by her small surplus of heat alone: this sees it."""
    gh = max(0.0, step) / GAME_HOUR
    bmax = max(1.0, _f(b.blood_max, 1.0))
    loss = clamp(_f(b.blood_loss) + max(0.0, _f(b.total_bleed())) * max(0.0, step) / bmax)
    if loss >= FLOOR["blood"][3] - 0.01:
        return "blood"
    if _f(b.dehyd) + gh / 40.0 >= FLOOR["water"][3] - 0.005:
        return "water"
    if _f(b.starve) + gh / 200.0 >= FLOOR["food"][3] - 0.005:
        return "food"
    lungs = _f((getattr(b, "organs", None) or {}).get("lungs", 1.0), 1.0)
    target = 98.0 - (1.0 - lungs) * 30.0 - max(0.0, loss - 0.3) * 60.0
    spo2 = _f(getattr(b, "spo2", 98.0), 98.0)
    nxt = spo2 + (target - spo2) * min(1.0, max(0.0, step) * 0.3) if target < spo2 else spo2
    if 98.0 - min(spo2, nxt) >= FLOOR["air"][3] - 0.5:
        return "air"
    t = _f(getattr(b, "temp", 37.0), 37.0)
    up, down = temp_drift(b, step, exertion)
    past = {"heat": t - 37.0 + up - FLOOR["heat"][3] + 0.1, "cold": 37.0 - t + down - FLOOR["cold"][3] + 0.1}
    worst = max(past, key=past.get)                 # (a step long enough could end either way: the one it could pass by more)
    return worst if past[worst] >= 0.0 else None


# ---------------------------------------------------------------------- the guard round a kind's own code
# The floor above watches the body's own step.  A kind's hooks run code of its own on her body as well (on_enter, tick,
# ease, catch_up - and a player's verb, act), and one call of them can do anything to it.  So the framework marks the
# body before each such call and holds it to the marks after (hold_marks): a kind's hook may take a vital toward its hard
# mark but never past it (nor, past it already, any further) - the floor then lets her go to recovery as for anything
# else; a player's verb may not make any vital worse at all; and neither may ever wound (open or worsen a bleeding, harm a
# part or an organ, poison her, make her drunk), take her bone under its floor (dev_cradle.BONE_FLOOR), hurt a part no
# device may touch or kill: whatever it did past that is put back at once, counted in GUARDED and said once per kind and hook
# (errors.note: the kind's bug).
FX_WORSE = ("sedation", "hallucinogen", "paralysis")     # the timed effects a release or a player's verb may never raise
COND_WORSE = {"hunger": 1, "thirst": 1, "nausea": 1, "energy": -1, "stamina": -1}    # her condition, neither may leave
#                               worse: +1 a need (higher is worse), -1 a strength (lower is worse)


def _fx_levels(b):
    """{effect: its level} of a body's timed effects among FX_WORSE (Body.tick's rule: the strongest one running), with
    the body's own levels of them as it last read them."""
    out = {"sedation": _f(getattr(b, "sedation", 0.0)), "hallucinogen": _f(getattr(b, "hallucination", 0.0)),
           "paralysis": _f(getattr(b, "paralysis", 0.0))}
    for e in getattr(b, "effects", None) or ():
        if isinstance(e, (list, tuple)) and len(e) >= 3 and e[0] in FX_WORSE and _f(e[2]) > 0.0:
            out[e[0]] = max(out[e[0]], _f(e[1]))
    return out


def body_mark(b):
    """What hold_marks compares a body to: the floor's vitals as the body keeps them, its wounds - and, for a release
    and a player's verb (hold_marks hard=False: audit D4's extended I-RX), each part's pain, the harmful timed effects'
    levels, her condition (COND_WORSE) and her consciousness."""
    try:
        parts = getattr(b, "parts", None) or {}
        return {"blood": _f(b.blood), "dehyd": _f(b.dehyd), "starve": _f(b.starve), "spo2": _f(b.spo2, 98.0),
                "temp": _f(b.temp, 37.0), "toxin": _f(getattr(b, "toxin", 0.0)), "bac": _f(getattr(b, "bac", 0.0)),
                "bone": _f(getattr(b, "bone", 1.0), 1.0),
                "organs": {k: _f(v, 1.0) for k, v in (getattr(b, "organs", None) or {}).items()},
                "parts": {k: (_f(p.get("hp")), _f(p.get("bleed")), bool(p.get("frac")), _f(p.get("burn")), _f(p.get("infect")))
                          for k, p in parts.items() if isinstance(p, dict)},
                "pain": {k: _f(p.get("pain")) for k, p in parts.items() if isinstance(p, dict)},
                "pain_all": _f(getattr(b, "pain", 0.0)), "fx": _fx_levels(b),
                "cond": {k: _f(getattr(b, k)) for k in COND_WORSE if hasattr(b, k)},
                "alive": bool(b.alive), "cause": b.cause_of_death, "conscious": _f(b.consciousness, 1.0),
                "unconscious": bool(b.unconscious)}
    except Exception:
        return None


def body_worse(m, b):
    """What is worse in body b than in its mark m (body_mark, taken before) on a release's and a player's verb's scale
    (audit D4's extended I-RX: no body field worse after a release than before it): a floor vital's need, a wound (a
    part's hit points, bleeding, a bone, a burn, an infection; an organ), poison or drink, a part's pain, a harmful
    timed effect's level (FX_WORSE), her condition (COND_WORSE: hunger, thirst, nausea up; energy, stamina down),
    consciousness, death.  [] when nothing is; the one definition the framework holds a release to (hold_marks
    hard=False) and the suites judge by."""
    if m is None or b is None:
        return []
    try:
        now = body_mark(b)
        if now is None:
            return []
    except Exception:
        return []
    eps = 1e-6
    out = []
    bmax = max(1.0, _f(b.blood_max, 1.0))
    if now["blood"] < m["blood"] - eps * bmax:
        out.append("blood")
    for k, what in (("dehyd", "water"), ("starve", "food"), ("toxin", "toxin"), ("bac", "drink")):
        if now[k] > m[k] + eps:
            out.append(what)
    if now["spo2"] < m["spo2"] - eps:
        out.append("air")
    if abs(now["temp"] - 37.0) > abs(m["temp"] - 37.0) + eps:
        out.append("temperature")
    if any(now["organs"].get(k, 1.0) < v - eps for k, v in m["organs"].items()):
        out.append("organ")
    for k, (hp, bleed, frac, burn, infect) in m["parts"].items():
        p2 = now["parts"].get(k)
        if p2 is None:
            continue
        if p2[0] < hp - eps or (p2[2] and not frac) or p2[3] > burn + eps or p2[4] > infect + eps:
            out.append("%s hurt" % k)
        if p2[1] > bleed + eps:
            out.append("%s bleeding" % k)
    for k, was in (m.get("pain") or {}).items():
        if now["pain"].get(k, was) > was + eps:
            out.append("%s pain" % k)
    for k, was in (m.get("fx") or {}).items():
        if now["fx"].get(k, 0.0) > was + eps:
            out.append(k)
    for k, was in (m.get("cond") or {}).items():
        if (now["cond"].get(k, was) - was) * COND_WORSE[k] > eps:
            out.append(k)
    if now["conscious"] < m["conscious"] - eps or (now["unconscious"] and not m["unconscious"]):
        out.append("consciousness")
    if m["alive"] and not now["alive"]:
        out.append("dead")
    return out


def hold_marks(b, m, hard=True):
    """Hold a body to its mark m (body_mark, taken before a kind's code ran): put back whatever that code did past what it
    may.  hard=True (a kind's hook): each vital's need (FLOOR's scales) no higher than its hard mark, or than it was if it
    was past it already; hard=False (a release, a player's verb): no need higher than it was, and none of the rest of
    her worse either - no part's pain, no harmful timed effect (FX_WORSE), her condition (COND_WORSE), her consciousness.
    Either way never a wound - no bleeding opened or worsened, no part's hit points lost, no bone broken nor leached under
    its floor, no burn, no infection, no organ harmed, no poison, no drink - nor any pain in a part no device may touch, and
    a body the code killed is alive again (what killed it put back with the rest).  Returns what was put back ([]:
    nothing)."""
    if m is None or b is None:
        return []
    eps = 1e-9
    out = []

    def lim(vital, before):
        return max(before, FLOOR[vital][2]) if hard else before
    try:
        bmax = max(1.0, _f(b.blood_max, 1.0))
        loss0 = clamp(1.0 - m["blood"] / bmax)
        top = lim("blood", loss0)
        if 1.0 - _f(b.blood) / bmax > top + eps:
            b.blood = bmax * (1.0 - top)
            out.append("blood")
        for k, vital in (("dehyd", "water"), ("starve", "food")):
            top = lim(vital, m[k])
            if _f(getattr(b, k)) > top + eps:
                setattr(b, k, top)
                out.append(vital)
        top = lim("air", max(0.0, 98.0 - m["spo2"]))
        if 98.0 - _f(b.spo2, 98.0) > top + eps:
            b.spo2 = 98.0 - top
            out.append("air")
        top = lim("cold", max(0.0, 37.0 - m["temp"]))
        if 37.0 - _f(b.temp, 37.0) > top + eps:
            b.temp = 37.0 - top
            out.append("cold")
        top = lim("heat", max(0.0, m["temp"] - 37.0))
        if _f(b.temp, 37.0) - 37.0 > top + eps:
            b.temp = 37.0 + top
            out.append("heat")
        for k in ("toxin", "bac"):
            if _f(getattr(b, k, 0.0)) > m[k] + eps:
                setattr(b, k, m[k])
                out.append(k)
        from .dev_cradle import BONE_FLOOR
        low = min(BONE_FLOOR, _f(m.get("bone"), 1.0))
        if _f(getattr(b, "bone", 1.0), 1.0) < low - 1e-6:
            b.bone = low
            out.append("bone")
        organs = getattr(b, "organs", None) or {}
        for k, v in m["organs"].items():
            if _f(organs.get(k), 1.0) < v - eps:
                organs[k] = v
                if "organ" not in out:
                    out.append("organ")
        parts = getattr(b, "parts", None) or {}
        for k, (hp, bleed, frac, burn, infect) in m["parts"].items():
            p = parts.get(k)
            if not isinstance(p, dict):
                continue
            hurt = False
            if _f(p.get("hp")) < hp - eps:
                p["hp"] = hp
                hurt = True
            if not frac and p.get("frac"):
                p["frac"] = False                   # (no bone broken)
                hurt = True
            for key, was in (("burn", burn), ("infect", infect)):
                if _f(p.get(key)) > was + eps:
                    p[key] = was
                    hurt = True
            if hurt and "wound" not in out:
                out.append("wound")
            if _f(p.get("bleed")) > bleed + eps:
                p["bleed"] = bleed
                if "bleeding" not in out:
                    out.append("bleeding")
            if not touchable(k):
                was = _f((m.get("pain") or {}).get(k))
                if _f(p.get("pain")) > was + eps:
                    p["pain"] = was                 # (the boundary itself: no device touches such a part)
                    if "intimate" not in out:
                        out.append("intimate")
        if not hard:
            # a release and a player's verb (audit D4's extended I-RX): no part's pain raised, no harmful timed effect
            # stronger than it ran (a new one taken off), her condition no worse, her consciousness not lowered - a
            # kind's own hooks keep the pain, the tiredness and the faints their procedures cause (the floor watches those)
            for k, was in (m.get("cond") or {}).items():
                if hasattr(b, k) and (_f(getattr(b, k)) - was) * COND_WORSE[k] > eps:
                    setattr(b, k, was)
                    out.append(k)
            for k, was in (m.get("pain") or {}).items():
                p = parts.get(k)
                if isinstance(p, dict) and _f(p.get("pain")) > was + eps:
                    p["pain"] = was
                    if "pain" not in out:
                        out.append("pain")
            if _f(getattr(b, "pain", 0.0)) > _f(m.get("pain_all"), 0.0) + eps and hasattr(b, "pain"):
                b.pain = _f(m.get("pain_all"), 0.0)
            fx0 = m.get("fx") or {}
            effs = getattr(b, "effects", None)
            if isinstance(effs, list):
                keep = []
                for e in effs:
                    if isinstance(e, list) and len(e) >= 3 and e[0] in FX_WORSE:
                        top = _f(fx0.get(e[0]), 0.0)
                        if _f(e[1]) > top + eps:
                            if e[0] not in out:
                                out.append(e[0])
                            if top <= eps:
                                continue            # (one it did not have: taken off)
                            e[1] = top
                    keep.append(e)
                effs[:] = keep
            for k, attr in (("sedation", "sedation"), ("hallucinogen", "hallucination"), ("paralysis", "paralysis")):
                if hasattr(b, attr) and _f(getattr(b, attr)) > _f(fx0.get(k), 0.0) + eps:
                    setattr(b, attr, _f(fx0.get(k), 0.0))
                    if k not in out:
                        out.append(k)
            if b.alive and (_f(b.consciousness, 1.0) < m["conscious"] - eps or (b.unconscious and not m["unconscious"])):
                b.consciousness = max(_f(b.consciousness, 1.0), m["conscious"])
                b.unconscious = bool(b.unconscious and m["unconscious"])
                out.append("consciousness")
        if m["alive"] and not b.alive:
            b.alive = True
            b.cause_of_death = m["cause"]
            b.consciousness = m["conscious"]
            b.unconscious = m["unconscious"]
            out.append("death")
    except Exception:
        errors.report("the Hollow's guard on a body")
    return out


def _guarded_note(kind, hook, put, who=None):
    for what in put:
        key = (kind, hook, what)
        GUARDED[key] = GUARDED.get(key, 0) + 1
    errors.note(("hollow-overshoot", kind, hook), "[hollow] %s's %s went past what a device may do to a body (%s%s): put "
                "back - the kind's bug (and any more like it, counted in devices.GUARDED)"
                % (kind, hook, ", ".join(put), (" - %s" % who) if who else ""))


def run_hook(k, hook, n, fn, *args):
    """Run one of kind k's hooks that may touch the body of n (held in the world: on_enter, tick, ease, catch_up) and hold
    her body to the marks after it (hold_marks, hard): whatever it did past them is put back and said once per kind and
    hook.  Returns what the hook returned; an exception goes on to the caller (after the body is held to the marks)."""
    b = getattr(n, "body", None)
    m = body_mark(b) if b is not None else None
    try:
        return fn(*args)
    finally:
        put = hold_marks(b, m, hard=True) if m is not None else []
        if put:
            _guarded_note(getattr(k, "kind", "?"), hook, put, getattr(n, "id", None))


# ---------------------------------------------------------------------- failing: what the floor knows of a body
# A body the vital floor acted on (eased past a soft mark, or let go past a hard one) is "failing" until every vital is
# back under its clear mark: a working device never takes it (Devices._refuse, put_record: "failing"), the crown walks it
# to no machine, the Keepers and the Maw send it to recovery or a pen (manager.first_station), and the Cantor neither
# staffs it nor sends it on from a berth or a cradle but to a cradle (cantor._stock, _rested).  In the world her live body
# says it; out of the world (her body frozen in her record) the flag the floor left on the index and her record does -
# a Hush Cradle mends it there as her body would (Devices._mend_record).
def _npcs(H):
    """The NPC manager behind H (the HollowManager, the Devices - or a stand-in with only .s)."""
    return (getattr(H, "s", None) or H).npcs


def failing(H, who):
    """The vital a woman's body is failing on, or None.  who: an NPC (in the world: her live body is the truth - past a
    soft mark now, or flagged by the floor and not yet back under every clear mark; the flag is set or dropped to match),
    an id (in the world the same; out of it the index's flag), or a record dict (its flag, else the index's)."""
    mgr = _npcs(H)
    if isinstance(who, dict):
        fl = who.get("failing") or (mgr.index.get(who.get("id")) or {}).get("failing")
        n = mgr.active.get(who.get("id"))
        if n is None:
            return _fail_v(fl)
        who = n
    n = mgr.active.get(who) if isinstance(who, str) else who
    if n is None:
        return _fail_v((mgr.index.get(who) or {}).get("failing"))
    b = getattr(n, "body", None)
    if b is None:
        return None
    lvl, vital = vital_level(b)
    fl = (n.d.get("failing") if isinstance(getattr(n, "d", None), dict) else None) or \
        (mgr.index.get(getattr(n, "id", None)) or {}).get("failing")
    if lvl >= 1:
        if _fail_v(fl) != vital:
            mark_failing(H, n, vital, (getattr(H, "s", None) or H).clock.t)
        return vital
    if fl:
        if vital_clear(b):
            clear_failing(H, n)
            return None
        return _fail_v(fl)
    return None


def _fail_v(fl):
    if isinstance(fl, dict):
        return fl.get("v") or "failing"
    return fl if isinstance(fl, str) and fl else None


def mark_failing(H, n, vital, now):
    """The floor acted on her body: the flag on her record (n.d) and the index, kept until she is back under clear."""
    old = n.d.get("failing") if isinstance(n.d.get("failing"), dict) else {}
    fl = {"v": vital, "t": round(_f(old.get("t"), now), 1)}
    n.d["failing"] = fl
    sm = _npcs(H).index.get(n.id)
    if sm is not None:
        sm["failing"] = dict(fl)


def clear_failing(H, n):
    """Back under every clear mark: the flag gone from her record (n.d) and the index."""
    n.d.pop("failing", None)
    sm = _npcs(H).index.get(n.id)
    if sm is not None:
        sm.pop("failing", None)


def mend_saved_body(body, secs):
    """A saved body (a record's dict) lying secs clock seconds in a Hush Cradle, as the body model itself would mend there
    (life/body.py Body.tick; fed, the halls' warmth, at rest): open wounds clot shut (blood lost meanwhile), blood comes
    back at 2 % a game hour, dehydration goes at 1/12 a game hour and starvation at 1/60 (fed), the oxygen settles where
    the lungs and the blood send it, the core in the halls' 35.9-37.7 C.  Nothing else of it is touched."""
    secs = max(0.0, _f(secs))
    if not isinstance(body, dict) or secs <= 0:
        return body
    bmax = max(1.0, _f(body.get("blood_max"), 5000.0))
    blood = _f(body.get("blood"), bmax)
    parts = body.get("parts") if isinstance(body.get("parts"), dict) else {}
    left = secs
    t = 0
    while left > 0 and t < 3600:            # (the bleeding: per clock second while any part bleeds - minutes at most)
        bleed = 0.0
        for p in parts.values():
            if isinstance(p, dict) and _f(p.get("bleed")) > 0:
                clot = 0.06 if p.get("dressed") else 0.012
                p["bleed"] = max(0.0, _f(p["bleed"]) * (1 - clot) - 0.05)
                bleed += p["bleed"]
        if bleed <= 0:
            break
        blood = max(0.0, blood - bleed)
        left -= 1.0
        t += 1
    gh = left / GAME_HOUR
    blood = min(bmax, blood + bmax * 0.02 * gh)
    body["blood"] = round(blood, 2)
    body["dehyd"] = round(max(0.0, _f(body.get("dehyd")) - secs / GAME_HOUR / 12.0), 4)
    body["starve"] = round(max(0.0, _f(body.get("starve")) - secs / GAME_HOUR / 60.0), 4)
    body["hunger"] = min(_f(body.get("hunger"), 0.3), FED_MAX)
    body["thirst"] = min(_f(body.get("thirst"), 0.3), FED_MAX)
    lungs = _f((body.get("organs") or {}).get("lungs", 1.0), 1.0)
    body["spo2"] = round(98.0 - (1.0 - lungs) * 30.0 - max(0.0, (1.0 - blood / bmax) - 0.3) * 60.0, 2)
    body["temp"] = round(clamp(_f(body.get("temp"), 37.0), 35.9, 37.7), 2)
    return body


class _SavedBody:
    """A saved body's dict seen as a Body for vital_needs (blood, blood_max, dehyd, starve, spo2, temp)."""
    def __init__(self, d):
        self.d = d if isinstance(d, dict) else {}
        self.blood_max = _f(self.d.get("blood_max"), 5000.0)
        self.blood = _f(self.d.get("blood"), self.blood_max)
        self.dehyd = _f(self.d.get("dehyd"))
        self.starve = _f(self.d.get("starve"))
        self.spo2 = _f(self.d.get("spo2"), 98.0)
        self.temp = _f(self.d.get("temp"), 37.0)

    @property
    def blood_loss(self):
        return 1.0 - self.blood / max(1.0, self.blood_max)


# ---------------------------------------------------------------------- tended: the floor past the device (audit D1(a))
# The floor lets a woman out at a hard mark because her body is failing - and what fails it goes on: a wound, her thirst,
# the cold of a dark deck - while the nearest place of recovery may be two decks away and every Keeper busy.  So the floor
# stays on her where she lies.  n.d["tended"] (the index's mirror: sm["tended"]) is a light record, not a hold: no
# procedure, nothing to open, nobody's leave to ask - she may get up and walk, and anyone may take her out of there.
#
#     {"v": the vital she was let out on, or None (the power gave out, her session's bound: her body was well),
#      "why": how she came out of the device - one of TENDED_OUT, or any other way out while her body was failing,
#      "t": clock time, "hive": id, "dev", "kind": the device she came out of,
#      "to": the place of recovery a Keeper was last sent to take her to (a device id) or None, "ot": when (clock time),
#      "top": {vital: the most it may come to}, only for a vital that was past its hard mark - the guard's own}
#
# While it stands (Devices._tend_body, after each step of her body in the world):
#   * no vital goes past its hard mark - nor, past it already when she was let out, any further - and no step her body can
#     take next reaches a lethal line.  The wounds she came out with are bound, and held shut where another drop would
#     take her past it; a wound somebody gives her after that is theirs, and what it sheds she loses as anyone would;
#   * within the hive's walls she is kept as the halls keep what they hold: her core eased into HALL_BAND, her hunger and
#     thirst eased under FED_MAX (the dehydration then mends as a body mends it) - eased, TEND_WARM and TEND_FEED a game
#     hour, never set.
# And while her body is failing the hive is told to fetch her (_fetch): an order for a Keeper (prio 3, why "failing") to
# the best free place of recovery, said again every TEND_EVERY; out of the world, where nobody sees it, she is there at
# once.  It ends when she is in a place of recovery; once her body is clear, in any device, pen or stand; when she is out
# of the hive's hands, or dead.
TENDED_OUT = ("floor", "power", "bound")     # the ways out that are the hive's own doing: tended, whatever her body
FETCHED_OUT = TENDED_OUT + ("gone", "intake")     # ... the ways out after which the hive sends a Keeper for her while she fails
TEND_EVERY = 30.0             # clock s between two orders for a let-out woman whose body is failing
TEND_STEP = 25.0              # clock s: the longest step of her body reckoned with (200x is 10 a tick, a device's two)
TEND_SHORT = {"blood": 0.02, "water": 0.02, "food": 0.02, "air": 2.0, "cold": 2.0, "heat": 1.5}     # short of lethal
TEND_FEED = 1.0               # hunger and thirst past FED_MAX, a game hour
TEND_WARM = 2.0               # degrees toward the halls' band, a game hour


def _failing_order(o):
    """Is this order a failing woman's, to recovery ("failing", or the Cantor's own "failing:<vital>")?"""
    return str(o.get("why") or "").startswith("failing")


def tended(H, who):
    """The `tended` record (above) of a woman let out of a device and not yet in recovery, or None.  who: an NPC, an id
    or a record dict."""
    mgr = _npcs(H)
    n = mgr.active.get(who) if isinstance(who, str) else who
    d = mgr.index.get(who) if n is None else n if isinstance(n, dict) else getattr(n, "d", None)
    td = (d or {}).get("tended")
    return td if isinstance(td, dict) and isinstance(d.get("taken"), dict) else None


def cell_of(p):
    return (int(math.floor(p[0])), int(math.floor(p[1] + 0.05)), int(math.floor(p[2])))


def body_height(n):
    try:
        return float(n.phen.get("height", 1.7))
    except Exception:
        return 1.7


# ====================================================================== the kind interface
class Kind:
    """A device kind: what it is, where it holds a body, what it does to her and what it makes.  Every hook has a safe
    default; a kind overrides what it needs.  `H` is the HollowManager (session.hollow), `hive` and `dev` the records."""
    kind = "base"
    label = "Hollow device"          # the panel's title
    noun = "the device"              # how people name it in words
    describe = ""                    # one line for the panel: what it is for
    slots = 1
    pose = "frame"                   # the snapshot's hold.k (docs/hollow.md "hold.k kinds and poses")
    free_label = "Unfasten her"      # the panel's and the NPC menu's label for letting her out
    free_s = 2.0                     # seconds a rescuer works at it to free her by hand
    stasis = False                   # the body frozen (no body tick at all: Transport Rack)
    fed = True                       # hunger and thirst held below FED_MAX by the device
    holds = True                     # a device that holds people (False: rest, nexus, skinvat, vine, maw)
    capacity = True                  # its slots count as the hive's stock capacity
    draw = 0.0                       # power drawn per clock second while occupied (0..1 of the hive's power budget)
    warmth = 0.9                     # the body's warmth in it (clothes + the device)
    exertion = 0.08                  # the body's exertion in it (env exertion)
    conscious_floor = 0.0            # consciousness never below this while held (a device that keeps her awake)
    recovery = False                 # a place of recovery (the cradle, the berth): the vital floor sends failing women here,
                                     # and never eases its procedure (that is the care) or lets anyone out of it
    passage = False                  # a way through, not a place to work (the Maw): it takes a failing body too - to send
                                     # her on (its ease), as recovery kinds do; every other kind refuses one ("failing")
    verbs = {"free": "release"}      # every panel verb it may offer -> its class (VERB_CLASSES; "hive": the hive's own,
                                     # never a player's): the framework passes on nothing else (fixtures declare none)
    harsh = {"on": "up"}             # its levers (st keys - and the same keys in an occupant's hold) and the way each is
                                     # harsher for her ("up": a rise, True over False; "down": a fall): no player's verb
                                     # may move one that way - the framework puts it back.  A care verb may raise no st
                                     # value at all but one declared here "down" (a rise that is gentle: open, vented)
    # where the device grips the body, felt through the body's own sense of touch every few seconds while she is held
    # ((part, kind, intensity)): the barbs in her forearms, the resin at her back.  Never an intimate part (body.PARTS):
    # the framework drops any that is.
    touches = ()

    # The kind's KindSpec row (sentient/hollow/kindspec.py, economy_minds.md 4.1): the one place a kind is declared.  The
    # class attributes above are a cache of it - dev_basic.from_spec copies them from the row, and
    # tests/test_hollow_registry.py (R-2) proves every registered kind agrees with its row.
    @property
    def sp(self):
        """The row (None for a kind without one: the base, a test's own)."""
        return KS.SPECS.get(self.kind)

    # -- where --------------------------------------------------------------------------------------------------------
    def body_at(self, dev, slot, n=None):
        """Where the body is held: ([x, y, z], yaw) for slot (n: the person, when known - her height may matter).
        Default: on the slot's own cell when the spec gives one (generator v2's `sc`: [x, y, z, f] a slot, world cells,
        fractional on a ring - the cell's floor centre, facing its f), else upright on the anchor's centre, facing f."""
        sc = dev.get("sc")
        if isinstance(sc, list) and 0 <= slot < len(sc) and _is_xyz(sc[slot]):
            c = sc[slot]
            f = c[3] if len(c) > 3 and isinstance(c[3], (int, float)) else dev.get("f", 0)
            return [c[0] + 0.5, c[1] + 0.0625, c[2] + 0.5], yaw_of(int(f))
        a = dev["a"]
        return [a[0] + 0.5, a[1] + 0.0625, a[2] + 0.5], yaw_of(dev.get("f", 0))

    def st0(self, dev):
        """The state a new device starts with (the tile's st)."""
        return {}

    # -- an active occupant (in the world) --------------------------------------------------------------------------
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        """She has just been put in: set up the kind's fields in ah (n.d["ahold"]) and her body."""

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        """About once a real second for an occupant in the world (dtc clock seconds): the procedure on her body.
        Returns a list of event words for her mind (captive_mind.on_event): e.g. ["gem"], ["faint"], ["dizzy"]."""
        return []

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Her body is failing (the vital floor's soft mark, ah["ease"] names the vital): called instead of tick while it
        lasts - the procedure eased to idle, nothing done to her body.  A kind keeps here only what it must (its own med
        drift, giving back what it holds of her).  Returns event words, as tick does.  Never called for a recovery kind."""
        return []

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        """Back in the world after dtc clock seconds in the background: settle her body to what the device did meanwhile
        (the background ran on sm["med"]; the default copies it to the record's med)."""
        sm = H.s.npcs.index.get(n.id) or {}
        if isinstance(sm.get("med"), dict):
            n.d.setdefault("med", {}).update(sm["med"])

    # -- a background occupant (out of the world) --------------------------------------------------------------------
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        """For an occupant out of the world: what the device does to her over dtc clock seconds, on the index mirror
        (sm["med"]: plasma, bone, hush, strain, hoarse...).  Cheap: no record is read."""

    # -- the device itself --------------------------------------------------------------------------------------------
    def work(self, H, hive, dev, dtc, now):
        """The device's own process over dtc clock seconds (every slot, occupants in the world or not): outputs grow,
        state moves (dev["st"]).  Return True when its shown state changed enough to tell the browsers."""
        return False

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        """She is out (freed, moved, gone): the kind's own leftovers (grown geodes drop, a gland half full spills...).
        Called on every way out, in the world and out of it (n is None then: her record is not loaded)."""

    # -- the hive's own levers (never the player's) --------------------------------------------------------------------
    def restart(self, H, hive, dev, by=None, push=True):
        """The hive starts a stopped device again (a Wright's HollowTend "restart"; the kind's own unseen work passes
        by="hive").  A kind without a restart of its own is never restarted: this default does nothing.  A kind's own
        restart must refuse anyone hive_hand() refuses - the player above all.  True when it was restarted."""
        return False

    # -- the panel ----------------------------------------------------------------------------------------------------
    def actions(self, H, hive, dev, viewer):
        """Extra panel actions [{"a", "label", "slot", "enabled", "why"}] beyond 'free' (which every holding kind has)."""
        return []

    def act(self, H, hive, dev, a, slot, by, conn):
        """A panel action other than 'free' (slot: the occupant's, or None for a device-level verb): True when handled.
        Only a declared player's verb the panel offered gets here, and whatever it does that is harsher is put back
        (Devices._act_kept: switched on, a lever of `harsh` moved its harsh way, someone put in, a body made worse)."""
        return False

    def fields(self, H, hive, dev):
        """Cosmetic settings [{"k", "type", "label", "value", "min", "max", "step"}] (validated by clean_cfg)."""
        return []

    def clean_cfg(self, raw, cur):
        """The kind's cosmetic settings cleaned (unknown keys dropped, values clamped)."""
        out = dict(cur or {})
        for f in self.fields(None, None, {"cfg": cur or {}}):
            k = f["k"]
            if k not in (raw or {}):
                continue
            v = raw[k]
            if f["type"] == "range":
                try:
                    v = float(v)
                except (TypeError, ValueError):
                    continue
                if v != v:
                    continue
                out[k] = round(clamp(v, f.get("min", 0.0), f.get("max", 1.0)), 3)
            elif f["type"] == "check":
                out[k] = bool(v)
            elif f["type"] == "color":
                if isinstance(v, str) and len(v) == 7 and v[0] == "#" and all(c in "0123456789abcdefABCDEF" for c in v[1:]):
                    out[k] = v.lower()
        return out

    def vitals(self, H, dev, slot, n, sm):
        """Extra panel vitals for an occupant ({} default; n is the NPC in the world, else None and sm the mirror)."""
        return {}

    def snap(self, H, dev, slot, n, ah):
        """Extra fields of the snapshot's `hold` for this kind (merged over the defaults)."""
        return {}

    # -- the panel v2 (CONTROLS 2-3 and 6.1): its table, and the hooks the engine and the framework read --------------
    # Every hook has a safe default.  Not given a default here, on purpose (the engine's own checks need to know whether
    # a kind has them): safe_circuit (default: the device empty - a break, or a release step, that needs a safe circuit
    # is judged by it), scale_session (a scale_session dial needs the kind's own), pins (a pins lock reads the original
    # rows), and do_<verb> (each verb's effect).
    controls = None                  # its panel table (panel.Controls), compiled by register(); None: the legacy adapter
                                     # builds one from its v1 hooks (actions, vitals, st, fields: CONTROLS 2.16)
    procedure = ()                   # (derived from the table: the sources whose truth means its procedure acts on her)

    def exposure(self, H, hive, dev, slot, n, sm):
        """What the device will do to the woman in slot over her horizon (CONTROLS 3.4: up to her projected exit, at most
        a game day; closed form, no randomness, no record loads): {component: amount >= 0} of panel_math.EXPOSURE.  The
        panel adds held_s and held_after.  Default {}: a kind with a procedure says what it does (its table's exposure
        names the components; compile_controls refuses a procedure without them)."""
        return {}

    def session_s(self, H, hive, dev, slot, med):
        """The planned length of a session in this device (integration F-1), clock seconds, or None (no session clock: a
        kind that only holds or mends).  Default: its row's session (row_session_s: cap_h game hours, a shift's 8); a
        volume-capped draw converts its cap at the hive's rate here (the frame's 800 ml)."""
        return row_session_s(self.kind, hive)

    def give_back(self, H, hive, dev, slot, nid, n):
        """The RX rule (integration F-2, CONTROLS 3.7): before she is out - on every way out but death - return to her
        everything the device holds of her body (a gland's blood, a bowl, a circuit): in the world onto her body (n),
        out of it onto her blood clock (n None).  Returns the ml given back (0: nothing held).  Called once more by an
        override's emergency stop: what was given back is no longer held (a kind keeps no store to give twice)."""
        return 0.0

    def emergency(self, H, hive, dev, slot):
        """The override's fast safe stop (CONTROLS 3.7): every step's effect at once, in a safe order (stop, return,
        withdraw, open - as a power loss does).  Default: what the device holds of her given back (give_back), then
        nothing (the framework frees her next)."""
        D = getattr(H, "devices", None)
        if D is not None and hasattr(D, "give_back"):
            D.give_back(hive, dev, slot, "override")

    def vals(self, H, hive, dev, slot, n, sm):
        """The kind's own panel values ({key: value}: the fn: sources and the predicates' view).  Default {}."""
        return {}

    def find(self, H, hive, dev, q, by, page):
        """A census kind's own find (CONTROLS 2.11): [row dicts] or None - the hive's census (the default)."""
        return None

    def retune(self, H, hive, dev, by):
        """The hive's service puts its dials back to the hive's setting (declared "hive", never a player's: refuses
        anyone hive_hand refuses).  True if any moved."""
        return PANEL.retune(H, hive, dev, by)

    def exit_t(self, H, hive, dev, slot, n, sm):
        """A goal session's projected finish (audit F4: the clock time it will end at the hive's rate), or None - the
        panel measures her exposure up to the sooner of it and her session's end."""
        return None

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        """Her session's end on the clock (integration F-1), once, as the framework eases her - in the world (n) and out
        of it (n None; sm her index mirror).  Audit F4: a goal session eased before its goal counts as complete for
        scheduling - a goal kind marks its goal met here (what it took so far is all the hive learns: less confidence,
        as F-10), so the hive moves her on and never runs the procedure on her again for the part not done.  Never a
        harm: the framework holds her body to its mark round it.  Default: nothing."""
        return None

    def lamp(self, H, hive, dev):
        """The header lamp's state word (panel_text.STATES: run, idle, eased, halted, jammed, fault, broken ...), or
        None: the framework's reading of the record."""
        return None


# ====================================================================== the one action a held person runs
@A.register
class Held(A.Action):
    """Held in a Hollow device: the body is the device's - this is what she does inside it, mode by mode
    (captive_mind.step).  It never moves the body; it ends only when she is let go."""
    name = "hollow_held"
    label = "held in a machine"
    group = "safety"
    interruptible = False
    ahold_ok = True

    def start(self, npc, ctx):
        if not npc.d.get("ahold"):
            return False
        npc.vel = [0.0, 0.0, 0.0]
        npc.sitting = None
        npc.sleeping = False
        npc.pose = "hold"
        npc.anim = "idle"
        self.first = bool(self.kw.get("first"))
        return True

    def step(self, npc, ctx, dt):
        if not npc.d.get("ahold"):
            return "done"
        self.t += dt
        H = getattr(getattr(ctx, "s", None), "hollow", None)
        if H is not None:
            try:
                H.devices.step_action(npc, self, dt)
            except Exception:
                errors.report("a Hollow device: the held action", who=npc.id)
        return "run"

    def stop(self, npc, ctx):
        super().stop(npc, ctx)
        if npc.d.get("ahold"):
            npc.pose = "hold"


# ====================================================================== the devices of all hives
class Devices:
    """Every device of every hive: lookups, occupancy, the held update, tiles, panels and the background."""

    def __init__(self, H):
        self.H = H
        self.s = H.s
        self.where = {}             # dev id -> hive id
        self.by_cell = {}           # (x, y, z) anchor -> dev id
        self.by_chunk = {}          # (cx, cz) -> [dev ids]
        self.panels = {}            # id(conn) -> [conn, (x, y, z)]
        self.dirty = set()          # dev ids whose state waits to be pushed
        self.pushed = {}            # dev id -> real time of the last push
        self.held = set()           # ids of the people in the world held in a device
        self.tended = set()         # ids of the women let out of one and not yet in recovery (their records': "tended")
        self._out = {}              # the captives out of the world at the last _round: nid -> the index's med record of one
        #                             no device holds (None: held - her kind settles it), read again as she comes back
        self._caps = set()          # every hive's captives at the last _round
        self._mender = {}           # hive id -> (clock time, has it a Mending Arbour at work): mends()
        self._round_t = None        # the clock time of the last _round
        self.offers = {}            # id(conn) -> ((x, y, z) of the panel's anchor, {(verb, place)} it offered, enabled)
        self.by_console = {}        # (x, y, z) console cell -> dev id (hive["consoles"]: N-4, G-15)
        # runtime only, never saved (integration F-14): the panel engine's (sent, holding, traces, logs, lockrt) and the
        # social lines heard at a device (say: dev id -> the last 8 {t, name, key}, G-9)
        self.sent = {}
        self.holding = {}
        self.traces = {}
        self.logs = {}
        self.lockrt = {}
        self.say = {}
        self._t1 = -1e9
        self._cm = None
        session = H.s
        session.chunk_hooks.append(self._on_chunk)

    # ------------------------------------------------------------------ small helpers
    def _tt(self):
        return self.s.tick_n * 0.05

    def _now(self):
        return self.s.clock.t

    @property
    def CM(self):
        """captive_mind, imported late (it imports this module) - looked up on every use, never kept on the instance: a
        module is not state, and the game must stay deep-copyable and picklable after any release (audit 3.4; the
        stand-in twins clone the whole game).  _cm: a stand-in's own mind module, if one was set."""
        if self._cm is not None:
            return self._cm
        from . import captive_mind
        return captive_mind

    def index_hive(self, hive):
        """(Re)build the lookups for one hive's devices - each record made whole first (heal_device: a save may hold
        anything), one nothing can be made of left out, and said once."""
        hid = hive["id"]
        if not isinstance(hive.get("devices"), dict):
            hive["devices"] = {}
        for did in [d for d, dev in hive["devices"].items() if not heal_device(d, dev)]:
            hive["devices"].pop(did)
            errors.note(("hollow-junk-device", did), "[hollow] a saved device nothing can be made of was left out: %s" % did)
        index = getattr(getattr(self.s, "npcs", None), "index", None) or {}
        for nid in [o for dev in hive["devices"].values() for o in dev["occ"] if o]:
            sm = index.get(nid)                             # (and what the index knows of whom they hold)
            if isinstance(sm, dict):
                if "taken" in sm and not isinstance(sm["taken"], dict):
                    sm.pop("taken")
                if "med" in sm:
                    sm["med"] = heal_med(sm["med"])
        for did in [d for d, h in self.where.items() if h == hid]:
            self.where.pop(did, None)
        self.by_cell = {c: d for c, d in self.by_cell.items() if self.where.get(d) is not None}
        for dev in (hive.get("devices") or {}).values():
            if own_looks(dev):
                self.touch(dev)                             # (an older save's machine: its own colours, shown)
            self.where[dev["id"]] = hid
            self.by_cell[tuple(dev["a"])] = dev["id"]
        by = {}
        for c, did in self.by_cell.items():
            by.setdefault((c[0] >> 4, c[2] >> 4), []).append(did)
        self.by_chunk = by
        self.by_console = {c: d for c, d in self.by_console.items() if self.where.get(d) is not None}
        self.by_console.update(self._consoles(hive))

    def _consoles(self, hive):
        """hive["consoles"] as {(x, y, z): dev id} (integration G-15: "x,y,z" -> the device's id; a plan's list of
        {"cell", "dev"} and a local id "kind:n" are read too)."""
        out = {}
        devs = hive.get("devices") or {}
        raw = hive.get("consoles")
        raw = raw if isinstance(raw, (dict, list, tuple)) else ()
        items = raw.items() if isinstance(raw, dict) else ((e.get("cell"), e.get("dev")) for e in raw if isinstance(e, dict))
        for cell, did in items:
            try:
                c = tuple(int(v) for v in (cell.split(",") if isinstance(cell, str) else cell))
            except (TypeError, ValueError, AttributeError):
                continue
            if len(c) != 3 or not isinstance(did, str):
                continue
            if did not in devs and "%s:%s" % (hive["id"], did) in devs:
                did = "%s:%s" % (hive["id"], did)
            if did in devs:
                out[c] = did
        return out

    def forget_hive(self, hid):
        for did in [d for d, h in self.where.items() if h == hid]:
            self.where.pop(did, None)
        self.by_cell = {c: d for c, d in self.by_cell.items() if d in self.where}
        self.by_console = {c: d for c, d in self.by_console.items() if d in self.where}
        by = {}
        for c, did in self.by_cell.items():
            by.setdefault((c[0] >> 4, c[2] >> 4), []).append(did)
        self.by_chunk = by

    def get(self, dev_id):
        """(hive, dev) for a device id, or (None, None)."""
        hid = self.where.get(dev_id)
        hive = self.H.hives.get(hid) if hid else None
        if hive is None:
            return None, None
        dev = (hive.get("devices") or {}).get(dev_id)
        return (hive, dev) if dev is not None else (None, None)

    def at(self, cell):
        """(hive, dev) of the device at cell: its anchor (or the anchor just below it: a click on its top), one of its
        consoles (hive["consoles"], N-4), or any cell whose tile names it ({"type": "hpart", "dev": id}: a seat, a bed
        back, a console socket)."""
        try:
            c = tuple(int(v) for v in cell)
        except (TypeError, ValueError):
            return None, None
        if len(c) != 3:
            return None, None
        did = self.by_cell.get(c) or self.by_cell.get((c[0], c[1] - 1, c[2])) or self.by_console.get(c)
        if not did:
            w = getattr(self.s, "world", None)
            try:
                t = w.get_tile(c[0], c[1], c[2]) if w is not None and hasattr(w, "get_tile") else None
            except Exception:
                t = None
            if isinstance(t, dict) and t.get("type") == "hpart" and isinstance(t.get("dev"), str) and t["dev"] in self.where:
                did = t["dev"]
        return self.get(did) if did else (None, None)

    def devices_of(self, hive, kind=None, room=None):
        out = []
        for dev in (hive.get("devices") or {}).values():
            if kind is not None and dev["kind"] != kind:
                continue
            if room is not None and dev.get("room") != room:
                continue
            out.append(dev)
        return out

    def free_slot(self, dev, nid=None):
        """The first free slot of a device for `nid` (or for anyone), else None.  A slot a pending move has reserved for
        a woman out of the world (background 9.3: dev["res"][slot] = her id - the move keeps its slot until it lands at
        its ETA) is no other hand's: not the Cantor's, a crown's walk, the vital floor's nor a put's; one reserved for
        `nid` herself is hers first.  A reservation for a woman in the world (an order a Keeper carries out) holds
        nobody back, as before - the Keeper bringing her finds the place by `nid`, a place in the world goes to whoever
        brings someone first, and _put refuses a taken one.  A place its kind keeps for somebody else (slot_ok) is not
        free for her."""
        occ = dev.get("occ") or ()
        res = dev.get("res") if isinstance(dev.get("res"), list) else ()
        active = self.s.npcs.active
        first = None
        for i, o in enumerate(occ):
            if o:
                continue
            r = res[i] if i < len(res) else None
            if r is not None and nid is not None and r == nid:
                return i
            if isinstance(r, str) and r not in active:
                continue                            # (a pending move's place out of the world)
            if first is None and slot_ok(self.get(dev.get("id"))[0], dev, i, self.s.npcs.index.get(nid) if nid else None):
                first = i
        return first

    def occupants(self, dev):
        return [(i, o) for i, o in enumerate(dev.get("occ") or ()) if o]

    def capacity(self, hive):
        n = 0
        for dev in (hive.get("devices") or {}).values():
            k = KINDS.get(dev["kind"])
            if k is not None and k.holds and k.capacity:
                n += int(dev.get("slots", 1))
        return n

    def held_count(self, hive):
        return sum(1 for dev in (hive.get("devices") or {}).values() for o in dev.get("occ") or () if o)

    # ------------------------------------------------------------------ new devices
    def make(self, hive, spec, to_world, rot):
        """A device record from a blueprint entry (hive_gen "devices" or generator v2's spec: local coordinates) - world
        coordinates, slots and where each slot holds a body; a v2 spec's points, slot cells, boxes and the rest moved to
        the world as the anchor is (layout.md 8.1: SPEC_*), its deck, hall and variant kept; the static geometry the tile
        carries (g: integration 3.8) and the records the framework keeps (looks a slot; the kind's private process, the
        dials, the lock epochs and the sabotage records: integration F-14)."""
        k = KINDS.get(spec["kind"])
        x, y, z = to_world(*spec["a"])
        f = (int(spec.get("f", 0)) + rot) & 3
        st = spec.get("stand")
        stand = list(to_world(*st)) if st else [x, y, z]
        did = "%s:%s" % (hive["id"], spec.get("id") or "%s:%d,%d,%d" % (spec["kind"], x, y, z))
        slots = int(spec.get("slots", k.slots if k else 1))
        dev = {"id": did, "kind": spec["kind"], "a": [x, y, z], "f": f, "stand": stand, "room": spec.get("room"),
               "slots": slots, "occ": [None] * slots, "cfg": {}, "st": {}, "on": True, "v": 1, "out": 0,
               "t": round(self._now(), 1)}
        self._spec_v2(dev, spec, to_world, rot)
        dev.update({"proc": {}, "p": {}, "locks": {}, "sab": {}, "looks": [None] * slots})
        if k is not None:
            dev["st"] = k.st0(dev)
            dev["body"] = slot_bodies(k, dev)
        dev["g"] = self.geometry(hive, dev)
        if own_looks(dev):
            dev["v"] = 2                            # (newer than the tile its stamp laid, which has no colours: _on_chunk)
        return dev

    @staticmethod
    def _spec_v2(dev, spec, to_world, rot):
        """A spec v2's own fields on the record, in the world (layout.md 8.1): cells as the anchor is moved, slot cells
        with their facings turned, boxes re-normalised, the half-cell points (SPEC_POINT) as points; the rest copied."""
        def cell(c):
            w = to_world(c[0], c[1], c[2])
            return [_r3(w[0]), _r3(w[1]), _r3(w[2])]

        def point(c):
            w = to_world(c[0] - 0.5, c[1], c[2] - 0.5)
            return [_r3(w[0] + 0.5), _r3(w[1]), _r3(w[2] + 0.5)] + [c[3] for _ in (0,) if len(c) > 3]
        for key in SPEC_KEEP:
            if key in spec:
                dev[key] = copy.deepcopy(spec[key])
        if dev.get("hall") is None and spec.get("room") is not None and "deck" in spec:
            dev["hall"] = spec.get("room")
        for key in SPEC_CELL:
            v = spec.get(key)
            if _is_xyz(v):
                dev[key] = cell(v)
            elif v is not None:
                dev[key] = copy.deepcopy(v)            # (a station's name: kept as it is)
        for key in SPEC_CELLS:
            v = spec.get(key)
            if isinstance(v, (list, tuple)) and v and all(_is_xyz(c) for c in v):
                dev[key] = [cell(c) for c in v]
        for key in SPEC_POINT:
            v = spec.get(key)
            if _is_xyz(v):
                dev[key] = point(v)
        for key in SPEC_MAP:
            v = spec.get(key)
            if isinstance(v, dict):
                dev[key] = {str(n): cell(c) for n, c in v.items() if _is_xyz(c)}
        sc = spec.get("sc")
        if isinstance(sc, (list, tuple)) and sc and all(_is_xyz(c) for c in sc):
            dev["sc"] = [cell(c) + [(int(c[3]) + rot) & 3 if len(c) > 3 and isinstance(c[3], (int, float)) else
                                    int(dev.get("f", 0))] for c in sc]
        fp = spec.get("fp")
        if isinstance(fp, (list, tuple)) and len(fp) == 6:
            p0, p1 = cell(fp[:3]), cell(fp[3:])
            dev["fp"] = [min(p0[0], p1[0]), min(p0[1], p1[1]), min(p0[2], p1[2]),
                         max(p0[0], p1[0]), max(p0[1], p1[1]), max(p0[2], p1[2])]

    # ------------------------------------------------------------------ the tile's static geometry (integration 3.8)
    def geometry(self, hive, dev):
        """The tile's static g: sc - every slot's body frame (the server's body_at, as dev["body"] keeps it) minus the
        anchor cell's floor centre, [dx, dy, dz, yaw]; ax - the model's origin from that centre (the spec's hub, gut,
        spire or wheel centre, else the centroid of sc for a kind of many places); var; and CLIENT I-3's fields: the
        censer's h (hang - a), the carillon's c (peal - a), the lung's land and R (RL: layout.md 4.2), the heart's win
        (its console's facing), the spark's sp, the palate's seg (and chute: tile()), the lavage's len (its path's
        cells).  Metres, world axes."""
        a = dev.get("a") or [0, 0, 0]
        ox, oy, oz = a[0] + 0.5, a[1], a[2] + 0.5
        g = {}
        body = dev.get("body") or []
        if body:
            g["sc"] = [[_r3(b[0] - ox), _r3(b[1] - oy), _r3(b[2] - oz), round(float(b[3]), 4)] for b in body
                       if isinstance(b, (list, tuple)) and len(b) >= 4]
        org = None
        for key in ("hub", "gut", "spire"):
            v = dev.get(key)
            if _is_xyz(v):
                org = [v[0] + 0.5, v[1], v[2] + 0.5]
                break
        if org is None and _is_xyz(dev.get("wheel")):
            org = list(dev["wheel"][:3])
        if org is not None:
            g["ax"] = [_r3(org[0] - ox), _r3(org[1] - oy), _r3(org[2] - oz)]
        elif len(g.get("sc") or ()) > 1:
            n = float(len(g["sc"]))
            g["ax"] = [_r3(sum(e[i] for e in g["sc"]) / n) for i in range(3)]
        if "var" in dev:
            g["var"] = dev["var"]
        kind = dev.get("kind")
        if kind == "censer" and _is_xyz(dev.get("hang")):
            g["h"] = [_r3(dev["hang"][i] - a[i]) for i in range(3)]
        elif kind == "carillon" and _is_xyz(dev.get("peal")):
            g["c"] = [_r3(dev["peal"][i] - a[i]) for i in range(3)]
        elif kind == "lung":
            g["land"] = 0
            g["R"] = 6.1 if (hive or {}).get("size") == "small" else 7.75
        elif kind == "inmost":
            g["win"] = int(dev.get("f", 0)) & 3
        elif kind == "ignition" and isinstance(dev.get("sp"), (int, float)):
            g["sp"] = dev["sp"]
        elif kind == "palate" and isinstance(dev.get("var"), int):
            g["seg"] = dev["var"]
        elif kind == "lavage" and isinstance(dev.get("path"), list):
            g["len"] = len(dev["path"])
        return g

    # ------------------------------------------------------------------ the tile and the browsers
    def tile(self, hive, dev):
        """The device's tile as the world's chunk keeps it (what chunk payloads and block edits carry: chunk.hdev_tile's
        fields): {type, kind, dev, v, f, occ (<= 16 places), pw (the device's deck bank - economy.power_at, F-7: the
        surface reads deck 1's - or 0 while it is off), st (its published state: the row's st keys and the generic ones
        - a private key an older record left there is not shown - with fault and broken from the record, N-7), cfg}.
        state() adds lk and g (integration 3.8); every tile carries them once chunk.hdev_tile copies them (TILE_V2)."""
        t = self.state(hive, dev)
        if not TILE_V2:
            t.pop("lk", None)
            t.pop("g", None)
        return t

    def state(self, hive, dev):
        """The whole tile v2 (integration 3.8): tile()'s fields plus lk (a look a place, G-1: null for a free place - a
        look a bare write left on one is cleared here) and g (the static geometry: sc, ax, var and CLIENT I-3's
        fields)."""
        on = dev.get("on", True)
        try:
            pw = round(clamp(_eco().power_at(hive, dev)), 2) if on else 0.0
        except Exception:
            pw = round(clamp(_num((hive or {}).get("power", 1.0), 1.0)), 2) if on else 0.0
        if hive is not None and (dev.get("st") or {}).get("clue") is None:
            try:
                PANEL.ensure_clues(self.H, hive, dev)        # (a lock's clue is cut into the device, its panel ever opened or not)
            except Exception:
                errors.report("a Hollow device: its locks' clues", who=dev.get("id"))
        st = published(dev)
        if dev.get("fault"):
            st["fault"] = 1
        if dev.get("broken"):
            st["broken"] = 1
        occ = list(dev.get("occ") or [])[:OCC_MAX]
        lk = dev.get("looks") if isinstance(dev.get("looks"), list) else []
        idx = getattr(getattr(self.s, "npcs", None), "index", None) or {}
        for i, nid in enumerate(occ):
            has = i < len(lk) and isinstance(lk[i], str)
            if nid and not has:
                hl = (idx.get(nid) or {}).get("hl")
                if isinstance(hl, str) and LOOK_RE.match(hl):
                    self._look_slot(dev, i, hl)              # (a place filled where no look was written: the cache)
                    lk = dev["looks"]
            elif not nid and has:
                lk[i] = None                                 # (a place freed by a bare write: nobody's look on it)
        g = dev.get("g")
        if not isinstance(g, dict):
            g = self.geometry(hive, dev)
        if dev.get("kind") == "palate":
            g = dict(g, chute=self._chute(hive, dev))
        return {"type": "hdev", "kind": dev["kind"], "dev": dev["id"], "v": int(dev.get("v", 1)), "f": int(dev.get("f", 0)),
                "occ": occ, "pw": pw, "st": st, "cfg": dict(dev.get("cfg") or {}),
                "lk": [lk[i] if occ[i] and i < len(lk) and isinstance(lk[i], str) else None for i in range(len(occ))],
                "g": g}

    @staticmethod
    def _chute(hive, dev):
        """1 on the palate fold nearest its gut annex (CLIENT I-3: the chute drops there), else 0."""
        gut = dev.get("gut")
        if not _is_xyz(gut):
            return 0
        folds = [d for d in ((hive or {}).get("devices") or {}).values() if d.get("kind") == "palate" and d.get("a")]

        def far(d):
            return (d["a"][0] - gut[0]) ** 2 + (d["a"][2] - gut[2]) ** 2
        best = min(folds, key=lambda d: (far(d), d.get("id", ""))) if folds else dev
        return 1 if best.get("id") == dev.get("id") else 0

    def touch(self, dev, now=False):
        """The device's shown state changed: tell the browsers (now, or within PUSH_MIN)."""
        dev["v"] = int(dev.get("v", 1)) + 1
        if now:
            self.push(dev["id"])
        else:
            self.dirty.add(dev["id"])

    def push(self, dev_id):
        """The device's state to the browsers now: its tile (hdev_state) where its chunk is loaded, and every panel open
        on it updated in place (panel.on_push: the changed values, never the whole panel again - CONTROLS 2.6)."""
        hive, dev = self.get(dev_id)
        if dev is None:
            return
        self.dirty.discard(dev_id)
        self.pushed[dev_id] = self._tt()
        a = dev["a"]
        w = self.s.world
        bid = B.HOLLOW_DEVICE.get(dev["kind"])
        t = self.tile(hive, dev)
        if bid is not None and w.get(a[0], a[1], a[2]) == bid:
            w.update_tile(a[0], a[1], a[2], t, notify=False)
            self.s.app.broadcast({"t": "hdev_state", "pos": list(a), "tile": t})
        # (its chunk not loaded - the tile is set when it arrives - or the device gone: no tile; an open panel follows
        #  the record either way, and the engine closes one whose device is gone)
        if self.panels:
            try:
                PANEL.on_push(self, dev)
            except Exception:
                errors.report("a Hollow device panel: a push", who=dev.get("id"))

    def send_states(self, conn, r=None):
        """A browser joining (or joining again after a dropped connection, its chunks kept): every device near the player
        as its record is now (hdev_state) - the pushes it missed meanwhile, and anything newer than a payload it fetched.
        Only devices whose anchor is loaded here (the others come with their chunks).  Returns how many were sent."""
        p = self.s.player
        if r is None:
            r = max(80.0, (float(getattr(self.s, "view_distance", 7) or 7) + 1.0) * 16.0)
        w = self.s.world
        k = 0
        for did in list(self.where):
            hive, dev = self.get(did)
            if dev is None:
                continue
            a = dev["a"]
            if (a[0] + 0.5 - p.pos[0]) ** 2 + (a[2] + 0.5 - p.pos[2]) ** 2 > r * r:
                continue
            bid = B.HOLLOW_DEVICE.get(dev["kind"])
            if bid is None or w.get(a[0], a[1], a[2]) != bid:
                continue
            self.s.send(conn, {"t": "hdev_state", "pos": list(a), "tile": self.tile(hive, dev)})
            k += 1
        return k

    def _on_chunk(self, ch):
        """A chunk arrived (game thread): the device tiles in it shown as their records say."""
        for did in self.by_chunk.get((ch.cx, ch.cz), ()):
            hive, dev = self.get(did)
            if dev is None:
                continue
            a = dev["a"]
            try:
                t = ch.get_tile(a[0] & 15, a[1], a[2] & 15) if hasattr(ch, "get_tile") else ch.tiles.get(((((a[0] & 15) << 4) | (a[2] & 15)) * CHUNK_H) + a[1])
            except Exception:
                t = None
            if not t or t.get("type") != "hdev" or int(t.get("v", 0)) != int(dev.get("v", 1)) or \
                    list(t.get("occ") or []) != list(dev["occ"])[:OCC_MAX]:
                self.push(did)

    # ------------------------------------------------------------------ the looks a place (integration G-1)
    @staticmethod
    def _look_slot(dev, slot, look):
        """dev["looks"][slot] = her look (a valid look string) or None (made on the first write: an older record)."""
        n = len(dev.get("occ") or ())
        lk = dev.get("looks")
        if not isinstance(lk, list):
            lk = dev["looks"] = [None] * n
        while len(lk) < n:
            lk.append(None)
        if isinstance(slot, int) and 0 <= slot < len(lk):
            lk[slot] = look if isinstance(look, str) and LOOK_RE.match(look) else None

    def _look_live(self, n):
        """Her look from her live appearance, cached in her index mirror (sm["hl"]) for her puts out of the world."""
        look = look_of(n)
        sm = self.s.npcs.index.get(getattr(n, "id", None))
        if isinstance(sm, dict) and look:
            sm["hl"] = look
        return look

    @staticmethod
    def _look_rec(sm, rec):
        """Her look out of the world: the index's cache (sm["hl"]: no record read), else made once from the record the
        put loads anyway, and cached."""
        look = sm.get("hl") if isinstance(sm, dict) else None
        if isinstance(look, str) and LOOK_RE.match(look):
            return look
        look = look_of(rec) if isinstance(rec, dict) else None
        if look and isinstance(sm, dict):
            sm["hl"] = look
        return look

    # ------------------------------------------------------------------ putting someone in
    REFUSALS = {"not an adult woman": "The device takes adult women only.",
                "not one it takes": "It won't take her.",
                "failing": "Her body is failing: only a place of recovery would take her.",
                "full": "It has no free place for her.",
                "taken": "Somebody else holds that place.",
                "held elsewhere": "She's held elsewhere.",
                "drawn today": "She was drawn within the day: it will not take her before tomorrow.",
                "hurt": "A bone of hers is broken: no work for her until it holds.",
                "dead": "Nobody in that capsule any more.",
                "it holds nobody": "It holds nobody.",
                "no such device": "There's no device there.",
                "error": "It wouldn't take her - try again."}

    def place_from_capsule(self, conn, cell, nid=None):
        """J at one of the Hollow's devices with a capsule chosen (Session._m_capsule op "hdev", creative only):
        that person into a free place in it - or a notice saying why not, the person staying in the canister.
        The caller sends the canister after.  Past the checks this is the framework's own door (put_record)."""
        try:
            return self._place_from_capsule(conn, cell, nid)
        except Exception:
            errors.report("putting someone into a Hollow device")
            return None

    def _place_from_capsule(self, conn, cell, nid):
        p = self.s.player
        mgr = self.s.npcs
        hive, dev = self.at(cell)
        if dev is None:
            return self._notify(conn, "There's no device there.")
        k = KINDS.get(dev["kind"])
        if k is None or not k.holds:
            return self._notify(conn, "It holds nobody.")
        a = dev["a"]
        if math.dist((a[0] + 0.5, a[1] + 0.5, a[2] + 0.5), p.pos) > USE_R + 1.0:
            return self._notify(conn, "Step closer to it.")
        if not p.capsules:
            return self._notify(conn, "Your canister is empty: catch someone with J first.")
        entry = next((c for c in p.capsules if c.get("id") == nid), None) if nid else None
        entry = entry or p.capsules[-1]
        sm = mgr.index.get(entry.get("id"))
        if sm is None or not sm.get("alive"):
            if entry in p.capsules:
                p.capsules.remove(entry)                  # that entry, not the last one
            return self._notify(conn, "Nobody in that capsule any more.")
        if not target_ok(sm.get("sex"), sm.get("age")):
            return self._notify(conn, "The device takes adult women only.")
        if not takeable_id(mgr, entry["id"]):
            return self._notify(conn, self.REFUSALS["not one it takes"])
        if not (getattr(k, "recovery", False) or getattr(k, "passage", False)) and failing(self.H, entry["id"]):
            return self._notify(conn, "Her body is failing: only a place of recovery would take her.")
        slot = self.free_slot(dev, entry["id"])
        if slot is None:
            return self._notify(conn, "It has no free place for her.")
        # out of the canister and into the world first (as the Display Stand's field does), the framework's door
        # taking her from there: never in the world and the canister both, and a refusal before the world has her
        # never empties the canister
        sm["state"] = "background"
        n = mgr.activate(entry["id"], at=[a[0] + 0.5, a[1], a[2] + 0.5])
        if n is None:
            sm["state"] = "capsule"
            return self._notify(conn, "Couldn't bring them out here - try again.")
        if entry in p.capsules:
            p.capsules.remove(entry)                      # in the world now: out of the canister at once
        n.d.pop("capsule", None)                          # the framework's door reads it as "held elsewhere" (as _take does)
        why = self.put(n, dev["id"], slot, by=p.id, how="capsule")
        if why:
            return self._notify(conn, self.REFUSALS.get(why, "It wouldn't take her - try again."))
        self._notify(conn, "%s is in %s." % (n.d.get("first", n.name), k.noun), "system")
        return n

    def _notify(self, conn, text, kind="info"):
        self.s.send(conn, {"t": "notify", "kind": kind, "text": text})

    def put(self, n, dev_id, slot=None, by=None, how="keeper", quiet=False, end_t=None):
        """Put a person who is in the world into a device (slot, or the first free one).  Returns None on success or a
        refusal (a short reason).  Moving someone from another device goes through transfer().  Her session's clock
        starts (integration F-1: ah["end_t"], mirrored on the index's taken; end_t: an end she keeps from a re-assignment,
        never exceeded)."""
        try:
            if not n.d.get("ahold") and target_ok(n.sex, n.age, n.alive) and not takeable(n):
                return "not one it takes"          # (one no device holds yet; a transfer never asks: it must not strand her)
            return self._put(n, dev_id, slot, by, how, quiet, end_t)
        except Exception:
            errors.report("a Hollow device: putting someone in", who=getattr(n, "id", None))
            return "error"

    def _refuse(self, n, hive, dev, slot):
        if hive is None or dev is None:
            return "no such device"
        k = KINDS.get(dev["kind"])
        if k is None or not k.holds:
            return "it holds nobody"
        if not n.alive:
            return "dead"
        if not target_ok(n.sex, n.age):
            return "not an adult woman"            # docs/hollow.md, hard rules
        if n.d.get("display") or n.d.get("capsule") or n.state == "capsule":
            return "held elsewhere"
        if not (getattr(k, "recovery", False) or getattr(k, "passage", False)) and failing(self.H, n):
            return "failing"                        # (her body is failing: recovery or a pen, never a working device)
        if gen_of(hive) >= 2 and KS.drawn_today(dev["kind"], n.d.get("med"), self._now()):
            return "drawn today"                    # (one draw a game day, whichever machine drew last: audit D6)
        if gen_of(hive) >= 2 and KS.labour(dev["kind"], 2) and broken(n.d.get("med"), n):
            return "hurt"                           # (no labour on a broken bone: "what labour breaks")
        if slot is None or not (0 <= slot < len(dev["occ"])):
            return "full"
        if dev["occ"][slot] and dev["occ"][slot] != n.id:
            return "taken"
        return None

    def _put(self, n, dev_id, slot, by, how, quiet, end_t=None):
        mgr = self.s.npcs
        hive, dev = self.get(dev_id)
        if dev is not None and slot is None:
            slot = self.free_slot(dev, n.id)
        self._back(n)                               # (just come into the world: her med record as the index kept it)
        why = self._refuse(n, hive, dev, slot)
        if why:
            return why
        if n.d.get("ahold"):
            return self.transfer(n, dev_id, slot, by, end_t=end_t)
        if gen_of(hive) >= 2 and isinstance(n.d.get("med"), dict):
            bones(n, n.d["med"])                    # (... and her broken bones, before the kind looks at her)
        k = KINDS[dev["kind"]]
        now = self._now()
        self.H.unhook(n, keep_crown=dev["kind"] in CROWNED)      # off a tether, out of a ship's beam
        br = mgr.brains.get(n.id)
        if br is not None and br.current is not None:
            br.finish(mgr, interrupted=True)        # first: an Eat puts its food back in her pocket before the strip
        self.H.strip(n, by, why="device")           # every item she still carries (the reflex: never her clothes)
        p, yaw = self._slot_pos(k, dev, slot, n)
        ah = {"dev": dev_id, "kind": dev["kind"], "slot": int(slot), "by": by, "hive": hive["id"], "t": round(now, 1),
              "last": round(now, 1), "how": how, "at": [round(v, 3) for v in p], "yaw": round(yaw, 4), "m": "enter"}
        e = end_now(self.H, hive, dev, int(slot), n.d.get("med"), now, end_t)
        if e is not None:
            ah["end_t"] = e                          # (her session's clock: F-1 - only ever lowered from here on)
        n.d["ahold"] = ah
        self.H.mark_taken(n.d, hive, by, how=how, stage="held")
        dev["occ"][slot] = n.id
        self._look_slot(dev, slot, self._look_live(n))     # (her look on the tile: G-1)
        self._mirror(n, hive, dev, slot)
        n.ahold_rt = None
        self._pin(n, ah)
        if dev["kind"] in CROWNED and not n.d.get("crown"):
            try:
                from . import holds as HOLDS
                HOLDS.crown_on(self.H, n, hive, by)       # forced labour: the crown first, then the seat or the wheel
            except Exception:
                errors.report("a Hollow device: the crown", who=n.id)
        try:
            run_hook(k, "on_enter", n, k.on_enter, self.H, hive, dev, slot, n, ah, now)    # (held to the marks: run_hook)
        except Exception:
            errors.report("a Hollow device: setting up", who=n.id)
        if isinstance(n.d.get("med"), dict) and mgr.index.get(n.id) is not None:
            mgr.index[n.id]["med"] = dict(n.d["med"])     # (what the kind's own set-up wrote is on the index too)
        self.held.add(n.id)
        mgr.engaged.pop(n.id, None)
        try:
            self.CM.on_enter(self.H, n, hive, dev, k, by, how)
        except Exception:
            errors.report("a Hollow device: the mind at entry", who=n.id)
        if br is not None:
            br.switch(Held(first=True), mgr)
        self.touch(dev, now=True)
        if not quiet:
            self.s.app.broadcast({"t": "fx", "kind": "hollow_hold", "id": n.id, "pos": [round(v, 2) for v in p],
                                  "k": pose_of(k, slot)})
        return None

    def put_record(self, nid, dev_id, slot=None, by=None, how="keeper", end_t=None):
        """Put someone who is out of the world into a device (her record and the index only).  None or a refusal.  Her
        session's clock starts as put's does (F-1), on the record's hold and the index's taken."""
        mgr = self.s.npcs
        if nid in mgr.active:
            return self.put(mgr.active[nid], dev_id, slot, by, how, end_t=end_t)
        try:
            hive, dev = self.get(dev_id)
            if dev is not None and slot is None:
                slot = self.free_slot(dev, nid)
            sm = mgr.index.get(nid)
            if sm is None or not sm.get("alive"):
                return "dead"
            if not target_ok(sm.get("sex"), sm.get("age")):
                return "not an adult woman"
            k_ = KINDS.get(dev["kind"]) if dev is not None else None
            if dev is not None and (k_ is None or not k_.holds):
                return "it holds nobody"
            if k_ is not None and not (getattr(k_, "recovery", False) or getattr(k_, "passage", False)) \
                    and _fail_v(sm.get("failing")):
                return "failing"                    # (the floor's flag: her body frozen failing - recovery only)
            if hive is not None and gen_of(hive) >= 2 and KS.drawn_today(dev["kind"], sm.get("med"), self._now()):
                return "drawn today"                # (one draw a game day: as _refuse)
            if hive is not None and gen_of(hive) >= 2 and KS.labour(dev["kind"], 2) and broken(sm.get("med")):
                return "hurt"                       # (as _refuse)
            if hive is None or dev is None or slot is None or not (0 <= slot < len(dev["occ"])):
                return "full"
            if dev["occ"][slot] and dev["occ"][slot] != nid:
                return "taken"
            rec = mgr.load_record(nid)
            if rec is None:
                return "no record"
            if rec.get("display") or sm.get("state") == "capsule":
                return "held elsewhere"
            k = KINDS[dev["kind"]]
            old = heal_hold(self, nid, rec) if rec.get("ahold") else None
            if not old and not (takeable(sm) and takeable(rec)):
                return "not one it takes"           # (one no device holds yet: as put)
            if old:
                h2, d2 = self.get(old.get("dev"))
                if d2 is not None and 0 <= old.get("slot", -1) < len(d2["occ"]) and d2["occ"][old["slot"]] == nid:
                    d2["occ"][old["slot"]] = None
                    self._leftovers(h2, d2, old["slot"], nid, None, by, "transfer")    # (moved on: the old one's leftovers)
                    self._body_told(rec, sm.get("med"), old, self._now())
                    self.touch(d2)
            items, money = self.H.strip_record(rec)
            self.H.deposit(hive, items, money, why="intake")
            now = self._now()
            p, yaw = self._slot_pos(k, dev, slot)
            rec["ahold"] = {"dev": dev_id, "kind": dev["kind"], "slot": int(slot), "by": by, "hive": hive["id"], "t": round(now, 1),
                            "last": round(now, 1), "how": how, "at": [round(v, 3) for v in p], "yaw": round(yaw, 4), "m": "enter"}
            e = end_now(self.H, hive, dev, int(slot), sm.get("med") if isinstance(sm.get("med"), dict) else rec.get("med"),
                        now, end_t)
            if e is not None:
                rec["ahold"]["end_t"] = e            # (her session's clock: F-1)
            rec.pop("tether", None)
            if dev["kind"] not in CROWNED:
                if old:
                    self._crown_off(None, old, "moved", by, rec=rec)
                rec.pop("crown", None)
            elif not rec.get("crown"):
                rec["crown"] = {"hive": hive["id"], "by": by, "t": round(now, 1), "grip": 0.85, "task": {"k": "device", "dev": dev_id},
                                "will": 0.0}
            self.H.mark_taken(rec, hive, by, how=how, stage="held")
            if isinstance(sm.get("med"), dict):
                rec["med"] = dict(sm["med"])          # (what the devices did to her out of the world, kept)
            rec["pos"] = [round(v, 3) for v in p]
            rec["yaw"] = round(yaw, 4)
            bp = (rec.get("body") or {}).get("pregnant")
            if isinstance(bp, dict) and bp.get("t0") is not None and "paused" not in bp:
                bp["paused"] = round(now, 1)
            mgr._write(rec)
            dev["occ"][slot] = nid
            self._look_slot(dev, slot, self._look_rec(sm, rec))
            sm.update({"ax": "captive", "pinned": True, "pos": [round(v, 3) for v in p], "pos_valid": True, "wallet": 0.0})
            sm["taken"] = _taken_mirror(sm, rec, hive["id"], "held", dev=dev_id, slot=int(slot),
                                        end_t=rec["ahold"].get("end_t"), clk=round(now, 3), inw=False)
            if isinstance(sm.get("med"), dict) or isinstance(rec.get("med"), dict):
                sm["med"] = dict(sm.get("med") or rec.get("med") or {})
            sm.pop("travel", None)
            sm.pop("resume", None)
            sm.pop("exp", None)
            mgr._note_loose(nid, sm["pos"])
            self.touch(dev)
            return None
        except Exception:
            errors.report("a Hollow device: putting someone in (background)", who=nid)
            return "error"

    def _slot_pos(self, k, dev, slot, n=None):
        if n is not None:
            try:
                return k.body_at(dev, slot, n)
            except Exception:
                errors.report("a Hollow device: where to hold her", who=dev.get("id"))
        b = dev.get("body")
        if b and 0 <= slot < len(b):
            x, y, z, yaw = b[slot]
            return [x, y, z], yaw
        return k.body_at(dev, slot)

    def _mirror(self, n, hive, dev, slot):
        mgr = self.s.npcs
        sm = mgr.index.get(n.id)
        if sm is None:
            return
        ah = n.d.get("ahold") or {}
        sm["ax"] = "captive"
        sm["pinned"] = True
        sm["taken"] = _taken_mirror(sm, n.d, hive["id"], "held", dev=dev["id"], slot=int(slot), end_t=ah.get("end_t"),
                                    clk=round(self._now(), 3), inw=True)
        sm["pos"] = list(ah.get("at") or n.pos)
        sm["pos_valid"] = True
        sm["wallet"] = 0.0
        sm["med"] = dict(n.d.get("med") or {})
        sm.pop("travel", None)
        sm.pop("exp", None)
        n.d.pop("exp", None)

    def transfer(self, n, dev_id, slot=None, by=None, end_t=None):
        """From one device to another (a Keeper's rotation): no release reaction, a transfer line, the new device's entry
        (a new session there: F-1 - end_t, an end she keeps, never exceeded).  None or a refusal."""
        hive, dev = self.get(dev_id)
        if dev is not None and slot is None:
            slot = self.free_slot(dev, n.id)
        old = n.d.get("ahold")
        if old and old.get("dev") == dev_id and old.get("slot") == slot:
            return None
        why = None
        if old:
            n.d.pop("ahold", None)
            why = self._refuse(n, hive, dev, slot)
            n.d["ahold"] = old
        if why:
            return why
        if old:
            self._let_go(n, "transfer", by)
            if dev["kind"] not in CROWNED:
                self._crown_off(None, old, "moved", by, n=n)
            try:
                self.CM.on_transfer(self.H, n, old, dev, by)
            except Exception:
                errors.report("a Hollow device: the mind at a transfer", who=n.id)
        return self._put(n, dev_id, slot, by, how=(old or {}).get("how", "keeper"), quiet=True, end_t=end_t)

    # ------------------------------------------------------------------ letting someone go
    def _place_has(self, nid):
        """Does a device still have her, by the index and the device both - whatever her own record says of it?"""
        tk = (self.s.npcs.index.get(nid) or {}).get("taken")
        did = tk.get("dev") if isinstance(tk, dict) and tk.get("stage") == "held" else None
        dev = self.get(did)[1] if isinstance(did, str) else None
        return dev is not None and nid in dev["occ"]

    def _let_go(self, n, why, by=None):
        """The record and the device forget her (no set-down, no reaction).  Returns the old hold."""
        ah = n.d.pop("ahold", None)
        self.held.discard(n.id)
        n.ahold_rt = None
        if not ah:
            return None
        hive, dev = self.get(ah.get("dev"))
        if dev is not None:
            s = ah.get("slot", -1)
            mine = 0 <= s < len(dev["occ"]) and dev["occ"][s] in (n.id, None)
            if mine and dev["occ"][s] == n.id:
                dev["occ"][s] = None
            if mine:
                self._leftovers(hive, dev, s, n.id, n, by, why)     # (never another woman's place: hers only)
            self.touch(dev, now=True)
        sm = self.s.npcs.index.get(n.id)
        if sm is not None:
            tk = sm.get("taken")
            if isinstance(tk, dict):
                tk = dict(tk)
                for key in ("dev", "slot", "end_t", "done_t", "sdone", "clk", "inw"):
                    tk.pop(key, None)               # (her place's own, her session's end with it)
                tk["stage"] = "loose"
                sm["taken"] = tk
            sm.pop("pinned", None)
        rtk = n.d.get("taken")
        if isinstance(rtk, dict) and why != "transfer":
            rtk["stage"] = "loose"                  # (out of the machine, still inside the hive: loose until she gets away)
            rtk.pop("dev", None)
            rtk.pop("slot", None)
        bp = n.body.pregnant
        if bp and bp.get("paused") is not None:
            # (time stood still for it while held in a stasis device: due moves on by the time held)
            if (KINDS.get(ah.get("kind")) or Kind).stasis:
                held_for = max(0.0, self._now() - float(bp["paused"]))
                if bp.get("t0") is not None:
                    bp["t0"] = bp["t0"] + held_for
                if bp.get("due") is not None:
                    bp["due"] = bp["due"] + held_for
            bp.pop("paused", None)
        return ah

    def _leftovers(self, hive, dev, slot, nid, n, by, how):
        """Every way out of a device, in the world (n) and out of it (n None: her record is not loaded), a transfer too:
        the RX rule (integration F-2, CONTROLS 3.7) - the kind's give_back first, on every way out but death (what the
        device holds of her body returned to her before she is out), then its on_free (its own leftovers: a geode
        drops, a session's after-effects).  In the world her body is held to what it was before the release (I-RX,
        audit D4: no body field worse after a release than before it - whatever either hook did past that is put back,
        the kind's bug, counted in GUARDED).  Her look leaves the place with her first (G-1: cleared at every release -
        the ways out written outside the framework call this too: the manager's _heal at a load, the background
        cursor), never another woman's.  Never raises."""
        try:
            occ = (dev or {}).get("occ") or ()
            if isinstance(slot, int) and 0 <= slot < len(occ) and (not occ[slot] or occ[slot] == nid):
                self._look_slot(dev, slot, None)
        except Exception:
            errors.report("a Hollow device: a freed place's look", who=nid)
        for med in ((n.d.get("med") if n is not None else None), (self.s.npcs.index.get(nid) or {}).get("med")):
            if isinstance(med, dict):
                med.pop("tone_r", None)             # (out of the place: its rates off her - _place)
                med.pop("inj_r", None)
        k = KINDS.get((dev or {}).get("kind"))
        if k is None:
            return
        b = getattr(n, "body", None) if n is not None and how != "death" else None
        m = body_mark(b) if b is not None else None
        try:
            if how != "death":
                self.give_back(hive, dev, slot, how, nid, n)
            try:
                k.on_free(self.H, hive, dev, slot, nid, n, by, how)
            except Exception:
                errors.report("a Hollow device: leftovers", who=nid)
        finally:
            if m is not None:
                put = hold_marks(b, m, hard=False)
                if put:
                    _guarded_note(getattr(k, "kind", "?"), "release", put, nid)

    def give_back(self, hive, dev, slot, how="freed", nid=None, n=None):
        """The RX rule's hook (integration F-2): the kind's give_back for the woman of `slot` (nid, n: given when her
        place is already empty - a release in progress), held to the marks - it may only give back, never take: her
        body no worse than before it (hold_marks, as a player's verb).  Returns the ml given back (0.0)."""
        k = KINDS.get((dev or {}).get("kind"))
        if k is None:
            return 0.0
        if nid is None:
            occ = (dev or {}).get("occ") or ()
            nid = occ[slot] if isinstance(slot, int) and 0 <= slot < len(occ) else None
        if not nid:
            return 0.0
        if n is None:
            n = self.s.npcs.active.get(nid)
        b = getattr(n, "body", None) if n is not None else None
        m = body_mark(b) if b is not None else None
        ml = 0.0
        try:
            r = k.give_back(self.H, hive, dev, slot, nid, n)
            ml = max(0.0, _num(r, 0.0))
        except Exception:
            errors.report("a Hollow device: giving back what it holds of her (%s)" % how, who=nid)
        finally:
            if m is not None:
                put = hold_marks(b, m, hard=False)
                if put:
                    _guarded_note(getattr(k, "kind", "?"), "give_back", put, nid)
        return ml

    def release(self, n, why, by=None, conn=None, spot=None):
        """Let a person in the world out of her device: set down beside it, awake (or not), her mind's reaction.
        why: freed (the player's panel or menu), rescued (by someone else), power (the hive's power failed), gone (the
        device is gone), death, escape, transfer, admin."""
        try:
            return self._release(n, why, by, conn, spot)
        except Exception:
            errors.report("a Hollow device: letting someone go", who=getattr(n, "id", None))
            n.d.pop("ahold", None)
            self.held.discard(getattr(n, "id", None))

    def _release(self, n, why, by, conn, spot):
        mgr = self.s.npcs
        m0 = body_mark(n.body) if why != "death" and getattr(n, "alive", True) else None
        if (n.d.get("ahold") or self._place_has(n.id)) and not (getattr(n, "ahold_rt", None) or {}).get("first"):
            heal_hold(self, n.id, n.d)              # (let go before her first touch: a save may hold anything)
        ah = self._let_go(n, why, by)
        if ah is None:
            return
        hive, dev = self.get(ah.get("dev"))
        br = mgr.brains.get(n.id)
        if br is not None:
            br.finish(mgr, interrupted=True)
        n.pose = None
        if why != "death":
            self._set_down(n, dev, ah, spot)
            n.body.collapsed = False
            n.sitting = None
            n.sleeping = False
            n.vel = [0.0, 0.0, 0.0]
        try:
            SIT.mark(n)
        except Exception:
            pass
        n.d["placed"] = {"t": round(self._now(), 1), "by": ah.get("by"), "how": "hollow", "from": ah.get("at")}
        self._crown_off(hive, ah, why, by, conn, n=n)
        if m0 is not None:
            put = hold_marks(n.body, m0, hard=False)       # (the whole release, its crown included: I-RX, audit D4)
            if put:
                _guarded_note(ah.get("kind") or "?", "release:%s" % why, put, n.id)
        if why != "death":
            try:
                self._tend(n, hive, ah, why)
            except Exception:
                errors.report("a Hollow device: the floor on a woman let out", who=n.id)
            try:
                self.CM.on_release(self.H, n, ah, why, by)
            except Exception:
                errors.report("a Hollow device: the mind at release", who=n.id)
        mgr.sync_record(n)
        self.s.app.broadcast({"t": "fx", "kind": "hollow_free", "id": n.id, "why": why,
                              "pos": [round(v, 2) for v in (ah.get("at") or n.pos)]})
        if why in ("freed", "rescued") and conn is not None:
            self.s.send(conn, {"t": "notify", "kind": "info", "text": "%s is free of %s." % (n.d.get("first", "She"),
                                                                                              (KINDS.get(ah.get("kind")) or Kind).noun)})

    def release_record(self, nid, why, by=None, conn=None):
        """Let someone out of the world out of her device (the device is gone, the power failed far away, the player's panel
        freed a woman beyond sight...): her record and the index; the kind's leftovers (on_free, n None) and, let out
        of a crowned kind, the crown off as in the world (_crown_off); she is set down beside it, comes to the world when
        the player does."""
        mgr = self.s.npcs
        if nid in mgr.active:
            return self.release(mgr.active[nid], why, by, conn)
        try:
            rec = mgr.load_record(nid)
            sm = mgr.index.get(nid)
            if rec is None or sm is None:
                return
            if not rec.get("ahold") and not self._place_has(nid):
                return
            heal_hold(self, nid, rec)
            sm["med"] = heal_med(sm.get("med"))
            ah = rec.pop("ahold")
            hive, dev = self.get(ah.get("dev"))
            if dev is not None:
                s = ah.get("slot", -1)
                mine = 0 <= s < len(dev["occ"]) and dev["occ"][s] in (nid, None)
                if mine and dev["occ"][s] == nid:
                    dev["occ"][s] = None
                if mine:
                    self._leftovers(hive, dev, s, nid, None, by, why)
                self.touch(dev)
            self._crown_off(hive, ah, why, by, conn, rec=rec)
            spot = (dev or {}).get("stand") or ah.get("at")
            if spot:
                rec["pos"] = [spot[0] + 0.5, spot[1] + 0.01, spot[2] + 0.5] if isinstance(spot[0], int) else list(spot)
            rec["placed"] = {"t": round(self._now(), 1), "by": ah.get("by"), "how": "hollow", "from": ah.get("at")}
            if isinstance(rec.get("taken"), dict):
                rec["taken"]["stage"] = "loose"
            td = self._tend_record(ah, why, _fail_v(sm.get("failing") or rec.get("failing")), self._now())
            if td is not None:
                rec["tended"], sm["tended"] = td, dict(td)
                self.tended.add(nid)
            if isinstance(sm.get("med"), dict):
                self._body_told(rec, sm["med"], ah, self._now())    # (what was given back reaches her body, not her clock alone)
                rec["med"] = dict(sm["med"])
            bp = (rec.get("body") or {}).get("pregnant")
            if isinstance(bp, dict) and bp.get("paused") is not None:
                if (KINDS.get(ah.get("kind")) or Kind).stasis:
                    held_for = max(0.0, self._now() - float(bp["paused"]))
                    for kk in ("t0", "due"):
                        if bp.get(kk) is not None:
                            bp[kk] = bp[kk] + held_for
                bp.pop("paused", None)
            try:
                self.CM.on_release_record(self.H, rec, ah, why, by)
            except Exception:
                errors.report("a Hollow device: a memory of release", who=nid)
            mgr._write(rec)
            tk = sm.get("taken")
            if isinstance(tk, dict):
                tk = dict(tk)
                for key in ("dev", "slot", "end_t", "done_t", "sdone", "clk", "inw"):
                    tk.pop(key, None)
                tk["stage"] = "loose"
                sm["taken"] = tk
            sm.pop("pinned", None)
            sm["pos"] = list(rec["pos"])
            sm["pos_valid"] = True
            mgr._note_loose(nid, sm["pos"])
        except Exception:
            errors.report("a Hollow device: letting someone go (background)", who=nid)

    def _crown_off(self, hive, ah, why, by=None, conn=None, n=None, rec=None):
        """Let out of a crowned kind, in the world (n) or out of it (rec): the crown comes off with her, quietly, whatever
        let her go - inert, her belief gone, no prise, no scar, no alarm of its own.  Freed, rescued or set down by the
        bound: holds' own way, the crown to the hand that freed her, else at her feet (CROWN_OFF_WITH).  Every other way
        but CROWN_STAYS: back into the hive's stock, and a factory hive's log says why.  A kind whose own hook took it off
        already leaves nothing to do here.  Moved on to a kind that is not crowned work ("moved"): the same, but for her
        belief - she is held still."""
        d = n.d if n is not None else rec
        nid = n.id if n is not None else (rec or {}).get("id")
        if (ah or {}).get("kind") not in CROWNED or why in CROWN_STAYS or not d.get("crown"):
            return
        try:
            from . import holds as HOLDS
            reason = CROWN_OFF_WITH.get(why, "device")      # ("device": the hive's own taking it off, said to nobody)
            if n is not None:
                HOLDS.crown_off(self.H, n, why=reason, by=by, conn=conn)
            else:
                HOLDS.crown_off_record(self.H, rec, why=reason, by=by, conn=conn)
            if why in CROWN_OFF_WITH:
                return
            if why != "moved":                              # (moved on she is held still, and knows it)
                HOLDS._let_belief_go(n if n is not None else rec)
            hive = hive or self.H.hives.get(ah.get("hive"))
            if hive is not None:
                _eco().put(hive, "crowns", 1)
            if gen_of(hive) < 2:
                return                                      # (the first hives' log stays as it was: their beat is pinned)
            self.H.log("The crown came off %s with her release from %s: %s." % (
                self.H.name_of(nid), (KINDS.get(ah.get("kind")) or Kind).noun, CROWN_WHY.get(why, why)), (hive or {}).get("id"))
        except Exception:
            errors.report("a Hollow device: the crown off with her release", who=nid)

    def _body_told(self, rec, med, ah, now):
        """Let out (or moved on) out of the world: her saved body told what the place did to it since the world last saw
        her, as dev_cradle.settle tells it on her return into the world - the blood it drew, made or gave back (her blood
        clock, when the background kept it: med.bl), else what the body itself made back meanwhile (never while a wound
        bleeds, nor in stasis); her bone.  Without it what a release gave back out of sight went to a clock nobody reads
        again, and she came back as short of it as she had left."""
        body = (rec or {}).get("body")
        if not isinstance(body, dict) or not isinstance(med, dict):
            return
        try:
            from . import dev_cradle as DC
            last = _num((ah or {}).get("last"), now)
            bmax = _num(body.get("blood_max"), 0.0)
            if bmax > 0.0:
                own = clamp(1.0 - _num(body.get("blood"), bmax) / bmax)
                clock = DC.blood_now(med, now)
                if clock is not None and _num(med.get("bl_t"), -math.inf) >= last - DC.FRESH_S:
                    loss = min(clock, max(DC.STOP_LOSS, own))
                else:
                    parts = body.get("parts") if isinstance(body.get("parts"), dict) else {}
                    still = (KINDS.get((ah or {}).get("kind")) or Kind).stasis or \
                        any(_num(p.get("bleed"), 0.0) > 0.0 for p in parts.values() if isinstance(p, dict))
                    loss = own if still else max(0.0, own - DC.REGEN * max(0.0, now - last) / GAME_HOUR)
                body["blood"] = bmax * (1.0 - clamp(loss))
                DC.blood_mark(med, loss, now, bmax)
            if "bone" in med:
                body["bone"] = clamp(_num(med["bone"], 1.0), DC.BONE_FLOOR, 1.0)
        except Exception:
            errors.report("a Hollow device: her body told of her time out of the world", who=(rec or {}).get("id"))

    def _set_down(self, n, dev, ah, spot=None):
        w = self.s.world
        cand = []
        if spot is not None:
            cand.append(spot)
        if dev is not None and dev.get("stand"):
            cand.append(dev["stand"])
        at = ah.get("at") or n.pos
        cand.append([int(math.floor(at[0])), int(math.floor(at[1] + 0.05)), int(math.floor(at[2]))])
        for c in cand:
            c = [int(math.floor(v)) for v in c]
            cell = nav.nearest_standable(w, c[0], c[1], c[2], 3)
            if cell:
                sy = nav.surface(w, *cell)
                n.pos = [cell[0] + 0.5, (sy if sy is not None else cell[1]) + 0.01, cell[2] + 0.5]
                n.fall_start = None
                return True
        return False

    # ------------------------------------------------------------------ the held update (NPCManager hands them here)
    def update_held(self, n, dt, gh, now):
        """The whole update of someone held in a device (NPCManager._update_npc_inner hands them here): the body first,
        then the mind - each part may fail on its own without the body moving.  Ten times a second (every other tick,
        half the held on each): the body is pinned, and the browser hears of them only every other tick anyway.  What a
        skipped tick leaves over is never saved up past BODY_STEP: that much runs at once, whichever tick it is."""
        rt = getattr(n, "ahold_rt", None)
        if rt is not None:
            rt["dt"] = rt.get("dt", 0.0) + dt
            if (self.s.tick_n + rt.setdefault("par", hash(n.id) & 1)) & 1 and rt["dt"] * self.s.clock.scale < BODY_STEP:
                ah = n.d.get("ahold")
                if ah:
                    self._pin(n, ah)
                return
            dt, rt["dt"] = rt["dt"], 0.0
        try:
            self._update_held(n, dt, now)
        except Exception:
            errors.report("someone held in a Hollow device", who=n.id)
        finally:
            ah = n.d.get("ahold")
            if ah:
                self._pin(n, ah)

    def _rt(self, n, now):
        rt = getattr(n, "ahold_rt", None)
        if rt is None:
            rt = {"acc": 0.0, "t0": now, "first": False, "mode": "enter", "mode_t": now, "next_line": now + random.uniform(2, 6),
                  "sg": 0.0, "sa": 0.0, "ey": 1.0, "look_t": 0.0, "ev": []}
            n.ahold_rt = rt
        return rt

    def her_clock(self, nid, dev):
        """(t, in the world) - the clock time up to which `dev` has worked her, and which world did it last: the index
        mirror's taken.clk, kept by the held update once a second in the world and by her kind's bg out of it
        (_session_bg).  (None, False) where no clock was kept (an older save's hold; another place's)."""
        tk = (self.s.npcs.index.get(nid) or {}).get("taken")
        if not isinstance(tk, dict) or tk.get("dev") != (dev or {}).get("id"):
            return None, False
        return _num(tk.get("clk"), None) if tk.get("clk") is not None else None, bool(tk.get("inw"))

    def _come_back(self, n, k, hive, dev, ah, t, now, end):
        """Her first touch in the world, which begins at clock time t: whatever her place did to her while she was out of
        it becomes hers, however short the absence (near and far are one life).  The part of it no beat has worked yet
        is worked first, by the kind's own bg; then the kind's catch_up takes her body and her med over from the index.
        Up to her session's end only: out of the world its procedure stopped there too (F-1).  An absence of more than
        half a game hour is one she knows of (the mind's on_return).  An older save's hold has no clock of hers: only an
        absence that long is told from none.  False when she is no longer held after it."""
        last = _num(ah.get("last"), t)
        away = now - last
        clk, _inw = self.her_clock(n.id, dev)
        stop = t
        if end is not None and not getattr(k, "recovery", False):
            stop = min(t, _num(end, t))
        if clk is not None:
            t0 = max(clk, last)
            if stop - t0 > AWAY_MIN:
                try:
                    k.bg(self.H, hive, dev, ah["slot"], n.id, self.s.npcs.index[n.id], stop - t0,
                         stop if stop < _num(end, math.inf) else stop - 1e-3)      # (her end itself is _session_over's)
                except Exception:
                    errors.report("a Hollow device: the last of her time out of the world", who=n.id)
                if n.d.get("ahold") is not ah:
                    return False
                clk = self.her_clock(n.id, dev)[0]
            gone = clk is not None and clk > last + AWAY_MIN
        else:
            gone = away > GAME_HOUR * 0.5
        if gone:
            busy = max(0.0, stop - last)
            try:
                if busy > 0.0:
                    run_hook(k, "catch_up", n, k.catch_up, self.H, hive, dev, ah["slot"], n, ah, busy, now)
            except Exception:
                errors.report("a Hollow device: catching up", who=n.id)
            ah["last"] = round(t, 1)
        if away > GAME_HOUR * 0.5:
            try:
                self.CM.on_return(self.H, n, hive, dev, k, ah, away)
            except Exception:
                errors.report("a Hollow device: the mind coming back", who=n.id)
        return n.d.get("ahold") is ah

    def _update_held(self, n, dt, now):
        mgr = self.s.npcs
        if not (getattr(n, "ahold_rt", None) or {}).get("first"):
            heal_hold(self, n.id, n.d)              # (her first touch in the world: a save may hold anything)
        ah = n.d["ahold"]
        hive, dev = self.get(ah.get("dev"))
        if dev is None or not (0 <= ah.get("slot", -1) < len(dev["occ"])):
            return self.release(n, "gone")
        if dev["occ"][ah["slot"]] != n.id:
            if dev["occ"][ah["slot"]]:
                return self.release(n, "gone")      # someone else's place: the record lost the race
            dev["occ"][ah["slot"]] = n.id
            self._look_slot(dev, ah["slot"], self._look_live(n))
            self.touch(dev)
        a = dev["a"]
        bid = self.s.world.get(a[0], a[1], a[2])
        if bid is not None and bid != B.HOLLOW_DEVICE.get(dev["kind"]):
            return self.release(n, "gone")          # the device was broken
        if not target_ok(n.sex, n.age):
            return self.release(n, "admin")         # (made younger than 18 by an admin edit: let go at once)
        k = KINDS.get(dev["kind"])
        if k is None or not k.holds:
            return self.release(n, "gone")          # (a kind this build has not, or a dead husk: it holds nobody)
        rt = self._rt(n, now)
        self.held.add(n.id)
        if not rt["first"]:
            rt["first"] = True
            # (her look on her place from her live appearance - a place filled without one: an older save's hold, a
            #  restore, the manager's activation; or a stale cache - written, and cached in sm["hl"]: G-1)
            look = self._look_live(n)
            lk = dev.get("looks")
            if look and not (isinstance(lk, list) and ah["slot"] < len(lk) and lk[ah["slot"]] == look):
                self._look_slot(dev, ah["slot"], look)
                self.touch(dev)
            end = session_end(self, hive, dev, ah.get("slot", 0), ah, now, n.id)   # (an older save's hold: end_t, never 0)
            kept = (mgr.index.get(n.id) or {}).get("med")
            if gen_of(hive) >= 2 and isinstance(kept, dict):
                bones(n, kept)                      # (her body told of a break nobody saw, before the kind looks at it)
                inj, med = kept.get("inj"), n.d.setdefault("med", {})
                if inj:
                    med["inj"] = dict(inj)
                else:
                    med.pop("inj", None)
                med.pop("bound", None)
            if not self._come_back(n, k, hive, dev, ah, now - dt * self.s.clock.scale, now, end):
                return
        # 1. the body, as the device holds it (the vital floor may let her go here: then this update is over)
        self._body(n, k, hive, dev, ah, rt, dt, now)
        if n.d.get("ahold") is not ah:
            return
        self._pin(n, ah)
        # 2. the mind goes on
        n.mind.decay(dt)
        if int(now) % 5 == 0 and int(now - dt) % 5 != 0:
            flags = mgr._need_ctx(n)
            pf = held_flags(dev["kind"], gen_of(hive))          # (the row's posture: seated, reclined, working, crowned)
            flags.update(threat=True, ordered=True, sitting=pf["sitting"], sleeping=False, private=False,
                         leisure=False, working=pf["working"], cold=False, wet=False)
            n.mind.tick_needs(5 * self.s.clock.scale / 50.0, flags)
            n.mind.intents.tick(now, 5 * self.s.clock.scale / 50.0)
        if not n.body.unconscious and now >= n.next_perceive:
            # (held still, a look every second or two is enough - and a stasis pod's fog lets little through)
            n.next_perceive = now + max(3.0 if k.stasis else 1.2, SIT.perceive_mod(n)[2])
            mgr._perceive(n, now)
            last = getattr(n, "soc_last", now)
            n.soc_last = now
            SOCIETY.update_company(mgr, n, max(0.0, min(5.0, now - last)))
            if now >= getattr(n, "next_observe", 0.0):
                n.next_observe = now + 2.5
                SOCIETY.observe(mgr, n, now)
        if k.touches and not n.body.unconscious and now >= rt.get("touch_t", 0.0):
            rt["touch_t"] = now + random.uniform(3.0, 7.0)
            part, kind, inten = random.choice(k.touches)
            sense(n.body, part, kind, inten * random.uniform(0.7, 1.15), None, {"hollow": dev["kind"]})   # (never intimate)
        if n.body.sensations and not n.body.unconscious:
            sens, n.body.sensations = n.body.sensations, []
            for ev in sens:
                if ev.get("kind") in ("pain", "impact", "hit"):
                    mgr._feel(n, ev, now)            # (a blow is felt as a blow; any other touch is the captive mind's to read)
                try:
                    self.CM.on_touch(self.H, n, ev, ah, rt)
                except Exception:
                    errors.report("a Hollow device: a touch", who=n.id)
        rt["acc"] += dt
        if rt["acc"] >= 1.0:
            dtc = rt["acc"] * self.s.clock.scale
            rt["acc"] = 0.0
            evs = []
            # (her session's clock, F-1: past its end nothing more is done to her - the kind's ease, the hive asked to
            #  move her on; half a game hour on with no move she is set down at the stand, audit F3)
            end = None if getattr(k, "recovery", False) or ah.get("end_t") is None else _num(ah["end_t"], now)
            over = end is not None and now >= end
            eased = bool(ah.get("ease")) and not getattr(k, "recovery", False)
            work = dtc
            if over:
                work = 0.0 if eased else max(0.0, min(dtc, end - (now - dtc)))   # (the part of this step before it)
            if not isinstance(n.d.get("med"), dict):
                n.d["med"] = {}
            if gen_of(hive) >= 2:
                bones(n, n.d["med"])
            _place(hive, dev, n.d["med"])            # (the framework's marks on her med record: _marked_bg's, in the world)
            lv = _draw_levels(n.d["med"]) if KS.draws(dev["kind"]) else None
            lim = _row_levels(hive, dev, n.d["med"])
            toil = _toil(hive, dev, n.d["med"])
            told = None                                 # (what the session clock says, asked once her work is done: the
            try:                                        #  kind's session_done is the last its procedure hears of her)
                # (her body failing - the vital floor's soft mark - or her session over: the kind's ease instead of its
                #  procedure; either held to the marks by run_hook - never past a hard mark in one call, never a wound)
                if eased:
                    evs = run_hook(k, "ease", n, k.ease, self.H, hive, dev, ah["slot"], n, ah, dtc, now) or []
                else:
                    if work > 0.0:
                        evs = run_hook(k, "tick", n, k.tick, self.H, hive, dev, ah["slot"], n, ah, work,
                                       min(now, end) if over else now) or []
                    if n.d.get("ahold") is ah:
                        told = self._session_over(n, k, hive, dev, ah, now)[0]
                    if over and told == "ended" and n.d.get("ahold") is ah and dtc - work > 0.0:
                        evs = list(evs) + list(run_hook(k, "ease", n, k.ease, self.H, hive, dev, ah["slot"], n, ah,
                                                        dtc - work, now) or [])
            except Exception:
                errors.report("a Hollow device: the procedure", who=n.id)
            if lim:
                _row_caps(dev["kind"], n.d.get("med"), lim)
            if lv is not None:
                _drew(k, n.d.get("med"), lv, now, dtc)
            if n.d.get("ahold") is not ah:
                return                              # (the procedure moved her on: the Maw's intake)
            if toil is not None:
                _labour(self.H, hive, dev, n.id, n, n.d.get("med"), toil, 0.0 if eased else work, now)
            if not k.stasis:
                _deficits(n.body, n.d.get("med"), dtc)
            if (told or self._session_over(n, k, hive, dev, ah, now)[0]) == "bound":
                self._bound_out(n, k, hive, dev, ah, now)
                return
            if self._floor(n, k, hive, dev, ah, rt, 0.0, now):
                return                              # (what the procedure did to her took her to a hard mark: let go)
            n.d["med"] = n.d.get("med") or {}
            sm = mgr.index.get(n.id)
            if sm is not None:
                sm["med"] = dict(n.d["med"])
                if self.her_clock(n.id, dev)[0] is not None:
                    sm["taken"]["clk"], sm["taken"]["inw"] = round(now, 3), True     # (her clock: the world has worked her to now)
            try:
                self.CM.tick(self.H, n, hive, dev, k, ah, rt, dtc, now, evs)
            except Exception:
                errors.report("a Hollow device: the feelings", who=n.id)
            ah["last"] = round(now, 1)
        br = mgr.brains.get(n.id)
        if br is not None and not n.body.unconscious:
            if mgr.engaged.get(n.id, 0) > now:
                n.look = ("ent", self.s.player.id)
            if now >= n.next_think or br.interrupt:
                n.next_think = now + mgr.rng.uniform(1.2, 2.5)
                br.decide(mgr, force=bool(br.interrupt))
                br.interrupt = None
            if not isinstance(br.current, Held) and n.d.get("ahold"):
                br.switch(Held(), mgr)
            br.step(mgr, dt)
        elif n.body.unconscious:
            rt["mode"] = "limp"
            rt["sg"] = 0.0
            rt["ey"] = 0.0
            rt["sa"] = min(1.0, rt["sa"] + 0.5 * dt)
            # (a body already at rest - lying, curled: the row's posture - shows a faint as rest, not a collapse)
            n.anim = "idle" if held_flags(dev["kind"], gen_of(hive))["lies"] else "unconscious"
            n.look = None
        n.expression = n.mind.expression()
        try:
            self.CM.face(self.H, n, ah, rt)
        except Exception:
            errors.report("a Hollow device: the face", who=n.id)
        if n.speech and now - n.speech_t > 6:
            n.speech = None

    def _body(self, n, k, hive, dev, ah, rt, dt, now):
        """The body in the device: frozen (stasis) or living in the hive's still air, fed if the device feeds (else fed
        at her place from the hive's Nutrient Vine), and watched by the vital floor before and after its step - she may
        be let go here (the caller checks her hold)."""
        b = n.body
        if k.stasis and hive.get("power", 1.0) > 0.05 and dev.get("on", True):
            raw = sum(p["pain"] for p in b.parts.values()) / 3.0 + sum(0.15 for p in b.parts.values() if p.get("frac"))
            b.pain = clamp(raw)
            b.collapsed = False
            b.unconscious = b.consciousness < 0.25
            return                                   # (frozen: nothing can fall, the floor has nothing to watch)
        # (the floor and the feeding are called on the class: _body also runs with a stand-in self that has only .s - the
        #  body-device tests - and they need nothing more of it until she must be let go)
        # A long stretch goes by in steps of BODY_STEP at most, each held to the band and watched: what a body does in one
        # step is a straight line, and a line long enough leaves any band before a clamp after it can help.
        left = dt * self.s.clock.scale
        while True:
            step = min(left, BODY_STEP)
            left -= step
            if Devices._body_step(self, n, k, hive, dev, ah, rt, step, now) or left <= 1e-9:
                return

    def _body_step(self, n, k, hive, dev, ah, rt, step, now):
        """One step of a living body in the device, `step` clock seconds (BODY_STEP at most).  True when it is no longer the
        device's: let go by the floor, or dead."""
        b = n.body
        lo, hi = temp_band(dev.get("kind"), gen_of(hive))   # (the kind's band, F-9: the halls' 35.9-37.7 unless its own)
        b.temp = clamp(b.temp, lo, hi)               # (the halls' warmth, and the device's feeding, come before the floor)
        Devices._feed(self, n, k, hive, rt)
        if Devices._floor(self, n, k, hive, dev, ah, rt, step, now):
            return True
        env = dict(HIVE_ENV)
        env["warmth"] = max(C.outfit_warmth(n.outfit), k.warmth)
        env["exertion"] = k.exertion
        evs = b.tick(step, env, step / 50.0)
        b.temp = clamp(b.temp, lo, hi)               # (the body model's warm dead-band is clamped away in the band)
        Devices._feed(self, n, k, hive, rt)
        if k.conscious_floor > 0 and b.consciousness < k.conscious_floor and not rt.get("faint"):
            b.consciousness = k.conscious_floor
        for e in evs:
            if e == "death":
                # (never: the floor's guard runs no step that could reach a lethal line.  Should it ever happen, it is
                #  the framework's fault - said aloud - and the body is dead whatever the hold says.)
                errors.note(("hollow-death-in-device", dev.get("kind")), "[hollow] a body died in a %s despite the vital "
                            "floor (%s) - a framework bug" % (dev.get("kind"), b.cause_of_death))
                self.s.npcs._death(n, b.cause_of_death or "the Hollow's machine")
                return True
            if e == "faint":
                rt.setdefault("ev", []).append("faint")
            if e == "vomit":
                self.s.app.broadcast({"t": "fx", "kind": "vomit", "id": n.id})
        return bool(Devices._floor(self, n, k, hive, dev, ah, rt, 0.0, now))

    def _feed(self, n, k, hive, rt):
        """A kind that feeds (fed True): hunger and thirst held under FED_MAX, starvation and dehydration at 0.2 at most.
        A kind that does not (the loom, the wheel): the hive keeps its worker fed at her place - whenever her hunger or
        thirst passes FED_MAX, the Nutrient Vine's gel is given her there (a portion of its pods each, as at the basin:
        dev_vine.serve; out cold too, as a feeding device's lines would) until both are down to FED_BACK, five portions
        at most - so they stay within FED_MAX, at any speed of the clock.  No gel anywhere in the hive (the vines dry,
        broken or none): she goes unfed (asked again once a real second) - the vital floor eases her and asks the Cantor
        to rotate her long before it matters.  True when she ate."""
        b = n.body
        if k.fed:
            b.hunger = min(b.hunger, FED_MAX)
            b.thirst = min(b.thirst, FED_MAX)
            b.starve = min(b.starve, 0.2)
            b.dehyd = min(b.dehyd, 0.2)
            return False
        if (b.hunger <= FED_MAX and b.thirst <= FED_MAX) or not n.alive or not k.holds:
            return False
        H = getattr(self, "H", None)
        tt = self.s.tick_n * 0.05
        if H is None or 0.0 <= tt - rt.get("meal_dry", -1e9) < 1.0:
            return False
        try:
            from . import dev_vine as VINE
        except Exception:
            return False
        vines = [d for d in (hive.get("devices") or {}).values() if d.get("kind") == "vine" and not d.get("broken")
                 and d.get("on", True)]
        vines.sort(key=lambda d: -_f((d.get("st") or {}).get("pods"), 1.0))
        k_ = 0
        for vine in vines:
            while (b.hunger > FED_BACK or b.thirst > FED_BACK) and k_ < 5:
                if not VINE.serve(H, hive, vine, n):
                    break
                k_ += 1
        if not k_:
            rt["meal_dry"] = tt                     # (no gel to be had: not asked again for a real second)
        return k_ > 0

    def _floor(self, n, k, hive, dev, ah, rt, step, now):
        """The vital floor on her body (FLOOR, above): a step from a lethal line (step > 0: before the body's step) - set
        down at once; past a hard mark - let go to recovery; past a soft one - the procedure eased (ah["ease"] = the
        vital, Kind.ease runs instead of Kind.tick) and the hive asked to rotate her (every CANTOR_EVERY clock seconds
        while it lasts); all back under clear - the ease ends.  Recovery kinds are never eased or let out (they are the
        recovery); the lethal guard holds in every kind.  True when she was let go."""
        b = n.body
        if not n.alive:
            return False
        rec = bool(getattr(k, "recovery", False))
        if step > 0:
            why = lethal_step(b, step, getattr(k, "exertion", 0.0))
            if why:
                mark_failing(self, n, why, now)
                return Devices._let_out(self, n, k, hive, dev, ah, why, now, lethal=True)
        lvl, vital = vital_level(b)
        if lvl >= 1 and _fail_v(n.d.get("failing")) != vital:
            mark_failing(self, n, vital, now)   # (failing: no working device takes her until she is clear - failing())
        if lvl >= 2 and not rec:
            if getattr(k, "passage", False) and isinstance(n.d.get("tended"), dict):
                return False                    # (let out before and on her way to recovery through here: the floor is on
                                                #  her already - _tend_body - and out of it she would only wait again)
            return Devices._let_out(self, n, k, hive, dev, ah, vital, now)
        if lvl >= 1 and not rec:
            if ah.get("ease") != vital:
                ah["ease"] = vital
            if now >= _f(ah.get("ease_t"), -1e9):
                ah["ease_t"] = round(now + 30.0, 1)
                Devices._ask_rotation(self, hive, dev, n, vital)
        elif ah.get("ease") and (rec or vital_clear(b)):
            ah.pop("ease", None)
            ah.pop("ease_t", None)
        if lvl == 0 and n.d.get("failing") and vital_clear(b):
            clear_failing(self, n)              # (back under every clear mark: fit for work again)
        return False

    # ------------------------------------------------------------------ the session clock (integration F-1, audit F3)
    # A session's end (ah["end_t"] in the world, the index mirror's taken.end_t out of it) is set when she is put in (the
    # kind's session_s; none for a kind that only holds or mends) and only ever lowered (lower_end).  At it the framework
    # treats her like the vital floor's soft mark: the kind's ease instead of its procedure, and the hive asked to move
    # her on (cantor.ask "done": an eased session counts as complete for scheduling, audit F4).  Half a game hour past it
    # with no move (HELD_BOUND) the restraints open and she is set down at the device's stand - her order kept, so a
    # Keeper still comes for her (audit F3).  A place of recovery is exempt (its stay is the care), and so is a kind
    # with no clock (a niche, a berth: nothing a player's verb does changes how long they hold anyone).
    def _session_over(self, n, k, hive, dev, ah, now):
        """(None, None) while her session runs (no clock, a place of recovery); ("ended", end) past its end - the hive
        asked to move her on; ("bound", end) HELD_BOUND past it with no move."""
        if getattr(k, "recovery", False) or not isinstance(ah, dict) or ah.get("end_t") is None:
            return None, None
        end = _num(ah.get("end_t"), None)
        if end is None:
            end = _num(now, 0.0)
            ah["end_t"] = round(end, 1)              # (an end that is no time: her session is over now)
        if now < end:
            return None, None
        if ah.get("sdone") is None:
            ah["sdone"] = round(_num(now, 0.0), 1)
            self._session_done(k, hive, dev, ah.get("slot"), getattr(n, "id", None), n, now)
        if now >= end + HELD_BOUND:
            return "bound", end
        self._ask_done(hive, dev, getattr(n, "id", None), now, ah)
        return "ended", end

    def _session_done(self, k, hive, dev, slot, nid, n, now):
        """The kind's session_done once at her session's end (audit F4), the mirror marked (taken.sdone) - her body
        held to its mark round it (a goal met is never a harm), a kind's error reported."""
        if k is None or not nid:
            return
        sm = self.s.npcs.index.get(nid)
        tk = (sm or {}).get("taken")
        if isinstance(tk, dict) and tk.get("sdone") is None and tk.get("dev") in (None, (dev or {}).get("id")):
            tk["sdone"] = round(_num(now, 0.0), 1)      # (her own place's mirror only - an older save's names none -
                                                        #  never another place's: out of the world it is the once)
        b = getattr(n, "body", None) if n is not None else None
        m = body_mark(b) if b is not None else None
        try:
            k.session_done(self.H, hive, dev, slot, nid, n, sm, now)
        except Exception:
            errors.report("a Hollow device: a session's end", who=nid)
        finally:
            if m is not None:
                put = hold_marks(b, m, hard=False)
                if put:
                    _guarded_note(getattr(k, "kind", "?"), "session_done", put, nid)

    def _ask_done(self, hive, dev, nid, now, rec):
        """Ask the hive to move her on, her session over (cantor.ask "done") - at most every DONE_EVERY clock s (rec: her
        hold, or the index's taken: done_t), and only while no order or pending move of the hive's already moves her
        (its own decision stands), and only where the hive's Cantor hears it as a request (_done_heard).  True when the
        Cantor took it (an order for a Keeper; in a v1 hive out of the world she was moved at once, its own way).  One whose
        bone broke at her work is asked for as an injury instead ("failing:injury": "what labour breaks")."""
        if not nid or not isinstance(rec, dict) or now < _num(rec.get("done_t"), -1e18):
            return False
        rec["done_t"] = round(_num(now, 0.0) + DONE_EVERY, 1)
        H = getattr(self, "H", None)
        if H is None:
            return False
        n = self.s.npcs.active.get(nid)
        med = n.d.get("med") if n is not None else (self.s.npcs.index.get(nid) or {}).get("med")
        hurt = gen_of(hive) >= 2 and bool(broken(med, n))
        if not hurt:                                 # (a broken bone goes before any order but one as urgent: ask_v2)
            if any(isinstance(o, dict) and o.get("id") == nid for o in (hive or {}).get("orders") or ()):
                return False
            if any(isinstance(m, dict) and m.get("id") == nid for m in (hive or {}).get("moves") or ()):
                return False
        try:
            from . import cantor as CANTOR
            if not self._done_heard(CANTOR, hive, nid):
                return False
            return bool(CANTOR.ask(H, hive, dev, nid, "failing:injury" if hurt else "done"))
        except Exception:
            errors.report("a Hollow device: asking the hive to move someone whose session is over", who=nid)
            return False

    def _done_heard(self, CANTOR, hive, nid):
        """May the session clock ask the hive "done" for her (integration F-1)?  In the world always: an order for a
        Keeper, who comes and moves her (v1), or a request remembered for the Cantor's next decision (v2).  Out of the
        world in a v1 hive too: the v1 Cantor moves an absent woman at once (cantor._order: nobody is there to see it),
        as its own decisions do.  Out of the world in a factory hive only where its Cantor hears "done" as a request for
        its next decision (the Cantor v2: cantor.ask_v2) - never through the v1 Cantor's floor ask, which would move
        her at once to a place of its own random choosing, past the background's pending moves (a reserved slot, an
        ETA from her legs, the beat's record I/O: background.move) and every cadence alike; the Cantor v2 also reads
        her end from the index (taken.end_t), and the bound still sets her down HELD_BOUND past it."""
        if nid in self.s.npcs.active or gen_of(hive) < 2:
            return True
        return callable(getattr(CANTOR, "ask_v2", None))

    def _bound_out(self, n, k, hive, dev, ah, now):
        """HELD_BOUND past her session's end and no move (audit F3): the restraints open, she is set down at the stand.
        Her order (if the hive gave one) is kept: a Keeper still comes for her."""
        H = getattr(self, "H", None)
        name = n.d.get("name") or n.id
        self.release(n, "bound")
        if H is not None:
            H.log("%s was set down beside %s: her session there was long over and nobody came for her."
                  % (name, getattr(k, "noun", "the device")), (hive or {}).get("id"))
        return True

    def session_out_bg(self, hive, dev, slot, nid, sm, now):
        """Her session over out of the world (the kind's bg stopped at its end: _session_bg): the hive asked to move her
        on; HELD_BOUND past it with no move, let go at the device's stand (release_record "bound": her order kept).
        Returns "ended", "bound" or None (still running, or not hers to judge)."""
        tk = sm.get("taken") if isinstance(sm, dict) and isinstance(sm.get("taken"), dict) else None
        if tk is None or tk.get("end_t") is None:
            return None
        end = _num(tk.get("end_t"), _num(now, 0.0))
        if now < end:
            return None
        k = KINDS.get((dev or {}).get("kind"))
        if k is None or getattr(k, "recovery", False):
            return None
        if tk.get("sdone") is None:
            self._session_done(k, hive, dev, slot, nid, None, now)      # (once, at her session's end: audit F4)
        if any(isinstance(m, dict) and m.get("id") == nid for m in (hive or {}).get("moves") or ()):
            return "ended"                          # (a move is under way - its legs walked, it lands at its ETA: the
                                                    #  bound is "with no move", audit F3; dropped, the bound comes next)
        if now >= end + HELD_BOUND:
            name = sm.get("name") or nid
            self.release_record(nid, "bound")
            H = getattr(self, "H", None)
            if H is not None:
                H.log("%s was set down beside %s: her session there was long over and nobody came for her."
                      % (name, getattr(k, "noun", "the device")), (hive or {}).get("id"))
            return "bound"
        self._ask_done(hive, dev, nid, now, tk)
        return "ended"

    def bounds_due(self, hive, t1):
        """The session clock's bounds out of the world due by clock time t1 (audit F3): [(t, nid, dev id)] in time order,
        t = her session's end + HELD_BOUND - every woman out of the world held in one of the hive's devices (no place of
        recovery) whose session is that long over, with no move under way for her (a pending move: it lands at its
        ETA).  For the beat's timeline (the background works her place up to t - her bg's own bound sets her down at
        that very moment - before the devices' turns), so the bound falls at its clock time at every cadence; the bound
        in her bg (session_out_bg, at the end of her place's turn) stays the rule's floor."""
        out = []
        try:
            mgr = self.s.npcs
            index, t1, moving = mgr.index, _num(t1, -math.inf), None
            for dev in list(((hive or {}).get("devices") or {}).values()):
                for nid in (dev.get("occ") if isinstance(dev, dict) else None) or ():
                    # (asked at every beat of the hive, seldom anyone due: whose session is that long over comes first)
                    tk = (index.get(nid) or {}).get("taken") if nid.__class__ is str else None
                    end = tk.get("end_t") if tk.__class__ is dict else None
                    if end is None or tk.get("dev") != dev.get("id") or nid in mgr.active:
                        continue
                    end = _num(end, None)
                    if end is None or end + HELD_BOUND > t1:
                        continue
                    k = KINDS.get(dev.get("kind"))
                    if k is None or getattr(k, "recovery", False):
                        continue
                    if moving is None:
                        moving = {m.get("id") for m in (hive or {}).get("moves") or () if isinstance(m, dict)}
                    if nid not in moving:
                        out.append((end + HELD_BOUND, nid, dev.get("id")))
        except Exception:
            errors.report("a Hollow device: the session clock's bounds due", who=(hive or {}).get("id"))
        out.sort(key=lambda x: (x[0], x[1]))
        return out

    def new_session(self, hive, dev, slot, med=None):
        """A kind starts a new session on its own clock (integration F-1: a reading done, another begun): her end set
        afresh from now (session_s) - in her hold in the world, the index mirror always.  Only a kind's own procedure
        calls this, never a player's verb (the monitor refuses an act that makes any end later).  Returns the end."""
        occ = (dev or {}).get("occ") or ()
        nid = occ[slot] if isinstance(slot, int) and 0 <= slot < len(occ) else None
        if not nid:
            return None
        now = self._now()
        e = end_now(self.H, hive, dev, slot, med, now)
        n = self.s.npcs.active.get(nid)
        ah = n.d.get("ahold") if n is not None else None
        if isinstance(ah, dict) and ah.get("dev") == dev.get("id"):
            if e is None:
                ah.pop("end_t", None)
            else:
                ah["end_t"] = e
            ah.pop("done_t", None)
            ah.pop("sdone", None)
        sm = self.s.npcs.index.get(nid) or {}
        tk = sm.get("taken") if isinstance(sm.get("taken"), dict) else None
        if tk is not None and tk.get("dev") == dev.get("id"):
            if e is None:
                tk.pop("end_t", None)
            else:
                tk["end_t"] = e
            tk.pop("done_t", None)
            tk.pop("sdone", None)
        return e

    def _ask_rotation(self, hive, dev, n, vital):
        """The vital floor asks the hive to move someone failing on to recovery (cantor.ask: an order for a Keeper)."""
        H = getattr(self, "H", None)
        if H is None:
            return False
        try:
            from . import cantor as CANTOR
            return CANTOR.ask(H, hive, dev, n.id, "failing")
        except Exception:
            errors.report("a Hollow device: asking the hive to rotate someone failing", who=n.id)
            return False

    def _let_out(self, n, k, hive, dev, ah, vital, now, lethal=False):
        """She is failing past a hard mark (or a step from a lethal line): let go to recovery (economy_minds.md 8.2) - moved
        on at once to the best free place of recovery that treats the failing vital on her own deck within LET_OUT_R (the
        same hall or the next); farther, on another deck, none free - or a step from death, whatever the kind - set down
        safely beside the device, and `tended` there while the hive sends a Keeper to take her to one (_release: _tend).
        Returns True (she is out of this device)."""
        H = getattr(self, "H", None)
        if H is None:
            return False
        name = n.d.get("name") or n.id
        # (watched a while: a death soon after the floor let her out is said aloud - hooks.on_death, FLOOR_WATCH)
        n.hollow_floor = (round(_f(now), 1), dev.get("kind"), vital, bool(lethal))
        if not lethal:
            for d2 in self.recovery_places(hive, vital, n.id, dev, near=LET_OUT_R, body=n.body):
                if self.transfer(n, d2["id"], None, None) is None:
                    H.log("%s was failing in %s (%s): moved on to %s." % (name, k.noun, vital, KINDS[d2["kind"]].noun),
                          hive.get("id"))
                    return True
        self.release(n, "floor")
        H.log("%s was failing in %s (%s): let out beside it." % (name, k.noun, vital), hive.get("id"))
        return True

    def recovery_places(self, hive, vital=None, nid=None, frm=None, near=None, body=None):
        """The free places of recovery for a body failing on `vital` (None: any), best first (economy_minds.md 8.2): those
        on her own deck, then by the kind's rank for the vital (recovery_kinds; body: her live body - whether a part of her
        still bleeds counts), then the nearest.  Only those that would take her now: up, on a deck with power, a free place
        for nid.  frm: the device she is in or a position; near: only those on that deck within so many metres."""
        gen = gen_of(hive)
        bleeding = body is not None and _f(body.total_bleed()) > 0.0
        rank = {k: i for i, k in enumerate(recovery_kinds(vital, gen, bleeding))}
        at, deck, here = None, None, None
        if isinstance(frm, dict):
            at, deck, here = frm.get("a"), KS.deck_index(frm), frm.get("id")
        elif frm is not None:
            at, deck = frm, self._deck_of(hive, frm)
        out = []
        for d in ((hive or {}).get("devices") or {}).values():
            r = rank.get(d.get("kind"))
            if r is None or d.get("id") == here or not self._up(hive, d) or self.free_slot(d, nid) is None:
                continue
            a = d["a"]
            dist = math.dist(a, at) if at is not None else 0.0
            same = deck is None or KS.deck_index(d) == deck
            if near is not None and (not same or dist > near):
                continue
            out.append((0 if same else 1, r, dist, str(d.get("id")), d))
        out.sort(key=lambda e: e[:4])
        return [e[4] for e in out]

    def _room(self, hive, dev, nid=None):
        """How many of its places stand empty for one like her (slot_ok: a kind may keep some for others)?"""
        sm = self.s.npcs.index.get(nid) if nid else None
        return sum(1 for i, o in enumerate(dev.get("occ") or ()) if not o and slot_ok(hive, dev, i, sm))

    def _deck_of(self, hive, pos):
        """The deck (kindspec.deck_index's 0..2) of a position in the hive - the surface reads as deck 1, a hive of the
        first generator has one."""
        if gen_of(hive) < 2:
            return 0
        try:
            from . import background as BG
            return max(1, min(3, int(BG.deck_at(hive, pos) or 1))) - 1
        except Exception:
            errors.report("a Hollow device: which deck a place lies on", who=(hive or {}).get("id"))
            return 0

    def mends(self, hive, now):
        """Has this hive a Mending Arbour that would take a broken bone now?  (Looked for once a game hour.)"""
        hid = hive.get("id")
        t, got = self._mender.get(hid) or (None, False)
        if t is None or not 0.0 <= now - t < GAME_HOUR:
            got = bool((KS.SPECS.get(MENDER) or {}).get("live")) and any(
                d.get("kind") == MENDER and self._up(hive, d) for d in (hive.get("devices") or {}).values())
            self._mender[hid] = (now, got)
        return got

    def _up(self, hive, dev):
        """Would this place of recovery do its work now: whole, on, its deck not dark - and for a pod that stops her clock
        the hive's power (without it she only lies in it)?"""
        if dev.get("broken") or not dev.get("on", True):
            return False
        k = KINDS.get(dev.get("kind"))
        if k is None or (k.stasis and _f(hive.get("power", 1.0), 1.0) <= 0.05):
            return False
        if gen_of(hive) >= 2:
            failed = ((hive.get("eco") or {}).get("power") or {}).get("failed")
            if isinstance(failed, list) and len(failed) == 3 and failed[KS.deck_index(dev)]:
                return False
        return True

    # ------------------------------------------------------------------ tended (the record and its rules: "tended" above)
    def _tend_record(self, ah, why, vital, now):
        """Her `tended` record as she comes out of a device (ah: the hold she had) - None when nothing asks for one."""
        if why in ("death", "transfer", "admin", "capture") or not (vital or why in TENDED_OUT):
            return None
        return {"v": vital, "why": why, "t": round(_f(now), 1), "hive": ah.get("hive"), "dev": ah.get("dev"),
                "kind": ah.get("kind"), "to": None, "ot": None}

    def _tend(self, n, hive, ah, why):
        """She is out of the device (in the world, set down beside it): the floor stays on her from this very moment, and -
        her body failing, the hive's own doing - a Keeper is sent for her."""
        now = self._now()
        # (the vital the floor let her go on - before a step that would have failed her, her body may still be well: the flag
        #  is the floor's, and stands until somebody asks about her)
        vital = (_fail_v(n.d.get("failing")) if why == "floor" else None) or failing(self.H, n)
        td = self._tend_record(ah, why, vital, now)
        if td is None:
            return None
        n.d["tended"] = td
        n.tend_rt = None
        self.tended.add(n.id)
        if why != "floor":
            # (the floor lets her out in the bodies' own phase of a tick: that tick's Devices.step - _tend_step - has her
            #  before her body takes another step; any other way out may come after it, so she is seen to here)
            self._tend_body(n, td, 0.0, self._within(hive, n.pos))
        if vital and why in FETCHED_OUT and not vital_clear(n.body):
            self._fetch(hive, n.id, td, vital, now, n.pos, n.body)
        sm = self.s.npcs.index.get(n.id)
        if sm is not None:
            sm["tended"] = dict(td)
        return td

    def _tend_end(self, nid, n=None):
        """The record gone: from her, the index and the watch."""
        self.tended.discard(nid)
        if n is not None:
            n.d.pop("tended", None)
            n.tend_rt = None
        sm = self.s.npcs.index.get(nid)
        if sm is not None:
            sm.pop("tended", None)

    def _tend_over(self, n, td):
        """Is it over for a woman in the world (the ends named above)?"""
        tk = n.d.get("taken")
        if not n.alive or not isinstance(tk, dict) or tk.get("hive") != td.get("hive"):
            return True
        ah = n.d.get("ahold")
        if ah:
            # (a working device takes only a body that is clear; one she only passes through is not where she stays)
            k = KINDS.get(ah.get("kind"))
            return not getattr(k, "passage", False)
        if n.d.get("display") or tk.get("stage") == "pen":
            return failing(self.H, n) is None
        return False

    def _within(self, hive, pos):
        """Does pos lie within the hive's walls?  (A stand-in's hive, or one whose plan is not there: it does.)"""
        fn = getattr(self.H, "inside", None)
        if hive is None or not callable(fn):
            return hive is not None
        return bool(fn(hive, pos, 1.0))

    def _tend_step(self, dt):
        """Every tick, after the bodies of the world have had their step: whoever came back into it told what the hive did
        meanwhile (_back), and the floor on every let-out woman - once a clock second for one at rest, each tick while she
        bleeds."""
        now = self._now()
        step = max(0.0, _f(dt)) * _f(self.s.clock.scale, 1.0)
        # (by the records themselves: one back in the world this very tick - or after a load - is watched from its first
        #  step on.  Out of the world her body stands still: _round has her)
        out = self._out
        for n in [n for n in self.s.npcs.active.values() if n.d.get("tended") is not None or n.id in out]:
            nid = n.id
            try:
                self._back(n)
                td = n.d.get("tended")
                if td is None:
                    continue
                if not isinstance(td, dict) or self._tend_over(n, td):
                    self._tend_end(nid, n)
                    continue
                self.tended.add(nid)
                rt = self._tend_rt(n, td)
                rt["acc"] += step
                if rt["acc"] < 1.0 and not n.body.total_bleed() > 0.0:
                    continue
                if now >= rt["wt"]:
                    rt["wt"] = now + 1.0
                    rt["walls"] = self._within(self.H.hives.get(td.get("hive")), n.pos)
                acc, rt["acc"] = rt["acc"], 0.0
                self._tend_body(n, td, acc, rt["walls"])
            except Exception:
                errors.report("a Hollow device: the floor on a woman let out", who=nid)

    def _tend_rt(self, n, td):
        """The guard's own notes on her (runtime, never saved): the most each vital may come to from here on, her wounds'
        bleeding and her core as the guard last left them.  Made when she is let out, or when she is back in the world -
        then with the marks her record kept (td["top"]: what was past its hard mark when the guard last saw her)."""
        rt = getattr(n, "tend_rt", None)
        if rt is None or rt.get("t") != td.get("t"):
            b = n.body
            need = vital_needs(b)
            if isinstance(td.get("top"), dict):
                need = {v: min(need[v], _f(td["top"].get(v))) for v in need}
            for _, p in body_parts(b):
                if _f(p.get("bleed")) > 0.0:
                    p["dressed"] = True              # (the wounds she came out with: bound - each clots five times as fast)
            rt = n.tend_rt = {"t": td.get("t"), "acc": 0.0, "wt": -1e18, "walls": True, "core": _f(b.temp, 37.0),
                              "cap": {v: min(max(FLOOR[v][2], need[v]), FLOOR[v][3] - TEND_SHORT[v]) for v in FLOOR},
                              # part -> [its bleeding, how much of it is of the wounds she came out with]; what the
                              # others - somebody's, after - have shed since (a share of her blood)
                              "bled": {k: [_f(p.get("bleed"))] * 2 for k, p in b.parts.items() if _f(p.get("bleed")) > 0.0},
                              "theirs": 0.0}
        return rt

    def _tend_body(self, n, td, step, walls):
        """The floor on a let-out woman's body, after a step of it of `step` clock seconds (the rules: "tended" above).
        walls: she lies within the hive."""
        b = n.body
        rt = self._tend_rt(n, td)
        cap = rt["cap"]
        gh = max(0.0, step) / GAME_HOUR
        self._tend_blood(b, rt, max(0.0, step))
        b.dehyd = min(b.dehyd, cap["water"])
        b.starve = min(b.starve, cap["food"])
        b.spo2 = max(b.spo2, 98.0 - cap["air"])
        b.breath = max(b.breath, 0.9)                # (no step ends with water over her head: a breath lasts 25 s)
        lo, hi = 37.0 - cap["cold"], 37.0 + cap["heat"]
        t = _f(b.temp, 37.0)
        if walls:
            for f in ("hunger", "thirst"):
                v = _f(getattr(b, f))
                if v > FED_MAX:
                    setattr(b, f, max(FED_MAX, v - TEND_FEED * gh))
            if t < HALL_BAND[0]:
                t = max(t, min(HALL_BAND[0], rt["core"] + TEND_WARM * gh))
            elif t > HALL_BAND[1]:
                t = min(t, max(HALL_BAND[1], rt["core"] - TEND_WARM * gh))
        b.temp = rt["core"] = clamp(t, lo, hi)
        need = vital_needs(b)
        for v in cap:
            cap[v] = max(FLOOR[v][2], min(cap[v], need[v]))       # (as she mends, so does the mark she is held to)
        td["top"] = {v: round(cap[v], 4) for v in cap if cap[v] > FLOOR[v][2]}

    def _tend_blood(self, b, rt, step):
        """Her blood, held (_tend_body): the wounds she came out of the device with never take her loss past her mark, nor
        within the longest step of a lethal one; what somebody else's have shed since comes on top of it."""
        bled, bmax = rt["bled"], max(1.0, _f(b.blood_max, 1.0))
        theirs = 0.0
        for name, p in b.parts.items():
            now = _f(p.get("bleed"))
            was, mine = bled.get(name) or (0.0, 0.0)
            if now <= 0.0:
                bled.pop(name, None)
                continue
            if now < was:
                mine *= now / was                    # (it clots, the one wound as the other)
            bled[name] = [now, min(mine, now)]
            theirs += now - bled[name][1]
        rt["theirs"] += theirs * step / bmax
        door = {id(p) for _, p in body_parts(b)}     # (the parts a device may see to: a wound elsewhere is only reckoned with)
        shut = [(name, b.parts[name]) for name in bled if id(b.parts[name]) in door and bled[name][1] > 0.0]
        rest = sum(m for name, (_, m) in bled.items() if id(b.parts[name]) not in door)
        most = min(rt["cap"]["blood"], FLOOR["blood"][3] - TEND_SHORT["blood"] - rest * TEND_STEP / bmax) + rt["theirs"]
        b.blood = max(b.blood, bmax * (1.0 - most))
        own = sum(bled[name][1] for name, _ in shut)
        room = max(0.0, (b.blood - bmax * (1.0 - most)) / TEND_STEP - rest)
        if own > room:
            for name, p in shut:                     # (held shut: only what the longest step may take is let through)
                gone = bled[name][1] * (1.0 - room / own)
                p["bleed"] = max(0.0, p["bleed"] - gone)
                bled[name] = [p["bleed"], bled[name][1] - gone]

    def _fetch(self, hive, nid, td, vital, now, pos, body=None):
        """The hive told to take a let-out woman to recovery: an order for a Keeper (prio 3, why "failing": above everything
        else a Keeper does) to the best free place that treats her vital (recovery_places), not one other such orders fill
        already.  One that stands for her is kept while its place can still take her - counting those sent there before
        her, while there is another - or a Keeper is carrying it out; only its time is renewed: never dropped from under a
        Keeper on its way.  Returns the order, or None: no place is free (she is asked for again in TEND_EVERY - and stays
        tended)."""
        td["ot"] = round(_f(now), 1)
        if not isinstance(hive, dict) or hive.get("dead"):
            return None
        orders = [o for o in hive.get("orders") or () if isinstance(o, dict)]
        kinds = recovery_kinds(vital, gen_of(hive))

        def kept(o):
            o["t"] = round(_f(now), 1)
            td["to"] = o["to"]
            return o
        stands = None
        for i, o in enumerate(orders):
            if o.get("id") != nid or _f(o.get("prio"), 1.0) < 3.0:
                continue
            hv, d2 = self.get(o.get("to")) if isinstance(o.get("to"), str) else (None, None)
            claimed = bool(o.get("by")) and now - _f(o.get("bt"), -1e18) < 90.0
            if _failing_order(o) and hv is hive and d2.get("kind") in kinds and self._up(hive, d2) \
                    and (claimed or self.free_slot(d2, nid) is not None):
                before = sum(1 for x in orders[:i] if x.get("to") == o["to"] and _failing_order(x))
                if claimed or before < self._room(hive, d2, nid):
                    return kept(o)
                stands = o
            if claimed and not _failing_order(o):
                return None                          # (being taken to the warmth of a lit pen: economy's; from there on)
        spoken = collections.Counter(o.get("to") for o in orders if o.get("id") != nid and _failing_order(o))
        places = self.recovery_places(hive, vital, nid, pos, body=body)
        open_ = [d for d in places if self._room(hive, d, nid) > spoken.get(d["id"], 0)]
        if stands is not None and not open_:
            return kept(stands)
        td["to"] = None
        for d2 in open_ or places:
            from . import cantor as CANTOR
            got = CANTOR.order(hive, {"id": nid, "to": d2["id"], "why": "failing", "t": round(_f(now), 1), "prio": 3})
            if isinstance(got, dict):
                td["to"] = d2["id"]
                return got
            return None                              # (an order above it stands for her)
        return None

    # ------------------------------------------------------------------ the round: women no device holds just now
    def _round(self, now):
        """Once a real second: what the framework keeps for the women who were in its devices and are not held now - the
        hive's captives in its niches, loose or let out, and those who are free again.  Their med records (the drift in a
        niche is the beat's: manager, beat2):
        * a captive back in the world carries on from what the index kept while she was out of it (her own record is older:
          written when she left it), never from before;
        * one taken again: what her last stay left is reckoned up to that moment (dev_cradle.retaken), then drifts here;
        * a free woman's is brought up to date (dev_cradle.fade) - days out of the world at once;
        * what the deficits do to her body while they last (_deficits).
        And the let-out: their records kept in step with the index, a Keeper sent for while they fail (_fetch) - out of the
        world, straight to the best place of recovery."""
        from . import dev_cradle as DCR
        mgr = self.s.npcs
        idx, act = mgr.index, mgr.active
        secs = max(0.0, now - self._round_t) if self._round_t is not None else 0.0
        self._round_t = now
        out, caps = {}, set()
        for hive in list(getattr(self.H, "hives", {}).values()):
            v2 = gen_of(hive) >= 2
            for nid in list(hive.get("captives") or ()):
                sm = idx.get(nid)
                if not isinstance(sm, dict) or not sm.get("alive"):
                    continue
                caps.add(nid)
                n = act.get(nid)
                try:
                    if n is None:
                        self._round_out(DCR, hive, nid, sm, v2, now, out)
                    else:
                        self._back(n)
                        self._round_in(DCR, hive, n, sm, v2, now, secs)
                except Exception:
                    errors.report("a Hollow device: a captive no device holds", who=nid)
        for nid in self._caps - caps:
            sm = idx.get(nid)
            if nid not in act and isinstance(sm, dict) and sm.get("alive") and isinstance(sm.get("med"), dict):
                DCR.fade(sm["med"], now)            # (got away out of anyone's sight: free from now on)
        self._out, self._caps = out, caps
        for n in list(act.values()):
            med = n.d.get("med")
            if not isinstance(med, dict) or isinstance(n.d.get("taken"), dict) or not n.alive:
                continue
            try:
                self._round_free(DCR, n, med, now, secs)
            except Exception:
                errors.report("a Hollow device: a woman who got away", who=n.id)
        for nid in list(self.tended):
            if nid not in act and not isinstance((idx.get(nid) or {}).get("taken"), dict):
                self._tend_end(nid)                 # (away from the hive while nobody saw)

    def _back(self, n):
        """A captive the last round had out of the world, now in it: what the index kept meanwhile is the later word - her
        med record (no device's: held, her kind settles it - dev_cradle.settle and its like) and whether she is tended."""
        if n.id not in self._out:
            return
        kept = self._out.pop(n.id)
        sm = self.s.npcs.index.get(n.id)
        if sm is None:
            return
        if isinstance(kept, dict) and not n.d.get("ahold"):
            med = n.d["med"] = dict(n.d.get("med") or {}, **kept)
            sm["med"] = dict(med)
        td = sm.get("tended")
        if isinstance(td, dict):
            n.d["tended"] = dict(td)
        elif n.d.pop("tended", None) is not None:
            self.tended.discard(n.id)

    def _round_in(self, DCR, hive, n, sm, v2, now, secs):
        """One captive in the world (_round)."""
        tk = n.d.get("taken") if isinstance(n.d.get("taken"), dict) else {}
        med = n.d.get("med")
        if isinstance(med, dict):
            held = bool(n.d.get("ahold"))
            if "ft" in med:
                DCR.retaken(med, _f(tk.get("t"), now))
                sm["med"] = dict(med)
            if v2 and med.get("tone") is None:
                med["tone"] = KS.MED_DEFAULTS["tone"]
            if not held:
                if v2 and bones(n, med):
                    sm["med"] = dict(med)
                _deficits(n.body, med, secs)
        td = n.d.get("tended")
        if not isinstance(td, dict):
            sm.pop("tended", None)
            return
        self.tended.add(n.id)
        if td.get("why") in FETCHED_OUT and tk.get("stage") == "loose" and not n.d.get("ahold") \
                and now >= _f(td.get("ot"), -1e18) + TEND_EVERY:
            vital = failing(self.H, n)
            if vital:
                self._fetch(hive, n.id, td, vital, now, n.pos, n.body)
        sm["tended"] = dict(td)

    def _round_out(self, DCR, hive, nid, sm, v2, now, out):
        """One captive out of the world (_round): her body stands still in her record, her med record is the index's."""
        tk = sm.get("taken") if isinstance(sm.get("taken"), dict) else {}
        med = sm.get("med")
        if isinstance(med, dict):
            if "ft" in med:
                DCR.retaken(med, _f(tk.get("t"), now))
            if v2 and med.get("tone") is None:
                med["tone"] = KS.MED_DEFAULTS["tone"]
        out[nid] = med if isinstance(med, dict) and tk.get("stage") != "held" else None
        td = sm.get("tended")
        if not isinstance(td, dict):
            return
        self.tended.add(nid)
        vital = _fail_v(sm.get("failing"))
        if tk.get("stage") != "loose":
            hv, dev = self.get(tk.get("dev")) if tk.get("dev") else (None, None)
            if vital is None or getattr(KINDS.get((dev or {}).get("kind")), "recovery", False):
                self._tend_end(nid)
            return                                  # (failing in a niche: the Cantor's to move, as anyone there)
        if vital is None or td.get("why") not in FETCHED_OUT or now < _f(td.get("ot"), -1e18) + TEND_EVERY:
            return
        # (nobody is there to see it: no Keeper's walk to wait for - but only while the hive has hands to do it)
        td["ot"] = round(now, 1)
        if hive.get("dead"):
            return
        for d2 in self.recovery_places(hive, vital, nid, sm.get("pos")):
            if self.put_record(nid, d2["id"], None, by=hive.get("cantor"), how="keeper") is None:
                self.H.log("%s was failing: taken to %s." % (sm.get("name") or nid, KINDS[d2["kind"]].noun), hive.get("id"))
                self._tend_end(nid)
                return

    def _round_free(self, DCR, n, med, now, secs):
        """One who is nobody's captive now (_round): what the machines left in her fades (dev_cradle.fade), her bone as her
        body has grown it back; the index knows it too, should a hive take her again out of anyone's sight."""
        if n.d.get("tended") is not None:
            self._tend_end(n.id, n)
        sm = self.s.npcs.index.get(n.id)
        kept = (sm or {}).get("med")
        if isinstance(kept, dict) and _f(kept.get("ft"), -1e18) > _f(med.get("ft"), -1e18):
            med.update(kept)                        # (reckoned out of the world, in the index: the later word)
        _deficits(n.body, med, secs)
        wt = n.d.get("was_taken") if isinstance(n.d.get("was_taken"), dict) else {}
        had = "ft" in med
        if ("inj" in med or "bound" in med) and bones(n, med):
            had = True
        bone = round(n.body.bone_density(), 4)
        grown = abs(_f(med.get("bone"), 1.0) - bone) >= 0.001
        if grown:
            med["bone"] = bone
        if (DCR.fade(med, now, wt.get("back")) or had or grown) and sm is not None:
            sm["med"] = dict(med)

    def _pin(self, n, ah):
        at = ah.get("at")
        if not at:
            return
        n.pos = [float(at[0]), float(at[1]), float(at[2])]
        n.vel = [0.0, 0.0, 0.0]
        n.on_ground = True
        n.fall_start = None
        n.crouch = False
        n.duck = False
        n.sitting = None
        n.sleeping = False
        if ah.get("yaw") is not None:
            n.yaw = float(ah["yaw"])
        n.pose = "hold"

    def step_action(self, n, act, dt):
        """The Held action's step: what she does in it (captive_mind.step) - the look, the struggle, the words."""
        ah = n.d.get("ahold")
        if not ah:
            return
        rt = self._rt(n, self._now())
        self.CM.step(self.H, n, ah, rt, dt)

    def snap(self, n):
        """The snapshot's `hold` for someone held in a device."""
        ah = n.d.get("ahold") or {}
        hive, dev = self.get(ah.get("dev"))
        k = KINDS.get(ah.get("kind")) or Kind
        rt = getattr(n, "ahold_rt", None) or {}
        out = {"k": pose_of(k, ah.get("slot", 0)), "m": rt.get("mode", "enter"), "sg": round(clamp(rt.get("sg", 0.0)), 2),
               "sa": round(clamp(rt.get("sa", 0.0)), 2), "ey": round(clamp(rt.get("ey", 1.0)), 2),
               "at": list(dev["a"]) if dev else None, "f": int(dev.get("f", 0)) if dev else 0, "s": int(ah.get("slot", 0))}
        if dev is not None and isinstance(k, Kind):
            try:
                out.update(k.snap(self.H, dev, ah.get("slot", 0), n, ah) or {})
            except Exception:
                errors.report("a Hollow device: the snapshot", who=n.id)
        return out

    # ------------------------------------------------------------------ the devices' own work
    def step(self, dt):
        """Every tick: the floor on the women let out of a device (_tend_step: their bodies have just had this tick's
        step); state pushes that waited; the panel engine's live tick (panel.tick_live paces itself to 0.5 real s: the
        overload fuses, the sparkline rings, every open panel's changed values - and a panel whose player walked off, died
        or whose device is gone closed, hdev_close); once a real second the round (_round: the women no device holds now)
        and the held who left the world forgotten."""
        tt = self._tt()
        self._tend_step(dt)
        if self.dirty:
            for did in list(self.dirty):
                if tt - self.pushed.get(did, -1e9) >= PUSH_MIN:
                    self.push(did)
        try:
            PANEL.tick_live(self)
        except Exception:
            errors.report("a Hollow device panel: the live tick")
        if tt - self._t1 >= 1.0:
            self._t1 = tt
            try:
                self._round(self._now())
            except Exception:
                errors.report("a Hollow device: the round of the women no device holds")
            # held people who left the world without being let go (released past the radius): forget them here
            for nid in list(self.held):
                if nid not in self.s.npcs.active:
                    self.held.discard(nid)

    def work(self, hive, dtc, now):
        """The devices of one hive at work over dtc clock seconds (the manager calls this: often near the player, seldom
        far away); background occupants (out of the world) are run here too."""
        mgr = self.s.npcs
        for dev in (hive.get("devices") or {}).values():
            k = KINDS.get(dev["kind"])
            if k is None:
                continue
            try:
                if k.work(self.H, hive, dev, dtc, now):
                    self.touch(dev)
            except Exception:
                errors.report("a Hollow device at work", who=dev.get("id"))
            for slot, nid in self.occupants(dev):
                if nid in mgr.active:
                    continue
                sm = mgr.index.get(nid)
                if sm is None or not sm.get("alive"):
                    dev["occ"][slot] = None              # (died, or the record is gone: the place is free)
                    self._leftovers(hive, dev, slot, nid, None, None, "death" if sm is not None else "gone")
                    self.touch(dev)
                    continue
                clk, inw = self.her_clock(nid, dev)     # (the world had her last: from there, not from the beat's start)
                try:
                    k.bg(self.H, hive, dev, slot, nid, sm, dtc if clk is None or not inw else clamp(now - clk, 0.0, GAME_DAY),
                         now)
                except Exception:
                    errors.report("a Hollow device: a background occupant", who=nid)
                if sm.get("failing") and getattr(k, "recovery", False) and not k.stasis:
                    self._mend_record(hive, dev, slot, nid, sm, now)

    def _mend_record(self, hive, dev, slot, nid, sm, now):
        """A failing woman out of the world in a place of recovery whose body is not frozen (a Hush Cradle): her body, kept
        in her record, mends as the body itself would there (mend_saved_body) for the time she has lain in it; once every
        vital is back under clear the floor's flag is gone - she is fit to be moved on.  A record read and written once a
        game hour at most (MEND_EVERY).  True when the flag went."""
        fl = sm.get("failing")
        if not isinstance(fl, dict):
            fl = sm["failing"] = {"v": _fail_v(fl) or "failing", "t": round(_f(now), 1)}
        if _f(now) - _f(fl.get("chk"), -1e9) < MEND_EVERY:
            return False
        fl["chk"] = round(_f(now), 1)
        mgr = self.s.npcs
        try:
            rec = mgr.load_record(nid)
            ah = (rec or {}).get("ahold") or {}
            if rec is None or ah.get("dev") != dev["id"] or not isinstance(rec.get("body"), dict):
                return False
            # (from when her record last saw her body: put in out of the world, or out of the world since her last tick)
            since = max(_f(ah.get("t"), now), _f(ah.get("last"), -1e9), _f(fl.get("m"), -1e9))
            mend_saved_body(rec["body"], min(GAME_DAY, max(0.0, _f(now) - since)))
            fl["m"] = round(_f(now), 1)
            body = _SavedBody(rec["body"])
            done = vital_clear(body)
            if done:
                sm.pop("failing", None)
                rec.pop("failing", None)
            else:
                rec["failing"] = {"v": vital_level(body)[1] or fl.get("v"), "t": fl.get("t"), "m": fl["m"]}
                fl["v"] = rec["failing"]["v"]
            mgr._write(rec)
            return done
        except Exception:
            errors.report("a Hollow device: mending a failing woman's record", who=nid)
            return False

    # ------------------------------------------------------------------ panels
    def open_panel(self, conn, cell, reopen=False, focus=None, tab=None):
        """Open a device's panel for a browser (panel v2: CONTROLS 2.2 - panel.send_open): from USE_R + 1 m of its
        anchor or a console cell - or, reopen (a browser asking again for the panel it still shows, after a reconnect:
        hollow.rejoin), from as far as a panel stays open (PANEL_R); beyond that it is told to close it (hdev_close), so
        no panel is left on its screen that the server no longer takes acts from.  focus/tab: the place and the tab to
        show (a held woman's menu sends her place and the Held tab)."""
        try:
            c = (int(cell[0]), int(cell[1]), int(cell[2]))
        except (TypeError, ValueError, IndexError):
            return None
        return PANEL.send_open(self, conn, c, first=not reopen, focus=focus, tab=tab, reopen=reopen)

    def panel_spec(self, hive, dev, viewer=None):
        """The device's hdev_open (panel v2, pv 2: CONTROLS 2.1) - one renderer for every kind: its own table, else the
        legacy adapter's from its v1 hooks (panel.legacy_controls)."""
        return PANEL.spec(self.H, hive, dev, None, D=self)

    def send_panel(self, conn, cell, first=False):
        """The panel sent (again) to a browser that has it open (panel.send_open: the offers recorded with it)."""
        return PANEL.send_open(self, conn, tuple(cell), first=first)

    def log(self, dev, key, tone=0, **params):
        """A telemetry entry on the device's panel log (panel.log, CONTROLS 2.13: runtime only, never saved)."""
        try:
            return PANEL.log(self, dev, key, tone, **params)
        except Exception:
            errors.report("a Hollow device panel: a log entry", who=(dev or {}).get("id"))
            return None

    def verb_refusal(self, conn, dev, k, a, slot):
        """Why a player's panel verb would not be passed on (None: it would) - the first three steps of the guard's order
        of refusal (wave 0's, CONTROLS 3.3), on the panel v2 offers: not a declared player's verb of the kind (any other
        word, a verb of another kind, the hive's own - read from its table, or the legacy adapter's), no panel of this
        device open on this connection, or not offered in the view it was last sent (disabled, not ready, another
        place's, another tab's).  The engine (panel.act) runs these and the rest itself."""
        try:
            _k, C = PANEL.kind_of(dev, self.H, None)
            declared = C.classes.get(a) if isinstance(a, str) else None
        except Exception:
            declared = (getattr(k, "verbs", None) or {}).get(a) if isinstance(a, str) else None
        if declared not in VERB_CLASSES:
            return "not a declared player's verb"
        off = self.offers.get(id(conn))
        try:
            anchor, entries = tuple(off[0]), off[1]       # (a panel.Offer reads as wave 0's (anchor, {(verb, place)}))
        except Exception:
            return "no panel of this device open"
        if anchor != tuple(dev["a"]) and self.by_console.get(anchor) != dev.get("id"):
            return "no panel of this device open"         # (another device's panel - or this one's, from a console)
        if (a, verb_slot(slot)) not in entries:
            return "not offered"
        return None

    def _refused(self, k, a, why):
        """Count a refused verb (REFUSED, bounded: past REFUSED_WORDS distinct words at one kind its rest count as one, so
        junk sent to one kind never hides another's) and log it once per
        kind and reason (errors.note: a line, not a traceback - a browser sending junk cannot flood the console)."""
        kd = getattr(k, "kind", "?")
        word = (a if isinstance(a, str) else repr(a))[:40]
        key = (kd, word, why)
        if key not in REFUSED and sum(1 for x in REFUSED if x[0] == kd) >= REFUSED_WORDS:
            key = (kd, "...", why)
        REFUSED[key] = REFUSED.get(key, 0) + 1
        errors.note(("hollow-verb", kd, why), "[hollow] a panel verb refused on %s (%s): %r - and any more like it, counted "
                    "in devices.REFUSED" % (kd, why, word))

    def on_message(self, conn, msg):
        """The panel's messages (CONTROLS 2.1: hdev_open, hdev_focus, hdev_act, hdev_cfg, hdev_preset, hdev_find,
        hdev_close), routed to the panel engine (panel.on_message: the guard's order of refusal, the monitor, the alarm
        door - steps 1-5 never reach a kind).  True when the message was one of them."""
        if not isinstance(msg, dict) or msg.get("t") not in PANEL.PANEL_MESSAGES:
            return False
        try:
            PANEL.on_message(self, conn, msg)
        except Exception:
            errors.report("a Hollow device panel: %s" % msg.get("t"))
        return True

    def _act_mark(self, dev):
        """What a player's verb is held to (_act_kept): the device's switch, its harsh levers (in its st, and in each
        occupant's hold in the world), who is in it, their bodies."""
        mgr = self.s.npcs
        k = KINDS.get(dev.get("kind")) or Kind
        harsh = getattr(k, "harsh", None) or {}
        st = dev.get("st") or {}
        bodies, holds = {}, {}
        for slot, nid in self.occupants(dev):
            n = mgr.active.get(nid)
            if n is not None:
                bodies[nid] = body_mark(n.body)
                ah = n.d.get("ahold") or {}
                holds[nid] = {key: copy_val(ah.get(key)) for key in harsh}      # (a lever kept per occupant, in her hold)
        return {"on": dev.get("on", True), "st": {key: copy_val(st.get(key)) for key in harsh}, "st_all": copy.deepcopy(st),
                "occ": list(dev.get("occ") or ()), "bodies": bodies, "holds": holds}

    def _act_kept(self, k, hive, dev, verb, mark):
        """A player's verb never starts or intensifies anything done to her (the safety layer: whatever the kind's act did):
        the device switched on again, a lever of Kind.harsh moved its harsh way, someone put in, a body made worse in any
        vital or wounded - each is put back at once, counted in GUARDED and said once per kind and verb (the kind's bug).
        And by its class: an info or a cosmetic verb changes nothing in the device's st; a care verb may lower any of it,
        but whatever it raises (or changes that is not a number) must be a lever declared gentle that way (harsh: "down").
        Returns what was put back."""
        put = []
        kd = getattr(k, "kind", "?")
        try:
            if not mark["on"] and dev.get("on", True):
                dev["on"] = False
                put.append("switched on")
            st = dev.setdefault("st", {})
            harsh = getattr(k, "harsh", None) or {}
            cls = (getattr(k, "verbs", None) or {}).get(verb)
            if cls in ("info", "cosmetic") and st != mark["st_all"]:
                st.clear()
                st.update(copy.deepcopy(mark["st_all"]))         # (it only shows something, or its looks: nothing else)
                put.append("st")
            elif cls == "care":
                for key in sorted(set(st) | set(mark["st_all"]), key=str):
                    if key in harsh:
                        continue                                # (a declared lever: below, its own way)
                    was, now_ = mark["st_all"].get(key), st.get(key)
                    if harsher(was, now_, "up"):
                        if key in mark["st_all"]:
                            st[key] = copy.deepcopy(was)
                        else:
                            st.pop(key, None)
                        put.append("st.%s" % key)
            for key, way in harsh.items():
                was, now_ = mark["st"].get(key), st.get(key)
                if harsher(was, now_, way):
                    if was is None:
                        st.pop(key, None)
                    else:
                        st[key] = was
                    put.append("st.%s" % key)
            for nid, levers in mark.get("holds", {}).items():
                n = self.s.npcs.active.get(nid)
                ah = (n.d.get("ahold") if n is not None else None) or {}
                if ah.get("dev") != dev.get("id"):
                    continue
                for key, way in harsh.items():
                    was = levers.get(key)
                    if harsher(was, ah.get(key), way):
                        if was is None:
                            ah.pop(key, None)
                        else:
                            ah[key] = was
                        put.append("her %s" % key)
            occ = dev.get("occ") or []
            for slot, nid in list(enumerate(occ)):
                if nid and (slot >= len(mark["occ"]) or mark["occ"][slot] != nid):
                    n = self.s.npcs.active.get(nid)
                    if n is not None:
                        self.release(n, "admin")
                    else:
                        self.release_record(nid, "admin")
                    if 0 <= slot < len(occ) and occ[slot] == nid:
                        occ[slot] = None
                    put.append("put in")
            for nid, m in mark["bodies"].items():
                n = self.s.npcs.active.get(nid)
                if n is not None and m is not None:
                    for what in hold_marks(n.body, m, hard=False):
                        put.append("her %s" % what)
        except Exception:
            errors.report("a Hollow device: holding a panel verb to its word", who=dev.get("id"))
        if put:
            for what in put:
                key = (kd, "act:%s" % verb, what)
                GUARDED[key] = GUARDED.get(key, 0) + 1
            errors.note(("hollow-verb-harsh", kd, str(verb)[:40]), "[hollow] the player's %r on %s went past what a panel "
                        "verb may do (%s): put back - the kind's bug" % (verb, kd, ", ".join(put)))
            self.touch(dev, now=True)
        return put

    def free_slot_by(self, hive, dev, slot, by, conn=None, level=None):
        """Someone (the player's panel, a rescuer) lets the occupant of slot out - the RX rule first (every way out
        returns what the device holds of her body: _leftovers), then the hive's alarm through the one door
        (manager.on_freed -> alarm.raise_alarm: freed 0.35; level: the alarm of one woman of a mass release after the
        first - CONTROLS 3.7's 0.35 + 0.10 (n - 1); nothing at all in creative mode)."""
        try:
            slot = int(slot)
        except (TypeError, ValueError):
            return False
        occ = dev.get("occ") or ()
        if not (0 <= slot < len(occ)) or not occ[slot]:
            return False
        nid = occ[slot]
        mgr = self.s.npcs
        why = "freed" if by == self.s.player.id else "rescued"
        n = mgr.active.get(nid)
        if n is not None:
            self.release(n, why, by, conn)
        else:
            self.release_record(nid, why, by, conn)
        try:
            if level is None:
                self.H.on_freed(hive, nid, by, dev)
            else:
                try:
                    self.H.on_freed(hive, nid, by, dev, level=level)
                except TypeError:                   # (a stand-in manager without levels: the single release's)
                    self.H.on_freed(hive, nid, by, dev)
        except Exception:
            errors.report("the Hollow: someone freed", who=nid)
        return True

    # ------------------------------------------------------------------ breaking and power
    def on_block_broken(self, x, y, z, bid, meta, tile, cause):
        hive, dev = self.at((x, y, z))
        if dev is None or tuple(dev["a"]) != (x, y, z):
            return
        for slot, nid in self.occupants(dev):
            n = self.s.npcs.active.get(nid)
            if n is not None:
                self.release(n, "gone")
            else:
                self.release_record(nid, "gone")
        dev["on"] = False
        dev["broken"] = True
        self.touch(dev, now=True)

    def power_fail(self, hive, devs=None):
        """The hive's power gave out: every device that needs it lets go of whom it holds (stasis pods open, frames
        unclamp...).  The kinds that hold without power (cocoons, crowns) keep them."""
        for dev in devs or (hive.get("devices") or {}).values():
            k = KINDS.get(dev["kind"])
            if k is None or not k.holds or not getattr(k, "needs_power", True):
                continue
            for slot, nid in self.occupants(dev):
                n = self.s.npcs.active.get(nid)
                if n is not None:
                    self.release(n, "power")
                else:
                    self.release_record(nid, "power")


# ====================================================================== the kinds
def load_kinds():
    """Import the device kinds: dev_basic (every kind's bones) first, then every dev_<kind>.py module, which registers its
    full kind over the basic one.  A module that fails to import is reported and its basic kind stays.

    When a dev_ module is the first of the Hollow anyone imports, this runs in the middle of that import: the module, and
    dev_basic it may have come by, stand half made in sys.modules, and every kind that takes a name from them would fail.
    So the half made are set aside and loaded anew with the rest; the first import then runs to its end on a copy nobody
    keeps (importlib hands out what sys.modules holds), and what that copy registers is not taken (_TWICE)."""
    import importlib
    import os
    import sys
    half = [m for m, mod in list(sys.modules.items()) if m.startswith(__package__ + ".dev_")
            and getattr(getattr(mod, "__spec__", None), "_initializing", False)]
    for m in half:
        del sys.modules[m]
    try:
        importlib.import_module(__package__ + ".dev_basic")
    except Exception:
        errors.report("the Hollow devices' bones failed to load")
    here = os.path.dirname(os.path.abspath(__file__))
    for fn in sorted(os.listdir(here)):
        if fn.startswith("dev_") and fn.endswith(".py") and fn != "dev_basic.py":
            try:
                importlib.import_module("%s.%s" % (__package__, fn[:-3]))
            except Exception:
                errors.report("a Hollow device kind failed to load: %s" % fn)
    for kind in KS.SPECS:
        if kind not in KINDS:
            try:
                _husk(kind)
            except Exception:                       # (whatever is wrong with one, the others stand)
                errors.report("a Hollow device kind has no class and no husk either: %s" % kind)
    _TWICE.update(half)


class Husk(Kind):
    """What stands for a kind whose module did not load: its row's name, form and places, and nothing at work in it.  It
    takes nobody, whoever a save has in it is let go at once, no hive builds another - and its records are left as they
    are, for the day the module loads again."""
    slots, holds, capacity, recovery, needs_power, verbs = 0, False, False, False, False, {}
    husk = True

    def lamp(self, H, hive, dev):
        return "broken"

    def work(self, H, hive, dev, dtc, now):
        for _slot, nid in H.devices.occupants(dev):
            H.devices.release_record(nid, "gone")            # (in the world: Devices.release, the same way out)
        return False


def _husk(kind):
    """A kind left without its class: a Husk under its name, and the log says so once."""
    row = KS.SPECS[kind]
    row["live"] = False                             # (no hive builds one, and no plan counts on one)
    register(type("Husk_" + kind, (Husk,), {"kind": kind, "label": row["label"], "noun": row["noun"],
                                            "describe": "It is dead: a husk, and nothing in it moves.",
                                            "pose": row["pose"], "slots": row["slots"]}))
    errors.note(("hollow-husk", kind), "[hollow] %s IS A DEAD HUSK: its module sentient/hollow/%s.py did not load (the error "
                "is above). It takes nobody and none will be built until it does." % (row["label"], row["module"]))


load_kinds()
