import json, sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
from sentient.hollow import devices as D
D.load_kinds()
attrs = ("label", "noun", "describe", "pose", "slots", "free_label", "free_s", "draw", "holds", "capacity", "recovery",
         "verbs", "needs_power", "med_drift", "passage", "harsh", "touches", "warmth", "exertion", "fed", "stasis",
         "conscious_floor")
out = {}
for k in sorted(D.KINDS):
    o = D.KINDS[k]
    out[k] = {a: repr(getattr(o, a, "<none>")) for a in attrs}
    out[k]["__module__"] = type(o).__module__
    out[k]["__mro__"] = [c.__name__ for c in type(o).__mro__]
print(json.dumps(out, indent=1, sort_keys=True))
