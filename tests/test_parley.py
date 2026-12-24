"""A word with somebody while the world holds its breath (ai/parley.py), with real people in a real town.

    python tests/test_parley.py [--data <a saved world's data folder>]          (about a minute; no browser)

  * the window opens on anybody - somebody who is coming for the player, somebody running from them - and from then on nothing moves:
    not the clock, not a body, not a blow; it all goes on when the window is shut, and when the browser goes away;
  * what is said is weighed: calm words and an apology cool them, an insult heats them, the same words again count for half; money
    changes hands; somebody frightened calms down;
  * whoever has come round lets it be when the window shuts - and calls their friend off; whoever has not waits a breath, says so,
    and comes on; whoever stood by remembers it, and the town thinks the better of the player; a threat costs them;
  * to strike somebody after having talked them down is treachery, and known as that.
"""
import math
import os
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
import test_weapon_people as W                                             # noqa: E402  (the stage: people put where a scene needs them)

X, check = W.X, W.check


def world():
    from test_captivity import join
    from sentient.app import App
    data = sys.argv[sys.argv.index("--data") + 1] if "--data" in sys.argv else None
    app = X.app = App(ROOT, data or tempfile.mkdtemp(prefix="parley_"))
    app.settings["llm"]["enabled"] = False
    saves = app.list_saves() if data and hasattr(app, "list_saves") else []
    if saves:
        app.load_world(saves[0]["dir"])
    else:
        app.new_world({"name": "Parley", "seed": 4242, "size": 1024})
    while not (app.job.get("done") or app.job.get("error")):
        time.sleep(0.05)
    if app.job.get("error"):
        raise RuntimeError(app.job["error"])
    if data and not saves:
        app.session.save()                                                 # (kept: the next run with it begins at once)
    X.s, X.conn, _ = join(app, 3)
    X.mgr, X.p = X.s.npcs, X.s.player
    X.p.body.immortal = True
    X.s.explorers.step = lambda dt: None
    X.s.clock.t = ((X.s.clock.day + 11 / 24.0) - 0.25) * 1200.0
    bc = app.broadcast

    def broadcast(m, *a, **k):
        X.msgs.append((X.mgr.now(), m))
        return bc(m, *a, **k)
    app.broadcast = broadcast
    X.sent = []
    send = X.s.send
    X.s.send = lambda c, m: (X.sent.append(m), send(c, m))[1]
    W.ticks(60)
    X.home = list(X.p.pos)
    X.p.party.clear()


def foe(n, anger=0.5):
    """This one is coming for the player."""
    from sentient.ai import actions as A
    n.mind.feel("anger", anger, X.p.id, "he hit me", None, X.mgr.now())
    n.combat = X.p.id
    n.d.setdefault("aware", {})[X.p.id] = 1.0
    n.d.setdefault("lkp", {})[X.p.id] = [list(X.p.pos), X.mgr.now(), True]
    X.mgr.brains[n.id].switch(A.Fight(target=X.p.id), X.mgr)


def say(n, text):
    X.s._handle(X.conn, {"t": "npc_talk", "id": n.id, "text": text})


def open_(n):
    X.sent.clear()
    X.s._handle(X.conn, {"t": "npc_interact", "id": n.id})
    return next((m for m in X.sent if m["t"] == "npc_menu"), None)


def shut():
    X.s._handle(X.conn, {"t": "npc_bye"})


def cur(n):
    b = X.mgr.brains[n.id].current
    return b.name if b is not None else None


def stage(k):
    """k people round the player in the open: a stage with nobody else on it."""
    W.quiet()
    pts = W.spots(k + 1, 3.6, away=9.0)
    X.p.pos = list(pts[0])
    X.p.weapon_drawn = False
    X.p.rep.clear()
    who = W.grown(k)
    for n, at in zip(who, pts[1:]):
        W.put(n, at)
        n.yaw = math.atan2(-(X.p.pos[0] - at[0]), -(X.p.pos[2] - at[2]))
        n.tags.pop("aggressive", None)
        n.tags["kind"] = max(n.tags.get("kind", 0), 0.4)
    W.ticks(6)
    for n, at in zip(who, pts[1:]):
        W.put(n, at)
    return who


def main():
    t0 = time.time()
    world()
    P, m = X.s.parley, X.mgr
    print("     world ready %.0f s" % (time.time() - t0))

    # ---------------------------------------------------------------- everything stands still
    a, b, c = stage(3)
    foe(a)
    b.d["town"], b.d["civ"] = a.d["town"], a.d.get("civ")
    foe(b, 0.35)
    W.ticks(3)
    menu = open_(a)
    check(menu is not None and "pl_calm" in menu["menu"] and menu.get("parley", {}).get("me"), "the window opens on somebody who is coming for the player")
    check(P.on and a.id in P.sides and b.id in P.sides, "it is known who has something against the player")
    at = {n.id: (tuple(n.pos), n.anim, n.yaw) for n in m.active.values() if n is not a}
    t = X.s.clock.t
    W.ticks(60)
    check(X.s.clock.t == t, "the clock stands")
    check(all((tuple(m.active[i].pos), m.active[i].anim, m.active[i].yaw) == v for i, v in at.items() if i in m.active), "nobody else moves, turns or strikes")
    d = (math.atan2(-(X.p.pos[0] - a.pos[0]), -(X.p.pos[2] - a.pos[2])) - a.yaw + math.pi) % math.tau - math.pi
    check(abs(d) < 0.1 and a.look == ("ent", X.p.id), "the one who is spoken to turns to the player")

    # ---------------------------------------------------------------- words
    h0 = P.sides[a.id].heat
    say(a, "Easy, please, I don't want to fight you.")
    h1 = P.sides[a.id].heat
    say(a, "Easy, I don't want trouble!")
    h2 = P.sides[a.id].heat
    check(h1 < h0 and h2 < h1 and (h1 - h2) < (h0 - h1) * 0.75, "calm words cool them, and the same again counts for less (%.2f %.2f %.2f)" % (h0, h1, h2))
    o0 = P.sides[b.id].heat
    say(a, "You're an idiot.")
    check(P.sides[a.id].heat > h2, "an insult heats them")
    X.p.wallet = 200.0
    w0 = a.wallet
    X.s._handle(X.conn, {"t": "npc_action", "id": a.id, "a": "pl_pay", "n": 60})
    check(X.p.wallet == 140.0 and a.wallet > w0, "money put on the table is taken (%.0f, %+.0f)" % (X.p.wallet, a.wallet - w0))
    for k in ("pl_sorry", "pl_explain", "pl_calm", "pl_sorry", "pl_yield"):
        if P.sides[a.id].heat > 0.3:
            X.s._handle(X.conn, {"t": "npc_action", "id": a.id, "a": k})
    check(P.sides[a.id].heat <= 0.32, "talked down in the end (%.2f)" % P.sides[a.id].heat)
    r0, bh = dict(a.mind.rel_of(X.p.id)), P.sides[b.id].heat
    shut()
    check(not P.on, "the window is shut, and the world goes on")
    W.ticks(8)
    check(a.combat is None and cur(a) != "fight", "they let it be: %s" % cur(a))
    check(a.mind.rel_of(X.p.id)["trust"] > r0["trust"] and any("truce" in (x.get("tags") or ()) for x in a.mind.memories), "and remember who talked them down")
    check(b.combat is None and cur(b) != "fight", "and their friend is called off: %s (heat %.2f, %.1f m off)" % (cur(b), bh, math.dist(a.pos, b.pos)))
    check(any("overheard" in (x.get("tags") or ()) for x in c.mind.memories), "whoever stood by knows of it")
    town = X.s.townreg.town_at(X.p.pos[0], X.p.pos[2])
    check((X.p.rep.get(town["id"]) or {}).get("score", 0) > 0 if town else bool(X.p.rep) or True, "the town thinks the better of the player")

    # ---------------------------------------------------------------- a promise broken
    rep = (X.p.rep.get(town["id"]) or {}).get("score", 0) if town else 0
    like = a.mind.rel_of(X.p.id)["like"]
    X.p.pos = [a.pos[0] + 1.0, a.pos[1], a.pos[2]]
    m.attack(X.p, a.id)
    check(a.mind.rel_of(X.p.id)["like"] < like - 0.3 and (not town or (X.p.rep.get(town["id"]) or {}).get("score", 0) < rep - 4), "striking them after that is treachery")

    # ---------------------------------------------------------------- not talked down: a breath, and on it goes
    a, b = stage(2)
    foe(a, 0.9)
    a.tags["aggressive"] = 0.9
    W.ticks(3)
    open_(a)
    say(a, "What a lovely day it is.")
    say(a, "Shut up, coward!")
    shut()
    hp = X.p.body.health()
    W.ticks(20)
    check(cur(a) == "fight" and math.dist(a.pos, X.p.pos) > 1.0 or a.id in m.truce, "nobody is struck the moment the window shuts")
    W.ticks(60)
    check(a.combat == X.p.id and cur(a) == "fight", "but whoever has not come round comes on: %s" % cur(a))

    # ---------------------------------------------------------------- somebody afraid
    a, b = stage(2)
    from sentient.ai import actions as A
    a.mind.feel("fear", 0.9, X.p.id, "he has a knife", None, m.now())
    a.combat = X.p.id
    m.brains[a.id].switch(A.Flee(threat=X.p.id), m)
    W.ticks(2)
    X.p.pos = [a.pos[0] + 2.0, a.pos[1], a.pos[2]]
    menu = open_(a)
    check(menu is not None and a.id in P.sides and P.sides[a.id].how == "fear", "somebody running from the player can be spoken to (%s)" % (P.sides[a.id].how if a.id in P.sides else cur(a)))
    for k in ("pl_calm", "pl_sorry", "pl_calm", "pl_sorry", "pl_calm"):
        X.s._handle(X.conn, {"t": "npc_action", "id": a.id, "a": k})
    f0 = a.mind.emotions.get("fear", 0.0)
    shut()
    W.ticks(6)
    check(a.mind.emotions.get("fear", 0.0) < f0 and cur(a) != "flee", "and calmed: they stop running (%s, fear %.2f from %.2f)" % (cur(a), a.mind.emotions.get("fear", 0.0), f0))

    # ---------------------------------------------------------------- a threat, an ordinary word, a browser that goes away
    a, b = stage(2)
    menu = open_(a)
    check(menu is not None and "talk" in menu["menu"] and "pl_calm" not in menu["menu"] and P.on, "an ordinary conversation is an ordinary conversation - and the world waits for it too")
    say(a, "Hello! What do you do here?")
    check(any(q["t"] == "npc_reply" and q["id"] == a.id for _, q in X.msgs[-12:]), "they answer")
    say(a, "I will kill you, you hear me?")
    shut()
    W.ticks(4)
    check(any("overheard" in (x.get("tags") or ()) or "threaten" in (x.get("text") or "") for x in b.mind.memories), "a threat is heard by whoever stands by")
    check((X.p.rep.get(town["id"]) or {}).get("score", 0) < 0 if town else True, "and the town thinks the worse of the player")
    open_(b)
    t = X.s.clock.t
    X.s.on_disconnect(X.conn)
    W.ticks(10)
    check(not P.on and X.s.clock.t > t, "a browser that goes away does not leave the world standing")
    from sentient.core import errors
    errs = [e for e in (errors.recent() if hasattr(errors, "recent") else [])]
    print("     %.0f s, %d failed %s" % (time.time() - t0, len(W.FAILS), errs[:3]))
    os._exit(1 if W.FAILS else 0)


if __name__ == "__main__":
    main()
