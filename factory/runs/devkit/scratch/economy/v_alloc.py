import sys
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
from run_demo import *
TE.register_standins()
for mk in ({"silk": .5, "pneuma": .03}, {"pneuma": .03, "silk": .5}, {"heat": .02, "silk": .5}, {"_how": "ratio", "silk": .5}):
    try:
        install(makes=mk)
        kd = A.plan_of(None).kinds["demo"]
        print("makes", mk, "-> main", kd.main, "makes", kd.makes)
    except Exception as e:
        print("makes", mk, "->", type(e).__name__, e)
install()
print({k: getattr(A, k) for k in ("CANDIDATES", "THRESHOLD", "DIMINISH", "STAY", "RECENT_H", "APT_FLOOR", "WANT_FLOOR", "FLOOR_FILL", "BYPRODUCT", "MOVE_COST", "RESERVE_H", "RESERVE_X", "STALE_DAYS", "CONF_MIN", "SHIFT_H", "CALL_MAX", "IO_MOVES", "HIST_W", "BEST", "DEFAULT_CAP_H", "DRAW_GAP_H", "DRAW_RULE") if hasattr(A, k)})
print("draw kinds on the preview:", K.draw_kinds())
# a kind whose med row draws hb
install(med={"hb": {"in": 0.002, "cap": 0.3}, "strain": {"in": 0.02, "cap": 0.6}})
print("with a med row of hb in 0.002: draw_kinds", K.draw_kinds(), "entry rules", A.plan_of(None).kinds["demo"].entry if hasattr(A.plan_of(None).kinds["demo"], "entry") else None)
