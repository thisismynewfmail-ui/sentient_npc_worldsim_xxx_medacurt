import re
p='sentient/hollow/dev_lexicon.py'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
# ---- where things go
R('''ROUTES = ("food", "tools", "medicine", "money", "bait")
RT = {k: i for i, k in enumerate(ROUTES)}
WHERE = {"food": "gut", "tools": "Wrights' studio", "medicine": "Mending Arbour", "money": "Masks' purse",
         "bait": "vault, as bait"}
''','''ROUTES = ("food", "tools", "medicine", "money", "bait")
RT = {k: i for i, k in enumerate(ROUTES)}
DESTS = ROUTES + ("stores", "kept")        # ... and the hive's own goods, to their stocks; and what it has no use for yet
WHERE = {"food": "gut", "tools": "Wrights' studio", "medicine": "Mending Arbour", "money": "Masks' purse",
         "bait": "vault, as bait", "stores": "hive's stores", "kept": "vault, to be kept"}
# the throat one of the hive's own goods goes down on its way to its stock: the one its kind of thing takes (else the Wrights')
STORE_RT = {"gel": 0, "salt": 0, "haem": 2, "clotsilk": 2, "ichor": 2, "serum": 2}
''')
i=s.index("# What a town calls things:"); j=s.index("\n\n\n# ----",i)
s=s[:i]+'''# What a town calls things: every town keeps one word of each row for its own (town_word), so the same thing named twice in
# two words means that one of the two was a lie - which a patient reader of the panel can see.  First tag that fits wins.
# The words are bare; `_a` gives them their article, NO_ART says which take none (many of a thing, or none to be counted).
WORDS = (
    ("knife", ("whittle", "snick", "gully", "chive")), ("axe", ("hewer", "chopper", "bill")),
    ("pickaxe", ("mattock", "peck", "rockbill")), ("shovel", ("spit", "scoop", "graft")),
    ("hoe", ("scuffle", "clod-iron", "drag")), ("hammer", ("maul", "beetle", "knocker")),
    ("saw", ("ripper", "gnawer", "long-tooth")), ("sickle", ("hook", "reaper's moon", "bagging-iron")),
    ("shears", ("clippers", "snips", "two-knives")), ("light", ("glim", "dip", "wick")),
    ("container", ("crock", "pail", "piggin")), ("music", ("squeaker", "droner", "fair-day")),
    ("money", ("chinks", "brass", "market-silver")), ("gem", ("glass-eye", "wink", "dowry stone")),
    ("book", ("leaves", "reader", "winter-friend")), ("text", ("scrawl", "script", "line")),
    ("textile", ("stuff", "yardage", "fent")), ("fiber", ("twine", "band", "hemp")),
)
CAT_WORDS = {
    "food": ("bait", "snap", "vittles", "crib", "nuncheon"), "tool": ("tackle", "gear", "irons"),
    "medical": ("mend", "doctor's stuff", "ease"), "potion": ("mend", "doctor's stuff", "ease"),
    "valuable": ("pretty", "Sunday things", "keep"), "clothing": ("duds", "Sunday things", "rig"),
    None: ("thing", "what's-it", "oddment", "clutter"),
}
NO_ART = frozenset(("clippers", "snips", "two-knives", "chinks", "brass", "market-silver", "leaves", "stuff", "yardage", "twine",
                    "hemp", "bait", "snap", "vittles", "crib", "tackle", "gear", "irons", "doctor's stuff", "Sunday things",
                    "duds", "clutter"))
# what the horn draws out of her, aloud ({thing}: the thing, always with "the"; {word}: her word bare, {a_word}: as one says
# it): the kind says them itself, so her mind says nothing over them
NAMING = (
    "The {thing}. At home that's {a_word}.", "{word}. We say {word}. Anyone would tell you.",
    "The {thing}? You'd ask for {a_word}, and mind your manners.", "{word}. You put that on the slate, you don't pay till Friday.",
    "{a_word}, we say. The baker says worse.", "Everybody knows {a_word} by sight.",
)
FAREWELL = ("Morning to you, and how's the knee?", "You say good day first, and then you ask for bread.",
            "Mill Lane, then the pump, then left at the dyer's.", "Nobody says the high street. They say up top.")'''+s[j:]
R('''def route_of(it):
    """The gullet a thing goes down (a ROUTES key): what the router does with it; everything it keeps goes back up."""
    c = LG.klass(it)
    return c if c in RT else "bait"


def thing_name(key):
    d = I.get(key) or {}
    return str(d.get("name") or key).lower()
''','''def route_of(it):
    """Where the hoard's router will send a thing (a DESTS key)."""
    c = LG.klass(it)
    return c if c in RT else "stores" if c == "product" else "kept"


def sink_of(it):
    """The very sink the router's record will name (`to`), None for what stays in the vault."""
    c = LG.klass(it)
    return LG.product(it)[0] if c == "product" else c if c in RT and c != "bait" else None


def gullet_of(it, astray=False):
    """The throat it goes down, 0..4 (st.rt); 4, back up the chute, for all the vault keeps - and for anything while the
    plaques are swapped."""
    if astray:
        return RT["bait"]
    c = route_of(it)
    return STORE_RT.get(sink_of(it), RT["tools"]) if c == "stores" else RT.get(c, RT["bait"])


def thing_name(key):
    """A thing as one would say it: no remark in brackets, no shop's capitals."""
    s = str((I.get(key) or {}).get("name") or key).split(" (")[0].lower()
    return s[4:] if s.startswith("npc ") else s


def _a(word):
    """A town's word with its article, or without one where it takes none."""
    return word if word in NO_ART else ("an " if word[:1].lower() in "aeiou" else "a ") + word


def said_aloud(tpl, thing, word):
    s = tpl.format(thing=thing, word=word, a_word=_a(word))
    return s[0].upper() + s[1:]
''')
# ---- one rule for who can be asked
R('''def on_her(hive, dev, hoarse, t0, t1):''','''def awake(n, ah):
    """Can she be asked anything at all: conscious, and her body not failing (`ease`)?  A horn learns nothing from a woman
    who does not hear it.  Out of the world (n None) the hive's books have already left the failing out."""
    return not (isinstance(ah, dict) and ah.get("ease")) and not (n is not None and n.body.unconscious)


def asks(dev, n, ah, hoarse, now):
    """Does the horn ask this woman anything now?  The one answer the machine (snap), the panel (vals) and the forecast
    (exposure) all give."""
    return ECO.running(dev) and f_((dev.get("proc") or {}).get("rest_until"), -1e18) <= now and hoarse < HOARSE_CAP and awake(n, ah)


def answers_of(pr):
    """The last answers the panel lists [{n, t, who, k, w (None: she gave it no name), o}], whatever a save holds."""
    a = pr.get("ans")
    return [x for x in a if isinstance(x, dict) and isinstance(x.get("k"), str)] if isinstance(a, list) else []


def _book(eco, key):
    """A table a town of the hive's books, made anew when a save holds something else there."""
    d = eco.get(key)
    if not isinstance(d, dict):
        d = eco[key] = {}
    return d


def _draw(dev, num, salt):
    """The die of the num-th thing named, 0..1: the same near and far, in one step or in many."""
    return (zlib.crc32(("%s|%d%s" % (dev.get("id"), num, salt)).encode()) % 1000) / 1000.0


def on_her(hive, dev, hoarse, t0, t1):''')
R('''        return {"on": True, "it": "", "rt": -1, "q": 0, "salt": 0}''','''        return {"on": True, "it": "", "rt": -1, "q": 0, "salt": 0, "swap": 0, "jam": False}''')
R('''        med["hoarse"] = on_her(hive, dev, h0, now - dtc, now)
        if h0''','''        if awake(n, ah):
            med["hoarse"] = on_her(hive, dev, h0, now - dtc, now)
        else:
            med["hoarse"] = h0
        if h0''')
R('''        ans = pr.get("ans")
        if not ans or not near''','''        ans = answers_of(pr)
        if not ans or ans[-1].get("w") is None or not near''')
R('''        if not isinstance(rt, dict) or real''','''        if not isinstance(rt, dict) or rt.get("cm") in ("panic", "despair") or real''')
R('''            k = a.get("n", 0)
            tpl = _pick(FAREWELL, n.id, k) if k % 5 == 4 else _pick(NAMING, n.id, k)
            s = tpl.format(thing=thing_name(a["k"]), word=str(a["w"]).replace("a ", "", 1) if str(a["w"]).startswith("a ") else a["w"])
            H.s.npcs.say(n, s[0].upper() + s[1:])
''','''            k = int(f_(a.get("n")))
            tpl = _pick(FAREWELL, n.id, k) if k % 5 == 4 else _pick(NAMING, n.id, k)
            H.s.npcs.say(n, said_aloud(tpl, thing_name(a["k"]), str(a["w"])))
''')
R('''    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        CANTOR.note(hive, nid, "best", kind=self.kind, now=now)
''','''    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        """The hive notes this as what she is good for only when it was: more than half of what it asked of her in her
        time here came back, and came back true."""
        g = self._pr(dev).pop("gave", None)
        if isinstance(g, list) and len(g) == 3 and g[0] == nid and f_(g[1]) >= BEST_SHARE * f_(g[2]) and f_(g[1]) >= BEST_MIN:
            CANTOR.note(hive, nid, "best", kind=self.kind, now=now)
''')
R('''SESSION_GH = ROW''','''BEST_SHARE, BEST_MIN = 0.5, 0.5 * LEARN_H   # her "best" kind: this share of the asking answered truly, half an hour's worth at least
SESSION_GH = ROW''')
# ---- work
R('''        if who is None:
            pr.pop("voice", None)
        else:''','''        if who is None or not awake(H.s.npcs.active.get(who["nid"]), who.get("ah")):
            pr.pop("voice", None)                                 # (nobody there, or nobody who hears it: the horn waits)
        else:''')
R('''        ls = eco.setdefault("lexicon_lie", {})
''','''        ls = _book(eco, "lexicon_lie")
''')
R('''            eco.setdefault("lexicon_by", {})[town] = who["nid"]
''','''            _book(eco, "lexicon_by")[town] = who["nid"]
        g = pr.get("gave")
        if not isinstance(g, list) or len(g) != 3 or g[0] != who["nid"]:
            g = [who["nid"], 0.0, 0.0]
        pr["gave"] = [who["nid"], round(f_(g[1]) + gain * (1.0 - lie), 9), round(f_(g[2]) + full, 9)]
''')
R('''        gain *= 1.0 - SILENCE_K * silence
''','''        full, gain = gain, gain * (1.0 - SILENCE_K * silence)
''')
R('''        pr["lie"], pr["town"] = round(lie, 3), town
''','''        pr["lie"], pr["mute"], pr["town"] = round(lie, 3), round(silence, 3), town
''')
R('''        t, acc = a, f_(pr.get("acc"))
''','''        t, acc = a, clamp(f_(pr.get("acc")))
''')
i=s.index('        key, owner = s["k"], s.get("owner")'); j=s.index("    def _first(self",i)
s=s[:i]+'''        """One thing's turn over: her word for it (or none: her silence is the share of things she leaves unnamed, her lies
        the share of the words that are false), and its way down."""
        key, owner = s["k"], s.get("owner")
        town = pr.get("town") or ROAD
        num = int(f_(pr.get("n"))) + 1
        pr["n"] = num
        mute = _draw(dev, num, "|mute") < f_(pr.get("mute"))
        word = None if mute else town_word(town, key, _draw(dev, num, "") < f_(pr.get("lie")), num)
        pr["ans"] = answers_of(pr)[-7:] + [{"n": num, "t": round(t, 3), "who": who["nid"], "k": key, "w": word, "o": owner}]
        astray = int(f_(pr.get("swap"))) > 0
        to = "kept" if astray else route_of(s)
        if astray:                                       # (the plaques lie: it goes back up the chute, sorted as kept)
            pr["swap"] = int(f_(pr["swap"])) - 1
            LG._st(hive)["sorted"] += 1
        else:
            LG.hoard_route(hive, 1, by="lexicon")
        day = int(t // DAY)
        tot = pr.get("tot")
        if not isinstance(tot, dict) or tot.get("day") != day:
            tot = pr["tot"] = {"day": day}
        tot[to] = int(f_(tot.get(to))) + 1
        D = getattr(H, "devices", None)
        if D is not None and near_player(H, dev["a"], 48.0) and every(pr, "log", t, 5.0):
            name = self._first(H, who["nid"])
            if mute:
                D.log(dev, "unnamed", name=name, thing=thing_name(key))
            else:
                say_at(D, dev["id"], name, "lexicon.answer", t)
                D.log(dev, "named", name=name, thing=thing_name(key), word=word)
            D.log(dev, "routed", item=thing_name(key), where=WHERE[to])

'''+s[j:]
R('''        t0 = pr.setdefault("halt_t", round(now - dtc, 1))
''','''        t0 = pr.get("halt_t")
        if isinstance(t0, bool) or not isinstance(t0, (int, float)) or not -1e9 < t0 <= now:       # (none yet, or junk in a save)
            t0 = pr["halt_t"] = round(now - dtc, 1)
''')
R('''            st["rt"] = RT[route_of(s)] if busy''','''            st["rt"] = gullet_of(s, int(f_(pr.get("swap"))) > 0) if busy''')
R('''        st["salt"] = 1 if now''','''        st["swap"] = 1 if int(f_(pr.get("swap"))) > 0 else 0
        st["salt"] = 1 if now''')
R('''        secs = min(GH, P.hor''','''        if not awake(n, n.d.get("ahold") if n is not None else None):
            return {"hoarse": 0.0}
        secs = min(GH, P.hor''')
R('''        return {"ask": 1 if ECO.running(dev) and not self.resting(dev, H.now()) else 0}''','''        return {"ask": 1 if asks(dev, n, ah, f_((n.d.get("med") or {}).get("hoarse")), H.now()) else 0}''')
R('''        eased = bool(((n.d.get("ahold") if n is not None else None) or {}).get("ease"))      # (her body is failing: tick is not run)
        ask = eff * pace(dev) if nid and not rest and not eased and hoarse < HOARSE_CAP else 0.0
''','''        ah = (n.d.get("ahold") if n is not None else None) or {}
        up, eased = awake(n, ah), bool(ah.get("ease"))
        ask = eff * pace(dev) if nid and asks(dev, n, ah, hoarse, now) else 0.0
''')
R('''        nxt = RT[route_of(q[0][1])] if q else -1
        ans = [a for a in (pr.get("ans") or ()) if isinstance(a, dict)]
        fresh = f_(pr.get("rec")) > 0 and now - f_(pr.get("rec_t"), -1e9) <= GH
''','''        astray = int(f_(pr.get("swap"))) > 0
        nxt = gullet_of(q[0][1], astray) if q else -1
        # (salted: the last hour's words, once; there is no other hour to spoil until one has passed)
        fresh = f_(pr.get("rec")) > 0 and now - f_(pr.get("rec_t"), -1e9) <= GH and now - f_(pr.get("salted_t"), -1e9) >= GH
''')
R('''        end = f_(((n.d.get("ahold") if n is not None else None) or {}).get("end_t"), 0.0) if n is not None else 0.0
''','''        end = f_(ah.get("end_t"), 0.0)
''')
R('''"hoarse_rate": 0.0 if eased else HOARSE_H * pace(dev) * eff, "ask": ask, "fresh": fresh, "swap": int(f_(pr.get("swap"))) > 0,''','''"hoarse_rate": HOARSE_H * pace(dev) * eff if up else 0.0, "ask": ask, "fresh": fresh, "swap": astray, "awake": up,''')
R('''self._word(nid, q, ask, rest, hoarse, dev),
''','''self._word(nid, q, ask, rest, hoarse, dev, up, eased),
''')
R('''"word": str(a.get("w")), "of": self._owner(H, a.get("o"))}
                        for a in reversed(ans)],''','''"word": str(a["w"]) if a.get("w") else "nothing", "of": self._owner(H, a.get("o"))}
                        for a in reversed(answers_of(pr)[-8:])],''')
R('''WHERE[route_of(s)]))[:40]}''','''WHERE["kept" if astray else route_of(s)]))[:40]}''')
R('''"n_bait": int(f_(tot.get("bait"))), "all": sum(int(f_(tot.get(k))) for k in ROUTES),''','''"n_bait": int(f_(tot.get("bait"))), "n_stores": int(f_(tot.get("stores"))),
            "n_kept": int(f_(tot.get("kept"))), "all": sum(int(f_(tot.get(k))) for k in DESTS),''')
R('''    def _word(self, nid, q, ask, rest, hoarse, dev):''','''    def _word(self, nid, q, ask, rest, hoarse, dev, up=True, eased=False):''')
R('''        if rest:
            return "The horn is''','''        if eased:
            return "Her body is failing. The horn asks nothing of her."
        if not up:
            return "She hears nothing. The horn waits for her to come round."
        if rest:
            return "The horn is''')
R('''        return "It has set %s before her and wants its name." % _article(thing_name(q[0][1]["k"])) if ask > 0 else "It waits."
''','''        return "It has set the %s before her and wants a word for it." % thing_name(q[0][1]["k"]) if ask > 0 else "It waits."
''')
R('''        return ("%s's" % sm["first"]) if isinstance(sm, dict) and sm.get("first") else "a stranger's"
''','''        return ("%s's" % sm["first"]) if isinstance(sm, dict) and sm.get("first") else "a stranger's"

    def _who(self, H, o):
        """The same, where a name belongs and not a possession."""
        sm = H.s.npcs.index.get(o) if o else None
        return "nobody" if not o else str(sm["first"]) if isinstance(sm, dict) and sm.get("first") else "a stranger"
''')
R('''        if n is None:
            return T.WHY["far"]
''','''        if n is None:
            return T.WHY["far"]
        if n.body.unconscious:
            return NO_SWALLOW
''')
R('''        self._pr(dev)["swap"] = SWAP_N
''','''        self._pr(dev)["swap"] = SWAP_N
        dev.setdefault("st", self.st0(dev))["swap"] = 1
''')
R('''who=self._owner(H, out[0].get("owner")))''','''who=self._who(H, out[0].get("owner")))''')
R('''("bait", "Valuables, back as bait", "fn:n_bait"),
''','''("bait", "Valuables, back as bait", "fn:n_bait"),
                                                         ("stores", "Its own goods, to its stores", "fn:n_stores"),
                                                         ("kept", "Kept in the vault", "fn:n_kept"),
''')
R('''tip="Two words for one thing: one of them is not her town's."''','''tip="Two words for one thing: one of them is not her town's. Nothing: she would not say."''')
R('''                 when=lambda c: T.WHY["empty_place"] if c.empty else None),
            Verb("speak"''','''                 when=lambda c: T.WHY["empty_place"] if c.empty else NO_SWALLOW if c.n is not None and c.n.body.unconscious else None),
            Verb("speak"''')
R('''logs={"named": "{name} named {thing}: '{word}'", ''','''logs={"named": "{name} named {thing}: '{word}'", "unnamed": "{name} gave no name for {thing}", ''')
R('''"taken": "{who} {item} is missing from the tray"''','''"taken": "Missing from the tray: {item} ({who})"''')
i=s.index("\n\ndef _article(s):"); s=s[:i].rstrip()+"\n"
R('''ROAD = "road"''','''NO_SWALLOW = "She cannot swallow. Let her come round first."
ROAD = "road"''')
R('''(cantor.note "lie": her Lexicon fit''','''(cantor.note "lie": her Lexicon fit''')
open(p,'w').write(s)

p='sentient/hollow/kspec/lexicon.py'; s=open(p).read()
R('''    # salt: 1 while a salted record greys the horn
    st={"on": 0, "it": 0, "rt": 0, "q": 0, "salt": 0},''','''    # salt: 1 while a salted record greys the horn; swap: 1 while the plaques hang on each other's throats; jam: the tray is wedged
    st={"on": 0, "it": 0, "rt": 0, "q": 0, "salt": 0, "swap": 0, "jam": 0},''')
open(p,'w').write(s)

p='sentient/hollow/klines/lexicon.py'; s=open(p).read()
R('''A horn of "
           "bone waits before your mouth, a hand's breadth off, and keeps whatever you call the thing, and the streets and shops and "
           "greetings that go with it.''','''An ear of "
           "bone, grown on a long bent horn, stands beside your left cheek and keeps whatever you call the thing, and the streets and "
           "shops and greetings that go with it.''')
R('''When you have named a thing, or not, the tray tips and it slides away into the wall. Some "
           "of''','''When you have named a thing, or not, the tray tips and it slides down one of five throats of black shell. Some "
           "of''')
R('''"Subject {name} took water. Voice improves by a hair."''','''"Subject {name} took water. Entered under upkeep."''')
R('''"One {item} absent from the tray. Owner of record: {who}."''','''"Absent from the tray: {item}. Owner of record: {who}."''')
R('''    ("lexicon", "routed")''','''    ("lexicon", "unnamed"): "Subject {name} gives no name for the {thing}. The horn has waited.",
    ("lexicon", "routed")''')
open(p,'w').write(s)
