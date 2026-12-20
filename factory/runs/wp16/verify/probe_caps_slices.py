"""WP-16 verifier probes (stand-ins, no world).

P1  CAP_GROW (2 a kind) counted with the queue: one loom grown, two loom growth slots free -> does the plan queue a
    second loom while one is already queued (three looms in the end)?
P2  The closed form under the slices: two devices whose unseen repairs fall due a few clock seconds apart, one
    clot-silk in stock.  One beat of a game day gives it to the one due first; do 1 s beats (sliced) agree?
P3  A one-day background step that gets materials only via the economy mid-day: is the growth's payment backdated
    to the start of the beat (paid_t = t0) - informational.

Run from the worktree root: PYTHONDONTWRITEBYTECODE=1 python3 -B <this file>
"""
import copy
import math
import os
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_growth as T          # noqa: E402  (the suite's stand-ins: stand(), small_plan(), bloom_store())
from sentient.hollow import growth as G  # noqa: E402
from sentient.hollow import economy as ECO  # noqa: E402

GH, DAY = T.GH, T.DAY
OUT = []


def say(ok, what):
    OUT.append((ok, what))
    print(("ok   " if ok else "FAIL ") + what, flush=True)


# ---------------------------------------------------------------------- P1 CAP_GROW with queued entries
def p1():
    plan = T.small_plan()
    H, hive, ids = T.stand(plan=plan, women=4)
    g = G._g(hive)
    T.bloom_store(H, hive)
    hive["eco"]["stock"].update({"bloom": 9.0, "plates": 60.0, "silk": 20.0, "gems": 9.0})
    g["need"] = {"lumen": 0.95, "plates": 0.2, "silk": 0.2, "gems": 0.1}       # (looms make lumen? we read what it picks)
    hive["grown"] = [{"slot": "x:loom", "kind": "loom", "t": 0}]               # one loom grown already
    picks = []
    for i in range(3):
        e = G.plan(H, hive, H.now())
        picks.append((e or {}).get("kind"), )
    kinds_q = [q["kind"] for q in g["queue"]]
    looms = kinds_q.count("loom") + 1
    say(True, "P1 info: the loom makes %s; queue after three plans: %s" % (G._makes("loom"), kinds_q))
    say(looms <= G.CAP_GROW, "P1 CAP_GROW: one loom grown + %d queued = %d looms (cap %d a kind)" %
        (kinds_q.count("loom"), looms, G.CAP_GROW))
    # let them grow: how many looms grown in the end?
    T.run(H, hive, 4 * GH + DAY + 200.0, 50.0)
    grown_looms = sum(1 for x in hive["grown"] if x.get("kind") == "loom")
    say(grown_looms <= G.CAP_GROW, "P1 ... after a day: %d looms in hive['grown'] (cap %d)" % (grown_looms, G.CAP_GROW))


# ---------------------------------------------------------------------- P2 closed form under the slices
def scenario(step, offset, order):
    H, hive, ids = T.stand(wrights=1, women=0)
    G.flush(H, hive, H.now())                      # (every device's clock to now)
    G.step(H, hive, 1.0, H.now())
    ids_sorted = sorted(hive["devices"])
    n = len(ids_sorted)
    a_id, b_id = ids_sorted[order[0]], ids_sorted[order[1]]
    A, B = hive["devices"][a_id], hive["devices"][b_id]
    for d in hive["devices"].values():
        d["wear"] = 0.0
    hive["eco"]["stock"]["clotsilk"] = 1.0
    ctx = {"rhythm": ECO.level(hive, "rhythm"), "dark": set()}
    t_now = H.now()
    # B crosses wear 1 at t_now + 30 s, A at t_now + 30 + offset s
    for dev, at in ((B, 30.0), (A, 30.0 + offset)):
        r = G._rate(ctx, dev)
        dev["wear"] = 1.0 - r * at / GH
        dev["gt"] = t_now
    T.run(H, hive, 2 * GH, step)
    G.flush(H, hive, H.now())
    return (A.get("rep_t") is not None, B.get("rep_t") is not None, A.get("fault_t"), B.get("fault_t"), n)


def p2():
    bad = []
    tried = 0
    for order in ((0, 20), (5, 40), (30, 2)):
        for off in (1.0, 3.0, 7.0, 12.0, 18.0):
            try:
                one = scenario(2 * GH, off, order)
                sec = scenario(1.0, off, order)
            except IndexError:
                continue
            tried += 1
            if (one[0], one[1]) != (sec[0], sec[1]):
                bad.append((order, off, "one beat: A %s B %s" % one[:2], "1 s beats: A %s B %s" % sec[:2],
                            "faults A %.1f B %.1f" % (one[2] or -1, one[3] or -1)))
    say(True, "P2 info: %d scenarios (devices %s)" % (tried, scenario(1.0, 1.0, (0, 20))[4]))
    say(not bad, "P2 closed form with the slices: who gets the one clot-silk - one beat of 2 gh vs 1 s beats "
        "(%d of %d differ: %s)" % (len(bad), tried, bad[:3]))


# ---------------------------------------------------------------------- P3 payment moment in a long beat
def p3():
    plan = T.small_plan()
    H, hive, ids = T.stand(plan=plan, women=4)
    g = G._g(hive)
    T.bloom_store(H, hive)
    al = next(a for a in plan["alcoves"] if (a.get("spec") or {}).get("kind") == "loom")
    hive["eco"]["stock"].update({"bloom": 0.0, "plates": 30.0, "silk": 10.0, "gems": 5.0})
    g["queue"].append({"slot": al["id"], "kind": "loom", "t": H.now(), "paid": False, "paid_t": None, "t0": None,
                       "gr": 0.0, "gr_t": None, "by": None, "design": False, "flaw": None})
    t_q = H.now()
    T.run(H, hive, 0.5 * DAY, 0.5 * DAY)              # half a day, no bloom: unpaid
    hive["eco"]["stock"]["bloom"] = 3.0                # (as if the economy's settle made them in the next beat)
    T.run(H, hive, 0.5 * DAY, 0.5 * DAY)
    e = g["queue"][0] if g["queue"] else {}
    say(True, "P3 info: queued at %.0f, materials came in the beat ending %.0f, paid_t %s (beat start %.0f)" %
        (t_q, H.now(), e.get("paid_t"), H.now() - 0.5 * DAY))


if __name__ == "__main__":
    for fn in (p1, p2, p3):
        print("--", fn.__name__)
        try:
            fn()
        except Exception:
            import traceback
            traceback.print_exc()
            say(False, "%s ran to the end" % fn.__name__)
    nb = sum(1 for ok, _ in OUT if not ok)
    print("PROBES: %d FAIL" % nb if nb else "PROBES: all ok")
