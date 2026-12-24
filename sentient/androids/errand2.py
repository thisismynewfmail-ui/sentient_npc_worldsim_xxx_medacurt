"""What the twelve of the great works (catalog.WORKS_ONLY) do when they are anywhere else: let go, taken home, sent out.

In the house they have posts and pleasures (plant/staff2.py).  Out here nobody is on a hook, and what they were made for has to be done to people who can walk
away from it - so most of it turns into something one could nearly be grateful for.  The stoker warms people.  The looker finds what is wrong with them.  The
scribe takes down what they said, and it is the first time anybody has.
"""
import math
import random

from ..ai import nav
from ..life import anatomy as AN
from .errand import WORDS, did, flag, hand_over, job, last, many, outdoors, people, runs, way

SMALL = ("scrap_metal", "nails", "gear", "wire", "spring", "bone", "iron_nugget")          # what is worth stooping for


def _somebody(n, ctx, r, every=420.0, kids=None, test=None, key=""):
    """The nearest who has not had it lately: (how near, who)."""
    now = ctx.now()
    for d, o in people(ctx, n.pos, r, kids=kids or (lambda o: o.age > 13)):
        if o.id in ctx.s.player.party or getattr(o, "combat", None) or ctx.engaged.get(o.id, 0) > now or now - last(n, key + o.id) < every:
            continue
        if test is None or test(o):
            return d, o
    return None


def _temper(o, k):
    return ((o.phen or {}).get("temper") or {}).get(k, 0.5)


def _to(c, o, near=2.0, secs=14.0, key=""):
    """Up to them; the day it did."""
    did(c.n, key + o.id, c.ctx.now())
    return (yield from c.up_to(o.id, near, secs))


def _at(c, o, secs, anim="idle", pose=None):
    """Standing before somebody, at it."""
    n, t = c.n, 0.0
    while t < secs and o.id in c.ctx.active:
        n.vel[0] = n.vel[2] = 0.0
        n.anim, n.pose = anim, pose
        c.face(o.pos)
        n.look, n.look_t = ("ent", o.id), c.ctx.now()
        t += c.dt
        yield
    n.pose = None


def _left(c, o, mood, much, why, like=0.0, tags=("android",)):
    now = c.ctx.now()
    o.mind.feel(mood, much, c.n.id, why, None, now)
    if like:
        o.mind.adjust(c.n.id, like=like, familiarity=0.04)
    if random.random() < 0.5:
        o.mind.remember(now, "kindness" if like >= 0 else "odd", why, c.n.id, [round(q) for q in o.pos], 0.3, 0.2 if like >= 0 else -0.2, tags=list(tags))
    c.did += 1


def _player(c, near=2.6):
    return (yield from c.to_owner(near))


def _found(n, ctx, r, much, **kw):
    q = _somebody(n, ctx, r, **kw)
    return None if q is None else (much, {"who": q[1].id})


# ====================================================================== the overseer
@job("overseer", "seeing that it is done", (("report", "What have you noted down?", "now"),))
def _f_overseer(n, ctx, c, r, now):
    return _found(n, ctx, 13.0, 0.6, test=lambda o: o.anim in ("work", "farm", "build", "write", "pour", "sweep", "swing"))


@runs("overseer")
def _r_overseer(c, tg):
    """Over somebody's shoulder.  It writes something down, and does not say what."""
    o = c.ctx.active.get(tg["who"])
    if o is None or not (yield from _to(c, o, 2.6)):
        return
    yield from _at(c, o, random.uniform(2.0, 3.4), "examine")
    c.say("e_overseer", 0.8)
    yield from _at(c, o, random.uniform(1.6, 2.6), "write")
    L = c.n.__dict__.setdefault("_noted", [])
    L.append((o.d["first"], (o.d.get("job") or "nothing in particular").replace("_", " "), random.choice("ABBCCD")))
    del L[:-12]
    o.mind.needs["purpose"] = min(1.0, o.mind.needs.get("purpose", 0.6) + 0.06)
    _left(c, o, "fear", 0.12, "something with seven eyes stood behind me while I worked, and wrote down a letter", -0.01)


@runs("overseer", "report")
def _say_overseer(c, tg):
    L = c.n.__dict__.get("_noted") or []
    yield from _player(c)
    if not L:
        return c.say("e_overseer_none", 1.0)
    nm, jb, g = L[-1]
    c.say("e_overseer_note", 1.0, who=nm, job=jb, n=g)
    yield from c.act("write", 2.4)


# ====================================================================== the stoker
@job("stoker", "keeping people warm", (("warm", "Warm me up"),))
def _f_stoker(n, ctx, c, r, now):
    return _found(n, ctx, 15.0, 0.75, every=260.0, test=lambda o: o.body.temp < 36.2 or o.body.wet > 0.4) or (_found(n, ctx, 10.0, 0.35) if ctx.s.clock.daylight() < 0.3 else None)


@runs("stoker")
def _r_stoker(c, tg):
    """The door open, and somebody in front of it who was cold."""
    o = c.ctx.active.get(tg["who"])
    if o is None or not (yield from _to(c, o, 2.0)):
        return
    c.say("e_stoker", 0.8)
    yield from _at(c, o, 1.5, "swing")
    t = 0.0
    while t < 7.0 and o.id in c.ctx.active and math.dist(o.pos, c.n.pos) < 4.0:
        o.body.temp += (37.0 - o.body.temp) * min(1.0, c.dt * 0.25)
        t += c.dt
        c.n.anim = "work"
        c.face(o.pos)
        c.n.vel[0] = c.n.vel[2] = 0.0
        yield
    _left(c, o, "contentment", 0.25, "it opened its own front so that I could get warm. I did not look at what was burning", 0.05)


@runs("stoker", "warm")
def _warm(c, tg):
    p = c.ctx.s.player
    if not (yield from _player(c, 2.0)):
        return
    yield from c.act("swing", 1.5, at=p.pos)
    c.say("e_stoker", 0.9)
    t = 0.0
    while t < 9.0 and math.dist(p.pos, c.n.pos) < 4.5:
        p.body.temp += (37.0 - p.body.temp) * min(1.0, c.dt * 0.3)
        p.body.wet = max(0.0, p.body.wet - c.dt * 0.06)
        t += c.dt
        c.n.anim = "work"
        c.face(p.pos)
        c.n.vel[0] = c.n.vel[2] = 0.0
        yield
    c.did += 1


# ====================================================================== the gibbon
@job("gibbon", "going about overhead", (("up", "What can you see from up there?", "now"),))
def _f_gibbon(n, ctx, c, r, now):
    return _found(n, ctx, 14.0, 0.45, kids=lambda o: o.age > 5)


@runs("gibbon")
def _r_gibbon(c, tg):
    """Down beside somebody, the other way up, to see whether they are any different like that."""
    o = c.ctx.active.get(tg["who"])
    if o is None or not (yield from _to(c, o, 2.2)):
        return
    yield from _at(c, o, 1.6, "examine")
    c.say("e_gibbon", 0.9)
    yield from _at(c, o, random.uniform(2.4, 3.6), "talk")
    if _temper(o, "openness") > 0.45:
        o.mind.needs["fun"] = min(1.0, o.mind.needs.get("fun", 0.6) + 0.12)
        _left(c, o, "joy", 0.2, "it hung down out of nowhere and said good day to me upside down", 0.04)
    else:
        _left(c, o, "fear", 0.25, "a face came down out of the ceiling the wrong way up, and it knew my name", -0.03)


@runs("gibbon", "up")
def _up(c, tg):
    n, ctx = c.n, c.ctx
    L = [(d, o) for d, o in people(ctx, n.pos, 60.0) if d > 8.0]
    yield from c.act("look_around", 2.6)
    if not L:
        return c.say("e_gibbon_none", 1.0)
    d, o = L[0]
    c.say("e_gibbon_sees", 1.0, who=o.d["first"], way=way(n.pos, o.pos), n=int(round(d / 5.0) * 5))
    yield from _at(c, ctx.active.get(ctx.s.player.id) or o, 1.6, "wave")


# ====================================================================== the shears
@job("shears", "trimming what sticks out", (("trim", "Just a little off the top"),))
def _f_shears(n, ctx, c, r, now):
    return _found(n, ctx, 11.0, 0.5, kids=lambda o: o.age > 16)


@runs("shears")
def _r_shears(c, tg):
    """There is always a thread somewhere."""
    o = c.ctx.active.get(tg["who"])
    if o is None or not (yield from _to(c, o, 1.8)):
        return
    yield from _at(c, o, 1.4, "examine")
    c.say("e_shears", 0.9)
    for _ in range(random.randint(2, 4)):
        c.fx("snip", (o.pos[0], o.pos[1] + 1.4, o.pos[2]), k=0.5)
        yield from _at(c, o, 0.7, "jab")
    o.d["neat"] = 1
    _left(c, o, "pride" if random.random() < 0.6 else "fear", 0.2, "it held me still with two small hands and took off everything that was not quite straight", 0.02)


@runs("shears", "trim")
def _trim(c, tg):
    p = c.ctx.s.player
    if not (yield from _player(c, 1.9)):
        return
    yield from c.act("examine", 1.6, at=p.pos)
    for _ in range(4):
        c.fx("snip", (p.pos[0], p.pos[1] + 1.5, p.pos[2]), k=0.6)
        yield from c.act("jab", 0.7, at=p.pos)
    c.say("e_shears_done", 1.0)
    c.did += 1


# ====================================================================== the hod
@job("hod", "carrying what is too much for people", (("fold", "Let me have a look in there", "now"),))
def _f_hod(n, ctx, c, r, now):
    return _found(n, ctx, 14.0, 0.55, test=lambda o: o.body.energy < 0.55)


@runs("hod")
def _r_hod(c, tg):
    o = c.ctx.active.get(tg["who"])
    if o is None or not (yield from _to(c, o, 2.4)):
        return
    c.say("e_hod", 0.9)
    yield from _at(c, o, 1.2, "pickup")
    yield from _at(c, o, 1.6, "examine")
    t0 = c.t
    while c.t - t0 < 16.0 and o.id in c.ctx.active:              # (it goes along with them for a bit, and has the heavy end)
        if math.dist(o.pos, c.n.pos) > 3.0:
            if not (yield from c.up_to(o.id, 2.6, 5.0)):
                break
        o.body.energy = min(1.0, o.body.energy + c.dt * 0.006)
        c.n.anim = "idle"
        c.n.vel[0] = c.n.vel[2] = 0.0
        yield
    yield from _at(c, o, 1.4, "wave")
    _left(c, o, "gratitude", 0.25, "it took what I was carrying, all the way, and one of the hands in the basket waved when it left", 0.05)


@runs("hod", "fold")
def _look_in(c, tg):
    yield from _player(c)
    c.say("e_hod_basket", 1.0)
    yield from c.act("wave", 3.0)


# ====================================================================== the looker
SEES = {"heart": "a heart that is not keeping time", "brain": "something loose behind the eyes", "knock": "a knock to the head that has not gone down", "jaw": "a jaw that is broken", "lungs": "air where there should be none", "throat": "a throat that is nearly shut",
        "spine": "a back that has been through something", "liver": "a liver that is tired of you", "gut": "a belly with a hole in it", "bleeding": "blood, on the inside, where it is no use", "eyes": "an eye that is going"}


@job("looker", "looking at people very closely", (("look", "Is anything wrong with me?"),))
def _f_looker(n, ctx, c, r, now):
    return _found(n, ctx, 12.0, 0.8, every=300.0, test=lambda o: AN.worst(o.body) or o.body.health() < 0.8) or _found(n, ctx, 9.0, 0.4)


def _finds(body):
    k = AN.worst(body)
    return SEES.get(k) if k else "something that wants a bandage" if body.health() < 0.8 else None


@runs("looker")
def _r_looker(c, tg):
    """It finds it.  It says so, too, which is more than it ever did in there."""
    o = c.ctx.active.get(tg["who"])
    if o is None or not (yield from _to(c, o, 1.9)):
        return
    yield from _at(c, o, random.uniform(3.0, 4.6), "examine")
    f = _finds(o.body)
    if f:
        c.say("e_looker_finds", 1.0, what=f, who=o.d["first"])
        _left(c, o, "anxiety", 0.35, "it looked into me for a while and told me what is wrong: %s" % f, 0.04)
    else:
        c.say("e_looker", 0.8)
        _left(c, o, "fear", 0.15, "it came up very close and looked into my eye, and nodded, and went away", 0.0)


@runs("looker", "look")
def _look_at(c, tg):
    p = c.ctx.s.player
    if not (yield from _player(c, 1.9)):
        return
    yield from c.act("examine", 4.0, at=p.pos)
    f = _finds(p.body)
    c.say("e_looker_finds" if f else "e_looker_well", 1.0, what=f or "", who="you")
    c.did += 1


# ====================================================================== the scribe
@job("scribe", "taking down what is said", (("read", "Read me something"), ("mine", "Take this down"),))
def _f_scribe(n, ctx, c, r, now):
    return _found(n, ctx, 13.0, 0.7, every=200.0, test=lambda o: bool(o.speech)) or _found(n, ctx, 9.0, 0.3)


@runs("scribe")
def _r_scribe(c, tg):
    o = c.ctx.active.get(tg["who"])
    said = o.speech if o is not None else None
    if o is None or not (yield from _to(c, o, 2.4)):
        return
    if not said:
        c.say("e_scribe", 0.9)
        yield from _at(c, o, 3.0, "examine")
        said = o.speech if o.id in c.ctx.active else None
    yield from _at(c, o, random.uniform(3.0, 4.4), "write")
    if said:
        L = c.n.__dict__.setdefault("_words", [])
        L.append((o.d["first"], str(said)[:150]))
        del L[:-20]
        c.say("e_scribe_got", 0.7, who=o.d["first"])
        o.mind.needs["social"] = min(1.0, o.mind.needs.get("social", 0.6) + 0.1)
        _left(c, o, "pride", 0.2, "it wrote down what I said, word for word, as if it had been something", 0.05)


@runs("scribe", "read")
def _read(c, tg):
    yield from _player(c)
    L = c.n.__dict__.get("_words") or []
    if not L:
        return c.say("e_scribe_none", 1.0)
    who, t = random.choice(L)
    yield from c.act("read", 1.8)
    c.ctx.say(c.n, "'%s' That was %s." % (t.strip().rstrip("'"), who))
    yield from c.act("read", 3.0)
    c.did += 1


@runs("scribe", "mine")
def _mine(c, tg):
    yield from _player(c)
    c.say("e_scribe", 1.0)
    p = c.ctx.s.player
    yield from c.act("write", 4.0, at=p.pos)
    t = next((q[1] for q in reversed(c.n.d.get("chat_log") or []) if q[0] in ("you", "player")), "...")
    c.n.__dict__.setdefault("_words", []).append((getattr(p, "name", None) or "you", str(t)[:150]))
    c.did += 1


# ====================================================================== the mastiff
@job("mastiff", "keeping an eye on who runs", (("guard", "Watch the place"),))
def _f_mastiff(n, ctx, c, r, now):
    for o in ctx.active.values():
        if o.alive and getattr(o, "combat", None) and o.id != n.id and math.dist(o.pos, n.pos) < 18.0 and now - last(n, "b" + o.id) > 40.0:
            return 0.95, {"who": o.id, "bark": 1}
    return _found(n, ctx, 11.0, 0.45, key="s", kids=lambda o: o.age > 5)


@runs("mastiff")
def _r_mastiff(c, tg):
    """Whoever is at somebody's throat gets it to look at instead.  Everybody else is sniffed."""
    ctx, n = c.ctx, c.n
    o = ctx.active.get(tg["who"])
    if o is None:
        return
    if tg.get("bark"):
        did(n, "b" + o.id, ctx.now())
        if not (yield from c.up_to(o.id, 2.4, 9.0, run=True)):
            return
        for _ in range(4):
            c.fx("bark", (n.pos[0], n.pos[1] + 0.7, n.pos[2]), k=0.8)
            yield from _at(c, o, 0.45, "jab")
        o.mind.feel("fear", 0.6, n.id, "it came at me with a magnet for a mouth and four arms under it", None, ctx.now())
        c.did += 1
        return
    if not (yield from _to(c, o, 1.7, key="s")):
        return
    yield from _at(c, o, random.uniform(2.0, 3.2), "examine")
    c.say("e_mastiff", 0.5)
    if _temper(o, "neuroticism") > 0.6:
        c.fx("growl", (n.pos[0], n.pos[1] + 0.6, n.pos[2]), k=0.4)
        _left(c, o, "fear", 0.3, "it smelled all the way round me and could not make up its mind", -0.02)
    else:
        _left(c, o, "joy", 0.2, "it wags. It is a yard of chain, and it wags", 0.05)


@runs("mastiff", "guard")
def _watch(c, tg):
    n, ctx = c.n, c.ctx
    p = ctx.s.player
    a0 = list(n.pos)
    for _ in range(5):
        a, d = random.uniform(0, math.tau), random.uniform(3.0, 8.0)
        g = nav.nearest_standable(ctx.world, int(a0[0] + math.sin(a) * d), int(a0[1] + 0.05), int(a0[2] + math.cos(a) * d), 2)
        if g is not None:
            yield from c.walk(g, near=1.0)
        yield from c.act("look_around", random.uniform(1.0, 2.0))
        foe = next((e for e in ctx.active.values() if e.alive and getattr(e, "combat", None) and math.dist(e.pos, n.pos) < 16.0 and e.id not in p.party), None)
        if foe is not None:
            c.fx("bark", (n.pos[0], n.pos[1] + 0.7, n.pos[2]), k=1.0)
            yield from _r_mastiff(c, {"who": foe.id, "bark": 1})
    c.say("e_mastiff_done", 1.0)
    c.did += 1


# ====================================================================== the kapellmeister
@job("maestro", "giving a concert", (("play", "Play something"),))
def _f_maestro(n, ctx, c, r, now):
    if now - last(n, "sung") < 150.0:
        return None
    k = len(people(ctx, n.pos, 14.0))
    return (min(0.8, 0.3 + 0.12 * k), {}) if k >= 2 else None


@runs("maestro")
@runs("maestro", "play")
def _r_maestro(c, tg):
    """Eleven pipes, and whoever is in them.  People stop; it is not every day."""
    n, ctx, now = c.n, c.ctx, c.ctx.now()
    did(n, "sung", now)
    c.say("e_maestro", 0.9)
    yield from c.act("wave", 1.2)
    key = random.choice((0, 2, 4, 5))
    for k in range(6):
        c.fx("pipes", (n.pos[0], n.pos[1] + 1.4, n.pos[2]), n=(key + (0, 3, 4, 0, 5, 0)[k]) % 8, k=0.7)
        yield from c.act("cheer", 1.5)
        for d, o in people(ctx, n.pos, 12.0, kids=lambda o: o.age > 4):
            o.mind.needs["fun"] = min(1.0, o.mind.needs.get("fun", 0.6) + 0.03)
            o.look, o.look_t = ("ent", n.id), ctx.now()
    yield from c.act("bow", 1.8)
    for d, o in people(ctx, n.pos, 12.0, kids=lambda o: o.age > 4)[:5]:
        _left(c, o, "surprise" if _temper(o, "openness") > 0.4 else "sadness", 0.3, "it played for nobody in particular, on people, and I stood there till it was over", 0.05)


# ====================================================================== the gleaner
@job("gleaner", "picking up what others drop", (("find", "What have you found?", "now"),))
def _f_gleaner(n, ctx, c, r, now):
    for e in ctx.s.entities.items.values():
        if e.item.get("k") in SMALL and e.owner in (None, n.id) and e.age > 20.0 and math.dist(e.pos, n.pos) < 12.0 and now - last(n, e.id) > 60.0:
            return 0.8, {"p": list(e.pos), "it": e.id}
    return (0.3, {"p": None}) if now - last(n, "rake") > 45.0 else None


@runs("gleaner")
def _r_gleaner(c, tg):
    n, ctx = c.n, c.ctx
    did(n, tg.get("it") or "rake", ctx.now())
    for _ in range(1 if tg.get("it") else random.randint(2, 4)):
        at = tg.get("p") or [n.pos[0] + random.uniform(-6, 6), n.pos[1], n.pos[2] + random.uniform(-6, 6)]
        g = nav.nearest_standable(ctx.world, int(at[0]), int(at[1] + 0.05), int(at[2]), 1)
        if g is not None:
            yield from c.walk(g, near=0.8)
        yield from c.act("pickup", random.uniform(0.8, 1.2))
    if tg.get("it"):
        E = ctx.s.entities.items
        e = E.get(tg["it"])
        if e is not None and e.owner in (None, n.id) and math.dist(e.pos, n.pos) < 3.0 and n.inv.add(dict(e.item)) is None:
            ctx.s.entities.remove(tg["it"])
    elif random.random() < 0.35:
        n.inv.add({"k": "scrap_metal", "n": 1})
    c.say("e_gleaner", 0.4)
    c.did += 1


@runs("gleaner", "find")
def _tin(c, tg):
    if not (yield from _player(c, 1.6)):
        return
    got = hand_over(c.n, c.ctx, keep=lambda it: it["k"] not in SMALL)
    yield from c.act("wave", 1.4)
    c.say("e_gleaner_gives" if got else "e_gleaner_none", 1.0, what=many(got[:4]).lower() if got else "")


# ====================================================================== the milliner
@job("milliner", "trying people on", (("face", "Who are you today?", "now"), ("suit", "Does this suit me?", "now")))
def _f_milliner(n, ctx, c, r, now):
    return _found(n, ctx, 12.0, 0.5, kids=lambda o: o.age > 16)


@runs("milliner")
def _r_milliner(c, tg):
    """She tries it on first; then she tells you what is the matter with yours."""
    o = c.ctx.active.get(tg["who"])
    if o is None or not (yield from _to(c, o, 2.2)):
        return
    yield from _at(c, o, 1.1, "reach_up")
    flag(c.n, "fc", random.randint(1, 6))
    yield from _at(c, o, 1.8, "examine")
    c.say("e_milliner", 0.9)
    yield from _at(c, o, 2.2, "reach")
    if _temper(o, "extraversion") > 0.5:
        _left(c, o, "pride", 0.25, "she held six other faces up to mine, and put them all away again", 0.05)
    else:
        _left(c, o, "fear", 0.2, "she had somebody else's face on, and she was looking at mine", -0.02)


@runs("milliner", "face")
@runs("milliner", "suit")
def _today(c, tg):
    yield from _player(c)
    if c.fn == "face":
        yield from c.act("reach_up", 1.1)
        flag(c.n, "fc", 1 + (int(c.n.__dict__.get("_sp", {}).get("fc") or 0)) % 6)
        yield from c.act("bow", 1.4)
        return c.say("e_milliner_today", 1.0)
    yield from c.act("examine", 2.4)
    c.say("e_milliner_suits", 1.0)


# ====================================================================== the drayman
@job("drayman", "going round with the cart", (("horn", "Sound the horn", "now"), ("load", "What have you got on there?", "now")))
def _f_drayman(n, ctx, c, r, now):
    if now - last(n, "round") < 110.0 or not outdoors(ctx, list(n.pos)):
        return None
    return 0.5, {}


@runs("drayman")
def _r_drayman(c, tg):
    """The horn, at the corner, as it always was; and whoever comes out gets something off the back."""
    n, ctx, now = c.n, c.ctx, c.ctx.now()
    did(n, "round", now)
    c.fx("horn", (n.pos[0], n.pos[1] + 1.5, n.pos[2]), k=0.8)
    yield from c.act("cheer", 1.6)
    c.say("e_drayman", 0.8)
    for d, o in people(ctx, n.pos, 14.0)[:4]:
        o.look, o.look_t = ("ent", n.id), ctx.now()
    q = _somebody(n, ctx, 12.0, key="d")
    if q is None:
        return
    o = q[1]
    if not (yield from _to(c, o, 2.6, key="d")):
        return
    yield from _at(c, o, 1.6, "offer")
    o.inv.add({"k": random.choice(("scrap_metal", "scrap_metal", "wire", "gear")), "n": 1})
    yield from _at(c, o, 2.0, "write")
    _left(c, o, "joy", 0.2, "a cart with a crane for a back stopped for me, and wrote me down, and gave me a gear", 0.04)


@runs("drayman", "horn")
@runs("drayman", "load")
def _horn(c, tg):
    n = c.n
    yield from _player(c, 3.0)
    if c.fn == "horn":
        c.fx("horn", (n.pos[0], n.pos[1] + 1.5, n.pos[2]), k=1.0)
        yield from c.act("cheer", 1.8)
        for d, o in people(c.ctx, n.pos, 24.0):
            o.look, o.look_t = ("ent", c.ctx.s.player.id if random.random() < 0.3 else n.id), c.ctx.now()
        return
    c.say("e_drayman_load", 1.0)
    yield from c.act("write", 2.0)


# what they may be asked for in so many words
WORDS.update({
    "overseer": ((r"\b(report|noted|notes?|written)\b", "report"),), "stoker": ((r"\b(warm|cold|freezing|fire)\b", "warm"),), "gibbon": ((r"\b(see|anybody|anyone|look out)\b", "up"),),
    "shears": ((r"\b(trim|cut|hair|snip)\b", "trim"),), "hod": ((r"\b(basket|look in)\b", "fold"),), "looker": ((r"\b(wrong|ill|sick|hurt|look at me|examine)\b", "look"),),
    "scribe": ((r"\b(read|what did)\b", "read"), (r"\b(write|take .* down|note)\b", "mine")), "mastiff": ((r"\b(guard|watch|stay)\b", "guard"),), "maestro": ((r"\b(play|music|sing|song|concert)\b", "play"),),
    "gleaner": ((r"\b(found|find|got|tin)\b", "find"),), "milliner": ((r"\b(suits?|wear|how do i look)\b", "suit"), (r"\b(who are you|face)\b", "face")), "drayman": ((r"\b(horn|honk|blow)\b", "horn"), (r"\b(cart|load|got|carrying)\b", "load")),
})
__all__ = ["SEES"]
