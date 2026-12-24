"""The Cantor v2's pure parts: the need vector, the wants per kind, a woman's fit for a kind, the bounded greedy
allocation, the shift rosters, a newcomer's first place, the movers' budget and the Cantor's view (economy_minds.md
5.1-5.6, 5.10, 5.12 and 8.4, with integration.md F-1, F-3 and F-10 and the audit's F1(2), F1(4), F2 and 3.4; plan.md
WP-06).

Pure.  Nothing here reads the world, loads a record, looks at a wall clock or draws from the global random: every
function reads a snapshot - plain dicts the Cantor builds from its hive (cantor.py's v2 path, WP-22), the tuning harness
from its model, the tests from fixtures - and the seeded rng it is handed (the Cantor's own: random.Random(hash64(
hive["seed"], "cantor", int(now // 30)))).  The same snapshot and the same seed give the same moves, whatever order the
snapshot lists its women and its devices in (both are sorted by id before the seeded shuffle).  Nothing here imports
the economy: the levels, tags and droughts arrive in the snapshot (economy.needs, economy.view and economy.care_critical
build them, WP-05), so this module and the ledger merge in either order.

    need_vector(lv)            the need vector (5.2), each 0..1, from the hive's levels
    wants(needs, snap)         the want of every kind the allocator staffs (5.3): doctrine weights, by-products, the
                               identity floor of a doctrine's own kinds, the recovery reserve's x0.3 on the draws (5.5)
    fit(c, k, snap)            her fit for a kind (5.4): gate x apt x hist x stay x move
    allocate(snap, now, rng)   one decision (5.5): the floor's asks and the exit rules, the appointments, the needs (a
                               bounded greedy within the movers' budget), the finished sessions -> [Move]
    exits(snap, rng)           the moves already decided before the needs (5.5 step 0) - allocate calls it
    shift_targets(snap)        the workers wanted this shift on each labour line (5.6)
    rosters(snap, rng)         the shift change (5.6): the A/B/C groups, the sleepers to the Somnarium, the pool's fill
    place_one(snap, c, why)    where a woman goes first: the intake (the Lavage, the Carousel, then holding), a failing
                               body (the recovery kinds treating it), a return or anything else (rest: a niche) - the
                               v2 first_station (ECONOMY 4.5)
    movers(ms)                 the movers' budget a decision spends (5.10)
    view(snap, moves)          the Cantor's view for panels (5.12)
    exposure(row), exposure_le(a, b), ANSWERS, answer(key), check_answers(kinds)
                               the hive's answers to resistance (5.11 with the audit's F2) and the proof that each is
                               gentler than the kind it answers

The rules this module applies (each also where it is applied):
  * every pick goes through target_ok again - a woman of 17.9 years or a man in the snapshot is never given a place in
    any kind, by any path (allocate, rosters, place_one, an exit); one somehow held is let go (a Move with no dest);
  * the gates are compiled (audit 3.4): every rule of every kind becomes clauses shared across kinds, each clause is
    evaluated once per woman per decision (a bitmask over the decision's women), and a kind's gate is a few integer
    ANDs - the same answer as kindspec.test (tests/test_hollow_cantor2.py proves it on seeded rules and women);
  * a gate is the kind's entry rule, her body past none of the kind's own stops, no bar, no roster (the off group may
    take a light pass: a grading, a wash, a walk - never a draw), no appointment, not moved for a need within 2 gh;
  * the same gate watched or not (9.5): the entry rule of a woman out of the world reads her body and her feelings -
    nobody sees them - as a body at rest (the DSL's defaults: _unseen), the care-critical relaxation's energy too;
    what the hive knows of her (med, ledger, notes) as ever.  Never an exit, never a stop;
  * F-10: a graded aptitude or a ledger reading (a blood deficit, a titre, a marrow) whose entry's confidence is under
    0.5, or whose entry is stale (3 game days; 2 in an archive hive), or any after a stale:alloc effect, reads as the
    population mean - the gentlest default, no noise (integration F-10 over ECONOMY 5.4's "mean +- noise"; CONTROLS
    4.1.1: a calibration dial never routes anyone to harder work);
  * audit F1(1)/(4): a care-critical drought relaxes a kind's entry gate to its own stops and apt floors at 0.3 - only
    for the hive's own droughts (economy.care_critical: never a tagged one), never while any attribution tag lasts,
    never below rested-lite (energy >= 0.5, strain <= 0.4, no draw within a game day), never for a woman of a roster's
    sleeping group, and never for the Heart (F1(3): a replacement heart always passes the full gate);
  * audit F1(2): while any attribution tag lasts the hive adds no woman and no held hour - the need phase only moves
    women out of a stopped device into another device of the same kind with her session's end kept (re-assignment
    within the roster), an appointment goes only as a swap (one in for one out: into the outgoing woman's own place,
    she leaving in the same decision; the full gate), an exit goes only to a rest, recovery or holding kind, the
    rosters rotate their own groups capped at the last shift's count and take nobody from the pool;
  * audit F2: an answer to resistance lowers her fit for that kind, parts a pair, bars a kind for days or sends her to
    rest - a rest kind whose exposure profile is at most the kind she leaves; never a harsher kind, a longer session or
    a crown ("to crowned labour" is gone; so are 5.11's "re-graded sooner" and "berths before niches", which sent her
    back sooner or into a restraint as an answer); a woman returned from an escape goes to rest (place_one), never to
    a working, draw or crowned kind;
  * the recovery reserve (5.5, 8.4): before a new draw the free recovery slots must cover the draws ending within
    4 gh (each counted once, the draws this decision starts included) - else the draws' wants are x0.3;
  * the movers' budget (5.10) bounds every move but the floor's (prio 3 always goes); a move the budget cannot pay
    waits for the next decision.

The snapshot (a dict; every key optional unless said; a value a woman or device lacks reads as its default):
    now                 clock s (required by allocate: also its argument)
    doctrine, size      the hive's ("archive" makes ledgers stale after 2 game days)
    kinds               {kind: row} - rows shaped as KindSpec rows with their gen-2 values (the 47-kind model);
                        absent: the live registry's gen-2 rows (kindspec.field(k, f, 2))
    levels              the inputs of need_vector (below) and shift_targets; needs (or levels) and wants override
    needs, wants        a need vector / wants already computed (economy.needs gives the needs)
    devices             [{"id", "kind", "deck", "hall", "slots", "free", "on", "jam", "fault", "broken"}]
    cands               every woman the decision may see: {"nid", "sex", "age", "alive", "med", "body" (her live
                        body, None out of the world), "mind" (her feelings, in the world), "ah" (her hold record),
                        "ledger" (hive["ledger"][nid]), "notes" (hive["notes"][nid]), "skills" {skill: 0..1}, "town",
                        "deck", "hall", "world" (in the world), "call" (hushed with a learned call), "dev" and "kind"
                        (where she is), "st" ("new" a newcomer, "hold" in a niche, berth or pen, "done" her session
                        ended, "sess" in a session), "since", "end_t", "moved_t" (clock s), "held_h" (game hours held),
                        "roster" (kind) and "group" ("work", "sleep", "off"), "appt" (in an appointment), "ask"
                        ("done", "failing:<vital>", "replaced", "parted": an ask waiting for her), "waive" (DSL paths
                        waived, F-11), "injured"; of the move standing for her "appt_p" (its prio), "appt_to" (its
                        device), "appt_why", "appt_held" (her place there is hers already); "prep" (the next Heart at
                        her prep seat), "due" ({"t", "why", "kind"}: an exit that came due before and stands)}
    pens                [{"id", "deck", "free", "lit"}]: where an exit ends when every place it leads to is full
    shift_wait          the shift change's moves still waiting (_waiting)
    dt, ahead           clock s since the last decision (the roll clauses) / how far this one looks ahead for the women
                        out of the world (a session that ends by then is planned for now)
    appointments        [{"nid", "kind" or "dev", "why", "prio", "swap" (the nid she replaces)}] (WP-22's; a swap
                        is one in for one out: into the outgoing woman's own place, she moved out to rest - why
                        "replaced" - in the same decision)
    movers              {"world", "calls", "bg"} - or the inputs of movers(): "keepers", "carillon", "sap", "io"
    tags                {what: {"until", "by", ...}} - the live attribution tags (economy's eco["sab"])
    care_critical       {"water"|"heart"|"deck:<d>"|"debt:<res>": True} - the hive's own droughts (economy)
    shift               {"n", "cut", "roster": {kind: [A, B, C]}} (eco["shift"])
    ledger_mean         {grade or reading: the population mean}; absent: computed from the fresh, confident ledgers
    study               {"lexicon": {town: 0..1}, "home": {town: 0..1}, ...} (eco["study"])
    hive                a dict for the DSL's hive.* paths (alarm, power, doctrine, eco ...)
    stale_alloc         True after a stale:alloc effect: every aptitude reads the population mean this decision
    fill                {resource: 0..1} for the identity floor (else levels' stock / cap, a line's own level)
"""
import math
from collections import namedtuple

from . import target_ok
from . import kindspec as K

GAME_HOUR = K.GAME_HOUR
GAME_DAY = K.GAME_DAY
_NEVER = -1.0e18                    # a clock time long before anything
_NAN = float("nan")                 # no value (a body out of the world): every ordered comparison with it is False
_UNKNOWN = (None, None)             # a ledger the hive cannot trust (F-10): no grade, no reading

# ====================================================================== constants (economy_minds.md Appendix A, 5.x)
CANTOR_EVERY = 30.0                 # clock s between two decisions (v1 cadence; far hives 40, remote 120)
CANDIDATES = 60                     # at most this many women weighed for the needs in one decision (5.5)
THRESHOLD = 0.08                    # no want under this; no move for a score under it (5.5)
DIMINISH = 0.85                     # a kind's want after each woman given to it (5.5)
STAY = 1.15                         # her own device's kind: she is not moved for a small gain (5.4)
RECENT_H = 2.0                      # never moved twice for a need within this many game hours (5.5)
APT_FLOOR = 0.3                     # a care-critical kind's apt floors here (5.4)
WANT_FLOOR = 0.3                    # the identity floor of a doctrine's own kinds (5.3) ...
FLOOR_FILL = 0.9                    # ... while their product is under this share of its cap
BYPRODUCT = 0.6                     # a by-product's share in a want (5.3)
MOVE_COST = (0.0, 0.05, 0.12, 0.25)     # same hall, same deck, another deck, another deck while pneuma < 0.3 (5.4)
PNEUMA_SLOW = 0.3
RESERVE_H = 4.0                     # the recovery reserve's horizon (5.5, 8.4) ...
RESERVE_X = 0.3                     # ... and the draws' wants while it is short
STALE_DAYS = 3.0                    # a ledger reading is stale after this many game days (5.1) ...
STALE_DAYS_ARCHIVE = 2.0            # ... in an archive hive after this
CONF_MIN = 0.5                      # F-10: a graded aptitude under this confidence is unknown
CALM_UNKNOWN = 0.5                  # her calm (1 - fear) out of the world, where nobody sees her face
SHIFT_H = 8.0                       # three shifts a game day: A 00-08, B 08-16, C 16-24 (5.6)
DAY0_H = 6.0                        # the game clock's day 0 begins at 06:00 (sim/clock.py: day_float = t/1200 + 0.25)
CALL_MAX = 6                        # hushed women one Carillon call moves; one call a decision (5.10)
CALL_SAP = 0.25                     # the Carillon calls only with sap at least this
IO_MOVES = 6                        # out-of-world moves a decision (the background's I/O queue, 9.3)
HIST_W = 0.35                       # a history count's weight: x (1 - 0.35 x min(2, n)) (5.4)
HIST_MAX = 2
BEST = 1.15                         # the kind she yielded best in (notes.best)
DEFAULT_CAP_H = 12.0                # a working session with no cap_h (a volume cap): the longest session's hours
REST_EXERTION = 0.05                # body exertion at rest (a niche, a bed): only what is above it is exposure
TOP_NEEDS = 6                       # the view's needs

# rested-lite (audit F1(4)): the least a care-critical relaxation may take - energy, strain, no draw within a game day
RESTED_LITE = [["body.energy", ">=", 0.5], ["med.strain", "<=", 0.4], ["med.draw_h", ">=", 24.0]]
_RESTED_LITE_FN = K.compile_rule(RESTED_LITE)
# the daily draw budget (audit D6; plan WP-22): one draw a game day across every draw kind - every kind whose med row
# draws her blood or plasma (kindspec.draw_kinds(): the frame, the Orrery, the Thorn's press, the Spinneret, the
# Bellows, the Bloom) - on med.draw_t (the last draw of any of them: each stamps it; the Cantor's own record of the
# last draw session it put her in counts too, cantor.py): a draw kind's gate always holds this clause, whatever its
# own entry says, so one woman offered every draw kind back to back as their gates allow is drawn once a game day
DRAW_GAP_H = 24.0
DRAW_RULE = [["med.draw_h", ">=", DRAW_GAP_H]]
# the Heart's full gate (audit F1(3)): a replacement heart - after a handover or a cut-down - is rested, fed, warm,
# of known nerve >= 0.5 and held two game days; never relaxed (a care-critical drought relaxes nothing for the Heart),
# never "at once": while nobody passes, the heat main's consumers run on the comfort lamps (economy.py) and the Heart
# stays empty.  Out of the world (no live body) she is rested when her strain is low and her body is not failing, fed
# and warm when the place that holds her feeds and warms her (her kind's body.fed and warmth >= 0.9: the background
# keeps her as the kind does) - heart_ok() reads both ways.
HEART_ENERGY = 0.6                  # rested: energy at least this (in the world) ...
HEART_STRAIN = 0.3                  # ... and strain at most this (both ways)
HEART_HUNGER = 0.4                  # fed: hunger under this (in the world)
HEART_TEMP = 36.2                   # warm: her temperature at least this (in the world)
HEART_WARMTH = 0.9                  # warm out of the world: her place's warmth at least this (and it feeds her)
HEART_NERVE = 0.5                   # her nerve as the ledger knows it (F-10: a stale or unconfident grade is unknown)
HEART_HELD_H = 48.0                 # held two game days
# kinds worked by two women together (5.7: the Twin Yoke's pairs from ties) - never staffed one woman at a time
PAIR_KINDS = ("yoke",)
# the special allocations' kinds by role (ECONOMY 5.7's names; the KindSpec has no role field): the Cantor resolves
# them against the registry here (role()), so it names no kind itself (economy_minds.md 4.5: the sites read the
# registry).  press: the Thorn's press at the peak; tonic: the Bloom's tonic and collection; grade: the Carousel's
# newcomers and stale ledgers; calm: the Consoler's frantic and prep seats; call: the Carillon's calls (5.10).
ROLES = {"press": ("thorn",), "tonic": ("bloom",), "grade": ("carousel",), "calm": ("consoler",), "call": ("carillon",)}
PAIR_TIE = 0.5                      # a pair: a tie at least this, or kin
PAIR_TIE_KIN = 0.8                  # kin read as a tie this strong (ECONOMY 7.6: kin and friends seed at 0.8)
# the off group's light passes (5.6: "a grading, a wash, a walk - never a draw")
LIGHT = ("carousel", "lavage", "drover")
# the labour lines of 5.6's shift_targets and the kind that works each
LINE_KINDS = {"dynamo": "walkers", "galvanic": "cells", "stepmill": "torque", "galley": "sap", "yoke": "water",
              "loom": "loom"}
WORK_SESSIONS = ("session", "shift", "pass", "appointment", "transit")
WANTED_SESSIONS = ("session", "pass", "appointment")     # staffed by allocate; "shift" by the rosters (while they run)
DRAW_NEEDS = ("blood", "plasma", "hb", "plt")            # a recovery row treating one of these takes a draw's release
STATES = ("new", "hold", "pen", "done", "sess")
PEN = "pen"                         # a Move's kind (and, "pen:<id>", its dest) for a pen: no device, no session (5.8)
NEED_STATES = ("done", "new", "hold", "pen")             # who the needs may move (5.5: holding and finished sessions)
_RANK = {"done": 0, "new": 1, "hold": 2, "pen": 2}
DEFICITS = ("hb", "plt", "plasma")  # ledger readings of a deficit: her grade as a donor is 1 - the reading
_READINGS = DEFICITS + ("titre", "marrow", "tone", "hyg", "hush")
_MED_DERIVED = ("draw_h", "calls", "memgap", "marrow")      # kindspec's derived med paths (read through its getter)
_BODY_DERIVED = ("bleeding", "head_pain", "fracture", "blood_loss")
PAINFUL = ("pain", "prick", "tingle", "cold")             # touch kinds that hurt (the others press or rest on her)
# the direction a med or body field harms her (+1 rising, -1 falling); an ah.* key (eye strain, nerve strain) rises
HARM = {"plasma": 1, "hb": 1, "plt": 1, "strain": 1, "hoarse": 1, "hush": 1, "titre": 1, "calls": 1, "bone": -1,
        "body.thirst": 1, "body.hunger": 1, "body.nausea": 1, "body.pain": 1, "body.sedation": 1, "body.energy": -1,
        "body.blood_loss": 1, "body.dehyd": 1, "body.starve": 1, "body.spo2": -1, "body.temp": 1,
        "body.head_pain": 1, "body.bleeding": 1}
# fields left out of the profile: tone falls everywhere a body is still (the outside drift, ECONOMY 8.3), hygiene and
# stamina are cared for, consciousness is the floor's
NOT_EXPOSURE = ("tone", "body.hygiene", "body.stamina", "body.consciousness", "voice", "mark", "memgap", "draw_t",
                "dose", "mob", "grade", "band")

# ====================================================================== the hive's answers (5.11 with the audit's F2)
# key -> what the hive does when the note rises.  fit: x (1 - fit x min(max, n)) on the kinds named (n the note's
# count); bar: the note key holding the clock time a bar lasts (the kinds refused until then) and bar_h its length;
# rest: she leaves the kind for a rest kind no harsher than it (rest_for); part: a pair never put together again;
# trust: her ledger's confidence x trust a count (F-10: under 0.5 her readings are the population mean).  Nothing
# else: F2 lets an answer lower fit, part a pair, bar a kind for days or send her to rest - never a harsher kind, a
# longer session or a crown.  Deleted from 5.11: strike's "to crowned labour" (F2), falter's "re-graded sooner" (it
# brought her back to the wheel sooner: more sessions as an answer), escape's "berths before niches" (a stasis berth's
# restraint as an answer to an escape; a returned woman goes back to a niche like anyone, place_one).
ANSWERS = {
    "strike": {"kinds": ("lung",), "fit": 0.35, "max": 2},          # Lung fit x0.65 a count, x0.3 from two (5.7)
    "open": {"kinds": ("galvanic",), "fit": 0.35, "max": 2},        # String fit x0.65 a count
    "collude": {"kinds": ("lattice",), "fit": 0.35, "max": 1, "bar": "sus_t", "bar_h": 72.0},   # barred 3 days
    "lie": {"kinds": ("lexicon",), "fit": 0.35, "max": 1},          # Lexicon fit x0.65
    "flaw": {"kinds": ("mindseye",), "fit": 0.5, "max": 1},         # Lathe fit x0.5
    "scream": {"kinds": ("ganglion",), "fit": 0.5, "max": 1, "rest": True},     # relays fit x0.5; replaced at once
    "restless_h": {"kinds": ("murmur",), "fit": 0.3, "max": 1, "rest": True},   # Murmur fit x0.7; replaced
    "defy_with": {"kinds": ("yoke",), "part": True, "rest": True},  # never paired again; both to rest
    "falter": {"kinds": ("carousel",), "trust": 0.8, "max": 2},     # her ledger trusted less (x0.8 a count)
}
ANSWER_KEYS = ("kinds", "fit", "max", "bar", "bar_h", "rest", "part", "trust")
_FALTER = (ANSWERS["falter"]["trust"], ANSWERS["falter"].get("max", HIST_MAX))

Move = namedtuple("Move", "nid dest kind why prio fb via end_t")
Move.__doc__ = """One decided move: nid to the device `dest` (None: let her go - she is not the hive's to keep) of
`kind`, for `why`, with its priority (3 the floor, 2 exits, shifts and appointments, 1 needs, 0 routine), the kinds a
Keeper tries if `dest` is full when she arrives (`fb`), the mover that carries it (`via`: "world" a Keeper, "calls" a
Carillon call, "bg" out of the world, None no mover - she stays where she is) and, for a re-assignment, the session end
she keeps (`end_t`: the framework puts her in with this end_t, never later; None: a new session)."""


# ====================================================================== small helpers
def _fin(v):
    """A finite real number (bools are not numbers here), else None."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    return float(v) if math.isfinite(v) else None


def _units(xs, d=None):
    """Values read as 0..1: a number clamped into it, anything that is no finite number d (None: unknown)."""
    return [x if type(x) is float and 0.0 <= x <= 1.0 else _unit(x, d) for x in xs]


def _unit(x, d=None):
    v = _fin(x)
    return d if v is None else 0.0 if v < 0.0 else 1.0 if v > 1.0 else float(v)


def _since_all(ts, now, per):
    """kindspec._hours_since(t, now, per) for every t of a list, now the same for all."""
    n = K._fin(now)
    if n is None:
        return [K.NEVER_H] * len(ts)
    return [(0.0 if t >= n else (n - t) / per) if type(t) is float and t - t == 0.0 else K._hours_since(t, n, per)
            for t in ts]


def _fnum(x, d):
    """An ordered comparison's reading of a value that is no finite float: an int as it is, a body or feeling out of
    the world (kindspec's _MISSING) NaN, anything else that is no finite number - the path's default d."""
    if type(x) is int:
        return x
    if x is K._MISSING:
        return _NAN
    v = _fin(x)
    return d if v is None else v


def _num(v, d=0.0):
    t = type(v)
    if t is float:
        return v if v - v == 0.0 else d
    if t is int:
        return float(v)
    f = _fin(v)
    return d if f is None else f


def _ff(x):
    """_fin for the hot loops: a float that is finite, an int as a float, else None (x - x is 0.0 only when finite)."""
    t = type(x)
    if t is float:
        return x if x - x == 0.0 else None
    if t is int:
        return float(x)
    return _fin(x) if t is not bool and t is not str and x is not None else None


def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def _count(v):
    """A note's count: a number, or the length of a list (defy_with), else 0."""
    if isinstance(v, (list, tuple)):
        return float(len(v))
    return max(0.0, _num(v, 0.0))


def _deck(v):
    """A deck number 0..3 (junk: 1)."""
    if type(v) is int:
        return v if 0 <= v <= 3 else 1
    f = _fin(v)
    if f is None:
        return 1
    d = int(f)
    return d if 0 <= d <= 3 else 1


def _idkey(v):
    return (0, v, "") if isinstance(v, (int, float)) and not isinstance(v, bool) else (1, 0, str(v))


def _hashable(v):
    """Can v be a key (an id, a nid, a kind)?  A saved record may hold a list where an id belongs."""
    t = type(v)
    if t is str or t is int or v is None:
        return True
    try:
        hash(v)
    except TypeError:
        return False
    return True


def _by_nid(c):
    return c["nid"]


def _by_id(d):
    return d["id"]


def _hall(v):
    """A hall key (a junk one reads as no hall)."""
    return v if v is not None and _hashable(v) else None


def _devices(snap):
    """The snapshot's device records (dicts; a junk list or entry is skipped)."""
    devs = snap.get("devices") if isinstance(snap, dict) else None
    return [d for d in devs if isinstance(d, dict)] if isinstance(devs, (list, tuple)) else []


def hive_hour(now):
    """The hour of the hive's day at clock time now, 0..24: the game clock's (sim/clock.py), whose day 0 begins at
    06:00 - economy.py reads the same."""
    return (_num(now, 0.0) / GAME_HOUR + DAY0_H) % 24.0


def shift_n(now):
    """The shift number at clock time now (5.6): one every 8 game hours, changing at 00:00, 08:00 and 16:00 hive time
    (A 00-08, B 08-16, C 16-24: n % 3 is the shift's letter and the roster group that works it)."""
    return int(math.floor((_num(now, 0.0) / GAME_HOUR + DAY0_H) / SHIFT_H))


def shift_start(n):
    """The clock time shift n begins."""
    return (n * SHIFT_H - DAY0_H) * GAME_HOUR


def live_tags(snap, now=None):
    """The attribution tags still running (F1(1)): {what: tag} whose `until` lies after now."""
    tags = (snap or {}).get("tags") or {}
    now = _num((snap or {}).get("now") if now is None else now, 0.0)
    out = {}
    if isinstance(tags, dict):
        for what, t in tags.items():
            until = _fin(t.get("until")) if isinstance(t, dict) else None
            if until is None or until > now:
                out[what] = t
    return out


# ====================================================================== the need vector (5.2)
def _lv(lv, key, d=None):
    v = lv.get(key) if isinstance(lv, dict) else None
    return d if v is None else v


def _line(lv, key, d=None):
    line = _lv(lv, "line", {}) or {}
    v = line.get(key) if isinstance(line, dict) else None
    if v is None:
        v = _lv(lv, key)
    return d if v is None else v


def _dict(v):
    return v if isinstance(v, dict) else {}


def _per_deck(v, d):
    if isinstance(v, (list, tuple)) and len(v) >= 3:
        return [_num(x, d) for x in v[:3]]
    f = _fin(v)
    return [d] * 3 if f is None else [f] * 3


def need_vector(lv):
    """The Cantor's need vector (economy_minds.md 5.2), each 0..1, from the hive's levels (a dict: economy.view and
    economy.needs' inputs, or the harness's model):

        stock, target, cap, pipeline, debt   {res: amount} - need clamp((T - (S + 0.8 x pipeline)) / T); a debt -> 1.0;
                                             a stock at 90 % of its cap -> 0 (lumen is a stock: its target 24)
        bank [3], need_pu, gen_pu, lumen     power: the worst deck's clamp((0.75 - P) / 0.75), and the anticipation
                                             clamp((need - gen) / need) x (0.35 + 0.65 x clamp((24 - lumen) / 24))
        line {torque, sap, water, pneuma, rhythm, flow, charge, reach, heat [3], nerve [3], calm [3]} (or top level)
        hour (else the hive's hour at `now`), alarm, heart (None: none built; False: built and empty), launch_h
        disquiet [3], dark [3] (a deck's share of dark junctions), crowned [3] (crowned work runs on the deck)
        know {missions_2d, masks_2d, target_towns, gel_refused, looms_no_pattern, arbour_mends, newcomer, stale_d}
        modelled [res, ...]                  the lines and stocks the hive makes (absent: every one given)

    Keys out: each stock, power, torque, sap, water, pneuma, rhythm, flow, charge, reach, light, heat:<d>, nerve:<d>,
    calm:<d> (d 1..3) and the knowledge keys (reckon, mimic, lexicon, gel_q, hands, medicine, reflex, anatomy, ledger).
    A line the levels do not give needs nothing (a line no built device makes is not the allocator's to staff)."""
    lv = lv if isinstance(lv, dict) else {}
    out = {}
    modelled = _lv(lv, "modelled")
    known = set(modelled) if isinstance(modelled, (list, tuple, set)) else None

    def has(key):
        return known is None or key in known
    stock, target, cap, pipe, debt = (_dict(_lv(lv, k)) for k in ("stock", "target", "cap", "pipeline", "debt"))
    for res, T in target.items():
        if not has(res):
            continue
        if _num(debt.get(res), 0.0) > 0:
            out[res] = 1.0
            continue
        T = _num(T, 0.0)
        s = _num(stock.get(res), 0.0)
        c = _fin(cap.get(res))
        if c is not None and c > 0 and s >= 0.9 * c:
            out[res] = 0.0
            continue
        out[res] = clamp((T - (s + 0.8 * _num(pipe.get(res), 0.0))) / T) if T > 0 else 0.0
    for res, amt in debt.items():
        if _num(amt, 0.0) > 0:
            out[res] = 1.0                       # (a debt: 1.0 while it stands, made here or not - 2.10)
    hour = _num(_lv(lv, "hour"), hive_hour(_lv(lv, "now")))
    day = 6.0 <= hour < 22.0
    alarm = _num(_lv(lv, "alarm"), 0.0)
    bank = _lv(lv, "bank")
    banks = _per_deck(bank, 1.0) if bank is not None else None
    if banks is not None:
        p = max(clamp((0.75 - b) / 0.75) for b in banks)
        need_pu = _lv(lv, "need_pu", 0.0)
        need_pu = sum(_num(x, 0.0) for x in need_pu) if isinstance(need_pu, (list, tuple)) else _num(need_pu, 0.0)
        gen_pu = _num(_lv(lv, "gen_pu"), 0.0)
        if need_pu > 0:
            lumen = _num(_lv(lv, "lumen"), _num(stock.get("lumen"), 0.0))
            p = max(p, clamp((need_pu - gen_pu) / need_pu) * (0.35 + 0.65 * clamp((24.0 - lumen) / 24.0)))
        out["power"] = p
    tq = _line(lv, "torque")
    if tq is not None and has("torque"):
        n = clamp((0.5 - _num(tq, 0.5)) / 0.5)
        out["torque"] = n if day else 0.2 * n
    sap = _line(lv, "sap")
    if sap is not None and has("sap"):
        T = 0.8 if alarm >= 0.4 else 0.6
        out["sap"] = clamp((T - _num(sap, T)) / T)
    water = _line(lv, "water")
    if water is not None and has("water"):
        w = _num(water, 0.55)
        n = clamp((0.55 - w) / 0.4)
        out["water"] = clamp(2.0 * n) if w < 0.25 else n
    pn = _line(lv, "pneuma")
    if pn is not None and has("pneuma"):
        out["pneuma"] = clamp((0.6 - _num(pn, 0.6)) / 0.5)
    rh = _line(lv, "rhythm")
    if rh is not None and has("rhythm"):
        out["rhythm"] = clamp((0.65 - _num(rh, 0.65)) / 0.35)
    heart = _lv(lv, "heart")
    fl = _line(lv, "flow")
    if heart is False:
        out["flow"] = 1.0                        # (no heart: care-critical, a handover arranged at once)
    elif fl is not None and has("flow"):
        out["flow"] = clamp((0.7 - _num(fl, 0.7)) / 0.5)
    ch = _line(lv, "charge")
    if ch is not None and has("charge"):
        c = _num(ch, 0.0)
        launch = _fin(_lv(lv, "launch_h"))
        if launch is not None and 0.0 <= launch <= 12.0:
            out["charge"] = clamp(clamp((0.65 - c) / 0.65) * 1.5)
        elif banks is not None and any(b < 0.15 for b in banks):
            out["charge"] = clamp(1.0 - c)
        else:
            out["charge"] = clamp((0.4 - c) / 0.4) * 0.4
    for name, rule in (("heat", lambda v, i: clamp((0.8 - v) / 0.8)),
                       ("nerve", None), ("calm", None)):
        v = _line(lv, name)
        if v is None:
            continue
        vals = _per_deck(v, 0.0)
        for i in range(3):
            if name == "heat":
                out["heat:%d" % (i + 1)] = rule(vals[i], i)
            elif name == "nerve":
                crowned = _lv(lv, "crowned")
                on = bool(crowned[i]) if isinstance(crowned, (list, tuple)) and len(crowned) > i else False
                out["nerve:%d" % (i + 1)] = clamp((0.7 - vals[i]) / 0.7) if on else 0.0
            else:
                dq = _per_deck(_lv(lv, "disquiet", 0.0), 0.0)
                out["calm:%d" % (i + 1)] = clamp(dq[i] - vals[i])
    dark = _lv(lv, "dark")
    if dark is not None:
        shares = _per_deck(dark, 0.0)
        bk = banks or [1.0, 1.0, 1.0]
        q = [shares[i] for i in range(3) if alarm >= 0.2 or bk[i] < 0.3 or not day]
        out["light"] = (max(q) if q else 0.0) * (0.4 if day else 1.0)
    reach = _line(lv, "reach")
    if reach is not None and has("reach"):
        out["reach"] = clamp((0.7 - _num(reach, 0.5)) / 0.7)
    know = _lv(lv, "know")
    if isinstance(know, dict):
        out["reckon"] = 0.6 if _num(know.get("missions_2d"), 0.0) > 0 else 0.0
        out["mimic"] = clamp(0.5 * _num(know.get("masks_2d"), 0.0))
        out["lexicon"] = 0.5 if know.get("target_towns") else 0.0
        out["gel_q"] = 0.4 if know.get("gel_refused") else 0.0
        out["hands"] = 0.3 if know.get("looms_no_pattern") else 0.0
        out["medicine"] = 0.3 if know.get("arbour_mends") else 0.0
        out["reflex"] = 0.1
        out["anatomy"] = 0.1
        out["ledger"] = 1.0 if know.get("newcomer") else clamp(_num(know.get("stale_d"), 0.0) / 3.0)
    return {k: round(v, 6) for k, v in out.items()}


# ====================================================================== the kinds, compiled (audit 3.4)
_ROW_FIELDS = ("key", "deck", "hall", "slots", "holds", "capacity", "crowned", "care", "recovery", "session", "exit",
               "entry", "stops", "fit", "makes", "med", "body", "doctrine", "distressing", "live", "gen", "tier",
               "hooks", "social")
_APT_PREFIX = ("med.grade.", "ledger.", "med.", "body.", "mind.", "skill.", "hands.", "study.", "low.")
_APT_NAMES = ("calm", "rested", "stale.ledger")


def _check_apt(where, name):
    n = name[4:] if name.startswith("low.") else name
    if n in _APT_NAMES or any(n.startswith(p) and len(n) > len(p) for p in _APT_PREFIX if p != "low."):
        return name
    raise ValueError("alloc %s: unknown aptitude term %r (one of %s or a name under %s)"
                     % (where, name, ", ".join(_APT_NAMES), ", ".join(_APT_PREFIX)))


def _tkey(v):
    return (type(v).__name__, v)


def _has_roll(rule):
    if rule is None:
        return False
    if isinstance(rule, dict):
        return any(_has_roll(r) for r in rule.get("any") or ())
    for c in rule:
        if isinstance(c, dict):
            if _has_roll(c):
                return True
        elif isinstance(c, (list, tuple)) and c and c[0] == "roll":
            return True
    return False


_ROLL_FLIP = {">": "<", ">=": "<="}


def _roll_lt(rule):
    """A rule with every roll clause written as a chance - ["roll", "<" or "<=", p] - so that a decision's time-scaled
    draw (_TimedRng) scales every one alike: ["roll", ">", q] holds with the chance ["roll", "<", 1 - q] does (the draw
    is a fresh uniform number), and is rewritten so.  Other clauses (and rules without a roll) are kept as they are."""
    if not _has_roll(rule):
        return rule
    if isinstance(rule, dict):
        return {"any": [_roll_lt(r) for r in rule.get("any") or ()]}
    out = []
    for c in rule:
        if isinstance(c, dict):
            out.append(_roll_lt(c))
        elif isinstance(c, (list, tuple)) and len(c) == 3 and c[0] == "roll" and c[1] in _ROLL_FLIP \
                and _fin(c[2]) is not None:
            out.append(["roll", _ROLL_FLIP[c[1]], round(1.0 - float(c[2]), 12)])
        else:
            out.append(c)
    return out


def _world_paths(rule):
    """The DSL paths of a rule that read her live body or feelings (body.*, mind.*): in the world only."""
    out = set()
    if rule is None:
        return out
    if isinstance(rule, dict):
        for r in rule.get("any") or ():
            out |= _world_paths(r)
        return out
    for c in rule:
        if isinstance(c, dict):
            out |= _world_paths(c)
        elif isinstance(c, (list, tuple)) and c and isinstance(c[0], str) and c[0].split(".", 1)[0] in ("body", "mind"):
            out.add(c[0])
    return out


# the needs (kindspec.NEEDS: what a recovery row treats) the DSL's paths name by another word
_PATH_NEED = {"blood_loss": "blood", "thirst": "water", "dehyd": "water", "hunger": "food", "starve": "food"}


def _worn(rule):
    """What a rule reads in her that a place of recovery treats (kindspec.NEEDS), in the rule's order: an exit that holds
    for her strain or her energy says what wore her out - and so which recovery kinds are hers (8.2's table)."""
    out = []
    for c in (rule.get("any") or ()) if isinstance(rule, dict) else (rule or ()):
        if isinstance(c, dict) or (isinstance(c, (list, tuple)) and c and isinstance(c[0], (list, tuple, dict))):
            got = _worn(c)
        else:
            f = c[0].split(".", 1)[-1] if isinstance(c, (list, tuple)) and c and isinstance(c[0], str) else ""
            f = _PATH_NEED.get(f, f)
            got = (f,) if f in K.NEEDS else ()
        out += [f for f in got if f not in out]
    return tuple(out)


_REST_CTX = {"body": {}, "mind": {}}   # a body at rest: every path reads its documented default (kindspec)


def _unseen(rule):
    """An entry rule as it reads a woman out of the world, where nobody sees her body or her feelings: as a body at rest
    (the DSL's documented defaults, as every missing value reads) - what asks her fit (rested, fed, no fever, not afraid)
    holds, what asks a complaint (foul, frantic) does not: nobody is taken for either whom nobody saw.  What the hive
    does know of her (her med, her ledger, the notes) is asked as ever.  For an entry only, never an exit or a stop (a
    clause that held unseen would end every session out of the world).  Returns the rule without its body and mind
    clauses; None when it can never hold for her."""
    if isinstance(rule, dict):
        subs = [r for r in (_unseen(x) for x in rule.get("any") or ()) if r is not None]
        return None if not subs else [] if [] in subs else {"any": subs}
    out = []
    for c in rule or ():
        if isinstance(c, dict):
            c = _unseen(c)
            if c is None:
                return None
            if c:
                out.append(c)
        elif _world_paths([c]):
            if not K.test([c], _REST_CTX):
                return None
        else:
            out.append(c)
    return out


_RESTED_UNSEEN_FN = K.compile_rule(_unseen(RESTED_LITE))


class _TimedRng(object):
    """The decision's random numbers as a rule's roll clause draws them, scaled to the time since the last decision
    (WP-17's finding, routed to WP-22: decisions per unit of time, not per decision).  A row's roll is a chance a
    CANTOR_EVERY (v1's decision: ["roll", "<", 0.15] is 15 % a 30-s decision); over dt clock s the draw is
    1 - (1 - u) ** (CANTOR_EVERY / dt), so ["roll", "<", p] holds with chance 1 - (1 - p) ** (dt / CANTOR_EVERY) - the
    same chance a game hour whether the hive decides every 30, 40 or 120 s.  dt <= 0: no time, no chance (1.0).  It
    draws exactly the numbers the rng would (one a clause evaluated)."""
    __slots__ = ("rng", "k")

    def __init__(self, rng, dt):
        self.rng = rng
        self.k = (CANTOR_EVERY / dt) if dt > 0.0 else None

    def random(self):
        u = self.rng.random()
        if self.k is None:
            return 1.0
        return 1.0 - (1.0 - u) ** self.k


def _standing_p(c):
    """The priority of the move standing for her (snapshot "appt_p": an order for a Keeper or a pending move already
    made), or None when none is known.  A standing move is kept: only a strictly higher priority replaces it (5.8) -
    the same move made again at the next decision would reset her Keeper's claim on the order, or push her pending
    move's ETA back every decision so that she never lands."""
    p = c.get("appt_p") if isinstance(c, dict) else None
    p = _fin(p) if not isinstance(p, bool) else None
    return None if p is None else clamp(p, 0.0, 3.0)


class _Kind(object):
    """A kind as the allocator reads it (its gen-2 row, compiled once a registry)."""
    __slots__ = ("key", "decks", "slots", "holds", "capacity", "crowned", "care", "recovery", "treats", "rprio",
                 "skind", "cap_h", "min_h", "entry", "stops", "exits", "exit_rules", "apt", "hist", "makes", "main",
                 "dw", "draw", "distressing", "profile", "wantable", "shift", "light", "work", "answers", "bars",
                 "idx", "entry_fn", "stops_fn", "note_keys", "makes_set", "flow", "pair", "greedy", "fed", "warmth",
                 "entry_rule", "world_paths", "unseen", "unseen_fn", "worn")


class _Plan(object):
    """Every kind of a registry compiled: rules into shared clauses (one id a distinct clause), the aptitude terms
    checked, the exposure profiles, the rest kinds per source.  Built once per rows object (or registry state)."""

    def __init__(self, rows):
        self.clauses = []
        self._cid = {}
        self.kinds = {}
        self.order = []
        for i, (key, row) in enumerate(rows.items()):
            kd = self._kind(key, row, i)
            self.kinds[key] = kd
            self.order.append(key)
        self.rested_lite = self.ast(RESTED_LITE, "rested-lite")
        self.rested_unseen = self.ast(_unseen(RESTED_LITE), "rested-lite (unseen)")
        self.note_keys = frozenset(nk for k in self.order for nk in self.kinds[k].note_keys)
        self.draw_kinds = tuple(k for k in self.order if self.kinds[k].draw)
        self.hearts = tuple(k for k in self.order if self.kinds[k].flow and self.kinds[k].holds and self.kinds[k].slots > 0)
        self.pairs = tuple(k for k in self.order if self.kinds[k].pair)
        self.recovery = tuple(k for k in self.order if self.kinds[k].treats)
        # the labour beds (5.6: the Somnarium - recovery for strain at prio 1): built, they run the rosters
        self.beds = tuple(k for k in self.recovery if "strain" in self.kinds[k].treats and self.kinds[k].rprio <= 1)
        self.holding = tuple(k for k in self.order if self.kinds[k].skind == "hold" and self.kinds[k].slots > 0
                             and self.kinds[k].holds)
        rest = [k for k in self.holding if not self.kinds[k].distressing]
        rest += [k for k in self.order if self.kinds[k].treats and set(self.kinds[k].treats) & {"strain", "energy"}
                 and not _harms(self.kinds[k].profile) and k not in rest]
        self.rest = tuple(rest)
        self._rest_for = {}

    # ---------------------------------------------------------------- rules
    def _clause(self, c):
        path, op, value = c[0], c[1], c[2]
        if op in ("in", "not in"):
            value = tuple(value)
        # (keyed by type too: the DSL compares as JSON does - False is not 0, True is not 1, 1 is not "1")
        key = (path, op, tuple(_tkey(v) for v in value) if isinstance(value, tuple) else _tkey(value))
        cid = self._cid.get(key)
        if cid is None:
            cid = self._cid[key] = len(self.clauses)
            self.clauses.append((path, op, value))
        return cid

    def ast(self, rule, where):
        """A rule as ("all", items) / ("any", asts) / ("lazy", rule) - items clause ids or sub-asts; None holds."""
        if rule is None:
            return None
        K.check_rule(rule, "alloc " + where)
        if _has_roll(rule):
            return ("lazy", rule)
        return self._ast(rule)

    def _ast(self, rule):
        if isinstance(rule, dict):
            return ("any", tuple(self._ast(r) for r in rule["any"]))
        items = []
        for c in rule:
            items.append(self._ast(c) if isinstance(c, dict) else self._clause(c))
        return ("all", tuple(items))

    # ---------------------------------------------------------------- one kind
    def _kind(self, key, row, i):
        g = row.get if isinstance(row, dict) else (lambda f, d=None: d)
        kd = _Kind()
        kd.key = key
        kd.idx = i
        decks = g("deck") or (1,)
        kd.decks = tuple(_deck(d) for d in (decks if isinstance(decks, (list, tuple)) else (decks,)))
        kd.slots = int(_num(g("slots"), 0.0))
        kd.holds = bool(g("holds"))
        kd.capacity = bool(g("capacity"))
        kd.crowned = bool(g("crowned"))
        kd.care = bool(g("care"))
        rec = g("recovery")
        kd.recovery = rec if isinstance(rec, dict) else None
        kd.treats = tuple(rec.get("treats") or ()) if kd.recovery else ()
        kd.rprio = int(_num(rec.get("prio"), 3.0)) if kd.recovery else 9
        ses = g("session") or {}
        kd.skind = ses.get("kind") if isinstance(ses, dict) else None
        kd.cap_h = _fin(ses.get("cap_h")) if isinstance(ses, dict) else None
        kd.min_h = _num(ses.get("min_h"), 0.0) if isinstance(ses, dict) else 0.0
        med = g("med") or {}
        kd.draw = any(_num((med.get(f) or {}).get("in"), 0.0) > 0 for f in K.DRAW_MED if isinstance(med.get(f), dict))
        entry = _roll_lt(g("entry"))
        if kd.draw:                                   # (audit D6: one draw a game day, whatever the row's own entry)
            if entry is None:
                entry = list(DRAW_RULE)
            elif isinstance(entry, dict):
                entry = [entry] + list(DRAW_RULE)
            elif DRAW_RULE[0] not in [list(c) if isinstance(c, (list, tuple)) else c for c in entry]:
                entry = list(entry) + list(DRAW_RULE)
        kd.entry_rule = entry                        # (the gate as enforced: the row's entry, + DRAW_RULE for a draw)
        kd.entry = self.ast(entry, key + ".entry")
        kd.entry_fn = K.compile_rule(entry)
        kd.world_paths = tuple(sorted(_world_paths(entry)))    # (her body's and feelings' clauses: unseen out of it)
        kd.unseen, kd.unseen_fn = kd.entry, kd.entry_fn        # (the gate of a woman nobody sees: _unseen)
        if kd.world_paths:
            u = _unseen(entry)
            kd.unseen = self.ast(u, key + ".entry (unseen)") if u is not None else ("any", ())
            kd.unseen_fn = K.compile_rule(u) if u is not None else (lambda ctx: False)
        stop_rules = [_roll_lt(r) for r in (g("stops") or ())]
        stops = [self.ast(r, key + ".stops") for r in stop_rules]
        kd.stops = ("any", tuple(stops)) if stops else None
        kd.stops_fn = K.compile_rule({"any": stop_rules}) if stops else None
        kd.exit_rules = []
        kd.worn = []                                  # (beside each exit rule: what it reads in a woman at work there)
        for e in g("exit") or ():
            rule, to, why = _roll_lt(e[0]), tuple(e[1]), e[2]
            K.check_rule(rule, "alloc %s.exit" % key)
            kd.exit_rules.append((K.compile_rule(rule), to, why))
            kd.worn.append(_worn(rule) if kd.skind in WORK_SESSIONS and not kd.care and not kd.recovery else ())
        fit = g("fit") or {}
        kd.apt = tuple((_check_apt(key + ".fit", t[0]), _num(t[1], 1.0)) for t in (fit.get("apt") or ()))
        kd.hist = tuple(h for h in (fit.get("hist") or ()) if isinstance(h, str))
        makes = g("makes") or {}
        kd.makes = tuple(r for r in makes if r != "_how")
        kd.makes_set = frozenset(kd.makes)
        kd.flow = "flow" in kd.makes_set              # (the Heart: never relaxed, F1(3))
        kd.main = kd.makes[0] if kd.makes else None
        doc = g("doctrine") or {}
        kd.dw = dict(doc.get("wants") or {}) if isinstance(doc, dict) else {}
        kd.distressing = bool(g("distressing"))
        kd.profile = exposure(row)
        kd.work = kd.skind in WORK_SESSIONS and not kd.care and not kd.recovery
        kd.shift = kd.skind == "shift"
        kd.light = key in LIGHT
        kd.wantable = (kd.holds and kd.slots > 0 and not kd.recovery and not kd.care and kd.skind in WANTED_SESSIONS
                       and "intake" not in (g("hooks") or ()))     # (never the Maw; capacity is the holding count)
        # worked by two together (5.7: the Twin Yoke) - its pairs are the Cantor's special allocation, never one by one
        soc = g("social") or {}
        kd.pair = key in PAIR_KINDS or (isinstance(soc, dict) and soc.get("adjacent") == "pair")
        # what the greedy may staff one woman at a time: never the Heart (F1(3): only its special allocation, through
        # the full gate, puts a heart in) and never a pair kind
        kd.greedy = not kd.flow and not kd.pair
        body = g("body") or {}
        kd.fed = bool(body.get("fed")) if isinstance(body, dict) else False
        kd.warmth = _num(body.get("warmth"), 0.0) if isinstance(body, dict) else 0.0
        kd.answers = tuple((nk, a) for nk, a in ANSWERS.items() if key in a.get("kinds", ()))
        kd.bars = tuple(a["bar"] for nk, a in kd.answers if a.get("bar"))
        # the notes that move her fit for this kind (hist reads them; "best" apart)
        kd.note_keys = tuple(nk for nk, a in kd.answers if a.get("fit")) + tuple(
            h for h in kd.hist if h not in {nk for nk, a in kd.answers})
        return kd

    def rest_for(self, key):
        """The rest kinds she may be sent to from this kind (F2): every rest kind whose exposure profile is at most
        the kind's (holding first, then the labour beds)."""
        out = self._rest_for.get(key)
        if out is None:
            src = self.kinds[key].profile if key in self.kinds else {}
            out = self._rest_for[key] = tuple(r for r in self.rest if exposure_le(self.kinds[r].profile, src))
        return out

    def resolve_to(self, to, doctrine):
        """An exit's destinations as kind keys: ("@wants", default...) - the doctrine's own holding kinds, heaviest
        first (never a recovery kind), else the defaults (as kindspec.resolve_to)."""
        if to and to[0] == "@wants":
            w = []
            for k in self.order:
                kd = self.kinds[k]
                wt = _num(kd.dw.get(doctrine), 1.0)
                if wt > 1.0 and kd.holds and kd.capacity and not kd.recovery:
                    w.append((-wt, kd.idx, k))
            return tuple(k for _, _, k in sorted(w)) or tuple(to[1:])
        return tuple(to)

    def recovery_for(self, need=None):
        out = [(self.kinds[k].rprio, self.kinds[k].idx, k) for k in self.recovery
               if need is None or need in self.kinds[k].treats]
        return tuple(k for _, _, k in sorted(out))

    def care_for(self, vital):
        """The recovery kinds for a failing vital (the floor's ask), best first; any of them when nothing treats it by
        name."""
        return self.recovery_for(vital if vital in K.NEEDS else None) or self.recovery_for(None)


_PLANS = {}


def _registry_rows():
    rows = {}
    for k in K.live_kinds():
        if 2 not in K.SPECS[k]["gen"]:
            continue
        rows[k] = {f: K.field(k, f, 2) for f in _ROW_FIELDS if f in K.SPECS[k]}
    return rows


def plan_of(rows=None):
    """The compiled kinds of a rows dict ({kind: row}, read once per object) or of the live registry (rows None)."""
    if rows is None:
        sig = tuple((k, K.SPECS[k]["live"]) for k in K.BLOCK_ORDER)
        hit = _PLANS.get(None)
        if hit is not None and hit[0] == sig:
            return hit[1]
        plan = _Plan(_registry_rows())
        _PLANS[None] = (sig, plan)
        return plan
    hit = _PLANS.get(id(rows))
    if hit is not None and hit[0] is rows:
        return hit[1]
    if len(_PLANS) > 16:
        _PLANS.clear()
    plan = _Plan(rows)
    _PLANS[id(rows)] = (rows, plan)
    return plan


# ====================================================================== exposure profiles (audit F2)
def exposure(row):
    """A kind's exposure profile: what a session of it imposes on her, per component, each >= 0 - its planned hours
    ("held_h": a working session's cap; holding, care and recovery are not hours worked), a crown, a distressing stay
    (D8), her exertion above rest, its strongest painful and other touch, and the rate a game hour it moves each med
    or body field the harmful way ("med:<field>").  exposure_le orders two profiles."""
    g = row.get if isinstance(row, dict) else (lambda f, d=None: d)
    p = {}
    ses = g("session") or {}
    skind = ses.get("kind") if isinstance(ses, dict) else None
    rec = g("recovery")
    if skind in WORK_SESSIONS and not g("care") and not rec:
        if skind == "transit":
            h = 1.0
        elif skind == "shift":
            h = _num(ses.get("cap_h"), SHIFT_H)
        else:
            h = _num(ses.get("cap_h"), DEFAULT_CAP_H)
        p["held_h"] = h
    if g("crowned"):
        p["crowned"] = 1.0
    if g("distressing"):
        p["distressing"] = 1.0
    body = g("body") or {}
    if isinstance(body, dict):
        ex = _num(body.get("exertion"), 0.08) - REST_EXERTION
        if ex > 1e-9:
            p["exertion"] = ex
        for t in body.get("touches") or ():
            if isinstance(t, (list, tuple)) and len(t) == 3:
                key = "touch_pain" if t[1] in PAINFUL else "touch"
                p[key] = max(p.get(key, 0.0), _num(t[2], 0.0))
    for f, r in (g("med") or {}).items():
        if f in NOT_EXPOSURE or not isinstance(r, dict):
            continue
        d = HARM.get(f, 1 if f.startswith("ah.") else 0)
        rate = d * _num(r.get("in"), 0.0)
        if rate > 1e-12:
            p["med:" + f] = rate
    return p


def _harms(profile):
    return any(k.startswith("med:") for k in profile)


def exposure_le(a, b, eps=1e-9):
    """Is profile a at most profile b in every component (what a does to her, b does at least as much)?"""
    return all(v <= b.get(k, 0.0) + eps for k, v in a.items())


def role(plan, name):
    """The kinds of a role (ROLES) the compiled registry has, in its order (a plan from plan_of)."""
    want = ROLES.get(name) or ()
    return tuple(k for k in plan.order if k in want)


def rests(key):
    """Does the hive's answer to this note send her to rest (ANSWERS: scream, restless_h, defy_with)?"""
    a = ANSWERS.get(key)
    return bool(a and a.get("rest"))


def answer(key):
    """The hive's answer to a note (ANSWERS[key], normalised): {kinds, fit, max, bar, bar_h, rest, part, trust}; None
    for a note that answers nothing."""
    a = ANSWERS.get(key)
    if a is None:
        return None
    out = {"kinds": tuple(a.get("kinds", ())), "fit": _num(a.get("fit"), 0.0), "max": int(_num(a.get("max"), 2.0)),
           "bar": a.get("bar"), "bar_h": _num(a.get("bar_h"), 0.0), "rest": bool(a.get("rest")),
           "part": bool(a.get("part")), "trust": _num(a.get("trust"), 1.0)}
    return out


def check_answers(kinds=None, answers=None):
    """Audit F2 as a function: every answer only lowers fit (a factor in 0..1), bars a kind for a while, parts a pair,
    trusts her readings less or sends her to rest - and every kind it can send her to (its rest kinds, or an explicit
    `to`) has an exposure profile at most the kind it answers, and no crown.  A field outside ANSWER_KEYS (a session,
    a destination by another name ...) is refused.  While no rest kind is live at all her rest is a gentle holding
    place, or a pen (_answer_to, _way_out): that is no fault; rest kinds that are all harsher than hers are.  kinds: rows ({kind: row}) or None (the live registry).  Returns
    the list of what is wrong ([] when every answer is gentle)."""
    plan = plan_of(kinds)
    bad = []
    for key, a in (ANSWERS if answers is None else answers).items():
        extra = [f for f in a if f not in ANSWER_KEYS + ("to",)]
        if extra:
            bad.append("%s: fields an answer may not have: %s" % (key, extra))
        f = _fin(a.get("fit")) if "fit" in a else 0.0
        if f is None or not 0.0 <= f <= 1.0:
            bad.append("%s: fit %r is no factor in 0..1 (an answer only lowers fit)" % (key, a.get("fit")))
        t = _fin(a.get("trust")) if "trust" in a else 1.0
        if t is None or not 0.0 < t <= 1.0:
            bad.append("%s: trust %r does not lower her readings' confidence" % (key, a.get("trust")))
        if "bar_h" in a and (_fin(a.get("bar_h")) is None or a["bar_h"] < 0):
            bad.append("%s: bar_h %r" % (key, a.get("bar_h")))
        dests = [(d, "sent") for d in (a.get("to") or ())]
        for src in a.get("kinds", ()):
            if src not in plan.kinds:
                continue
            sp = plan.kinds[src].profile
            here = list(dests)
            if a.get("rest"):
                if plan.rest and not plan.rest_for(src):
                    bad.append("%s: no rest kind is gentler than %s" % (key, src))
                here += [(r, "rested") for r in _answer_to(plan, src)]
            for d, how in here:
                if d not in plan.kinds:
                    bad.append("%s: %s to %r, no kind" % (key, how, d))
                    continue
                dk = plan.kinds[d]
                if dk.crowned:
                    bad.append("%s: %s to %s puts a crown on her" % (key, how, d))
                if not exposure_le(dk.profile, sp):
                    worse = sorted(c for c, v in dk.profile.items() if v > sp.get(c, 0.0) + 1e-9)
                    bad.append("%s: %s from %s to %s is harsher (%s)" % (key, how, src, d, ", ".join(worse)))
    return bad


# ====================================================================== the gates over a decision's women (bitmasks)
class _Masks(object):
    """The decision's women (a list of DSL contexts) and every clause's answer for each of them as an int bitmask (bit
    i: woman i), each clause evaluated once - kindspec's semantics exactly (a missing value reads its path's default, a
    number that is no finite number too, a world-only path out of the world is False whatever the op, a waived path
    holds; a rule that rolls is evaluated woman by woman in order, as the interpreter draws)."""
    __slots__ = ("plan", "ctxs", "n", "full", "bits", "_raw", "_fv", "_m", "_waive", "_objs")

    def __init__(self, plan, ctxs):
        self.plan = plan
        self.ctxs = ctxs
        self.n = len(ctxs)
        self.full = (1 << self.n) - 1
        self.bits = [1 << i for i in range(self.n)]
        self._objs = {}
        self._raw = {}
        self._fv = {}
        self._m = {}
        self._waive = {}
        for i, ctx in enumerate(ctxs):
            for p in ctx.get("waive") or ():
                self._waive[p] = self._waive.get(p, 0) | (1 << i)

    def same_now(self):
        """Do the women share one clock (the decision's)?  Then hours-since paths are read for all at once."""
        s = self._objs.get(" now")
        if s is None:
            now = self.ctxs[0].get("now") if self.ctxs else None
            s = self._objs[" now"] = all(c.get("now") == now for c in self.ctxs)
        return s

    def objs(self, root):
        """Every woman's object at a context root (her med, body, mind ...), listed once."""
        o = self._objs.get(root)
        if o is None:
            o = self._objs[root] = [ctx.get(root) for ctx in self.ctxs]
        return o

    def raw(self, path):
        """Every woman's value of a path: kindspec's getter's answer (_MISSING for a body or feeling out of the world),
        read straight from her dicts for the common shapes (tests/test_hollow_cantor2.py proves them equal)."""
        r = self._raw.get(path)
        if r is None:
            r = self._raw[path] = self._read(path)
        return r

    def _read(self, path):
        parts = path.split(".")
        root, n = parts[0], len(parts)
        ctxs = self.ctxs
        d = K.path_default(path)
        get = K._get
        if n == 2 and (root == "med" and parts[1] not in _MED_DERIVED
                       or root in ("body", "mind") and parts[1] not in _BODY_DERIVED):
            k = parts[1]
            miss = K._MISSING
            r = []
            app = r.append
            for ctx in ctxs:
                o = ctx[root]
                if o is None:
                    app(d if root == "med" else miss)
                elif type(o) is dict:
                    app(o.get(k, d))
                else:
                    app(get(o, k, d))
            return r
        if n == 2 and root in ("notes", "ah", "taken", "idx"):
            k = parts[1]
            return [o.get(k, d) if type(o) is dict else get(o, k, d) for o in self.objs(root)]
        if n == 1 and root in ("held_h", "now"):
            return [ctx.get(root, d) for ctx in ctxs]
        now = ctxs[0].get("now") if ctxs else None
        if path in ("med.draw_h", "med.dose.h", "med.mob.days", "med.marrow") and self.same_now():
            meds = self.objs("med")                 # (the decision's now is every woman's: hours since, at once)
            if path == "med.draw_h":
                return _since_all([m.get("draw_t") if type(m) is dict else get(m, "draw_t") for m in meds], now,
                                  GAME_HOUR)
            inner = [m.get(parts[1]) if type(m) is dict else get(m, parts[1]) for m in meds]
            if path == "med.dose.h":
                return _since_all([x.get("t") if type(x) is dict else get(x, "t") for x in inner], now, GAME_HOUR)
            if path == "med.mob.days":
                return _since_all([x.get("last") if type(x) is dict else get(x, "last") for x in inner], now,
                                  GAME_DAY)
            nw = K._fin(now)                        # (marrow: mobilised since mob.t, a share of 48 gh)
            out = []
            for x in [m.get("mob") if type(m) is dict else get(m, "mob") for m in meds]:
                t = K._fin(get(x, "t")) if isinstance(x, dict) else None
                out.append(0.0 if t is None or nw is None else K.clamp((nw - t) / (48.0 * GAME_HOUR)))
            return out
        if n == 3 and root == "med" and (parts[1], parts[2]) not in (("dose", "h"), ("mob", "days")):
            a, b = parts[1], parts[2]
            return [x.get(b, d) if type(x) is dict else get(x, b, d) if isinstance(x, dict) else d
                    for x in [m.get(a) if type(m) is dict else get(m, a) for m in self.objs("med")]]
        if n == 2 and root == "ledger":
            k = parts[1]
            return [d if v is None else v
                    for v in [o.get(k) if isinstance(o, dict) else None for o in self.objs("ledger")]]
        if n == 2 and root == "body":                # (a derived body path: plain bodies read straight)
            k = parts[1]
            g = K._getter(path)
            miss = K._MISSING
            if k == "blood_loss":
                return [miss if b is None else b["blood_loss"] if type(b) is dict and "blood_loss" in b else g(ctx)
                        for b, ctx in zip(self.objs("body"), ctxs)]
            return [miss if b is None else d if type(b) is dict and "parts" not in b else g(ctx)
                    for b, ctx in zip(self.objs("body"), ctxs)]
        if path == "med.draw_h":
            since = K._hours_since
            return [since(m.get("draw_t") if type(m) is dict else get(m, "draw_t"), ctx.get("now"))
                    for ctx, m in [(c, c.get("med")) for c in ctxs]]
        if root == "ledger":
            rest = parts[1:]
            r = []
            for ctx in ctxs:
                v = ctx.get("ledger")
                for k in rest:
                    if not isinstance(v, dict):
                        v = None
                        break
                    v = v.get(k)
                r.append(d if v is None else v)
            return r
        g = K._getter(path)
        if root in ("hive", "dev") and ctxs and all(c.get("hive") is ctxs[0].get("hive")
                                                     and c.get("dev") is ctxs[0].get("dev") for c in ctxs):
            return [g(ctxs[0])] * len(ctxs)             # (the same hive and device for every woman of a gate)
        return [g(ctx) for ctx in ctxs]

    def fvals(self, path):
        """Every woman's value of a path as an ordered comparison reads it: a finite number (junk reads the path's
        default), NaN for a body or feeling out of the world (every ordered comparison with NaN is False - the DSL's
        world-only rule)."""
        fv = self._fv.get(path)
        if fv is None and path not in self._raw:
            parts = path.split(".")
            root = parts[0]
            if len(parts) == 2 and (root == "med" and parts[1] not in _MED_DERIVED
                                    or root in ("body", "mind") and parts[1] not in _BODY_DERIVED):
                k, dr = parts[1], K.path_default(path)
                d = K._fin(dr)
                d = _NAN if d is None else d
                out = d if root == "med" else K._MISSING
                get = K._get
                raw = [o.get(k, dr) if type(o) is dict else out if o is None else get(o, k, dr)
                       for o in self.objs(root)]
                fv = [x if type(x) is float and x - x == 0.0 else _fnum(x, d) for x in raw]
                self._fv[path] = fv
                return fv
        if fv is None:
            d = K._fin(K.path_default(path))
            d = _NAN if d is None else d
            fv = [x if type(x) is float and x - x == 0.0 else _fnum(x, d) for x in self.raw(path)]
            self._fv[path] = fv
        return fv

    def clause(self, cid):
        m = self._m.get(cid)
        if m is not None:
            return m
        path, op, value = self.plan.clauses[cid]
        m = 0
        bit = 1
        if op in ("<", "<=", ">", ">="):
            fv = self.fvals(path)                   # (NaN out of the world: False whatever the op)
            bits = self.bits
            if op == "<":
                m = sum([b for b, v in zip(bits, fv) if v < value])
            elif op == "<=":
                m = sum([b for b, v in zip(bits, fv) if v <= value])
            elif op == ">":
                m = sum([b for b, v in zip(bits, fv) if v > value])
            else:
                m = sum([b for b, v in zip(bits, fv) if v >= value])
        else:
            opf = K._OPF[op]
            d = K.path_default(path)
            miss = K._MISSING
            for x in self.raw(path):
                if x is not miss and opf(x, value, d):
                    m |= bit
                bit <<= 1
        m |= self._waive.get(path, 0)
        self._m[cid] = m
        return m

    def mask(self, ast):
        if ast is None:
            return self.full
        tag, items = ast
        if tag == "all":
            m = self.full
            cm = self._m
            for it in items:
                if type(it) is int:
                    v = cm.get(it)
                    m &= self.clause(it) if v is None else v
                else:
                    m &= self.mask(it)
                if not m:
                    return 0
            return m
        if tag == "any":
            m = 0
            for it in items:
                m |= self.mask(it)
                if m == self.full:
                    break
            return m
        key = ("lazy", id(items))
        m = self._m.get(key)
        if m is None:
            fn = K.compile_rule(items)
            m = 0
            for i, ctx in enumerate(self.ctxs):
                if fn(ctx):
                    m |= 1 << i
            self._m[key] = m
        return m


def _bits(m):
    """The indices of the set bits of m, ascending."""
    if m <= 0:
        return []
    return [i for i, c in enumerate(reversed(bin(m))) if c == "1"]


# ====================================================================== a decision's state
class _Decision(object):
    """What one decision reads, prepared once: the kinds, the women sorted and shuffled, the free places per kind,
    the population means, the tags and the hive's own droughts."""

    def __init__(self, snap, now=None, rng=None):
        snap = snap if isinstance(snap, dict) else {}
        self.snap = snap
        self.now = _num(snap.get("now") if now is None else now, 0.0)
        self.rng = rng
        # the roll clauses' draws scaled to the time since the last decision (snap["dt"], clock s; absent: one
        # CANTOR_EVERY - the row's chance as written): decisions per unit of time (WP-17's finding)
        dt = _fin(snap.get("dt"))
        self.trng = _TimedRng(rng, dt) if rng is not None and dt is not None and dt != CANTOR_EVERY else rng
        self.plan = plan_of(snap.get("kinds"))
        self.doctrine = snap.get("doctrine") if isinstance(snap.get("doctrine"), str) else None
        self.stale_days = STALE_DAYS_ARCHIVE if self.doctrine == "archive" else STALE_DAYS
        self.hive = snap.get("hive") if isinstance(snap.get("hive"), dict) else {"doctrine": self.doctrine}
        self.tags = live_tags(snap, self.now)
        self.tagged = bool(self.tags)
        self.stale_alloc = bool(snap.get("stale_alloc"))
        lv = snap.get("levels") if isinstance(snap.get("levels"), dict) else {}
        self.levels = lv
        self.pneuma = _num(_line(lv, "pneuma"), 1.0)
        self.study = snap.get("study") if isinstance(snap.get("study"), dict) else {}
        # the hive's own droughts the gates may relax for (F1(1), F1(4)): none while any tag lasts; never the Heart
        self.crit = set()
        cc = snap.get("care_critical")
        if not self.tagged and isinstance(cc, dict):
            for flag, on in cc.items():
                if not on or not isinstance(flag, str):
                    continue
                if flag == "water":
                    self.crit.add("water")
                elif flag.startswith("deck:"):
                    self.crit.add("power")
                elif flag.startswith("debt:"):
                    self.crit.add(flag[5:])
        # how far this decision looks ahead (snap["ahead"], clock s from now - past the next decision; absent: now): out of
        # the world a session that ends before then is planned for at this one - a hive nobody watches decides every 40 or
        # 120 s, and half a game hour past her end the restraints open (audit F3).  Her move lands at her end, never
        # before it (cantor._carry_out)
        self.till = self.now + max(0.0, _num(snap.get("ahead"), 0.0))
        # the women: sorted by id, then the seeded shuffle (every tie broken by it)
        women = []
        cands = snap.get("cands")
        strs = True
        for c in cands if isinstance(cands, (list, tuple)) else ():
            if type(c) is not dict and not isinstance(c, dict):
                continue
            nid = c.get("nid")
            if type(nid) is not str:
                if nid is None or not _hashable(nid):
                    continue                        # (junk: no woman a move could name)
                strs = False
            if c.get("dev") is None and (c.get("preg") or getattr(c.get("body"), "pregnant", None)):
                continue                            # (hollow.takeable: no machine takes her, so none is planned for her)
            if c.get("st") == "sess" and (c.get("ask") == "done" or _num(c.get("end_t"), math.inf) <= (
                    self.now if c.get("world", c.get("body") is not None) else self.till)):
                c = dict(c, st="done")              # (F-1: at end_t her session is over - she is a finished one)
            women.append(c)
        women.sort(key=_by_nid if strs else lambda c: _idkey(c.get("nid")))
        self.women = women
        self.by_nid = {c.get("nid"): c for c in women}
        order = list(range(len(women)))
        if rng is not None:
            rng.shuffle(order)
        self.shuffled = [women[i] for i in order]
        self.shuf_rank = {id(women[i]): r for r, i in enumerate(order)}
        # the devices: usable places per kind; a labour bed built (unbroken, its clock not cut) runs the rosters
        devs = [d for d in _devices(snap) if _hashable(d.get("id"))]
        devs.sort(key=_by_id if all(type(d.get("id")) is str for d in devs) else lambda d: _idkey(d.get("id")))
        self.devs = devs
        self.dev_by_id = {d.get("id"): d for d in devs}
        self.free = {}
        kinds, beds = self.plan.kinds, self.plan.beds
        sh = snap.get("shift")
        rosters = False
        from .devices import shut_slots
        for d in devs:
            k = d.get("kind")
            if type(k) is not str and not _hashable(k) or k not in kinds:
                continue
            if beds and k in beds and not d.get("broken"):
                rosters = True
            if not _usable(d):
                continue
            n = int(_num(d.get("free"), 0.0)) - shut_slots(self.hive, d.get("id"))    # (places of a role of their own)
            if n > 0:
                self.free.setdefault(k, []).append([d.get("id"), _deck(d.get("deck")), _hall(d.get("hall")), n])
        self.rosters = rosters and not (isinstance(sh, dict) and sh.get("cut"))
        # the pens on lit decks with room: [id, deck, room] (_way_out: the last resort of an exit from a working kind)
        self.pens = [[str(p["id"]), _deck(p.get("deck")), int(_num(p.get("free"), 0.0))]
                     for p in snap.get("pens") or () if isinstance(p, dict) and p.get("id") is not None
                     and p.get("lit", True)] if isinstance(snap.get("pens"), (list, tuple)) else []
        self.exits = []                             # (the exit list allocate served: _exit_list)
        self._means = {}
        self._known = None
        self._known_c = {}
        self._psum = {}
        self._readers = {}
        self.given = snap.get("ledger_mean") if isinstance(snap.get("ledger_mean"), dict) else None

    # ---------------------------------------------------------------- contexts and readings
    def ctx(self, c, dev=None):
        w = c.get("waive")
        if w is not None and not (isinstance(w, (list, tuple)) and all(isinstance(p, str) for p in w)):
            w = None                                # (a junk waiver waives nothing: the gate stays whole)
        return {"med": c.get("med"), "body": c.get("body"), "mind": c.get("mind"), "ah": c.get("ah"), "dev": dev,
                "hive": self.hive, "taken": c.get("taken"), "idx": c.get("idx"), "notes": c.get("notes"),
                "ledger": c.get("ledger"), "held_h": _num(c.get("held_h"), 0.0), "now": self.now, "rng": self.trng,
                "waive": w}

    def fresh(self, led):
        """Is her ledger entry fresh: read (t > 0: a stale:ledger effect writes 0) within 3 game days (2 archive)."""
        t = _ff(led.get("t")) if type(led) is dict else None
        return t is not None and t > 0 and t >= self.now - self.stale_days * GAME_DAY

    def mean(self, name):
        """The population mean of a grade or a reading (snap["ledger_mean"], else the fresh confident ledgers of the
        decision's women; 0.5 when nobody is known) - what an unknown reading reads as (F-10)."""
        given = self.given
        if given is not None and _fin(given.get(name)) is not None:
            return clamp(given[name])
        m = self._means.get(name)
        if m is None:
            tot, n = 0.0, 0
            if name.startswith("ledger.") and name[7:] in _READINGS:
                f = name[7:]
                deficit = f in DEFICITS
                for v in _units([led.get(f) for gd, led in self.known() if led is not None]):
                    if v is not None:
                        tot += 1.0 - v if deficit else v
                        n += 1
            elif name in K.GRADES:
                for v in _units([gd.get(name) for gd, led in self.known() if gd is not None]):
                    if v is not None:
                        tot += v
                        n += 1
            m = self._means[name] = tot / n if n else 0.5
        return m

    def known(self):
        """What the hive knows of every woman's ledger (F-10), once a decision: [(her g or None, her entry or None)]
        - (None, None) for an entry that is stale (3 game days; 2 archive; t 0 after a stale:ledger effect),
        unconfident (under 0.5, x0.8 a falter) or junk.  A stale:alloc effect is the readers' (they read the mean)."""
        if self._known is None:
            self._known = [self.known_of(c) for c in self.women]
        return self._known

    def known_of(self, c):
        k = self._known_c.get(id(c))
        if k is None:
            k = self._known_c[id(c)] = self._know(c)
        return k

    def _know(self, c):
        """Her ledger as the hive may trust it (F-10): fresh, and its confidence at least 0.5 - the one `c` the
        Carousel writes in the entry's `g` (1 at a full test, scaled by the calibration dials' fractions: the lancets'
        for the blood readings, the horn's, the grip's and the bell's for the grades; an entry with no c is a full
        test), x0.8 a falter count (the answer: her ledger trusted less).  -> (her g or None, her entry) or
        _UNKNOWN."""
        led = c.get("ledger")
        if type(led) is not dict:
            return _UNKNOWN
        t = led.get("t")
        if type(t) is not float or t - t != 0.0:
            t = _ff(t)
            if t is None:
                return _UNKNOWN
        if not (t > 0 and t >= self.now - self.stale_days * GAME_DAY):
            return _UNKNOWN                         # (stale: 3 game days, 2 in an archive hive; t 0 a stale:ledger)
        gd = led.get("g")
        if type(gd) is dict:
            conf = gd.get("c", 1.0)
            if type(conf) is not float or conf - conf != 0.0:
                conf = _num(conf, 0.0)              # (absent: a full test; there but no number: unknown)
        else:
            gd, conf = None, 1.0
        notes = c.get("notes")
        if notes and type(notes) is dict and "falter" in notes:
            conf *= _FALTER[0] ** min(_FALTER[1], _count(notes.get("falter")))
        return _UNKNOWN if conf < CONF_MIN else (gd, led)

    def apt_reader(self, name):
        """A function c -> her value of an aptitude term (0..1), the term's dispatch done once a decision."""
        fn = self._readers.get(name)
        if fn is None:
            fn = self._readers[name] = self._make_reader(name)
        return fn

    def _make_reader(self, name):
        if name.startswith("low."):
            inner = self.apt_reader(name[4:])
            return lambda c: 1.0 - inner(c)
        if name.startswith("med.grade.") or name.startswith("ledger."):
            # (the ledger's terms are columns: _Need.vals reads them through the decision's F-10 view, known_of)
            raise ValueError("alloc: the ledger term %r is read as a column" % (name,))
        if name == "calm":
            def calm(c):
                mind = c.get("mind")
                return CALM_UNKNOWN if mind is None else 1.0 - clamp(_num(K._get(mind, "fear", 0.0), 0.0))
            return calm
        if name == "rested":
            def rested(c):
                med, body = c.get("med"), c.get("body")
                e = _num(K._get(body, "energy", 1.0), 1.0) if body is not None else 1.0
                strain = _num(med.get("strain"), 0.0) if isinstance(med, dict) else 0.0
                return clamp(clamp(e) * (1.0 - clamp(strain)))
            return rested
        if name == "stale.ledger":
            return lambda c: 0.0 if self.fresh(c.get("ledger")) else 1.0
        if name.startswith("skill.") or name.startswith("hands."):
            sk_name = name.split(".", 1)[1]
            if sk_name == "trade":
                def trade(c):
                    sk = c.get("skills")
                    vals = [_num(v, 0.0) for v in sk.values()] if isinstance(sk, dict) else []
                    return clamp(max(vals)) if vals else 0.0
                return trade

            def skill(c):
                sk = c.get("skills")
                return clamp(_num(sk.get(sk_name), 0.0)) if isinstance(sk, dict) else 0.0
            return skill
        if name.startswith("study."):
            topic = name[6:]

            def study(c):
                v = self.study.get(topic)
                if isinstance(v, dict):
                    town = c.get("town")
                    v = v.get(town) if _hashable(town) else None
                return clamp(_num(v, 0.0))
            return study
        if name.startswith("mind.") or name.startswith("body."):
            root, field = name.split(".", 1)

            def live(c):
                o = c.get(root)
                return 0.0 if o is None else clamp(_num(K._get(o, field, 0.0), 0.0))
            return live
        if name.startswith("med."):
            field = name[4:]
            dflt = _num(K.MED_DEFAULTS.get(field), 0.0)

            def med(c):
                m = c.get("med")
                return clamp(_num(m.get(field), dflt)) if isinstance(m, dict) else clamp(dflt)
            return med
        raise ValueError("alloc: unknown aptitude term %r" % (name,))

    def hist(self, c, kd):
        notes = c.get("notes")
        if not isinstance(notes, dict) or not notes:
            return 1.0
        h = 1.0
        own = set()
        for nk, a in kd.answers:
            own.add(nk)
            if a.get("fit"):
                n = min(a.get("max", HIST_MAX), _count(notes.get(nk)))
                h *= max(0.0, 1.0 - a["fit"] * n)
        for key in kd.hist:
            if key not in own:
                h *= max(0.0, 1.0 - HIST_W * min(HIST_MAX, _count(notes.get(key))))
        if notes.get("best") == kd.key:
            h *= BEST
        return h

    def barred(self, c, kd):
        notes = c.get("notes")
        if not kd.bars or not isinstance(notes, dict):
            return False
        return any(_num(notes.get(b), _NEVER) > self.now for b in kd.bars)

    # ---------------------------------------------------------------- places
    def psum(self, k):
        """k's free places summarised for the move term: ({(deck, hall)}, {deck}) - refreshed when a place goes."""
        sm = self._psum.get(k)
        if sm is None:
            halls, decks = set(), set()
            for p in self.free.get(k) or ():
                if p[3] > 0:
                    decks.add(p[1])
                    if p[2] is not None:
                        halls.add((p[1], p[2]))
            sm = self._psum[k] = (halls, decks)
        return sm

    def place(self, c, k, take=True):
        """Her nearest free place of k (the same hall, the same deck, the nearest deck, then the lowest id); taken
        from the free places when take.  None when k has none."""
        places = self.free.get(k)
        if not places:
            return None
        deck, hall = _deck(c.get("deck")), _hall(c.get("hall"))
        best = None
        for p in places:
            if p[3] <= 0:
                continue
            key = (0 if p[1] == deck and hall is not None and p[2] == hall else 1 if p[1] == deck else 2,
                   abs(p[1] - deck))
            if best is None or key < best[0]:
                best = (key, p)
        if best is None:
            return None
        p = best[1]
        if take:
            p[3] -= 1
            if p[3] <= 0:
                places.remove(p)
            self._psum.pop(k, None)
        return p[0]

    def take_at(self, k, dev_id, take=True):
        """A free place of k at that device: True (taken from the free places when take) or False (none there)."""
        places = self.free.get(k)
        for p in places or ():
            if p[0] == dev_id and p[3] > 0:
                if take:
                    p[3] -= 1
                    if p[3] <= 0:
                        places.remove(p)
                    self._psum.pop(k, None)
                return True
        return False

    def pen(self, c):
        """A pen with room on a lit deck for her - her deck first, then the nearest deck, then the emptiest - its room
        taken: "pen:<id>" (an order's `to`, 5.8), or None."""
        deck = _deck(c.get("deck"))
        p = min((p for p in self.pens if p[2] > 0), key=lambda p: (abs(p[1] - deck), -p[2], p[0]), default=None)
        if p is None:
            return None
        p[2] -= 1
        return PEN + ":" + p[0]

    def pen_back(self, to):
        """A pen's room given back (the move was not made)."""
        for p in self.pens:
            if PEN + ":" + p[0] == to:
                p[2] += 1

    def dev_of(self, c):
        """Her device's record (None: none, or not in the snapshot)."""
        d = c.get("dev")
        return self.dev_by_id.get(d) if d is not None and _hashable(d) else None

    # ---------------------------------------------------------------- women
    def eligible(self, c, need=True):
        """The candidate-wide part of a gate: target_ok, alive, no appointment, not moved for a need within 2 gh."""
        if not target_ok(c.get("sex"), c.get("age"), c.get("alive", True)):
            return False
        if c.get("appt"):
            return False
        if need and self.now - _num(c.get("moved_t"), _NEVER) < RECENT_H * GAME_HOUR:
            return False
        return True

    def via(self, c, budget):
        """The mover that would carry her (5.10), or None when that budget is spent."""
        if not c.get("world", c.get("body") is not None):
            return "bg" if budget.get("bg", 0) > 0 else None
        if c.get("call") and budget.get("calls", 0) > 0:
            return "calls"
        return "world" if budget.get("world", 0) > 0 else None

    def mover(self, c):
        """The mover she needs whatever the budget: out of the world the background, else a Keeper."""
        return "world" if c.get("world", c.get("body") is not None) else "bg"


def _usable(d):
    return not (d.get("broken") or d.get("jam") or d.get("fault") or d.get("on", True) is False)


def _spend(budget, via, prio):
    if via is None:
        return prio >= 3
    if budget.get(via, 0) > 0:
        budget[via] -= 1
        return True
    return prio >= 3


def _pay(D, budget, women, prio):
    """The movers for women moved together (a swap: both or neither) -> [via] (spent), or None when the budget cannot
    carry them all; a prio-3 move goes whatever the budget, its mover named."""
    trial = dict(budget)
    vias = []
    for c in women:
        v = D.via(c, trial)
        if v is None:
            if prio < 3:
                return None
            v = D.mover(c)
        else:
            trial[v] -= 1
        vias.append(v)
    budget.update(trial)
    return vias


class _Movers(object):
    """The movers' budget from the shift's waiting list on, less one mover kept for every finished session still to be led
    off (prio 2: above the needs, though the needs are weighed first - one may take her).  A move of one of those women
    uses the mover kept for her; renewed where she is she needs none, and hers is anyone's again."""
    __slots__ = ("D", "budget", "spare", "kept")

    def __init__(self, D, budget, done=()):
        self.D, self.budget, self.spare, self.kept = D, budget, dict(budget), {}
        for c in done:
            v = D.via(c, self.spare)
            if v is not None:
                self.spare[v] -= 1
                self.kept[c.get("nid")] = v

    def via(self, c):
        """The mover she may use, or None (none is left for her)."""
        return self.kept.get(c.get("nid")) or self.D.via(c, self.spare)

    def spend(self, c, via):
        if self.kept.pop(c.get("nid"), None) is None:
            self.spare[via] -= 1
        self.budget[via] -= 1

    def stays(self, c):
        """She is renewed where she is: the mover kept for her is free again (True when one was)."""
        v = self.kept.pop(c.get("nid"), None)
        if v is not None:
            self.spare[v] += 1
        return v is not None


# ====================================================================== wants (5.3)
def _need_of(needs, res, decks):
    if res in ("heat", "nerve", "calm"):
        return max([_num(needs.get("%s:%d" % (res, max(1, d))), 0.0) for d in decks] or [0.0])
    return _num(needs.get(res), 0.0)


def _fill(snap, res):
    fill = snap.get("fill") if isinstance(snap.get("fill"), dict) else None
    if fill is not None and _fin(fill.get(res)) is not None:
        return clamp(fill[res])
    lv = snap.get("levels") if isinstance(snap.get("levels"), dict) else {}
    stock, cap = _dict(_lv(lv, "stock")), _dict(_lv(lv, "cap"))
    if res in stock and _fin(cap.get(res)):
        return clamp(_num(stock.get(res), 0.0) / cap[res]) if cap[res] > 0 else 0.0
    line = _line(lv, res)
    if line is not None and not isinstance(line, (list, tuple, dict)):
        return clamp(_num(line, 0.0))
    return 0.0


def rosters_run(snap):
    """Do the shift rosters staff labour (5.6)?  Only with a Somnarium built and its clock not cut; else labour is
    staffed by orders, like any want."""
    snap = snap if isinstance(snap, dict) else {}
    sh = snap.get("shift") if isinstance(snap.get("shift"), dict) else {}
    if sh.get("cut"):
        return False
    som = plan_of(snap.get("kinds")).beds
    if not som:
        return False
    return any(d.get("kind") in som for d in _devices(snap) if not d.get("broken") and _hashable(d.get("id")))


def wants(needs, snap=None):
    """The want of every kind the allocator staffs (economy_minds.md 5.3): want[k] = max over what it makes of need x
    share (1 its main product, 0.6 a by-product) x its doctrine weight (the doctrine's wants: 1.3, else 1.0); a
    doctrine's own kind whose main product is under 90 % of its cap wants at least 0.3 (the identity floor).  Kinds
    the rosters staff (a shift, while the rosters run), recovery and care kinds (exits' destinations), holding,
    transit and fixtures are never wanted.  Returns {kind: want} for every staffed kind (0 included)."""
    snap = snap if isinstance(snap, dict) else {}
    needs = needs if isinstance(needs, dict) else {}
    plan = plan_of(snap.get("kinds"))
    doctrine = snap.get("doctrine") if isinstance(snap.get("doctrine"), str) else None
    shifts = not rosters_run(snap)
    out = {}
    for k in plan.order:
        kd = plan.kinds[k]
        if not (kd.wantable or (shifts and kd.shift and kd.holds and kd.slots > 0)):
            continue
        best = 0.0
        for i, res in enumerate(kd.makes):
            n = _need_of(needs, res, kd.decks) * (1.0 if i == 0 else BYPRODUCT)
            if n > best:
                best = n
        W = _num(kd.dw.get(doctrine), 1.0) if doctrine else 1.0
        w = best * W
        if W > 1.0 and kd.main is not None and _fill(snap, kd.main) < FLOOR_FILL:
            w = max(w, WANT_FLOOR)
        elif W > 1.0 and kd.main is None:
            w = max(w, WANT_FLOOR)
        out[k] = round(clamp(w, 0.0, 2.0), 6)
    return out


# ====================================================================== fit (5.4)
class _Need(object):
    """The needs phase of one decision over its candidates, indexed in the seeded shuffle's order (an index is a rank:
    every tie goes to the lower one): their gates as bitmasks a kind (audit 3.4), then fit = gate x apt x hist x stay
    x move for the women a gate passes - a kind at a time in list arithmetic over columns: each aptitude term is read
    once a decision for every candidate (the ledger's F-10 view of each woman once), hist touches only the women whose
    notes name the kind, the stay factor only the women finished in it.  fit(), the needs and the rosters' pool all
    read their fits from here (one arithmetic)."""

    def __init__(self, D, cands):
        self.D = D
        rk = D.shuf_rank
        cands = sorted(cands, key=lambda c: rk.get(id(c), 0))
        self.cands = cands
        n = self.n = len(cands)
        self.ev = _Masks(D.plan, [D.ctx(c) for c in cands])
        self.all = list(range(n))
        self.deck = [_deck(c.get("deck")) for c in cands]
        self.hall = [_hall(c.get("hall")) for c in cands]
        kinds = [c.get("kind") if _hashable(c.get("kind")) else None for c in cands]
        self.done_k = [k if c.get("st") == "done" else None for k, c in zip(kinds, cands)]
        # a finished session at a device still working may be renewed where she is (no mover): her own kind
        self.renew_k = [k if k is not None and _usable(D.dev_of(c) or {"broken": True}) else None
                        for k, c in zip(self.done_k, cands)]
        self.done_at = {}                           # kind -> the women finished in it (the stay factor)
        for i, k in enumerate(self.done_k):
            if k is not None:
                self.done_at.setdefault(k, []).append(i)
        self.noted_by = {}                          # note key -> the women it counts for; "best" kind -> women
        self.best_at = {}
        keys = D.plan.note_keys
        for i, c in enumerate(cands):
            notes = c.get("notes")
            if type(notes) is not dict or not notes:
                continue
            for key, v in notes.items():
                if key == "best":
                    if v is not None and _hashable(v):
                        self.best_at.setdefault(v, []).append(i)
                elif key in keys and _count(v) > 0:
                    self.noted_by.setdefault(key, []).append(i)
        self.elig = 0
        self.off = 0
        self.sleep = 0
        for i, c in enumerate(cands):
            b = 1 << i
            if not D.eligible(c) or c.get("st") not in NEED_STATES:
                continue
            if c.get("roster"):
                grp = c.get("group")
                if grp == "off":
                    self.off |= b
                elif grp == "sleep":
                    self.sleep |= b
                continue
            self.elig |= b
        self.dim = 0                                # the women nobody sees (out of the world: no live body)
        for i, c in enumerate(cands):
            if c.get("body") is None:
                self.dim |= 1 << i
        self._vals = {}
        self._cols = {}
        self._root = {}
        self._led = None
        self._rl = None

    def _by_sight(self, seen, unseen):
        """The women a gate lets in, each by the rule she can be read by: as seen, or as nobody sees her."""
        m = self.ev.mask(seen)
        if self.dim and unseen is not seen:
            m = m & ~self.dim | self.ev.mask(unseen) & self.dim
        return m

    def gate_mask(self, kd):
        """The women this kind's gate passes, and whether the kind is relaxed for a care-critical drought (5.4 with
        the audit's F1(1), F1(3), F1(4)) - the same rules watched or not (9.5: _unseen)."""
        D, ev = self.D, self.ev
        base = self.elig | (self.off if kd.light and not kd.draw else 0)
        if not base:
            return 0, False
        stops = ev.mask(kd.stops) if kd.stops else 0
        m = base & self._by_sight(kd.entry, kd.unseen) & ~stops
        relax = bool(D.crit) and not kd.flow and not kd.makes_set.isdisjoint(D.crit)
        if relax:
            if self._rl is None:
                self._rl = self._by_sight(D.plan.rested_lite, D.plan.rested_unseen)
            m |= base & ~stops & self._rl & ~self.sleep
        if m and kd.bars:
            for i in _bits(m):
                if D.barred(self.cands[i], kd):
                    m &= ~(1 << i)
        return m, relax

    # ---------------------------------------------------------------- the aptitude columns
    def _ledgers(self):
        """Every candidate's ledger as the hive knows it (F-10): ([g dict or None], [entry or None]) - None where the
        entry is stale, unconfident or junk, or after a stale:alloc effect (her aptitudes then read the mean)."""
        if self._led is None:
            D = self.D
            if D.stale_alloc:
                G = R = [None] * self.n
            else:
                kn = [D.known_of(c) for c in self.cands]
                G, R = [k[0] for k in kn], [k[1] for k in kn]
            self._led = (G, R)
        return self._led

    def vals(self, name):
        """Every candidate's value of an aptitude term (0..1), read once a decision."""
        v = self._vals.get(name)
        if v is None:
            v = self._vals[name] = self._read_vals(name)
        return v

    def root(self, key):
        """Every candidate's record at a key (her med, body, mind, skills, ledger, town), listed once."""
        r = self._root.get(key)
        if r is None:
            r = self._root[key] = [c.get(key) for c in self.cands]
        return r

    def _read_vals(self, name):
        D = self.D
        if name.startswith("low."):
            return [1.0 - x for x in self.vals(name[4:])]
        if name.startswith("med.grade."):
            g = name[10:]
            out = _units([gd.get(g) if gd is not None else None for gd in self._ledgers()[0]])
            if None in out:
                m = D.mean(g)                       # (F-10: an unknown aptitude reads the population mean)
                out = [m if x is None else x for x in out]
            return out
        if name.startswith("ledger."):
            f = name[7:]
            out = _units([led.get(f) if led is not None else None for led in self._ledgers()[1]])
            if f in DEFICITS:
                out = [None if x is None else 1.0 - x for x in out]
            if None in out:
                m = D.mean(name)
                out = [m if x is None else x for x in out]
            return out
        if (name.startswith("skill.") or name.startswith("hands.")) and name.split(".", 1)[1] != "trade":
            sk = name.split(".", 1)[1]
            return _units([o.get(sk) if type(o) is dict else None for o in self.root("skills")], 0.0)
        if name == "calm":                          # (1 - fear; out of the world, where nobody sees her: 0.5)
            ms = self.root("mind")
            fear = _units([o.get("fear", 0.0) if type(o) is dict else None if o is None else K._get(o, "fear", 0.0)
                           for o in ms], 0.0)
            return [CALM_UNKNOWN if o is None else 1.0 - f for o, f in zip(ms, fear)]
        if name.startswith("med.") and name.count(".") == 1:
            f = name[4:]
            return _units([o.get(f) if type(o) is dict else None for o in self.root("med")],
                          clamp(_num(K.MED_DEFAULTS.get(f), 0.0)))
        if (name.startswith("mind.") or name.startswith("body.")) and name.count(".") == 1:
            root, f = name.split(".")
            return _units([o.get(f, 0.0) if type(o) is dict else None if o is None else K._get(o, f, 0.0)
                           for o in self.root(root)], 0.0)
        if name == "rested":                        # (her energy x (1 - strain); out of the world energy reads 1)
            es = _units([o.get("energy", 1.0) if type(o) is dict else 1.0 if o is None else K._get(o, "energy", 1.0)
                         for o in self.root("body")], 1.0)
            ss = _units([o.get("strain", 0.0) if type(o) is dict else 0.0 for o in self.root("med")], 0.0)
            return [e * (1.0 - x) for e, x in zip(es, ss)]
        if name.startswith("study."):
            v = D.study.get(name[6:])
            if not isinstance(v, dict):
                return [clamp(_num(v, 0.0))] * self.n
            return _units([v.get(t) if _hashable(t) else None for t in self.root("town")], 0.0)
        if name == "stale.ledger":
            lim = D.now - D.stale_days * GAME_DAY
            out = []
            for led in self.root("ledger"):
                t = _ff(led.get("t")) if type(led) is dict else None
                out.append(0.0 if t is not None and t > 0 and t >= lim else 1.0)
            return out
        fn = D.apt_reader(name)
        return [fn(c) for c in self.cands]

    def col(self, name, w):
        """Every candidate's factor for a term of weight w: 1 - w + w x value, never under 0 (w 1: the value)."""
        key = (name, w)
        c = self._cols.get(key)
        if c is None:
            v = self.vals(name)
            if w == 1.0:
                c = v
            else:
                c = []
                for x in v:
                    f = 1.0 - w + w * x
                    c.append(f if f > 0.0 else 0.0)
            self._cols[key] = c
        return c

    # ---------------------------------------------------------------- fits
    def fits(self, kd, m, relax):
        """Kind kd's base fits (gate passed x apt x hist x stay: the part that does not change as places fill) for the
        women of mask m -> (order, fits): fits[i] her base fit (0 where her gate refused her) and order the women
        with a fit above 0, best first (ties: the lower index, the seeded rank)."""
        full = m == self.ev.full
        dense = full or 2 * bin(m).count("1") >= self.n
        cols = [self.col(name, w) for name, w in kd.apt]
        if dense:                                   # (most women pass: the columns' products straight)
            n = len(cols)
            if not n:
                a = [1.0] * self.n
            elif n == 1:
                a = list(cols[0])
            elif n == 2:
                a = [x * y for x, y in zip(cols[0], cols[1])]
            elif n == 3:
                a = [x * y * z for x, y, z in zip(cols[0], cols[1], cols[2])]
            else:
                a = [1.0] * self.n
                for col in cols:
                    a = [x * y for x, y in zip(a, col)]
            if relax:
                a = [APT_FLOOR if x < APT_FLOOR else x for x in a]
            idx = self.all
            if not full:
                for i in _bits(self.ev.full & ~m):
                    a[i] = 0.0                      # (her gate refused her)
        else:
            idx = _bits(m)
            n = len(cols)
            if not n:
                v = [1.0] * len(idx)
            elif n == 1:
                c0 = cols[0]
                v = [c0[i] for i in idx]
            elif n == 2:
                c0, c1 = cols
                v = [c0[i] * c1[i] for i in idx]
            elif n == 3:
                c0, c1, c2 = cols
                v = [c0[i] * c1[i] * c2[i] for i in idx]
            else:
                v = [1.0] * len(idx)
                for col in cols:
                    v = [x * col[i] for x, i in zip(v, idx)]
            if relax:
                v = [APT_FLOOR if x < APT_FLOOR else x for x in v]
            a = [0.0] * self.n
            for i, x in zip(idx, v):
                a[i] = x
        touched = set()
        for key in kd.note_keys:
            touched.update(self.noted_by.get(key, ()))
        touched.update(self.best_at.get(kd.key, ()))
        if touched:
            D, cands = self.D, self.cands
            for i in touched:
                if m >> i & 1:
                    a[i] *= D.hist(cands[i], kd)
        for i in self.done_at.get(kd.key, ()):
            if m >> i & 1:
                a[i] *= STAY
        if full and min(a) > 0.0:
            order = sorted(idx, key=a.__getitem__, reverse=True)
        else:
            order = sorted([i for i in idx if a[i] > 0.0], key=a.__getitem__, reverse=True)
        return order, a

    def move(self, i, halls, decks, far):
        """1 - the cost of reaching k's nearest free place (5.4) from her hall and deck: same hall 0, same deck 0.05,
        another deck 0.12 (0.25 while pneuma < 0.3); None when k has no free place."""
        if not decks:
            return None
        dk = self.deck[i]
        if dk in decks:
            h = self.hall[i]
            return 1.0 if h is not None and (dk, h) in halls else 1.0 - MOVE_COST[1]
        return far


def fit(c, k, snap, now=None):
    """Her fit for kind k in this snapshot (economy_minds.md 5.4): gate x apt x hist x stay x move, 0 when a gate
    refuses her or k has no free place.  One pair (tests, the harness, a panel's "Read her"); allocate weighs every
    pair at once."""
    D = _Decision(_with(snap, c), now)
    if not isinstance(c, dict) or not _hashable(k) or k not in D.plan.kinds or not _hashable(c.get("nid")):
        return 0.0
    kd = D.plan.kinds[k]
    me = D.by_nid.get(c.get("nid"), c)
    N = _Need(D, [me])
    m, relax = N.gate_mask(kd)
    if not m & 1:
        return 0.0
    halls, decks = D.psum(k)
    mv = 1.0 if N.renew_k[0] == k else N.move(0, halls, decks, _far(D))
    if mv is None:
        return 0.0
    return N.fits(kd, 1, relax)[1][0] * mv


def _far(D):
    return 1.0 - (MOVE_COST[3] if D.pneuma < PNEUMA_SLOW else MOVE_COST[2])


def _with(snap, c):
    """The snapshot with c among its women (her own record when the snapshot lists her already)."""
    snap = snap if isinstance(snap, dict) else {}
    cands = snap.get("cands")
    cands = [x for x in cands if isinstance(x, dict) and _hashable(x.get("nid"))] \
        if isinstance(cands, (list, tuple)) else []
    if isinstance(c, dict) and _hashable(c.get("nid")) and c.get("nid") not in {x.get("nid") for x in cands}:
        cands.append(c)
    return dict(snap, cands=cands)


# ====================================================================== exits (5.5 step 0; 8.2, 8.4)
def _work_ok(D, kd, c, ctx):
    """May she enter this kind now (an exit's, appointment's or roster's working destination): the full gate - entry
    (out of the world as nobody sees her: _unseen), her body past none of its stops, no bar (never relaxed: an exit is
    not a drought's)."""
    if not (kd.entry_fn if ctx.get("body") is not None else kd.unseen_fn)(ctx):
        return False
    if kd.stops_fn is not None and kd.stops_fn(ctx):
        return False
    return not D.barred(c, kd)


def _exit_list(D):
    """Every exit due this decision, best first: [(prio, nid, to kinds, why, c)] - the higher priority first, then the
    one longest due (c["due"]: an exit rule that held once stays due until she has been moved, whatever her readings do
    meanwhile - the Cantor's record of the exits no mover or no place was found for)."""
    plan = D.plan
    out = []
    for c in D.women:
        nid = c.get("nid")
        st = c.get("st")
        k = c.get("kind") if _hashable(c.get("kind")) else None
        kd = plan.kinds.get(k)
        ask = c.get("ask") if isinstance(c.get("ask"), str) else ""
        held = st in ("sess", "done") or (st in ("hold", "pen") and kd is not None)
        if not target_ok(c.get("sex"), c.get("age"), c.get("alive", True)):
            if c.get("alive", True) and (held or st in STATES or c.get("dev") is not None or kd is not None):
                out.append((3, nid, (), "not ours", c))           # (never kept, wherever she is: let go)
            continue
        if not held and not ask:
            continue
        sp = _standing_p(c)                               # (a move standing for her is kept: only a higher prio
        if ask.startswith("failing"):                     #  replaces it - an exit never makes it again, 5.8)
            vital = ask.split(":", 1)[1] if ":" in ask else None
            to = plan.care_for(vital)
            if sp is not None and sp >= 3 and care_stands(c, _row_to(D, c), to):
                continue                                  # (it leads her to care: any other prio 3 gives way)
            out.append((3, nid, tuple(x for x in to if x != k), "failing" + (":" + vital if vital else ""), c))
            continue
        if sp is not None and sp >= 2:
            continue                                      # (every other exit is prio 2: no roll drawn for her)
        if ask in ("replaced", "parted") and kd is not None:
            out.append((2, nid, _answer_to(plan, k), ask, c))
            continue
        if kd is None:
            to, why = _still_owed(D, c)
            if to:
                out.append((2, nid, to, why, c))
            continue
        if c.get("prep"):
            continue                                      # (the next Heart keeps her prep seat until she is fetched:
        #                                                    neither its own exit nor its end takes her elsewhere)
        if kd.exit_rules and st in ("sess", "done", "hold", "pen"):
            dev = D.dev_by_id.get(c.get("dev")) if _hashable(c.get("dev")) else None
            ctx = D.ctx(c, dev)
            hit = None
            for i, (fn, to, why) in enumerate(kd.exit_rules):
                if fn(ctx):
                    hit = i
                    break
            if hit is None:
                hit = _due_rule(c, kd)
            if hit is not None:
                fn, to, why = kd.exit_rules[hit]
                out.append((2, nid, _with_rest(plan, k, plan.resolve_to(to, D.doctrine), kd.worn[hit]), why, c))
                continue
        if ask == "done" or st == "done":
            out.append((2, nid, _done_to(plan, kd), "done", c))
    out.sort(key=lambda e: (-e[0], _due_since(D, e), _idkey(e[1])))
    return out


def _with_rest(plan, k, to, worn=()):
    """An exit's destinations, all of them, best first: its own; then the places of recovery for what wore her out
    (worn: what its rule read in her - 8.2's table, strain and energy: the Somnarium, then a cradle, then a niche); then
    the rest kinds no harsher than k; last any holding kind.  Never k itself.  So an exit that holds always has somewhere
    to go, whichever kinds are built yet - nobody is left in a device past her exit for want of a destination (and when
    every place on the list is taken: _way_out).  A holding kind's own exits (a berth's "needed") end with the rest
    kinds: she is in holding already."""
    kd = plan.kinds.get(k)
    ends = plan.rest_for(k) if kd is None or kd.skind == "hold" else plan.rest_for(k) + plan.holding
    return _once(tuple(to) + tuple(r for need in worn for r in plan.recovery_for(need)) + ends, k)


def _done_to(plan, kd):
    """Where a finished session goes when no need takes her (and no exit rule of her kind holds - that is an exit):
    the rest kinds no harsher than her kind, then any holding kind; never a working kind (an exit's destinations are
    taken only when its rule holds)."""
    return _once(plan.rest_for(kd.key) + plan.holding, kd.key)


def _answer_to(plan, k):
    """Where an answer to a note sends her (replaced, parted): a rest kind no harsher than k, else a holding kind that is
    no harsher than k either (F2: never a harsher place, never a crown)."""
    src = plan.kinds[k].profile
    return _once(plan.rest_for(k) + tuple(h for h in plan.holding if not plan.kinds[h].crowned
                                          and exposure_le(plan.kinds[h].profile, src)), k)


def _once(kinds, own=None):
    """The kinds in order, each once, without her own."""
    out = []
    for k in kinds:
        if k != own and k not in out:
            out.append(k)
    return tuple(out)


def _due(c):
    """Her exit still due (snapshot "due": {"t": since when, "why": the rule's, "kind": the kind it is an exit of}), or
    None (junk: none)."""
    d = c.get("due")
    return d if isinstance(d, dict) and isinstance(d.get("why"), str) and isinstance(d.get("kind"), str) else None


def _due_rule(c, kd):
    """The exit rule of kd that was due for her at an earlier decision and still is (its index), or None."""
    d = _due(c)
    if d is None or d["kind"] != kd.key or not kd.work:
        return None
    return next((i for i, (fn, to, why) in enumerate(kd.exit_rules) if why == d["why"]), None)


def _due_since(D, e):
    """Since when an exit has been due (the clock time it came due; now for one new at this decision; a session's end -
    ahead of now for one planned for before it is over: _Decision.till): the longest due is served first, then the
    session that ends first."""
    prio, nid, to, why, c = e
    d = _due(c)
    t = _num(d.get("t"), D.now) if d is not None and d["why"] == why else D.now
    return _num(c.get("end_t"), D.now) if why == "done" else min(t, D.now)


def _still_owed(D, c):
    """A woman shut in a pen because no place was free when her exit came due (_way_out): the places of recovery she is
    still owed for what wore her out -> (kinds, why), until she is as fit again as the kind she left asks of a newcomer
    ((), None: nothing owed)."""
    d = _due(c)
    kd = D.plan.kinds.get(d["kind"]) if d is not None and c.get("st") in ("new", "pen") else None
    if kd is None:
        return (), None
    i = _due_rule(c, kd)
    if i is None or _work_ok(D, kd, c, D.ctx(c)):
        return (), None
    to = [r for r in _once(kd.exit_rules[i][1]) if r in D.plan.recovery]
    return _once(tuple(to) + tuple(r for need in kd.worn[i] for r in D.plan.recovery_for(need))), d["why"]


def _row_to(D, c):
    """The snapshot's row of the device her standing move goes to (None: no such device in this hive)."""
    to = c.get("appt_to")
    return D.dev_by_id.get(to) if to is not None and _hashable(to) else None


def care_stands(c, row, to):
    """A failing woman has a prio-3 move standing: is it the care she is failing for?  Only the floor's own move is
    (appt_why "failing..."; a dark deck's, the Heart's or a prep seat's gives way), to a device (row: its row in the
    snapshot) that works, is of a kind treating what fails her (to), and has a place for her: one free, or hers already
    (appt_held: reserved for her, or a Keeper on the order this moment).  What the snapshot does not say is no reason to
    make the move again (every replacement resets her Keeper's claim, 5.8)."""
    why, dest = c.get("appt_why"), c.get("appt_to")
    if isinstance(why, str) and not why.startswith("failing"):
        return False
    if dest is None:
        return True
    if row is None or not _usable(row) or row.get("kind") not in to:
        return False
    return bool(c.get("appt_held")) or _num(row.get("free"), 0.0) > 0


def _dest_ok(D, kd):
    """An exit's destination: while a tag lasts only rest, recovery or holding (F1(2): no new working session); a
    shift kind never while the rosters run (5.3: the rosters staff it, never allocate); never the Heart (F1(3): only
    its special allocation puts a heart in, through the full gate) nor a pair kind (5.7: pairs, never one woman)."""
    return not ((D.tagged and kd.work) or (kd.shift and D.rosters) or not kd.greedy)


def _best_dest(D, c, to, prio):
    """The first of `to` with a free place (her deck first, then the nearest): a working kind only through its full
    gate.  -> (dev id, kind) or None."""
    ctx = None
    for k in to:
        kd = D.plan.kinds.get(k)
        if kd is None or not D.free.get(k) or not _dest_ok(D, kd):
            continue
        if kd.work:
            if ctx is None:
                ctx = D.ctx(c)
            if not _work_ok(D, kd, c, ctx):
                continue
        dest = D.place(c, k)
        if dest is not None:
            return dest, k
    return None


def _way_out(D, c, to, prio, pen=True):
    """Where a woman leaving her device goes: the first of `to` with a free place - or, every one of them full and her own
    kind a working one, a pen with room on a lit deck (her deck's first), so nobody is held at work past her exit or her
    session's end because the hive is full, under a player's tag as in the untouched hive (audit F1(2): a pen adds no
    hour and no woman; H8: no drained woman waits).  Never a pen for one in a place of recovery or holding, nor (pen
    False) for a failing one: the floor's ask is a recovery place or none.  -> (dest, kind) or None."""
    hit = _best_dest(D, c, to, prio)
    if hit is None and pen:
        kd = D.plan.kinds.get(c.get("kind")) if _hashable(c.get("kind")) else None
        p = D.pen(c) if kd is not None and kd.work else None
        if p is not None:
            hit = (p, PEN)
    return hit


def exits(snap, rng=None, now=None):
    """The moves already decided before the needs (economy_minds.md 5.5 step 0, 8.2, 8.4): the floor's asks (prio 3:
    the recovery kinds treating the failing vital, her deck first), every occupant's exit rules (prio 2: the first that
    holds), the answers' rests (replaced, parted) and the finished sessions no need will take (allocate gives them a
    chance first).  -> [(prio, nid, to, why)] best first (a woman the hive may not keep: to () and why "not ours")."""
    D = _Decision(snap, now, rng)
    return [(p, nid, to, why) for p, nid, to, why, c in _exit_list(D)]


# ====================================================================== allocate (5.5)
def allocate(snap, now=None, rng=None, D=None):
    """One decision of the Cantor v2 (economy_minds.md 5.5) -> [Move], within the movers' budget:

      0. the floor's asks (prio 3, never refused for the budget) and the exit rules (prio 2): to the first destination
         with a free place, her deck first; a working destination only through its full gate;
      1. the appointments (prio 2): a press at the peak, a collection, a handover, a re-grade - through the full gate,
         never out of a session before its min_h, a roster's woman only for an off-shift light pass; a swap one in for
         one out (she takes the outgoing woman's place, the outgoing one leaves to rest: both or neither); then the
         shift's moves that wait for a mover or a seat (prio 2, snap["shift_wait"]: _waiting);
      2. re-assignments of women out of a stopped device (same kind, her end_t kept; never before min_h; a woman past
         one of the kind's own stops or barred from it goes to rest instead, why "eased"); then the needs (prio 1): a
         bounded greedy over (woman, free place) pairs of the wanted kinds - at most 60 women, score = want x fit, the
         best pair first, a kind's want x0.85 after each woman, nothing under 0.08, the recovery reserve before every
         draw; every finished session's own mover is kept back for step 3 (a need may still use hers on her); then the women in holding whom their
         kind's exit sends to work (a berth's "needed": at rest, they wait for whoever must be led off and for the needs);
      3. the finished sessions no need took: to rest (prio 2).

    An exit or a finished session whose every destination is full ends in a pen (_way_out).  While any attribution tag
    lasts (F1(2)) steps 1-3 add no woman and no held hour (only swaps, re-assignments, rests).  rng: the Cantor's
    seeded random.Random (ties follow its shuffle); now: clock s (default snap["now"])."""
    snap = snap if isinstance(snap, dict) else {}
    if D is None or D.snap is not snap:              # (D: the decision the Cantor already read from this snapshot)
        D = _Decision(snap, now, rng)
    plan = D.plan
    budget = movers(snap.get("movers") if isinstance(snap.get("movers"), dict) else snap)
    moves = []
    moved = set()

    # 0. the floor's asks and the exits.  A woman an appointment names at least as urgently - its woman, the woman a
    #    swap replaces (the Heart's outgoing heart), a pair's partner - has her exit deferred, not dropped: her
    #    appointment goes first (step 1) and her exit only if it was not carried out (no place, her gate, min_h, the
    #    budget) - a booking never holds her past her session.  The floor's asks and a woman the hive may not keep go
    #    first whatever.
    booked = {}
    aps = snap.get("appointments")
    for ap in aps if isinstance(aps, (list, tuple)) else ():
        if not isinstance(ap, dict):
            continue
        p = int(clamp(_num(ap.get("prio"), 2.0), 0.0, 3.0))
        for key in ("nid", "swap", "pair"):
            w = ap.get(key)
            if w is not None and _hashable(w):
                booked[w] = max(booked.get(w, -1), p)
    done_later = []
    deferred = []
    wanted = []                                           # (a woman in holding whom her row's exit sends to work)
    D.exits = _exit_list(D)
    for prio, nid, to, why, c in D.exits:
        if nid in moved:
            continue
        if why == "not ours":
            moves.append(Move(nid, None, None, why, 3, (), None, None))
            moved.add(nid)
            continue
        if not why.startswith("failing") and booked.get(nid, -1) >= prio:
            deferred.append((prio, nid, to, why, c))     # (her appointment first: step 1)
            continue
        if why == "done" and c.get("st") == "done" and not D.tagged:
            done_later.append((prio, nid, to, why, c))       # (the needs may take her first: step 3 otherwise)
            continue
        kd = plan.kinds.get(c.get("kind")) if _hashable(c.get("kind")) else None
        if kd is not None and kd.skind == "hold" and prio <= 2 and why not in ("replaced", "parted"):
            wanted.append((prio, nid, to, why, c))           # (a berth's "needed": she is at rest and can wait - after
            continue                                         #  whoever must be led off and after the needs, 2c)
        _exit_move(D, budget, moves, moved, prio, nid, to, why, c)

    # 1. appointments
    _appointments(D, snap, budget, moves, moved)

    # 1b. the exits of the booked women their appointments did not move
    for prio, nid, to, why, c in deferred:
        if nid in moved:
            continue
        if why == "done" and c.get("st") == "done" and not D.tagged:
            done_later.append((prio, nid, to, why, c))
            continue
        _exit_move(D, budget, moves, moved, prio, nid, to, why, c)

    # 1c. the shift change's moves that wait for a mover or a seat.  From here on every finished session still to be led
    #     off (step 3) has her own mover kept for her
    hands = _Movers(D, budget, [e[4] for e in done_later if e[1] not in moved])
    D.shift_over = _waiting(D, snap.get("shift_wait"), hands, moves, moved)

    # 2a. re-assignments: women in a session whose device stopped -> another of the same kind, her end_t kept; a
    #     woman past one of the kind's own stops, or barred from it, is not set to continue elsewhere: rest
    for c in D.women:
        nid = c.get("nid")
        if nid in moved or c.get("st") != "sess":
            continue
        dev = D.dev_by_id.get(c.get("dev")) if _hashable(c.get("dev")) else None
        k = c.get("kind") if _hashable(c.get("kind")) else None
        kd = plan.kinds.get(k)
        if dev is None or _usable(dev) or kd is None or not D.eligible(c, need=False):
            continue
        if kd.pair or (kd.stops_fn is not None and kd.stops_fn(D.ctx(c, dev))) or D.barred(c, kd):
            # (a stopped pair's women are not split over other beams: both rest - the pairs are the Cantor's)
            via = hands.via(c)
            to = _done_to(plan, kd)
            hit = _way_out(D, c, to, 2) if via is not None else None
            if hit is not None:
                hands.spend(c, via)
                moves.append(Move(nid, hit[0], hit[1], "eased", 2, tuple(x for x in to if x != hit[1]), via, None))
                moved.add(nid)
            continue
        if not D.free.get(k) or D.now - _num(c.get("since"), _NEVER) < kd.min_h * GAME_HOUR:
            continue                                      # (never out of a session before its min_h)
        via = hands.via(c)
        if via is None:
            continue
        dest = D.place(c, k)
        if dest is None:
            continue
        hands.spend(c, via)
        moves.append(Move(nid, dest, k, "reassign:" + k, 1, (k,), via, _fin(c.get("end_t"))))
        moved.add(nid)

    # 2b. the needs
    if not D.tagged:
        _needs(D, snap, hands, moves, moved)

    # 2c. the women in holding their kind's exit sends to work ("needed"), with the movers the needs and the finished ones
    #     leave: they are at rest and can wait, and their exit knows nothing of what the hive wants - before the needs it
    #     took a third of an unwatched hive's movers, and the decks went dark beside empty looms.  Whoever still waits for
    #     her seat on the shift is the line's
    sw = snap.get("shift_wait")
    sw = sw.get("q") if isinstance(sw, dict) else None
    lined = {e[0] for e in sw if isinstance(e, (list, tuple)) and e and _hashable(e[0])} - D.shift_over \
        if isinstance(sw, (list, tuple)) else ()
    for prio, nid, to, why, c in wanted:
        if nid not in moved and nid not in lined and hands.via(c) is not None:
            left = dict(hands.spare)
            if _exit_move(D, left, moves, moved, prio, nid, to, why, c):
                hands.spend(c, moves[-1].via)

    # 3. the finished sessions no need took
    for prio, nid, to, why, c in done_later:
        if nid not in moved:
            _exit_move(D, budget, moves, moved, prio, nid, to, why, c)
    return moves


def _waiting(D, sw, hands, moves, moved):
    """Step 1c: the shift change's moves (rosters: its "moves" and its "wait") as the Cantor queues them until each is made
    - {"q": [[nid, kind, why, fb]], "pairs": {nid: her partner}, "pool": [nids taken from the pool]} - served in their
    order after the exits and the appointments and before the needs.  Every woman is looked at again as she is now:

      * "to sleep" (last shift's worker still at her line): to a bed, else rest, else holding, else a pen; while no
        mover or no place is free she waits on - whatever shift it is by then;
      * "to work": through the line's gate (its entry, stops and bars: _rested_for) to a free seat of it, her deck first;
        no seat yet - the last shift's worker is still in it - and she waits; a woman taken from the pool waits while an
        attribution tag lasts (F1(2): no woman added); a pair kind's two go together, to one device, both or neither.

    In the world a move is an order that waits for a Keeper by itself, whatever the budget (rosters: _post); out of it
    only within the background's.  Returns the nids whose entry is over without a move: gone, moved by something else,
    there already, no longer fit."""
    plan = D.plan
    over = set()
    q = sw.get("q") if isinstance(sw, dict) else None
    if not isinstance(q, (list, tuple)):
        return over
    mates = _dict(sw.get("pairs"))
    pool = sw.get("pool")
    pool = {n for n in pool if _hashable(n)} if D.tagged and isinstance(pool, (list, tuple, set, frozenset)) else ()

    def ready(nid, kd):
        """(the woman, None) when her "to work" may be made now, (None, True) when it is over, (None, False) waits."""
        c = D.by_nid.get(nid)
        if c is None or nid in moved or c.get("appt") or c.get("kind") == kd.key \
                or not target_ok(c.get("sex"), c.get("age"), c.get("alive", True)) or not _rested_for(D, c, kd):
            return None, True
        return (None, False) if nid in pool else (c, None)

    def go(c, dest, kind, why, fb):
        via = hands.via(c)
        if via is None:
            via = D.mover(c)                              # (an order for a Keeper: it waits for one by itself)
        else:
            hands.spend(c, via)
        moves.append(Move(c.get("nid"), dest, kind, why, 2, fb, via, None))
        moved.add(c.get("nid"))

    def can(*women):
        """A mover for each of them (both of a pair at once)?"""
        need = sum(1 for c in women if D.mover(c) == "bg" and hands.kept.get(c.get("nid")) is None)
        return need <= hands.spare.get("bg", 0)
    for e in q:
        nid, kind, why = (e[0], e[1], e[2]) if isinstance(e, (list, tuple)) and len(e) >= 3 else (None, None, None)
        if not _hashable(nid) or nid is None or nid in over or nid in moved:
            continue
        kd = plan.kinds.get(kind) if _hashable(kind) else None
        if why == "to sleep":
            c = D.by_nid.get(nid)
            line = plan.kinds.get(c.get("kind")) if c is not None and _hashable(c.get("kind")) else None
            if line is None or not line.shift or c.get("appt"):
                over.add(nid)                             # (off the line already, or on her way off it)
                continue
            to = _once(plan.beds + _done_to(plan, line))
            hit = _way_out(D, c, to, 2) if can(c) else None
            if hit is not None:
                go(c, hit[0], hit[1], "to sleep", tuple(x for x in to if x != hit[1]))
            continue
        c, done = ready(nid, kd) if kd is not None and kd.shift else (None, True)
        if kd is not None and kd.pair:
            mate = mates.get(nid) if _hashable(mates.get(nid)) else None
            b, gone = ready(mate, kd) if c is not None or done is False else (None, True)
            if done or gone or (c is not None and b is not None and not paired_ok(c, b)):
                over.update(n for n in (nid, mate) if n is not None)      # (never one of a pair alone)
                continue
            if c is None or b is None or not can(c, b):
                continue
            dest = next((p[0] for p in D.free.get(kind) or () if p[3] >= 2), None)
            if dest is not None and D.take_at(kind, dest) and D.take_at(kind, dest):
                go(c, dest, kind, "to work", ())
                go(b, dest, kind, "to work", ())
            continue
        if done:
            over.add(nid)
            continue
        dest = D.place(c, kind) if c is not None and can(c) else None
        if dest is not None:
            go(c, dest, kind, "to work", (kind,))
    return over


def _exit_move(D, budget, moves, moved, prio, nid, to, why, c):
    """An exit (or the floor's ask) carried into a move: the first of `to` with a free place (her deck first; a
    working kind only through its full gate), a pen when none has (_way_out), paid by the mover she needs (prio 3 goes
    whatever the budget).  False when it cannot be made this decision (she stays; asked again at the next)."""
    via = D.via(c, budget)
    if via is None and prio < 3:
        return False
    hit = _way_out(D, c, to, prio, pen=not why.startswith("failing"))
    if hit is None or not _spend(budget, via, prio):
        if hit is not None:
            _give_back(D, hit)
        return False
    moves.append(Move(nid, hit[0], hit[1], why, prio, tuple(x for x in to if x != hit[1]), via or D.mover(c), None))
    moved.add(nid)
    return True


def _give_back(D, hit):
    dev_id, k = hit
    if k == PEN:
        D.pen_back(dev_id)
        return
    D._psum.pop(k, None)
    for p in D.free.setdefault(k, []):
        if p[0] == dev_id:
            p[3] += 1
            return
    d = D.dev_by_id.get(dev_id)
    D.free[k].append([dev_id, _deck(d.get("deck")) if d else 1, _hall(d.get("hall")) if d else None, 1])
    D.free[k].sort(key=lambda p: _idkey(p[0]))


def _gate_ok(D, kd, c, gate=None):
    """An appointment's gate: the kind's full gate (_work_ok) - or, for a visit the kind's entry does not describe (the
    Bloom's tonic comes before the marrow its collection gate asks), the appointment's own rule, with the kind's stops,
    its bars and, for a draw kind, the daily draw budget's clause all still applied.  A junk rule refuses."""
    ctx = D.ctx(c)
    if gate is None:
        return _work_ok(D, kd, c, ctx)
    try:
        rule = list(gate) + (list(DRAW_RULE) if kd.draw and DRAW_RULE[0] not in [list(x) for x in gate
                                                                                  if isinstance(x, (list, tuple))]
                             else [])
        K.check_rule(rule, "alloc %s.appointment" % kd.key)
        fn = K.compile_rule(rule)
    except Exception:
        return False
    if not fn(ctx) or (kd.stops_fn is not None and kd.stops_fn(ctx)):
        return False
    return not D.barred(c, kd)


def _appt_ok(D, c, kd):
    """5.4 and 5.5 for an appointment: never out of an active session whose min_h has not passed (only an exit or the
    floor takes her sooner), and a roster's woman only for a light pass of the off group (a grading, a wash, a walk -
    never in her working or sleeping shift, never a draw)."""
    if c.get("st") == "sess":
        cur = D.plan.kinds.get(c.get("kind")) if _hashable(c.get("kind")) else None
        if cur is not None and D.now - _num(c.get("since"), _NEVER) < cur.min_h * GAME_HOUR:
            return False
    if c.get("roster") and (c.get("group") != "off" or not kd.light or kd.draw):
        return False
    return True


def _appointments(D, snap, budget, moves, moved):
    """Step 1 of 5.5: the appointments (a press at the peak, a collection, a handover, a re-grade), each through the
    full gate.  A swap (`swap`: the nid she replaces) is one in for one out: when the outgoing woman is at that kind
    (and at that device, when one is named) the incoming one takes the outgoing one's own place, and the outgoing one
    leaves in the same decision - already moved by an exit or the floor, else to rest (why "replaced"); both move or
    neither does.  While an attribution tag lasts (F1(2)) only such a swap goes: no appointment adds a woman."""
    plan = D.plan
    aps = snap.get("appointments")
    aps = [a for a in aps if isinstance(a, dict) and _hashable(a.get("nid"))] if isinstance(aps, (list, tuple)) else []
    for ap in sorted(aps, key=lambda a: (-_num(a.get("prio"), 2.0), _idkey(a.get("nid")))):
        nid = ap.get("nid")
        c = D.by_nid.get(nid)
        if c is None or nid in moved or not target_ok(c.get("sex"), c.get("age"), c.get("alive", True)):
            continue
        prio = int(clamp(_num(ap.get("prio"), 2.0), 0.0, 3.0))
        sp = _standing_p(c)
        if sp is not None and sp >= prio:
            continue                                      # (a move stands for her: kept, never made again - 5.8)
        swap = ap.get("swap")
        if not _hashable(swap) or (swap is not None and swap == nid):
            continue                                      # (junk, or a woman named to replace herself)
        did = ap.get("dev")
        dev = None
        if did is not None:
            dev = D.dev_by_id.get(did) if _hashable(did) else None
            if dev is None:
                continue                                  # (a device that is not there: no move)
        k = dev.get("kind") if dev is not None else ap.get("kind")
        kd = plan.kinds.get(k) if _hashable(k) else None
        if kd is None or not kd.holds or kd.slots <= 0 or (dev is not None and not _usable(dev)):
            continue
        if not _appt_ok(D, c, kd):
            continue
        if kd.flow:
            if not heart_fit(D, kd, c):
                continue                                  # (F1(3): the Heart's one gate, never relaxed)
        elif not _gate_ok(D, kd, c, ap.get("gate")):
            continue
        if kd.pair or ap.get("pair") is not None:
            _pair_appointment(D, ap, c, kd, dev, prio, budget, moves, moved)
            continue
        out = D.by_nid.get(swap) if swap is not None else None
        so = _standing_p(out) if out is not None else None
        if so is not None and so >= prio:
            continue                                      # (her departure stands already: the swap was made - the
            #                                                incoming woman waits for the place it leaves)
        odev = D.dev_by_id.get(out.get("dev")) if out is not None and _hashable(out.get("dev")) else None
        if out is not None and not (out.get("kind") == k and out.get("st") in ("sess", "done") and odev is not None
                                    and odev.get("kind") == k and _usable(odev) and (dev is None or odev is dev)):
            out = None                                    # (she is not at that kind: there is no place to swap)
        if out is not None:
            dest = odev.get("id")                         # (the outgoing woman's own place)
        elif D.tagged:
            continue                                      # (F1(2): no woman added while a tag lasts)
        elif dev is not None:
            if not D.take_at(k, dev.get("id"), take=False):
                continue
            dest = dev.get("id")
        else:
            dest = D.place(c, k, take=False)
            if dest is None:
                continue
        leave = None
        if out is not None and swap not in moved:
            to = _done_to(plan, kd)
            leave = _way_out(D, out, to, prio)
            if leave is None:
                continue                                  # (she cannot leave now: the swap waits for a place)
        vias = _pay(D, budget, [c, out] if leave is not None else [c], prio)
        if vias is None:
            if leave is not None:
                _give_back(D, leave)
            continue
        if out is None:
            D.take_at(k, dest)                            # (the free place, taken now the move is paid)
        if leave is not None:
            sw = ap.get("swap_why") if isinstance(ap.get("swap_why"), str) and ap.get("swap_why") else "replaced"
            moves.append(Move(swap, leave[0], leave[1], sw, prio, tuple(x for x in to if x != leave[1]),
                              vias[1], None))
            moved.add(swap)
        why = ap.get("why") if isinstance(ap.get("why"), str) and ap.get("why") else "appointment"
        moves.append(Move(nid, dest, k, why, prio, (k,), vias[0], None))
        moved.add(nid)


def _pair_appointment(D, ap, c, kd, dev, prio, budget, moves, moved):
    """A pair appointment (5.7, the Twin Yoke): {"nid": a, "pair": b, "kind" | "dev", "why", "prio"} - both women
    through the full gate and never a parted pair (paired_ok), both into one device with two free places (the one
    named, else the nearest to a), both paid or neither; never while an attribution tag lasts (F1(2): no woman
    added).  A pair kind takes nobody alone."""
    b = D.by_nid.get(ap.get("pair")) if _hashable(ap.get("pair")) else None
    nb = b.get("nid") if b is not None else None
    if b is None or nb == c.get("nid") or nb in moved or D.tagged:
        return False
    if not target_ok(b.get("sex"), b.get("age"), b.get("alive", True)) or not paired_ok(c, b):
        return False
    sb = _standing_p(b)
    if sb is not None and sb >= prio:
        return False                                      # (a move stands for her partner: kept)
    if not _appt_ok(D, b, kd) or not _work_ok(D, kd, b, D.ctx(b)):
        return False
    k = kd.key
    dest = None
    if dev is not None:
        if any(p[0] == dev.get("id") and p[3] >= 2 for p in D.free.get(k) or ()):
            dest = dev.get("id")
    else:
        deck, hall = _deck(c.get("deck")), _hall(c.get("hall"))
        best = None
        for p in D.free.get(k) or ():
            if p[3] < 2:
                continue
            key = (0 if p[1] == deck and hall is not None and p[2] == hall else 1 if p[1] == deck else 2,
                   abs(p[1] - deck), _idkey(p[0]))
            if best is None or key < best[0]:
                best = (key, p[0])
        dest = best[1] if best else None
    if dest is None:
        return False
    vias = _pay(D, budget, [c, b], prio)
    if vias is None:
        return False
    D.take_at(k, dest)
    D.take_at(k, dest)
    why = ap.get("why") if isinstance(ap.get("why"), str) and ap.get("why") else "pair"
    for w, via in ((c, vias[0]), (b, vias[1])):
        moves.append(Move(w.get("nid"), dest, k, why, prio, (), via, None))
        moved.add(w.get("nid"))
    return True


def tie(a, b):
    """Two women's bond (ECONOMY 7.6): the stronger of her index's soc.ties naming the other, either way; kin held
    here read as PAIR_TIE_KIN.  c["ties"] = {nid: w}, c["kin"] = [nid] in the snapshot."""
    best = 0.0
    for x, y in ((a, b), (b, a)):
        if not isinstance(x, dict) or not isinstance(y, dict):
            continue
        ties = x.get("ties")
        if isinstance(ties, dict) and _hashable(y.get("nid")):
            v = _fin(ties.get(y.get("nid")))
            if v is not None and v > best:
                best = clamp(v)
        kin = x.get("kin")
        if isinstance(kin, (list, tuple, set, frozenset)) and _hashable(y.get("nid")) and y.get("nid") in kin:
            best = max(best, PAIR_TIE_KIN)
    return best


def pairs(women, ok=None, n=None):
    """The Yoke's pairs from ties (5.7): every two women both passing ok(c) (default: anyone), bound by a tie of at
    least PAIR_TIE or kin, adults both (target_ok), never a parted pair (paired_ok) - sorted by bond x mean tone, best
    first (equal scores by their ids), each woman in one pair, at most n pairs.  -> [(a, b, score)]."""
    cand = [w for w in women if isinstance(w, dict) and _hashable(w.get("nid"))
            and target_ok(w.get("sex"), w.get("age"), w.get("alive", True)) and (ok is None or ok(w))]
    cand.sort(key=lambda w: _idkey(w.get("nid")))
    scored = []
    for i, a in enumerate(cand):
        ta = _units([K._get(a.get("med"), "tone", 0.8)], 0.8)[0]
        for b in cand[i + 1:]:
            t = tie(a, b)
            if t < PAIR_TIE or not paired_ok(a, b):
                continue
            tb = _units([K._get(b.get("med"), "tone", 0.8)], 0.8)[0]
            scored.append((-(t * 0.5 * (ta + tb)), _idkey(a.get("nid")), _idkey(b.get("nid")), a, b))
    scored.sort(key=lambda e: e[:3])
    used, out = set(), []
    for sc, _, _, a, b in scored:
        if a.get("nid") in used or b.get("nid") in used:
            continue
        used.update((a.get("nid"), b.get("nid")))
        out.append((a, b, round(-sc, 6)))
        if n is not None and len(out) >= n:
            break
    return out


def heart_ok(c, snap=None, now=None, D=None):
    """Audit F1(3): may she be the Heart - rested, fed, warm, of known nerve >= HEART_NERVE and held two game days?
    In the world her live body says it (energy >= 0.6, hunger < 0.4, temperature >= 36.2) with her strain <= 0.3;
    out of the world her strain <= 0.3, her body not failing (no floor ask, no failing flag) and the place that holds
    her feeding and warming her (its kind's body.fed, warmth >= 0.9).  Her nerve is the ledger's (F-10: stale,
    unconfident or after a stale:alloc effect it is unknown - and an unknown nerve never passes).  Never relaxed, and
    closed on junk: a body field missing or not a finite number, a strain that is not a finite number, an unknown
    held time - each refuses (a med record without a strain has never been strained: the DSL's default, 0)."""
    if not isinstance(c, dict) or not target_ok(c.get("sex"), c.get("age"), c.get("alive", True)):
        return False
    if D is None:
        D = _Decision(_with(snap, c), now)
    med = c.get("med") if isinstance(c.get("med"), dict) else {}
    strain = med.get("strain", 0.0)
    strain = _fin(strain) if strain is not None else 0.0
    held = _fin(c.get("held_h"))
    if strain is None or held is None or strain > HEART_STRAIN or held < HEART_HELD_H:
        return False
    ask = c.get("ask") if isinstance(c.get("ask"), str) else ""
    if ask.startswith("failing") or c.get("failing"):
        return False
    body = c.get("body")
    if body is not None and c.get("world", True):
        e, h, t = (_fin(K._get(body, f, None)) for f in ("energy", "hunger", "temp"))
        if e is None or h is None or t is None or e < HEART_ENERGY or h >= HEART_HUNGER or t < HEART_TEMP:
            return False
    else:
        kd = D.plan.kinds.get(c.get("kind")) if _hashable(c.get("kind")) else None
        if kd is None or not kd.fed or kd.warmth < HEART_WARMTH:
            return False
    if D.stale_alloc:
        return False
    gd, led = D.known_of(c)
    nerve = _fin(gd.get("nerve")) if isinstance(gd, dict) else None
    return nerve is not None and nerve >= HEART_NERVE


def heart_fit(D, kd, c, ctx=None):
    """The Heart's one gate (audit F1(3)) - the same where the special allocation chooses and keeps the next heart
    (cantor._plan_hearts) and where allocate carries her appointment out: heart_ok (rested, fed, warm, a known nerve
    >= 0.5, held two game days; never relaxed) and the Heart row's own entry, stops and bars.  Out of the world nobody
    sees her body or her feelings: the row's clauses on them give way to heart_ok's out-of-world reading (her strain,
    no failing, a place that feeds and warms her) - else an unwatched hive's Heart could never be refilled (ECONOMY
    9.5: the same rules watched or not).  kd: the Heart's kind (a kind making flow)."""
    if kd is None or not heart_ok(c, D=D):
        return False
    if ctx is None:
        ctx = D.ctx(c)
    ectx = ctx
    if kd.world_paths and not (c.get("body") is not None and c.get("world", True)):
        ectx = dict(ctx, waive=tuple(ctx.get("waive") or ()) + kd.world_paths)
    if not kd.entry_fn(ectx):
        return False
    if kd.stops_fn is not None and kd.stops_fn(ctx):     # (the stops on her own context: an unseen body stops none)
        return False
    return not D.barred(c, kd)


def top_candidates(D, n=CANDIDATES):
    """At most n women for the needs (5.5): the finished sessions first, then the newcomers, then those holding (the
    longest since a move first); the seeded shuffle breaks ties."""
    pool = []
    for c in D.women:
        st = c.get("st")
        if st not in NEED_STATES:
            continue
        t = _num(c.get("end_t"), _NEVER) if st == "done" else _num(c.get("moved_t"), _NEVER)
        pool.append((_RANK[st], t, D.shuf_rank[id(c)], c))
    pool.sort(key=lambda e: e[:3])
    return [e[3] for e in pool[:n]]


def _needs(D, snap, hands, moves, moved):
    """Step 2 of 5.5: the bounded greedy (want x fit, the best pair first) with the recovery reserve, within the movers the
    finished sessions leave it (hands: _Movers)."""
    plan = D.plan
    if isinstance(snap.get("wants"), dict):
        want = {k: _num(w, 0.0) for k, w in snap["wants"].items()}
    else:
        needs = snap.get("needs") if isinstance(snap.get("needs"), dict) else need_vector(D.levels)
        want = wants(needs, snap)
    shifts = not D.rosters
    cands = [c for c in top_candidates(D) if c.get("nid") not in moved]
    if not cands:
        return
    N = _Need(D, cands)
    cands = N.cands                                 # (in the seeded rank's order: an index is a rank)
    renew = N.renew_k
    renewable = set(k for k in renew if k is not None)
    live = {}
    for k in plan.order:
        kd = plan.kinds[k]
        w = want.get(k, 0.0)
        if w < THRESHOLD or not (D.free.get(k) or k in renewable) or not kd.greedy:
            continue                                # (the Heart and the pairs: the Cantor's special allocations only)
        if not (kd.wantable or (shifts and kd.shift and kd.holds and kd.slots > 0)):
            continue
        live[k] = w
    if not live:
        return
    # the recovery reserve (5.5, 8.4): the free recovery places against the draws ending within 4 gh
    rec_kinds = [k for k in plan.recovery if set(plan.kinds[k].treats) & set(DRAW_NEEDS)]
    free_rec = sum(p[3] for k in rec_kinds for p in D.free.get(k, ()))
    horizon = D.now + RESERVE_H * GAME_HOUR
    releases = 0
    for c in D.women:
        kd = plan.kinds.get(c.get("kind")) if _hashable(c.get("kind")) else None
        if kd is not None and kd.draw and c.get("st") in ("sess", "done") and c.get("nid") not in moved \
                and _num(c.get("end_t"), D.now) <= horizon:
            releases += 1
    short = False

    def counted(kd):
        """A draw whose session ends within the reserve's horizon (its release needs a recovery place in 4 gh)."""
        return kd.draw and (kd.cap_h is None or kd.cap_h <= RESERVE_H)

    def make_short():
        for kk in plan.draw_kinds:
            if kk in live:
                live[kk] *= RESERVE_X
    if free_rec < releases:
        short = True
        make_short()
    # gates and base fits, a kind at a time: (order best first, {i: base fit})
    base = {}
    for k in list(live):
        kd = plan.kinds[k]
        m, relax = N.gate_mask(kd)
        if not m:
            continue
        order, fits = N.fits(kd, m, relax)
        if order:
            base[k] = (order, fits)
    used = [False] * N.n
    stuck = [False] * N.n                           # (her mover spent: she may only be renewed where she is)
    start = dict.fromkeys(base, 0)                  # (a kind's order: every woman before it is gone for good)
    best = {}
    far = _far(D)
    near = 1.0 - MOVE_COST[1]
    deck_i, hall_i = N.deck, N.hall

    def best_of(k):
        """The best remaining woman for k: (fit, i) with the move term at the current places, or None (ties: the
        lower index, the seeded rank).  Her base fits are sorted best first: no later woman beats a fit already
        above her base (the move term is at most 1)."""
        order, fits = base[k]
        j, end = start[k], len(order)
        while j < end and (used[order[j]] or (stuck[order[j]] and renew[order[j]] != k)):
            j += 1
        start[k] = j
        halls, decks = D.psum(k)
        top = None
        tf = 0.0
        for i in order[j:] if j else order:
            if used[i] or (stuck[i] and renew[i] != k):
                continue
            bf = fits[i]
            if top is not None and bf < tf:
                break
            if renew[i] == k:
                mv = 1.0                            # (renewed where she is)
            elif not decks:
                continue
            else:
                dk = deck_i[i]
                if dk in decks:
                    h = hall_i[i]
                    mv = 1.0 if h is not None and (dk, h) in halls else near
                else:
                    mv = far
            f = bf * mv
            if top is None or f > tf or (f == tf and i < top):
                top, tf = i, f
        return None if top is None else (tf, top)
    for k in base:
        best[k] = best_of(k)
    korder = [k for k in plan.order if k in base]
    while True:
        pick = None
        ps = 0.0
        for k in korder:
            b = best[k]
            if b is None:
                continue
            sc = live[k] * b[0]
            if pick is None or sc > ps:
                pick, ps = (sc, k, b[1]), sc
        if pick is None or pick[0] < THRESHOLD:
            break
        sc, k, i = pick
        c = cands[i]
        if renew[i] != k and hands.via(c) is None:
            # her mover is spent - and so is every other woman's who needs that mover: all of them leave the
            # greedy at once (a renewal in place needs none), the kinds they led re-weighed once
            for j in range(N.n):
                if not used[j] and not stuck[j] and hands.via(cands[j]) is None:
                    stuck[j] = True
            for kk in korder:
                b = best[kk]
                if b is not None and stuck[b[1]] and renew[b[1]] != kk:
                    best[kk] = best_of(kk)
            continue
        if not short and counted(plan.kinds[k]) and releases + 1 > free_rec:
            short = True                            # (this draw would leave a release with no recovery place)
            make_short()
            continue
        freed = False
        if renew[i] == k:
            dest, via = c.get("dev"), None          # (her session renewed at her own device: no mover)
            freed = hands.stays(c)
        else:
            via = hands.via(c)
            dest = D.place(c, k)
            if dest is None:
                best[k] = best_of(k)
                continue
            hands.spend(c, via)
        moves.append(Move(c.get("nid"), dest, k, "need:" + k, 1, (k,) + plan.rest_for(k), via, None))
        moved.add(c.get("nid"))
        used[i] = True
        live[k] *= DIMINISH
        if counted(plan.kinds[k]):
            releases += 1
        if freed and True in stuck:                 # (a mover free again: whoever waited for one is weighed again)
            stuck = [False] * N.n
            start = dict.fromkeys(base, 0)
            for kk in korder:
                best[kk] = best_of(kk)
            continue
        for kk in korder:
            if kk == k or (best[kk] is not None and best[kk][1] == i):
                best[kk] = best_of(kk)


# ====================================================================== the movers (5.10)
def movers(ms=None):
    """The movers' budget of a decision (5.10): world - the free Keepers in the world (a count or one a deck);
    calls - CALL_MAX hushed women while the Carillon is unwedged and sap is at least 0.25, one call a decision; bg -
    the background's I/O moves (6).  ms: {"world", "calls", "bg"} given outright, or {"keepers", "carillon", "sap",
    "io"}."""
    ms = ms if isinstance(ms, dict) else {}
    if all(k in ms for k in ("world", "calls", "bg")):
        return {k: max(0, int(_num(ms.get(k), 0.0))) for k in ("world", "calls", "bg")}
    kp = ms.get("keepers", 0)
    world = sum(max(0, int(_num(x, 0.0))) for x in kp) if isinstance(kp, (list, tuple)) else max(0, int(_num(kp, 0.0)))
    calls = CALL_MAX if ms.get("carillon") and _num(ms.get("sap"), 0.0) >= CALL_SAP else 0
    bg = max(0, int(_num(ms.get("io"), IO_MOVES)))
    return {"world": world, "calls": calls, "bg": bg}


# ====================================================================== the shift (5.6)
def _built(snap, plan):
    """{kind: [devices, seats]} of the built, unbroken devices."""
    out = {}
    for d in _devices(snap):
        if d.get("broken"):
            continue
        k = d.get("kind")
        if _hashable(k) and k in plan.kinds:
            e = out.setdefault(k, [0, 0])
            e[0] += 1
            e[1] += int(_num(d.get("slots"), plan.kinds[k].slots))
    return out


def shift_targets(snap, now=None):
    """The workers wanted this shift on each labour line (economy_minds.md 5.6), {kind: n}, never more than its
    seats (now: clock s - the hour, the tags and the shift; default snap["now"]):
        power   lump = need_pu x 1.05 (x1.4 when a deck is under 0.6; x0.75 with lumen over 30 and every deck over
                0.8); walkers = min(3 x dynamos, ceil(lump / 0.3)); cells = min(8 x strings,
                ceil(max(0, lump - 0.3 x walkers) / 0.065))
        torque  by day 4 climbers; by night 0 - or 2 while newcomers wait, a launch is planned or the alarm is 0.2
        sap     0 while sap is over 0.75, else min(8, ceil((T + 0.15 - sap) / (0.055 x 4))) (T 0.6, 0.8 at alarm 0.4)
        water   pairs: 0 over 0.7, 1 over 0.4, else every beam
        loom    1 + 2 (a labour hive) + 2 (plates or silk under 10) + 1 (a growth queued)
    While an attribution tag lasts (F1(2)) no line is wanted above its last shift's working count."""
    snap = snap if isinstance(snap, dict) else {}
    now = _num(snap.get("now") if now is None else now, 0.0)
    plan = plan_of(snap.get("kinds"))
    lv = snap.get("levels") if isinstance(snap.get("levels"), dict) else {}
    built = _built(snap, plan)
    hour = _num(_lv(lv, "hour"), hive_hour(now))
    day = 6.0 <= hour < 22.0
    alarm = _num(_lv(lv, "alarm"), 0.0)
    out = {}
    banks = _per_deck(_lv(lv, "bank", 1.0), 1.0)
    need_pu = _lv(lv, "need_pu", 0.0)
    need_pu = sum(_num(x, 0.0) for x in need_pu) if isinstance(need_pu, (list, tuple)) else _num(need_pu, 0.0)
    lumen = _num(_lv(lv, "lumen"), _num(_dict(_lv(lv, "stock")).get("lumen"), 0.0))
    lump = need_pu * 1.05
    if any(b < 0.6 for b in banks):
        lump *= 1.4
    elif lumen > 30 and all(b > 0.8 for b in banks):
        lump *= 0.75
    walkers = 0
    if "dynamo" in built:
        walkers = min(3 * built["dynamo"][0], int(math.ceil(lump / 0.3)), built["dynamo"][1])
        out["dynamo"] = walkers
    if "galvanic" in built:
        out["galvanic"] = min(8 * built["galvanic"][0], built["galvanic"][1],
                              int(math.ceil(max(0.0, lump - 0.3 * walkers) / 0.065)))
    if "stepmill" in built:
        night = 2 if (_lv(lv, "newcomers") or _fin(_lv(lv, "launch_h")) is not None or alarm >= 0.2) else 0
        out["stepmill"] = min(4 if day else night, built["stepmill"][1])
    if "galley" in built:
        sap = _num(_line(lv, "sap"), 1.0)
        T = 0.8 if alarm >= 0.4 else 0.6
        n = 0 if sap > 0.75 else min(8, int(math.ceil((T + 0.15 - sap) / (0.055 * 4))))
        out["galley"] = min(max(0, n), built["galley"][1])
    if "yoke" in built:
        w = _num(_line(lv, "water"), 1.0)
        beams = built["yoke"][0]
        pairs = 0 if w > 0.7 else 1 if w > 0.4 else beams
        out["yoke"] = min(2 * min(pairs, beams), built["yoke"][1])
    if "loom" in built:
        st = _dict(_lv(lv, "stock"))
        n = 1 + (2 if snap.get("doctrine") == "labor" else 0) \
            + (2 if _num(st.get("plates"), 99.0) < 10 or _num(st.get("silk"), 99.0) < 10 else 0) \
            + (1 if _lv(lv, "growth_queued") else 0)
        out["loom"] = min(n, built["loom"][1])
    out = {k: v for k, v in out.items() if k in plan.kinds and plan.kinds[k].shift}
    if live_tags(snap, now):
        sh = snap.get("shift") if isinstance(snap.get("shift"), dict) else {}
        n = shift_n(now)                                     # (the shift starting now; its last is n - 1)
        ro = sh.get("roster") if isinstance(sh.get("roster"), dict) else {}
        for k in out:
            groups = ro.get(k)
            last = groups[(n - 1) % 3] if isinstance(groups, (list, tuple)) and len(groups) == 3 else []
            out[k] = min(out[k], len(last) if isinstance(last, (list, tuple)) else 0)
    return out


def rosters(snap, rng=None, now=None):
    """The shift change (economy_minds.md 5.6) -> {"n", "group", "roster", "moves", "targets"}: for every labour kind
    the roster's three groups (A, B, C: shift n is worked by group n % 3); the dead, the gone, the injured and the
    barred dropped; last shift's workers to the Somnarium (a bed each, prio 2 "to sleep"; no bed - holding); this
    shift's group cut to the line's target and filled from the pool by fit (rested, adults, on no roster, not in a
    session) - then sent to work (prio 2 "to work").  The third group is off (light passes only).  While an attribution
    tag lasts (F1(2)) the targets stay at last shift's count and nobody is taken from the pool.  With no Somnarium or
    its clock cut: no rosters (labour is staffed as wants) - "moves" is empty and "cut" True.  The shift's moves are
    orders posted for the shift: each names the mover it needs (a Keeper, a call) and goes even when this decision's
    budget is spent - a Keeper takes it as one frees (the budget is spent while it lasts); dropping them would keep
    last shift's workers on the line a whole shift more.  Out of the world a move is a pending move, made only within
    the background's budget (background.io_moves, WP-17): the ones past it are returned in "wait" (the Cantor posts
    them at its next decisions, the shift's roster already set).  A woman with a move standing at prio 2 or more keeps
    it."""
    snap = snap if isinstance(snap, dict) else {}
    D = _Decision(snap, now, rng)
    plan = D.plan
    sh = snap.get("shift") if isinstance(snap.get("shift"), dict) else {}
    n = shift_n(D.now)
    old = sh.get("roster") if isinstance(sh.get("roster"), dict) else {}
    old = {k: _groups(v) for k, v in old.items()}
    out = {"n": n, "group": "ABC"[n % 3], "roster": {k: [list(g) for g in v] for k, v in old.items()}, "moves": [],
           "wait": [], "targets": {}, "cut": False, "pool": [], "pairs": {}}
    if not rosters_run(snap):
        out["cut"] = True
        return out
    targets = shift_targets(snap, D.now)
    out["targets"] = targets
    tagged = D.tagged
    budget = movers(snap.get("movers") if isinstance(snap.get("movers"), dict) else snap)
    on_roster = set()
    for k, groups in old.items():
        for g in groups:
            on_roster.update(g)
    beds = plan.beds
    taken = set()
    for k in plan.order:
        kd = plan.kinds[k]
        if not kd.shift or k not in targets:
            continue
        groups = [list(g) for g in old.get(k) or _groups(None)]
        for g in groups:
            g[:] = [nid for nid in g if _keep(D, nid, kd)]
        working = groups[n % 3]
        sleeping = groups[(n - 1) % 3]
        for nid in sleeping:
            c = D.by_nid.get(nid)
            if c is None or nid in taken or c.get("kind") not in (k, None) or c.get("st") not in ("sess", "done"):
                continue
            if (_standing_p(c) or -1.0) >= 2:
                continue                                  # (a move stands for her: kept)
            to = _once(beds + _done_to(plan, kd))
            hit = _way_out(D, c, to, 2)
            via = _post(D, c, budget) if hit is not None else None    # (nowhere to lie down yet: she waits for a place)
            hit = hit or (None, to[0] if to else PEN)
            (out["moves"] if via is not None else out["wait"]).append(
                Move(nid, hit[0], hit[1], "to sleep", 2, beds or plan.holding, via or D.mover(c), None))
            taken.add(nid)
        tgt = targets[k]
        ready = []
        for nid in working:
            c = D.by_nid.get(nid)
            if c is None or nid in taken:
                continue
            if _rested_for(D, c, kd):
                ready.append(nid)
        if kd.pair:                                       # (5.7: the Yoke works in pairs from ties, never alone)
            working[:] = _roster_pairs(D, kd, ready, tgt, tagged, on_roster, taken, budget, out)
            out["roster"][k] = groups
            continue
        working[:] = ready[:tgt]
        if len(working) < tgt and not tagged:
            pool = [c for c in D.shuffled if c.get("nid") not in on_roster and c.get("nid") not in taken
                    and c.get("st") in ("hold", "new", "done") and not c.get("appt")]
            scored = []
            N = _Need(D, pool) if pool else None
            if N is not None:
                m, relax = N.gate_mask(kd)
                halls, decks = D.psum(k)
                order, fits = N.fits(kd, m, relax) if m else ((), {})
                for i in order:
                    f = fits[i] * (N.move(i, halls, decks, _far(D)) or 0.0)
                    if f > 0:
                        scored.append((-f, i, N.cands[i].get("nid")))
            scored.sort()
            for _, _, nid in scored[:tgt - len(working)]:
                working.append(nid)
                on_roster.add(nid)
                out["pool"].append(nid)
        for nid in working:
            c = D.by_nid.get(nid)
            if c is None or nid in taken:
                continue
            if c.get("kind") == k and c.get("st") == "sess":
                taken.add(nid)
                continue
            if (_standing_p(c) or -1.0) >= 2:
                continue                                  # (a move stands for her: kept)
            dest = D.place(c, k)
            via = _post(D, c, budget) if dest is not None else None   # (every seat taken: she waits for the one the
            (out["moves"] if via is not None else out["wait"]).append(   # last shift's worker leaves)
                Move(nid, dest, k, "to work", 2, (k,), via or D.mover(c), None))
            taken.add(nid)
        out["roster"][k] = groups
    return out


def _roster_pairs(D, kd, ready, tgt, tagged, on_roster, taken, budget, out):
    """A pair kind's working group this shift (5.6 with 5.7): pairs from ties among the group's ready members first,
    then - untagged - pairs with the pool's rested women (never a parted pair), at most tgt // 2 pairs; a pair already
    at work together in one device stays; every other pair goes to one device with two free places ("to work"), or
    waits as a pair (out["pairs"]) until one has them or the movers are there.  Returns the working group (its nids,
    pair by pair)."""
    k = kd.key
    want = max(0, int(tgt) // 2)
    mem = [D.by_nid[n] for n in ready if n in D.by_nid]
    got = pairs(mem, n=want) if want else []
    if len(got) < want and not tagged:
        paired = {x.get("nid") for a, b, _ in got for x in (a, b)}
        pool = [c for c in D.shuffled if c.get("nid") not in on_roster and c.get("nid") not in taken
                and c.get("st") in ("hold", "new", "done") and not c.get("appt") and D.eligible(c, need=False)
                and _rested_for(D, c, kd)]
        rest = [c for c in mem if c.get("nid") not in paired] + pool
        got += pairs(rest, n=want - len(got))
    working = []
    for a, b, _ in got:
        na, nb = a.get("nid"), b.get("nid")
        if a.get("kind") == k and b.get("kind") == k and a.get("st") == "sess" and b.get("st") == "sess" \
                and a.get("dev") == b.get("dev") and a.get("dev") is not None:
            working += [na, nb]                           # (at work together already: they stay)
            taken.update((na, nb))
            continue
        dest = next((p[0] for p in D.free.get(k) or () if p[3] >= 2), None)
        trial = dict(budget)
        vias = [_post(D, w, trial) for w in (a, b)]
        go = dest is not None and None not in vias       # (both now, or both wait: a pair is never split)
        if go:
            D.take_at(k, dest)
            D.take_at(k, dest)
            budget.update(trial)
        for w, v in zip((a, b), vias):
            (out["moves"] if go else out["wait"]).append(
                Move(w.get("nid"), dest, k, "to work", 2, (), (v if go else None) or D.mover(w), None))
            taken.add(w.get("nid"))
            if w.get("nid") not in on_roster:
                out["pool"].append(w.get("nid"))
                on_roster.add(w.get("nid"))
        out["pairs"].update({na: nb, nb: na})
        working += [na, nb]
    return working


def _groups(v):
    """A roster's three groups as lists of nids (a saved record's junk group or id is skipped)."""
    gs = list(v)[:3] if isinstance(v, (list, tuple)) else []
    out = [[x for x in g if x is not None and _hashable(x)] if isinstance(g, (list, tuple)) else [] for g in gs]
    while len(out) < 3:
        out.append([])
    return out


def _post(D, c, budget):
    """The mover of a shift's move: the one the budget pays while it lasts; past it, in the world, the one she needs
    (the order waits for a Keeper); out of the world None (a pending move is made only within the background's
    budget, background.io_moves: the move waits for the next decision)."""
    via = D.via(c, budget)
    if via is None:
        m = D.mover(c)
        return None if m == "bg" else m
    budget[via] -= 1
    return via


def _keep(D, nid, kd):
    """Is she still the roster's (5.6): known, alive, an adult woman, not injured, not barred from the kind."""
    c = D.by_nid.get(nid)
    if c is None or not c.get("alive", True) or c.get("injured"):
        return False
    if not target_ok(c.get("sex"), c.get("age"), c.get("alive", True)):
        return False
    return not D.barred(c, kd)


def _rested_for(D, c, kd):
    """Is she fit to work the line this shift: the kind's gate (entry, stops, bars), or - for a care-critical line of
    the hive's own, untagged - its stops and rested-lite (F1(4))."""
    ctx = D.ctx(c)
    if _work_ok(D, kd, c, ctx):
        return True
    if D.crit and set(kd.makes) & D.crit and "flow" not in kd.makes and c.get("group") != "sleep":
        stops_hit = kd.stops_fn is not None and kd.stops_fn(ctx)
        lite = _RESTED_LITE_FN if ctx.get("body") is not None else _RESTED_UNSEEN_FN
        return not stops_hit and lite(ctx) and not D.barred(c, kd)
    return False


# ====================================================================== the first place (ECONOMY 4.5)
def place_one(snap, c, why="intake", rng=None, now=None):
    """Where a woman goes first -> Move or None (no free place; she waits): the v2 first_station (ECONOMY 4.5),
    condition-aware.  why "intake" (a newcomer): the Lavage when it can take her, then the Carousel, then holding;
    "failing:<vital>": the recovery kinds treating it; "returned" (an escape caught), "freed" and anything else: rest -
    the rest kinds no harsher than her last place (`kind`; a niche when she has none), never a working, draw or
    crowned kind and never a restraint (F2: an escape is resistance, and its answer is a niche like anyone's; the
    needs may place her later, through the normal gates).  Never a place for a woman the hive may not take
    (target_ok)."""
    snap = snap if isinstance(snap, dict) else {}
    if not isinstance(c, dict) or not target_ok(c.get("sex"), c.get("age"), c.get("alive", True)):
        return None
    D = _Decision(_with(snap, c), now, rng)
    plan = D.plan
    why = why if isinstance(why, str) and why else "intake"
    failing = why.startswith("failing")
    rest = not failing and why != "intake"
    if failing:
        order = plan.care_for(why.split(":", 1)[1] if ":" in why else None)
    elif why == "intake":
        order = tuple(k for k in ("lavage", "carousel") if k in plan.kinds) + plan.holding
    else:
        last = c.get("kind") if _hashable(c.get("kind")) else None
        order = plan.rest_for(last if last in plan.kinds else None)
    ctx = D.ctx(c)
    for k in order:
        kd = plan.kinds.get(k)
        if kd is None or not D.free.get(k):
            continue
        if rest and (kd.work or kd.draw or kd.crowned or kd.distressing):
            continue                                          # (F2: rest only - never work, a draw, a crown)
        if D.tagged and kd.work:
            continue                                          # (F1(2): no new working session while a tag lasts)
        if kd.work and not failing and not _work_ok(D, kd, c, ctx):
            continue
        dest = D.place(c, k)
        if dest is not None:
            prio = 3 if failing else 2
            return Move(c.get("nid"), dest, k, why, prio, tuple(x for x in order if x != k), None, None)
    return None


# ====================================================================== the Cantor's view (5.12)
def view(snap, moves=None):
    """The Cantor's view for panels (economy_minds.md 5.12): {"needs": the top 6 (res, need), "decks": {d: {"P", "band",
    "staffed": {kind: [held, slots]}, "short": [kinds wanted (want >= 0.3) with a place still free on the deck],
    "keepers"}}, "shift": {"n", "group", "next_t"}, "queue": {"moves", "orders"}, "plan": the growth plan} - pure, from
    the snapshot."""
    snap = snap if isinstance(snap, dict) else {}
    plan = plan_of(snap.get("kinds"))
    lv = snap.get("levels") if isinstance(snap.get("levels"), dict) else {}
    needs = snap.get("needs") if isinstance(snap.get("needs"), dict) else need_vector(lv)
    top = sorted(((r, round(_num(v, 0.0), 3)) for r, v in needs.items() if _num(v, 0.0) > 0),
                 key=lambda e: (-e[1], e[0]))[:TOP_NEEDS]
    want = snap.get("wants") if isinstance(snap.get("wants"), dict) else wants(needs, snap)
    banks = _per_deck(_lv(lv, "bank", 1.0), 1.0)
    bands = _lv(lv, "band")
    bands = list(bands) if isinstance(bands, (list, tuple)) else [None, None, None]
    kp = (snap.get("movers") or {}).get("keepers") if isinstance(snap.get("movers"), dict) else snap.get("keepers")
    decks = {}
    for d in (1, 2, 3):
        decks[d] = {"P": round(banks[d - 1], 3), "band": bands[d - 1] if len(bands) >= d else None, "staffed": {},
                    "short": [], "keepers": int(_num(kp[d - 1], 0.0)) if isinstance(kp, (list, tuple))
                    and len(kp) >= d else None}
    for dv in _devices(snap):
        if not _hashable(dv.get("kind")) or dv.get("kind") not in plan.kinds:
            continue
        k = dv["kind"]
        d = max(1, _deck(dv.get("deck")))
        slots = int(_num(dv.get("slots"), plan.kinds[k].slots))
        if slots <= 0:
            continue
        held = max(0, slots - int(_num(dv.get("free"), 0.0)))
        e = decks[d]["staffed"].setdefault(k, [0, 0])
        e[0] += held
        e[1] += slots
    for d in decks:
        for k, (held, slots) in decks[d]["staffed"].items():
            if _num(want.get(k), 0.0) >= WANT_FLOOR and held < slots:
                decks[d]["short"].append(k)
    now = _num(snap.get("now"), 0.0)
    n = shift_n(now)
    orders = snap.get("orders")
    return {"needs": top, "decks": decks,
            "shift": {"n": n, "group": "ABC"[n % 3], "next_t": round(shift_start(n + 1), 1)},
            "queue": {"moves": len(moves or ()), "orders": len(orders) if isinstance(orders, (list, dict)) else 0},
            "plan": snap.get("plan")}


def paired_ok(a, b):
    """May two women share a Twin Yoke (5.7, the defy_with answer): neither names the other in her notes' defy_with."""
    na = a.get("notes") if isinstance(a, dict) and isinstance(a.get("notes"), dict) else {}
    nb = b.get("notes") if isinstance(b, dict) and isinstance(b.get("notes"), dict) else {}
    na = na.get("defy_with") if isinstance(na.get("defy_with"), (list, tuple)) else ()
    nb = nb.get("defy_with") if isinstance(nb.get("defy_with"), (list, tuple)) else ()
    return (b.get("nid") if isinstance(b, dict) else None) not in na and \
        (a.get("nid") if isinstance(a, dict) else None) not in nb
