"""mut.py <root> [name part]: a fault put into the generator, the table or a finished plan, each in a fork of its own; the suite's checks of
the layout variants (test_hive_gen2: check_table, run_variant, check_variant) must turn red for every one, and stay green without."""
import multiprocessing as mp, os, sys, time, traceback
root = sys.argv[1]
only = sys.argv[2] if len(sys.argv) > 2 else ""
sys.path.insert(0, os.path.join(root, "tests")); sys.path.insert(0, root)
import test_hive_gen2 as T2
from sentient.hollow import hive_gen2 as G2
from sentient.hollow.hive2 import build as HB, common as C, turn as TU, variants as VR
assert G2.__file__.startswith(root), G2.__file__
E, S, W, N = 0, 1, 2, 3
def table():
    T2.FAILS.clear(); T2.EXAMPLES.clear()
    T2.check_table()
    return dict(T2.FAILS), dict(T2.EXAMPLES)
def full(v, size, doc="harvest"):
    f, ex, row = T2.run_variant(v, size, doc)
    return f, ex
def facts(v, size, change=None, doc="harvest"):
    """check_variant alone on a finished plan, `change`d; without the walks."""
    T2.FAILS.clear(); T2.EXAMPLES.clear()
    T2.hall_steps = lambda p, i: {}
    T2.HW.nav_reach = lambda *a, **k: {}
    T2.throat_width = lambda p, R, d: (9.0, 0)
    p = G2.build_hive2(1234, doc, size, strict=True, variant=v)
    T2.first_facts(size, doc)
    if change:
        change(p)
    cf = T2.configs(p)
    T2.check_variant(p, v, "%d %s/%s" % (v, size, doc), {"R": {}}, cf[1][2])
    return dict(T2.FAILS), dict(T2.EXAMPLES)
def dev(p, kind):
    return next(d for d in p["devices"] if d["kind"] == kind and len(d.get("sc") or ()) > 1)
M = []
def mut(name, fn): M.append((name, fn))
mut("(none: the plan as it is, small, 5)", lambda: full(5, "small"))
mut("(none: the plan as it is, facts alone, 2 medium)", lambda: facts(2, "medium"))
def m():
    TU.Turned.face = lambda self, f: f & 3
    return full(5, "small")
mut("a device's facing left as it was", m)
def m():
    TU.part_meta = lambda name, meta, k: meta
    return full(5, "small")
mut("a device's parts not turned with it", m)
mut("a device's places in mirrored order", lambda: facts(2, "medium", lambda p: dev(p, "galley")["sc"].reverse()))
mut("a lantern left out", lambda: facts(2, "medium", lambda p: p["devices"].remove(next(d for d in p["devices"] if d["kind"] == "vigil"))))
mut("a hall five cells shorter", lambda: facts(2, "medium", lambda p: p["rooms"]["keepers_hall"]["box"].__setitem__(5, p["rooms"]["keepers_hall"]["box"][5] - 5)))
mut("a room left out", lambda: facts(2, "medium", lambda p: p["rooms"].pop("murmur_alcove1", None) or p["rooms"].pop("gut_annex")))
mut("a Long Throat a cell out of its square", lambda: facts(2, "medium", lambda p: p["rooms"]["throat_d2"]["box"].__setitem__(0, p["rooms"]["throat_d2"]["box"][0] - 1)))
mut("a main less", lambda: facts(2, "medium", lambda p: p["tubes"].pop()))
mut("a seal-door less", lambda: facts(2, "medium", lambda p: p["doors"].pop()))
mut("a tank less", lambda: facts(2, "medium", lambda p: p["tanks"].pop()))
mut("a transport station less", lambda: facts(2, "medium", lambda p: p["stations"].pop()))
mut("a belt a cell shorter", lambda: facts(2, "medium", lambda p: p["belt_lines"][0]["cells"].pop()))
def m():
    VR.SHIFT[("crown", N)] = {}
    return full(1, "small")
mut("the Crown not stood off the Long Throat (north, small)", m)
def m():
    old = VR.Variant.form
    VR.Variant.form = lambda self, key, size, default=None: False if key == "screen" else old(self, key, size, default)
    return full(2, "small")
mut("no choir screen (south, small)", m)
def m():
    HB.Hive2._footed = lambda self, spans, top: spans
    for v in range(1, 16):
        f, ex = facts(v, "large")
        if f:
            return f, ex
    return {}, {}
mut("vaults of full height under the beds' foot pipes (large)", m)
def m():
    C.BEND = C.BEND * 2.0
    return full(5, "small")
mut("a Long Throat that winds twice as far", m)
def m():
    VR.SHIFT[("sanguine", W)] = {}
    return facts(1, "large")
mut("the Sanguine Hall not moved past its last orrery (west, large)", m)
def m():
    VR.SHIFT[("loom", E)] = {}
    return full(4, "medium")
mut("the Loom Hall not kept off the South-East Tower (east, medium)", m)
def m():
    VR.SHIFT[("galley", E)] = {}
    return full(1, "small")
mut("the Galley not kept off the South-East Tower (east, small)", m)
def m():
    old = G2.build_hive2
    G2.build_hive2 = lambda seed, *a, **k: old(seed, *a, **dict(k, variant=k.get("variant") or 0))
    return full(5, "small")
mut("a seed that gives the first plan whatever it says", m)
def m():
    VR.SALT = "hollow2:other"
    return table()
mut("another salt", m)
def m():
    VR.PINNED = (1234, 77, 7)
    return table()
mut("a pinned seed let go", m)
def m():
    VR.TABLE = VR.TABLE[:-1]
    return table()
mut("the table an entry shorter", m)
def m():
    t = list(VR.TABLE); t[3], t[4] = t[4], t[3]; VR.TABLE = tuple(t)
    return table()
mut("two entries changed over", m)
def m():
    VR.TABLE[9].forms["warm"] = "south"
    return table()
mut("a form changed in an entry", m)
def m():
    VR.TABLE[9].forms["loom"] = "round"
    return table()
mut("a form no hall has", m)
def m():
    TU.CELL_KEYS = TU.CELL_KEYS[1:]
    return table()
mut("a record's field turn.py does not know", m)
def child(fn, q):
    try:
        q.put(fn())
    except BaseException as e:
        q.put(({"an exception in the build": 1}, {"an exception in the build": "%s: %s" % (type(e).__name__, str(e)[:160])}))
ctx = mp.get_context("fork")
bad = n = 0
for name, fn in M:
    if only and only not in name:
        continue
    q = ctx.Queue()
    p = ctx.Process(target=child, args=(fn, q)); t = time.time(); p.start(); f, ex = q.get(); p.join()
    clean = name.startswith("(none")
    ok = (not f) if clean else bool(f)
    n += 1; bad += not ok
    print("%s %s: %s  (%.0f s)" % ("ok  " if ok else "FAIL", name, "; ".join("%s [%s]" % (k, str(ex.get(k))[:110]) for k in sorted(f)[:4]) or "no check red", time.time() - t)); sys.stdout.flush()
print("%d faults and controls, %d not as they should be" % (n, bad))
sys.exit(1 if bad else 0)
