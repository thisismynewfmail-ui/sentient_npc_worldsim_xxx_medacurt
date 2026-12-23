"""The device panel's shared pure maths (CONTROLS 6.2, integration N-15): one module in each language - this file and
web/js/hollow/panel_math.js, the same functions under the same names (snake_case here, camelCase there), the same
constants and the same rounding - proved equal bit for bit on grids and junk by tests/test_hollow_panel_math.py.

Imports nothing of the game (stdlib math and re only), so the panel engine, the kinds' procedures, the economy and the
tests can all use it, and the browser previews a dial with exactly the numbers the server will judge.

What is here:
  * the primitives of the Display Stand (round_d, num, c01, clamp) and the vitals bands and load words (BANDS, band,
    load_word, LOAD_WORDS, VITALS); dia_of, hb_gdl, plt_count (the panel's units: 1 haem unit = 100 ml drawn);
  * every kind's load on her (load(kind, x): the panel's `toll` gauge, 0..1) for all 56 kinds: the first 47 from CONTROLS
    4.1-4.4's load formulas, the Works' nine 0 (their eight machines hold nobody, a litter is a short ride) until their
    packages say more - and the projection of every kind that holds someone or has a dial (proj(kind, x) and proj_<kind>(x):
    the toll at these values and, while a dial is dragged, what it would do - the header gauge's ghost needle and the
    dial's notes); IN lists every input a kind's load and projection read, with its default and range (junk reads as
    the default, a number outside the range is clamped); NO_EXPOSURE names the fifteen kinds that hold nobody (the
    fixtures), whose load is 0 whatever the values - every one of the 56 is in PROJ_KINDS or NO_EXPOSURE (the censer,
    a fixture with a dial, in both);
  * the rates the kinds' procedures share with their panels (orrery_rate, orrery_proj, thorn_titre, titre_curve,
    bloom_mob, bloom_curve, galvanic_q, galvanic_power, throughput, lung_rhythm, lavage_air_c, power_f);
  * the one-way dial rule (dial_range, dial_take: the browser limits its slider with it, the server judges with it);
  * fnv1a32 and mulberry32 (web/js/util.js's strHash and rng, twinned), the glyph locks' patterns and checks
    (lock_key, lock_pattern, lock_ok, pins_ok, timing_phase, timing_ok, align_quality) and the timing ring's glow
    (timing_glow: dimmest where the press is judged right), the glyph script (glyph_word, glyph_num, glyph_line,
    glyph_parts, glyph_strokes) and the glyph strokes (GLYPHS, CONTROLS 2.13's zone table);
  * the cosmetics' cleaning (clean_cos, cos_default) and the preset rules (preset_name, PRESET_KIND_MAX,
    PRESET_ALL_MAX);
  * the constants both sides read: EXPOSURE, PHASE_PERIOD, TIMING_WIN, HOLD_MARGIN (and hold_ok), GAME_HOUR.

Rules that keep the two languages equal: only + - * / and comparisons on floats (no pow, exp, sin or log on a value -
their last bit differs between libm and V8); max, min and clamp written with comparisons (_mx, _mn), never the
built-ins; every int a JSON message could carry is read as the double JavaScript would read (float(), an overflow is
junk); every returned float passes through _z (-0.0 becomes 0.0).  Junk policy: a display conversion (band, load_word,
dia_of, hb_gdl, plt_count) answers None for junk (the panel shows a dash, never a made-up number); a rate, load or
projection reads junk as its default and always answers a finite number in its range; a hash of a non-string raises
TypeError in both languages.

Two audit findings are applied here: the Choir Lung's load has no pacing term and EXPOSURE has no `paced` (F5: the lung
never sets her breath; its `ease` dial slows only the factory's rhythm, and her load is the share of its 8 game hour
session she has been held, as the Inmost Heart's of its 12); EXPOSURE carries `held_after` (F3: time held past end_t,
which no verb may raise; computed by the panel engine).  The decisions' and errata's renames: the Memory Loom's dial is
`filaments` (D-6: contact filaments on the hair, never needles).

How a kind feeds its load: x holds its dials (p.<dial>, the dragged value while previewing), its state flags (true when
the care verb or stop named in the formula holds) and its rates as the procedure computes them now - a kind the
framework has eased (the vital floor's soft mark, end_t) reports what it does to her then: its rates 0, or the stop
flag its formula names (halted, resting, idle, ...).  A time held is `held_for` (clock s since she was put in), never
the exposure component `held_s` (the time still to hold her).  The panel engine supplies `now` (clock s) wherever a
projection or a pm: source reads one (orrery_proj, titre_curve, bloom_curve, the session projections).
"""
import math
import re

# ----------------------------------------------------------------------------------------------------- constants
GAME_HOUR = 50.0                 # clock seconds (sentient.sim.travel.GAME_HOUR; the test checks they agree)
GAME_DAY = 24.0 * GAME_HOUR
PHASE_PERIOD = 2.4               # real s: a timing lock's ring (dims and brightens, never a flash)
TIMING_WIN = 0.22                # a press is right within 0.5 +- this of the ring's phase
HOLD_MARGIN = 0.15               # real s a hold-to-confirm may fall short and still count
CFG_KEYS_MAX = 32                # a cosmetic message with more keys than this is junk
PRESET_NAME_MAX = 24
PRESET_KIND_MAX = 8              # the player's own presets: at most 8 a kind ...
PRESET_ALL_MAX = 64              # ... and 64 in all (CONTROLS 2.12)
ALIGN_SPAN = 0.1                 # an align lock: within this of the line the quality is above 0
GLOW_MID, GLOW_SWING = 0.78, 0.22    # the timing ring's brightness 0.78 +- 0.22 (CONTROLS 2.10; the light rule's swing)
POWER_FULL = 0.6                 # the deck's bank from which every rate runs at 1 (ECONOMY 2.5: x P / 0.6 below)

# what a holding kind's exposure may name (CONTROLS 3.4; F5 drops `paced`; F3 adds `held_after`, the engine's own)
EXPOSURE = ("draw_ml", "plasma_ml", "strain", "energy", "hoarse", "hush", "bone", "fever", "cold", "heat", "pain",
            "sed", "nausea", "head", "eye", "nerve", "hand", "pressure", "field", "fear", "thirst", "hunger", "dose",
            "ache", "reading", "voice", "lancet", "grip", "spo2", "held_s", "held_after")

# the kinds' rates the formulas name (ECONOMY R2-R4 and the v1 kinds' own constants)
ORRERY_ML = 58.0                 # ml a game hour at gov 1 and full power (0.58 haem units)
ORRERY_CAP_ML = 290.0            # a session draws at most this much (2.9 units)
ORRERY_HB_STOP = 0.25            # her hb deficit at which the Orrery stops (hb_gdl 11.0)
HB_PER_UNIT = 0.069              # hb deficit a haem unit drawn
HAEM_UNIT_ML = 100.0             # 1 haem unit = 100 ml drawn (integration N-15)
SPIN_PLT = 0.08                  # the Clot Spinneret: plt deficit a game hour at the hive's rate ...
SPIN_PLT_STOP = 0.35             # ... up to this (her own clotting safe; plt_count 195)
BELLOWS_ML = 35.0                # the Ichor Bellows: ichor ml a game hour at the hive's rate ...
BELLOWS_CAP_ML = 300.0           # ... up to this a session
FRAME_ML = 250.0                 # the Harvest Frame: ml a game hour at the hive's rate (x1.2 in a harvest hive)
COCOON_LEACH = 0.03              # the Lithic Cocoon: bone a game hour ...
COCOON_FLOOR = 0.6               # ... down to this
HOARSE_REF = 0.06                # hoarseness a game hour that reads as a full load (CONTROLS: hoarse rate / 0.06) ...
ORGAN_HOARSE = 0.06              # ... the Choir Organ's own rate (v1 dev_organ.HOARSE_H) ...
LEXICON_HOARSE = 0.08            # ... the Lexicon Well's and the Murmur Conduit's (ECONOMY R4): their toll is full at
MURMUR_HOARSE = 0.08             # the hive's rate
CONSOLER_HUSH = 0.02             # the Consoler's hush a game hour (with a kin's voice)
INMOST_S = 12.0 * GAME_HOUR      # the Inmost Heart's session (a handover after it)
LUNG_S = 8.0 * GAME_HOUR         # the Choir Lung's session (shift-aligned)
DROVER_CAP = 1.1                 # m/s: the Drover's Ring never walks faster
LAVAGE_AIR_C = 45.0              # C of the warm-air arches at air 1.0, the hive's own cap (ECONOMY R4) ...
LAVAGE_AIR_CAP = 0.89            # ... the player's dial stops at 40 C, so it never adds heat (integration F-8)
MAW_SEARCH_S = 2.0               # real s of the Maw's search (its first phase); after it her load is 0 ...
MAW_THROUGH_S = 6.0              # ... and she is through at this
BLOOM_MOB_S = 48.0 * GAME_HOUR   # the Root Bloom's tonic: marrow mobilised from 0 to 1 over this ...
BLOOM_COLLECT_S = 4.0 * GAME_HOUR    # ... then a collection of this length
TITRE_FIRST, TITRE_FIRST_DAYS = 0.5, 5.0     # the Fever Thorn's course: dose 1 -> 0.5 at day 5 ...
TITRE_BOOST, TITRE_BOOST_DAYS = 0.9, 3.0     # ... a booster -> 0.9 at day 3 ...
TITRE_FALL = 0.05                            # ... and after a peak -0.05 a day
TITRE_CURVE_DAYS = 12.0                      # the Titre curve widget's span (days 0-12)
GALVANIC_CELL = 0.075            # power a closed cell of quality 1


# ----------------------------------------------------------------------------------------------------- primitives
def _z(v):
    """-0.0 -> 0.0 (both languages; every float a function returns passes here)."""
    return v + 0.0


def _mx(a, b):
    return a if a > b else b


def _mn(a, b):
    return a if a < b else b


def num(v, d=None):
    """A finite number (as a float) from anything, else d: booleans are not numbers; an int too big for a double is junk
    (JSON hands JavaScript Infinity for it).  display_cfg._num with a default."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return d
    try:
        f = float(v)
    except OverflowError:
        return d
    return f if math.isfinite(f) else d


def _double(v):
    """A number as JavaScript holds it (an int too big for a double is +-inf); None for anything not a number."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    try:
        return float(v)
    except OverflowError:
        return math.inf if v > 0 else -math.inf


_P10 = tuple(10 ** i for i in range(10))


def round_d(v, d=0):
    """The one rounding rule Python and JS compute bit for bit (halves round up): floor(v * 10**d + 0.5) / 10**d, d in
    0..9 (junk 0).  Infinity and NaN come back as they are; anything that is not a number is NaN."""
    if type(v) is float and type(d) is int and 0 <= d <= 9:      # (what a panel sends, hundreds a pass: the same sum, straight)
        p = _P10[d]
        t = v * p + 0.5
        if -1e300 < t < 1e300:
            return math.floor(t) / p + 0.0
    f = _double(v)
    if f is None:
        return math.nan
    if not math.isfinite(f):
        return f
    p = 10 ** _dec(d)
    t = f * p + 0.5
    if not math.isfinite(t):
        return t / p
    return _z(math.floor(t) / p)


def _dec(d):
    n = num(d)
    if n is None:
        return 0
    n = int(n)
    return 0 if n < 0 else 9 if n > 9 else n


def c01(v):
    """0..1 from anything: junk (NaN, strings, None, bools) is 0, +Infinity is 1 (display_pose.c01)."""
    f = _double(v)
    if f is None or not f > 0.0:
        return 0.0
    return f if f < 1.0 else 1.0


def clamp(v, lo=0.0, hi=1.0):
    """v within lo..hi; NaN and anything that is not a number read as lo, +-Infinity as the nearer bound."""
    f = _double(v)
    if f is None or f != f:
        return lo
    return lo if f < lo else hi if f > hi else _z(f)


def _flag(v):
    """A state flag: True, or a finite non-zero number (JSON flags are booleans; junk is False)."""
    if v is True:
        return True
    f = num(v)
    return f is not None and f != 0.0


def _own(o, k):
    return isinstance(o, dict) and k in o


# ----------------------------------------------------------------------------------------------------- bands and words
# name -> rows of (upper bound, exclusive; None = no bound), tone 0 ok .. 3 critical, word (CONTROLS 6.2).  The marks
# are the vital floor's and the selection's stops (SpO2 94, heart rate 130, blood pressure 95): nothing a device stops
# for reads "ok".
BANDS = {
    "hr": ((40.0, 3, "very slow"), (50.0, 2, "slow"), (55.0, 1, "low"), (100.0, 0, "steady"), (120.0, 1, "quick"),
           (140.0, 2, "racing"), (None, 3, "pounding")),
    "sys": ((70.0, 3, "collapsing"), (85.0, 2, "very low"), (95.0, 1, "low"), (140.0, 0, "normal"), (160.0, 1, "high"),
            (None, 2, "very high")),
    "spo2": ((85.0, 3, "failing"), (90.0, 2, "very low"), (94.0, 1, "low"), (None, 0, "good")),
    "temp": ((34.0, 3, "dangerously cold"), (35.0, 2, "cold"), (36.0, 1, "cool"), (37.5, 0, "normal"),
             (38.5, 1, "feverish"), (39.5, 2, "high fever"), (None, 3, "dangerous fever")),
    "pain": ((0.15, 0, "none"), (0.4, 1, "aching"), (0.7, 2, "in pain"), (None, 3, "severe")),
    "stress": ((0.3, 0, "settled"), (0.6, 1, "strained"), (0.8, 2, "distressed"), (None, 3, "overwhelmed")),
    "con": ((0.25, 3, "unconscious"), (0.55, 2, "fading"), (0.85, 1, "drowsy"), (None, 0, "awake")),
    "fear": ((0.15, 0, "calm"), (0.4, 1, "uneasy"), (0.65, 2, "afraid"), (0.85, 3, "terrified"),
             (None, 3, "beside herself")),
    "energy": ((0.1, 3, "spent"), (0.25, 2, "exhausted"), (0.5, 1, "tired"), (None, 0, "rested")),
    "thirst": ((0.3, 0, "fine"), (0.6, 1, "thirsty"), (0.85, 2, "parched"), (None, 3, "desperate")),
    "hunger": ((0.3, 0, "fine"), (0.6, 1, "hungry"), (0.85, 2, "starving"), (None, 3, "desperate")),
    "blood": ((0.6, 3, "critical"), (0.7, 2, "heavy loss"), (0.85, 1, "pale"), (None, 0, "full")),
    "load": ((0.05, 0, "Idle"), (0.35, 0, "Light"), (0.6, 0, "Steady"), (0.85, 1, "Heavy"), (None, 2, "At the limit")),
}
BAND_ALIAS = {"bp": "sys"}       # the vitals block's bp row is [sys, dia]: banded on the systolic
LOAD_WORDS = BANDS["load"]       # the toll's words (CONTROLS 6.2)
# the vitals block's rows (CONTROLS 2.4, integration N-15), each banded by band(row, value)
VITALS = ("hr", "bp", "spo2", "temp", "pain", "stress", "con", "fear", "energy", "thirst", "hunger", "blood")


def band(name, v):
    """(tone, word) of v in the named band table, or None (an unknown name, or v not a finite number).  For "bp" / "sys"
    v may be the vitals block's [sys, dia]."""
    if not isinstance(name, str):
        return None
    rows = BANDS.get(BAND_ALIAS.get(name, name))
    if rows is None:
        return None
    if rows is BANDS["sys"] and isinstance(v, (list, tuple)) and len(v) > 0:
        v = v[0]
    f = num(v)
    if f is None:
        return None
    for up, tone, word in rows:
        if up is None or f < up:
            return (tone, word)
    return None


def load_word(v):
    """Idle < 0.05, Light < 0.35, Steady < 0.6, Heavy < 0.85, At the limit (None for junk)."""
    b = band("load", v)
    return None if b is None else b[1]


def dia_of(sys):
    """The diastolic shown as an estimate ("est."): the body keeps the systolic only."""
    f = num(sys)
    return None if f is None else round_d(0.6 * f + 9.0, 0)


def hb_gdl(hb):
    """Haemoglobin in g/dL from the hb deficit 0..1: 0 -> 13.8, the Orrery's stop 0.25 -> 11.0 (integration N-15)."""
    f = num(hb)
    return None if f is None else round_d(13.8 - 11.2 * clamp(f, 0.0, 1.0), 1)


def plt_count(plt):
    """Platelets in 10^9/L from the plt deficit 0..1: 0 -> 300, the Spinneret's stop 0.35 -> 195 (integration N-15)."""
    f = num(plt)
    return None if f is None else round_d(300.0 * (1.0 - clamp(f, 0.0, 1.0)), 0)


# ----------------------------------------------------------------------------------------------------- shared rates
def power_f(power):
    """The power factor every v2 rate runs at: the deck's bank P / 0.6, 1 from 0.6 up (ECONOMY 2.5; junk reads 1)."""
    return clamp(num(power, 1.0) / POWER_FULL, 0.0, 1.0)


def orrery_rate(gov, power=1.0):
    """The Haem Orrery's draw in ml a game hour: 58 x the ring governor x the power factor (0..58)."""
    return _z(ORRERY_ML * clamp(num(gov, 1.0), 0.0, 1.0) * power_f(power))


def orrery_proj(gov, hb, ml, cap, end_t, now, power=1.0):
    """What the Orrery will have done at this governor by the end of her session: {draw (ml a game hour), drawn (ml
    still to draw), ml_end, hb_end (deficit), hb_gdl (of hb_end), left_s (clock s until it ends: end_t, or sooner at
    the session's cap or her hb stop)}.  The session clock never moves later (CONTROLS 3.4)."""
    g = clamp(num(gov, 1.0), 0.3, 1.0)
    h0 = clamp(num(hb, 0.0), 0.0, 1.0)
    m0 = _mx(num(ml, 0.0), 0.0)
    cp = _mx(num(cap, ORRERY_CAP_ML), 0.0)
    left = _mx(num(end_t, 0.0) - num(now, 0.0), 0.0)
    rate = orrery_rate(g, power)
    want = rate * (left / GAME_HOUR)
    room = _mx(cp - m0, 0.0)
    to_stop = _mx((ORRERY_HB_STOP - h0) / HB_PER_UNIT * HAEM_UNIT_ML, 0.0)
    drawn = _mn(_mn(want, room), to_stop)
    if rate > 0.0 and drawn < want:
        left = drawn / rate * GAME_HOUR
    hb_end = h0 + drawn / HAEM_UNIT_ML * HB_PER_UNIT
    return {"draw": _z(rate), "drawn": _z(drawn), "ml_end": _z(m0 + drawn), "hb_end": _z(hb_end),
            "hb_gdl": hb_gdl(hb_end), "left_s": _z(left)}


def _doses(doses):
    if not isinstance(doses, (list, tuple)):
        return []
    out = []
    for v in doses:
        f = num(v)
        if f is not None:
            out.append(f)
    out.sort()
    return out


def _titre_at(ds, t):
    """The titre at clock time t from the sorted dose times ds (only those at or before t count)."""
    v = 0.0
    for i in range(len(ds)):
        d = ds[i]
        if d > t:
            break
        end = ds[i + 1] if i + 1 < len(ds) and ds[i + 1] <= t else t
        top = _mx(v, TITRE_FIRST if i == 0 else TITRE_BOOST)
        rise = (TITRE_FIRST_DAYS if i == 0 else TITRE_BOOST_DAYS) * GAME_DAY
        s = end - d
        if s <= rise:
            v = v + (top - v) * (s / rise)
        else:
            v = _mx(top - TITRE_FALL * ((s - rise) / GAME_DAY), 0.0)
    return v


def thorn_titre(doses, now):
    """The Fever Thorn's titre on her (0..1) at clock time now from her dose times: dose 1 rises to 0.5 at day 5, a
    booster to 0.9 at day 3 (from wherever the titre stands), and after a peak it falls 0.05 a day (ECONOMY 8.3)."""
    t = num(now)
    if t is None:
        return 0.0
    return _z(clamp(_titre_at(_doses(doses), t), 0.0, 1.0))


def titre_curve(doses, now):
    """The Titre curve widget's value: {"pts": [[day, titre]] every half day over days 0-12 of her course (day 0 = her
    first dose, or now without one), "now": the day now, "peak": the day of the course's projected peak or None}."""
    ds = _doses(doses)
    t = num(now, 0.0)
    start = ds[0] if ds else t
    pts = []
    k = 0
    while k <= 2 * int(TITRE_CURVE_DAYS):
        day = k * 0.5
        pts.append([day, round_d(clamp(_titre_at(ds, start + day * GAME_DAY), 0.0, 1.0), 3)])
        k += 1
    peak = None
    if ds:
        last = len(ds) - 1
        peak = round_d((ds[last] - start) / GAME_DAY + (TITRE_FIRST_DAYS if last == 0 else TITRE_BOOST_DAYS), 2)
    return {"pts": pts, "now": round_d((t - start) / GAME_DAY, 2), "peak": peak}


def bloom_mob(t0, now):
    """The Root Bloom's marrow mobilisation (0..1): clamp((now - tonic time) / 48 game hours) (ECONOMY 8.3)."""
    t = num(now, 0.0)
    return clamp((t - num(t0, t)) / BLOOM_MOB_S, 0.0, 1.0)


def bloom_curve(t0, now):
    """The Mobilisation curve widget's value: {"pts" (game hours since the tonic, mobilisation: the 48 gh ramp and the
    4 gh collection), "now" (game hours since the tonic), "v" (bloom_mob now)}."""
    t = num(now, 0.0)
    a = num(t0, t)
    h_mob = BLOOM_MOB_S / GAME_HOUR
    return {"pts": [[0.0, 0.0], [h_mob, 1.0], [h_mob + BLOOM_COLLECT_S / GAME_HOUR, 1.0]],
            "now": round_d((t - a) / GAME_HOUR, 2), "v": bloom_mob(a, t)}


def galvanic_q(stamina, strain):
    """A Galvanic cell's quality: (0.4 + 0.6 stamina) x (1 - clamp((strain - 0.5) / 0.2)) (ECONOMY 2.5.1)."""
    return _z((0.4 + 0.6 * c01(stamina)) * (1.0 - clamp((num(strain, 0.0) - 0.5) / 0.2, 0.0, 1.0)))


def galvanic_power(cells):
    """The Galvanic String's power: 0.075 x closed cells x the weakest cell's quality.  cells: one entry a seat - a
    number (a closed cell of that quality, 0..1; quality 0 is a cell that shunted itself at strain 0.7, ECONOMY 2.5.1:
    not counted, the string runs on), None or anything else (bridged, empty or shunted: not counted), False (a seat
    her will opened: the string drops, 0)."""
    if not isinstance(cells, (list, tuple)):
        return 0.0
    n = 0
    q = 1.0
    for c in cells:
        if c is False:
            return 0.0
        f = num(c)
        if f is None or not f > 0.0:
            continue
        n += 1
        q = _mn(q, c01(f))
    return _z(GALVANIC_CELL * n * q) if n > 0 else 0.0


def throughput(rhythm):
    """Every output's rhythm factor: 0.85 + 0.25 x rhythm (x0.85 .. x1.10; ECONOMY 2.7)."""
    return _z(0.85 + 0.25 * c01(rhythm))


def lung_rhythm(rhythm0, ease):
    """The rhythm line as the Choir Lung passes it on: the pacers' own rhythm x (0.75 + 0.25 ease) - easing the lung
    slows the factory's clock (x0.9 at its floor 0.6) and never her breath (audit F5)."""
    return _z(c01(rhythm0) * (0.75 + 0.25 * clamp(num(ease, 1.0), 0.6, 1.0)))


def lavage_air_c(air):
    """The Lavage's warm-air arches in whole degrees C: 45 x air (1.0 = 45 C, its procedure's cap); the player's cap
    0.89 holds them at 40 C (integration F-8), so a player's dial never adds heat over 40 C."""
    return round_d(LAVAGE_AIR_C * clamp(num(air, 0.6), 0.0, 1.0), 0)


# ----------------------------------------------------------------------------------------------------- loads (the toll)
FLAG = "flag"
_TIME = (0.0, -1e12, 1e12)
# kind -> the inputs its load and projection read: name -> (default, lo, hi) or FLAG.  Dials carry their id, the
# hive's setting as the default and the range of their safe sweep (CONTROLS 4.x; the Lavage's `air` the hive's own
# 0.6-1.0, the player's dial stopping at LAVAGE_AIR_CAP); a rate is relative (1 = the kind's base rate at the hive's
# setting) unless its name says the unit (hoarse_rate, hush_rate, bone_rate: per game hour; rate in the frame: ml a game
# hour), and defaults to the hive's rate, so a missing or junk rate never under-reports her toll; her state (temp,
# hunger, energy, ...) defaults to a rested woman's; times are clock s (held_for: since she was put in; end_t / now: her
# session's end and now; the Maw's t: real s since she was taken in); flags default False.
IN = {
    "carousel": {"lancet": (5.0, 1.0, 5.0), "horn": (1.0, 0.4, 1.0), "grip": (1.0, 0.4, 1.0), "bell": (1.0, 0.2, 1.0),
                 "halted": FLAG, "locked": FLAG, "muted": FLAG},
    "tally": {},
    "shelfward": {"temp": (36.6, 25.0, 45.0), "hunger": (0.0, 0.0, 1.0), "thirst": (0.0, 0.0, 1.0),
                  "lamp": (18.0, 18.0, 22.0)},
    "censer": {"thr": (0.6, 0.6, 0.95), "disq": (0.0, 0.0, 1.0)},
    "carillon": {},
    "lavage": {"floor": (0.5, 0.2, 0.5), "air": (0.6, 0.6, 1.0), "vap": (35.0, 35.0, 38.0), "halted": FLAG},
    "drover": {"pace": (0.9, 0.3, 0.9), "own": (1.1, 0.0, 1.1), "tone": (0.8, 0.0, 1.0), "resting": FLAG},
    "consoler": {"hush_rate": (CONSOLER_HUSH, 0.0, 0.2), "plain": FLAG, "silent": FLAG},
    "mimic": {"booth": (1.0, 0.2, 1.0), "covered": FLAG, "idle": FLAG},
    "lexicon": {"hoarse_rate": (LEXICON_HOARSE, 0.0, 0.5), "resting": FLAG},
    "ignition": {"field": (1.0, 0.0, 1.0), "grounded": FLAG},
    "lung": {"held_for": (0.0, 0.0, 1e7), "ease": (1.0, 0.6, 1.0), "rhythm0": (0.6, 0.0, 1.0), "unmasked": FLAG},
    "orrery": {"gov": (1.0, 0.3, 1.0), "power": (1.0, 0.0, 1.0), "hb": (0.0, 0.0, 1.0), "ml": (0.0, 0.0, 1e5),
               "cap": (ORRERY_CAP_ML, 0.0, 1e5), "end_t": _TIME, "now": _TIME, "clamped": FLAG},
    "spinneret": {"clamp": (1.0, 0.3, 1.0), "power": (1.0, 0.0, 1.0), "plt": (0.0, 0.0, 1.0), "end_t": _TIME,
                  "now": _TIME, "braked": FLAG},
    "thorn": {"temp": (36.6, 30.0, 45.0), "flow": (1.0, 0.4, 1.0), "power": (1.0, 0.0, 1.0), "pressing": FLAG,
              "dose_due": FLAG},
    "bellows": {"press": (1.0, 0.3, 1.0), "wave": (1.0, 0.3, 1.0), "power": (1.0, 0.0, 1.0),
                "ml": (0.0, 0.0, BELLOWS_CAP_ML), "end_t": _TIME, "now": _TIME, "stopped": FLAG},
    "bloom": {"clamp": (1.0, 0.3, 1.0), "power": (1.0, 0.0, 1.0), "ache": (0.0, 0.0, 1.0), "collecting": FLAG},
    "orchard": {"warm": (36.6, 36.6, 36.9)},
    "arbour": {"cage": (1.0, 0.0, 1.0), "sed": (0.0, 0.0, 1.0), "healer": FLAG},
    "inmost": {"held_for": (0.0, 0.0, 1e7), "warm": (36.6, 36.6, 36.9)},
    "lattice": {"head": (0.0, 0.0, 1.0), "energy": (1.0, 0.0, 1.0)},
    "murmur": {"hoarse_rate": (MURMUR_HOARSE, 0.0, 0.5), "resting": FLAG},
    "galvanic": {"drain": (1.0, 0.0, 1.0), "warm": (34.0, 34.0, 38.0), "bridged": FLAG},
    "stepmill": {"drum": (1.0, 0.4, 1.0), "rate": (1.0, 0.0, 2.0), "still": FLAG},
    "galley": {"stroke": (1.0, 0.4, 1.0), "rate": (1.0, 0.0, 2.0), "shipped": FLAG},
    "yoke": {"bias": (1.0, 0.4, 1.0), "rate": (1.0, 0.0, 2.0), "level": FLAG},
    "palate": {"nausea": (0.0, 0.0, 1.0), "hush": (1.0, 0.0, 2.0)},
    "somnarium": {"dim": (1.0, 0.1, 1.0), "warm": (36.6, 36.6, 36.9)},
    "mindseye": {"rate": (1.0, 0.0, 2.0), "resting": FLAG},
    "mirrorhands": {"rate": (1.0, 0.0, 2.0), "resting": FLAG},
    "throatway": {},
    "vigil": {"eye": (1.0, 0.0, 2.0), "drain": (1.0, 0.0, 2.0), "hooded": FLAG},
    "ganglion": {"rate": (1.0, 0.0, 2.0), "damp": (0.0, 0.0, 1.0), "shunted": FLAG},
    "berth": {},
    "frame": {"pumps": (1.0, 0.3, 1.0), "rate": (FRAME_ML, 0.0, 300.0), "halted": FLAG},
    "cocoon": {"leach": (1.0, 0.3, 1.0), "bone_rate": (COCOON_LEACH, 0.0, 0.2), "bone": (1.0, COCOON_FLOOR, 1.0),
               "end_t": _TIME, "now": _TIME},
    "cradle": {"rate": (1.0, 0.0, 2.0), "purged": FLAG},
    "loom": {"pace": (1.0, 0.4, 1.0), "rate": (1.0, 0.0, 2.0), "resting": FLAG},
    "memory": {"filaments": (1.0, 0.3, 1.0), "rate": (1.0, 0.0, 2.0), "still": FLAG},
    "organ": {"hoarse_rate": (ORGAN_HOARSE, 0.0, 0.5), "resting": FLAG},
    "dynamo": {"pace": (1.0, 0.4, 1.0), "rate": (1.0, 0.0, 2.0)},
    "maw": {"t": (0.0, 0.0, 1e6)},
    "echo": {"bell": (1.0, 0.3, 1.0), "rate": (1.0, 0.0, 2.0)},
    "vine": {},
    "skinvat": {},
    "rest": {},
    "nexus": {},
    # the Works (the transport's eight machines and the litters)
    "shunt": {},
    "hoist": {},
    "reacher": {},
    "stacks": {},
    "decanter": {},
    "sorter": {},
    "packer": {},
    "press": {},
    "litter": {},
}

# The kinds that hold nobody, and so put no load on anyone (CONTROLS 4.x: "Holds nobody", no `Kind.exposure`; the
# decisions' amendment: a fixture's effect reaches people through the factory - bands, haze, calls - never by holding
# anyone).  Their load is 0 whatever the values; the censer alone has a dial, and so a projection (its threshold mark).
NO_EXPOSURE = {
    "tally": "a fixture: holds nobody (the census counts what the bands report)",
    "censer": "a fixture: holds nobody (its haze reaches the ward's women as their own exposure)",
    "carillon": "a fixture: holds nobody (its calls reach the hushed through the factory)",
    "vine": "a fixture: holds nobody (it feeds the captives)",
    "skinvat": "a fixture: holds nobody (it grows the Masks' faces)",
    "rest": "a fixture: holds nobody (the Hollow's own wounded mend in it)",
    "nexus": "a fixture: holds nobody (the Cantor's dais)",
    "shunt": "a fixture: holds nobody (it halts and turns its way's racks)",
    "hoist": "a fixture: holds nobody (it lifts the crates)",
    "reacher": "a fixture: holds nobody (it carries cassettes over the hall)",
    "stacks": "a fixture: holds nobody (they keep the stocks and what was taken)",
    "decanter": "a fixture: holds nobody (it bottles the mains)",
    "sorter": "a fixture: holds nobody (it sorts the racks' vessels)",
    "packer": "a fixture: holds nobody (it walks the crates)",
    "press": "a fixture: holds nobody (it presses husks into plates)",
}


def _getter(kind, x):
    spec = IN[kind]
    src = x if isinstance(x, dict) else {}

    def g(k):
        sp = spec[k]
        v = src[k] if k in src else None
        if sp == FLAG:
            return _flag(v)
        return clamp(num(v, sp[0]), sp[1], sp[2])
    return g


def _zero(g):
    return 0.0


def _h_left(g):
    return _mx(g("end_t") - g("now"), 0.0) / GAME_HOUR


# Each formula is CONTROLS 4.x's "Load on her" (1.0 = the device working her at the hive's full rate); load() clamps it
# to 0..1.
def _l_carousel(g):
    if g("halted") or g("locked"):
        return 0.0
    bell = 0.0 if g("muted") else g("bell")
    return (g("lancet") / 5.0 + g("horn") + g("grip") + bell) / 4.0


def _l_shelfward(g):
    return _mx(_mx(_mx(36.0 - g("temp"), 0.0) / 2.0, g("hunger")), g("thirst"))


def _l_lavage(g):
    if g("halted"):
        return 0.0
    return 0.6 * g("floor") / 0.5 + 0.4 * _mx(0.0, lavage_air_c(g("air")) - 40.0) / 5.0


def _l_drover(g):
    if g("resting"):
        return 0.0
    return _mn(g("pace"), g("own")) / DROVER_CAP * (1.3 - g("tone"))


def _l_consoler(g):
    if g("silent"):
        return 0.0
    return g("hush_rate") / CONSOLER_HUSH * (0.5 if g("plain") else 1.0)


def _l_mimic(g):
    if g("idle"):
        return 0.0
    return 0.5 * g("booth") + 0.5 * (0.0 if g("covered") else 1.0)


def _l_hoarse(g):
    return 0.0 if g("resting") else g("hoarse_rate") / HOARSE_REF


def _l_ignition(g):
    return 0.0 if g("grounded") else g("field")


def _l_lung(g):
    return 0.0 if g("unmasked") else g("held_for") / LUNG_S


def _l_orrery(g):
    return 0.0 if g("clamped") else orrery_rate(g("gov"), g("power")) / ORRERY_ML


def _l_spinneret(g):
    return 0.0 if g("braked") else g("clamp") * power_f(g("power"))


def _l_thorn(g):
    press = g("flow") * power_f(g("power")) if g("pressing") else 0.0
    return _mx(_mx((g("temp") - 37.5) / 1.0, press), 1.0 if g("dose_due") else 0.0)


def _l_bellows(g):
    if g("stopped"):
        return 0.0
    return _mx(g("wave") * power_f(g("power")), g("press") * g("wave"))


def _l_bloom(g):
    draw = g("clamp") * power_f(g("power")) if g("collecting") else 0.0
    return _mx(draw, g("ache"))


def _l_arbour(g):
    return 0.0 if g("healer") else _mx(g("cage"), g("sed") / 0.3)


def _l_inmost(g):
    return g("held_for") / INMOST_S


def _l_lattice(g):
    return _mx(g("head") / 0.4, (1.0 - g("energy")) / 0.85)


def _l_galvanic(g):
    return 0.0 if g("bridged") else g("drain")


def _l_stepmill(g):
    return 0.0 if g("still") else g("drum") * g("rate")


def _l_galley(g):
    return 0.0 if g("shipped") else g("stroke") * g("rate")


def _l_yoke(g):
    return 0.0 if g("level") else g("bias") * g("rate")


def _l_palate(g):
    return _mx(g("nausea") / 0.4, g("hush"))


def _l_resting_rate(g):
    return 0.0 if g("resting") else g("rate")


def _l_vigil(g):
    return 0.0 if g("hooded") else _mx(g("eye"), g("drain"))


def _l_ganglion(g):
    return 0.0 if g("shunted") else g("rate") * (1.0 - g("damp"))


def _l_frame(g):
    return 0.0 if g("halted") else g("rate") * g("pumps") / FRAME_ML


def _l_cocoon(g):
    return g("leach") * g("bone_rate") / COCOON_LEACH


def _l_cradle(g):
    return 0.0 if g("purged") else g("rate")


def _l_loom(g):
    return 0.0 if g("resting") else g("pace") * g("rate")


def _l_memory(g):
    return 0.0 if g("still") else g("filaments") * g("rate")


def _l_dynamo(g):
    return g("pace") * g("rate")


def _l_maw(g):
    t = g("t")
    return (MAW_SEARCH_S - t) / MAW_SEARCH_S if t < MAW_SEARCH_S else 0.0


def _l_echo(g):
    return g("bell") * g("rate")


_LOAD = {
    "carousel": _l_carousel, "tally": _zero, "shelfward": _l_shelfward, "censer": _zero, "carillon": _zero,
    "lavage": _l_lavage, "drover": _l_drover, "consoler": _l_consoler, "mimic": _l_mimic, "lexicon": _l_hoarse,
    "ignition": _l_ignition, "lung": _l_lung, "orrery": _l_orrery, "spinneret": _l_spinneret, "thorn": _l_thorn,
    "bellows": _l_bellows, "bloom": _l_bloom, "orchard": _zero, "arbour": _l_arbour, "inmost": _l_inmost,
    "lattice": _l_lattice, "murmur": _l_hoarse, "galvanic": _l_galvanic, "stepmill": _l_stepmill, "galley": _l_galley,
    "yoke": _l_yoke, "palate": _l_palate, "somnarium": _zero, "mindseye": _l_resting_rate,
    "mirrorhands": _l_resting_rate, "throatway": _zero, "vigil": _l_vigil, "ganglion": _l_ganglion, "berth": _zero,
    "frame": _l_frame, "cocoon": _l_cocoon, "cradle": _l_cradle, "loom": _l_loom, "memory": _l_memory,
    "organ": _l_hoarse, "dynamo": _l_dynamo, "maw": _l_maw, "echo": _l_echo, "vine": _zero, "skinvat": _zero,
    "rest": _zero, "nexus": _zero,
    "shunt": _zero, "hoist": _zero, "reacher": _zero, "stacks": _zero, "decanter": _zero, "sorter": _zero, "packer": _zero,
    "press": _zero, "litter": _zero,
}
LOAD_KINDS = tuple(IN)


def load(kind, x=None):
    """The load on her (the panel's `toll`, 0..1) of a kind on the values x the panel holds (IN[kind] names them; junk
    reads as the default); None for a kind it does not know.  The kinds of NO_EXPOSURE, the care kinds (the Orchard,
    the Somnarium, the Transport Rack) and the Throatways are 0 whatever the values."""
    if not isinstance(kind, str) or kind not in _LOAD:
        return None
    return clamp(_LOAD[kind](_getter(kind, x)), 0.0, 1.0)


# the parts of a load that are her own state (a fever, an ache, the drug in her) read as they are; the machine's own pace
# beside them reads half: its ordinary pace is the middle of the gauge
_PACE = {
    "thorn": lambda g: _mx(_mx(g("temp") - 37.5, 0.5 * g("flow") * power_f(g("power")) if g("pressing") else 0.0),
                           0.5 if g("dose_due") else 0.0),
    "bloom": lambda g: _mx(0.5 * g("clamp") * power_f(g("power")) if g("collecting") else 0.0, g("ache")),
    "arbour": lambda g: 0.0 if g("healer") else _mx(0.5 * g("cage"), g("sed") / 0.3),
    "palate": lambda g: _mx(g("nausea") / 0.4, 0.5 * g("hush")),
}


def pace(kind, x=None):
    """How hard the machine works her, on the gauge's scale (0..1): 0.5 is the kind's ordinary pace - its load at the
    values of IN's defaults, the hive's own dials - and 1 twice that.  A load that is all her own state (the cold in her,
    how long she is held) has no ordinary pace and reads as it is.  load() stays the kinds' formula; this is what the
    player reads.  None for a kind it does not know."""
    if not isinstance(kind, str) or kind not in _LOAD:
        return None
    g = _getter(kind, x)
    if kind in _PACE:
        return clamp(_PACE[kind](g), 0.0, 1.0)
    usual = _LOAD[kind](_getter(kind, None))
    v = _LOAD[kind](g)
    return clamp(0.5 * v / usual if usual > 0.0 else v, 0.0, 1.0)


# ----------------------------------------------------------------------------------------------------- projections
# proj(kind, x): the toll at the values x and, while a dial is dragged (x with the dragged value), what the panel
# previews: "toll" always, "head" (the header gauge's ghost needle) where the dial moves it, and the dial's notes.  A
# kind that holds someone and has no dial projects its toll (and the Maw her seconds left).  The kind's procedure reads
# the same functions (one formula, two languages).
def _p_carousel(g):
    return {"conf": {"lancet": _z(g("lancet") / 5.0), "horn": g("horn"), "grip": g("grip"),
                     "bell": 0.0 if g("muted") else g("bell")}}


def _p_shelfward(g):
    return {"air": g("lamp")}


def _p_censer(g):
    return {"mark": g("thr"), "breathes": g("disq") >= g("thr")}


def _p_lavage(g):
    return {"head": g("vap"), "air_c": lavage_air_c(g("air"))}


def _p_drover(g):
    return {"head": g("pace"), "speed": _mn(g("pace"), g("own"))}


def _p_lung(g):
    r = lung_rhythm(g("rhythm0"), g("ease"))
    return {"rhythm": r, "head": throughput(r)}


def _p_orrery(g):
    out = orrery_proj(g("gov"), g("hb"), g("ml"), g("cap"), g("end_t"), g("now"), g("power"))
    out["head"] = out["draw"]
    return out


def _p_spinneret(g):
    rate = g("clamp") * power_f(g("power"))
    eff = 0.0 if g("braked") else rate
    plt = g("plt")
    h = _h_left(g)
    want = SPIN_PLT * eff * h
    gain = _mn(want, _mx(SPIN_PLT_STOP - plt, 0.0))
    left = h * GAME_HOUR
    if eff > 0.0 and gain < want:
        left = gain / (SPIN_PLT * eff) * GAME_HOUR
    return {"rate": _z(rate), "plt_end": _z(plt + gain), "plt_count": plt_count(plt + gain), "left_s": _z(left)}


def _p_thorn(g):
    return {"rate": _z(g("flow") * power_f(g("power")))}


def _p_bellows(g):
    rate = g("wave") * power_f(g("power"))
    eff = 0.0 if g("stopped") else rate
    ml = g("ml")
    gain = _mn(BELLOWS_ML * eff * _h_left(g), _mx(BELLOWS_CAP_ML - ml, 0.0))
    return {"rate": _z(rate), "squeeze": _z(g("press") * g("wave")), "head": _z(ml + gain)}


def _p_bloom(g):
    return {"rate": _z(g("clamp") * power_f(g("power")))}


def _p_warm(g):
    return {"temp": g("warm")}


def _p_galvanic(g):
    return {"trough": g("warm")}


def _p_somnarium(g):
    return {"canopy": g("dim"), "temp": g("warm")}


def _p_frame(g):
    return {"head": _z(g("rate") * g("pumps"))}


def _p_cocoon(g):
    return {"bone_end": _mx(g("bone") - g("bone_rate") * g("leach") * _h_left(g), COCOON_FLOOR)}


def _p_maw(g):
    return {"left_s": _mx(MAW_THROUGH_S - g("t"), 0.0)}


def _p_none(g):
    return {}


# every kind that holds someone (41) and the censer (a fixture with a dial), in CONTROLS' order, the Works' after them
_PROJ = {
    "carousel": _p_carousel, "shelfward": _p_shelfward, "censer": _p_censer, "lavage": _p_lavage, "drover": _p_drover,
    "consoler": _p_none, "mimic": _p_none, "lexicon": _p_none, "ignition": _p_none, "lung": _p_lung,
    "orrery": _p_orrery, "spinneret": _p_spinneret, "thorn": _p_thorn, "bellows": _p_bellows, "bloom": _p_bloom,
    "orchard": _p_warm, "arbour": _p_none, "inmost": _p_warm, "lattice": _p_none, "murmur": _p_none,
    "galvanic": _p_galvanic, "stepmill": _p_none, "galley": _p_none, "yoke": _p_none, "palate": _p_none,
    "somnarium": _p_somnarium, "mindseye": _p_none, "mirrorhands": _p_none, "throatway": _p_none, "vigil": _p_none,
    "ganglion": _p_none, "berth": _p_none, "frame": _p_frame, "cocoon": _p_cocoon, "cradle": _p_none,
    "loom": _p_none, "memory": _p_none, "organ": _p_none, "dynamo": _p_none, "maw": _p_maw, "echo": _p_none,
    "litter": _p_none,
}
PROJ_KINDS = tuple(_PROJ)        # 42: with NO_EXPOSURE, every one of the 56 (the censer in both)


def proj(kind, x=None):
    """The projection of a kind at the values x (a dragged dial's value in x): {"toll", ...the kind's notes}; a kind of
    NO_EXPOSURE without a dial gives {"toll": 0.0} alone; None for a kind it does not know."""
    t = load(kind, x)
    if t is None:
        return None
    out = {"toll": t}
    fn = _PROJ.get(kind)
    if fn is not None:
        out.update(fn(_getter(kind, x)))
    return out


def proj_carousel(x=None): return proj("carousel", x)
def proj_shelfward(x=None): return proj("shelfward", x)
def proj_censer(x=None): return proj("censer", x)
def proj_lavage(x=None): return proj("lavage", x)
def proj_drover(x=None): return proj("drover", x)
def proj_consoler(x=None): return proj("consoler", x)
def proj_mimic(x=None): return proj("mimic", x)
def proj_lexicon(x=None): return proj("lexicon", x)
def proj_ignition(x=None): return proj("ignition", x)
def proj_lung(x=None): return proj("lung", x)
def proj_orrery(x=None): return proj("orrery", x)
def proj_spinneret(x=None): return proj("spinneret", x)
def proj_thorn(x=None): return proj("thorn", x)
def proj_bellows(x=None): return proj("bellows", x)
def proj_bloom(x=None): return proj("bloom", x)
def proj_orchard(x=None): return proj("orchard", x)
def proj_arbour(x=None): return proj("arbour", x)
def proj_inmost(x=None): return proj("inmost", x)
def proj_lattice(x=None): return proj("lattice", x)
def proj_murmur(x=None): return proj("murmur", x)
def proj_galvanic(x=None): return proj("galvanic", x)
def proj_stepmill(x=None): return proj("stepmill", x)
def proj_galley(x=None): return proj("galley", x)
def proj_yoke(x=None): return proj("yoke", x)
def proj_palate(x=None): return proj("palate", x)
def proj_somnarium(x=None): return proj("somnarium", x)
def proj_mindseye(x=None): return proj("mindseye", x)
def proj_mirrorhands(x=None): return proj("mirrorhands", x)
def proj_throatway(x=None): return proj("throatway", x)
def proj_vigil(x=None): return proj("vigil", x)
def proj_ganglion(x=None): return proj("ganglion", x)
def proj_berth(x=None): return proj("berth", x)
def proj_frame(x=None): return proj("frame", x)
def proj_cocoon(x=None): return proj("cocoon", x)
def proj_cradle(x=None): return proj("cradle", x)
def proj_loom(x=None): return proj("loom", x)
def proj_memory(x=None): return proj("memory", x)
def proj_organ(x=None): return proj("organ", x)
def proj_dynamo(x=None): return proj("dynamo", x)
def proj_maw(x=None): return proj("maw", x)
def proj_echo(x=None): return proj("echo", x)
def proj_litter(x=None): return proj("litter", x)


# ----------------------------------------------------------------------------------------------------- one-way dials
def dial_range(cur, lim, dir):
    """The safe sweep of a one-way dial as [a, b]: [lim, cur] for a down dial (dir -1), [cur, lim] for an up dial (+1);
    a limit on the wrong side of cur collapses it to [cur, cur].  None for junk."""
    c = num(cur)
    m = num(lim)
    d = num(dir)
    if c is None or m is None or (d != -1.0 and d != 1.0):
        return None
    if d < 0.0:
        return [_mn(m, c), c]
    return [c, _mx(m, c)]


def dial_take(arg, cur, lim, dir, step=None, dec=2):
    """CONTROLS 3.3's dial rule, judged on the value at receipt: the new setting, or None for a bad argument (not a
    finite number, or past the limit).  A value on the wrong side of the current setting is clamped to it (the caller
    answers "nothing"); the value is snapped to the step's grid and rounded to dec, and never leaves [lim .. cur]."""
    r = dial_range(cur, lim, dir)
    a = num(arg)
    if r is None or a is None:
        return None
    m = num(lim)
    eps = 1e-9 * _mx(1.0, abs(m))
    if (num(dir) < 0.0 and a < m - eps) or (num(dir) > 0.0 and a > m + eps):
        return None
    c = num(cur)
    v = clamp(a, r[0], r[1])
    if v == c:
        return _z(c)
    st = num(step)
    if st is not None and st > 0.0:
        v = round_d(v / st, 0) * st
    v = round_d(v, _int_of(dec, 2, 0, 9))
    return clamp(v, r[0], r[1])


def hold_ok(held_s, hold_s):
    """A hold-to-confirm held long enough: held_s >= hold_s - HOLD_MARGIN (False for junk)."""
    a = num(held_s)
    b = num(hold_s)
    return a is not None and b is not None and a >= b - HOLD_MARGIN


# ----------------------------------------------------------------------------------------------------- hashes
def fnv1a32(s):
    """FNV-1a 32-bit of a string's UTF-16 code units (util.js strHash bit for bit; on ASCII keys - device ids, lock
    ids, log keys - the code units are the bytes).  TypeError for anything else."""
    if not isinstance(s, str):
        raise TypeError("fnv1a32 takes a string")
    h = 0x811c9dc5
    if s.isascii():
        for ch in s:
            h = ((h ^ ord(ch)) * 0x01000193) & 0xffffffff
    else:
        b = s.encode("utf-16-le", "surrogatepass")
        for i in range(0, len(b), 2):
            h = ((h ^ (b[i] | (b[i + 1] << 8))) * 0x01000193) & 0xffffffff
    return h


def _u32(v):
    """A seed as JavaScript's `>>> 0` reads it (truncated, modulo 2**32; NaN and Infinity 0); a string hashes."""
    if isinstance(v, str):
        return fnv1a32(v)
    f = _double(v)
    if f is None or not math.isfinite(f):
        return 0
    return int(f) & 0xffffffff


def _imul(x, y):
    return ((x & 0xffffffff) * (y & 0xffffffff)) & 0xffffffff


def mulberry32(seed):
    """util.js rng (mulberry32) bit for bit: a function returning floats in [0, 1), 2**-32 apart."""
    st = [_u32(seed)]

    def rand():
        a = (st[0] + 0x6D2B79F5) & 0xffffffff
        st[0] = a
        t = _imul(a ^ (a >> 15), 1 | a)
        t = ((t + _imul(t ^ (t >> 7), 61 | t)) & 0xffffffff) ^ t
        return ((t ^ (t >> 14)) & 0xffffffff) / 4294967296.0
    return rand


# ----------------------------------------------------------------------------------------------------- glyph locks
LOCK_TYPES = ("match", "order", "timing", "pins", "align")


def _int_of(v, d, lo, hi):
    f = num(v)
    if f is None:
        return d
    n = int(f)
    return lo if n < lo else hi if n > hi else n


def lock_key(seed, dev_id, lock_id, epoch):
    """"<seed & 0xffffffff>|<device id>|<lock id>|<epoch>" (CONTROLS 2.10); ids must be strings."""
    if not isinstance(dev_id, str) or not isinstance(lock_id, str):
        raise TypeError("lock_key takes string ids")
    return "%d|%s|%s|%d" % (_u32(seed), dev_id, lock_id, _int_of(epoch, 0, -2147483648, 2147483647))


def lock_pattern(seed, dev_id, lock_id, epoch, ltype, n=None, k=None):
    """The lock's pattern, derived from the hive's seed and never stored (CONTROLS 2.10): match - n (3) glyphs of k (6);
    order - a permutation of range(n) (3; Fisher-Yates); timing - the phase origin t0 in real s; align - n (2) targets
    in 0.15..0.85; pins - None (its pattern is the hive's call rows, judged by pins_ok); None for an unknown type."""
    key = lock_key(seed, dev_id, lock_id, epoch)
    if ltype == "timing":
        return (fnv1a32(key) % 2400) / 1000.0
    if ltype not in ("match", "order", "align"):
        return None
    rand = mulberry32(fnv1a32(key))
    if ltype == "match":
        kk = _int_of(k, 6, 1, 216)
        return [math.floor(rand() * kk) for _ in range(_int_of(n, 3, 1, 16))]
    if ltype == "order":
        p = list(range(_int_of(n, 3, 1, 16)))
        i = len(p) - 1
        while i >= 1:
            j = math.floor(rand() * (i + 1))
            p[i], p[j] = p[j], p[i]
            i -= 1
        return p
    return [round_d(0.15 + 0.7 * rand(), 2) for _ in range(_int_of(n, 2, 1, 16))]


def _seq_eq(pattern, arg):
    if not isinstance(pattern, (list, tuple)) or not isinstance(arg, (list, tuple)) or len(pattern) != len(arg):
        return False
    for p, a in zip(pattern, arg):
        x = num(a)
        if x is None or x != num(p):
            return False
    return True


def _bools(v, rows, cols):
    """A grid of booleans rows x cols from a flat list or a list of rows; None for anything else."""
    if not isinstance(v, (list, tuple)):
        return None
    if len(v) == rows and all(isinstance(r, (list, tuple)) for r in v):
        flat = [b for r in v for b in r]
        if any(len(r) != cols for r in v):
            return None
    else:
        flat = list(v)
    if len(flat) != rows * cols or any(not isinstance(b, bool) for b in flat):
        return None
    return [flat[i * cols:(i + 1) * cols] for i in range(rows)]


def pins_ok(rows, grid):
    """The Carillon's drum lock: every row differs from its original in >= 2 pins, no two rows are equal and every row
    keeps >= 2 pins.  rows: the original rows (lists of booleans); grid: the answer, flat or by rows."""
    if not isinstance(rows, (list, tuple)) or not rows or not isinstance(rows[0], (list, tuple)) or not rows[0]:
        return False
    nr, nc = len(rows), len(rows[0])
    orig = _bools(rows, nr, nc)
    ans = _bools(grid, nr, nc)
    if orig is None or ans is None:
        return False
    for i in range(nr):
        if sum(1 for j in range(nc) if ans[i][j] != orig[i][j]) < 2 or sum(1 for b in ans[i] if b) < 2:
            return False
        for j in range(i):
            if ans[i] == ans[j]:
                return False
    return True


def timing_phase(rt, t0, period=PHASE_PERIOD):
    """The timing ring's phase (0..1) at real time rt: ((rt - t0) / period) mod 1 (0 for junk)."""
    a = num(rt)
    b = num(t0)
    p = num(period)
    if a is None or b is None or p is None or p <= 0.0:
        return 0.0
    x = (a - b) / p
    if not math.isfinite(x):
        return 0.0
    return _z(x - math.floor(x))


def timing_ok(rt, t0, period=PHASE_PERIOD, win=TIMING_WIN):
    """A timing lock's press at real time rt is right: its phase within 0.5 +- win (the ring at its dimmest)."""
    if num(rt) is None or num(t0) is None or num(period) is None or num(period) <= 0.0:
        return False
    return abs(timing_phase(rt, t0, period) - 0.5) <= num(win, TIMING_WIN)


def timing_glow(rt, t0, period=PHASE_PERIOD):
    """The timing ring's brightness at real time rt (the clue the device and the panel draw): 0.78 + 0.22 at phase 0,
    0.78 - 0.22 at phase 0.5 - its dimmest, where timing_ok judges a press right - and a smooth wave between
    (smoothstep on |2 phase - 1|: + - * / only, so both languages draw the same; a slow swing of +-0.22, never a flash).
    CONTROLS 2.10's '0.78 + 0.22 sin' would be dimmest at phase 0.75, outside the judged window: every ring that shows a
    timing clue draws with this.  Junk reads as phase 0."""
    u = abs(2.0 * timing_phase(rt, t0, period) - 1.0)
    return _z(GLOW_MID + GLOW_SWING * (2.0 * (u * u * (3.0 - 2.0 * u)) - 1.0))


def align_quality(target, arg):
    """An align lock's quality: 1 - max|a - t| / 0.1, clamped 0..1 (each a clamped to 0..1; 0 for junk)."""
    if not isinstance(target, (list, tuple)) or not isinstance(arg, (list, tuple)) or not target \
            or len(target) != len(arg):
        return 0.0
    worst = 0.0
    for t, a in zip(target, arg):
        x = num(a)
        y = num(t)
        if x is None or y is None:
            return 0.0
        worst = _mx(worst, abs(clamp(x, 0.0, 1.0) - y))
    return clamp(1.0 - worst / ALIGN_SPAN, 0.0, 1.0)


def lock_ok(ltype, pattern, arg):
    """Is arg right for the lock: match / order - equal to the pattern; timing - pattern is t0, arg the real time of the
    press; pins - pattern the original rows (pins_ok); align - quality above 0."""
    if ltype in ("match", "order"):
        return _seq_eq(pattern, arg)
    if ltype == "timing":
        return timing_ok(arg, pattern)
    if ltype == "pins":
        return pins_ok(pattern, arg)
    if ltype == "align":
        return align_quality(pattern, arg) > 0.0
    return False


# ----------------------------------------------------------------------------------------------------- the glyph script
GLYPH_NUM0 = 216                 # 216..221: the numerals 0-5 (the Hollow count in sixes)
GLYPH_GAP = 222                  # a gap between words
GLYPH_MINUS = 223                # a minus sign
GLYPH_COUNT = 224


def glyph_word(key):
    """A fixed alien word for a log key, label or kind - the same in every hive: 2-4 composite glyphs (0..215).
    glyph_word("stutter") = [81, 211, 203, 81]; glyph_word("Morauveth-Ulm") = [103, 18]."""
    rand = mulberry32(fnv1a32(key))
    n = 2 + math.floor(rand() * 3)
    return [math.floor(rand() * 216) for _ in range(n)]


def glyph_num(x):
    """x rounded to an integer, base 6, most significant digit first, each digit 216 + d; 223 first if negative; at most
    6 digits (from 6**6 on, six 5s).  glyph_num(58) = [217, 219, 220]; glyph_num(-7) = [223, 217, 217]; junk reads 0.
    """
    f = num(x, 0.0)
    n = int(round_d(abs(f), 0))
    out = [GLYPH_MINUS] if f < 0.0 and n > 0 else []
    if n >= 46656:
        return out + [GLYPH_NUM0 + 5] * 6
    digits = []
    while True:
        digits.append(GLYPH_NUM0 + n % 6)
        n //= 6
        if n == 0:
            break
    return out + digits[::-1]


def glyph_line(key, nums=()):
    """A log line in glyphs: glyph_word(key), then for each number a gap (222) and glyph_num(n)."""
    out = glyph_word(key)
    for v in (nums if isinstance(nums, (list, tuple)) else ()):
        out.append(GLYPH_GAP)
        out.extend(glyph_num(v))
    return out


def glyph_parts(t):
    """A composite glyph token (0..215) split into its (top, middle, bottom) zone glyphs; None for any other token."""
    f = num(t)
    if f is None or f != int(f) or not 0 <= f < 216:
        return None
    n = int(f)
    return (n // 36, (n // 6) % 6, n % 6)


# The strokes (CONTROLS 2.13): a 5 x 5 grid, y down; a stroke is a polyline [[x, y], ..], {"ring": [cx, cy, r]} or
# {"dot": [cx, cy, r]}.  Top-band glyphs keep to rows 0-1, middle-band glyphs to row 2 (ticks 1.6-2.4, the ring
# 1.5-2.5), bottom-band glyphs to rows 3-4, so a composite splits back into its three parts by eye; a numeral is a ring
# holding 0-5 dots on a pentagon (0: the empty ring); the minus a bar.  Drawn only by the browser, in the hive green,
# never animated.
_PENT = ((2.0, 1.1), (2.856, 1.722), (2.529, 2.728), (1.471, 2.728), (1.144, 1.722))
GLYPHS = {
    "grid": 5,
    "top": (
        (((0, 0), (4, 0)),),
        (((0, 1), (2, 0), (4, 1)),),
        (((0, 0), (1, 1), (3, 1), (4, 0)),),
        (((1, 0), (1, 1)), ((3, 0), (3, 1))),
        (((0, 1), (4, 1)), ((2, 0), (2, 1))),
        (((0, 0), (4, 1)),),
    ),
    "mid": (
        (((0, 2), (4, 2)),),
        (((0, 2), (1.5, 2)), ((2.5, 2), (4, 2))),
        (((0, 2), (2, 2)), ((2, 1.6), (2, 2.4))),
        ({"ring": (2, 2, 0.5)},),
        (((1, 1.6), (3, 2.4)),),
        (((0, 2), (4, 2)), ((2, 1.6), (2, 2.4))),
    ),
    "bot": (
        (((0, 4), (4, 4)),),
        (((0, 3), (2, 4), (4, 3)),),
        (((0, 4), (1, 3), (3, 3), (4, 4)),),
        (((1, 3), (1, 4)), ((3, 3), (3, 4))),
        (((0, 3), (4, 3)), ((2, 3), (2, 4))),
        (((4, 3), (0, 4)),),
    ),
    "num": tuple(({"ring": (2, 2, 1.6)},) + tuple({"dot": (x, y, 0.25)} for x, y in _PENT[:d]) for d in range(6)),
    "minus": (((1, 2), (3, 2)),),
}


def glyph_strokes(t):
    """The strokes of a token: a composite's three zone glyphs, a numeral, the minus, or [] (the gap; junk)."""
    p = glyph_parts(t)
    if p is not None:
        return list(GLYPHS["top"][p[0]]) + list(GLYPHS["mid"][p[1]]) + list(GLYPHS["bot"][p[2]])
    f = num(t)
    if f is not None and f == int(f):
        if GLYPH_NUM0 <= f < GLYPH_NUM0 + 6:
            return list(GLYPHS["num"][int(f) - GLYPH_NUM0])
        if f == GLYPH_MINUS:
            return list(GLYPHS["minus"])
    return []


# ----------------------------------------------------------------------------------------------------- cosmetics
_HEX = re.compile(r"#[0-9a-fA-F]{6}")
COS_TYPES = ("color", "swatch", "range", "check", "enum")


def _is_color(v):
    return isinstance(v, str) and _HEX.fullmatch(v) is not None


def _cos_list(f):
    v = f.get("list")
    return list(v) if isinstance(v, (list, tuple)) else []


def _cos_range(f):
    lo = num(f.get("lo"), 0.0)
    hi = num(f.get("hi"), 1.0)
    return lo, _mx(hi, lo)


def cos_dec(f):
    """A range field's decimals: its own `dec` (0..6), else the fewest (0..6) that hold its step exactly; 2 without."""
    if isinstance(f, dict) and num(f.get("dec")) is not None:
        return _int_of(f.get("dec"), 2, 0, 6)
    st = num(f.get("step")) if isinstance(f, dict) else None
    if st is None or st <= 0.0:
        return 2
    for d in range(7):
        if abs(round_d(st, d) - st) < 1e-9:
            return d
    return 6


def _cos_clean(f, v):
    """v cleaned for the field f, or None when the field rejects it (CONTROLS 2.12; the Stand's junk rules)."""
    ty = f.get("type")
    if ty == "color":
        return v.lower() if _is_color(v) else None
    if ty == "swatch":
        if not _is_color(v):
            return None
        c = v.lower()
        return c if any(_is_color(s) and s.lower() == c for s in _cos_list(f)) else None
    if ty == "range":
        x = num(v)
        if x is None:
            return None
        lo, hi = _cos_range(f)
        return round_d(clamp(x, lo, hi), cos_dec(f))
    if ty == "check":
        if isinstance(v, bool):
            return v
        x = num(v)
        return (x == 1.0) if x is not None and (x == 0.0 or x == 1.0) else None
    if ty == "enum":
        return v if isinstance(v, str) and v in [s for s in _cos_list(f) if isinstance(s, str)] else None
    return None


def _cos_fields(fields):
    out = []
    seen = set()
    for f in (fields if isinstance(fields, (list, tuple)) else ()):
        if not isinstance(f, dict):
            continue
        k = f.get("k")
        if not isinstance(k, str) or not k or k in seen or f.get("type") not in COS_TYPES:
            continue
        seen.add(k)
        out.append(f)
    return out


def _cos_def(f):
    raw = f["def"] if "def" in f else f.get("default")
    v = _cos_clean(f, raw)
    if v is not None:
        return v
    ty = f["type"]
    if ty in ("color", "swatch"):
        lst = [s.lower() for s in _cos_list(f) if _is_color(s)]
        return lst[0] if lst else "#000000"
    if ty == "range":
        return round_d(_cos_range(f)[0], cos_dec(f))
    if ty == "check":
        return False
    lst = [s for s in _cos_list(f) if isinstance(s, str)]
    return lst[0] if lst else ""


def cos_default(fields):
    """Every declared field at its default (a field list as the spec's `cos`)."""
    return {f["k"]: _cos_def(f) for f in _cos_fields(fields)}


def clean_cos(fields, raw, cur=None):
    """(cfg, changed): exactly the declared keys - cur cleaned (missing or bad values at their defaults), then raw's
    accepted values over it; changed lists the keys that differ from cur, in field order.  raw that is not an object, or
    has more than 32 keys, changes nothing.  Fields: {"k", "type": color | swatch | range | check | enum, "def", "lo",
    "hi", "step", "dec", "list"} (CONTROLS 2.12)."""
    fs = _cos_fields(fields)
    base = {}
    for f in fs:
        k = f["k"]
        v = _cos_clean(f, cur[k]) if _own(cur, k) else None
        base[k] = _cos_def(f) if v is None else v
    out = dict(base)
    if isinstance(raw, dict) and len(raw) <= CFG_KEYS_MAX:
        for f in fs:
            k = f["k"]
            if k in raw:
                v = _cos_clean(f, raw[k])
                if v is not None:
                    out[k] = v
    return out, [f["k"] for f in fs if out[f["k"]] != base[f["k"]]]


# Whitespace trimmed from a preset name's ends (str.strip's and String.trim's together), and the code points a name may
# not hold: every one str.isprintable refuses but the space - controls, format characters, the other separators, lone
# surrogates, private use (Unicode 15.1) - and the noncharacters and unassigned code points of the blocks they sit in.
# Explicit tables, the same in both languages (str.isprintable and String.trim differ, and so do their Unicode versions).
_TRIM = frozenset([0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x1C, 0x1D, 0x1E, 0x1F, 0x20, 0x85, 0xA0, 0x1680, 0x2028, 0x2029,
                   0x202F, 0x205F, 0x3000, 0xFEFF] + list(range(0x2000, 0x200B)))
_NAME_BAD = ((0x0000, 0x001F), (0x007F, 0x00A0), (0x00AD, 0x00AD), (0x0600, 0x0605), (0x061C, 0x061C),
             (0x06DD, 0x06DD), (0x070F, 0x070F), (0x0890, 0x0891), (0x08E2, 0x08E2), (0x1680, 0x1680),
             (0x180E, 0x180E), (0x2000, 0x200F), (0x2028, 0x202F), (0x205F, 0x206F), (0x3000, 0x3000),
             (0xD800, 0xF8FF), (0xFEFF, 0xFEFF), (0xFFF9, 0xFFFB), (0xFFFE, 0xFFFF), (0x110BD, 0x110BD),
             (0x110CD, 0x110CD), (0x13430, 0x1343F), (0x1BCA0, 0x1BCA3), (0x1D173, 0x1D17A), (0xE0000, 0xE007F),
             (0xF0000, 0x10FFFF))


def _name_cp_ok(c):
    for lo, hi in _NAME_BAD:
        if c < lo:
            return True
        if c <= hi:
            return False
    return True


def preset_name(raw):
    """A preset's name: a string of 1..24 printable characters once its ends are trimmed, or None (the Stand's rule:
    str.strip, then str.isprintable - the space allowed inside, no other separator, control or format character)."""
    if not isinstance(raw, str):
        return None
    cps = [ord(ch) for ch in raw]
    a, b = 0, len(cps)
    while a < b and cps[a] in _TRIM:
        a += 1
    while b > a and cps[b - 1] in _TRIM:
        b -= 1
    cps = cps[a:b]
    if not 1 <= len(cps) <= PRESET_NAME_MAX or not all(_name_cp_ok(c) for c in cps):
        return None
    return "".join(chr(c) for c in cps)


# ----------------------------------------------------------------------------------------------------- pm: sources
# The functions a widget source may name as `pm:<fn>(...)` (CONTROLS 2.5): computed on the server for the value and in
# the browser for previews (panel_math.js FUNCS holds the same names).
FUNCS = {
    "round_d": round_d, "band": band, "load_word": load_word, "dia_of": dia_of, "hb_gdl": hb_gdl,
    "plt_count": plt_count, "power_f": power_f, "orrery_rate": orrery_rate, "orrery_proj": orrery_proj,
    "thorn_titre": thorn_titre, "titre_curve": titre_curve, "bloom_mob": bloom_mob, "bloom_curve": bloom_curve,
    "galvanic_q": galvanic_q, "galvanic_power": galvanic_power, "throughput": throughput, "lung_rhythm": lung_rhythm,
    "lavage_air_c": lavage_air_c, "load": load, "pace": pace, "proj": proj, "glyph_word": glyph_word, "glyph_num": glyph_num,
    "glyph_line": glyph_line,
}
