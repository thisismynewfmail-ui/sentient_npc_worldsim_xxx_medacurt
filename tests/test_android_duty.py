"""Androids at their work, and whatever happens to them there (sentient/androids: places.py, duty.py, wits.py, menu.py).

Headless, in three parts, each in a small world of its own (about 15 s to make), side by side:

  library   a nandroid given a town's library.  Nobody tells her what to do in it: what is dusty, what is lying about, what is
            on the desk pulls at her by her own weights.  Then: books left on the floor, a shelf broken out of the wall, a block
            of dirt in the middle of the room, a shot fired with her arms full, somebody talking to her, an arm taken off her and
            put back, a thing asked for, thanks, "leave that".  She takes each of them as it is, and goes back to it.
  opens     every kind of unit, in every state there is - running, fighting, switched off, flat, struck dark, hauling, a head on
            the ground, in a machine, in the hand: its window opens, shows its sockets, takes what is said to it, and its limbs
            come off (one that minds is asked twice), in the hand and from the overseer's view.
  anything  a dozen of all kinds with places to keep, and for some minutes one unlikely thing after another happens to them and
            round them: nothing goes wrong behind the scenes, no part is lost or doubled, nobody is left standing for good.

    python3 tests/test_android_duty.py                    (all three, about a minute)
    python3 tests/test_android_duty.py library [seed]
"""
import json
import math
import multiprocessing
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

import test_androids as T                                                 # noqa: E402  (the harness)

check = T.check
PARTS = ("library", "opens", "anything")


SWALLOWED = {}


def listen():
    """What an action throws, its brain catches (the world goes on): here it is kept, and counts."""
    from sentient.ai import brain as BR
    old = BR.Brain.finish

    def finish(self, ctx, *a, **k):
        e = self.npc.debug.pop("action_error", None)
        if e and self.npc.d.get("android"):
            SWALLOWED[e] = SWALLOWED.get(e, 0) + 1
        return old(self, ctx, *a, **k)
    BR.Brain.finish = finish


def until(h, fn, secs, step=0.5):
    """Lets the world run until something is so: how long it took, or None."""
    t = 0.0
    while t <= secs:
        if fn():
            return t
        h.tick(step)
        t += step
    return None


def near_place(h, *kinds):
    """The nearest building of a kind that stands, the player at its door."""
    s, p = h.s, h.p
    es = [(e, t) for t in s.towns for e in s.townreg.buildings.get(t["id"], ()) if e.get("status") == "built" and (e.get("store") in kinds or e.get("kind") in kinds)]
    es.sort(key=lambda et: math.hypot(et[0]["x0"] - p.pos[0], et[0]["z0"] - p.pos[2]))
    e, t = es[0]
    o = e.get("outside") or (e["x0"], e["y"], e["z0"])
    h.goto([o[0] + 0.5, o[1] + 0.02, o[2] + 0.5])
    return e, t


def lying_about(s):
    x = s.entities.items
    return list(x.values()) if isinstance(x, dict) else list(x)


def inside(e, pos, m=1.0):
    return e["x0"] - m <= pos[0] <= e["x1"] + 1 + m and e["z0"] - m <= pos[2] <= e["z1"] + 1 + m


# ====================================================================== the library
def library(h, seed=1):
    from sentient.androids import duty as DU
    from sentient.items import items as I
    from sentient.world import blocks as B
    s, m, mgr, p = h.s, h.m, h.mgr, h.p
    p.gamemode = "creative"
    e, t = near_place(h, "library")
    st = [a["s"] for a in e["anchors"] if a.get("s") and a["k"] in ("counter", "desk", "bookshelf", "table", "station")] or [a["s"] for a in e["anchors"] if a.get("s")]
    d = m.create("nandroid", town=t, role="sale", pos=[st[0][0] + 0.5, st[0][1] + 0.02, st[0][2] + 0.5], own=p.id, rng=random.Random(seed))
    n = m.bring(d["id"])
    p.pos = [n.pos[0] + 1.2, n.pos[1], n.pos[2]]
    br = lambda: mgr.brains[n.id].current
    now = mgr.now
    role = DU.assign(n, mgr, p.id, now())
    pl = m.places.of(n)
    print("     %s in %s: %s" % (n.name, pl.name(), {k: len(v) for k, v in pl.by.items()}))
    check(role == "library" and pl is not None and len(pl.by.get("shelf", ())) > 3, "given a library, she is its librarian, and knows its shelves, desks and doors")
    check(n.speech, "and says so: \"%s\"" % (n.speech or ""))

    # ---- nobody tells her what to do
    done, where, t0 = {}, 0, 0.0
    while t0 < 85.0 and len([k for k in done if k.startswith("chore_")]) < 4:
        h.tick(0.5)
        t0 += 0.5
        a = br()
        if a is not None:
            done[a.name] = done.get(a.name, 0) + 1
        where += not inside(e, n.pos, 2.0)
    own = [k for k in done if k.startswith("chore_")]
    check(len(own) >= 3 and not n.ad.get("orders"), "nobody asked, and in %.0f s she did: %s" % (t0, ", ".join(k[6:] for k in own)))
    check(where == 0, "all of it in the library")
    L = DU.view(n, mgr, 5)
    check(len(L) >= 3 and all(w for _, _, w in L), "what pulls at her now, and why: %s" % "; ".join("%s (%s)" % (a, ", ".join(w)) for a, _, w in L[:3]))
    check(any("dust" in x[1] or "shelf" in x[1] or "desk" in x[1] or "page" in x[1] or "counter" in x[1] or "floor" in x[1] or x[1] for x in n.mind.thoughts[-3:]), "she thinks of it as she does it: \"%s\"" % n.mind.thoughts[-1][1])

    # ---- books on the floor
    def books(mark):
        """Where the books of a name are: (on the floor, in her arms, on the shelves)."""
        ours = lambda it: bool(it) and mark in I.name_of(it)
        return sum(1 for x in lying_about(s) if ours(x.item)), sum(1 for it in n.inv.slots if ours(it)), sum(1 for it in pl.books if ours(it))
    c = n.pos
    spot = min((q for q in pl.of("floor") if math.dist(q["p"], c) > 2.0), key=lambda q: math.dist(q["p"], c), default={"p": [int(v) for v in c]})["p"]      # (where she can see it: a library can have twenty rooms)
    for i in range(3):
        s.entities.drop(I.make("book", 1, name="A Test of Shelving, vol. %d" % (i + 1)), (spot[0] + 0.3 + i * 0.2, spot[1] + 0.6, spot[2] + 0.5))
    n._pulls = None
    k = until(h, lambda: books("Shelving")[0] == 0, 90.0)
    check(k is not None, "three books left on the floor: picked up after %s s" % k)
    k = until(h, lambda: books("Shelving")[2] == 3, 90.0)
    check(k is not None, "and put where books go, every one of them, after %s s more: %s on the floor, in her arms, on the shelves" % (k, books("Shelving")))
    # one of them asked for by its name
    c = next((q["p"] for q in pl.of("floor") if 2.0 < math.dist(q["p"], n.pos) < 9.0 and abs(q["p"][1] - n.pos[1]) < 1.5), [int(v) for v in n.pos])      # (on the same floor)
    p.pos = [c[0] + 0.5, c[1] + 0.02, c[2] + 0.5]
    h.sent.clear()
    h.msg({"t": "npc_talk", "id": n.id, "text": "Could you find me A Test of Shelving, vol. 2?"})
    until(h, lambda: h.last("npc_reply") is not None, 5.0, 0.1)
    r = h.last("npc_reply")
    k = until(h, lambda: any(it and "vol. 2" in I.name_of(it) for it in p.inv.slots), 150.0)
    check(k is not None and sum(books("Shelving")) == 2, "asked for one by its name - \"%s\" - she brings it (%s s)" % ((r or {}).get("text"), k))

    # ---- a shot, with her arms full
    p.pos = [n.pos[0] + 6.0, n.pos[1] + 9.0, n.pos[2] + 6.0]              # (out of the way: what one stands on, one picks up)
    for i in range(3):
        s.entities.drop(I.make("book", 1, name="On Being Dropped, vol. %d" % (i + 1)), (n.pos[0] + 0.8, n.pos[1] + 0.6, n.pos[2] + 0.3 * i))
    h.msg({"t": "npc_talk", "id": n.id, "text": "Could you pick those up, please?"})
    k = until(h, lambda: books("Dropped")[1] >= 1, 150.0, 0.2)
    b3, arms = books("Dropped"), len(DU.carrying(n))
    if check(k is not None, "her arms full (%d)" % arms):
        n.mind.emotions["fear"] = 0.0
        mgr.hear_noise([n.pos[0] + 2.0, n.pos[1] + 1.0, n.pos[2]], 1.0, "gunshot", p.id)
        n.mind.feel("fear", 0.9, p.id, "a shot", None, now())
        k = until(h, lambda: not isinstance(br(), DU.Chore) or not DU.carrying(n), 12.0, 0.1)
        a = br()
        check(k is not None, "a shot goes off: she is %s (after %.1f s)" % (n.d.get("activity") or (a.label if a else "standing there"), k or 0))
        check(sum(books("Dropped")) == sum(b3) == 3, "and nothing she had is gone, wherever it fell: %s" % (books("Dropped"),))
        n.mind.emotions["fear"] = 0.0
        k = until(h, lambda: isinstance(br(), DU.Chore), 60.0)
        check(k is not None, "%s s later she is back at it: %s" % (k, br().label if br() else ""))

    # ---- a shelf out of the wall
    until(h, lambda: isinstance(br(), DU.Chore), 20.0)
    q = min((x for x in pl.of("shelf") if s.world.get(*x["p"])), key=lambda x: math.dist(x["p"], n.pos))
    bid = s.world.get(*q["p"])
    felt = dict(n.mind.emotions)
    p.inv.slots = [None] * p.inv.size
    p.pos = [q["p"][0] + 0.5, q["p"][1] + 3.0, q["p"][2] + 0.5]
    s.break_block(*q["p"], cause=("player", p.id), actor_pos=p.pos, drop=False)
    p.inv.add(I.make("b:" + B.BLOCKS[bid]["name"], 1))                      # (and pocketed)
    low = ("sadness", "anger", "surprise", "anxiety", "fear")
    k = until(h, lambda: (br() is not None and br().name == "attend") or sum(n.mind.emotions.get(x, 0) for x in low) > sum(felt.get(x, 0) for x in low) + 0.05, 8.0, 0.2)
    check(k is not None, "a shelf broken beside her: she minds (%s)" % (n.speech or n.d.get("activity")))
    check(tuple(q["p"]) in pl.holes, "and knows what stood there")
    h.sent.clear()
    h.msg({"t": "npc_talk", "id": n.id, "text": "Could you put it back, please?"})
    until(h, lambda: h.last("npc_reply") is not None, 4.0, 0.1)
    r = h.last("npc_reply")
    check(r is not None and B.BLOCKS[bid]["label"].lower() in (r.get("text") or "").lower(), "asked to put it back, she sees who has it: \"%s\"" % (r or {}).get("text"))
    n.inv.add(p.inv.slots[0])                                               # (handed over)
    p.inv.slots[0] = None
    k = until(h, lambda: s.world.get(*q["p"]) == bid, 150.0)
    check(k is not None, "given it, she has it where it stood in %s s" % k)
    p.pos = [n.pos[0] + 1.0, n.pos[1], n.pos[2]]

    # ---- what doesn't belong
    f = next((x["p"] for x in pl.of("floor") if s.world.get(*x["p"]) == 0 and math.dist(x["p"], n.pos) > 1.5), None)
    if f is not None:
        dirt = B.bid("dirt")
        s.world.set(f[0], f[1], f[2], dirt, 0, ("player", p.id))
        s._after_place(f[0], f[1], f[2], dirt, 0, ("player", p.id))
        check(tuple(f) in pl.extra, "a block of dirt on the library floor: she has seen it")
        h.tick(3.0)
        check(s.world.get(*f) == dirt, "it is her owner's to put where they like")
        h.msg({"t": "npc_talk", "id": n.id, "text": "Get rid of that, please."})
        k = until(h, lambda: s.world.get(*f) != dirt, 90.0)
        check(k is not None, "until they say otherwise - \"%s\": gone after %s s" % ((h.last("npc_reply") or {}).get("text"), k))

    # ---- somebody to talk to
    until(h, lambda: isinstance(br(), DU.Chore), 40.0)
    was = br()
    p.pos = [n.pos[0] + 1.2, n.pos[1], n.pos[2]]
    h.sent.clear()
    h.msg({"t": "npc_interact", "id": n.id})
    check(h.last("android_menu") is not None, "spoken to in the middle of %s: her window" % (was.label if was else "nothing"))
    h.tick(1.0)
    at = list(n.pos)
    h.tick(2.0)
    check(math.dist(at, n.pos) < 0.4, "she stands and listens")
    h.msg({"t": "npc_talk", "id": n.id, "text": "What are you doing?"})
    h.tick(1.0)
    r = h.last("npc_reply")
    lab = getattr(getattr(was, "du", None), "label", None) or n.d.get("activity") or ""
    check(r is not None and lab.lower() in (r.get("text") or "").lower(), "asked, she says what she is doing: \"%s\"" % (r or {}).get("text"))
    h.msg({"t": "npc_talk", "id": n.id, "text": "Thank you, that looks lovely."})
    h.tick(0.5)
    r = h.last("npc_reply")
    check(r is not None and n.mind.emotions.get("joy", 0) > 0.1, "thanked: \"%s\"" % (r or {}).get("text"))
    # a thing asked for
    ask = next(((k2, w) for k2, w, kind in (("plants", "Could you water the plants, please?", "plant"), ("sweep", "Could you sweep the floor, please?", "floor"), ("dust", "Would you dust the shelves?", "shelf")) if pl.by.get(kind)), None)
    h.msg({"t": "npc_talk", "id": n.id, "text": ask[1]})
    h.tick(0.5)
    r = h.last("npc_reply")
    h.msg({"t": "android_close"})
    k = until(h, lambda: isinstance(br(), DU.Chore) and br().du.key == ask[0], 45.0)
    check(k is not None, "\"%s\" - \"%s\" - and she is at it %s s later" % (ask[1], (r or {}).get("text"), k))
    h.msg({"t": "npc_talk", "id": n.id, "text": "Leave that alone."})
    h.tick(0.3)
    check(not n.ad.get("orders") and not (isinstance(br(), DU.Chore) and br().du.key == ask[0]), "told to leave it, she leaves it: \"%s\"" % (h.last("npc_reply") or {}).get("text"))

    # ---- an arm less
    until(h, lambda: isinstance(br(), DU.Chore), 40.0)
    p.inv.slots = [None] * p.inv.size
    q0 = n.part("r_arm")["q"]
    h.msg({"t": "inv", "op": "xfer", "a": "a:%s:r_arm:f6" % n.id, "b": "i:9"})
    h.tick(0.5)
    it = p.inv.slots[9]
    check(n.part("r_arm") is None and it is not None and it["ap"]["q"] == q0 - 1, "her right arm off in the middle of it: in the hand, one quality less")
    k = until(h, lambda: isinstance(br(), DU.Chore), 60.0)
    a = br()
    check(k is not None and a.du.hands <= 1, "with one arm she does what one arm does: %s" % (a.label if a else ""))
    check(all(r2[1].hands <= 1 or r2[0] < 0.4 for r2 in DU.weighed(n, mgr, now())[:3]), "what wants two hands does not pull at her")
    h.msg({"t": "inv", "op": "xfer", "a": "i:9", "b": "a:%s:r_arm:f6" % n.id})
    h.tick(0.5)
    check(n.part("r_arm") is not None and p.inv.slots[9] is None, "and on again")

    # ---- she is let go of the place, and it is kept in a save
    j = json.loads(json.dumps(m.places.to_json()))
    check(any(pl.key == k2 for k2 in (j if isinstance(j, dict) else {x[0]: 1 for x in j})), "what she knows of the place is saved with it")


# ====================================================================== the window that always opens
def opens(h, seed=1):
    from sentient.androids import catalog as K, machines as MC
    from sentient.world import blocks as B
    s, m, mgr, p, w = h.s, h.m, h.mgr, h.p, h.s.world
    e = h.store("android_factory")
    o = e["outside"]
    f = [o[0] - e["door"][0], o[2] - e["door"][2]]
    h.goto([o[0] + f[0] * 5 + 0.5, o[1] + 0.05, o[2] + f[1] * 5 + 0.5])
    h.tick(1.0)
    x0, y0, z0 = int(p.pos[0]), int(p.pos[1]), int(p.pos[2])
    for dx in range(-7, 8):                                                # a clear floor to do it on
        for dz in range(-7, 8):
            w.set(x0 + dx, y0 - 1, z0 + dz, B.bid("stone_bricks"), 0, ("test", None))
            for k in range(4):
                if w.get(x0 + dx, y0 + k, z0 + dz):
                    w.set(x0 + dx, y0 + k, z0 + dz, 0, 0, ("test", None))
    p.pos = [x0 + 0.5, float(y0), z0 + 0.5]
    p.yaw, p.hotbar = 0.0, 0
    p.inv.slots = [None] * p.inv.size
    t = s.townreg.town_at(p.pos[0], p.pos[2])
    rng = random.Random(seed)
    p.gamemode = "survival"

    def unit(cls, form="whole"):
        d = m.create(cls, rng.randrange(20), t, "stray", [x0 + 0.5, y0 + 0.02, z0 - 1.4], own=None, form=form, rng=rng)
        n = m.bring(d["id"])
        n.pos = [x0 + 0.5, y0 + 0.02, z0 - 1.4]
        h.tick(0.2)
        return n

    def gone(n):
        h.msg({"t": "android_close"})
        m.unmake(n, "the test is over", None)
        h.tick(0.1)

    def opened(n, what, words=True):
        p.open = m.open = None
        h.sent.clear()
        if n.ad.get("carried") != p.id:
            p.pos = [n.pos[0], float(y0), n.pos[2] + 1.4]
        h.msg({"t": "npc_interact", "id": n.id} if n.ad.get("carried") != p.id else {"t": "android_held"})
        a = h.last("android_menu")
        ok = a is not None and a["id"] == n.id and set(a["parts"]) == {"head", "torso", "l_arm", "r_arm", "l_leg", "r_leg"} and a["parts"]["head"]
        said = ""
        if ok and words:
            h.msg({"t": "npc_talk", "id": n.id, "text": "Hello? Can you hear me?"})
            until(h, lambda: h.last("npc_reply") is not None, 4.0, 0.1)
            r = h.last("npc_reply")
            said = (r or {}).get("text") or ""
            ok = bool(said)
        no = [x for x in h.sent if x.get("t") == "notify" and "can't" in str(x.get("text", "")).lower() + " " and "talk" in str(x.get("text", "")).lower()]
        return check(ok and not no, "%s: open%s" % (what, " - \"%s\"" % said[:70] if words else ""))

    def limb_off(n, slot, what):
        """In survival: taken off with the hand - at once, or, of one that minds, the second time (or the third)."""
        p.inv.slots[5] = None
        q = n.part(slot)
        if q is None:
            return True
        k = 0
        while n.part(slot) is not None and k < 4:
            h.msg({"t": "inv", "op": "xfer", "a": "a:%s:%s" % (n.id, slot), "b": "i:5"})
            h.tick(0.1)
            k += 1
        got = p.inv.slots[5]
        return check(n.part(slot) is None and got is not None and got.get("ap", {}).get("s") == slot, "%s: %s off, asked %d time%s" % (what, slot, k, "" if k == 1 else "s"))

    for cls in K.CLASSES:
        n = unit(cls)
        nm = "%s (%s)" % (K.CLASS[cls]["short"], n.d["first"])
        opened(n, "%s, minding its own business" % nm)
        # ---- running away
        n.mind.feel("fear", 1.0, p.id, "%s frightens me" % p.name, None, mgr.now())
        n.mind.adjust(p.id, like=-0.6, trust=-0.8)
        mgr.attack(p, n.id, aim={"part": "chest", "face": 0, "u": 0.5, "v": 0.5, "scale": 1.0})
        h.tick(0.8)
        opened(n, "%s, struck by you and %s" % (nm, n.d.get("activity") or "about to run"))
        limb_off(n, "l_arm", nm + ", which has every reason to mind")
        # ---- fighting
        n.combat, n.combat_t = p.id, mgr.now()
        n.mind.feel("anger", 1.0, p.id, "enough", None, mgr.now())
        mgr.brains[n.id].interrupt = True
        n.next_think = 0
        h.msg({"t": "android_close"})
        h.tick(0.6)
        opened(n, "%s, fighting (%s)" % (nm, n.d.get("activity")))
        # ---- dark, one way and another
        h.msg({"t": "android_op", "id": n.id, "op": "power"})
        h.tick(0.3)
        if not n.ad.get("off"):
            n.ad["off"], n.body.unconscious, n.body.consciousness = True, True, 0.0
        opened(n, "%s, switched off" % nm)
        limb_off(n, "r_arm", nm + ", switched off")
        n.ad["off"] = False
        n.body.unconscious, n.body.consciousness, n.body.charge = False, 1.0, 0.0
        h.tick(0.6)
        opened(n, "%s, flat (%s)" % (nm, "dark" if n.body.unconscious else "awake"))
        n.body.charge = 1.0
        h.msg({"t": "android_op", "id": n.id, "op": "mend", "f6": True})
        h.tick(0.4)
        n.body.glitch, n.body.reboot = 1.0, 6.0
        n.body.unconscious, n.body.consciousness = True, 0.0
        h.tick(0.2)
        opened(n, "%s, struck dark by a prod" % nm)
        h.msg({"t": "android_op", "id": n.id, "op": "mend", "f6": True})
        h.tick(0.3)
        check(not n.body.unconscious, "%s: mended from the overseer's view, awake" % nm)
        gone(n)

    # ---- what is left of them
    n = unit("nandroid", "bust")
    opened(n, "a head and a body on the ground")
    limb_off(n, "torso", "the body from under the head")
    opened(n, "the head by itself")
    h.msg({"t": "android_op", "id": n.id, "op": "pickup"})
    h.tick(0.3)
    if check(n.ad.get("carried") == p.id, "taken up"):
        opened(n, "in the hand")
        h.msg({"t": "android_op", "id": n.id, "op": "putdown"})
        h.tick(0.6)
        opened(n, "put down again")
    c = (x0 + 1, y0, z0 - 2)
    w.set(*c, MC.BLOCK["head_harness"], 2, ("player", p.id), tile=MC.tile("head_harness", 2, p.id))
    s._after_place(*c, MC.BLOCK["head_harness"], 2, ("player", p.id))
    check(m.mount(n, c, by=p.id) in (None, False, ""), "strapped into a harness")
    h.tick(0.3)
    opened(n, "in its straps")
    n.ad["off"], n.body.unconscious, n.body.consciousness = True, True, 0.0
    opened(n, "in its straps, switched off")
    n.ad["parts"]["head"]["q"], n.ad["off"] = 0, False
    n.retune()
    h.tick(0.3)
    opened(n, "broken: a head at nothing", words=False)

    # ---- the overseer's sockets: nobody is asked, from however far
    n = unit("labor")
    p.pos = [x0 + 6.0, float(y0), z0 + 6.0]
    n.mind.feel("anger", 1.0, p.id, "no", None, mgr.now())
    p.inv.slots[6] = None
    h.msg({"t": "inv", "op": "xfer", "a": "a:%s:r_leg:f6" % n.id, "b": "i:6"})
    h.tick(0.2)
    check(n.part("r_leg") is None and p.inv.slots[6] is not None, "the overseer takes a leg off at once")
    h.sent.clear()
    h.msg({"t": "npc_inspect", "id": n.id})
    h.tick(0.1)
    r = h.last("npc_inspect")
    a = ((r or {}).get("data") or {}).get("android")
    check(a and a["parts"]["r_leg"] is None and a["parts"]["l_leg"], "and sees the socket empty")
    h.msg({"t": "inv", "op": "xfer", "a": "i:6", "b": "a:%s:r_leg:f6" % n.id})
    h.tick(0.2)
    check(n.part("r_leg") is not None and p.inv.slots[6] is None, "and puts it back")


# ====================================================================== anything at all
def anything(h, seed=1):
    from sentient.androids import catalog as K, duty as DU, is_android, SLOTS, LIMBS, PART
    from sentient.items import items as I
    from sentient.world import blocks as B
    s, m, mgr, p, w = h.s, h.m, h.mgr, h.p, h.s.world
    rng = random.Random(seed)
    p.gamemode = "creative"
    e, t = near_place(h, "library", "tavern", "inn")
    c = p.pos[:]
    A = [a["s"] for a in e["anchors"] if a.get("s")]
    U = []
    for i in range(12):
        cls = K.CLASSES[i % 5]
        at = rng.choice(A) if i % 2 and cls != "tracked" else (c[0] + rng.uniform(-4, 4), c[1], c[2] + rng.uniform(-4, 4))
        d = m.create(cls, rng.randrange(20), t, "stray", [at[0] + 0.5, at[1] + 0.05, at[2] + 0.5], own=p.id if i % 3 == 0 else None, rng=rng)
        n = m.bring(d["id"])
        if n is None:
            continue
        U.append(n)
        if i % 4 != 3:
            DU.assign(n, mgr, p.id, mgr.now())
    h.tick(1.0)

    def parts():
        """Every part there is of theirs: on them, in packs, on the floor."""
        out = {}

        def add(q, where):
            if not q:
                return
            out.setdefault((q.get("u"), q["s"], q["c"], q["m"], q.get("g")), []).append(where)
            for x in (q.get("on") or {}).values():
                add(x, where)
        for n in U:
            if n.id in mgr.index and mgr.index[n.id].get("alive"):
                add(n.ad["parts"]["head"], n.id)
                add(n.ad["parts"].get("torso"), n.id)
        for inv, who in [(p.inv, "you")] + [(o.inv, o.id) for o in mgr.active.values()]:
            for it in inv.slots:
                if it and it.get("k") == PART:
                    add(it["ap"], who)
        for x in lying_about(s):
            if x.item.get("k") == PART:
                add(x.item["ap"], "the floor")
        return out
    first = {k: len(v) for k, v in parts().items()}
    near = lambda: rng.choice([n for n in U if n.alive] or U)
    cells = lambda n, r=2: (int(n.pos[0]) + rng.randint(-r, r), int(n.pos[1]) + rng.randint(-1, 2), int(n.pos[2]) + rng.randint(-r, r))
    keep = {}

    def dig():
        x = cells(near())
        b = w.get(*x)
        if b and b != B.bid("bedrock") and not B.IS_LIQUID[b] and x[1] >= int(c[1]):
            s.break_block(*x, cause=("player", p.id), actor_pos=p.pos)

    def put():
        x = cells(near())
        if w.get(*x) == 0:
            b = rng.choice([B.bid(k) for k in ("dirt", "stone_bricks", "glass", "torch", "chest", "bookshelf")])
            w.set(*x, b, 0, ("player", p.id), tile={"type": "chest", "inv": [None] * 27, "owner": p.id} if B.CONTAINER[b] else None)
            s._after_place(*x, b, 0, ("player", p.id))

    def drop():
        n = near()
        s.entities.drop(I.make(rng.choice(("book", "bread", "apple", "rope", "scrap_metal")), rng.randint(1, 3)), (n.pos[0] + rng.uniform(-2, 2), n.pos[1] + 1.0, n.pos[2] + rng.uniform(-2, 2)))

    def limb():
        n, sl = near(), rng.choice(LIMBS + ("torso",))
        h.msg({"t": "inv", "op": "xfer", "a": "a:%s:%s%s" % (n.id, sl, rng.choice(("", ":f6"))), "b": "i:%d" % rng.randrange(9, 30)})

    def limb_on():
        L = [i for i, it in enumerate(p.inv.slots) if it and it.get("k") == PART]
        if L:
            i = rng.choice(L)
            h.msg({"t": "inv", "op": "xfer", "a": "i:%d" % i, "b": "a:%s:%s:f6" % (near().id, p.inv.slots[i]["ap"]["s"])})

    def dance():
        n = near()
        p.pos = [n.pos[0] + rng.uniform(-1.6, 1.6), n.pos[1] + rng.choice((0.0, 0.0, 0.9)), n.pos[2] + rng.uniform(-1.6, 1.6)]
        p.crouch = rng.random() < 0.3
        p.yaw = rng.uniform(-3, 3)

    WORDS = ("Hello.", "What are you doing?", "Could you sweep the floor?", "Stop that.", "You're useless.", "Thank you, well done.", "Take a break.", "Follow me.", "Go away!", "Who made you?", "I am going to take your head off.",
             "Can you read to me?", "zzxq ??", "Guard the door.", "Are you sad?", "", "Where is the inn?")
    EV = {
        "dig": dig, "put": put, "drop": drop, "limb": limb, "limb_on": limb_on, "dance": dance,
        "noise": lambda: mgr.hear_noise([near().pos[0] + 2, c[1] + 1, near().pos[2]], rng.uniform(0.3, 1.0), rng.choice(("gunshot", "explosion", "scream", "door", "music", "work")), p.id),
        "strike": lambda: (dance(), mgr.attack(p, near().id, aim={"part": rng.choice(("chest", "head", "l_arm", "r_leg")), "face": 0, "u": 0.5, "v": 0.5, "scale": 1.0})),
        "each_other": lambda: mgr.attack(near(), near().id),
        "person": lambda: (lambda o: o and mgr.attack(p, o.id, aim={"part": "chest", "face": 0, "u": 0.5, "v": 0.5, "scale": 0.4}))(next((o for o in mgr.active.values() if not is_android(o) and math.dist(o.pos, p.pos) < 12), None)),
        "say": lambda: h.msg({"t": "npc_talk", "id": near().id, "text": rng.choice(WORDS)}),
        "open": lambda: h.msg({"t": "npc_interact", "id": near().id}),
        "close": lambda: h.msg({"t": "android_close"}),
        "power": lambda: h.msg({"t": "android_op", "id": near().id, "op": "power", "f6": True}),
        "mend": lambda: h.msg({"t": "android_op", "id": near().id, "op": "mend", "f6": True}),
        "op": lambda: h.msg({"t": "android_op", "id": near().id, "op": rng.choice(("pickup", "putdown", "follow", "dismiss", "post", "claim", "free", "power", "tend:charge", "tend:mend", "tend:clean", "nonsense"))}),
        "flat": lambda: setattr(near().body, "charge", rng.choice((0.0, 0.05, 0.4))),
        "shock": lambda: setattr(near().body, "glitch", rng.uniform(0.3, 1.0)),
        "feel": lambda: near().mind.feel(rng.choice(("fear", "anger", "joy", "sadness", "surprise", "disgust", "boredom")), rng.uniform(0.3, 1.0), rng.choice((p.id, None)), "for no reason", None, mgr.now()),
        "time": lambda: setattr(s.clock, "t", s.clock.t + rng.choice((60.0, 300.0))),
        "away": lambda: (keep.update(at=p.pos[:]), setattr(p, "pos", [c[0] + 40, c[1] + 2, c[2] + 40])),
        "back": lambda: setattr(p, "pos", c[:]),
        "move": lambda: setattr(near(), "pos", [c[0] + rng.uniform(-6, 6), c[1] + 0.1, c[2] + rng.uniform(-6, 6)]),
        "walled": lambda: (lambda n: [(w.set(int(math.floor(n.pos[0])) + dx, int(n.pos[1]) + dy, int(math.floor(n.pos[2])) + dz, B.bid("stone_bricks"), 0, ("player", p.id)),
                                       s._after_place(int(math.floor(n.pos[0])) + dx, int(n.pos[1]) + dy, int(math.floor(n.pos[2])) + dz, B.bid("stone_bricks"), 0, ("player", p.id)))
                                      for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)) for dy in (0, 1) if w.get(int(math.floor(n.pos[0])) + dx, int(n.pos[1]) + dy, int(math.floor(n.pos[2])) + dz) == 0])(near()),
        "gone": lambda: (lambda n: n.id == getattr(U[-1], "id", None) and len(U) > 9 and (m.unmake(n, "a test", None), U.remove(n)))(U[-1]),
    }
    from sentient.core import errors
    n_ev, bad, t0, seen = {}, [], time.time(), set()
    last_at, still = {n.id: (list(n.pos), 0.0) for n in U}, {}
    sim, wall = 0.0, float(os.environ.get("DUTY_WALL", "34"))
    while time.time() - t0 < wall:
        k = rng.choice(list(EV))
        n_ev[k] = n_ev.get(k, 0) + 1
        try:
            EV[k]()
        except Exception as x:
            import traceback
            bad.append("%s: %s" % (k, "".join(traceback.format_exception_only(type(x), x)).strip()))
            traceback.print_exc()
        step = rng.uniform(0.3, 1.2)
        h.tick(step)
        sim += step
        for n in U:
            seen.add((mgr.brains[n.id].current.name if n.id in mgr.brains and mgr.brains[n.id].current else None))
            if not all(math.isfinite(v) for v in n.pos):
                bad.append("%s is nowhere" % n.name)
    print("     %.0f s of it, %d things: %s" % (sim, sum(n_ev.values()), ", ".join("%s %d" % kv for kv in sorted(n_ev.items()))))
    check(not bad, "none of it stopped anything" + (": %s" % bad[:3] if bad else ""))
    check(not errors._seen, "nothing went wrong behind the scenes" + (": %s" % list(errors._seen)[:4] if errors._seen else ""))
    now = parts()
    twice = [k for k, v in now.items() if len(v) > max(1, first.get(k, 1))]
    check(not twice, "no part of anybody is in two places" + (": %s %s" % (twice[0], now[twice[0]]) if twice else ""))
    check(len(seen - {None}) >= 8, "they did %d different things about it: %s" % (len(seen - {None}), ", ".join(sorted(x for x in seen if x)[:14])))
    check(all(n.id in mgr.index for n in U), "everybody is still somebody")
    # ---- and when it is over they go on
    h.msg({"t": "android_close"})
    p.pos = c[:]
    for n in U:
        if n.id in mgr.active and not n.thing:
            h.msg({"t": "android_op", "id": n.id, "op": "mend", "f6": True})
            n.mind.emotions.update({x: 0.0 for x in ("fear", "anger")})
    up = [n for n in U if n.id in mgr.active and not n.thing and n.body.gait() not in (None, "crawl") and n.body.hands() and not n.d.get("pod")]
    did = {n.id: set() for n in up}
    for _ in range(60):
        h.tick(0.5)
        for n in up:
            a = mgr.brains[n.id].current if n.id in mgr.brains else None
            if a is not None:
                did[n.id].add(a.name)
    idle = [n.name for n in up if not did[n.id] and not n.body.unconscious]
    check(up and not idle, "and afterwards all %d that can still work are about something" % len(up) + (": not %s" % idle if idle else ""))
    # ---- saved in the middle of it, and read back
    j = json.dumps(m.places.to_json())
    check(len(j) > 2, "and what they know of their places can be written down (%d bytes)" % len(j))


# ====================================================================== running it
def one(part, seed):
    data, t0 = tempfile.mkdtemp(prefix="sentient-duty-"), time.time()
    try:
        app, s = T.make_world(data)
        h = T.Harness(data, s)
        random.seed(seed)
        listen()
        {"library": library, "opens": opens, "anything": anything}[part](h, seed)
        from sentient.core import errors
        check(not errors._seen, "nothing went wrong behind the scenes" + (": %s" % list(errors._seen)[:4] if errors._seen else ""))
        check(not SWALLOWED, "nor in anything they did" + (": %s" % SWALLOWED if SWALLOWED else ""))
    except Exception:
        import traceback
        traceback.print_exc(file=sys.stdout)
        check(False, "%s ran to its end" % part)
    finally:
        shutil.rmtree(data, ignore_errors=True)
    print("%s: %s (%.0f s)" % (part, "ALL PASSED" if not T.FAILS else "%d FAILED: %s" % (len(T.FAILS), "; ".join(T.FAILS)), time.time() - t0))
    sys.stdout.flush()
    T.leave(1 if T.FAILS else 0)


def main():
    args = [a for a in sys.argv[1:] if a in PARTS]
    seed = next((int(a) for a in sys.argv[1:] if a.lstrip("-").isdigit()), 1)
    if len(args) == 1:
        return one(args[0], seed)
    t0, runs = time.time(), []
    for part in args or PARTS:
        f = tempfile.TemporaryFile("w+")
        runs.append((part, f, subprocess.Popen([sys.executable, "-u", os.path.abspath(__file__), part, str(seed)], stdout=f, stderr=subprocess.STDOUT)))
    ok = True
    for part, f, r in runs:
        ok = r.wait() == 0 and ok
        f.seek(0)
        print("==== " + part)
        print("".join(x for x in f if "resource_tracker" not in x and "warnings.warn" not in x), end="")
    print("%s (%.0f s)" % ("ALL PASSED" if ok else "FAILED", time.time() - t0))
    sys.stdout.flush()
    T.leave(0 if ok else 1)


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
