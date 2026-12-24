"""A town round the clock (sentient/sim/townlife.py, docs/life.md).

    python tests/test_town_life.py [seed]            (a minute or two)

The hours themselves first (what is open when, days that end after midnight, two shifts), then a real town through an evening and a
night: keepers tell their customers, put the lamps out, lock up and go home; houses go dark when people sleep; the places open late
have people in them; in the morning the doors are opened again.  Nobody is locked in.  The player finds a closed shop closed, has no
key to it, and may pick the lock.
"""
import collections
import math
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
from test_captivity import join                                  # noqa: E402

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def main():
    from sentient.app import App
    from sentient.core import errors
    from sentient.items import items as I
    from sentient.sim.townlife import TownLife, HOURS, ALWAYS
    from sentient.world import blocks as B
    t0 = time.time()
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 11

    # ---- the clock
    now = TownLife.now_of
    day = {"wake": 6.5, "bed": 22.0, "work": (8.0, 17.0)}
    check(now(day, 9, 2)["working"] and now(day, 19, 2)["evening"] and now(day, 23, 2)["night"] and now(day, 3, 2)["night"] and not now(day, 9, 5)["working"], "an ordinary day, and a day of rest")
    late = {"wake": 10.5, "bed": 27.0, "work": (15.0, 26.0)}
    q = [now(late, h, 3) for h in (1.0, 2.5, 4.0, 12.0, 16.0)]
    check(q[0]["working"] and not q[0]["night"] and q[1]["evening"] and not q[1]["working"] and q[2]["night"] and not q[3]["night"] and q[4]["working"], "a barkeep's day ends at three in the morning")
    check(all(0 <= a < 24 and a < b <= 30 for a, b in HOURS.values()), "every house of trade has hours (%d kinds)" % len(HOURS))

    data = tempfile.mkdtemp(prefix="townlife_")
    app = App(ROOT, data)
    app.settings["llm"]["enabled"] = False
    app.new_world({"name": "Night", "seed": seed, "size": 1024, "party": False})             # (alone: whoever follows one who watches from the air is soon stuck on a roof)
    while not (app.job.get("done") or app.job.get("error")):
        time.sleep(0.2)
    s, conn, ws = join(app, 4)
    p, w, mgr, reg, life = s.player, s.world, s.npcs, s.townreg, s.life
    p.body.god = p.body.immortal = True
    t = reg.town_at(p.pos[0], p.pos[2]) or min((t for t in s.towns if not t["destroyed"]), key=lambda q: math.hypot(q["x"] - p.pos[0], q["z"] - p.pos[2]))
    es = [e for e in reg.buildings[t["id"]] if e["status"] == "built" and life.hours(e) not in (None, ALWAYS) and life.outer(e)]
    print("     %s, a %s of the %s: %d houses of trade (%.0f s)" % (t["name"], t["type"], t["culture"], len(es), time.time() - t0))
    # people to keep them: every shop needs its keeper awake
    cx, cz = t["x"], t["z"]
    x, y, z = reg.spawn_point(t)
    p.pos = [x + 0.5, y + 24.0, z + 0.5]                            # (watching from above, out of the way)

    def hour(h):
        c = s.clock
        c.t = (c.day + (1 if h <= c.hour else 0) + h / 24.0 - 0.25) * 1200.0

    def run(secs, each=None):
        end = s.clock.t + secs
        k = 0
        while s.clock.t < end:
            s._tick(0.1)
            k += 1
            if each and k % 20 == 0:
                each()
    c_day = s.clock.day
    while (s.clock.day) % 6 in (4, 5):
        s.clock.t += 1200.0
    hour(15.5)
    run(30)
    mine = [e for e in es if any(nid in mgr.active for nid in life.workers(e["key"]))]
    for e in es:                                                    # (the afternoon: whatever is open is unlocked)
        if life.is_open(e):
            life.set_locks(e, False)
    check(len(mine) >= 3, "keepers about: %d shops have somebody who works there awake near by (day %d, was %d)" % (len(mine), s.clock.day, c_day))
    opens = {e["key"] for e in es if life.is_open(e)}
    check(len(opens) >= len(es) * 0.5, "in the afternoon most are open (%d of %d)" % (len(opens), len(es)))

    # ---- the evening
    acts, said, by, locked_in = collections.Counter(), [], {}, []
    say = mgr.say
    mgr.say = lambda n, text, *a, **k: (said.append((n.id, text)), say(n, text, *a, **k))[1]
    locks = life.set_locks

    def set_locks(e, on, who=None):
        if on:
            for q in life.strangers(e):
                locked_in.append((e.get("name"), getattr(q, "name", "?")))
            by[e["key"]] = who
        return locks(e, on, who)
    life.set_locks = set_locks

    def look():
        for n in mgr.active.values():
            br = mgr.brains.get(n.id)
            if br and br.current:
                acts[br.current.name] += 1
    hour(17.4)
    run(330, look)                                                   # half past five to midnight
    shut = [e for e in es if not life.is_open(e) and life.locked(e) is not None]
    done = [e for e in shut if life.locked(e)]
    check(len(shut) >= 3 and len(done) >= len(shut) * 0.9, "at %s the shops that are shut are locked (%d of %d)" % ("%.1f" % s.clock.hour, len(done), len(shut)))
    hands = [k for k, who in by.items() if who]
    check(len(hands) >= 2 or not mine, "and it was their keepers who locked them (%d of %d by hand; closing up seen %d times)" % (len(hands), len(by), acts["lock_up"]))
    check(not locked_in, "nobody was locked in %s" % locked_in[:3])
    open_now = [e for e in es if life.is_open(e)]
    check(all(life.locked(e) is not True for e in open_now), "what is open late is not locked (%s)" % sorted({e["store"] for e in open_now}))
    home = [n for nid in {i for k in hands for i in life.workers(k)} for n in [mgr.active.get(nid)] if n is not None and n.alive and (n.d.get("home") or {}).get("key")]
    at_home = [n for n in home if n.sleeping or (reg.building_at(int(n.pos[0]), int(n.pos[2])) or {}).get("key") == n.d["home"]["key"]]
    print("     of %d who locked up %d are at home by midnight; seen: %s" % (len(home), len(at_home), dict(acts.most_common(14))))

    # ---- the night
    hour(23.6)
    late_acts = collections.Counter()
    out = []

    def quiet():                                                    # (a night like any other: nothing prowling that keeps them up)
        for c in list(s.creatures.items.values()):
            if c.hostile or c.temper in ("hostile", "undead", "predator"):
                s.creatures.items.pop(c.id, None)

    def look2():
        quiet()
        for n in mgr.active.values():
            br = mgr.brains.get(n.id)
            if n.alive and br and br.current:
                late_acts[br.current.name] += 1
                if br.current.name in ("night_out", "dance", "sit"):
                    out.append(n.id)
    run(120, look2)
    asleep = [n for n in mgr.active.values() if n.alive and n.sleeping and not n.d.get("android")]
    awake = [n for n in mgr.active.values() if n.alive and not n.sleeping and not n.d.get("android")]
    check(len(asleep) > len(awake) * 0.6, "by two in the morning most people sleep (%d asleep, %d awake: %s)" % (len(asleep), len(awake), dict(late_acts.most_common(8))))
    dark = lit = 0
    for e in reg.buildings[t["id"]]:
        if e["status"] != "built" or math.hypot((e["x0"] + e["x1"]) / 2 - p.pos[0], (e["z0"] + e["z1"]) / 2 - p.pos[2]) > 70 or life.hours(e) is not None:
            continue
        L = life.lamps_of(e)
        if len(L) >= 2:
            on = sum(1 for c in L if w.get(*c) in __import__("sentient.sim.townlife", fromlist=["LIT"]).LIT)
            inside = life.inside(e)
            if all(n.sleeping for n in inside):
                dark += on == 0
                lit += on > 0
    check(dark >= max(1, lit * 2), "a house where everybody sleeps is dark (%d dark, %d with a lamp burning)" % (dark, lit))

    # ---- the player at a locked door
    e = next((e for e in done if life.outer(e) and life.locked(e)), None)
    if check(e is not None, "a shop to try"):
        a = next(a for a in e["anchors"] if a["k"] == "door" and a.get("o"))
        d, o = [int(v) for v in a["p"]], a["o"]
        p.pos = [o[0] + 0.5, float(o[1]), o[2] + 0.5]
        p.home = None
        msgs = []
        send = s.send
        s.send = lambda c, m: (msgs.append(m), send(c, m))[1]
        s.interact.use_block(conn, {"x": d[0], "y": d[1], "z": d[2]})
        check(any("Closed. They open" in str(m.get("text")) for m in msgs) and life.locked(e), "the player finds it closed (%s; %s)" % ([m.get("text") for m in msgs][:1], life.says(e)))
        v = s.economy.store_view(e["key"])
        check(v is None or v.get("closed"), "its counter does not serve (%s)" % (v or {}).get("closed"))
        s.interact.use_block(conn, {"x": d[0], "y": d[1], "z": d[2], "lock": True})
        check(life.locked(e), "and has no key to it")
        p.inv.slots[0], p.hotbar = I.make("lockpick", 8), 0
        p.skills["lockpicking"] = 0.9
        for _ in range(24):
            s.interact.use_block(conn, {"x": d[0], "y": d[1], "z": d[2], "lock": True})
            if not life.locked(e):
                break
        check(not life.locked(e), "a lockpick opens it")
        life.set_locks(e, True)
        s.send = send
        p.pos = [x + 0.5, y + 24.0, z + 0.5]

    # ---- the morning
    hour(7.0)
    run(190)
    up = [e for e in es if life.is_open(e) and life.locked(e) is not None]
    ok = [e for e in up if not life.locked(e)]
    check(len(up) >= 2 and len(ok) >= len(up) * 0.85, "at %.1f what should be open is open again (%d of %d)" % (s.clock.hour, len(ok), len(up)))
    errs = {k: v for k, v in (getattr(errors, "_seen", {}) or {}).items()}
    check(not errs, "nothing went wrong behind the scenes %s" % list(errs.items())[:4])
    print("%s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    for f in FAILS:
        print("  FAILED: " + f)
    sys.stdout.flush()
    os._exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
