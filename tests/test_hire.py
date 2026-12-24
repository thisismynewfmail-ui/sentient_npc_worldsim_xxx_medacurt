"""Work for hire and bargains (econ/hire.py), with real people in a real town: from the asking to the paying.

    python tests/test_hire.py [--data <a saved world's data folder>]          (about a minute; no browser, no language model)

  * who is asked weighs it: a child is not hired as a guard, an enemy not at all, too little brings a price, enough a yes;
  * keeping somebody company they stay with them, and are paid when the time is up; whoever is not paid remembers it, and so does the town;
  * a guard goes for whoever goes for the one they look after; something fetched is bought and brought; a word is carried, and heard;
  * a notice on the board is read by somebody, and taken; the player can take one, and be paid;
  * something sold is the other's from then on, and an android sold has changed owners, and knows it;
  * what is agreed is kept over a save.
"""
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
import test_parley as T                                                    # noqa: E402  (the world, and the stage in it)
import test_weapon_people as W                                             # noqa: E402

X, check = W.X, W.check


def main():
    T.world()
    H, m, p = X.s.hire, X.mgr, X.p
    now = m.now
    ask = lambda who, **k: H.act(X.conn, who, "hire", dict(k))                  # noqa: E731
    a, b, c = T.stage(3)
    p.wallet = 500.0
    for n in (a, b, c):
        n.stats["courage"] = 0.7
        n.mind.rel_of(p.id)["like"] = 0.1
        n.tags.pop("greedy", None)
    # ---- who, and for how much
    r = ask(a, kind="company", pay=0.5, hours=3)
    check(r["answer"] in ("ask", "no"), "too little brings a price, or a no: %s" % r["say"])
    age, b.d["age"] = b.age, 10.0
    try:
        b.age = 10.0
    except AttributeError:
        pass
    r = ask(b, kind="guard", pay=400, hours=3)
    check(r["answer"] == "no", "a child is not hired to guard anybody: %s" % r["say"])
    b.d["age"] = age
    try:
        b.age = age
    except AttributeError:
        pass
    c.mind.rel_of(p.id)["like"] = -0.8
    check(ask(c, kind="company", pay=300)["answer"] == "no", "nor anybody who cannot stand the player")
    c.mind.rel_of(p.id)["like"] = 0.1
    # ---- company, and paid for it
    r = ask(a, kind="company", pay=60, hours=1)
    check(r["answer"] == "yes" and T.cur(a) == "hired", "enough is a yes, and they set about it: %s" % T.cur(a))
    pts = W.spots(2, 9.0)
    p.pos = list(pts[1])
    W.put(a, pts[0])
    m.engaged.pop(a.id, None)
    W.ticks(160)
    check(math.dist(a.pos, p.pos) < 5.0, "they come along (%.1f m)" % math.dist(a.pos, p.pos))
    w0, w1 = p.wallet, a.wallet
    j = H.jobs[r["job"]]
    j["due"] = now() + 0.5
    W.ticks(30)
    check(j["status"] == "done" and abs(p.wallet - (w0 - 60)) < 0.1 and a.wallet > w1 + 50, "paid when the time is up (%s, %.0f from %.0f)" % (j["status"], p.wallet, w0))
    # ---- not paid
    p.rep.clear()
    r = ask(a, kind="company", pay=60, hours=1)
    p.wallet = 5.0
    H.jobs[r["job"]]["due"] = now() + 0.2
    like = a.mind.rel_of(p.id)["like"]
    W.ticks(20)
    check(a.mind.rel_of(p.id)["like"] < like - 0.2 and any(v["score"] < 0 for v in p.rep.values()), "whoever is not paid remembers it, and the town hears of it")
    p.wallet = 500.0
    # ---- a guard
    a, b = T.stage(2)
    a.stats["courage"], a.mind.rel_of(p.id)["like"] = 0.9, 0.3
    r = ask(a, kind="guard", pay=200, hours=3)
    T.foe(b, 0.8)
    m.engaged.pop(a.id, None)
    seen = []
    W.ticks(60, each=lambda i: seen.append(T.cur(a)))
    check(r["answer"] == "yes" and ("fight" in seen), "a guard goes for whoever goes for the player: %s" % sorted(set(map(str, seen))))
    for j in H.of(p.id):
        H.call_off(j, p.id)
    # ---- fetched
    a, b = T.stage(2)
    a.mind.rel_of(p.id)["like"] = 0.3
    from sentient.items import items as I
    a.inv.add(I.make("bread", 2))
    n0 = H.count(p.inv, "bread")
    r = ask(a, kind="fetch", what="bread", n=2, pay=30)
    m.engaged.pop(a.id, None)
    W.ticks(60)
    check(r["answer"] == "yes" and H.count(p.inv, "bread") == n0 + 2 and H.jobs[r["job"]]["status"] == "done", "what was asked for is brought (%d more, %s)" % (H.count(p.inv, "bread") - n0, H.jobs[r["job"]]["status"]))
    # ---- a word
    r = ask(a, kind="word", target=b.name, text="Meet me at the well, friend.", pay=30)
    m.engaged.pop(a.id, None)
    m.engaged.pop(b.id, None)
    did = []
    for _ in range(14):
        if H.jobs[r["job"]]["status"] == "agreed":
            W.ticks(60, each=lambda i: did.append(T.cur(a)) if H.jobs[r["job"]]["status"] == "agreed" else None)
    if H.jobs[r["job"]]["status"] == "agreed":
        q = m.brains[a.id].current
        print("     still at it: %s, phase %s, %.1f m from them, %.1f m from the player, %s" % (T.cur(a), getattr(q, "phase", None), math.dist(a.pos, b.pos), math.dist(a.pos, p.pos), getattr(q, "fails", 0)))
    check(any("word" in (x.get("tags") or ()) for x in b.mind.memories) and H.jobs[r["job"]]["status"] == "done", "a word is carried, and heard (%s: %s)" % (H.jobs[r["job"]]["status"], sorted(set(map(str, did)))))
    # ---- the board
    town = X.s.townreg.town_at(p.pos[0], p.pos[2]) or X.s.town_by_id[a.town]
    j = H.post(p.id, town["id"], kind="company", pay=300, hours=1)
    a.d["town"] = town["id"]
    m.brains[a.id].finish(m, interrupted=True)
    for _ in range(40):
        if j["status"] != "open":
            break
        H._taker(j, now())
    check(j["status"] == "agreed", "a notice is read, and taken by %s" % (m.name_of(j["to"]) if j["to"] else None))
    H.call_off(j, p.id)
    a, b = T.stage(2)
    a.wallet = 300.0
    j = H.post(a.id, town["id"], kind="fetch", what="bread", n=1, pay=25)
    X.s._handle(X.conn, {"t": "board_take", "id": j["id"]})
    check(j["status"] == "agreed" and j["to"] == p.id, "the player takes one")
    p.inv.add(I.make("bread", 2))
    w0 = p.wallet
    menu = T.open_(a)
    check("job_done" in menu["menu"], "and hands it over in the window")
    X.s._handle(X.conn, {"t": "npc_action", "id": a.id, "a": "job_done"})
    T.shut()
    check(j["status"] == "done" and abs(p.wallet - w0 - 25) < 0.1, "and is paid for it")
    # ---- sold
    a, b = T.stage(2)
    a.wallet, p.wallet = 900.0, 900.0
    a.inv.add(I.make("lantern", 1) if I.get("lantern") else I.make("rope", 1))
    what = "lantern" if I.get("lantern") else "rope"
    n0, n1 = H.count(p.inv, what), H.count(a.inv, what)
    d = H.propose(a.id, p.id, H.find_thing(a.id, what), 20)
    X.s._handle(X.conn, {"t": "deal", "id": d["id"], "yes": True})
    check(H.count(p.inv, what) == n0 + 1 and H.count(a.inv, what) == n1 - 1 and abs(p.wallet - 880) < 0.1 and a.wallet > 915, "something bought has changed hands, and the money too")
    andr = X.s.androids.create("domestic" if "domestic" in __import__("sentient.androids.catalog", fromlist=["CLASSES"]).CLASSES else __import__("sentient.androids.catalog", fromlist=["CLASSES"]).CLASSES[0],
                               town=town, role="shop", pos=[p.pos[0] + 1.5, p.pos[1], p.pos[2]], own=a.id)
    andr = m.active.get(andr["id"]) or m.activate(andr["id"], at=[p.pos[0] + 1.5, p.pos[1], p.pos[2]]) or m.active.get(andr["id"])
    W.ticks(5)
    check(any(q.id == andr.id for q in H.androids_of(a.id)), "somebody owns an android")
    p.wallet = 90000.0
    d = H.propose(a.id, p.id, {"android": andr.id}, 700)
    X.s._handle(X.conn, {"t": "deal", "id": d["id"], "yes": True})
    check(andr.ad.get("own") == p.id and a.wallet > 1500, "and sells it: it is the player's now")
    check(any("sold me to" in x.get("text", "") for x in andr.mind.memories), "and it knows")
    b.wallet, b.tags["curious"], b.tags["materialistic"] = 99999.0, 1.0, 1.0
    r = H.act(X.conn, b, "sell", {"android": andr.id, "price": 200})
    check(andr.ad.get("own") == b.id, "sold on, it is the next one's: %s" % r["say"])
    # ---- kept
    a.wallet = 100.0
    r = ask(a, kind="company", pay=300, hours=3)
    H.save()
    from sentient.econ.hire import Hire
    from sentient.persist import writer
    writer.flush()
    G = Hire(X.s)
    G.restore()
    check(any(q["id"] == r.get("job") and q["status"] == "agreed" for q in G.jobs.values()), "what is agreed is kept over a save")
    print("     %d failed" % len(W.FAILS))
    os._exit(1 if W.FAILS else 0)


if __name__ == "__main__":
    main()
