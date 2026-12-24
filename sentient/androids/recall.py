"""People who knew one before, and what they say when they see what has become of it.

  changed      somebody who has looked at an android once keeps how it was (kin.card): that it had legs, that it stood behind the counter at
               Alder's.  When they meet it again and it has none, or is a street lamp, or is out and about in a new dress, that is what
               they remark on - each in their own way (people.regard) - and it answers them as it would one of its own (kin_lines.py)
  Reclaim      somebody it was taken from sees it, with whoever has it now.  They want it back.  It has a view of that itself: some would
               give anything to go home, some hide behind the one who took them.  It can be given back (its window: `give_back`).  Or not:
               then the watch hears of it.  And one who sees that it is better off, and is honest, may say so and go home without it
  remarks      what one makes of somebody going by with a head in a lantern, or sewn to their coat (rigs.py)
"""
import math
import random

from ..ai import actions as A
from ..core.rng import clamp
from . import bond as BD
from . import catalog as K
from . import errand as ER
from . import kin as KN
from . import machines as MC
from . import persona as AP
from . import pronoun as PN

DAY = 1200.0

SAID = {
    "lost": {"warm": ["Hang on - didn't you have {part}? Who did that to you?", "Oh, love. They've had {part} off you.", "You had {part}, {ago}. I'm sure you did. I remember thinking, what nice - who did this?"],
             "curious": ["[It] had {part}, {ago}. I'm sure [it] had.", "Does [it] get used to that, d'you think? Being without {part}?"], "cold": ["There's less of [im] every time.", "Spares. That's all [it's] for, now."]},
    "gained": {"warm": ["You've got {a_part}! Look at you!", "Somebody's been good to you. {A_part}, and all!"], "curious": ["That's never the {part} [it] came with.", "They bolt on, do they? Just like that?"], "cold": ["Waste of a good {part}."]},
    "in": {"warm": ["Wait. I know you. You used to - what are you doing in there?", "That's {who}. That's {who}, that used to hold the door for me. They've made [them] {mach}."], "curious": ["Isn't that the one that used to walk about?", "I had a conversation with that one. Stood up, [it] was. And now [it's] {mach}."],
           "cold": ["Ha. Found something [it's] good for.", "Quieter there, anyway."]},
    "out": {"warm": ["You're down from there! Good. Good. I never liked to walk past.", "Is that - you were {mach}! Look at you, out in the air!"], "curious": ["I'm sure that was {mach}, {ago}.", "[Do] [they] miss it, do you think?"], "cold": ["Who let [im] out?", "Now where am I supposed to look for the light?"]},
    "newdress": {"warm": ["That's a pretty {dress}. Did you pick it?", "Don't you look smart!"], "curious": ["Somebody's dressed [im] up.", "Does [it] know [it's] wearing that?"], "cold": ["Mutton dressed as lamp.", "My sister hasn't a {dress} like that."]},
    "mended": {"warm": ["They've put you right! Oh, that's better. That's much better.", "There's not a mark on you! Who's looking after you?"], "curious": ["Comes up like new, doesn't it."], "cold": ["Throwing good money after [im]."]},
    "chassis": {"warm": ["They've put you on a {small}. I'm - I don't know what one says. I'm sorry.", "{who}? Is that you, down there?"], "curious": ["That's the shop-girl's head. On a {small}. Well, I never."], "cold": ["Best use I've seen for [im]."]},
}
# to one that is somebody else's now
MINE = {
    "warm": ["{who}! {who}, it's me! What are they - that's ours. That's {who}, and {who} is ours.", "I know that face. I'd know it anywhere. Where did you get [them]? No - where have you HAD [them]?"],
    "cold": ["That's my {model}. I've the papers for [im]. I'd like [im] back.", "Oi. That one's got our number on [its] neck."],
    "shop": ["That's off our floor, that is. {who}, number and all. You'll be giving that back.", "{who}? {who}! We docked four people over you!"],
}
WAIT = {"warm": ["Please. [They] left half a sentence on the kitchen table.", "I'm asking. I'm asking nicely."], "cold": ["Well?", "I'm not standing here all day."], "shop": ["I've to put something in the book. What do I put in the book?"]}
WATCH = {"warm": ["Then I'm sorry. I'm going to have to tell somebody.", "I'll get [them] back. {who}, I'll get you back!"], "cold": ["Right. The watch can ask you.", "Thief. THIEF!"], "shop": ["Suit yourself. It's going in the book, and then it's going to the watch."]}
LETGO = ["...No. Look at [them]. [They] never stood up straight with us. You keep [them]. And you - you write to me. You can write.", "I came over here to shout. ...[They're] mended. We were always going to mend [them]. Oh, go on. Go on, before I change my mind.",
         "[They're] hiding behind you. {who} never hid behind me. ...All right. All right."]
THANKS = {"warm": ["{who}! Oh, come here. Come here. Your bed's just as you left it.", "Thank you. You didn't have to. Well - you did have to. Thank you."], "cold": ["As it should be. Mind you've not scratched [im].", "Hm. Come on, you."], "shop": ["Good. That's going in the book as well."]}
# what somebody carries at their belt
RIG = {
    "lantern": (["Evening. ...Evening to you, too, in there.", "It's got a nice light, your friend."], ["Turn [im] the other way, will you? [It's] looking at me."], ["Is there a LADY in your lamp?"]),
    "staff": (["That stick knows my name. How does that stick know my name?"], ["Tell your stick to mind its own business."], ["Make it say something! Make the stick say something!"]),
    "frame": (["Your friend's waving at me. I'm waving back."], ["There's somebody on your back and [it's] writing us all down."], ["There's a HEAD on your BACK!"]),
    "horn": (["You needn't shout, dear. Either of you."], ["Somebody ought to stuff a sock in that."], ["Do it again! Do it LOUD!"]),
    "fork": (["Found anything? Has - [have] [they] found anything?"], ["Digging, is it. There goes the lawn."], ["Is it singing?"]),
    "kite": (["Mind the wires with that. With [them]."], ["You're never going to fly that. It's got a face."], ["Can I hold the string? Can I? PLEASE?"]),
    "ledger": (["I wouldn't like to be added up by somebody who looked so sorry about it."], ["Don't you point that at my prices."], ["What's seven nines? ...It KNEW!"]),
    "censer": (["Oh, that's - I feel better. What was I cross about?"], ["What's in that? What are you putting in the air?"], ["It smells like Gran."]),
    "whisper": (["There's somebody on your shoulder, and [they're] moving [their] lips. [Are] [they] - what [are] [they] saying?", "Does it hurt [them]? The stitches?"], ["Don't you bring that near me. I've got thoughts.", "[It's] looking at my head. Not my face. My head."], ["Why's it got no body? Why's it on your COAT?"]),
    "shield": (["You take that off the front of you. You take that off this minute.", "That's a face. That's somebody's face, on the front of that."], ["Clever. Nasty, but clever."], ["Is it dead?"]),
    "drip": (["You'll run [them] dry, you know. [They'd] let you."], ["Two tubes, and I don't like either end."], ["Is that your BLOOD?"]),
    "trap": (["I hope you never get to use that. I hope [they] never [have] to."], ["Keep that off the footpath."], ["Would it bite ME?"]),
    "puppet": (["Does [it] know [it's] being funny?"], ["I don't like [its] eyes. The eyes aren't laughing."], ["AGAIN! Make it talk AGAIN!"]),
}
HARSH = {"whisper", "shield", "trap", "puppet", "drip"}


def changed(n, o, now):
    """(what, words for it) that n sees is different about o, since n last looked.  And it is looked at again."""
    k = n.d.setdefault("andr_known", {})
    was, c = k.get(o.id), KN.card(o)
    k[o.id] = {"c": c, "t": round(now, 1)}
    if len(k) > 24:
        for i in sorted(k, key=lambda i: k[i]["t"])[:8]:
            del k[i]
    if not was:
        return None
    w, days = was["c"], (now - was["t"]) / DAY
    kw = {"who": o.d["first"], "ago": KN.ago(days), "part": "legs", "a_part": "legs", "dress": "dress", "mach": KN.mach_word(o), "small": KN.small_word(c["ch"])}
    if c["m"] and not w["m"]:
        return "in", kw
    if w["m"] and not c["m"]:
        return "out", dict(kw, mach=MC.art(w["m"]))
    if c["ch"] and not w["ch"] and o.ad["cls"] != "errand":
        return "chassis", kw
    if w["f"] != "head" and c["f"] == "head":
        return "lost", dict(kw, part="a body")
    if w["f"] == "head" and c["f"] != "head":
        return "gained", dict(kw, part="body", a_part="a body")
    for s in ("legs", "arms"):
        one = s[:-1]
        if c[s] < w[s]:
            return "lost", dict(kw, part=("two " + s if w[s] == 2 else "legs" if s == "legs" else "an arm"))
        if c[s] > w[s]:
            return "gained", dict(kw, part=one, a_part=KN.an(one))
    if c["h"] - w["h"] > 0.22:
        return "mended", kw
    if c["g"] and c["g"] != w["g"]:
        return "newdress", dict(kw, dress=KN.garment_word(KN.dress_of(o)))
    return None


def remark(ctx, n, o, tn, now):
    """What is said about that, and what it says back: (words, the key of its answer) or None."""
    got = changed(n, o, now)
    if got is None:
        return None
    key, kw = got
    line = PN.say(random.choice(SAID[key][tn]).format(**ER.caps(kw)), o)
    v = {"warm": 0.3, "curious": 0.05, "cold": -0.25}[tn]
    n.mind.remember(now, "android", {"lost": "%s has been taken to pieces a little more" , "in": "they have made %s into something", "out": "%s is out of there", "gained": "%s has had something put back", "mended": "%s has been mended",
                                     "newdress": "%s has something new on", "chassis": "%s has been put on another sort of robot"}[key] % o.d["first"], o.id, [round(q) for q in o.pos], v if key not in ("lost", "in", "chassis") else -0.3 if tn != "cold" else 0.0, 0.45, tags=["android"])
    if not o.body.unconscious:
        o.mind.feel("gratitude" if tn == "warm" else "shame", 0.35, n.id, "%s saw that I am not as I was" % n.d["first"], None, now)
        o.mind.adjust(n.id, like={"warm": 0.12, "curious": 0.0, "cold": -0.1}[tn], familiarity=0.08)
    return line, {"lost": "kr_lost", "in": "kr_in", "out": "kr_out", "gained": "kr_gained", "mended": "kr_mended", "newdress": "kr_newdress", "chassis": "kr_small_other"}[key], dict(kw, small=kw["small"])


# ====================================================================== whose it was
def was_theirs(ctx, n, o):
    """Was it taken from them, or from where they work?  "own", "shop" or None."""
    st = o.ad.get("stolen")
    if not st or o.ad.get("own") != ctx.s.player.id:
        return None
    was = str(st[0])
    if was == n.id:
        return "own"
    if was.startswith("shop:") and (n.d.get("job") or {}).get("key") == was[5:]:
        return "shop"
    if was.startswith("town:") and n.town == was[5:] and n.profession in ("guard", "clerk", "noble", "executive", "curator", "librarian"):
        return "shop"
    return None


def its_view(o, n):
    """What it makes of going back: from -1 (anything but that) to 1 (home!)."""
    b = o.ad.get("bond") or {}
    now_, then = o.mind.rel_of(b.get("to") or "")["like"], o.mind.rel_of(n.id)["like"]
    return clamp(0.35 * float(b.get("life") or 0.0) + 0.75 * float(b.get("sore") or 0.0) + 0.6 * then - 0.9 * now_ - 0.25 * (1.0 if b.get("settled") else 0.0) - 0.05, -1.0, 1.0)


@A.register
class Reclaim(A.Action):
    """That's mine."""
    name = "android_reclaim"
    label = "asking for something back"
    group = "social"
    interruptible = False                                      # (they have come for something)

    def start(self, n, ctx):
        self.tid, self.kind, self.said = self.kw.get("target"), self.kw.get("kind", "own"), 0
        o = ctx.active.get(self.tid)
        if o is None:
            return False
        done = n.d.setdefault("asked_back", {})
        done[o.id] = round(ctx.now(), 1)
        if len(done) > 12:
            del done[min(done, key=done.get)]
        n._claim = None
        p = ctx.s.player.pos
        if math.dist(p, n.pos) < 3.2:
            self.phase = "there"
            return True
        return self.go(n, ctx, (int(math.floor(p[0])), int(math.floor(p[1] + 0.05)), int(math.floor(p[2]))), near=2.2, max_nodes=4000)

    def _tone(self, n):
        from .people import regard
        return "shop" if self.kind == "shop" else "warm" if regard(n) > 0.05 else "cold"

    def step(self, n, ctx, dt):
        o, p, m, now = ctx.active.get(self.tid), ctx.s.player, ctx.s.androids, ctx.now()
        if o is None or not o.alive or was_theirs(ctx, n, o) is None:
            return "done"                                      # (given back: `give_back` has said what there is to say)
        d = math.dist(p.pos, n.pos)
        if self.phase == "go":
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            n.look = ("ent", o.id)
            if r == "stuck" or d > 30.0:
                return "fail"
            if r == "arrived" or d < 2.6:
                self.mover = self.search = None
                self.phase = "there"
            return "run"
        self.t += dt
        if not o.thing and not o.body.unconscious and math.dist(o.pos, p.pos) < 9.0:
            ctx.engaged[o.id] = max(ctx.engaged.get(o.id, 0.0), now + 1.5)      # (it is what they are talking about: it does not walk off meanwhile)
        n.vel[0] = n.vel[2] = 0.0
        n.yaw = math.atan2(-(p.pos[0] - n.pos[0]), -(p.pos[2] - n.pos[2]))
        n.look = ("ent", p.id if int(self.t * 0.5) % 2 else o.id)
        n.pose = "arms_crossed" if self._tone(n) != "warm" else None
        kw = ER.caps({"who": o.d["first"], "model": K.model(o.ad["cls"], o.ad["mdl"])["name"]})
        tn = self._tone(n)
        if self.said == 0 and self.t > 0.5:
            self.said = 1
            ctx.say(n, PN.say(random.choice(MINE[tn]).format(**kw), o))
            m.claims[o.id] = [n.id, now + 40.0]
            ctx.s.notify("warn", "%s says that %s belongs with them." % (n.name, o.d["first"]))
            n.mind.feel("anger" if tn != "warm" else "sadness", 0.6, p.id, "%s has %s" % (p.name, o.d["first"]), None, now)
        elif self.said == 1 and self.t > 3.6:
            self.said = 2
            if not o.body.unconscious:
                v = its_view(o, n)
                AP.say(ctx, o, "rc_home" if v > 0.22 else "rc_stay" if v < -0.18 else "rc_torn", force=True, who=n.d["first"], owner=p.name)
                o.mind.feel("hope" if v > 0.22 else "fear" if v < -0.18 else "sadness", 0.3 + 0.6 * abs(v), n.id, "%s has come for me" % n.d["first"], None, now)
        elif self.said == 2 and self.t > 9.0:
            self.said = 3
            v, better = its_view(o, n), o.body.health()
            # (one who can see that it is better off, and is honest about it)
            soft = 0.5 * n.tags.get("kind", 0) + 0.4 * n.tags.get("empathetic", 0) - 0.45 * n.tags.get("greedy", 0) - 0.3 * n.tags.get("proud", 0) + 0.25 * (better - 0.6) - 0.45 * v - (0.35 if self.kind == "shop" else 0.0)
            if soft > 0.62 and not o.body.unconscious:
                ctx.say(n, PN.say(random.choice(LETGO).format(**kw), o))
                o.ad.pop("stolen", None)
                m.claims.pop(o.id, None)
                n.mind.remember(now, "android", PN.say("I let %s stay with %s. [They] [were] better off", o) % (o.d["first"], p.name), o.id, None, 0.2, 0.8, tags=["android"])
                n.mind.adjust(p.id, like=0.15, trust=0.1)
                o.mind.feel("gratitude", 0.9, n.id, "%s let me stay" % n.d["first"], None, now)
                o.mind.adjust(n.id, like=0.4, trust=0.3)
                o.mind.remember(now, "kindness", "%s could have had me back, and let me stay" % n.d["first"], n.id, [round(q) for q in o.pos], 0.9, 0.95, tags=["android"])
                AP.hist(o, now, "%s let it go" % n.name)
                BD.treated(o, p.id, 0.12, now, "theirs, now, and nobody's to take")
                return "done"
            ctx.say(n, PN.say(random.choice(WAIT[tn]).format(**kw), o))
        elif self.said == 3 and (self.t > 21.0 or d > 9.0):
            ctx.say(n, PN.say(random.choice(WATCH[tn]).format(**kw), o))
            m.claims.pop(o.id, None)
            mem = n.mind.remember(now, "wrong", PN.say("%s has %s, and would not give [them] back", o) % (p.name, o.d["first"]), p.id, [round(q) for q in n.pos], -0.8, 0.9, tags=["crime", "android"])
            n.mind.adjust(p.id, like=-0.4, trust=-0.5)
            ctx.witness(list(n.pos), "theft", p.id, n.id)
            n.mind.intents.add("report", 1.0, now, target=p.id, about=(mem or {}).get("id"), data={"crime": "theft", "pos": [round(q) for q in n.pos]})
            return "done"
        if d > 24.0:
            return "done"
        return "run"

    def stop(self, n, ctx):
        n.pose = None
        super().stop(n, ctx)


def give_back(m, conn, n):
    """The player, from its window: back to whoever is standing there asking."""
    now, p, mgr = m.now(), m.s.player, m.s.npcs
    c = m.claims.pop(n.id, None)
    o = mgr.active.get(c[0]) if c and now < c[1] else None
    if o is None:
        return m.notify(conn, "There is nobody here to give it back to.")
    st, v = n.ad.get("stolen") or [o.id], its_view(n, o)
    if n.ad.get("carried") == p.id:                              # (only a head: into their arms)
        for lst in (p.inv.slots, p.grid):
            for i, it in enumerate(lst):
                if it and it.get("aid") == n.id:
                    lst[i] = None
        m.put(n, [o.pos[0], o.pos[1] + 0.2, o.pos[2]], how="given", upright=True)
        m.s.push_inventory(conn)
    if n.id in p.party:
        p.party.remove(n.id)
    n.d["party"] = False
    m.set_owner(n, st[0])
    n.ad.pop("stolen", None)
    from .people import regard
    kind = "shop" if str(st[0]) != o.id else "warm" if regard(o) > 0.05 else "cold"
    mgr.say(o, PN.say(random.choice(THANKS[kind]).format(**ER.caps({"who": n.d["first"]})), n))
    o.mind.feel("gratitude", 0.7, p.id, "%s gave %s back" % (p.name, n.d["first"]), None, now)
    o.mind.adjust(p.id, like=0.3, trust=0.2)
    o.mind.remember(now, "android", "%s gave %s back to me" % (p.name, n.d["first"]), p.id, [round(q) for q in o.pos], 0.5, 0.8, tags=["android"])
    p.bounty = max(0.0, float(p.bounty or 0.0) - 20.0)
    if not n.body.unconscious:
        if v < -0.18:
            n.mind.feel("grief", 0.9, p.id, "%s gave me away" % p.name, None, now)
            n.mind.adjust(p.id, like=-0.5, trust=-0.7)
        else:
            n.mind.feel("joy", 0.4 + 0.5 * max(0.0, v), p.id, "%s took me home" % p.name, None, now)
            n.mind.adjust(p.id, like=0.25, trust=0.2)
        n.mind.remember(now, "given_back", "%s gave me back to %s" % (p.name, o.d["first"]), p.id, [round(q) for q in n.pos], -0.9 if v < -0.18 else 0.7, 1.0, tags=["android", "owner"])
        m.devices.later(2.4, lambda: AP.say(mgr, n, "rc_given" if v < -0.18 else "rc_home_at_last", force=True, who=o.d["first"], owner=p.name))
    AP.hist(n, now, "given back to %s" % AP.owner_words(mgr, st[0]))
    m._sync(n)


def remarks(ctx, n, now):
    """What somebody makes of what the player goes about with, once a day or so."""
    p, m = ctx.s.player, ctx.s.androids
    if not m.rigs.belt or n.speech or math.dist(p.pos, n.pos) > 7.0 or float((n.d.get("aware") or {}).get(p.id, 0.0)) < 0.45 or ctx.engaged.get(n.id, 0.0) > now:
        return False
    if now - n.d.get("rig_seen", -1e9) < 0.8 * DAY:
        return False
    from .people import regard
    hand = p.held()
    k = next((k for k, o in m.rigs.belt.items() if hand and hand.get("aid") == o.id), None) or random.choice(list(m.rigs.belt))
    if k not in RIG:
        return False
    n.d["rig_seen"] = round(now, 1)
    r, kid = regard(n), n.age < 13
    if random.random() > (0.9 if kid else 0.35 + 0.4 * n.tags.get("curious", 0) + 0.3 * abs(r) + (0.2 if k in HARSH else 0.0)):
        return False
    warm, cold, small = RIG[k]
    o = m.rigs.belt[k]
    ctx.say(n, PN.say(random.choice(small if kid else warm if r > 0.12 else cold), o))
    n.look, n.look_t = ("ent", p.id), now
    if k in HARSH and not kid:
        soft = n.tags.get("kind", 0) + n.tags.get("empathetic", 0)
        if soft > 0.6:
            n.mind.feel("disgust", 0.35 * soft, p.id, "what %s has done with somebody's head" % p.name, None, now)
            n.mind.adjust(p.id, like=-0.12 * soft, trust=-0.1 * soft)
            n.mind.remember(now, "sight", "%s goes about with somebody's head made into %s" % (p.name, MC.art(k) if k in MC.KINDS else "a " + k), p.id, [round(q) for q in n.pos], -0.4, 0.55, tags=["android"])
    elif kid:
        n.mind.feel("curiosity", 0.6, o.id, "there was somebody in it", None, now)
        n.mind.feel("joy", 0.3, p.id, "it looked at me", None, now)
    if not o.body.unconscious and random.random() < 0.6:
        warmly = kid or r > 0.12
        m.devices.later(2.0, lambda: AP.say(ctx, o, "praised" if warmly else "insulted", force=True, who=n.d["first"]))
        o.mind.adjust(n.id, like=0.06 if warmly else -0.05, familiarity=0.05)
    return True


def would_ask(n, o, now):
    """Have they not just been to ask for it (or thought better of it), and are not on their way?"""
    return n.age >= 16 and getattr(n, "_claim", None) is None and now - (n.d.get("asked_back") or {}).get(o.id, -1e9) >= 1.5 * DAY


def candidates(ctx, n, add, now):
    """What seeing one again moves somebody to."""
    if n.age < 16 or n.d.get("party"):
        return False
    want = getattr(n, "_claim", None)
    if want:                                                      # (it does not go out of one's head)
        o = ctx.active.get(want[0])
        if now < want[2] and o is not None and was_theirs(ctx, n, o) and math.dist(ctx.s.player.pos, n.pos) < 26.0:
            add(1.55, Reclaim, "That's ours", target=want[0], kind=want[1])
            return True
        n._claim = None
    done = n.d.setdefault("asked_back", {})
    for pc in n.percepts:
        o = ctx.active.get(pc.get("id")) if pc.get("android") and pc["dist"] < 12.0 else None
        if o is None or not would_ask(n, o, now) or math.dist(ctx.s.player.pos, o.pos) > 14.0:
            continue
        k = was_theirs(ctx, n, o)
        if k is None:
            continue
        brave = n.stats.get("courage", .5) + 0.4 * n.tags.get("proud", 0) + 0.3 * n.tags.get("aggressive", 0) + (0.35 if k == "own" else 0.0) - 0.6 * n.mind.rel_of(ctx.s.player.id)["fear"]
        if brave > 0.45:
            n._claim = (o.id, k, now + 45.0)
            add(1.55, Reclaim, "That's ours", target=o.id, kind=k)
            return True
        done[o.id] = round(now, 1)
        n.mind.intents.add("report", 0.7, now, target=ctx.s.player.id, data={"crime": "theft", "pos": [round(q) for q in n.pos]})      # (they say nothing.  They go and tell somebody)
        return False
    return False


__all__ = ["Reclaim", "give_back", "changed", "remark", "remarks", "candidates", "was_theirs", "its_view"]
