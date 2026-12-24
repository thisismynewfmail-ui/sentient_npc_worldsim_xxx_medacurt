"""True LLM Mode (ai/agent.py), with real people in a real town and a stand-in for the language model that says what a test needs it to say.

    python tests/test_true_llm.py [--data <a saved world's data folder>]          (about a minute; no browser, no model needed)

  * off unless it is switched on: not one request is made;
  * what the model is told: who they are, what they have on and lack, their purse and goods, who is there, what was said, what they planned
    and kept; that a child is a child, and nothing sexual, ever - which is held whatever the model writes;
  * what it answers happens: they go where it says, refuse, plan, keep things for good, hire - to somebody's face, by a notice on the
    board, over the telephone where both carry one -, answer one another's offers, haggle, sell an android which then is the buyer's;
  * the player tells them to do something and they do it once the window is shut; what others decide meanwhile waits until then;
  * two people have a conversation of their own, line by line, and what they agree on is done;
  * tool calls, JSON in the text and plain words are all understood; nonsense and silence do no harm;
  * what they decided and kept is still there with the mode off - in the ordinary prompts, in their record - and no more is asked than
    the rate allows.
"""
import json
import math
import os
import sys
import time

T0 = time.time()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
import test_parley as T                                                    # noqa: E402  (the world, and the stage in it)
import test_weapon_people as W                                             # noqa: E402

X, check = W.X, W.check


class Model:
    """What the language model would say: script maps a first name to what comes next (a list of answers, used up one by one)."""
    available = True
    stats = {}

    def __init__(self):
        self.log, self.script, self.late, self.hold = [], {}, [], False

    def request(self, messages, callback, max_tokens=None, tools=None, json_mode=False, temperature=None, priority=5):
        sys_, tn = messages[0]["content"], [t["function"]["name"] for t in tools or []]
        told = sys_ if "You are " in sys_ else messages[1]["content"]
        who = told.split("You are ", 1)[1].split(" ")[0].strip(",") if "You are " in told else "?"
        kind = "chat" if tn == ["conversation"] else "talk" if priority == 0 else "own" if tools else "json"
        self.log.append({"who": who, "kind": kind, "msgs": messages, "tools": tn, "priority": priority})
        L = self.script.get((who, kind)) or self.script.get(kind) or []
        res = L.pop(0) if L else {"text": "", "tool_calls": [{"name": "wait", "args": {}}]}
        if self.hold:
            self.late.append((callback, res))
        else:
            callback(res)
        return True

    def flush(self):
        L, self.late = self.late, []
        for cb, r in L:
            cb(r)

    def configure(self):
        pass


def warm():
    """(nobody on the stage is cold, wet or hungry: that is another play)"""
    for n in X.mgr.active.values():
        b = n.body
        b.temp, b.cold_stress, b.wet = 37.0, 0.0, 0.0
        b.hunger, b.thirst, b.energy = min(b.hunger, 0.15), min(b.thirst, 0.15), max(b.energy, 0.7)


def go(k, each=None):
    for i in range(0, k, 10):
        warm()
        W.ticks(min(10, k - i), each=each)


def stage(k):
    """k people who do nothing of their own accord: what they do here is what the model has them do."""
    L = T.stage(k)
    warm()
    for n in L:
        br = X.mgr.brains[n.id]
        if br.current is not None:
            br.finish(X.mgr, interrupted=True)
        n.next_think = X.mgr.now() + 1e6
        n.mind.rel_of(X.p.id)["like"] = 0.1
    return L


def does(*calls, text=""):
    return {"text": text, "tool_calls": [{"name": k, "args": a} for k, a in calls]}


def main():
    T.world()
    s, m, p, H, M = X.s, X.mgr, X.p, X.s.hire, X.s.minds
    real, L = X.app.llm, Model()
    X.app.llm = L
    cfg = X.app.settings["llm"]
    cfg.update(enabled=True, true_rate=600, true_people=12, concurrency=6, weigh=False)
    from sentient.items import items as I
    from sentient.ai import agent as AG
    from sentient.ai import social as SOC
    p.wallet = 800.0
    # ---------------------------------------------------------------- off, as it is unless somebody switches it on
    from sentient.app import DEFAULT_SETTINGS
    a, b, c = stage(3)
    cfg["true_mode"] = DEFAULT_SETTINGS["llm"]["true_mode"]
    go(20)
    check(cfg["true_mode"] is False and not L.log and not M.on(), "it is off unless it is switched on, and then nothing is asked")
    cfg["true_mode"] = True
    # ---------------------------------------------------------------- they think, and what they are told
    a.inv.add(I.make("rope", 2))
    a.mind.feel("anxiety", 0.6, None, "the rent is due", None, m.now())
    for n in (a, b, c):
        M.wake(n.id, "a stranger has come up to you", 0.9)
    go(40)
    near = {q["who"] for q in L.log}
    check(M.on() and {a.d["first"], b.d["first"], c.d["first"]} <= near, "switched on, the people round the player think for themselves: %s" % sorted(near))
    q = next(q for q in L.log if q["who"] == a.d["first"])
    sys_, sit = q["msgs"][0]["content"], q["msgs"][1]["content"]
    check(a.name in sys_ and "Nothing sexual, ever" in sys_ and "hire somebody" in sys_, "the model is told who they are, and what is never done")
    check("You are wearing:" in sit and "purse" in sit and "ope" in sit and "the rent is due" in sit, "what they have on, what is on them, what they feel and why")
    check(b.d["first"] in sit or c.d["first"] in sit, "and who is there")
    kid_sys = M.persona(type("K", (), {})()) if False else None
    age, n0 = a.d.get("age"), len(L.log)
    # ---------------------------------------------------------------- told to do something: done once the window is shut
    L.script[(a.d["first"], "talk")] = [does(("say", {"text": "All right, I'll go home. I was tired anyway.", "feeling": "contentment", "strength": 0.3, "warmth": 0.05}), ("go", {"where": "home"}))]
    T.open_(a)
    lk = a.mind.rel_of(p.id)["like"]
    X.msgs.clear()
    T.say(a, "You look worn out. Go home and rest.")
    go(2)
    rep = [q for _, q in X.msgs if q["t"] == "npc_reply" and q["id"] == a.id]
    home = m.home_stand(a)
    check(bool(rep) and "go home" in rep[-1]["text"], "they answer in their own words: %s" % (rep[-1]["text"] if rep else None))
    check(a.mind.rel_of(p.id)["like"] > lk, "and it changes what they think of the player, at once")
    at = list(a.pos)
    go(20)
    check(math.dist(at, a.pos) < 0.05, "nothing moves while the window is up")
    check(("You are talking" not in L.log[-1]["msgs"][1]["content"]) and "is talking to you" in L.log[-1]["msgs"][1]["content"], "the model knows who is talking to them")
    T.shut()
    go(90)
    ok = T.cur(a) == "goto" or home is None or math.dist(a.pos, home) < 4
    check(ok and (home is None or math.dist(a.pos, at) > 1.0), "and once it is shut they really go (%s, %.1f m)" % (T.cur(a), math.dist(a.pos, at)))
    # ---------------------------------------------------------------- or refuse
    a, b, c = stage(3)
    L.script[(a.d["first"], "talk")] = [{"text": json.dumps({"say": "No. Do it yourself.", "feeling": "anger", "warmth": -0.1}), "tool_calls": []}]
    T.open_(a)
    X.msgs.clear()
    T.say(a, "Dance for me.")
    go(2)
    rep = [q for _, q in X.msgs if q["t"] == "npc_reply" and q["id"] == a.id]
    check(bool(rep) and rep[-1]["text"] == "No. Do it yourself.", "they can say no (and JSON in the text is understood as well)")
    # what the model must never write is never said
    L.script[(a.d["first"], "talk")] = [does(("say", {"text": "Let's have sex."}))]
    X.msgs.clear()
    T.say(a, "What now?")
    go(2)
    check(not any("sex" in str(q.get("text", "")).lower() for _, q in X.msgs), "and what is never said is not said, whatever the model writes")
    # nonsense and silence
    for bad in (None, {"text": "", "tool_calls": []}, {"text": "{{{", "tool_calls": [{"name": "fly", "args": "x"}]}, does(("go", {"where": 7}), ("sell", {}), ("answer", {"id": None}), ("hire", {"kind": "x", "pay": "many"}))):
        L.script[(a.d["first"], "talk")] = [bad]
        X.msgs.clear()
        T.say(a, "Hm?")
        go(3)
        check(any(q["t"] == "npc_reply" and q["text"] for _, q in X.msgs), "nonsense or silence from the model: they still answer (%s)" % str(bad)[:40])
    # ---------------------------------------------------------------- the others wait
    L.hold = True
    L.script[(b.d["first"], "own")] = [does(("say", {"text": "I have been thinking."}))]
    T.shut()
    M.wake(b.id, "something", 1.0)
    go(12)
    T.open_(a)
    X.msgs.clear()
    L.hold = False
    L.flush()
    go(10)
    check(not any(q["t"] == "say" and q.get("text") == "I have been thinking." for _, q in X.msgs), "what others decide while the player is talking waits")
    T.shut()
    go(6)
    check(any(q["t"] == "say" and q.get("text") == "I have been thinking." for _, q in X.msgs), "until the window is shut")
    # ---------------------------------------------------------------- a plan, and what they keep
    L.script[(a.d["first"], "own")] = [does(("plan", {"goal": "open a bakery of my own", "steps": ["save 200 coins", "find an oven"], "why": "I am tired of working for others"}), ("remember", {"text": "The player promised me an oven", "about": p.name, "weight": 0.9}))]
    M.wake(a.id, "a thought", 1.0)
    go(10)
    g = a.d.get("agent") or {}
    check(g.get("goal") == "open a bakery of my own" and len(g["steps"]) == 2, "they make a plan of their own")
    check(any("oven" in e["text"] and e["about"] == p.id for e in g["journal"]), "and keep what matters")
    L.log.clear()
    M.wake(a.id, "a thought", 1.0)
    go(10)
    q = next((q for q in L.log if q["who"] == a.d["first"]), None)
    check(q is not None and "[ ] save 200 coins" in q["msgs"][1]["content"] and "promised me an oven" in q["msgs"][1]["content"], "both are before them the next time")
    # ---------------------------------------------------------------- somebody hired, to their face: the other one has a mind of their own too
    a, b, c = stage(3)
    a.wallet, b.wallet = 300.0, 20.0
    b.inv.add(I.make("bread", 3))
    b.mind.rel_of(a.id)["like"] = 0.2
    W.put(b, W.spots(1, 9.0, away=2.0)[0])
    L.script[(a.d["first"], "own")] = [does(("hire", {"kind": "fetch", "what": "bread", "n": 2, "pay": 18, "who": b.d["first"]}))]
    took = []

    def answer_job(first, say="Gladly."):
        """(the one who is asked looks for the number of the offer in what they are told)"""
        class A_(list):
            def pop(self, i=0):
                sit_ = L.log[-1]["msgs"][1]["content"]
                k = sit_.split("To be answered (")[1].split(")")[0] if "To be answered (" in sit_ else None
                if k:
                    took.append(k)
                    del self[:]
                    return does(("answer", {"id": k, "yes": True}), ("say", {"text": say}))
                return does(("wait", {}))

            def __bool__(self):
                return not took
        L.script[(first, "own")] = A_([0] * 50)
    answer_job(b.d["first"])
    M.wake(a.id, "you are hungry and your foot hurts", 1.0)
    n0 = H.count(a.inv, "bread")
    for _ in range(12):
        go(60)
        if took and H.jobs[took[0]]["status"] == "done":
            break
    j = H.jobs.get(took[0]) if took else None
    if j is None:
        q = m.brains[a.id].current
        print("     %s at %s (%s), %s at %s, %.1f m apart; offers %s; near %s; script left %d; jobs %s; %s" % (a.d["first"], T.cur(a), getattr(q, "label", None), b.d["first"], T.cur(b), math.dist(a.pos, b.pos), M.offers, [a.id in M.near, b.id in M.near], len(L.script[(a.d["first"], "own")]),
                                                                                              [(q["id"], q["status"], q["kind"]) for q in H.jobs.values()][-3:], L.log[-1]["msgs"][-1]["content"][-300:]))
    check(j is not None and j["to"] == b.id, "one hires another to their face, who thinks about it and says yes")
    check(j is not None and j["status"] == "done" and H.count(a.inv, "bread") == n0 + 2 and b.wallet > 30, "and does it, and is paid (%s, %d coins)" % (j and j["status"], b.wallet))
    # ---------------------------------------------------------------- by a notice on the board
    L.script[(a.d["first"], "own")] = [does(("hire", {"kind": "gather", "what": "wood", "n": 4, "pay": 30, "via": "board"}))]
    t0 = len(H.on_board(a.town))
    M.wake(a.id, "the stove is cold", 1.0)
    for _ in range(16):
        go(60)
        if any(q["by"] == a.id and q["via"] == "board" for q in H.jobs.values()):
            break
    if not any(q["by"] == a.id and q["via"] == "board" for q in H.jobs.values()):
        bd, q = M.board(a.town), m.brains[a.id].current
        print("     the board: %s (%.0f m off); they are at %s %s, %s; journal %s" % (bd, math.dist(bd, a.pos) if bd else -1, T.cur(a), getattr(q, "label", None), [round(v) for v in a.pos], [e["text"] for e in a.d["agent"]["journal"]][-3:]))
    check(any(q["by"] == a.id and q["via"] == "board" for q in H.jobs.values()), "or puts up a notice for anybody (%d on the board, %d before)" % (len(H.on_board(a.town)), t0))
    # ---------------------------------------------------------------- over the telephone
    a, b, c = stage(3)
    a.wallet = 200.0
    for q in (a, b):
        for i, it in enumerate(q.inv.slots):
            if it and it["k"] == "smartphone":
                q.inv.slots[i] = None
    L.script[(a.d["first"], "own")] = [does(("hire", {"kind": "company", "pay": 25, "hours": 1, "via": "phone", "who": c.d["first"]}))]
    L.log.clear()
    M.wake(a.id, "lonely", 1.0)
    go(12)
    q = [q for q in L.log if q["who"] == a.d["first"]]
    check(len(q) > 1 and "you carry none" in q[1]["msgs"][-1]["content"], "nobody rings without a telephone, and they are told why")
    a.inv.add(I.make("smartphone", 1))
    c.inv.add(I.make("smartphone", 1))
    del took[:]
    answer_job(c.d["first"], "On my way.")
    L.script[(a.d["first"], "own")] = [does(("hire", {"kind": "company", "pay": 25, "hours": 1, "via": "phone", "who": c.d["first"]}))]
    seen = []
    M.wake(a.id, "lonely", 1.0)
    for _ in range(8):
        go(30, each=lambda i: seen.append(a.anim))
        if took:
            break
    check("phone" in seen and took and H.jobs[took[0]]["to"] == c.id and H.jobs[took[0]]["via"] == "phone", "with one, it is all done over the telephone")
    # ---------------------------------------------------------------- an android sold to the player, in the window
    a, b, c = stage(3)
    from sentient.androids.catalog import CLASSES
    town = s.townreg.town_at(p.pos[0], p.pos[2]) or s.town_by_id[a.town]
    u = s.androids.create("domestic" if "domestic" in CLASSES else CLASSES[0], town=town, role="shop", pos=[p.pos[0] + 1.5, p.pos[1], p.pos[2]], own=a.id)
    u = m.active.get(u["id"]) or m.activate(u["id"], at=[p.pos[0] + 1.5, p.pos[1], p.pos[2]]) or m.active.get(u["id"])
    go(4)
    p.wallet = 5000.0
    L.script[(a.d["first"], "talk")] = [does(("say", {"text": "She's yours for 900."}), ("sell", {"what": u.d["first"], "price": 900, "who": p.name}))]
    T.open_(a)
    X.msgs.clear()
    T.say(a, "Would you part with your android?")
    go(2)
    sit = L.log[-1]["msgs"][1]["content"]
    of = next((q for _, q in X.msgs if q["t"] == "offer"), None)
    check(u.name in sit, "they know what is theirs: %s" % u.name)
    check(of is not None and of["price"] == 900, "the offer is on the table: %s" % (of and of["text"]))
    if of:
        X.s._handle(X.conn, {"t": "deal", "id": of["id"], "yes": True})
    check(u.ad.get("own") == p.id and abs(p.wallet - 4100) < 1, "and the android is the player's")
    T.shut()
    # ---------------------------------------------------------------- one sells to another, who would rather pay less
    a, b, c = stage(3)
    warm()
    a.wallet, b.wallet = 10.0, 100.0
    a.inv.add(I.make("lantern", 1))
    a.tags["greedy"] = 0.0
    n0 = H.count(b.inv, "lantern")
    L.script[(a.d["first"], "own")] = [does(("sell", {"what": "lantern", "price": 30, "who": b.d["first"]}))]
    done = []

    class Haggle(list):
        def pop(self, i=0):
            sit_ = L.log[-1]["msgs"][1]["content"]
            k = sit_.split("To be answered (")[1].split(")")[0] if "To be answered (" in sit_ else None
            if k:
                done.append(k)
                worth = H.worth(H.deals[k]["thing"])
                return does(("answer", {"id": k, "yes": False, "price": round(max(2.0, worth * 1.1))}))
            return does(("wait", {}))

        def __bool__(self):
            return not done
    L.script[(b.d["first"], "own")] = Haggle([0])
    M.wake(a.id, "you need money", 1.0)
    for _ in range(8):
        go(30)
        if H.count(b.inv, "lantern") > n0:
            break
    if H.count(b.inv, "lantern") == n0:
        print("     %s; offers %s; deals %s; %s has %s; near %s of %s" % (done, M.offers, H.deals, a.d["first"], a.wallet, M.near, (a.id, b.id)))
    check(done and H.count(b.inv, "lantern") == n0 + 1 and a.wallet > 11, "something is sold after a little haggling (%d coins)" % a.wallet)
    # ---------------------------------------------------------------- a conversation of their own
    a, b, c = stage(3)
    from sentient.ai import actions as A
    lines = [{"who": a.d["first"], "say": "Have you seen the state of the well?"}, {"who": b.d["first"], "say": "Somebody ought to do something.", "feeling": "anger"}, {"who": a.d["first"], "say": "Then let's. Tomorrow, you and I."}]
    L.script[(a.d["first"], "chat")] = [does(("conversation", {"lines": lines, "closer": 0.1, "keep": [{"who": b.d["first"], "text": "I promised to mend the well"}], "agreed": [{"who": b.d["first"], "tool": "plan", "args": {"goal": "mend the well", "steps": ["fetch rope", "go down"]}}]}))]
    lk = b.mind.rel_of(a.id)["like"]
    X.msgs.clear()
    a.mind.needs["social"] = 0.1
    m.brains[a.id].switch(A.Socialize(other=b.id), m)
    m.brains[a.id].current.meant = True
    for _ in range(12):
        go(40)
        if (b.d.get("agent") or {}).get("goal") == "mend the well":
            break
    if not any(q["t"] == "say" and q.get("text") == lines[0]["say"] for _, q in X.msgs):
        print("     %s at %s, %s at %s, %.1f m; convos %s; purse %.1f; open %s; near %s of %s" % (a.d["first"], T.cur(a), b.d["first"], T.cur(b), math.dist(a.pos, b.pos), m.convos, M.purse, list(M.open), M.near, (a.id, b.id)))
    said = [(q["id"], q["text"]) for _, q in X.msgs if q["t"] == "say" and q.get("text") in [x["say"] for x in lines]]
    check([x[0] for x in said] == [a.id, b.id, a.id], "two people have a conversation of their own, in turn: %s" % [x[1] for x in said])
    check(b.mind.rel_of(a.id)["like"] > lk and (b.d.get("agent") or {}).get("goal") == "mend the well", "and it leaves something behind: %s" % (b.d.get("agent") or {}).get("goal"))
    # ---------------------------------------------------------------- their own decision holds - but the body does not wait for it
    br = m.brains[c.id]
    warm()
    c.next_think = 0.0
    M.mean(c, A.Idle(dur=500.0), "wait for somebody")
    held = br.current
    for _ in range(6):
        c.next_think = 0.0
        go(4)
    check(br.current is held, "what they have made up their mind to do, they do, whatever else might be nice")
    c.inv.add(I.make("bread", 2))
    for _ in range(16):
        c.body.hunger, c.next_think = 0.97, 0.0
        W.ticks(3)
        if br.current is not held:
            break
    check(br.current is not held, "but whoever is starving eats (%s)" % T.cur(c))
    # ---------------------------------------------------------------- the mode off again
    cfg["true_mode"] = False
    L.log.clear()
    go(60)
    check(not L.log, "off again, nothing more is asked")
    txt = SOC.persona_prompt(b, m, p.name, p.id)
    check("mend the well" in txt, "but the ordinary prompt still knows what they are after")
    check("mend the well" in (AG.goal_words(b) or "").lower() and "well" in SOC.template_reply(m.rng, b, "What are your plans?", m, p.id)["say"].lower(), "and so do they, without any model")
    rec = json.loads(json.dumps(b.to_json()))
    check(rec["agent"]["goal"] == "mend the well" and any("mend the well" in e["text"] for e in rec["agent"]["journal"]), "it is saved with them")
    # ---------------------------------------------------------------- no more than is allowed; and the scales
    cfg.update(true_mode=True, true_rate=1)
    M.purse, L.log[:] = 1.0, []
    for n in (a, b, c):
        n.d["agent"]["last"] = -1e6 if n.d.get("agent") else 0
    go(120)
    check(len(L.log) <= 2, "no more is asked than the rate allows (%d)" % len(L.log))
    br = m.brains[a.id]
    M.weights({"id": a.id, "w": {"wander": 1.0, "idle": 0.0}})
    check(br.tilt["wander"][0] > 1.2 and br.tilt["idle"][0] < 0.8, "and what the model says things are worth tips the scales")
    # ---------------------------------------------------------------- a child is a child
    kid = next((q for q in m.active.values() if q.alive and 5 <= q.age < 14 and not q.d.get("android") and not q.d.get("species")), None)
    if kid is not None:
        check("You are a child of" in M.persona(kid), "a child is a child to the model too")
        check("too small" in str(M.run(kid, "act", {"how": "fight", "who": a.name}, {"kind": "own", "say": []})), "and does not fight")
    X.app.llm = real
    print("     %s, %.0f s" % (M.stats, time.time() - T0))
    print("     %d failed" % len(W.FAILS))
    os._exit(1 if W.FAILS else 0)


if __name__ == "__main__":
    main()
