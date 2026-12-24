"""Whose they are made of.

A yard machine is put together out of what was left of several others.  The yard writes down which others, because it is obliged to, and
nobody has ever asked to see the book.  `donors(n)` is that machine's page of it, kept with the frame itself and going where it goes: which
piece, whose it was, what they were, when, and how they came to be at the yard.  Some of the names are out of this world and this town - a
unit that went through the press while you were here can be the hand that holds the lamp up next year; the rest were brought in on a cart
before anybody was counting.

  donors, page, told    the page: as a list, for its window ("Made out of"), and in words for the one who has to think with it
  Yard.step             one of them goes by, and whoever is standing there sees it go by.  People make of that what sort of people they are;
                        an android sees a hand, and now and then knows the hand.  A head on the ground that hears the knacker coming says
                        as clearly as it can that it is switched on
  Yard.saw_it           what is left behind in whoever watched a limb come off
"""
import math
import random

from . import SLOT_NAMES, is_android
from . import catalog as K
from . import persona as AP

DAY = 1200.0

# which pieces of a frame anybody would know again
PIECES = {
    "gibbet": ("the ribs the fire is in", "the back up the mast", "the left leg", "the hand with the light in it"),
    "glazier": ("the front left hand", "the front right hand", "the hand with the ring mark", "the back"),
    "scour": ("the back that runs on the left", "the hair in the brushes", "the scraper's teeth", "what has settled against the glass"),
    "feeder": ("the arm with the ladle", "the arm it pulls with", "the ribs round the boiler"),
    "courier": ("the face with its eyes shut", "the face with the stitches", "the legs above the blades", "the arm that holds it out to you"),
    "maw": ("the teeth along the front", "the arm that feeds it", "the face in the cube"),
    "vigil": ("the brown eye", "the blue eye", "the back that hangs down behind", "the hand on the end of that"),
    "lung": ("the left lung", "the right lung", "the windpipe", "the skin on the rudder"),
    "bearer": ("the long back", "the ribs that close", "the white hands"),
    "scaffold": ("the third rung", "the left rail", "the right rail", "the fingers at the top"),
    "gullet": ("the first ring of teeth", "the fingers along its side", "the back"),
    "reaper": ("the arm with the long blade", "the hand in the sheaf", "the thigh bones"),
    "knacker": ("the apron", "the eye that isn't glass", "the shins"),
    "pall": ("the skin", "the patch in the skin", "the fingers it is stretched on", "the folded hands"),
    "larder": ("the hand in C2", "the feet in B1", "the collarbones"),
    "wheel": ("the hands on the left rim", "the hands on the right rim", "the body under the belts"),
    "clinker": ("the ribs", "the back", "what they raked out"),
    "choir": ("the third face from the left", "the tall one in the middle", "the arm on the crank", "the hand for the money"),
    "paviour": ("the teeth in the jaws", "the left thigh", "the hand in among the stones"),
    "courser": ("the back", "the ribs", "the front left leg", "the teeth"),
    # those of the great works.  They were put together there, out of what was lying nearest
    "overseer": ("the back above the bell", "the arm with the pointer", "the ribs", "the third eye from the left"),
    "stoker": ("the fingers it has for a grate", "the forearm with the hook in it", "the hand that keeps the coal in", "what is still in the ash pan"),
    "gibbon": ("the first hand up the wire", "the second hand up the wire", "the little hands under it", "the ribs"),
    "shears": ("the thighs", "the shins that hold the tailor's hands", "the two small hands", "the tongue in the mirror"),
    "hod": ("the hands round the rim", "the one in the basket that waves", "the front left leg", "the hump"),
    "looker": ("the neck, and it took three", "the hands that keep the slides", "the eye behind the glass"),
    "scribe": ("the finger bones under the keys", "the hand that turns the pages", "the ear in the left horn", "the ear in the right horn"),
    "mastiff": ("the front left arm", "the front right arm", "the hind legs, which were arms", "the cage"),
    "maestro": ("the lowest pipe", "the one that comes in late", "the hands", "whatever the frock coat is"),
    "gleaner": ("the hand it is", "the tenth finger", "the thumb"),
    "milliner": ("the face she had on this morning", "the one that is crying", "the one nobody asks for", "the eyes along the hem"),
    "drayman": ("the back that is the crane", "the hand on the reins", "the feet on the board"),
}
HOW = ("sold by weight", "sent back twice", "the house was cleared", "a bad bearing, that would have cost four credits", "nobody came", "the hotel closed", "it was only the one part they wanted",
       "the fire at the Blue Room", "the owner died, and there was a list", "switched off for the night", "put down as spare", "traded in, awake", "the paper was for somebody else", "the lease ran out",
       "answered back", "too many of the same", "it was raining, and the door was locked", "a wedding present, returned")
WHO = {"nandroid": 4.0, "fembot": 4.0, "basic": 3.0, "labor": 2.0}


def _page(rng, key, year, known=()):
    """[[which piece, whose, what they were, the year, how it came to that]]"""
    from .maker import NAMES
    out, names = [], set()
    known = list(known)
    rng.shuffle(known)
    for w in PIECES.get(key, ("the back", "the hands")):
        if known and rng.random() < 0.45:
            nm, c, y, how = known.pop()
        else:
            x, c = rng.random() * sum(WHO.values()), "basic"
            for q, v in WHO.items():
                x -= v
                if x <= 0:
                    c = q
                    break
            nm, y, how = rng.choice(NAMES[c]), year - rng.randint(1, 26), rng.choice(HOW)
        if nm in names:
            continue
        names.add(nm)
        out.append([w, nm, c, int(y), how])
    return out


def donors(n, ctx=None):
    """The page for the frame it is on (written the first time anybody asks), or [] if it is on no such thing."""
    t = n.part("torso")
    if t is None or t["c"] != "errand":
        return []
    if t.get("don") is None:
        rng = random.Random("%s|%s" % (t.get("u"), t["m"]))
        known = []
        if ctx is not None:
            for q in ctx.index.values():
                if q.get("android") and not q.get("alive") and q.get("acls") in WHO and q.get("name"):
                    known.append((str(q["name"]).rsplit(" ", 1)[0], q["acls"], ctx.s.clock.year, "broken up in %s" % (ctx.town_name(n) if n.town else "the yard")))
        t["don"] = _page(rng, K.model("errand", t["m"])["key"], int(t.get("y") or 2030), known[:6])
    return t["don"]


def page(n, ctx=None):
    """For its window: [[piece, "Clementine", "nandroid, 2031: sent back twice"]]."""
    return [[w, nm, "%s, %d: %s" % (K.CLASS[c]["short"].lower() if c in K.CLASS else c, y, how)] for w, nm, c, y, how in donors(n, ctx)]


def told(n, ctx=None):
    """And in words, for the head that is on it."""
    d = donors(n, ctx)
    if not d:
        return ""
    return "None of it was ever yours: the yard's book says %s." % "; ".join("%s was %s's (%s)" % (w, nm, how) for w, nm, _, _, how in d[:4])


# ------------------------------------------------------------------------------------------------------------ people, when one goes by
FOLK = {
    "pity": ["Don't look at its hands.", "Somebody did that one's hair, once.", "It said good morning to me. One of it did.", "Which bit of it do you think is doing the thinking?", "It moved over for me. It didn't have to do that."],
    "fear": ["Is it coming this way? It's coming this way.", "Other side of the road. Don't run. They say don't run.", "I hear it go by at night. I count the feet.", "It looked at me. Which one of them looked at me?"],
    "shrug": ["Cheaper than a new one.", "It does the job. I don't ask what's in a sausage, either.", "They'd only have melted it down.", "Mind out. It doesn't stop for people."],
    "cruel": ["Oi! Which one of you got the face?", "My aunt's old maid's in there somewhere. Best work she ever did.", "Waste not, want not.", "Go on, wave! It's got enough of them!"],
    "uneasy": ["I'd know those hands. I'd swear I'd know those hands.", "You get used to them. You don't, actually.", "There's a smell. Hot dust, and something like soup.", "I sold ours by weight. I never thought of it walking past the window."],
    "knacker": ["If mine ever stops, don't let that have it.", "He does good work. Don't meet his eye. He's only got the one.", "Everything on that rail had a name in somebody's kitchen."],
    "saw": ["It was still looking at him.", "They ought to put a sheet up.", "He could do that indoors.", "That was working yesterday. It carried my shopping."],
}


def _mood(o, rng=random):
    """What one of those going by is, to somebody of their sort."""
    t, g = (o.phen or {}).get("temper") or {}, o.tags or {}
    w = {"pity": 0.15 + max(0.0, t.get("empathy", 0.5) - 0.45) * 2.2 + g.get("kind", 0) * 0.6, "fear": 0.1 + max(0.0, t.get("neuroticism", 0.5) - 0.45) * 2.0 + g.get("shy", 0) * 0.3,
         "shrug": 0.35 + g.get("practical", 0) * 0.7 + g.get("hardworking", 0) * 0.2, "cruel": max(0.0, t.get("aggression", 0.4) - 0.5) * 1.6 + g.get("cruel", 0) * 1.2 + max(0.0, 0.35 - t.get("empathy", 0.5)) * 1.5,
         "uneasy": 0.4}
    x = rng.random() * sum(w.values())
    for k, v in w.items():
        x -= v
        if x <= 0:
            return k
    return "uneasy"


class Yard:
    def __init__(self, m):
        self.m = m

    @property
    def mgr(self):
        return self.m.s.npcs

    def _near(self, n, r, droids=True):
        out = []
        for o in self.mgr.active.values():
            if o is n or not o.alive or o.sleeping or o.body.unconscious or o.d.get("species") or is_android(o) and not droids:
                continue
            d = math.dist(o.pos, n.pos)
            if d < r:
                out.append((d, o))
        out.sort(key=lambda q: q[0])
        return out

    def step(self, now):
        for n in list(self.mgr.active.values()):
            t = n.part("torso") if is_android(n) and n.alive and not n.thing and not n.body.unconscious else None
            if t is None or t["c"] != "errand" or t["q"] <= 0:
                continue
            k = K.model("errand", t["m"])["key"]
            for d, o in self._near(n, 9.0 if k == "knacker" else 5.5):
                every = DAY * (0.6 if k == "knacker" and is_android(o) and o.thing else 1.6)
                if now - o.d.get("yd", -1e9) < every or o.combat or o.sitting or random.random() > 0.3 or not is_android(o) and (o.age < 18 or d > 5.5):
                    continue
                o.d["yd"] = round(now, 1)
                self.passes(n, o, k, now)
                break

    def passes(self, n, o, k, now):
        """One of them goes by, and this is who is standing there."""
        mgr, nm = self.mgr, K.model("errand", n.part("torso")["m"])["name"].lower()
        at = [round(v) for v in o.pos]
        if not is_android(o):
            mood = "knacker" if k == "knacker" and random.random() < 0.5 else _mood(o)
            if random.random() < 0.55 and not o.speech:
                mgr.say(o, random.choice(FOLK[mood]))
            if mood in ("fear", "uneasy", "knacker"):
                o.mind.feel("fear" if mood == "fear" else "disgust", 0.16, n.id, "the %s went by" % nm, None, now)
                o.mind.adjust(n.id, trust=-0.02, familiarity=0.02)
            elif mood == "pity":
                o.mind.feel("sadness", 0.14, n.id, "the %s went by, and it used to be people's" % nm, None, now)
                o.mind.adjust(n.id, like=0.03, familiarity=0.03)
            d = donors(n, mgr)
            if d and mood != "shrug":
                w, who, *_ = random.choice(d)
                o.mind.remember(now, "saw", "the %s went by; %s had been somebody's" % (nm, w), n.id, at, -0.15, 0.2, tags=["android"])
            return
        feel = K.CLASS[o.ad["cls"]]["feel"]
        if o.thing:
            # (lying there with nobody's name on it, and it can hear what is coming)
            if k == "knacker" and o.ad.get("own") is None and not o.ad.get("at"):
                o.mind.feel("fear", 0.35 + 0.5 * feel, n.id, "the knacker is coming along the road", None, now)
                o.look, o.look_t = ("ent", n.id), now
                AP.say(mgr, o, "yd_on", force=True)
            return
        same = o.part("torso") is not None and o.part("torso")["c"] == "errand"
        d = donors(n, mgr)
        kin = [q for q in d if q[2] == o.ad["cls"]] or (d if same else [])
        if kin and feel > 0.2 and random.random() < 0.45 + 0.3 * feel:
            w, who, _, year, how = random.choice(kin)
            o.look, o.look_t = ("ent", n.id), now
            AP.say(mgr, o, "yd_same" if same else "yd_know", force=True, piece=w, Piece=w[0].upper() + w[1:], who=who, how=how, year=year)
            o.mind.feel("grief", 0.2 + 0.45 * feel, n.id, "%s went by, and it was %s's" % (w, who), None, now)
            o.mind.feel("fear", 0.12 + 0.2 * feel, n.id, "that is what becomes of us", None, now)
            o.mind.remember(now, "saw", "%s on the %s that went by was %s's. I knew it" % (w, nm, who), n.id, at, -0.5, 0.6, tags=["android", "kin"])
            return
        AP.say(mgr, o, "yd_knacker" if k == "knacker" else "yd_pass", 0.6, name=nm)
        o.mind.feel("fear", (0.35 if k == "knacker" else 0.14) * (0.3 + feel), n.id, "the %s went by" % nm, None, now)
        o.mind.adjust(n.id, familiarity=0.03)

    def saw_it(self, n, o, part, awake):
        """A limb came off somebody, and there were others there."""
        mgr, now, told = self.mgr, self.mgr.now(), False
        what = SLOT_NAMES[part["s"]] if part["s"] != "torso" else "body"
        for d, q in self._near(n, 11.0):
            if q is o or not is_android(q) and q.age < 18:
                continue
            if is_android(q):
                f = K.CLASS[q.ad["cls"]]["feel"]
                q.mind.feel("fear", (0.3 if awake else 0.16) + 0.4 * f, n.id, "the knacker had %s's %s off" % (o.d["first"], what), None, now)
                q.mind.remember(now, "saw", "I watched the knacker take %s's %s off%s, and hang it up" % (o.d["first"], what, " while %s looked at me" % o.d["first"] if awake else ""), n.id, [round(v) for v in q.pos], -0.6 if awake else -0.4, 0.7, tags=["android", "violation"] if awake else ["android"])
                q.mind.adjust(n.id, like=-0.1, trust=-0.12, fear=0.2)
                if not told and not q.ad.get("at"):
                    told = AP.say(mgr, q, "yd_saw", 0.8, who=o.d["first"], part=what) or told
            else:
                m = _mood(q)
                if m in ("pity", "fear", "uneasy"):
                    q.mind.feel("disgust", 0.25 if awake else 0.14, n.id, "it had the %s off that one in the street" % what, None, now)
                    q.mind.remember(now, "saw", "the knacker had the %s off an android in the street%s" % (what, ", and the android was awake" if awake else ""), n.id, [round(v) for v in q.pos], -0.4 if awake else -0.2, 0.4, tags=["android"])
                if not told and random.random() < 0.4 and not q.speech:
                    mgr.say(q, random.choice(FOLK["saw"]))
                    told = True


__all__ = ["donors", "page", "told", "Yard", "PIECES", "FOLK"]
