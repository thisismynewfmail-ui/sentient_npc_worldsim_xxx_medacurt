"""Dump every non-callable public attribute of every registered kind (and the class it is) - for base vs head."""
import json, sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
from sentient.hollow import devices as D
D.load_kinds()
out = {}
for k in sorted(D.KINDS):
    o = D.KINDS[k]
    d = {}
    for a in sorted(dir(o)):
        if a.startswith("_"):
            continue
        try:
            v = getattr(o, a)
        except Exception as e:
            v = "<err %s>" % type(e).__name__
        if callable(v) or isinstance(v, property):
            continue
        if a == "sp":
            continue
        d[a] = repr(v)
    d["__module__"] = type(o).__module__
    d["__mro__"] = [c.__name__ for c in type(o).__mro__]
    out[k] = d
print(json.dumps(out, indent=1, sort_keys=True))
