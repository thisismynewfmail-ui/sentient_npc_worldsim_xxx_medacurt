"""WP-06 verifier probes, part 3: which entry points raise on which junk (tracebacks)."""
import importlib.util, os, random, sys, traceback
ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("t2", os.path.join(ROOT, "tests", "test_hollow_cantor2.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
A = T.A
woman, dev, snap, NOW = T.woman, T.dev, T.snap, T.NOW
cases = {
    "allocate(None)": lambda: A.allocate(None, NOW, random.Random(1)),
    "allocate ask=3": lambda: A.allocate(snap([woman("y", st="sess", kind="lattice", dev="lat1", ask=3)],
                                              [dev("lat1", "lattice")]), NOW, random.Random(1)),
    "exits ask=3": lambda: A.exits(snap([woman("y", st="sess", kind="lattice", dev="lat1", ask=3)], [dev("lat1", "lattice")])),
    "rosters group None": lambda: A.rosters(snap([], [dev("som1", "somnarium"), dev("gal1", "galley")],
                                                 shift={"roster": {"galley": [["a"], None, []]}}), random.Random(1)),
    "allocate tags until str": lambda: A.allocate(snap([woman("a")], [dev("lat1", "lattice")], wants={"lattice": 1},
                                                       tags={"x": {"until": "soon"}}), NOW, random.Random(1)),
    "allocate notes defy list": lambda: A.allocate(snap([woman("a", notes={"strike": "x", "best": ["a"]})],
                                                        [dev("lu1", "lung")], wants={"lung": 1}), NOW, random.Random(1)),
    "allocate cands nid unhashable": lambda: A.allocate(snap([woman(["a"])], [dev("lat1", "lattice")], wants={"lattice": 1}),
                                                        NOW, random.Random(1)),
    "allocate device free nan": lambda: A.allocate(snap([woman("a")], [dict(dev("lat1", "lattice"), free=float("nan"))],
                                                        wants={"lattice": 1}), NOW, random.Random(1)),
    "allocate med None": lambda: A.allocate(snap([woman("a", med=None)], [dev("lat1", "lattice")], wants={"lattice": 1}),
                                            NOW, random.Random(1)),
    "allocate appointments junk": lambda: A.allocate(snap([woman("a")], [dev("lat1", "lattice")],
                                                          appointments=[{"nid": "a", "kind": ["x"]}, {"nid": "a", "dev": ["y"]}]),
                                                     NOW, random.Random(1)),
}
for name, fn in cases.items():
    try:
        r = fn()
        print("OK    %s -> %s" % (name, (repr(r)[:100])))
    except Exception as e:
        tb = traceback.extract_tb(e.__traceback__)[-1]
        print("RAISE %s -> %s: %s at %s:%d %s" % (name, type(e).__name__, e, os.path.basename(tb.filename), tb.lineno, tb.line))
