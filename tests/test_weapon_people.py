"""What people make of the arsenal's weapons, and do with them, in a live world (ai/gunpoint.py, melee.py, handling.py,
law.py; docs/arsenal.md, "Weapons in people's lives"):

  * a weapon held on them: everybody who has one pointed at them knows it within a moment and answers it, not all in the
    same way; nobody makes small talk while it is on them; put away, they come out of it, and remember who it was;
  * told to: hands up, down on the ground, let go of it - most people do as they are told by somebody with a gun on them; a
    child is never told anything, and only hides, runs or cries;
  * a shot past somebody makes them flinch, duck or throw themselves down;
  * at arm's length: every blow is drawn back before it lands, long enough to be seen, and lands within the weapon's reach;
    some are dodged, parried or simply miss; whoever is out cold is neither struck nor shot any more;
  * how far they go: a quarrel is fists, whatever they carry; more once the other one has a weapon out, all they have
    against somebody who has killed;
  * a weapon in their hands when nobody is being fought: a farmhand puzzles over an alien rifle; a jam is worked free
    without filling the magazine; what the shopkeeper takes down to show you is back in the shop's stock afterwards; what
    slips out of their fingers is picked up again; no child ever has a weapon drawn, and one offered to a child is refused;
  * the law: a thief is told to stop, gives it back, pays and is let go, and nobody fires at them; a child who took a watch
    gets a word, and no weapon comes out; one crime told by many is fined once; blow after blow with a club brings a shot
    over their heads before anything else, and so does a prod used under the guard's gun, but not a blade; a weapon left
    lying about is kept, and given back; nobody is told tales about themselves;
  * what a blow has done inside them (life/anatomy.py): a pistol in the head puts out, in the thigh nobody; a rifle through the
    chest kills where a knife seldom does; the spine: the legs are gone, and they lie there and call; a lung: they cough blood and
    speak in snatches; the windpipe: they cannot speak at all; an artery spurts until it is bound; a doctor saves people a bandage
    does not; the wounded go to one by themselves, and then to bed;
  * what lies on the ground: a hard one kneels by somebody dead and takes the pistol and the rounds, the pious let it lie, a
    guard takes it into keeping; their own people see you take it, say so, and thank you when they get it back; whoever has
    their weapon struck out of their hand goes down for it, and whoever still has theirs may send it off with a boot;
  * something in between: over a fence only what shows above it is struck, round it if there is a way, and nothing at all goes
    through glass - it is the glass that gets it, with words to go with it, until they have had enough and leave it at that;
    whoever is up on something has things thrown at them; a gun is taken to where it can see;
  * somebody runs, and somebody runs after them: blows fall on the run; whoever is after them has enough of it in the end, and stands
    there out of breath; whoever runs does not go back to their work with the other one behind them; some stand their ground, some
    back away with their hands open; afterwards they keep out of that one's way, and tell the watch;
  * animals: a hound the prod has touched is stunned, does not bite in that time, and has had enough of it after a few; cattle move
    off from it, and the ones beside them; shot in the leg they go lame, and show it, and the wound; what is shot in the air comes
    down; the dead come on; somebody who fights a beast talks to it as to a beast, and it does not stand in the middle of them;
  * blood stays where it fell: a trail behind whoever walks off bleeding, a pool under whoever lies there, a spray on the ground
    and the wall behind a hit; it is trodden about, washed off by rain, gone with the block it was on, and saved with the world;
    the watch, a doctor, the curious kneel by it, follow it and find who it came from, others will have none of it; a child
    fetches a grown-up; people scrub it off their own floor; and a guard asks whoever stands by it with a weapon out;
  * a guard deals with somebody they cannot reach from where they are; looks round where somebody was last seen, lets it be,
    and knows them again; goes to where they are told it happened;
  * every pose, act and carry the server names is one the browser can draw (Node.js).

    python tests/test_weapon_people.py [seed] [--only=held,orders,child,past,arms,cold,far,aimed,hands,law,hurt,inside,spoils,barred,chased,beasts,blood,gone,names]
"""
import ast
import collections
import itertools
import json
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


class X:
    """The world the scenes play in, and what was seen in it."""
    app = s = conn = mgr = p = None
    msgs = []                     # (time, message) of everything broadcast
    poses, acts, carries = set(), set(), set()     # names the server has sent
    armed_kids, helping_kids, errors = set(), set(), []
    used = set()


# ====================================================================== the stage
def world(seed):
    from test_captivity import join
    from sentient.app import App
    X.data = tempfile.mkdtemp(prefix="weapon_people_")
    app = X.app = App(ROOT, X.data)
    app.settings["llm"]["enabled"] = False
    app.new_world({"name": "Arsenal", "seed": seed, "size": 2048})
    while not (app.job.get("done") or app.job.get("error")):
        time.sleep(0.1)
    if app.job.get("error"):
        raise RuntimeError(app.job["error"])
    X.s, X.conn, _ = join(app, 3)
    X.mgr, X.p = X.s.npcs, X.s.player
    X.p.body.immortal = True
    X.s.explorers.step = lambda dt: None                                     # (and nobody sets out for the hills in the middle of it)
    env = X.s.weather.env_at
    X.s.weather.env_at = lambda pos, **kw: dict(env(pos), temp_c=max(17.0, env(pos)["temp_c"]), wet=0.0, raining=False)     # (nor goes in to the fire)
    X.s.clock.t = ((X.s.clock.day + 11 / 24.0) - 0.25) * 1200.0
    bc = app.broadcast

    def broadcast(m, *a, **k):
        X.msgs.append((X.mgr.now(), m))
        return bc(m, *a, **k)
    app.broadcast = broadcast
    ticks(80)
    X.home = list(X.p.pos)
    for q in X.mgr.active.values():
        q.d.pop("party", None)
    X.p.party.clear()


def go(pos):
    """The player somewhere else: the ground there, and the people."""
    w = X.s.world
    X.p.pos = [float(pos[0]), float(pos[1]), float(pos[2])]
    cx, cz = int(pos[0]) >> 4, int(pos[2]) >> 4
    near = [(cx + dx, cz + dz) for dx in range(-2, 3) for dz in range(-2, 3)]
    for c in near:
        w.request(*c)
    for c in near:
        w.wait_chunk(c[0], c[1], 30)
    ticks(60)


def ticks(n, each=None):
    """The world for n ticks - and what must never be, looked for in every one of them."""
    from sentient.items import weapongen as WG
    m = X.mgr
    for i in range(n):
        if each is not None:
            each(i)
        X.s._tick(0.05)
        now = m.now()
        for q in m.active.values():
            if q.d.get("species"):
                continue
            if q.age < 14 and getattr(q, "wdrawn", False) and WG.spec(m._held_inst(q)) is not None:
                X.armed_kids.add(q.name)
            if q.age < 14 and doing(q)[0] == "aid" and m.brains[q.id].current.role != "child":
                X.helping_kids.add(q.name)
            w = getattr(q, "wp", None)
            if w:
                X.poses.add(w[0])
            o = {}
            m._snap_arms(q, o, now, 0)
            if o.get("wa"):
                X.acts.add((WG.spec(m._held_inst(q)) or {}).get("a") and (WG.spec(m._held_inst(q))["a"], o["wa"][0]))
            if o.get("wc"):
                X.carries.add(((WG.spec(m._held_inst(q)) or {}).get("a"), o["wc"]))
            for k in ("action_error", "arsenal_error", "aftermath_error"):
                if q.debug.get(k):
                    X.errors.append("%s: %s" % (q.name, q.debug.pop(k)))


def grown(k=1, guard=False):
    """k grown-ups nobody has used yet, their weapons put aside."""
    m = X.mgr
    fit = lambda n: n.alive and 18 <= n.age < 64 and not n.d.get("species") and not n.d.get("android") and not n.d.get("exp") and not n.body.unconscious \
        and (n.profession in ("guard", "soldier")) == guard and not getattr(m.brains[n.id].current, "pinned", False)
    r = [n for n in m.active.values() if n.id not in X.used and fit(n) and not n.sleeping]
    if len(r) < k:                                        # (everybody has had a turn: the first ones again, if they are well)
        X.used.clear()
        r = [n for n in m.active.values() if fit(n) and n.body.health() > 0.8]
    if len(r) < k:                                        # (a small town, and some of them have died in here: more of them out of doors)
        t = min(X.s.towns, key=lambda t: math.hypot(t["x"] - X.p.pos[0], t["z"] - X.p.pos[2]))
        for nid in list(m.by_town.get(t["id"], [])):
            sm = m.index.get(nid) or {}
            if len(r) < k and sm.get("alive") and nid not in m.active and not sm.get("exp") and 18 <= sm.get("age", 0) < 64 and (sm.get("prof") in ("guard", "soldier")) == guard:
                m.activate(nid, at=[X.p.pos[0] + 2.0, X.p.pos[1], X.p.pos[2]])
                if nid in m.active and nid in m.brains and fit(m.active[nid]):
                    m.active[nid].sleeping = False
                    r.append(m.active[nid])
    r = r[:k]
    for n in r:
        X.used.add(n.id)
        calm(n)
        if not guard:
            bare(n)
    return r


def people(k):
    """k of them, one after another (whoever is about by then)."""
    for _ in range(k):
        yield grown(1)[0]


def bare(n):
    from sentient.ai import weaponmind as WM
    for i, _ in WM.weapon_slots(n):
        n.inv.slots[i] = None
    n.held = n.hw = None
    n.wdrawn = False


def quiet():
    """Before the next scene: everybody well, nobody in the middle of anything, no weapon out or lying about, the guard elsewhere."""
    m = X.mgr
    away()
    if math.dist(X.p.pos, X.home) > 40.0:
        go(X.home)
    h = (X.s.clock.t / 1200.0 + 0.25) % 1.0 * 24.0
    if h > 16.0 or h < 7.0:                             # (nobody stands about in the dark: the next morning)
        X.s.clock.t += ((10.0 - h) % 24.0) / 24.0 * 1200.0
        for n in m.active.values():
            n.sleeping, n.body.energy = False, 1.0
        ticks(40)
    ticks(10)
    for e in list(X.s.entities.items.values()):
        if (e.item or {}).get("w"):
            X.s.entities.items.pop(e.id, None)
    getattr(m, "gp_h", {}).clear()
    getattr(m, "after_who", {}).clear()
    X.p.bounty = 0.0
    for k in ("law_done", "law_took", "law_began", "law_open"):         # (and nobody is wanted for what they did in there)
        getattr(m, k, {}).clear()
    for n in list(m.active.values()):
        if n.alive and not n.d.get("species") and n.id in m.brains and not n.sleeping:
            n.body.full_heal()
            calm(n)
            n.d.pop("kd", None)
            for r in n.mind.rel.values():                   # (whoever fought in one scene goes on with it in the next, otherwise)
                r["like"], r["fear"] = max(r.get("like", 0.0), 0.0), 0.0
            for x in n.mind.intents.of("report") + n.mind.intents.of("pursue"):
                n.mind.intents.drop(x)
            n.body.hunger, n.body.thirst, n.body.bladder, n.body.energy = 0.1, 0.1, 0.1, 1.0      # (nor goes off for a drink in the middle of it)
        if n.alive and n.profession in ("guard", "soldier"):
            n.body.immortal = True
            stay(n, secs=99999)                         # (a guard comes to every shot and every cry, and into every scene)
    ticks(5)


def here(n):
    """Somebody the world has stopped following (they are far off, or we are): back among those near the player."""
    m = X.mgr
    if n.id not in m.active:
        m.activate(n.id, at=[X.p.pos[0] + 2.0, X.p.pos[1], X.p.pos[2]])
    return m.active.get(n.id)


def calm(n):
    """Whatever they were in the middle of is over, and forgotten."""
    b = X.mgr.brains.get(n.id)
    if b is None:
        here(n)
        ticks(2)
        b = X.mgr.brains[n.id]
    if b.current:
        b.current.pinned, b.current.interruptible = False, True
        b.finish(X.mgr, interrupted=True)
    n.combat = n.gp = n.wp = n.gp_want = None
    n.gp_yield = 0.0
    for k in ("ch_off", "ch_even", "ch_way", "ch_kept", "oor_left", "fought"):
        n.__dict__.pop(k, None)
    n.sitting, n.sleeping = None, False
    n.mind.emotions["fear"] = n.mind.emotions["anger"] = 0.0
    n.vel = [0.0, 0.0, 0.0]


def arm(n, arch, faction=None, ld=None, ammo=30, seed=7):
    """A weapon into their pack: the instance they carry."""
    from sentient.ai import handling as HD
    from sentient.items import weapongen as WG
    w = WG.make_shock_stick() if arch == "shockstick" else WG.generate(seed=seed, archetype=arch, rarity=1, **({"faction": faction} if faction else {}))
    mag = w["w"]["st"].get("mag")
    w["ld"] = (int(mag) if ld is None else ld) if mag else 0
    n.inv.add(w)
    if ammo and w["w"]["st"].get("ammo"):
        n.inv.add({"k": w["w"]["st"]["ammo"], "n": ammo})
    return HD.mine(n, w["w"]["id"])


def spots(k=2, gap=5.0, away=0.0):
    """k places in the open, gap apart, in sight of one another (away: at least so far from anybody else)."""
    from sentient.ai import nav
    from sentient.ai import perception as P
    s = X.s
    for t in range(1500):
        c = nav.nearest_standable(s.world, int(X.home[0]) + random.randint(-30, 30), int(X.home[1]), int(X.home[2]) + random.randint(-30, 30), 2)
        if not c or s.townreg.building_at(c[0], c[2]) or (away and any(math.dist(q.pos, c) < away for q in X.mgr.active.values())):
            continue
        a, out = random.random() * math.tau, [c]
        for j in range(1, k):
            b = a + (j - 1) * math.tau / max(1, k - 1)
            q = nav.nearest_standable(s.world, int(c[0] + math.cos(b) * gap), c[1], int(c[2] + math.sin(b) * gap), 1)
            if not q or abs(q[1] - c[1]) >= 1 or not nav.segment_clear(s.world, (c[0] + .5, c[1] + 1, c[2] + .5), (q[0] + .5, q[1] + 1, q[2] + .5)) \
                    or min(P.raycast_visibility(s.world, (c[0] + .5, c[1] + h, c[2] + .5), (q[0] + .5, q[1] + h, q[2] + .5)) for h in (1.2, 1.5)) < 0.9:
                break
            out.append(q)
        if len(out) == k:
            return [[c[0] + 0.5, float(c[1]), c[2] + 0.5] for c in out]
    raise RuntimeError("no open place found")


def put(n, at, facing=None):
    n.pos = list(at)
    n.vel = [0.0, 0.0, 0.0]
    if facing is not None:
        n.yaw = math.atan2(-(facing[0] - at[0]), -(facing[2] - at[2]))
    if n is not X.p:
        n.next_perceive = 0


def see(n, who, tries=40):
    """They have noticed who is standing there."""
    m = X.mgr
    n.d.setdefault("aware", {})[who] = 1.0
    for _ in range(tries):
        if m.known_pos(n, who, 1.0) is not None:
            return True
        at = m.entity_pos(who)
        n.yaw = math.atan2(-(at[0] - n.pos[0]), -(at[2] - n.pos[2]))
        n.next_perceive = 0
        ticks(1)
    return False


def fight(n, who, **k):
    from sentient.ai import actions as A
    see(n, who)
    n.combat = who
    return X.mgr.brains[n.id].switch(A.Fight(target=who, **k), X.mgr)


def stay(n, face=None, secs=60):
    from sentient.ai import actions as A
    X.mgr.brains[n.id].switch(A.Stay(face=face, secs=secs), X.mgr)
    X.mgr.brains[n.id].current.pinned = True


def since(i, *kinds):
    """The effects of these kinds broadcast since message i: [(time, message)]."""
    return [(t, x) for t, x in X.msgs[i:] if x.get("kind") in kinds]


def said(i, who):
    return [x["text"] for t, x in X.msgs[i:] if x.get("t") == "say" and x.get("id") == who and x.get("text")]


def draw(arch="pistol", aim=True, faction="meridian"):
    """The player's own weapon out, on whoever stands before them."""
    from sentient.items import weapongen as WG
    p = X.p
    w = WG.make_shock_stick() if arch == "shockstick" else WG.generate(seed=77, faction=faction, archetype=arch, rarity=1)
    w["ld"] = w["w"]["st"].get("mag") or 0
    p.inv.slots[3] = w
    p.hotbar, p.weapon_drawn, p.aiming = 3, True, aim
    return w


def away():
    X.p.weapon_drawn = X.p.aiming = False
    X.p.inv.slots[3] = None


def face(n):
    p = X.p
    p.yaw = math.atan2(-(n.pos[0] - p.pos[0]), -(n.pos[2] - p.pos[2]))
    p.pitch = math.atan2(n.pos[1] + 1.1 - p.pos[1] - 1.62, math.dist(n.pos, p.pos))


def strike(v, arch, part):
    """A blow of the player's, there, as the browser sends it: the player steps up to them, and it is repeated until it lands."""
    m, p = X.mgr, X.p
    draw(arch, aim=False, faction="foundry")
    p.pos = [v.pos[0] - math.sin(v.yaw) * 1.5, v.pos[1], v.pos[2] - math.cos(v.yaw) * 1.5]
    face(v)
    for _ in range(30):
        v.struck = None
        m.attack(p, v.id, aim={"part": part, "face": 0, "u": 0.5, "v": 0.5})
        if v.struck is not None and v.struck[3] == part:
            break
        v.body.full_heal()
    v.d.pop("kd", None)
    return v.struck


def gone(v):
    """... and is gone."""
    away()
    X.p.pos = [v.pos[0] - 34.0, v.pos[1], v.pos[2] - 34.0]


def laid_out(v):
    """Out cold, by a knock on the head."""
    m = X.mgr
    v.body.hit("head", 8, "blunt", X.p.id, m.rng, now=m.now(), face=0, u=0.5, v=0.4)
    v.body.consciousness, v.body.unconscious = 0.1, True
    v.struck = (m.now(), "blunt", 0.8, "head", X.p.id)


def watchman():
    """The guard of the town we are in: here, if they are anywhere, and with a revolver."""
    m, s, p = X.mgr, X.s, X.p
    t = min(s.towns, key=lambda t: math.hypot(t["x"] - p.pos[0], t["z"] - p.pos[2]))
    g = next((q for q in m.active.values() if q.alive and q.adult() and q.profession in ("guard", "soldier") and not q.d.get("exp")), None)
    for nid in m.by_town.get(t["id"], []) if g is None else ():
        sm = m.index.get(nid) or {}
        if sm.get("alive") and sm.get("prof") in ("guard", "soldier") and nid not in m.active and not sm.get("exp"):
            m.activate(nid, at=[p.pos[0] + 2.0, p.pos[1], p.pos[2]])
            g = m.active.get(nid)
            break
    if g is None:
        print("     (no guard in this town: not looked at)")
        return None
    ticks(4)
    calm(g)
    bare(g)
    arm(g, "revolver", "foundry", ld=6)
    for x in list(g.mind.intents.of("pursue")):
        g.mind.intents.drop(x)
    return g


def doing(n):
    b = X.mgr.brains.get(n.id)
    c = b.current if b else None
    return c.name if c else None, getattr(c, "mode", None)


def tale_of(*folk):
    """What these people went on to do: ([(seconds, what each of them was at)], the function to call every tick)."""
    tale = []

    def each(i):
        st = tuple(doing(n)[0] for n in folk)
        if not tale or tale[-1][1] != st:
            tale.append((round(X.mgr.now() - t0, 1), st))
    t0 = X.mgr.now()
    return tale, each


# ====================================================================== scenes
def sec_held():
    """A pistol held on one after another."""
    m, p = X.mgr, X.p
    knew, answers, late, chat, over, remember = 0, collections.Counter(), [], [], 0, 0
    SMALL = ("weather", "square", "harvest", "Family is", "run off my feet")
    for n in people(8):
        a, b = spots(2, 4.5)
        put(n, a, b)
        put(p, b)
        calm(n)
        face(n)
        ticks(4)
        see(n, p.id)
        i0, t0, t_know, t_do = len(X.msgs), m.now(), None, None
        draw()

        def each(i):
            nonlocal t_know, t_do
            face(n)
            if i < 6:
                n.yaw = math.atan2(-(p.pos[0] - n.pos[0]), -(p.pos[2] - n.pos[2]))       # (they are looking at you as it comes up)
            g = getattr(n, "gp", None)
            if g is not None and g.aim == 2 and t_know is None:
                t_know = m.now() - t0
            what = doing(n)
            if t_do is None and (what[0] in ("gunpoint", "flee", "fight", "brandish", "startle") or getattr(n, "wp", None)):
                t_do = m.now() - t0
            if what[0] in ("gunpoint", "flee", "fight", "brandish"):
                answers[what[1] or what[0]] += 1
        ticks(100, each)
        knew += t_know is not None and t_know < 2.0
        if t_do is None or t_do > 3.5 or t_know is None:
            g = getattr(n, "gp", None)
            late.append("%s (%s, sees you %.1f, clear %s, afraid %.2f, knew %s, did %s)" % (n.d["first"], doing(n), n.d.get("aware", {}).get(p.id, 0.0), g and g.los, g.f if g else 0.0, t_know, t_do))
        chat += [x for x in said(i0, n.id) if any(w in x for w in SMALL)]
        away()
        ticks(260)
        over += doing(n)[0] != "gunpoint" and getattr(n, "wp", None) is None or n.id not in m.active
        remember += any(x.get("who") == p.id and any(w in (x.get("text") or "") for w in ("pistol", "gun", "weapon", "pointed", "held")) for x in n.mind.mem.items)
    check(knew >= 7, "a pistol held on them: they know it at once (%d of 8)" % knew)
    check(len(late) <= 1, "... and answer it within a moment (all but %s)" % (late or "nobody"))
    check(len(answers) >= 4, "... not all in the same way: %s" % dict(answers.most_common(12)))
    check(not chat, "nobody makes small talk while it is on them (%s)" % chat[:3])
    check(over >= 7, "put away, they come out of it (%d of 8)" % over)
    check(remember >= 6, "and remember who it was (%d of 8)" % remember)
    # behind somebody's back
    n = grown(1)[0]
    a, b = spots(2, 6.0)
    put(n, a, [2 * a[0] - b[0], a[1], 2 * a[2] - b[2]])
    put(p, b)
    calm(n)
    stay(n)
    n.d.setdefault("aware", {}).pop(p.id, None)
    face(n)
    draw()
    p.crouch = True
    knew = [False]

    def behind(i):
        n.yaw = math.atan2(p.pos[0] - n.pos[0], p.pos[2] - n.pos[2])
        face(n)
        knew[0] |= getattr(n, "gp", None) is not None and n.gp.resp
    ticks(24, behind)
    p.crouch = False
    away()
    m.brains[n.id].current and setattr(m.brains[n.id].current, "pinned", False)
    check(not knew[0], "held on somebody's back, unseen and unheard, it is nothing they know about")


def sec_orders():
    """Told what to do, a gun on them."""
    m, p = X.mgr, X.p
    want = {"hands": ("up",), "flat": ("flat",), "kneel": ("kneel",)}
    got = collections.Counter()
    for key, modes in want.items():
        for n in people(5):
            a, b = spots(2, 4.0)
            put(n, a, b)
            put(p, b)
            calm(n)
            face(n)
            ticks(6)
            draw("revolver")
            hit = [False]

            def each(i):
                if doing(n)[1] not in ("run", "go", "leave"):
                    face(n)
                if i == 50 or i == 110:
                    m.on_message(X.conn, {"t": "npc_action", "id": n.id, "a": "gp_" + key, "slot": 0})
                hit[0] |= i > 50 and doing(n)[1] in modes
            ticks(170, each)
            got[key] += hit[0]
            away()
            ticks(20)
            calm(n)
    check(got["hands"] >= 4, "hands up: %d of 5 do" % got["hands"])
    check(got["flat"] + got["kneel"] >= 5 and got["flat"] and got["kneel"], "down on the ground: %d of 5; on their knees: %d of 5" % (got["flat"], got["kneel"]))
    n = grown(1)[0]
    w = arm(n, "knife")
    a, b = spots(2, 4.5)
    put(n, a, b)
    put(p, b)
    face(n)
    draw("revolver")
    m.draw_weapon(n)
    n.combat = None

    def each(i):
        face(n)
        if i in (40, 100, 160):
            m.on_message(X.conn, {"t": "npc_action", "id": n.id, "a": "gp_drop", "slot": 0})
    ticks(230, each)
    down = any((e.item.get("w") or {}).get("id") == w["w"]["id"] for e in X.s.entities.items.values())
    check(down or doing(n)[0] in ("fight", "brandish", "flee", "gunpoint"), "told to let go of a knife: %s" % ("it lies on the ground" if down else "%s, %s" % doing(n)))
    away()


def sec_child():
    """Nobody tells a child to put their hands up; and a child is given no weapon."""
    from sentient.ai import handling as HD
    from sentient.items import weapongen as WG
    m, p = X.mgr, X.p
    kids = [n for n in m.active.values() if 5 <= n.age < 13 and n.alive and not n.d.get("species")]
    if not kids:
        return check(True, "(no children about)")
    k = kids[0]
    calm(k)
    a, b = spots(2, 5.0)
    put(k, a, b)
    put(p, b)
    face(k)
    ticks(6)
    draw()
    modes = set()

    def each(i):
        face(k)
        if i in (40, 80):
            m.on_message(X.conn, {"t": "npc_action", "id": k.id, "a": "gp_hands", "slot": 0})
        if doing(k)[0] == "gunpoint":
            modes.add(doing(k)[1])
    ticks(140, each)
    away()
    check(not modes & {"up", "kneel", "flat", "drop", "defy", "purse"}, "a child is told nothing and does nothing of the kind: %s, %s" % (doing(k)[0], sorted(x for x in modes if x)))
    w = WG.generate(seed=5, archetype="pistol", faction="meridian")
    i = next(i for i, x in enumerate(p.inv.slots) if x is None)
    p.inv.slots[i] = w
    calm(k)
    put(p, [k.pos[0] + 1.4, k.pos[1], k.pos[2]])
    check(HD.refuses(m, k, w) is not None and HD.refuses(m, k, w) is not False, "a child refuses a pistol (%s)" % HD.refuses(m, k, w))
    m.on_message(X.conn, {"t": "npc_action", "id": k.id, "a": "give", "slot": i})
    ticks(60)
    check(p.inv.slots[i] is not None and not any(WG.spec(x) for x in k.inv.slots if x), "offered one, it stays with you")
    p.inv.slots[i] = None


def sec_past():
    """A shot past somebody's ear."""
    from sentient.ai import gunpoint as GP
    m, p = X.mgr, X.p
    moved, n_, still = 0, 0, []
    for n in people(5):
        a, b = spots(2, 7.0)
        put(n, a, b)
        put(p, b)
        calm(n)
        ticks(8)
        draw("rifle")
        p.aiming = False
        m.hear_noise(p.pos, 1.0, "gunshot", p.id)
        dx, dz = n.pos[0] - p.pos[0], n.pos[2] - p.pos[2]
        d = math.hypot(dx, dz)
        GP.shot(m, p.id, (p.pos[0], p.pos[1] + 1.62, p.pos[2]),                                  # (half a metre to one side, and on)
                (n.pos[0] + dx * 0.8 - dz / d * 0.9, n.pos[1] + 1.5, n.pos[2] + dz * 0.8 + dx / d * 0.9), None, m.now())
        got = [False]

        def each(i):
            got[0] |= doing(n)[0] in ("startle", "flee", "gunpoint", "shelter", "fight") or (getattr(n, "wp", None) or [""])[0] in ("duck", "dive", "jump", "jolt", "ears")
        ticks(40, each)
        moved += got[0]
        n_ += 1
        if not got[0]:
            still.append("%s, %s: %s, %s" % (n.d["first"], n.profession, doing(n), getattr(n, "wp", None)))
        away()
        ticks(10)
    check(moved >= n_ - 1, "a shot past them: %d of %d flinch, duck, dive or run %s" % (moved, n_, still or ""))


def sec_arms():
    """Blade against blade."""
    from sentient.ai import melee as ML
    from sentient.items import weapongen as WG
    m = X.mgr
    late, far_off, hits, misses, blows, unseen = [], [], 0, collections.Counter(), 0, 0
    for a_, b_ in (("sword", "axe"), ("spear", "club"), ("knife", "mace"), ("shockstick", "machete")):
        n, o = grown(2)
        a, b = spots(2, 5.0, away=9.0)
        put(n, a, b)
        put(o, b, a)
        n.body.immortal = o.body.immortal = True
        reach = {}
        for q, ar in ((n, a_), (o, b_)):
            arm(q, ar)
        i0 = len(X.msgs)
        fight(n, o.id, far=3)
        fight(o, n.id, far=3)
        for q in (n, o):
            reach[q.id] = m.weapon_reach(q)
        gap = {}
        ticks(280, lambda i: gap.__setitem__(round(m.now(), 2), math.dist(n.pos, o.pos)))
        wind = {}
        for t, x in since(i0, "npc_wind", "melee"):
            by = x.get("by")
            if by not in reach:
                continue
            if x["kind"] == "npc_wind":
                if x["s"]:
                    wind[by] = (t, x["s"])
                continue
            blows += 1
            if by not in wind:
                unseen += 1
                continue
            t0, secs = wind.pop(by)
            late.append(t - t0 - secs)
            hits += bool(x["hit"])
            if not x["hit"]:
                misses[x.get("why")] += 1
            d = gap.get(round(t, 2)) or gap.get(round(t - 0.05, 2)) or 0.0
            if x["hit"] and d > reach[by] + 0.6:
                far_off.append(round(d - reach[by], 2))
            if secs < 0.12:
                unseen += 1
        n.body.immortal = o.body.immortal = False
        calm(n)
        calm(o)
    check(blows >= 12, "four fights at arm's length: %d blows, %d land, the others %s" % (blows, hits, dict(misses)))
    check(unseen == 0, "every one of them is drawn back first, long enough to be seen (%d were not)" % unseen)
    check(late and max(abs(x) for x in late) < 0.15, "and falls when it was going to (at most %.2f s off)" % max([abs(x) for x in late] or [9]))
    check(not far_off, "none lands from further off than the weapon reaches (%s)" % far_off[:4])
    check(hits >= 4 and len(misses) >= 2, "they hit, and miss in more ways than one")
    check(set(ML.MEASURE) >= {x for x in WG.ARCH if WG.ARCH[x]["kind"] == "melee" and x not in ("shockstick",)} or "prod" in ML.MEASURE, "a measure for every weapon of the hand")


def sec_cold():
    """Down is enough."""
    m = X.mgr
    for arch in ("sword", "revolver"):
        n, o = grown(2)
        a, b = spots(2, 4.0 if arch == "sword" else 6.0, away=8.0)
        put(n, a, b)
        put(o, b, a)
        arm(n, arch)
        n.skills["firearm"] = 0.6
        n.mind.rel_of(o.id)["like"] = 0.0               # (a quarrel: out of hatred, some would go on)
        stay(o, n.id)
        fight(n, o.id, far=3)
        i0, o.body.immortal = len(X.msgs), True
        for _ in range(30):                               # (until the first blow or shot)
            ticks(8)
            if any(x.get("by") == n.id for t, x in since(i0, "melee", "shot")):
                break
        before = [x for t, x in since(i0, "melee", "shot") if x.get("by") == n.id]
        if m.brains[o.id].current:
            m.brains[o.id].current.pinned = False
        t0, i1 = m.now(), len(X.msgs)
        o.body.immortal = False                           # (who can't be hurt can't be knocked out either)

        def out(i):
            o.body.consciousness = min(o.body.consciousness, 0.1)
        ticks(200, out)
        more = [x for t, x in since(i1, "melee", "shot") if x.get("by") == n.id and t > t0 + 0.75 and x.get("tid", o.id) == o.id]
        check(before and not more and o.alive, "the other out cold: nobody goes on with a %s (%d before, %d after)%s" % (
            arch, len(before), len(more), "" if before else " [%s: %s, %s in hand, %.1f m]" % (n.name, doing(n), n.held, math.dist(n.pos, o.pos))))
        o.body.consciousness, o.body.immortal = 1.0, False
        calm(n)
        calm(o)


def sec_far():
    """How far does it go?"""
    from sentient.ai import gunpoint as GP
    from sentient.ai import melee as ML
    m = X.mgr
    folk = grown(8)
    foe = folk.pop()
    for n in folk:
        arm(n, "knife")
        arm(n, "revolver", ld=6)
        n.mind.rel_of(foe.id)
    a = [ML.how_far(m, n, foe.id) for n in folk]
    check(sum(x == 0 for x in a) >= len(a) * 0.6 and max(a) <= 1, "a quarrel is fists, or a stick at the most, whatever they carry (%s)" % a)
    arm(foe, "pistol")
    foe.skills["firearm"] = 0.6
    stay(foe)                                           # (and it stays out)
    m.draw_weapon(foe)
    foe.combat = None
    ticks(3)
    for n in folk:
        GP._state(m)
    b = [ML.how_far(m, n, foe.id) for n in folk]
    check(sum(b) > sum(a) + 4, "with a gun in the other's hand it is more than that (%s)" % b)
    bare(foe)
    quiet()                                             # (a gun was out a moment ago: that is not forgotten by itself)
    for n in ([q for q, far in zip(folk, a) if far == 0] or folk)[:3]:      # (one of them may think better of it before a blow has fallen)
        n.mind.rel_of(foe.id)["like"] = foe.mind.rel_of(n.id)["like"] = 0.0
        bare(n)
        arm(n, "knife")
        arm(n, "revolver", ld=6)
        i0 = len(X.msgs)
        c, d = spots(2, 4.0, away=8.0)
        calm(n)
        calm(foe)
        put(n, c, d)
        put(foe, d, c)
        foe.body.immortal = n.body.immortal = True
        began = fight(n, foe.id), fight(foe, n.id)
        tale, each = tale_of(n, foe)
        for _ in range(30):
            ticks(10, each)
            if any(x.get("by") in (n.id, foe.id) for t, x in since(i0, "melee", "shot")):
                break
        first = [x for t, x in since(i0, "melee") if x.get("by") in (n.id, foe.id)][:1]
        shots = [x for t, x in since(i0, "shot") if x.get("by") == n.id]
        if first or shots:
            break
        print("     (no blow between %s and %s: %s; %s)" % (n.name, foe.name, tale[:8], (said(i0, n.id) + said(i0, foe.id))[:4]))
        foe.body.immortal = n.body.immortal = False
    check(not shots and first and first[0].get("dt") in ("fist", "blunt"), "and it starts with the hands: %s" % ([x.get("dt") for x in first] or "no blow in 15 s: began %s, %s, %s, %.1f m apart" % (began, doing(n), doing(foe), math.dist(n.pos, foe.pos))))
    foe.body.immortal = n.body.immortal = False
    for q in folk + [foe]:
        calm(q)
        bare(q)


def sec_hands():
    """A weapon in their hands, and nobody to fight."""
    from sentient.ai import handling as HD
    from sentient.ai import weaponmind as WM
    from sentient.items import weapongen as WG
    m, s, p = X.mgr, X.s, X.p
    # a thing from somewhere else entirely
    n = grown(1)[0]
    n.skills["energy"] = n.skills["firearm"] = 0.02
    w = arm(n, "plasma", "hollow")
    put(n, spots(3, 3.0, away=6.0)[0])
    k = WM.competence(n, w, ctx=m)
    seen = set()
    began = m.brains[n.id].switch(HD.Handle(wid=w["w"]["id"], how="found"), m)
    ticks(160, lambda i: seen.add((getattr(n, "wact", None) or [None])[0]))
    check("puzzle" in seen and k < WM.CAN_FIRE, "an alien rifle is puzzled over by somebody who can't work it (%.2f): %s%s" % (
        k, sorted(x for x in seen if x), "" if "puzzle" in seen else " began %s, %s, afraid %.2f" % (began, doing(n), n.mind.emotions.get("fear", 0.0))))
    bare(n)
    calm(n)
    # it sticks
    jams = from_nowhere = 0
    for _ in range(4):
        n, o = grown(2)
        n.skills["firearm"] = 0.7
        w = arm(n, "pistol", "meridian", ammo=0)
        w["w"] = dict(w["w"], st=dict(w["w"]["st"], jam=1.0))
        a, b = spots(2, 6.0, away=8.0)
        put(n, a, b)
        put(o, b, a)
        o.body.immortal = True
        stay(o, n.id)
        fight(n, o.id, far=3)
        acts, prev = [None], [w["ld"]]

        def each(i):
            nonlocal from_nowhere
            a_ = (getattr(n, "wact", None) or [None])[0]
            if a_ != acts[-1]:
                acts.append(a_)
            from_nowhere += max(0, w["ld"] - prev[0])
            prev[0] = w["ld"]
        ticks(130, each)
        jams += acts.count("jam")
        o.body.immortal = False
        calm(n)
        calm(o)
        bare(n)
        if jams:
            break
    check(jams >= 1 and from_nowhere == 0, "a jam is worked free with the hands (%d times), and no round comes from nowhere (%d)" % (jams, from_nowhere))
    # out of their fingers
    old = HD.OUT["slip"]
    r0 = random.random

    def slip(*a_):
        random.random = lambda: 0.001
        try:
            return old(*a_)
        finally:
            random.random = r0
    quiet()
    HD.OUT["slip"] = slip
    tale = []
    try:
        for n in people(3):
            w = arm(n, "knife")
            put(n, spots(3, 3.0, away=6.0)[0])
            i0 = len(X.msgs)
            began = m.brains[n.id].switch(HD.Handle(wid=w["w"]["id"], how="fidget", steps=[("toss", None, "slip")]), m)
            ticks(200)
            tale.append((began, len(since(i0, "drop_held")), any((WG.spec(x) or {}).get("id") == w["w"]["id"] for x in n.inv.slots if x), doing(n)[0]))
            calm(n)
            bare(n)
    finally:
        HD.OUT["slip"] = old
    check(sum(1 for b, d, back, _ in tale if b and d and back) >= 2, "thrown up and not caught: they pick it up again (began, dropped, has it again, what they do now: %s)" % tale)
    quiet()
    # over the counter
    shops = [(e["key"], e) for es in s.townreg.buildings.values() for e in es if e.get("store") and e.get("status") == "built" and HD._wares(m, e["key"])]
    done = False
    from sentient.ai import actions as A
    for key, e in shops[:6]:
        an = next((x for x in e["anchors"] if x["k"] in ("counter", "station") and x.get("s")), None)
        if an is None:
            continue
        c = an.get("c") or an["s"]
        go([c[0] + 0.5, float(c[1]), c[2] + 2.5])
        v = next(iter(grown(1)), None)
        if v is None:
            print("     (nobody about to mind %s)" % key)
            continue
        for q in list(m.active.values()):
            if q is not v and math.dist(q.pos, an["s"]) < 4.0 and q.id in m.brains and not q.d.get("species"):
                calm(q)
                put(q, [c[0] + 0.5, float(c[1]), c[2] + 7.5])
        put(v, [an["s"][0] + 0.5, float(an["s"][1]), an["s"][2] + 0.5])
        if not m.brains[v.id].switch(A.Vend(building=key, anchor=an), m):
            print("     (%s: %s doesn't get behind the counter: %s)" % (key, v.name, v.debug.get("action_error")))
            continue
        p.pos = [c[0] + 0.5, float(c[1]), c[2] + 0.5]
        ticks(30)
        m.vendors[key] = v.id
        inv = s.economy.store(key)["inv"]
        ids = lambda: sorted((WG.spec(x) or {}).get("id", "") for x in inv if WG.spec(x))
        before, out = ids(), [False]
        s.economy.on_message(X.conn, {"t": "shop_open", "key": key})

        def each(i):
            out[0] |= bool(getattr(v, "loan", None))
        ticks(240, each)
        if not out[0]:
            print("     (%s: %s shows nothing: %s, %.1f m away)" % (key, v.name, doing(v), math.dist(p.pos, v.pos)))
            continue
        done = True
        check(ids() == before and not any(WG.spec(x) for x in v.inv.slots if x), "the shopkeeper takes one down to show you, and it is the shop's again afterwards (%s: %d)" % (key, len(before)))
        calm(v)
        break
    if not done:
        print("     (no shop with weapons and somebody to mind it: not looked at)")


def sec_law():
    """A guard, and somebody who has done something."""
    from sentient.ai import actions as A
    from sentient.ai import law as LAW
    from sentient.ai import society as SOCIETY
    from sentient.items import weapongen as WG
    m, s, p = X.mgr, X.s, X.p
    g = watchman()
    if g is None:
        return
    p.weapon_drawn = False

    def scene(v, o, gap=5.0):
        a, b = spots(2, gap, away=7.0)
        calm(g)
        put(g, a, b)
        put(v, b, a)
        put(o, [b[0] + 1.4, b[1], b[2] + 0.4], b)
        for q in (v, o):
            calm(q)
        m.law_done.clear() if getattr(m, "law_done", None) else None
        m.law_open.clear() if getattr(m, "law_open", None) else None
        for x in list(g.mind.intents.of("pursue")):
            g.mind.intents.drop(x)
        see(g, v.id)

    def got_back(o, i0, k="bread"):
        """From the guard, or up off the ground themselves (not by counting loaves: they may be eating one)."""
        return any(x.get("kind") == "given" and "back for me" in (x.get("text") or "") for x in o.mind.mem.items) \
            or any(x.get("t") == "pickup" and x.get("by") == o.id and x.get("k") == k for t, x in X.msgs[i0:])

    # a loaf of bread
    ok = fined = shot = tried = 0
    while tried < 6 and (ok < 2 or fined < 2):
        tried += 1
        v, o = grown(2)
        v.wallet = 80.0
        scene(v, o)
        i0 = len(X.msgs)
        e = s.entities.drop({"k": "bread", "n": 1}, [v.pos[0], v.pos[1] + 0.2, v.pos[2]], owner=o.id)
        g.look = None                                       # (not up at a bird just now)
        m.npc_pickup(v, e.id)
        trail = []

        def each(i):
            st = (doing(g), doing(v))
            if not trail or trail[-1][1] != st:
                trail.append((round(i / 20.0, 1), st))
        ticks(480, each)
        ok += got_back(o, i0)
        fined += v.wallet < 79.0
        if not got_back(o, i0) or v.wallet >= 79.0:
            print("     %s got away with it: the guard %s; they %s; %s" % (v.name, said(i0, g.id), said(i0, v.id), trail[:14]))
        shot += sum(1 for t, x in since(i0, "shot") if x.get("by") == g.id and x.get("hit"))
        calm(v)
    check(shot == 0, "nobody is shot for a loaf of bread")
    check(ok >= 2 and fined >= 2, "a thief is stopped: the bread goes back (%d of %d), a fine is paid (%d)" % (ok, tried, fined))
    # a child
    kid = next((n for n in m.active.values() if 5 <= n.age < 13 and n.alive and not n.d.get("species")), None)
    if kid is not None:
        o = grown(1)[0]
        scene(kid, o)
        # (a watch, not a loaf: that may have been eaten before anybody can say a word)
        e = s.entities.drop({"k": "pocket_watch", "n": 1}, [kid.pos[0], kid.pos[1] + 0.2, kid.pos[2]], owner=o.id)
        i0, drawn = len(X.msgs), [False]
        saw, g.look = m.known_pos(g, kid.id, 1.0) is not None, None
        took = m.npc_pickup(kid, e.id)

        def each(i):
            drawn[0] |= bool(getattr(g, "wdrawn", False)) and getattr(m.brains[g.id].current, "target", None) == kid.id
        ticks(160, each)
        check(not drawn[0], "a child who pocketed a watch: no weapon comes out")
        back = got_back(o, i0, "pocket_watch")
        word = [w for q in m.active.values() if q.profession in ("guard", "soldier") for w in said(i0, q.id)]       # (whichever of them was nearer)
        check(bool(word) and back, "a word, and it goes back (%s)%s" % (
            (word + said(i0, kid.id))[:2], "" if back else " [%s took it: %s; seen by the guard: %s, who is %s; the child %s]" % (kid.name, took, saw, doing(g), doing(kid))))
    # told of it three times
    v, o = grown(2)
    b0 = p.bounty = 0.0
    now = m.now()
    pos = list(o.pos)
    getattr(m, "crimes_heard", {}).clear()              # (the scenes before this one had thefts of their own)
    first = SOCIETY.heard_of(m, "theft", o.id, pos, now)
    again = [SOCIETY.heard_of(m, "theft", o.id, pos, now + k) for k in (5.0, 60.0)]
    check(not first and all(again) and p.bounty == b0, "one theft told by many people is one theft (%s, %s)" % (first, again))
    # a club, again and again
    for _ in range(3):
        v, o = grown(2)
        bare(v)
        arm(v, "club")
        scene(v, o, 6.0)
        o.body.immortal = v.body.immortal = True
        stay(o, v.id)
        i0 = len(X.msgs)
        fight(v, o.id, far=3)
        air, at = [], []

        def each(i):
            c = m.brains[g.id].current
            if not air and isinstance(c, LAW.Arrest) and c.air == 2:
                air.append(i)
        ticks(420, each)
        at = [t for t, x in since(i0, "shot") if x.get("by") == g.id and x.get("hit")]
        m.brains[o.id].current and setattr(m.brains[o.id].current, "pinned", False)
        words = said(i0, g.id)
        if words or [1 for t, x in since(i0, "melee") if x.get("by") == v.id]:
            break                                          # (one who has thought better of it at the sight of the uniform: another one)
    check(bool(words), "somebody is being clubbed: the guard steps in (%s)" % words[:3])
    check(not at or air, "and if it comes to shots, the first goes over their heads (%s in the air, %d at them)" % (len(air), len(at)))
    o.body.immortal = v.body.immortal = g.body.immortal = False
    calm(v)
    calm(o)
    calm(g)

    # the guard's gun on somebody, told to put theirs away - and they use it all the same
    def used_it(arch):
        """(what the guard does next, [1] a shot in the air first or [0] at them, how often they hit somebody meanwhile)"""
        v, o = grown(2)
        bare(v)
        arm(v, arch)
        scene(v, o)
        o.body.immortal = v.body.immortal = True
        stay(o, v.id)
        m.brains[g.id].switch(A.Brandish(target=v.id, secs=40.0, say=False, holstered=True), m)
        ticks(24)
        i0, then, air = len(X.msgs), [], []
        began = fight(v, o.id, far=3)
        tale, noted = tale_of(v, g)

        def each(i):
            noted(i)
            c = m.brains[g.id].current
            what = "arrest" if isinstance(c, LAW.Arrest) else "fight" if c is not None and c.name == "fight" else None
            if what and what not in then:
                then.append(what)
            if isinstance(c, LAW.Arrest) and c.air == 2:
                air.append(1)
            if what == "fight" and not air:
                air.append(0)                              # (at them, with no warning)
        for _ in range(16):
            ticks(20, each)
            if air or not v.held and v.combat is None:
                break
        m.brains[o.id].current and setattr(m.brains[o.id].current, "pinned", False)
        o.body.immortal = v.body.immortal = False
        for q in (v, o, g):
            calm(q)
        hits = sum(1 for t, x in since(i0, "melee") if x.get("by") == v.id and x.get("hit"))
        if not hits and not then:                          # (they did put it away: nothing to see; somebody else)
            print("     (%s did not go through with it, with %s: began %s, %s; %s)" % (v.name, arch, began, tale[:8], (said(i0, v.id) + said(i0, g.id))[:4]))
            return None
        return then, air[:1], hits
    prod = used_it("shockstick") or used_it("shockstick") or used_it("shockstick") or ([], [], 0)
    blade = used_it("sword") or used_it("sword") or used_it("sword") or ([], [], 0)
    check(prod[0][:1] == ["arrest"] and prod[1] != [0], "told to put a prod away, and they use it: an arrest, a shot in the air before any other (%s, %s, %d hits)" % prod)
    check(blade[0] and blade[1] != [1] and (blade[0][-1] == "fight" or blade[2] < 2), "... a blade, and again: no shot in the air (%s, %d hits)" % (blade[0], blade[2]))

    # a weapon that lies about: into keeping, and back to whoever left it there
    def kept(who, back):
        """The guard has been sent for it; then here they come: (taken in, nobody calls that a theft, given back, what was said)."""
        a, b = spots(2, 4.0, away=9.0)
        e = s.entities.drop(WG.generate(seed=71, faction="foundry", archetype="revolver", rarity=1), [a[0] + 0.6, a[1] + 0.1, a[2]], [0.0, 0.0, 0.0], owner=who.id)
        wid, i0 = e.item["w"]["id"], len(X.msgs)
        m.law_done.clear()
        m.law_open.clear()
        calm(g)
        put(g, a, b)
        g.hd_fetch = e.id
        m.brains[g.id].switch(A.PickUp(item=e.id), m)
        ticks(110)
        r = m.law_kept.get(wid) or {}
        blamed = [n.name for n in m.active.values() if any(x.get("target") == g.id for k in ("report", "pursue") for x in n.mind.intents.of(k))]
        if r.get("by") != g.id:
            s.entities.items.pop(e.id, None)
            return False, not blamed, False, said(i0, g.id)
        r["t"] -= LAW.COOL                                 # (a while later)
        calm(g)
        put(g, a, b)
        for k in ("report", "pursue"):                     # (whoever else the guard has heard of since: not now)
            for x in g.mind.intents.of(k):
                g.mind.intents.drop(x)
        if who is not p:
            calm(who)
            who.look = ("ent", g.id)
            m.brains[who.id].switch(A.Idle(dur=12.0), m)
        put(who, b, a)
        see(g, who.id)
        trail = []
        for _ in range(400):
            ticks(1)
            st = (doing(g)[0], doing(who)[0] if who is not p else None)
            if not trail or trail[-1][1:] != st:
                trail.append((round(m.now() - r["t"], 1),) + st)
            if any((WG.spec(x) or {}).get("id") == wid for x in who.inv.slots if x):
                break
        ticks(10)
        got = any((WG.spec(x) or {}).get("id") == wid for x in who.inv.slots if x)
        for q in (g, who):                                 # (the next one is a scene of its own)
            for i, x in enumerate(q.inv.slots):
                if x and (WG.spec(x) or {}).get("id") == wid:
                    q.inv.slots[i] = None
        g.held = g.hw = None
        return True, not blamed, got, said(i0, g.id) + (said(i0, who.id) if who is not p else []) + ([] if got else [(r, trail)])
    away()
    for who, name in ((grown(1)[0], "one of the townspeople"), (p, "you")):
        for _ in range(3):
            if who is not p:
                bare(who)
            in_, clean, got, words = kept(who, True)
            if in_ and got:
                break
        check(in_ and clean, "a revolver %s left lying about goes into the guard's keeping, and nobody calls that a theft" % name)
        check(got, "... and back to them, when they come by (%s)" % words[-3:])
    # a tale about a guard is not told to that guard
    v = grown(1)[0]
    a, b = spots(2, 3.0, away=8.0)
    put(g, a, b)
    put(v, b, a)
    see(v, g.id)
    ask = m.nearest_guard(v), m.nearest_guard(v, but=g.id), m.any_guard(v, but=g.id)
    it = v.mind.intents.add("report", 1.0, m.now(), target=g.id, data={"crime": "theft", "pos": list(a), "victim": v.id}, ttl=600)
    SOCIETY.deliver_report(m, v, g, it, m.now())
    v.mind.intents.drop(it)
    check(ask[0] is not None and ask[1] != ("guard", g.id) and getattr(ask[2], "id", None) != g.id and not [x for x in g.mind.intents.of("pursue") if x.get("target") == g.id],
          "whoever has something to tell of a guard goes to another one, and no guard is after themselves (%s)" % (ask[:2],))
    calm(v)
    calm(g)


def sec_aimed():
    """A blow of yours lands where you put it, or beside it; and somebody frightened, with nowhere to run to."""
    from sentient.ai import actions as A
    from sentient.ai import melee as ML
    from sentient.world import blocks as BK
    m, p, w = X.mgr, X.p, X.s.world
    for arch, part in (("shockstick", "r_hand"), ("knife", "l_shin"), ("club", "chest")):
        for _ in range(3):
            v = grown(1)[0]
            a, b = spots(2, 1.6, away=6.0)
            put(v, a, b)
            stay(v, p.id)
            v.body.immortal = True
            draw(arch, aim=False, faction="foundry")
            put(p, b, a)
            face(v)
            got = collections.Counter()
            for _ in range(40):
                v.struck = None
                r = m.attack(p, v.id, aim={"part": part, "face": 0, "u": 0.5, "v": 0.5})
                if v.struck is not None:
                    got[v.struck[3]] += 1
                v.body.full_heal()
                v.d.pop("kd", None)
            if got:
                break
            print("     (not one blow of a %s reached %s: %s, %.1f m off, %s in your hand, %s)" % (arch, v.name, r, math.dist(v.pos, p.pos), (p.held() or {}).get("k"), doing(v)))
        # (an arm held up in front of it is what it lands on, then)
        ward = {"l_forearm", "r_forearm", "l_hand", "r_hand", "l_upper_arm", "r_upper_arm"} if part in ("head", "neck", "chest", "abdomen") else set()
        n_ = sum(got.values())
        check(n_ >= 15 and got[part] >= n_ * 0.6 and set(got) - {part} <= set(ML.BESIDE[part]) | ward and sum(got[k] for k in ward - set(ML.BESIDE[part])) <= n_ * 0.25,
              "a %s aimed at the %s lands there or beside it (%s)" % (arch, part, dict(got)))
        v.body.immortal = False
        m.brains[v.id].current.pinned = False
        calm(v)
        away()
    # four walls and a roof, and no way out of them
    n = grown(1)[0]
    br = next(BK.BY_NAME[k]["id"] for k in ("bricks", "stone_bricks", "stone") if k in BK.BY_NAME)
    cx, cy, cz = int(X.home[0]), int(X.home[1]) + 30, int(X.home[2])
    room = [(x, y, z) for x in range(cx - 2, cx + 3) for z in range(cz - 2, cz + 3) for y in range(cy - 1, cy + 4)]
    was = {c: w.get(*c) for c in room}
    try:
        for x, y, z in room:
            w.set(x, y, z, br if y in (cy - 1, cy + 3) or abs(x - cx) == 2 or abs(z - cz) == 2 else 0)
        n.pos, n.vel, n.hid_here = [cx + 0.5, float(cy), cz + 0.5], [0.0, 0.0, 0.0], -1e9
        n.mind.intents.items.clear()                    # (nor anything to tell the watch from the scenes before)
        n.mind.emotions["fear"] = 0.9
        ok = m.brains[n.id].switch(A.Hide(reason="fear"), m)
        down, then = [0], []

        def each(i):
            down[0] += doing(n)[0] == "hide" and n.pose == "cower"
            if doing(n)[0] != "hide" and doing(n)[0] not in then:
                then.append(doing(n)[0])
        ticks(80, each)
        # (somebody walled in may have had enough of that before long, and call out or go for the wall)
        check(ok and (down[0] >= 50 or down[0] >= 8 and set(then) & {"call_help", "break_out", "escape", "plead", "despair", "cower"}),
              "frightened, with no way out: down where they are, as small as they can (%s, %.1f s of 4%s)" % (ok, down[0] / 20.0, ", then %s" % then if then else ""))
        calm(n)
    finally:
        for c, k in was.items():
            w.set(c[0], c[1], c[2], k)
        n.pos = list(X.home)


def sec_hurt():
    """Somebody has been hurt: who comes, and what they do for them."""
    from sentient.ai import aftermath as AF
    from sentient.sim import struck as STRUCK
    m, s, p = X.mgr, X.s, X.p

    def watch(h, v, secs, each=None, till_done=False):
        """What the one does for the other, until it is done: (their poses with a hand on them, the other's, how far off at the most).
        till_done: whoever has just been hurt may run from everybody at first, and be gone to a second time - or by somebody
        else, who was nearer, or is a doctor: whoever it is (X.helper)."""
        mine, theirs, far, t0, at = collections.Counter(), collections.Counter(), 0.0, m.now(), False
        X.helper = h
        for i in range(int(secs * 20)):
            if each is not None:
                each(i)
            ticks(1)
            if till_done and AF.rec(m, v.id)["by"] in m.active and m.active[AF.rec(m, v.id)["by"]] is not h:
                h = X.helper = m.active[AF.rec(m, v.id)["by"]]
                mine, theirs, far = collections.Counter(), collections.Counter(), 0.0
            on, by = getattr(h, "wp_on", None), getattr(v, "wp_on", None)
            if on and on[1] == v.id:
                mine[on[0]] += 1
                if on[0] not in ("letsee", "rouse", "kneelby"):              # (still stepping up to them)
                    far = max(far, math.dist(h.pos, v.pos))
            if by and by[1] == h.id:
                theirs[by[0]] += 1
            at = at or doing(h)[0] == "aid"
            if at and doing(h)[0] != "aid" and i > 100 and (not till_done or AF.rec(m, v.id)["done"] > t0):
                break
        return mine, theirs, far, m.now() - t0

    def meet(v, h, gap=5.0):
        a, b = spots(2, gap, away=11.0)
        put(v, a, b)
        put(h, b, a)

    def friends():
        """Two who are fond of one another, and one of them somebody who would go to the other."""
        for v, h in itertools.combinations(grown(6), 2):
            for one, other in ((v, h), (h, v)):
                r = one.mind.rel_of(other.id)
                r["like"] = r["familiarity"] = r["trust"] = 0.7
            if AF.care(m, h, v.id, "bleed") > 0.55:                          # (there are those who would not go to their own brother)
                break
        meet(v, h)
        return v, h

    # a cut, and somebody who cares
    v, h = friends()
    was = {k: r.get("like", 0.0) for k, r in v.mind.rel.items()}
    i0 = len(X.msgs)
    strike(v, "knife", "l_forearm")
    b0 = v.body.bleeding()
    gone(v)
    mine, theirs, far, secs = watch(h, v, 90, till_done=True)
    b1 = v.body.bleeding()
    check(b0 > 0.3 and b1 < b0 * 0.25, "a cut in the arm: a friend goes to them and binds it (bleeding %.2f, then %.2f, %.0f s; %s)" % (b0, b1, secs, said(i0, X.helper.id)[:3]))
    check(set(mine) & {"staunch", "dress", "press", "bind"} and far < 1.6, "with their hands on the place itself (%s, from %.2f m at the most)" % (dict(mine), far))
    check("holdout" in theirs or "press" in mine, "which is held out to them (%s)" % dict(theirs))
    kept = [x["text"] for x in v.mind.mem.items if "looked after me" in x["text"] or "saw to me" in x["text"]]
    h = X.helper
    like, now_ = was.get(h.id, 0.0), v.mind.rel_of(h.id)["like"]
    check(kept and now_ > like, "and it is not forgotten (%s; liked %.2f, now %.2f)" % (kept[:1], like, now_))
    # somebody who won't be touched
    v, h = friends()
    keep, AF.won_t = AF.won_t, lambda *a: True
    try:
        i0 = len(X.msgs)
        strike(v, "knife", "r_upper_arm")
        gone(v)
        mine, theirs, far, secs = watch(h, v, 40)
        check(not mine and not theirs and said(i0, v.id), "somebody who won't be touched is let be (%s; %s)" % (said(i0, v.id)[-3:], said(i0, h.id)[-2:]))
    finally:
        AF.won_t = keep
    # you, and a doctor who has never seen you before
    h = grown(1)[0]
    prof, h.d["profession"] = h.d.get("profession"), "doctor"
    a, b = spots(2, 6.0, away=9.0)
    put(h, b, a)
    away()
    put(p, a, b)
    h.mind.rel.pop(p.id, None)
    see(h, p.id)
    p.body.immortal = False
    ev = p.body.hit("l_thigh", 9, "cut", None, m.rng, now=m.now(), face=0, u=0.5, v=0.5)
    STRUCK.land(m, p.id, None, {"dt": "cut", "sev": 0.5, "part": "l_thigh", "events": ev}, m.now())
    p.body.immortal = True
    b0, i0 = p.body.bleeding(), len(X.msgs)
    mine, _, far, secs = watch(h, p, 40)
    check(b0 > 0.2 and p.body.bleeding() < b0 * 0.3, "you, bleeding in the street: a doctor sees to it (%.2f, then %.2f, %.0f s; %s)" % (b0, p.body.bleeding(), secs, said(i0, h.id)[:3]))
    p.body.full_heal()
    h.d["profession"] = prof
    calm(h)
    # a child, and their mother lying there
    kid = next((n for n in m.active.values() if 5 <= n.age < 13 and n.alive and not n.d.get("species")), None)
    for once in (True, False) if kid is not None else ():
        v = grown(1)[0]
        calm(kid)
        meet(v, kid, 4.0)
        r = kid.mind.rel_of(v.id)
        old = dict(r)
        r["kin"], r["like"] = "mother", 0.9
        gone(v)
        laid_out(v)
        i0, roles, wept = len(X.msgs), set(), [0]

        def each(i):
            v.body.consciousness = min(v.body.consciousness, 0.12)
            c = m.brains[kid.id].current
            if c is not None and c.name == "aid":
                roles.add(c.role)
                wept[0] += c.phase == "weep"
        watch(kid, v, 25, each)
        if once and wept[0] <= 40:                          # (something else frightened them: once more)
            r.clear()
            r.update(old)
            v.body.full_heal()
            calm(kid)
            calm(v)
            continue
        check(roles == {"child"} and wept[0] > 40 and said(i0, kid.id), "a child whose mother won't get up kneels by her and calls (%s; as %s, %.1f s by her)" % (said(i0, kid.id)[:3], roles, wept[0] / 20.0))
        r.clear()
        r.update(old)
        v.body.full_heal()
        calm(kid)
        calm(v)
        break
    # the guard
    g = watchman()
    if g is None:
        return
    told, note = [], s.notify
    s.notify = lambda k, t, *a, **q: (told.append(t), note(k, t, *a, **q))[1]
    well = {}
    try:
        # (up to three of them: hurt, some run a long way, and scream again where nobody stands with anything in their hand;
        # and some run from the guard as well)
        for stays, _ in itertools.product((True, False), range(3)):
            if well.get(stays, ("",))[0] is True:
                continue
            v = grown(1)[0]
            a, b = spots(2, 9.0, away=8.0)
            calm(g)
            put(v, a, b)
            put(g, b, [2 * b[0] - a[0], b[1], 2 * b[2] - a[2]])              # (their back to it)
            for x in list(g.mind.intents.of("pursue")):
                g.mind.intents.drop(x)
            g.mind.rel.pop(p.id, None)
            v.mind.rel_of(g.id).update(like=0.8, trust=0.7)                  # (hurt, they may run at first: from this one not for long)
            p.bounty, i0, t0, at = 0.0, len(X.msgs), m.now(), None
            del told[:]
            strike(v, "shockstick", "r_forearm")
            stay(g, secs=0.1)
            m.brains[g.id].current.pinned = False
            if not stays:
                gone(v)
            for i in range(900):
                ticks(1)
                c = m.brains[g.id].current
                if stays and c is not None and c.name == "brandish" and getattr(c, "target", None) == p.id:
                    at = m.now() - t0
                    break
                if not stays and any("assault" in x or "threat" in x for x in told):
                    break
            if stays:
                well[stays] = (at is not None, "a scream, and you stand there with a prod in your hand: the guard comes, and has you put it away (%s s; %s)" % (
                    at and round(at, 1), said(i0, g.id)[:2]))
                away()
                ticks(20)
            else:
                crimes = [x for x in told if "heard about" in x]
                well[stays] = (len(crimes) == 1 and "assault" in crimes[0],
                               "with you gone they ask who it was, and what they are told of is an assault (%s; %s)" % (crimes, said(i0, g.id)[:3]))
                if len(crimes) > 1:                                          # (told of more than there was: no second try)
                    break
            calm(v)
            p.bounty = 0.0
        for good, what in well.values():
            check(good, what)
    finally:
        s.notify = note
        calm(g)
        for x in list(g.mind.intents.of("pursue")):
            g.mind.intents.drop(x)


def sec_inside():
    """What a blow does inside them, and what comes of that."""
    from sentient.ai import aftermath as AF, gunpoint_lines as GL
    from sentient.life import anatomy as AN
    from sentient.life.body import Body
    from sentient.sim import struck as STRUCK
    m, s, p = X.mgr, X.s, X.p
    R = random.Random(5)

    # ---- one hit each, and nobody to help: where it goes in, and what it is
    def lot(part, dt, dmg, face=0, u=None, v=None, n=40, secs=300, care=None):
        """(of a hundred: out at once, dead at the end of it, {what was hit: of a hundred})"""
        out, dead, ev = 0, 0, collections.Counter()
        for _ in range(n):
            b = Body(mass=R.uniform(55, 85))
            ev.update(set(b.hit(part, dmg, dt, None, R, now=1.0, face=face, u=R.uniform(0.25, 0.75) if u is None else u, v=R.uniform(0.2, 0.8) if v is None else v)))
            out += b.unconscious or not b.alive
            for i in range(int(secs)):
                if not b.alive:
                    break
                if care is not None and i == 25:                           # (somebody has got to them by then: with a bandage, or a doctor)
                    for q in b.parts.values():
                        q["dressed"], q["bleed"] = True, q["bleed"] * 0.15
                    if care == "doctor":
                        AN.cared(b)
                b.tick(1.0)
            dead += not b.alive
        return 100 * out // n, 100 * dead // n, {k: 100 * c // n for k, c in ev.items()}

    head, thigh = lot("head", "bullet_lo", 17), lot("l_thigh", "bullet_lo", 17)
    check(head[0] >= 60 and thigh[0] == 0 and thigh[1] <= 20, "a pistol: in the head it puts out at once (%d of 100), in the thigh nobody (%d; %d dead of it)" % (head[0], thigh[0], thigh[1]))
    rifle, knife, board = lot("chest", "bullet_hi", 42), lot("chest", "pierce", 11, secs=90), lot("chest", "blunt", 12, secs=90)
    check(rifle[1] >= 80 and knife[1] <= 35 and board[1] <= 3, "in the chest: a rifle kills (%d of 100), a knife seldom does so soon (%d), a board next to never (%d)" % (rifle[1], knife[1], board[1]))
    club = lot("head", "blunt", 12, face=0, u=0.5, v=0.68, secs=30)
    check(club[2].get("nosebleed", 0) >= 50 and club[1] == 0 and 5 <= lot("head", "blunt", 12, face=3, secs=30)[0] <= 80, "a club: in the face the nose bleeds (%d of 100), on the temple some go down, and nobody dies" % club[2].get("nosebleed", 0))
    back, side = lot("back", "bullet_lo", 17, face=1, u=0.5, v=0.4, secs=5), lot("back", "bullet_lo", 17, face=1, u=0.2, v=0.4, secs=5)
    check(back[2].get("legs", 0) >= 20 and side[2].get("legs", 0) <= 5, "in the back: down the middle the legs go (%d of 100), beside it they don't (%d)" % (back[2].get("legs", 0), side[2].get("legs", 0)))
    none, bound, doc = (lot("abdomen", "bullet_lo", 17, face=2, u=0.5, v=0.2, secs=600, care=c) for c in (None, "bandage", "doctor"))
    check(none[1] >= 50 and bound[1] >= 50 and doc[1] <= 15, "the spleen: left alone %d of 100 die, bandaged %d, with a doctor %d" % (none[1], bound[1], doc[1]))
    b, other, old = Body(mass=70), Body(mass=70), Body(mass=70)
    other.other = True                                                     # (the Hollow's own people; and harm that has no time to it)
    for q, t in ((other, 1.0), (old, None)):
        q.hit("chest", 17, "bullet_lo", None, R, now=t, face=0, u=0.25, v=0.5)
    check(not other.inner and not old.inner, "the Hollow's have insides of their own, and so has harm done outside the world")
    out = Body(mass=70)
    out.hit("head", 24, "blunt", None, R, now=1.0, face=0, u=0.5, v=0.3)
    was = out.unconscious
    out.full_heal()
    out.tick(0.05)
    check(was and not out.unconscious and not out.inner and out.consciousness > 0.9, "made whole again (healed, or back from the dead) they are awake at once")
    b.hit("chest", 17, "bullet_lo", None, R, now=1.0, face=0, u=0.25, v=0.5)
    check(b.inner and Body.from_json(json.loads(json.dumps(b.to_json()))).inner == b.inner, "it is kept with them (%s)" % b.inner)

    # ---- in the street
    def hurt(arch, part, want, at=0, u=0.5, vv=0.5, enough=lambda b: True):
        """One of the player's blows at somebody who stands by themselves, there, and again until that has come of it, whoever
        it is by then: (who, what the browser is told)."""
        for _ in range(6):
            v = grown(1)[0]
            away()
            put(v, X.home, [X.home[0], X.home[1], X.home[2] + 3.0])
            for q in list(m.active.values()):
                if q is not v and q.id in m.brains and math.dist(q.pos, v.pos) < 14.0:
                    q.pos = [q.pos[0] + 22.0, q.pos[1], q.pos[2]]
            draw(arch, aim=False, faction="foundry")
            for _ in range(120):
                v.body.full_heal()
                v.d.pop("kd", None)
                v.body.unconscious, v.reel_until, p.held()["ld"] = False, 0.0, 20
                k = -1.5 if at == 0 else 1.5
                p.pos = [v.pos[0] + math.sin(v.yaw) * k, v.pos[1], v.pos[2] + math.cos(v.yaw) * k]
                face(v)
                i = len(X.msgs)
                m.attack(p, v.id, aim={"part": part, "face": at, "u": u, "v": vv})
                got = [x for t, x in X.msgs[i:] if x.get("t") == "hit" and x.get("id") == v.id]
                if not v.alive:
                    break                                                  # (it went wide, and killed them: the next one)
                if got and want in (got[-1].get("ev") or []) and not v.body.unconscious and enough(v.body):
                    p.weapon_drawn = False
                    p.pos = [v.pos[0], v.pos[1], v.pos[2] + 9.0]
                    return v, got[-1]
        p.weapon_drawn = False
        return v, None

    def left(v):
        v._bd = None                                                       # (it is worked out twice a second at most)
        return STRUCK.lasting(v, m.now()) or {}

    a, got = hurt("pistol", "chest", "legs", at=1, vv=0.92, enough=lambda q: q.inner.get("bleed", 0.0) < 4.0 and min(q.organs["heart"], q.organs["lungs"]) > 0.9 and AN.legs_back(q) > 15.0)
    check(got is not None and got["part"] == "back", "struck in the chest from behind it is the back that is struck (%s)" % (got and got["part"]))
    i, low, awake = len(X.msgs), 0, 0
    for _ in range(20 * 14):
        ticks(1)
        low += a.d.get("kd") is not None
        awake += not a.body.unconscious
    legs, words = left(a).get("l"), said(i, a.id)
    calls = {x for q in ("h_legs", "h_ill", "h_by") for l in GL.LINES[q].values() for x in l}
    check(low >= 270 and awake > 200 and legs and min(legs) > 0.5, "the spine: on the ground (%.0f s of 14) and wide awake (%.0f s), and the legs do nothing (%s)" % (low / 20.0, awake / 20.0, legs))
    check(any(w in calls for w in words), "... and they call for somebody (%s)" % words[:3])
    a.body.full_heal()
    a.d.pop("kd", None)

    b, got = hurt("pistol", "chest", "organ:lungs", u=0.24, enough=lambda q: AN.breathless(q) > 0.42)
    i = len(X.msgs)
    m.say(b, "Somebody has shot me and I can hardly breathe in here")
    check((b.speech or "").count("...") >= 2 and left(b).get("b", 0) > 0.2, "a lung: they speak in snatches (%s)" % b.speech)
    for k in range(20 * 40):
        ticks(1)
        if k % 20 == 0 and [x for t, x in X.msgs[i:] if x.get("kind") == "cough" and x.get("id") == b.id] and left(b).get("f"):
            break
    coughs = [x for t, x in X.msgs[i:] if x.get("kind") == "cough" and x.get("id") == b.id]
    check(got is not None and coughs and coughs[0].get("b") and "m" in (left(b).get("f") or ""), "... they cough, and there is blood in it, and on their mouth (%s; %s)" % (coughs[:1], left(b).get("f")))
    AN.cared(b.body)
    for q in b.body.parts.values():
        q["dressed"], q["bleed"] = True, 0.0
    o = b.body.organs["lungs"]
    for _ in range(240):
        b.body.tick(1.0)
    check(b.body.alive and b.body.organs["lungs"] > o, "... seen to by a doctor it gets better by itself (%.2f, from %.2f)" % (b.body.organs["lungs"], o))
    b.body.full_heal()

    c, got = hurt("knife", "neck", "organ:trachea", enough=lambda q: q.organs["trachea"] < 0.6)
    m.say(c, "Help me, somebody, please help me")
    check(got is not None and c.speech and not any(w in c.speech.lower() for w in ("help", "please", "somebody")), "the windpipe: not a word to be understood (%s)" % c.speech)
    c.body.full_heal()
    c, got = hurt("pistol", "r_thigh", "artery", u=0.72, vv=0.35)
    x, d = left(c).get("x"), grown(1)[0]
    AF.treat(m, d, c, "r_thigh", "cut", m.now())
    c.body.tick(0.05)
    check(got is not None and x and x[0][0] == "r_thigh" and not left(c).get("x"), "an artery: it spurts from where it was hit (%s) until it is bound (%s)" % (x, left(c).get("x")))
    c.body.full_heal()
    c, got = hurt("club", "head", "fracture:jaw", vv=0.9)
    f = left(c)
    m.say(c, "Please stop this, she is my sister")
    check(got is not None and f.get("j") and "sister" not in (c.speech or "sister"), "a broken jaw: it is to be seen, and heard (%s)" % c.speech)
    c.body.full_heal()
    c, got = hurt("club", "head", "nosebleed", vv=0.7)
    f = left(c).get("f") or ""
    for _ in range(200):
        c.body.tick(1.0)
    check(got is not None and "n" in f and "n" not in (left(c).get("f") or ""), "a nosebleed: it is on their face (%s), and it stops" % f)
    c.body.full_heal()

    # ---- bound up, and still in a bad way: to a doctor, and to bed
    away()
    quiet()
    ill = [q for q in m.active.values() if q.age >= 18 and q.alive and not q.body.unconscious and not q.d.get("species")
           and q.profession not in ("guard", "soldier", "doctor") and m.my_bed(q) is not None][:3]
    for q in ill:
        calm(q)
        q.body.full_heal()
        q.body.hit("abdomen", 14, "bullet_lo", None, R, now=m.now(), face=0, u=0.5, v=0.8)
        for w in q.body.parts.values():
            if w["bleed"] > 0:
                w["dressed"], w["bleed"] = True, w["bleed"] * 0.1
        q.cared_t = m.now()
        AN.cared(q.body)
    went = collections.defaultdict(list)
    for k in range(20 * 70):
        ticks(1)
        for q in ill:
            act = m.brains[q.id].current if q.id in m.brains else None
            w = "bed" if act is not None and act.label == "laid up in bed" else "doctor" if act is not None and act.name == "seek_care" else "tended" if act is not None and act.name == "tended" else None
            if w and w not in went[q.id]:
                went[q.id].append(w)
        if ill and all(set(went[q.id]) & {"bed", "doctor"} for q in ill):
            break
    check(ill and sum(1 for q in ill if set(went[q.id]) & {"bed", "doctor"}) >= max(1, len(ill) - 1), "hurt inside and bound up: they go to a doctor by themselves, or to bed (%s)" % [went[q.id] for q in ill])
    for q in ill:
        q.body.full_heal()
        calm(q)


def sec_spoils():
    """A weapon beside somebody dead; and one that lies there in the middle of a fight."""
    from sentient.ai import spoils as SP
    from sentient.items import weapongen as WG
    m, s, p = X.mgr, X.s, X.p

    seeds = itertools.count(11)

    def dies(v):
        """Somebody dies in an open place, and what they had on them lies round them: (the weapon on the ground, the weapon)."""
        a, b = spots(2, 5.0, away=12.0)
        put(v, a, b)
        w = arm(v, "pistol", "foundry", ld=4, ammo=12, seed=next(seeds))
        v.body.hit("chest", 500, "pierce", None, m.rng, now=m.now() - 60.0, face=0, u=0.5, v=0.4)
        m._death(v, "shot")
        return next(e for e in s.entities.items.values() if (WG.spec(e.item) or {}).get("id") == w["w"]["id"]), w, b

    def another(v):
        """Another one of theirs, beside them."""
        w = WG.generate(seed=next(seeds), faction="foundry", archetype="pistol", rarity=1)
        e = s.entities.drop(w, [v.pos[0] + 0.5, v.pos[1] + 0.2, v.pos[2] + 0.2], [0.0, 0.0, 0.0])
        e.dead = v.id
        return e, w

    def like(n, honesty, **tags):
        """What sort of person this is, as far as it matters here."""
        for k in ("pious", "spiritual", "kind", "empathetic", "gentle", "lawful", "greedy", "aggressive", "menacing", "rough", "tough", "rebellious", "curious"):
            n.tags.pop(k, None)
        n.tags.update(tags)
        n.values["honesty"] = honesty

    def finds(n, v, w, at, secs):
        """They come upon the body, and nobody else about: (they have it, their poses, what they said)."""
        for q in m.active.values():
            if q.alive and q is not n and math.dist(q.pos, v.pos) < 16.0 and q.id in m.brains and not getattr(m.brains[q.id].current, "pinned", False):
                calm(q)
                put(q, [X.home[0] + random.uniform(-4.0, 4.0), X.home[1], X.home[2] + random.uniform(-4.0, 4.0)] if math.dist(X.home, v.pos) > 20.0 else [v.pos[0] + 24.0, v.pos[1], v.pos[2] + 14.0])
        put(n, at, v.pos)
        p.pos = [v.pos[0] - 34.0, v.pos[1], v.pos[2] - 34.0]
        n.mind.rel.pop(v.id, None)
        n.__dict__.setdefault("af_was", {})[v.id] = m.now()                 # (they have looked, there was nothing to be done)
        i0, did = len(X.msgs), set()
        for _ in range(int(secs * 20)):
            ticks(1)
            did.add((getattr(n, "wp", None) or [None])[0])
            has = any((WG.spec(x) or {}).get("id") == w["w"]["id"] for x in n.inv.slots if x)
            if (has and doing(n)[0] != "loot") or SP._not(n).get(w["w"]["id"], 0.0) > m.now():
                break
        return has, did, said(i0, n.id)

    # a hard one, and three who would not
    for _ in range(3):                                   # (whoever it is may have something else on their mind)
        v, n = grown(2)
        like(n, 0.05, greedy=0.9, aggressive=0.7)
        e, w, at = dies(v)
        had = n.inv.count(w["w"]["st"]["ammo"])
        has, did, words = finds(n, v, w, at, 40)
        rounds = n.inv.count(w["w"]["st"]["ammo"]) - had
        if has:
            break
    memo = [x["text"] for x in n.mind.mem.items if x["kind"] == "looted"]
    check(has and "takeup" in did and memo, "a hard one gets down by the body and takes the pistol up (%s; %s)" % (memo[-1:], words[:3]))
    check(rounds >= 10, "and the rounds for it (%d of 12)" % rounds)
    left, v = [], grown(1)[0]
    e, w, at = dies(v)
    leaves = []
    for n in people(9):
        like(n, 0.95, pious=0.9, kind=0.8)
        if e.id not in s.entities.items:
            e, w = another(v)
        n.mind.rel.pop(v.id, None)
        if SP.qualms(m, n, v) < 0.7:                                        # (one with a fight or a fright behind them, who needs it badly)
            continue
        for _ in range(60):                                                 # (how often this one would, asked sixty times over)
            n.__dict__.pop("sp_go", None), n.__dict__.pop("sp_not", None)
            leaves.append(SP.wanted(m, n, e.id, e.item, 0.6, [], m.now()) is None)
        n.__dict__.pop("sp_go", None), n.__dict__.pop("sp_not", None)
        has, did, words = finds(n, v, w, at, 16)
        left.append((not has, words[:1]))
        calm(n)
        if len(left) == 3:
            break
    check(sum(leaves) > len(leaves) * 0.6 and any(x for x, _ in left), "most who hold the dead in honour let it lie (%d of %d times; seen: %s)" % (sum(leaves), len(leaves), left))
    kid = next((n for n in m.active.values() if 6 <= n.age < 18 and n.alive and not n.d.get("species")), None)
    if e.id not in s.entities.items:
        e, w = another(v)
    if kid is not None:
        check(SP.body_by(m, e) is v and SP.wanted(m, kid, e.id, e.item, 1.0, [], m.now()) is None, "nobody under eighteen would so much as think of it (%.0f)" % kid.age)
    # their own people, and you
    k = grown(1)[0]
    k.mind.rel_of(v.id).update(kin="sister", like=0.8, familiarity=0.9)
    k.mind.rel.pop(p.id, None)
    calm(k)
    i0 = len(X.msgs)
    put(k, [v.pos[0] + (at[0] - v.pos[0]) * 0.6, v.pos[1], v.pos[2] + (at[2] - v.pos[2]) * 0.6], v.pos)
    put(p, e.pos)
    mine = lambda: next((i for i, x in enumerate(p.inv.slots) if (WG.spec(x) or {}).get("id") == w["w"]["id"]), None)
    for _ in range(60):
        ticks(1)
        if mine() is not None:
            break
    ticks(60)
    slot = mine()
    l0 = k.mind.rel_of(p.id)["like"]
    check(slot is not None and l0 < -0.1 and said(i0, k.id), "you take it from under their eyes: they say whose it was (%s; liked %.2f; %s)" % (
        said(i0, k.id)[:2], l0, "in your pack" if slot is not None else "not in your pack: on the ground %s" % (e.id in s.entities.items)))
    i0 = len(X.msgs)
    if slot is not None:
        put(p, [k.pos[0] + 1.1, k.pos[1], k.pos[2]])
        m.on_message(X.conn, {"t": "npc_action", "id": k.id, "a": "give", "slot": slot})
        ticks(60)
    l1 = k.mind.rel_of(p.id)["like"]
    memo = [x["text"] for x in k.mind.mem.items if x["kind"] == "given back"]
    check(memo and l1 > l0 + 0.2, "give it back, and it is remembered as well (%s; liked %.2f; %s)" % (memo[-1:], l1, said(i0, k.id)[:2]))
    # the guard
    g = watchman()
    if g is not None:
        for _ in range(2):
            e, w = another(v)
            put(g, at, v.pos)
            p.pos = [v.pos[0] - 34.0, v.pos[1], v.pos[2] - 34.0]
            g.__dict__.setdefault("af_was", {})[v.id] = m.now()
            i0 = len(X.msgs)
            for _ in range(900):
                ticks(1)
                memo = [x["text"] for x in g.mind.mem.items if x["kind"] == "secured"]
                if memo:
                    break
            if memo:
                break
            calm(g)
        check(memo, "a guard takes it into keeping (%s; %s)" % (memo[-1:], said(i0, g.id)[-2:]))
        calm(g)
        bare(g)
        stay(g, secs=99999)
        m.brains[g.id].current.pinned = True
        put(g, [X.home[0] + 26.0, X.home[1], X.home[2] + 26.0])

    # struck out of their hand
    def duel(gap=2.0):
        a, b = grown(2)
        x, y = spots(2, gap, away=8.0)
        put(a, x, y)
        put(b, y, x)
        p.pos = [x[0] - 30.0, x[1], x[2] - 30.0]
        arm(a, "sword", "relic")
        a.body.immortal = b.body.immortal = True
        a.stats["courage"], b.stats["courage"] = 0.8, 0.8
        return a, b
    got = []
    for _ in range(4):
        a, b = duel()
        w = arm(b, "machete", "scrap")
        fight(a, b.id, far=2)
        fight(b, a.id, far=2)
        ticks(12)
        t0 = m.now()
        if b.held:
            m._drop_held(b, "hit")
        bent, back = False, None
        for _ in range(100):
            ticks(1)
            bent = bent or (getattr(b, "wp", None) or [None])[0] == "takeup"
            if (WG.spec(m._held_inst(b)) or {}).get("id") == w["w"]["id"] and b.wdrawn:
                back = m.now() - t0
                break
        got.append((bent, back and round(back, 1)))
        for n in (a, b):
            calm(n)
            n.body.immortal = False
        if sum(1 for x, y in got if x and y) >= 2:
            break
    check(sum(1 for x, y in got if x and y) >= 2, "a machete struck out of somebody's hand: down they go for it, and have it again (%s)" % got)
    # ... and out of reach
    a, b = duel()
    stay(b, a.id, 60)
    fight(a, b.id, far=2)
    i0, gone_ = len(X.msgs), []
    tale, each = tale_of(a, b)
    for k in range(9):
        each(0)
        if doing(a)[0] != "fight":                         # (they have had enough of it: another two)
            for n in (a, b):
                m.brains[n.id].current and setattr(m.brains[n.id].current, "pinned", False)
                calm(n)
                n.body.immortal = False
            a, b = duel()
            stay(b, a.id, 60)
            fight(a, b.id, far=2)
            ticks(10)
        r = a.yaw + math.pi * 0.5
        e = s.entities.drop(WG.generate(seed=40 + k, archetype="revolver", rarity=1), [a.pos[0] - math.sin(r) * 0.8, a.pos[1] + 0.05, a.pos[2] - math.cos(r) * 0.8], [0.0, 0.0, 0.0])
        at = None
        for _ in range(60):
            ticks(1)
            if at is None and since(i0, "kicked"):
                at = list(e.pos)
        if at is not None:
            ticks(30)
            gone_.append(round(math.dist(at, e.pos), 1))
            i0 = len(X.msgs)
            if gone_[-1] > 1.0:
                break
        s.entities.items.pop(e.id, None)
    check(gone_ and max(gone_) > 1.0, "whoever still has theirs sends it out of the other one's reach with a boot (%s m; %s)" % (gone_, tale[:8]))
    a.body.immortal = b.body.immortal = False


class Terrace:
    """A floor of stone in the open air above the town, nothing on it but what a scene puts there."""

    def __enter__(self):
        w = X.s.world
        self.c = c = (int(X.home[0]), min(int(X.home[1]) + 26, 110), int(X.home[2]))
        self.was = {}
        for i in range(-9, 10):
            for j in range(-9, 10):
                for k in range(-1, 6):
                    q = (c[0] + i, c[1] + k, c[2] + j)
                    self.was[q] = w.get(*q)
                    if self.was[q] != (1 if k < 0 else 0):
                        w.set(q[0], q[1], q[2], 1 if k < 0 else 0)
        self.built = []
        put(X.p, self.at(7, 7))
        X.p.fly = X.p.noclip = True
        return self

    def at(self, x, z, up=0):
        return [self.c[0] + x + 0.5, float(self.c[1] + up), self.c[2] + z + 0.5]

    def block(self, x, y, z, bid):
        q = (self.c[0] + x, self.c[1] + y, self.c[2] + z)
        self.built.append(q)
        X.s.world.set(q[0], q[1], q[2], bid, cause=("player", X.p.id))

    def round(self, bid, high):
        """All round the middle of it."""
        for i, j in itertools.product((-1, 0, 1), repeat=2):
            for k in range(high if i or j else 0):
                self.block(i, k, j, bid)

    def down(self, q):
        """Back in the town, and never shut in anywhere (they were moved by hand: nothing told them they are out of it)."""
        q.pos = list(X.home)
        q.__dict__.pop("situ", None)
        q.d.pop("captive", None)
        for o in X.mgr.active.values():
            (o.d.get("help_heard") or {}).pop(q.id, None)

    def clear(self):
        while self.built:
            q = self.built.pop()
            X.s.world.set(q[0], q[1], q[2], 0, cause=("player", X.p.id))

    def __exit__(self, *a):
        self.clear()
        for n in list(X.mgr.active.values()):
            if n.alive and n.pos[1] > self.c[1] - 2:
                calm(n)
                self.down(n)
        for q, b in self.was.items():
            if X.s.world.get(*q) != b:
                X.s.world.set(q[0], q[1], q[2], b)
        X.p.fly = X.p.noclip = False
        X.p.pos = list(X.home)


def sec_barred():
    """Somebody is after somebody, and there is something in between."""
    from sentient.ai import outofreach as OOR
    from sentient.world import blocks as BK
    m = X.mgr
    fence = BK.FENCE["oak"]
    LOW = ("l_shin", "r_shin", "l_foot", "r_foot")         # (a thigh can be got at from above, close up to the rail)

    def after(n, v, at, frm, secs, till=lambda: False, **k):
        """n goes for v, who stays where they are: the messages of it."""
        for q in (n, v):
            calm(q)
            q.body.immortal = True
            q.mind.rel_of((v if q is n else n).id)["like"] = 0.0
        put(n, frm, at)
        put(v, at, frm)
        stay(v, n.id)
        n.stats["courage"], n.mind.emotions["anger"] = 0.9, 0.7
        i0 = len(X.msgs)
        began, t0 = fight(n, v.id, **k), m.now()
        for _ in range(int(secs * 4)):
            ticks(5)
            if till() or doing(n)[0] != "fight":
                break
        return began, m.now() - t0, [x for t, x in X.msgs[i0:] if n.id in (x.get("by"), x.get("id"))]

    def done(*folk):
        for q in folk:
            q.body.immortal = False
            m.brains[q.id].current and setattr(m.brains[q.id].current, "pinned", False)
            calm(q)
            bare(q)
            T.down(q)

    with Terrace() as T:
        # a fence all round: over it, at what shows above it
        T.round(fence, 1)
        blows, over = [], 0
        for arch in ("sword", "club", None):
            n, v = grown(2)
            if arch:
                arm(n, arch)
            _, _, got = after(n, v, T.at(0, 0), T.at(0, -4), 9.0, far=3 if arch else 0)
            hits = [x for x in got if x.get("kind") == "melee" and x["hit"]]
            blows += [x["part"] for x in hits]
            over += bool(hits)
            done(n, v)
        check(over >= 2 and not set(blows) & set(LOW), "over a fence they hit what can be got at over it, never a shin or a foot behind it (%d of 3 did: %s)" % (over, dict(collections.Counter(blows))))
        T.clear()
        # one row of it, and a way round
        for i in range(-3, 4):
            T.block(i, 0, 0, fence)
        n, v = grown(2)
        arm(n, "knife")
        _, secs, got = after(n, v, T.at(0, 1), T.at(0, -3), 20.0, till=lambda: any(x.get("kind") == "melee" and x["hit"] and x["by"] == n.id for t, x in X.msgs[-40:]) and n.pos[2] > T.c[2] + 1, far=3)
        check(n.pos[2] > T.c[2] + 1 and any(x.get("kind") == "melee" for x in got), "a fence with a way round it: they go round (%.0f s, %.1f m past it)" % (secs, n.pos[2] - T.c[2] - 0.5))
        done(n, v)
        T.clear()
        # behind glass: nothing goes through; the glass is struck, with what they have; and in the end it is let be
        T.round(BK.GLASS, 3)
        struck, through, left, again, words, off = [], [], 0, 0, 0, []
        for arch in ("club", None, "shockstick"):
            n, v = grown(2)
            if arch:
                arm(n, arch)
            _, secs, got = after(n, v, T.at(0, 0), T.at(0, -4), 34.0, far=1)
            through += [x for x in got if x.get("kind") == "melee" and x["hit"]]
            for x in got:
                if x.get("kind") == "bash":
                    struck.append((x["a"] or x["nm"], x["mat"]))
                    off.append(min(abs(abs(x["p"][k] - T.c[k] - 0.5) - 1.5) for k in (0, 2)))
            words += sum(x.get("t") == "say" and bool(x.get("text")) for x in got)
            left += doing(n)[0] != "fight" and OOR.left(m, n, v.id)
            n.mind.rel_of(v.id)["like"] = -0.9          # (and they cannot stand them: all the same)
            seen = collections.Counter()
            ticks(160, lambda i: seen.update([doing(n)[0]]))
            again += seen["fight"] > 0
            done(n, v)
        check(not through, "nobody is hit through glass (%s)" % [x.get("part") for x in through][:4])
        check(len(struck) >= 3 and all(q == "glass" for a, q in struck) and max(off) < 0.12, "... it is the glass that is struck, on the face of it (%s; %.2f m off it at the most)" % (dict(collections.Counter(struck)), max(off, default=9)))
        check(words >= 4, "... with words to go with it (%d)" % words)
        check(left >= 2 and not again, "... and they leave off after a while, and leave it at that (%d of 3; %d began again)" % (left, again))
        T.clear()
        # up on something: a stone; a gun gets there
        for k in range(3):
            T.block(0, k, 0, BK.PLANKS["oak"])
        flown, hurt, kinds = [], 0, set()
        for _ in range(4):
            n, v = grown(2)
            n.tags["sporty"] = 1.0
            n.tags.pop("gentle", None)
            h0 = v.body.parts
            i0 = len(X.msgs)
            _, _, got = after(n, v, T.at(0, 0, 3), T.at(0, -4), 26.0, till=lambda: len(since(i0, "thrown")) >= 2, far=1)
            ticks(20)
            flown += [x for x in got if x.get("kind") == "thrown"]
            kinds |= {x["k"] for x in got if x.get("kind") == "scoop"}
            hurt += sum(x.get("t") == "hit" and x.get("id") == v.id and x.get("by") == n.id for t, x in X.msgs[i0:])
            done(n, v)
            if len(flown) >= 3 and hurt:
                break
        check(len(flown) >= 2 and kinds <= set(OOR.STONES), "somebody up on something gets things thrown at them (%d: %s)" % (len(flown), sorted(kinds)))
        check(hurt == sum(x["hit"] for x in flown) or hurt > 0, "... and those that hit, hurt (%d of %d were to hit; %d did)" % (sum(x["hit"] for x in flown), len(flown), hurt))
        n, v = grown(2)
        n.skills["firearm"] = 0.7
        arm(n, "pistol", "meridian")
        _, secs, got = after(n, v, T.at(0, 0, 3), T.at(0, 0, 0)[:1] + [float(T.c[1])] + [T.c[2] - 0.8], 14.0, till=lambda: any(x.get("kind") == "shot" and x["by"] == n.id for t, x in X.msgs[-30:]), far=3)
        check(any(x.get("kind") == "shot" for x in got), "with a gun, from right under them: they step out to where they can see them, and fire (%.0f s, %.1f m off)" % (secs, math.hypot(n.pos[0] - v.pos[0], n.pos[2] - v.pos[2])))
        done(n, v)


def sec_chased():
    """Somebody runs, and somebody runs after them."""
    from sentient.ai import actions as A
    from sentient.ai import chase as CH
    m = X.mgr
    AWAY = ("flee", "breather", "keep_off", "gunpoint", "cower", "hide", "report", "tended", "treat_wounds", "aid", "shelter", "give_ground", "fight", "startle", None)

    def two(gap=2.0):
        n, o = grown(2)
        a, b = spots(2, gap, away=9.0)
        put(n, a, b)
        put(o, b, a)
        n.look = o.look = None
        n.body.stamina = o.body.stamina = 1.0
        return n, o

    # ---- they run, for as long as it lasts
    idle, chased, over, spent, on_the_run, stands, words = 0, 0, [], 0, 0, 0, []
    for _ in range(4):
        n, o = two()
        o.body.immortal = n.body.immortal = True
        n.mind.emotions["anger"], n.stats["courage"] = 0.6, max(0.6, n.stats.get("courage", 0.5))
        o.ch_way = (n.id, "run", m.now() + 90.0, m.now())
        i0, t0, end, seen, fast = len(X.msgs), m.now(), [None], set(), {}
        fight(n, o.id)

        def each(i):
            nonlocal idle, chased
            now, d = m.now(), math.dist(n.pos, o.pos)
            after = doing(n)[0] == "fight" and m.brains[n.id].current.target == o.id
            seen.update(((n.id, doing(n)[0]), (o.id, doing(o)[0])))
            fast[round(now, 2)] = math.hypot(o.vel[0], o.vel[2])
            if after and now > t0 + 1.5 and d < 6.0:
                chased += 1
                idle += doing(o)[0] not in AWAY
            if not after and end[0] is None and now > t0 + 1.0:
                end[0] = now - t0
        ticks(900, lambda i: each(i))
        over.append(end[0])
        spent += (n.id, "breather") in seen or (n.id, "give_ground") in seen
        on_the_run += sum(1 for t, x in since(i0, "melee") if x.get("by") == n.id and fast.get(round(t, 2), fast.get(round(t - 0.05, 2), 0.0)) > 1.6)
        stands += any(x.get("target") == o.id for x in n.mind.intents.of("report"))
        words += [w for w in said(i0, n.id)][-1:]
        o.body.immortal = n.body.immortal = False
        calm(n)
        calm(o)
    done = [x for x in over if x is not None]
    check(chased > 100 and idle <= chased * 0.06, "with somebody right behind them nobody goes back to their day's work (%.1f s of %.1f)" % (idle / 20.0, chased / 20.0))
    check(len(done) >= 3 and max(done) < 40.0, "whoever runs after somebody has had enough of it some time (after %s s), and says so (%s)" % ([x and round(x) for x in over], words))
    check(spent >= 2, "... and stands there, and gets their breath back (%d of 4)" % spent)
    check(on_the_run >= 3, "they strike without stopping for it (%d blows on the run)" % on_the_run)
    # (who tells the watch of it)
    from sentient.ai import law as LAW
    folk = [q for q in m.active.values() if q.alive and 16 <= q.age and not q.d.get("species") and q.profession not in ("guard", "soldier")]
    n, tells, few = grown(1)[0], [], []
    for q in folk:
        if q is n:
            continue
        had, q.mind.intents.items = q.mind.intents.items, []
        LAW.complains(m, q, n.id, m.now())
        (tells if any(x.get("target") == n.id for x in q.mind.intents.of("report")) else few).append(q)
        q.mind.intents.items = had
    check(len(tells) > len(folk) * 0.3 and stands == 0, "whoever it was done to has a mind to tell the watch, most of them, and not whoever did it (%d of %d, %d)" % (len(tells), len(folk), stands))
    # ---- they stand there with their hands open
    back, lines, poses, after_that = [], [], set(), set()
    for _ in range(4):
        n, o = two()
        o.ch_way = (n.id, "back", m.now() + 90.0, m.now())
        o.mind.rel_of(n.id)["like"] = 0.0
        i0 = len(X.msgs)
        fight(n, o.id)

        def each(i):
            c = m.brains[o.id].current
            if c is not None and c.name == "give_ground":
                back.append(-(o.vel[0] * -math.sin(o.yaw) + o.vel[2] * -math.cos(o.yaw)))
                poses.add((getattr(o, "wp", None) or ("",))[0])
            elif back:
                after_that.add(doing(o)[0])
        ticks(160, each)
        lines += said(i0, o.id)[:1]
        calm(n)
        calm(o)
    check(len(back) > 36 and "away" in poses, "some back away with their hands open (%.1f s of it in four times; %s)" % (len(back) / 20.0, lines))
    check(sum(1 for v in back if v > 0.2) > len(back) * 0.35 and min(back or [0]) > -0.6, "... backwards, their eyes on whoever it is (%.1f m/s at the most)" % max(back or [0]))
    # ---- enough of a brawl
    gave = 0
    for _ in range(3):
        n, o = two()
        o.ch_way = (n.id, "stand", m.now() + 90.0, m.now())
        brave, o.stats["courage"] = o.stats.get("courage", 0.5), 0.9
        fight(n, o.id)
        b = m.brains[o.id]
        ticks(60, lambda i: o.mind.emotions.__setitem__("fear", 0.0))
        if doing(o)[0] != "fight":
            fight(o, n.id)
        o.bout.will, o.stats["courage"] = 3.5, brave
        if getattr(n, "bout", None) is not None:
            n.bout.will, n.bout.soft_k, n.bout.soft = 99.0, "gave", math.inf
        i0, seen = len(X.msgs), []

        def each(i):
            c = b.current
            o.mind.emotions["fear"] = 0.0
            if c is not None and c.name == "give_ground" and c.gave:
                seen.append(1)
        ticks(120, each)
        gave += bool(seen) and CH.even(o, n.id, m.now())
        calm(n)
        calm(o)
    check(gave >= 2, "in a brawl one of them says when it is enough (%d of 3), and does not start it again" % gave)
    # ---- afterwards
    kept, ways = 0, []
    for _ in range(3):
        n, o = two(5.0)
        stay(n)
        o.ch_off = (n.id, m.now() + 60.0)
        o.d.setdefault("lkp", {})[n.id] = [list(n.pos), m.now(), True]
        o.mind.emotions["fear"] = 0.3
        o.stats["courage"], was = 0.3, o.stats.get("courage", 0.5)
        see(o, n.id)
        m.brains[o.id].interrupt = "seen"
        o.next_think = 0.0
        d0, far, seen = math.dist(n.pos, o.pos), [0.0], set()
        ticks(200, lambda i: (seen.add(doing(o)[0]), far.__setitem__(0, max(far[0], math.dist(n.pos, o.pos)))))
        kept += "keep_off" in seen and far[0] > d0 + 3.0
        ways.append((sorted(x for x in seen if x), round(d0, 1), round(far[0], 1)))
        o.stats["courage"] = was
        m.brains[n.id].current.pinned = False
        calm(n)
        calm(o)
    check(kept >= 2, "whoever has run from somebody keeps out of their way afterwards (%d of 3: %s)" % (kept, ways))
    # ---- who does what
    kids = [q for q in m.active.values() if q.alive and 3 <= q.age < 14 and not q.d.get("species")]
    n = grown(1)[0]
    ways = set()
    for q in kids[:6]:
        for _ in range(20):
            q.mind.emotions["anger"] = random.random()
            q.ch_way = None
            ways.add(CH.way(m, q, n.id, m.now()))
        q.ch_way, q.mind.emotions["anger"] = None, 0.0
    check(ways <= {"run"}, "a child runs, whatever it is like (%d children: %s)" % (len(kids[:6]), ways))
    folk = [q for q in m.active.values() if q.alive and 20 <= q.age < 60 and not q.d.get("species") and q.profession not in ("guard", "soldier")]
    ways = collections.Counter()
    bare(n)                                                 # (it is somebody with their bare hands)
    for q in folk:
        q.mind.emotions["fear"] = q.mind.emotions["anger"] = 0.0
        for _ in range(8):
            q.ch_way = None
            ways[CH.way(m, q, n.id, m.now())] += 1
        q.ch_way = None
    check(len(ways) == 3 and min(ways.values()) > sum(ways.values()) * 0.02, "the grown ones not all the same: %s" % dict(ways))
    # ---- and none of it for the Hollow's own
    o = grown(1)[0]
    CH.goes_for(m, n, o.id, m.now())
    o.d.setdefault("aware", {})[n.id] = 1.0
    put(o, [n.pos[0] + 1.5, n.pos[1], n.pos[2]])
    got = [], []
    for i in (0, 1):
        if i:
            o.d["species"] = "hollow"
        CH.candidates(m, o, lambda s, c, w, **k: got[i].append(c.name), 0.2)
    o.d.pop("species", None)
    check(got[0] and not got[1], "(and the Hollow's own have no part in it: %s, %s)" % got)
    # ---- an animal that turns tail
    from sentient.sim import beasts as BEASTS
    with Terrace() as T:
        X.p.pos = T.at(8, 8)
        n = grown(1)[0]
        n.stats["courage"], was = 0.95, n.stats.get("courage", 0.5)
        arm(n, "sword")
        left = 0
        for _ in range(3):
            calm(n)
            n.body.full_heal()
            n.body.immortal = True
            c = m.s.creatures.add("rad_hound", T.at(0, -3))
            put(n, T.at(0, 3), c.pos)
            n.look, i0 = None, len(X.msgs)
            fight(n, c.id)
            c.off = (n.id, m.now() + 60.0, 1.0)
            t0 = m.now()
            for _ in range(24):
                ticks(10)
                if doing(n)[0] != "fight" or not c.alive:
                    break
            left += c.alive and doing(n)[0] != "fight" and m.now() - t0 < 9.0
            words = said(i0, n.id)
            m.s.creatures.items.pop(c.id, None)
        check(left >= 2, "a hound that turns tail is let go (%d of 3; %s)" % (left, words))
        n.body.immortal, n.stats["courage"] = False, was
        calm(n)
        T.down(n)


def sec_beasts():
    """Animals under the same weapons."""
    from sentient.ai import melee as ML
    from sentient.items import weapongen as WG
    C, p, m = X.s.creatures, X.p, X.mgr
    now = m.now

    def beast(k, at, **kw):
        c = C.add(k, tuple(at), **kw)
        c.yaw = 0.0
        return c

    def seen(c):
        c.mk_sent = None                                    # (its marks are sent when they change, and every second or so)
        return next((e for e in C.snapshots(p.pos) if e["id"] == c.id), {})

    def blow(c, part, tries=12):
        """A blow of the player's that lands on it there; -> what it did."""
        for _ in range(tries):
            if math.dist(p.pos, c.pos) > 2.2 and p.held() is not None and WG.ARCH[p.held()["w"]["a"]]["kind"] == "melee":
                p.pos = [c.pos[0], c.pos[1], c.pos[2] + 1.6]
            i = len(X.msgs)
            face(c)
            m.attack(p, c.id, aim={"part": part, "face": 2, "u": 0.5, "v": 0.5})
            got = [x for t, x in X.msgs[i:] if x.get("t") == "hit" and x.get("id") == c.id]
            if got:
                return got[-1]
            ticks(4)
        return None

    def bites(i, who):
        return sum(1 for t, x in X.msgs[i:] if x.get("t") == "hit" and x.get("id") == who and x.get("dt") == "bite")

    was = set(C.items)
    with Terrace() as T:
        # ---- a hound, and the Shock Stick
        p.pos = T.at(0, 2)
        draw("shockstick", aim=False)
        c = beast("rad_hound", T.at(0, 0))
        ticks(2)
        held, n, i0 = [], 0, 0
        while n < 7 and c.alive and not c.wary:
            hit = blow(c, ("chest", "abdomen", "l_thigh")[n % 3])
            if hit is None:
                break
            n += 1
            i0, t0 = len(X.msgs), now()
            ticks(1)
            held.append(seen(c).get("anim"))
            while now() < min(c.reel_until, t0 + 3.0) - 0.051:
                ticks(1)
                held.append(c.anim)
            if n == 1:
                check(set(held) <= {"reel", "down"} and now() - t0 > 0.4 and not bites(i0, p.id), "a hound the Shock Stick has touched is held by it (%s for %.1f s), and bites nobody meanwhile" % ("/".join(sorted(set(map(str, held)))), now() - t0))
            ticks(8)
        check(c.wary and 1 <= n <= 6, "it has had enough after %d" % n)
        i0, d = len(X.msgs), []
        ticks(200, lambda i: d.append(math.dist(c.pos, p.pos)))
        check(max(d) > 4.5 and not bites(i0, p.id), "... is off (%.0f m), and does not bite again while the stick is out" % max(d))
        check(bool(seen(c).get("mk")), "the burns of it are on its hide for all to see")
        C.items.pop(c.id, None)
        # ---- cattle
        p.pos = T.at(0, 3)
        cows = [beast("cow", T.at(x, 0)) for x in (0, 2, -2)]
        ticks(4)
        i0, z0 = len(X.msgs), [list(q.pos) for q in cows]
        hit = blow(cows[0], "pelvis")
        ticks(1)
        shy = [q.off is not None for q in cows]
        ticks(60)
        away_ = [math.dist(q.pos, p.pos) - math.dist(z, p.pos) for q, z in zip(cows, z0)]
        check(hit is not None and away_[0] > 1.0 and any(shy[1:]) and max(away_[1:]) > 0.3, "a prodded cow moves off (%.1f m), and those beside it shy (%s m)" % (away_[0], ["%.1f" % a for a in away_[1:]]))
        check(not bites(i0, p.id), "... and none of them turns on whoever holds the prod")
        for q in cows:
            C.items.pop(q.id, None)
        # ---- shot in the leg
        p.pos = T.at(0, 7)
        draw("rifle", aim=True)
        # (a shot goes where it is meant to, or beside it: the first that does)
        for _ in range(6):
            c = beast("boar", T.at(0, 0))
            ticks(2)
            full, hit = c.pace, blow(c, "l_thigh")
            if hit is not None and hit["part"] == "l_thigh":
                break
            C.items.pop(c.id, None)
            ticks(20)
        ticks(3)
        e = seen(c)
        lm, mk = e.get("lm") or [0, 0, 0, 0], e.get("mk") or []
        check(hit is not None and lm[2] == max(lm) > 0.25 and c.pace < full, "shot in the left hind leg it goes lame in that one (%s) and slower (%.2f)" % (lm, c.pace))
        check(any(k[0] == 12 for k in mk), "... with the wound there for all to see (%s)" % mk[:2])
        C.items.pop(c.id, None)
        # ---- out of the air
        c = beast("crane", T.at(2, 0, 4))
        c.air = True
        ticks(1)
        m.s.creatures.kill(c, p.id)
        ticks(50)
        check(not c.alive and c.pos[1] < T.c[1] + 0.3, "a bird shot in flight comes down (%.1f m above the ground)" % (c.pos[1] - T.c[1]))
        C.items.pop(c.id, None)
        # ---- the dead
        p.pos = T.at(0, 2)
        draw("shockstick", aim=False)
        c = beast("risen_dead", T.at(0, 0))
        hits = [blow(c, "chest") for _ in range(3) if ticks(12) is None]
        check(all(hits) and c.alive and not c.wary and c.off is None, "the dead come on, prodded or not")
        C.items.pop(c.id, None)
        away()
        # ---- somebody and a hound
        p.pos = T.at(8, 8)
        # (what somebody screams who runs is the same for man and beast)
        human = {x for k, by in ML.LINES.items() for q in by.values() for x in q} - {x for k, by in ML.BEAST.items() for q in by.values() for x in q} - {"Stay away from me!"}
        words, landed, close, runs, each_one = [], 0, [], 0, []
        for n, arch in zip(people(3), ("club", "shockstick", "sword")):
            c = beast("rad_hound", T.at(0, -3))
            put(n, T.at(0, 0), c.pos)
            n.mind.emotions["fear"] = 0.0
            was_brave, n.stats["courage"], n.skills["melee"] = n.stats.get("courage", 0.5), 0.95, 0.6
            arm(n, arch, "foundry" if arch != "shockstick" else None)
            i0 = len(X.msgs)
            n.look = None
            fight(n, c.id)

            def each(i):
                if c.alive and c.id in C.items and c.anim not in ("down",):
                    close.append(math.hypot(c.pos[0] - n.pos[0], c.pos[2] - n.pos[2]))
            for _ in range(24):
                ticks(10, each)
                if not c.alive or not n.alive or c.wary:
                    break
            runs += c.wary != {} or not c.alive
            hits = sum(1 for t, x in X.msgs[i0:] if x.get("t") == "hit" and x.get("id") == c.id)
            landed += hits
            each_one.append((arch, hits, doing(n)[0], "%s, %.1f m" % (c.anim if c.alive else "dead", math.dist(c.pos, n.pos))))
            words += said(i0, n.id)
            C.items.pop(c.id, None)
            n.stats["courage"] = was_brave
            calm(n)
            T.down(n)
        check(landed >= 3 or sum(1 for x in each_one if x[1]) >= 2, "somebody who goes for a hound hits it (%s; %d of the hounds dead or gone)" % (each_one, runs))
        check(not [x for x in words if x in human], "... and says to it what one says to a beast (%s)" % ([x for x in words if x in human] or words[:4],))
        inside = sum(1 for x in close if x < 0.45) / max(1, len(close))
        check(inside < 0.12, "... which does not stand in the middle of them (closer than half a pace %.0f %% of the time)" % (inside * 100))
    for k in [k for k in C.items if k not in was]:
        C.items.pop(k, None)


def sec_blood():
    """What has run out of somebody lies on the ground; and somebody comes by."""
    from sentient.ai import actions as A
    from sentient.ai import gunpoint_lines as GL
    from sentient.ai import traces as TR
    from sentient.persist import writer
    from sentient.sim import stains as ST
    from sentient.world import blocks as BK
    m, s, p = X.mgr, X.s, X.p
    st, WHOSE = s.stains, [w for v in GL.LINES["t_whose"].values() for w in v if w]

    def wipe():
        for i in list(st.items):
            st.drop(i)
        st.src.clear()
        st.feet.clear()
        st.brush = {}
        for q in m.active.values():
            q.tr_seen, q.tr_then, q.tr_at, q.tr_mess, q.tr_next = {}, None, None, None, 0.0

    def kinds(who=None):
        return collections.Counter(o.k for o in st.items.values() if who is None or o.by == who)

    def lay(k, at, ml, age=0.0, by="x9", r=None, a=0.0):
        o = st._put(k, at[0], at[1], at[2], m.now(), 0, by, ml=ml, r=r, a=a)
        if o is not None:
            o.t = o.t0 = m.now() - age
        return o


    # ---- where it runs, flies and is trodden, and what becomes of it
    s.weather.on_message(None, {"t": "weather_set", "kind": "clear", "seconds": 900, "depth": 0, "wet": 0})        # (no fresh snow on it in the middle of a scene)
    with Terrace() as t:
        wipe()
        for _ in range(40):
            if not any(s.world.get(t.c[0] + i, t.c[1], t.c[2]) for i in range(-9, 10)):
                break
            ticks(10)
        n = grown(1)[0]
        put(n, t.at(-7, 0), t.at(8, 0))
        n.body.hit("r_thigh", 6, "cut", None, m.rng, now=m.now(), face=0, u=0.2, v=0.5)
        rate = n.body.bleeding()
        stay(n, secs=300)
        ticks(4)
        b0, i0, path = n.body.blood, len(X.msgs), []

        def walk(i):
            n.pos[0] += 1.4 * 0.05
            path.append(list(n.pos))
        ticks(200, walk)
        ticks(4)
        way = [q for q in st.of(n.id) if q.k == ST.DROPS]
        off = max([min(math.hypot(q.x - c[0], q.z - c[2]) for c in path) for q in way] or [9.0])
        ran, there = b0 - n.body.blood, sum(q.ml for q in way)
        check(len(way) >= 6 and off < 0.4 and all(a.x < b.x for a, b in zip(way, way[1:])), "whoever walks off bleeding leaves a trail, all along their way (%d stretches in 14 m, %.2f m off it at most)" % (len(way), off))
        check(0.4 < there / max(0.1, ran) < 1.5 and not kinds(n.id)[ST.POOL], "... of what they lose and no more (%.0f ml of %.0f), and no puddles on the way" % (there, ran))
        check(len([1 for _, x in X.msgs[i0:] if x.get("t") == "stains"]) >= 3, "... and everybody's browser is told of it")
        r = []
        for secs in (3, 7):
            ticks(20 * secs)
            r.append(max([q.r for q in st.of(n.id) if q.k == ST.POOL] or [0.0]))
        check(0.0 < r[0] < r[1] < 0.8 and kinds(n.id)[ST.POOL] == 1, "where they stand it runs together into one pool, and grows (%.2f, then %.2f m; %.1f ml a second)" % (r[0], r[1], rate))
        calm(n)
        n.body.full_heal()
        n.body.immortal = True
        wipe()
        # through somebody else's
        pool = lay(ST.POOL, t.at(-2, 0), 420)
        put(n, t.at(-5, 0), t.at(6, 0))
        stay(n, secs=300)
        ticks(170, lambda i: n.pos.__setitem__(0, n.pos[0] + 0.07))
        feet = sorted((q for q in st.items.values() if q.k == ST.FOOT), key=lambda q: q.id)
        check(4 <= len(feet) <= 11 and all(a.r > b.r for a, b in zip(feet, feet[1:])) and feet[0].x > pool.x, "whoever walks through it carries it on, every step a little less (%d steps)" % len(feet))
        # a blow: out behind them, and onto the wall
        for x in range(-3, 4):
            for y in range(3):
                t.block(x, y, -4, BK.STONE)
        got = {}
        for dt, dmg, gap in (("cut", 17, 5), ("pierce", 14, 5), ("bullet_lo", 20, 1), ("bullet_hi", 40, 1), ("pellet", 40, 1), ("fist", 3, 1), ("shock", 6, 1), ("cryo", 10, 1)):
            wipe()
            put(n, t.at(0, -3 + (gap - 1)), t.at(0, 6))
            n.body.full_heal()
            for k in range(5):
                n.body.full_heal()
                res = {"hit": True, "dt": dt, "part": "chest", "sev": 0.65 if dmg > 9 else 0.2, "dmg": dmg, "events": []}
                st.src.clear()
                st.struck(n.id, n, n.pos, 1.7, (0.0, -1.0), res, m.now())
            c = kinds(n.id)
            got[dt] = (c[ST.SPRAY], c[ST.WALL])
            if c[ST.SPRAY] and dt != "cut":
                got[dt] += (max(q.a if abs(q.a) <= math.pi else 9 for q in st.items.values() if q.k == ST.SPRAY),)
        behind = [abs(math.atan2(math.sin(got[d][2]), math.cos(got[d][2]))) < 0.6 for d in ("pierce", "bullet_lo") if len(got[d]) > 2]
        check(got["cut"][0] and got["pierce"][0] and all(behind) and got["cut"][1] == 0, "what flies at a hit lies behind them, the way the blow went (%s)" % got)
        check(got["bullet_lo"][1] and got["bullet_hi"][1] and got["pellet"][1], "... and on the wall, if they stood close before it")
        check(got["fist"][:2] == got["shock"][:2] == got["cryo"][:2] == (0, 0), "... and none of it for a slap, a current, the cold")
        # the ground under it, and what is put on it
        wipe()
        res = {"hit": True, "dt": "bullet_hi", "part": "chest", "sev": 0.9, "dmg": 60, "events": []}
        put(n, t.at(0, -3), t.at(0, 6))
        for _ in range(8):
            st.src.clear()
            st.struck(n.id, n, n.pos, 1.7, (0.0, -1.0), res, m.now())
        wall = [q for q in st.items.values() if q.k == ST.WALL]
        a, b, c = lay(ST.POOL, t.at(4, 4), 60), lay(ST.POOL, t.at(5, 4), 60), lay(ST.POOL, t.at(6, 4), 60)
        for q, bid, meta in [(b, BK.STONE, 0), (c, BK.BY_NAME["snow_layer"]["id"], 5)] + [(q, 0, 0) for q in wall + [a]]:
            at = q.col if not bid else (q.col[0], int(math.floor(q.y + 0.03)), q.col[2])       # (there may be snow up here as it is)
            s.world.set(*at, bid, meta, cause=("player", p.id))
        check(wall and not any(q.id in st.items for q in wall + [a, b, c]), "a block that goes takes it along; built over or snowed under, it is gone (%d on the wall)" % len(wall))
        t.clear()
        for i in (4, 5, 6):
            s.world.set(t.c[0] + i, t.c[1] - 1, t.c[2] + 4, BK.STONE)
            s.world.set(t.c[0] + i, t.c[1], t.c[2] + 4, 0)
        # rain, and a roof
        wipe()
        out, dry = lay(ST.POOL, t.at(4, 4), 60), lay(ST.POOL, t.at(-4, 4), 60)
        for i in range(-6, -1):
            for j in range(2, 7):
                t.block(i, 4, j, BK.STONE)
        s.weather.on_message(None, {"t": "weather_set", "kind": "rain", "seconds": 900, "wet": 1.0})
        if s.weather.env_at(t.at(4, 4)).get("raining"):          # (where it is not freezing)
            ticks(200)
            check((out.id not in st.items or out.w > 0.08) and dry.id in st.items and dry.w == 0.0, "rain washes it off the stones, but not under a roof (%.2f and %.2f of it gone in ten seconds)" % (out.w, dry.w))
        s.weather.on_message(None, {"t": "weather_set", "kind": "clear", "seconds": 900, "wet": 0})
        t.clear()
        # no end of it, kept, and saved
        wipe()
        for i in range(ST.MOST + 60):
            lay(ST.POOL if i % 5 == 0 else ST.DROPS, t.at(random.uniform(-8, 8), random.uniform(-8, 8)), 20)
        c = kinds()
        check(len(st.items) <= ST.MOST and c[ST.POOL] == (ST.MOST + 60) // 5, "there is an end to it (%d, and the pools stay longest: %d)" % (len(st.items), c[ST.POOL]))
        was = {i: q.row() for i, q in st.items.items()}
        st.save()
        writer.flush()
        wipe()
        st.restore()
        now_ = {i: q.row() for i, q in st.items.items()}
        check(len(now_) == len(was) and sum(now_.get(i) == r for i, r in was.items()) > 0.98 * len(was), "saved with the world, and there again (%d of %d)" % (len(now_), len(was)))
        wipe()
        # nobody who is held, nor the Hollow's own
        n.body.hit("r_thigh", 16, "cut", None, m.rng, now=m.now(), face=0, u=0.5, v=0.5)
        put(n, t.at(2, 2))
        n.d["display"] = {"x": 1}
        held = n.d["display"]
        try:
            for _ in range(15):
                st.step(0.2)
        finally:
            n.d.pop("display", None)
        check(held and not st.items, "none of it from somebody who is held")
        n.body.full_heal()
        n.body.immortal = False
        calm(n)

    # ---- somebody comes by
    def trail(a, b, by, wet=True):
        d = math.dist(a, b)
        u = [(b[i] - a[i]) / d for i in range(3)]
        for i in range(int((d - 2.0) / 1.1)):
            lay(ST.DROPS, [a[j] + u[j] * (2.2 + i * 1.1) for j in range(3)], 6, age=(60 if wet else 800) - i * 2, by=by, r=1.1, a=math.atan2(-u[0], -u[2]))

    def acts(who, secs, till=lambda: False):
        out = []

        def each(i):
            c = m.brains[who.id].current if who.id in m.brains else None
            if c is not None and (not out or out[-1][1] is not c):
                out.append((c.name, c))
        for _ in range(int(secs * 4)):
            ticks(5, each)
            if till():
                break
        return out

    quiet()
    g = watchman()
    if g is not None:
        found, knelt, words, tried = 0, 0, [], 0
        for _ in range(4):
            wipe()
            a, b = spots(2, 9.0, away=9.0)
            v = next(q for q in grown(3) if q is not g)
            for q in (g, v):
                calm(q)
                q.body.immortal = True
            put(g, a, b)
            put(v, [b[0] + (b[0] - a[0]) * 0.25, b[1], b[2] + (b[2] - a[2]) * 0.25])
            trail(a, b, v.id)
            v.pos = [a[0] - (b[0] - a[0]) * 3.0, a[1], a[2] - (b[2] - a[2]) * 3.0]         # (they are long gone)
            stay(v, secs=300)
            i0, tried = len(X.msgs), tried + 1
            did = acts(g, 22.0, lambda: doing(g)[0] == "trace" and m.brains[g.id].current.phase == "end" and m.brains[g.id].current.t > 1.5)
            c = next((c for x, c in did if x == "trace"), None)
            if c is not None:
                knelt += c.read
                found += c.legs >= 2 and min(math.hypot(q.x - g.pos[0], q.z - g.pos[2]) for q in sorted(st.items.values(), key=lambda q: q.id)[-2:]) < 1.8
                words += said(i0, g.id)[:3]
            calm(v)
        check(knelt >= 2 and found >= 2, "a guard kneels by it, and goes after it to where it stops (%d and %d of %d; %s)" % (knelt, found, tried, words[:5]))
        # whose is this?
        for _ in range(5):
            wipe()
            a, b = spots(2, 4.0, away=8.0)
            calm(g)
            # (nothing on the player from the scenes before: whoever is wanted is taken in, not asked)
            p.bounty = 0.0
            for q_ in ("law_open", "law_done"):
                getattr(m, q_, {}).clear()
            for k_ in ("report", "pursue"):
                for x_ in list(g.mind.intents.of(k_)):
                    g.mind.intents.drop(x_)
            put(g, a, b)
            lay(ST.POOL, [a[0] + (b[0] - a[0]) * 0.7, a[1], a[2] + (b[2] - a[2]) * 0.7], 120, age=8)
            draw("machete", aim=False)
            put(p, b, a)
            i0 = len(X.msgs)
            see(g, p.id)
            acts(g, 14.0, lambda: any(w in WHOSE for w in said(i0, g.id)))
            away()
            if any(w in WHOSE for w in said(i0, g.id)):
                break                                       # (they may have greeted whoever it is first, or have been on their way to lunch)
        check(any(w in WHOSE for w in said(i0, g.id)), "somebody with a machete out beside fresh blood is asked whose it is (%s)" % said(i0, g.id)[:3])
        calm(g)
        stay(g, secs=99999)
    # a child, and the grown-up they tell
    kids = [q for q in m.active.values() if q.alive and 5 <= q.age < 12 and not q.d.get("species")]
    if kids:
        told, went, tried, worst_ = 0, 0, 0, []
        for _ in range(4):
            kid = random.choice(kids)
            wipe()
            quiet()
            a, b = spots(2, 4.0, away=6.0)
            o = grown(1)[0]
            for q in (kid, o):
                calm(q)
            put(kid, a, b)
            put(o, [a[0] - (b[0] - a[0]), a[1], a[2] - (b[2] - a[2])], a)
            m.brains[o.id].switch(A.Idle(dur=60.0), m)
            if lay(ST.POOL, b, 160, age=6) is None:
                continue
            for q in m.active.values():
                if q.age >= 14:
                    q.tr_next = m.now() + 60.0              # (none of the others look where they are going)
            tried, looks = tried + 1, lambda: any(doing(q)[0] == "trace" and q.age >= 18 and m.brains[q.id].current.sent for q in m.active.values())
            did = acts(kid, 20.0, looks)
            worst_ += [x for x, c in did if x == "scrub" or x == "trace" and c.will != "child"]
            told += any(x == "tellblood" for x, _ in did)
            t0 = m.now()
            while any(x == "tellblood" for x, _ in did) and m.now() - t0 < 12.0 and not looks():
                ticks(5)
            went += looks()
        check(tried and told >= 2 and went >= 2 and not worst_, "a child who comes upon it fetches somebody, and they go and look (%d and %d of %d; nothing else: %s)" % (told, went, tried, worst_ or "true"))
    # who they are
    will, folk = collections.defaultdict(collections.Counter), [q for q in people(12) if q.profession not in TR.READERS and q.age >= 18]
    for q in folk:
        tags, brave = dict(q.tags), q.stats.get("courage", 0.5)
        for name, tag, k in (("bold", "curious", 0.9), ("anxious", "anxious", 0.2)):
            q.tags = {tag: 1.0}
            q.stats["courage"] = k
            for _ in range(12):
                c = TR.Trace()
                c.kw, c.how, c.also, c.age, c.ml, c.much, c.sent = {}, None, [], 20.0, 120.0, 0.8, None
                will[name][c._will(q, m, m.now())] += 1
        q.tags, q.stats["courage"] = tags, brave
    n_ = sum(will["bold"].values())
    check(will["bold"]["follow"] > 0.5 * n_ and will["anxious"]["follow"] == 0 and will["anxious"]["shun"] > 0.5 * n_, "the bold go after it, the anxious want nothing to do with it (%s; %s)" % (dict(will["bold"]), dict(will["anxious"])))
    # on their own floor
    did_, left, tried, by = [], [], 0, set()
    for n in people(20):
        key = (n.d.get("home") or {}).get("key")
        at = (n.d.get("home") or {}).get("stand") or (n.d.get("home") or {}).get("bed")
        if not at or n.age < 14 or n.profession in ("guard", "soldier") or not s.townreg.by_key.get(key):
            continue
        wipe()
        calm(n)
        go(at)
        n = here(n)
        put(n, [at[0] + 0.5, float(at[1]), at[2] + 0.5])
        n.tags = dict(n.tags, neat=1.0)
        q = [lay(ST.DROPS, [at[0] + 0.5, float(at[1]), at[2] + 0.5], 6, age=100, r=0.6), lay(ST.POOL, [at[0] + 0.7, float(at[1]), at[2] + 0.4], 40, age=100)]
        if None in q:
            continue
        tried, i0 = tried + 1, len(X.msgs)
        acts(n, 30.0, lambda: not st.items)
        did_.append(len({x["id"] for _, x in since(i0, "scrub")}))          # (they, or somebody else of the house)
        left.append(len(st.items))
        if tried >= 3:
            break
    go(X.home)
    check(tried and sum(map(bool, did_)) >= max(1, tried - 1) and left.count(0) >= max(1, tried - 1), "blood on their own floor they go down on their knees for, until it is gone (%s of them at it; left: %s)" % (did_, left))
    wipe()


def sec_gone():
    """A guard, and somebody they cannot get at - or cannot find."""
    from sentient.ai import law as LAW
    from sentient.world import blocks as BK
    m = X.mgr
    g = watchman()
    with Terrace() as T:
        # up on something
        for k in range(3):
            T.block(0, k, 0, BK.PLANKS["oak"])
        v = grown(1)[0]
        for q in (g, v):
            calm(q)
            q.body.immortal = True
        put(g, T.at(0, -4), T.at(0, 0))
        put(v, T.at(0, 0, 3), T.at(0, -4))
        v.wallet = 100.0
        stay(v, g.id)                                   # (they don't jump)
        see(g, v.id)
        i0, t0 = len(X.msgs), m.now()
        LAW.answer(m, g, v.id, "theft", m.now())
        for _ in range(150):
            ticks(5)
            if doing(g)[0] != "brandish":
                break
        check(v.wallet < 100.0 and v.pos[1] > T.c[1] + 2 and g.pos[1] < T.c[1] + 1, "somebody up on something is told to come down, and settled with from below (%.0f s, %.0f coins; %s)" % (
            m.now() - t0, 100.0 - v.wallet, said(i0, g.id)[:3]))
        T.clear()
        m.brains[v.id].current.pinned = False
        calm(v)
        T.down(v)
        # they get away: one look round where they were, not a word more; and seen again, it goes on from there
        o = grown(1)[0]
        calm(g)
        calm(o)
        o.body.immortal = True
        o.wallet = 100.0
        put(g, T.at(0, -6), T.at(0, 0))
        put(o, T.at(0, 2), T.at(0, -6))
        stay(o, g.id)
        see(g, o.id)
        g.mind.intents.add("pursue", 1.0, m.now(), target=o.id, data={"crime": "assault", "pos": list(o.pos)})
        for q in g.mind.intents.of("report"):
            g.mind.intents.drop(q)
        m.brains[o.id].current.pinned = False
        calm(o)
        o.pos = [T.at(8, 8)[0], X.home[1], T.at(8, 8)[2]]       # (gone: down in the town again)
        stay(o)
        g.next_perceive = 0
        i0, was, turned, y0 = len(X.msgs), collections.Counter(), 0.0, None
        for i in range(500):
            ticks(1)
            was[doing(g)[0]] += 1
            it = next((x for x in g.mind.intents.of("pursue") if x.get("target") == o.id), None)
            if doing(g)[0] == "pursue" and math.hypot(g.vel[0], g.vel[2]) < 0.05:
                y0 = g.yaw if y0 is None else y0
                turned = max(turned, abs(math.atan2(math.sin(g.yaw - y0), math.cos(g.yaw - y0))))
            if it is not None and (it.get("data") or {}).get("cold") is not None:
                break
        arrests = sum("under arrest" in x for x in said(i0, g.id))
        check(it is not None and (it.get("data") or {}).get("cold") is not None and arrests == 0 and turned > 0.8,
              "a guard who comes to where somebody was last seen, and finds nobody, looks round and lets it be (%.0f s; turned %.1f; %d arrests of nobody; %s)" % (i / 20.0, turned, arrests, said(i0, g.id)[:3]))
        ticks(100)
        calm(g)
        i0 = len(X.msgs)
        put(g, T.at(0, -6), T.at(0, 0))
        put(o, T.at(0, 0), T.at(0, -6))
        stay(o, g.id)
        o.d.setdefault("aware", {})[g.id] = 1.0
        see(g, o.id)
        for i in range(300):
            ticks(1)
            if any("under arrest" in x for x in said(i0, g.id)):
                break
        check(any("under arrest" in x for x in said(i0, g.id)), "... and seen again, they are known again (%.1f s: %s)" % (i / 20.0, said(i0, g.id)[:3]))
        for q in (g, v, o):
            q.body.immortal = q is g
            if m.brains.get(q.id) and m.brains[q.id].current:
                m.brains[q.id].current.pinned = False
        # and so are you: whoever ran from it once is not let off with words the second time
        p = X.p
        was, p.wallet, p.bounty, p.weapon_drawn = (p.wallet, p.bounty), 100.0, 25.0, False
        calm(g)
        for x in list(g.mind.intents.of("pursue")):
            g.mind.intents.drop(x)
        T.down(v), T.down(o)
        put(g, T.at(0, -6), T.at(0, 0))
        put(p, T.at(0, 0), T.at(0, -6))
        g.mind.intents.add("pursue", 0.9, m.now(), target=p.id, data={"crime": "theft", "pos": [round(q) for q in p.pos], "ran": 1, "cold": m.now()})
        see(g, p.id)
        i0 = len(X.msgs)
        for i in range(500):
            ticks(1)
            if p.wallet < 100.0:
                break
        check(any("under arrest" in x for x in said(i0, g.id)) and p.wallet == 75.0 and p.bounty < 1.0,
              "... and so are you: it is settled this time (%.1f s, %.0f coins; %s)" % (i / 20.0, 100.0 - p.wallet, said(i0, g.id)[:4]))
        ticks(100)
        (p.wallet, p.bounty) = was
        put(p, T.at(7, 7))
        # told of something by somebody: to where it was
        calm(g)
        for x in list(g.mind.intents.of("pursue")):
            g.mind.intents.drop(x)
        put(g, T.at(-7, -7), T.at(0, 0))
        far = T.at(5, 5)
        (g.d.get("lkp") or {}).pop(v.id, None)
        v.pos = list(X.home)
        g.mind.intents.add("pursue", 1.0, m.now(), target=v.id, data={"crime": "robbery", "pos": [round(q) for q in far]})
        near = 99.0
        for i in range(400):
            ticks(1)
            near = min(near, math.hypot(g.pos[0] - far[0], g.pos[2] - far[2]))
            if near < 3.0 and doing(g)[0] != "pursue":
                break
        check(near < 3.0, "a guard who is only told of it goes to where it was (%.1f m off it at the nearest)" % near)
        for x in list(g.mind.intents.of("pursue")):
            g.mind.intents.drop(x)
        calm(g)
        g.pos = list(X.home)


def sec_names():
    """What the server calls things, the browser can draw."""
    names = set(X.poses)

    def lits(a):
        if isinstance(a, ast.IfExp):
            return lits(a.body) | lits(a.orelse)
        return {x.value for x in (ast.walk(a) if isinstance(a, ast.Call) else [a]) if isinstance(x, ast.Constant) and isinstance(x.value, str)}
    for fn in ("gunpoint", "handling", "law", "melee", "society", "aftermath", "spoils", "outofreach"):
        with open(os.path.join(ROOT, "sentient", "ai", fn + ".py"), encoding="utf-8") as f:
            tree = ast.parse(f.read())
        for c in ast.walk(tree):
            if isinstance(c, ast.Call) and getattr(c.func, "attr", getattr(c.func, "id", "")) in ("overlay", "show", "_pose") and len(c.args) > 1:
                names |= lits(c.args[1])
    from sentient.ai import aftermath as AF
    from sentient.ai import handling as HD
    names |= set(AF.SECS) | {"holdout", "beheld"}
    node = shutil.which("node")
    if node is None:
        print("     (no Node.js: the browser's names not looked at)")
        return
    from test_hollow_people import copy_modules
    tmp = tempfile.mkdtemp(prefix="weapon_names_")
    try:
        copy_modules(tmp)
        with open(os.path.join(tmp, "names.mjs"), "w", encoding="utf-8") as f:
            f.write("""const P = await import('./weapons/poses.mjs'), H = await import('./weapons/handling.mjs'), L = await import('./weapons/holds.mjs');
const o = { poses: P.WEAPON_POSES, acts: {}, carries: L.CARRIES }; for (const k of Object.keys(L.CARRIES)) o.acts[k] = H.actsOf(k); console.log(JSON.stringify(o));""")
        r = subprocess.run([node, os.path.join(tmp, "names.mjs")], capture_output=True, text=True, timeout=60)
        if not check(r.returncode == 0, "the browser's lists of poses, acts and carries (%s)" % r.stderr[-300:]):
            return
        c = json.loads(r.stdout)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    missing = sorted(names - set(c["poses"]))
    check(not missing, "every pose the server names exists in the browser (%d named, %d drawn; missing: %s)" % (len(names), len(c["poses"]), missing))
    kinds = {"smg": "pistol2", "rifle": "long", "sniper": "long", "shotgun": "long", "blunderbuss": "long", "railgun": "long", "plasma": "long", "minigun": "heavy",
             "projector": "heavy", "pistol": "pistol", "revolver": "pistol", "raygun": "pistol", "shockstick": "prod", "baton": "club", "mace": "club", "machete": "chop"}
    bad = []
    for arch, ks in HD.KIND.items():
        kd = kinds.get(arch, arch)
        for a in HD.ACTS.get(ks, ()):
            for one in ([kd, "great"] if arch == "sword" else [kd]):
                if one in c["acts"] and a not in c["acts"][one]:
                    bad.append("%s: %s" % (one, a))
    for arch, a in [x for x in X.acts if x]:
        if a not in c["acts"].get(kinds.get(arch, arch), c["acts"]["club"]):
            bad.append("%s: %s (sent)" % (arch, a))
    check(not bad, "every act they do with a weapon is one it can be drawn doing (%s)" % (sorted(set(bad))[:8] or "%d seen" % len(X.acts)))
    wrong = [x for x in X.carries if x[0] and any(y not in c["carries"].get(kinds.get(x[0], x[0]), []) + ["duel", "cant"] for y in str(x[1]).split("/"))]
    check(not wrong, "and every way they carry one (%s)" % (wrong[:6] or "%d seen" % len(X.carries)))


SECTIONS = [("a weapon held on them", "held", sec_held), ("told what to do", "orders", sec_orders), ("a child", "child", sec_child), ("a shot past them", "past", sec_past),
            ("at arm's length", "arms", sec_arms), ("the other one is down", "cold", sec_cold), ("how far it goes", "far", sec_far),
            ("where it was aimed", "aimed", sec_aimed), ("nobody to fight", "hands", sec_hands), ("the law", "law", sec_law), ("somebody is hurt", "hurt", sec_hurt),
            ("what a blow does inside", "inside", sec_inside),
            ("what lies on the ground", "spoils", sec_spoils), ("something in between", "barred", sec_barred),
            ("one runs, one runs after them", "chased", sec_chased), ("animals", "beasts", sec_beasts), ("blood on the ground", "blood", sec_blood),
            ("out of a guard's reach", "gone", sec_gone), ("names", "names", sec_names)]


def main():
    from sentient.core import errors
    from sentient.persist import writer
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only = next((a[7:].split(",") for a in sys.argv[1:] if a.startswith("--only=")), None)
    seed = int(args[0]) if args else 20268
    random.seed(seed)
    errors.reset()
    t0 = time.time()
    try:
        world(seed)
        X.mgr.rng.seed(seed)
        n = [q for q in X.mgr.active.values() if q.adult() and not q.d.get("species")]
        check(len(n) >= 9, "a town with people about (%d grown, of %d)" % (len(n), len(X.mgr.active)))
        for name, key, fn in SECTIONS:
            if only and key not in only:
                continue
            t1 = time.time()
            print("-- " + name, flush=True)
            try:
                quiet()
                fn()
            except Exception:
                traceback.print_exc()
                check(False, "%s: the checks ran to the end" % name)
            away()
            print("     %.0f s" % (time.time() - t1), flush=True)
        check(not X.armed_kids, "in all that time no child had a weapon drawn (%s)" % sorted(X.armed_kids))
        check(not X.helping_kids, "nor had to see to anybody's wounds (%s)" % sorted(X.helping_kids))
        check(not X.errors, "nothing they did failed (%s)" % X.errors[:3])
        check(not errors.counts(), "no error in the game loop (%s)" % (errors.counts(),))
    finally:
        try:
            if X.app is not None:
                X.app.unload()
        except Exception:
            traceback.print_exc()
        writer.flush()
        shutil.rmtree(getattr(X, "data", ""), ignore_errors=True)
    print("%s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    for f in FAILS:
        print("  FAILED: " + f)
    return 1 if FAILS else 0


if __name__ == "__main__":                 # (required: the world's process pools import this file again)
    import multiprocessing
    multiprocessing.freeze_support()
    sys.exit(main())
