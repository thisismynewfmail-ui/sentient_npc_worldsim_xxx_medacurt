"""Probe 2: a MindSpec phrase/tap event row written with the design's "%s.<word>" line-key pattern (economy_minds.md 7.1:
"events": {"bell": ("panic", 3.0, "%s.bell", ...)}): _event formats it, _heard does not."""
import os, sys, random
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_minds2 as M2
import test_hollow_captive_mind as CMT
from sentient.hollow import captive_mind as CM

M2.strand_kind()
# the same row as the synthetic kind's, the line key by the design's pattern
CM.KEVENTS[(M2.KIND, "phrase")] = ("watch", 4.0, "%s.phrase", [("hope", 0.1, "a voice from outside")], None)
CM.KEVENTS[(M2.KIND, "bell")] = ("panic", 3.0, "%s.bell", [("fear", 0.2, "a bell behind me")], None)
H = M2.fresh_cm_world(5)
for ev in ("bell", "phrase"):
    n, dev, k = M2.held(H, "pp-" + ev, M2.KIND, 4242)
    n.stats["courage"] = 0.2
    M2.tick_n(H, n, dev, k, 3)
    n.hollow_cm["line_t"] = -1e9
    s0 = len(H.s.npcs.said)
    if ev == "phrase":
        n.d["ahold"]["phrase_ev"] = "help"
        M2.tick_n(H, n, dev, k, 1)
    else:
        M2.tick_n(H, n, dev, k, 1, events={0: ["bell"]})
    said = [x[2] for x in H.s.npcs.said[s0:] if x[1] == n.id]
    print("%-6s row key %-10s -> said %s" % (ev, CM.KEVENTS[(M2.KIND, ev)][2], said))
