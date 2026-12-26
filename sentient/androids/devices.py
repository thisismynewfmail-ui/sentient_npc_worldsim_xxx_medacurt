"""What the machines of device_table.py do: each with the mind that is in it.

  Devices.use     a button of its window (menu.use hands it on): the fortune is out of what is really going on, the paper prints the
                  town's news and what the head in it has overheard, the strongbox opens for whom it trusts, the examining lamp finds the
                  wounds that are there, the lesson is as good as the teacher - and the chess is won or lost
  Devices.serve   somebody of the town comes and uses it (people.Use): they are less thirsty, or grieving, or ragged for it; it is paid,
                  and it remembers who was kind about it.  `wants` is what would bring them
  Devices.step    what goes on by itself: the clock strikes, the vane turns into the wind, the siren screams for what it sees coming

What the public pays goes into the till: whoever's machine it is empties it (`till`).
"""
import math
import random

from ..core import errors
from ..core.rng import clamp
from ..items import items as I
from ..world import blocks as B
from . import HEAD, is_android
from . import catalog as K
from . import lines as X
from . import machines as MC
from . import persona as AP
from . import station as ST
from . import dark as DK
from . import ops as OP
from .dark import Dark

HOURS = ("twelve", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven")
DIRS8 = ("east", "south-east", "south", "south-west", "west", "north-west", "north", "north-east")
CARDS = ("ace", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "jack", "queen", "king")
HEIGHTS = ("Lamb", "Clerk", "Poet", "Postman", "Butcher", "Ox")
COIN = {"head_merry": 1.0, "head_dreadful": 1.0, "head_still": 4.0, "head_threnody": 0.0, "head_vendor": 3.0, "head_jukebox": 1.0, "head_teller": 2.0, "head_press": 1.0, "head_mirror": 1.0, "head_mender": 3.0, "head_arcade": 1.0, "head_striker": 1.0, "head_beer": 3.0, "head_toaster": 1.0,
        "head_range": 4.0, "head_examiner": 2.0, "head_tutor": 2.0, "head_sign": 0.0, "head_appraiser": 0.0}


# what a button asks for before it can do anything
ASK = {("cortex_terminal", "find"): "Whose name?", ("head_switch", "call"): "Whose name?", ("head_press", "notice"): "What is it to say?", ("head_tutor", "lesson"): "In what? (cooking, speech, medicine, melee...)",
       ("head_confessor", "confess"): "Tell it...", ("head_ear", "about"): "About whom?", ("head_trophy", "line"): "What is it to say?", ("head_judge", "accuse"): "Whom? (a name is enough)",
       ("head_litany", "askall"): "Ask them..."}
# what its window works without a button: the screws, the keys
KEYS = {("head_tuner", "dial"), ("head_threnody", "note")}


def hour_words(h):
    """4.2 -> "ten past four"."""
    q = int(round((h % 24) * 12)) % 288
    hh, m = q // 12, (q % 12) * 5
    a, b = HOURS[hh % 12], HOURS[(hh + 1) % 12]
    return "%s o'clock" % a if m == 0 else "half past %s" % a if m == 30 else "quarter past %s" % a if m == 15 else "quarter to %s" % b if m == 45 else "%s past %s" % (
        {5: "five", 10: "ten", 20: "twenty", 25: "twenty-five"}[m], a) if m < 30 else "%s to %s" % ({35: "twenty-five", 40: "twenty", 50: "ten", 55: "five"}[m], b)


def way(dx, dz):
    return DIRS8[int(((math.atan2(dz, dx) + math.pi / 8) % math.tau) / (math.pi / 4)) % 8]


def cap(s):
    s = str(s)
    return s[:1].upper() + s[1:]


def many(name):
    """Boots, trousers, a pair of anything: is it "those ... have" and not "that ... has"?"""
    w = str(name).split(" ")[-1]
    return w.endswith("s") and not w.endswith(("ss", "us", "is"))


def listed(L):
    L = list(L)
    return "" if not L else L[0] if len(L) == 1 else ", ".join(L[:-1]) + " and " + L[-1]


class Devices(Dark):
    def __init__(self, m):
        self.m, self.s = m, m.s
        self.t = 0.0
        self.calls = []                                 # [when, who, the clock's id]
        self.counts = {}
        # (dark.py)
        self.queue = []                                 # [when, what]: a line that comes a little after another
        self.ops = OP.Ops(self)                         # what each of them is in the middle of: it takes as long as it takes (ops.py)
        self.ears, self.watch = {}, {}                  # cell -> the machine's own book: what is in the walls; what is over a workshop
        self.proxy, self.lined = None, None             # whose wrist-band the player has on; whose cloth is in their coat
        self.pinch = self.sore = self.near_t = 0.0

    def skill_of(self, n):
        return MC.skill(n.ad["at"]["m"], n)

    @property
    def mgr(self):
        return self.s.npcs

    # ------------------------------------------------------------------ small things
    def fix(self, n):
        at = n.ad["at"]
        return self.m.fix.setdefault(tuple(at["p"]), {"k": at["m"], "f": at["f"], "aid": n.id, "own": None, "moved": True})

    def say(self, n, key, /, force=True, **kw):
        out = {}
        for k, v in kw.items():
            out[k] = v
            if isinstance(v, str):
                out[k.upper()] = v.upper()
                out[cap(k)] = cap(v)                     # (a name of one letter has no shouting of its own)
        return AP.say(self.mgr, n, key, force=force, **out)

    def fx(self, n, a="work", **kw):
        self.s.app.broadcast(dict({"t": "fx", "kind": "andr", "a": a, "id": n.id, "pos": [round(v, 2) for v in n.pos], "k": n.ad["at"]["m"]}, **kw))

    def pay(self, conn, n, f, price):
        """The player's coin into it.  False: they haven't one."""
        p = self.s.player
        if p.gamemode == "creative" or f.get("own") == p.id:
            return True
        if p.wallet < price:
            self.ops.no = True
            self.m.notify(conn, "You haven't the money.")
            return False
        p.wallet = round(p.wallet - price, 2)
        f["till"] = round(f.get("till", 0.0) + price, 2)
        return True

    def give(self, conn, it):
        """Into the player's pack, or at their feet."""
        p = self.s.player
        if it is None:
            return
        left = p.inv.add(it)
        if left:
            self.s._throw(left if isinstance(left, dict) else it)
        self.s.push_inventory(conn)

    def gossip(self, n):
        """Something it has heard, or seen itself, as one sentence; None when nobody has done a thing."""
        who, what = self.mgr.gossip_about(n, None)
        if not what:
            return None
        what = what.strip()
        if not who or what.lower().startswith(who.lower()) or what[:2] in ("I ", "I'") or who.split(" ")[0].lower() in what.lower():
            return cap(what)
        return "%s: %s" % (who, what[:1].lower() + what[1:])

    def around(self, n, r):
        return [o for o in self.mgr.active.values() if o.alive and not is_android(o) and not o.sleeping and not o.body.unconscious and math.dist(o.pos, n.pos) < r]

    def buttons(self, n):
        """[[what, its words (, what it wants to be told first)]] of its window: what its kind does, and the till if it is the player's."""
        k = n.ad["at"]["m"]
        out = [list(x) + ([ASK[k, x[0]]] if (k, x[0]) in ASK else []) for x in MC.FUNCTIONS.get(k, ())]
        f = self.m.fix.get(tuple(n.ad["at"]["p"])) or {}
        own = getattr(self, "b_" + k, None)              # (one whose buttons are what there is in it: dark.py)
        if own is not None:
            out = own(n, f, out)
        if f.get("till", 0.0) >= 0.5 and f.get("own") == self.s.player.id:
            out.append(["till", "Empty the till (%.1f)" % f["till"]])
        if k == "head_arcade":
            out[0][1] = "Higher than the %s (1)" % CARDS[self._card(f)]
            out[1][1] = "Lower than the %s (1)" % CARDS[self._card(f)]
        if k == "head_hatstand":
            hat = (n.outfit or {}).get("hat")
            out[0][1] = "Take the %s" % I.name_of(hat).lower() if hat else "Hang up the hat in your hand"
        return out

    # ------------------------------------------------------------------ a button
    def use(self, conn, n, fn, msg, now):
        """True: seen to."""
        k = n.ad["at"]["m"]
        fn, _, arg = fn.partition(":")
        go = getattr(self, "f_" + fn, None)
        if go is None or k not in MC.DEVICES and fn != "till" or fn not in [b[0].partition(":")[0] for b in self.buttons(n)] and (k, fn) not in KEYS:
            return False
        if arg:
            msg = dict(msg, arg=arg)
        if self.ops.busy(n) and fn not in OP.AT_ONCE:
            self.m.notify(conn, "It is in the middle of something.")
            return True
        self.counts[k] = self.counts.get(k, 0) + 1
        n.mind.needs["purpose"] = min(1.0, n.mind.needs["purpose"] + 0.05)
        self.ops.run(n, fn, lambda: go(conn, n, self.fix(n), msg, now, MC.skill(k, n)), arg=arg or str(msg.get("arg") or msg.get("text") or "")[:80] or None, by=self.s.player.id)
        return True

    def f_till(self, conn, n, f, msg, now, sk):
        p = self.s.player
        amt = round(f.get("till", 0.0), 1)
        if f.get("own") != p.id or amt < 0.1:
            return
        f["till"] = 0.0
        p.wallet = round(p.wallet + amt, 2)
        self.s.push_inventory(conn)
        self.m.notify(conn, "You take %.1f out of the till." % amt, "item")
        self.say(n, "x_till", worth="%.1f" % amt)

    # ---- the clock
    def hour(self, n, sk=1.0):
        h = self.mgr.hour()
        return h if sk > 0.45 or n.body.glitch < 0.2 and sk > 0.3 else h + random.choice((-1, 1)) * random.uniform(0.3, 2.0)       # (one that is not made for it runs slow)

    def f_time(self, conn, n, f, msg, now, sk):
        self.fx(n)
        self.say(n, "x_time", hour=hour_words(self.hour(n, sk)))

    def f_call(self, conn, n, f, msg, now, sk):
        if n.ad["at"]["m"] == "head_switch":
            return self.put_through(conn, n, str(msg.get("text") or ""), now, sk)
        self.calls = [c for c in self.calls if c[2] != n.id] + [[now + 50.0 * (1.0 if sk > 0.4 else random.uniform(0.6, 1.5)), self.s.player.id, n.id]]
        self.say(n, "x_call")

    # ---- the mirror
    def f_look(self, conn, n, f, msg, now, sk):
        p = self.s.player
        faults = self.faults(p.outfit, p.body, p)
        warm = n.phen["temper"].get("agreeableness", .5)
        if faults and len(faults) < 2 and warm > 0.8 and n.mind.rel_of(p.id)["like"] > 0.2:
            faults = []                                  # (it will not say so, being fond of you)
        self.fx(n)
        self.say(n, "x_look_poor" if faults else "x_look_good", faults=listed(faults[:3]))

    @staticmethod
    def faults(outfit, body, p=None):
        out = []
        worst = max(((int(it.get("q", 1)), I.name_of(it).lower()) for it in (outfit or {}).values() if it), default=(1, ""))
        if p is not None and p.modesty() > 0.55 or not outfit:
            out.append("you've hardly anything on")
        if body.hygiene < 0.45:
            out.append("you want a wash")
        if worst[0] >= 3:
            out.append(("those %s have had it" if many(worst[1]) else "that %s has had it") % worst[1])
        if any(q.get("bleed", 0) > 0.05 for q in body.parts.values()):
            out.append("you're bleeding")
        if getattr(body, "energy", 1.0) < 0.25:
            out.append("there are bags under your eyes you could carry shopping in")
        if getattr(body, "wet", 0.0) > 0.5:
            out.append("you're soaked")
        return out

    def f_groom(self, conn, n, f, msg, now, sk):
        if not self.pay(conn, n, f, 2.0):
            return
        p = self.s.player
        p.body.hygiene = min(1.0, p.body.hygiene + 0.25 + 0.4 * sk)
        self.fx(n)
        self.say(n, "x_groom")

    # ---- the fortune
    def f_fortune(self, conn, n, f, msg, now, sk):
        if not self.pay(conn, n, f, 2.0):
            return
        text = self.fortune(n, now, sk)
        self.give(conn, I.make("note", 1, name="Fortune Card", text="THE CABINET KNOWS ALL\n\n%s\n\n                    - %s" % (text, n.d["first"]), author=n.name))
        self.fx(n, "vend")
        self.say(n, "x_fortune")

    def fortune(self, n, now, sk):
        """Something true about whoever is asking, dressed for the fair."""
        mgr, p, rng = self.mgr, self.s.player, random
        L = []
        for o in mgr.active.values():
            if is_android(o) or not o.alive:
                continue
            r = o.mind.rel.get(p.id)
            if not r:
                continue
            who = "%s %s" % ("A" if (o.profession or "n")[0] not in "aeiou" else "An", (o.profession or "neighbour").replace("_", " "))
            if r.get("like", 0) < -0.3:
                L.append((1.0 - r["like"], "%s whose name begins with %s does not wish you well. Do not turn your back." % (who, o.d["first"][:1])))
            elif r.get("like", 0) > 0.4:
                L.append((0.7 + r["like"], "%s whose name begins with %s thinks of you more than they say." % (who, o.d["first"][:1])))
        for c in self.s.creatures.near(n.pos, 90.0):
            if c.alive and c.hostile:
                L.append((1.6, "I see teeth, to the %s. I should go another way." % way(c.pos[0] - n.pos[0], c.pos[2] - n.pos[2])))
                break
        then = self.outlook(n.pos)[1]
        L.append((0.6, "%s before the lamps are lit. Take a coat, or do not say I did not tell you." % cap(then)))
        b = p.body
        if b.hunger > 0.6 or b.thirst > 0.6:
            L.append((0.9, "You will find what you want on a plate. You have been looking everywhere else."))
        if p.wallet > 400:
            L.append((0.6, "Money is coming to you, and going from you. It seems to like the walk."))
        if p.party:
            nm = mgr.name_of(p.party[0]).split(" ")[0]
            L.append((0.7, "The one who walks behind you is called %s, and has something to ask you." % nm))
        for t in self.s.director.recent_news()[-2:] if hasattr(self.s, "director") else ():
            L.append((0.5, "What is spoken of in the street will come to your door: %s" % t))
        if n.mind.rel_of(p.id)["like"] < -0.3:
            L.append((1.3, "You put somebody in a box and asked them for the truth. That is the fortune."))
        L.sort(key=lambda x: -x[0] * rng.uniform(0.5, 1.5))
        if sk < 0.35:
            return rng.choice(["You will meet somebody. You have met them already. It is me.", "Beware of stairs.", "The answer is yes. What was the question?"])
        return "\n".join(t for _, t in L[:1 + (sk > 0.6)])

    # ---- the paper
    def f_paper(self, conn, n, f, msg, now, sk):
        if not self.pay(conn, n, f, 1.0):
            return
        self.give(conn, self.paper(n, now, sk))
        self.fx(n)
        self.say(n, "x_paper")

    def paper(self, n, now, sk):
        mgr, rng = self.mgr, random
        t = self.s.town_by_id.get(n.town) or self.s.townreg.town_at(n.pos[0], n.pos[2]) or {}
        news = [x["text"] for x in getattr(self.s.director, "news", [])[-8:]] if hasattr(self.s, "director") else []
        evs = [self.s.hist.events[i]["text"] for i in t.get("events", [])[-3:] if 0 <= i < len(self.s.hist.events)]
        body = [x.rstrip(".") + "." for x in reversed(news[-3:])] or ["Nothing has happened. We asked everybody."]
        heard = self.gossip(n)
        sky, then = self.outlook(n.pos)
        body.append("WEATHER: %s now. %s later." % (cap(sky), cap(then)))
        if heard and sk > 0.4:
            body.append("WE HEAR: %s" % heard)
        if evs:
            body.append("ON THIS DAY, or near enough: %s" % rng.choice(evs))
        sad = n.mind.emotions.get("sadness", 0) > 0.4
        body.append(rng.choice(["LOST: one body, female, five foot seven, answers to nothing. Reward." if sad else "FOR SALE: a pram, never used. A second pram, used a great deal.", "The editor is a head in a printing press and thanks you for your custom.",
                                "PUZZLE CORNER: What has a mouth and no hands? (Answers to the editor.)", "CORRECTION: yesterday's paper said that all was well."]))
        return I.make("newspaper", 1, name="The %s Daily Head" % (t.get("name") or "Town"), text="THE %s DAILY HEAD\n%s\n\n%s" % ((t.get("name") or "TOWN").upper(), "Set by %s, who is it." % n.d["first"], "\n\n".join(body)), author=n.name)

    def f_notice(self, conn, n, f, msg, now, sk):
        text = " ".join(str(msg.get("text") or "").split())[:160]
        if not text or not self.pay(conn, n, f, 5.0):
            return
        p = self.s.player
        t = self.s.town_by_id.get(n.town) or {}
        self.s.director.post("Notice, by order of %s: %s" % (p.name, text), "notice", t.get("id"))
        for o in self.around(n, 40.0):
            if random.random() < 0.6 and o.age > 6:
                o.mind.remember(now, "news", "there was a notice up, by %s: \"%s\"" % (p.name, text), p.id, None, 0.0, 0.5, tags=["news"])
                o.mind.adjust(p.id, familiarity=0.02)
        self.fx(n)
        self.say(n, "x_notice", text=text)

    # ---- the weather
    def outlook(self, pos):
        """(what it is like, what is coming): the sky as it is, and as it is where the wind is coming from."""
        w = self.s.weather
        a = w.sample(pos[0], pos[2])
        size = getattr(self.s.wm, "size", 4096)
        wx, wz = a["wind"]
        far = [w.sample(clamp(pos[0] - wx * k, 1, size - 1), clamp(pos[2] - wz * k, 1, size - 1)) for k in (45.0, 90.0)]
        b = max(far, key=lambda q: q["precip"] + q["storm"])
        now = w.describe(a).lower()
        nxt = w.describe(b).lower()
        if nxt == now:
            nxt = "more of the same" if b["temp"] > a["temp"] - 3 else "the same, and colder"
        elif b["precip"] < 0.15 and a["precip"] > 0.2:
            nxt = "it clears"
        return now, nxt

    def f_forecast(self, conn, n, f, msg, now, sk):
        a, b = self.outlook(n.pos)
        if sk < 0.35 and random.random() < 0.5:
            b = random.choice(("fog", "rain", "it clears", "snow, I expect"))
        self.say(n, "x_forecast", sky=a, then=b)

    # ---- the siren
    def f_alarm(self, conn, n, f, msg, now, sk):
        beast = next((c for c in self.s.creatures.near(n.pos, 70.0) if c.alive and c.hostile), None)
        self.scream(n, beast, now, f, asked=True)

    def f_seen(self, conn, n, f, msg, now, sk):
        self.m.menu.seen(n, sk)

    def scream(self, n, beast, now, f, asked=False):
        mgr = self.mgr
        f["cried"] = round(now, 1)
        self.fx(n, "siren")
        mgr.hear_noise(n.pos, 1.0, "alarm", n.id)
        if beast is not None:
            nm = beast.label() if not getattr(beast, "raid", None) else "raiders"
            self.say(n, "x_alarm_beast", what=nm, dir=way(beast.pos[0] - n.pos[0], beast.pos[2] - n.pos[2]))
            t = self.s.townreg.town_at(n.pos[0], n.pos[2])
            if t is not None:
                mgr.town_alarm(t, beast.id, beast.pos, 60.0)
            n.mind.feel("pride", 0.4, None, "I saw it first, and they ran", None, now)
            n.mind.remember(now, "help", "I cried out in time: %s" % nm, None, [round(v) for v in n.pos], 0.6, 0.7, tags=["android", "work"])
            f["false"] = 0
            return
        self.say(n, "x_alarm")
        f["false"] = f.get("false", 0) + 1
        for o in self.around(n, 45.0):
            if f["false"] <= 2:
                o.mind.feel("fear", 0.35 * (1.2 - o.stats.get("courage", .5)), n.id, "the siren went", None, now)
                br = mgr.brains.get(o.id)
                if br is not None and br.interrupt is None:
                    br.interrupt = "alarm"
            else:
                o.mind.feel("anger", 0.12, n.id, "that siren again, for nothing", None, now)
                o.mind.adjust(n.id, like=-0.02, trust=-0.05)

    # ---- the switchboard
    def f_ask(self, conn, n, f, msg, now, sk):
        g = self.gossip(n)
        self.say(n, "x_lines" if g else "x_who_none", gossip=g or "", count=str(random.randint(1, 40)))

    def put_through(self, conn, n, q, now, sk):
        mgr, p = self.mgr, self.s.player
        q = q.strip().lower()
        hits = [(nid, sm) for nid, sm in mgr.index.items() if q and sm.get("alive") and q in sm["name"].lower() and not sm.get("thing")]
        if not hits or random.random() > 0.55 + sk * 0.6:
            return self.say(n, "x_call_none")
        here = self.s.townreg.town_at(p.pos[0], p.pos[2]) or {}
        hits.sort(key=lambda h: (h[0] not in mgr.active, h[1].get("town") != here.get("id"), len(h[1]["name"])))
        nid, sm = hits[0]
        first = sm.get("first") or sm["name"].split(" ")[0]
        self.fx(n)
        o = mgr.active.get(nid)
        if o is None or o.sleeping or o.body.unconscious or math.dist(o.pos, p.pos) > 160.0:
            e = self.s.townreg.by_key.get((sm.get("loc") or {}).get("key") or sm.get("home") or "")
            t = self.s.town_by_id.get(sm.get("town")) or {}
            return self.say(n, "x_call_away", who=first, where=("%s in %s" % (e.get("name") or "the " + str(e.get("label") or "house").lower(), t.get("name", "town"))) if e else t.get("name", "nowhere I know"))
        r = o.mind.rel_of(p.id)
        br = mgr.brains.get(nid)
        busy = br is not None and br.current is not None and br.current.group in ("safety", "combat")
        if busy or r["like"] < -0.15 or r["like"] + r["trust"] * 0.5 + o.tags.get("curious", 0) * 0.4 + o.tags.get("agreeable", 0) * 0.3 < 0.2 or br is None:
            o.mind.adjust(p.id, familiarity=0.02)
            return self.say(n, "x_call_no", who=first)
        from ..ai import actions as A
        from ..ai import nav
        g = nav.nearest_standable(self.s.world, int(p.pos[0]), int(math.floor(p.pos[1] + 0.05)), int(p.pos[2]), 3)
        if g is None or not br.switch(A.GoTo(pos=g, label="coming to see %s" % p.name), mgr):
            return self.say(n, "x_call_no", who=first)
        o.mind.remember(now, "asked", "%s rang me up and asked me to come" % p.name, p.id, None, 0.2, 0.5, tags=["call"])
        self.say(n, "x_call_come", who=first)

    # ---- the lamp that looks one over
    @staticmethod
    def findings(b):
        out = []
        names = {"l_": "left ", "r_": "right "}
        pn = lambda k: (names.get(k[:2], "") + (k[2:] if k[:2] in names else k)).replace("_", " ")
        for k, q in b.parts.items():
            if q.get("bleed", 0) > 0.05:
                out.append((3.0 + q["bleed"], "your %s is bleeding" % pn(k)))
            if q.get("frac"):
                out.append((2.6, "the %s is broken" % pn(k)))
            if q.get("infect", 0) > 0.25:
                out.append((2.4, "there's something growing in the %s" % pn(k)))
            if q.get("burn", 0) > 0.3:
                out.append((1.8, "the %s is burnt" % pn(k)))
        for v, t in ((b.thirst - 0.6, "you're dry as a brush"), (b.hunger - 0.7, "you're running on nothing"), (0.3 - b.energy, "you haven't slept"), (36.0 - b.temp, "you're far too cold"), (b.temp - 38.2, "you've a fever"),
                     (getattr(b, "bac", 0.0) - 0.08, "you're drunk"), (getattr(b, "toxin", 0.0) - 0.15, "you've been poisoned"), (0.35 - b.hygiene, "and you want a wash")):
            if v > 0:
                out.append((1.0 + v, t))
        out.sort(key=lambda x: -x[0])
        return [t for _, t in out]

    def f_examine(self, conn, n, f, msg, now, sk):
        L = self.findings(self.s.player.body)
        if sk < 0.4 and len(L) > 1:
            L.pop(random.randrange(len(L)))
        self.fx(n)
        self.say(n, "x_examine_ill" if L else "x_examine_well", found=listed(L[:3]))

    def f_dress(self, conn, n, f, msg, now, sk):
        p = self.s.player
        hurt = [q for q in p.body.parts.values() if q.get("bleed", 0) > 0.0 or q.get("infect", 0) > 0.1 or q.get("burn", 0) > 0.1]
        if not hurt:
            return self.say(n, "x_examine_well")
        if not self.pay(conn, n, f, 4.0):
            return
        self.dress(p.body, 0.5 + 0.5 * sk)
        self.fx(n)
        self.say(n, "x_dress")

    @staticmethod
    def dress(b, k):
        for q in b.parts.values():
            if q.get("bleed", 0) > 0:
                q["bleed"] = max(0.0, q["bleed"] * (1.0 - k) - 0.2)
                q["dressed"] = True
            q["infect"] = max(0.0, q.get("infect", 0.0) - 0.4 * k)
            q["burn"] = max(0.0, q.get("burn", 0.0) - 0.3 * k)

    # ---- the strongbox
    def opens_for(self, n, f, who):
        """Will it?  For whoever's it is; for one it trusts; one that has stopped minding its orders, for one it likes."""
        r = n.mind.rel_of(who)
        own = f.get("own") or n.ad.get("own")
        if own == who or n.ad.get("own") == who:
            return True
        gov = float(n.ad.get("gov", .6))
        sway = r["like"] * 0.8 + r["trust"] * 0.5 + (self.s.player.skills.get("speech", .15) * 0.35 if who == self.s.player.id else 0.0) - n.tags.get("lawful", 0) * 0.25 - n.phen["temper"].get("conscientiousness", .5) * 0.25
        return sway > 0.25 + 0.55 * gov

    def f_open(self, conn, n, f, msg, now, sk):
        p, w = self.s.player, self.s.world
        c = tuple(n.ad["at"]["p"])
        if not self.opens_for(n, f, p.id) and p.gamemode != "creative":
            f.setdefault("tried", []).append([round(now, 1), p.name])
            del f["tried"][:-8]
            n.mind.adjust(p.id, familiarity=0.02)
            return self.say(n, "x_open_no")
        t = dict(w.get_tile(*c) or MC.tile("head_safe", n.ad["at"]["f"], f.get("own")))
        size = B.CONTAINER[MC.BLOCK["head_safe"]]
        if not t.get("inv") or not t.get("filled"):
            inv = list(t.get("inv") or [None] * size)
            if not t.get("filled") and f.get("own") not in (None, p.id):
                rng = random.Random(hash((self.s.seed, c)) & 0xFFFFFFF)
                for i in range(rng.randint(3, 7)):
                    k = rng.choice(("ring_gold", "ring_silver", "necklace", "pendant", "deed", "gold_ingot", "silver_ingot", "stock_certificate", "gem_sapphire", "gem_topaz", "coin_purse", "letter", "pocket_watch"))
                    if I.get(k) and inv[i * 2 % size] is None:
                        inv[i * 2 % size] = I.make(k, 1)
            t.update({"inv": (inv + [None] * size)[:size], "filled": 1, "owner": f.get("own")})
            w.set_tile(c[0], c[1], c[2], t)
        self.fx(n)
        self.say(n, "x_open")
        self.m.open = None
        self.s.app.broadcast({"t": "android_close", "id": n.id})
        self.s.interact.open_container(conn, c[0], c[1], c[2], MC.BLOCK["head_safe"])

    def f_who(self, conn, n, f, msg, now, sk):
        L = [w for _, w in (f.get("tried") or [])[-3:]]
        self.say(n, "x_who" if L else "x_who_none", who=listed(dict.fromkeys(L)))

    # ---- the needle
    def f_mend(self, conn, n, f, msg, now, sk):
        p = self.s.player
        L = sorted(((int(it.get("q", 1)), s) for s, it in p.outfit.items() if it and str(it.get("k", "")).startswith("cloth:")), reverse=True)
        if not L or L[0][0] <= 1:
            return self.say(n, "x_mend_none")
        if not self.pay(conn, n, f, 3.0):
            return
        it = p.outfit[L[0][1]]
        it["q"] = max(1, int(it.get("q", 1)) - (2 if sk > 0.75 else 1))
        self.fx(n)
        self.say(n, "x_mend", thing=I.name_of(it).lower())
        self.s.push_inventory(conn)
        if hasattr(self.s, "push_outfit"):
            self.s.push_outfit()

    # ---- the eye
    def f_value(self, conn, n, f, msg, now, sk):
        it = self.s.player.held()
        if not it:
            return self.m.notify(conn, "Put something in your hand for it to look at.")
        if it["k"] == HEAD:
            return self.say(n, "x_value_head")
        v = I.value_of(it) * (1.0 if sk > 0.4 else random.uniform(0.4, 2.0))
        self.fx(n)
        self.say(n, "x_value", thing=I.name_of(it).lower(), worth="%.1f" % v if v < 20 else "%d" % round(v))

    def f_sell(self, conn, n, f, msg, now, sk):
        p = self.s.player
        it = p.held()
        if not it or it["k"] == HEAD:
            return self.say(n, "x_value_head") if it else self.m.notify(conn, "There is nothing in your hand to sell.")
        v = round(I.value_of(it) * (0.62 + 0.16 * n.phen["temper"].get("agreeableness", .5)), 1)
        if v < 0.1:
            return self.say(n, "x_value", thing=I.name_of(it).lower(), worth="nothing")
        it["n"] = int(it.get("n", 1)) - 1
        if it["n"] <= 0:
            p.inv.slots[p.hotbar] = None
        p.wallet = round(p.wallet + v, 2)
        self.s.push_inventory(conn)
        self.fx(n, "vend")
        self.say(n, "x_sell", worth="%.1f" % v)

    # ---- the blackboard
    def f_lesson(self, conn, n, f, msg, now, sk):
        p = self.s.player
        q = str(msg.get("text") or "").strip().lower()
        k = next((s for s in p.skills if q and (q in s.replace("_", " ") or s.replace("_", " ") in q)), None) or min(p.skills, key=p.skills.get)
        last = f.setdefault("taught", {}).get(p.id, -1e9)
        if now - last < 240.0:
            return self.say(n, "x_lesson_soon")
        if not self.pay(conn, n, f, 4.0):
            return
        f["taught"][p.id] = round(now, 1)
        p.skills[k] = round(min(1.0, p.skills[k] + (0.008 + 0.03 * sk) * (1.0 - p.skills[k])), 4)
        self.fx(n)
        self.say(n, "x_lesson", skill=k.replace("_", " "))
        self.m.notify(conn, "%s: %d%%" % (cap(k.replace("_", " ")), round(p.skills[k] * 100)), "skill")

    # ---- the grille
    def f_confess(self, conn, n, f, msg, now, sk):
        p = self.s.player
        text = " ".join(str(msg.get("text") or "").split())[:200]
        if not text:
            return
        n.mind.remember(now, "secret", "%s told me through the grille: \"%s\"" % (p.name, text), p.id, None, -0.1, 0.7, tags=["android", "secret"])
        n.mind.adjust(p.id, trust=0.06, familiarity=0.05, like=0.03)
        p.body.pain = max(0.0, p.body.pain - 0.1)
        self.say(n, "x_confess")

    def f_whisper(self, conn, n, f, msg, now, sk):
        p = self.s.player
        r = n.mind.rel_of(p.id)
        loose = r["trust"] * 0.6 + r["like"] * 0.5 + n.phen["temper"].get("impulsivity", .4) * 0.4 - n.phen["temper"].get("conscientiousness", .5) * 0.5
        told = [x for x in f.get("told", []) if now - x[0] < 5000.0]
        if loose < 0.12 or not told:
            return self.say(n, "x_whisper_no")
        self.say(n, "x_whisper", gossip=random.choice(told)[1])

    # ---- the voice
    def f_hymn(self, conn, n, f, msg, now, sk):
        self.hymn(n, now)

    def hymn(self, n, now):
        """Every stall within earshot takes it up: the same tune, each in its own voice."""
        mgr = self.mgr
        tune = random.randrange(14)
        choir = [o for o in mgr.active.values() if is_android(o) and (o.ad.get("at") or {}).get("m") == "head_organ" and not o.body.unconscious and math.dist(o.pos, n.pos) < 8.0]
        for i, o in enumerate(choir or [n]):
            self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "sing", "id": o.id, "pos": [round(v, 2) for v in o.pos], "tune": tune, "slow": True, "sk": round(MC.skill("head_organ", o), 2), "organ": 1, "k": "head_organ"})
            o.mind.feel("joy", 0.3 + 0.1 * len(choir), n.id, "we sang", None, now)
            if o is not n:
                o.mind.adjust(n.id, like=0.02, familiarity=0.03)
        mgr.hear_noise(n.pos, 0.7, "music", n.id)
        self.say(n, "x_hymn")
        for o in self.around(n, 16.0):
            for e in ("grief", "sadness", "anxiety", "anger"):
                if e in o.mind.emotions:
                    o.mind.emotions[e] *= 0.82
            o.mind.feel("contentment", 0.25 + 0.05 * len(choir), n.id, "there was singing", None, now)
            o.mind.needs["fun"] = min(1.0, o.mind.needs["fun"] + 0.08)

    # ---- higher, lower
    @staticmethod
    def _card(f):
        return int(f.setdefault("card", 6)) % 13

    def bet(self, n, f, up, like, sk):
        """(did they win, the card)"""
        a = self._card(f)
        b = random.choice([x for x in range(13) if x != a])
        nudge = clamp(like, -1.0, 1.0) * 0.45 - (0.2 * sk if like < 0.1 else 0.0)
        if random.random() < abs(nudge) and (b > a) == up and nudge < 0:
            b = random.choice([x for x in range(13) if x != a and (x > a) != up] or [b])
        elif random.random() < nudge and (b > a) != up:
            b = random.choice([x for x in range(13) if x != a and (x > a) == up] or [b])
        f["card"] = b
        return (b > a) == up, b

    def f_higher(self, conn, n, f, msg, now, sk, up=True):
        p = self.s.player
        if not self.pay(conn, n, f, 1.0):
            return
        won, b = self.bet(n, f, up, n.mind.rel_of(p.id)["like"], sk)
        if won and p.gamemode != "creative":
            p.wallet = round(p.wallet + 2.0, 2)
            f["till"] = round(f.get("till", 0.0) - 2.0, 2)
        self.s.push_inventory(conn)
        self.fx(n, "arcade", win=bool(won))
        n.mind.needs["fun"] = min(1.0, n.mind.needs["fun"] + 0.05)
        self.say(n, "x_win" if won else "x_lose", card=CARDS[b])

    def f_lower(self, conn, n, f, msg, now, sk):
        self.f_higher(conn, n, f, msg, now, sk, up=False)

    # ---- the mallet
    def f_strike(self, conn, n, f, msg, now, sk):
        p = self.s.player
        if not self.pay(conn, n, f, 1.0):
            return
        h = p.held() or {}
        k = clamp(0.25 + 0.45 * random.random() + 0.35 * p.skills.get("melee", .15) + (0.25 if "hammer" in str(h.get("k", "")) or "sledge" in str(h.get("k", "")) else 0.0))
        if self.struck(n, f, k, p.id, now) and p.gamemode != "creative":
            self.give(conn, I.make(random.choice(("toy_doll", "toy_horse", "candle", "cards")), 1))
        n.mind.adjust(p.id, like=-0.05, fear=0.03)
        from . import bond as BD
        BD.treated(n, p.id, -0.03, now, "hit me up a pole")

    def struck(self, n, f, k, by, now):
        """Up it goes.  True: the bell."""
        ring = k > 0.86
        self.fx(n, "strike", h=round(k, 2), bell=ring)
        self.mgr.hear_noise(n.pos, 0.7 if ring else 0.4, "music" if ring else "work", by)
        n.body.glitch = min(0.6, n.body.glitch + 0.04 + 0.1 * k * K.CLASS[n.ad["cls"]]["stuff"]["brittle"] * 0.4)
        n.mind.feel("fear", 0.3 * k * (1.2 - n.stats.get("courage", .5)), by, "up again", None, now)
        n.mind.feel("shame", 0.3 * AP.VANITY.get(n.ad["cls"], .3), by, "they were laughing", None, now)
        self.say(n, "x_strike_bell" if ring else "x_strike", height=HEIGHTS[int(min(5, k / 0.86 * 6))])
        return ring

    # ---- water
    def f_drink(self, conn, n, f, msg, now, sk):
        b = self.s.player.body
        b.thirst = max(0.0, b.thirst - 0.5)
        b.dehyd = max(0.0, getattr(b, "dehyd", 0.0) - 0.2)
        self.fx(n, "water")
        self.say(n, "x_drink")

    def f_wash(self, conn, n, f, msg, now, sk):
        b = self.s.player.body
        b.hygiene = min(1.0, b.hygiene + 0.3)
        self.fx(n, "water")
        self.say(n, "x_wash")

    # ---- fire
    def f_stoke(self, conn, n, f, msg, now, sk):
        p = self.s.player
        f["fire"] = round(now + 240.0, 1)
        n.body.heat = min(0.9, n.body.heat + 0.3)
        p.body.wet, p.body.cold_stress = p.body.wet * 0.3, 0.0
        for o in self.around(n, 9.0):
            o.body.wet *= 0.5
            o.body.cold_stress *= 0.4
            o.mind.feel("contentment", 0.15, n.id, "it was warm by the boiler", None, now)
        n.mind.feel("fear", 0.25 * (1.2 - n.stats.get("courage", .5)), p.id, "it is getting very hot", None, now)
        n.mind.adjust(p.id, like=-0.04)
        self.fx(n, "fire")
        self.say(n, "x_stoke")

    def f_ease(self, conn, n, f, msg, now, sk):
        p = self.s.player
        f["fire"] = 0.0
        n.body.heat *= 0.25
        n.mind.feel("gratitude", 0.6, p.id, "%s let the fire down" % p.name, None, now)
        n.mind.adjust(p.id, like=0.09, trust=0.08)
        self.say(n, "x_ease")

    # ---- the cot
    def f_lullaby(self, conn, n, f, msg, now, sk):
        self.lull(n, now, sk)

    def lull(self, n, now, sk):
        self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "sing", "id": n.id, "pos": [round(v, 2) for v in n.pos], "tune": random.randrange(14), "slow": True, "sk": round(sk, 2), "k": "head_cradle"})
        self.mgr.hear_noise(n.pos, 0.3, "music", n.id)
        self.say(n, "x_lullaby")
        for o in self.around(n, 10.0):
            for e in ("fear", "anxiety", "sadness", "anger"):
                if e in o.mind.emotions:
                    o.mind.emotions[e] *= 0.75
            if o.age < 8:
                o.body.energy = max(0.05, o.body.energy - 0.06)
                o.mind.adjust(n.id, like=0.06, trust=0.06, familiarity=0.05)
                n.mind.feel("joy", 0.4, o.id, "it went off to sleep", None, now)

    def f_story(self, conn, n, f, msg, now, sk):
        self.say(n, "x_story")
        for o in self.around(n, 8.0):
            o.mind.needs["fun"] = min(1.0, o.mind.needs["fun"] + (0.15 if o.age < 14 else 0.05))

    # ---- the board
    def f_game(self, conn, n, f, msg, now, sk):
        p = self.s.player
        won = random.random() < clamp(0.42 - 0.35 * sk + 0.3 * f.get("wins", 0) * 0.1 + 0.25 * max(0.0, n.mind.rel_of(p.id)["like"]), 0.05, 0.8)
        f["wins"] = f.get("wins", 0) + (0 if won else 1)
        n.mind.adjust(p.id, like=0.04, familiarity=0.06)
        n.mind.needs["fun"] = min(1.0, n.mind.needs["fun"] + 0.2)
        n.mind.remember(now, "game", "%s sat down and played me%s" % (p.name, ", and won" if won else ""), p.id, None, 0.4, 0.4, tags=["android", "game"])
        self.fx(n)
        self.say(n, "x_game_win" if won else "x_game_lose")
        self.m.notify(conn, "An hour goes by over the board. %s" % ("You win." if won else "You lose."))

    # ---- the tank
    def f_tap(self, conn, n, f, msg, now, sk):
        n.mind.feel("anger", 0.15, self.s.player.id, "tapping", None, now)
        n.mind.adjust(self.s.player.id, like=-0.03)
        self.fx(n, "tap")
        self.say(n, "x_tap")

    def f_feed(self, conn, n, f, msg, now, sk):
        if n.ad["at"]["m"] == "head_vat":
            return self.f_feed_vat(conn, n, f, msg, now, sk)
        p = self.s.player
        for k in ("bait", "bread", "wheat", "flour"):
            if p.inv.count(k):
                p.inv.remove(k, 1)
                self.s.push_inventory(conn)
                break
        else:
            if p.gamemode != "creative":
                return self.m.notify(conn, "You have nothing a fish would eat. (Bait, bread, a little flour.)")
        n.mind.feel("joy", 0.35, p.id, "%s fed the fish" % p.name, None, now)
        n.mind.adjust(p.id, like=0.06, trust=0.04)
        self.fx(n, "water")
        self.say(n, "x_feed")

    # ---- the flowerpot
    def f_pick(self, conn, n, f, msg, now, sk):
        t = f.get("bloom", -1e9)
        if now < t:
            return self.say(n, "x_pick_none")
        f["bloom"] = round(now + 420.0, 1)
        self.give(conn, I.make("flower_item", 1))
        self.fx(n, "pick")
        self.say(n, "x_pick")

    def f_water(self, conn, n, f, msg, now, sk):
        f["bloom"] = round(min(f.get("bloom", now), now + 60.0), 1)
        n.body.hygiene = min(1.0, n.body.hygiene + 0.2)
        n.mind.feel("contentment", 0.35, self.s.player.id, "somebody watered us", None, now)
        n.mind.adjust(self.s.player.id, like=0.05, trust=0.03)
        self.fx(n, "water")
        self.say(n, "x_water")

    # ---- the hats
    def f_hat(self, conn, n, f, msg, now, sk):
        from ..items import clothing as C
        p = self.s.player
        have, it = (n.outfit or {}).get("hat"), p.held()
        t = C.template_of(it) if it and str(it.get("k", "")).startswith("cloth:") else None
        if t is not None and t["slot"] == "hat":
            one = dict(it, n=1)
            it["n"] = int(it.get("n", 1)) - 1
            if it["n"] <= 0:
                p.inv.slots[p.hotbar] = None
            n.outfit = dict(n.outfit or {}, hat=one)
            if have:
                self.give(conn, have)
            self.m.look_changed(n)
            self.s.push_inventory(conn)
            return self.say(n, "x_hat_on", thing=I.name_of(one).lower())
        if have:
            n.outfit = {k: v for k, v in n.outfit.items() if k != "hat"}
            self.give(conn, have)
            self.m.look_changed(n)
            return self.say(n, "x_hat_off", thing=I.name_of(have).lower())
        self.say(n, "x_hat_none")

    # ---- the bar
    def f_pint(self, conn, n, f, msg, now, sk):
        if not self.pay(conn, n, f, 3.0):
            return
        self.give(conn, I.make(random.choice(("ale", "beer", "stout", "cider")), 1))
        self.fx(n, "vend")
        self.say(n, "x_pint")

    def f_heard(self, conn, n, f, msg, now, sk):
        told = [x[1] for x in f.get("told", [])[-6:]]
        g = random.choice(told) if told and random.random() < 0.7 else self.gossip(n)
        self.say(n, "x_heard" if g else "x_who_none", gossip=g or "")

    # ---- the breakfast table
    def f_toast(self, conn, n, f, msg, now, sk):
        p = self.s.player
        own = p.inv.count("bread")
        if own:
            p.inv.remove("bread", 1)
        elif not self.pay(conn, n, f, 1.0):
            return
        spite = n.mind.rel_of(p.id)["like"] < -0.25 and n.stats.get("courage", .5) > 0.45
        self.give(conn, I.make("burnt_toast" if spite else "toast", 2 if own else 1))
        self.fx(n, "toast")
        self.say(n, "x_toast_bold" if spite else "x_toast")

    # ---- the range
    def f_cook(self, conn, n, f, msg, now, sk):
        from ..items import crafting as CR
        p = self.s.player
        done = []
        for r in getattr(CR, "RECIPES", {}).values() if isinstance(getattr(CR, "RECIPES", None), dict) else getattr(CR, "RECIPES", ()):
            inp, out = r.get("in") or r.get("inputs") or {}, r.get("out")
            if r.get("skill") != "cooking" or not inp or not all(p.inv.count(k) >= q for k, q in inp.items()):
                continue
            done.append((I.value_of({"k": out}) if out else 0.0, r, inp, out))
        if not done:
            return self.m.notify(conn, "You have nothing on you it could cook. (Raw meat, fish, eggs, potatoes, flour...)")
        _, r, inp, out = max(done, key=lambda x: x[0])
        times = min(4, min(p.inv.count(k) // q for k, q in inp.items()))
        for k, q in inp.items():
            p.inv.remove(k, q * times)
        self.give(conn, I.make(out, times * int(r.get("n", 1))))
        p.skills["cooking"] = min(1.0, p.skills.get("cooking", .15) + 0.002)
        self.fx(n, "fire")
        self.say(n, "x_cook", thing=I.name_of({"k": out}).lower())

    def f_dish(self, conn, n, f, msg, now, sk):
        if not self.pay(conn, n, f, 5.0):
            return
        k = random.choice(("stew", "mushroom_soup", "porridge", "meat_pie", "baked_potato") if sk > 0.4 else ("porridge", "baked_potato"))
        self.give(conn, I.make(k, 1))
        self.fx(n, "fire")
        self.say(n, "x_dish", thing=I.name_of({"k": k}).lower())

    # ================================================================== by itself
    def step(self, dt, now):
        if self.ops.on:
            self.ops.step(now)
        if self.queue and self.queue[0][0] <= now or any(q[0] <= now for q in self.queue):
            for q in [q for q in self.queue if q[0] <= now]:
                self.queue.remove(q)
                try:
                    q[1]()
                except Exception:
                    errors.report("a machine, a little later")
        self.t += dt
        if self.t < 0.5:
            return
        dt, self.t = self.t, 0.0
        self.carry_pain(dt, now)
        self.wear_nerves(dt, now)
        ears, watch, active = {}, {}, self.mgr.active          # (gone through once: there are thousands of them)
        for c, f in self.m.fix.items():
            k = f.get("k")
            if k == "head_ear":
                if f.get("aid") in active:
                    ears[c] = f
            elif k == "head_overseer" and f.get("aid") in active:
                watch[c] = f
        self.ears, self.watch = ears, watch
        for c in [c for c in self.calls if now >= c[0]]:
            self.calls.remove(c)
            n = self.m.person(c[2])
            if n is not None and (n.ad.get("at") or {}).get("m") == "head_clock" and not n.body.unconscious:
                p = self.s.player
                self.say(n, "x_called", who=p.name)
                self.fx(n, "bell")
                self.mgr.hear_noise(n.pos, 0.8, "bell", n.id)
                if p.sleeping and math.dist(p.pos, n.pos) < 30.0:
                    self.s.interact.wake(None, "%s has been calling you for some time." % n.d["first"])
                else:
                    self.s.notify("info", "%s, over in the clock, is calling your name." % n.d["first"])
        for n in list(self.mgr.active.values()):
            if not is_android(n) or n.body.unconscious:
                continue
            if n.ad.get("echo"):
                self.echoes(n, now)                      # (somebody it does not know that it knew)
            if not n.ad.get("at"):
                DK.mend(n, dt * 0.05 / DK.DAY * (1.0 + 2.0 * n.mind.needs.get("social", .5)))
                continue
            if tuple(n.ad["at"]["p"]) in self.ops.on:
                continue                                 # (it has its hands full)
            k = n.ad["at"]["m"]
            eats = (MC.DEVICES.get(k) or {}).get("eats")
            if eats:
                f = self.fix(n)
                if not f.get("settled") and self.settle_in(n, f, now):
                    f["settled"] = 1
                DK.spend(self.mgr, n, eats * dt / DK.DAY, "of being %s" % MC.art(k), now)
            if k not in LIVE:
                continue
            try:
                getattr(self, "_l_" + k)(n, now, dt)
            except Exception:
                errors.report("a machine by itself: %s" % k, who=n.id)

    def _l_head_clock(self, n, now, dt):
        h = int(self.mgr.hour())
        was = getattr(n, "_struck", None)
        n._struck = h
        if was is not None and was != h:
            self.fx(n, "bell", count=(h % 12) or 12)
            if any(math.dist(o.pos, n.pos) < 12 for o in self.around(n, 12)) or math.dist(self.s.player.pos, n.pos) < 12:
                self.say(n, "x_time", force=False, hour=hour_words(float(h)))

    def _l_head_vane(self, n, now, dt):
        w = self.s.weather.sample(n.pos[0], n.pos[2])["wind"]
        if abs(w[0]) + abs(w[1]) > 0.2:
            want = math.atan2(w[0], w[1]) + 0.12 * math.sin(now * 0.7 + (hash(n.id) % 7))          # (into it: it faces where the wind comes from)
            n.yaw += clamp(((want - n.yaw + math.pi) % math.tau) - math.pi, -dt * 1.4, dt * 1.4)

    def _l_head_siren(self, n, now, dt):
        f = self.fix(n)
        if now - f.get("cried", -1e9) < 70.0:
            return
        for pc in n.percepts:
            if pc.get("kind") == "creature" and pc.get("hostile") and pc["dist"] < 45.0:
                c = self.s.creatures.get(pc["id"])
                if c is not None and c.alive and not self.mgr.is_vermin(c.id):
                    return self.scream(n, c, now, f)

    def _l_head_boiler(self, n, now, dt):
        f = self.fix(n)
        n.ad["work_heat"] = 0.62 if f.get("fire", 0.0) > now else 0.36

    # ================================================================== the public
    def wants(self, o, k, now, n=None):
        """0..1: what would bring this one to a machine of that kind."""
        m, b, t = o.mind, o.body, o.tags
        e = lambda x: m.emotions.get(x, 0.0)
        bored = 1.0 - m.needs.get("fun", 0.6)
        if o.wallet < COIN.get(k, 0.0):
            return 0.0
        if k in DK.PUBLIC_DARK:
            if k == "head_understudy":
                a = n.ad.get("as") if n is not None else None
                r = m.rel.get(a["id"]) if a else None        # (theirs, that is dead, sitting in a chair)
                return clamp(0.35 + 0.5 * e("grief") + 0.3 * e("loneliness") + (0.2 if r.get("kin") else 0.0)) if r and (r.get("kin") or r.get("like", 0) > 0.4) and o.age >= 18 else 0.0
            return self.wants_dark(o, k, now)
        if k == "head_fountain":
            return clamp(b.thirst * 1.3 - 0.35)
        if k in ("head_vendor", "head_beer"):
            return clamp(max(b.thirst, 0.6 * b.hunger if k == "head_vendor" else 0.0) * 0.9 - 0.25 + (0.25 * t.get("hedonist", 0) + 0.3 * e("sadness") if k == "head_beer" and o.age >= 18 else 0.0)) if k == "head_vendor" or o.age >= 18 else 0.0
        if k in ("head_range", "head_toaster"):
            return clamp(b.hunger * 1.1 - 0.35)
        if k == "head_mirror":
            return clamp(0.12 + 0.6 * t.get("vain", 0) + 0.3 * t.get("fashionable", 0) + 0.35 * (1.0 - b.hygiene)) if o.age > 10 else 0.0
        if k == "head_mender":
            q = max((int(it.get("q", 1)) for it in (o.outfit or {}).values() if it), default=1)
            return clamp((q - 2) * 0.3 * (0.5 + t.get("neat", 0)))
        if k == "head_examiner":
            return clamp((1.0 - b.health()) * 1.6 - 0.15)
        if k == "head_confessor":
            return clamp(max(e("grief"), e("sadness"), e("shame"), e("guilt")) * 1.1 - 0.25 + 0.2 * t.get("pious", 0)) if o.age > 9 else 0.0
        if k == "head_tutor":
            return clamp((0.35 if o.age < 16 else 0.1) + 0.3 * t.get("curious", 0) + 0.2 * t.get("bookish", 0) - 0.1)
        if k == "head_cradle":
            return 0.0
        if k == "head_boiler":
            return clamp(b.cold_stress * 1.1 + 0.4 * b.wet - 0.1)
        if k == "head_organ":
            return clamp(0.15 + 0.35 * t.get("musical", 0) + 0.4 * t.get("pious", 0) + 0.3 * e("grief") - 0.1)
        if k == "head_clock":
            return 0.12
        if k in ("head_teller", "head_arcade", "head_striker", "head_chess", "head_jukebox", "head_tank", "head_press", "head_planter"):
            k2 = {"head_teller": 0.3 * t.get("curious", 0) + 0.3 * t.get("superstitious", 0), "head_arcade": 0.3 * t.get("impulsive", 0) + (0.25 if o.age < 30 else 0.0), "head_chess": 0.4 * t.get("bookish", 0) + (0.2 if o.age > 50 else 0.0),
                  "head_striker": 0.45 * t.get("aggressive", 0) + 0.25 * t.get("rude", 0) + (0.2 if 12 < o.age < 28 else 0.0) - 0.5 * t.get("kind", 0) - 0.4 * t.get("empathetic", 0), "head_jukebox": 0.3 * t.get("musical", 0),
                  "head_tank": 0.3 if o.age < 13 else 0.05, "head_press": 0.25 * t.get("curious", 0) + 0.15 * t.get("bookish", 0), "head_planter": 0.2 * t.get("romantic", 0) + 0.1}[k]
            return clamp(bored * 0.75 + k2 - 0.28)
        return 0.0

    def serve(self, o, n, now):
        """Somebody of the town at the machine: what it does for them, and what it is to whoever is in it."""
        k, f = n.ad["at"]["m"], self.fix(n)
        sk, m, b, rng = MC.skill(k, n), o.mind, o.body, random
        self.counts[k] = self.counts.get(k, 0) + 1
        c = COIN.get(k, 0.0)
        if c and o.wallet >= c:
            o.wallet -= c
            f["till"] = round(min(400.0, f.get("till", 0.0) + c), 2)
            own = str(f.get("own") or "")
            if own.startswith("shop:"):
                self.mgr.pay_building(own[5:], c)
        fun = lambda v: m.needs.__setitem__("fun", min(1.0, m.needs.get("fun", .5) + v))
        first, fam = n.d["first"], m.rel_of(n.id)["familiarity"]
        note = None
        a = "work"
        if k in DK.PUBLIC_DARK:
            a, note = self.serve_dark(o, n, f, k, now)
        elif k == "head_fountain":
            b.thirst, a = max(0.0, b.thirst - 0.55), "water"
        elif k == "head_boiler":
            b.cold_stress, b.wet, a = b.cold_stress * 0.3, b.wet * 0.4, "fire"
            m.feel("contentment", 0.25, n.id, "I got warm by the boiler", None, now)
        elif k in ("head_vendor", "head_beer"):
            b.thirst, a = max(0.0, b.thirst - 0.4), "vend"
            if k == "head_beer":
                o.held = "ale"
                fun(0.08)
                e = max(("sadness", "anger", "loneliness", "joy"), key=lambda q: m.emotions.get(q, 0.0))
                why = m.explain(e)
                if why and rng.random() < 0.7:
                    f.setdefault("told", []).append([round(now, 1), "%s, on the third stool: %s" % (o.d["first"], why[0])])
            else:
                b.hunger = max(0.0, b.hunger - 0.15)
        elif k in ("head_range", "head_toaster"):
            b.hunger, a = max(0.0, b.hunger - 0.45), "fire" if k == "head_range" else "toast"
        elif k == "head_mirror":
            bad = self.faults(o.outfit, b)
            b.hygiene = min(1.0, b.hygiene + 0.2)
            kind = n.phen["temper"].get("agreeableness", .5)
            self.say(n, "x_look_poor" if bad and rng.random() > kind * 0.5 else "x_look_good", faults=listed(bad[:2]))
            m.feel("joy" if not bad else "embarrassment", 0.25, n.id, "what the mirror said", None, now)
        elif k == "head_mender":
            L = sorted(((int(it.get("q", 1)), s) for s, it in o.outfit.items() if it), reverse=True)
            if L and L[0][0] > 1:
                o.outfit[L[0][1]]["q"] = L[0][0] - 1
                note = "%s mended my %s" % (first, I.name_of(o.outfit[L[0][1]]).lower())
                self.say(n, "x_mend", thing=I.name_of(o.outfit[L[0][1]]).lower())
        elif k == "head_examiner":
            self.dress(b, 0.5 + 0.5 * sk)
            note = "%s saw to me when I was hurt" % first
            self.say(n, "x_dress")
        elif k == "head_confessor":
            e = max(("grief", "shame", "sadness", "anger", "guilt"), key=lambda q: m.emotions.get(q, 0.0))
            why = m.explain(e)
            for q in ("grief", "shame", "sadness", "guilt", "anxiety"):
                if q in m.emotions:
                    m.emotions[q] *= 0.55
            if why:
                f.setdefault("told", []).append([round(now, 1), "%s: %s" % (o.d["first"], why[0])])
                n.mind.remember(now, "secret", "%s told me through the grille: %s" % (o.d["first"], why[0]), o.id, None, -0.2, 0.6, tags=["android", "secret"])
            note = "I told %s, behind the grille, and it was easier after" % first
            self.say(n, "x_confess")
        elif k == "head_tutor":
            s = rng.choice(list(o.skills) or ["speech"])
            o.skills[s] = round(min(1.0, o.skills.get(s, 0.1) + 0.01 + 0.02 * sk), 3)
            fun(0.04)
            note = "%s gave me a lesson: %s" % (first, s.replace("_", " "))
            self.say(n, "x_lesson", skill=s.replace("_", " "))
        elif k == "head_organ":
            self.hymn(n, now)
        elif k == "head_clock":
            self.say(n, "x_time", hour=hour_words(self.hour(n, sk)))
        elif k == "head_teller":
            good = rng.random() < 0.6
            m.feel("hope" if good else "anxiety", 0.35, n.id, "what the cabinet told me", None, now)
            fun(0.15)
            a = "vend"
            self.say(n, "x_fortune")
        elif k == "head_arcade":
            won, card = self.bet(n, f, self._card(f) < 6, m.rel_of(n.id)["like"], sk)
            o.wallet += 2.0 if won else 0.0
            f["till"] = round(f.get("till", 0.0) - (2.0 if won else 0.0), 2)
            m.feel("joy" if won else "anger", 0.3 if won else 0.12, n.id, "I %s at the machine" % ("won" if won else "lost"), None, now)
            fun(0.2)
            a = "arcade"
            self.say(n, "x_win" if won else "x_lose", card=CARDS[card])
        elif k == "head_striker":
            self.struck(n, f, clamp(0.3 + 0.5 * o.stats.get("strength", .4) + 0.35 * rng.random()), o.id, now)
            n.mind.adjust(o.id, like=-0.06, fear=0.05)
            fun(0.25)
            a = None
        elif k == "head_chess":
            won = rng.random() < clamp(0.2 + 0.6 * o.stats.get("intellect", o.phen.get("temper", {}).get("intellect", .5)) - 0.3 * sk, 0.05, 0.8)
            fun(0.25)
            n.mind.needs["fun"] = min(1.0, n.mind.needs["fun"] + 0.2)
            note = "I played %s at chess, and %s" % (first, "won" if won else "lost")
            self.say(n, "x_game_win" if won else "x_game_lose")
        elif k == "head_jukebox":
            self.m.menu.sing(n, o.id)
            fun(0.15)
            a = None
        elif k == "head_tank":
            tap = rng.random() < 0.3 + 0.5 * o.tags.get("rude", 0)
            fun(0.12)
            a = "tap" if tap else "water"
            self.say(n, "x_tap" if tap else "x_feed")
        elif k == "head_press":
            o.held = "newspaper"
            fun(0.06)
            self.say(n, "x_paper")
        elif k == "head_planter":
            fun(0.05)
            f["bloom"] = min(f.get("bloom", now), now + 60.0)
            a = "water"
            self.say(n, "x_water")
        if a:
            self.fx(n, a)
        del f.setdefault("told", [])[:-14]
        # what each makes of the other
        from . import people as PE
        r = PE.regard(o)
        m.adjust(n.id, familiarity=0.05, like=0.02 + 0.03 * max(0.0, r))
        if note:
            m.remember(now, "android", note, n.id, None, 0.35, 0.4, tags=["android"])
        warm = r > 0.25 or fam > 0.3 and r > 0
        n.mind.adjust(o.id, familiarity=0.05, like=0.05 * r)
        if warm:
            ST.learn(n, "m:" + k, 0.012)
            n.mind.feel("gratitude", 0.2, o.id, "%s said thank you" % o.d["first"], None, now)
        elif r < -0.1:
            ST.learn(n, "m:" + k, -0.006)
        n.mind.needs["social"] = min(1.0, n.mind.needs["social"] + 0.04)
        n.mind.needs["purpose"] = min(1.0, n.mind.needs["purpose"] + 0.04)
        reg = f.setdefault("regulars", {})
        reg[o.id] = reg.get(o.id, 0) + 1
        if len(reg) > 24:
            for q in sorted(reg, key=reg.get)[:8]:
                del reg[q]
        return warm


LIVE = ("head_clock", "head_vane", "head_siren", "head_boiler") + DK.LIVE_DARK
PUBLIC = ("head_fountain", "head_vendor", "head_beer", "head_range", "head_toaster", "head_mirror", "head_mender", "head_examiner", "head_confessor", "head_tutor", "head_organ", "head_clock", "head_teller", "head_arcade",
          "head_striker", "head_chess", "head_jukebox", "head_tank", "head_press", "head_planter", "head_boiler") + DK.PUBLIC_DARK
__all__ = ["Devices", "PUBLIC", "hour_words", "COIN"]
