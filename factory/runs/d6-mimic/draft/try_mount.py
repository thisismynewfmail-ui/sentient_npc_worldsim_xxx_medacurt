"""python3 -B try_mount.py : loads the drafts over factory-next with the devkit's mount (nothing is written into the tree)."""
import os, sys
D = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs"
sys.path.insert(0, D + "/devkit/demo/mind")
from mount import mount
m = mount("mimic", draft=os.path.dirname(os.path.abspath(__file__)))
KS, CM = m["kindspec"], m["captive_mind"]
print("row loaded:", "mimic" in KS.SPECS, "modes:", KS.SPECS["mimic"]["mind"]["modes"])
print("dev module:", m["dev"], "klines keys:", len(m["klines"].LINES), len(m["klines"].THOUGHTS))
long = [(k, i, len(t)) for k, v in m["klines"].LINES.items() for i, p in enumerate(v) for t in p if len(t) > 110]
print("lines over 110:", long, "persona", len(m["klines"].PERSONA), "words", {k: len(v) for k, v in m["klines"].WORDS.items()})
