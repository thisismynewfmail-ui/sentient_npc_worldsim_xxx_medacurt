"""Verifier probe (WP-15): junk saves - an absurd stones' mix, absurd shown records, absurd hoard counts.
Run from the worktree root: PYTHONDONTWRITEBYTECODE=1 python3 -B <this> """
import json, math, os, signal, sys, time
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_logistics as T
from sentient.hollow import economy as ECO
from sentient.hollow import logistics as L

class Slow(Exception):
    pass

def timed(what, fn, limit=3):
    def on(*a):
        raise Slow()
    signal.signal(signal.SIGALRM, on)
    signal.alarm(limit)
    t0 = time.time()
    try:
        r = fn()
        print("ok    %-60s %.3f s -> %r" % (what, time.time() - t0, r if not isinstance(r, list) else len(r)))
    except Slow:
        print("HANG  %-60s still running after %d s" % (what, limit))
    except Exception as e:
        print("RAISE %-60s %s: %s" % (what, type(e).__name__, e))
    finally:
        signal.alarm(0)

for val in (1e7, 1e300):
    H, hive = T.rig()
    T.hall(H, hive)
    hive["eco"]["logi"] = {"gems_q": {"gem_ruby": val}}
    timed("stock_items(gem_ruby) with gems_q ruby=%g" % val, lambda: L.stock_items(hive, "gem_ruby"))
    H, hive = T.rig()
    T.hall(H, hive)
    hive["eco"]["logi"] = {"gems_q": {"gem_ruby": val}}
    timed("mirror() with gems_q ruby=%g" % val, lambda: H.logi.mirror(hive))

# a hoard stack with an absurd count (a save): the chests, stock_items, take, route
H, hive = T.rig()
T.hall(H, hive)
hive["vault_q"] = [{"k": "rope", "n": 1e12}]
timed("chest_rows with a hoard stack of 1e12 ropes", lambda: L.chest_rows(hive, 8))
H, hive = T.rig()
T.hall(H, hive)
hive["vault_q"] = [{"k": "rope", "n": 1e12}]
timed("mirror with a hoard stack of 1e12 ropes", lambda: H.logi.mirror(hive))
H, hive = T.rig()
hive["vault_q"] = [{"k": "rope", "n": 10**15}]
timed("hoard_add 1 rope onto a 1e15 stack", lambda: L.hoard_add(hive, [{"k": "rope", "n": 1}]))
H, hive = T.rig()
timed("hoard_add a stack of 1e9 ropes (a caller's junk)", lambda: L.hoard_add(hive, [{"k": "rope", "n": 1e9}]))
