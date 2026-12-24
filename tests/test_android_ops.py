"""What a machine does takes as long as it takes (sentient/androids/ops.py): every button of every kind, with somebody watching.

    python3 tests/test_android_ops.py          (about 40 s; SENTIENT_TEST_WORLD: a world to copy)

  * every button there is has a time, a moment when it comes to it, and more than one way;
  * pressed, it is announced - and what comes of it (a word, a thing, a noise) comes at its moment and not before; settled it is at once;
  * what it will not do, it says at once, and does nothing; while it is doing something it does not begin on something else;
  * taken out in the middle, the thing one has paid for is still handed over;
  * somebody of the town at one stands there until it has done - at every kind the town uses, with something in their hand and with nothing;
  * with nobody watching it all happens at once, as ever.
"""
import collections
import os
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
FAILS, N = [], [0]


def check(ok, what):
    N[0] += 1
    print(("  ok   " if ok else "  FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def main():
    import test_androids as T
    from sentient.androids import machines as MC, ops as OP, parts as P
    from sentient.core import errors
    from sentient.items import items as I
    from sentient.world import blocks as B
    miss = [(k, f) for k, v in MC.FUNCTIONS.items() for f, _ in v if f.partition(":")[0] not in OP.TIMES and (k, f.partition(":")[0]) not in OP.TIMES and f not in OP.AT_ONCE]
    check(not miss, "every button of every kind has its time %s" % miss)
    check(all(0.3 < at < dur <= 30 and ways >= 2 for dur, at, ways in OP.TIMES.values()), "each comes to it before it is done, and has more than one way")
    data = tempfile.mkdtemp(prefix="ops")
    app, s = T.make_world(data)
    h = T.Harness(data, s)
    m, mgr, pl = h.m, h.mgr, h.p
    dv = m.devices
    pl.gamemode, pl.wallet = "creative", 5000.0
    s.clock.t = ((s.clock.day + 11 / 24.0) - .25) * 1200.0
    h.goto(pl.pos, 2)
    base = [int(v) for v in pl.pos]
    y = base[1] + 30                                              # (a floor of its own, up in the air: a machine at a time)
    w = s.world
    for i in range(-3, 4):
        for j in range(-3, 4):
            w.set(base[0] + i, y, base[2] + j, B.bid("metal_plate"), 0, None)
    pl.pos = [base[0] + 0.5, y + 1.05, base[2] - 1.2]
    d = m.create("nandroid", 3, town=s.town_by_id.get(s.town_id) if hasattr(s, "town_id") else None, role="shop", pos=list(pl.pos), own=pl.id, form="head")
    n = m.bring(d["id"])
    for i, slots in enumerate(pl.inv.slots):
        pl.inv.slots[i] = None
    now = mgr.now()
    for i, (t, v) in enumerate((("the garden, and somebody singing", 0.9), ("the day the lights went out", -0.8), ("a hand on my shoulder", 0.7), ("they let me choose the curtains", 0.8))):
        n.mind.remember(now - 90000 + i * 100, "home", t, None, None, v, 0.9, tags=["android"])
    cell = (base[0], y + 1, base[2])
    dv.ops.force = True
    seen, late, early, quiet, stuck = collections.Counter(), [], [], [], []
    t0 = time.time()
    for kind in MC.ORDER:
        if kind not in MC.BLOCK:
            continue
        w.set(*cell, MC.BLOCK[kind], 0, None, tile=MC.tile(kind, 0, pl.id))
        why = m.mount(n, cell, by=pl.id, willing=True)
        if why:
            check(False, "%s takes a head: %s" % (kind, why))
            continue
        for q in (I.make("persona_lattice", 4), I.make("apple", 4), I.make("scrap_metal", 8), I.make("wire", 8), I.make("cloth", 8)):
            pl.inv.add(q)
        for fn, _ in MC.FUNCTIONS.get(kind, ()):
            if fn in OP.AT_ONCE:
                continue
            for again in range(2):                                 # (somebody with something to lose asks one not to, once)
                h.sent.clear()
                n.speech = None
                c0 = mgr.now()
                n.body.unconscious = False
                m.menu.use(None, n, fn, {"text": "town", "arg": None}, mgr.now())
                op = next((q for q in h.sent if q.get("t") == "andop" and not q.get("end")), None)
                if op is not None or not n.ad.get("at"):
                    break
            if op is None:
                quiet.append("%s/%s" % (kind, fn))
                continue
            seen[kind] += 1
            if [q for q in h.sent if q.get("t") == "say" and q.get("id") == n.id]:
                early.append("%s/%s" % (kind, fn))
            busy = dv.ops.busy(n)
            if not busy:
                stuck.append("%s/%s was not busy" % (kind, fn))
            q = dv.ops.on.get(cell)
            got = q["outs"][0][0] - c0 if q and q["outs"] else None
            for _ in range(int(op["dur"] * 10) + 20):
                s.clock.t += 0.1
                dv.step(0.1, mgr.now())
                if not dv.ops.on:
                    break
            if got is None or got < op["at"] - 0.05 or got > op["dur"] + 0.05:
                late.append("%s/%s %s of %.1f" % (kind, fn, got and round(got, 1), op["at"]))
            if dv.ops.on:
                stuck.append("%s/%s does not end" % (kind, fn))
                dv.ops.on.clear()
        if n.ad.get("at"):
            m.unmount(n)
        w.set(*cell, 0, 0, None)
        if time.time() - t0 > 45:
            break
    total = sum(seen.values())
    check(total > 95, "%d buttons of %d kinds pressed, with somebody to see it" % (total, len(seen)))
    check(not early, "nobody says what comes of it before it has come %s" % early[:8])
    check(not late, "it comes at its moment %s" % late[:8])
    check(not stuck, "and then it is done %s" % stuck[:8])
    print("       (nothing to see at: %s)" % ", ".join(quiet[:30]))
    check(len(quiet) < 30, "few have nothing to do for a head and a pack like these (%d)" % len(quiet))
    # ---- in the middle of it
    w.set(*cell, MC.BLOCK["head_vendor"], 0, None, tile=MC.tile("head_vendor", 0, pl.id))
    m.mount(n, cell, by=pl.id, willing=True)
    for i in range(len(pl.inv.slots)):
        pl.inv.slots[i] = None
    m.menu.use(None, n, "drink", {}, mgr.now())
    check(dv.ops.busy(n) and not any(pl.inv.slots), "asked for a drink: nothing in the hand yet")
    h.sent.clear()
    m.menu.use(None, n, "snack", {}, mgr.now())
    check(any(q.get("t") == "notify" and "middle" in q["text"] for q in h.sent), "it does not begin on something else meanwhile")
    check(m.pick_up(None, n) is False, "nor can the head be had out of it")
    m.unmount(n)
    check(any(pl.inv.slots), "broken off in the middle, what was paid for is there all the same")
    dv.ops.force = False
    m.mount(n, cell, by=pl.id, willing=True)
    h.sent.clear()
    m.menu.use(None, n, "snack", {}, mgr.now())
    check(not [q for q in h.sent if q.get("t") == "andop" and q["fn"] == "snack"] and sum(1 for q in pl.inv.slots if q) >= 2, "with nobody watching it is all there at once")
    # ---- somebody of the town at one: every kind they go to, by the very thing they do there
    from sentient.ai import actions as A
    m.unmount(n)
    from sentient.androids import is_android
    grown = lambda q: q is not None and q.alive and not is_android(q) and not q.d.get("species") and q.age >= 18            # noqa: E731
    v = next((q for q in mgr.active.values() if grown(q)), None)
    for i in list(mgr.index):                                       # (nobody about up here: somebody who lives in the town, then)
        if v is not None:
            break
        q = mgr.activate(i, at=[cell[0] + 0.5, y + 1.0, cell[2] - 1.5]) if mgr.index[i].get("alive") else None
        v = q if grown(q) else None
    dv.ops.force, ctx = True, mgr
    wrong, short, hands, went = [], [], set(), []
    for i, kind in enumerate(sorted(OP.SERVES)):
        if kind not in MC.BLOCK:
            continue
        w.set(*cell, MC.BLOCK[kind], 0, None, tile=MC.tile(kind, 0, pl.id))
        if m.mount(n, cell, by=pl.id, willing=True):
            continue
        n.body.unconscious = False
        v.pos, v.held = [cell[0] + 0.5, y + 1.0, cell[2] - 1.5], ("bread" if i % 2 else None)
        h.sent.clear()
        try:
            act = A.GROUP["android_use"](target=n.id, cell=list(cell))
            act.tid, act.cell, act.k, act.label, act.said, act.served, act.phase, act.t, act.secs = n.id, cell, kind, "at it", True, False, "do", 0.0, 0.0
            t, r = 0.0, "run"
            while r == "run" and t < 45.0:
                s.clock.t += 0.1
                t += 0.1
                r = act.step(v, ctx, 0.1)
                dv.step(0.1, mgr.now())
        except Exception as e:                                      # noqa: BLE001
            wrong.append("%s: %r" % (kind, e))
            dv.ops.on.clear()
            m.unmount(n)
            continue
        op = next((q for q in h.sent if q.get("t") == "andop" and not q.get("end") and q.get("by") == v.id), None)
        went.append(kind)
        if op is not None:
            hands.add(op["x"].get("h"))
            if r != "done" or t < op["dur"] or dv.ops.on:
                short.append("%s: %s after %.1f of %.1f" % (kind, r, t, op["dur"]))
        dv.ops.on.clear()
        m.unmount(n)
    check(len(went) > 25 and not wrong, "somebody of the town uses %d kinds of machine %s" % (len(went), wrong[:4]))
    check(not short, "and stands there until it has done %s" % short[:4])
    check({"bread", None} <= hands, "and what they have in their hand is what the machine is given to see %s" % sorted(map(str, hands)))
    dv.ops.force = False
    er = errors.counts() if callable(getattr(errors, "counts", None)) else getattr(errors, "counts", {})
    check(not er, "nothing went wrong quietly %s" % (er,))
    assert P
    print("%d checks, %d failed%s" % (N[0], len(FAILS), "" if not FAILS else "\n  " + "\n  ".join(FAILS)))
    T.leave(1 if FAILS else 0)


if __name__ == "__main__":
    main()
