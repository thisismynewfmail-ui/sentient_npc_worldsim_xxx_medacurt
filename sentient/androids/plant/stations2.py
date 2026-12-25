"""The machines of the great works of a metropolis (grand.py): what they are, and what they do, beat by beat.  stations.py says how that is written
down; these are more of the same table.

In the works of a city they take androids apart.  Here they make something of them:

    whole ones          the Roundabout, the Window, the Rosette (six at a time), the Chandelier (six at a time, into the Well), the Pinning Bed, the Calender, the Kiln
    what they looked like   the Face Lift, the Drying Ring, the Tailor
    what was in their heads the Voice Drawer, the Choir Frame, the Quorum Press
    their hands         the Handshake, the Row           what pulled them     the Stringer, the Maypole            their legs    the Walking Wheel, the Crankshaft
    and to move, burn and send off what is left: the Magpie and its bay, the Skip, the Boiler, the Lungs, the Dynamo, the blue tanks, the Packer, the Dock

and one bench where those are put together who work there.  What comes of it is in WARES.  Several of them have more than one at a time in them, each a step
further on: those keep time by a clock of their own (`Clocked`), and somebody new gets on only when it stands.
"""
from ...core.rng import clamp
from ...items import items as I
from .. import LIMBS, SLOT_NAMES
from .. import parts as P
from . import cargo as C
from .stations import KIND, WORK, Work, _pick

# what is made here, besides cubes and bars: key -> (the item it is, how many, what it is called on the crate)
WARES = {
    "face": ("cloth:second_face", 1, "Second Face"),
    "carapace": ("cloth:carapace", 1, "Carapace"),
    "organ": ("b:k_throat_organ", 1, "Throat Organ"),
    "quorum": ("b:k_quorum", 1, "Quorum"),
    "rail": ("b:k_grasp_rail", 4, "Grasping Rail"),
    "sinew": ("b:k_sinew_hoist", 6, "Sinew Hoist"),
    "gait": ("b:k_gait_engine", 1, "Gait Engine"),
    "relief": ("b:k_relief", 1, "Relief"),
}


def names_of(W, most=3):
    """["Ada", "Sable 94", ...] as one says it: "Ada", "Ada and Sable 94", "Ada, Sable 94 and five more"."""
    W = [W] if isinstance(W, str) else [q for q in W or () if q]
    if len(W) <= 1:
        return W[0] if W else ""
    if len(W) <= most:
        return "%s and %s" % (", ".join(W[:-1]), W[-1])
    k = len(W) - most + 1
    return "%s and %s more" % (", ".join(W[:most - 1]), {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven"}.get(k, str(k)))


# what it says on the card in the shop, and which of a town's own shops takes them off the wagon (fancy.py; what each does out there: sim/made.py)
WARE_WORDS = {
    "face": "Boiled, dried, painted and strapped. Worn over one's own: whoever sees you do something has seen them do it.",
    "carapace": "The front of a chest, beaten to fit. It turns a blade as well as it ever did, which is a sore point.",
    "organ": "Seven throats on one bellows. It plays when it is asked, and by itself when the hour turns.",
    "quorum": "Eight minds in one jar. They know where everybody is, and take it in turns to say.",
    "rail": "A length of fence, with hands. It learns yours. It does not let go of other people's.",
    "sinew": "Rope, of a sort. It pulls. Take hold, and it will have you up the side of a house before you have thought better of it.",
    "gait": "Four legs on one shaft, walking into a coil. Androids near it do not run down.",
    "relief": "Somebody, under glaze. The eyes go after you. It says what it said last.",
}
SOLD = {"face": ("boutique", "clothier", "pawnshop", "barbershop"), "carapace": ("armory", "gunsmith", "smithy", "clothier"), "organ": ("music_hall", "carpentry", "museum", "market_hall"),
        "quorum": ("museum", "exchange", "library", "apothecary"), "rail": ("builders_guild", "masonry", "smithy", "general_store"), "sinew": ("general_store", "builders_guild", "explorers_lodge", "machine_shop"),
        "gait": ("machine_shop", "android_factory", "android_recycler", "factory"), "relief": ("jeweler", "glassworks", "boutique", "museum", "market_hall")}

KIND2 = {
    "wheel": dict(label="The Roundabout", words="a wheel under the roof with hooks on it, that swings whoever arrives round to one of the lines", feel="It is quite like the fair. You were at a fair once, holding the coats."),
    "facelift": dict(label="The Face Lift", words="eight brass petals that shut on a face, and open again with it", feel="It is warm in there. It smells of other people's powder. Something says 'hold still', in your own voice."),
    "facering": dict(label="The Drying Ring", words="ten hoops on a wheel, with a face stretched on each: they are warmed, painted, mended and strapped while they go round", feel="You go round, and there is nothing behind you."),
    "tailor": dict(label="The Tailor", words="a stake in the shape of a chest, four hammers, and a needle: a shell goes in and a breastplate comes out", feel="There is nobody in it to say."),
    "rosette": dict(label="The Rosette", words="a wheel with six arms, somebody on each: at every stop something is taken off, so that all six are done at once, and each can see the next two", feel="It turns by a sixth. You can see what happens at the next place. You can see what happens at the one after that. It has very good sight lines.", harm=(3.6, 0.2, 3.4, 30.0)),
    "voicer": dict(label="The Voice Drawer", words="a long hook, and patience: what one speaks with is drawn out through the mouth, still speaking", feel="You hear yourself say something, over there."),
    "choir": dict(label="The Choir Frame", words="eight pipes over a pair of bellows, a voice in each; each is struck and turned until it is true", feel="They want an A. You had thought you were an A."),
    "quorum": dict(label="The Quorum Press", words="a glass column with room for eight: what is lifted out of a head is set on top of the last one, and has to get along", feel="Somebody is in here. Somebody is in here with you. There are six of them, and they have been waiting for a seventh."),
    "grip": dict(label="The Handshake", words="a steel hand on a spring that is held out to every arm: those that take it firmly are good for something", feel="It has never been anybody's hand it shakes. It is only ever hands."),
    "row": dict(label="The Row", words="a trough in which forearms are stood up side by side and cast in at the wrist's other end; then a current is put through them, and they all take hold", feel="There is one on either side of you. They are holding on."),
    "stringer": dict(label="The Stringer", words="a lathe for arms and legs: the red cords that pulled them are hooked out one by one, and wound", feel="It goes slack a finger at a time."),
    "maypole": dict(label="The Maypole", words="eight bobbins that dance in and out round a post, and plait what is on them into a rope that still pulls", feel="Round, and in, and out, and round."),
    "truing": dict(label="The Walking Wheel", words="a drum on which legs are made to run, two by two, until it is seen whether they are lame", feel="They run very well. There is nobody on them to be out of breath."),
    "crank": dict(label="The Crankshaft", words="six legs bolted to one shaft, in a frame, and set going", feel="Left. Right. Left. Right. Left. Right."),
    "spreader": dict(label="The Pinning Bed", words="a steel bed with four little carriages on it, that draw out hands and feet, and magnets that hold them there", feel="It is only a pose, it says. People have paid a great deal to be done like this."),
    "calender": dict(label="The Calender", words="three pairs of rolls, each closer together than the last", feel="You had a front and a back. You had thought of them as different places.", harm=(2.2, 0.6, 2.6, 70.0)),
    "kiln": dict(label="The Enamel Kiln", words="a tunnel with fire along both sides: what goes in as plate comes out black, and shining, and with its eyes open", feel="It is only the glaze. It does not hurt. There is nothing left of it that could."),
    "skip": dict(label="The Skip", words="a wagon on a slope, that takes what the Teeth have done up to the lip of a pot and tips it in", feel="There is nobody left in it to say."),
    "well": dict(label="The Well", words="the great pot, under the room from which all of it is run: eleven metres across, and nobody has ever seen the bottom", feel="It is the brightest thing you have ever seen. It is the only thing you will ever have seen so close.", harm=(5.4, -2.2, 0.6, 120.0)),
    "chandelier": dict(label="The Chandelier", words="a ring with six hooks on it that hangs under the control room; when all six are taken it goes down", feel="You are facing five others. Nobody planned that. Somebody holds out a hand."),
    "magpie": dict(label="The Magpie", words="a magnet on a crane, that picks up arms and legs by the bunch", feel="Something has all of you by the metal."),
    "bay": dict(label="The Bay", words="where what is only scrap is let lie, for as long as it takes the Magpie to come back", feel="You are lying on somebody. Somebody is lying on you."),
    "recruit": dict(label="The Recruiting Bench", words="where those are put together who work here: nobody has ever applied", feel="They ask whether you would like to stay. They have already taken off everything you could have left with."),
    "boiler": dict(label="The Boiler", words="what nobody will buy is burned here, and drives the presses", feel="It smells of everybody's houses."),
    "lungs": dict(label="The Lungs", words="two chests as big as sheds that breathe on the fire", feel="In. ... Out."),
    "dynamo": dict(label="The Dynamo", words="a flywheel, brushes, blue light", feel="It hums. After a while one hums it."),
    "tank": dict(label="The Blue Tank", words="everything that ran out of the Bleeders, behind glass. There is a hand in it. Nobody knows how it got there", feel="Blue."),
    "packer": dict(label="The Packer", words="straw, a lid, eight nails and a stencil", feel="It says THIS WAY UP. It would be nice to know."),
    "dock": dict(label="The Dock", words="where everything that was made here is put on a wagon, and the wagon leaves", feel="You can smell the street."),
    "assize": dict(label="The Window", words="two long arms on the wall of the control room, that hold each of them up to the glass; somebody behind it says what they are for", feel="There is a window, and a face in it. You look at one another. A bell rings, and you are lowered."),
    "console": dict(label="The Master Console", words="every machine in the house, on one desk", feel=""),
}

ROSETTE = 8.0                     # seconds to a sixth of a turn
RING_T, RING_N = 5.0, 10          # to a tenth of the Drying Ring
ROW_T, ROW_N = 4.0, 8


class Clocked(Work):
    """Several at a time, each a step further on.  It goes on by steps of T, and whoever gets on gets on when it stands: so all that are in it are at
    the same moment of their step."""
    T = 5.0

    def ready(self, p, s, dt):
        k = int(s.get("ck", 0.0) / self.T)
        ph = s.get("ck", 0.0) - k * self.T
        if s.get("last") == k or ph > 0.5:
            return False
        s["last"], s["t0"] = k, round(ph, 2)
        return True

    def idle(self, p, s, dt):
        s["ck"] = round((s.get("ck", 0.0) + dt * s.get("pace", 1.0) * p.force(s)) % (self.T * 600), 3)


# ================================================================================================ the top of the house
class Wheel(Work):
    """Which line: the white ones and those with a face worth having to the Face Lift, the workmen to the Peeler."""
    room = 0

    def begin(self, p, s, c, port, rng):
        to = c["to"] = p.which_line(s, c)
        how = _pick(rng, "round", "round", "round", "round", "round", "round", "round", "twice", "wrong", "wrong")
        turn = {"a": 1.3, "b": 2.2, "c": 1.3}[to] + {"round": 0.0, "twice": 3.6, "wrong": 2.4}[how]
        return "%s_%s" % (how, to), turn + 1.9, [(0.5, "take", None), (0.7, "turn", to), (turn + 1.0, "let", to)]

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if w and what == "turn":
            w.say("p_wheel_twice" if r["name"].startswith("twice") else "p_wheel", 0.5)

    def done(self, p, s, r, c):
        p.out(c, s, c.pop("to", "b"))


class Facelift(Work):
    """The face comes off in one piece, if it is worth it: a second one is worn by somebody else.  What is under it is only what was always under it."""
    room = 0

    def begin(self, p, s, c, port, rng):
        w = p.who(c)
        if not w or w.torso is None or w.head["q"] < 2 or c.get("bare") or w.ad["cls"] not in ("fembot", "nandroid", "basic"):
            return "pass", 0.8, []
        nm = _pick(rng, "lift", "lift_slow", "lift_twice")
        k = {"lift": 0.0, "lift_slow": 1.8, "lift_twice": 2.6}[nm]
        b = [(1.0, "clamp", None), (2.4, "cup", None), (3.6, "shut", None), (4.5, "steam", None), (6.4 + k, "pull", None), (8.0 + k, "off", None), (10.2 + k, "lay", None), (11.6 + k, "free", None)]
        if nm == "lift_twice":
            b.append((6.2, "slip", None))
        return nm, 12.6 + k, sorted(b, key=lambda q: q[0])

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if not w:
            return
        if what == "clamp":
            w.say("p_facelift")
            w.feel("fear", 0.7, "it has my head between two hands, and it is looking at my face as if it were on it by mistake")
        elif what == "off":
            f = p.make("face", of=[P.look(w.head)], q=int(w.head["q"]), nm="%s's face" % w.first, who=w.first, at=["s", s["id"], "held", "face"])
            s["face"] = f["id"]
            if w.head["q"] > 1:
                w.head["q"], w.head["hp"] = 1, 1.0
            c["bare"] = 1
            w.ad["faceless"] = 1
            w.hist("face taken off, in one piece")
            w.remember("peeled", "a brass flower shut on my face, and opened, and I was looking at it", imp=1.0)
            w.feel("sadness", 0.9, "I saw my own face go by on a belt, and it was still trying to say something")
            w.save()
        elif what == "lay":
            f = p.c.get(s.pop("face", None) or "")
            if f:
                p.out(f, s, "fc")
            w.say("p_faceless")

    def done(self, p, s, r, c):
        p.out(c, s, "r5")


# ================================================================================================ what they looked like
class Facering(Clocked):
    """Ten hoops.  They go on making faces."""
    cap, room, T = RING_N, 2, RING_T
    voice = 0

    def takes(self, p, s, c, port):
        return c["k"] == "face" and len(s["hold"]) < 3

    def begin(self, p, s, c, port, rng):
        T = self.T
        L = [(1.0, "hang", None), (T + 1.7, "warm", None), (2 * T + 1.7, "wash", None), (3 * T + 1.6, "stitch", None), (4 * T + 1.7, "powder", None), (5 * T + 1.7, "lips", None), (6 * T + 1.7, "brow", None),
             (7 * T + 1.6, "strap", None), (8 * T + 1.8, "mirror", None), (9 * T + 2.2, "off", None)]
        return _pick(rng, "dry", "dry_smile", "dry_weep"), RING_N * T - 0.6, L

    def done(self, p, s, r, c):
        p.ware(c, s, "face", of=c.get("of"), who=[c.get("who")])


class Tailor(Work):
    room = 2
    voice = 0

    def takes(self, p, s, c, port):
        return c["k"] == "shell" and super().takes(p, s, c, port)

    def begin(self, p, s, c, port, rng):
        nm = _pick(rng, "beat", "beat_quick", "beat_twice")
        n = {"beat": 6, "beat_quick": 9, "beat_twice": 8}[nm]
        step = {"beat": 0.62, "beat_quick": 0.36, "beat_twice": 0.56}[nm]
        b = [(1.0, "lay", None)] + [(2.2 + i * step, "blow", i) for i in range(n)]
        t = 2.2 + n * step
        b += [(t + 0.6, "turn", None)] + [(t + 1.8 + i * 0.5, "rivet", i) for i in range(5)] + [(t + 4.8, "strap", None), (t + 6.8, "try", None)]
        return nm, t + 8.6, b

    def done(self, p, s, r, c):
        p.ware(c, s, "carapace", of=c.get("of"), who=[c.get("who")])


# ================================================================================================ six at a time
class Rosette(Clocked):
    """A sixth of a turn, and it stands: hung, their arms, their legs, what kept them going, their head; and what is left is let go."""
    cap, room, T = 6, 1, ROSETTE

    def takes(self, p, s, c, port):
        return len(s["hold"]) < 1 and (c["k"] == "unit" and p.big(c) or c["k"] == "part" and c["part"]["s"] == "torso")

    def begin(self, p, s, c, port, rng):
        T = self.T
        t = p.who(c)
        t0 = t.torso if t else c.get("part")
        on = [q for q in LIMBS if t0 and (t0.get("on") or {}).get(q)]
        b = [(1.6, "hang", None)]
        for k, (a, L) in enumerate((("arms", ("r_arm", "l_arm")), ("legs", ("l_leg", "r_leg")))):
            u = (k + 1) * T
            L = [q for q in L if q in on]
            if rng.random() < 0.5:
                L.reverse()
            if L:
                j = rng.uniform(-0.12, 0.12)
                b += [(u + 1.9 + j, "grab", a), (u + 3.0 + j, "cut", a)] + [(u + 4.4 + j + i * rng.uniform(0.35, 0.6), "off", q) for i, q in enumerate(L)] + [(u + 6.9, "lay", a)]
        b += [(3 * T + 2.0, "open", None), (3 * T + 3.4, "heart", None), (3 * T + 6.2, "dim", None)]
        if t:
            b += [(4 * T + 1.9, "crown", None), (4 * T + 4.3, "head", None), (4 * T + 6.6, "lay_head", None)]
        b += [(5 * T + 2.4, "let", None), (5 * T + 3.5, "down", None)]                        # (it falls; and only then it is on the belt)
        return _pick(rng, "turn_saw", "turn_shear", "turn_wrench"), 5 * T + 4.6, sorted(b, key=lambda q: q[0])

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        H = s.setdefault("held", {})
        key = lambda q: r["c"] + "/" + q                                                            # noqa: E731
        if what == "hang" and w:
            w.say("p_rosette")
            w.feel("fear", 0.95, "there are five others on it, and I can see what is done at every place")
        elif what == "grab" and w:
            w.say("p_rosette_arms" if arg == "arms" else "p_rosette_legs", 0.7)
        elif what == "off":
            q = w.off(arg, 1) if w else P.detach(c["part"], arg)
            if q is not None:
                k = p.make("part", part=q, nm=P.name(q), of=w.first if w else None, at=["s", s["id"], "held", arg, r["c"]])
                k["grade"] = C.of_part(q)
                role = "arm" if arg.endswith("arm") else "leg"
                k["to"] = p.way_of(s, k, role)                                # (whichever way it is to go: whatever has hold of it has to know that now)
                p.ch(k)
                H[key(arg)] = k["id"]
                if w:
                    w.remember("limb", "a wheel took my %s, and turned" % SLOT_NAMES[arg], imp=0.95)
                p.ch(c)
        elif what == "lay":
            for q in LIMBS:
                if q.endswith(arg[:-1]):
                    k = p.c.get(H.pop(key(q), ""))
                    if k:
                        p.out(k, s, k.pop("to", None) or arg[:-1])
        elif what == "heart":
            t = w.torso if w else c.get("part")
            if t and t["q"] >= 1:
                y = {"power_cell": 1}
                if t["q"] >= 3:
                    y["servo_core"] = 1
                H[key("heart")] = p.make("metal", **{"yield": y, "nm": "what kept them going", "kg": 3.0, "at": ["s", s["id"], "held", "heart", r["c"]]})["id"]
                c["cell"] = 1
            if w:
                w.say("p_rosette_heart", 0.6)
                w.body(charge=0.06)
        elif what == "dim":
            k = p.c.get(H.pop(key("heart"), ""))
            if k:
                p.out(k, s, "mt")
        elif what == "head" and w:
            q = w.off("torso", 1)
            if q is not None:
                b = p.make("part", part=q, nm=P.name(q), of=w.first, at=["s", s["id"], "held", "torso", r["c"]])
                b["cell"] = c.get("cell")
                H[key("torso")] = b["id"]
                w.say("p_unmaker_head")
                w.remember("limb", "there is only my head now", imp=1.0)
                p.ch(c)
        elif what == "lay_head" and w:
            c["hung"], c["strap"] = 0, 1
            p.out(c, s, "head")
        elif what == "down":
            b = p.c.get(H.pop(key("torso"), "")) or (c if c["k"] == "part" else None)
            if b:
                b["hung"] = 0
                p.out(b, s, "trunk")

    def done(self, p, s, r, c):
        for k in [q for q in (s.get("held") or {}) if q.startswith(r["c"] + "/")]:
            q = p.c.get(s["held"].pop(k))
            if q:
                p.out(q, s, "arm" if k.endswith("arm") else "leg" if k.endswith("leg") else "mt" if k.endswith("heart") else "trunk")
        if c["k"] == "unit" and c["at"][:3] == ["s", s["id"], "in"]:                                 # (somebody who was never got off it whole)
            p.out(c, s, "head")


# ================================================================================================ heads
class Voicer(Work):
    room = 1

    def takes(self, p, s, c, port):
        return c["k"] == "unit" and super().takes(p, s, c, port)

    def begin(self, p, s, c, port, rng):
        w = p.who(c)
        if not w or w.ad.get("mute"):
            return "pass", 0.6, []
        nm = _pick(rng, "draw", "draw_long", "draw_catch")
        k = {"draw": 0.0, "draw_long": 1.6, "draw_catch": 1.0}[nm]
        return nm, 9.2 + k, [(0.8, "hold", None), (1.7, "open", None), (2.8, "in", None), (4.2, "draw", None), (6.2 + k, "snip", None), (7.7 + k, "peg", None)]

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if not w:
            return
        if what == "hold":
            w.say("p_voicer")
        elif what == "draw":
            w.say("p_voicer_draw")
            w.feel("fear", 0.9, "it is pulling something out of my mouth, and it is what I say things with")
        elif what == "snip":
            w.ad["mute"] = 1
            w.remember("mute", "they took my voice out on a hook. It went on talking", imp=1.0)
            w.hist("voice drawn")
            w.save(looks=False)
            v = p.make("vox", of=[P.look(w.head)], nm="%s's voice" % w.first, who=w.first, at=["s", s["id"], "held", "vox"], note=p.rng.randrange(8))
            s["vox"] = v["id"]
            p.ch(c)
        elif what == "peg":
            v = p.c.get(s.pop("vox", None) or "")
            if v:
                p.out(v, s, "vx")

    def done(self, p, s, r, c):
        p.out(c, s, "m1")


class Choir(Work):
    """Eight to a frame.  Each is struck, and turned, until it is true; then they are played."""
    room = 2
    voice = 0

    def takes(self, p, s, c, port):
        return c["k"] == "vox" and len(s["hold"]) < 3

    def ready(self, p, s, dt):
        return len(s.setdefault("pipes", [])) < 8

    def begin(self, p, s, c, port, rng):
        n = len(s["pipes"])
        nm = _pick(rng, "tune", "tune_flat", "tune_sharp")
        return nm, 7.6, [(0.9, "in", n), (2.0, "strike", 0), (3.3, "strike", 1), (4.7, "strike", 2), (6.4, "true", n)]

    def beat(self, p, s, r, c, what, arg):
        if what == "true" and c is not None:
            s["pipes"].append([c.get("who") or "somebody", (c.get("of") or [None])[0]])
            p.tell("st", s["id"], p.view_st(s))
        elif what == "out":
            L = s.get("pipes") or []
            s["pipes"] = []
            p.ware(None, s, "organ", of=[q[1] for q in L if q[1]][:3], who=[q[0] for q in L])
            p.tell("st", s["id"], p.view_st(s))

    def done(self, p, s, r, c):
        if c is not None:
            p.gone(c, "in")

    def idle(self, p, s, dt):
        if len(s.get("pipes") or ()) >= 8 and not s["runs"] and p.room_on(p.io(s, "m")):
            p.start(s, None, "x", _pick(p.rng, "play", "play_round"), 13.0, [(1.0, "up", None), (2.0, "chord", 0), (3.6, "chord", 1), (5.2, "chord", 2), (6.8, "chord", 3), (9.4, "lift", None), (11.6, "out", None)])


class Quorum(Work):
    """The end of them - or it is not: eight to a jar."""
    room = 1

    def takes(self, p, s, c, port):
        return c["k"] == "unit" and super().takes(p, s, c, port)

    def ready(self, p, s, dt):
        return len(s.setdefault("in", [])) < 8

    def begin(self, p, s, c, port, rng):
        n = len(s["in"])
        nm = _pick(rng, "seat", "seat_slow", "seat_quarrel")
        k = {"seat": 0.0, "seat_slow": 1.2, "seat_quarrel": 1.6}[nm]
        return nm, 10.0 + k, [(0.9, "saw", None), (2.8, "crown", None), (4.6, "lift", None), (6.6, "slot", n), (7.6, "wake", n), (9.0 + k, "tip", None)]

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if what == "saw" and w:
            w.say("p_quorum")
        elif what == "crown" and w:
            w.say("p_lattice_last", 0.6)
        elif what == "lift" and w:
            s["mind"] = [w.first, p.memory_of(w) or "", w.ad["cls"]]
            h = dict(w.head, q=0, hp=1.0)
            p.end(c, "made one of eight")
            c.update({"k": "part", "part": h, "nm": "an empty head", "lid": 1})
            c.pop("aid", None)
            p.ch(c)
        elif what == "slot":
            if s.get("mind"):
                s["in"].append(s.pop("mind"))
                p.tell("st", s["id"], p.view_st(s))
        elif what == "wake" and len(s["in"]) > 1:
            p.mumble(s, "q_new", who=s["in"][-1][0], other=p.rng.choice(s["in"][:-1])[0])
        elif what == "cap":
            L, s["in"] = s["in"], []
            p.ware(None, s, "quorum", who=[q[0] for q in L], says=[q[1] for q in L if q[1]])
            p.tell("st", s["id"], p.view_st(s))

    def done(self, p, s, r, c):
        if c is not None:
            p.out(c, s, "sk")

    def idle(self, p, s, dt):
        if s.pop("press", None) and 2 <= len(s.get("in") or ()) < 8 and not s["runs"]:                # (told to, from the desk: with as many as there are)
            p.start(s, None, "x", "seal", 9.0, [(1.0, "down", None), (2.6, "press", None), (4.4, "light", None), (7.0, "cap", None)])
        if len(s.get("in") or ()) >= 8 and not s["runs"] and p.room_on(p.io(s, "m")):
            p.start(s, None, "x", "seal", 9.0, [(1.0, "down", None), (2.6, "press", None), (4.4, "light", None), (7.0, "cap", None)])
        elif p.near and len(s.get("in") or ()) > 1:
            s["say"] = s.get("say", 8.0) - dt
            if s["say"] <= 0:
                s["say"] = p.rng.uniform(9.0, 24.0)
                a, b = p.rng.sample(s["in"], 2)
                p.mumble(s, "q_talk", who=a[0], other=b[0])


# ================================================================================================ hands, and what pulled them
class Grip(Work):
    room = 1
    voice = 0

    def begin(self, p, s, c, port, rng):
        q = (c.get("part") or {}).get("q", 0)
        good = q >= 2 or rng.random() < 0.35 * q
        nm = _pick(rng, "shake", "shake", "crush") if good else _pick(rng, "limp", "refuse")
        c["ok"] = 1 if good else 0
        return nm, 6.4, [(0.8, "clamp", None), (1.8, "offer", None), (2.7, "take", None), (3.3, "shake", 0), (3.9, "shake", 1), (4.6, "read", c["ok"]), (5.6, "let", None)]

    def done(self, p, s, r, c):
        p.out(c, s, "good" if c.pop("ok", 0) else "bad")


class Row(Clocked):
    """Stood up, poured in, and tried.  Every fourth one there is a length of it."""
    cap, room, T = ROW_N, 2, ROW_T
    voice = 0

    def takes(self, p, s, c, port):
        return c["k"] == "part" and len(s["hold"]) < 3

    def begin(self, p, s, c, port, rng):
        T = self.T
        return _pick(rng, "cast", "cast_wave", "cast_fist"), ROW_N * T - 0.5, [(1.0, "set", None), (T + 1.6, "plumb", None), (2 * T + 1.4, "pour", None), (3 * T + 1.6, "scrape", None), (5 * T + 1.6, "current", None), (6 * T + 1.5, "try", None), (7 * T + 1.4, "cut", None)]

    def done(self, p, s, r, c):
        s["cast"] = (s.get("cast") or []) + [(C.looks_of(c) or [None])[0]]
        p.gone(c, "in")
        if len(s["cast"]) >= 4:
            L, s["cast"] = s["cast"], []
            p.ware(None, s, "rail", of=[q for q in L if q])


class Stringer(Work):
    room = 2
    voice = 0

    def begin(self, p, s, c, port, rng):
        n = rng.choice((3, 4, 4, 5))
        b = [(0.8, "clamp", None), (1.9, "hook", None)] + [(3.0 + i * 1.5, "draw", i) for i in range(n)]
        t = 3.0 + n * 1.5
        return _pick(rng, "string", "string_quick", "string_snap"), t + 3.2, b + [(t + 0.6, "wind", n), (t + 2.2, "let", None)]

    def beat(self, p, s, r, c, what, arg):
        if what == "wind" and c is not None and c["k"] == "part":
            s["cord"] = p.make("cord", of=C.looks_of(c), nm="what pulled it", n=arg, at=["s", s["id"], "held", "cord"])["id"]
            c["part"]["q"], c["part"]["hp"] = 0, 1.0
            c["gut"] = 1
            p.ch(c)
        elif what == "let":
            k = p.c.get(s.pop("cord", None) or "")
            if k:
                p.out(k, s, "cord")

    def done(self, p, s, r, c):
        p.out(c, s, "bone")


class Maypole(Work):
    """Three bobbins at the least.  In and out, and round."""
    room = 5
    voice = 0

    def takes(self, p, s, c, port):
        return c["k"] == "cord" and len(s["hold"]) < 6

    def ready(self, p, s, dt):
        s["since"] = s.get("since", 0.0) + dt
        if len(s["hold"]) >= 3 or len(s["hold"]) >= 2 and s["since"] > 26.0 or s["hold"] and s["since"] > 900.0:
            s["since"] = 0.0
            return True
        return False

    def begin(self, p, s, c, port, rng):
        with_ = [h[0] for h in s["hold"][:3]]
        s["hold"] = s["hold"][3:]
        s["with"] = with_
        return _pick(rng, "plait", "plait_back", "plait_catch"), 17.0, [(1.2, "thread", len(with_) + 1), (2.6, "go", None), (6.4, "pull", 0), (10.0, "pull", 1), (12.6, "stop", None), (14.2, "coil", None), (15.8, "off", None)]

    def done(self, p, s, r, c):
        for k in s.pop("with", None) or ():
            if k in p.c:
                p.gone(p.c[k], "in")
        p.ware(c, s, "sinew", of=c.get("of"))


# ================================================================================================ legs
class Truing(Work):
    """Two by two.  What is lame goes through a hatch."""
    room = 3
    voice = 0

    def ready(self, p, s, dt):
        s["since"] = s.get("since", 0.0) + dt
        if len(s["hold"]) >= 2 or s["since"] > 12.0:
            s["since"] = 0.0
            return True
        return False

    def begin(self, p, s, c, port, rng):
        s["with"] = [s["hold"].pop(0)[0]] if s["hold"] else []
        L = [c] + [p.c[k] for k in s["with"] if k in p.c]
        good = all((q.get("part") or {}).get("q", 0) >= 1 for q in L) and rng.random() < 0.88
        c["ok"] = 1 if good else 0
        nm = _pick(rng, "run", "run_skip", "run_dance") if good else _pick(rng, "limp", "trip")
        return nm, 9.6, [(0.9, "hang", None), (1.9, "walk", None), (3.4, "run", None), (5.8, "read", c["ok"]), (6.8, "stop", None), (8.2, "let", None)]

    def done(self, p, s, r, c):
        to = "good" if c.pop("ok", 0) else "bad"
        p.out(c, s, to)
        for k in s.pop("with", None) or ():
            if k in p.c:
                p.out(p.c[k], s, to)


class Crank(Work):
    """Six to a shaft."""
    room = 8
    voice = 0

    def takes(self, p, s, c, port):
        return c["k"] == "part" and len(s["hold"]) < 7

    def ready(self, p, s, dt):
        s["since"] = s.get("since", 0.0) + dt
        if len(s["hold"]) >= 6 or len(s["hold"]) >= 4 and s["since"] > 60.0 or len(s["hold"]) >= 2 and s["since"] > 900.0:
            s["since"] = 0.0
            return True
        return False

    def begin(self, p, s, c, port, rng):
        s["with"] = [h[0] for h in s["hold"][:5]]
        s["hold"] = s["hold"][5:]
        n = 1 + len(s["with"])
        b = [(1.2, "shaft", None)] + [(2.6 + i * 1.9, "bolt", i) for i in range(n)]
        t = 2.6 + n * 1.9
        return _pick(rng, "build", "build_kick"), t + 11.4, b + [(t + 0.8, "oil", None), (t + 2.4, "crank", None), (t + 3.6, "stumble", None), (t + 5.2, "walk", None), (t + 9.2, "crate", None)]

    def done(self, p, s, r, c):
        of = C.looks_of(c)
        for k in s.pop("with", None) or ():
            if k in p.c:
                of += C.looks_of(p.c[k])
                p.gone(p.c[k], "in")
        p.ware(c, s, "gait", of=of[:6])


# ================================================================================================ flat
class Spreader(Work):
    """How they are to lie: it has five ideas of that."""
    room = 0

    def begin(self, p, s, c, port, rng):
        c["pin"] = rng.randrange(5)
        return _pick(rng, "lay", "lay_tilt", "lay_hard"), 14.0, [(1.0, "take", None), (3.2, "down", None), (4.8, "hands", c["pin"]), (6.8, "feet", c["pin"]), (8.6, "face", None), (9.8, "hold", 0), (10.3, "hold", 1), (10.8, "hold", 2), (12.0, "go", None)]

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if what == "take" and w:
            w.say("p_spreader")
        elif what == "hands" and w:
            w.say("p_spreader_pose", 0.7)
            w.feel("embarrassment", 0.7, "they arranged me")
        elif what == "down":
            c["hung"] = 0
        elif what == "hold" and arg == 2 and w:
            w.remember("pinned", "they laid me out with my arms where they wanted them, and I could not move so much as a finger", imp=1.0)

    def done(self, p, s, r, c):
        c["hung"] = 0
        c["lie"] = "pin"
        p.ch(c)
        p.out(c, s, "bed")


class Calender(Work):
    """Once, twice, three times: a hand's breadth, two fingers, one."""
    room = 0

    def begin(self, p, s, c, port, rng):
        nm = _pick(rng, "roll", "roll_slow", "roll_back") if p.who(c) else _pick(rng, "roll", "roll_slow")
        k = {"roll": 1.0, "roll_slow": 1.3, "roll_back": 1.0}[nm]
        b = [(1.4, "nip", None), (2.0 + 1.2 * k, "one", None), (2.0 + 6.2 * k, "two", None), (2.0 + 11.2 * k, "three", None), (2.0 + 16.2 * k, "through", None)]
        if nm == "roll_back":
            b = [(t + (3.0 if t > 3.0 else 0.0), w, a) for t, w, a in b] + [(4.0, "back", None)]
        t = max(q[0] for q in b)
        return nm, t + 2.6, sorted(b, key=lambda q: q[0])

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if what == "nip" and w:
            w.say("p_calender")
            w.feel("fear", 1.0, "it is taking my feet in")
        elif what == "back" and w:
            w.say("p_calender_back")
        elif what == "one" and w:
            w.say("p_calender_one", 0.9)
        elif what == "two":
            parts = p.parts_in(c)
            c["looks"] = C.looks_of(c) if c["k"] == "part" else [q for q in (w.app()["head"], w.app()["body"]) if q] if w else []
            c["was"] = [w.first, p.memory_of(w) or ""] if w else None
            if w:
                p.end(c, "rolled out flat")
                c.pop("aid", None)
            c["yield"] = C.tally(*parts)
        elif what == "through":
            for k in ("part", "parts"):
                c.pop(k, None)
            c.update({"k": "plate", "nm": "%s, rolled" % c["was"][0] if c.get("was") else "a plate", "hung": 0})
            p.ch(c)

    def done(self, p, s, r, c):
        if c["k"] != "plate":
            c.update({"k": "plate", "nm": "a plate"})
            p.ch(c)
        p.out(c, s, "pl")


class Kiln(Work):
    room = 1
    voice = 0

    def takes(self, p, s, c, port):
        return c["k"] == "plate" and super().takes(p, s, c, port)

    def begin(self, p, s, c, port, rng):
        return _pick(rng, "fire", "fire_black", "fire_crack"), 17.0, [(1.2, "in", None), (3.6, "heat", None), (8.0, "glaze", None), (12.0, "out", None), (13.4, "eyes", None), (14.8, "shear", None)]

    def beat(self, p, s, r, c, what, arg):
        if what == "glaze":
            c["fired"] = 1
            p.ch(c)

    def done(self, p, s, r, c):
        w = c.get("was") or [None, ""]
        p.ware(c, s, "relief", of=c.get("looks"), who=[w[0]], says=[w[1]] if w[1] else [], pin=c.get("pin", 0))


# ================================================================================================ down into the fire
class Skip(Work):
    cap, room = 1, 3
    voice = 0

    def begin(self, p, s, c, port, rng):
        with_ = []
        while s["hold"] and len(with_) < 2:                                                          # (whatever is waiting at the foot of it goes up in one load)
            with_.append(s["hold"].pop(0)[0])
        s["with"] = with_
        return _pick(rng, "haul", "haul_jerk", "haul_slip"), 11.0, [(1.0, "load", 1 + len(with_)), (2.0, "up", None), (6.2, "tip", None), (7.8, "down", None)]

    def beat(self, p, s, r, c, what, arg):
        if what == "tip":
            for k in [r["c"]] + (s.pop("with", None) or []):
                if k in p.c:
                    p.out(p.c[k], s, "k3")
            r["c"] = None                                                                            # (it goes down again empty)

    def done(self, p, s, r, c):
        for k in s.pop("with", None) or ():
            if k in p.c:
                p.out(p.c[k], s, "k3")


class Well(Work):
    """What there is too much of in it runs through the floor to whichever pot has least."""
    voice = 0

    def takes(self, p, s, c, port):
        return True

    def begin(self, p, s, c, port, rng):
        return "feed", 2.4, [(1.0, "in", None)]

    def beat(self, p, s, r, c, what, arg):
        if what == "in":
            s["bath"] = round(s.get("bath", 200.0) + float(c.get("kg") or 4.0), 1)

    def done(self, p, s, r, c):
        p.gone(c)

    def idle(self, p, s, dt):
        if s.get("bath", 200.0) > 160.0:
            pots = [q for q in p.st.values() if q["k"] == "crucible" and q["on"]]
            if pots:
                q = min(pots, key=lambda v: v.get("bath", 30.0))
                if q.get("bath", 30.0) < 120.0:
                    k = min(1.4 * dt, s["bath"] - 160.0)
                    s["bath"], q["bath"] = round(s["bath"] - k, 2), round(q.get("bath", 30.0) + k, 2)


class Chandelier(Work):
    """Six hooks on a ring.  It waits for all of them - but not for ever."""
    cap, room = 1, 6
    voice = 1

    def takes(self, p, s, c, port):
        return not s["runs"] and len(s["hold"]) < 6

    def entered(self, p, s, c, port):
        used = {p.c[h[0]].get("bay") for h in s["hold"] if h[0] in p.c and h[0] != c["id"]}
        c["bay"] = next(i for i in (0, 3, 1, 4, 2, 5) if i not in used)
        c["hung"] = 1
        p.ch(c)
        w = p.who(c)
        if w:
            w.say("p_chandelier", 0.7, count=6 - len(s["hold"]))

    def ready(self, p, s, dt):
        s["since"] = s.get("since", 0.0) + dt
        n = len(s["hold"])
        if n >= 6 or n >= 3 and s["since"] > 45.0 or n and s["since"] > 80.0:                       # (or whoever has the desk will not wait: since = 999)
            s["since"] = 0.0
            return True
        return False

    def begin(self, p, s, c, port, rng):
        s["with"] = [h[0] for h in s["hold"]]
        s["hold"] = []
        nm = _pick(rng, "lower", "lower_stop", "lower_turn", "lower_slow")
        k = {"lower": 0.0, "lower_stop": 3.6, "lower_turn": 0.0, "lower_slow": 6.0}[nm]
        b = [(1.0, "lock", None), (2.2, "down", None), (9.0, "warm", None), (13.6 + k, "feet", None), (17.2 + k, "waist", None), (19.8 + k, "under", None), (23.0 + k, "gone", None), (24.4 + k, "up", None)]
        if nm == "lower_stop":
            b.append((11.4, "stop", None))
        return nm, 34.0 + k, sorted(b, key=lambda q: q[0])

    def beat(self, p, s, r, c, what, arg):
        L = [p.c[k] for k in [r["c"]] + (s.get("with") or []) if k in p.c]
        W = [(q, p.who(q)) for q in L]
        W = [(q, w) for q, w in W if w]
        say = {"lock": "p_chandelier_lock", "warm": "p_chandelier_warm", "stop": "p_crucible_stop", "feet": "p_crucible_feet"}.get(what)
        if say and W:
            for q, w in p.rng.sample(W, min(2 if what != "warm" else 3, len(W))):
                w.say(say)
        if what == "down":
            for q, w in W:
                w.feel("fear", 1.0, "it is going down, and all of us are on it")
                w.remember("lowered", "they let six of us down together. Somebody held my hand", imp=1.0)
        elif what == "waist":
            for q, w in W:
                for k in ("l_leg", "r_leg"):
                    w.off(k, 1)
                p.ch(q)
        elif what == "under":
            for q, w in W:
                q["kg"] = C.kilos(q, w)
                p.end(q, "let down into the Well, with others")
                q.pop("aid", None)
        elif what == "gone":
            well = p.mate(s, "well")
            for q in L:
                well["bath"] = round(well.get("bath", 200.0) + float(q.get("kg") or C.kilos(q) or 40.0) * 0.6, 1)
            for k in s.pop("with", None) or ():
                if k in p.c:
                    p.gone(p.c[k], "in")

    def done(self, p, s, r, c):
        p.gone(c, "in")


# ================================================================================================ picked up, and thrown in
class Bay(Work):
    """They only lie there."""
    cap, room = 0, 12
    voice = 0.3

    def ready(self, p, s, dt):
        return False

    def takes(self, p, s, c, port):
        return len(s["hold"]) < 13


class Magpie(Work):
    voice = 0

    def idle(self, p, s, dt):
        bay = p.mate(s, "bay")
        n = len(bay.get("hold") or ())
        s["since"] = s.get("since", 0.0) + dt
        if s["runs"] or n < 3 and not (n and s["since"] > 16.0):
            return
        L = [q for q in p.lay.st[s["id"]]["feeds"] if p.st[q]["on"] and not p.st[q].get("broken") and len(p.st[q]["hold"]) + len(p.st[q]["runs"]) < 3]
        if not L:
            return
        s["since"] = 0.0
        s["to"] = min(L, key=lambda q: len(p.st[q]["hold"]) + len(p.st[q]["runs"]) + p.rng.random())
        nm = _pick(p.rng, "swoop", "swoop_shake", "swoop_lose")
        b = [(1.4, "over", None), (3.0, "down", None), (4.2, "on", None), (5.4, "up", None), (10.0, "there", s["to"]), (11.0, "off", None), (12.6, "back", None)]
        if nm == "swoop_lose":
            b.append((8.0, "lose", None))
        p.start(s, None, "x", nm, 16.5, sorted(b, key=lambda q: q[0]))

    def beat(self, p, s, r, c, what, arg):
        bay = p.mate(s, "bay")
        if what == "on":
            L = [h[0] for h in bay["hold"] if h[0] in p.c][:7]
            bay["hold"] = [h for h in bay["hold"] if h[0] not in L]
            s["load"] = L
            for i, k in enumerate(L):
                p.c[k]["at"], p.c[k]["bay"] = ["s", s["id"], "held", "load"], i
                p.tell("at", k, p.c[k]["at"])
                p.ch(p.c[k])
        elif what == "lose" and len(s.get("load") or ()) > 2:
            k = s["load"].pop()
            if k in p.c:
                p.fallen(p.c[k], s, 0.55)
        elif what == "off":
            to = s.pop("to", None)
            for k in s.pop("load", None) or ():
                if k in p.c:
                    p.c[k].pop("bay", None)
                    p.enter(p.c[k], to, "top")

    def done(self, p, s, r, c):
        for k in s.pop("load", None) or ():
            if k in p.c:
                p.enter(p.c[k], "bay", "f")


# ================================================================================================ what drives it
class Boiler(Work):
    room = 4
    voice = 0

    def begin(self, p, s, c, port, rng):
        return _pick(rng, "burn", "burn_choke"), 5.0, [(1.0, "in", None), (2.0, "catch", None)]

    def beat(self, p, s, r, c, what, arg):
        if what == "catch" and c is not None:
            s["fuel"] = min(100.0, s.get("fuel", 60.0) + 6.0 + 2.0 * len(c.get("items") or ()))
        elif what == "shovel":
            s["fuel"] = min(100.0, s.get("fuel", 60.0) + 7.0)

    def done(self, p, s, r, c):
        if c is not None:
            p.gone(c, "burnt")

    def idle(self, p, s, dt):
        s["fuel"] = max(0.0, s.get("fuel", 60.0) - 0.22 * dt)
        if s["fuel"] < 45.0 and not s["runs"] and not s["hold"]:
            p.start(s, None, "x", _pick(p.rng, "stoke", "stoke_fast"), 6.0, [(1.2, "open", None), (2.2, "shovel", None), (3.4, "shovel", None), (5.0, "close", None)])


class Lungs(Work):
    voice = 0


class Dynamo(Work):
    voice = 0


class Tank(Work):
    """The Bleeders fill it; it is drawn off by the wagonload.  What stands in it is what they had in them, today."""
    voice = 0

    def idle(self, p, s, dt):
        lv = s["lv"] = max(6.0, s.get("lv", 70.0) * (1.0 - 0.0033 * dt))
        if abs(lv - s.get("lv0", -9.0)) >= 3.0:
            s["lv0"] = lv
            p.tell("st", s["id"], p.view_st(s))


class Packer(Work):
    room = 1
    voice = 0

    def takes(self, p, s, c, port):
        return c["k"] in ("ware", "plate") and super().takes(p, s, c, port)

    def begin(self, p, s, c, port, rng):
        nm = _pick(rng, "crate", "crate_bent", "crate_twice")
        n = 5 if nm == "crate_bent" else 4
        return nm, 7.6, [(0.8, "in", None), (1.8, "straw", None), (3.0, "lid", None)] + [(3.8 + i * 0.42, "nail", i) for i in range(n)] + [(6.4, "stamp", None)]

    def done(self, p, s, r, c):
        c["k"], c["nm"] = "crate", "a crate: %s" % WARES[c["it"]][2] if c.get("it") in WARES else "a crate"
        p.ch(c)
        p.out(c, s, "o")


class Dock(Work):
    """On to the wagon; and when the wagon is full, away."""
    room = 3
    voice = 0.6
    MOST = 36

    def ready(self, p, s, dt):
        return len(s.setdefault("load", [])) < self.MOST and not s.get("away")

    def begin(self, p, s, c, port, rng):
        n = len(s["load"])
        return _pick(rng, "load", "load_swing", "load_drop"), 3.3, [(0.65, "grab", None), (1.45, "swing", None), (2.5, "set", n)]

    def beat(self, p, s, r, c, what, arg):
        if what == "set" and c is not None:
            w = p.who(c)
            if w:
                w.say("p_docked")
            s["load"].append([c["k"], c.get("it") or c.get("item"), c.get("sz")])
            p.shipped(c)
            p.tell("st", s["id"], p.view_st(s))
        elif what == "go":
            s["away"] = 1
        elif what == "new":
            p.book("wagon", "a wagon has left with %d things on it" % len(s.get("load") or ()))
            s["load"], s["away"] = [], 0
            p.count_["wagons"] = p.count_.get("wagons", 0) + 1
            p.tell("st", s["id"], p.view_st(s))

    def done(self, p, s, r, c):
        s["away"] = 0
        if c is not None:
            p.gone(c, "in")

    def idle(self, p, s, dt):
        s["since"] = s.get("since", 0.0) + dt
        n = len(s.get("load") or ())
        if not s["runs"] and (n >= self.MOST or n >= 6 and s["since"] > 260.0):
            s["since"] = 0.0
            p.start(s, None, "x", "leave", 19.0, [(1.0, "bell", None), (2.6, "gate", None), (4.4, "go", None), (10.0, "gone", None), (13.0, "new", None), (17.0, "shut", None)])


# ================================================================================================ the Window
SAID = {"ru": "to the Rosettes", "care": "to the Frame, and with care", "x": "into the box", "rc": "into the Well, with the others", "rl": "to be rolled flat", "free": "to be let go"}


class Assize(Work):
    """Held up to the glass, one at a time.  Behind it is whoever has the desk: by rule, or by hand (grandflow.py: verdict)."""
    room = 0
    voice = 1

    def takes(self, p, s, c, port):
        return not s["runs"] and not s["hold"]

    def begin(self, p, s, c, port, rng):
        nm = _pick(rng, "show", "show_turn", "show_close", "show_drop")
        k = {"show": 0.0, "show_turn": 1.0, "show_close": 0.6, "show_drop": 0.5}[nm]
        to, why = p.verdict(s, c)
        c["to"], c["why"] = to, why
        return nm, 8.8 + k, [(0.9, "take", None), (2.5, "glass", None), (3.4, "lamp", None), (4.6 + k, "letter", None), (6.0 + k, "say", to), (7.9 + k, "place", to)]

    def beat(self, p, s, r, c, what, arg):
        w = p.who(c)
        if what == "glass" and w:
            w.say("p_window")
            w.feel("fear", 0.9, "it is holding me up to a window, and there is somebody behind it")
        elif what == "letter":
            s["shows"] = [c.get("grade") or "", None, w.first if w else ""]
            if c.pop("told", None) is None and p.judge == "hand":
                s["asks"] = round(p.now(), 1)
            p.tell("st", s["id"], p.view_st(s))
        elif what == "say":
            to = c.get("to") or "ru"
            p.book("say", "%s, %s: %s" % (w.first if w else "somebody", c.get("grade") or "?", SAID.get(to, "sent on")))
            s.pop("asks", None)
            s["shows"] = [c.get("grade") or "", to, w.first if w else ""]
            p.tell("st", s["id"], p.view_st(s))
            p.count_["to_" + to] = p.count_.get("to_" + to, 0) + 1
            if w:
                w.hist("held up to the Window: %s" % SAID.get(to, "sent on"))
                w.say({"ru": "p_told_rosette", "care": "p_told_unmade", "x": "p_told_over", "rc": "p_told_well", "rl": "p_told_flat", "free": "p_told_free"}.get(to, "p_window"), 0.9)
                w.feel("hope" if to == "free" else "fear", 1.0, c.get("why") or SAID.get(to, ""))

    def holds(self, p, s, r):
        """By hand: it stays at the glass until somebody has said something, or has forgotten to for a good while."""
        t = s.get("asks")
        if t is None:
            return False
        if p.judge != "hand" or p.now() - t > 40.0:
            s.pop("asks", None)
            return False
        nx = r["b"][r["i"]] if r["i"] < len(r["b"]) else None
        return bool(nx) and nx[1] == "say" and r["t"] >= nx[0] - 0.05

    def done(self, p, s, r, c):
        to = c.pop("to", None) or "ru"
        if to == "free":
            return p.spared(c)
        c["hung"] = 1
        p.out(c, s, to)


class Recruit(Work):
    """Whoever is missing among those who work here is put together again, out of what has come in; and when nobody is, something small."""
    voice = 0

    def idle(self, p, s, dt):
        if not p.near or s["runs"]:
            return
        s["wait"] = s.get("wait", 40.0) - dt
        if s["wait"] > 0:
            return
        s["wait"] = p.rng.uniform(75.0, 130.0)
        staff = p.m.plants.staff
        what = staff.wanted(p)
        d = next((q for q, _ in staff.drawn(p, (what,))), None) if what else p.patched()
        if d is None:
            return                                                         # (all of them are here, and there is nowhere to put another)
        s["what"], p.on_bench = what, d
        q = d["android"]["parts"]
        p.start(s, None, "x", _pick(p.rng, "enlist", "enlist_slow"), 34.0, [(1.4, "frame", [P.look(q["head"]), P.look(q["torso"])]), (4.6, "spine", None), (8.2, "arm", 0), (10.6, "arm", 1), (13.4, "tool", None), (16.8, "head", None), (20.6, "screw", None), (23.6, "light", None), (26.4, "oath", None), (30.6, "go", None)])

    def beat(self, p, s, r, c, what, arg):
        if what == "oath":
            p.mumble(s, "s_oath")
        elif what == "go":
            d, p.on_bench = p.on_bench, None
            p.m.plants.staff.enlisted(p, s, s.pop("what", None), d)


WORK2 = {"wheel": Wheel(), "facelift": Facelift(), "facering": Facering(), "tailor": Tailor(), "rosette": Rosette(), "voicer": Voicer(), "choir": Choir(), "quorum": Quorum(), "grip": Grip(), "row": Row(), "stringer": Stringer(),
         "maypole": Maypole(), "truing": Truing(), "crank": Crank(), "spreader": Spreader(), "calender": Calender(), "kiln": Kiln(), "skip": Skip(), "well": Well(), "chandelier": Chandelier(), "magpie": Magpie(), "bay": Bay(),
         "recruit": Recruit(), "boiler": Boiler(), "lungs": Lungs(), "dynamo": Dynamo(), "tank": Tank(), "packer": Packer(), "dock": Dock(), "assize": Assize(), "console": Work()}

KIND.update(KIND2)
WORK.update(WORK2)
assert set(KIND2) == set(WORK2) and clamp and I
__all__ = ["KIND2", "WORK2", "WARES", "SAID", "ROSETTE", "RING_T", "RING_N", "ROW_T", "ROW_N"]
