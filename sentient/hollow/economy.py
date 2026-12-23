"""The factory's ledger: lines, power per deck, stocks, debts, the care reserve and the sabotage tags of a v2 hive.

The design is economy_minds.md 1.3, 2.1-2.7, 2.9-2.12 and Appendix A, with integration.md F-5, F-7, P-2, 3.6 and 3.9 and
the audit's D3 (the lumen care reserve) and F1(1) (attribution tags, the aliens' own fallbacks first); plan.md WP-05.
A v2 hive (hive["gen"] == 2) is settled once a beat by settle(): closed form over the beat being settled, whatever its
length (a near beat's second, a far beat's 20 s, a remote beat's 120 s, a day caught up at once - plan WP-ECONZ).  The
decks' power runs event by event within the beat (_Window): between two events every rate is constant, so the banks,
the cells and each deck's heat move in closed form and the next event's clock time is exact - a band crossed, a deck
dark or lit again, the free cells or every cell run out, a landing, a power maker's or a cells' maker's turn (taken
there, with the ledger as it stands then), RELEASE's next device, a dark deck's women moved, the comfort lamps
switched - and each release or move happens at its time with its places worked to it, as the background's landings
are.  Then the lines and the stocks (care first) over the beat.  Producers put what they make in their own work()
through put(); consumers outside the settle draw through draw().  Nothing here raises an alarm (F-5: the panel's
raise_alarm is the one door) and nothing here touches a body.  A v1 hive has no "eco" block: every reader answers as
the v1 code reads it (hive["power"]).

    init_eco(hive, plan=None, now=None)    every v2 key of the hive record (ECONOMY 1.3); ensure(hive) fills the gaps
    settle(H, hive, dtc, now, beat=None)   the beat's ledger (2.4.1): power (2.5) in closed form within the beat, lines
                                           (2.2, 2.6), stocks; beat: background.ready's record (the landings at their
                                           ETAs; "turns": the window takes the power makers' and cells' makers' turns)
    scope(hive), invalidate(hive)          the per-beat scope: the device table kept and read without walking the hive
                                           (never stale: checked at every read), dropped after growth; forget() lets
                                           every kept table go (a world unloaded - a dropped hive's goes by itself)
    stepped(dev)                           a power maker or a maker of cells (its turns are the ledger window's)
    level(hive, line, dev=None)            a line (a per-deck line at dev's deck); study(hive, key, sub) knowledge 0..1
    learn(hive, key, amount, sub=None)     a knowledge kind's gain (put() of a knowledge key comes here)
    power_at(hive, dev) / band(hive, dev)  dev's deck bank and band (F-7: deck 0 and v1 devices read deck 1)
    rate(hive, dev, k=None)                satisfaction x power factor x multiplier: every v2 procedure scales by it
    mult(hive, dev, sp=None)               the multipliers' product, 0.6..1.4 (2.7)
    made(H, hive, dev, res, h, occ=None)   what dev makes of res over h game hours at this beat's rate (for work())
    put(hive, res, amount, dev=None)       into the bank: a debt paid first, the rest up to the cap (the excess spilled)
    draw(hive, res, amount, care=False)    care in full (a debt booked for what is not there); anything else only
                                           above the resource's reserve and never while a care debt stands
    draw_line(hive, line, amount)          an event's use of a stored line (a capsule trip, a grille lift, a launch)
    needs(H, hive)                         the Cantor's need vector, each 0..1 (5.2)
    view(hive)                             lines, banks, bands, stocks with caps, debts, reserves, tags, fallbacks
    levels_msg(hive)                       the browser's `levels` message (P-2), None for a v1 hive
    deck_index(dev)                        0..2 (F-7)
    care_reserve(hive)                     the lumen cells kept for care: N game hours of every deck's care load (D3)
    black_start(hive, deck, now, by)       a Wright's spark at a dark deck's trunk: charge 1.0 spent, the bank at 0.2
    may_arc(H, hive, now)                  may the spire throw its bolt now?  (the running kinds that keep it are asked)
    dark_moves(H, hive, now)               a dark deck's women moved to the other decks' wards within 1 gh (D3)
    sabotage(H, hive, dev, key, by, now, arg=None)
                                           a verb's lasting effect (3.9's grammar) and its attribution tags (F1(1));
                                           arg: an @deck effect's deck (1..3: the Murmur's vein)
    take_loot(H, hive, dev, key, by, ...)  a loot verb: the items, the stock debited (3.6); lumen only above the
                                           reserve; tagged like a sabotage (the stock it took; for lumen every deck)
    tagged(hive, what, now=None)           the live tag for "line:<k>", "deck:<d>" or "stock:<r>" - {until, by, dev,
                                           eff, t, of: every effect standing behind it} - or None
    fallbacks(hive) / care_critical(hive)  the published fallback flags; the hive's own droughts (never a tagged one)
    mend(hive, dev, now)                   a Wright's service: every line hold dev left lifted (a cut vein, a bled pawl,
                                           a line held at its floor)
    resume(dev, by=None, hive=None)        a stop or a jam undone (a restart, an unjam): every mark the effect left;
                                           with the hive, a Ganglion's grounding and a Somnarium's cut shift clock too

Rules that are this module's own (each written down where it is applied):
  * a line no built device makes is held where the hive was founded (LINE0): a factory whose producer kind is not live
    yet reads its founding value, never a drought (plan 0.4: kinds come online one wave at a time);
  * instantaneous lines are smoothed by 1 - exp(-dtc / tau) (the closed form of 2.2's min(1, dtc / tau): the same value
    whatever the step, E1/H13);
  * the care reserve is drawn by care alone and not by the pile's rate cap; a dark deck's care (the care kinds and the
    comfort lamps of its wards) runs from the cells directly (D3);
  * the stored lines sap, pneuma, charge and brine are used by events (draw_line), not by the settle: a kind's row that
    eats one names its amount an event; water is drawn every beat (drinking as care, the processes in their order);
  * the trunk runs through the engine deck: while deck 3 is dark the lit decks run on the battery alone; a deck lets
    its powered holders go the moment it goes dark (and anyone a powered holder takes in there later), its care kinds
    the moment the cells run dry; a kind that makes power never does; RELEASE lets one device go every RELEASE_EVERY
    clock seconds (2.5's "one device a beat" at the near cadence, a rate in clock time); a dark deck's women are
    moved DARK_GRACE_H after it went dark, decks 1 and 2 light again through the trunk TRUNK_BACK_H after deck 3 and
    they stood so - every one of them at its clock time within the beat, the same at every beat size;
  * once the care reserve is spent no woman stays in a care device of a dark deck, nor in a comfort kind's while its
    halls are cold (under COMFORT_HEAT: the Shelf Ward's springs hold her without power, the lamps the cells ran were
    her warmth): she goes to a ward or a pen of a lit deck - the emptiest lit pen even past its room (warmth, never the
    cold); in the world she is set down with a Keeper's order to a lit pen (why "dark", prio 3);
  * the window's releases and the dark decks' moves read and write the women's records directly, at their clock times
    (Devices.power_fail / release_record, background.put_at) - care and safety events, outside background.io's
    per-beat cap (ECONOMY 9.3): bounded by RELEASE_EVERY (one device a clock second while a deck stays in RELEASE),
    by each holder of a deck gone dark and by the women on the dark decks (each moved once); the same I/O at every beat
    size in clock time, more of it in one long beat (routed to WP-22 / Z3: the queue would move them to a later beat);
  * the makes no v1 code makes yet (the vine's gel, the cradle's resin) are put by the settle until the kind's module
    declares eco_puts; v1 fixtures work by V1_ACTIVE (the skin vat while a face grows, a rest niche while one mends);
  * an attribution tag (F1(1)) keeps every effect standing behind it and lives while any of them stands: its device
    still stopped, jammed or broken; a hold it left still on; a stock or a refilled line (sap, pneuma, water, charge,
    brine, a mainspring) not back where the effect found it; the shift clock still cut; the falsified sum not flown;
    a deck still below the band it had when an effect on the trunk's power began - then TAG_MARGIN_H more.  An
    effect on power (a power maker stopped, jammed or broken; a trunk line zeroed; a grounded nerve under a crowned
    power maker; lumen looted) tags every deck and line:power, since the trunk feeds them all;
  * a water hold never takes the cisterns under their drinking reserve (CONTROLS 3.5); line_zero@deck holds off the
    device's share to one deck (a cut vein), line_zero@dev its whole share, both until a Wright's service.
"""
import math
import operator
import sys

from ..core import errors
from . import kindspec as K

GAME_HOUR = K.GAME_HOUR
GAME_DAY = K.GAME_DAY
DAY0_H = 6.0                        # the clock's day 0 begins at 06:00 (sim/clock.py: day_float = t / 1200 + 0.25)

# ====================================================================== constants (Appendix A)
BASE = {"small": 0.05, "medium": 0.08, "large": 0.10}       # pu a deck: hall lamps, irises, pumps
TAU_P = 300.0                       # clock s: a bank at 1.0 empties in 6 gh at a 1.0 pu deficit
CELL_E = 0.05                       # pu-gh a lumen cell
DIS_BASE, DIS_STRING = 0.10, 0.05   # the pile's discharge rate: 0.10 + 0.05 a Galvanic String
CHG_EFF = 0.6                       # the pile charges cells from surplus at this efficiency
TRUNK = (0.92, 0.06)                # trunk efficiency T = 0.92 + 0.06 x brine
BAND_AT = (("full", 0.6), ("dim", 0.3), ("shed", 0.15), ("release", 0.05))   # failed below the last
FAIL_AT = 0.05
UNFAIL = 0.1                        # a dark deck lights again at this bank (the wheel's climb, the trunk)
BLACK_BANK = 0.2                    # a black start sets the bank here ...
BLACK_CHARGE = 1.0                  # ... spending this much of the spire's charge
ARC_TRIES = 3                       # the spire says "not now" (may_arc) this often at most: then a launch goes without, a dark deck does not
LAUNCH_NEAR_H = 6.0                 # game hours before a planned launch the spire's pile is not shed (2.5)
TRUNK_BACK_H = 1.0                  # decks 1 and 2 light again once deck 3 has stood lit this long (and they were dark)
RESERVE_H = 6.0                     # N: game hours of every deck's care load kept in cells (audit D3; PD-5)
DARK_GRACE_H = 0.25                 # a deck dark this long: its women go to the other decks' wards (all within 1 gh)
COMFORT_HEAT = 0.7                  # under this heat the comfort kinds' floor lamps draw power instead (2.6)
# the kinds whose warmth is a comfort rule - ECONOMY 2.6's list and R2's heat column marked "comfort": when the halls
# are cold their floor lamps draw power, booked as care.  Any other heat weight is a working kind's: a growth factor
# (its mult names heat: Cocoon, Skin Vat, vines, Bloom, rest niches) or production's share of the heat (the Orrery,
# the Bellows, the Arbour's resin cure) - never care, never drawn from the care reserve (D3).  (KindSpec has no
# comfort field: a `comfort` row field would replace this list - WP-03/WP-31.)
COMFORT_KINDS = ("shelfward", "orchard", "somnarium", "consoler", "lavage", "cradle", "vigil")
TAU = {"torque": 30.0, "rhythm": 60.0, "flow": 30.0, "temper": 120.0, "nerve": 20.0, "calm": 60.0, "heat": 120.0}
LEAK = {"sap": 0.025, "pneuma": 0.02, "charge": 0.02, "brine": 0.02}       # a game hour
SAP_HELD = 0.0004                   # sap a held captive a game hour (the rams)
SAP_ALARM = (0.4, 0.02)             # the doors held locked while the alarm is at least this: sap a game hour
WATER_U0, WATER_CAP0 = 30.0, 40.0   # cistern units at founding; the cisterns before any beam
WATER_RESERVE = 0.15                # processes stop here (drinking never)
DRINK = (0.03, 0.01)                # units a game hour: a held captive, a loose or penned one (care)
GEL_FED = 0.025                     # pods a game hour: every held captive of a fed kind (care)
PERFUSE = 0.25 / 24.0               # haem units a game hour: an occupied flesh device or a vine (2.2)
# the processes' water, the first stops first (2.2; the errata, audit B2: the Thorn fans air and draws no water)
WATER_ORDER = ("vine", "palate", "galvanic", "lung", "bellows", "orchard")
SAB_FLOOR = K.SAB_FLOOR             # line_zero's floor: sap 0.2, flow 0.2, rhythm 0.3, else 0
TAG_MARGIN_H = 0.5                  # a tag outlives the effect it names by this (the device stopped, the line held)
SPOIL_H = 24.0                      # a spoiled stock's tag: a game day, or until the stock is back where it was
EVENT_LINES = ("sap", "pneuma", "charge", "brine")             # used by events (draw_line), never by the settle
INSTANT = ("torque", "rhythm", "flow", "temper", "nerve", "calm", "heat")
STORED = ("sap", "pneuma", "water", "charge", "brine")
DECKED = ("heat", "nerve", "calm")
SELF_DRAWN = ("faces", "reach", "money", "hoard", "crowns")    # counters their own consumers keep (v1): not rationed
CARE_RES = {}                       # kind -> resources it eats as care although the kind is not a care kind (2.10)
V1_ADAPT = {"vine": ("gel",), "cradle": ("resin",)}             # v2 makes no v1 code makes (kindspec.field): the settle
                                                                # puts them until the kind's module declares eco_puts
LINE0 = {"torque": 0.5, "sap": 0.7, "water": 0.6, "pneuma": 0.6, "rhythm": 0.6, "flow": 0.7, "temper": 0.3,
         "charge": 0.5, "brine": 0.6, "heat": [0.8, 0.8, 0.8], "nerve": [1.0, 1.0, 1.0], "calm": [0.3, 0.3, 0.3]}
STOCK0 = {"haem": 8.0, "clotsilk": 6.0, "ichor": 400.0, "serum": 6.0, "towndust": 2.0, "bloom": 1.0, "salt": 6.0,
          "resin": 4.0, "designs": 0.0, "gel": 8.0, "food": 6.0, "plates": 10.0, "silk": 8.0, "gems": 4.0,
          "geodes": 2.0, "crowns": 8.0, "tools": 0.0, "medicine": 0.0}
BASE_CAP = {"haem": 6.0, "clotsilk": 6.0, "ichor": 300.0, "serum": 6.0, "bloom": 2.0, "salt": 10.0, "resin": 6.0,
            "lumen": 40.0, "gel": 10.0, "towndust": 12.0, "food": 60.0, "designs": 3.0, "plates": 99.0, "silk": 99.0,
            "gems": 99.0, "geodes": 99.0, "crowns": 99.0, "tools": 99.0, "medicine": 99.0}
STUDY0 = {"reflex": 0.0, "anatomy": 0.0, "mimic": 0.0, "reckon": 0.0, "medicine": 0.0, "gel_q": 0.0, "designs_p": 0.0,
          "lexicon": {}, "home": {}, "hands": {}}
# the items a loot verb gives and what each takes (integration 3.6): item -> (source, resource, units an item)
#   stock: the hive's bank; cells: the lumen battery; tray: the device's tray (its own key, or any of the names);
#   own: her own thing (the crown prised off - no stock); hoard: the hive's things by identity
LOOT = {
    "haem_flask": ("stock", "haem", 1.0), "clot_silk": ("tray|stock", "clotsilk", 1.0),
    "ichor_vial": ("stock", "ichor", 50.0), "serum_vial": ("tray|stock", "serum", 1.0),
    "bloom_flask": ("tray|stock", "bloom", 1.0), "hush_resin": ("tray|stock", "resin", 1.0),
    "hive_band": ("tray", "census", 1.0), "mimic_reel": ("tray", "mimic", 1.0),
    "design_slate": ("stock", "designs", 1.0), "hand_spool": ("tray", "hands", 1.0),
    "drip_flask": ("drip", "gel", 0.2), "home_gel": ("stock", "gel", 0.2), "voice_reed": ("tray", "voices", 1.0),
    "lumen_cell": ("cells", "lumen", 1.0), "thrall_crown": ("own", None, 1.0), "hollow_gel": ("stock", "gel", 0.2),
    "salt": ("stock", "salt", 1.0), "splint": ("tray", "medicine", 1.0), "gems": ("stock", "gems", 1.0),
    "geodes": ("stock", "geodes", 1.0), "chitin_plate": ("tray|stock", "plates", 1.0),
    "neural_silk": ("tray|stock", "silk", 1.0),
}
TRAY_ITEM = {"plates": "chitin_plate", "silk": "neural_silk", "lumen": "lumen_cell", "clotsilk": "clot_silk",
             "serum": "serum_vial", "bloom": "bloom_flask", "resin": "hush_resin", "census": "hive_band",
             "mimic": "mimic_reel", "hands": "hand_spool", "voices": "voice_reed", "medicine": "splint",
             "haem": "haem_flask", "ichor": "ichor_vial", "designs": "design_slate", "gems": "gems", "geodes": "geodes",
             "salt": "salt", "gel": "hollow_gel"}
# stale:<what> -> the knowledge it names (its tag "stock:<key>"; integration 3.9)
STALE_KEY = {"ledger": "ledger", "lexicon": "lexicon", "designs": "designs", "hands": "hands", "reel": "mimic",
             "home": "home", "reading": "known", "voice": "voices", "face": "faces", "alloc": "ledger"}


def _fin(v, d=0.0):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return d
    return v if math.isfinite(v) else d


def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def deck_index(dev):
    """The deck a device draws power and lines from, 0..2 (F-7: the surface and a v1 device read deck 1)."""
    return K.deck_index(dev)


def is_v2(hive):
    return isinstance(hive, dict) and hive.get("gen") == 2 and isinstance(hive.get("eco"), dict)


# ====================================================================== the hive record (1.3)
def init_eco(hive, plan=None, now=None):
    """Every v2 key of the hive record (ECONOMY 1.3), from the plan meta where it has them: the size and doctrine, the
    decks (for where a loose woman is).  Keys already there are kept (a reload, a second call).  Returns hive["eco"]."""
    plan = plan if isinstance(plan, dict) else {}
    hive["gen"] = 2
    for k in ("size", "doctrine"):
        if hive.get(k) is None and plan.get(k) is not None:
            hive[k] = plan[k]
    eco = hive.get("eco") if isinstance(hive.get("eco"), dict) else {}
    hive["eco"] = eco
    ensure(hive)
    decks = []
    for dk in plan.get("decks") or ():
        try:
            decks.append({"id": int(dk["id"]), "feet": int(dk["feet"]),
                          "band": [int(dk["band"][0]), int(dk["band"][1])]})
        except (KeyError, TypeError, ValueError, IndexError):
            continue
    if decks:
        eco["decks"] = decks
    if now is not None:
        eco["t"] = round(_fin(now), 1)
        eco["power"]["lit_t"] = [round(_fin(now), 1)] * 3
    hive.setdefault("lumen", 0)
    hive.setdefault("power", 1.0)
    return eco


def ensure(hive):
    """Fill every missing v2 key with its founding value (an old record, a partial one): readers never meet a gap."""
    eco = hive.setdefault("eco", {})
    eco.setdefault("v", 1)
    line = eco.setdefault("line", {})
    for k, v in LINE0.items():
        if not isinstance(line.get(k), (list, float, int)) or (isinstance(v, list) and not
                                                               (isinstance(line.get(k), list) and len(line[k]) == 3)):
            line[k] = list(v) if isinstance(v, list) else v
    pw = eco.setdefault("power", {})
    for k, v in (("bank", [1.0] * 3), ("band", ["full"] * 3), ("need", [0.0] * 3), ("gen", 0.0), ("lumen_f", 0.0),
                 ("failed", [False] * 3), ("fail_t", [None] * 3), ("lit_t", [0.0] * 3), ("care", [0.0] * 3),
                 ("care_f", [1.0] * 3), ("reserve", 0.0), ("rel_t", [None] * 3)):
        if k not in pw or (isinstance(v, list) and not (isinstance(pw[k], list) and len(pw[k]) == 3)):
            pw[k] = list(v) if isinstance(v, list) else v
    eco.setdefault("water_u", WATER_U0)
    st = eco.setdefault("stock", {})
    for k, v in STOCK0.items():
        st.setdefault(k, v)
    eco.setdefault("debt", {})
    eco.setdefault("debt_t", {})
    study = eco.setdefault("study", {})
    for k, v in STUDY0.items():
        study.setdefault(k, dict(v) if isinstance(v, dict) else v)
    amb = eco.get("amb")
    if not (isinstance(amb, list) and len(amb) == 3):
        eco["amb"] = [{}, {}, {}]
    eco.setdefault("shift", {"n": 0, "t": 0.0, "cut": False, "roster": {}})
    eco.setdefault("growth", {"queue": [], "grown": [], "wear_t": 0.0, "plan": None})
    dec = eco.setdefault("decline", {})
    if not (isinstance(dec.get("dark_t"), list) and len(dec["dark_t"]) == 3):
        dec["dark_t"] = [0.0, 0.0, 0.0]
    dec.setdefault("idle_t", 0.0)
    dec.setdefault("dormant", False)
    eco.setdefault("missions_v2", {"serum_need": 0.0, "launch_plan": None})
    stats = eco.setdefault("stats", {})
    for k in ("made", "used", "spill", "looted", "debt"):
        stats.setdefault(k, {})
    eco.setdefault("sab", {})       # attribution tags (F1(1)): what -> {until, by, dev, eff, t, of: [every effect]}
    eco.setdefault("hold", [])      # lines held by a sabotage: [{line, deck, dev (a share held off), src, eff, floor,
    #                                 until (None: until a Wright's service)}]
    eco.setdefault("fb", {})        # the fallback flags (F1(1)), published every settle
    eco.setdefault("share", {})
    eco.setdefault("lock", {})      # device id -> clock time its lockout ends (lockout:<h>)
    eco.setdefault("freeze", {})    # census -> clock time the census thaws (freeze:census:<h>)
    eco.setdefault("pacers", 0.0)
    _sanitize(eco)
    hive.setdefault("ledger", {})
    hive.setdefault("census", {})
    hive.setdefault("social", {"rum": {}, "plans": {}, "n": 0})
    hive.setdefault("moves", [])
    hive.setdefault("notes", {})
    return eco


def _sanitize(eco):
    """A saved ledger read back may carry junk (json reads NaN and Infinity): every number the settle integrates is
    made finite and in its range - a line 0..1 (its founding value for junk), a bank 0..1 (1.0), a stock or the
    cisterns >= 0, a debt > 0 or gone."""
    line = eco["line"]
    for k, v0 in LINE0.items():
        if isinstance(v0, list):
            line[k] = [clamp(_fin(x, v0[i])) for i, x in enumerate(line[k][:3])]
        else:
            line[k] = clamp(_fin(line[k], v0))
    pw = eco["power"]
    for k, dflt in (("bank", 1.0), ("care_f", 1.0), ("need", 0.0), ("care", 0.0)):
        pw[k] = [max(0.0, _fin(x, dflt)) if k in ("need", "care") else clamp(_fin(x, dflt)) for x in pw[k][:3]]
    pw["band"] = [b if b in K.BANDS else "full" for b in pw["band"][:3]]
    pw["failed"] = [bool(x) for x in pw["failed"][:3]]
    pw["lumen_f"] = clamp(_fin(pw.get("lumen_f"), 0.0), 0.0, 0.999999)
    eco["water_u"] = max(0.0, _fin(eco.get("water_u"), WATER_U0))
    st = eco["stock"]
    for k in list(st):
        st[k] = max(0.0, _fin(st[k], 0.0))
    for k in list(eco["debt"]):
        v = _fin(eco["debt"][k], 0.0)
        if v > 0:
            eco["debt"][k] = v
        else:
            eco["debt"].pop(k, None)


# ====================================================================== rows and devices
class _Rows(dict):
    """The rows' cache (row()): its generation moves on every clear (a test that edits a KindSpec row clears it), so a
    scope's device table built from the old rows is rebuilt."""
    gen = 0

    def clear(self):
        super().clear()
        self.gen += 1


_ROWS = _Rows()
_ROW_FIELDS = ("care", "draw", "idle", "needs_power", "shed", "makes", "eats", "stores", "heat", "mult", "tray",
               "slots", "holds", "crowned", "doctrine", "recovery", "session", "body", "distressing", "tier", "gen",
               "capacity")


def row(kind):
    """The kind's row as a gen-2 hive reads it (kindspec.field: its v2 overrides), or None for a kind with no row."""
    r = K.SPECS.get(kind)
    if r is None:
        return None
    key = (kind, id(r))
    got = _ROWS.get(key)
    if got is None:
        got = {f: K.field(kind, f, 2) for f in _ROW_FIELDS}
        got["key"] = kind
        got["stop"] = _stop_fn(kind)
        _ROWS[key] = got
    return got


def _stop_fn(kind):
    """The kind's own stops (its row's `stops`) as one question - is any of them true of her? - compiled as the allocator
    compiles them (alloc: kd.stops_fn), or None for a kind without any.  A clause of chance never holds here: the ledger
    rolls no dice."""
    rules = K.field(kind, "stops", 2)
    try:
        return K.compile_rule({"any": list(rules)}) if rules else None
    except Exception:
        errors.report("the Hollow (economy): the stops of a kind's row", who=kind)
        return None


# ====================================================================== the per-beat scope (plan WP-ECONZ (e))
class _Tab:
    """The hive's devices as the economy reads them many times a beat - every device with its row and deck, and the
    ones each pass reads: that bank a stock, make each resource, carry a care load, make power, take their turns in
    the ledger's window, draw on their deck, eat a stock, need heat, name a multiplier - built from the device set
    alone.  Valid while that set stands (fresh: the same devices dict, as many devices, the rows unchanged; same: every
    device still the record it was built from, of its kind); kept from beat to beat (_kept, which checks both).
    Nothing that changes within a beat is kept here: occupancy, a device's broken flag, its shown state and the lines
    are read live at every use - except the stocks' caps (_caps), kept with the broken flags they were built on."""
    __slots__ = ("devices", "n", "gen", "rows", "devs", "ent", "stores", "makers", "care", "power", "kinds",
                 "stepped", "ids", "deck", "draw", "eat", "eats", "heat", "mxd", "perfd", "water", "capfp", "capd",
                 "wants", "vals", "kind_of", "deck_of", "kd")

    def __init__(self, hive):
        devices = hive.get("devices") if isinstance(hive.get("devices"), dict) else {}
        self.devices, self.n, self.gen = devices, len(devices), _ROWS.gen
        self.devs, self.ent, self.stores, self.care, self.power, self.stepped = [], [], [], [], [], []
        self.ids, self.eat, self.eats, self.heat, self.mxd, self.perfd, self.water = [], [], [], [], [], [], []
        self.deck, self.draw = ([], [], []), ([], [], [])
        self.makers, self.kinds = {}, {}
        self.capfp = self.capd = None
        self.wants = {}                                # doctrine -> the decks' WANTS weights (_wants_deck_w)
        for did, dev in devices.items():
            if not isinstance(dev, dict):
                self.ids.append((did, dev, None, None))
                continue
            self.ids.append((did, dev, dev.get("kind"), dev.get("deck")))
            sp = row(dev.get("kind"))
            if sp is None:
                continue
            d = deck_index(dev)
            self.devs.append((dev, sp))
            self.ent.append((dev, sp, d))
            self.deck[d].append((dev, sp))
            self.kinds.setdefault(dev.get("kind"), []).append(dev)
            if sp["stores"]:
                self.stores.append((dev, sp))
            for res in sp["makes"]:
                if res != "_how":
                    self.makers.setdefault(res, []).append((dev, sp))
            comf = _comfort(sp)
            if sp["care"] or comf or dev.get("kind") in CARE_RES:
                self.care.append((dev, sp, d))
            if powered(sp) or comf:
                self.draw[d].append((dev, sp, comf, powered(sp)))
            if isinstance(sp["makes"].get("power"), (int, float)):
                self.power.append((dev, sp, d))
            if _stepped_row(sp):
                self.stepped.append((dev, sp, d))
            if sp["eats"]:
                self.eats.append((dev, sp))
                if any(res in K.STOCKS and res not in SELF_DRAWN and res != "water" for res in sp["eats"]):
                    self.eat.append((dev, sp))
                if isinstance(sp["eats"].get("water"), (int, float)) and sp["eats"]["water"] > 0:
                    self.water.append((dev, sp))
            if sp["heat"] > 0:
                self.heat.append((dev, sp, d))
            if sp["mult"]:
                self.mxd.append((dev, sp))
                if "perfusion" in sp["mult"]:
                    self.perfd.append((dev, sp))
        self.rows = tuple((k, id(K.SPECS.get(k))) for k in {kd for _, _, kd, _ in self.ids})
        self.vals = [dev for _, dev, _, _ in self.ids]             # (same(): the records, their kinds and decks, in
        self.kind_of = [kd for _, _, kd, _ in self.ids]            #  the devices dict's order)
        self.deck_of = [dk for _, _, _, dk in self.ids]
        try:                                                       # (every record a dict with its kind and deck:
            self.kd = list(map(_KIND_DECK, self.vals))             #  same() compares them in one C pass)
        except (KeyError, TypeError, AttributeError):
            self.kd = None

    def fresh(self, hive):
        """The same devices dict, as many devices, the rows as they were (none cleared - a test's edit -, none of the
        hive's kinds added, replaced or taken away in the registry)."""
        if hive.get("devices") is not self.devices or len(self.devices) != self.n or _ROWS.gen != self.gen:
            return False
        specs = K.SPECS
        for k, rid in self.rows:
            if id(specs.get(k)) != rid:
                return False
        return True

    def same(self):
        """Every device still the record the table was built from, in the same order, of the kind and on the deck it
        had (a record replaced under its id, a device removed or added, a kind or a deck changed: the table is built
        again).  One pass of the C loops over the device set (operator's identity and equality maps): O(N), but a few
        nanoseconds a device - outside a scope every read of the kept table pays it (a caller that reads the ledger
        many times in a round holds economy.scope: beat2, the cursor, the settle and flush do)."""
        devices, vals = self.devices, self.vals
        if len(devices) != len(vals) or not all(map(operator.is_, devices.values(), vals)):
            return False
        if self.kd is not None:
            try:
                return list(map(_KIND_DECK, vals)) == self.kd
            except (KeyError, TypeError, AttributeError):
                return False
        for dev, kind, deck in zip(vals, self.kind_of, self.deck_of):
            if kind is not None and (dev.get("kind") != kind or dev.get("deck") != deck):
                return False
        return True


_KIND_DECK = operator.itemgetter("kind", "deck")


class _Scope:
    """One open scope of a hive (scope()): its device table and what one settle keeps for itself."""
    __slots__ = ("hive", "depth", "tab", "perf")

    def __init__(self, hive):
        self.hive, self.depth, self.tab, self.perf = hive, 0, None, None


_SCOPES = {}                        # id(hive) -> the open _Scope (a nested open shares the outer one)
_TABS = {}                          # id(hive) -> (hive, _Tab): the device tables kept from beat to beat (_kept)
TABS_MAX = 64                       # hives whose table is kept (the oldest forgotten first)
_REFS = getattr(sys, "getrefcount", None)   # (CPython: a dropped hive's table is let go with it - _prune)
_PROBE = object()                   # (_prune's probe entry: the count of a hive only the cache holds, measured)


class scope:
    """The economy's per-beat scope of a hive (plan WP-ECONZ (e)): `with economy.scope(hive): ...` - beat2 holds it
    over the whole beat, settle() and background's cursor over their own turn when called alone; an open inside an
    open one shares it.  Within it the device table (_Tab) is read without walking the hive, so a kind's ECO.put (the
    caps), _modelled, the care reserve and the settle's passes stop walking every device.  It can never go stale: a
    scope's first read takes the table kept from the last beat only when every device is still the record it was built
    from (_kept: fresh and same), every later read checks it against the device set (the devices dict, its size, the
    rows of its kinds) and builds it again when that changed; the broken flags, occupancy and state it filters by are
    read live at every use (the caps with the broken flags they were built on); and invalidate(hive) lets the scope's
    table go (beat2 after growth, which may grow, replace or break devices): the next read checks it whole again.
    Outside a scope every read checks the kept table whole (_Tab.same: one C pass over the device set, ~30 us at 600
    devices - O(N), a few nanoseconds a device; an O(1) check needs a device-set generation from the device framework
    - Devices.make / remove / a record replaced -, or the world's device round held in a scope: routed to WP-21 and
    WP-30)."""
    def __init__(self, hive):
        self.hive = hive
        self.sc = None

    def __enter__(self):
        hive = self.hive
        if not isinstance(hive, dict):
            return None
        sc = _SCOPES.get(id(hive))
        if sc is None or sc.hive is not hive:
            sc = _SCOPES[id(hive)] = _Scope(hive)
        sc.depth += 1
        self.sc = sc
        return sc

    def __exit__(self, *a):
        sc = self.sc
        if sc is None:
            return False
        sc.depth -= 1
        if sc.depth <= 0 and _SCOPES.get(id(sc.hive)) is sc:
            _SCOPES.pop(id(sc.hive), None)
        return False


def invalidate(hive, forget=False):
    """After anything that may grow, remove, replace or break devices within a beat (beat2: growth): the hive's open
    scope lets its device table go (and what a settle kept), so the next read checks the kept table whole (fresh and
    same: every device the record it was built from) and builds it again if anything changed.  forget: the kept table
    is dropped too (the next read builds a new one)."""
    if not isinstance(hive, dict):
        return
    sc = _SCOPES.get(id(hive))
    if sc is not None and sc.hive is hive:
        sc.tab = None
        sc.perf = None
    got = _TABS.get(id(hive))
    if forget and got is not None and got[0] is hive:
        _TABS.pop(id(hive), None)


def _sc(hive):
    sc = _SCOPES.get(id(hive))
    return sc if sc is not None and sc.hive is hive else None


def _kept(hive):
    """The hive's device table kept from the last read, when it still holds (fresh and same: every device the record
    it was built from), else a new one kept in its place (the tables of hives nothing else holds let go: _prune)."""
    got = _TABS.get(id(hive))
    if got is not None and got[0] is hive and got[1].fresh(hive) and got[1].same():
        return got[1]
    tab = _Tab(hive)
    _TABS.pop(id(hive), None)
    _prune()
    _TABS[id(hive)] = (hive, tab)
    while len(_TABS) > TABS_MAX:
        _TABS.pop(next(iter(_TABS)))
    return tab


def _prune():
    """The kept tables of hives nothing but this cache holds any more - a world unloaded or loaded anew, a test's hive
    dropped - let go with them, whenever a table is built.  CPython's reference count, read in one loop for every kept
    hive and for a probe first (a fresh dict that only an entry shaped like the cache's holds): a hive whose count is no
    more than the probe's is held by the cache alone, so the threshold is measured, never assumed (the loop's and the
    call's own references are the probe's too, however this interpreter counts them) - and a hive held once more, as
    manager.hives holds each one, keeps its table.  Without it a dropped hive and every record it holds would stay in
    memory until TABS_MAX newer hives pushed it out.  A hive something else still holds is not dropped: background's
    I/O queue and budget (_IOQ, _BUD) keep each hive beat2 has beaten until background lets them go (routed: WP-17 /
    WP-30, with economy.forget() at a world's unload)."""
    if _REFS is None:
        return
    ents = [(_PROBE, ({}, None))]
    ents.extend(_TABS.items())
    base = None
    for key, ent in ents:
        n = _REFS(ent[0])
        if key is _PROBE:
            base = n
        elif n <= base:
            _TABS.pop(key, None)


def forget():
    """Every kept device table let go (a world unloaded: the manager may call it; the tables are rebuilt on the next
    read).  The hives beat2 has beaten stay in memory while background's I/O queue and budget (_IOQ, _BUD) hold them:
    a world's unload clears those too (routed: WP-17 / WP-30)."""
    _TABS.clear()


def _tab(hive):
    """The hive's device table: the open scope's (checked against the device set at every read, the kept one checked
    whole at the scope's first read), else the kept one checked whole."""
    sc = _SCOPES.get(id(hive))
    if sc is None or sc.hive is not hive:
        return _kept(hive)
    tab = sc.tab
    if tab is not None and hive.get("devices") is tab.devices and len(tab.devices) == tab.n and _ROWS.gen == tab.gen:
        return tab                                      # (within a scope the registry stands: the set is checked)
    tab = sc.tab = _kept(hive)
    sc.perf = None
    return tab


def _devs(hive):
    """Every device of the hive with its row: [(dev, row)]."""
    return _tab(hive).devs


def jammed(dev):
    """Jammed as a whole: dev["jam"] (the jam effect) or the tile's own flag True (st.jam: the v1 axle, the effect's
    mark).  A number at st.jam is the kind's own mask or count of places (the Shelf Ward's ten grilles): one jammed
    niche never stops the tier."""
    return bool(dev.get("jam")) or (dev.get("st") or {}).get("jam") is True


def usable(dev):
    """A place the hive may put someone into: not broken, not switched off, not jammed as a whole, not stopped.  st.on
    False is a stop in a kind that rests with it on, or one that keeps no such key (its st0); the loom, the memory loom
    and the echo rest with it off - nobody works there yet - and are stopped only by the effect's mark (pr.stopped)."""
    if dev.get("broken") or dev.get("on", True) is False or jammed(dev):
        return False
    st = dev.get("st") or {}
    if st.get("on", True):
        return True
    return not (dev.get("proc") or {}).get("stopped") and _rests_off(dev)


def _rests_off(dev):
    """Does dev's kind rest with its tile's `on` off (its st0)?"""
    k = _kind(dev.get("kind"))
    try:
        return k is not None and (k.st0(dev) or {}).get("on", True) is False
    except Exception:
        return False


def running(dev):
    """The device is on: a usable one (not broken, stopped or jammed) whose tile does not say off - the loom's `on` is
    off while nobody works there."""
    st = dev.get("st") or {}
    if dev.get("broken") or dev.get("on", True) is False or dev.get("jam") or st.get("jam") is True:
        return False
    return bool(st.get("on", True))


def powered(sp):
    """A kind that draws on its deck's bank (its power factor applies)."""
    return bool(sp["needs_power"]) and (sp["draw"] > 0 or sp["idle"] > 0)


def eff_shed(hive, sp):
    """The kind's shed band, one higher for the doctrine's own WANTS kinds (2.5: SHED idles shed <= 2 "plus the
    doctrine's adjustment") and, within LAUNCH_NEAR_H of a planned launch, among production (3) for whoever fills the
    spire's pile (2.5's "Spark Gallery unless a launch is planned"); None: never shed.  RELEASE goes by the kind's own
    shed instead (_release_one)."""
    s = sp["shed"]
    if s is None:
        return None
    w = (sp["doctrine"] or {}).get("wants") or {}
    s = s + 1 if _fin(w.get(hive.get("doctrine")), 1.0) > 1.0 else s
    return max(s, 3) if "charge" in sp["makes"] and _launch_near(hive) else s


def _launch_near(hive):
    """Is a ship to go within LAUNCH_NEAR_H game hours (the Cantor's launch_plan)?"""
    eco = hive.get("eco") or {}
    plan = (eco.get("missions_v2") or {}).get("launch_plan")
    t = _fin(plan.get("t"), None) if isinstance(plan, dict) else None
    return t is not None and t - _fin(eco.get("t"), 0.0) <= LAUNCH_NEAR_H * GAME_HOUR


def _comfort(sp):
    """A kind whose warmth is a comfort rule (2.6, R2: COMFORT_KINDS): its heat is kept by floor lamps when the halls
    are cold - care.  The growth kinds read heat as a factor and production's heat is its own: neither is comfort."""
    return sp["heat"] > 0 and sp.get("key") in COMFORT_KINDS


# ====================================================================== occupancy
def _occ_list(mgr, dev, hive=None, now=None, dtc=0.0):
    """dev's occupants as the ledger reads them.  "stop": she is past one of her machine's own stops (at_stop); "w": the
    share of the dtc clock seconds up to `now` that her session still ran - past its end nothing more is done to her
    (the framework's session clock), she waits in her place for her Keeper and makes nothing either."""
    lst, sp = [], None
    for slot, nid in enumerate(dev.get("occ") or ()):
        if not nid:
            continue
        n = mgr.active.get(nid) if mgr is not None else None
        if n is not None:
            med = n.d.get("med") or {}
            ah = n.d.get("ahold") or {}
            sm = mgr.index.get(nid) or {}
            o = {"slot": slot, "nid": nid, "med": med, "ah": ah, "world": True,
                 "failing": bool(ah.get("ease")) or bool(sm.get("failing"))}
            end = ah.get("end_t")
        else:
            sm = mgr.index.get(nid) or {} if mgr is not None else {}
            o = {"slot": slot, "nid": nid, "med": sm.get("med") or {}, "ah": None, "world": False,
                 "failing": bool(sm.get("failing"))}
            tk = sm.get("taken")
            end = tk.get("end_t") if isinstance(tk, dict) and tk.get("dev") in (None, dev.get("id")) else None
        if sp is None:
            sp = row(dev.get("kind")) or {}
        fn = sp.get("stop")
        o["stop"] = fn is not None and mgr is not None and _past(fn, hive, dev, sm, n, o["med"], o["ah"], now)
        o["w"] = 1.0 if end is None or now is None or sp.get("recovery") else _share(_fin(end, now), now, dtc)
        lst.append(o)
    return lst


def _share(end, now, dtc):
    """The share of the dtc clock seconds up to `now` that lie before `end` (none left: whether it is still ahead)."""
    if end >= now:
        return 1.0
    return max(0.0, 1.0 - (now - end) / dtc) if dtc > 0 else 0.0


def _past(fn, hive, dev, sm, n, med, ah, now):
    """Does one of a kind's stops (fn: _stop_fn) hold for this woman - n: her NPC in the world, None out of it (what only
    her body or her face shows stops nothing there: nobody sees it, kindspec's rule)?"""
    tk = sm.get("taken") if isinstance(sm.get("taken"), dict) else {}
    t = _fin(now)
    try:
        return bool(fn({"med": med, "body": n.body if n is not None else None, "ah": ah, "dev": dev, "hive": hive,
                        "mind": (getattr(getattr(n, "mind", None), "emotions", None) or {}) if n is not None else None,
                        "taken": tk, "idx": sm, "notes": ((hive or {}).get("notes") or {}).get(sm.get("id")),
                        "ledger": ((hive or {}).get("ledger") or {}).get(sm.get("id")), "now": t,
                        "held_h": max(0.0, t - _fin(tk.get("t"), t)) / GAME_HOUR, "rng": None, "waive": None}))
    except Exception:
        errors.report("the Hollow (economy): a kind's stop read for a woman", who=dev.get("kind"))
        return False


def at_stop(H, hive, dev, who):
    """Is she past one of this machine's own stops (its row's `stops`: the rule that has the Cantor take her out at his
    next decision)?  The ledger counts no work of hers from then on; a kind's own work that draws on her, its panel and
    its look ask here too - "resting: she has given enough" is one reading everywhere.  who: her id, her NPC or her
    index entry."""
    sp = row((dev or {}).get("kind"))
    mgr = getattr(getattr(H, "s", None), "npcs", None)
    if sp is None or sp["stop"] is None or mgr is None or who is None:
        return False
    nid = who if isinstance(who, str) else who.get("id") if isinstance(who, dict) else getattr(who, "id", None)
    n, sm = mgr.active.get(nid), mgr.index.get(nid) or (who if isinstance(who, dict) else {})
    med = (n.d.get("med") if n is not None else sm.get("med")) or {}
    return _past(sp["stop"], hive, dev, sm, n, med, (n.d.get("ahold") or {}) if n is not None else None, _clock(H))


def _clock(H):
    try:
        return float(H.now())
    except Exception:
        return None


def _at_work(lst):
    """The occupants whose work counts: not failing, past none of her machine's stops, her session not over."""
    return [o for o in lst or () if not o["failing"] and not o.get("stop") and o.get("w", 1.0) > 0.0]


def occupancy(H, hive, now=None, dtc=0.0):
    """{dev id: [{"slot", "nid", "med", "ah", "world", "failing", "stop", "w"}]} from dev["occ"], her record in the world
    and the index mirror out of it (_occ_list; now, dtc: the span her work is weighed over - the clock as it stands
    without one).  H None (a pure test): only who is where."""
    mgr = getattr(getattr(H, "s", None), "npcs", None)
    now = _clock(H) if now is None else now
    out = {}
    for dev in (hive.get("devices") or {}).values():
        lst = _occ_list(mgr, dev, hive, now, dtc)
        if lst:
            out[dev["id"]] = lst
    return out


def occ_of(H, dev, hive=None, now=None, dtc=0.0):
    """One device's occupancy as occupancy() reads it ({dev id: [entries]}) - what a kind's work passes to made(), and
    what made() reads by itself: one device's occupants, never the whole hive's (plan WP-ECONZ (e))."""
    lst = _occ_list(getattr(getattr(H, "s", None), "npcs", None), dev or {}, hive, _clock(H) if now is None else now, dtc)
    return {dev.get("id"): lst} if lst else {}


def _tone_f(kind, med):
    tone = clamp(_fin((med or {}).get("tone"), 0.8))
    return 0.8 + 0.2 * tone if kind == "loom" else 0.7 + 0.3 * tone


def _grip_f(hive, d):
    return 0.85 + 0.15 * clamp(_fin(hive["eco"]["line"]["nerve"][d], 1.0))


def _dynamo_walkers(dev, working):
    """v1's rule (manager._hive_beat): the walkers on their feet - st.spin in quarters, never more than are there; a
    jammed or broken wheel makes nothing."""
    st = dev.get("st") or {}
    if st.get("jam") or dev.get("broken") or dev.get("jam"):
        return 0
    walking = int(round(_fin(st.get("spin"), 0.25 * len(working)) / 0.25))
    return max(0, min(len(working), walking))


# when a v1 fixture works (its module is v1's until WP-21; a v2 kind answers through Kind.eco_units): the skin vat while
# a face grows, a rest niche while one of the Hollow mends in it (castes v2 write st.who), the dais never
V1_ACTIVE = {"skinvat": lambda dev: 1.0 if dev.get("mask") else 0.0,
             "rest": lambda dev: 1.0 if ((dev.get("st") or {}).get("who") or dev.get("who")) else 0.0,
             "nexus": lambda dev: 0.0}


def _idle_fixture(dev, sp):
    """A slot-less v1 fixture its V1_ACTIVE rule finds idle (a rest niche nobody mends in) and no kind hook would
    answer for: it works no units (workers() would say 0) - the settle's passes skip it."""
    if sp["slots"]:
        return False
    fn1 = V1_ACTIVE.get(dev.get("kind"))
    if fn1 is None or fn1(dev):
        return False
    k = _kind(dev.get("kind"))
    return k is None or getattr(k, "eco_units", None) is None


def workers(H, hive, dev, sp, res, occ):
    """The device's working units for a resource it makes or eats, each weighed by the per-worker factors its mult
    names (tone, grip: 2.7, inside the output sum) and by the share of the span her session ran.  A fixture (no slots)
    counts 1 while it runs; a kind module may answer itself (Kind.eco_units(hive, dev, res, occ_list) -> a number, None
    for this default; occ_list: the women who work - _own_count) - asked only while the machine runs: a stopped or
    jammed one makes nothing, whatever it holds, unless its kind says it answers for that too (Kind.eco_idle True)."""
    lst = occ.get(dev["id"]) or ()
    k = _kind(dev.get("kind"))
    runs = running(dev)
    if runs or getattr(k, "eco_idle", False):
        v = _own_count(k, "eco_units", dev, lst, hive, dev, res)
        if v is not None:
            return max(0.0, _fin(v))
    if not runs:
        return 0.0
    if not sp["slots"]:
        fn1 = V1_ACTIVE.get(dev.get("kind"))
        return fn1(dev) if fn1 is not None else 1.0
    working = _at_work(lst)
    if dev.get("kind") == "dynamo":
        working = working[:_dynamo_walkers(dev, working)]
    if not working:
        return 0.0
    d = deck_index(dev)
    tone = "tone" in sp["mult"]
    grip = "grip" in sp["mult"] or sp["crowned"]
    total = 0.0
    for o in working:
        f = _tone_f(dev.get("kind"), o["med"]) if tone else 1.0
        if grip:
            f *= _grip_f(hive, d)
        total += f * o.get("w", 1.0)
    return total


def _asked(k, hook, dev, *args):
    """A kind's own answer to the ledger (its hook eco_units, eco_power, eco_reach, eco_signal ...), or None: it has none,
    or it broke - the row's rule stands in then and the hive goes on, but the fault is said (once) and counted as any
    error is: swallowed, it left a machine making nothing, or its row's flat rate, and nobody could tell why."""
    fn = getattr(k, hook, None) if k is not None else None
    if fn is None:
        return None
    try:
        return fn(*args)
    except Exception:
        errors.report("the Hollow (economy): %s.%s" % ((dev or {}).get("kind") or "?", hook), who=(dev or {}).get("id"))
        return None


def _own_count(k, hook, dev, lst, *args):
    """What a kind that counts its women itself (eco_units, eco_power: their last argument) says for the span: asked with
    those who work in it - nobody past one of its row's stops, nobody whose session is over; the failing are in the list,
    marked - and, where a session ends within the span, asked again without her for the rest of it, each answer weighed
    by its share.  So no kind has to know of either rule, and its own count says the same at every cadence."""
    if getattr(k, hook, None) is None:
        return None
    on = [o for o in lst if not o.get("stop") and o.get("w", 1.0) > 0.0]
    x, total = 0.0, 0.0
    for w in sorted({o["w"] for o in on if o.get("w", 1.0) < 1.0}) + [1.0]:
        v = _asked(k, hook, dev, *args, [o for o in on if o.get("w", 1.0) > x] if x > 0.0 else on)
        if v is None:
            return None
        total += max(0.0, _fin(v)) * (w - x)
        x = w
    return total


_KINDS_REF = []


def _kind(kind):
    """The kind's module object (devices.KINDS), the registry fetched once."""
    if not _KINDS_REF:
        try:
            from . import devices as D
        except Exception:
            return None
        _KINDS_REF.append(D.KINDS)
    return _KINDS_REF[0].get(kind)


def held_counts(hive, occ):
    """(held, held in a fed kind, loose or penned): the universal care draws' heads (2.4.1)."""
    held = fed = 0
    devices = hive.get("devices") or {}
    for did, lst in occ.items():
        dev = devices.get(did)
        if not lst or dev is None:
            continue
        sp = row(dev.get("kind"))
        held += len(lst)
        body = (sp or {}).get("body") or {}
        if sp is not None and body.get("fed", True) and not body.get("stasis"):
            fed += len(lst)
    loose = max(0, len(hive.get("captives") or ()) - held)
    return held, fed, loose


def _head_hours(hive, occ, h, win=None):
    """(held, held in a fed kind, loose or penned) in woman-hours over the beat: the universal care draws' heads
    (held_counts) for its h game hours - and, with the ledger's window, each place's occupant-hours (win.occ_hours: a
    woman who came within the beat counts from her ETA, one let go or moved off from then), so a 120 s beat and a game
    day in one step draw the gel and the drinking water a near beat draws (plan WP-ECONZ (a))."""
    if win is not None:
        got = win.__dict__.get("_hh")
        if got is not None and got[0] is occ and got[1] == h and got[2] == len(win.flows):
            return got[3]                               # (the settle reads it three times: the gel, the water, the sap)
    held, fed, loose = held_counts(hive, occ)
    if win is None or not win.flows:
        out = (held * h, fed * h, loose * h)
        if win is not None:
            win._hh = (occ, h, len(win.flows), out)
        return out
    devices = hive.get("devices") or {}
    held_h = fed_h = 0.0
    for did in set(occ) | set(win._flow_index()):
        dev = devices.get(did)
        if dev is None:
            continue
        sp = row(dev.get("kind"))
        hrs = win.occ_hours(did, len(occ.get(did) or ()))
        held_h += hrs
        body = (sp or {}).get("body") or {}
        if sp is not None and body.get("fed", True) and not body.get("stasis"):
            fed_h += hrs
    out = (held_h, fed_h, max(0.0, len(hive.get("captives") or ()) * h - held_h))
    win._hh = (occ, h, len(win.flows), out)
    return out


# ====================================================================== stocks: reading and writing
def lumen_total(hive):
    frac = _fin(((hive.get("eco") or {}).get("power") or {}).get("lumen_f"), 0.0)
    return max(0.0, int(_fin(hive.get("lumen"), 0)) + frac)


def _set_lumen(hive, total):
    total = max(0.0, total)
    whole = int(math.floor(total + 1e-9))
    hive["lumen"] = whole
    hive["eco"]["power"]["lumen_f"] = round(max(0.0, total - whole), 6)


HIVE_COUNTERS = ("faces", "money", "reach")      # v1 keys of the hive record itself (hive["faces"] ...)


def stock_of(hive, res):
    eco = hive.get("eco") or {}
    if res == "lumen":
        return lumen_total(hive)
    if res in HIVE_COUNTERS:
        return max(0.0, _fin(hive.get(res), 0.0))
    if res == "water":
        return _fin(eco.get("water_u"), 0.0)
    if res == "hoard":
        return float(K.hoard_left(hive))                # (things by identity: logistics.take and lift hand them out)
    return _fin((eco.get("stock") or {}).get(res), 0.0)


def _caps(hive):
    """Every stock's cap (read-only: the table keeps it): the base (the Vault Hall's 99 for the goods) plus what the
    built devices bank (stores) - the device table's banking devices only, kept with their broken flags and built again
    when one changed (a cap never goes stale)."""
    tab = _tab(hive)
    fp = tuple(bool(dev.get("broken")) for dev, sp in tab.stores)
    if tab.capd is not None and tab.capfp == fp:
        return tab.capd
    out = dict(BASE_CAP)
    out["water"] = WATER_CAP0
    for (dev, sp), broken in zip(tab.stores, fp):
        if broken:
            continue
        for res, n in sp["stores"].items():
            out[res] = out.get(res, 0.0) + _fin(n)
    tab.capfp, tab.capd = fp, out
    return out


def caps(hive):
    """Every stock's cap (_caps), a dict of the caller's own."""
    return dict(_caps(hive))


def cap_of(hive, res):
    return _caps(hive).get(res, 99.0)


def _stat(eco, key, res, amount):
    s = eco["stats"].setdefault(key, {})
    s[res] = round(s.get(res, 0.0) + amount, 4)


def _take(hive, res, amount):
    """Remove from the bank (never below 0); returns what was there to take."""
    if amount <= 0 or res == "hoard":                   # (a thing has an owner: logistics.take, never a number of them)
        return 0.0
    eco = hive["eco"]
    if res == "lumen":
        have = lumen_total(hive)
        got = min(have, amount)
        _set_lumen(hive, have - got)
    elif res in HIVE_COUNTERS:
        have = stock_of(hive, res)
        got = min(have, amount)
        hive[res] = int(round(have - got)) if res == "faces" else round(have - got, 6)
    elif res == "water":
        have = _fin(eco.get("water_u"), 0.0)
        got = min(have, amount)
        eco["water_u"] = round(have - got, 6)
    else:
        have = _fin(eco["stock"].get(res), 0.0)
        got = min(have, amount)
        eco["stock"][res] = round(have - got, 6)
    _stat(eco, "used", res, got)
    return got


def _book_debt(hive, res, amount, now=None):
    if amount <= 1e-12:
        return
    eco = hive["eco"]
    if res not in eco["debt"] or eco["debt"][res] <= 0:
        eco["debt_t"][res] = round(_fin(now if now is not None else eco.get("t"), 0.0), 1)
    eco["debt"][res] = round(eco["debt"].get(res, 0.0) + amount, 6)
    _stat(eco, "debt", res, amount)


class Stray(ValueError):
    """A kind put a thing no bank of the hive's keeps (put): the kind's own error."""


UNBANKED = INSTANT + ("light", "mainspring", "power")   # lines that are what they are now: the settle sets them from the rows


def _stray(res, dev, why):
    """What no bank keeps, said once a kind and thing (a line in the log) and counted as an error: never a silent 0."""
    kind = dev.get("kind") if isinstance(dev, dict) else None
    text = "%s puts %r by, and nothing keeps it: %s" % (kind or "somebody (called without a device)", res, why)
    errors.note(("economy.put", str(kind), str(res)), "[the Hollow (economy)] " + text)
    try:
        raise Stray(text)
    except Stray:
        errors.report("the Hollow (economy): a kind's output", who=kind)
    return 0.0


def put(hive, res, amount, dev=None):
    """A producer's output into the bank (2.8: logistics.put puts it in the device's tray first and calls this): a
    debt on res is paid first; the rest up to the cap, the excess spilled (counted).  A stored line (sap, pneuma,
    charge, brine) takes it as a level 0..1.  Returns what reached the bank, the debt paid included.

    What no bank keeps is refused and said (_stray), once a kind and thing: a line of the moment (UNBANKED: the settle
    sets those from the row's makes), a knowledge kept per town or skill (learn(..., sub=)), a knowledge with a home of
    its own (the census, the ledger ...: their owners write them), a name that is no resource."""
    amount = _fin(amount)
    if amount <= 0 or not is_v2(hive):
        return 0.0
    eco = hive["eco"]
    if res in STUDY_SUB:
        return _stray(res, dev, "it is kept by town or by skill - economy.learn(hive, %r, amount, sub=...)" % (res,))
    if res in K.KNOWLEDGE:
        if res not in eco["study"]:
            return _stray(res, dev, "a knowledge with a home of its own, written there by whoever finds it (ECONOMY 2.2)")
        return learn(hive, res, amount)
    if res in UNBANKED:
        return _stray(res, dev, "a line of the moment - the settle sets it from the row's makes")
    if res in HIVE_COUNTERS:
        have = stock_of(hive, res)
        hive[res] = int(round(have + amount)) if res == "faces" else round(min(1.0, have + amount) if res == "reach"
                                                                          else have + amount, 6)
        _stat(eco, "made", res, amount)
        return stock_of(hive, res) - have
    if res not in K.RESOURCES and res != "water":
        return _stray(res, dev, "no resource of the hive's")
    if res in EVENT_LINES:
        line = eco["line"]
        was = _fin(line.get(res), LINE0[res])
        line[res] = round(clamp(was + amount), 6)
        _stat(eco, "made", res, amount)
        return line[res] - was
    _stat(eco, "made", res, amount)
    debt = _fin(eco["debt"].get(res), 0.0)
    paid = min(debt, amount)
    if paid > 0:
        eco["debt"][res] = round(debt - paid, 6)
        if eco["debt"][res] <= 1e-9:
            eco["debt"].pop(res, None)
            eco["debt_t"].pop(res, None)
        amount -= paid
    cap = cap_of(hive, res)
    have = stock_of(hive, res)
    room = max(0.0, cap - have)
    add = min(room, amount)
    if amount > add:
        _stat(eco, "spill", res, amount - add)
    if res == "lumen":
        _set_lumen(hive, have + add)
    elif res == "water":
        eco["water_u"] = round(have + add, 6)
    else:
        eco["stock"][res] = round(have + add, 6)
    return paid + add


STUDY_SUB = ("lexicon", "home", "hands")         # knowledge kept per town or per skill: {sub: 0..1}


def study(hive, key, sub=None):
    """A knowledge value 0..1 (ECONOMY 2.2's `study`): eco["study"][key], or one town's or skill's (sub) of lexicon,
    home and hands.  0 for a v1 hive or anything unknown."""
    if not is_v2(hive):
        return 0.0
    v = hive["eco"]["study"].get(key)
    if isinstance(v, dict):
        return clamp(_fin(v.get(sub), 0.0)) if sub is not None else 0.0
    return clamp(_fin(v, 0.0))


def learn(hive, key, amount, sub=None):
    """A knowledge kind's gain (the Carousel's reflex, the Mimic Glass's mimic, a town's lexicon ...): study[key] (or
    its sub) raised by amount, held 0..1.  Returns the new value (0 for a v1 hive; a key that is not study's, or one kept
    by town or skill without its sub, is the caller's error and said: _stray)."""
    if not is_v2(hive):
        return 0.0
    st = hive["eco"]["study"]
    if key not in st:
        return _stray(key, None, "no study of the hive's (economy.STUDY0)")
    if key in STUDY_SUB:
        if sub is None:
            return _stray(key, None, "it is kept by town or by skill: economy.learn(hive, %r, amount, sub=...)" % (key,))
        d = st.setdefault(key, {})
        d[str(sub)] = round(clamp(_fin(d.get(str(sub)), 0.0) + _fin(amount)), 6)
        return d[str(sub)]
    st[key] = round(clamp(_fin(st.get(key), 0.0) + _fin(amount)), 6)
    return st[key]


def reserve_of(hive, res):
    """What a non-care draw may never take of res (CONTROLS 3.8 with lumen, audit D3): lumen the care reserve; water
    the cisterns' 15 %; gel, salt and haem N game hours of the hive's care use of them; anything else nothing."""
    if res == "lumen":
        return care_reserve(hive)
    if res == "water":
        return WATER_RESERVE * cap_of(hive, "water")
    if res in ("gel", "salt", "haem"):
        return RESERVE_H * _care_rate(hive, res)
    return 0.0


def _held_n(dev):
    return sum(1 for o in dev.get("occ") or () if o)


def _care_rate(hive, res):
    """The hive's care use of a stock a game hour, as its devices stand (no world needed): gel for every woman held in
    a fed kind, and what the care kinds (and a kind's CARE_RES) eat of res for whom they hold."""
    rate = 0.0
    tab = _tab(hive)
    if res == "gel":
        fed = 0
        for dev, sp in tab.devs:
            body = sp.get("body") or {}
            if body.get("fed", True) and not body.get("stasis"):
                fed += _held_n(dev)
        rate += GEL_FED * fed
    for dev, sp, d in tab.care:
        r = sp["eats"].get(res)
        if not r or not (sp["care"] or res in CARE_RES.get(dev.get("kind"), ())):
            continue
        n = _held_n(dev) if sp["slots"] else 1
        rate += _fin(r) * n
    return rate


def draw(hive, res, amount, care=False, now=None):
    """A consumer's draw outside the settle (a panel verb, a chore).  care: drawn first and in full - what the bank
    lacks is booked as a debt and she still gets it (2.10); returns amount.  Otherwise only what lies above the
    resource's reserve, and nothing while a care debt on it stands; returns what was got."""
    amount = _fin(amount)
    if amount <= 0 or not is_v2(hive):
        return 0.0
    if res in EVENT_LINES:
        return draw_line(hive, res, amount)
    if care:
        got = _take(hive, res, amount)
        _book_debt(hive, res, amount - got, now)
        return amount
    if _fin(hive["eco"]["debt"].get(res), 0.0) > 0:
        return 0.0
    free = stock_of(hive, res) - reserve_of(hive, res)
    return _take(hive, res, min(amount, max(0.0, free)))


def draw_line(hive, line, amount):
    """An event's use of a stored line (a capsule trip 0.02 pneuma, a grille lift 0.002 sap, a launch 0.6 charge, a
    black start 1.0 charge): what the line had to give."""
    if not is_v2(hive) or line not in EVENT_LINES:
        return 0.0
    L = hive["eco"]["line"]
    was = clamp(_fin(L.get(line), LINE0[line]))
    got = min(was, max(0.0, _fin(amount)))
    L[line] = round(was - got, 6)
    _stat(hive["eco"], "used", line, got)
    return got


# ====================================================================== multipliers (2.7)
def _haem_need_2d(hive, occ):
    n = 0.0
    for dev, sp in _devs(hive):
        if "perfusion" not in sp["mult"] or dev.get("broken"):
            continue
        n += len(occ.get(dev["id"]) or ()) if sp["slots"] else 1.0
    return PERFUSE * 48.0 * n


def mult(hive, dev, sp=None, occ=None):
    """The device's multiplier: the product of the factors its row names (tone and grip are per worker, applied in the
    output sum instead), clamped to 0.6..1.4."""
    sp = sp or row(dev.get("kind"))
    if sp is None or not is_v2(hive):
        return 1.0
    m = _mult_raw(hive, dev, sp, occ, deck_index(dev))
    if dev.get("fault"):
        m *= 0.5
    return clamp(m, 0.6, 1.4)


def _mult_raw(hive, dev, sp, occ, d, heat=None):
    """The product of the factors dev's row names, before a fault and the clamp (the same for every device of a kind on
    a deck but for "upgrade": _settle reads it once a kind and deck).  heat: the deck's heat to read instead of the
    line as it stands (the settle's own makes: its mean over the beat, _mult_over)."""
    eco = hive["eco"]
    L = eco["line"]
    m = 1.0
    for f in sp["mult"]:
        if f == "rhythm":
            m *= 0.85 + 0.25 * clamp(_fin(L["rhythm"], 0.6))
        elif f == "perfusion":
            m *= 0.85 + 0.3 * _perfusion(hive, occ)
        elif f == "anatomy":
            m *= 1.0 + 0.1 * clamp(_fin(eco["study"].get("anatomy"), 0.0))
        elif f == "hands":
            skill = "crafting" if dev.get("kind") == "loom" else "medicine"
            m *= 1.0 + 0.3 * clamp(_fin((eco["study"].get("hands") or {}).get(skill), 0.0))
        elif f == "upgrade":
            m *= 1.0 + 0.1 * clamp(_fin(dev.get("up"), 0.0), 0.0, 2.0)
        elif f == "calm":
            m *= 0.8 + 0.2 * clamp(_fin(L["calm"][d], 0.3))
        elif f == "heat":
            m *= 0.6 + 0.4 * clamp(_fin(L["heat"][d], 0.8) if heat is None else heat)
    return m


def _mult_over(hive, dev, sp, occ, win):
    """dev's multiplier over the beat being settled, for a kind that names heat: its factors with its deck's mean heat
    over the window (the heat moves in closed form within it, and the factor is linear in it) - a hall that cools
    through a long beat slows a vine as much as it does second by second, not by the beat's end for all of it."""
    d = deck_index(dev)
    m = _mult_raw(hive, dev, sp, occ, d, win.heat_mean(d))
    return clamp(m * (0.5 if dev.get("fault") else 1.0), 0.6, 1.4)


def _perfusion(hive, occ=None):
    """clamp(S["haem"] / the flesh devices' two days of perfusion); 0.5 (a factor of 1.0) while no Orrery is built.
    Inside a settle it is read once, after the rationing (step 4: the multipliers)."""
    sc = _sc(hive)
    if sc is not None and sc.perf is not None:
        return sc.perf
    if not _modelled(hive, "haem"):
        v = 0.5
    else:
        if occ is None:
            occ = {dev["id"]: [None] * sum(1 for o in dev.get("occ") or () if o)
                   for dev in (hive.get("devices") or {}).values()}
        need = _haem_need_2d(hive, occ)
        v = 1.0 if need <= 0 else clamp(stock_of(hive, "haem") / need)
    return v


def _modelled(hive, res):
    """A resource some built device of the hive makes (else its line stays where the hive was founded): the device
    table's makers of res, each one's broken flag read now."""
    for dev, sp in _tab(hive).makers.get(res, ()):
        if not dev.get("broken"):
            return True
    return False


# ====================================================================== the device's rate
def power_at(hive, dev):
    """dev's deck bank (F-7), 0..1; a v1 hive's power."""
    if not is_v2(hive):
        return clamp(_fin((hive or {}).get("power"), 1.0))
    return clamp(_fin(hive["eco"]["power"]["bank"][deck_index(dev)], 1.0))


def band_of(p):
    for name, at in BAND_AT:
        if p >= at:
            return name
    return "failed"


def band(hive, dev):
    """dev's deck band: full, dim, shed, release or failed (a v1 hive: from its power)."""
    if not is_v2(hive):
        return band_of(power_at(hive, dev))
    return hive["eco"]["power"]["band"][deck_index(dev)]


def power_factor(hive, dev, sp=None):
    """What power lets dev do (2.5): FULL 1, DIM and below P / 0.6, nothing for a shed kind in SHED or lower or for
    anything on a dark deck; care kinds run as care is fed (care first: 1 unless care itself is short)."""
    sp = sp or row(dev.get("kind"))
    if sp is None or not powered(sp):
        return 1.0
    if not is_v2(hive):
        return clamp(power_at(hive, dev) / 0.6)
    pw = hive["eco"]["power"]
    d = deck_index(dev)
    if sp["care"]:
        return clamp(_fin(pw["care_f"][d], 1.0))
    b = pw["band"][d]
    if b == "failed":
        return 0.0
    es = eff_shed(hive, sp)
    if b in ("shed", "release") and es is not None and es <= 2:
        return 0.0
    return clamp(_fin(pw["bank"][d], 1.0) / 0.6)


def shed_now(hive, dev):
    """Is dev idle by its band this beat (shed in SHED or lower, or anything powered on a dark deck)?"""
    sp = row(dev.get("kind"))
    return sp is not None and powered(sp) and power_factor(hive, dev, sp) <= 0.0 and not sp["care"]


def rate(hive, dev, k=None):
    """ECO.rate: min over the device's eats of its satisfaction x its power factor x its multiplier (0..1.4), as this
    beat's settle left them.  A v1 hive: its power factor alone."""
    sp = row(dev.get("kind"))
    if sp is None:
        return 1.0
    if not is_v2(hive):
        return power_factor(hive, dev, sp)
    sat = dev.get("sat") or {}
    s = min([clamp(_fin(v, 1.0)) for v in sat.values()] or [1.0])
    return clamp(s * power_factor(hive, dev, sp) * _fin(dev.get("mx"), 1.0), 0.0, 1.4)


def made(H, hive, dev, res, h, occ=None):
    """What dev makes of res over h game hours at this beat's rate: its row's rate x its working units (per-worker
    factors in) x rate(hive, dev).  A kind's work() puts it: ECO.put(hive, res, ECO.made(H, hive, dev, res, h)).
    rate() is the ledger as it stands when the device is worked: in a long beat the cursor works a device after the
    ledger, so a span inside the beat reads the beat's end power factor (the settle's own makes read it at its clock
    times: made_over).  A clock-time argument reading the ledger window's power timeline is the way for the v2 kinds
    that put through here (routed: WP-21)."""
    sp = row(dev.get("kind"))
    if sp is None or not is_v2(hive) or h <= 0:
        return 0.0
    r = sp["makes"].get(res)
    if not isinstance(r, (int, float)) or r <= 0:
        return 0.0
    if occ is None:                                     # (up to dev["wt"]: the time this turn of it works to)
        occ = occ_of(H, dev, hive, _fin(dev.get("wt"), _clock(H)), h * GAME_HOUR)
    return _fin(r) * workers(H, hive, dev, sp, res, occ) * rate(hive, dev) * h


def _rest_rate(dev, mx=None):
    """rate() less its power factor: the device's satisfaction x its multiplier (the window weighs the power factor
    itself at its clock times: _Window.work_hours).  mx: the multiplier over the beat (_mult_over) in place of the one
    the settle left on the device."""
    sat = dev.get("sat") or {}
    s = min([clamp(_fin(v, 1.0)) for v in sat.values()] or [1.0])
    return clamp(s * (_fin(dev.get("mx"), 1.0) if mx is None else mx), 0.0, 1.4)


def _pf_mode(hive, sp):
    """power_factor's rule for a kind as the window's work_hours reads it: 0 a kind that needs no power, 1 a care kind
    (its deck's care fed), 2 a powered kind idle in SHED and RELEASE (its shed band 2 or less), 3 any other powered
    kind (the bank / 0.6 under FULL, nothing on a dark deck)."""
    if not powered(sp):
        return 0
    if sp["care"]:
        return 1
    es = eff_shed(hive, sp)
    return 2 if es is not None and es <= 2 else 3


def made_over(H, hive, dev, sp, res, occ, h, win=None, mx=None):
    """What dev made of res over the beat being settled (h game hours) - the settle's own makes (the stored lines, the
    cisterns' water, the makes no v1 code makes): its row's rate x its working units x rate(), made() over the beat.
    Over the ledger's window (plan WP-ECONZ (a)) each woman counts for the hours she was there and the power factor at
    its clock times (win.work_hours: the window's flows; the bank, band and care fed between its events) - a woman who
    came late makes from her ETA, one let go early until then, a powered maker whose deck fell into SHED makes until the
    crossing, one in DIM by its falling bank - so a 120 s beat and a game day in one step make what a near beat makes.
    The per-head units (tone, grip, failing: workers() / her place's count as the beat ends - as it began for a place
    emptied within it) and the rest of the rate (satisfaction, multiplier: as the last settle left them, 2.4.1's
    order; mx: the multiplier over the beat instead, _mult_over) are read once.  Without a window: the whole-beat
    product (made())."""
    r = sp["makes"].get(res)
    if not isinstance(r, (int, float)) or r <= 0 or h <= 0:
        return 0.0
    if win is None or win.dtc <= 0:
        return _fin(r) * workers(H, hive, dev, sp, res, occ) * rate(hive, dev) * h
    did = dev["id"]
    mode = _pf_mode(hive, sp)
    if not sp["slots"] or (not occ.get(did) and not win.flowed(did)):
        w = workers(H, hive, dev, sp, res, occ)
        if w <= 0:
            return 0.0                                  # (a fixture at its units while it runs; an empty place: none)
        return _fin(r) * w * _rest_rate(dev, mx) * win.work_hours(did, deck_index(dev), 1, mode)
    per, n_end = _per_head(H, hive, dev, sp, res, occ, win)
    if per <= 0:
        return 0.0
    return _fin(r) * per * _rest_rate(dev, mx) * win.work_hours(did, deck_index(dev), n_end, mode)


def _per_head(H, hive, dev, sp, res, occ, win):
    """(a place's working units a head, its count) as the beat ends: workers() / how many it holds then - for a place
    emptied within the beat, as the window began (win.occ0: each woman's own units, one whose move was still ahead
    counted in it) - so a woman gone by the beat's end makes and eats by her own tone and grip for her hours there."""
    did = dev["id"]
    n_end = len(occ.get(did) or ())
    if n_end:
        return workers(H, hive, dev, sp, res, occ) / n_end, n_end
    occ0 = win.occ0 if win is not None else {}
    n0 = len(occ0.get(did) or ())
    if n0:
        return workers(H, hive, dev, sp, res, occ0) / n0, 0
    return (1.0 if running(dev) else 0.0), 0


# ====================================================================== power (2.5)
def care_first(avail, need, care, w):
    """Care in full if it can, the rest in proportion to (need - care) x w, each deck capped at its need; else care
    split in proportion to care and nothing else fed (2.5)."""
    tot_c = sum(care)
    if avail < tot_c - 1e-12:
        return [avail * c / tot_c if tot_c > 0 else 0.0 for c in care]
    alloc = list(care)
    rest = avail - tot_c
    want = [max(0.0, n - c) for n, c in zip(need, care)]
    open_ = [d for d in range(len(need)) if want[d] > 1e-12]
    while rest > 1e-12 and open_:
        wt = sum(want[d] * w[d] for d in open_)
        if wt <= 0:
            break
        nxt = []
        given = 0.0
        for d in open_:
            give = rest * want[d] * w[d] / wt
            if give >= want[d] - 1e-12:
                give = want[d]
            else:
                nxt.append(d)
            alloc[d] += give
            want[d] -= give
            given += give
        rest -= given
        if len(nxt) == len(open_):
            break
        open_ = nxt
    return alloc


def _care_load(hive, worst=True, occ=None):
    """Every deck's care load in pu: the care kinds' draw for whom they hold and the comfort kinds' floor lamps (worst:
    as if the halls were cold - what the reserve must cover, D3)."""
    L = hive["eco"]["line"]
    care = [0.0, 0.0, 0.0]
    for dev, sp, d in _tab(hive).care:
        if dev.get("broken"):
            continue
        n = (len(occ.get(dev["id"]) or ()) if occ is not None else sum(1 for o in dev.get("occ") or () if o))
        if sp["care"] and powered(sp):
            care[d] += sp["draw"] * n + sp["idle"]
        if _comfort(sp) and n and (worst or _fin(L["heat"][d], 0.8) < COMFORT_HEAT):
            care[d] += sp["heat"] * n
    return care


def care_reserve(hive):
    """The lumen cells only care may draw (audit D3): N game hours of every deck's care load, as if the halls were
    cold.  Loot and every other draw stop above it; a dark deck's care runs from it."""
    if not is_v2(hive):
        return 0.0
    return RESERVE_H * sum(_care_load(hive, worst=True)) / CELL_E


def _strings(hive):
    return sum(1 for dev in _tab(hive).kinds.get("galvanic", ()) if not dev.get("broken"))


def _wants_deck_w(hive):
    """w[d]: 1.2 on the deck holding most of the doctrine's WANTS kinds, 1.0 elsewhere (2.5) - from the device table
    (kept with it, a doctrine at a time)."""
    tab = _tab(hive)
    doc = hive.get("doctrine")
    got = tab.wants.get(doc)
    if got is not None:
        return list(got)
    cnt = [0, 0, 0]
    for dev, sp, d in tab.ent:
        if _fin(((sp["doctrine"] or {}).get("wants") or {}).get(doc), 1.0) > 1.0:
            cnt[d] += 1
    w = [1.0, 1.0, 1.0]
    if max(cnt) > 0:
        w[cnt.index(max(cnt))] = 1.2
    tab.wants[doc] = tuple(w)
    return w


def _log(H, hive, text):
    try:
        if H is not None and hasattr(H, "log"):
            H.log(text, hive.get("id"))
    except Exception:
        pass


RELEASE_EVERY = 1.0                 # clock s: a deck in RELEASE lets one device go this often - 2.5's "one device a beat"
                                    # at the near cadence (9.1), a rate in clock time: the same at every beat size
T_EPS = 1e-6                        # clock s: events this close together are one
STEPS_MAX = 4000                    # events one window may take (a guard: a window takes a handful)
BAND_LO = {"full": 0.6, "dim": 0.3, "shed": 0.15, "release": FAIL_AT}         # a lit band's floor ...
BAND_HI = {"full": 1.0, "dim": 0.6, "shed": 0.3, "release": 0.15}             # ... and its ceiling (full: the bank's)
BAND_DOWN = {"full": "dim", "dim": "shed", "shed": "release", "release": "failed"}
BAND_UP = {"dim": "full", "shed": "dim", "release": "shed"}
# SHED's way back up (a hysteresis): a deck that fell under 0.3 lights its shed kinds again only once its bank is back
# at DIM_BACK.  SHED idles the shed <= 2 kinds, so the band itself lifts the bank: with the trunk's supply between the
# deck's need in SHED and in DIM (the brown-out SHED exists to reach) a deck turned back to DIM at 0.3 would cross 0.3
# down and up again without end (the slope's sign flipped by the band at the boundary - no closed form, and a per-beat
# band would toggle once a beat, the beat's own rhythm).  With the margin the shed kinds stop at 0.3 and start again at
# DIM_BACK - a cycle whose period is the hive's (its slopes), the same at every beat size, a handful of events a game
# hour.  The other boundaries need none: no other band changes what a deck draws (RELEASE's releases only lower it,
# FAILED is left by UNFAIL, the trunk or a black start).
DIM_BACK = 0.32
BAND_UPAT = {"full": 1.0, "dim": 0.6, "shed": DIM_BACK, "release": 0.15}        # a lit band's way up (full: the cap)


def held_band(band, bank):
    """A lit deck's band from its bank (band_of), with SHED's way back up: a deck in SHED or RELEASE stays in SHED
    until its bank is back at DIM_BACK (the hysteresis above) - a deck's band is its state, read at a window's start."""
    b = band_of(bank)
    if b == "dim" and band in ("shed", "release") and bank < DIM_BACK - 1e-9:
        return "shed"
    return b


def power_of(H, hive, dev, occ=None):
    """dev's generation now, in pu (2.5): its kind's own answer (Kind.eco_power(hive, dev, occ_list): a String's closed
    cells) or its row's makes x its working units (the Dynamo's walkers on their feet, per-worker factors in) x its
    multiplier.  0 for a kind that makes no power and for a broken device."""
    sp = row(dev.get("kind"))
    if sp is None or dev.get("broken") or not isinstance(sp["makes"].get("power"), (int, float)):
        return 0.0
    if occ is None:                                     # (as its last turn left it)
        occ = occ_of(H, dev, hive, _fin(dev.get("wt"), _clock(H)))
    k = _kind(dev.get("kind"))
    g = _own_count(k, "eco_power", dev, occ.get(dev["id"]) or (), hive, dev) \
        if running(dev) or getattr(k, "eco_idle", False) else None
    if g is None:
        g = _fin(sp["makes"]["power"]) * workers(H, hive, dev, sp, "power", occ) * _fin(dev.get("mx"), 1.0)
    return max(0.0, _fin(g))


def _stepped_row(sp):
    mk = sp["makes"]
    if isinstance(mk.get("power"), (int, float)):
        return True
    return isinstance(mk.get("lumen"), (int, float)) and "lumen" not in (sp["tray"] or {})


def stepped(dev):
    """A power maker or a maker of cells - its row makes power, or lumen it banks itself (not into a tray: a loom's
    parts ride the belts): its turns are taken inside the ledger's window at their clock times (background.turn_steps),
    so the window reads the generation and the cells made over the beat being settled, each turn with the ledger as it
    stands then (plan WP-ECONZ (a)); the cursor passes over it."""
    sp = row((dev or {}).get("kind")) if isinstance(dev, dict) else None
    return sp is not None and _stepped_row(sp)


def stepped_ids(hive):
    """The ids of the hive's power makers and makers of cells (stepped): from the device table - the cursor's test of
    which devices the ledger's window turns, without a row lookup a device."""
    return {dev.get("id") for dev, sp, d in _tab(hive).stepped}


def _work_to(H, hive, dev, t, t0=None, steps=None):
    """dev worked up to clock time t before something happens to it at t - background.work_to (its kind's work and its
    occupants out of the world with it), as the background works a place to a landing's ETA."""
    try:
        from . import background as BG
    except Exception:
        return False
    try:
        return BG.work_to(H, hive, dev, t, t0, steps=steps)
    except Exception:
        errors.report("the Hollow (economy): a device worked to its time", who=dev.get("id"))
        return False


def _turn_steps(H, hive, dev, t1, t0):
    try:
        from . import background as BG
        return BG.turn_steps(H, hive, dev, t1, t0)
    except Exception:
        errors.report("the Hollow (economy): a device's turns", who=dev.get("id"))
        return []


def _drifts(dev):
    """Is a woman's body her own in dev (None: loose, penned) - does the beat's drift mend it (beat2.drift_and_escapes),
    no kind moving it itself (Kind.med_drift: the Frame, the wards)?"""
    return not getattr(_kind((dev or {}).get("kind")), "med_drift", False)


def _drift(H, nid, hours):
    try:
        from . import beat2
        beat2.drift_body(H, nid, hours)
    except Exception:
        errors.report("the Hollow (economy): a captive mending", who=nid)


def _failing_of(mgr, nid):
    if mgr is None:
        return False
    n = mgr.active.get(nid)
    sm = mgr.index.get(nid) or {}
    if n is not None:
        return bool((n.d.get("ahold") or {}).get("ease")) or bool(sm.get("failing"))
    return bool(sm.get("failing"))


class _Window:
    """The decks' power over one beat, event by event, in closed form between events (ECONOMY 2.5 read over the beat
    being settled; plan WP-ECONZ (a)-(d)).  Between two events every rate is constant - each deck's need and care (its
    devices' draws for whom they hold, the comfort lamps), the trunk's supply (the power makers' generation as their
    last turn left it, x T), the battery's discharge (care from every cell, the rest rate-capped and above the care
    reserve), care-first allocation, the surplus - so the banks and the cells move linearly, each deck's heat
    exponentially toward its target, and the next event's time is exact: a bank crossing a band (SHED idles its shed
    <= 2 kinds, RELEASE starts letting go, FAILED), the free cells or every cell running out, a landing (who is where
    changes at its ETA), a power maker's or a cells' maker's turn (taken here: background.turn_steps), a dark deck lit
    again (the wheel's own climb to UNFAIL, the trunk TRUNK_BACK_H after deck 3 stood lit and the deck dark), the next
    RELEASE device (one every RELEASE_EVERY), a dark deck's grace over (DARK_GRACE_H), a deck's heat crossing
    COMFORT_HEAT (its comfort lamps switched).  Each release and each dark-deck move happens at its time with its
    places worked to it (background.work_to / put_at), as a landing's places are worked to its ETA.  So a 20 s and a
    120 s beat take a near beat's decisions at its clock times (D6's 3-day hive: every deck dark and lit at the same
    clock time at 20 and 120 s).  A game day in one step keeps every clock rule at its time and the care rules (D6:
    nobody unfed, the same places at the end), but its power timeline is approximate: its stepped devices' turns at
    most background.TURNS_MAX in the step (every 100 s), every other device in at most SUB_MAX steps, satisfaction,
    multipliers and the lines read once in it (the verifier's probe: deck 1 first dark at 65.0 gh in one-day steps,
    56.6 gh at 20 and 120 s)."""

    def __init__(self, H, hive, occ, h, now, beat=None):
        self.H, self.hive = H, hive
        eco = self.eco = hive["eco"]
        self.pw = pw = eco["power"]
        L = eco["line"]
        self.mgr = getattr(getattr(H, "s", None), "npcs", None)
        self.occ = dict(occ or {})                     # (who is where at the loop's clock: the window's own copy)
        self.t1 = _fin(now)
        self.dtc = max(0.0, _fin(h) * GAME_HOUR)
        self.t0 = self.t = self.t1 - self.dtc
        self.ends = {}                                 # device id -> [(her ETA, her session's end)]: _work_flows
        for e in (beat if isinstance(beat, dict) else {}).get("land") or ():
            if len(e) > 5 and e[5] is not None and e[1]:
                self.ends.setdefault(e[1], []).append((_fin(e[0]), _fin(e[5])))
        size = hive.get("size") if hive.get("size") in BASE else "medium"
        self.base = BASE[size]
        self.heat = [clamp(_fin(L["heat"][d], 0.8)) for d in range(3)]   # (each deck's heat at the loop's clock)
        self.cold = [self.heat[d] < COMFORT_HEAT for d in range(3)]     # (its comfort lamps on: under COMFORT_HEAT)
        self.T = TRUNK[0] + TRUNK[1] * clamp(_fin(L["brine"], 0.6))
        self.nstr = _strings(hive)
        self.cap_o = DIS_BASE + DIS_STRING * self.nstr
        self.w = _wants_deck_w(hive)
        self.cap_l = cap_of(hive, "lumen")
        self.failed = [bool(x) for x in pw["failed"]]
        self.bank = [clamp(_fin(b, 1.0)) for b in pw["bank"]]
        for d in range(2):
            if self.failed[d]:
                self.bank[d] = min(self.bank[d], FAIL_AT - 1e-3)   # (dark: never past 0.05 by itself; deck 3: below)
        self.fail_t = list(pw["fail_t"])
        self.lit_t = list(pw["lit_t"])
        self.rel_t = list(pw["rel_t"])
        self.band = ["failed" if self.failed[d] else held_band(pw["band"][d], self.bank[d]) for d in range(3)]
        self.cells = lumen_total(hive)
        self.dry_t = _fin(pw.get("dry_t"), None) if self.cells <= 1e-9 else None   # (the cells dry since, while they are)
        self.out = {}                                  # nid -> clock time a release let her out of a device
        self.own = {}                                  # nid -> since when her body is her own, None: a kind's (_went)
        self.moved = 0
        self.flows = []                                # (clock time, device id, kind, +1/-1): who came and went
        bt = beat if isinstance(beat, dict) else {}
        # who is where over the window: the occupancy now (the beat's landings done) with each landing still ahead
        # of the loop's clock undone - she counts in her old place until her ETA, in her new one after it
        self.land = []
        for e in bt.get("land") or ():
            try:
                eta, frm, to, nid, fl = _fin(e[0]), e[1], e[2], e[3], bool(e[4])
            except (TypeError, IndexError):
                continue
            slot = e[6] if len(e) > 6 and isinstance(e[6], int) else None
            if self.t0 < eta <= self.t1 + T_EPS and isinstance(nid, str) and (isinstance(to, str) or isinstance(frm, str)):
                self.land.append((eta, frm if isinstance(frm, str) else None, to if isinstance(to, str) else None, nid,
                                  fl, slot))           # (to None: she left her place for none - the session clock's bound)
        self.land.sort(key=lambda x: x[0])
        self.li = 0
        self.pin, self.pout = {}, {}
        for eta, frm, to, nid, fl, slot in self.land:
            if to:
                self.pin.setdefault(to, {})[nid] = eta
            if frm:
                self.pout.setdefault(frm, {})[nid] = (fl, slot)
        devices = hive.get("devices") or {}
        for did in set(self.pin) | set(self.pout):     # (the occupants the heat target and RELEASE's order read: as
            dev = devices.get(did)                     #  the draws count them, each in her old place until her ETA)
            if dev is not None:
                self._set_occ(dev)
        self.occ0 = dict(self.occ)                     # (who was where as it began: the units of a woman gone by its end)
        # the devices, per deck
        tab = _tab(hive)
        self.decks = ([], [], [])                      # per deck: the powered holders (dev, sp, eff_shed) - FAILED's
        self.draws = ([], [], [])                      # and RELEASE's; the devices that draw on the deck (dev, sp,
        self.dent = {}                                 # eff_shed, comfort, powered), each by its id (dent)
        for d in range(3):
            for dev, sp in tab.deck[d]:
                if sp["holds"] and sp["needs_power"] and not dev.get("broken"):
                    self.decks[d].append((dev, sp, eff_shed(hive, sp)))
            for dev, sp, comf, pwd in tab.draw[d]:
                if not dev.get("broken"):
                    e = (dev, sp, eff_shed(hive, sp), comf, pwd)
                    self.draws[d].append(e)
                    self.dent[dev["id"]] = (e, d)
        self.cx = {}                                   # device id -> its (need, care, dark) now
        self.need, self.care, self.dark = [0.0] * 3, [0.0] * 3, [0.0] * 3
        for d in range(3):
            self._deck(d)
        # the power makers and the makers of cells: their turns at their clock times within the window (turn_steps:
        # the turn as the cursor takes it, when it is due), each with the ledger as it stands then; between two turns
        # a power maker makes what its last turn left it making (what a near beat's ledger reads between two slices)
        # (only in a beat whose timeline background.ready laid out - "turns" - so a ledger settled alone, a test's or
        # a tool's, works no device)
        self.steppers = []                             # [dev, deck, [turn ends ahead], generation now]
        turns = bool(bt.get("turns")) and H is not None
        for dev, sp, d in tab.stepped:
            times = _turn_steps(H, hive, dev, self.t1, self.t0) if turns else []
            self.steppers.append([dev, d, times, power_of(H, hive, dev)])
        self.reserve = self._reserve()
        # the heat line within the window (2.6, closed form): each deck's heat moves toward its target with TAU["heat"];
        # the comfort lamps of a deck's wards draw while it is under COMFORT_HEAT - switched at the crossing's time
        self._heat_init()
        self.rel_next = [None, None, None]
        self.dark_due = [None, None, None]
        # what the window adds up
        self.fed, self.want = [0.0] * 3, [0.0] * 3
        self.used = {"dark": 0.0, "dis_c": 0.0, "dis_o": 0.0, "charge": 0.0}
        self.dark_h = [0.0, 0.0, 0.0]
        # each deck's band over the window (clock time, band, failed) from its start: what let a powered kind work when
        # (busy_hours: the stocks' demand counts a device's hours while its deck let it work, as a near beat's would)
        self.btl = [[(self.t0, self.band[d], self.failed[d])] for d in range(3)]
        # ... and its power between two events (from, to, bank at each end, band, dark, care fed): rate()'s power factor
        # at its clock times (work_hours: the settle's own makes over the hours a device worked and what power let it)
        self.ptl = ([], [], [])
        self._pfh = {}
        self.heat_s = [0.0, 0.0, 0.0]                   # (each deck's heat x clock s: heat_mean)

    # ---------------------------------------------------------------- who is where, what each deck draws
    def _n(self, dev):
        """(everyone, those not failing) she holds at the loop's clock: dev["occ"] less the arrivals still ahead, with
        the departures still ahead put back."""
        n = nw = 0
        pin = self.pin.get(dev["id"])
        for nid in dev.get("occ") or ():
            if not nid or (pin and nid in pin):
                continue
            n += 1
            if not _failing_of(self.mgr, nid):
                nw += 1
        pout = self.pout.get(dev["id"])
        if pout:
            for nid, (fl, _slot) in pout.items():
                n += 1
                nw += 0 if fl else 1
        return n, nw

    def _x(self, e, d):
        dev, sp, es, comf, pwd = e
        n, nw = self._n(dev)
        backup = sp["heat"] * n if (comf and n and self.cold[d]) else 0.0
        x = 0.0
        if pwd:
            if sp["care"]:
                x = sp["draw"] * n + sp["idle"]          # (care draws for everyone it holds, eased or not)
            elif self.failed[d] or (self.band[d] in ("shed", "release") and es is not None and es <= 2):
                x = 0.0                                  # (idle: it draws nothing)
            elif not sp["slots"]:
                x = (sp["draw"] if running(dev) else 0.0) + sp["idle"]
            else:
                x = sp["draw"] * nw * (1.0 if running(dev) else 0.0) + sp["idle"]
        c = (x if sp["care"] else 0.0) + backup
        return (0.0, 0.0, c) if self.failed[d] else (x + backup, c, 0.0)

    def _deck(self, d):
        need, care, dark = (0.0 if self.failed[d] else self.base), 0.0, 0.0
        for e in self.draws[d]:
            v = self.cx[e[0]["id"]] = self._x(e, d)
            need += v[0]
            care += v[1]
            dark += v[2]
        self.need[d], self.care[d], self.dark[d] = need, care, dark

    def _set_occ(self, dev):
        """dev's occupants at the loop's clock into self.occ, as _occ_list reads them: the arrivals still ahead taken
        out, the departures still ahead put back (each counts in her old place, the very seat she had, until her ETA - as
        _n counts them)."""
        lst = _occ_list(self.mgr, dev, self.hive, self.t1, self.dtc)
        pin, pout = self.pin.get(dev.get("id")), self.pout.get(dev.get("id"))
        if pin:
            lst = [o for o in lst if o["nid"] not in pin]
        if pout:
            mgr = self.mgr
            for nid, (fl, slot) in pout.items():
                sm = (mgr.index.get(nid) or {}) if mgr is not None else {}
                lst.append({"slot": slot, "nid": nid, "med": sm.get("med") or {}, "ah": None, "world": False,
                            "failing": bool(fl), "stop": False, "w": 1.0})
        if lst:
            self.occ[dev["id"]] = lst
        else:
            self.occ.pop(dev.get("id"), None)

    def _heat_init(self):
        """The heat target's parts (2.6, _heat_want's sums, its holds read as the beat ends): what each heat consumer
        needs, kept device by device - a change of who is where re-reads only the devices it touched (_rewant) - and
        each deck's sum; the makers' heat is read whole each time (a few devices, their rates as the ledger stands)."""
        tab = _tab(self.hive)
        self.held_off = _shares_held(self.eco, self.t1)
        self.hneed, self.hns = {}, [0.0, 0.0, 0.0]
        for dev, sp, d in tab.heat:
            x = self._need_of(dev, sp)
            self.hneed[dev["id"]] = (d, sp, x)
            self.hns[d] += x
        self.hmk = {dev["id"] for dev, sp in tab.makers.get("heat", ())}
        self.care_ids = {dev["id"] for dev, sp, d in tab.care}
        self._hsum()

    def _need_of(self, dev, sp):
        """One heat consumer's need at the loop's clock (_heat_want's rule)."""
        if dev.get("broken") or _idle_fixture(dev, sp):
            return 0.0
        if _comfort(sp):
            n = len(self.occ.get(dev["id"]) or ()) if sp["slots"] else (1.0 if running(dev) else 0.0)
        else:
            n = workers(self.H, self.hive, dev, sp, "heat", self.occ)
        return sp["heat"] * n

    def _hsum(self):
        """Each deck's heat target from the makers' heat (read now) and the consumers' kept needs (_heat_want's sums)."""
        made_h = 0.0
        for dev, sp in _tab(self.hive).makers.get("heat", ()):
            if dev.get("broken") or _off(self.held_off, dev["id"], "heat"):
                continue
            r = sp["makes"].get("heat")
            if isinstance(r, (int, float)):
                made_h += _fin(r) * workers(self.H, self.hive, dev, sp, "heat", self.occ) * rate(self.hive, dev)
        deliver = made_h * min(1.0, clamp(_fin(self.eco["line"]["flow"], 0.7)) / 0.6)
        need = [max(0.0, x) for x in self.hns]
        tot = sum(need)
        self.hwant = [1.0 if need[d] <= 1e-12 else clamp(deliver / tot) for d in range(3)]
        self.hmade = made_h

    def _rewant(self, devs):
        """Who is where read again for devs at the loop's clock (self.occ: the heat target's and RELEASE's order's), and
        the heat target read again when one of them makes heat or needs it (the needs of those it touched alone)."""
        for dev in devs:
            self._set_occ(dev)
        hit = False
        for dev in devs:
            did = dev.get("id")
            got = self.hneed.get(did)
            if got is not None:
                d, sp, old = got
                x = self._need_of(dev, sp)
                self.hneed[did] = (d, sp, x)
                self.hns[d] += x - old
                hit = True
            elif did in self.hmk:
                hit = True
        if hit:
            self._hsum()

    def _recount(self, devs):
        """The draws of the devices whose occupants changed, each deck's sums moved by what each now draws less what it
        drew (the whole deck is counted again when its band or its dark state changes: _deck); the care reserve read
        again when one of them is a care or comfort kind (what it covers)."""
        self._rewant(devs)
        for dev in devs:
            got = self.dent.get(dev.get("id"))
            if got is None:
                continue
            e, d = got
            old = self.cx.get(dev["id"], (0.0, 0.0, 0.0))
            v = self.cx[dev["id"]] = self._x(e, d)
            self.need[d] += v[0] - old[0]
            self.care[d] += v[1] - old[1]
            self.dark[d] += v[2] - old[2]
        if any(dev.get("id") in self.care_ids for dev in devs):
            self.reserve = self._reserve()

    def _reserve(self):
        """The care reserve at the loop's clock (care_reserve, audit D3) from the window's own record of who is where:
        a woman whose move is still ahead counts in her old place until her ETA, as the draws count her - so the
        battery's other discharge stops at the reserve her care adds from the moment she is there."""
        return RESERVE_H * sum(_care_load(self.hive, worst=True, occ=self.occ)) / CELL_E

    def _gen(self):
        """(every power maker's generation, deck 3's) at the loop's clock: what its last turn left it making."""
        g = g3 = 0.0
        for e in self.steppers:
            v = e[3]
            g += v
            if e[1] == 2:
                g3 += v
        return g, g3

    def _turns(self):
        """The power makers' and the cells' makers' turns that fall at the loop's clock: the ledger published as it
        stands, each worked up to now (its kind's work and its occupants out of the world), then read back - what it
        makes from now, the cells it made (a gem's cell into the battery at its time), whoever its turn let go."""
        t = self.t
        due = [e for e in self.steppers if e[2] and e[2][0] <= t + T_EPS]
        if not due:
            return
        self._publish()
        touched = []
        for e in due:
            dev = e[0]
            e[2].pop(0)
            before = [nid for nid in dev.get("occ") or () if nid]
            _work_to(self.H, self.hive, dev, t, self.t0, steps=1)
            e[3] = power_of(self.H, self.hive, dev)
            after = set(nid for nid in dev.get("occ") or () if nid)
            for nid in before:
                if nid not in after:
                    self._went(nid, dev, None, t)
                    self.flows.append((t, dev.get("id"), dev.get("kind"), -1))
            for nid in after.difference(before):
                self._went(nid, None, dev, t)
                self.flows.append((t, dev.get("id"), dev.get("kind"), 1))
            touched.append(dev)
        self.cells = lumen_total(self.hive)
        if self.cells > 1e-9:
            self.dry_t = None
        self._recount(touched)

    def _went(self, nid, frm, to, t):
        """nid went from frm to `to` (device records; None: a stand, a pen) at clock time t - let out (self.out) when to
        none.  Wherever no kind moves her body itself (_drifts) the beat's drift mends it, beside a loom's work too:
        what is due up to t she gets now, before her new place works her, and the rest of the beat's in the beat's own
        step (own_hours) - so a 120 s beat drifts her for the hours a near beat does, in its order."""
        if to is None:
            self.out[nid] = round(t, 3)
        since = self.own.get(nid, self.t0 if _drifts(frm) else None)
        if since is not None and t > since:
            _drift(self.H, nid, (t - since) / GAME_HOUR)
        self.own[nid] = t if _drifts(to) else None

    def own_hours(self):
        """{nid: the game hours of drift the beat's step still owes her} for the women who changed places within it."""
        return {nid: 0.0 if t is None else max(0.0, self.t1 - t) / GAME_HOUR for nid, t in self.own.items()}

    def _flow_index(self):
        """{device id: [(clock time, +1/-1)]} of the window's flows (built once for as many flows as it has)."""
        by = self.__dict__.get("_by")
        if by is None or by[0] != len(self.flows):
            idx = {}
            for t, did, kind, dx in self.flows:
                idx.setdefault(did, []).append((t, dx))
            by = self._by = (len(self.flows), idx)
        return by[1]

    def _work_flows(self, dev_id):
        """dev's flows as its work counts them: a woman taken out of it within the window whose session was over before
        her Keeper came left off working at its end, not at her ETA (the landing's own note: background._complete)."""
        fl, ends = self._flow_index().get(dev_id, ()), self.ends.get(dev_id)
        if not fl or not ends:
            return fl
        fl = list(fl)
        for eta, end in ends:
            i = next((i for i, (t, dx) in enumerate(fl) if dx < 0 and abs(t - eta) < 1e-3), None)
            if i is not None:
                fl[i] = (max(self.t0, min(eta, end)), -1)
        return fl

    def occ_hours(self, dev_id, n_end, fl=None):
        """A device's occupant-hours over the window: the n_end it holds as the window ends for the whole of it, less
        each woman who came within it for the time before she came, plus each who went for the time she was still
        there (landings, turns, releases and dark-deck moves at their clock times).  fl: these flows instead (its work's:
        _work_flows)."""
        s = n_end * self.dtc
        for t, dx in self._flow_index().get(dev_id, ()) if fl is None else fl:
            s -= dx * clamp(_fin(t) - self.t0, 0.0, self.dtc)
        return max(0.0, s) / GAME_HOUR

    def flowed(self, dev_id):
        """Did anyone come to or go from the device within the window?"""
        return dev_id in self._flow_index()

    def busy_hours(self, dev_id, d, n_end, shed_idle=False, idles=True):
        """dev's occupant-hours over the window while its deck let it work (power_factor's rule, at its clock times):
        a powered kind (idles) works nothing on a dark deck, and nothing in SHED or RELEASE when its shed band is 2 or
        less (shed_idle) - n(t) from the window's flows, the deck's band from its timeline (btl).  A kind that never
        idles: its occupant-hours (occ_hours).  n_end 1 and no flows: a fixture's working hours."""
        fl = self._work_flows(dev_id)
        if not idles:
            return self.occ_hours(dev_id, n_end, fl)
        t0, t1 = self.t0, self.t1
        tl = self.btl[d]
        if not fl and len(tl) == 1:                     # (nobody came or went, the band stood: the whole window or none)
            b, f = tl[0][1], tl[0][2]
            return n_end * self.dtc / GAME_HOUR if not f and not (shed_idle and b in ("shed", "release")) else 0.0
        n = n_end - sum(dx for _, dx in fl)
        ev = [(t, 0, not f and not (shed_idle and b in ("shed", "release"))) for t, b, f in self.btl[d]]
        ev += [(t, 1, dx) for t, dx in fl]
        ev.sort(key=lambda e: (e[0], e[1]))
        s, cur, act = 0.0, t0, ev[0][2] if ev and ev[0][1] == 0 else True
        for t, kind, v in ev:
            t = t0 if t < t0 else t1 if t > t1 else t
            if t > cur:
                if act and n > 0:
                    s += n * (t - cur)
                cur = t
            if kind == 0:
                act = v
            else:
                n += v
        if t1 > cur and act and n > 0:
            s += n * (t1 - cur)
        return s / GAME_HOUR

    @staticmethod
    def _pf_int(seg, x, y, mode):
        """rate()'s power factor integrated over [x, y] (clock s) within one stretch of the power timeline (ptl):
        mode 1 a care kind - its deck's care fed then; 2 a powered kind idle in SHED and RELEASE; 3 any other powered
        kind - nothing on a dark deck, 1 in FULL, the bank / 0.6 below it (the bank linear between two events, and a
        stretch never crosses 0.6: FULL's floor is an event)."""
        ta, tb, ba, bb, band, failed, cf = seg
        if mode == 1:
            return cf * (y - x)
        if failed or (mode == 2 and band in ("shed", "release")):
            return 0.0
        if band == "full":
            return y - x
        span = tb - ta
        if span <= 0.0:
            return 0.0
        k = (bb - ba) / span
        return (y - x) * clamp((ba + k * (x - ta) + ba + k * (y - ta)) * 0.5 / 0.6)

    def pf_hours(self, d, mode):
        """Deck d's power factor over the window, in game hours (work_hours' modes; 0: the whole window)."""
        key = (d, mode)
        got = self._pfh.get(key)
        if got is None:
            if mode == 0:
                got = self.dtc / GAME_HOUR
            else:
                got = sum(self._pf_int(seg, seg[0], seg[1], mode) for seg in self.ptl[d]) / GAME_HOUR
            self._pfh[key] = got
        return got

    def heat_mean(self, d):
        """Deck d's mean heat over the window (its closed form integrated between the events)."""
        return clamp(self.heat_s[d] / self.dtc) if self.dtc > 0 else self.heat[d]

    def work_hours(self, dev_id, d, n_end, mode):
        """dev's occupant-hours over the window, each weighed by what its deck's power let the device do at the moment -
        rate()'s power factor at its clock times (plan WP-ECONZ (a): the settle's own makes): mode 0 a kind that needs
        no power (its occupant-hours), 1 a care kind (its deck's care fed then), 2 a powered kind idle in SHED and
        RELEASE (shed 2 or less), 3 any other powered kind (the bank / 0.6 under FULL, nothing dark).  n(t) from the
        window's flows (n_end as it ends), the bank, band and care fed from its power timeline (ptl).  n_end 1 and no
        flows: a fixture's working hours."""
        fl = self._work_flows(dev_id)
        if mode == 0:
            return self.occ_hours(dev_id, n_end, fl)
        if not fl:
            return n_end * self.pf_hours(d, mode) if n_end > 0 else 0.0
        fl = sorted(fl)
        n = n_end - sum(dx for _, dx in fl)             # (who was there as the window began)
        s, i, nf = 0.0, 0, len(fl)
        pf = self._pf_int
        for seg in self.ptl[d]:
            x, tb = seg[0], seg[1]
            while i < nf and fl[i][0] <= tb:
                tf = fl[i][0]
                if tf > x:
                    if n > 0:
                        s += n * pf(seg, x, tf, mode)
                    x = tf
                n += fl[i][1]
                i += 1
            if tb > x and n > 0:
                s += n * pf(seg, x, tb, mode)
        return s / GAME_HOUR

    # ---------------------------------------------------------------- the rates between two events
    def _rates(self):
        g, g3 = self._gen()
        supply = g * self.T if not self.failed[2] else 0.0    # (the trunk runs through the engine deck)
        have = self.cells > 1e-9
        dark_r = sum(self.dark) if have else 0.0               # (a dark deck's care, first and from every cell)
        tot, care_tot = sum(self.need), sum(self.care)
        lack = tot - supply
        dis_c = dis_o = 0.0
        if lack > 1e-12:
            care_lack = max(0.0, min(lack, care_tot - supply))
            dis_c = care_lack if have else 0.0                 # (care from every cell, not rate-capped: D3)
            if self.cells - self.reserve > 1e-9:
                dis_o = max(0.0, min(lack - care_lack, self.cap_o))
        avail = supply + dis_c + dis_o
        alloc = care_first(avail, self.need, self.care, self.w)
        surplus = max(0.0, avail - sum(alloc))
        charge = surplus * CHG_EFF if (self.nstr and surplus > 1e-12 and self.cells < self.cap_l - 1e-9) else 0.0
        k = GAME_HOUR / TAU_P
        slope = [0.0, 0.0, 0.0]
        for d in range(3):
            if not self.failed[d]:
                s = (alloc[d] - self.need[d] + surplus / 3.0) * k
                slope[d] = 0.0 if (s > 0 and self.bank[d] >= 1.0 - 1e-12) else s
        climb = 0.0
        if self.failed[2]:
            c = g3 - (self.base + self.dark[2])
            if c > 0:
                climb = c * k
        return {"g": g, "supply": supply, "dark_r": dark_r, "dis_c": dis_c, "dis_o": dis_o, "alloc": alloc,
                "surplus": surplus, "charge": charge, "cell": (charge - dark_r - dis_c - dis_o) / CELL_E,
                "slope": slope, "climb": climb, "have": have}

    def _next(self, r):
        """The clock time of the next event after the loop's clock (t1 at most), and whether it is the cells' (free
        ones out, every one out) - those snap the cells exactly."""
        t = self.t
        best, snap = self.t1, None
        if self.li < len(self.land):
            best = min(best, self.land[self.li][0])
        for e in self.steppers:
            if e[2]:
                best = min(best, max(t, e[2][0]))
        for d in range(3):
            b = self.bank[d]
            if self.failed[d]:
                if d == 2 and r["climb"] > 0:
                    best = min(best, t + max(0.0, UNFAIL - b) / r["climb"] * GAME_HOUR)
                elif d < 2 and not self.failed[2]:
                    best = min(best, max(t, self._trunk_t(d)))
                continue
            s = r["slope"][d]
            if s < -1e-15:
                best = min(best, t + max(0.0, b - BAND_LO[self.band[d]]) / -s * GAME_HOUR)
            elif s > 1e-15 and b < 1.0 - 1e-12:
                best = min(best, t + max(0.0, BAND_UPAT[self.band[d]] - b) / s * GAME_HOUR)
        for d in range(3):
            if self.rel_next[d] is not None and not self.failed[d] and self.band[d] == "release":
                best = min(best, max(t, self.rel_next[d]))
            if self.failed[d] and self.dark_due[d] is not None and self.dark_due[d] > t + T_EPS:
                best = min(best, self.dark_due[d])
            tx = self._cross(d)
            if tx is not None:
                best = min(best, tx)
        # the cells' own events last: a snap (the free cells or every cell out, the pile full) only when it comes
        # strictly before every other event - else the clock stops at that one and the cells are integrated to it
        cr = r["cell"]
        if cr < -1e-15:
            free = self.cells - self.reserve
            if r["dis_o"] > 0 and free > 1e-9:
                tf = t + free / -cr * GAME_HOUR
                if tf < best - T_EPS:
                    best, snap = tf, "free"
            if self.cells > 1e-9:
                te = t + self.cells / -cr * GAME_HOUR
                if te < best - T_EPS:
                    best, snap = te, "empty"
        elif cr > 1e-15 and self.cells < self.cap_l - 1e-9:
            tc = t + (self.cap_l - self.cells) / cr * GAME_HOUR
            if tc < best - T_EPS:
                best, snap = tc, "full"
        return max(t, best), snap                       # (best <= t1: a snap only strictly before the window's end)

    def _cross(self, d):
        """When deck d's heat crosses COMFORT_HEAT on its way to its target (the comfort lamps switch), or None."""
        h, w = self.heat[d], self.hwant[d]
        if self.cold[d] == (w < COMFORT_HEAT):
            return None                                 # (already on the side it is going to)
        a, b = h - w, COMFORT_HEAT - w
        if abs(b) < 1e-12 or a / b <= 1.0:
            return self.t
        return self.t + TAU["heat"] * math.log(a / b)

    def _trunk_t(self, d):
        """When dark deck d (1 or 2) is lit again through the trunk: deck 3 stood lit TRUNK_BACK_H and d dark as long."""
        th = TRUNK_BACK_H * GAME_HOUR
        return max(_fin(self.lit_t[2], self.t0), _fin(self.fail_t[d], self.t0)) + th

    def _advance(self, t2, r, snap):
        hh = max(0.0, t2 - self.t) / GAME_HOUR
        if t2 > self.t:
            f = math.exp(-(t2 - self.t) / TAU["heat"])
            for d in range(3):
                a = self.heat[d] - self.hwant[d]
                self.heat_s[d] += self.hwant[d] * (t2 - self.t) + a * TAU["heat"] * (1.0 - f)
                self.heat[d] = self.hwant[d] + a * f
        if hh > 0:
            for d in range(3):
                b0, cf = self.bank[d], 1.0
                if not self.failed[d]:
                    self.bank[d] = clamp(self.bank[d] + r["slope"][d] * hh)
                    if self.care[d] > 1e-12:
                        self.want[d] += self.care[d] * hh
                        self.fed[d] += min(self.care[d], r["alloc"][d]) * hh
                        cf = min(self.care[d], r["alloc"][d]) / self.care[d]
                else:
                    self.dark_h[d] += hh
                    if d == 2 and r["climb"] > 0:
                        self.bank[2] = clamp(self.bank[2] + r["climb"] * hh)
                    if self.dark[d] > 1e-12:
                        self.want[d] += self.dark[d] * hh
                        self.fed[d] += (self.dark[d] if r["have"] else 0.0) * hh
                        cf = 1.0 if r["have"] else 0.0
                self.ptl[d].append((self.t, t2, b0, self.bank[d], self.band[d], self.failed[d], cf))
            c0 = self.cells
            self.cells = max(0.0, min(max(self.cap_l, self.cells), self.cells + r["cell"] * hh))
            if snap is None and self.dry_t is None and c0 > 1e-9 >= self.cells:
                self.dry_t = t2                         # (run dry at the window's end itself: no snap was taken)
            self.used["dark"] += r["dark_r"] * hh / CELL_E
            self.used["dis_c"] += r["dis_c"] * hh / CELL_E
            self.used["dis_o"] += r["dis_o"] * hh / CELL_E
            self.used["charge"] += r["charge"] * hh / CELL_E
        if snap == "free":
            self.cells = min(self.cells, self.reserve)
        elif snap == "empty":
            self.cells = 0.0
            if self.dry_t is None:
                self.dry_t = t2                         # (the battery ran dry: care runs on the trunk alone from now)
        elif snap == "full":
            self.cells = max(self.cells, self.cap_l)
        self.t = t2

    # ---------------------------------------------------------------- what happens at an event
    def _publish(self):
        """The ledger's state at the loop's clock, where a device worked up to it reads its power (rate, band)."""
        pw = self.pw
        for d in range(3):
            pw["bank"][d] = round(self.bank[d], 6)
            pw["band"][d] = self.band[d]
            pw["failed"][d] = self.failed[d]
            pw["fail_t"][d] = self.fail_t[d]
            pw["lit_t"][d] = self.lit_t[d]
            pw["rel_t"][d] = self.rel_t[d]
        _set_lumen(self.hive, self.cells)
        self.hive["power"] = round(sum(self.bank) / 3.0, 4)

    def let_go(self, devs, why="power", order=False):
        """Every woman in devs let go at the loop's clock: each device worked up to it first, then the framework's power
        release (Devices.power_fail: in the world set down, out of it her record).  order: past the care reserve on a
        dark deck - a woman in the world set down is given a Keeper's order to a lit pen at once (_pen_order; out of the
        world the dark decks' pass takes her there).  Returns how many."""
        H, hive = self.H, self.hive
        devs = [dev for dev in devs if any(dev.get("occ") or ())]
        if not devs or H is None or getattr(H, "devices", None) is None:
            return 0
        self._publish()
        held = [(dev, nid) for dev in devs for nid in dev.get("occ") or () if nid]   # (before the work: a device
        for dev in devs:                                                            #  worked to t may let her go
            _work_to(H, hive, dev, self.t, self.t0)                                 #  itself - she is out all the same)
        try:
            H.devices.power_fail(hive, devs)
        except Exception:
            errors.report("the Hollow (economy): a release", who=hive.get("id"))
        n = 0
        mgr = self.mgr
        for dev, nid in held:
            if nid not in (dev.get("occ") or ()):
                self._went(nid, dev, None, self.t)
                self.flows.append((self.t, dev.get("id"), dev.get("kind"), -1))
                n += 1
                if order and mgr is not None and nid in mgr.active:
                    _pen_order(hive, nid, self.t, [d for d in range(3) if self.failed[d]])
        self._recount(devs)
        return n

    def _holders(self, d, care_too):
        """The devices on deck d that let their women go when it goes dark: powered holders (v1's power_fail), never a
        kind that makes or needs no power (shed None: the wheel walks on) and - while the reserve lasts - never a care
        kind (D3)."""
        out = []
        for dev, sp, es in self.decks[d]:
            if sp["shed"] is None:
                continue
            if sp["care"] and not care_too:
                continue
            if any(dev.get("occ") or ()):
                out.append(dev)
        return out

    def fail(self, d):
        """Deck d goes dark at the loop's clock: its powered holders let go (its care kinds kept on the reserve), its care
        drawn from the cells from now, its women moved off it DARK_GRACE_H from now (audit D3)."""
        self.failed[d] = True
        self.fail_t[d] = round(self.t, 1)
        self.band[d] = "failed"
        self.bank[d] = min(self.bank[d], FAIL_AT - 1e-3)
        self.rel_next[d] = None
        self.dark_due[d] = self.t + DARK_GRACE_H * GAME_HOUR
        _log(self.H, self.hive, "The power failed on deck %d of %s." % (d + 1, self.hive.get("name", "the hive")))
        self._deck(d)
        self.let_go(self._holders(d, care_too=False))

    def unfail(self, d, why):
        self.failed[d] = False
        self.fail_t[d] = None
        self.lit_t[d] = round(self.t, 1)
        self.dark_due[d] = None
        self.band[d] = band_of(self.bank[d])
        self.rel_next[d] = self.t if self.band[d] == "release" else None
        _log(self.H, self.hive, "Deck %d of %s has power again (%s)." % (d + 1, self.hive.get("name", "the hive"), why))
        self._deck(d)

    def release_one(self, d):
        """RELEASE (2.5, 2.5.2): one device of deck d lets its women go - by the kind's own shed, the lowest first (shed
        <= 4; the care kinds, the spring-held and the kinds that need no power hold); the doctrine's own WANTS kinds last
        within their band; then the device whose women are nearest their own exit (the earliest session end, ah.end_t),
        then the one whose woman came latest.  Returns the device's id or None."""
        best = None
        for dev, sp, es in self.decks[d]:
            if sp["care"]:
                continue
            s = sp["shed"]
            if s is None or s > 4 or not any(dev.get("occ") or ()):
                continue
            wants = 1 if (es or 0) > s else 0
            lst = self.occ.get(dev["id"]) or ()
            ends = [_fin((o["ah"] or {}).get("end_t"), 1e18) for o in lst]
            came = [_fin((o["ah"] or {}).get("t"), 0.0) for o in lst]
            key = (s, wants, min(ends or [1e18]), -max(came or [0.0]), str(dev.get("id")))
            if best is None or key < best[0]:
                best = (key, dev)
        if best is None:
            return None
        dev = best[1]
        self.rel_t[d] = round(self.t, 1)
        if not self.let_go([dev]):
            return None
        noun = (K.SPECS.get(dev.get("kind")) or {}).get("noun") or "a device"
        _log(self.H, self.hive, "Deck %d of %s browned out: %s let its people go." % (d + 1, self.hive.get("name",
                                                                                                         "the hive"),
                                                                                       noun))
        return dev["id"]

    def let_out_cold(self, d):
        """Past the reserve on dark deck d whose halls are cold (the cells dry, its heat under COMFORT_HEAT): every woman
        held in a comfort kind that holds without power (the Shelf Ward's springs - power_fail never opens it) let out
        at the loop's clock, its place worked up to it first.  Her warmth was the floor lamps the cells ran (2.6, audit
        D3: "the spring-held niches keep their women in a cooling dark deck"); a cold niche on a dark deck is no place
        to wait (plan WP-ECONZ (c)).  Out of the world her record is let out beside it - the dark decks' pass takes her
        to a ward or a lit pen (at once once the grace is out); in the world she is set down with a Keeper's order to a
        lit pen (_cold_out).  Returns how many."""
        H, hive = self.H, self.hive
        if H is None or getattr(H, "devices", None) is None:
            return 0
        devs = [dev for dev, sp in _tab(hive).deck[d]
                if sp["holds"] and not sp["needs_power"] and _comfort(sp) and any(dev.get("occ") or ())]
        if not devs:
            return 0
        self._publish()
        n = 0
        for dev in devs:
            _work_to(H, hive, dev, self.t, self.t0)
            for nid in [x for x in dev.get("occ") or () if x]:
                if _cold_out(H, hive, dev, nid, self.t, self.failed):
                    self._went(nid, dev, None, self.t)
                    self.flows.append((self.t, dev.get("id"), dev.get("kind"), -1))
                    n += 1
        if n:
            self._recount(devs)
        return n

    def dark_pass(self, decks):
        """The dark decks' women moved off them at the loop's clock (audit D3; _dark_pass)."""
        if not decks:
            return 0
        self._publish()
        fed = [self.cells > 1e-9 or self.dark[d] <= 1e-12 for d in range(3)]
        n = _dark_pass(self.H, self.hive, self.t, decks, fed, self.failed, self.t0, self._went, self.flows, self.cold)
        if n:
            self.moved += n
            for d in range(3):
                self._deck(d)
            self._rewant(list((self.hive.get("devices") or {}).values()))   # (who went where: the heat target too)
            self.reserve = self._reserve()
        return n

    def _fire(self, snap, r=None):
        """Everything due at the loop's clock, in order: landings, decks lit again, bands crossed (a deck dark at once),
        the cells out (the care kinds of a dark deck let go), RELEASE's next device, the dark decks' moves.  r: the
        rates the clock moved by (which way each bank was going: a bank at its band's floor going down crosses it)."""
        t = self.t
        touched = []
        while self.li < len(self.land) and self.land[self.li][0] <= t + T_EPS:
            eta, frm, to, nid, fl, _slot = self.land[self.li]
            self.li += 1
            self.pin.get(to, {}).pop(nid, None)
            if frm:
                self.pout.get(frm, {}).pop(nid, None)
            devices = self.hive.get("devices") or {}
            dv, d0 = devices.get(to), (devices.get(frm) if frm else None)
            touched += [x for x in (dv, d0) if x is not None]
            if dv is not None:
                self.flows.append((eta, dv.get("id"), dv.get("kind"), 1))
            if d0 is not None:
                self.flows.append((eta, d0.get("id"), d0.get("kind"), -1))
            if dv is not None or to is None:            # (to None: set down at her session's bound)
                self._went(nid, d0, dv, eta)
        if touched:
            self._recount(touched)
        for d in range(3):
            tx = self._cross(d)
            if tx is not None and tx <= t + T_EPS:
                self.cold[d] = self.hwant[d] < COMFORT_HEAT
                self._deck(d)                           # (the comfort lamps on or off from now)
        darkened = []
        for d in range(3):
            if self.failed[d]:
                if d == 2 and self.bank[2] >= UNFAIL - 1e-9 and r is not None and r["climb"] > 0:
                    self.bank[2] = max(self.bank[2], UNFAIL)
                    self.unfail(2, "the wheel's walkers lifted it")
                elif d < 2 and not self.failed[2] and t >= self._trunk_t(d) - T_EPS:
                    self.bank[d] = max(self.bank[d], UNFAIL)
                    self.unfail(d, "the trunk carried the engine deck's power back")
        for d in range(3):
            if self.failed[d]:
                continue
            b = self.bank[d]
            s = r["slope"][d] if r is not None else 0.0
            nb = self.band[d]
            while True:                                 # (a bank at its band's floor going down, or at its ceiling
                if s < 0 and b <= BAND_LO[nb] + 1e-9:   #  going up, has crossed into the next band)
                    nb = BAND_DOWN[nb]
                    if nb == "failed":
                        break
                    b = min(b, BAND_LO[BAND_UP[nb]] - 1e-12)
                elif s > 0 and nb in BAND_UP and b >= BAND_UPAT[nb] - 1e-9:     # (SHED's way up: DIM_BACK)
                    nb = BAND_UP[nb]
                    b = max(b, BAND_LO[nb])
                else:
                    break
            if nb == "failed" or self.bank[d] < FAIL_AT:
                self.fail(d)
                darkened.append(d)
                continue
            self.bank[d] = b
            if nb != self.band[d]:
                shed_was = self.band[d] in ("shed", "release")
                self.band[d] = nb
                if shed_was != (nb in ("shed", "release")):
                    self._deck(d)
                if nb == "release":
                    last = _fin(self.rel_t[d], -1e18)
                    self.rel_next[d] = max(t, last + RELEASE_EVERY)
                else:
                    self.rel_next[d] = None
        self._turns()                                   # (the turns due now, with the bands as they stand now)
        if self.cells <= 1e-9:
            for d in range(3):
                if self.failed[d] and self.dark[d] > 1e-12:
                    if self.let_go(self._holders(d, care_too=True), order=True):
                        darkened.append(d)
                    if self.cold[d]:
                        self.let_out_cold(d)            # (a spring-held ward's women: no lamp left for its warmth)
        for d in range(3):
            if not self.failed[d] and self.band[d] == "release" and self.rel_next[d] is not None \
                    and self.rel_next[d] <= t + T_EPS:
                got = self.release_one(d)
                self.rel_next[d] = (t + RELEASE_EVERY) if got is not None else None
        due = [d for d in range(3) if self.failed[d] and self.dark_due[d] is not None
               and t >= self.dark_due[d] - T_EPS]
        if due:
            self.dark_pass(due)
        for d in range(3):                              # (each deck's band from now: the band timeline)
            last = self.btl[d][-1]
            if last[1] != self.band[d] or last[2] != self.failed[d]:
                self.btl[d].append((t, self.band[d], self.failed[d]))

    def run(self):
        H = self.H
        # the window's start: a deck already under 0.05 goes dark now; a dark deck lets go of anyone a powered holder
        # took in meanwhile (and, the cells out, its care kinds too); RELEASE's next device is due; the dark decks'
        # grace counted from when each went dark
        for d in range(3):
            if not self.failed[d] and self.bank[d] < FAIL_AT:
                self.fail(d)
        for d in range(3):
            if self.failed[d]:
                self.dark_due[d] = _fin(self.fail_t[d], self.t0) + DARK_GRACE_H * GAME_HOUR
                self.let_go(self._holders(d, care_too=False))
                if self.cells <= 1e-9 and self.dark[d] > 1e-12:
                    self.let_go(self._holders(d, care_too=True), order=True)
                    if self.cold[d]:
                        self.let_out_cold(d)
            elif self.band[d] == "release":
                self.rel_next[d] = max(self.t0, _fin(self.rel_t[d], -1e18) + RELEASE_EVERY)
        r0 = self._rates()
        if self.failed[2] and r0["climb"] <= 0:
            self.bank[2] = min(self.bank[2], FAIL_AT - 1e-3)   # (deck 3 dark and the wheel not climbing: pinned)
        self._fire(None, r0)
        n = 0
        while True:
            r = self._rates()
            t2, snap = self._next(r)
            last = t2 >= self.t1 - T_EPS
            self._advance(self.t1 if last else t2, r, snap)
            self._fire(snap, r)                         # (what falls due at the window's end is the window's too)
            n += 1
            if last:
                break
            if n >= STEPS_MAX:
                errors.note(("hollow-power-steps", self.hive.get("id")),
                            "[hollow] the power ledger of %s took %d events in one beat" % (self.hive.get("id"), n))
                r = self._rates()
                self._advance(self.t1, r, None)
                self._fire(None, r)
                break
        self.final = self._rates()
        return self


def power_settle(H, hive, occ, h, now, devs=None, beat=None):
    """The decks' banks over the beat being settled (2.5), in closed form within it (_Window: every band crossing,
    a deck going dark or lit, the battery's free cells and every cell running out, RELEASE's devices, a dark deck's
    moves, the stepped devices' turns, the comfort lamps, at their clock times within the beat; the landings from
    background.ready's record `beat`).  Returns the window (its releases' times: .out)."""
    eco = hive["eco"]
    pw = eco["power"]
    win = _Window(H, hive, occ, h, now, beat).run()
    r = win.final
    hh = max(1e-12, win.dtc / GAME_HOUR)
    win._publish()
    for d in range(3):
        pw["care_f"][d] = round(clamp(win.fed[d] / win.want[d]) if win.want[d] > 1e-12 else 1.0, 4)
        pw["need"][d] = round(win.dark[d] if win.failed[d] else win.need[d], 6)
        pw["care"][d] = round(win.dark[d] if win.failed[d] else win.care[d], 6)
    _stat(eco, "used", "lumen", win.used["dark"] + win.used["dis_c"] + win.used["dis_o"])
    if win.used["charge"] > 0:
        _stat(eco, "made", "lumen", win.used["charge"])
    pw["gen"] = round(r["g"], 6)
    pw["supply"] = round(r["supply"], 6)
    pw["dis"] = round((win.used["dis_c"] + win.used["dis_o"]) * CELL_E / hh, 6) if win.dtc > 0 else 0.0
    pw["dis_c"] = round(win.used["dis_c"] * CELL_E / hh, 6) if win.dtc > 0 else 0.0
    pw["reserve"] = round(win.reserve, 4)
    pw["dark_h"] = [round(x, 4) for x in win.dark_h]
    pw["dry_t"] = round(win.dry_t, 3) if (win.dry_t is not None and win.cells <= 1e-9) else None
    hive["power"] = round(sum(pw["bank"]) / 3.0, 4)
    return win


def may_arc(H, hive, now):
    """May the spire throw its bolt now?  Whoever keeps the pile is asked before it is spent on one (a launch, a black
    start): every running machine whose kind answers `may_arc(H, hive, dev, now)` - the Spark Gallery: nobody's heart racing
    at its places, ninety seconds since the last (integration 5.3).  One no is a no; True where nobody keeps it.  A hook
    that breaks says no, and is said: whoever asks waits a bounded time only (ARC_TRIES)."""
    for dev in (hive.get("devices") or {}).values():
        fn = getattr(_kind(dev.get("kind")), "may_arc", None)
        if not callable(fn) or not running(dev):
            continue
        try:
            if not fn(H, hive, dev, now):
                return False
        except Exception:
            errors.report("the Hollow (economy): %s.may_arc" % dev.get("kind"), who=dev.get("id"))
            return False
    return True


def black_start(hive, deck, now, by=None, H=None):
    """A Wright's spark at a dark deck's conduit trunk (the `spark` chore; deck 1..3): the spire's charge 1.0 spent,
    the bank set to 0.2, the deck lit.  False when the deck is not dark or the charge is short - or the spire may not throw
    its bolt just now (may_arc; H given): he tries again, and the third time he strikes it all the same, for the dark and
    the cold of a whole deck weigh more than a fright (the bolt goes up the spire, through nobody)."""
    if not is_v2(hive):
        return False
    try:
        d = int(deck) - 1
    except (TypeError, ValueError):
        return False
    pw = hive["eco"]["power"]
    if not (0 <= d < 3) or not pw["failed"][d]:
        return False
    if _fin(hive["eco"]["line"].get("charge"), 0.0) < BLACK_CHARGE - 1e-9:
        return False
    no = pw["arc_no"] if isinstance(pw.get("arc_no"), list) and len(pw["arc_no"]) == 3 else [0, 0, 0]
    if H is not None and not may_arc(H, hive, now) and _fin(no[d], 0.0) + 1 < ARC_TRIES:
        no[d] = int(_fin(no[d], 0.0)) + 1
        pw["arc_no"] = no
        return False
    pw.pop("arc_no", None)
    draw_line(hive, "charge", BLACK_CHARGE)
    pw["bank"][d] = max(pw["bank"][d], BLACK_BANK)
    pw["failed"][d] = False
    pw["fail_t"][d] = None
    pw["lit_t"][d] = round(_fin(now), 1)
    pw["band"][d] = band_of(pw["bank"][d])
    _log(H, hive, "Deck %d of %s has power again (%s)." % (d + 1, hive.get("name", "the hive"), "a black start"))
    return True


# ====================================================================== lines (2.2, 2.6)
def _heat_want(H, hive, occ, now):
    """Each deck's heat target as the hive stands (2.6): what labour and fevers make, delivered by the Heart's flow,
    shared by need - ([want per deck], made).  The heat line moves toward it with TAU["heat"] (the window's closed
    form within the beat, lines_settle's over a beat settled alone)."""
    eco = hive["eco"]
    L = eco["line"]
    tab = _tab(hive)
    held_off = _shares_held(eco, now)
    made_h = 0.0
    for dev, sp in tab.makers.get("heat", ()):
        if dev.get("broken") or _off(held_off, dev["id"], "heat"):
            continue
        r = sp["makes"].get("heat")
        if isinstance(r, (int, float)):
            made_h += _fin(r) * workers(H, hive, dev, sp, "heat", occ) * rate(hive, dev)
    deliver = made_h * min(1.0, clamp(_fin(L["flow"], 0.7)) / 0.6)
    hneed = [0.0, 0.0, 0.0]
    for dev, sp, d in tab.heat:
        if dev.get("broken") or _idle_fixture(dev, sp):
            continue
        if _comfort(sp):
            n = len(occ.get(dev["id"]) or ()) if sp["slots"] else (1.0 if running(dev) else 0.0)
        else:
            n = workers(H, hive, dev, sp, "heat", occ)
        hneed[d] += sp["heat"] * n
    tot = sum(hneed)
    return [1.0 if hneed[d] <= 1e-12 else clamp(deliver / tot) for d in range(3)], made_h


def _smooth(x, want, dtc, tau):
    return x + (want - x) * (1.0 - math.exp(-max(0.0, dtc) / tau))


def lines_settle(H, hive, occ, h, now, devs=None, win=None):
    """The lines over h game hours: the instantaneous ones (torque, rhythm, flow, temper, nerve, calm, heat) recomputed
    from who works now and smoothed, the stored ones (sap, pneuma, charge, brine; water in cistern units) integrated -
    closed form for constant flows.  A line no built device makes stays at its founding value; a sabotage's hold keeps
    a line at its floor.  Over the beat being settled (win): the heat line in closed form within the window (its
    target read again whenever someone comes to or goes from a heat maker or consumer, the comfort lamps switched at
    its crossing); what each maker adds to a stored line or the cisterns over the hours each woman worked it and the
    power factor at its clock times (made_over: a woman landing late makes from her ETA, a powered maker idles from
    its deck's crossing into SHED and makes at the bank / 0.6 as a DIM bank falls); the drinking water, each process's
    water and the sap the held use over the hours each woman was where she was (_head_hours, win.occ_hours).  The
    residue of a long beat (plan WP-ECONZ (a), reported): the other instantaneous lines read their targets as the beat
    ends - who works where then, the bands then - and move toward them from the beat's start, so a landing late in a
    120 s beat moves torque, rhythm, flow, nerve or calm up to a tau (20-60 s) early; a transient (the next beat's
    reading is the same at every beat size), and no live kind makes these lines yet (WP-21's).  A maker's per-head
    units (tone, grip) and the rest of its rate (satisfaction, multiplier: as the last settle left them, 2.4.1's
    order - lines before stocks) are read once a beat."""
    eco = hive["eco"]
    L = eco["line"]
    devs = devs if devs is not None else _devs(hive)
    dtc = h * GAME_HOUR
    alarm = clamp(_fin(hive.get("alarm"), 0.0))
    held_off = _shares_held(eco, now)
    tab = _tab(hive)
    makers = {}
    for res, lst in tab.makers.items():                 # (the table's makers of each resource, the broken read now)
        up = [(dev, sp) for dev, sp in lst if not dev.get("broken")]
        if up:
            makers[res] = up

    def out(res):
        tot = 0.0
        for dev, sp in makers.get(res, ()):
            if _off(held_off, dev["id"], res):
                continue
            r = sp["makes"].get(res)
            if isinstance(r, (int, float)):
                tot += _fin(r) * workers(H, hive, dev, sp, res, occ) * rate(hive, dev)
        return tot
    # torque: the Stair's climbers
    if "torque" in makers:
        L["torque"] = round(_smooth(_fin(L["torque"]), clamp(out("torque")), dtc, TAU["torque"]), 6)
    # rhythm: the Lung's pacers (mean of 0.4 + 0.6 nerve x (1 - fear), x min(1, pacers / 4) x sync; floor 0.3)
    pacers = 0.0
    if "rhythm" in makers:
        vals, strikers = [], 0
        for dev, sp in makers["rhythm"]:
            for o in _at_work(occ.get(dev["id"])):
                if not running(dev):
                    continue
                nerve = clamp(_fin(((o["med"] or {}).get("grade") or {}).get("nerve"), 0.5))
                vals.append(0.4 + 0.6 * nerve)
                if o["ah"] and _fin(o["ah"].get("strike"), 0.0) > 0.5:
                    strikers += 1
        pacers = float(len(vals))
        want = 0.3
        if vals:
            sync = 1.0 - 0.6 * strikers / len(vals)
            want = max(0.3, sum(vals) / len(vals) * min(1.0, len(vals) / 4.0) * sync)
        L["rhythm"] = round(_smooth(_fin(L["rhythm"]), want, dtc, TAU["rhythm"]), 6)
    eco["pacers"] = pacers
    # flow and temper: the Inmost Heart
    if "flow" in makers:
        best = None
        for dev, sp in makers["flow"]:
            d = deck_index(dev)
            lst = _at_work(occ.get(dev["id"]))
            if lst and running(dev):
                f = 0.4 + 0.6 * clamp(_fin(L["calm"][d], 0.3))
            else:
                ho = _fin(((dev.get("proc") or {}).get("handover_t")), -1e18)
                f = 0.25 if _fin(now) - ho <= 60.0 else 0.1
            best = f if best is None else max(best, f)
        L["flow"] = round(_smooth(_fin(L["flow"]), best if best is not None else 0.1, dtc, TAU["flow"]), 6)
        L["temper"] = round(_smooth(_fin(L["temper"]), 0.2 + 0.8 * alarm / 2.0, dtc, TAU["temper"]), 6)
    # nerve[d]: the Ganglion's relays (1.0 where none is built, 0.5 where built and none staffed)
    if "nerve" in makers:
        for d in range(3):
            built = [dev for dev, sp in makers["nerve"] if deck_index(dev) == d]
            if not built:
                want = 1.0
            else:
                vals = []
                for dev in built:
                    if _off(held_off, dev["id"], "nerve", d):
                        continue
                    for o in _at_work(occ.get(dev["id"])):
                        if not running(dev):
                            continue
                        ns = clamp(_fin((o["ah"] or {}).get("ns"), 0.0))
                        vals.append(1.0 - ns)
                want = sum(vals) / len(vals) if vals else 0.5
            L["nerve"][d] = round(_smooth(_fin(L["nerve"][d], 1.0), want, dtc, TAU["nerve"]), 6)
    # calm[d]: what the Murmur, the Censers and the Consolers give each deck they reach
    if "calm" in makers:
        want = [0.0, 0.0, 0.0]
        for dev, sp in makers["calm"]:
            if _off(held_off, dev["id"], "calm"):
                continue
            r = sp["makes"].get("calm")
            if not isinstance(r, (int, float)):
                continue
            v = _fin(r) * workers(H, hive, dev, sp, "calm", occ) * rate(hive, dev)
            decks = [int(_fin(x)) - 1 for x in _asked(_kind(dev.get("kind")), "eco_reach", dev, hive, dev) or ()]
            for d in (decks or [deck_index(dev)]):
                if 0 <= d < 3 and not _off(held_off, dev["id"], "calm", d):      # (a cut vein: that deck's share)
                    want[d] += v
        for d in range(3):
            L["calm"][d] = round(_smooth(_fin(L["calm"][d], 0.3), clamp(want[d]), dtc, TAU["calm"]), 6)
    # heat[d] (2.6): made by labour and fevers, delivered by the Heart's flow, shared by need - over the beat by the
    # window (its closed form, the comfort lamps switched at their crossing), else toward the target as it stands
    if win is not None and win.dtc > 0:
        for d in range(3):
            L["heat"][d] = round(clamp(win.heat[d]), 6)
        eco["heat_made"] = round(win.hmade, 6)
    else:
        hwant, made_h = _heat_want(H, hive, occ, now)
        for d in range(3):
            L["heat"][d] = round(_smooth(_fin(L["heat"][d], 0.8), hwant[d], dtc, TAU["heat"]), 6)
        eco["heat_made"] = round(made_h, 6)
    # the stored lines: made - used, closed form (event uses are drawn when they happen: draw_line) - over the beat
    # being settled each maker's make over the hours each woman worked it and the power factor at its clock times
    # (made_over), as the uses are over each woman's hours
    held = (_head_hours(hive, occ, h, win)[0] / h) if h > 0 else sum(len(v) for v in occ.values())
    over = win is not None and win.dtc > 0
    for line in ("sap", "pneuma", "charge", "brine"):
        if line not in makers and not (line == "brine" and _strings(hive)):
            continue
        used = LEAK[line]
        if line == "sap":
            used += SAP_HELD * held + (SAP_ALARM[1] if alarm >= SAP_ALARM[0] else 0.0)
        if line not in makers:
            m_h = 0.0
        elif over:
            m_h = sum(made_over(H, hive, dev, sp, line, occ, h, win) for dev, sp in makers[line]
                      if not _off(held_off, dev["id"], line))
        else:
            m_h = out(line) * h
        L[line] = round(clamp(_fin(L[line], LINE0[line]) + m_h - used * h), 6)
        _stat(eco, "made", line, m_h)
    _water(H, hive, occ, h, now, makers, devs, win)
    _apply_holds(hive, now)


def _water(H, hive, occ, h, now, makers, devs, win=None):
    """The cisterns in units (2.2): the Yoke's beams fill them, drinking draws first and never stops (a debt when dry),
    the processes draw what lies above the 15 % reserve in their order (the vines stop first).  Closed form.  win: the
    ledger's window - the beams' inflow over the hours each was worked and the power factor at its clock times
    (made_over), the drinking and each process's water over the hours each woman was where she was (_head_hours,
    win.occ_hours)."""
    eco = hive["eco"]
    if "water" not in makers:
        return
    cap = cap_of(hive, "water")
    u = _fin(eco.get("water_u"), WATER_U0)
    inflow = 0.0
    over = win is not None and win.dtc > 0
    for dev, sp in makers["water"]:
        r = sp["makes"].get("water")
        if over:
            inflow += made_over(H, hive, dev, sp, "water", occ, h, win)      # (over the hours each beam was worked)
        elif isinstance(r, (int, float)):
            inflow += _fin(r) * workers(H, hive, dev, sp, "water", occ) * rate(hive, dev) * h
    held_h, fed_h, loose_h = _head_hours(hive, occ, h, win)
    drink = DRINK[0] * held_h + DRINK[1] * loose_h
    wants = []
    for dev, sp in _tab(hive).water:
        r = sp["eats"].get("water")
        if dev.get("broken") or not isinstance(r, (int, float)) or r <= 0:
            continue
        n = workers(H, hive, dev, sp, "water", occ)
        q = _fin(r) * n * h
        if win is not None and sp["slots"] and win.flowed(dev["id"]):
            n_end = len(occ.get(dev["id"]) or ())
            q = _fin(r) * (n / n_end if n_end else 1.0) * win.occ_hours(dev["id"], n_end, win._work_flows(dev["id"]))
        if q > 0:
            kind = dev.get("kind")
            pri = WATER_ORDER.index(kind) if kind in WATER_ORDER else len(WATER_ORDER)
            wants.append((-pri, str(dev["id"]), dev, q))
    wants.sort(key=lambda x: (x[0], x[1]))
    free = max(0.0, u + inflow - drink - WATER_RESERVE * cap)
    served = 0.0
    for _, _, dev, q in wants:
        g = min(q, free)
        free -= g
        served += g
        dev.setdefault("sat", {})["water"] = round(g / q, 4) if q > 0 else 1.0
    u2 = u + inflow - drink - served
    if u2 < 0:
        _book_debt(hive, "water", -u2, now)
        u2 = 0.0
    if u2 > cap:
        _stat(eco, "spill", "water", u2 - cap)
        u2 = cap
    _stat(eco, "made", "water", inflow)
    _stat(eco, "used", "water", drink + served)
    eco["water_u"] = round(u2, 6)
    eco["line"]["water"] = round(clamp(u2 / cap) if cap > 0 else 0.0, 6)


def _live_holds(eco, now):
    return [x for x in eco["hold"] if isinstance(x, dict) and (x.get("until") is None or _fin(now) < _fin(x["until"]))]


def _shares_held(eco, now):
    """{(device id, line): {deck or None}} - the devices' own shares a sabotage holds off (line_zero @dev: the whole
    share; @deck: the share it gives one deck, a cut vein), until a Wright's service (mend) or their hours."""
    out = {}
    for x in _live_holds(eco, now):
        if x.get("dev"):
            d = x.get("deck")
            out.setdefault((x["dev"], x.get("line")), set()).add(d if isinstance(d, int) and 0 <= d < 3 else None)
    return out


def _off(held, dev_id, line, d=None):
    """Is dev's share of line held off (on deck d for a per-reach line: calm, nerve)?"""
    s = held.get((dev_id, line))
    if not s:
        return False
    if None in s or line not in ("calm", "nerve"):       # (the whole share; a line that reaches no deck by itself)
        return True
    return d is not None and d in s


def _water_floor(hive, floor):
    """A water hold's floor in cistern units: never under the drinking reserve (CONTROLS 3.5: nothing sabotages the
    cisterns' reserve; 2.10: drinking never stops)."""
    return max(_fin(floor, 0.0), WATER_RESERVE) * cap_of(hive, "water")


def _apply_holds(hive, now):
    """A sabotage's line holds (line_zero, nerve_zero): the line no higher than its floor while the hold lasts - the
    cisterns never under their drinking reserve; a bled pawl keeps its tier's mainspring (the device's st.w) down.  A
    device's own share (@dev, @deck) is left out of the sums in lines_settle instead."""
    eco = hive["eco"]
    L = eco["line"]
    keep = _live_holds(eco, now)
    devices = hive.get("devices") or {}
    for x in keep:
        line, floor = x.get("line"), _fin(x.get("floor"), 0.0)
        if line == "mainspring":
            dv = devices.get(x.get("dev") or x.get("src"))
            if isinstance(dv, dict):
                st = dv.setdefault("st", {})
                st["w"] = round(min(_fin(st.get("w"), 0.0), floor), 6)
            continue
        if x.get("dev"):
            continue                                # (a device's own share: left out of the sum in lines_settle)
        if line in DECKED:
            ds = [x["deck"]] if isinstance(x.get("deck"), int) and 0 <= x["deck"] < 3 else [0, 1, 2]
            for d in ds:
                L[line][d] = round(min(_fin(L[line][d]), floor), 6)
        elif line == "water":
            cap = cap_of(hive, "water")
            low = _water_floor(hive, floor)
            eco["water_u"] = round(min(_fin(eco.get("water_u")), low), 6)
            L["water"] = round(min(_fin(L["water"]), low / cap if cap > 0 else 0.0), 6)
        elif line in L:
            L[line] = round(min(_fin(L[line]), floor), 6)
    eco["hold"] = keep


# ====================================================================== stocks: demand and rationing (2.4.1, 2.10)
def _demand(H, hive, occ, h, devs, win=None):
    """res -> [care, other, [(dev, q, care?)]] over h game hours at full satisfaction.  With the ledger's window (win)
    each device's quantity is over the hours it worked within the beat being settled (plan WP-ECONZ (a)): its
    occupant-hours (a woman who came in late counts from her ETA, one let go early until then) and, for a powered kind,
    only while its deck let it work (win.busy_hours: power_factor's rule - a dark deck, SHED for a shed <= 2 kind - at
    its clock times), at the per-head rate read as the beat ends (tone, grip, failing).  Without it: the beat's end for
    all of it."""
    out = {}

    def add(res, q, care, dev=None):
        if q <= 0:
            return
        e = out.setdefault(res, [0.0, 0.0, []])
        e[0 if care else 1] += q
        if dev is not None:
            e[2].append((dev, q, care))
    held_h, fed_h, loose_h = _head_hours(hive, occ, h, win)
    add("gel", GEL_FED * fed_h, True)
    tab = _tab(hive)
    if _modelled(hive, "haem"):                           # perfusion: the flesh devices and the vines drink haem
        for dev, sp in tab.perfd:
            if not dev.get("broken"):
                if sp["slots"]:
                    n_end = len(occ.get(dev["id"]) or ())
                    hrs = win.occ_hours(dev["id"], n_end) if win is not None else n_end * h
                else:
                    hrs = (1.0 if running(dev) else 0.0) * h
                add("haem", PERFUSE * hrs, False)
    for dev, sp in tab.eat:                               # (the devices that eat a stock: the table's list)
        if dev.get("broken") or (not dev.get("pend") and _idle_fixture(dev, sp)):
            continue
        idles = powered(sp) and not sp["care"]
        idle = idles and power_factor(hive, dev, sp) <= 0.0
        pend = dev.get("pend") if isinstance(dev.get("pend"), dict) else {}
        n_end = len(occ.get(dev["id"]) or ()) if sp["slots"] else 1.0
        busy = None
        for res, r in sp["eats"].items():
            if res not in K.STOCKS or res in SELF_DRAWN or res == "water":
                continue
            if res in pend:
                q = _fin(pend[res]) * h
            else:
                if not isinstance(r, (int, float)) or r <= 0:
                    continue
                n = workers(H, hive, dev, sp, res, occ)
                if sp["care"]:
                    n = n_end
                if win is None:
                    if idle:
                        continue
                    q = _fin(r) * n * h
                else:
                    if busy is None:
                        es = eff_shed(hive, sp)
                        busy = win.busy_hours(dev["id"], deck_index(dev), n_end, es is not None and es <= 2, idles)
                    if n_end > 0:
                        per = n / n_end
                    elif busy <= 0 or sp["care"] or not sp["slots"]:
                        per = 1.0
                    else:                               # (emptied within the beat: her units as it began)
                        per = _per_head(H, hive, dev, sp, res, occ, win)[0]
                    q = _fin(r) * per * busy
            add(res, q, bool(sp["care"]) or res in CARE_RES.get(dev.get("kind"), ()), dev)
    return out


def stocks_settle(H, hive, occ, h, now, devs, win=None):
    """Ration each short stock (2.4.1 step 3): care first and in full (a debt for what the bank lacks), the rest shared
    in proportion; non-care draws of lumen stop at the care reserve (D3).  Writes eco["share"] and each device's sat.
    win: the ledger's window - the demand over the hours each device worked within the beat (_demand)."""
    eco = hive["eco"]
    dem = _demand(H, hive, occ, h, devs, win)
    share = {}
    reserve = care_reserve(hive)
    for res, (care, other, per) in dem.items():
        have = stock_of(hive, res)
        c = min(have, care)
        if care > have + 1e-12:
            _book_debt(hive, res, care - have, now)
        left = have - c
        if res == "lumen":
            left = max(0.0, left - reserve)
        s = 1.0 if other <= 1e-12 else clamp(left / other)
        _take(hive, res, c + s * other)
        share[res] = round(s, 4)
    eco["share"] = share
    for dev, sp in devs:
        if not sp["eats"]:
            if dev.get("sat"):
                dev["sat"] = {}                         # (eats nothing: no satisfaction to keep)
            continue
        sat = dev.get("sat") if isinstance(dev.get("sat"), dict) else {}
        new = {}
        for res, r in sp["eats"].items():
            if res in K.STOCKS and res not in SELF_DRAWN:
                new[res] = 1.0 if (sp["care"] or res in CARE_RES.get(dev.get("kind"), ())) else share.get(res, 1.0)
            elif res == "water":
                new[res] = sat.get("water", 1.0)
            elif res in INSTANT:                        # (a line read as a threshold: torque >= 0.3 ...)
                lv = level(hive, res, dev)
                new[res] = 1.0 if (not isinstance(r, (int, float)) or r <= 0 or lv >= r) else 0.0
        dev["sat"] = new


def _adapt(H, hive, occ, h, devs, win=None):
    """The v2 makes no v1 code makes yet (the vine's gel, the cradle's resin - kindspec.field), put by the settle until
    the kind's module declares eco_puts (its own work() puts them then).  The vines' refill x (1 + 0.12 a pacer).  Over
    the beat being settled each place makes for the hours each woman was there and its deck's power (the cradle: its
    care fed) at its clock times (made_over), a kind that names heat by its deck's heat over the beat (_mult_over)."""
    eco = hive["eco"]
    over = {}
    for dev, sp in devs:
        res_list = V1_ADAPT.get(dev.get("kind"))
        if not res_list or dev.get("broken"):
            continue
        k = _kind(dev.get("kind"))
        if k is not None and getattr(k, "eco_puts", None) is not None:
            continue
        for res in res_list:
            if win is not None and win.dtc > 0:
                mx = None
                if "heat" in sp["mult"]:                # (the halls' heat over the beat, not as it ends: one answer a
                    key = (dev.get("kind"), dev.get("deck"), bool(dev.get("fault")))        # kind and deck)
                    mx = over.get(key)
                    if mx is None:
                        mx = over[key] = _mult_over(hive, dev, sp, occ, win)
                q = made_over(H, hive, dev, sp, res, occ, h, win, mx)    # (each woman's hours, the care fed at its times)
            else:
                q = made(H, hive, dev, res, h, occ)
            if res == "gel" and dev.get("kind") == "vine":
                q *= 1.0 + min(1.0, 0.12 * _fin(eco.get("pacers"), 0.0))
            if q > 0:
                put(hive, res, q, dev)


# ====================================================================== the settle (2.4.1)
def settle(H, hive, dtc, now, beat=None):
    """One beat of a v2 hive's ledger (dtc clock seconds, at most a game day): tags expired and refreshed, power over the
    beat being settled in closed form within it (power_settle: its events at their clock times - background.ready's
    record `beat` gives who landed where and when; with "turns" in it the window also takes the power makers' and the
    cells' makers' turns at their times), lines (the heat from the window), stocks rationed with care first - each
    device's demand, the gel and the drinking water over the hours each woman was where she was and, for a powered
    kind, while its deck let it work (the window's flows and band timeline) -, the stored lines' and the cisterns'
    makes over each woman's hours and the power factor at its clock times (made_over), each device's satisfaction and
    multiplier for rate(), the makes no v1 code makes likewise, the dark decks counted, the fallback flags published.
    Returns a summary ("out": {nid: clock time} of the women a release, a turn or their session's bound let out of a
    device within the beat; "own": {nid: game hours of drift still due} of the women who changed places within it).
    A v1 hive: nothing (None)."""
    if not isinstance(hive, dict) or hive.get("gen") != 2:
        return None
    eco = ensure(hive)
    dtc = clamp(_fin(dtc), 0.0, GAME_DAY)
    h = dtc / GAME_HOUR
    now = _fin(now, _fin(eco.get("t"), 0.0))
    with scope(hive) as sc:
        occ = occupancy(H, hive, now, dtc)
        devs = _devs(hive)
        try:
            return _settle(H, hive, eco, occ, devs, sc, h, now, beat)
        finally:
            sc.perf = None


def _settle(H, hive, eco, occ, devs, sc, h, now, beat=None):
    _refresh_tags(hive, now, h)
    win = power_settle(H, hive, occ, h, now, devs, beat)
    if win.out or win.moved or win.land or win.flows:
        occ = occupancy(H, hive, now, h * GAME_HOUR)    # (who is where as the window ends: it let women go, moved them,
                                                        #  landed them, or a turn took one in - its own copy is its own)
    lines_settle(H, hive, occ, h, now, devs, win)
    stocks_settle(H, hive, occ, h, now, devs, win)
    sc.perf = None
    sc.perf = _perfusion(hive, occ)                     # (read once, after the rationing: step 4's multipliers)
    same = {}                                           # (kind, deck) -> the factors' product (mult(), once)
    for dev, sp, d in _tab(hive).ent:
        if sp["mult"]:
            if "upgrade" in sp["mult"]:
                m = _mult_raw(hive, dev, sp, occ, d)
            else:
                key = (dev.get("kind"), d)
                m = same.get(key)
                if m is None:
                    m = same[key] = _mult_raw(hive, dev, sp, occ, d)
        elif not dev.get("fault"):
            if dev.get("mx") != 1.0:
                dev["mx"] = 1.0                         # (names no factor and no fault: 1.0, mult()'s answer)
            continue
        else:
            m = 1.0
        dev["mx"] = round(clamp(m * (0.5 if dev.get("fault") else 1.0), 0.6, 1.4), 4)
    sc.perf = None
    _adapt(H, hive, occ, h, devs, win)
    for res, cap in _caps(hive).items():                # (2.4.1 step 5: anything over its cap is spilled - counted)
        over = stock_of(hive, res) - cap
        if over > 1e-9 and res not in ("lumen", "water"):
            eco["stock"][res] = round(cap, 6)
            _stat(eco, "spill", res, over)
        elif over > 1e-9 and res == "lumen":
            _set_lumen(hive, cap)
            _stat(eco, "spill", res, over)
    pw = eco["power"]
    dec = eco["decline"]
    for d in range(3):
        dec["dark_t"][d] = round(dec["dark_t"][d] + win.dark_h[d], 4) if pw["failed"][d] else 0.0
    eco["fb"] = _fallbacks(hive, now)
    eco["t"] = round(now, 1)
    return {"h": h, "bank": list(pw["bank"]), "band": list(pw["band"]), "gen": pw["gen"], "debt": dict(eco["debt"]),
            "out": dict(win.out), "own": win.own_hours()}


# ====================================================================== reading: lines, the need vector, the view
def level(hive, line, dev=None):
    """A line, 0..1: a hive line, or a per-deck one (heat, nerve, calm) at dev's deck (deck 1 without dev).  A v1 hive
    reads its founding values (its power: hive["power"])."""
    if line == "power":
        return power_at(hive, dev or {})
    if not is_v2(hive):
        v = LINE0.get(line, 0.0)
        return v[0] if isinstance(v, list) else v
    v = hive["eco"]["line"].get(line, LINE0.get(line, 0.0))
    if isinstance(v, list):
        return clamp(_fin(v[deck_index(dev or {})], 0.0))
    return clamp(_fin(v, 0.0))


def _targets(hive, occ):
    """The stocks' targets T (2.2), from what the hive holds now."""
    devs = _devs(hive)
    faults = sum(1 for dev, sp in devs if dev.get("fault"))
    broken = sum(1 for dev, sp in devs if dev.get("broken"))
    queued = len(hive["eco"]["growth"].get("queue") or ())
    flesh = sum(len(occ.get(dev["id"]) or ()) for dev, sp in devs if "perfusion" in sp["mult"] and sp["slots"])
    vines = sum(1 for dev, sp in devs if dev.get("kind") == "vine")
    crowned = sum(dev.get("slots", 1) for dev, sp in devs if sp["crowned"])
    use = {}
    for dev, sp in devs:
        for res, r in sp["eats"].items():
            if isinstance(r, (int, float)) and r > 0:
                n = sp["slots"] or 1
                use[res] = use.get(res, 0.0) + _fin(r) * n
    t = {"haem": 0.25 * (flesh + vines) * 2.0 + 4.0, "clotsilk": 2.0 * faults + 3.0 * broken + 4.0,
         "ichor": 100.0 + 60.0 * sum(1 for d, s in devs if d.get("kind") == "bloom")
         + 20.0 * sum(1 for d, s in devs if d.get("kind") == "spinneret"),
         "serum": 4.0, "towndust": 1.0, "bloom": 3.0 * queued + broken, "salt": use.get("salt", 0.0) * 48.0 + 4.0,
         "resin": use.get("resin", 0.0) * 48.0 + 2.0, "designs": 1.0 if queued else 0.0,
         "gel": (GEL_FED * sum(len(v) for v in occ.values()) + use.get("gel", 0.0)) * 24.0,
         "plates": 6.0 + faults + 6.0 * queued, "silk": 2.0 + 3.0 * max(0, crowned - stock_of(hive, "crowns")),
         "lumen": 24.0, "crowns": crowned + 2.0, "gems": 4.0, "geodes": 2.0}
    return t


def needs(H, hive):
    """The Cantor's need vector (5.2), each 0..1, for what the hive makes (a resource no built device makes needs
    nothing the allocator could staff): stocks against their targets (a debt -> 1.0, 90 % of the cap -> 0), power per
    deck and its anticipation, the lines, heat and nerve per deck, reach.  {} for a v1 hive."""
    if not is_v2(hive):
        return {}
    eco = hive["eco"]
    L = eco["line"]
    pw = eco["power"]
    occ = occupancy(H, hive)
    out = {}
    tg = _targets(hive, occ)
    cp = caps(hive)
    pipe = _pipe(hive)
    for res in eco["debt"]:
        if _fin(eco["debt"][res], 0.0) > 0:
            out[res] = 1.0                  # (a debt: the need 1.0 while it stands, made here or not - 2.10)
    for res, T in tg.items():
        if res in out or (res != "lumen" and not _modelled(hive, res)):
            continue
        s = stock_of(hive, res)
        if res in cp and s >= 0.9 * cp[res]:
            out[res] = 0.0
            continue
        out[res] = round(clamp((T - (s + 0.8 * pipe.get(res, 0.0))) / T) if T > 0 else 0.0, 4)
    lumen = lumen_total(hive)
    p = max(clamp((0.75 - _fin(b)) / 0.75) for b in pw["bank"])
    need_pu = sum(pw["need"])
    if need_pu > 0:
        ant = clamp((need_pu - _fin(pw["gen"])) / need_pu) * (0.35 + 0.65 * clamp((24.0 - lumen) / 24.0))
        p = max(p, ant)
    if any(pw["rel_t"][d] is not None and _fin(eco.get("t")) - _fin(pw["rel_t"][d]) < GAME_HOUR for d in range(3)):
        p = 1.0                                         # (a brown-out release this game hour: the wheel and the String)
    out["power"] = round(p, 4)
    hour = (_fin(eco.get("t")) / GAME_HOUR + DAY0_H) % 24.0            # (the clock's hour of the day)
    if _modelled(hive, "torque"):
        tq = clamp((0.5 - L["torque"]) / 0.5)
        out["torque"] = round(tq if 6.0 <= hour < 22.0 else 0.2 * tq, 4)
    if _modelled(hive, "sap"):
        T = 0.8 if _fin(hive.get("alarm"), 0.0) >= 0.4 else 0.6
        out["sap"] = round(clamp((T - L["sap"]) / T), 4)
    if _modelled(hive, "water"):
        w = clamp((0.55 - L["water"]) / 0.4)
        out["water"] = round(clamp(2.0 * w) if L["water"] < 0.25 else w, 4)
        if _fin(eco["debt"].get("water"), 0.0) > 0:
            out["water"] = 1.0
    if _modelled(hive, "pneuma"):
        out["pneuma"] = round(clamp((0.6 - L["pneuma"]) / 0.5), 4)
    if _modelled(hive, "rhythm"):
        out["rhythm"] = round(clamp((0.65 - L["rhythm"]) / 0.35), 4)
    if _modelled(hive, "flow"):
        empty = all(not any(dev.get("occ") or ()) for dev in (hive.get("devices") or {}).values()
                    if "flow" in (row(dev.get("kind")) or {}).get("makes", {}))
        out["flow"] = 1.0 if empty else round(clamp((0.7 - L["flow"]) / 0.5), 4)
    if _modelled(hive, "charge"):
        dark = any(_fin(b) < 0.15 for b in pw["bank"])
        T = 1.0 if dark else 0.4
        out["charge"] = round(clamp((T - L["charge"]) / T) * (1.0 if dark else 0.4), 4)
    for d in range(3):
        out["heat:%d" % (d + 1)] = round(clamp((0.8 - L["heat"][d]) / 0.8), 4)
        crowned_on_d = any(sp["crowned"] and deck_index(dev) == d and any(dev.get("occ") or ())
                           for dev, sp in _devs(hive))
        out["nerve:%d" % (d + 1)] = round(clamp((0.7 - L["nerve"][d]) / 0.7), 4) if crowned_on_d else 0.0
    out["reach"] = round(clamp((0.7 - _fin(hive.get("reach"), 0.5)) / 0.7), 4)
    return out


def _pipe(hive):
    """Goods on their way to the bank ({res: units}, the need vector's 0.8 x pipe): every device's tray, and the goods
    riding the belts, waiting in the gullets and flying in the capsules (logistics.pipeline - WP-15's hand-off)."""
    pipe = {}
    for dev in (hive.get("devices") or {}).values():
        for res, n in (dev.get("tray") or {}).items():
            pipe[res] = pipe.get(res, 0.0) + _fin(n)
    try:
        from . import logistics as LG
        rides = getattr(LG, "RIDES", ())
        for res, n in LG.pipeline(hive).items():
            if res in rides:
                n -= sum(_fin((dev.get("tray") or {}).get(res)) for dev in (hive.get("devices") or {}).values())
            if n > 1e-9:
                pipe[res] = pipe.get(res, 0.0) + n          # (the belts', the gullets' and the capsules' goods)
    except Exception:
        errors.note(("hollow-pipe", hive.get("id")), "[hollow] the goods in transit could not be read")
    return pipe


def view(hive):
    """Everything a panel, the map or the levels message shows of the ledger (2.9).  {} for a v1 hive."""
    if not is_v2(hive):
        return {}
    eco = hive["eco"]
    pw = eco["power"]
    L = eco["line"]
    cp = caps(hive)
    stock = {k: round(_fin(v), 3) for k, v in eco["stock"].items()}
    stock["lumen"] = round(lumen_total(hive), 3)
    res = {r: round(reserve_of(hive, r), 3) for r in ("lumen", "water", "gel", "salt", "haem")}
    above = {r: (stock_of(hive, r) > res[r] + 1e-9 and _fin(eco["debt"].get(r), 0.0) <= 0) for r in res}
    return {
        "gen": 2, "power": hive.get("power"), "bank": [round(_fin(b), 4) for b in pw["bank"]], "band": list(pw["band"]),
        "failed": list(pw["failed"]), "need": list(pw["need"]), "supply": pw.get("supply", 0.0), "made": pw["gen"],
        "line": {k: ([round(_fin(x), 4) for x in v] if isinstance(v, list) else round(_fin(v), 4))
                 for k, v in L.items()},
        "water_u": round(_fin(eco["water_u"]), 3), "water_cap": cp.get("water"),
        "stock": stock, "cap": {k: round(v, 3) for k, v in cp.items()}, "debt": dict(eco["debt"]),
        "reserve": res, "above": above, "fb": dict(eco["fb"]),
        "tags": {k: dict(v, of=[dict(e) for e in _entries(v)]) for k, v in eco["sab"].items() if isinstance(v, dict)},
        "share": dict(eco.get("share") or {}),
    }


def _q(v, step=0.05):
    return round(round(clamp(_fin(v)) / step) * step, 2)


def levels_msg(hive):
    """The browser's hive-wide values (integration P-2): {t: 'hollow', kind: 'levels', hive, pw, band, tq, sap, water,
    pneuma, haem, gel, serum, resin, belt} - 0..1 quantised to 0.05 (haem, gel, serum, resin as stock / cap); belt: the
    belts' speed in blocks a second (logistics.belt_speed, quantised to 0.05: the line shaft's torque with the Lung's
    rhythm, 0 when they stand under torque 0.3 - what the browser cannot work out from tq alone).  None for a v1 hive
    (no message: today's behaviour)."""
    if not is_v2(hive):
        return None
    eco = hive["eco"]
    L = eco["line"]
    cp = _caps(hive)

    def frac(res):
        c = cp.get(res, 0.0)
        return _q(stock_of(hive, res) / c) if c > 0 else 0.0
    try:
        from . import logistics as LG
        belt = round(round(max(0.0, _fin(LG.belt_speed(hive))) / 0.05) * 0.05, 2)
    except Exception:
        belt = 0.0
    return {"t": "hollow", "kind": "levels", "hive": hive.get("id"),
            "pw": [_q(b) for b in eco["power"]["bank"]], "band": list(eco["power"]["band"]),
            "tq": _q(L["torque"]), "sap": _q(L["sap"]), "water": _q(L["water"]), "pneuma": _q(L["pneuma"]),
            "haem": frac("haem"), "gel": frac("gel"), "serum": frac("serum"), "resin": frac("resin"), "belt": belt}


# ====================================================================== the dark decks (audit D3)
def _ward_kinds():
    """Every kind a dark deck's woman may be moved to: the wards proper (the stores, kindspec.store_kinds: the berth,
    the Shelf Ward) and the recovery kinds (recovery_for) - those only for a woman who needs one or is in one already
    (_dest_kinds)."""
    out = list(K.store_kinds(2))
    for k in K.recovery_for(None, 2):
        if k not in out:
            out.append(k)
    return tuple(out)


def _dest_kinds(here, failing):
    """Where one woman of a dark deck goes, best first (audit D3; ECONOMY 3.4: "the other decks' wards"): a failing
    woman to the recovery kinds treating what fails her; then the kind she is in, when it is a ward or a recovery kind
    (a berth to a berth, a cradle to a cradle); then the wards proper (the stores).  Never a recovery kind she neither
    needs nor is in: a Hush Cradle's hush is no place to wait out the dark, and the recovery places are kept for those
    who need them (8.4)."""
    out = []
    if failing:
        out += list(K.recovery_for(failing if failing in K.VITALS else None, 2))
    stores = K.store_kinds(2)
    if here is not None and (here in stores or here in K.recovery_for(None, 2)) and here not in out:
        out.append(here)
    for k in stores:
        if k not in out:
            out.append(k)
    return out


def deck_of_pos(hive, pos):
    """0..2 for a position inside the hive (from the plan's deck bands, local y = world y - hive y), None above the
    decks or without them."""
    decks = (hive.get("eco") or {}).get("decks") or ()
    try:
        ly = float(pos[1]) - float(hive.get("y", 0))
    except (TypeError, ValueError, IndexError):
        return None
    for dk in decks:
        lo, hi = dk["band"]
        if lo <= ly <= hi + 1:
            return int(dk["id"]) - 1
    return None


def _free_places(hive, failed, wards):
    """{kind: [[device, [free slots]]]} - the ward and recovery places on lit decks a dark deck's woman may take: up,
    usable, the slot empty and kept for nobody's pending move (background's reservations)."""
    free = {}
    for dev, sp in _devs(hive):
        d = deck_index(dev)
        if failed[d] or dev.get("broken") or dev.get("kind") not in wards or not usable(dev):
            continue
        res = dev.get("res") if isinstance(dev.get("res"), list) else ()
        slots = [i for i, o in enumerate(dev.get("occ") or ()) if not o and not (i < len(res) and res[i])]
        if slots:
            free.setdefault(dev["kind"], []).append([dev, slots])
    return free


def _put_at(H, hive, nid, dev, slot, t, t0=None):
    """Her move out of the world at clock time t, both places worked to it (background.put_at)."""
    try:
        from . import background as BG
        return BG.put_at(H, hive, nid, dev, slot, t, by=hive.get("cantor"), how="keeper", t0=t0)
    except Exception:
        errors.report("the Hollow (economy): a dark deck's move", who=nid)
        return "error"


def _dark_pass(H, hive, t, decks, fed, failed, t0=None, went=None, flows=None, cold=None):
    """The women of the dark decks `decks` (0..2) moved off them at clock time t (audit D3: within 1 gh of the deck
    going dark at every beat size - the settle's window runs this DARK_GRACE_H after it went dark, at that time).  Each
    goes to a free place on a lit deck by _dest_kinds - a failing woman to recovery, anyone else to the kind she is in
    (a berth to a berth) or a ward (a store), never a recovery kind she does not need - out of the world at once, both
    places worked to t (background.put_at, as a landing's are), in the world by a Keeper's order (prio 3, why "dark").
    The failing go first, then those held in a device, the care kinds' last.  With no place free: a woman loose or
    penned there goes to a pen on a lit deck (in the world a Keeper's order to it: _pen_order); one held in a device
    keeps her place while its deck's care is fed (warm on the reserve) until one frees - but once the reserve is spent
    (fed[d] False) a woman in a care kind, or in a comfort kind while the deck is cold (cold[d]: its heat under
    COMFORT_HEAT - the Shelf Ward's springs hold her without power, its lamps were her warmth), is let out of the cold
    device (_cold_out): out of the world to a pen on a lit deck (the emptiest lit pen even past its room: warmth, never
    the cold - plan WP-ECONZ (c), no woman stays in an unpowered care or comfort device on a dark deck), in the world
    set down with a Keeper's order to a lit pen; the loose and penned there go to a lit pen past its room too (a dark
    hall is cold).  The walkers of a kind that makes power keep their place unless failing: the wheel needs no power
    and its climb is the deck's way back (2.5).  went(nid, dev, to, t): told of each woman moved out of the world (dev
    None: from a pen or loose; to None: let out of dev - the window's _went); flows: [(t, device id, kind, +1/-1)] who came and went (the window's occupant-hours); cold: each deck's
    halls under COMFORT_HEAT (None: every deck's).  Returns how many were moved, ordered or let out."""
    if not is_v2(hive) or H is None or getattr(H, "devices", None) is None or not decks:
        return 0
    mgr = H.s.npcs
    dark = set(decks)
    all_dark = [d for d in range(3) if failed[d]]
    wards = _ward_kinds()
    orders = hive.get("orders")
    if not isinstance(orders, list):
        orders = hive["orders"] = []
    ordered = {o.get("id") for o in orders if isinstance(o, dict)}
    moved = 0
    free = _free_places(hive, failed, wards)
    who = []
    for dev, sp in _devs(hive):
        if deck_index(dev) not in dark:
            continue
        maker = isinstance(sp["makes"].get("power"), (int, float))
        for slot, nid in enumerate(dev.get("occ") or ()):
            if nid and not (maker and not (mgr.index.get(nid) or {}).get("failing")):
                who.append((nid, dev, sp))
    penned = set()
    for pen in hive.get("pens") or ():
        if not isinstance(pen, dict):
            continue
        try:
            pd = int(pen.get("deck", 1)) - 1
        except (TypeError, ValueError):
            pd = 0
        penned.update(pen.get("occ") or ())
        if pd in dark:
            for nid in list(pen.get("occ") or ()):
                who.append((nid, None, None))
    for nid in hive.get("captives") or ():              # (and the women the dark let go, set down on it)
        sm = mgr.index.get(nid) or {}
        if nid in penned or (sm.get("taken") or {}).get("stage") != "loose" or not sm.get("alive", True):
            continue
        n = mgr.active.get(nid)
        if deck_of_pos(hive, n.pos if n is not None else sm.get("pos")) in dark:
            who.append((nid, None, None))

    def first(e):
        i, (nid, dev, sp) = e
        return (0 if (mgr.index.get(nid) or {}).get("failing") else 1, 0 if dev is not None else 1,
                1 if (sp or {}).get("care") else 0, i)
    who = [w for _, w in sorted(enumerate(who), key=first)]
    for nid, dev, sp in who:
        if nid in ordered:
            continue
        sm = mgr.index.get(nid) or {}
        want = _dest_kinds(dev.get("kind") if dev is not None else None, sm.get("failing"))
        dest = None
        for kind in want:
            for ent in free.get(kind, ()):
                if ent[1]:
                    dest = ent
                    break
            if dest is not None:
                break
        if dest is None:
            if dev is not None:
                d0 = deck_index(dev)
                if fed[d0] or not (sp.get("care") or (_comfort(sp) and (cold is None or cold[d0]))):
                    continue                            # (warm on the reserve, or a kind that keeps her: until one frees)
                # the reserve spent: out of the cold care or comfort device - to a lit pen, else set down beside it
                if nid in mgr.active:
                    if _cold_out(H, hive, dev, nid, t, failed):
                        ordered.add(nid)
                        moved += 1
                    continue
                _work_to(H, hive, dev, t, t0)
                if not _cold_out(H, hive, dev, nid, t, failed):
                    continue
                if went is not None:
                    went(nid, dev, None, t)
                if flows is not None:
                    flows.append((t, dev.get("id"), dev.get("kind"), -1))
                moved += 1
                pen = _lit_pen(hive, all_dark, full_ok=True)
                if pen is not None:
                    H.pen_put_record(hive, pen, nid)
                continue
            if nid in mgr.active:                       # (in the world: a Keeper's order to a lit pen)
                if _pen_order(hive, nid, t, all_dark) is not None:
                    ordered.add(nid)
                    moved += 1
                continue
            pen = _lit_pen(hive, all_dark, full_ok=True)       # (a dark hall is cold: a lit pen, crowded or not)
            was = [p for p in hive.get("pens") or () if isinstance(p, dict) and nid in (p.get("occ") or ())]
            if pen is not None and H.pen_put_record(hive, pen, nid):
                for p in was:
                    if p is not pen and nid in p["occ"]:
                        p["occ"].remove(nid)
                moved += 1
            continue
        to, slots = dest
        slot = slots[0]
        if nid in mgr.active:
            orders.append({"id": nid, "to": to["id"], "why": "dark", "t": round(_fin(t), 1), "prio": 3})
            ordered.add(nid)
            slots.pop(0)
            moved += 1
            continue
        if _put_at(H, hive, nid, to, slot, t, t0) is None:
            if dev is None:
                _out_of_pen(hive, nid)
            elif flows is not None:
                flows.append((t, dev.get("id"), dev.get("kind"), -1))
            if flows is not None:
                flows.append((t, to.get("id"), to.get("kind"), 1))
            if went is not None:
                went(nid, dev, to, t)
            slots.pop(0)
            moved += 1
    if moved:
        _log(H, hive, "%d of the dark deck's people were moved to the lit decks of %s." % (moved,
                                                                                         hive.get("name", "the hive")))
    return moved


def dark_moves(H, hive, now):
    """A deck dark DARK_GRACE_H or longer (audit D3: all within 1 gh): its women moved off it at `now` (_dark_pass) -
    what the settle's window has not moved at its own clock times yet (a woman set down there since, one the hive put
    back there).  Returns how many were moved, ordered or let out."""
    if not is_v2(hive) or H is None or getattr(H, "devices", None) is None:
        return 0
    pw = hive["eco"]["power"]
    now = _fin(now)
    failed = [bool(x) for x in pw["failed"]]
    decks = [d for d in range(3)
             if failed[d] and now - _fin(pw["fail_t"][d], now) >= DARK_GRACE_H * GAME_HOUR - T_EPS]
    if not decks:
        return 0
    cells = lumen_total(hive)
    fed = [cells > 1e-9 or _fin(pw["care"][d], 0.0) <= 1e-12 for d in range(3)]
    heat = hive["eco"]["line"]["heat"]
    cold = [_fin(heat[d], 0.8) < COMFORT_HEAT for d in range(3)]
    return _dark_pass(H, hive, now, decks, fed, failed, cold=cold)


def _cold_out(H, hive, dev, nid, t, failed):
    """One woman out of a cold place on a dark deck past the care reserve - a care kind's, or a comfort kind's whose
    warmth was the lamps the cells ran (plan WP-ECONZ (c); audit D3): in the world set down beside it ("power") with a
    Keeper's order to the emptiest lit pen (_pen_order); out of the world her record let out beside it (release_record:
    the dark decks' pass takes her on to a ward or a lit pen).  The caller works the device up to t first.  True when
    she is out of the device."""
    mgr = H.s.npcs
    if nid in mgr.active:
        H.devices.release(mgr.active[nid], "power")
        if nid not in (dev.get("occ") or ()):
            _pen_order(hive, nid, t, [d for d in range(3) if failed[d]])
    else:
        H.devices.release_record(nid, "power")
    return nid not in (dev.get("occ") or ())


def _pen_order(hive, nid, t, dark):
    """A Keeper's order to the emptiest lit pen (even past its room) for a woman in the world loose, penned or set down on
    a dark deck (audit D3: warmth, never the cold): {id, to: "pen:<id>", why "dark", prio 3}, replacing a lower-prio
    order for her (5.8), never one of hers at prio 3 (a failing woman's to recovery).  None when there is no lit pen or
    such an order stands.  (The Keeper leads her to another pen with room when that one is full: alien_actions.)"""
    pen = _lit_pen(hive, dark, full_ok=True)
    if pen is None:
        return None
    orders = hive.get("orders")
    if not isinstance(orders, list):
        orders = hive["orders"] = []
    mine = [o for o in orders if isinstance(o, dict) and o.get("id") == nid]
    if any(_fin(o.get("prio"), 1.0) >= 3 for o in mine):
        return None
    for o in mine:
        orders.remove(o)
    o = {"id": nid, "to": "pen:%s" % pen["id"], "why": "dark", "t": round(_fin(t), 1), "prio": 3}
    orders.append(o)
    return o


def _lit_pen(hive, dark, full_ok=False):
    """The emptiest pen with room on a lit deck (a pen's room: hollow.pen_room), or None.  full_ok: with none that has
    room, the emptiest lit pen all the same - a woman taken off a dark deck once the care reserve is spent goes to the
    warmth of a lit deck, crowded or not, never left in the cold (plan WP-ECONZ (c); the vital floor)."""
    from . import pen_room
    best = over = None
    for pen in hive.get("pens") or ():
        if not isinstance(pen, dict) or not pen.get("cells"):
            continue
        try:
            pd = int(pen.get("deck", 1)) - 1
        except (TypeError, ValueError):
            pd = 0
        n = len(pen.get("occ") or ())
        if pd in dark:
            continue
        if n >= pen_room(pen):
            if over is None or n < over[0]:
                over = (n, pen)
            continue
        if best is None or n < best[0]:
            best = (n, pen)
    if best is None and full_ok:
        best = over
    return best[1] if best else None


def _out_of_pen(hive, nid):
    """Take her off every pen's list (she is moved on); None when she was in none."""
    out = None
    for pen in hive.get("pens") or ():
        if nid in (pen.get("occ") or ()):
            pen["occ"].remove(nid)
            out = True
    return out


# ====================================================================== attribution tags and fallbacks (audit F1(1))
BAND_RANK = {b: i for i, b in enumerate(K.BANDS)}     # full 0 .. failed 4: a higher rank is a worse band
TRUNK_LINES = ("power", "brine", "charge")             # the trunk's own lines: an effect on one reaches every deck
LVL_LINES = STORED + ("mainspring",)                    # lines a level can be "back where it was" on (refilled ones)


def _entries(t):
    """The effects standing behind one tag (its "of" list; a tag saved before the list: itself, its one effect)."""
    if not isinstance(t, dict):
        return []
    of = t.get("of")
    if isinstance(of, list):
        return [e for e in of if isinstance(e, dict)]
    if t.get("until") is None:
        return []
    return [{k: t[k] for k in ("dev", "eff", "by", "t", "until", "lvl") if k in t}]


def _merged(of):
    """A tag's record (F1(1)): {until, by, dev, eff, t} - the latest end of any effect's window, the latest effect's
    who and what, the first one's time - plus "of", every effect standing behind it, and "lvl", where the first of them
    found what it tags (a stock or a refilled line must come back there)."""
    last = max(of, key=lambda e: (_fin(e.get("t")), _fin(e.get("until"))))
    m = {"until": round(max(_fin(e.get("until")) for e in of), 1), "by": last.get("by"), "dev": last.get("dev"),
         "eff": last.get("eff"), "t": round(min(_fin(e.get("t")) for e in of), 1), "of": of}
    lv = [e for e in of if e.get("lvl") is not None]
    if lv:
        m["lvl"] = min(lv, key=lambda e: _fin(e.get("t")))["lvl"]
    return m


def tag(hive, what, h, by, dev_id=None, eff=None, now=None, lvl=None, band=None):
    """An attribution tag for an effect's window (audit F1(1)): eco["sab"][what] keeps every effect that stands behind
    it - one entry {dev, eff, by, t, until[, lvl][, band]} an effect (a second sabotage on the same deck, line or stock
    adds its own and never shortens or replaces the first's window: the tag lives while any of them does).  lvl: where
    what it tags was before the effect (a stock, a refilled line: the effect stands until it is back there); band: the
    deck's band when the effect began (an effect on the trunk's power stands while that deck is below it - dark until
    its black start).  Returns the tag's merged record."""
    if not is_v2(hive):
        return None
    eco = hive["eco"]
    now = _fin(now, _fin(eco.get("t"), 0.0))
    until = round(now + max(0.0, _fin(h)) * GAME_HOUR, 1)
    of = _entries(eco["sab"].get(what))
    e = None
    for x in of:
        if x.get("dev") == dev_id and x.get("eff") == eff:
            e = x
            break
    if e is None:
        e = {"dev": dev_id, "eff": eff, "by": by, "t": round(now, 1), "until": until}
        of.append(e)
    else:
        e["until"] = round(max(_fin(e.get("until")), until), 1)
        e["by"] = by
    if lvl is not None and e.get("lvl") is None:
        e["lvl"] = round(_fin(lvl), 6)                  # (the first effect's: where it was)
    if band in BAND_RANK and e.get("band") is None:
        e["band"] = band
    eco["sab"][what] = _merged(of)
    return eco["sab"][what]


def tagged(hive, what, now=None):
    """The live tag on `what` ("line:<k>", "deck:<1..3>", "stock:<r>") - its merged record, "of" listing every effect
    behind it - or None."""
    if not is_v2(hive):
        return None
    eco = hive["eco"]
    t = eco["sab"].get(what)
    if not isinstance(t, dict):
        return None
    now = _fin(now, _fin(eco.get("t"), 0.0))
    return t if now < _fin(t.get("until"), 0.0) else None


def _hold_line(eff):
    """The line a line_zero or nerve_zero effect key holds (None for any other key)."""
    p = str(eff or "").split(":")
    if p[0] == "nerve_zero":
        return "nerve"
    if p[0] == "line_zero" and len(p) > 1:
        return p[1].partition("@")[0]
    return None


def _level(hive, line, dev_id=None):
    """A refilled line's level now: a hive line, the cisterns' fraction, a tier's mainspring (its device's st.w)."""
    if line == "mainspring":
        dv = (hive.get("devices") or {}).get(dev_id)
        return _fin(((dv or {}).get("st") or {}).get("w"), 0.0)
    v = hive["eco"]["line"].get(line)
    return _fin(v, 0.0) if not isinstance(v, list) else 0.0


def _stands(hive, what, e, live, devices):
    """Does the effect behind this tag entry still stand?  The effect itself: its device still stopped, jammed or
    broken; a hold it left still on (time, or until a Wright's service); the shift clock it cut still cut; the next
    mission it falsified not flown.  Or its consequence on what it tags: a stock or a refilled line not back where the
    effect found it; a deck still below the band it had when an effect on the trunk's power began (dark: until it is
    lit again - a black start, the wheel's own climb, the trunk)."""
    eco = hive["eco"]
    eff = str(e.get("eff") or "")
    e0 = eff.split(":")[0]
    did = e.get("dev")
    dev = devices.get(did) if did else None
    if dev is not None and e0 in ("stop", "jam", "break") and not usable(dev):
        return True
    hl = _hold_line(eff)
    if hl is not None and did and any(x.get("src", x.get("dev")) == did and x.get("line") == hl for x in live):
        return True
    if eff == "shift_cut" and eco["shift"].get("cut") and eco["shift"].get("cut_dev") in (None, did):
        return True
    if eff == "false_sum" and (eco.get("missions_v2") or {}).get("false_sum"):
        return True
    kind, _, key = what.partition(":")
    lvl = e.get("lvl")
    if lvl is not None:
        if kind == "stock" and stock_of(hive, key) < _fin(lvl) - 1e-6:
            return True
        if kind == "line" and key in LVL_LINES and _level(hive, key, did) < _fin(lvl) - 1e-6:
            return True
    b0 = e.get("band")
    if kind == "deck" and b0 in BAND_RANK:
        try:
            d = int(key) - 1
        except ValueError:
            return False
        if 0 <= d < 3 and BAND_RANK.get(eco["power"]["band"][d], 0) > BAND_RANK[b0]:
            return True
    return False


def _refresh_tags(hive, now, h=0.0):
    """Every tag's effects re-read (F1(1)): one whose effect still stands lasts on, TAG_MARGIN_H past this beat (and
    past the next, h game hours on); one past its window goes; a tag goes with its last effect."""
    eco = hive["eco"]
    devices = hive.get("devices") or {}
    now = _fin(now)
    live = _live_holds(eco, now)
    ext = now + (TAG_MARGIN_H + max(0.0, _fin(h))) * GAME_HOUR
    keep = {}
    for what, t in eco["sab"].items():
        of = []
        for e in _entries(t):
            until = _fin(e.get("until"), 0.0)
            if _stands(hive, what, e, live, devices):
                until = max(until, ext)
                e["until"] = round(until, 1)
            if now < until:
                of.append(e)
        if of:
            keep[what] = _merged(of)
    eco["sab"] = keep


def _fallbacks(hive, now):
    """The aliens' own fallbacks for the shortfalls standing now (2.2): Drones carry water, the comfort lamps warm the
    wards, a Wright black-starts a dark deck, a Keeper hand-turns the wheel, Drones carry trays, Keepers walk the legs,
    Wrights crank the grilles.  Each flag says whether a tag stands behind it (then the shortfall is the player's work:
    met by these first - never by relaxed gates, never by added women; the castes and the Cantor read it)."""
    eco = hive["eco"]
    L = eco["line"]
    pw = eco["power"]
    fb = {}

    def flag(name, what, decks=None):
        t = None
        for w in ([what] if isinstance(what, str) else what):
            t = tagged(hive, w, now) or t
        e = {"tag": bool(t), "by": (t or {}).get("by")}
        if decks:
            e["decks"] = decks
        fb[name] = e
    if _modelled(hive, "water") and L["water"] < 0.25:
        flag("water", ["line:water"])
    lamps = [d + 1 for d in range(3) if L["heat"][d] < COMFORT_HEAT and pw["care"][d] > 0]
    if lamps:
        flag("lamps", ["line:flow", "line:heat"] + ["deck:%d" % d for d in lamps], lamps)
    dark = [d + 1 for d in range(3) if pw["failed"][d]]
    if dark:
        flag("blackstart", ["deck:%d" % d for d in dark], dark)
    if _modelled(hive, "torque") and L["torque"] < 0.3:
        flag("wheel", ["line:torque"])
        flag("trays", ["line:torque"])
    if _modelled(hive, "pneuma") and L["pneuma"] < 0.3:
        flag("walk", ["line:pneuma"])
    if _modelled(hive, "sap") and L["sap"] < 0.25:
        flag("crank", ["line:sap"])
    return fb


def fallbacks(hive):
    """The fallback flags the last settle published ({} for a v1 hive)."""
    return dict((hive.get("eco") or {}).get("fb") or {}) if is_v2(hive) else {}


def care_critical(hive, now=None):
    """The hive's own care-critical droughts (ECONOMY 5.4, 10.3 #17) - the only ones the allocator may relax its gates
    for (audit F1(4) bounds how far).  A shortfall the player's tag stands behind is never one (F1(1)): water under
    0.25, a heart built and empty, a deck in RELEASE or FAILED, a care debt older than a game day."""
    if not is_v2(hive):
        return {}
    eco = hive["eco"]
    now = _fin(now, _fin(eco.get("t"), 0.0))
    L = eco["line"]
    pw = eco["power"]
    out = {}
    if _modelled(hive, "water") and L["water"] < 0.25 and not tagged(hive, "line:water", now):
        out["water"] = True
    hearts = [dev for dev, sp in _devs(hive) if "flow" in sp["makes"] and not dev.get("broken")]
    if hearts and all(not any(dev.get("occ") or ()) for dev in hearts) and not tagged(hive, "line:flow", now) \
            and not any(tagged(hive, "deck:%d" % (deck_index(dev) + 1), now) for dev in hearts):
        out["heart"] = True
    for d in range(3):
        if pw["band"][d] in ("release", "failed") and not tagged(hive, "deck:%d" % (d + 1), now):
            out["deck:%d" % (d + 1)] = True
    for res, amt in eco["debt"].items():
        t0 = _fin(eco["debt_t"].get(res), now)
        if _fin(amt) > 0 and now - t0 >= GAME_DAY and not tagged(hive, "stock:%s" % res, now) \
                and not (res == "water" and tagged(hive, "line:water", now)):
            out["debt:%s" % res] = True
    return out


# ====================================================================== sabotage and loot (2.11, integration 3.9)
def _power_touch(hive, dev, sp, key):
    """Does this effect reach the trunk's power - every deck's supply (the trunk feeds them all, 2.5)?  A stop, jam or
    break of a kind that makes power; a trunk line (power, brine, charge) zeroed - the black start's charge among them;
    a grounded nerve on a deck where a crowned power maker works (its walkers' grip)."""
    p = str(key or "").split(":")
    makes = (sp or {}).get("makes") or {}
    if p[0] in ("stop", "jam", "break"):
        return isinstance(makes.get("power"), (int, float))
    if p[0] == "line_zero" and len(p) > 1:
        return p[1].partition("@")[0] in TRUNK_LINES
    if p[0] == "nerve_zero" and len(p) > 1 and is_v2(hive):
        try:
            d = deck_index(dev) if p[1] == "@deck" else int(p[1]) - 1
        except (TypeError, ValueError):
            return False
        return any(isinstance(s["makes"].get("power"), (int, float)) and ("grip" in s["mult"] or s["crowned"])
                   and deck_index(dv) == d and not dv.get("broken") for dv, s in _devs(hive))
    return False


def _what_for(dev, sp, hive=None, key=None):
    """The tags an effect on this device writes: its deck, and every line and stock its kind makes - and, when the
    effect reaches the trunk's power (_power_touch), every deck and line:power: a deck the effect starves is the
    effect's while it stays below the band it had (the tag's `band`), dark until it is lit again."""
    out = ["deck:%d" % (deck_index(dev) + 1)]
    for res in (sp or {}).get("makes") or {}:
        if res in ("_how", "power"):
            continue
        if res in K.LINES:
            out.append("line:%s" % res)
        elif res in K.STOCKS or res in K.KNOWLEDGE:
            out.append("stock:%s" % res)
    if hive is not None and _power_touch(hive, dev, sp, key):
        for w in ("deck:1", "deck:2", "deck:3", "line:power"):
            if w not in out:
                out.append(w)
    return out


def _deck_arg(dev, arg):
    """The deck (0..2) an @deck effect names: the verb's argument (a vein's deck, 1..3), else the device's own."""
    try:
        d = int(arg) - 1
    except (TypeError, ValueError):
        return deck_index(dev)
    return d if 0 <= d < 3 else deck_index(dev)


def sabotage(H, hive, dev, key, by, now=None, arg=None):
    """A sabotage verb's lasting effect (integration 3.9's grammar; CONTROLS' panel calls it from the verb's do): the
    effect only - no alarm (F-5: the panel raises it through raise_alarm), never a body touched - and its attribution
    tags for the effect's window (F1(1)): every line, stock and deck it touches, every deck when it reaches the trunk's
    power.  arg: the verb's argument where the key needs one (an @deck effect's deck, 1..3: the Murmur's vein).
    Returns {"ok", "why", "eff", "tags"}."""
    if not isinstance(hive, dict) or not isinstance(dev, dict):
        return {"ok": False, "why": "no device", "eff": key, "tags": []}
    sp = row(dev.get("kind"))
    try:
        K.check_effect("sabotage", key)
    except ValueError:
        return {"ok": False, "why": "unknown effect", "eff": key, "tags": []}
    if not isinstance(key, str) or key.startswith("take:"):
        return {"ok": False, "why": "a loot key (take_loot)", "eff": key, "tags": []}
    if key in ("-", "(step)"):
        return {"ok": True, "why": None, "eff": key, "tags": []}
    v2 = is_v2(hive)
    if v2:
        ensure(hive)
        now = _fin(now, _fin(hive["eco"].get("t"), 0.0))
    else:
        now = _fin(now, 0.0)
    st = dev.setdefault("st", {})
    proc = dev.setdefault("proc", {})
    tags = []
    pwr = v2 and _power_touch(hive, dev, sp, key)
    bands = list(hive["eco"]["power"]["band"]) if v2 else None

    def t(what, h, lvl=None):
        if v2:
            band = None
            if pwr and what.startswith("deck:"):
                band = bands[int(what[5:]) - 1]
            tag(hive, what, h, by, dev.get("id"), key, now, lvl=lvl, band=band)
            if what not in tags:
                tags.append(what)

    def t_power(h):
        if pwr:
            for w in ("deck:1", "deck:2", "deck:3", "line:power"):
                t(w, h)
    whats = _what_for(dev, sp, hive if v2 else None, key) if sp is not None else ["deck:%d" % (deck_index(dev) + 1)]
    p = key.split(":")
    if key == "stop":
        st["on"] = False
        proc["stopped"] = True
        for w in whats:
            t(w, TAG_MARGIN_H)
    elif key == "jam":
        st["on"] = False
        proc["stopped"] = True
        dev["jam"] = True
        if sp is not None and "jam" in (K.SPECS.get(dev.get("kind")) or {}).get("st", {}):
            st["jam"] = True
        for w in whats:
            t(w, TAG_MARGIN_H)
    elif key == "break":
        if any(dev.get("occ") or ()):
            return {"ok": False, "why": "occupied", "eff": key, "tags": []}     # (empty only: the guard checks first)
        dev["broken"] = True
        dev["broken_t"] = round(now, 1)
        st["on"] = False
        for w in whats:
            t(w, TAG_MARGIN_H)
    elif p[0] == "line_zero" and v2:
        eco = hive["eco"]
        L = eco["line"]
        line, _, at = p[1].partition("@")
        hrs = max(0.0, _fin(p[2]))
        floor = SAB_FLOOR.get(line, 0.0)
        d = _deck_arg(dev, arg) if at == "deck" else deck_index(dev)
        lvl = _level(hive, line, dev.get("id")) if line in LVL_LINES else None
        until = round(now + hrs * GAME_HOUR, 1) if hrs > 0 else None
        if line == "mainspring":
            st["w"] = 0.0                               # (a tier's mainspring emptied now: the bled pawl)
        if at in ("dev", "deck"):
            # the device's own share held off - all of it (@dev), or what it gives one deck (@deck: a cut vein) - for
            # h gh, or with h 0 until a Wright's service mends it (mend)
            eco["hold"].append({"line": line, "dev": dev.get("id"), "src": dev.get("id"), "eff": key,
                                "deck": d if at == "deck" else None, "floor": floor, "until": until, "by": by})
            _apply_holds(hive, now)
        elif hrs <= 0:
            # emptied now and refilled by production: the cisterns never under their drinking reserve
            if line == "water":
                low = _water_floor(hive, floor)
                eco["water_u"] = round(min(_fin(eco.get("water_u")), low), 6)
                cap = cap_of(hive, "water")
                L["water"] = round(min(_fin(L["water"]), low / cap if cap > 0 else 0.0), 6)
            elif line in DECKED:
                L[line][d] = round(min(_fin(L[line][d]), floor), 6)
            elif line in L:
                L[line] = round(min(_fin(L[line]), floor), 6)
        else:
            eco["hold"].append({"line": line, "deck": d if line in DECKED else None, "src": dev.get("id"), "eff": key,
                                "floor": floor, "until": until, "by": by})
            _apply_holds(hive, now)
        t("line:%s" % line, hrs + TAG_MARGIN_H, lvl=lvl)
        t("deck:%d" % (d + 1), hrs + TAG_MARGIN_H)
        t_power(hrs + TAG_MARGIN_H)
    elif p[0] == "nerve_zero" and v2:
        d = deck_index(dev) if p[1] == "@deck" else int(p[1]) - 1
        hrs = max(0.0, _fin(p[2]))
        hive["eco"]["hold"].append({"line": "nerve", "deck": d, "src": dev.get("id"), "eff": key, "floor": 0.0,
                                    "until": round(now + hrs * GAME_HOUR, 1), "by": by})
        _apply_holds(hive, now)
        t("line:nerve", hrs + TAG_MARGIN_H)
        t("deck:%d" % (d + 1), hrs + TAG_MARGIN_H)
        t_power(hrs + TAG_MARGIN_H)
    elif p[0] == "stock_spoil" and v2:
        res, amt = p[1], p[2]
        lvl = stock_of(hive, res)
        if amt == "tray":
            tray = dev.setdefault("tray", {})
            n = _fin(tray.get(res), 0.0)
            tray[res] = 0
        else:
            if amt == "all":
                n = min(lvl, _fin(((sp or {}).get("stores") or {}).get(res), 0.0))
            elif amt == "flask":
                n = min(lvl, float(max(1, int(_fin(((sp or {}).get("tray") or {}).get(res), 1)))))
            elif amt == "session":
                n = min(lvl, _fin((proc.get("yield") or {}).get(res), 0.0))
                proc.setdefault("yield", {})[res] = 0.0
            else:
                n = min(lvl, _fin(amt))
            _take(hive, res, n)
            _stat(hive["eco"], "spoiled", res, n)
        t("stock:%s" % res, SPOIL_H, lvl=round(lvl, 4))
        t("deck:%d" % (deck_index(dev) + 1), TAG_MARGIN_H)
    elif p[0] == "stale" and v2:
        _stale(H, hive, dev, p[1], now)
        t("stock:%s" % STALE_KEY.get(p[1], p[1]), SPOIL_H)
    elif p[0] == "lockout" and v2:
        hive["eco"]["lock"][dev.get("id")] = round(now + _fin(p[1]) * GAME_HOUR, 1)
        t("deck:%d" % (deck_index(dev) + 1), _fin(p[1]) + TAG_MARGIN_H)
    elif key == "false_sum" and v2:
        hive["eco"]["missions_v2"]["false_sum"] = True
        t("stock:reckon", SPOIL_H)                      # (and while the next mission has not flown: _stands)
    elif p[0] == "freeze" and v2:
        hive["eco"]["freeze"]["census"] = round(now + _fin(p[2]) * GAME_HOUR, 1)
        t("stock:census", _fin(p[2]) + TAG_MARGIN_H)
    elif key == "shift_cut" and v2:
        sh = hive["eco"]["shift"]
        sh["cut"] = True
        sh["cut_dev"] = dev.get("id")                   # (undone by a restart at this Somnarium: resume(dev, hive=))
        t("deck:%d" % (deck_index(dev) + 1), TAG_MARGIN_H)      # (and while the cut stands: _stands)
    elif not v2:
        return {"ok": False, "why": "a v1 hive keeps no ledger", "eff": key, "tags": []}
    return {"ok": True, "why": None, "eff": key, "tags": tags}


def _stale(H, hive, dev, what, now):
    """stale:<what> - knowledge made stale (3.9): never by marking anything undone that would bring her back to a device
    (a reading or a voice is kept, its confidence falls) - a stale reading is never a second reading (F2, F4)."""
    eco = hive["eco"]
    study = eco["study"]
    nids = [o for o in (dev.get("occ") or ()) if o]
    if what == "ledger":
        for nid in nids:
            e = hive["ledger"].get(nid)
            if isinstance(e, dict):
                e["t"] = 0
    elif what == "lexicon":
        lex = study.get("lexicon") or {}
        for town in list(lex):
            lex[town] = round(max(0.0, _fin(lex[town]) - 0.08), 4)
    elif what == "designs":
        study["designs_p"] = 0.0
    elif what == "hands":
        hands = study.get("hands") or {}
        for sk in list(hands):
            hands[sk] = round(max(0.0, _fin(hands[sk]) - 0.25), 4)
    elif what == "home":
        home = study.get("home") or {}
        for town in list(home):
            home[town] = round(max(0.0, _fin(home[town]) - 0.05), 4)
    elif what == "reel":
        dev.setdefault("tray", {})["mimic"] = 0
        study["mimic"] = round(max(0.0, _fin(study.get("mimic")) - 0.06), 4)
    elif what == "alloc":
        eco["stale_alloc"] = True
    else:                                                # reading, voice, face: the device's work loses its worth
        dev.setdefault("proc", {})["stale"] = {"what": what, "t": round(_fin(now), 1)}


def _keeps(dev, key):
    """Is this tile key one of dev's kind's own (its row's st)?  A kind with no row: as far as anyone knows, yes."""
    r = K.SPECS.get(dev.get("kind"))
    return r is None or key in (r.get("st") or {})


def resume(dev, by=None, hive=None):
    """A stop or a jam undone (integration 3.9: a Wright's restart, unjam): the marks the effect left cleared - st.on (a
    kind that keeps no such key of its own keeps none after it either), pr.stopped, dev["jam"] and the kind's own st.jam.
    Every restart and unjam path calls it (the v1 kinds' hooks keep
    only their own flags: WP-21 calls this from them).  With the hive, the ledger's part of 3.9's restarts too: a
    restart at the Ganglion lifts the grounding it left (nerve_zero), one at the Somnarium the cut shift clock
    (shift_cut).  A broken device stays broken (regrowth).  True when it runs."""
    if not isinstance(dev, dict) or dev.get("broken"):
        return False
    st = dev.setdefault("st", {})
    if _keeps(dev, "on"):
        st["on"] = True
    else:
        st.pop("on", None)
    if st.get("jam") is True:                           # (a number is the kind's own mask of places: jammed())
        st["jam"] = False
    dev.pop("jam", None)
    proc = dev.get("proc")
    if isinstance(proc, dict):
        proc.pop("stopped", None)
    dev["on"] = True
    if is_v2(hive):
        eco = hive["eco"]
        did = dev.get("id")
        eco["hold"] = [x for x in eco["hold"] if not (isinstance(x, dict) and x.get("src") == did
                                                      and str(x.get("eff", "")).startswith("nerve_zero"))]
        sh = eco["shift"]
        mine = sh.get("cut_dev") == did or (sh.get("cut_dev") is None and dev.get("kind") == "somnarium")
        if sh.get("cut") and mine:
            sh["cut"] = False
            sh.pop("cut_dev", None)
    return running(dev)


def mend(hive, dev, now=None):
    """A Wright's service at dev (3.9's `service`; ECONOMY 2.11: a line held "h, or a Wright's chore"): every line hold
    it left is lifted - its own share held off (a cut vein, a bled pawl) and a line it held at its floor.  A grounded
    nerve is the Ganglion's restart's (resume).  How many."""
    if not is_v2(hive):
        return 0
    eco = hive["eco"]
    did = dev.get("id")
    before = len(eco["hold"])
    eco["hold"] = [x for x in eco["hold"] if isinstance(x, dict) and x.get("dev") != did
                   and not (x.get("src") == did and str(x.get("eff", "")).startswith("line_zero"))]
    return before - len(eco["hold"])


def locked_out(hive, dev, now):
    """Is dev (a station, a Carillon pattern) refused by a lockout now?"""
    if not is_v2(hive):
        return False
    return _fin(now) < _fin(hive["eco"]["lock"].get(dev.get("id")), -1e18)


def take_loot(H, hive, dev, key, by, n=None, now=None, dry=False):
    """A loot verb (integration 3.6): the items it gives and the stock it takes - from the device's tray or flask, the
    bank, the battery or the hoard.  Lumen only above the care reserve and gel, salt and haem only above theirs and
    with no care debt (audit D3, CONTROLS 3.8).  No alarm (F-5).  Its attribution tags (F1(1): every effect a
    player's verb causes): the stock it took (until the bank is back where it was; a tray's for a game day) - and, for
    lumen, every deck and line:power (the battery carries every deck's shortfall: a deck starved below its band is the
    loot's).  n: how many (the key's own count, or every unit ready for take:<item>:n, at most n); dry: what it would
    give, nothing taken (and nothing tagged).  Returns {"ok", "why", "items": [{"k", "n"}] or the hoard's item dicts,
    "n"}."""
    if not isinstance(dev, dict) or not isinstance(key, str):
        return {"ok": False, "why": "no device", "items": [], "n": 0}
    try:
        K.check_effect("loot", key)
    except ValueError:
        return {"ok": False, "why": "unknown effect", "items": [], "n": 0}
    if not key.startswith("take:"):
        return {"ok": False, "why": "not a loot key", "items": [], "n": 0}
    v2 = is_v2(hive)
    if v2:
        now = _fin(now, _fin(hive["eco"].get("t"), 0.0))
        bands = list(hive["eco"]["power"]["band"])
    did = dev.get("id")

    def mark(res, lvl=None):
        if not v2 or dry or not res:
            return
        what = ("line:%s" % res) if res in K.LINES else ("stock:%s" % res)
        tag(hive, what, SPOIL_H, by, did, key, now, lvl=lvl)
        if res == "lumen":
            for d in range(3):
                tag(hive, "deck:%d" % (d + 1), TAG_MARGIN_H, by, did, key, now, band=bands[d])
            tag(hive, "line:power", TAG_MARGIN_H, by, did, key, now)
    p = key.split(":")
    if key == "take:hoard":
        proc = dev.get("proc") or {}
        items = list(proc.get("items") or ([proc["item"]] if proc.get("item") else []))
        if not items:
            return {"ok": False, "why": "empty", "items": [], "n": 0}
        if not dry:
            proc.pop("item", None)
            proc.pop("items", None)
        mark("hoard")
        return {"ok": True, "why": None, "items": items, "n": len(items)}
    if key == "take:tray":
        tray = dev.get("tray") or {}
        items = [{"k": TRAY_ITEM.get(r, r), "n": int(_fin(c))} for r, c in sorted(tray.items()) if int(_fin(c)) > 0]
        if not items:
            return {"ok": False, "why": "empty", "items": [], "n": 0}
        if not dry:
            for r in list(tray):
                whole = int(_fin(tray[r]))
                if whole > 0:
                    tray[r] = round(_fin(tray[r]) - whole, 4)
                    if v2:
                        _stat(hive["eco"], "looted", r, whole)
                    if r in K.RESOURCES:
                        mark(r)
        return {"ok": True, "why": None, "items": items, "n": sum(i["n"] for i in items)}
    item = p[1]
    limit = None if p[2] == "n" else int(p[2])          # (the verb's own count; "n": every unit ready)
    if n is None:
        want = limit
    else:
        want = max(0, int(_fin(n, 0.0)))
        if limit is not None:
            want = min(want, limit)
    src, res, unit = LOOT.get(item, ("tray|stock", item, 1.0))
    if src == "own":
        return {"ok": True, "why": None, "items": [{"k": item, "n": 1}], "n": 1}
    got = 0
    why = None
    tray = dev.setdefault("tray", {}) if not dry else dict(dev.get("tray") or {})
    if "tray" in src:
        have = int(_fin(tray.get(res), 0.0) + 1e-9)
        if have > 0:
            got = have if want is None else min(have, int(want))
            if not dry:
                tray[res] = round(_fin(tray.get(res)) - got, 4)
            if res in K.RESOURCES:
                mark(res)
    if got == 0 and ("stock" in src or src in ("cells", "drip")):
        if not v2:
            return {"ok": False, "why": "a v1 hive keeps no ledger", "items": [], "n": 0}
        eco = hive["eco"]
        if src == "cells":
            free = lumen_total(hive) - care_reserve(hive)
            can = int(math.floor(free / unit + 1e-9)) if free > 0 else 0
            why = "reserve" if can <= 0 else None
        elif src == "drip":
            gel_free = stock_of(hive, "gel") - reserve_of(hive, "gel")
            w_free = stock_of(hive, "water") - reserve_of(hive, "water")
            can = int(math.floor(min(gel_free / 0.2, w_free / 0.3) + 1e-9)) if gel_free > 0 and w_free > 0 else 0
            if _fin(eco["debt"].get("gel"), 0.0) > 0 or _fin(eco["debt"].get("water"), 0.0) > 0:
                can = 0
            why = "reserve" if can <= 0 else None
        else:
            free = stock_of(hive, res) - reserve_of(hive, res)
            can = int(math.floor(free / unit + 1e-9)) if free > 0 else 0
            if _fin(eco["debt"].get(res), 0.0) > 0:
                can = 0
            why = ("reserve" if res in ("gel", "salt", "haem") else "empty") if can <= 0 else None
        if can > 0:
            got = can if want is None else min(can, int(want))
            if not dry:
                if src == "drip":
                    mark("gel", stock_of(hive, "gel"))
                    mark("water", _level(hive, "water"))
                    _take(hive, "gel", 0.2 * got)
                    _take(hive, "water", 0.3 * got)
                else:
                    mark(res, stock_of(hive, res))
                    _take(hive, res, unit * got)
    if got <= 0:
        return {"ok": False, "why": why or "empty", "items": [], "n": 0}
    if v2 and not dry:
        _stat(hive["eco"], "looted", res or item, got * unit)
    return {"ok": True, "why": None, "items": [{"k": item, "n": got}], "n": got}
