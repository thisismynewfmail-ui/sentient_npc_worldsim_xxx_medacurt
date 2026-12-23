"""What the merge of kitd changed for chapter 03: rules at birth, dials, `world`, cap_vol, lower_end, slot_ok."""
import sys, copy
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
import run_demo as R
from run_demo import *
from sentient.hollow import kindspec as KS
TE.register_standins(); R.install()
base = {k: v for k, v in KS.SPECS["demo"].items()}
def take(what, **over):
    row = copy.deepcopy(base); row.update(over)
    try: KS._K(**row); print("  taken  :", what)
    except Exception as e: print("  refused:", what, "|", str(e)[:170])
def chore(when): return [{"job": "restart", "caste": ("wright",), "when": when, "w": 1.0, "dur": 4.0, "fn": "restart"}]
take("chore when dev.st.on is False (no `on` in st)", chores=chore([["dev.st.on", "is", False]]))
take("chore when dev.proc.ready is False", chores=chore([["dev.proc.ready", "is", False]]))
take("... with dev.occ > 0 beside it", chores=chore([["dev.proc.ready", "is", False], ["dev.occ", ">", 0]]))
take("chore when dev.proc.ready != 1", chores=chore([["dev.proc.ready", "!=", 1]]))
take("chore when dev.proc.stopped is True and dev.jam is False (the skeleton's)", chores=chore([["dev.proc.stopped", "is", True], ["dev.jam", "is", False]]))
take("chore when dev.p.haze < 0.5 (no such dial)", chores=chore([["dev.p.haze", "<", 0.5]]))
take("session capped by volume alone", session={"kind": "session", "cap_vol": 0.4})
take("entry with world == 1", entry=[["world", "==", 1]])
print("world:", {w: KS.test([["world", "==", 1]], KS.context(body=b)) for w, b in (("out of it", None),)} if hasattr(KS, "context") else "?")
H, hive, (dev,) = R.hive_of()
nid = dev["occ"][0]; tk = H.s.npcs.index[nid]["taken"]; now = H.now()
print("lower_end(now + 100.17) ->", round(D.lower_end(H, nid, now + 100.17) - now, 3), " and up again (now + 500):", round(D.lower_end(H, nid, now + 500.0) - now, 3))
print("slot_ok:", hasattr(D, "slot_ok"), D.slot_ok(hive, dev, 0, None))
