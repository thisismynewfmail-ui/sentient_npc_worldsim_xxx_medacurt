"""Verifier's adversarial parity probe: reuses the suite's Node runner on its own cases."""
import sys, random, math, os
WT = sys.argv[1]
sys.path.insert(0, WT); sys.path.insert(0, os.path.join(WT, "tests"))
import test_hollow_panel_math as T
P = T.P
rnd = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 7)
NASTY = [None, True, False, 0, 1, -1, 0.5, -0.0, 1e-320, 5e-324, 2**53 + 1, 2**63, 10**400, -10**400, 1e308, -1e308,
         math.nan, math.inf, -math.inf, "1", "", "true", [], [1], {}, {"a": 1}, 0.1 + 0.2, 0.89, 0.6, 0.3, 36.6, 37.5,
         1e7, 1e12, -1e12, 2.0000000000000004, 0.9999999999999999, 1.0000000000000002, 100.0, 50.0, 2.0, 6.0]
PROTO = ["__proto__", "constructor", "toString", "hasOwnProperty", "valueOf", "prototype", "length"]
cases = []
kinds = list(P.IN) + PROTO + ["", None, 5, "CAROUSEL"]
for _ in range(20000):
    k = rnd.choice(kinds)
    spec = P.IN.get(k, {}) if isinstance(k, str) else {}
    keys = list(spec) + PROTO
    x = {}
    for kk in keys:
        if rnd.random() < 0.6:
            sp = spec.get(kk)
            if sp and sp != "flag" and rnd.random() < 0.5:
                lo, hi = sp[1], sp[2]
                x[kk] = rnd.choice([lo, hi, lo + (hi - lo) * rnd.random(), rnd.uniform(lo - 5, hi + 5)])
            else:
                x[kk] = rnd.choice(NASTY)
    if rnd.random() < 0.05:
        x = rnd.choice(NASTY + [[x], "abc"])
    fn = rnd.choice(["load", "proj"] + (["proj_" + k] if k in P.PROJ_KINDS else []))
    if fn.startswith("proj_"):
        cases.append((fn, [x]))
    else:
        cases.append((fn, [k, x]))
# shared rates with nasty args
for fn, n in [("orrery_proj", 7), ("orrery_rate", 2), ("thorn_titre", 2), ("titre_curve", 2), ("bloom_mob", 2),
              ("bloom_curve", 2), ("galvanic_q", 2), ("galvanic_power", 1), ("throughput", 1), ("lung_rhythm", 2),
              ("lavage_air_c", 1), ("power_f", 1), ("round_d", 2), ("band", 2), ("dial_range", 3), ("dial_take", 6),
              ("hold_ok", 2), ("timing_phase", 3), ("timing_ok", 4), ("timing_glow", 3), ("align_quality", 2),
              ("glyph_num", 1), ("glyph_parts", 1), ("glyph_strokes", 1), ("hb_gdl", 1), ("plt_count", 1), ("dia_of", 1),
              ("load_word", 1), ("clamp", 3), ("c01", 1), ("num", 2), ("lock_ok", 3), ("pins_ok", 2), ("preset_name", 1)]:
    for _ in range(400):
        args = []
        for i in range(n):
            r = rnd.random()
            if fn == "galvanic_power" or (fn in ("thorn_titre", "titre_curve") and i == 0):
                args.append([rnd.choice(NASTY + [rnd.random(), rnd.uniform(0, 5e5)]) for _ in range(rnd.randint(0, 9))])
            elif fn == "band" and i == 0:
                args.append(rnd.choice(list(P.BANDS) + ["bp"] + PROTO))
            elif fn == "dial_take" and i == 3:
                args.append(rnd.choice([1, -1, 0, 2, "up", None, math.nan, True]))
            elif fn in ("lock_ok",) and i == 0:
                args.append(rnd.choice(list(P.LOCK_TYPES) + PROTO))
            elif fn == "preset_name":
                args.append(rnd.choice(["  a b  ", "\u00a0x\u00a0", "a\u200bb", "\u2028", "x" * 30, " " * 5, "\ud7ff",
                                        "a\u0085b", "\u3000x", "\ufeffx", "\u180ex", "e\u0301", "\U0001F600",
                                        "\u1680a", "a\u202fb", None, 5, ["a"]]))
            elif r < 0.5:
                args.append(rnd.choice(NASTY))
            else:
                args.append(rnd.uniform(-10, 10) * rnd.choice([1, 100, 1e6]))
        cases.append((fn, args))
_same = T.same
def same2(a, b):
    try:
        return _same(a, b)
    except OverflowError:
        return repr(a) == repr(b)
BAD = []
def same3(a, b):
    r = same2(a, b)
    if not r: BAD.append((a, b))
    return r
T.same = same3
print("cases", len(cases))
_n = T.note
T.note = lambda w: print(w)
import re
T.node_part(cases)
print("FAILS", len(T.FAILS))
import collections

for f in T.FAILS[:20]:
    print(f)
