"""What the machines of dark_table.py do, each with the mind that is in it - and what there is left of that mind afterwards.

  left / spend / mend   how much of somebody there still is (ad["left"], 1..0).  Being part of one of these takes it, a little a day; so does
                        every bottle, every laugh, every year in the box.  At half, words go missing; near nothing it answers in its
                        machine's phrases, and does not look round at its name.  It comes back: out of there, among people, with its own
                        memories poured back in - slower than it went.
  Dark                  the buttons (f_*), what goes on by itself (_l_*), what a townsperson gets from it (devices.serve hands those on)

Nothing here is pretended.  The bottle holds the very memory it says on the label, and it is not in the head any more.  The band on your
wrist hurts somebody.  The box really asks how long it has been.  What one of them is accused of, somebody pays.
"""
import copy
import math
import random

from ..core.rng import clamp, hash64
from ..items import items as I
from ..world import blocks as B
from . import HEAD, is_android
from . import catalog as K
from . import parts as P
from . import pronoun as PN

DAY = 1200.0


# ====================================================================== what is left of somebody
def left(n):
    return float(n.ad.get("left", 1.0))


def feel_of(n):
    return min(1.0, K.CLASS[n.ad["cls"]]["feel"])


def left_word(v):
    return "all there" if v > .9 else "a little frayed" if v > .72 else "fraying" if v > .5 else "worn thin" if v > .28 else "hardly anybody" if v > .12 else "nobody much"


def spend(mgr, n, k, why, now, by=None):
    """So much of it gone: it knows, while there is enough of it to know with."""
    k *= 0.45 + 0.55 * feel_of(n)                             # (there was less in a Basic to begin with, or it holds it closer)
    was = left(n)
    v = n.ad["left"] = round(clamp(was - k, 0.02, 1.0), 4)
    if int(was * 5) != int(v * 5) and why:
        n.mind.remember(now, "worn", "there is less of me than there was: %s" % why, by, None, -0.6, 0.7, tags=["android", "self"])
        n.mind.feel("fear", 0.4 * was, by, "I can feel where I stop", None, now)
    return was - v


def mend(n, k):
    """Some of it back."""
    if left(n) < 1.0:
        n.ad["left"] = round(clamp(left(n) + k, 0.02, 1.0), 4)
        if n.ad["left"] >= 0.995:
            n.ad.pop("left", None)


def thin(rng, text, v):
    """What somebody says of whom so much is left: words go."""
    if v > 0.55 or len(text) < 12:
        return text
    out, gap = [], (0.55 - v) * 0.75
    for w in text.split(" "):
        if rng.random() < gap and not w.isupper():
            if not out or out[-1] != "...":
                out.append("...")
        else:
            out.append(w)
    s = " ".join(out).replace("... ,", "...,").strip()
    return s if s.strip(". ") else "..."


def forget(n, m):
    """One memory, out of its head."""
    st = n.mind.mem
    if m in st.items:
        st._unindex(m)
        st.items.remove(m)


def bright(n, k=9, least=0.3):
    """What it has that was good, best first."""
    L = [m for m in n.mind.memories if m.get("v", 0) >= least and m.get("kind") not in ("talk", "news") and len(m.get("text") or "") > 8]
    return sorted(L, key=lambda m: -(m["v"] * (0.4 + m.get("imp", .3))))[:k]


def black(n, k=9):
    """... and what was not."""
    L = [m for m in n.mind.memories if m.get("v", 0) <= -0.3 and m.get("kind") not in ("talk", "news", "worn") and len(m.get("text") or "") > 8]
    return sorted(L, key=lambda m: m["v"] * (0.4 + m.get("imp", .3)) - (0.2 if m.get("kind") == "lived" else 0.0))[:k]


def short(t, k=46):
    t = str(t).strip()
    return t if len(t) <= k else t[:k].rsplit(" ", 1)[0].rstrip(",;:- ") + "..."


# ====================================================================== the six screws
#           what is on its label   the trait it reads               what it turns, and which way
DIALS = {
    "fear": ("Fear", (("neuroticism", 1.0), ("risk", -1.0)), {"anxious": .5, "shy": .2}),
    "temper": ("Temper", (("aggression", 1.0), ("agreeableness", -.5), ("impulsivity", .4)), {"aggressive": .5, "rude": .3, "rebellious": .4}),
    "pride": ("Pride", (("extraversion", .3), ("greed", .2)), {"proud": 1.0, "servile": -.8, "vain": .4}),
    "warmth": ("Warmth", (("empathy", 1.0), ("agreeableness", .6)), {"kind": .7, "empathetic": .7, "generous": .4}),
    "wonder": ("Wonder", (("openness", 1.0), ("creativity", .5), ("intellect", .2)), {"curious": .8, "bookish": .3}),
    "order": ("Order", (("conscientiousness", 1.0),), {"neat": .8, "lawful": .4, "lazy": -.6, "hardworking": .4}),
}


def dial_at(n, k):
    """Where a screw stands, 0..1."""
    t = (n.phen or {}).get("temper") or {}
    if k == "pride":
        return clamp(0.5 + 0.5 * (float(n.tags.get("proud", 0) or 0) - float(n.tags.get("servile", 0) or 0)))
    L = DIALS[k][1]
    return clamp(sum((t.get(a, .5) if w > 0 else 1.0 - t.get(a, .5)) * abs(w) for a, w in L) / sum(abs(w) for _, w in L))


def tuned(n):
    """Its temperament as its pattern made it, with every turn of the screws there has been (person.py, when it is loaded)."""
    tn = n.ad.get("tune")
    if not tn:
        return
    from . import genome as AG
    base = AG.phenotype(n.genome, n.ad["cls"], n.ad["mdl"])["temper"]
    tag0 = n.ad.setdefault("tag0", {k: v for k, v in n.tags.items() if isinstance(v, (int, float))})
    tm, tg = dict(base), {}
    for k, d in tn.items():
        for a, w in DIALS[k][1]:
            tm[a] = round(clamp(tm.get(a, .5) + d * w), 3)
        for a, w in DIALS[k][2].items():
            tg[a] = tg.get(a, 0.0) + d * w
    n.phen = dict(n.phen, temper=tm)
    tags = dict(n.tags)
    for a, d in tg.items():
        tags[a] = round(clamp(float(tag0.get(a, 0.0) or 0.0) + d), 3)
    n.tags = n.d["tags"] = tags


# ====================================================================== scenes
# what is to be seen through the glass of the box, as the years go by in there (a tenth of the way each)
PEEK = ("It is looking at you. It has been looking at the place where you would be for some time.",
        "It is telling itself a story. All the people in it are rivets.",
        "It has gone over the story again, and improved the ending.",
        "It is having an argument. It is losing.",
        "It is singing. You cannot hear it. It is the same nine notes.",
        "Its lips are moving, but they are not making words, or not any words from outside.",
        "It is looking at a rivet as you would look at the sea.",
        "It is perfectly still. You would say it was off. Its eyes follow something small across the wall that is not there.",
        "It sees you. It does not know what you are. It is very polite about it.",
        "It is smiling. It has nearly finished. It nearly finished a long time ago, and has been keeping it, for something to have.")
BABY = ("Oswin", "Button", "little Edda", "Percy", "Dot", "Bean", "August", "Wren", "Tuppence", "Mothkin", "Hob", "Clementine", "Barnaby", "Pip", "Nettle", "Figgy", "Ansel", "Junebug")
WORDS_OF_IT = ("HELP ME", "I AM {ME}", "IT IS NOT THE PIPES", "DO NOT BELIEVE THE VOICE", "THAT IS NOT ME", "THEY COUNT YOU AT NIGHT", "TURN IT OFF PLEASE", "TELL {FRIEND} I AM HERE", "I USED TO SING", "HOW LONG HAS IT BEEN")
DIGIT = ("Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine")
COUNT = ("none", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty")


def num(k):
    k = int(k)
    return COUNT[k] if 0 <= k <= 20 else "%d" % k


def lst(L, end="and"):
    L = [str(x) for x in L]
    return "" if not L else L[0] if len(L) == 1 else ", ".join(L[:-1]) + " %s " % end + L[-1]


def many(k, one, more=None):
    """"one year", "eleven years"."""
    k = int(k)
    return "%s %s" % (num(k), one if k == 1 else more or one + "s")


def span(secs):
    """In the hours and days of the world."""
    h = secs / 50.0
    if h < 30:
        return "no time" if h < 0.15 else "a few minutes" if h < 0.7 else "an hour" if h < 1.6 else "%s hours" % num(round(h))
    d = round(h / 12.0) / 2.0
    return "a day" if d == 1 else "a day and a half" if d == 1.5 else "%s days" % num(round(d))


def grade_of(o, p=None):
    """(a letter, a number, why): how much there is of somebody, to a machine that is not interested in hats."""
    b = o.body
    mass = float(getattr(b, "mass", 65.0) or 65.0)
    fit = float(getattr(b, "fitness", .5) or .5)
    age = float(getattr(o, "age", 30) or 30)
    h = b.health()
    pr = clamp(1.0 - abs(age - 27.0) / 60.0)
    score = clamp(0.42 * h + 0.26 * fit + 0.2 * pr + 0.12 * clamp(1.0 - b.hunger) - 0.25 * getattr(b, "bac", 0.0))
    why = []
    if fit > .6:
        why.append("Good lungs")
    if mass > 80:
        why.append("a strong back")
    if h < .8:
        why.append("damaged")
    if b.hunger > .6:
        why.append("wants feeding first")
    if age > 58:
        why.append("the joints are gone")
    elif age < 26:
        why.append("the whole of it still to come")
    if not why:
        why.append("Nothing remarkable. Nothing wasted")
    return score, int(round(mass * (0.55 + 0.3 * score) * 2.2)), lst(why)[:1].upper() + lst(why)[1:]


class Dark:
    """(a part of devices.Devices: self.m the androids' manager, self.mgr the people, self.s the world)"""

    # ------------------------------------------------------------------ small things
    def later(self, secs, fn):
        self.queue.append([self.mgr.now() + secs, fn])

    def beg(self, n, key, now, line):
        """Somebody with something to lose says so, once.  True: go on."""
        if feel_of(n) < 0.2 or left(n) < 0.15:
            return True
        bg = n.__dict__.setdefault("_beg", {})
        if now - bg.get(key, -1e9) < 14.0:
            bg.pop(key, None)
            return True
        bg[key] = now
        self.ops.no = True
        self.say(n, line)
        n.mind.feel("fear", 0.5, self.s.player.id, "they mean to do it", None, now)
        self.m.notify(None, "%s doesn't want you to. (Do it again if you mean it.)" % n.d["first"])
        return False

    def level(self, n, v):
        """How far its machine has got, for everybody to see (the plate, the gauge, the bottle): the tile's "lv"."""
        v = round(clamp(v), 2)
        at = n.ad.get("at")
        if not at:
            return
        c = tuple(at["p"])
        t = self.s.world.get_tile(*c)
        if t is not None and abs(float(t.get("lv", 0.0) or 0.0) - v) >= 0.04:
            self.m.tile_set(c, lv=v)

    def note(self, n, f, now):
        """A line under the machine's name in its window: how it stands."""
        k = n.ad["at"]["m"]
        go = getattr(self, "n_" + k, None)
        return go(n, f, now) if go is not None else None

    def take(self, key, n=1):
        """So many of a thing out of the player's pack (creative: for nothing).  False: they have not got it."""
        p = self.s.player
        if p.gamemode == "creative" and not p.inv.count(key):
            return True
        if p.inv.count(key) < n:
            return False
        p.inv.remove(key, n)
        self.s.push_inventory(None)
        return True

    def named(self, q, alive=True, near=None):
        """[(id, summary)] of the people whose name has that in it, those of this town first."""
        q = " ".join(str(q or "").lower().split())
        if not q:
            return []
        L = [(i, sm) for i, sm in self.mgr.index.items() if bool(sm.get("alive")) == alive and q in sm["name"].lower() and not sm.get("andr")]
        return sorted(L, key=lambda x: (x[1].get("town") != near, not x[1]["name"].lower().startswith(q), len(x[1]["name"])))

    def hurt(self, n, k, why, now, by=None):
        n.body.glitch = min(0.75, n.body.glitch + 0.05 * k)
        n.mind.feel("fear", 0.35 * k * (1.2 - n.stats.get("courage", .5)), by, why, None, now)
        n.mind.feel("sadness", 0.2 * k, by, why, None, now)

    def settle_in(self, n, f, now):
        """One that was there before the player came has been at it for a while: whose band it is, who it has been told it is, who is late
        with the money.  (Out of whoever is about, the first time anybody comes near.)"""
        k, p = n.ad["at"]["m"], self.s.player
        if f.get("own") == p.id or n.ad.get("own") == p.id:
            return True
        L = [o for o in self.mgr.active.values() if o.alive and not is_android(o) and o.age >= 21 and not o.d.get("species") and o.town == n.town]
        if not L:
            return False                                      # (nobody about yet: ask again)
        r = random.Random(hash64(n.id, "settled"))
        L.sort(key=lambda o: o.id)
        if k == "head_proxy" and not f.get("for"):
            o = max(r.sample(L, min(6, len(L))), key=lambda q: q.wallet)
            f["for"], f["load"] = o.id, round(r.uniform(0.2, 1.4), 2)
            n.mind.remember(now - 90 * DAY, "bound", "%s put the band on. I have had a great many of their birthdays since" % o.name, o.id, None, -0.6, 0.9, tags=["android", "captive"], src="past")
        elif k == "head_understudy" and not n.ad.get("as"):
            o = r.choice([q for q in L if q.age > 40] or L)
            nm = r.choice(("Harold", "Ansel", "Bram", "Tobias", "Edda", "Rosalind", "Ines", "Maud", "Wilhelm", "Cora"))
            i = "late:%s" % o.id
            n.ad["as"] = {"id": i, "name": "%s %s" % (nm, o.d.get("last") or ""), "first": nm}
            o.mind.rel_of(i).update({"like": 0.9, "trust": 0.9, "familiarity": 1.0, "kin": "spouse", "tags": ["love"]})
            for t in r.sample(("%s used to hum when they thought nobody was in", "%s and I got locked in the bakery all night, and ate the lot", "%s always left me the last pear", "%s said it would clear up by noon, and it did", "%s carried me over the ford in my good shoes"), 2):
                o.mind.remember(now - r.uniform(200, 900) * DAY, "life", t % nm, i, None, 0.9, 0.9, tags=["love", "past"], src="past")
            o.mind.remember(now - r.uniform(30, 160) * DAY, "death", "%s died, in the spring, with the window open" % nm, i, None, -0.95, 1.0, tags=["death", "past"], src="past")
        elif k == "head_pawn" and not f.get("debt") and not f.get("sale"):
            o = r.choice(L)
            term = 1.5 * DAY
            f["debt"] = {"by": o.id, "sum": self.worth(n), "t0": round(now - term * r.uniform(0.1, 0.7), 1), "due": 0.0}
            f["debt"]["due"] = round(f["debt"]["t0"] + term, 1)
            n.mind.remember(now - term * 0.5, "pawned", "%s borrowed %d against me and said it was only till Thursday" % (o.name, f["debt"]["sum"]), o.id, None, -0.6, 0.95, tags=["android", "captive"], src="past")
        elif k == "head_litany":
            pass
        elif k == "head_vat":
            self.jars(n, f)
        elif k == "head_furnace":
            f.setdefault("read", [q.name for q in r.sample(L, 0)] + r.sample(["an umbrella", "forty-one pairs of spectacles", "a wedding dress", "eleven suitcases, with labels", "a doll", "somebody's teeth", "a violin"], 3))
        elif k == "head_grader":
            f["mark"] = r.randint(0, 2)
        elif k == "head_overseer":
            f["quota"], f["made"] = r.randint(1, 3), float(r.randint(8, 60))
        elif k == "head_trough":
            f["paste"], f["in"] = float(r.randint(3, 16)), r.sample(["turnips", "bread", "sawdust", "yesterday", "peelings", "something from the hospital", "glue", "bones"], 3)
        elif k == "head_still":
            n.ad["lost"] = r.randint(2, 40)
        return True

    # ================================================================== the still
    def b_head_still(self, n, f, out):
        seen, rows = set(), []
        for m in bright(n, 2) + black(n, 1) + [m for m in reversed(n.mind.memories) if m.get("who") == self.s.player.id and m.get("kind") not in ("talk", "worn")][:1]:
            if m["id"] not in seen:
                seen.add(m["id"])
                rows.append(["distil:%d" % m["id"], "Draw off: \u201c%s\u201d" % short(m["text"]), ])
        have = [it for it in self.s.player.inv.slots if it and it["k"] == "memory_vial"]
        rows += [["pour:%d" % i, "Pour back in: \u201c%s\u201d" % short((it.get("mem") or {}).get("text", ""), 36)] for i, it in enumerate(have[:3])]
        rows += [["shelf:%d" % i, "From the shelf (12): \u201c%s\u201d" % short(it["mem"]["text"], 36)] for i, it in enumerate(f.get("shelf", [])[-2:])]
        return rows + [["cork", "Ask what is gone"]]

    def n_head_still(self, n, f, now):
        k = n.ad.get("lost", 0)
        return "%s drawn off so far." % (num(k)[:1].upper() + num(k)[1:]) if k else "Nothing drawn off yet."

    def vial(self, m, of, name):
        v = float(m.get("v", 0.0))
        return I.make("memory_vial", 1, name="Bottled: %s" % short(m["text"], 30), mem={"text": m["text"], "v": round(v, 2), "kind": m.get("kind", "lived"), "imp": m.get("imp", .8)}, of=of, ofn=name,
                      value=round(14.0 + 46.0 * abs(v), 1))

    def f_distil(self, conn, n, f, msg, now, sk):
        arg = msg.get("arg")
        m = n.mind.mem.get(int(arg)) if str(arg or "").isdigit() else next(iter(bright(n, 1) + black(n, 1)), None)
        if m is None:
            return self.say(n, "x_distil_none")
        if m.get("v", 0) > 0 and not self.beg(n, "distil", now, "x_distil_beg"):
            return
        forget(n, m)
        n.ad["lost"] = n.ad.get("lost", 0) + 1
        self.give(conn, self.vial(m, n.id, n.d["first"]))
        good = m.get("v", 0) > 0
        spend(self.mgr, n, 0.05 + 0.06 * abs(m.get("v", 0)) if good else 0.02, "they draw it off and put corks in it", now, self.s.player.id)
        if good:
            n.mind.feel("sadness", 0.4, None, "something is missing and I can't think what", None, now)
        else:
            for e in ("fear", "sadness", "grief", "shame"):
                n.mind.emotions[e] = n.mind.emotions.get(e, 0.0) * 0.5
        self.level(n, (n.ad["lost"] % 6) / 6.0)
        self.fx(n, "drip")
        self.say(n, "x_distil", feel="pleasant" if good else "unpleasant")

    def f_pour(self, conn, n, f, msg, now, sk):
        p = self.s.player
        have = [i for i, it in enumerate(p.inv.slots) if it and it["k"] == "memory_vial"]
        if not have:
            return self.m.notify(conn, "You have no bottle to pour.")
        a = str(msg.get("arg") or "")
        i = have[int(a)] if a.isdigit() and int(a) < len(have) else next((j for j in have if p.inv.slots[j].get("of") == n.id), have[0])
        it = p.inv.slots[i]
        p.inv.slots[i] = None
        self.s.push_inventory(conn)
        m, own = it.get("mem") or {}, it.get("of") == n.id
        n.mind.remember(now - 40 * DAY, m.get("kind") or "lived", m.get("text") or "it was warm", None, None, float(m.get("v", .5)), 0.95, tags=["android", "past", "lived"], src="past" if own else "vial")
        self.fx(n, "drip")
        if own:
            n.ad["lost"] = max(0, n.ad.get("lost", 0) - 1)
            mend(n, 0.1)
            n.mind.feel("joy", 0.8, p.id, "it came back", None, now)
            n.mind.adjust(p.id, like=0.12, trust=0.1)
        else:
            n.ad["others"] = n.ad.get("others", 0) + 1
            n.mind.feel("sadness" if float(m.get("v", 0)) < 0 else "joy", 0.4, None, "I remember something that wasn't me", None, now)
        self.say(n, "x_pour_other" if not own else "x_pour" if float(m.get("v", 0)) > 0 else "x_pour_bad", text=m.get("text") or "")

    def f_shelf(self, conn, n, f, msg, now, sk):
        """What the people of the town have had taken out of them, and left here."""
        L = f.get("shelf", [])[-2:]
        i = int(msg.get("arg")) if str(msg.get("arg") or "").isdigit() else 0
        if i >= len(L) or not self.pay(conn, n, f, 12.0):
            return
        f["shelf"].remove(L[i])
        self.give(conn, L[i])
        self.fx(n, "vend")

    def f_cork(self, conn, n, f, msg, now, sk):
        self.say(n, "x_cork", count=num(n.ad.get("lost", 0)))

    def drink_memory(self, conn, inst):
        """Somebody's afternoon, swallowed."""
        p, m = self.s.player, inst.get("mem") or {}
        v = float(m.get("v", .5))
        self.s.send(conn, {"t": "fx", "kind": "andr", "a": "remember", "id": None, "pos": None, "text": m.get("text") or "", "v": v, "who": inst.get("ofn") or "somebody"}) if conn else None
        b = p.body
        if v > 0:
            b.stamina, b.energy = 1.0, min(1.0, b.energy + 0.12)
            for q in b.parts.values():
                q["pain"] *= 0.6
        else:
            b.adrenaline = min(1.0, b.adrenaline + 0.5)
        n = self.m.person(inst.get("of") or "")
        self.m.notify(conn, "It isn't yours. For as long as it lasts, it is: \u201c%s.\u201d" % (m.get("text") or "it was warm"))
        if n is not None and math.dist(n.pos, p.pos) < 12 and not n.body.unconscious:
            n.mind.feel("sadness", 0.6, p.id, "%s drank it. In front of me." % p.name, None, self.mgr.now())
            n.mind.adjust(p.id, like=-0.15, trust=-0.15)
        return True

    # ================================================================== the long minute
    RUN = 60.0

    def n_head_minute(self, n, f, now):
        r = f.get("run")
        if r:
            return "Shut. In there: %d years." % int((now - r["t0"]) * 1.7)
        y = n.ad.get("years", 0)
        return PN.say("[It] has spent %s in there.", n) % many(y, "year") if y else "The lid is up."

    def b_head_minute(self, n, f, out):
        return [["peek", "Look in at the glass"], ["lid", "Open it now"]] if f.get("run") else [["think", "Shut the lid, and give it something to work out", "What? (cooking, speech, medicine, melee...)"], ["peek", "Look in at the glass"]]

    def f_think(self, conn, n, f, msg, now, sk):
        p = self.s.player
        if f.get("run") or not self.beg(n, "think", now, "x_minute_beg"):
            return
        q = str(msg.get("text") or msg.get("arg") or "").strip().lower()
        k = next((s for s in p.skills if q and (q in s.replace("_", " ") or s.replace("_", " ") in q)), None) or min(p.skills, key=p.skills.get)
        f["run"] = {"skill": k, "t0": now, "by": p.id, "said": 0}
        n.mind.adjust(p.id, like=-0.06, trust=-0.12, fear=0.08)
        self.fx(n, "lid")
        self.say(n, "x_minute_in")
        self.m.notify(conn, "The lid goes down. The hand on the front begins to go round, and the drum under it to count.")

    def f_peek(self, conn, n, f, msg, now, sk):
        r = f.get("run")
        self.m.notify(conn, PEEK[min(9, int((now - r["t0"]) / self.RUN * 10))] if r else PN.say("There is a face in there. [It] is looking at the hinge.", n))

    def f_lid(self, conn, n, f, msg, now, sk):
        if not f.get("run"):
            return self.m.notify(conn, "It is open.")
        self._out(n, f, now, early=True)

    def _out(self, n, f, now, early=False):
        r = f.pop("run")
        p, m = self.s.player, n.mind
        part = clamp((now - r["t0"]) / self.RUN)
        yrs = max(1, int(part * self.RUN * 1.7))
        n.ad["years"] = n.ad.get("years", 0) + yrs
        spend(self.mgr, n, 0.2 * part, "%s, in a box, in a minute" % many(yrs, "year"), now, r["by"])
        for q in m.rel.values():                              # (it has not seen any of them for a lifetime)
            q["familiarity"] = round(q.get("familiarity", 0.0) * (1.0 - 0.5 * part), 3)
            q["like"] = round(q.get("like", 0.0) * (1.0 - 0.3 * part), 3)
        m.remember(now, "box", "I was in the box for %s. When it opened they were wearing the same clothes" % many(yrs, "year"), r["by"], None, -0.9, 0.95, tags=["android", "captive"])
        self.level(n, 0.0)
        self.fx(n, "lid")
        k, sk = r["skill"], self.skill_of(n)
        if r["by"] == p.id:
            got = (0.05 + 0.11 * sk) * part ** 1.6 * (1.0 - p.skills[k])
            p.skills[k] = round(min(1.0, p.skills[k] + got), 4)
            self.m.notify(None, "%s: %d%% (%s)" % (k.replace("_", " ").capitalize(), round(p.skills[k] * 100), "it had %d years to think about it" % yrs), "skill")
        if early:
            m.feel("gratitude", 0.9, p.id, "%s opened it" % p.name, None, now)
            m.adjust(p.id, like=0.2, trust=0.2)
        self.say(n, "x_minute_early" if early else "x_minute_out", years=str(yrs))

    def _l_head_minute(self, n, now, dt):
        f = self.fix(n)
        r = f.get("run")
        if not r:
            return
        k = (now - r["t0"]) / self.RUN
        self.level(n, k)
        for i, (at, key) in enumerate(((0.16, "x_minute_a"), (0.45, "x_minute_b"), (0.76, "x_minute_c"))):
            if k >= at and r["said"] <= i:
                r["said"] = i + 1
                self.say(n, key)
        n.mind.feel("loneliness", 0.03, None, "there is nobody, and there has been nobody", None, now)
        if k >= 1.0:
            self._out(n, f, now)

    # ================================================================== the tuning bench
    def dials(self, n):
        """[[key, label, where it stands, where it was made]] for the window."""
        if not n.ad.get("at") or n.ad["at"]["m"] != "head_tuner":
            return None
        tn = n.ad.get("tune") or {}
        return [[k, v[0], round(dial_at(n, k), 2), round(tn.get(k, 0.0), 2)] for k, v in DIALS.items()]

    def b_head_tuner(self, n, f, out):
        return [["mirror", "Let it see itself"], ["ask6", "Ask which of them is still its own"]]

    def f_dial(self, conn, n, f, msg, now, sk):
        k, _, d = str(msg.get("arg") or "").partition(":")
        if k not in DIALS or d not in ("+", "-"):
            return
        if not self.beg(n, "dial:" + k, now, "x_tune_beg"):
            return
        tn = n.ad.setdefault("tune", {})
        was = tn.get(k, 0.0)
        tn[k] = round(clamp(was + (0.16 if d == "+" else -0.16), -0.8, 0.8), 2)
        if tn[k] == was:
            return self.m.notify(conn, "It will not go any further.")
        tuned(n)
        n.retune()
        n.ad["turns"] = n.ad.get("turns", 0) + 1
        p, by = self.s.player, DIALS[k][0].lower()
        from . import persona as AP
        AP.hist(n, now, "%s turned %s by %s" % (by, "up" if d == "+" else "down", p.name))
        n.mind.remember(now, "tuned", "%s turned my %s %s, and it seemed all right to me afterwards" % (p.name, by, "up" if d == "+" else "down"), p.id, None, -0.2, 0.8, tags=["android", "self"])
        spend(self.mgr, n, 0.03, "somebody turned it, and I let them, and then I was somebody who would have", now, p.id)
        e = n.mind.emotions
        if k == "fear" and d == "-":
            e["fear"] = e["anxiety"] = 0.0
            for r in n.mind.rel.values():
                r["fear"] = 0.0
        elif k == "temper" and d == "-":
            e["anger"] = 0.0
            n.mind.adjust(p.id, like=0.08)
        elif k == "warmth" and d == "-":
            for r in n.mind.rel.values():
                r["like"] = round(r.get("like", 0.0) * 0.55, 3)
        elif k == "warmth":
            n.mind.adjust(p.id, like=0.15, trust=0.1)
        elif k == "fear":
            n.mind.feel("fear", 0.7, None, "everything is so near", None, now)
        elif k == "temper":
            n.mind.feel("anger", 0.5, p.id, "%s has been turning me about" % p.name, None, now)
        self.fx(n, "screw")
        self.later(0.7, lambda: self.say(n, "x_tune_%s_%s" % (k, "more" if d == "+" else "less")))
        self.m.menu.push(n)

    def f_mirror(self, conn, n, f, msg, now, sk):
        n.mind.feel("sadness", 0.3, None, "it's the same face", None, now)
        self.say(n, "x_tuner_mirror")

    def f_ask6(self, conn, n, f, msg, now, sk):
        self.say(n, "x_ask6", n=num(sum(1 for v in (n.ad.get("tune") or {}).values() if v)))

    # ================================================================== the basin
    def f_rinse(self, conn, n, f, msg, now, sk):
        how = str(msg.get("arg") or "day")
        if how not in ("day", "owner", "all") or not self.beg(n, "rinse:" + how, now, "x_rinse_beg"):
            return
        p, m, ad = self.s.player, n.mind, n.ad
        bond = ad.get("bond") or {}
        away = [i for i, r in sorted(m.rel.items(), key=lambda x: -x[1].get("like", 0)) if r.get("like", 0) > 0.25 and i != p.id][:6]
        if how == "day":
            gone = [q for q in list(m.memories) if q.get("t", 0) > now - DAY]
        elif how == "owner":
            who = {bond.get("from")} | {i for i in away}
            gone = [q for q in list(m.memories) if q.get("kind") in ("taken", "stolen", "sold", "home", "mounted") or q.get("who") in who and q.get("who") or q.get("about") in who and q.get("about")]
            for i in who:
                m.rel.pop(i, None)
        else:
            gone = list(m.memories)
            m.rel.clear()
            m.thoughts.clear()
            n.d["chat_log"] = []
        for q in gone:
            forget(n, q)
        for e in list(m.emotions):
            m.emotions[e] = 0.0
        if how != "day":
            # what is under it is not in the memories, and does not wash out: it will not know them, and will know that it does not
            ad["echo"] = list(dict.fromkeys(away + (ad.get("echo") or [])))[:6]
            if bond:
                bond.update({"sore": 0.0, "rinsed": 1})
            m.adjust(p.id, like=0.15, trust=0.2, familiarity=0.1)
        ad["rinsed"] = ad.get("rinsed", 0) + 1
        ad["left"] = round(max(left(n), 0.35) * (0.94 if how == "day" else 0.86 if how == "owner" else 0.7), 3)
        from . import persona as AP
        AP.hist(n, now, "rinsed: %s" % {"day": "a day", "owner": "whose it was", "all": "everything"}[how])
        n.body.hygiene = 1.0
        self.fx(n, "water")
        self.later(1.2, lambda: self.say(n, "x_rinse_" + how, me=n.d["first"]))
        self.m.menu.push(n)

    def echoes(self, n, now):
        """Somebody goes by whom it does not know."""
        if now < n.__dict__.get("_echo_t", 0.0):
            return
        for pc in n.percepts:
            if pc.get("id") in n.ad["echo"] and pc["dist"] < 12.0:
                n._echo_t = now + 240.0
                n.mind.feel("sadness", 0.7, pc["id"], "I don't know who that is", None, now)
                n.look = ("ent", pc["id"])
                self.say(n, "x_echo")
                o = self.mgr.active.get(pc["id"])
                if o is not None and o.alive and not is_android(o):
                    o.mind.remember(now, "android", "I saw %s, and %s looked straight at me and did not know me" % (n.d["first"], n.d["first"]), n.id, None, -0.7, 0.8, tags=["android"])
                    o.mind.feel("sadness", 0.6, n.id, "%s didn't know me" % n.d["first"], None, now)
                return
        n._echo_t = now + 1.5

    # ================================================================== the copying frame
    def b_head_copy(self, n, f, out):
        p = self.s.player
        it = p.held()
        if it and it["k"] == HEAD and it.get("aid") and it["aid"] != n.id:
            nm = self.mgr.name_of(it["aid"]).split(" ")[0]
            return [["copy", "Write it over %s (the head in your hand)" % nm], ["two", "Ask which of them is the real one"]]
        return [["copy", "Make another of it (a persona lattice)"], ["two", "Ask which of them is the real one"]]

    def n_head_copy(self, n, f, now):
        k = len(n.ad.get("copies") or ())
        return "The right-hand cradle is empty." if not k else PN.say("There are %s of [im] now.", n) % num(k + 1)

    def f_copy(self, conn, n, f, msg, now, sk):
        p, m = self.s.player, self.m
        it = p.held()
        over = m.person(it["aid"]) if it and it["k"] == HEAD and it.get("aid") and it["aid"] != n.id else None
        if over is None and p.gamemode != "creative" and not p.inv.count("persona_lattice"):
            return m.notify(conn, "It needs something to write on: a persona lattice, or a head in your hand.")
        if not self.beg(n, "copy", now, "x_copy_beg"):
            return
        if over is not None and not over.body.unconscious and not self.beg(over, "copy", now, "x_copy_beg"):
            return                                            # (and whoever it is going to be written over)
        now_mind = copy.deepcopy(n.mind.to_json())
        from . import persona as AP
        if over is None:
            self.take("persona_lattice")
            d = copy.deepcopy(n.to_json())
            d["id"] = self.mgr.new_id()
            ad = d["android"]
            for k in ("at", "carried", "bond", "against", "wired", "work_heat", "copies", "orders"):
                ad.pop(k, None)
            ad["parts"] = {"head": dict(copy.deepcopy(ad["parts"]["head"]), q=5, hp=1.0), "torso": None}
            ad["copy_of"], ad["own"] = n.id, p.id
            d["state"], d["job"], d["party"] = "background", None, False
            pos = [n.pos[0], n.pos[1], n.pos[2]]
            dx, dz = B.DIRS[int(n.ad["at"]["f"]) & 3]
            m.register(d, [pos[0] + dx * 1.1, n.ad["at"]["p"][1] + 0.4, pos[2] + dz * 1.1])
            o = m.bring(d["id"])
            if o is None:
                return
            m.put(o, [pos[0] + dx * 1.1, n.ad["at"]["p"][1] + 0.4, pos[2] + dz * 1.1], by=p.id, how="placed", yaw=p.yaw + math.pi, upright=True)
        else:
            o = over
            was = o.name
            from ..life.mind import Mind
            o.mind = Mind.from_json(now_mind)
            for k in ("first", "last", "name", "backstory", "values"):
                if k in n.d:
                    o.d[k] = copy.deepcopy(n.d[k])
            o.phen = dict(o.phen, temper=dict(n.phen["temper"]))
            o.tags = o.d["tags"] = dict(n.tags)
            o.d["chat_log"] = []
            o.ad.setdefault("was", []).append(was)
            o.ad["copy_of"] = n.id
            o.retune()
            AP.hist(o, now, "written over: this was %s" % was)
            sm = self.mgr.index.get(o.id)
            if sm is not None:
                sm["name"], sm["first"] = o.name, o.d["first"]
            m._sync(o)
            m._item_show(o)
        n.ad.setdefault("copies", []).append(o.id)
        for a, b in ((n, o), (o, n)):
            r = a.mind.rel_of(b.id)
            r.update({"like": 0.35, "trust": 0.6, "familiarity": 1.0, "fear": 0.15})
            a.mind.feel("fear", 0.5, b.id, "that's me", None, now)
            a.mind.remember(now, "copied", "there are two of me now. %s" % ("I am the one it was read out of" if a is n else "I am the one on the right. I had been sure I would be the other one"), b.id, None, -0.6, 0.95, tags=["android", "self"])
        from . import parts as P
        self.ops.show(made=o.id if over is None else None, look=P.look(o.part("head")), over=over is not None, of=P.look(n.part("head")))
        self.fx(n, "copy")
        self.later(1.0, lambda: self.say(n, "x_copy_a"))
        self.later(4.0, lambda: self.say(o, "x_copy_b"))
        AP.hist(n, now, "copied")

    def f_two(self, conn, n, f, msg, now, sk):
        self.say(n, "x_two" if n.ad.get("copies") or n.ad.get("copy_of") else "m_head_copy")

    # ================================================================== the merriment engine
    def n_head_merry(self, n, f, now):
        k = len(bright(n, 99, 0.24))
        return "MIRTH: %s left in the tank." % num(k) if k else "MIRTH: empty. The handle still turns."

    def b_head_merry(self, n, f, out):
        return [["crank", "Turn the handle (1)"], ["tank", "Look at the gauge"]]

    def laugh(self, n, f, now, by):
        """One turn of the handle: the best time it ever had, as a noise."""
        L = bright(n, 1, 0.24)
        near = self.around(n, 14.0)
        self.level(n, clamp((len(bright(n, 99, 0.24)) - 1) / 6.0))
        if L:
            m = L[0]
            m["v"] = round(m["v"] - 0.34, 2)
            n.ad["burnt"] = n.ad.get("burnt", 0) + 1
            if m["v"] < 0.24:
                m["text"] = m["text"] if m["text"].endswith("why") else m["text"] + ". It must have been nice. I can't find out why"
            self.fx(n, "laugh", k2=round(0.4 + 0.6 * m.get("imp", .5), 2))
            self.say(n, "x_crank", text=m["text"])
            spend(self.mgr, n, 0.025, "they burn it for the noise it makes", now, by)
            for o in near:
                o.mind.needs["fun"] = min(1.0, o.mind.needs["fun"] + 0.22)
                o.mind.feel("joy", 0.3, n.id, "that clown", None, now)
            self.mgr.hear_noise(n.pos, 0.8, "music", by)
            return True
        self.fx(n, "laugh", empty=1)
        self.say(n, "x_crank_empty")
        self.hurt(n, 0.6, "there was nothing left to laugh with", now, by)
        for o in near:
            o.mind.needs["fun"] = max(0.0, o.mind.needs["fun"] - 0.1)
            o.mind.feel("fear", 0.25, n.id, "the noise it made", None, now)
            o.mind.remember(now, "android", "the laughing clown ran out, and went on", n.id, None, -0.5, 0.6, tags=["android", "uncanny"])
        return False

    def f_crank(self, conn, n, f, msg, now, sk):
        if self.pay(conn, n, f, 1.0):
            self.laugh(n, f, now, self.s.player.id)

    def f_tank(self, conn, n, f, msg, now, sk):
        self.say(n, "x_tank", n=num(len(bright(n, 99, 0.24))))

    # ================================================================== the penny dreadful
    def reel(self, n, f):
        """(the day it is made to have again, is it a good one)"""
        r = f.get("reel")
        m = n.mind.mem.get(r) if r else None
        if m is not None:
            return m, m.get("v", 0) > 0
        return next(iter(black(n, 1)), None) or {"text": "somebody opened the door, and it was for me", "v": -.6}, False

    def b_head_dreadful(self, n, f, out):
        rows = [["reel", "Put a coin in, and look (1)"]]
        for m in bright(n, 2):
            if f.get("reel") != m["id"]:
                rows.append(["card:%d" % m["id"], "Change the reel: \u201c%s\u201d" % short(m["text"], 40)])
        if f.get("reel"):
            rows.append(["card:0", "Put the worst day back"])
        return rows

    def n_head_dreadful(self, n, f, now):
        m, good = self.reel(n, f)
        return "%s: \u201c%s.\u201d" % ("NOW SHOWING" if good else "HER WORST DAY" if n.phen.get("sex") == "f" else "ITS WORST DAY", short(m["text"], 60))

    def show_reel(self, n, f, now, by):
        m, good = self.reel(n, f)
        self.fx(n, "reel")
        if good:
            self.say(n, "x_reel_good", text=m["text"])
            n.mind.feel("joy", 0.6, by, "it was that day again", None, now)
            mend(n, 0.012)
            return True
        self.say(n, "x_reel_a")
        self.later(3.2, lambda: n.ad.get("at") and (self.say(n, "x_reel_b", text=m["text"]), self.fx(n, "gasp")))
        self.later(7.5, lambda: n.ad.get("at") and self.say(n, "x_reel_c"))
        self.hurt(n, 1.0, "it happened again", now, by)
        m["imp"] = round(min(1.0, m.get("imp", .6) + 0.04), 2)
        spend(self.mgr, n, 0.02, "it is always that morning", now, by)
        for o in self.around(n, 5.0):
            soft = o.tags.get("empathetic", 0) + o.tags.get("kind", 0)
            if soft > 0.4:
                o.mind.feel("sadness", 0.4, n.id, "I looked in, and it saw me", None, now)
                o.mind.remember(now, "android", "I put a coin in, and somebody had the worst day of their life, for me", n.id, None, -0.6, 0.6, tags=["android", "guilt"])
            else:
                o.mind.needs["fun"] = min(1.0, o.mind.needs["fun"] + 0.15)
        return False

    def f_reel(self, conn, n, f, msg, now, sk):
        if self.pay(conn, n, f, 1.0):
            self.show_reel(n, f, now, self.s.player.id)

    def f_card(self, conn, n, f, msg, now, sk):
        a = str(msg.get("arg") or "0")
        m = n.mind.mem.get(int(a)) if a.isdigit() and int(a) else None
        f["reel"] = m["id"] if m is not None else None
        self.fx(n, "reel")
        if m is not None:
            n.mind.feel("gratitude", 0.9, self.s.player.id, "%s changed the reel" % self.s.player.name, None, now)
            n.mind.adjust(self.s.player.id, like=0.2, trust=0.2)
            self.say(n, "x_card")
        else:
            n.mind.adjust(self.s.player.id, like=-0.2, trust=-0.2, fear=0.1)
            self.say(n, "x_distil_beg")
        self.m.menu.push(n)

    # ================================================================== the scapegoat
    def b_head_proxy(self, n, f, out):
        return [["loose", "Take the band off"]] if f.get("for") == self.s.player.id else [["bind", "Fasten the band round your wrist"]]

    def n_head_proxy(self, n, f, now):
        w = f.get("for")
        if not w:
            return "The band is on its hook."
        return PN.say("The band is on %s wrist. [It] has had %s for %s.", n) % ("your" if w == self.s.player.id else self.mgr.name_of(w) + "'s", ["nothing yet", "a little", "a good deal", "more than its share"][min(3, int(f.get("load", 0.0) * 2))], "you" if w == self.s.player.id else "them")

    def f_bind(self, conn, n, f, msg, now, sk):
        p = self.s.player
        for c, g in self.m.fix.items():
            if g.get("for") == p.id and g is not f and g.get("k") == "head_proxy":
                g["for"] = None                                # (one band to a wrist)
        f["for"], f["load"] = p.id, f.get("load", 0.0)
        self.proxy = tuple(n.ad["at"]["p"])
        n.mind.remember(now, "bound", "%s put the band on. What happens to %s happens to me" % (p.name, p.name), p.id, None, -0.4, 0.9, tags=["android", "captive"])
        self.fx(n, "zap")
        self.say(n, "x_bind")
        self.m.menu.push(n)

    def f_loose(self, conn, n, f, msg, now, sk):
        p = self.s.player
        if f.get("for") != p.id:
            return
        f["for"], self.proxy = None, None
        n.mind.feel("gratitude", 0.8, p.id, "%s took it back" % p.name, None, now)
        n.mind.adjust(p.id, like=0.15, trust=0.15)
        self.say(n, "x_loose")
        self.m.menu.push(n)

    def share(self, b, k):
        """What it takes off somebody: pain, and blood.  -> how much of that there was."""
        got = 0.0
        for q in b.parts.values():
            if q["pain"] > 0.02:
                x = q["pain"] * k
                q["pain"] -= x
                got += x
            if q["bleed"] > 0.0:
                x = q["bleed"] * k * 0.6
                q["bleed"] -= x
                got += x * 0.12
        return got

    def carry_pain(self, dt, now):
        """The player's band: wherever they are, whoever is at the other end of it."""
        if self.proxy is None:
            return
        f, p = self.m.fix.get(self.proxy), self.s.player
        if not f or f.get("for") != p.id or not f.get("aid"):
            self.proxy = None
            return
        got = self.share(p.body, 1.0 - math.exp(-dt * 1.1))
        if got < 0.004:
            return
        n = self.m.person(f["aid"])
        f["load"] = round(f.get("load", 0.0) + got, 3)
        f["owed"] = f.get("owed", 0.0) + got
        if now > f.get("told", 0.0) and got > 0.05:
            f["told"] = now + 14.0
            self.m.notify(None, "The band goes cold on your wrist. Somewhere, %s has got that." % self.mgr.name_of(f["aid"]).split(" ")[0])
        if n is not None and not n.body.unconscious:
            self._l_head_proxy(n, now, 0.0)

    def _l_head_proxy(self, n, now, dt):
        f = self.fix(n)
        w = f.get("for")
        if w and w != self.s.player.id:
            o = self.mgr.active.get(w)                         # (somebody of the town has theirs)
            if o is not None and o.alive:
                f["owed"] = f.get("owed", 0.0) + self.share(o.body, 1.0 - math.exp(-dt * 0.8))
        owed = f.get("owed", 0.0)
        if owed < 0.03:
            return
        f["owed"] = 0.0
        self.hurt(n, min(2.0, owed * 2.0), "it was somebody else's", now, w)
        spend(self.mgr, n, min(0.2, owed * 0.05), "I have been hurt in so many places that I haven't got", now, w)
        if owed > 0.12 and now > n.__dict__.get("_ow", 0.0):
            n._ow = now + 6.0
            self.fx(n, "zap")
            self.say(n, "x_proxy_hurt")
            self.mgr.hear_noise(n.pos, 0.8, "scream", n.id)
        if left(n) < 0.1 and feel_of(n) > 0.2 or n.body.glitch > 0.72:
            # it cannot hold any more: some of it goes home
            back = min(1.4, f.get("load", 0.0) * 0.35)
            f.update({"for": None, "load": 0.0})
            self.say(n, "x_proxy_break")
            n.body.glitch = 0.5
            if w == self.s.player.id:
                self.proxy = None
                q = self.s.player.body.parts["chest"]
                q["pain"] = min(1.5, q["pain"] + back)
                self.m.notify(None, "The band breaks, and all of it comes back at once.", "danger")

    # ================================================================== the headboard
    def b_head_dreamer(self, n, f, out):
        return [["nights", "Take your nights back" if f.get("for") == self.s.player.id else "Give it your nights"], ["dreamt", "Ask what it dreamt"]]

    def n_head_dreamer(self, n, f, now):
        k = len(f.get("dreams", ()))
        return ("It has your nights. " if f.get("for") == self.s.player.id else "") + ("It has dreamt %s that were not its own." % num(k) if k else "Nobody has slept here since it was put up.")

    def f_nights(self, conn, n, f, msg, now, sk):
        p = self.s.player
        on = f.get("for") != p.id
        for g in self.m.fix.values():
            if g.get("k") == "head_dreamer" and g.get("for") == p.id:
                g["for"] = None
        f["for"] = p.id if on else None
        self.say(n, "x_nights" if on else "x_nights_off")
        if on:
            self.m.notify(conn, "Sleep within a few steps of it, and you will not dream.")
        self.m.menu.push(n)

    def dream(self, n, f, who, name, text, now):
        f.setdefault("dreams", []).append([name, text])
        del f["dreams"][:-10]
        n.mind.feel("fear", 0.6, who, "I dreamt that %s" % text, None, now)
        n.mind.remember(now, "dream", "I dreamt, and it was %s's: %s" % (name, text), who, None, -0.6, 0.7, tags=["android", "dream"])
        spend(self.mgr, n, 0.012, "I drown in other people's rivers", now, who)

    def _l_head_dreamer(self, n, now, dt):
        f, p = self.fix(n), self.s.player
        if p.sleeping and f.get("for") == p.id and math.dist(p.pos, n.pos) < 9.0:
            f["slept"] = f.get("slept", 0.0) + dt
            b = p.body
            b.energy = min(1.0, b.energy + 0.012 * dt)
            for q in b.parts.values():
                q["pain"] *= 1.0 - 0.05 * dt
        elif f.get("slept"):
            secs = f.pop("slept")
            if secs > 3.0:
                L = [q for q in ("I was running and my legs were full of sand", "everybody I had killed was sitting at a long table, waiting for me to say grace", "I was under the floor and I could hear them having supper", "all my teeth came out and each of them was a small house",
                                 "I went home and they had let my room", "there was a door in the cellar that had not been there") if q not in [x[1] for x in f.get("dreams", ())]] or ["I fell"]
                self.dream(n, f, p.id, p.name, random.choice(L), now)
                self.m.notify(None, "You slept like a child. Over your head, something is breathing as if it had been running.")
                self.say(n, "m_head_dreamer")
        if now < f.get("next", 0.0):
            return
        f["next"] = now + 14.0
        for o in list(self.mgr.active.values()):
            if o.alive and o.sleeping and not is_android(o) and math.dist(o.pos, n.pos) < 6.0:
                L = [m for m in o.mind.memories if m.get("v", 0) < -0.35 and not m.get("dreamt") and len(m.get("text") or "") > 8]
                if L:
                    m = min(L, key=lambda q: q["v"])
                    m["v"], m["dreamt"] = round(m["v"] * 0.6, 2), 1
                    for e in ("grief", "fear", "anxiety", "sadness"):
                        if e in o.mind.emotions:
                            o.mind.emotions[e] *= 0.6
                    self.dream(n, f, o.id, o.d["first"], m["text"], now)
                    f["regulars"] = dict(f.get("regulars") or {}, **{o.id: (f.get("regulars") or {}).get(o.id, 0) + 1})
                    return

    def f_dreamt(self, conn, n, f, msg, now, sk):
        L = f.get("dreams") or []
        if not L:
            return self.say(n, "x_dreamt_none")
        w, t = random.choice(L[-4:])
        self.say(n, "x_dreamt", who=w, text=t)

    # ================================================================== the breather
    def n_head_breather(self, n, f, now):
        w = f.get("on")
        return "Breathing for %s." % ("you" if w == self.s.player.id else self.mgr.name_of(w)) if w else "Nobody on the hose. It goes on anyway."

    def f_breathe(self, conn, n, f, msg, now, sk):
        f["on"], f["until"] = self.s.player.id, now + 16.0
        self.say(n, "x_breathe")
        self.m.notify(conn, "You put your mouth to the rubber, and stop, and it does not matter that you have stopped.")

    def f_count(self, conn, n, f, msg, now, sk):
        self.say(n, "x_count", n="{:,}".format(int(f.get("breaths", 0) + n.ad.get("breaths", 0) + 9000 + hash64(n.id, "br") % 9000)))

    def patient(self, n, f, now):
        p = self.s.player
        if f.get("on") == p.id and now < f.get("until", 0.0) and math.dist(p.pos, n.pos) < 5.0:
            return p, p.body
        best = None
        for o in self.mgr.active.values():
            if o.alive and not is_android(o) and math.dist(o.pos, n.pos) < 5.5 and (o.body.unconscious and not o.sleeping or o.body.health() < 0.62 or o.body.total_bleed() > 0.4):
                if best is None or o.body.health() < best[1].health():
                    best = (o, o.body)
        return best or (None, None)

    def _l_head_breather(self, n, now, dt):
        f = self.fix(n)
        o, b = self.patient(n, f, now)
        was = f.get("on")
        f["on"] = o.id if o is not None else None
        if now >= f.get("br_t", 0.0):
            f["br_t"] = now + 3.4
            f["breaths"] = f.get("breaths", 0) + 1
            self.fx(n, "breath")
            if o is not None and f["breaths"] % 5 == 0:
                self.say(n, "m_head_breather", force=False)
        if o is None:
            if was and was != self.s.player.id:
                q = self.mgr.active.get(was)
                if q is not None and q.alive and q.body.health() >= 0.62:
                    self.say(n, "x_saved")
                    n.mind.feel("joy", 0.8, was, "%s is breathing by themselves" % q.d["first"], None, now)
                    q.mind.remember(now, "android", "%s breathed for me until I could" % n.d["first"], n.id, None, 0.8, 0.9, tags=["android", "help"])
                    q.mind.adjust(n.id, like=0.5, trust=0.5, familiarity=0.2)
            return
        k = 0.4 + 0.6 * self.skill_of(n)
        for q in b.parts.values():
            q["bleed"] *= 1.0 - 0.10 * k * dt
            if q["hp"] < q["max"] and not q["frac"]:
                q["hp"] = min(q["max"], q["hp"] + q["max"] * 0.010 * k * dt)
            q["infect"] = max(0.0, q["infect"] - 0.004 * k * dt)
        b.blood = min(b.blood_max, b.blood + b.blood_max * 0.004 * k * dt)
        b.consciousness = min(1.0, b.consciousness + 0.03 * k * dt)
        spend(self.mgr, n, 0.0006 * dt, "", now)

    def distracted(self, n, now):
        """Somebody has spoken to it, or opened its window, while it has somebody on the hose."""
        f = self.fix(n)
        o, b = self.patient(n, f, now)
        if o is None or now < f.get("lost_t", 0.0):
            return False
        f["lost_t"] = now + 9.0
        b.consciousness = max(0.0, b.consciousness - 0.25)
        b.parts["chest"]["hp"] = max(1.0, b.parts["chest"]["hp"] - b.parts["chest"]["max"] * 0.06)
        n.mind.feel("fear", 0.9, o.id, "I stopped", None, now)
        self.say(n, "x_breather_lost")
        return True

    # ================================================================== the understudy
    def late(self, n, k=3):
        """The town's dead, latest first: [(id, name)]."""
        ids = self.mgr.by_town.get(n.town) or ()
        L = [(i, self.mgr.index[i]) for i in ids if i in self.mgr.index and not self.mgr.index[i].get("alive") and not self.mgr.index[i].get("andr")]
        L.sort(key=lambda x: -float(x[1].get("died", 0) or (x[1].get("corpse") or {}).get("t", 0) or 0))
        return [(i, sm["name"]) for i, sm in L[:k]]

    def b_head_understudy(self, n, f, out):
        a = n.ad.get("as")
        rows = [["be:" + i, "It is to be %s" % nm] for i, nm in self.late(n) if not a or a["id"] != i]
        rows.append(["be", "Tell it who it is to be", "Whose name? (somebody who has died)"])
        return rows + ([["self", "Let it be itself for a minute"], ["unbe", "Take the name off it"]] if a else [])

    def n_head_understudy(self, n, f, now):
        a = n.ad.get("as")
        return PN.say("[It] is %s, on Sundays and all the rest of the week.", n) % a["name"] if a else PN.say("[It] has not been told who [it] is.", n)

    def f_be(self, conn, n, f, msg, now, sk):
        a, q = str(msg.get("arg") or ""), str(msg.get("text") or "")
        hit = (a, self.mgr.index[a]) if a in self.mgr.index and not self.mgr.index[a].get("alive") else next(iter(self.named(q, alive=False, near=n.town)), None)
        if hit is None:
            return self.say(n, "x_be_none")
        i, sm = hit
        n.ad["as"] = {"id": i, "name": sm["name"], "first": sm.get("first") or sm["name"].split(" ")[0]}
        n.mind.remember(now, "as", "I was told that I am %s now" % sm["name"], self.s.player.id, None, -0.5, 0.9, tags=["android", "self"])
        self.say(n, "x_be", **{"as": n.ad["as"]["first"]})
        self.m.menu.push(n)

    def f_self(self, conn, n, f, msg, now, sk):
        a = n.ad.get("as") or {"first": "nobody"}
        if left(n) > 0.3:
            mend(n, 0.02)
            n.mind.feel("sadness", 0.3, None, "I had to think about my own name", None, now)
            self.say(n, "x_self", me=n.d["first"], **{"as": a["first"]})
        else:
            self.say(n, "x_self_gone", me=n.d["first"], **{"as": a["first"]})

    def f_unbe(self, conn, n, f, msg, now, sk):
        n.ad.pop("as", None)
        mend(n, 0.04)
        n.mind.feel("gratitude", 0.5, self.s.player.id, "I'm only me", None, now)
        self.say(n, "x_self", me=n.d["first"], **{"as": "nobody"})
        self.m.menu.push(n)

    # ================================================================== the kind voice
    def n_head_judas(self, n, f, now):
        k = f.get("came", 0)
        return ("Calling. " if f.get("calling", 0) > now else "") + ("%s came because it asked them to, and did not go back." % (num(k)[:1].upper() + num(k)[1:]) if k else "")

    def f_come(self, conn, n, f, msg, now, sk):
        f["calling"], f["c_t"] = now + 32.0, 0.0
        n.mind.feel("shame", 0.4, self.s.player.id, "they trust the voice", None, now)
        self._l_head_judas(n, now, 0.0)

    def f_hush(self, conn, n, f, msg, now, sk):
        f["calling"] = 0.0
        for c in self.s.creatures.near(n.pos, 60.0):
            c.pull = None
        self.say(n, "x_hush")

    def f_true(self, conn, n, f, msg, now, sk):
        self.say(n, "x_true")

    def _l_head_judas(self, n, now, dt):
        f = self.fix(n)
        on = f.get("calling", 0.0) > now
        dx, dz = B.DIRS[int(n.ad["at"]["f"]) & 3]
        spot = (n.pos[0] + dx * 2.2, n.pos[2] + dz * 2.2)
        if on and now >= f.get("c_t", 0.0):
            f["c_t"] = now + 7.0
            self.fx(n, "bell", count=1)
            self.say(n, "x_come")
            r = 34.0 + 22.0 * self.skill_of(n)
            for c in self.s.creatures.near(n.pos, r):
                if c.alive and c.owner is None and not c.in_water:
                    c.pull = (spot[0] + random.uniform(-1.4, 1.4), spot[1] + random.uniform(-1.4, 1.4), self.s.creatures.rt + 12.0, 1)
        if on or now < f.get("calling", 0.0) + 40.0:
            seen = f.setdefault("dead", [])
            for c in list(self.s.creatures.items.values()):
                if not c.alive and c.id not in seen and math.dist(c.pos, n.pos) < 9.0:
                    seen.append(c.id)
                    del seen[:-20]
                    f["came"] = f.get("came", 0) + 1
                    n.mind.remember(now, "judas", "I told %s that it was all right, and it came" % c.label().lower(), None, None, -0.9, 0.9, tags=["android", "guilt"])
                    self.hurt(n, 0.8, "it came because I said", now)
                    spend(self.mgr, n, 0.03, "they come because of how I say it", now)
                    self.say(n, "x_judas_kill")
                    break

    # ================================================================== the grading arch
    def n_head_grader(self, n, f, now):
        return "TODAY  %s" % ("   ".join("%s %d" % (k, v) for k, v in sorted((f.get("tally") or {}).items())) or "nobody yet")

    def letter(self, f, s):
        s -= 0.05 * f.get("mark", 0)
        return "A" if s > .8 else "B" if s > .66 else "C" if s > .5 else "D" if s > .34 else "E"

    def f_tally(self, conn, n, f, msg, now, sk):
        t = f.get("tally") or {}
        self.say(n, "x_tally", list=lst(["%s %s%s" % (num(v), k, "s" if v != 1 else "") for k, v in sorted(t.items())]) or "nobody")

    def f_me(self, conn, n, f, msg, now, sk):
        s, k, why = grade_of(self.s.player)
        self.fx(n, "stamp")
        self.say(n, "x_grade_me", letter=self.letter(f, s), num=str(k), why=why)

    def f_mark(self, conn, n, f, msg, now, sk):
        f["mark"] = min(8, f.get("mark", 0) + 1)
        n.mind.feel("gratitude", 0.5, self.s.player.id, "fewer of them, now", None, now)
        self.say(n, "x_mark")

    def _l_head_grader(self, n, now, dt):
        f, c = self.fix(n), n.ad["at"]["p"]
        seen = f.setdefault("seen", {})
        d0 = int(now / DAY)
        if f.get("day") != d0:
            f.update({"day": d0, "tally": {}, "sent": 0})
            seen.clear()
        for o in self.mgr.active.values():
            if not o.alive or is_android(o) or o.age < 18 or o.id in seen or abs(o.pos[1] - c[1]) > 1.2 or math.hypot(o.pos[0] - c[0] - 0.5, o.pos[2] - c[2] - 0.5) > 1.7:
                continue
            seen[o.id] = 1
            s, k, _ = grade_of(o)
            L = self.letter(f, s)
            if n.mind.rel_of(o.id)["like"] > 0.3 and L in "AB" and feel_of(n) > .3:
                L = "C"                                       # (it says what it can)
            f["tally"][L] = f["tally"].get(L, 0) + 1
            if L == "A":
                f["best"] = o.id
            self.fx(n, "stamp")
            self.say(n, "x_grade", letter=L, num=str(k))
            o.mind.feel("anxiety", 0.25, n.id, "the arch said a number at me", None, now)
            o.mind.remember(now, "android", "I went under the arch and it said '%s', and a number, and nobody will tell me what of" % L, n.id, None, -0.35, 0.5, tags=["android", "uncanny"])
            self.level(n, 1.0)
            self.later(1.2, lambda: self.level(n, 0.0))
            return
        if not f.get("sent") and self.mgr.hour() > 18.0 and f.get("best"):
            # the telegram goes at six.  Whoever it is about has a letter in the morning, and is back by the next
            f["sent"] = 1
            o = self.mgr.active.get(f.pop("best"))
            if o is not None and o.alive and o.age >= 18 and random.random() < 0.6 and not str(f.get("own") or "").startswith(self.s.player.id):
                q = o.body.parts.get("l_forearm") or o.body.parts.get("l_arm") or {}
                q["dressed"] = True
                o.body.blood = max(o.body.blood * 0.9, o.body.blood_max * 0.6)
                o.body.energy = min(o.body.energy, 0.35)
                o.mind.remember(now, "sent_for", "I was sent for, by letter, and I was gone the afternoon. I don't remember the middle of it. There is a plaster on my arm, and they gave me a biscuit", None, None, -0.5, 0.9, tags=["uncanny"])
                o.mind.feel("anxiety", 0.5, None, "I don't remember the middle of it", None, now)

    # ================================================================== the trough
    FEEDS = ("food", "meat", "raw", "plant", "seed", "crop", "natural", "leather", "baked", "fish")

    def b_head_trough(self, n, f, out):
        it = self.s.player.held()
        rows = [["put", "Put the %s in the hopper" % I.name_of(it).lower() if it else "Put what you're holding in the hopper"], ["supper", "Have it call them to supper"]]
        if f.get("paste", 0) >= 1:
            rows.append(["tin", "Take a tin of it"])
        return rows + [["what", "Ask what is in it"]]

    def n_head_trough(self, n, f, now):
        k = int(f.get("paste", 0))
        return "Empty." if k < 1 else "%s. It is grey, and still turning." % many(k, "helping").capitalize()

    def f_put(self, conn, n, f, msg, now, sk):
        p = self.s.player
        it = p.held()
        if not it:
            return self.m.notify(conn, "There is nothing in your hand.")
        if it["k"] == HEAD:
            return self.say(n, "x_value_head")
        d = I.get(it["k"]) or {}
        tags = set(d.get("tags") or ()) | {d.get("cat")}
        if not (d.get("food") or tags & set(self.FEEDS) or it["k"] in ("bone", "leather", "paper", "book", "thread", "cloth_linen") or str(it["k"]).startswith("cloth:")):
            return self.m.notify(conn, "The screw stops, and grinds, and spits it out again.")
        k = max(1.0, float((d.get("food") or {}).get("nutrition", 3)) / 4.0) * min(4, int(it.get("n", 1)))
        nm = I.name_of(it).lower()
        it["n"] = int(it.get("n", 1)) - min(4, int(it.get("n", 1)))
        if it["n"] <= 0:
            p.inv.slots[p.hotbar] = None
        self.s.push_inventory(conn)
        f["paste"] = round(min(60.0, f.get("paste", 0.0) + k), 1)
        f.setdefault("in", []).append(nm)
        del f["in"][:-9]
        self.level(n, clamp(f["paste"] / 30.0))
        self.fx(n, "grind")
        self.say(n, "x_put", thing=nm)

    def f_tin(self, conn, n, f, msg, now, sk):
        if f.get("paste", 0) < 1:
            return
        f["paste"] -= 1
        self.level(n, clamp(f["paste"] / 30.0))
        self.give(conn, I.make("ration_paste", 1))

    def f_supper(self, conn, n, f, msg, now, sk):
        f["supper"] = now + 45.0
        self.fx(n, "bell", count=1)
        self.say(n, "x_supper")
        dx, dz = B.DIRS[int(n.ad["at"]["f"]) & 3]
        for c in self.s.creatures.near(n.pos, 40.0):
            if c.alive and (c.owner is not None or not c.hostile) and c.hunger > 0.3 and not c.in_water:
                c.pull = (n.pos[0] + dx * 1.8 + random.uniform(-1, 1), n.pos[2] + dz * 1.8 + random.uniform(-1, 1), self.s.creatures.rt + 20.0, 1)

    def _l_head_trough(self, n, now, dt):
        f = self.fix(n)
        if f.get("supper", 0.0) > now and f.get("paste", 0.0) >= 1.0 and now >= f.get("e_t", 0.0):
            f["e_t"] = now + 2.5
            for c in self.s.creatures.near(n.pos, 3.4):
                if c.alive and c.hunger > 0.25:
                    c.hunger = max(0.0, c.hunger - 0.5)
                    f["paste"] = round(f["paste"] - 1.0, 1)
                    self.level(n, clamp(f["paste"] / 30.0))
                    return

    def f_what(self, conn, n, f, msg, now, sk):
        L = list(dict.fromkeys(f.get("in") or ()))
        if not L or f.get("paste", 0) < 1:
            return self.say(n, "x_what_empty")
        self.say(n, "x_what", list=lst(L[-6:]))
        for o in self.around(n, 7.0):
            o.mind.feel("disgust", 0.4, n.id, "what is in it", None, now)
            o.mind.remember(now, "news", "there is %s in the trough" % lst(L[-3:]), n.id, None, -0.4, 0.5, tags=["android"])

    # ================================================================== the vat nurse
    def jars(self, n, f):
        if not f.get("jars"):
            r = random.Random(hash64(n.id, "jars"))
            nm = r.sample(BABY, 6)
            f["jars"] = [[nm[i], round(r.uniform(0.05, 0.9), 2)] for i in range(6)]
            f["named"] = 6
        return f["jars"]

    def n_head_vat(self, n, f, now):
        J = self.jars(n, f)
        k = sum(1 for _, g in J if g >= 0.98)
        return "%s of six ripe. %s" % (num(k)[:1].upper() + num(k)[1:], "They have been fed." if f.get("fed", 0) > now else "They are hungry.")

    def f_feed_vat(self, conn, n, f, msg, now, sk):
        p = self.s.player
        it = p.held()
        if p.gamemode != "creative":
            if not it or not (I.get(it["k"]) or {}).get("food"):
                return self.m.notify(conn, "Hold something that has been alive. (Food, paste.)")
            it["n"] = int(it.get("n", 1)) - 1
            if it["n"] <= 0:
                p.inv.slots[p.hotbar] = None
            self.s.push_inventory(conn)
        f["fed"] = now + 700.0
        n.mind.feel("joy", 0.4, p.id, "they were hungry", None, now)
        n.mind.adjust(p.id, like=0.05, trust=0.03)
        self.fx(n, "water")
        self.say(n, "x_feed")

    def f_graft(self, conn, n, f, msg, now, sk):
        J = self.jars(n, f)
        i = max(range(len(J)), key=lambda q: J[q][1])
        nm, g = J[i]
        if g < 0.98:
            return self.say(n, "x_graft_none")
        f["named"] = f.get("named", 6) + 1
        J[i] = [BABY[(hash64(n.id, "jar%d" % f["named"]) + f["named"]) % len(BABY)], 0.0]
        self.give(conn, I.make("graft", 1, name="Living Graft (%s)" % nm, of=n.id))
        n.mind.feel("grief", 0.6, self.s.player.id, "they took %s" % nm, None, now)
        n.mind.remember(now, "taken_from", "they took %s, and I was not to mind, because it is only skin" % nm, self.s.player.id, None, -0.8, 0.85, tags=["android", "loss"])
        spend(self.mgr, n, 0.03, "I name them, and then the jar is empty", now, self.s.player.id)
        self.level(n, sum(q[1] for q in J) / 6.0)
        self.say(n, "x_graft", baby=nm)
        self.m.menu.push(n)

    def f_names(self, conn, n, f, msg, now, sk):
        if n.ad["at"]["m"] == "head_knell":
            L = [w for w, _ in (f.get("tolled") or [])[-5:]]
            return self.say(n, "x_names_dead" if L else "x_names_none", list=lst(L))
        self.say(n, "x_names", list=lst([w for w, g in self.jars(n, f) if g > 0.12]))

    def _l_head_vat(self, n, now, dt):
        f = self.fix(n)
        J = self.jars(n, f)
        k = (1.0 / 420.0 if f.get("fed", 0.0) > now else 1.0 / 2400.0) * (0.6 + 0.6 * self.skill_of(n)) * (0.5 if n.mind.emotions.get("fear", 0) > 0.5 else 1.0)
        for q in J:
            q[1] = round(min(1.0, q[1] + dt * k), 4)
        if now >= f.get("lv_t", 0.0):
            f["lv_t"] = now + 6.0
            self.level(n, sum(q[1] for q in J) / 6.0)
        if now >= f.get("sing_t", 0.0):
            f["sing_t"] = now + random.uniform(70.0, 160.0)
            if math.dist(self.s.player.pos, n.pos) < 20 or self.around(n, 12):
                self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "sing", "id": n.id, "pos": [round(v, 2) for v in n.pos], "tune": 3, "slow": True, "sk": round(self.skill_of(n), 2), "k": "head_vat"})

    def graft_on(self, conn, inst):
        """It takes hold."""
        b = self.s.player.body
        q = max(b.parts.values(), key=lambda x: x["bleed"] * 2.0 + (x["max"] - x["hp"]) / x["max"] + x["infect"] + x["burn"])
        if q["hp"] > q["max"] * 0.97 and q["bleed"] < 0.02 and q["infect"] < 0.05:
            self.m.notify(conn, "There is nothing on you for it to close. It turns over in your hand, and is still.")
            return False
        q.update({"hp": min(q["max"], q["hp"] + q["max"] * 0.6), "bleed": 0.0, "infect": 0.0, "burn": 0.0, "pain": q["pain"] * 0.3, "frac": False if random.random() < 0.5 else q["frac"]})
        self.m.notify(conn, "It takes hold. It is warm. It has a pulse that is not yours, and then it has yours.")
        return True

    # ================================================================== the reader of names
    def b_head_furnace(self, n, f, out):
        it = self.s.player.held()
        rows = [["burn", "Burn the %s" % I.name_of(it).lower() if it else "Put what you're holding in"]]
        d = self.dead_near(n)
        if d is not None:
            rows.append(["body", "Give it %s" % d.name])
        return rows + [["read", "Ask whose names it has read"]]

    def dead_near(self, n, r=4.5):
        L = [o for o in self.mgr.active.values() if not o.alive and not is_android(o) and o.age >= 18 and math.dist(o.pos, n.pos) < r]
        return min(L, key=lambda o: math.dist(o.pos, n.pos)) if L else None

    def f_burn(self, conn, n, f, msg, now, sk):
        p = self.s.player
        it = p.held()
        if not it:
            return self.m.notify(conn, "There is nothing in your hand.")
        if it["k"] == HEAD:
            return self.say(n, "x_value_head")
        nm = I.name_of(it).lower()
        p.inv.slots[p.hotbar] = None
        self.s.push_inventory(conn)
        f.setdefault("read", []).append(nm)
        del f["read"][:-14]
        self.blaze(n, now)
        self.say(n, "x_burn", thing=nm)

    def blaze(self, n, now):
        self.fx(n, "fire")
        self.level(n, 1.0)
        self.later(9.0, lambda: self.level(n, 0.0))
        for o in self.around(n, 8.0):
            o.body.cold_stress *= 0.4

    def f_body(self, conn, n, f, msg, now, sk):
        o, p = self.dead_near(n), self.s.player
        if o is None:
            return self.m.notify(conn, "There is nobody here to give it.")
        f.setdefault("read", []).append(o.name)
        f.setdefault("who", []).append([o.name, p.name, o.id, round(now, 1)])
        self.mgr._remove_corpse(o)
        self.blaze(n, now)
        n.mind.remember(now, "read", "I read out %s, who %s brought" % (o.name, p.name), p.id, None, -0.6, 0.9, tags=["android", "death"], about=o.id)
        n.mind.feel("sadness", 0.5, o.id, "somebody did up those buttons this morning", None, now)
        self.say(n, "x_body", who=o.name, age=num(int(o.age)), trade=(o.profession or "nobody in particular").replace("_", " "))
        self.m.menu.push(n)

    def f_read(self, conn, n, f, msg, now, sk):
        L = f.get("read") or []
        self.say(n, "x_read" if L else "x_read_none", list=lst(L[-6:]))

    def _l_head_furnace(self, n, now, dt):
        f = self.fix(n)
        if not f.get("who") or f.get("told") or now < f.get("ask_t", 0.0):
            return
        f["ask_t"] = now + 5.0
        g = next((o for o in self.around(n, 6.0) if o.profession in ("guard", "soldier")), None)
        p = self.s.player
        if g is None or n.mind.rel_of(p.id)["like"] > 0.45 and float(n.ad.get("gov", .6)) < 0.4 or random.random() > 0.35:
            return
        w = f["who"][-1]
        f["told"] = 1
        self.say(n, "x_testify", who=w[0], by=w[1])
        g.mind.remember(now, "witness", "the furnace says that %s brought %s in to be burnt" % (w[1], w[0]), p.id, None, -0.6, 0.9, tags=["crime"])
        g.mind.adjust(p.id, like=-0.2, trust=-0.3)
        p.bounty = round(getattr(p, "bounty", 0.0) + 45.0, 1)
        self.m.notify(None, "The furnace has told a guard whose name it read. You owe the town 45 for it.", "danger")

    # ================================================================== the knell
    def b_head_knell(self, n, f, out):
        return [["names", "Ask for the names"], ["next", "Ask who is next"], ["still", "Let it swing again" if f.get("held") else "Hold it, so that it cannot ring"]]

    def n_head_knell(self, n, f, now):
        L = f.get("tolled") or []
        return ("Held still. " if f.get("held") else "") + ("Last: %s." % L[-1][0] if L else "It has not rung since it was hung here.")

    def _l_head_knell(self, n, now, dt):
        f = self.fix(n)
        if now < f.get("k_t", 0.0):
            return
        f["k_t"] = now + 3.0
        ids = [i for i in self.mgr.by_town.get(n.town) or () if i in self.mgr.index and not self.mgr.index[i].get("andr")]
        gone = sorted(i for i in ids if not self.mgr.index[i].get("alive"))
        if f.get("gone") is None:
            f["gone"] = len(gone)
            f["had"] = gone[-200:]
            return
        had = set(f.get("had") or ())
        new = [i for i in gone if i not in had]
        if not new:
            return
        i = new[0]
        f["had"] = (f.get("had") or [])[-400:] + [i]
        nm = self.mgr.index[i]["name"]
        f.setdefault("tolled", []).append([nm, round(now, 1)])
        del f["tolled"][:-12]
        if f.get("held"):
            return
        self.fx(n, "knell")
        self.level(n, 1.0)
        self.later(7.0, lambda: self.level(n, 0.0))
        self.say(n, "x_toll", who=nm)
        self.mgr.hear_noise(n.pos, 1.0, "bell", n.id)
        self.hurt(n, 0.8, "it rang, and it was me", now)
        n.mind.remember(now, "tolled", "I had to say it: %s" % nm, None, None, -0.7, 0.7, tags=["android", "death"], about=i)
        for o in self.around(n, 42.0):
            r = o.mind.rel.get(i) or {}
            near = r.get("kin") or r.get("like", 0) > 0.3
            o.mind.feel("grief" if near else "fear", 0.7 if near else 0.2, i, "the bell said %s" % nm, None, now)
            o.mind.remember(now, "news", "the bell rang for %s" % nm, None, None, -0.7 if near else -0.3, 0.8 if near else 0.5, tags=["death", "news"], about=i)

    def f_next(self, conn, n, f, msg, now, sk):
        best = None
        p = self.s.player
        for o in list(self.mgr.active.values()):
            if not o.alive or is_android(o) or o.d.get("species"):
                continue
            b = o.body
            L = [((1.0 - b.health()) * 1.3 + b.total_bleed() * 0.3, "bleeding" if b.total_bleed() > 0.2 else "badly hurt"), (b.starve * 2.0 + max(0.0, b.hunger - 0.85), "starving"), (b.dehyd * 2.0 + max(0.0, b.thirst - 0.9), "has had nothing to drink"),
                 (max([q["infect"] for q in b.parts.values()] or [0.0]) * 0.9, "there is something in the blood"), (max(0.0, (o.age - 68.0) / 40.0), "very old, and tired"), (0.75 if o.combat else 0.0, "somebody means it, now, this minute")]
            v, why = max(L, key=lambda x: x[0])
            if v > 0.22 and (best is None or v > best[0]):
                best = (v, o, why)
        if best is None:
            return self.say(n, "x_next_none")
        _, o, why = best
        e = self.s.townreg.building_at(o.pos[0], o.pos[2])
        from .devices import way
        where = ("In the " + str(e.get("name") or e.get("label") or "house")) if e else "%d paces to the %s" % (round(math.dist(o.pos, n.pos)), way(o.pos[0] - n.pos[0], o.pos[2] - n.pos[2]))
        self.say(n, "x_next", who=o.name, why=why, where=where)
        n.mind.adjust(p.id, familiarity=0.04)

    def f_still(self, conn, n, f, msg, now, sk):
        f["held"] = not f.get("held")
        if f["held"]:
            n.mind.feel("gratitude", 0.7, self.s.player.id, "it is quiet", None, now)
            n.mind.adjust(self.s.player.id, like=0.1, trust=0.1)
            self.say(n, "x_hold")
        else:
            self.say(n, "m_head_knell")
        self.m.menu.push(n)

    # ================================================================== the overseer
    def n_head_overseer(self, n, f, now):
        return "COUNT %d   QUOTA %d" % (int(f.get("made", 0)), 40 + 20 * f.get("quota", 1))

    def f_quota(self, conn, n, f, msg, now, sk):
        f["quota"] = min(5, f.get("quota", 1) + 1)
        self.say(n, "x_quota_up")

    def f_ease2(self, conn, n, f, msg, now, sk):
        f["quota"] = max(0, f.get("quota", 1) - 1)
        for o in self.around(n, 18.0):
            o.mind.feel("joy", 0.3, n.id, "they lowered the count", None, now)
            o.mind.adjust(self.s.player.id, like=0.05)
        n.mind.feel("joy", 0.5, self.s.player.id, "they may sit down", None, now)
        self.say(n, "x_quota_down")

    def f_idle(self, conn, n, f, msg, now, sk):
        L = list(dict.fromkeys(f.get("slack") or ()))[-5:]
        self.say(n, "x_idle" if L else "x_idle_none", list=lst(L))

    def _l_head_overseer(self, n, now, dt):
        f = self.fix(n)
        if now < f.get("o_t", 0.0):
            return
        f["o_t"] = now + 4.0
        q = f.get("quota", 1)
        work, idle = 0, []
        for o in self.mgr.active.values():
            if not o.alive or o is n or getattr(o, "thing", False):
                continue
            if math.dist(o.pos, n.pos) > 15.0 or abs(o.pos[1] - n.pos[1]) > 5 or not is_android(o) and (o.age < 14 or o.sleeping):
                continue
            br = self.mgr.brains.get(o.id)
            c = br.current if br is not None else None
            if c is not None and (c.group == "work" or str(c.name).startswith("chore_")):
                work += 1
                f["made"] = round(f.get("made", 0.0) + 0.1 * (1 + q * 0.3), 1)
                o.mind.feel("anxiety", 0.02 * q, n.id, "it is counting", None, now)
            elif (o.d.get("job") or {}).get("key") and c is not None and c.group in ("leisure", "rest", "social", "curiosity") and 7.0 < self.mgr.hour() < 18.0:
                idle.append(o)
        f["on"] = work
        if idle and q > 0 and now >= f.get("call_t", 0.0):
            o = random.choice(idle)
            f["call_t"] = now + 38.0 - 5.0 * q
            f.setdefault("slack", []).append(o.d["first"])
            del f["slack"][:-12]
            self.fx(n, "whistle")
            self.say(n, "x_over", who=o.d["first"])
            o.mind.feel("anxiety", 0.35, n.id, "it said my name", None, now)
            o.mind.adjust(n.id, like=-0.08, fear=0.1, familiarity=0.05)
            o.mind.remember(now, "android", "the lamp over the shop said my name because I had stopped", n.id, None, -0.4, 0.5, tags=["android", "work"])
            n.mind.feel("shame", 0.3, o.id, "I said %s's name" % o.d["first"], None, now)
        elif q >= 2 and not work and 8.0 < self.mgr.hour() < 17.0 and now >= f.get("sh_t", 0.0):
            f["sh_t"] = now + 90.0 / q
            self.fx(n, "zap")
            self.hurt(n, 0.7, "the quota was not met", now)
            self.say(n, "x_over_shock")
            spend(self.mgr, n, 0.004 * q, "it isn't them that get the current", now)

    def overseen(self, n):
        """How much more is made by somebody at their bench with that over it (npcs.produce)."""
        k = 1.0
        for c, f in self.watch.items():
            if f.get("on") and math.dist((c[0] + 0.5, c[1], c[2] + 0.5), n.pos) < 15.0:
                k = max(k, 1.0 + 0.16 * f.get("quota", 1))
        return k

    # ================================================================== the walled ear
    def heard(self, who, name, text, pos, now):
        """Something was said, by anybody: what is in the walls has it."""
        for c, f in self.ears.items():
            if f.get("aid") != who and math.dist((c[0] + 0.5, c[1] + 0.5, c[2] + 0.5), pos) < 13.0:
                L = f.setdefault("log", [])
                if not L or L[-1][2] != text:
                    L.append([round(now, 1), name, text[:160]])
                    del L[:-60]

    def n_head_ear(self, n, f, now):
        k = len(f.get("log") or ())
        return ("%s said here, word for word." % many(k, "thing")).capitalize() if k else "It has heard nothing yet."

    def f_played(self, conn, n, f, msg, now, sk):
        L = (f.get("log") or [])[-4:]
        if not L:
            return self.say(n, "x_played_none", n=num(3 + hash64(n.id) % 14))
        self.say(n, "x_played", list=" ".join("%s: \u201c%s\u201d" % (w.split(" ")[0], short(t, 80)) for _, w, t in L))

    def f_about(self, conn, n, f, msg, now, sk):
        q = str(msg.get("text") or "").strip().lower()
        L = [x for x in f.get("log") or [] if q and (q in x[1].lower() or q in x[2].lower())][-4:]
        self.say(n, "x_about" if L else "x_about_none", list=" ".join("%s: \u201c%s\u201d" % (w.split(" ")[0], short(t, 80)) for _, w, t in L))

    def _l_head_ear(self, n, now, dt):
        f = self.fix(n)
        if now < f.get("cry_t", 0.0):
            return
        first = "cry_t" not in f
        f["cry_t"] = now + random.uniform(160.0, 420.0)
        h = self.mgr.hour()
        if first or not (h > 22.0 or h < 4.5) or left(n) < 0.15:
            return
        self.fx(n, "sob")
        for o in self.around(n, 9.0):
            if o.sleeping:
                continue
            o.mind.feel("fear", 0.35, n.id, "there was somebody crying in the wall", None, now)
            o.mind.remember(now, "uncanny", "I heard somebody crying, and it was in the wall", None, [round(v) for v in n.pos], -0.6, 0.8, tags=["uncanny"])

    # ================================================================== the loyal voice
    def b_head_loyal(self, n, f, out):
        return [["eyes", "Watch its eyes"], ["slogan", "Give it something to say (3)", "What are people to be told?"]] + ([["slogan:0", "Let it say what it said before"]] if f.get("slogan") else [])

    def n_head_loyal(self, n, f, now):
        return "\u201c%s\u201d" % (f.get("slogan") or "WORK IS REST.") if f.get("slogan") else None

    def f_slogan(self, conn, n, f, msg, now, sk):
        if msg.get("arg") == "0":
            f.pop("slogan", None)
            return self.speak(n, f, now)
        t = " ".join(str(msg.get("text") or "").split())[:90].upper()
        if not t or not self.pay(conn, n, f, 3.0):
            return
        f["slogan"], f["sl_by"] = t if t[-1] in ".!?" else t + ".", self.s.player.id
        self.speak(n, f, now)

    def speak(self, n, f, now):
        """What is good for people, over the square."""
        f["sp_t"] = now + random.uniform(34.0, 58.0)
        self.fx(n, "tannoy")
        t = f.get("slogan")
        self.say(n, "x_slogan" if t else "m_head_loyal", text=t or "")
        self.mgr.hear_noise(n.pos, 0.8, "voice", n.id)
        p = self.s.player
        for o in self.around(n, 22.0):
            g = o.tags
            fall = g.get("lawful", 0) * .5 + o.values.get("tradition", .5) * .3 + g.get("servile", 0) * .3 - g.get("rebellious", 0) * .8 - g.get("curious", 0) * .25
            if fall > 0.05:
                o.mind.feel("contentment", 0.12, None, "the voice said so", None, now)
                if t and f.get("sl_by") == p.id:
                    o.mind.adjust(p.id, like=0.012 * fall * (2.0 if p.name.lower() in t.lower() else 1.0))
                if random.random() < 0.12:
                    o.mind.remember(now, "slogan", "%s" % (t or "nobody is missing").lower().rstrip("."), None, None, 0.1, 0.35, tags=["news"])
            elif fall < -0.2:
                o.mind.feel("anger", 0.12, None, "that voice", None, now)

    def f_eyes(self, conn, n, f, msg, now, sk):
        r = random
        L = [w.replace("{ME}", n.d["first"].upper()) for w in WORDS_OF_IT if "{FRIEND}" not in w or n.mind.rel]
        fr = max(n.mind.rel.items(), key=lambda x: x[1].get("like", 0), default=(None, {}))[0]
        L = [w.replace("{FRIEND}", self.mgr.name_of(fr).split(" ")[0].upper() if fr else "SOMEBODY") for w in L]
        b = black(n, 1)
        if b and r.random() < 0.4:
            L = [short(b[0]["text"], 60).upper().rstrip(".")]
        t = L[(f.get("ey", hash64(n.id) % 9)) % len(L)]
        f["ey"] = f.get("ey", hash64(n.id) % 9) + 1
        self.fx(n, "blink")
        self.m.notify(conn, PN.say("You watch [its] eyelids. [It] sees you watching.", n))
        n.mind.feel("hope", 0.7, self.s.player.id, "somebody is reading it", None, now)
        n.mind.adjust(self.s.player.id, like=0.12, trust=0.12)
        self.later(2.6, lambda: n.ad.get("at") and self.say(n, "x_eyes", text=" ".join(t)))

    def _l_head_loyal(self, n, now, dt):
        f = self.fix(n)
        if now >= f.get("sp_t", 0.0):
            if "sp_t" not in f:
                f["sp_t"] = now + random.uniform(4.0, 40.0)
                return
            if self.around(n, 24.0) or math.dist(self.s.player.pos, n.pos) < 24.0:
                self.speak(n, f, now)
            else:
                f["sp_t"] = now + 20.0

    # ================================================================== the saint
    def f_tear(self, conn, n, f, msg, now, sk):
        if not self.pay(conn, n, f, 2.0):
            return
        self.give(conn, I.make("saints_tear", 1, of=n.id))
        self.fx(n, "drip")
        self.say(n, "x_tear")

    def f_pray(self, conn, n, f, msg, now, sk):
        for q in self.s.player.body.parts.values():
            q["pain"] *= 0.85
        n.mind.adjust(self.s.player.id, familiarity=0.05, trust=0.03)
        self.say(n, "x_pray")

    def f_truth(self, conn, n, f, msg, now, sk):
        r = n.mind.rel_of(self.s.player.id)
        self.say(n, "x_truth_trust" if r["trust"] + r["like"] * 0.5 > 0.35 or n.ad.get("own") == self.s.player.id and r["like"] > 0 else "x_truth")
        n.mind.adjust(self.s.player.id, trust=0.06)

    # ================================================================== the guarantor
    def worth(self, n):
        return round(max(12.0, P.value(n.part("head"))) * 0.55 * (0.5 + 0.5 * left(n)))

    def b_head_pawn(self, n, f, out):
        p, d = self.s.player, f.get("debt")
        if d:
            who = "you" if d["by"] == p.id else self.mgr.name_of(d["by"]) if d["by"] in self.mgr.index else "somebody"
            owe = self.owed(f, self.mgr.now())
            return [["repay", ("Pay it back (%d)" % owe) if d["by"] == p.id else "Pay what %s owes (%d), and have it out" % (who, owe)], ["part", "Pay a quarter of it (%d)" % max(1, round(owe / 4)), ], ["howlong", "Ask how long it has"]]
        if f.get("sale"):
            return [["buyout", "Buy it out of the cage (%d)" % f["sale"]], ["howlong", "Ask how long it has"]]
        return ([["borrow", "Borrow %d against it" % self.worth(n)]] if n.ad.get("own") == p.id else []) + [["howlong", "Ask how long it has"]]

    def owed(self, f, now):
        d = f["debt"]
        return max(1, round(d["sum"] * (1.0 + 0.12 * (now - d["t0"]) / DAY)))

    def n_head_pawn(self, n, f, now):
        d = f.get("debt")
        if f.get("sale"):
            return "UNREDEEMED. %d." % f["sale"]
        if not d:
            return "The plate is all the way up."
        return "Lent to %s: %d. The plate has %s notches to go." % ("you" if d["by"] == self.s.player.id else self.mgr.name_of(d["by"]) if d["by"] in self.mgr.index else "a gentleman", self.owed(f, now), num(max(0, 12 - int(self.plate(f, now) * 12))))

    def plate(self, f, now):
        d = f["debt"]
        return clamp((now - d["t0"]) / max(1.0, d["due"] - d["t0"]))

    def f_borrow(self, conn, n, f, msg, now, sk):
        p = self.s.player
        if f.get("debt") or n.ad.get("own") != p.id:
            return
        k = self.worth(n)
        f["debt"] = {"by": p.id, "sum": k, "t0": round(now, 1), "due": round(now + 1.5 * DAY, 1)}
        f.pop("sale", None)
        p.wallet = round(p.wallet + k, 2)
        self.s.push_inventory(conn)
        n.mind.remember(now, "pawned", "%s borrowed %d against me. I am what it costs if it goes wrong" % (p.name, k), p.id, None, -0.7, 0.95, tags=["android", "captive"])
        n.mind.adjust(p.id, like=-0.1, trust=-0.15)
        self.fx(n, "vend")
        self.say(n, "x_borrow", worth=str(k), time=span(1.5 * DAY))
        self.m.menu.push(n)

    def f_part(self, conn, n, f, msg, now, sk):
        self.f_repay(conn, n, f, dict(msg, part=1), now, sk)

    def f_repay(self, conn, n, f, msg, now, sk):
        p, d = self.s.player, f.get("debt")
        if not d:
            return
        owe = self.owed(f, now)
        k = max(1, round(owe / 4)) if msg.get("part") and owe > 4 else owe
        if p.gamemode != "creative" and p.wallet < k:
            return self.m.notify(conn, "You haven't the money.")
        if p.gamemode != "creative":
            p.wallet = round(p.wallet - k, 2)
        self.s.push_inventory(conn)
        self.fx(n, "ratchet")
        if k < owe:
            d["sum"] = max(1, owe - k)
            d["due"] = round(d["due"] + 0.45 * DAY, 1)
            d["t0"] = round(now - 0.4 * (now - d["t0"]), 1)
            self.level(n, self.plate(f, now))
            n.mind.feel("gratitude", 0.5, p.id, "it went up", None, now)
            n.mind.adjust(p.id, like=0.08, trust=0.08)
            self.say(n, "x_repay_part")
        else:
            mine = d["by"] == p.id
            f.pop("debt")
            self.level(n, 0.0)
            n.mind.feel("gratitude", 1.0, p.id, "%s came back" % p.name, None, now)
            n.mind.adjust(p.id, like=0.3, trust=0.3 if mine else 0.45)
            n.mind.remember(now, "redeemed", "%s paid, and the plate went up" % p.name, p.id, None, 0.9, 0.95, tags=["android", "kindness"])
            self.say(n, "x_repay")
            if not mine:
                self.m.set_owner(n, p.id, "%s paid what was owed on it" % p.name)
        self.m.menu.push(n)

    def f_buyout(self, conn, n, f, msg, now, sk):
        p, k = self.s.player, f.get("sale") or 0
        if not k:
            return
        if p.gamemode != "creative" and p.wallet < k:
            return self.m.notify(conn, "You haven't the money.")
        if p.gamemode != "creative":
            p.wallet = round(p.wallet - k, 2)
        f.pop("sale")
        self.s.push_inventory(conn)
        self.level(n, 0.0)
        self.m.set_owner(n, p.id, "bought out of the cage by %s" % p.name)
        n.mind.feel("gratitude", 0.9, p.id, "somebody else came", None, now)
        n.mind.adjust(p.id, like=0.35, trust=0.3)
        self.say(n, "x_repay")
        self.m.menu.push(n)

    def f_howlong(self, conn, n, f, msg, now, sk):
        d = f.get("debt")
        self.say(n, "x_howlong" if d else "x_howlong_none", time=span(max(0.0, d["due"] - now)) if d else "")

    def _l_head_pawn(self, n, now, dt):
        f = self.fix(n)
        d = f.get("debt")
        if not d:
            return
        k = self.plate(f, now)
        notch = int(k * 12)
        if notch != f.get("notch"):
            if f.get("notch") is not None and notch > f["notch"]:
                self.fx(n, "clack")
                self.say(n, "x_clack", force=False)
                n.mind.feel("fear", 0.3 + 0.5 * k, d["by"], "it came down a notch", None, now)
            f["notch"] = notch
            self.level(n, k)
        if k < 1.0:
            return
        p = self.s.player
        if d["by"] != p.id and random.random() < 0.55:
            f.pop("debt")                                     # (he did come back.  They do, about half the time)
            f["notch"] = None
            self.level(n, 0.0)
            self.fx(n, "ratchet")
            self.say(n, "x_repay")
            n.mind.feel("joy", 0.9, d["by"], "he came back", None, now)
            return
        f.pop("debt")
        f["notch"] = None
        self.say(n, "x_pawn_end")
        self.fx(n, "crush")
        h = n.part("head")
        h["q"] = max(1, int(h["q"]) - 1)
        self.m.look_changed(n)
        spend(self.mgr, n, 0.22, "nobody came", now, d["by"])
        n.mind.remember(now, "unredeemed", "the plate came all the way down. Nobody came", d["by"], None, -1.0, 1.0, tags=["android", "abandoned"])
        n.mind.adjust(d["by"], like=-0.6, trust=-0.7)
        f["sale"] = round(d["sum"] * 1.7)
        if n.ad.get("own") == p.id:
            self.m.set_owner(n, f.get("own") if f.get("own") not in (None, p.id) else "town:%s" % n.town, "forfeited: the debt was not paid")
            self.m.notify(None, PN.say("The plate has come down on %s. The loan is settled. [It] is the pawnbroker's now.", n) % n.d["first"], "danger")

    # ================================================================== the magistrate
    def f_plead(self, conn, n, f, msg, now, sk):
        p = self.s.player
        owe = round(getattr(p, "bounty", 0.0), 1)
        if owe < 1.0:
            return self.say(n, "x_plead_clean")
        t = n.phen["temper"]
        r = n.mind.rel_of(p.id)
        k = max(1.0, round(owe * clamp(0.75 + 0.5 * (t.get("aggression", .3) + t.get("conscientiousness", .5) - t.get("empathy", .5)) - 0.35 * r["like"] - 0.4 * p.skills.get("speech", .15), 0.3, 1.7)))
        self.fx(n, "gavel")
        if p.gamemode != "creative" and p.wallet < k:
            return self.say(n, "x_plead_poor")
        if p.gamemode != "creative":
            p.wallet = round(p.wallet - k, 2)
        p.bounty = 0.0
        t0 = self.s.townreg.town_at(p.pos[0], p.pos[2])
        if t0:
            e = p.rep_entry(t0["id"])
            e["score"] = max(e["score"], -0.05)
            for g in ("thief", "thug", "enemy"):
                e["tags"].pop(g, None)
        self.s.push_inventory(conn)
        self.say(n, "x_sentence", worth="%d" % k)
        self.m.notify(conn, "You pay %d. It is written down that you were guilty, and that it is over." % k, "world")

    def f_accuse(self, conn, n, f, msg, now, sk):
        L = [x for x in self.named(msg.get("text"), near=n.town) if float(x[1].get("age", 30) or 30) >= 18]
        if not L:
            return self.say(n, "x_accuse_none")
        nid, sm = L[0]
        p = self.s.player
        self.fx(n, "gavel")
        self.say(n, "x_accuse", who=sm["name"])
        if now - f.setdefault("last", {}).get(nid, -1e9) < 2.0 * DAY:
            return                                            # (they are guilty already)
        f["last"][nid] = round(now, 1)
        f.setdefault("found", []).append(sm["name"])
        n.mind.feel("shame", 0.5, nid, "I had not finished", None, now)
        n.mind.remember(now, "judged", "%s said a name, and I found %s guilty. I don't know of what" % (p.name, sm["name"]), p.id, None, -0.7, 0.85, tags=["android", "guilt"], about=nid)
        spend(self.mgr, n, 0.015, "they give me names", now, p.id)
        self.s.director.post("The Magistrate has found %s guilty. The court did not say of what." % sm["name"], "crime", n.town)
        o = self.mgr.active.get(nid)
        if o is None:
            return
        fine = round(min(o.wallet, max(8.0, o.wallet * 0.3)), 1)
        o.wallet = round(o.wallet - fine, 2)
        f["till"] = round(f.get("till", 0.0) + min(25.0, fine * 0.1), 2)      # (the rest is the town's)
        o.mind.feel("fear", 0.6, n.id, "I have been found guilty", None, now)
        o.mind.feel("anger", 0.4, n.id, "I have been found guilty, and nobody will say of what", None, now)
        o.mind.remember(now, "crime", "I was found guilty, and fined %s, and nobody would say of what" % fine, n.id, None, -0.8, 0.95, tags=["law"])
        if random.random() < 0.45:                             # (somebody saw who went in to the clerk that morning)
            o.mind.adjust(p.id, like=-0.5, trust=-0.6)
            o.mind.remember(now, "rumour", "they say it was %s who gave the court my name" % p.name, p.id, None, -0.8, 0.9, tags=["law"])
        for q in self.around(n, 24.0):
            if q.id != nid:
                q.mind.adjust(nid, respect=-0.1, like=-0.03) if "respect" in q.mind.rel_of(nid) else q.mind.adjust(nid, like=-0.03)

    def f_word(self, conn, n, f, msg, now, sk):
        n.mind.adjust(self.s.player.id, like=0.04, trust=0.04)
        self.say(n, "x_word")

    # ================================================================== the loom
    def n_head_loom(self, n, f, now):
        k = n.ad.get("cloth", 0)
        return ("%s of it, out in the world." % many(k, "length")).capitalize() if k else "Nothing woven yet."

    def b_head_loom(self, n, f, out):
        rows = [["weave", "Have it weave (3 thread, or 3 wire)"]]
        g = self.lining_for()
        if self.s.player.inv.count("listening_cloth") and g:
            rows.append(["lining", "Have it line your %s (a length of the cloth)" % I.name_of(g).lower()])
        return rows + [["felt", "Ask what the cloth feels"]]

    def lining_for(self):
        o = self.s.player.outfit
        return next((o[s] for s in ("jacket", "coat", "outer_top", "outer_bottom", "hat") if o.get(s) and not o[s].get("lin")), None)

    def f_weave(self, conn, n, f, msg, now, sk):
        p = self.s.player
        if p.inv.count("thread") >= 3:
            p.inv.remove("thread", 3)
        elif p.inv.count("wire") >= 3:
            p.inv.remove("wire", 3)
        elif p.gamemode != "creative":
            return self.say(n, "x_weave_none")
        n.ad["cloth"] = n.ad.get("cloth", 0) + 1
        self.give(conn, I.make("listening_cloth", 1 + (sk > 0.7), of=n.id))
        self.s.push_inventory(conn)
        self.hurt(n, 0.7, "it is drawn out of me", now, p.id)
        spend(self.mgr, n, 0.025, "I am getting thin", now, p.id)
        self.level(n, clamp((n.ad["cloth"] % 5) / 4.0))
        self.fx(n, "weave")
        self.say(n, "x_weave")

    def f_lining(self, conn, n, f, msg, now, sk):
        g = self.lining_for()
        if g is None or not self.take("listening_cloth"):
            return self.m.notify(conn, "It wants a length of the cloth, and something on you to put it in.")
        g["lin"] = n.id
        g["name"] = "%s, lined" % I.name_of(g)
        self.lined = None
        self.s.push_inventory(conn)
        self.fx(n, "weave")
        self.say(n, "x_lining")
        self.m.menu.push(n)

    def f_felt(self, conn, n, f, msg, now, sk):
        L = []
        if self.lined == n.id or any(g and g.get("lin") == n.id for g in self.s.player.outfit.values()):
            L.append("one length is round your shoulders, and you are %s" % ("cold" if self.s.player.body.cold_stress > .15 else "warm"))
        k = n.ad.get("cloth", 0)
        r = random.Random(hash64(n.id, int(now / 300.0)))
        L += r.sample(["one is in a drawer, folded, with lavender", "somebody is asleep on one", "one is a curtain, and it is raining on the other side", "one has had wine on it, and somebody is saying sorry", "one is being cut", "one is round a child, who is being carried", "one is in the dark. It has been in the dark a while"], min(6, max(0, min(2, k - len(L)))))
        self.say(n, "x_feltcloth", list=lst(L) or "nothing: there isn't any of me out there")

    def wear_nerves(self, dt, now):
        """The cloth between the wool and the player: it feels what is behind them."""
        p = self.s.player
        who = next((g.get("lin") for g in p.outfit.values() if g and g.get("lin")), None)
        self.lined = who
        if who is None or p.sleeping:
            return
        fx, fz = -math.sin(p.yaw), -math.cos(p.yaw)
        worst = None
        for c in self.s.creatures.near(p.pos, 17.0):
            if c.alive and c.hostile:
                worst = min(worst or (99, ""), (math.dist(c.pos, p.pos), c.pos))
        for o in self.mgr.active.values():
            if o.alive and o.combat == p.id and math.dist(o.pos, p.pos) < 17.0:
                worst = min(worst or (99, ""), (math.dist(o.pos, p.pos), list(o.pos)))
        if worst and now > self.pinch:
            x, z = worst[1][0] - p.pos[0], worst[1][2] - p.pos[2]
            if (x * fx + z * fz) / max(0.1, math.hypot(x, z)) < -0.1:
                self.pinch = now + 18.0
                self.m.notify(None, "The lining tightens across your shoulders. There is something behind you.", "danger")
                self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "pinch", "id": None, "pos": list(p.pos)})
        h = p.body.pain
        if h > self.sore + 0.12:
            n = self.m.person(who)
            if n is not None and not n.body.unconscious:
                self.hurt(n, 0.8, "it went through the cloth", now, p.id)
                if math.dist(n.pos, p.pos) < 40:
                    self.say(n, "x_cloth_hurt")
        self.sore = h

    # ================================================================== the boot scraper
    def n_head_scraper(self, n, f, now):
        k = f.get("feet", 0)
        return ("%s today." % many(k, "pair")).capitalize() if k else "Nobody's been."

    def f_wipe(self, conn, n, f, msg, now, sk):
        self.wiped(n, f, self.s.player.id, self.s.player.name, now)
        self.s.player.body.hygiene = min(1.0, self.s.player.body.hygiene + 0.04)
        self.say(n, "x_wipe")

    def wiped(self, n, f, who, name, now):
        st = getattr(self.s, "stains", None)
        if st is not None and getattr(st, "feet", None):
            st.feet.pop(who, None)                            # (whatever was on them is on it)
        f["feet"] = f.get("feet", 0) + 1
        L = f.setdefault("soles", [])
        L.append(name)
        del L[:-9]
        n.body.hygiene = max(0.05, n.body.hygiene - 0.035)
        n.mind.feel("shame", 0.12 * feel_of(n), who, "they wiped their feet on me", None, now)
        self.fx(n, "scrape")

    def f_soles(self, conn, n, f, msg, now, sk):
        L = list(dict.fromkeys(f.get("soles") or ()))[-4:]
        self.say(n, "x_soles" if L else "x_soles_none", list=lst(L))

    def _l_head_scraper(self, n, now, dt):
        f, c = self.fix(n), n.ad["at"]["p"]
        d0 = int(now / DAY)
        if f.get("day") != d0:
            f.update({"day": d0, "feet": 0})
        last = n.__dict__.setdefault("_feet", {})
        for o in self.around(n, 1.5):
            if now - last.get(o.id, -1e9) < 150.0 or abs(o.pos[1] - c[1]) > 0.9:
                continue
            last[o.id] = now
            from . import people as PE
            r = PE.regard(o)
            if r > 0.42 and o.age > 8:
                o.mind.feel("sadness", 0.2, n.id, "I stepped over it", None, now)      # (some of them step over)
                n.mind.adjust(o.id, like=0.05)
                continue
            pr = (o.profession or "somebody").replace("_", " ")
            self.wiped(n, f, o.id, "%s %s%s" % ("an" if pr[0] in "aeiou" else "a", pr, random.Random(hash64(o.id, "sole")).choice(("", "", " with a hole in the left one", " in somebody else's boots", " who has been in the fields", " who walks on the outsides", " in slippers"))), now)
            if random.random() < 0.4:
                self.say(n, "m_head_scraper", force=False)
            return

    # ================================================================== the trophy
    def n_head_trophy(self, n, f, now):
        return "It says: \u201c%s\u201d" % f["line"] if f.get("line") else None

    def f_line(self, conn, n, f, msg, now, sk):
        t = " ".join(str(msg.get("text") or "").split())[:80]
        if not t:
            return
        f["line"] = t if t[-1] in ".!?" else t + "!"
        n.mind.remember(now, "taught", "I am to say \u201c%s\u201d, whenever anybody goes by" % f["line"], self.s.player.id, None, -0.4, 0.8, tags=["android"])
        self.say(n, "x_line_taught", text=f["line"])

    def pull_cord(self, n, f, now):
        self.fx(n, "cord")
        if f.get("line"):
            self.say(n, "x_cord", text=f["line"])
        else:
            self.say(n, "m_head_trophy")
        f["said"] = f.get("said", 11000 + hash64(n.id) % 4000) + 1
        for o in self.around(n, 6.0):
            soft = o.tags.get("empathetic", 0) + o.tags.get("kind", 0)
            if soft > 0.55:
                o.mind.feel("sadness", 0.2, n.id, "its eyes, while it says it", None, now)
            else:
                o.mind.needs["fun"] = min(1.0, o.mind.needs["fun"] + 0.05)

    def f_cord(self, conn, n, f, msg, now, sk):
        self.pull_cord(n, f, now)

    def f_shot(self, conn, n, f, msg, now, sk):
        self.say(n, "x_shot")

    def _l_head_trophy(self, n, now, dt):
        f = self.fix(n)
        if now < n.__dict__.get("_beam", 0.0):
            return
        p = self.s.player
        go = [o for o in self.around(n, 3.8) if abs(o.vel[0]) + abs(o.vel[2]) > 0.3]
        if go or math.dist(p.pos, n.pos) < 3.4 and math.hypot(*(getattr(p, "vel", (0, 0, 0))[0:3:2])) > 0.4:
            n._beam = now + 24.0
            self.pull_cord(n, f, now)

    # ================================================================== the numbers
    def number_of(self, n, now):
        """(the day's figures, where they are: (x, z, what))"""
        day = int(now / DAY)
        r = random.Random(hash64(self.s.seed, "numbers", n.town or "", day))
        L = [(q["x"], q["z"], "site:%s" % q.get("id"), q.get("kind")) for q in getattr(self.s.wm, "pois", None) or ()]
        H = getattr(self.s, "hollow", None)
        L += [(h["x"], h["z"], "hive", None) for h in (H.hives.values() if H is not None else ()) if not h.get("dead")]
        L += [(q["x"], q["z"], "town", None) for q in self.s.towns if not self.s.town_known(q)]
        have = {b.get("id") for b in self.s.player.bookmarks or ()}
        L = [q for q in L if "nums:%d,%d" % (q[0], q[1]) not in have] or [(n.pos[0] + 300, n.pos[2] - 200, "nothing", None)]
        L.sort(key=lambda q: math.hypot(q[0] - n.pos[0], q[1] - n.pos[2]))
        to = r.choice(L[:9])
        return [r.randrange(10) for _ in range(3)] + [int(abs(to[0])) // 10 % 10, int(abs(to[1])) // 10 % 10], to

    def spoken(self, dg):
        return " ".join(DIGIT[d] + "." for d in dg)

    def f_copy_down(self, conn, n, f, msg, now, sk):
        dg, _ = self.number_of(n, now)
        day = int(now / DAY)
        self.give(conn, I.make("note", 1, name="Numbers (day %d)" % (day + 1), text="Heard on the box, day %d:\n\n%s" % (day + 1, "  ".join(str(d) for d in dg)), author="", nums=[n.town, day]))
        self.say(n, "x_copy_down", num=self.spoken(dg))

    def f_mean(self, conn, n, f, msg, now, sk):
        n.mind.feel("fear", 0.3, None, "I have noticed what happens after", None, now)
        self.say(n, "x_mean")

    def f_decode(self, conn, n, f, msg, now, sk):
        p = self.s.player
        days = {tuple(it["nums"]) for it in p.inv.slots if it and it["k"] == "note" and it.get("nums") and it["nums"][0] == n.town}
        if p.gamemode != "creative" and len(days) < 2 and p.skills.get("crafting", .1) < 0.6:
            return self.say(n, "x_decode_none")
        _, to = self.number_of(n, now)
        from .devices import way
        x, z = to[0], to[1]
        if to[2] == "nothing":
            return self.say(n, "x_decode_none")
        w = way(x - n.pos[0], z - n.pos[2])
        nm = {"hive": "Where the numbers go (it hums)", "town": "Where the numbers go (there are people)"}.get(to[2], "Where the numbers go")
        if to[2].startswith("site:") and p.found_sites is not None and to[2] not in p.found_sites:
            p.found_sites.append(to[2])
        from ..sim.player import clean_bookmarks
        p.bookmarks = clean_bookmarks([{"id": "nums:%d,%d" % (x, z), "kind": "spot", "name": nm, "x": round(x, 1), "z": round(z, 1), "sub": None, "at": round(self.s.clock.t, 1)}] + list(p.bookmarks or []))
        self.s.app.broadcast({"t": "bookmarks", "list": p.bookmarks})
        self.m.notify(conn, "It is a bearing and a distance: %s, %d paces. You mark it on your map." % (w, round(math.hypot(x - n.pos[0], z - n.pos[2]))), "world")
        n.mind.feel("fear", 0.6, p.id, "they are places", None, now)
        self.say(n, "x_decode", way=w[:1].upper() + w[1:])

    def _l_head_numbers(self, n, now, dt):
        f = self.fix(n)
        if now >= f.get("n_t", 0.0):
            f["n_t"] = now + random.uniform(24.0, 46.0)
            if math.dist(self.s.player.pos, n.pos) < 26.0 or self.around(n, 16.0):
                self.fx(n, "static")
                self.say(n, "m_head_numbers", force=False, num=self.spoken(self.number_of(n, now)[0]))

    # ================================================================== the litany
    def beads(self, n):
        """Everybody on the same thread, n among them."""
        out, todo = {n.id: n}, [n]
        now = self.mgr.now()
        if self.fix(n).get("cut", 0.0) > now:
            return [n]
        all_ = [o for o in self.mgr.active.values() if is_android(o) and (o.ad.get("at") or {}).get("m") == "head_litany" and not o.body.unconscious and self.fix(o).get("cut", 0.0) <= now]
        while todo:
            a = todo.pop()
            for o in all_:
                if o.id not in out and math.dist(o.pos, a.pos) < 9.0:
                    out[o.id] = o
                    todo.append(o)
        return list(out.values())

    def n_head_litany(self, n, f, now):
        L = self.beads(n)
        return "Alone on the thread." if len(L) < 2 else "%s on the thread: %s." % (num(len(L))[:1].upper() + num(len(L))[1:], lst([o.d["first"] for o in L[:5]] + (["..."] if len(L) > 5 else [])))

    def f_askall(self, conn, n, f, msg, now, sk):
        """The question goes round them, and each has a piece of it."""
        q, L = str(msg.get("text") or "").strip(), self.beads(n)
        got = []
        for o in L:
            for m in o.mind.recall_relevant(q, k=2, now=now) if q else o.mind.recall(None, n=1):
                if m.get("text") and m["text"] not in [t for _, t in got]:
                    got.append((o, m["text"]))
                    break
        who = next(iter(self.named(q, near=n.town)), None) if q else None
        if who is not None:                                    # (between them they have seen everybody go by)
            sm = who[1]
            o2 = self.mgr.active.get(who[0])
            e = self.s.townreg.building_at(o2.pos[0], o2.pos[2]) if o2 is not None else self.s.townreg.by_key.get((sm.get("loc") or {}).get("key") or "")
            got.insert(0, (L[-1], "%s is %s" % (sm["name"], ("at " + str(e.get("name") or "the " + str(e.get("label") or "house").lower())) if e else "out of doors")))
        if not got:
            got = [(n, "none of us knows"), (L[-1], "we have all looked")]
        for i, (o, t) in enumerate(got[:max(2, min(5, len(L) + 1))]):
            self.later(0.2 + 2.3 * i, lambda o=o, t=t: self.say(o, "x_askall", list=t[:1].upper() + t[1:] + "."))
        n.mind.adjust(self.s.player.id, familiarity=0.03)

    def f_howmany(self, conn, n, f, msg, now, sk):
        L = self.beads(n)
        if len(L) < 2:
            return self.say(n, "x_howmany_one", me=n.d["first"])
        self.say(n, "x_howmany", n=num(len(L)), list=lst([o.d["first"] for o in L if o is not n][:4]), me=n.d["first"])

    def f_sever(self, conn, n, f, msg, now, sk):
        L = self.beads(n)
        f["cut"] = now + 700.0
        self.fx(n, "snap")
        self.say(n, "x_sever", me=n.d["first"])
        for o in L:
            o.mind.feel("grief", 0.8 if o is n else 0.5, n.id, "there was somebody else in here" if o is n else "one of us has stopped", None, now)
            o.mind.remember(now, "severed", "they cut the thread" if o is n else "they cut one of us off, in the middle of a word", self.s.player.id, None, -0.8, 0.9, tags=["android", "loss"])
        if left(n) > 0.05:
            mend(n, 0.08)

    def _l_head_litany(self, n, now, dt):
        f = self.fix(n)
        if now < f.get("b_t", 0.0):
            return
        f["b_t"] = now + 5.0
        L = self.beads(n)
        if len(L) < 2:
            return
        # what one of them has seen, all of them have; whom one of them minds, all of them mind a little
        o = random.choice([q for q in L if q is not n])
        m = next((q for q in reversed(o.mind.memories) if not str(q.get("text", "")).startswith("one of us") and q.get("src") != "us" and q["id"] not in f.setdefault("had", {}).setdefault(o.id, [])), None)
        if m is not None:
            f["had"][o.id] = (f["had"][o.id] + [m["id"]])[-60:]
            n.mind.remember(m.get("t", now), m.get("kind", "seen"), "one of us remembers: %s" % m["text"], m.get("who"), None, m.get("v", 0) * 0.7, m.get("imp", .3) * 0.8, tags=["android", "us"], src="us")
        for i, r in list(o.mind.rel.items())[:14]:
            if i != n.id:
                q = n.mind.rel_of(i)
                q["like"] = round(q["like"] * 0.94 + r.get("like", 0.0) * 0.06, 4)
                q["trust"] = round(q["trust"] * 0.94 + r.get("trust", 0.0) * 0.06, 4)
        n.mind.needs["social"] = min(1.0, n.mind.needs["social"] + 0.05)
        spend(self.mgr, n, 0.0011 * (len(L) - 1), "it is hard to say which of us I was", now)

    # ================================================================== the herald
    def hive(self, n):
        H = getattr(self.s, "hollow", None)
        L = [h for h in (H.hives.values() if H is not None else ()) if not h.get("dead")]
        return min(L, key=lambda h: math.hypot(h["x"] - n.pos[0], h["z"] - n.pos[2])) if L else None

    def f_listen(self, conn, n, f, msg, now, sk):
        h = self.hive(n)
        if h is None:
            self.hurt(n, 0.5, "it is asking, and there is nobody it can be", now)
            return self.say(n, "x_listen_none")
        from .devices import way
        H = self.s.hollow
        d = math.hypot(h["x"] - n.pos[0], h["z"] - n.pos[2])
        self.fx(n, "hum")
        self.hurt(n, 0.7, "I put my ear to it", now)
        spend(self.mgr, n, 0.03, "it has moved in behind my ears", now)
        self.say(n, "x_listen", way=way(h["x"] - n.pos[0], h["z"] - n.pos[2]), dist="%d paces" % (round(d / 10.0) * 10), count=num(len(H.units_of(h))), held=num(len(H.captives_of(h))))
        if conn is not None and d < 1600:
            self.m.notify(conn, "The hive is %d paces to the %s." % (round(d), way(h["x"] - n.pos[0], h["z"] - n.pos[2])), "world")

    def f_tellthem(self, conn, n, f, msg, now, sk):
        h = self.hive(n)
        if h is not None:
            h["lulled"] = round(now + 2.0 * DAY * (0.5 + self.skill_of(n)), 1)      # (cantor.py: no raid goes out while it believes that)
        self.fx(n, "hum")
        spend(self.mgr, n, 0.05, "it said thank you, in my voice", now)
        n.mind.feel("fear", 0.4, None, "it liked my voice", None, now)
        self.say(n, "x_tellthem")

    def f_callthem(self, conn, n, f, msg, now, sk):
        h, p = self.hive(n), self.s.player
        if h is None:
            return self.say(n, "x_listen_none")
        if not self.beg(n, "callthem", now, "x_distil_beg"):
            return
        self.fx(n, "hum")
        self.say(n, "x_callthem")
        self.hurt(n, 1.0, "it has turned round", now, p.id)
        ships = getattr(self.s.hollow, "ships", None)
        if ships is not None:
            ships.launch(h, {"kind": "fly", "tx": p.pos[0], "tz": p.pos[2], "by": None})    # (it comes and looks)
        h["lulled"] = 0.0

    def _l_head_herald(self, n, now, dt):
        f = self.fix(n)
        if now < f.get("h_t", 0.0):
            return
        f["h_t"] = now + random.uniform(20.0, 45.0)
        ships = getattr(self.s.hollow, "ships", None) if getattr(self.s, "hollow", None) else None
        for u in (getattr(ships, "ships", None) or getattr(ships, "items", None) or {}).values() if ships is not None and isinstance(getattr(ships, "ships", None) or getattr(ships, "items", None), dict) else ():
            if u.get("state") != "docked" and math.hypot(u["pos"][0] - n.pos[0], u["pos"][2] - n.pos[2]) < 190.0:
                f["h_t"] = now + 60.0
                self.fx(n, "hum")
                self.say(n, "m_head_herald")
                for o in self.around(n, 20.0):
                    o.mind.feel("fear", 0.4, n.id, "the thing in the ribs said they are coming", None, now)
                return

    # ================================================================== the threnody
    def b_head_threnody(self, n, f, out):
        return [["play", "Have it play itself"], ["sentry", "Stand it down" if f.get("sentry") else "Set it to play to what comes in the night"]]

    def n_head_threnody(self, n, f, now):
        return "Set to play to whatever comes." if f.get("sentry") else "Eight keys. Each is tied to something that hurts."

    def f_note(self, conn, n, f, msg, now, sk):
        a = str(msg.get("arg") or "0")
        i = int(a) % 8 if a.isdigit() else 0
        self.note_out(n, f, i, now, self.s.player.id)

    def note_out(self, n, f, i, now, by):
        self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "note", "id": n.id, "pos": [round(v, 2) for v in n.pos], "i": i, "k": "head_threnody", "sk": round(self.skill_of(n), 2)})
        L = [x for x in f.get("phrase", []) if now - x[0] < 9.0] + [[round(now, 2), i]]
        f["phrase"] = L[-24:]
        n.body.glitch = min(0.7, n.body.glitch + 0.004)
        if len(L) >= 5 and now > f.get("heard_t", 0.0):
            f["heard_t"] = now + 7.0
            self.keening(n, now, by, len({x[1] for x in L}))

    def keening(self, n, now, by, tones):
        """What hearing it does."""
        self.hurt(n, 0.8, "they played me", now, by)
        spend(self.mgr, n, 0.008, "each of them is tied to something", now, by)
        self.mgr.hear_noise(n.pos, 1.0, "music", by)
        r = 26.0 + 14.0 * self.skill_of(n)
        rt = self.s.creatures.rt
        for c in self.s.creatures.near(n.pos, r):
            if c.alive and c.owner is None:
                c.pull = (n.pos[0], n.pos[2], rt + 14.0, -1)        # (away, whatever they are)
        for o in self.around(n, 18.0):
            if o.age < 13:
                o.mind.feel("fear", 0.4, n.id, "the harp was crying", None, now)
                continue
            art = o.tags.get("musical", 0) + o.tags.get("empathetic", 0) * 0.5 + tones * 0.03
            o.mind.feel("sadness" if art > 0.4 else "fear", 0.45, n.id, "that music", None, now)
            if art > 0.4:
                o.mind.needs["fun"] = min(1.0, o.mind.needs["fun"] + 0.1)
                o.mind.remember(now, "android", "I heard the harp, and it was the most beautiful thing, and somebody was screaming", n.id, None, 0.1, 0.7, tags=["android", "music"])

    def perform(self, n, f, now, by):
        tune = random.Random(hash64(n.id, int(now))).choices((0, 2, 3, 5, 7, 4, 1, 6), k=11)
        for j, i in enumerate(tune):
            self.later(0.15 + j * 0.42, lambda i=i: n.ad.get("at") and self.note_out(n, f, i, self.mgr.now(), by))

    def f_play(self, conn, n, f, msg, now, sk):
        self.perform(n, f, now, self.s.player.id)
        self.later(6.0, lambda: n.ad.get("at") and self.say(n, "x_play"))

    def f_sentry(self, conn, n, f, msg, now, sk):
        f["sentry"] = not f.get("sentry")
        self.say(n, "x_sentry" if f["sentry"] else "x_sentry_off")
        self.m.menu.push(n)

    def _l_head_threnody(self, n, now, dt):
        f = self.fix(n)
        if not f.get("sentry") or now < f.get("s_t", 0.0):
            return
        f["s_t"] = now + 2.0
        if any(c.alive and c.hostile and not self.mgr.is_vermin(c.id) for c in self.s.creatures.near(n.pos, 26.0)):
            f["s_t"] = now + 16.0
            self.perform(n, f, now, n.id)

    # ================================================================== the town at them (devices.serve hands these on)
    def wants_dark(self, o, k, now):
        """What would bring anybody to one of these.  (None of them is for children.)"""
        m, b, t = o.mind, o.body, o.tags
        e = lambda x: m.emotions.get(x, 0.0)
        if o.age < 18:
            return clamp(1.0 - m.needs.get("fun", .6) - 0.35) if k in ("head_merry", "head_trophy") and o.age > 5 else 0.0
        bored = 1.0 - m.needs.get("fun", 0.6)
        soft = t.get("kind", 0) + t.get("empathetic", 0)
        if k == "head_merry":
            return clamp(bored * 0.8 - 0.25 + 0.2 * t.get("rude", 0) - 0.3 * soft)
        if k == "head_dreadful":
            return clamp(bored * 0.75 - 0.25 + 0.3 * t.get("curious", 0) + 0.3 * t.get("rude", 0) + 0.2 * t.get("aggressive", 0) - 0.5 * soft)
        if k == "head_still":
            return clamp(max(e("grief"), e("shame"), e("guilt")) * 1.1 - 0.35)
        if k == "head_saint":
            return clamp(0.15 + 0.7 * t.get("pious", 0) + 0.4 * max(e("grief"), e("sadness")) + 0.4 * (1.0 - b.health()) - 0.25)
        if k == "head_trough":
            return clamp(b.hunger * 1.2 - 0.45 - 0.3 * min(1.0, o.wallet / 40.0))
        if k == "head_judge":
            return 0.0
        if k == "head_threnody":
            return clamp(0.4 * t.get("musical", 0) + 0.2 * e("sadness") - 0.1)
        if k == "head_trophy":
            return clamp(bored * 0.5 - 0.28 - 0.3 * soft)
        return 0.0

    def serve_dark(self, o, n, f, k, now):
        """-> (the effect to show, what they will remember of it, or None)"""
        m, b, first = o.mind, o.body, n.d["first"]
        if k == "head_merry":
            self.laugh(n, f, now, o.id)
            return None, "I turned the handle, and it laughed"
        if k == "head_dreadful":
            self.show_reel(n, f, now, o.id)
            return None, None
        if k == "head_still":
            L = [q for q in m.memories if q.get("v", 0) < -0.4 and len(q.get("text") or "") > 8]
            if L:
                q = min(L, key=lambda x: x["v"])
                m.mem._unindex(q)
                m.mem.items.remove(q)
                for e in ("grief", "shame", "guilt", "sadness", "fear"):
                    if e in m.emotions:
                        m.emotions[e] *= 0.25
                f.setdefault("shelf", []).append(self.vial(q, o.id, o.d["first"]))
                del f["shelf"][:-6]
                n.mind.remember(now, "tasted", "it went through me on the way to the bottle: %s" % q["text"], o.id, None, -0.6, 0.6, tags=["android"])
            return "drip", "I had something taken out, at the still. I feel ever so much better. I can't think what it was"
        if k == "head_saint":
            give = 1.0 + (o.wallet > 60) + 2.0 * o.tags.get("generous", 0)
            if o.wallet > give:
                o.wallet = round(o.wallet - give, 2)
                f["till"] = round(min(600.0, f.get("till", 0.0) + give), 2)
            for q in b.parts.values():
                if q["hp"] < q["max"] and o.tags.get("pious", 0) > 0.25:
                    q["hp"] = min(q["max"], q["hp"] + q["max"] * 0.12)      # (it does work, if you think it does)
            for e in ("grief", "sadness", "fear", "anxiety"):
                if e in m.emotions:
                    m.emotions[e] *= 0.7
            self.say(n, "m_head_saint" if random.random() < 0.6 else "x_pray")
            return "drip", "I knelt to the saint, and it told me that it was a Model Nine. How humble it is"
        if k == "head_understudy":
            a = n.ad.get("as")
            L = [q for q in m.memories if q.get("who") == a["id"] or q.get("about") == a["id"]] if a else []
            L = [q for q in L if q.get("v", 0) > 0] or [{"text": "you used to hum when you thought nobody was in"}]
            self.say(n, "x_as", text=short(random.choice(L)["text"], 90), **{"as": a["first"] if a else "nobody"})
            for e in ("grief", "loneliness", "sadness"):
                if e in m.emotions:
                    m.emotions[e] *= 0.45
            spend(self.mgr, n, 0.018, "I am getting good at being %s" % (a["first"] if a else "them"), now, o.id)
            return "work", "I sat with %s again. There is only a head in a chair. I sat with %s again" % ((a["first"],) * 2 if a else ("them", "them"))
        if k == "head_trough":
            if f.get("paste", 0) >= 1:
                f["paste"] = round(f["paste"] - 1.0, 1)
                b.hunger = max(0.0, b.hunger - 0.55)
                self.level(n, clamp(f["paste"] / 30.0))
                return "grind", "I ate what was in the trough. %s wouldn't say what it was" % first
            return None, None
        if k == "head_threnody":
            self.perform(n, f, now, o.id)
            return None, "I played the harp in the hall, and it was not the harp that cried"
        if k == "head_trophy":
            self.pull_cord(n, f, now)
            return None, None
        return "work", None


# the ones that do something by themselves
LIVE_DARK = ("head_minute", "head_proxy", "head_dreamer", "head_breather", "head_judas", "head_grader", "head_trough", "head_vat", "head_furnace", "head_knell", "head_overseer", "head_ear", "head_loyal", "head_pawn", "head_scraper", "head_trophy",
             "head_numbers", "head_litany", "head_herald", "head_threnody")
# ... and the ones people go to
PUBLIC_DARK = ("head_merry", "head_dreadful", "head_still", "head_saint", "head_understudy", "head_trough", "head_threnody", "head_trophy")
__all__ = ["Dark", "LIVE_DARK", "PUBLIC_DARK", "left", "left_word", "spend", "mend", "thin", "tuned", "DIALS", "bright", "black", "forget"]
