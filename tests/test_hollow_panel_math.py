"""The panel's shared pure maths, twinned (CONTROLS 6.2 and 7.1's I-PARITY; integration N-15; audit F5): the server's
sentient/hollow/panel_math.py and the browser's web/js/hollow/panel_math.js run on the same JSON inputs and must give the
same answers bit for bit (-0 and NaN told apart from 0; a TypeError where the other throws one):

  * round_d on exact halves for 0-3 decimals, random values and junk; num, c01, clamp; every band on a grid through
    its marks and junk; dia_of, hb_gdl, plt_count; power_f, throughput, lung_rhythm, lavage_air_c, galvanic_q,
    galvanic_power, orrery_rate, orrery_proj, thorn_titre, titre_curve, bloom_mob, bloom_curve on grids and junk;
  * every kind's load (all 56) and projection (proj, and proj_<kind> for the 42 kinds that hold someone or have a dial)
    on a grid of each input over its range, its edges and beyond, random contexts and junk;
  * dial_range and dial_take over every dial of CONTROLS 4.x, hold_ok;
  * fnv1a32 on 500 ASCII keys (and non-ASCII ones), mulberry32's first 1000 values for 50 seeds - and both against
    web/js/util.js's strHash and rng themselves;
  * lock_key and lock_pattern (match, order, timing, align) for 200 keys, lock_ok, pins_ok, timing_phase, timing_ok,
    timing_glow, align_quality; glyph_word, glyph_num, glyph_line, glyph_parts, glyph_strokes;
  * clean_cos on every field type with the Display Stand's junk list (test_display_stand.clean_cases's values),
    cos_default, cos_dec and preset_name (with every format and separator character among the names);
  * -0.0 in each argument of every function the modules export (a sign one twin keeps and the other drops);
  * the constants and tables (EXPOSURE, BANDS, IN, NO_EXPOSURE, GLYPHS, ...), FUNCS, and that the two modules export
    the same names.

Besides, in Python: panel_math.py imports nothing of the game (and panel_math.js nothing at all); the design's worked
examples (glyph words, glyph numbers, lock patterns, unit marks); every kind's load at values worked by hand from its
CONTROLS 4.x line (KNOWN_LOAD: all 56 kinds, each term, divisor and stop flag counting at some point) and the
projections' notes at theirs (KNOWN_PROJ, PROJ_KEYS), every input of every kind pinned by one of those rows - so a
formula changed the same way in both twins fails; every one of the 56 kinds is covered - a load for
each, a projection for each that holds someone or has a dial, and the fifteen that hold nobody in NO_EXPOSURE (the kinds
CONTROLS 4.x and the Works' design say hold nobody, exactly), whose load is 0 on every input; every dial is an input with the dial's own
range; F5 (no `paced` exposure, no pacing input, the Lung's ease never reaches her load) and F3 (`held_after` is an
exposure component); every load stays in 0..1 and never rises while any dial moves its safe way through its whole sweep;
every projection's toll is its load; dial_take never leaves the safe sweep; the timing ring is dimmest where a press is
judged right; preset_name refuses exactly what str.isprintable refuses (the space allowed); the glyph strokes keep their
zones.

    python tests/test_hollow_panel_math.py       (< 5 s; without Node.js the parity part prints a skip line)
"""
import ast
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
import time
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
FAILS = []
T0 = time.time()

from sentient.hollow import panel_math as P   # noqa: E402


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def note(what):
    print("     " + what, flush=True)


# CONTROLS 4.1-4.4, in its order: the 33 new kinds and the 14 of v1
KINDS47 = ("carousel", "tally", "shelfward", "censer", "carillon", "lavage", "drover", "consoler", "mimic", "lexicon",
           "ignition", "lung", "orrery", "spinneret", "thorn", "bellows", "bloom", "orchard", "arbour", "inmost",
           "lattice", "murmur", "galvanic", "stepmill", "galley", "yoke", "palate", "somnarium", "mindseye",
           "mirrorhands", "throatway", "vigil", "ganglion", "berth", "frame", "cocoon", "cradle", "loom", "memory",
           "organ", "dynamo", "maw", "echo", "vine", "skinvat", "rest", "nexus")
# the Works' nine after them (the design of the factory's transport, 6 and 7): eight machines that hold nobody, and the litter
WORKS = ("shunt", "hoist", "reacher", "stacks", "decanter", "sorter", "packer", "press", "litter")
KINDS = KINDS47 + WORKS
# the places each kind holds (CONTROLS 4.x "Holds"; 0: a fixture, "Holds nobody")
HOLDS = {"carousel": 6, "tally": 0, "shelfward": 10, "censer": 0, "carillon": 0, "lavage": 4, "drover": 6, "consoler": 1,
         "mimic": 1, "lexicon": 1, "ignition": 4, "lung": 6, "orrery": 1, "spinneret": 1, "thorn": 1, "bellows": 1,
         "bloom": 1, "orchard": 6, "arbour": 2, "inmost": 1, "lattice": 6, "murmur": 1, "galvanic": 8, "stepmill": 6,
         "galley": 8, "yoke": 2, "palate": 1, "somnarium": 4, "mindseye": 1, "mirrorhands": 1, "throatway": 1,
         "vigil": 1, "ganglion": 1, "berth": 1, "frame": 1, "cocoon": 1, "cradle": 1, "loom": 1, "memory": 1,
         "organ": 1, "dynamo": 3, "maw": 1, "echo": 1, "vine": 0, "skinvat": 0, "rest": 0, "nexus": 0,
         "shunt": 0, "hoist": 0, "reacher": 0, "stacks": 0, "decanter": 0, "sorter": 0, "packer": 0, "press": 0, "litter": 1}
# every one-way dial of CONTROLS 4.x: (kind, dial, hive's setting, limit, step, dir); the Memory Loom's is `filaments`
# (decisions D-6: the dial CONTROLS 4.4.6 names for needles)
DIALS = (("carousel", "lancet", 5.0, 1.0, 1.0, -1), ("carousel", "horn", 1.0, 0.4, 0.1, -1),
         ("carousel", "grip", 1.0, 0.4, 0.1, -1), ("carousel", "bell", 1.0, 0.2, 0.1, -1),
         ("shelfward", "lamp", 18.0, 22.0, 0.5, 1), ("censer", "thr", 0.6, 0.95, 0.05, 1),
         ("lavage", "vap", 35.0, 38.0, 0.5, 1), ("lavage", "air", 0.6, 1.0, 0.05, 1),
         ("lavage", "floor", 0.5, 0.2, 0.05, -1), ("drover", "pace", 0.9, 0.3, 0.05, -1),
         ("mimic", "booth", 1.0, 0.2, 0.1, -1), ("lung", "ease", 1.0, 0.6, 0.05, -1),
         ("orrery", "gov", 1.0, 0.3, 0.05, -1), ("spinneret", "clamp", 1.0, 0.3, 0.05, -1),
         ("thorn", "flow", 1.0, 0.4, 0.05, -1), ("bellows", "press", 1.0, 0.3, 0.05, -1),
         ("bellows", "wave", 1.0, 0.3, 0.05, -1), ("bloom", "clamp", 1.0, 0.3, 0.05, -1),
         ("orchard", "warm", 36.6, 36.9, 0.1, 1), ("arbour", "cage", 1.0, 0.5, 0.05, -1),
         ("inmost", "warm", 36.6, 36.9, 0.1, 1), ("galvanic", "warm", 34.0, 38.0, 0.5, 1),
         ("stepmill", "drum", 1.0, 0.4, 0.05, -1), ("galley", "stroke", 1.0, 0.4, 0.05, -1),
         ("yoke", "bias", 1.0, 0.4, 0.05, -1), ("somnarium", "dim", 1.0, 0.1, 0.1, -1),
         ("somnarium", "warm", 36.6, 36.9, 0.1, 1), ("ganglion", "damp", 0.0, 1.0, 0.1, 1),
         ("frame", "pumps", 1.0, 0.3, 0.05, -1), ("cocoon", "leach", 1.0, 0.3, 0.05, -1),
         ("loom", "pace", 1.0, 0.4, 0.05, -1), ("memory", "filaments", 1.0, 0.3, 0.05, -1),
         ("dynamo", "pace", 1.0, 0.4, 0.05, -1), ("echo", "bell", 1.0, 0.3, 0.05, -1))
PLAYER_CAP = {("lavage", "air"): P.LAVAGE_AIR_CAP}      # integration F-8: the player's air dial stops at 0.89 (40 C)
# the flags that are the hive's own procedure states (a press day, a dose due, a collection), not a care verb or a stop
PROC_FLAGS = {("thorn", "pressing"), ("thorn", "dose_due"), ("bloom", "collecting")}
# a span for the inputs whose range is open-ended (times, volumes): where their grid and random values fall
SPAN = {"held_for": (0.0, 800.0), "t": (0.0, 8.0), "ml": (0.0, 400.0), "cap": (0.0, 400.0)}

# ---------------------------------------------------------------------------------------------------- known values
# Every kind's load worked by hand from its CONTROLS 4.x "Load on her" line (quoted with each kind), at points where each
# term, divisor and stop flag of the line counts: a formula changed the same way in both twins - which the parity check
# cannot see - fails here, and the parity check carries these values to the browser (the rows' x are among its cases).
# A rate is relative (1 = the hive's rate) unless its name gives the unit (hoarse_rate, hush_rate, bone_rate: a game
# hour; the frame's rate: ml a game hour); x leaves the other inputs at their defaults (the hive's settings, a rested
# woman); held_for and the session times are clock s (GH: the game hour, the game's 50 s).  Where CONTROLS leaves a
# reading open the module's documented reading is pinned, marked "(module)".
GH = 50.0
KNOWN_LOAD = {
    "carousel": ("(lancet/5 + horn + grip + bell) / 4, x0 while halted or locked (4.1.1); a muted bell counts 0 (module)",
                 [({}, 1.0), ({"lancet": 1.0, "horn": 0.4, "grip": 0.4, "bell": 0.2}, 0.3), ({"lancet": 4.0}, 0.95),
                  ({"lancet": 2.0, "horn": 0.6, "grip": 0.8, "bell": 0.4}, 0.55), ({"halted": True}, 0.0),
                  ({"locked": True}, 0.0), ({"muted": True}, 0.75)]),
    "tally": ("0: a fixture, holds nobody (4.1.2)", [({}, 0.0)]),
    "shelfward": ("max(cold/2, hunger, thirst); cold: degrees under 36.0 C (4.1.3, 3.4)",
                  [({}, 0.0), ({"temp": 35.0}, 0.5), ({"temp": 34.0}, 1.0), ({"temp": 35.5, "hunger": 0.4}, 0.4),
                   ({"temp": 35.5, "thirst": 0.2}, 0.25), ({"hunger": 0.3, "thirst": 0.7}, 0.7)]),
    "censer": ("0: a fixture, holds nobody (4.1.4)", [({}, 0.0), ({"thr": 0.95, "disq": 1.0}, 0.0)]),
    "carillon": ("0: a fixture, holds nobody (4.1.5)", [({}, 0.0)]),
    "lavage": ("0.6 x floor/0.5 + 0.4 x max(0, air_c - 40)/5, x0 while halted; air_c: 45 C x air, whole degrees (4.1.6)",
               [({}, 0.6), ({"floor": 0.2}, 0.24), ({"air": 1.0}, 1.0), ({"air": 0.89}, 0.6),
                ({"floor": 0.25, "air": 0.95}, 0.54), ({"halted": True, "air": 1.0}, 0.0)]),
    "drover": ("speed/1.1 x (1.3 - tone), x0 while she rests; speed: the ring's pace or her own, the slower (4.1.7)",
               [({}, 9.0 / 22.0), ({"pace": 0.55, "tone": 0.3}, 0.5), ({"own": 0.44, "tone": 0.3}, 0.4),
                ({"tone": 0.0}, 1.0), ({"resting": True}, 0.0)]),
    "consoler": ("hush rate / 0.02 x (0.5 if plain, 0 if silent) (4.1.8)",
                 [({}, 1.0), ({"hush_rate": 0.01}, 0.5), ({"hush_rate": 0.01, "plain": True}, 0.25),
                  ({"hush_rate": 0.016, "plain": True}, 0.4), ({"silent": True}, 0.0)]),
    "mimic": ("0.5 x booth + 0.5 x (0 if covered else 1) while the session runs (4.1.9)",
              [({}, 1.0), ({"booth": 0.2}, 0.6), ({"booth": 0.6, "covered": True}, 0.3), ({"idle": True}, 0.0)]),
    "lexicon": ("hoarse rate / 0.06, x0 while resting (4.1.10); the hive's own 0.08 a game hour reads at the limit",
                [({"hoarse_rate": 0.03}, 0.5), ({"hoarse_rate": 0.045}, 0.75), ({}, 1.0), ({"resting": True}, 0.0)]),
    "ignition": ("her field rate (0 grounded) (4.1.11)", [({"field": 0.35}, 0.35), ({}, 1.0), ({"grounded": True}, 0.0)]),
    "lung": ("time held / 8 game hours, x0 unmasked (4.1.12 re-derived without pacing: audit F5, the errata)",
             [({}, 0.0), ({"held_for": 4 * GH}, 0.5), ({"held_for": 2 * GH, "ease": 0.6}, 0.25),
              ({"held_for": 8 * GH}, 1.0), ({"held_for": 4 * GH, "unmasked": True}, 0.0)]),
    "orrery": ("draw ml/h / 58 (x0 clamped); draw: 58 x gov x the power factor, P/0.6 below 0.6 (4.2.1, 2.15; ECONOMY 2.5)",
               [({}, 1.0), ({"gov": 0.6}, 0.6), ({"gov": 0.5, "power": 0.3}, 0.25), ({"clamped": True}, 0.0)]),
    "spinneret": ("draw rate / the hive's rate (x0 braked); the rate: clamp x the power factor (4.2.2)",
                  [({"clamp": 0.4}, 0.4), ({"clamp": 0.5, "power": 0.3}, 0.25), ({"braked": True}, 0.0)]),
    "thorn": ("max((temp - 37.5)/1.0, press rate/hive's, a dose due within the hour) (4.2.3)",
              [({}, 0.0), ({"temp": 38.0}, 0.5), ({"temp": 39.0}, 1.0), ({"pressing": True, "flow": 0.4}, 0.4),
               ({"pressing": True, "flow": 0.8, "power": 0.3}, 0.4), ({"flow": 0.8}, 0.0), ({"dose_due": True}, 1.0),
               ({"temp": 38.2, "pressing": True, "flow": 0.5}, 0.7)]),
    "bellows": ("max(draw rate/hive's, press x wave); the draw: wave x the power factor (4.2.4); x0 while the sleeves are "
                "stopped (module)",
                [({}, 1.0), ({"press": 0.5, "wave": 0.6}, 0.6), ({"wave": 0.5, "power": 0.3}, 0.5),
                 ({"press": 0.3, "wave": 0.6, "power": 0.3}, 0.3), ({"press": 0.3, "wave": 0.3}, 0.3),
                 ({"stopped": True}, 0.0)]),
    "bloom": ("max(draw rate/hive's, ache); a draw only while collecting: clamp x the power factor (4.2.5)",
              [({}, 0.0), ({"collecting": True, "clamp": 0.4}, 0.4), ({"ache": 0.3}, 0.3),
               ({"collecting": True, "clamp": 0.4, "ache": 0.7}, 0.7), ({"clamp": 0.9}, 0.0),
               ({"collecting": True, "clamp": 0.5, "power": 0.3}, 0.25)]),
    "orchard": ("0 (a care kind) (4.2.6)", [({}, 0.0), ({"warm": 36.9}, 0.0)]),
    "arbour": ("max(cage pressure, sedation/0.3) (4.2.7); the healer's place carries none (module)",
               [({}, 1.0), ({"cage": 0.6}, 0.6), ({"cage": 0.5, "sed": 0.21}, 0.7), ({"cage": 0.5, "sed": 0.6}, 1.0),
                ({"healer": True}, 0.0)]),
    "inmost": ("held time / 12 h (4.2.8)",
               [({}, 0.0), ({"held_for": 6 * GH}, 0.5), ({"held_for": 3 * GH}, 0.25), ({"held_for": 12 * GH}, 1.0)]),
    "lattice": ("max(head pain/0.4, (1 - energy)/0.85) (4.2.9)",
                [({}, 0.0), ({"head": 0.2, "energy": 1.0}, 0.5), ({"energy": 0.66}, 0.4),
                 ({"head": 0.1, "energy": 0.83}, 0.25)]),
    "murmur": ("hoarse rate / 0.06 (x0 resting) (4.2.10); the hive's own 0.08 a game hour reads at the limit",
               [({"hoarse_rate": 0.03}, 0.5), ({"hoarse_rate": 0.012}, 0.2), ({}, 1.0), ({"resting": True}, 0.0)]),
    "galvanic": ("her drain rate (0 bridged) (4.3.1)", [({}, 1.0), ({"drain": 0.45}, 0.45), ({"bridged": True}, 0.0)]),
    "stepmill": ("drum x (strain rate), x0 her stall still (4.3.2)",
                 [({}, 1.0), ({"drum": 0.5, "rate": 0.8}, 0.4), ({"drum": 0.4}, 0.4), ({"still": True}, 0.0)]),
    "galley": ("stroke x strain rate, x0 shipped (4.3.3)",
               [({}, 1.0), ({"stroke": 0.5, "rate": 0.6}, 0.3), ({"stroke": 0.4}, 0.4), ({"shipped": True}, 0.0)]),
    "yoke": ("bias x stroke rate, x0 level (4.3.4)",
             [({}, 1.0), ({"bias": 0.4, "rate": 1.5}, 0.6), ({"bias": 0.5}, 0.5), ({"level": True}, 0.0)]),
    "palate": ("max(nausea/0.4, home hush rate) (4.3.5)",
               [({}, 1.0), ({"nausea": 0.1, "hush": 0.0}, 0.25), ({"nausea": 0.1, "hush": 0.6}, 0.6),
                ({"nausea": 0.3, "hush": 0.5}, 0.75)]),
    "somnarium": ("0 (a care kind) (4.3.6)", [({}, 0.0), ({"dim": 0.1, "warm": 36.9}, 0.0)]),
    "mindseye": ("head pain rate (0 resting) (4.3.7)", [({}, 1.0), ({"rate": 0.35}, 0.35), ({"resting": True}, 0.0)]),
    "mirrorhands": ("hand strain rate (0 resting) (4.3.8)",
                    [({}, 1.0), ({"rate": 0.65}, 0.65), ({"resting": True}, 0.0)]),
    "throatway": ("0 (her trip is seconds) (4.3.9)", [({}, 0.0)]),
    "vigil": ("max(eye rate, energy drain) (0 hooded) (4.3.10)",
              [({}, 1.0), ({"eye": 0.3, "drain": 0.6}, 0.6), ({"eye": 0.7, "drain": 0.2}, 0.7), ({"hooded": True}, 0.0)]),
    "ganglion": ("nerve strain rate x (1 - damp) (0 shunted) (4.3.11)",
                 [({}, 1.0), ({"rate": 0.8, "damp": 0.5}, 0.4), ({"damp": 0.3}, 0.7), ({"shunted": True}, 0.0)]),
    "berth": ("0 (a care kind) (4.4.1)", [({}, 0.0)]),
    "frame": ("draw ml/h / 250 (0 halted); the draw: the procedure's ml a game hour x the pumps governor (4.4.2)",
              [({}, 1.0), ({"rate": 125.0}, 0.5), ({"pumps": 0.4}, 0.4), ({"rate": 200.0, "pumps": 0.5}, 0.4),
               ({"rate": 300.0}, 1.0), ({"halted": True}, 0.0)]),
    "cocoon": ("leach x bone rate / 0.03 (4.4.3)",
               [({}, 1.0), ({"leach": 0.5}, 0.5), ({"leach": 0.8, "bone_rate": 0.015}, 0.4)]),
    "cradle": ("hush rate (0 purged) (4.4.4)", [({}, 1.0), ({"rate": 0.45}, 0.45), ({"purged": True}, 0.0)]),
    "loom": ("pace x strain rate (0 resting) (4.4.5)",
             [({}, 1.0), ({"pace": 0.5, "rate": 0.9}, 0.45), ({"resting": True}, 0.0)]),
    "memory": ("filaments x reading rate (0 still) (4.4.6; the dial's id per decisions D-6)",
               [({}, 1.0), ({"filaments": 0.5, "rate": 0.6}, 0.3), ({"still": True}, 0.0)]),
    "organ": ("hoarse rate / 0.06 (0 resting) (4.4.7); its own rate 0.06 a game hour",
              [({}, 1.0), ({"hoarse_rate": 0.03}, 0.5), ({"resting": True}, 0.0)]),
    "dynamo": ("pace x strain rate (4.4.8)", [({}, 1.0), ({"pace": 0.5, "rate": 0.8}, 0.4), ({"pace": 0.4}, 0.4)]),
    "maw": ("4.4.9 names no formula: the share of its 2 s search still to run, 1 -> 0, then 0 (module)",
            [({}, 1.0), ({"t": 1.0}, 0.5), ({"t": 1.5}, 0.25), ({"t": 2.0}, 0.0), ({"t": 5.0}, 0.0)]),
    "echo": ("bell x forced-line rate (4.4.10)", [({}, 1.0), ({"bell": 0.5, "rate": 0.8}, 0.4), ({"bell": 0.3}, 0.3)]),
    "vine": ("0: a fixture, holds nobody (4.4.11)", [({}, 0.0)]),
    "skinvat": ("0: a fixture, holds nobody (4.4.12)", [({}, 0.0)]),
    "rest": ("0: a fixture, holds nobody (4.4.13)", [({}, 0.0)]),
    "nexus": ("0: a fixture, holds nobody (4.4.14)", [({}, 0.0)]),
    # (the Works: a machine that holds nobody loads nobody; the litter's ride loads her nothing until its package says more)
    "shunt": ("0: a fixture, holds nobody (the Works, 6)", [({}, 0.0)]),
    "hoist": ("0: a fixture, holds nobody (the Works, 6)", [({}, 0.0)]),
    "reacher": ("0: a fixture, holds nobody (the Works, 6)", [({}, 0.0)]),
    "stacks": ("0: a fixture, holds nobody (the Works, 6)", [({}, 0.0)]),
    "decanter": ("0: a fixture, holds nobody (the Works, 6)", [({}, 0.0)]),
    "sorter": ("0: a fixture, holds nobody (the Works, 6)", [({}, 0.0)]),
    "packer": ("0: a fixture, holds nobody (the Works, 6)", [({}, 0.0)]),
    "press": ("0: a fixture, holds nobody (the Works, 6)", [({}, 0.0)]),
    "litter": ("0: a passing kind, a ride of seconds (the Works, 7)", [({}, 0.0)]),
}
# The projections' notes worked by hand: the Orrery's session from 2.15 and 3.4 (290 ml at 58 ml a game hour is 5 game
# hours; at the governor's 0.6 it draws 34.8 ml/h - the 35 the gauge shows - to the same end time, so it takes less;
# sooner at her hb stop 0.25 = 11.0 g/dL or at the session's cap), the Spinneret's plt stop 0.35 (195 x 10^9/L), the
# Bellows' 300 ml, the Cocoon's bone floor 0.6, the Maw's 6 s, the rhythm line x0.9 at the Lung's floor (ECONOMY R7) and
# the dials' notes.  The session's time left is end_t - now (clock s).
KNOWN_PROJ = [
    ("carousel", {"lancet": 2.0, "horn": 0.6, "muted": True},
     {"toll": 0.5, "conf": {"lancet": 0.4, "horn": 0.6, "grip": 1.0, "bell": 0.0}}),
    ("shelfward", {"lamp": 20.5}, {"toll": 0.0, "air": 20.5}),
    ("censer", {"thr": 0.7, "disq": 0.75}, {"toll": 0.0, "mark": 0.7, "breathes": True}),
    ("censer", {"thr": 0.8, "disq": 0.75}, {"mark": 0.8, "breathes": False}),
    ("censer", {"thr": 0.75, "disq": 0.75}, {"breathes": True}),           # 4.1.4: the next at disquiet >= threshold
    ("lavage", {"vap": 36.5, "air": 0.89}, {"toll": 0.6, "head": 36.5, "air_c": 40.0}),
    ("lavage", {"air": 1.0}, {"toll": 1.0, "air_c": 45.0}),
    ("drover", {"pace": 0.5, "own": 0.4}, {"toll": 2.0 / 11.0, "head": 0.5, "speed": 0.4}),
    ("lung", {}, {"toll": 0.0, "rhythm": 0.6, "head": 1.0}),
    ("lung", {"rhythm0": 1.0, "ease": 0.6}, {"rhythm": 0.9, "head": 1.075}),
    ("orrery", {"end_t": 1250.0, "now": 1000.0},
     {"toll": 1.0, "head": 58.0, "draw": 58.0, "drawn": 290.0, "ml_end": 290.0, "hb_end": 0.2001, "hb_gdl": 11.6,
      "left_s": 250.0}),
    ("orrery", {"gov": 0.6, "end_t": 1250.0, "now": 1000.0},
     {"toll": 0.6, "head": 34.8, "draw": 34.8, "drawn": 174.0, "ml_end": 174.0, "hb_end": 0.12006, "hb_gdl": 12.5,
      "left_s": 250.0}),
    ("orrery", {"hb": 0.2, "end_t": 1250.0, "now": 1000.0},
     {"drawn": 5.0 / 0.069, "hb_end": 0.25, "hb_gdl": 11.0, "left_s": 5.0 / 0.069 / 58.0 * GH}),
    ("orrery", {"ml": 250.0, "end_t": 1250.0, "now": 1000.0},
     {"drawn": 40.0, "ml_end": 290.0, "hb_end": 0.0276, "hb_gdl": 13.5, "left_s": 40.0 / 58.0 * GH}),
    ("orrery", {"cap": 200.0, "end_t": 1250.0, "now": 1000.0},
     {"drawn": 200.0, "ml_end": 200.0, "hb_end": 0.138, "hb_gdl": 12.3, "left_s": 200.0 / 58.0 * GH}),
    ("orrery", {"power": 0.3, "end_t": 1250.0, "now": 1000.0},
     {"toll": 0.5, "draw": 29.0, "drawn": 145.0, "hb_end": 0.10005, "hb_gdl": 12.7, "left_s": 250.0}),
    ("spinneret", {"clamp": 0.5, "plt": 0.1, "end_t": 1500.0, "now": 1000.0},
     {"toll": 0.5, "rate": 0.5, "plt_end": 0.35, "plt_count": 195.0, "left_s": 312.5}),
    ("spinneret", {"end_t": 1100.0, "now": 1000.0}, {"rate": 1.0, "plt_end": 0.16, "plt_count": 252.0, "left_s": 100.0}),
    ("spinneret", {"braked": True, "plt": 0.1, "end_t": 1500.0, "now": 1000.0},
     {"toll": 0.0, "rate": 1.0, "plt_end": 0.1, "plt_count": 270.0, "left_s": 500.0}),
    ("spinneret", {"plt": 0.1, "end_t": 900.0, "now": 1000.0}, {"plt_end": 0.1, "left_s": 0.0}),
    ("thorn", {"flow": 0.5, "power": 0.3}, {"toll": 0.0, "rate": 0.25}),
    ("bellows", {"wave": 0.5, "press": 0.6, "ml": 100.0, "end_t": 1200.0, "now": 1000.0},
     {"toll": 0.5, "rate": 0.5, "squeeze": 0.3, "head": 170.0}),
    ("bellows", {"ml": 280.0, "end_t": 1200.0, "now": 1000.0}, {"head": 300.0}),
    ("bellows", {"stopped": True, "ml": 100.0, "end_t": 1200.0, "now": 1000.0},
     {"toll": 0.0, "rate": 1.0, "squeeze": 1.0, "head": 100.0}),
    ("bloom", {"clamp": 0.5, "power": 0.3}, {"toll": 0.0, "rate": 0.25}),
    ("orchard", {"warm": 36.8}, {"toll": 0.0, "temp": 36.8}),
    ("inmost", {"warm": 36.9}, {"toll": 0.0, "temp": 36.9}),
    ("galvanic", {"warm": 36.0}, {"toll": 1.0, "trough": 36.0}),
    ("somnarium", {"dim": 0.4, "warm": 36.7}, {"toll": 0.0, "canopy": 0.4, "temp": 36.7}),
    ("frame", {"rate": 250.0, "pumps": 0.4}, {"toll": 0.4, "head": 100.0}),
    ("cocoon", {"bone": 0.9, "leach": 0.5, "end_t": 1500.0, "now": 1000.0}, {"toll": 0.5, "bone_end": 0.75}),
    ("cocoon", {"bone": 0.7, "end_t": 1500.0, "now": 1000.0}, {"bone_end": 0.6}),
    ("cocoon", {"bone": 0.8, "end_t": 900.0, "now": 1000.0}, {"bone_end": 0.8}),
    ("maw", {"t": 1.5}, {"toll": 0.25, "left_s": 4.5}),
    ("maw", {"t": 7.0}, {"toll": 0.0, "left_s": 0.0}),
]
# the notes each projection gives besides the toll (a kind not named here gives the toll alone)
PROJ_KEYS = {"carousel": ("conf",), "shelfward": ("air",), "censer": ("mark", "breathes"), "lavage": ("head", "air_c"),
             "drover": ("head", "speed"), "lung": ("rhythm", "head"),
             "orrery": ("draw", "drawn", "ml_end", "hb_end", "hb_gdl", "left_s", "head"),
             "spinneret": ("rate", "plt_end", "plt_count", "left_s"), "thorn": ("rate",),
             "bellows": ("rate", "squeeze", "head"), "bloom": ("rate",), "orchard": ("temp",), "inmost": ("temp",),
             "galvanic": ("trough",), "somnarium": ("canopy", "temp"), "frame": ("head",), "cocoon": ("bone_end",),
             "maw": ("left_s",)}


def camel(name):
    return re.sub(r"_([a-z0-9])", lambda m: m.group(1).upper(), name)


def snake(name):
    return name if name.upper() == name else re.sub(r"([A-Z])", lambda m: "_" + m.group(1).lower(), name)


# ---------------------------------------------------------------------------------------------------- JSON both ways
def enc(v):
    """JSON-safe: NaN, +-Infinity and -0.0 as {"$num": ...} (both sides decode them); tuples as lists."""
    if isinstance(v, float):
        if v != v:
            return {"$num": "NaN"}
        if math.isinf(v):
            return {"$num": "Infinity" if v > 0 else "-Infinity"}
        if v == 0.0 and math.copysign(1.0, v) < 0:
            return {"$num": "-0"}
        return v
    if isinstance(v, dict):
        return {k: enc(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [enc(x) for x in v]
    return v


NONFIN = {"NaN": math.nan, "Infinity": math.inf, "-Infinity": -math.inf, "-0": -0.0}


def dec(v):
    if isinstance(v, dict):
        if set(v) == {"$num"}:
            return NONFIN[v["$num"]]
        return {k: dec(x) for k, x in v.items()}
    if isinstance(v, list):
        return [dec(x) for x in v]
    return v


def same(a, b):
    """Bit for bit: numbers as doubles (NaN equal to NaN, 0.0 not -0.0), tuples as lists, bools only as bools."""
    if isinstance(a, bool) or isinstance(b, bool):
        return isinstance(a, bool) and isinstance(b, bool) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        fa, fb = float(a), float(b)
        if fa != fa or fb != fb:
            return fa != fa and fb != fb
        return fa == fb and math.copysign(1.0, fa) == math.copysign(1.0, fb)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return set(a) == set(b) and all(same(a[k], b[k]) for k in a)
    return type(a) is type(b) and a == b


# ---------------------------------------------------------------------------------------------------- the inputs
JUNK = [math.nan, math.inf, -math.inf, "0.5", "x", "", True, False, None, [], [0.5], {}, {"x": 1}, -0.0, 10 ** 400,
        -10 ** 400, 10 ** 20, 1e308, -1e308, 5e-324]


def stand_values():
    """The Display Stand's junk list: every value test_display_stand.clean_cases sends alone (junk of every kind,
    out-of-range numbers, exact halves for each number of decimals, colours good and bad)."""
    try:
        import test_display_stand as TDS
        from sentient.sim import display_cfg as DC
        out, seen = [], set()
        for raw, base in TDS.clean_cases(DC):
            if isinstance(raw, dict) and len(raw) == 1 and base is None:
                v = next(iter(raw.values()))
                key = (type(v).__name__, repr(v))
                if key not in seen:
                    seen.add(key)
                    out.append(v)
        check(len(out) >= 60, "the Stand's junk list read from test_display_stand.clean_cases (%d values)" % len(out))
        return out
    except Exception as e:      # still run the rest on the local junk list
        check(False, "the Stand's junk list read from test_display_stand.clean_cases (%r)" % (e,))
        return list(JUNK)


def add(cases, fn, *args):
    cases.append([fn, list(args)])


_NONPRINT = []


def nonprintable():
    """Every code point Unicode assigns (this Python's version) that str.isprintable refuses, but the space."""
    if not _NONPRINT:
        cat = unicodedata.category
        _NONPRINT.extend(c for c in range(0x110000) if not chr(c).isprintable() and cat(chr(c)) != "Cn")
    return _NONPRINT


def kind_inputs(rnd, kind, junk=0.05):
    """A random context for a kind: every input inside (and a little beyond) its range, some junk."""
    x = {}
    spec = P.IN[kind]
    now = rnd.uniform(0.0, 1e5)
    for k, sp in spec.items():
        if rnd.random() < 0.15:
            continue
        if rnd.random() < junk:
            x[k] = rnd.choice(JUNK)
        elif sp == P.FLAG:
            x[k] = rnd.random() < 0.4
        elif k == "now":
            x[k] = now
        elif k == "end_t":
            x[k] = now + rnd.uniform(-200.0, 900.0)
        else:
            lo, hi = SPAN.get(k, sp[1:])
            span = hi - lo
            x[k] = rnd.uniform(lo - 0.1 * span, hi + 0.1 * span)
    return x


def input_grid(k, sp):
    """A grid over an input's range (or its SPAN when open-ended), its edges, the default and beyond."""
    d, lo, hi = sp
    glo, ghi = SPAN.get(k, (lo, hi))
    return [glo + (ghi - glo) * i / 10.0 for i in range(11)] + [lo, hi, d, lo - 1.0, hi + 1.0, hi + 1e9,
                                                                 lo - (ghi - glo) * 0.5]


def build_cases(stand):
    rnd = random.Random(4404)
    cases = []
    nums = [0.0, 0.25, 0.5, 1.0, -1.0, 2.5, 1e-9, 123.456, -0.0049, 0.005, 0.015, 1e15, 1e300, -1e300]
    # -- primitives
    halves = {0: [0.5, 1.5, 2.5, -0.5, -1.5, 12.5], 1: [0.25, 10.25, 0.05, 0.15, 0.35, 12.45, -0.25, -10.25, 44.95, -19.95,
              2.5, 7.75], 2: [0.125, 0.375, 0.005, 0.015, 0.625, 0.875, 0.995, 1.125, 0.665, 0.335, 0.405],
              3: [0.0625, 0.0005, 0.0015, 0.1235, 0.9995, 0.3125, 0.6875, 0.4445]}
    for d in range(4):
        for v in halves[d] + [(n + 0.5) / 10 ** d for n in range(-60, 61)] + nums + [rnd.uniform(-100, 100) for _ in range(40)]:
            add(cases, "round_d", v, d)
    for v in JUNK + stand:
        for d in (0, 1, 2, 3):
            add(cases, "round_d", v, d)
    for d in JUNK + [-1, 4, 9, 12, 2.7, "2"]:
        add(cases, "round_d", 1.23456789, d)
    for v in JUNK + stand + nums:
        add(cases, "num", v)
        add(cases, "num", v, 7.5)
        add(cases, "c01", v)
        add(cases, "clamp", v)
        add(cases, "clamp", v, -2.0, 3.5)
    # -- bands and units
    for name in list(P.BANDS) + ["bp", "xyz", "__proto__", "constructor"]:
        rows = P.BANDS.get(P.BAND_ALIAS.get(name, name), ())
        ups = [r[0] for r in rows if r[0] is not None]
        lo, hi = (ups[0], ups[-1]) if ups else (0.0, 1.0)
        vals = [u + e for u in ups for e in (-1e-9, 0.0, 1e-9)] + [lo + (hi - lo) * i / 40.0 for i in range(-4, 45)]
        for v in vals + JUNK:
            add(cases, "band", name, v)
    for v in ([112, 76], [94.9, 66], [95], [], ["x"], [math.nan, 1], [200, 120], (70, 50)):
        add(cases, "band", "bp", v)
        add(cases, "band", "sys", v)
    for name in (None, 5, ["hr"], {"hr": 1}):
        add(cases, "band", name, 80.0)
    for v in [i / 50.0 for i in range(-5, 56)] + JUNK:
        add(cases, "load_word", v)
        add(cases, "hb_gdl", v)
        add(cases, "plt_count", v)
        add(cases, "throughput", v)
        add(cases, "power_f", v)
        add(cases, "lavage_air_c", v)
    for v in [60 + i * 2.5 for i in range(60)] + JUNK:
        add(cases, "dia_of", v)
    for _ in range(300):
        add(cases, "lung_rhythm", rnd.uniform(-0.2, 1.2), rnd.uniform(0.4, 1.2))
        add(cases, "galvanic_q", rnd.uniform(-0.2, 1.2), rnd.uniform(-0.2, 1.2))
        add(cases, "orrery_rate", rnd.uniform(0.0, 1.1), rnd.uniform(-0.1, 1.1))
    for v in JUNK:
        add(cases, "lung_rhythm", v, 0.8)
        add(cases, "lung_rhythm", 0.7, v)
        add(cases, "galvanic_q", v, 0.6)
        add(cases, "galvanic_q", 0.6, v)
        add(cases, "orrery_rate", v, 0.5)
        add(cases, "orrery_rate", 0.7, v)
    add(cases, "orrery_rate", 0.6)
    # -- the Orrery's projection, the Thorn's titre, the Bloom's mobilisation, the String's power
    for _ in range(400):
        now = rnd.uniform(0.0, 1e5)
        add(cases, "orrery_proj", rnd.uniform(0.2, 1.1), rnd.uniform(-0.1, 0.4), rnd.uniform(-10, 300), rnd.choice((290.0, 200.0, 0.0)),
            now + rnd.uniform(-100, 400), now, rnd.uniform(0, 1))
    for v in JUNK:
        add(cases, "orrery_proj", v, v, v, v, v, v, v)
        add(cases, "orrery_proj", 0.6, v, 50.0, 290.0, 500.0, 300.0)
    for _ in range(300):
        d0 = rnd.uniform(0, 1e5)
        ds = [d0]
        for _ in range(rnd.randrange(0, 4)):
            ds.append(ds[-1] + rnd.uniform(3600.0, 9000.0))
        rnd.shuffle(ds)
        now = d0 + rnd.uniform(-1000.0, 16 * 1200.0)
        add(cases, "thorn_titre", ds, now)
        add(cases, "titre_curve", ds, now)
    for v in JUNK + [[math.nan, 5.0], ["x", 100.0, None], [1e300, -1e300]]:
        add(cases, "thorn_titre", v, 3000.0)
        add(cases, "titre_curve", v, 3000.0)
        add(cases, "thorn_titre", [0.0, 3600.0], v)
        add(cases, "titre_curve", [0.0, 3600.0], v)
    for _ in range(200):
        t0 = rnd.uniform(0, 1e5)
        add(cases, "bloom_mob", t0, t0 + rnd.uniform(-500, 3000))
        add(cases, "bloom_curve", t0, t0 + rnd.uniform(-500, 3000))
    for v in JUNK:
        add(cases, "bloom_mob", v, 1000.0)
        add(cases, "bloom_mob", 1000.0, v)
        add(cases, "bloom_curve", v, 1000.0)
    for _ in range(300):
        cells = [rnd.choice((None, False, True, "x", 0, 0.0, -0.0, rnd.random(), rnd.uniform(-0.5, 1.5), math.nan))
                 if rnd.random() < 0.3 else rnd.random() for _ in range(rnd.randrange(0, 9))]
        add(cases, "galvanic_power", cells)
    for v in JUNK + [[0.0], [0.8, 0.0, 0.6], [0.0, 0.0], [1e-300, 0.9], [-0.2, 0.7]]:
        add(cases, "galvanic_power", v)
    # -- every kind's load and projection: each input over a grid of its range, its edges and beyond, alone and in
    #    random contexts; junk in every input and as the whole of x
    for kind in list(P.IN) + ["nope", "__proto__"]:
        spec = P.IN.get(kind, {})
        xs = [{}, None, "junk", [1, 2], 5]
        for k, sp in spec.items():
            if sp == P.FLAG:
                vals = [True, False, 1, 0, -0.0, 0.5, "yes", None, [], math.nan, math.inf]
            else:
                vals = input_grid(k, sp) + JUNK
            xs += [{k: v} for v in vals]
            if spec and sp != P.FLAG:
                base = kind_inputs(rnd, kind, junk=0.0)
                xs += [dict(base, **{k: v}) for v in input_grid(k, sp)]
        xs += [kind_inputs(rnd, kind) for _ in range(80)] if spec else []
        for i, x in enumerate(xs):
            add(cases, "load", kind, x)
            if i % 4 == 0:
                add(cases, "pace", kind, x)
            add(cases, "proj", kind, x)
            if kind in P.PROJ_KINDS:
                add(cases, "proj_" + kind, x)
        add(cases, "load", kind)
        add(cases, "pace", kind)
        if kind in P.PROJ_KINDS:
            add(cases, "proj_" + kind)
    for kind in (None, 5, ["orrery"], {"k": 1}):
        add(cases, "load", kind, {})
        add(cases, "pace", kind, {})
        add(cases, "proj", kind, {})
    # the known values' inputs: the parity check carries the values worked by hand to the browser
    rows = [(k, x) for k, (_line, rs) in KNOWN_LOAD.items() for x, _w in rs] + [(k, x) for k, x, _w in KNOWN_PROJ]
    for kind, x in rows:
        add(cases, "load", kind, x)
        add(cases, "proj", kind, x)
        if kind in P.PROJ_KINDS:
            add(cases, "proj_" + kind, x)
    # -- the dials
    for kind, dial, hive, lim, step, d in DIALS:
        dd = P.cos_dec({"step": step})
        lo, hi = min(hive, lim), max(hive, lim)
        grid = [round(lo + i * step, 6) for i in range(int(round((hi - lo) / step)) + 1)]
        curs = [hive, lim, grid[len(grid) // 2], hive + 0.37 * step, lim - d * step]
        args = grid + [g + step / 3.0 for g in grid[:4]] + [lim - d * step, lim + d * step, hive + step, lo - 10, hi + 10] + JUNK
        for cur in curs:
            add(cases, "dial_range", cur, lim, d)
            for a in args:
                add(cases, "dial_take", a, cur, lim, d, step, dd)
    for v in JUNK + [0, 2, -2, "1"]:
        add(cases, "dial_range", 1.0, 0.3, v)
        add(cases, "dial_range", v, 0.3, -1)
        add(cases, "dial_take", 0.6, 1.0, 0.3, v, 0.05, 2)
        add(cases, "dial_take", 0.6, 1.0, 0.3, -1, v, 2)
        add(cases, "dial_take", 0.6, 1.0, 0.3, -1, 0.05, v)
        add(cases, "dial_take", 0.6, 1.0, v, -1, 0.05, 2)
    add(cases, "dial_take", 0.6, 1.0, 0.3, -1)
    for a in [0.0, 1.0, 2.84, 2.85, 2.86, 3.0, 5.0] + JUNK:
        add(cases, "hold_ok", a, 3.0)
        add(cases, "hold_ok", 3.0, a)
    # -- hashes
    alphabet = "".join(chr(c) for c in range(32, 127))
    keys = ["", "a", "stutter", "Morauveth-Ulm", "7741|h1:shelfward:3|grille|0"] + \
        ["".join(rnd.choice(alphabet) for _ in range(rnd.randrange(1, 41))) for _ in range(495)]
    for s in keys:
        add(cases, "fnv1a32", s)
    for s in ["Café", "日本", "\U0001F600", "\ud800", "a\udfffb", "\u0000", "￿"]:
        add(cases, "fnv1a32", s)
    for v in (None, 5, 1.5, True, [], {}):
        add(cases, "fnv1a32", v)
    seeds = [0, 1, 2, 7741, 4294967295, 4294967296, 2147483647, 2147483648, -1, -2147483648, -4294967297, 1.5, -1.5, 1e10,
             1e300, -1e300, 0.999, -0.0, math.nan, math.inf, -math.inf, "abc", "", "7741", True, False, None, [],
             10 ** 400] + [rnd.randrange(0, 2 ** 32) for _ in range(21)]
    for s in seeds:
        add(cases, "#rng", s, 1000)
    for s in keys[:200] + ["", "Café", "\U0001F600"]:
        add(cases, "#util_strhash", s)
    for s in (0, 1, 7741, 4294967295, 2147483648, -1, 1.5, "abc", ""):
        add(cases, "#util_rng", s, 1000)
    # -- the locks
    lock_ids = ["grille", "seal", "loop", "drum", "bind", "false", "sour", "lockout", "set", "x"]
    lkeys = []
    for i in range(200):
        seed = rnd.choice((rnd.randrange(-2 ** 33, 2 ** 33), rnd.uniform(-1e10, 1e10), 7741, 0, 4294967295))
        lkeys.append((seed, "h%d:%s:%d" % (rnd.randrange(1, 9), rnd.choice(KINDS47), rnd.randrange(0, 12)), rnd.choice(lock_ids),
                      rnd.choice((0, 1, 2, 5, 17))))
    lkeys += [(7741, "h1:shelfward:3", "grille", 0), (7741, "h1:shelfward:3", "grille", 1), (7741, "h1:spinneret:1", "seal", 0),
              (7741, "h1:vigil:5", "loop", 0)]
    for seed, dev, lk, ep in lkeys:
        add(cases, "lock_key", seed, dev, lk, ep)
        for lt, n, k in (("match", None, None), ("match", 3, 6), ("order", None, None), ("order", 4, None), ("timing", None, None),
                         ("align", None, None), ("align", 3, None), ("pins", None, None), ("bogus", None, None)):
            add(cases, "lock_pattern", seed, dev, lk, ep, lt, n, k)
    for v in JUNK:
        add(cases, "lock_key", v, "h1:x:1", "grille", 0)
        add(cases, "lock_key", 7741, "h1:x:1", "grille", v)
        add(cases, "lock_pattern", 7741, "h1:x:1", "grille", 0, "match", v, v)
        add(cases, "lock_pattern", 7741, "h1:x:1", "grille", 0, "order", v)
    add(cases, "lock_key", 7741, 5, "grille", 0)
    add(cases, "lock_key", 7741, "h1:x:1", None, 0)
    for seed, dev, lk, ep in lkeys[:120]:
        m = P.lock_pattern(seed, dev, lk, ep, "match")
        o = P.lock_pattern(seed, dev, lk, ep, "order", 4)
        t0 = P.lock_pattern(seed, dev, lk, ep, "timing")
        al = P.lock_pattern(seed, dev, lk, ep, "align")
        add(cases, "lock_ok", "match", m, m)
        add(cases, "lock_ok", "match", m, [(m[0] + 1) % 6] + m[1:])
        add(cases, "lock_ok", "match", m, [float(g) for g in m])
        add(cases, "lock_ok", "order", o, o)
        add(cases, "lock_ok", "order", o, o[::-1])
        for ph in (0.27, 0.28, 0.5, 0.72, 0.73, 0.0, 0.99):
            rt = t0 + (ph + rnd.randrange(0, 50)) * P.PHASE_PERIOD
            add(cases, "lock_ok", "timing", t0, rt)
            add(cases, "timing_phase", rt, t0)
            add(cases, "timing_ok", rt, t0)
            add(cases, "timing_glow", rt, t0)
    for i in range(241):
        add(cases, "timing_glow", 7.25 + i * 0.01, 7.25)
        add(cases, "timing_glow", rnd.uniform(-1e4, 1e4), rnd.uniform(-10, 10), rnd.choice((2.4, 1.0, 0.5, 3.7)))
        add(cases, "lock_ok", "align", al, [a + rnd.uniform(-0.15, 0.15) for a in al])
        add(cases, "align_quality", al, [a + rnd.uniform(-0.15, 0.15) for a in al])
    for v in JUNK:
        add(cases, "lock_ok", "match", [1, 2, 3], v)
        add(cases, "lock_ok", "order", v, [0, 1, 2])
        add(cases, "lock_ok", "timing", v, 3.0)
        add(cases, "lock_ok", v, [1], [1])
        add(cases, "timing_phase", v, 0.5)
        add(cases, "timing_ok", 3.0, 0.5, v)
        add(cases, "timing_ok", 3.0, 0.5, 2.4, v)
        add(cases, "timing_glow", v, 0.5)
        add(cases, "timing_glow", 3.0, v)
        add(cases, "timing_glow", 3.0, 0.5, v)
        add(cases, "align_quality", [0.5, 0.5], [v, 0.5])
        add(cases, "align_quality", v, [0.5])
    add(cases, "lock_ok", "match", [1, 2, 3], [1, 2, True])
    for _ in range(150):
        rows = [[rnd.random() < 0.5 for _ in range(6)] for _ in range(3)]
        ans = [[b != (rnd.random() < 0.35) for b in r] for r in rows]
        add(cases, "pins_ok", rows, ans)
        add(cases, "pins_ok", rows, [b for r in ans for b in r])
        add(cases, "lock_ok", "pins", rows, ans)
        add(cases, "pins_ok", rows, [[not b for b in r] for r in rows])
    for v in JUNK + [[[True] * 6] * 3, [[True] * 6, [True] * 5, [False] * 6], [1, 0] * 9]:
        add(cases, "pins_ok", [[True, False] * 3] * 3, v)
        add(cases, "pins_ok", v, [True] * 18)
    # -- the glyph script
    for s in keys[:300] + ["Haem Orrery", "graded", "startle", "Azuul-Ohm", "Ithouveth-Ohm"]:
        add(cases, "glyph_word", s)
    for v in (None, 5, [], True):
        add(cases, "glyph_word", v)
    for v in [rnd.randrange(-50000, 50000) for _ in range(300)] + [0, 5, 6, 35, 36, 46655, 46656, -46656, 58, -7, 0.4, -0.4,
                                                                   0.5, -0.5, 2.5, -2.5, 1e300] + JUNK:
        add(cases, "glyph_num", v)
    for _ in range(100):
        add(cases, "glyph_line", rnd.choice(keys[:50]), [rnd.uniform(-500, 500) for _ in range(rnd.randrange(0, 4))])
    add(cases, "glyph_line", "pass", "junk")
    add(cases, "glyph_line", "pass", [math.nan, None, "x", 12])
    for t in list(range(-2, 226)) + [3.5, "7", True, None, math.nan, 1e300] + JUNK:
        add(cases, "glyph_parts", t)
        add(cases, "glyph_strokes", t)
    # -- cosmetics
    fields = [{"k": "ring", "type": "color", "def": "#2F7A52"},
              {"k": "sw", "type": "swatch", "def": "#1e4a32", "list": ["#1e4a32", "#2A2A2A", "#4a3a18", "bad", 5]},
              {"k": "spoke", "type": "range", "def": 0.6, "lo": 0, "hi": 1, "step": 0.05},
              {"k": "deg", "type": "range", "def": 18, "lo": 16, "hi": 24, "step": 0.5},
              {"k": "cnt", "type": "range", "def": 3, "lo": 1, "hi": 5, "step": 1},
              {"k": "fine", "type": "range", "def": 0.125, "lo": 0, "hi": 1, "step": 0.005},
              {"k": "dec3", "type": "range", "def": 0.5, "lo": -1, "hi": 1, "dec": 3},
              {"k": "on", "type": "check", "def": True},
              {"k": "pal", "type": "enum", "def": "hive", "list": ["hive", "ember", "frost"]},
              {"k": "c2", "type": "color", "default": "#ABCDEF"},
              {"k": "baddef", "type": "range", "def": "x", "lo": 2, "hi": 1},
              {"k": "e2", "type": "enum", "list": []},
              {"k": "s2", "type": "swatch", "def": "#zzzzzz", "list": ["#ABCDEF"]},
              {"k": "", "type": "color"}, {"k": "x", "type": "nope"}, "junk", None, {"k": "ring", "type": "range"},
              {"k": 5, "type": "check"}]
    valid = ["ring", "sw", "spoke", "deg", "cnt", "fine", "dec3", "on", "pal", "c2", "baddef", "e2", "s2"]
    curs = [None, {}, {"ring": "#000000", "spoke": 0.3, "on": False, "pal": "frost", "sw": "#2a2a2a"},
            {"ring": "nope", "spoke": math.nan, "on": "yes", "pal": "x", "deg": 99}, [1, 2], "junk"]
    for k in valid:
        for v in stand + ["#2a2a2a", "#2A2A2A", "ember", "frost", "Frost", 0, 1, 0.0, 1.0, 16, 24, 17.25, 0.0025]:
            add(cases, "clean_cos", fields, {k: v}, rnd.choice(curs))
    for _ in range(120):
        raw = {k: rnd.choice(stand) for k in rnd.sample(valid, rnd.randrange(1, len(valid)))}
        add(cases, "clean_cos", fields, raw, rnd.choice(curs))
    big = {"k%d" % i: i for i in range(31)}
    add(cases, "clean_cos", fields, dict(big, ring="#ffffff"), None)                   # 32 keys: taken
    add(cases, "clean_cos", fields, dict(big, ring="#ffffff", spoke=0.1), None)        # 33 keys: nothing
    for raw in (None, [], "x", 5, {"__proto__": {"ring": "#ffffff"}}, {"ring": "#123456", "__proto__": 1}):
        for cur in curs[:3]:
            add(cases, "clean_cos", fields, raw, cur)
    for fs in (None, [], "junk", {"k": "ring", "type": "color"}, fields[:1]):
        add(cases, "clean_cos", fs, {"ring": "#ffffff"}, None)
        add(cases, "cos_default", fs)
    add(cases, "cos_default", fields)
    for f in fields + [{"step": v} for v in (1, 0.5, 0.1, 0.05, 0.01, 0.005, 0.001, 1e-7, 0.3, 0, -1, None, "x")] + \
            [{"dec": v} for v in (0, 3, 7, -1, 2.9, None, "x")]:
        add(cases, "cos_dec", f)
    names = ["Hive", "  Hive  ", "", " ", "a", "x" * 24, "x" * 25, " " + "x" * 24 + " ", "\tTab\t", "Line\nBreak", "Nul\x00",
             "Café", "日本語の名前", "emoji \U0001F600", "\U0001F600" * 24, "\U0001F600" * 25,
             "zero​width", " nbsp ", "in side", "﻿bom", "bidi‮", "soft­", "\ud800lone",
             "priv", "x\U000e0001", "\x85nel", "a　b", "　", "\x7f", "Preset 1", "a" * 1000, " em ",
             "\x1cfs", "é", None, 5, True, [], {"x": 1}]
    # every control, format and separator character (Unicode's Cc, Cf, Zs, Zl, Zp) inside a name and at its ends, some
    # surrogates, private use, noncharacters and unassigned code points, and printable ones from other scripts
    odd = [c for c in nonprintable() if unicodedata.category(chr(c)) in ("Cc", "Cf", "Zs", "Zl", "Zp")]
    odd += [0xD800, 0xDBFF, 0xDC00, 0xDFFF, 0xE000, 0xF8FF, 0xF0000, 0xFFFFD, 0x100000, 0x10FFFD, 0x10FFFF, 0xFFFE,
            0xFFFF, 0x0378, 0x0890, 0x2065, 0xE0000, 0xE0002, 0xE0080, 0x1343F, 0x0301, 0x0903, 0x0627, 0x05D0, 0x0E01,
            0x1F600, 0x20000, 0x3042, 0xFF21, 0x00DF]
    for c in odd:
        names += ["a" + chr(c) + "b", chr(c) + "x" + chr(c)]
    for s in names:
        add(cases, "preset_name", s)
    # -- -0.0 (Python's json writes it as -0.0) in each argument of every function the modules export, the others at a
    #    plain value: a twin that keeps the sign where the other drops it (int(-0.0) is 0; Math.trunc(-0) is -0) differs
    for name in sorted(n for n in dir(P) if not n.startswith("_") and inspect.isfunction(getattr(P, n))
                       and n != "mulberry32"):
        ps = list(inspect.signature(getattr(P, name)).parameters.values())
        need = sum(1 for q in ps if q.default is inspect.Parameter.empty)
        for n in range(max(need, 1), len(ps) + 1):
            for i in range(n):
                add(cases, name, *[-0.0 if j == i else 0.5 for j in range(n)])
    # -- the tables and constants
    for name in ("GAME_HOUR", "GAME_DAY", "PHASE_PERIOD", "TIMING_WIN", "HOLD_MARGIN", "CFG_KEYS_MAX", "PRESET_NAME_MAX",
                 "PRESET_KIND_MAX", "PRESET_ALL_MAX", "ALIGN_SPAN", "GLOW_MID", "GLOW_SWING", "POWER_FULL", "EXPOSURE",
                 "BANDS", "BAND_ALIAS", "LOAD_WORDS", "VITALS", "IN", "NO_EXPOSURE", "LOAD_KINDS", "PROJ_KINDS", "GLYPHS",
                 "GLYPH_NUM0", "GLYPH_GAP", "GLYPH_MINUS", "GLYPH_COUNT", "LOCK_TYPES", "COS_TYPES", "FLAG", "ORRERY_ML",
                 "ORRERY_CAP_ML", "ORRERY_HB_STOP", "HB_PER_UNIT", "HAEM_UNIT_ML", "SPIN_PLT", "SPIN_PLT_STOP", "BELLOWS_ML",
                 "BELLOWS_CAP_ML", "FRAME_ML", "COCOON_LEACH", "COCOON_FLOOR", "HOARSE_REF", "ORGAN_HOARSE",
                 "LEXICON_HOARSE", "MURMUR_HOARSE", "CONSOLER_HUSH", "INMOST_S", "LUNG_S", "DROVER_CAP", "LAVAGE_AIR_C",
                 "LAVAGE_AIR_CAP", "MAW_SEARCH_S", "MAW_THROUGH_S", "BLOOM_MOB_S", "BLOOM_COLLECT_S", "TITRE_FIRST",
                 "TITRE_FIRST_DAYS", "TITRE_BOOST", "TITRE_BOOST_DAYS", "TITRE_FALL", "TITRE_CURVE_DAYS", "GALVANIC_CELL"):
        add(cases, "#const", name)
    add(cases, "#funcs")
    return cases


def py_run(fn, args):
    try:
        if fn == "#rng" or fn == "#util_rng":
            r = P.mulberry32(args[0])
            return [r() for _ in range(args[1])]
        if fn == "#util_strhash":
            return P.fnv1a32(args[0])
        if fn == "#const":
            return json.loads(json.dumps(enc(getattr(P, args[0]))))
        if fn == "#funcs":
            return sorted(P.FUNCS)
        return getattr(P, fn)(*args)
    except Exception as e:
        return {"$err": type(e).__name__}


NODE_JS = r"""
import fs from 'node:fs';
const M = await import(process.argv[2]);
const U = await import(process.argv[3]);
const NONFIN = { NaN: NaN, Infinity: Infinity, '-Infinity': -Infinity, '-0': -0 };
const dec = (v) => {
  if (Array.isArray(v)) return v.map(dec);
  if (v && typeof v === 'object') { const ks = Object.keys(v); if (ks.length === 1 && ks[0] === '$num') return NONFIN[v.$num]; const o = {}; for (const k of ks) o[k] = dec(v[k]); return o; }
  return v;
};
const enc = (v) => {
  if (typeof v === 'number') {
    if (Object.is(v, -0)) return { $num: '-0' };
    if (!Number.isFinite(v)) return { $num: Number.isNaN(v) ? 'NaN' : v > 0 ? 'Infinity' : '-Infinity' };
    return v;
  }
  if (v === undefined) return { $undefined: true };
  if (typeof v === 'function') return { $function: true };
  if (Array.isArray(v)) return v.map(enc);
  if (v && typeof v === 'object') { const o = {}; for (const k of Object.keys(v)) o[k] = enc(v[k]); return o; }
  return v;
};
const run = (fn, js, args) => {
  try {
    if (fn === '#rng' || fn === '#util_rng') { const r = fn === '#rng' ? M.mulberry32(args[0]) : U.rng(args[0]); const out = []; for (let i = 0; i < args[1]; i++) out.push(r()); return out; }
    if (fn === '#util_strhash') return U.strHash(args[0]);
    if (fn === '#const') return M[args[0]];
    if (fn === '#funcs') return Object.keys(M.FUNCS).sort();
    if (typeof M[js] !== 'function') return { $missing: js };
    return M[js](...args);
  } catch (e) { return { $err: e && e.name ? e.name : String(e) }; }
};
const IN = JSON.parse(fs.readFileSync(process.argv[4], 'utf8'));
const t0 = performance.now();
const results = IN.cases.map(([fn, js, args]) => enc(run(fn, js, dec(args))));
const ms = performance.now() - t0;
const src = fs.readFileSync(new URL(process.argv[2]), 'utf8');
fs.writeFileSync(process.argv[5], JSON.stringify({ results, ms, exports: Object.keys(M).sort(), src_len: src.length }));
"""


def node_bin():
    return shutil.which("node") or ("/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else None)


def node_part(cases):
    node = node_bin()
    if not node:
        print("     (Node.js not installed: the parity checks against panel_math.js are skipped)")
        return
    tmp = tempfile.mkdtemp(prefix="panel_math_")
    try:
        shutil.copy(os.path.join(ROOT, "web", "js", "hollow", "panel_math.js"), os.path.join(tmp, "panel_math.mjs"))
        shutil.copy(os.path.join(ROOT, "web", "js", "util.js"), os.path.join(tmp, "util.mjs"))
        text = json.dumps({"cases": [[fn, camel(fn), enc(args)] for fn, args in cases]})
        with open(os.path.join(tmp, "in.json"), "w", encoding="utf-8") as f:
            f.write(text)
        with open(os.path.join(tmp, "run.mjs"), "w", encoding="utf-8") as f:
            f.write(NODE_JS)
        url = lambda p: "file://" + p.replace("\\", "/")      # noqa: E731
        proc = subprocess.Popen([node, os.path.join(tmp, "run.mjs"), url(os.path.join(tmp, "panel_math.mjs")),
                                 url(os.path.join(tmp, "util.mjs")), os.path.join(tmp, "in.json"), os.path.join(tmp, "out.json")],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=tmp)
        # Python's answers while Node computes its own, on the very JSON Node reads (a big int is Infinity there, junk here)
        py_in = dec(json.loads(text)["cases"])
        py_res = [py_run(fn, args) for fn, _js, args in py_in]
        try:
            out, err = proc.communicate(timeout=120)
        except subprocess.TimeoutExpired:
            proc.kill()
            out, err = proc.communicate()
        if proc.returncode != 0 or not os.path.exists(os.path.join(tmp, "out.json")):
            check(False, "panel_math.js ran in Node (%s)" % (err.strip()[-800:] or out.strip()[-800:]))
            return
        with open(os.path.join(tmp, "out.json"), encoding="utf-8") as f:
            res = json.load(f)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    per, bad = {}, []
    for (fn, _js, args), pres, jres in zip(py_in, py_res, res["results"]):
        jr = dec(jres)
        ok = same(pres, jr)
        tot = per.setdefault(fn, [0, 0])
        tot[0] += 1
        if not ok:
            tot[1] += 1
            bad.append((fn, args, pres, jr))
    for b in bad[:6]:
        note("differ: %s%r -> python %r, js %r" % (b[0], tuple(b[1])[:4], b[2], b[3]))
    check(len(res["results"]) == len(cases) and not bad,
          "panel_math.py and panel_math.js answer the same, bit for bit: %d calls over %d functions and tables (%.0f ms in Node) "
          "- %d differ" % (len(cases), len(per), res["ms"], len(bad)))
    groups = [("round_d", "num", "c01", "clamp"), ("band", "load_word", "dia_of", "hb_gdl", "plt_count"),
              ("load", "proj"), ("dial_range", "dial_take", "hold_ok"), ("fnv1a32", "#rng", "#util_strhash", "#util_rng"),
              ("lock_key", "lock_pattern", "lock_ok", "pins_ok", "timing_phase", "timing_ok", "timing_glow", "align_quality"),
              ("glyph_word", "glyph_num", "glyph_line", "glyph_parts", "glyph_strokes"), ("clean_cos", "cos_default", "cos_dec",
              "preset_name"), ("orrery_rate", "orrery_proj", "thorn_titre", "titre_curve", "bloom_mob", "bloom_curve",
              "galvanic_q", "galvanic_power", "throughput", "lung_rhythm", "lavage_air_c", "power_f")]
    for g in groups:
        n = sum(per.get(f, [0, 0])[0] for f in g)
        nb = sum(per.get(f, [0, 0])[1] for f in g)
        check(n > 0 and nb == 0, "  %s: %d calls, %d differ" % (", ".join(g), n, nb))
    projs = [f for f in per if f.startswith("proj_")]
    check(len(projs) == len(P.PROJ_KINDS) == 42 and not any(per[f][1] for f in projs), "  proj_<kind> for the %d kinds that "
          "hold someone or have a dial: %d calls, %d differ" % (len(projs), sum(per[f][0] for f in projs),
                                                               sum(per[f][1] for f in projs)))
    rng_n = sum(1 for fn, args in cases if fn == "#rng")
    check(rng_n >= 50 and per.get("#rng", [0, 1])[1] == 0, "  mulberry32's first 1000 values for %d seeds (0, 2**32 - 1, negatives, "
          "floats, NaN, strings among them) and util.js's rng and strHash themselves agree" % rng_n)
    check(per.get("#const", [0, 1])[1] == 0 and per.get("#funcs", [0, 1])[1] == 0, "  the constants and tables (EXPOSURE, BANDS, IN, "
          "GLYPHS, the kinds' rates) and FUNCS are the same in both")
    exports = set(res["exports"])
    pub = {n for n in dir(P) if not n.startswith("_") and n not in ("math", "re")}
    miss_js = sorted(n for n in pub if camel(n) not in exports)
    miss_py = sorted(e for e in exports if snake(e) not in pub)
    check(not miss_js and not miss_py, "the two modules export the same names (%d; missing in JS %s, missing in Python %s)"
          % (len(pub), miss_js, miss_py))


# ---------------------------------------------------------------------------------------------------- Python's own checks
def purity():
    path = os.path.join(ROOT, "sentient", "hollow", "panel_math.py")
    tree = ast.parse(open(path, encoding="utf-8").read())
    mods = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            mods.update(a.name for a in n.names)
        elif isinstance(n, ast.ImportFrom):
            mods.add("." * n.level + (n.module or ""))
    check(mods <= {"math", "re"}, "panel_math.py imports nothing of the game (%s)" % sorted(mods))
    code = ("import json, sys; sys.path.insert(0, %r); import sentient.hollow.panel_math; "
            "print(json.dumps(sorted(m for m in sys.modules if m.split('.')[0] == 'sentient')))" % ROOT)
    r = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, timeout=60,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    loaded = json.loads(r.stdout.strip() or "null")
    check(loaded == ["sentient", "sentient.hollow", "sentient.hollow.panel_math"],
          "imported in a clean interpreter it loads nothing else of the game (%s)" % loaded)
    js = open(os.path.join(ROOT, "web", "js", "hollow", "panel_math.js"), encoding="utf-8").read()
    check(not re.search(r"^\s*import\b|\bimport\s*\(|\brequire\s*\(", js, re.M), "panel_math.js imports nothing (the Node tests "
          "and the browser read it as it is)")
    hours = []
    for rel in (("sentient", "sim", "travel.py"), ("sentient", "life", "memory.py")):
        for n in ast.parse(open(os.path.join(ROOT, *rel), encoding="utf-8").read()).body:
            if isinstance(n, ast.Assign) and any(getattr(t, "id", None) == "GAME_HOUR" for t in n.targets):
                hours.append(ast.literal_eval(n.value))
    check(hours and all(h == P.GAME_HOUR for h in hours), "GAME_HOUR is the game's (%s; the sim says %s)" % (P.GAME_HOUR, hours))


def worked():
    """The design's worked examples (CONTROLS 2.10, 2.13, 2.15; integration N-15)."""
    ex = [(P.glyph_word("stutter"), [81, 211, 203, 81]), (P.glyph_word("Morauveth-Ulm"), [103, 18]),
          (P.glyph_num(58), [217, 219, 220]), (P.glyph_num(-7), [223, 217, 217]),
          (P.lock_key(7741, "h1:shelfward:3", "grille", 0), "7741|h1:shelfward:3|grille|0"),
          (P.fnv1a32("7741|h1:shelfward:3|grille|0"), 2679737731),
          (P.lock_pattern(7741, "h1:shelfward:3", "grille", 0, "match"), [4, 3, 2]),
          (P.lock_pattern(7741, "h1:shelfward:3", "grille", 1, "match"), [0, 3, 4]),
          (P.lock_pattern(7741, "h1:spinneret:1", "seal", 0, "order"), [1, 2, 0]),
          (P.lock_pattern(7741, "h1:vigil:5", "loop", 0, "timing"), 0.931),
          (P.hb_gdl(0.0), 13.8), (P.hb_gdl(0.25), 11.0), (P.plt_count(0.0), 300.0), (P.plt_count(0.35), 195.0),
          (P.round_d(P.orrery_rate(0.6, 1.0), 0), 35.0), (P.orrery_rate(1.0, 1.0), 58.0), (P.dia_of(112), 76.0),
          (P.lavage_air_c(0.89), 40.0), (P.lavage_air_c(1.0), 45.0), (P.throughput(0.0), 0.85), (P.throughput(1.0), 1.1),
          (P.LAVAGE_AIR_CAP, 0.89), (P.lavage_air_c(P.LAVAGE_AIR_CAP), 40.0),
          (P.lung_rhythm(1.0, 0.6), 0.9), (P.lung_rhythm(1.0, 1.0), 1.0),
          (P.galvanic_power([0.8, 0.0, 0.6]), P.galvanic_power([0.8, 0.6]))]
    bad = [(a, b) for a, b in ex if a != b]
    check(not bad, "the design's worked examples: glyph words and numbers, the lock key, its hash and the match / order / "
          "timing patterns, hb 13.8 / 11.0 g/dL, platelets 300 / 195, the governor at 0.6 drawing 35 ml/h, the F-8 cap "
          "0.89 at 40 C, throughput x0.85-x1.10, the eased lung's rhythm x0.9, a shunted cell left out of the string "
          "(%d; wrong: %s)" % (len(ex), bad))
    ok = all(P.band(n, v)[0] > 0 for n, v in (("spo2", 93.9), ("hr", 130.0), ("sys", 94.9), ("temp", 39.5), ("con", 0.59)))
    check(ok, "nothing a device stops for reads 'ok' (SpO2 under 94, heart rate 130, systolic under 95, 39.5 C)")


def coverage():
    check(tuple(P.LOAD_KINDS) == KINDS and len(KINDS) == len(set(KINDS)) == 56, "a load for each of the 56 kinds, in CONTROLS' "
          "order and the Works' after them (%d)" % len(P.LOAD_KINDS))
    dialed = {k for k, *_ in DIALS}
    holding = {k for k in KINDS if HOLDS[k] > 0}
    want = tuple(k for k in KINDS if k in holding or k in dialed)
    funcs = [k for k in want if callable(getattr(P, "proj_" + k, None))]
    check(tuple(P.PROJ_KINDS) == want and len(funcs) == len(want),
          "a projection (proj and proj_<kind>) for each of the %d kinds that hold someone (%d) or have a dial (%d), in "
          "CONTROLS' order (%d proj_<kind>)" % (len(want), len(holding), len(dialed), len(funcs)))
    nobody = [k for k in KINDS if HOLDS[k] == 0]
    why_ok = all(isinstance(P.NO_EXPOSURE.get(k), str) and P.NO_EXPOSURE[k] for k in nobody)
    check(list(P.NO_EXPOSURE) == nobody and why_ok and not any(sp == P.FLAG for k in nobody for sp in P.IN[k].values()),
          "NO_EXPOSURE names exactly the kinds that hold nobody (CONTROLS 4.x, the Works), each with its reason, none with a state "
          "flag (%s)" % ", ".join(P.NO_EXPOSURE))
    stray = sorted(set(P.NO_EXPOSURE) & (set(P.PROJ_KINDS) - dialed))
    missed = [k for k in KINDS if k not in P.PROJ_KINDS and k not in P.NO_EXPOSURE]
    check(not missed and not stray, "every one of the 56 kinds is covered: a projection, or NO_EXPOSURE (the censer, a "
          "fixture with a dial, in both; uncovered %s, a projection for a fixture without a dial %s)" % (missed, stray))
    no_dial_in = [(k, i) for k in nobody if k not in dialed for i in P.IN[k]]
    check(not no_dial_in, "a kind of NO_EXPOSURE without a dial reads no input at all (%s)" % no_dial_in)
    # an input a kind feeds with what it measures, under a dial's name: from nothing at all (the Arbour's cage pressure:
    # an open board presses nobody, whatever its dial would let it press)
    measured = {("arbour", "cage"): 0.0}
    wrong = [(k, d) for k, d, hive, lim, _s, _d in DIALS
             if P.IN[k].get(d) != (hive, measured.get((k, d), min(hive, lim)), max(hive, lim))]
    check(not wrong, "every dial is an input of its kind, its default the hive's setting and its range the safe sweep "
          "(%d dials; wrong: %s)" % (len(DIALS), wrong))
    check(P.load("arbour", {"cage": 0.0, "sed": 0.0, "healer": 0}) == 0.0 == P.load("arbour", {"cage": 0.0, "sed": 0.0, "healer": 1})
          and P.load("arbour", {"cage": 0.5, "sed": 0.0}) == 0.5 and P.load("arbour", {}) == 1.0,
          "the Arbour's open board is no load, its lightest cage a half, a pressure it cannot read the hive's own")
    # every other input is a measured value: its range must hold every value it can have (from 0, or a body's or a
    # room's coldest), or a full or an empty reading shows as something else
    BODY = {("shelfward", "temp"): 25.0, ("thorn", "temp"): 30.0, ("cocoon", "bone"): P.COCOON_FLOOR}
    dials = {(k, d) for k, d, *_ in DIALS}
    short = [(k, i, sp) for k in KINDS for i, sp in P.IN[k].items()
             if sp != P.FLAG and (k, i) not in dials and sp[1] != BODY.get((k, i), 0.0) and sp[1] > 0.0]
    check(not short, "no measured input is cut short above nothing: a reading of 0 is a reading of 0 (%s)" % short)
    mem = P.IN["memory"]
    check("filaments" in mem and not any("needle" in k for k in mem),
          "D-6: the Memory Loom's dial is `filaments`, nothing of it named for needles (inputs %s)" % sorted(mem))
    held = [k for k in KINDS for i in P.IN[k] if i == "held_s"]
    check(not held and "held_for" in P.IN["lung"] and "held_for" in P.IN["inmost"],
          "a time held is `held_for` (since she was put in), never the exposure component `held_s` (time still to hold "
          "her) as an input (%s)" % held)
    lung = P.IN["lung"]
    check("paced" not in P.EXPOSURE and not any("pace" in k or "follow" in k for k in lung) and "follow" not in P.FUNCS,
          "F5: no `paced` exposure, no pacing or following input for the Choir Lung (inputs %s)" % sorted(lung))
    rnd = random.Random(5)
    flat = True
    for _ in range(200):
        x = kind_inputs(rnd, "lung", junk=0.0)
        tolls = {P.proj_lung(dict(x, ease=e / 100.0))["toll"] for e in range(60, 101, 5)}
        heads = [P.proj_lung(dict(x, ease=e / 100.0))["head"] for e in range(100, 59, -5)]
        flat = flat and len(tolls) == 1 and all(b <= a for a, b in zip(heads, heads[1:]))
    check(flat, "F5: easing the lung slows only the factory (its throughput needle falls), never her load")
    check("held_after" in P.EXPOSURE and len(set(P.EXPOSURE)) == len(P.EXPOSURE),
          "F3: `held_after` (time held past end_t) is an exposure component; no component twice (%d)" % len(P.EXPOSURE))
    rates = {"lexicon": P.LEXICON_HOARSE, "murmur": P.MURMUR_HOARSE, "organ": P.ORGAN_HOARSE, "consoler": P.CONSOLER_HUSH}
    dflt = [(k, P.IN[k][i][0]) for k in rates for i in P.IN[k] if i.endswith("_rate") and P.IN[k][i][0] != rates[k]]
    dflt += [(k, i) for k in KINDS for i, sp in P.IN[k].items()
             if sp != P.FLAG and (i in ("rate", "field", "drain", "eye") or (k == "palate" and i == "hush"))
             and sp[0] != (P.FRAME_ML if k == "frame" else 1.0)]
    check(not dflt and P.ORGAN_HOARSE == 0.06 and P.LEXICON_HOARSE == P.MURMUR_HOARSE == 0.08,
          "every rate reads the hive's own rate when missing or junk (the Organ's hoarseness 0.06 a game hour, the "
          "Lexicon's and the Murmur's 0.08, the Consoler's hush 0.02, relative rates 1): a toll never under-reported "
          "(%s)" % dflt)
    vit = [r for r in P.VITALS if P.band(r, 50.0) is None]
    check(len(P.VITALS) == 12 and not vit and P.LOAD_WORDS == P.BANDS["load"] and [w for _u, _t, w in P.LOAD_WORDS]
          == ["Idle", "Light", "Steady", "Heavy", "At the limit"] and (P.PRESET_KIND_MAX, P.PRESET_ALL_MAX) == (8, 64),
          "every vitals row has its band, LOAD_WORDS are Idle / Light / Steady / Heavy / At the limit, presets 8 a kind "
          "and 64 in all (%s)" % vit)


def near(a, b):
    """a is b worked by hand: a float within 1e-12 (relative above 1), a bool the same, a dict key by key."""
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(b, dict):
        return isinstance(a, dict) and set(a) == set(b) and all(near(a[k], b[k]) for k in b)
    return isinstance(a, float) and abs(a - b) <= 1e-12 * max(1.0, abs(b))


def known():
    """Every kind's load at its values worked by hand from CONTROLS 4.x (KNOWN_LOAD), the projections' notes at theirs
    (KNOWN_PROJ), the notes each projection gives (PROJ_KEYS), and every input of every kind pinned by some row."""
    wrong, n = [], 0
    for kind, (line, rows) in KNOWN_LOAD.items():
        for x, want in rows:
            n += 1
            got = py_run("load", [kind, x])      # a formula that raises fails here, as everywhere else
            if not near(got, want):
                wrong.append((kind, x, got, want, line))
    check(tuple(KNOWN_LOAD) == KINDS and not wrong,
          "every kind's load is its CONTROLS 4.x line worked by hand: %d values over the 56 kinds, each term, divisor and "
          "stop flag counting at one of them (wrong: %s)" % (n, wrong[:3]))
    wrong, n = [], 0
    for kind, x, want in KNOWN_PROJ:
        got = py_run("proj", [kind, x])
        for k, v in want.items():
            n += 1
            if not (isinstance(got, dict) and k in got and near(got[k], v)):
                wrong.append((kind, x, k, got.get(k) if isinstance(got, dict) else got, v))
    check(not wrong, "the projections' notes are their values worked by hand: %d values (the Orrery's 290 ml session at "
          "the hive's rate and at the governor's 0.6, stopped at her hb floor or the cap; the Spinneret's plt stop, the "
          "Bellows' cap, the Cocoon's floor, the Maw's seconds, the eased Lung's rhythm; wrong: %s)" % (n, wrong[:3]))
    gives = {k: py_run("proj", [k, {}]) for k in KINDS}
    keys = [(k, sorted(gives[k])) for k in KINDS if set(gives[k]) != {"toll"} | set(PROJ_KEYS.get(k, ()))]
    check(not keys and set(PROJ_KEYS) <= set(P.PROJ_KINDS), "each projection gives the toll and exactly its notes (%d kinds "
          "with notes, the rest the toll alone; wrong: %s)" % (len(PROJ_KEYS), keys))

    def off(kind, i, v):                  # the row moves input i off its default (a flag: sets it)
        sp = P.IN[kind][i]
        return v is True if sp == P.FLAG else (isinstance(v, float) and v != sp[0])
    rows = [(k, x) for k, (_line, rs) in KNOWN_LOAD.items() for x, _w in rs] + [(k, x) for k, x, _w in KNOWN_PROJ]
    loose = [(k, i) for k in KINDS for i in P.IN[k] if not any(rk == k and i in x and off(k, i, x[i]) for rk, x in rows)]
    check(not loose, "every input of every kind is moved off its default (a flag set) in at least one of those rows, so "
          "each one's part in the formula is pinned (%d inputs; unpinned: %s)" % (sum(len(P.IN[k]) for k in KINDS), loose))


def properties(cases):
    """Safety properties of the formulas themselves (Python; the parity run makes them the browser's too)."""
    bad, nonzero, toll, n_nobody, n_proj = [], [], [], 0, 0
    for fn, args in cases:
        if fn in ("load", "proj") or fn.startswith("proj_"):
            r = py_run(fn, args)
            t = r if fn == "load" else (r or {}).get("toll") if isinstance(r, dict) else r
            kind = fn[5:] if fn.startswith("proj_") else args[0]
            x = (args[0] if args else None) if fn.startswith("proj_") else (args[1] if len(args) > 1 else None)
            known = isinstance(kind, str) and kind in P.IN
            if known and not (isinstance(t, float) and 0.0 <= t <= 1.0):
                bad.append((fn, args, r))
            if not known and r is not None:
                bad.append((fn, args, r))
            if known and kind in P.NO_EXPOSURE:
                n_nobody += 1
                if t != 0.0:
                    nonzero.append((fn, args, r))
            if known and fn != "load":
                n_proj += 1
                same_as = py_run("proj", [kind, x]) if fn.startswith("proj_") else r
                if not (isinstance(r, dict) and "toll" in r and same(r, same_as)
                        and same(r["toll"], py_run("load", [kind, x]))):
                    toll.append((fn, args, r))
    check(not bad, "every load and projection is a number in 0..1 whatever the junk, None for an unknown kind (%s)" % bad[:2])
    check(not nonzero and n_nobody > 100, "a kind of NO_EXPOSURE loads nobody: 0 on every one of %d grid, random and junk "
          "inputs (%s)" % (n_nobody, nonzero[:2]))
    check(not toll and n_proj > 1000, "every projection's toll is the kind's load, and proj_<kind>(x) is proj(kind, x) (%d "
          "projections; %s)" % (n_proj, toll[:2]))
    rnd = random.Random(77)
    worse = []
    for kind, dial, hive, lim, step, d in DIALS:
        lim = PLAYER_CAP.get((kind, dial), lim)
        dd = P.cos_dec({"step": step})
        for _ in range(60):
            x = kind_inputs(rnd, kind, junk=0.0)
            x[dial] = cur = hive
            prev = P.load(kind, x)
            for _ in range(80):
                want = cur + d * step                    # a step its safe way, never past the limit (the slider's range)
                want = max(want, lim) if d < 0 else min(want, lim)
                nxt = P.dial_take(want, cur, lim, d, step, dd)
                if nxt is None or nxt == cur:
                    break
                cur = nxt
                x[dial] = cur
                t = P.load(kind, x)
                if t > prev + 1e-12:
                    worse.append((kind, dial, cur, prev, t))
                prev = t
            if cur != lim:
                worse.append((kind, dial, "stopped at", cur, "not", lim))
    check(not worse, "no load rises while any of the %d dials moves its safe way, step by step from the hive's setting to "
          "its limit (60 random contexts each; %s)" % (len(DIALS), worse[:3]))
    # every flag is a care verb's state or a stop (halted, muted, resting, grounded, ...) but the hive's own procedure
    # states, which the player never sets: setting one never raises her load
    up, n_flags = [], 0
    for kind in KINDS:
        flags = [k for k, sp in P.IN[kind].items() if sp == P.FLAG and (kind, k) not in PROC_FLAGS]
        n_flags += len(flags)
        for _ in range(40):
            x = kind_inputs(rnd, kind, junk=0.0)
            for f in flags:
                off, on = P.load(kind, dict(x, **{f: False})), P.load(kind, dict(x, **{f: True}))
                if on > off + 1e-12:
                    up.append((kind, f, off, on))
    check(not up and n_flags >= 25, "no care state or stop raises her load: each of the %d flags (all but the hive's own "
          "procedure states %s) set in 40 random contexts (%s)" % (n_flags, sorted(PROC_FLAGS), up[:3]))
    out = []
    for _ in range(20000):
        cur = rnd.uniform(-2, 40)
        lim = rnd.uniform(-2, 40)
        d = rnd.choice((-1, 1))
        a = rnd.choice((rnd.uniform(-5, 45), rnd.choice(JUNK), cur, lim))
        v = P.dial_take(a, cur, lim, d, rnd.choice((0.05, 0.1, 0.5, 1.0, None)), rnd.choice((0, 1, 2, 3)))
        r = P.dial_range(cur, lim, d)
        if v is not None and not (r[0] <= v <= r[1]):
            out.append((a, cur, lim, d, v))
        av = P.num(a)
        if av is not None and ((d < 0 and av < lim - 1e-6) or (d > 0 and av > lim + 1e-6)) and v is not None:
            out.append(("past the limit", a, cur, lim, d, v))
        if av is not None and v is not None and ((d < 0 and av > cur) or (d > 0 and av < cur)) and v != cur:
            out.append(("wrong side", a, cur, lim, d, v))
    check(not out, "dial_take never leaves the safe sweep, refuses a value past the limit and holds one on the wrong side "
          "of the current setting at it (20 000 random tries; %s)" % out[:2])
    fs = [{"k": "a", "type": "color", "def": "#112233"}, {"k": "b", "type": "range", "def": 0.5, "lo": 0, "hi": 1, "step": 0.1},
          {"k": "b", "type": "check"}, {"k": "c", "type": "bogus"}]
    cfg, ch = P.clean_cos(fs, {"a": "#FFFFFF", "zz": 1, "c": 3}, {"q": 1})
    big = dict({"k%d" % i: 0 for i in range(32)}, a="#ffffff")
    cfg2, ch2 = P.clean_cos(fs, big, {"a": "#445566"})
    check(cfg == {"a": "#ffffff", "b": 0.5} and ch == ["a"] and cfg2 == {"a": "#445566", "b": 0.5} and ch2 == [],
          "clean_cos returns exactly the declared keys (unknown ones never kept) and a message of more than 32 keys changes "
          "nothing (%s %s / %s %s)" % (cfg, ch, cfg2, ch2))
    pats = True
    for i in range(500):
        args = (rnd.randrange(0, 2 ** 32), "h%d:x:%d" % (i % 7, i), "lk%d" % i, i % 4)
        m = P.lock_pattern(*args, "match")
        o = P.lock_pattern(*args, "order", 4)
        t0 = P.lock_pattern(*args, "timing")
        al = P.lock_pattern(*args, "align")
        pats = pats and all(0 <= g < 6 for g in m) and sorted(o) == [0, 1, 2, 3] and 0.0 <= t0 < 2.4 \
            and all(0.15 <= a <= 0.85 for a in al) and P.lock_ok("match", m, m) and P.lock_ok("order", o, o) \
            and P.timing_ok(t0 + 0.5 * P.PHASE_PERIOD, t0) and not P.timing_ok(t0, t0) and P.align_quality(al, al) == 1.0
    check(pats, "lock patterns are well formed and their own answers open them (500 keys: match glyphs 0-5, order a "
          "permutation, timing origin in 0..2.4 s, align targets in 0.15..0.85)")
    # the timing ring: dimmest at phase 0.5 (the centre of the window timing_ok judges right), brightest at 0, a slow
    # swing within the light rule (0.78 +- 0.22, period 2.4 s: 0.42 Hz), never a jump - dimmer all the way in, symmetric
    t0 = 3.7
    ph = [i / 480.0 for i in range(481)]
    glow = [P.timing_glow(t0 + p * P.PHASE_PERIOD, t0) for p in ph]
    dim = min(range(len(glow)), key=lambda i: glow[i])
    steps = max(abs(b - a) for a, b in zip(glow, glow[1:]))
    in_win = [P.timing_ok(t0 + p * P.PHASE_PERIOD, t0) for p in ph]
    win_dim = max(glow[i] for i in range(len(ph)) if in_win[i]) < min(glow[i] for i in range(len(ph)) if not in_win[i])
    check(ph[dim] == 0.5 and abs(glow[dim] - (P.GLOW_MID - P.GLOW_SWING)) < 1e-12 and glow[0] == 1.0
          and all(P.GLOW_MID - P.GLOW_SWING - 1e-12 <= g <= P.GLOW_MID + P.GLOW_SWING for g in glow)
          and all(b <= a for a, b in zip(glow[:241], glow[1:241])) and all(abs(glow[i] - glow[480 - i]) < 1e-12
                                                                            for i in range(481))
          and steps < 0.01 and win_dim and P.PHASE_PERIOD >= 0.5,
          "the timing ring is dimmest at phase 0.5, the centre of the window a press is judged right in, every phase in "
          "the window dimmer than any outside it; brightest at 0, 0.78 +- 0.22, smooth (largest step %.4f a 1/480 "
          "period)" % steps)
    # the preset name refuses exactly what str.isprintable refuses (the space allowed inside), on every code point this
    # Python's Unicode assigns; every code point it refuses beyond those is one str.isprintable refuses too
    odd = nonprintable()
    runs = []                                       # odd as runs of consecutive code points
    for c in odd:
        if runs and runs[-1][1] == c - 1:
            runs[-1][1] = c
        else:
            runs.append([c, c])
    let_in = [(a, b) for a, b in runs if not any(lo <= a and b <= hi for lo, hi in P._NAME_BAD)]
    let_in += [c for a, b in runs for c in {a, (a + b) // 2, b} if P.preset_name("a" + chr(c) + "b") is not None]
    over = [c for lo, hi in P._NAME_BAD for c in range(lo, hi + 1) if chr(c).isprintable()]
    trim = [c for c in P._TRIM if not chr(c).isspace() and c != 0xFEFF]
    good = ["Hive", "Ember 2", "Caf\u00e9", "\u65e5\u672c\u8a9e", "a b", "\u00d6lm\u00fchle", "\U0001F600 x", "x" * 24,
            "e\u0301", "\u0915\u093f"]
    check(not let_in and not over and not trim and all(P.preset_name(s) == s for s in good),
          "preset_name refuses every one of the %d control, format, separator, surrogate and private-use code points "
          "str.isprintable refuses, inside a name, lets every name of printable characters through, and trims only "
          "whitespace (let in %s; refused printable %s; trimmed %s)" % (len(odd), let_in[:4], over[:4], trim[:4]))
    words = [P.glyph_word("k%d" % i) for i in range(2000)]
    parts = all(P.glyph_parts(t) == (t // 36, (t // 6) % 6, t % 6) for t in range(216))
    check(all(2 <= len(w) <= 4 and all(0 <= t < 216 for t in w) for w in words) and parts,
          "glyph words are 2-4 composite glyphs (2000 keys); a composite splits into its three zone glyphs")
    def extent(st):                       # (xlo, xhi, ylo, yhi) of a stroke
        if isinstance(st, dict):
            cx, cy, r = st.get("ring") or st.get("dot")
            return cx - r, cx + r, cy - r, cy + r
        return min(p[0] for p in st), max(p[0] for p in st), min(p[1] for p in st), max(p[1] for p in st)
    # top glyphs within rows 0-1, bottom ones within rows 3-4, middle ones strictly between (row 2 and its ticks; the
    # ring of radius 0.5 reaches 1.5-2.5): a composite splits back into its three parts by eye
    zones = {"top": lambda a, b: 0 <= a and b <= 1, "mid": lambda a, b: 1 < a and b < 3, "bot": lambda a, b: 3 <= a and b <= 4}
    zbad = [(zn, i) for zn, inside in zones.items() for i, gl in enumerate(P.GLYPHS[zn]) for st in gl
            if not (0 <= extent(st)[0] and extent(st)[1] <= 4 and inside(extent(st)[2], extent(st)[3]))]
    nums_ok = len(P.GLYPHS["num"]) == 6 and all(len(n) == d + 1 and "ring" in n[0] and all("dot" in s for s in n[1:])
                                                 for d, n in enumerate(P.GLYPHS["num"]))
    inside_ring = all(0 <= extent(s)[0] and extent(s)[1] <= 4 and 0 <= extent(s)[2] and extent(s)[3] <= 4 for n in P.GLYPHS["num"]
                      for s in n)
    check(not zbad and nums_ok and inside_ring and len(P.glyph_strokes(P.GLYPH_GAP)) == 0,
          "the glyph strokes keep to their zones (top rows 0-1, middle between them, bottom rows 3-4: %s); a numeral is a "
          "ring with 0-5 dots on the grid; the gap draws nothing" % (zbad or "none outside"))
    bands_ok = True
    for name, rows in P.BANDS.items():
        ups = [r[0] for r in rows[:-1]]
        bands_ok = bands_ok and rows[-1][0] is None and all(a < b for a, b in zip(ups, ups[1:])) \
            and all(r[1] in (0, 1, 2, 3) and isinstance(r[2], str) and r[2] for r in rows)
    check(bands_ok and P.band("bp", [112, 76]) == (0, "normal") and P.band("hr", "x") is None and P.band("nope", 1) is None,
          "every band table rises to an open top, tones 0-3 with a word; bp is banded on its systolic; junk is None")
    junky = [P.hb_gdl("x"), P.plt_count(None), P.dia_of(math.nan), P.load_word(math.inf), P.band("temp", True)]
    rates = [P.orrery_rate("x", None), P.throughput(math.nan), P.power_f("x"), P.galvanic_power("x"), P.thorn_titre("x", "y"),
             P.bloom_mob(None, None), P.lung_rhythm(None, None), P.galvanic_q(None, None), P.lavage_air_c(None)]
    check(all(v is None for v in junky) and all(isinstance(v, float) and math.isfinite(v) for v in rates),
          "junk: a display conversion is None (a dash, never a made-up number); a rate is a finite number (%s %s)" % (junky, rates))


def main():
    print("the panel's shared maths: panel_math.py and panel_math.js", flush=True)
    purity()
    worked()
    coverage()
    known()
    stand = stand_values()
    cases = build_cases(stand)
    properties(cases)
    node_part(cases)
    dt = time.time() - T0
    check(dt < 5.0, "the suite ran in %.1f s (< 5 s)" % dt)
    print("%d FAILED" % len(FAILS) if FAILS else "all passed", flush=True)
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
