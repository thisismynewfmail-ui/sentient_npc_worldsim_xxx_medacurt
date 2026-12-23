"""Event words whose NAME does something in captive_mind._event, whatever the kind's own row says; and a few more of the traps."""
import re
src = open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/scratch/mind/repro.py", encoding="utf-8").read()
exec(src[:src.index('head("1. an own mode')])
def with_event(word, row, set_=None):
    CM.KEVENTS[("demo", word)] = row
    H, hive, dev, (n,) = stall(); sec(H, [n], 2)
    n.d["ahold"]["resist"] = 0.8
    CM._cm(n)["hope"] = 0.40
    n.ahold_rt.setdefault("ev", []).append(word)
    h0 = CM._cm(n)["hope"]; sec(H, [n], 1)
    out = (round(CM._cm(n)["hope"] - h0, 3), n.d["ahold"].get("resist"), n.d["ahold"].get("m"))
    CM.KEVENTS.pop(("demo", word)); return out
base = with_event("ordinary", ("watch", 4.0, None, (), None))
for w in ("ordinary", "gem", "pulse", "wake", "band", "taken_home", "taken_face", "speak", "crack"):
    print("   event %-11s her own row ('watch', 4 s, no feelings): hope %+.3f more than an ordinary word; a flag called 'resist' .80 -> %s; shown as %s" % (
        (w, with_event(w, ("watch", 4.0, None, (), None))[0] - base[0]) + with_event(w, ("watch", 4.0, None, (), None))[1:]))
print("   an emotion that does not exist: ", end="")
H, hive, dev, (n,) = stall(); sec(H, [n], 2)
CM.KEVENTS[("demo", "rest")] = (None, 0.0, None, (("relief", 0.4, "it stopped"),), None)
n.ahold_rt.setdefault("ev", []).append("rest"); sec(H, [n], 1)
print({k: round(v, 2) for k, v in n.mind.emotions.items() if v > 0.01 and k in ("relief", "contentment", "joy")}, "| the persona's feelings:", CM._p_feel(n)[:160])
# faint / collapse with a row of her own while she is out
CM.KEVENTS[("demo", "faint")] = ("sag", 4.0, None, (), ("The beat went on without me and I went under", -0.5, 0.6))
H, hive, dev, (n,) = stall(); sec(H, [n], 2)
n.body.unconscious = True
CM.tick(H, n, hive, dev, DV.KINDS["demo"], n.d["ahold"], n.ahold_rt, 1.0, H.now(), ["faint"])
print("   a kind's own 'faint' row, sent while she is out: remembered as %r" % [m["text"] for m in n.mind.memories if "faint" in (m.get("tags") or ())])
