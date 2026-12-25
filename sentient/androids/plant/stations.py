"""The machines of a reclamation plant: what each is, and what it does, beat by beat.

KIND is what a station is to look at and to be in: its name, what it is to anybody who asks (`words`), what it is like from inside
(`feel`), which mouth it hurts a person in (`harm`: metres round its middle, from what height, how hard).

WORK is what it does (a Work each).  Something comes in at a port (`takes`), waits its turn, and is worked on: `begin` says how - a name for
the way it is done this time, how long, and its beats [(when, what, with what)] - and flow.py runs them, calling `beat` as each falls due and
`done` at the end.  The browser is told the same name, the same beats and the same seed and moves the arms to them, so what is seen is what
happens, when it happens.  No two are done quite alike: names, orders and times are drawn afresh each time.

Whoever is in there is told nothing.  They say what they say (plant/talk.py: the key is p_<kind>).
"""
import random

from ...core.rng import clamp
from ...items import items as I
from .. import LIMBS, SLOT_NAMES
from .. import catalog as K
from .. import parts as P
from . import cargo as C

DAY = 1200.0

KIND = {
    "scale": dict(label="The Weighbridge", words="a steel plate in a public hall, with callipers over it: whoever is sold here is weighed on it", feel="Somebody reads your weight out. Behind you a door you had taken for a wall opens."),
    "rigger": dict(label="The Rigging Gantry", words="two claws on a frame that take hold of a robot under the arms and hang it on the line by the ring in its neck", feel="It is quite gentle. It has done this forty thousand times. Then your feet are not on anything."),
    "strapper": dict(label="The Strap Table", words="a table with four small arms: heads are buckled into open cradles on it, facing forward", feel="One strap under the jaw, one over the brow, and a tug on each to be sure."),
    "turnout": dict(label="The Turnout", words="a frame of hooks, rollers and hoses that empties their pockets and takes whatever they have on", feel="It goes through everything you have. It is not looking for anything. It keeps a ring and burns a letter."),
    "burner": dict(label="The Rag Burner", words="a stove at the end of a hose, for what nobody will buy", feel="It smells of everybody's houses."),
    "bleeder": dict(label="The Bleeder", words="two spigots and a row of glass jars: the coolant is drawn off before it can spill on anything", feel="Two small cold taps. You can watch it go. You had not known it was that colour."),
    "separator": dict(label="The Separator", words="a ring that shuts on a neck, and a lower ring that turns", feel="There is a quarter turn, as there always is, and it is the last one you will feel in your shoulders."),
    "assessor": dict(label="The Assessor", words="a ring of lamps that goes down over them and up again, and gives them a letter", feel="It reads you out in numbers. You had been a good many things, and it does not mention one of them."),
    "peeler": dict(label="The Peeler", words="a closed cabin with hot jets and wire brushes in it, that takes the shells off", feel="You go in at one end with a face."),
    "tip": dict(label="The Tip", words="a funnel over the belt: what comes on the cart is let down it, so many pounds at a time", feel="Arms. It is raining arms.", harm=(1.0, 0.4, 3.4, 6.0)),
    "arbiter": dict(label="The Arbiter", words="a column three storeys high with four arms and one eye: it turns everything over once and says where it goes", feel="It holds you up to its eye. There is a click behind it. You try to look like something somebody would want."),
    "unmaker": dict(label="The Unmaking Frame", words="four arms round a post, that take a robot apart joint by joint and lay the pieces out", feel="It starts with the hand you write with. It always starts with the hand you write with."),
    "gutter": dict(label="The Harness Puller", words="a bench that opens a body down the front and winds the wiring out of it on a drum", feel="There is a great deal of you, on a drum."),
    "points": dict(label="The Points", words="a paddle over a fork in the belt", feel="Left. Or right."),
    "vault": dict(label="The Vault", words="a tower of shelves that go round, with a head on each: some shut down, most not", feel="Every four minutes you go past the window. You have told the one below you everything. She has told you everything. You go round."),
    "oculist": dict(label="The Oculist", words="a bench where the lenses are taken out of heads", feel="It says 'look up'. It says 'look down'. It does not say 'last time'."),
    "reader": dict(label="The Last Reader", words="needles in a crown, a drum of paper: everything somebody remembers is written down, once, and filed", feel="It asks for all of it, from the beginning, and does not say 'and then?'"),
    "lattice": dict(label="The Lattice Lift", words="a fine saw and a pair of tweezers. What is lifted out is what somebody is", feel="It is not the saw. It is how careful it is being."),
    "jaw": dict(label="The Jaw", words="a press forty feet high with a bed the size of a kitchen table", feel="It comes down very slowly. You have time to think that you have time.", harm=(1.5, 0.0, 2.4, 60.0)),
    "shredder": dict(label="The Teeth", words="two shafts of teeth at the bottom of a hopper, turning toward each other", feel="You can hear what they are saying to each other. It is 'you first'.", harm=(1.5, 3.0, 5.2, 45.0)),
    "magnet": dict(label="The Magnet Drum", words="a drum that keeps the iron and lets the rest go by", feel="There is nobody left in it to say."),
    "elevator": dict(label="The Bucket Hoist", words="buckets on a chain, going up", feel="There is nobody left in it to say."),
    "crucible": dict(label="The Crucible", words="a pot of steel at fifteen hundred degrees under a cage of chain, with a door in the cage", feel="It is so bright. It is warm on the soles of your feet first, and it is, for a moment, the nicest thing that has happened all week.", harm=(2.6, -1.6, 0.9, 90.0)),
    "ladle": dict(label="The Ladle", words="four tons of metal in a bucket on a chain, going over everybody's heads", feel="It pours."),
    "caster": dict(label="The Casting Wheel", words="twelve moulds on a wheel in the pit", feel="It sets."),
    "quench": dict(label="The Quench", words="a tank, and the noise it makes", feel="It is cold, and then it is a brick."),
    "hoist": dict(label="The Cage", words="a hoist out of the pit", feel="Up."),
    "forge": dict(label="The Drop Hammer", words="a hammer that makes new arms out of old ones", feel="Four blows, and there is an elbow.", harm=(1.0, 0.3, 2.2, 45.0)),
    "compactor": dict(label="The Compactor", words="a steel box with three walls that move: whatever goes in comes out a cube", feel="First your knees come up to your chin. That is all right. You have sat like that. Then it is the other wall.", harm=(1.6, 0.3, 3.6, 60.0)),
    "drop": dict(label="The Drop", words="a hook under the roof that opens over a hole in the deck; under the hole is the Compactor, with its lid up", feel="You can see all the way down. It is a box. There is somebody's glove in it. The hook has a hinge you had not noticed."),
    "stacker": dict(label="The Stack", words="a gantry over a yard of cubes", feel="There is one on top of you, and one under you, and the one behind is humming."),
    "resurrector": dict(label="The Second-Hand Bench", words="a bench where a head from the vault is put on what is left of four other people, to be sold again at the front", feel="They ask you to raise your arm. An arm goes up."),
    "mains": dict(label="The Mains", words="the switch", feel=""),
}


WAY = [None]                                        # the way whoever has the desk has told a machine to go about it (control.py WAYS), while it begins


def _pick(rng, *q):
    k = q[int(rng.random() * len(q)) % len(q)]
    return WAY[0] if WAY[0] in q else k


class Work:
    cap, room = 1, 1
    voice = 0.75                                    # how often whoever is in it says something about it

    def takes(self, p, s, c, port):
        return len(s["hold"]) + len(s["runs"]) < self.cap + self.room

    def ready(self, p, s, dt):
        """Does it begin on what is waiting?"""
        return True

    def entered(self, p, s, c, port):
        """Something has just come in."""

    def holds(self, p, s, r):
        """Does it stand still, in the middle of this?"""
        return False

    def begin(self, p, s, c, port, rng):
        return "work", 4.0, []

    def beat(self, p, s, r, c, what, arg):
        pass

    def done(self, p, s, r, c):
        pass

    def idle(self, p, s, dt):
        pass


# ================================================================================================ taken in
class Scale(Work):
    room = 4

    def begin(self, p, s, c, port, rng):
        w = p.who(c)
        if c["k"] == "unit" and c.get("from"):
            t = 3.6 if w and w.awake() and w.nerve() > 0.55 else 2.6            # (it reaches out for them: those who pull away are pulled)
            return _pick(rng, "reach_l", "reach_r"), t + 7.0, [(0.9, "seize", None), (t, "on", None), (t + 1.2, "down", None), (t + 2.6, "read", None), (t + 4.0, "stamp", None), (t + 5.4, "open", None), (t + 6.6, "in", None)]
        if c["k"] == "unit" and p.big(c):
            return _pick(rng, "weigh", "weigh_twice"), 7.0, [(1.2, "down", None), (2.6, "read", None), (4.0, "stamp", None), (5.4, "open", None), (6.6, "in", None)]
        return _pick(rng, "pan", "pan_roll"), 4.6, [(0.7, "down", None), (1.6, "read", None), (2.6, "stamp", None), (3.4, "open", None), (4.2, "in", None)]

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if what == "seize" and w:
            w.say("p_seized", who=p.giver(c))
            w.feel("fear", 0.9, "a machine came out of the wall and took hold of me", c.get("by"))
        elif what == "read":
            c["kg"] = C.kilos(c, w)
            s["shows"] = c["kg"]
            if w:
                w.say("p_scale", kg="%d" % round(c["kg"]))
        elif what == "stamp":
            c["tag"] = p.next_tag()
            if w:
                w.ad["ticket"] = c["tag"]
                w.hist("weighed in at %s: number %d" % (p.name, c["tag"]))
                w.remember("sold", "they weighed me and gave me a number: %d" % c["tag"])
            p.seen(c)

    def done(self, p, s, r, c):
        c.pop("from", None)
        p.out(c, s, "in" if c["k"] == "unit" and p.big(c) else "in2")


class Rigger(Work):
    room = 0                                        # (whoever is next stands on the belt outside, and watches)

    def begin(self, p, s, c, port, rng):
        w = p.who(c)
        fight = bool(w) and w.awake() and w.nerve() + rng.random() * 0.5 > 0.95
        if fight:
            return "fight", 10.5, [(1.0, "clamp", None), (2.0, "loose", None), (3.4, "stun", None), (4.4, "clamp", None), (5.8, "lift", None), (8.0, "hook", None), (9.8, "let", None)]
        return _pick(rng, "hook", "hook_turn", "hook_one"), 7.6, [(1.0, "clamp", None), (2.6, "lift", None), (5.2, "hook", None), (7.0, "let", None)]

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if not w:
            return
        if what == "clamp":
            w.say("p_rigger", 0.8)
        elif what == "loose":
            w.say("p_fight")
            w.feel("anger", 0.7, "I nearly had one of its claws off")
        elif what == "stun":
            w.body(glitch=0.5)
            p.fx(s, "zap")
        elif what == "hook":
            c["hung"] = 1
            w.feel("fear", 0.8, "there is a hook in the back of my neck")
            w.remember("mounted", "they hung me on a line by the neck")

    def done(self, p, s, r, c):
        c["hung"] = 1
        p.out(c, s, "r1")


class Strapper(Work):
    room = 0

    def begin(self, p, s, c, port, rng):
        if c["k"] != "unit":
            return "tote", 2.6, [(1.4, "tag", None)]
        return _pick(rng, "strap", "strap_jaw", "strap_blind"), 5.4, [(0.8, "set", None), (1.6, "one", None), (2.5, "two", None), (3.5, "tight", None), (4.4, "tag", None)]

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if what == "tight" and w:                                                          # (some have their eyes bound as well: they turn round to look.  Some their mouths)
            c["strap"] = {"strap_blind": 2, "strap_jaw": 3}.get(r.get("name"), 1)
            p.ch(c)
            w.say("p_strapper")

    def done(self, p, s, r, c):
        if c["k"] == "unit":
            c["strap"] = c.get("strap") or 1
        p.out(c, s, "b1")


# ================================================================================================ the line
class Turnout(Work):
    """Everything they have, one thing at a time: what will sell goes one way, what will not the other."""
    room = 0

    def begin(self, p, s, c, port, rng):
        w = p.who(c)
        had = p.belongings(c)
        if not had:
            return "frisk", 3.4, [(1.0, "pat", None), (2.4, "none", None)]
        n = min(9, len(had))
        order = list(range(len(had)))
        rng.shuffle(order)
        step = 0.95 if n < 6 else 0.75
        beats = [(1.3 + i * step, "take", order[i]) for i in range(n)]
        t = 1.3 + n * step
        return _pick(rng, "strip", "strip_low", "strip_spin"), t + 2.4, beats + [(t + 0.5, "shake", order[n:]), (t + 1.8, "none", None)] + ([(0.5, "ask", None)] if w else [])

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if what == "ask" and w:
            w.say("p_turnout")
        elif what == "take":
            it = p.strip(c, 1)
            if it:
                p.sort_goods(s, it, c)
                if w and it[0].get("k", "").startswith("cloth:"):
                    w.feel("embarrassment", 0.5, "they are taking my things off me in front of everybody")
        elif what == "shake":
            it = p.strip(c, 99)
            if it:
                p.sort_goods(s, it, c)
        elif what == "none" and w and r["name"] != "frisk":
            w.say("p_turnout_end", 0.7)
            w.remember("robbed", "a machine went through my pockets and kept what it liked")

    def done(self, p, s, r, c):
        p.goods_out(s)
        p.out(c, s, "r2")


class Burner(Work):
    room = 3
    voice = 0

    def begin(self, p, s, c, port, rng):
        return _pick(rng, "burn", "burn_slow"), 4.4, [(1.0, "in", None), (1.8, "catch", None)]

    def done(self, p, s, r, c):
        s["ash"] = s.get("ash", 0) + len(c.get("items") or ())
        p.gone(c)


class Bleeder(Work):
    room = 0

    def begin(self, p, s, c, port, rng):
        return _pick(rng, "bleed", "bleed_high", "bleed_two"), 9.2, [(1.4, "spike", None), (2.4, "run", None), (7.4, "dry", None), (8.3, "seal", None)]

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if what == "spike" and w:
            w.say("p_bleeder")
        elif what == "dry":
            if w:
                w.body(coolant=0.12, leak=0.0)
                w.feel("fear", 0.4, "I am running dry")
            for q in getattr(p, "kin", {}).get("tank", ()):              # (a great works keeps it behind glass, up in the roof: stations2.py Tank)
                q["lv"] = min(100.0, q.get("lv", 70.0) + 1.8)
            s["jar"] = round((s.get("jar", 0.0) + 0.34), 2)
            if s["jar"] >= 1.0:
                s["jar"] -= 1.0
                p.stocked("coolant", 1)

    def done(self, p, s, r, c):
        p.out(c, s, "r3")


class Separator(Work):
    room = 0

    def begin(self, p, s, c, port, rng):
        w = p.who(c)
        if c["k"] == "unit" and w and w.torso is not None:
            return _pick(rng, "part", "part_slow"), 6.4, [(0.9, "grip", None), (2.2, "turn", None), (3.8, "off", None), (5.0, "by", None)]
        return "pass", 0.5, []

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if what == "grip" and w:
            w.say("p_separator")
        elif what == "off" and w:
            q = w.off("torso")
            if q is not None:
                s["body"] = p.make("part", part=q, nm=P.name(q), of=w.first, at=["s", s["id"], "held", "torso"])["id"]
                w.feel("sadness", 0.7, "that was my body")

    def done(self, p, s, r, c):
        p.out(c, s, "b2")
        b = p.c.get(s.pop("body", None) or "")
        if b:
            p.out(b, s, "b2")


class Assessor(Work):
    room = 0

    def begin(self, p, s, c, port, rng):
        return _pick(rng, "scan", "scan_slow", "scan_twice"), 6.4, [(0.8, "down", None), (3.0, "read", None), (4.6, "letter", None)]

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if what == "letter":
            g, q, why = C.grade(w) if w else (C.of_part(c["part"]), {c["part"]["s"]: c["part"]["q"]}, "")
            c["grade"], c["marks"] = g, q
            s["shows"] = g
            if w:
                w.ad["graded"] = g
                w.say("p_graded_well" if g in "AB" else "p_graded_ill", grade=g)
                w.feel("pride" if g == "A" else "sadness" if g in "DE" else "worry", 0.5, "a machine gave me %s %s" % ("an" if g in "AE" else "a", g))
                w.hist("graded %s" % g)

    def done(self, p, s, r, c):
        p.out(c, s, "r4")


class Peeler(Work):
    room = 0

    def begin(self, p, s, c, port, rng):
        w = p.who(c)
        sold = p.io(s, "sh") in p.e                                                                    # (where somebody has a use for shells nearly everybody's comes off)
        if (w and w.torso is not None or sold and c["k"] == "part" and c["part"]["q"] > 1) and (c.get("grade") in ("D", "E") or sold) and rng.random() < (0.85 if sold else 0.7):
            return _pick(rng, "peel", "peel_steam", "peel_brush"), 11.0, [(0.9, "shut", None), (1.9, "hot", None), (3.4, "brush", None), (7.4, "face", None), (9.6, "open", None)]
        return "pass", 0.8, []

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if not w:
            t = c.get("part")
            if what == "face" and t:
                if p.io(s, "sh") in p.e:
                    s["shell"] = p.make("shell", of=[P.look(dict(t, on={}))], nm="a shell", at=["s", s["id"], "held", "shell"])["id"]
                for q in [t] + list((t.get("on") or {}).values()):
                    if q and q["q"] > 1:
                        q["q"], q["hp"] = 1, 1.0
                c["bare"] = 1
                p.ch(c)
            return
        if what == "shut":
            w.say("p_peeler")
        elif what == "face":
            t = w.torso
            for q in [w.head, t] + list((t.get("on") or {}).values() if t else ()):
                if q and q["q"] > 1:
                    q["q"], q["hp"] = 1, 1.0
            c["bare"] = 1
            if t is not None and p.io(s, "sh") in p.e:                                                  # (where somebody has a use for them they are kept)
                s["shell"] = p.make("shell", of=[P.look(dict(t, on={}))], nm="%s's shell" % w.first, who=w.first, at=["s", s["id"], "held", "shell"])["id"]
            w.hist("shell taken off")
            w.remember("peeled", "they took my face off with brushes")
            w.feel("fear", 0.7, "I can feel the air on the inside of my face")
            w.save()
            p.stocked("scrap_metal", 1)

    def done(self, p, s, r, c):
        k = p.c.get(s.pop("shell", None) or "")
        if k:
            p.out(k, s, "sh")
        p.out(c, s, "r5")


class Tip(Work):
    """What came on the cart, let down through the funnel."""
    voice = 0

    def idle(self, p, s, dt):
        if s["runs"] or not p.near:
            return
        s["wait"] = s.get("wait", 6.0) - dt
        to = p.lay.ed[p.io(s, "tp")]["join"]
        if s["wait"] <= 0 and len(p.e[to]) < 12 and p.count("part") < p.parts_most:
            s["wait"] = p.rng.uniform(26.0, 58.0)
            n = p.rng.choice((2, 3, 3, 4, 5))
            p.start(s, None, "tip", _pick(p.rng, "tip", "tip_jam", "tip_thump"), 3.0 + n * 0.9, [(2.0 + i * 0.9, "drop", None) for i in range(n)])

    def beat(self, p, s, r, c, what, arg):
        if what == "drop":
            from .. import maker as MK
            rng = p.rng
            q = MK.loose_part(rng, "torso" if rng.random() < 0.16 else rng.choice(LIMBS), wealth=0.3 + 0.4 * rng.random(), year=p.m.year())
            c2 = p.make("part", part=q, nm=P.name(q), by="cart")
            c2["grade"] = C.of_part(q)
            p.out(c2, s, "tp")


# ================================================================================================ what is to become of it
class Arbiter(Work):
    """Two things at once: one off the line, one off the belt.  Whoever there is no bench free for does not wait for one: they are handed up to
    the hooks under the roof, and those go to the Drop."""
    cap, room = 3, 0

    def takes(self, p, s, c, port):
        return not any(r["port"] == port for r in s["runs"]) and not any(h[1] == port for h in s["hold"])

    def begin(self, p, s, c, port, rng):
        to, why = self.judge(p, c, port, rng)
        c["to"], c["why"] = to, why
        arm = {"rail": 0, "belt": 1}.get(port, 3)
        nm = _pick(rng, "turn", "turn_long", "turn_drop", "turn_shake")
        k = 1.6 if nm == "turn_long" else 0.0
        b = [(1.0, "take", None), (2.4, "up", None), (3.4, "look", None), (4.8 + k, "say", to)]
        if to == "x":                                                                              # (from hand to hand, and up)
            return "%s_%d" % (nm, arm), 9.6 + k, b + [(5.8 + k, "pass", None), (8.4 + k, "place", to)]
        return "%s_%d" % (nm, arm), 7.4 + k, b + [(6.4 + k, "place", to)]

    @staticmethod
    def judge(p, c, port, rng):
        """(the edge it goes out by, why)."""
        pol = p.policy
        free = not (p.e["ru"] or p.st["unmaker"]["runs"] or p.st["unmaker"]["hold"] or p.st["unmaker"]["out"])          # (is there a bench?)
        over = "x" in p.e and p.room_on("x") and p.st["drop"]["on"] and p.st["compactor"]["on"]
        if c["k"] == "cube" or c["k"] == "flat":
            return "tr", "a cube is a cube"
        if c["k"] == "part":
            q = c["part"]
            if q["s"] == "torso" and any((q.get("on") or {}).values()):
                if not free and over:
                    return "x", "one too many: into the box"
                return "ru", "to be taken down to its pieces"
            return ("g", "sound: to the shop") if q["q"] >= 3 else ("tr", "worn: scrap")
        w = p.who(c)
        if not w:
            return "tr", "nobody in it"
        if c.get("keep"):
            return ("h", "somebody has asked for it") if w.torso is None else ("g", "somebody has asked for it: to the shop")
        if w.torso is None:
            if w.head["q"] <= 0 or w.head["q"] <= 1 and rng.random() < 0.5 or pol["heads"] == "crush":
                return "tr", "a head nobody would pay for"
            return "h", "to the vault"
        g = c.get("grade") or C.grade(w)[0]
        c["grade"] = g
        want = pol["good"] if g in "ABC" else pol["poor"]
        if want == "mix":
            want = rng.choice(("melt", "melt", "press", "drop", "shred", "unmake"))
        if want == "unmake":
            if free:
                return "ru", "sound: to be unmade with care" if g in "ABC" else "to be unmade quickly"
            if over:
                return "x", "sound, and one too many: there is no bench free"
            want = "melt"
        if want in ("drop", "hang", "press") and over and (want != "press" or rng.random() < 0.5):
            return "x", "whole, into the box"
        if want == "melt" and p.room_on("rf"):
            return "rf", "whole, into the pot"
        c["fate"] = "compactor" if want in ("press", "melt", "drop", "hang") else "shredder"
        return "tr", "whole, into the %s" % ("box" if c["fate"] == "compactor" else "teeth")

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if what == "look" and w:
            w.say("p_arbiter")
        elif what == "say":
            s["shows"] = [c.get("grade") or "", arg]
            if w:
                w.hist("sorted: %s" % c.get("why"))
                w.say({"ru": "p_told_unmade", "rf": "p_told_pot", "tr": "p_told_scrap", "h": "p_told_vault", "x": "p_told_over", "g": "p_told_vault"}.get(arg, "p_arbiter"), 0.85)
                w.feel("fear", {"rf": 1.0, "tr": 0.95, "ru": 0.7, "h": 0.4, "x": 0.9, "g": 0.2}.get(arg, 0.5), c.get("why") or "")

    def done(self, p, s, r, c):
        to = c.get("to") or "tr"
        c["hung"] = 1 if to in ("ru", "rf", "x") else 0
        if to in ("h",):
            c["strap"] = c.get("strap") or 1
        p.out(c, s, to)


class Unmaker(Work):
    """Joint by joint, each piece laid where it goes: a claw on the wrist, the arm drawn out straight, a tool in the joint, and off."""
    room = 0

    def begin(self, p, s, c, port, rng):
        w = p.who(c)
        t0 = w.torso if w else c.get("part")
        on = [q for q in LIMBS if t0 and (t0.get("on") or {}).get(q)]
        order = list(on)
        style = _pick(rng, "arms_first", "legs_first", "corners", "any")
        if style == "arms_first":
            order.sort(key=lambda q: (not q.endswith("arm"), rng.random()))
        elif style == "legs_first":
            order.sort(key=lambda q: (not q.endswith("leg"), rng.random()))
        elif style == "corners":
            order.sort(key=lambda q: ("r_arm", "l_leg", "l_arm", "r_leg").index(q))
        else:
            rng.shuffle(order)
        quick = c.get("grade") in ("D", "E")
        t, beats = 1.7, [(1.0, "seize", None)]
        for q in order:
            k = (0.62 if quick else 1.0) * rng.uniform(0.92, 1.1)                                    # (no two joints give at the same moment)
            hold, cut, off, lay = t + 0.95 * k, t + 1.75 * k, t + (3.1 if not quick else 2.7) * k, t + (5.1 if not quick else 4.7) * k
            beats += [(hold, "hold", q), (cut, "cut", q), (off, "off", q), (lay, "lay", q)]
            t = lay + 0.25
        if w:
            beats += [(t + 1.1, "crown", None), (t + 2.6, "head", None), (t + 4.7, "lay_head", None)]
            t += 4.9
        beats += [(t + 1.7, "body", None)]
        return ("quick_" if quick else "care_") + style, t + 2.5, beats

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        rough = r["name"].startswith("quick")
        if what == "seize" and w:
            w.say("p_unmaker")
            w.feel("fear", 0.95, "it has me by the chest, and it is looking at my hands")
        elif what == "hold" and w:
            w.feel("fear", 1.0, "it has me by the %s" % ("wrist" if arg.endswith("arm") else "ankle"))
        elif what == "crown" and w:
            w.say("p_unmaker_crown", 0.7)
        elif what == "off":
            q = w.off(arg, rough) if w else P.detach(c["part"], arg)
            if q is not None:
                k = p.make("part", part=q, nm=P.name(q), of=w.first if w else None, at=["s", s["id"], "held", arg])
                k["grade"], k["to"] = C.of_part(q), "u1" if (arg.endswith("arm") if p.lay.st[s["id"]].get("limbs") else q["q"] >= 3) else "u2"
                p.ch(k)
                s.setdefault("held", {})[arg] = k["id"]
                if w:
                    w.say("p_unmaker_limb", 0.8, part=SLOT_NAMES[arg])
                    w.remember("limb", "a machine took my %s off and laid it on a belt" % SLOT_NAMES[arg], imp=0.95)
                p.ch(c)
        elif what == "lay":
            k = p.c.get((s.get("held") or {}).pop(arg, ""))
            if k:
                p.out(k, s, k.pop("to", "u2"))
        elif what == "head" and w:
            q = w.off("torso", rough)
            if q is not None:
                b = p.make("part", part=q, nm=P.name(q), of=w.first, at=["s", s["id"], "held", "torso"])
                s["trunk"] = b["id"]
                w.say("p_unmaker_head")
                w.remember("limb", "there is only my head now", imp=1.0)
                p.ch(c)
        elif what == "lay_head" and w:
            c["hung"], c["strap"] = 0, 1
            p.out(c, s, "u3")
        elif what == "body":
            b = p.c.get(s.pop("trunk", None) or "") or (c if c["k"] == "part" else None)
            if b:
                b["hung"] = 0
                p.out(b, s, "u4")

    def done(self, p, s, r, c):
        for k in list((s.pop("held", None) or {}).values()):
            if k in p.c:
                p.out(p.c[k], s, "u2")


class Gutter(Work):
    voice, room = 0, 0

    def begin(self, p, s, c, port, rng):
        if c["k"] != "part" or c.get("gut"):
            return "pass", 0.6, []
        return _pick(rng, "gut", "gut_hand", "gut_drum"), 11.6, [(1.6, "open", None), (3.0, "pull", None), (7.8, "cell", None), (9.8, "close", None)]

    def beat(self, p, s, r, c, what, arg):
        if what == "cell":
            q = c["part"]
            y = {"wire": 2 + int(q["q"] >= 3), "gear": 1}
            if q["q"] >= 2:
                y["power_cell"] = 1
            if q["q"] >= 3:
                y["servo_core"] = 1
            s["got"] = p.make("metal", **{"yield": y, "nm": "what was in it", "kg": 6.0, "at": ["s", s["id"], "held", "got"]})["id"]
            c["gut"] = 1
            q["q"], q["hp"] = 0, 1.0
            p.ch(c)

    def done(self, p, s, r, c):
        k = p.c.get(s.pop("got", None) or "")
        if k:
            p.out(k, s, "v2")
        p.out(c, s, "v1")


class Points(Work):
    voice, room = 0.4, 0

    def begin(self, p, s, c, port, rng):
        fate = c.get("fate")
        if fate is None:
            fate = "shredder" if c["k"] in ("flat",) else "compactor" if c["k"] == "cube" or c["k"] == "part" and c["part"]["s"] == "torso" and rng.random() < 0.6 else rng.choice(("compactor", "shredder"))
        for a, b in ((fate, "shredder" if fate == "compactor" else "compactor"),):
            ea, eb = {"shredder": "s1", "compactor": "s2"}[a], {"shredder": "s1", "compactor": "s2"}[b]
            c["to"] = ea if p.room_on(ea) and p.st[a]["on"] else eb if c["k"] != "cube" and p.room_on(eb) and p.st[b]["on"] else ea
        return "kick_l" if c["to"] == "s1" else "kick_r", 1.4, [(0.5, "kick", c["to"])]

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if w:
            w.say("p_points_l" if arg == "s1" else "p_points_r", 0.6)

    def done(self, p, s, r, c):
        p.out(c, s, c["to"])


# ================================================================================================ heads
SHELVES = 40


class Vault(Work):
    """Kept.  Some are switched off; most are not, because it is one more thing to do."""
    room = 2

    def takes(self, p, s, c, port):
        return c["k"] == "unit" and len(s.setdefault("shelf", {})) < SHELVES and not s["hold"] and not s["runs"]

    def begin(self, p, s, c, port, rng):
        free = [i for i in range(SHELVES) if str(i) not in s["shelf"]]
        n = rng.choice(free) if free else 0
        c["bay"] = n
        return _pick(rng, "store", "store_high"), 6.0, [(0.7, "door", None), (2.2, "lift", n), (4.6, "in", n)]

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if what == "in" and r["name"].startswith("store"):
            s["shelf"][str(arg)] = [c["id"], round(p.now() + DAY * p.rng.uniform(0.8, 5.0), 1)]
            if w:
                if p.rng.random() < 0.3 and p.policy["heads"] != "awake":
                    w.say("p_vault_off")
                    w.ad["off"] = True
                    w.body(unconscious=True)
                    w.hist("switched off, and shelved")
                else:
                    w.say("p_vault", count=int(arg) + 1)
                    w.hist("shelved in the vault")
                w.save()
                p.ch(c)
        elif what == "out":
            s["shelf"].pop(str(arg), None)

    def done(self, p, s, r, c):
        if r["name"].startswith("store"):
            c["at"] = ["b", "vault", c.get("bay", 0)]
            p.moved(c)
        else:
            c["strap"] = c.get("strap") or 1
            p.out(c, s, r["to"])

    def idle(self, p, s, dt):
        s.setdefault("shelf", {})
        if s["runs"] or s["hold"] and p.rng.random() < 0.5:
            return
        ask = s.setdefault("ask", [])
        while ask:
            cid, to = ask[0]
            n = next((k for k, v in s["shelf"].items() if v[0] == cid), None)
            if n is None or cid not in p.c:
                ask.pop(0)
                continue
            if not p.room_on(to):
                return
            ask.pop(0)
            return self.fetch(p, s, cid, n, to)
        s["t"] = s.get("t", 5.0) - dt
        if s["t"] > 0:
            return
        s["t"] = 9.0 if p.near else 30.0
        now, due = p.now(), None
        full = len(s["shelf"]) > SHELVES * 0.62
        for k, (cid, day) in s["shelf"].items():
            if (now >= day or full and p.rng.random() < 0.12) and cid in p.c and not p.c[cid].get("keep"):
                due = (cid, k)
                break
        if due and p.room_on("m1") and not p.st["oculist"]["runs"]:
            w = p.who(p.c[due[0]])
            if w and w.ad.get("off"):
                w.ad["off"] = False                                                                 # (it is woken for it: the needles want somebody at home)
                w.body(unconscious=False)
                w.save()
            self.fetch(p, s, due[0], due[1], "m1")

    @staticmethod
    def fetch(p, s, cid, n, to):
        r = p.start(s, cid, "in", _pick(p.rng, "fetch", "fetch_long"), 6.4, [(1.0, "find", n), (3.2, "out", n), (5.6, "door", to)])
        r["to"] = to
        w = p.who(p.c[cid])
        if w:
            w.say({"m1": "p_called_down", "vr": "p_called_new", "vt": "p_called_desk"}.get(to, "p_called_down"))


class Oculist(Work):
    room = 0

    def begin(self, p, s, c, port, rng):
        w = p.who(c)
        if not w or c.get("blind"):
            return "pass", 0.6, []
        return _pick(rng, "eyes_lr", "eyes_rl"), 9.4, [(0.9, "hold", None), (2.0, "lids", None), (3.6, "one", None), (5.8, "two", None), (7.8, "tray", None)]

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if not w:
            return
        if what == "lids":
            w.say("p_oculist")
        elif what == "two":
            c["blind"] = 1
            w.ad["blind"] = 1
            w.say("p_blind")
            w.remember("blinded", "they took my eyes out and put them in a tray", imp=1.0)
            w.feel("fear", 0.9, "it has gone dark and I am still here")
            w.save()
            p.ch(c)
            p.stocked("lens", 2)

    def done(self, p, s, r, c):
        p.out(c, s, "m2")


class Reader(Work):
    room = 0

    def begin(self, p, s, c, port, rng):
        w = p.who(c)
        if not w or not w.awake():
            return "pass", 0.6, []
        return _pick(rng, "read", "read_fast", "read_back"), 13.0, [(1.4, "needles", None), (3.0, "run", 0), (5.4, "run", 1), (7.8, "run", 2), (11.0, "cut", None)]

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if not w:
            return
        if what == "needles":
            w.say("p_reader")
        elif what == "run":
            t = p.memory_of(w)
            if t:
                s.setdefault("tape", []).append([w.first, t])
                del s["tape"][:-14]
                s["shows"] = t[:120]
                w.say("p_reader_run", text=t[:90])
        elif what == "cut":
            w.ad["left"] = round(max(0.05, float(w.ad.get("left", 1.0)) * 0.4), 3)
            w.save(looks=False)
            p.stocked("memory", 1, of=w)

    def done(self, p, s, r, c):
        p.out(c, s, "m3")


class Lattice(Work):
    """The end of them, if they are lucky."""
    room = 0

    def begin(self, p, s, c, port, rng):
        w = p.who(c)
        if not w:
            return "pass", 0.6, []
        return _pick(rng, "lift", "lift_two"), 12.0, [(1.2, "saw", None), (4.8, "crown", None), (7.6, "lift", None), (9.8, "out", None)]

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if what == "saw" and w:
            w.say("p_lattice")
        elif what == "crown" and w:
            w.say("p_lattice_last")
        elif what == "lift" and w:
            h = dict(w.head, q=0, hp=1.0)
            p.end(c, "had the lattice lifted out")
            c.update({"k": "part", "part": h, "nm": "an empty head", "lid": 1})
            c.pop("aid", None)
            p.ch(c)
        elif what == "out":
            p.stocked("persona_lattice", 1)

    def done(self, p, s, r, c):
        p.out(c, s, "m4")


# ================================================================================================ small
class Jaw(Work):
    room = 0
    voice = 1

    def begin(self, p, s, c, port, rng):
        nm = _pick(rng, "crush", "crush_slow", "crush_tease") if p.who(c) else _pick(rng, "crush", "crush_slow")
        k = {"crush": 0.0, "crush_slow": 2.0, "crush_tease": 3.6}[nm]
        b = [(1.4, "drop", None), (3.0 + k * 0.3, "touch", None), (4.6 + k, "first", None), (6.6 + k, "second", None), (8.4 + k, "flat", None), (10.0 + k, "up", None)]
        if nm == "crush_tease":
            b.append((3.4, "stop", None))
        return nm, 11.6 + k, sorted(b, key=lambda q: q[0])

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if what == "touch" and w:
            w.say("p_jaw")
        elif what == "stop" and w:
            w.say("p_jaw_stop")
        elif what == "second" and w:
            p.end(c, "put under the press")
            c.pop("aid", None)
        elif what == "flat":
            p.flatten(c)

    def done(self, p, s, r, c):
        p.out(c, s, "f1")


class Shredder(Work):
    cap, room = 2, 0
    voice = 1

    def begin(self, p, s, c, port, rng):
        big = c["k"] in ("unit", "cube") or c["k"] == "part" and c["part"]["s"] == "torso"
        d = (9.0 if c["k"] == "unit" and p.big(c) else 6.5) if big else 4.2
        return _pick(rng, "feet", "side", "catch") if big else _pick(rng, "quick", "bounce"), d, [(0.5, "fall", None), (1.1, "bite", None), (d * 0.62, "gone", None), (d - 0.4, "through", None)]

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if what == "fall" and w:
            w.say("p_shredder")
        elif what == "gone":
            if w:
                p.end(c, "put through the shredder")
                c.pop("aid", None)
        elif what == "through":
            p.shred(c)

    def done(self, p, s, r, c):
        p.out(c, s, "k0")


class Magnet(Work):
    cap, room = 2, 3
    voice = 0

    def begin(self, p, s, c, port, rng):
        return _pick(rng, "sort", "sort_rattle"), 4.2, [(2.0, "split", None)]

    def beat(self, p, s, r, c, what, arg):
        y = dict(c.get("yield") or {})
        iron = {k: y.pop(k) for k in ("scrap_metal",) if k in y}
        c["yield"], c["nm"] = iron or {"scrap_metal": 1}, "iron"
        if y:
            s.setdefault("lets", []).append(p.make("metal", **{"yield": y, "nm": "what the magnet let by", "kg": 2.0, "at": ["s", s["id"], "held", "lets"]})["id"])

    def done(self, p, s, r, c):
        for k in s.pop("lets", None) or ():
            if k in p.c:
                if p.io(s, "k4") in p.e:
                    p.out(p.c[k], s, "k4")
                else:                                                       # (no tube: a bin on wheels, and somebody who empties it)
                    for a, n in (p.c[k].get("yield") or {}).items():
                        p.stocked(a, n)
                    p.gone(p.c[k], "store")
        p.out(c, s, "k1")


class Elevator(Work):
    cap, room = 2, 3
    voice = 0

    def begin(self, p, s, c, port, rng):
        return "scoop", 1.6, [(0.8, "scoop", None)]

    def done(self, p, s, r, c):
        p.out(c, s, "k2")


class Crucible(Work):
    """The pot.  What comes down the spout goes in with a noise.  What comes on a hook is let down."""
    room = 3
    voice = 1

    def takes(self, p, s, c, port):
        return (port == "feed" or not s["hold"] and not s["runs"]) and len(s["hold"]) + len(s["runs"]) < 4 and not p.mate(s, "ladle").get("dips")

    def begin(self, p, s, c, port, rng):
        if port == "feed":
            return "feed", 2.2, [(1.0, "in", None)]
        nm = _pick(rng, "dip", "dip_slow", "dip_stop")
        k = {"dip": 0.0, "dip_slow": 4.0, "dip_stop": 2.6}[nm]
        b = [(1.2, "door", None), (3.6, "warm", None), (5.6 + k, "feet", None), (8.4 + k, "waist", None), (10.8 + k, "under", None), (13.4 + k, "gone", None), (14.6 + k, "shut", None)]
        if nm == "dip_stop":
            b.append((4.6, "stop", None))
        return nm, 15.6 + k, sorted(b, key=lambda q: q[0])

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if what == "in":
            s["bath"] = round(s.get("bath", 30.0) + float(c.get("kg") or 4.0), 1)
        elif what == "warm" and w:
            w.say("p_crucible")
        elif what == "stop" and w:
            w.say("p_crucible_stop")
        elif what == "feet" and w:
            w.say("p_crucible_feet")
        elif what == "waist" and w:                                                                 # (they are under by then: nobody sees them go)
            for q in ("l_leg", "r_leg"):
                w.off(q, 1)
            p.ch(c)
        elif what == "under" and w:
            kg = C.kilos(c, w)
            p.end(c, "let down into the pot")
            c["kg"] = kg
            c.pop("aid", None)
        elif what == "gone":
            s["bath"] = round(s.get("bath", 30.0) + float(c.get("kg") or 40.0), 1)

    def done(self, p, s, r, c):
        p.gone(c)


class Ladle(Work):
    voice = 0

    def idle(self, p, s, dt):
        cr, ca = p.mate(s, "crucible"), p.mate(s, "caster")
        if s["runs"] or cr.get("bath", 30.0) < (70.0 if p.near else 60.0) or cr["runs"] or cr["hold"] or ca.get("full", 0) > 0 or not ca["on"]:
            return
        s["wait"] = s.get("wait", 4.0) - dt
        if s["wait"] > 0:
            return
        s["wait"] = p.rng.uniform(16.0, 34.0)
        s["dips"] = 1
        nm = _pick(p.rng, "pour", "pour_slop", "pour_thin")
        p.start(s, None, "x", nm, 31.0, [(1.6, "door", None), (4.8, "fill", None), (8.6, "clear", None), (15.0, "over", None), (17.0, "tilt", None), (18.2, "stream", None), (25.6, "stop", None), (30.0, "home", None)])

    def beat(self, p, s, r, c, what, arg):
        cr, ca = p.mate(s, "crucible"), p.mate(s, "caster")
        if what == "fill":
            s["kg"] = min(120.0, round(cr.get("bath", 30.0) - 25.0, 1))
            cr["bath"] = round(cr["bath"] - s["kg"], 1)
        elif what == "clear":
            s["dips"] = 0
        elif what == "stop":
            ca["full"] = int(clamp(round(s.get("kg", 60.0) / p.bar), 2, 12))
            ca["set"] = p.now() + 6.0
            s["kg"] = 0


class Caster(Work):
    voice = 0

    def idle(self, p, s, dt):
        if s["runs"] or not s.get("full") or p.now() < s.get("set", 0.0) or not p.room_on(p.io(s, "n1")):
            return
        p.start(s, None, "x", "knock", 2.6, [(1.2, "knock", None)])

    def beat(self, p, s, r, c, what, arg):
        s["full"] = max(0, s.get("full", 0) - 1)
        k = p.rng.choice(("steel_ingot", "iron_ingot", "iron_ingot"))
        p.out(p.make("ingot", item=k, nm=I.name_of(I.make(k)), kg=9.0, lid=1), s, "n1")


class Quench(Work):
    room = 3
    voice = 0

    def begin(self, p, s, c, port, rng):
        return _pick(rng, "dunk", "dunk_long"), 3.4, [(0.6, "in", None), (2.6, "out", None)]

    def done(self, p, s, r, c):
        c.pop("lid", None)
        p.out(c, s, "n2")


class Hoist(Work):
    room = 2
    voice = 0

    def begin(self, p, s, c, port, rng):
        return "cage", 1.2, []

    def done(self, p, s, r, c):
        p.out(c, s, "n3")


class Forge(Work):
    """An ingot goes in, and an arm comes out.  It has never been anybody's."""
    voice = 0

    def takes(self, p, s, c, port):
        return c["k"] == "ingot" and super().takes(p, s, c, port)

    def begin(self, p, s, c, port, rng):
        return _pick(rng, "arm", "leg", "arm"), 9.6, [(1.4, "heat", None), (3.0, "blow", 0), (4.1, "blow", 1), (5.2, "blow", 2), (6.6, "blow", 3), (8.2, "trim", None)]

    def beat(self, p, s, r, c, what, arg):
        if what == "trim":
            rng = p.rng
            slot = rng.choice(("l_arm", "r_arm") if r["name"] == "arm" else ("l_leg", "r_leg"))
            q = P.make(rng.choice(("basic", "basic", "labor")), rng.randrange(K.N_MODELS), slot, rng.choice((3, 4, 4)), None, "RW%02d-%04d" % (p.m.year() % 100, rng.randint(1, 9999)), p.m.year())
            c.update({"k": "part", "part": q, "nm": P.name(q), "grade": C.of_part(q)})
            c.pop("item", None)
            p.ch(c)

    def done(self, p, s, r, c):
        p.out(c, s, "g3")


class Compactor(Work):
    """Three walls.  Whoever is in it is in it still when it opens."""
    room = 6
    voice = 1

    def takes(self, p, s, c, port):
        """Nothing gets in while the walls are moving, or while there is somebody on the way down."""
        if port == "drop":
            return True
        if s["runs"] or len(s["hold"]) >= 5 or p.mate(s, "drop").get("runs"):
            return False
        L = [p.c.get(h[0]) for h in s["hold"]]
        return not L if c["k"] == "cube" else not any(q is None or q["k"] in ("unit", "cube") for q in L)

    def ready(self, p, s, dt):
        """Somebody goes in at once, with whatever is lying in it.  Arms and legs by themselves it saves up until there is a boxful."""
        s["hold"].sort(key=lambda h: (p.c.get(h[0]) or {}).get("k") != "unit")
        L = [p.c.get(h[0]) for h in s["hold"]]
        if p.mate(s, "drop").get("runs"):
            return False
        if not L or any(q is None or q["k"] in ("unit", "cube") for q in L[:1]) or len(L) >= 5:
            s["since"] = 0.0
            return True
        s["since"] = s.get("since", 0.0) + dt
        if s["since"] > 18.0:
            s["since"] = 0.0
            return True
        return False

    def begin(self, p, s, c, port, rng):
        if c["k"] == "cube":
            return "pass", 1.0, []
        with_ = []
        for h in list(s["hold"]):                                                                # (loose things go in several at a time, or with whoever is in there)
            q = p.c.get(h[0])
            if q and q["k"] in ("part", "flat") and len(with_) < 4:
                s["hold"].remove(h)
                with_.append(q["id"])
        s["with"] = with_
        o = _pick(rng, "xzy", "zxy", "yxz")
        parts = p.parts_in(c)
        for k in with_:
            parts = parts + p.parts_in(p.c[k])
        return "press_" + o, 15.4, [(1.2, "lid", C.edge_of(parts)), (3.0, "one", o[0]), (6.2, "two", o[1]), (9.6, "three", o[2]), (12.4, "hold", None), (14.2, "door", None)]

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if what == "lid" and w:
            w.say("p_compactor")
        elif what == "one" and w:
            w.say("p_compactor_one")
            w.feel("fear", 1.0, "the wall is moving")
        elif what == "hold":                                                                        # (all three of them are as far in as they go)
            p.cube(c, [p.c[k] for k in s.pop("with", None) or () if k in p.c])
        elif what == "door":
            w = p.who(c)
            if w:
                w.say("p_cubed")

    def done(self, p, s, r, c):
        for k in s.pop("with", None) or ():
            if k in p.c:
                s["hold"].append([k, "top"])
        p.out(c, s, "q1")


class Drop(Work):
    """A hook that opens.  It is over a hole in the deck, and under the hole is the Compactor, with its lid up."""
    room, voice = 0, 1

    def ready(self, p, s, dt):
        """Not before the box is empty: until then whoever is on the hook hangs over it, and can see in."""
        k = p.mate(s, "compactor")
        return k["on"] and not k.get("broken") and not k["runs"] and not any((p.c.get(h[0]) or {}).get("k") in ("unit", "cube") for h in k["hold"]) and len(k["hold"]) < 4

    def begin(self, p, s, c, port, rng):
        w = p.who(c)
        t = w.torso if w else c.get("part")
        hands = bool(t) and any((t.get("on") or {}).get(q) for q in ("l_arm", "r_arm"))
        if w and w.awake() and hands and rng.random() < 0.42:                                        # (some of them have hold of it when it opens)
            return "cling", 10.4, [(0.8, "over", None), (2.0, "open", None), (2.1, "cling", None), (4.4, "shake", None), (6.0, "shake", None), (7.0, "slip", None), (8.1, "edge", None), (9.3, "in", None)]
        if rng.random() < 0.3:
            return "tease", 8.0, [(0.8, "over", None), (1.6, "click", None), (3.2, "click", None), (4.6, "open", None), (5.7, "edge", None), (6.9, "in", None)]
        return _pick(rng, "drop", "drop_spin", "drop_late"), 5.6, [(0.8, "over", None), (2.1, "open", None), (3.2, "edge", None), (4.5, "in", None)]

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if what == "over" and w:
            w.say("p_drop")
            w.feel("fear", 1.0, "there is a box under me, and it is open")
        elif what == "cling" and w:
            w.say("p_drop_cling")
        elif what == "open":
            c["hung"] = 0
            p.through()
            if w:
                w.say("p_drop_fall")
                w.hist("let fall through a hole in the floor, into a box")
                w.remember("dropped", "the hook opened, and I went down through a hole in the floor into a box", imp=1.0)
                w.save()
        elif what == "edge":
            t = w.torso if w else c.get("part")
            on = [q for q in LIMBS if t and (t.get("on") or {}).get(q)]
            if on and p.rng.random() < 0.34:                                                        # (the rim of the hatch takes something off some of them.  It goes in too)
                slot = p.rng.choice(on)
                q = w.off(slot, 1) if w else P.detach(t, slot)
                if q is not None:
                    box = p.mate(s, "compactor")
                    k = p.make("part", part=q, nm=P.name(q), of=w.first if w else None, at=["s", box["id"], "in"])
                    k["grade"] = C.of_part(q)
                    box["hold"].append([k["id"], "drop"])
                    p.ch(c)

    def done(self, p, s, r, c):
        c["hung"] = 0
        p.enter(c, p.mate(s, "compactor")["id"], "drop")


class Stacker(Work):
    room = 0
    voice = 0.6

    def takes(self, p, s, c, port):
        return not s["hold"] and not s["runs"] and len(s.setdefault("bays", {})) < len(p.lay.bays["stacker"]) - 2

    def begin(self, p, s, c, port, rng):
        n = self.free(p, s)
        c["bay"] = n
        return _pick(rng, "stack", "stack_swing"), 9.0, [(1.6, "grab", None), (3.0, "lift", None), (7.0, "set", n)]

    @staticmethod
    def free(p, s):
        """The next place on the stack: on the floor, or on something."""
        bays, have = p.lay.bays["stacker"], s.setdefault("bays", {})
        at = {b: i for i, b in enumerate(bays)}
        ok = [i for i, b in enumerate(bays) if str(i) not in have and (b[1] == 0 or str(at.get((b[0], b[1] - 1, b[2]))) in have)]
        return min(ok, key=lambda i: bays[i][1] * 3 + p.rng.random() * 4.0) if ok else 0

    def beat(self, p, s, r, c, what, arg):
        if what == "set":
            s["bays"][str(arg)] = c["id"]
            p.block(arg, True)
            w = p.who(c)
            if w:
                w.say("p_stacked", 0.8)
        elif what == "off":
            s["bays"].pop(str(arg), None)
            p.block(arg, False)

    def done(self, p, s, r, c):
        if r["name"].startswith("stack"):
            c["at"] = ["b", "stacker", c.get("bay", 0)]
            c["day"] = round(p.now() + DAY * p.rng.uniform(0.5, 3.0), 1)
            p.moved(c)
        else:
            p.out(c, s, "q2")

    def idle(self, p, s, dt):
        bays = s.setdefault("bays", {})
        if s["runs"] or s["hold"]:
            return
        s["t"] = s.get("t", 20.0) - dt
        if s["t"] > 0:
            return
        L = p.lay.bays["stacker"]
        at = {b: i for i, b in enumerate(L)}
        now, full = p.now(), len(bays) > len(L) * 0.34
        s["t"] = (p.rng.uniform(12.0, 26.0) if full else p.rng.uniform(30.0, 70.0)) if p.near else 60.0
        for k, cid in sorted(bays.items(), key=lambda q: (p.c.get(q[1]) or {}).get("day", 0.0)):
            b = L[int(k)]
            if cid not in p.c:
                bays.pop(k)
                p.block(int(k), False)
                return
            if str(at.get((b[0], b[1] + 1, b[2]))) in bays or not (now >= p.c[cid].get("day", 0.0) or full):
                continue
            if not p.room_on("q2"):
                return
            p.start(s, cid, "x", _pick(p.rng, "take", "take_swing"), 8.0, [(2.4, "grab", None), (3.4, "off", int(k)), (6.8, "down", None)])
            w = p.who(p.c[cid])
            if w:
                w.say("p_unstacked")
            return


class Resurrector(Work):
    """A head somebody still remembers being, on what was left of four others."""
    room = 1
    voice = 1

    def takes(self, p, s, c, port):
        return port == "part" or port == "head" and not s["hold"] and not s["runs"]

    def begin(self, p, s, c, port, rng):
        if c["k"] == "part":
            s.setdefault("bench", []).append(c["part"])
            return "lay", 1.0, []
        order = [q for q in ("l_leg", "r_leg", "l_arm", "r_arm")]
        rng.shuffle(order)
        beats = [(1.2, "clamp", None), (3.4, "body", None)] + [(5.6 + i * 3.6, "limb", q) for i, q in enumerate(order)]
        t = 5.6 + 4 * 3.6
        return _pick(rng, "make", "make_down"), t + 7.0, beats + [(t + 1.0, "light", None), (t + 3.6, "raise", None), (t + 6.0, "stand", None)]

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if not w:
            return
        B = s.setdefault("bench", [])
        if what == "body":
            q = next((x for x in B if x["s"] == "torso"), None)
            if q is not None and w.torso is None:
                B.remove(q)
                w.ad["parts"]["torso"] = q
                w.save()
                p.ch(c)
                p.tell("st", s["id"], p.view_st(s))
        elif what == "limb" and w.torso is not None:
            q = next((x for x in B if x["s"] == arg), None)
            if q is not None and not P.attach(w.torso, arg, q):
                B.remove(q)
                w.save()
                p.ch(c)
                p.tell("st", s["id"], p.view_st(s))
        elif what == "light":
            w.ad.update({"off": False, "blind": None})
            w.body(unconscious=False, coolant=1.0, charge=1.0, glitch=0.0)
            w.say("p_new")
            w.hist("put together again out of other people, to be sold")
            w.remember("remade", "they put me on a body that was made of four people, and I am one of them", v=-0.3, imp=1.0)
        elif what == "raise":
            w.say("p_new_arm")

    def done(self, p, s, r, c):
        if c["k"] == "part":
            p.gone(c)
            return p.tell("st", s["id"], p.view_st(s))
        p.for_sale(c)


WORK = {"scale": Scale(), "rigger": Rigger(), "strapper": Strapper(), "turnout": Turnout(), "burner": Burner(), "bleeder": Bleeder(), "separator": Separator(), "assessor": Assessor(), "peeler": Peeler(), "tip": Tip(),
        "arbiter": Arbiter(), "unmaker": Unmaker(), "gutter": Gutter(), "points": Points(), "vault": Vault(), "oculist": Oculist(), "reader": Reader(), "lattice": Lattice(), "jaw": Jaw(), "shredder": Shredder(),
        "magnet": Magnet(), "elevator": Elevator(), "crucible": Crucible(), "ladle": Ladle(), "caster": Caster(), "quench": Quench(), "hoist": Hoist(), "forge": Forge(), "compactor": Compactor(), "drop": Drop(), "stacker": Stacker(),
        "resurrector": Resurrector(), "mains": Work()}


def client():
    """What the browser needs of them (App.registry)."""
    return {k: {"label": d["label"], "words": d["words"]} for k, d in KIND.items()}


assert random and set(WORK) == set(KIND)
__all__ = ["KIND", "WORK", "Work", "SHELVES", "client"]
