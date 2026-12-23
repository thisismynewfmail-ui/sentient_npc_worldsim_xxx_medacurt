"""Does Kind.harsh hold a CARE verb of a kind with a Controls table?  A copy of the demo with two care verbs that raise st."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/server")
import mount as M
from mount import D, ECO, KS, P, errors
M.mount(); base = type(D.KINDS["demo"]); C = base.controls
def do_raise(self, H, hive, dev, slot, arg, by, conn):
    dev["st"]["loop"] = 0.9; return True                 # (published, in no `harsh`, in no `procedure`)
def do_on(self, H, hive, dev, slot, arg, by, conn):
    dev["st"]["on"] = True; return True                  # (in `procedure`)
def do_beat(self, H, hive, dev, slot, arg, by, conn):
    dev["st"]["beat"] = 1.0; return True                 # (harsh "up", in no `procedure`)
row = KS.SPECS["demo"]
row["verbs"].update(warm="care", kick="care", hurry="care"); row["effects"].update({})
base.verbs = dict(row["verbs"])
from sentient.hollow.panel import Verb
tbl = P.Controls(head=C.head, tabs=C.tabs, dials=list(C.dials.values()) if isinstance(C.dials, dict) else C.dials,
    verbs=[Verb("halt", "sabotage", label="Stop the count", effect="stop"), Verb("warm", "care", label="Warm the loops", do="do_warm"),
           Verb("kick", "care", label="Set it going", do="do_kick"), Verb("hurry", "care", label="Quicken", do="do_hurry")],
    exposure=("strain", "energy", "draw_ml"), procedure=("st.on",), hive_verbs=("restart", "retune"))
cls = type("Demo", (base,), {"controls": tbl, "do_warm": do_raise, "do_kick": do_on, "do_hurry": do_beat, "kind": "demo"})
D.register(cls); k = D.KINDS["demo"]
H, hive, dev = M.stand(); n = M.person(H, "w", seed=3); H.devices.put(n, dev["id"]); M.ticks(H, 1.4, 1.0)
for verb, key, start in (("warm", "loop", 0.1), ("hurry", "beat", 0.2), ("kick", "on", False)):
    dev["st"][key] = start; got = M.press(H, dev, verb, "machine")
    if got[0] == "stale": got = M.press(H, dev, verb, "held")
    print("%-6s st.%s %r -> %r   %r" % (verb, key, start, dev["st"][key], got))
print("GUARDED", dict(D.GUARDED), "MONOTONE", dict(D.MONOTONE), errors.counts())
