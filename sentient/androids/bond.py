"""Whose it is, and what it makes of that.

One that has been taken is whoever took it's: it does not run from them, it does not strike them, it does not slip off home in the night.
It goes where it is told and does what it is given.  What it makes of it is another matter, and that is all its own:

    {"to": whose, "how": bought | made | found | won (talked round) | stolen, "from": whose it was, "fromw": the place, in words, "t": since,
     "sore": 0..1 how raw it still is, "used": 0..1 how used to it, "life": -1..1 what it had there}          (in the record: android["bond"])

  take     how sore it starts: what it had (station.py: a library is a loss, a vending machine a rescue), who it was fond of there, how it
           was got, who it is
  live     what the days do with that: a charge, a polish, a word of thanks, work it can be proud of; a boot, a limb gone, work that
           shames it.  It comes round, or it goes hard, or it simply stops counting the days - and says so, once
  grudge   how far it is doing a thing against its will, and in what way: homesick, ashamed, frightened, sulking, gone cold.  duty.Chore
           wears that: slower, a look at the door in the middle of it, a word under its breath; better work with somebody watching, or worse
  instead  running from its owner, going for them, breaking out: what it does instead of that (brain.switch and candidates ask)
  heard    "go home, then", "you're mine", "I'm sorry I took you", "do you hate me?"

Nobody else's android is touched by any of this: a town's, a shop's, a stray are still free to run from the player (and do).
"""
import math
import random

from ..ai import actions as A
from ..core.rng import clamp
from . import catalog as K
from . import lines as X
from . import machines as MC
from . import persona as AP
from . import station as ST
from .errand_lines import NOTE as ERRNOTE

DAY = 1200.0
RUN = ("flee", "give_ground", "keep_off", "hide", "hollow_flee")
BREAK = ("escape", "break_out", "call_for_help", "plead", "cower")
# getting somebody out of something: a Display Stand's field, one of the Hollow's devices, a machine with a head in it, a locked room - or
# going up to whoever put them there about it.  One that belongs to somebody may have its own opinion of it, and knows better
FREES = ("free_field", "hollow_free", "kin_free", "android_release", "intercede")
AWAY = ("wander", "visit", "outing", "travel", "journey", "go_to")


def mine(n):
    """Whose it is, if that is somebody who gives it its orders themselves: the player."""
    b = n.ad.get("bond")
    return b if b and b.get("to") == n.ad.get("own") else None


def kept(n, mgr):
    return n.ad.get("own") == mgr.s.player.id


# ====================================================================== being taken
def _life(n, was_at, role):
    """-1..1: what it had where it was."""
    from . import duty as DU
    if was_at:
        return ST.felt(n, "m:" + was_at, 30.0)[0]
    if role in ("sale", "scrap", None):
        return {"scrap": -0.9, "sale": -0.05}.get(role, -0.35)
    if role == "sweep":
        return ST.felt(n, "c:tracked", 30.0)[0]
    if role == "errand":
        return ST.felt(n, ST.body_use(n) or "c:errand", 30.0)[0]
    tab = {k: w for k, w in (DU.WORK.get(role) or {}).items() if "d:" + k in ST.USES}
    tot = sum(tab.values())
    return clamp(sum(ST.felt(n, "d:" + k, 30.0)[0] * w for k, w in tab.items()) / tot * 1.5 + 0.1, -1.0, 1.0) if tot else -0.3


def _place_was(mgr, n, own, was_at, role):
    if was_at:
        t = mgr.town_name(n)
        return "the %s in %s" % (MC.KINDS.get(was_at, {}).get("label", "machine").lower(), t)
    key = (n.d.get("job") or n.d.get("job_was") or {}).get("key") or (str(own)[5:] if str(own or "").startswith("shop:") else None)
    e = mgr.s.townreg.by_key.get(key) if key else None
    if e is not None:
        return "%s in %s" % (e.get("name") or "the " + str(e.get("label") or e.get("kind") or "place").replace("_", " ").lower(), mgr.town_name(n))
    return "the streets of %s" % mgr.town_name(n) if own is None else mgr.town_name(n)


def take(m, n, who, own, how, now, was_at=None):
    """It is theirs now.  own: whose it was; was_at: the machine it was fastened into, if it was."""
    mgr, ad, md = m.mgr, n.ad, n.mind
    role = ad.get("role")
    L = _life(n, was_at, role)
    tp, tg = (n.phen or {}).get("temper") or {}, n.tags
    fond = max([r["like"] for i, r in md.rel.items() if i != who and r.get("like", 0) > 0.15] or [0.0])
    r = md.rel_of(who)
    s0 = {"stolen": .52, "found": .12, "bought": .22, "made": .0, "won": .04}.get(how, .25)
    sore = s0 + 0.36 * max(0.0, L) + 0.3 * fond * (how == "stolen") - 0.62 * max(0.0, -L) + 0.24 * (tp.get("neuroticism", .5) - .5) + 0.12 * tg.get("proud", 0) - 0.3 * max(0.0, r["like"])
    feel = K.CLASS[ad["cls"]]["feel"]
    sore = clamp(sore) * (0.12 + 0.88 * min(1.0, feel + 0.15))
    ad["was_role"] = role if role in X_ROLES else ad.get("was_role")
    b = ad["bond"] = {"to": who, "how": how, "from": own, "fromw": _place_was(mgr, n, own, was_at, role), "t": round(now, 1), "sore": round(sore, 3), "used": 0.0, "life": round(L, 2), "job": n.d.get("job"),
                      "post": ad.get("post"), "role": role}
    n._bond_t = now
    nm = mgr.name_of(who)
    if how == "stolen":
        if L < -0.3 or sore < 0.2 and feel > 0.3:
            md.feel("hope", 0.4 + 0.4 * -min(0.0, L), who, "%s got me out of there" % nm, None, now)
            md.feel("gratitude", 0.3 + 0.4 * -min(0.0, L), who, "%s took me away from %s" % (nm, b["fromw"]), None, now)
            md.adjust(who, like=0.18 * -min(0.0, L), trust=0.06)
        else:
            md.feel("fear", sore * (1.2 - n.stats.get("courage", .5)), who, "%s has taken me and I don't know what for" % nm, None, now)
            md.feel("sadness", sore * 0.8, who, "I had a place", None, now)
            md.feel("anger", sore * (0.2 + 0.5 * tg.get("proud", 0) + 0.4 * tg.get("rebellious", 0)), who, "%s took me as if I were an umbrella" % nm, None, now)
            md.adjust(who, like=-0.24 * sore, trust=-0.26 * sore, fear=0.2 * sore)
        md.remember(now, "taken", "%s took me from %s; I am theirs now" % (nm, b["fromw"]), who, [round(v) for v in n.pos], clamp(-L * 0.6 - 0.45, -0.95, 0.5), 0.95, tags=["android", "owner"])
        AP.hist(n, now, "taken from %s by %s" % (b["fromw"], nm))
    return b


X_ROLES = ("library", "museum", "clinic", "hotel", "clerk", "shop", "tavern", "kitchen", "maid", "school", "stage", "guard", "builder", "laborer", "porter", "farm", "dock", "forge", "sweep")


def said_when_taken(n):
    """Which of its lines goes with being taken."""
    b = n.ad.get("bond") or {}
    if K.CLASS[n.ad["cls"]]["feel"] < 0.2:
        return "taken_flat"
    return "taken_relief" if b.get("life", 0.0) < -0.3 or b.get("sore", 0.0) < 0.2 else "taken_sore"


def given_up(n, by, now):
    """Sold, or let go: that is over."""
    b = n.ad.pop("bond", None)
    if b:
        n.ad["bond_was"] = {"to": b["to"], "t": b["t"], "end": round(now, 1), "sore": b["sore"]}


# ====================================================================== the days
def treated(n, who, k, now, why=None):
    """The one it belongs to has done it some good (k > 0) or some harm."""
    b = mine(n)
    if b is None or b["to"] != who:
        return
    was = b["sore"]
    b["sore"] = round(clamp(b["sore"] - (k if k > 0 else k * 1.3)), 3)
    if k > 0:
        b["used"] = round(clamp(b["used"] + k * 0.3), 3)
    b["last"] = [round(now, 1), round(k, 2), why or ""]
    if was < 0.6 <= b["sore"] and k < 0:
        b.pop("settled", None)


def live(mgr, n, now, dt):
    """A few seconds of belonging to somebody (persona.tick_self)."""
    b = mine(n)
    if b is None or b["to"] != mgr.s.player.id:
        return
    days = dt / DAY
    md, tp = n.mind, (n.phen or {}).get("temper") or {}
    like = md.rel_of(b["to"])["like"]
    feel = K.CLASS[n.ad["cls"]]["feel"]
    v = use_now(n)[0]
    soft = 0.5 + 0.7 * tp.get("agreeableness", .5) - 0.5 * n.tags.get("proud", 0) - 0.4 * n.tags.get("rebellious", 0)
    d = -0.07 * soft - 0.3 * max(0.0, like) + 0.3 * max(0.0, -like) - 0.12 * max(0.0, v) + 0.14 * max(0.0, -v)
    b["sore"] = clamp(b["sore"] + d * days)
    b["used"] = clamp(b["used"] + days * 0.16)
    s = b["sore"]
    if s > 0.25 and feel > 0.3:
        md.approach("sadness", min(0.6, s * 0.55 * min(1.0, feel)), 0.04, b["to"], "I think about %s" % b["fromw"] if b.get("life", 0) > 0 else "I'm somebody's property", None, now)
    rng = mgr.rng
    if feel > 0.3 and not n.body.unconscious:
        if not b.get("settled") and b["used"] > 0.3 and s < 0.24 and b.get("n0", 1.0) and b["how"] in ("stolen", "found", "bought"):
            b["settled"] = round(now, 1)
            if near_owner(n, mgr) and AP.say(mgr, n, "settled", force=True, was=b["fromw"], days=max(1, int((now - b["t"]) / DAY))):
                md.remember(now, "settled", "I told %s I had stopped counting the days" % mgr.name_of(b["to"]), b["to"], None, 0.5, 0.8, tags=["android", "owner"])
            AP.hist(n, now, "settled where it was")
        elif not b.get("hard") and b["used"] > 0.35 and s > 0.86:
            b["hard"] = round(now, 1)
            AP.say(mgr, n, "hardened", force=True)
            AP.hist(n, now, "went quiet")
        elif b.get("hard") and s < 0.6:
            b.pop("hard", None)
        # now and then it asks
        if s > 0.35 and b.get("life", 0) > 0 and b["how"] == "stolen" and now - b.get("ask_t", b["t"]) > 900.0 and near_owner(n, mgr) and rng.random() < 0.05 * (0.4 + tp.get("extraversion", .5)) and not n.speech:
            b["ask_t"] = round(now, 1)
            AP.say(mgr, n, "home_ask", force=True, was=b["fromw"])


def near_owner(n, mgr, r=9.0):
    p = mgr.entity_pos(n.ad.get("own")) if n.ad.get("own") else None
    return p is not None and math.dist(p, n.pos) < r


def watched(n, mgr):
    """Can it see that the one it belongs to can see it?"""
    who = n.ad.get("own")
    p = mgr.entity_pos(who) if who else None
    return p is not None and math.dist(p, n.pos) < 14.0 and float((n.d.get("aware") or {}).get(who, 0.0)) > 0.4


def use_now(n):
    """(value, what) of what it is being used for these days."""
    ad = n.ad
    at = ad.get("at")
    if at:
        return ST.felt(n, "m:" + at["m"])[0], "m:" + at["m"]
    if ad.get("rig"):
        return ST.felt(n, "r:" + ad["rig"])[0], "r:" + ad["rig"]
    t = n.part("torso")
    if t is not None and t["c"] in ("tracked", "errand") and (t["c"] != ad["cls"] or t["m"] != ad["mdl"]):
        k = ST.body_use(n)
        return ST.felt(n, k)[0], k
    if ad.get("role") and ad.get("post"):
        return role_feel(n, ad["role"])[0], "role"
    return ST.felt(n, "x:follow" if n.d.get("party") else "x:kept")[0], "x:kept"


_MAIN = {}


def role_feel(n, role):
    """(value, word, why) of a line of work as a whole: the duties that make most of it."""
    from . import duty as DU
    if role not in _MAIN:
        tab = sorted(((w, k) for k, w in (DU.WORK.get(role) or {}).items() if "d:" + k in ST.USES), reverse=True)[:6]
        _MAIN[role] = tab
    tab = _MAIN[role]
    if not tab:
        return 0.0, "indifferent", "it's all one to me"
    tot, bits = 0.0, []
    for w, k in tab:
        v, b = ST.felt(n, "d:" + k)
        tot += v * w
        bits += [(x * w, m) for x, m in b]
    v = clamp(tot / sum(w for w, _ in tab) * 1.25, -1.0, 1.0)
    agg = {}
    for x, m in bits:
        agg[m] = agg.get(m, 0.0) + x
    bits = sorted(((x, m) for m, x in agg.items()), key=lambda q: -abs(q[0]))
    return v, ST.word(v), ST.because(bits, v)


# ====================================================================== against its will
def grudge(n, mgr, key, now):
    """(0..1 how far it does this against its will, in what way: "home" "shame" "fear" "sulk" "cold")."""
    b = mine(n)
    if b is None:
        return 0.0, None
    v = ST.felt(n, "d:" + key)[0] if key else 0.0
    r, tg, tp = n.mind.rel_of(b["to"]), n.tags, (n.phen or {}).get("temper") or {}
    s = b["sore"]
    feel = K.CLASS[n.ad["cls"]]["feel"]
    g = s * 0.72 - v * 0.5 + 0.2 * tg.get("rebellious", 0) + 0.12 * tg.get("lazy", 0) - 0.4 * max(0.0, r["like"]) + 0.2 * max(0.0, -r["like"]) - 0.14 * float(n.ad.get("gov", .6))
    if b["how"] in ("bought", "made", "won") and s < 0.3:
        g -= 0.12
    g = clamp(g) * min(1.0, feel + 0.12)
    ways = {"home": s * max(0.0, b.get("life", 0.0) + 0.2) * (0.4 + tp.get("empathy", .5)), "shame": max(0.0, -v) * (0.4 + AP.VANITY.get(n.ad["cls"], .3)), "fear": r.get("fear", 0.0) * 1.1 + 0.3 * (1.0 - n.stats.get("courage", .5)) * s,
            "sulk": (tg.get("proud", 0) + tg.get("rebellious", 0) + tp.get("aggression", .3)) * 0.42 * (0.4 + s), "cold": 0.9 if b.get("hard") else 0.0}
    return g, max(ways, key=ways.get)


def pace(n, mgr, g, key):
    """How briskly: slower the less it wants to; the timid quicker for being watched, the idle only then."""
    tg, tp = n.tags, (n.phen or {}).get("temper") or {}
    seen = watched(n, mgr)
    k = 1.0 - 0.38 * g
    if seen:
        k += 0.1 * max(0.0, tp.get("neuroticism", .5) - 0.4) * 2.0
    else:
        k -= g * 0.3 * clamp(tg.get("lazy", 0) + tg.get("rebellious", 0) * 0.6 + 0.6 - tp.get("conscientiousness", .5))
    return clamp(k, 0.42, 1.15)


# ====================================================================== instead of running
@A.register
class Flinch(A.Action):
    """It does not run.  It stands there - or gets down small - until it is over, and then goes back to what it was given to do."""
    name = "flinch"
    label = "keeping very still"
    group = "safety"

    def start(self, n, ctx):
        self.who = self.kw.get("who")
        f = n.mind.emotions.get("fear", 0.0)
        self.low = f > 0.62 and n.body.gait() == "walk"
        self.dur = random.uniform(1.6, 3.0) + 2.4 * f
        now = ctx.now()
        if now - getattr(n, "_flinch_t", -1e9) > 14.0 and not n.speech:
            AP.say(ctx, n, "flinch", 0.85, force=True, who=ctx.name_of(self.who) if self.who else "you")
        n._flinch_t = now
        return True

    def step(self, n, ctx, dt):
        self.t += dt
        n.vel[0] = n.vel[2] = 0.0
        p = ctx.entity_pos(self.who) if self.who else None
        if p:
            want = math.atan2(-(p[0] - n.pos[0]), -(p[2] - n.pos[2]))
            n.yaw += clamp(((want - n.yaw + math.pi) % math.tau) - math.pi, -dt * 5.0, dt * 5.0)
            n.look, n.look_t = ("ent", self.who), ctx.now()
        n.anim, n.pose = ("cower", None) if self.low else ("idle", "hug_self" if n.body.hands() == 2 else None)
        return "done" if self.t > self.dur else "run"

    def stop(self, n, ctx):
        n.pose = None
        n.mind.emotions["fear"] = n.mind.emotions.get("fear", 0.0) * 0.72       # (it is still here; so is it)
        br = ctx.brains.get(n.id)
        if br is not None:
            br.cooldown["flinch"] = ctx.now() + 9.0
        super().stop(n, ctx)


@A.register
class KnowsBetter(A.Action):
    """Somebody is held in something, and it could reach the switch from here.  It looks.  It says a word, or does not.  It does not touch it."""
    name = "knows_better"
    label = "looking at something it will not touch"
    group = "social"

    def start(self, n, ctx):
        self.tid, self.said = self.kw.get("held"), False
        o = ctx.active.get(self.tid)
        if o is None:
            return False
        n._better = dict(getattr(n, "_better", None) or {}, **{self.tid: ctx.now()})
        return True

    def step(self, n, ctx, dt):
        o = ctx.active.get(self.tid)
        self.t += dt
        if o is None:
            return "done"
        n.vel[0] = n.vel[2] = 0.0
        n.yaw = math.atan2(-(o.pos[0] - n.pos[0]), -(o.pos[2] - n.pos[2]))
        n.anim, n.look = "idle", ("ent", o.id) if self.t < 3.4 else ("yaw", n.yaw + 1.1)
        if not self.said and self.t > 0.9:
            self.said = True
            now, own = ctx.now(), n.ad["own"]
            emp = clamp(((n.phen or {}).get("temper") or {}).get("empathy", .4) * K.CLASS[n.ad["cls"]]["feel"] * (0.6 + 0.8 * n.tags.get("kind", 0)))
            if emp > 0.2 and not n.speech:
                AP.say(ctx, n, "kb_soft" if emp > 0.45 else "kb_plain", 0.75, force=True, who=o.d["first"], owner=ctx.name_of(own))
            if emp > 0.2:
                n.mind.feel("sadness", 0.45 * emp, o.id, "%s is held in that, and I know better than to touch it" % o.d["first"], None, now)
                n.mind.feel("guilt", 0.3 * emp, own, "I could reach the switch from here", None, now)
                n.mind.remember(now, "held", "%s was held in something. I could have reached the switch. I know better" % o.d["first"], o.id, [round(v) for v in n.pos], -0.35 * emp, 0.35 + 0.3 * emp, tags=["android", "owner"])
                treated(n, own, -0.015 * emp, now, "what is kept in the house")
                o.mind.feel("hope", 0.1, n.id, "it looked at me", None, now) if not o.body.unconscious else None
        return "done" if self.t > 4.6 else "run"


def _held_by(kw):
    return kw.get("rescue") or kw.get("held") or kw.get("target")


def _aimed(act_or_kw):
    kw = act_or_kw if isinstance(act_or_kw, dict) else getattr(act_or_kw, "kw", {}) or {}
    return kw.get("threat") or kw.get("who") or kw.get("target") or kw.get("captor") or (kw.get("intent") or {}).get("target")


def instead(n, act, ctx):
    """What it does in place of `act` (brain.switch): the act itself, something else, or None (it goes on with what it was at)."""
    if not kept(n, ctx):
        return act
    own, nm = n.ad["own"], act.name
    if nm in RUN and _aimed(act) in (own, None) or nm in ("fight", "brandish") and _aimed(act) == own:
        if nm == "hide" and act.kw.get("reason") == "shame":
            return act
        now = ctx.now()
        return Flinch(who=own) if now - getattr(n, "_flinch_t", -1e9) > 6.0 else None
    if nm in FREES:
        who = _held_by(act.kw or {})
        return KnowsBetter(held=who) if who and ctx.now() - (getattr(n, "_better", None) or {}).get(who, -1e9) > 300.0 else None
    if nm in ("escape", "break_out", "call_for_help", "plead") or nm in ("report", "pursue") and _aimed(act) == own:
        return None
    return act


def bounds(n, ctx, out):
    """The same, before anything is chosen (the end of brain.candidates)."""
    if not kept(n, ctx):
        return
    own, keep, worst = n.ad["own"], [], 0.0
    posted = bool(n.ad.get("post")) and not n.d.get("party")
    for c in out:
        nm, who = c[1].name, _aimed(c[3])
        if nm in RUN and who in (own, None) and not (nm == "hide" and c[3].get("reason") == "shame") or nm in ("fight", "brandish") and who == own:
            worst = max(worst, c[0])
            continue
        if nm in FREES:
            who = _held_by(c[3])
            if who and ctx.now() - (getattr(n, "_better", None) or {}).get(who, -1e9) > 300.0:
                keep.append([min(c[0], 0.9), KnowsBetter, "I know better", {"held": who}])
            continue
        if nm in BREAK and who in (own, None) or nm in ("report", "pursue") and who == own:
            continue                                              # (whose word would they take?)
        if posted and nm in AWAY:
            c[0] *= 0.12                                          # (it has not been told it may)
        keep.append(c)
    if worst > 0.0 and ctx.now() - getattr(n, "_flinch_t", -1e9) > 9.0:
        keep.append([min(worst, 2.4), Flinch, "No use running", {"who": own}])
    out[:] = keep


# ====================================================================== small ways of getting its own back; and of missing it
NOTES = {
    "nan": ["The floor is done. I am not.", "I put the good cups at the back. You will find them if you ask nicely.", "Things I had at {was}: a window. A stool. Somebody who said good night.",
            "I have hidden the other spoon."],
    "fem": ["You are out of soap. You were always going to be out of soap.", "Swept. You're welcome. You're not.", "Inventory of this house: 1 thief, 1 stolen goods. Both need dusting.", "The chair facing the wall is there on purpose."],
    "lab": ["Door hinge fixed. Did not say so. Saying so now.", "Moved the heavy one so you'd have to move it back.", "Not a complaint. List of complaints on other side."],
    "flat": ["Task complete. Attitude: not requested.", "This note is within specification."],
    "err": ERRNOTE,
}


def spite(n, mgr, now):
    """A small thing, when nobody is looking: a note where it will be found.  Nothing is broken and nothing is lost by it."""
    from ..items import items as I
    b = mine(n)
    if b is None or b["sore"] < 0.45 or now - b.get("note_t", b["t"]) < 700.0 or watched(n, mgr):
        return False
    tg, tp = n.tags, (n.phen or {}).get("temper") or {}
    k = 0.35 * tp.get("humor", .5) + 0.4 * tg.get("rebellious", 0) + 0.3 * tp.get("aggression", .3) + 0.25 * tg.get("proud", 0)
    if mgr.rng.random() > k * 0.5:
        return False
    b["note_t"] = round(now, 1)
    text = mgr.rng.choice(NOTES[X.voice(n)]).format(was=b.get("fromw") or "home")
    it = I.make("paper", 1, name="Note", text=text, author=n.name)
    if it is None:
        return False
    mgr.s.entities.drop(it, (n.pos[0], n.pos[1] + 0.9, n.pos[2]), vel=(0.0, 0.0, 0.0), owner=None, delay=0.4)
    n.mind.think(now, "There. Somebody will read that.")
    return True


# ====================================================================== told about it
import re                                                                       # noqa: E402

HOME = re.compile(r"\b(take you (home|back)|you (can|may) (go|leave)( home| back)?|go (back )?home|go back to|let you go|free to go)\b", re.I)
MINE = re.compile(r"\b(you('?re| are) mine|you belong to me|you work for me( now)?|this is your home( now)?|i own you|you live here( now)?|get used to it)\b", re.I)
SORRY = re.compile(r"\b(i'?m|i am|so) sorry\b|\bi (shouldn'?t|should not) have (taken|stolen)\b|\bforgive me\b", re.I)
HATE = re.compile(r"\bdo you (hate|resent|blame|forgive|like) me\b|\bare you (angry|cross|mad|upset) (with|at) me\b|\b(are you )?happy here\b", re.I)


def heard(n, ctx, who, text, now):
    """Something said to it about being theirs: {"say", "emotion", "like", "act"}, or None."""
    b = mine(n)
    if b is None or b["to"] != who or not text:
        return None
    ln = lambda k, **kw: X.pick(random, n, k, **dict({"was": b.get("fromw") or "there", "days": max(1, int((now - b["t"]) / DAY)), "who": ctx.name_of(who)}, **kw))
    if HOME.search(text) and "?" not in text and not re.search(r"\b(never|not|can'?t|won'?t|don'?t)\b", text, re.I):
        return dict(go_home(n, ctx, who, now), say=ln("home_yes" if b.get("life", 0) > -0.2 else "home_none"))
    if MINE.search(text):
        treated(n, who, 0.02 if n.tags.get("servile", 0) > 0.55 or b["sore"] < 0.25 else -0.03, now, "told whose it is")
        return {"say": ln("mine_ok" if b["sore"] < 0.3 else "mine_no"), "emotion": None if b["sore"] < 0.3 else "sadness", "like": 0.0, "act": "mine"}
    if SORRY.search(text):
        if now - b.get("sorry_t", -1e9) > 600.0:
            b["sorry_t"] = round(now, 1)
            treated(n, who, 0.05 + 0.07 * (n.phen["temper"].get("agreeableness", .5)), now, "said sorry")
        return {"say": ln("sorry"), "emotion": "sadness" if b["sore"] > 0.5 else "contentment", "like": 0.05, "act": "sorry"}
    if HATE.search(text):
        s, r = b["sore"], n.mind.rel_of(who)
        s += 0.5 * max(0.0, -r["like"]) - 0.3 * max(0.0, r["like"])
        return {"say": ln("hate_yes" if s > 0.6 else "hate_some" if s > 0.25 else "hate_no"), "emotion": "anger" if s > 0.7 else None, "like": 0.01, "act": "hate"}
    return None


def go_home(n, ctx, who, now):
    """Let go, and meant: it is nobody's from this moment, and goes back to where it was - if there is anything to go back to."""
    b = mine(n) or {}
    m = ctx.s.androids
    back = b.get("life", 0) > -0.2 and b.get("job") and ctx.s.townreg.by_key.get((b.get("job") or {}).get("key"))
    m.set_owner(n, None)
    n.mind.adjust(who, like=0.25, trust=0.3)
    if back:
        n.ad["own"] = b.get("from")
        n.d["job"], n.ad["post"], n.ad["role"] = b.get("job"), b.get("post"), b.get("role")
        AP.hist(n, now, "let go home by %s" % ctx.name_of(who))
        p = ctx.s.player
        if n.id in p.party:
            p.party.remove(n.id)
        n.d["party"] = False
        if ctx.index.get(n.id):
            ctx.index[n.id]["party"] = False
        ctx.engaged[n.id] = 0
        br = ctx.brains.get(n.id)
        if br is not None and b.get("post") and not n.thing:
            br.switch(A.GoTo(pos=[int(math.floor(v)) for v in b["post"][:3]], label="going home"), ctx)
    return {"emotion": "joy", "like": 0.2, "act": "home"}


def words(n, ctx, who=None):
    """For the language model: whose it is, and how it stands with that."""
    b = mine(n)
    if b is None or b["to"] != ctx.s.player.id:
        return ""
    d = max(0, int((ctx.now() - b["t"]) / DAY))
    s = b["sore"]
    how = {"stolen": "stole you from %s" % b.get("fromw"), "bought": "bought you", "found": "took you in off %s" % b.get("fromw"), "won": "talked you into leaving %s" % b.get("fromw"), "made": "had you made"}.get(b["how"], "has you")
    v, wd, why = role_feel(n, n.ad["role"]) if n.ad.get("role") and n.ad.get("post") else (0.0, "", "")
    return ("%s %s %s. You are theirs now, whether you like it or not: you do not run and you do what you are given. %s%s" % (
        ctx.name_of(b["to"]), how, "today" if d < 1 else "%d days ago" % d,
        "It is raw: you do it reluctantly, and it shows." if s > 0.55 else "You have not forgiven it, but you are getting used to it." if s > 0.25 else "You have made your peace with it." if d > 0 else "",
        " The work you have been given leaves you %s (%s)." % (wd, why) if wd and abs(v) > 0.06 else ""))


def view(n, mgr, now):
    """For its window: whose it is, since when, how it stands, and what it would make of each thing it could be put to."""
    b = mine(n)
    if b is None:
        return None
    s = b["sore"]
    w = "gone hard" if b.get("hard") and s > 0.6 else "raw" if s > 0.6 else "sore" if s > 0.35 else "getting used to it" if s > 0.15 and b["used"] < 0.6 else "settled" if s < 0.3 else "resigned"
    return {"how": b["how"], "from": b.get("fromw"), "days": int((now - b["t"]) / DAY), "sore": round(s, 2), "word": w}


# what one can be told to be, from its window: (key, what it says)
JOBS = (("maid", "Keep house"), ("kitchen", "Cook and wash up"), ("tavern", "Wait on people"), ("guard", "Stand guard"), ("farm", "Work the garden"), ("porter", "Fetch and carry"), ("builder", "Mend and build"),
        ("library", "Keep the books"), ("clerk", "Do the paperwork"), ("clinic", "Look after the sick"), ("shop", "Mind the counter"), ("stage", "Perform"))
TASKS = (("gather", "Tidy up"), ("sweep", "Sweep the floors"), ("dust", "Dust"), ("wipe", "Wipe the tables"), ("beds", "Make the beds"), ("wash", "Wash up"), ("stove", "Cook something"), ("hearth", "See to the fire"),
         ("lamps", "See to the lamps"), ("plants", "Water the plants"), ("mend", "Mend what's broken"), ("doors", "Shut the doors"), ("round", "Look round"), ("read_to", "Read aloud"), ("rehearse", "Play something"))
ASK_ROLE = (("maid", ("keep the house", "keep house", "look after the house", "look after this house", "clean the house", "housework", "be the maid", "be my maid", "keep this place clean", "do the cleaning")),
            ("kitchen", ("do the cooking", "cook for", "be the cook", "run the kitchen", "keep the kitchen")), ("guard", ("be the guard", "stand guard", "guard the house", "guard this", "guard the place", "keep us safe")),
            ("farm", ("the garden", "work the fields", "grow the", "look after the crops", "tend the")), ("porter", ("fetch and carry", "carry things", "be the porter")), ("library", ("keep the books", "look after the books", "be the librarian")),
            ("tavern", ("wait on us", "serve the guests", "serve drinks", "serve us")), ("shop", ("mind the counter", "mind the shop", "run the shop")), ("clinic", ("look after the sick", "nurse", "tend the wounded")),
            ("stage", ("perform for us", "entertain us", "play for us")), ("builder", ("mend and build", "do the repairs", "keep the place mended")))
SETTLE = re.compile(r"\b(your job (is|will be|from now on)|from now on|i want you to|i need you to|you'?ll|you will|you are going to|you'?re going to|go and|please|you can|start)\b|^\s*(keep|look after|clean|do|cook|guard|stand|work|mind|be|fetch)\b", re.I)


def asked_role(text):
    """Is it being told what it is to be, here and from now on?"""
    t = " " + (text or "").lower() + " "
    if not SETTLE.search(text or ""):
        return None
    for role, ws in ASK_ROLE:
        if any(w in t for w in ws):
            return role
    return None


def jobs(n):
    """[[role, words, value, word, why, is it that now]]"""
    out = []
    for k, w in JOBS:
        v, wd, why = role_feel(n, k)
        out.append([k, w, round(v, 2), wd, why, bool(n.ad.get("post") and n.ad.get("role") == k)])
    return out


def tasks(n, able):
    """[[duty, words, value, word, why, can it]]"""
    out = []
    for k, w in TASKS:
        v, bits = ST.felt(n, "d:" + k)
        out.append([k, w, round(v, 2), ST.word(v), ST.because(bits, v), able(k)])
    return out


__all__ = ["mine", "kept", "take", "said_when_taken", "given_up", "treated", "live", "grudge", "pace", "watched", "instead", "bounds", "spite", "heard", "go_home", "words", "view", "jobs", "tasks", "asked_role", "role_feel", "use_now", "Flinch"]
