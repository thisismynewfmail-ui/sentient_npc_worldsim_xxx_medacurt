import sys, os, math, itertools
WT = sys.argv[1]
sys.path.insert(0, WT); sys.path.insert(0, os.path.join(WT, "tests"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tpm_wide as T
NASTY = [None, True, False, 0, 1, -1, 0.5, -0.0, 5e-324, 2**53 + 1, 10**400, -10**400, 1e308, math.nan, math.inf, -math.inf, "1", "", [], [1], {}, 0.1+0.2, -7.5, 123456.789]
cases = []
for a in NASTY:
    cases.append(("num", [a])); cases.append(("c01", [a])); cases.append(("clamp", [a]))
    for d in NASTY: cases.append(("round_d", [a, d])); cases.append(("num", [a, d]))
    cases.append(("glyph_parts", [a])); cases.append(("glyph_num", [a]))
for a, b in itertools.product(NASTY, NASTY):
    cases.append(("clamp", [0.5, a, b]))
bad = []
_s = T.same
def s2(a, b):
    try: r = _s(a, b)
    except OverflowError: r = repr(a) == repr(b)
    return r
T.same = s2
orig = T.note
T.note = print
import builtins
src = open(os.path.join(WT,"tests","test_hollow_panel_math.py")).read()
T.node_part.__globals__  # noop
# show all diffs: temporarily widen
code = T.node_part.__code__
T.node_part(cases)
