"""The Lexicon Well (docs/hollow-kinds/lexicon.md): a lectern-chair under the Vault Hall's chute.  Stolen things come down
onto a tray, one is set before her at a time, and a horn of bone keeps what she calls it.  Then the tray tips and the thing
goes where the hive needs it: food to the gut, tools to the Wrights, medicine to the Arbour, coins to the Masks' purse,
valuables back up as bait.  What it takes of her is her voice (med.hoarse) and three game hours; what it takes of her town
is the way its people talk.

The chain, each link read by the next:
  the hoard (hive["vault_q"]) -> a Drone's load on the tray (proc.load; the `carry` chore) -> one thing at a time before her
  (proc.cur, st.it) -> her word for it (her will: `silence` gives the horn less, `lie` gives it a wrong one) -> the town's
  lexicon (ECO.learn) and the lie share of it (eco["lexicon_lie"][town]) -> a Mask's slips there (slip_factor) -> her name in
  the hive's notes when one slips (noted_slip).

The tray is a VIEW, never a second owner: what lies on it is the head of the hoard's unsorted queue, so a thing is always
in one place, a save keeps it once, and a player's hand takes the very item with its owner's name on it (do_take).

One rule for her body (on_her) serves tick and bg; what the hive gains is made in work(), for a watched woman and an
unwatched one alike."""
import zlib

from ..core import errors
from ..core.rng import clamp
from ..items import items as I
from . import background as BG
from . import cantor as CANTOR
from . import economy as ECO
from . import kindspec as KS
from . import logistics as LG
from . import panel as P
from . import panel_math as PM
from . import panel_text as T
from .dev_basic import from_spec
from .dev_cradle import every, f_, has_caste, med_of, near_player, shown, sm_med, unseen
from .devices import DIRS, Kind, hive_hand, register, say_at, yaw_of
from .kspec.lexicon import ROW
from .panel import Alarm, ArgSpec, Cos, Dial, Lock, Verb
from .panel import Wd as W

GH, DAY = ECO.GAME_HOUR, ECO.GAME_DAY
LEARN_H = ROW["makes"]["lexicon"]          # her town's lexicon a game hour of true, willing answers
HOARSE_H, HOARSE_CAP = ROW["med"]["hoarse"]["in"], ROW["med"]["hoarse"]["cap"]
THINGS_H = LG.ROUTE_LEXICON                # things named and sent on a game hour, at the hive's pace
DECAY_D = 0.05                             # what a town's lexicon loses a game day (people's talk moves on)
SILENCE_K, LIE_K, SLIP_K = 0.7, 0.6, 0.6   # the row's `reads`; a Mask's slips x (1 - 0.6 lexicon)
BG_LIE, BG_SILENCE = ROW["mind"]["bg"]["lie"], ROW["mind"]["bg"]["silence"]
LOAD = 12                                  # things in a Drone's load (the tray shows at most Q_SHOW)
Q_SHOW, Q_LOW = 9, 2
REST_GH = 1.0                              # a rested voice: the horn asks nothing for a game hour
SALT_S = 60.0                              # the horn stays grey this long after its record was salted
SWAP_N = 12                                # things sent astray by swapped plaques
TIP_AT = 0.8                               # the tray starts to tip at this share of a thing's turn
SAY_S, SAY_REAL = 24.0, 9.0                # clock and real seconds between two names said aloud
BEST_SHARE, BEST_MIN = 0.5, 0.5 * LEARN_H   # her "best" kind: this share of the asking answered truly, half an hour's worth at least
SESSION_GH = ROW["session"]["cap_h"]
CATCH_S, CATCH_FOR = 55.0, 9.0             # a voice in use cracks: every so often, for a few seconds
UNSEEN_H = {c["job"]: c["unseen_h"] for c in ROW["chores"]}
SEAT_Y, SEAT_FWD = 0.56, 0.28              # her seat over the anchor cell's floor, and before its middle
NO_SWALLOW = "She cannot swallow. Let her come round first."
ROAD = "road"                              # the talk of no town: a woman who has none

ROUTES = ("food", "tools", "medicine", "money", "bait")
RT = {k: i for i, k in enumerate(ROUTES)}
DESTS = ROUTES + ("stores", "kept")        # ... and the hive's own goods, to their stocks; and what it has no use for yet
WHERE = {"food": "gut", "tools": "Wrights' studio", "medicine": "Mending Arbour", "money": "Masks' purse",
         "bait": "vault, as bait", "stores": "hive's stores", "kept": "vault, to be kept"}
# the throat one of the hive's own goods goes down on its way to its stock: the one its kind of thing takes (else the Wrights')
STORE_RT = {"gel": 0, "salt": 0, "haem": 2, "clotsilk": 2, "ichor": 2, "serum": 2}

# What a town calls things: every town keeps one word of each row for its own (town_word), so the same thing named twice in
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
            "Mill Lane, then the pump, then left at the dyer's.", "Nobody says the high street. They say up top.")


# ------------------------------------------------------------------------------------------------- the tray, read off the hoard
def _sorted(hive):
    lg = (hive.get("eco") or {}).get("logi")
    return max(0, int(f_(lg.get("sorted")))) if isinstance(lg, dict) else 0


def waiting(hive, n=Q_SHOW):
    """The hoard's oldest unsorted stacks, at most n: [(index in the hoard, the item dict)]."""
    q = hive.get("vault_q")
    if not isinstance(q, list):
        return []
    out = []
    for i in range(_sorted(hive), len(q)):
        s = q[i]
        if isinstance(s, dict) and isinstance(s.get("k"), str):
            out.append((i, s))
            if len(out) >= n:
                break
    return out


def route_of(it):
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


def _pick(seq, *of):
    return seq[zlib.crc32("|".join(str(x) for x in of).encode()) % len(seq)]


def town_word(town, key, lie=False, salt=0):
    """What `town` calls the thing `key`; with lie, a word of the same sort that is NOT the town's."""
    d = I.get(key) or {}
    tags = d.get("tags") or ()
    pool = next((ws for t, ws in WORDS if t in tags), None) or CAT_WORDS.get(d.get("cat")) or CAT_WORDS[None]
    true = _pick(pool, town, key)
    if not lie:
        return true
    return _pick([w for w in pool if w != true], town, key, salt)


# ------------------------------------------------------------------------------------- what the rest of the hive may ask here
def lie_share(hive, town):
    """How much of the hive's lexicon of `town` is false, 0..1 (eco["lexicon_lie"])."""
    d = (hive.get("eco") or {}).get("lexicon_lie")
    return clamp(f_(d.get(str(town)))) if isinstance(d, dict) else 0.0


def slip_factor(hive, town):
    """A Mask's slips in `town`: x (1 - 0.6 lexicon) for what the hive learned, x (1 + 0.6 lie) for what it learned wrong."""
    return (1.0 - SLIP_K * ECO.study(hive, "lexicon", str(town))) * (1.0 + LIE_K * lie_share(hive, town))


def noted_slip(hive, town, now=None):
    """A Mask slipped in `town`: the hive remembers whose answers it had learned from (cantor.note "lie": her Lexicon fit
    falls, never a harsher answer).  Returns her id, or None when nobody of late lied to it about that town."""
    by = (hive.get("eco") or {}).get("lexicon_by")
    nid = by.get(str(town)) if isinstance(by, dict) else None
    if not nid or lie_share(hive, town) < 0.05:
        return None
    CANTOR.note(hive, nid, "lie", now=now)
    return nid


# ------------------------------------------------------------------------------------------------------------- the one rule
def effort(hive, dev):
    """The share of its full pace the Well worked this turn, 0..1 (its power); 0 stopped, wedged or broken."""
    if not ECO.running(dev):
        return 0.0
    return min(1.0, ECO.rate(hive, dev) / max(0.6, f_(dev.get("mx"), 1.0)))


def asked(dev, t0, t1):
    """The game hours between clock times t0 and t1 in which the horn asked anything: none while her voice is rested."""
    t0, t1 = f_(t0), f_(t1)
    r1 = f_((dev.get("proc") or {}).get("rest_until"), -1e18)
    r0 = r1 - REST_GH * GH
    off = max(0.0, min(t1, r1) - max(t0, r0))
    return max(0.0, t1 - t0 - off) / GH


def pace(dev):
    return clamp(f_(P.dial(dev, "pace"), 1.0), 0.0, 1.0)


def awake(n, ah):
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


def _heal(pr, now):
    """Junk a save may hold that would never end by itself: a moment that has not come yet, a count beyond what is ever set."""
    for k, ahead in (("rest_until", REST_GH * GH), ("load_t", 0.0), ("rec_t", 0.0), ("salted_t", 0.0), ("hush_t", 0.0), ("halt_t", 0.0)):
        if k in pr and not f_(pr[k], 1e18) <= now + ahead + 1.0:
            del pr[k]
    for k, most in (("load", LOAD), ("swap", SWAP_N)):
        if k in pr and not 0 <= f_(pr[k], -1.0) <= most:
            pr[k] = 0


def _draw(dev, num, salt):
    """The die of the num-th thing named, 0..1: the same near and far, in one step or in many."""
    return (zlib.crc32(("%s|%d%s" % (dev.get("id"), num, salt)).encode()) % 1000) / 1000.0


def on_her(hive, dev, hoarse, t0, t1):
    """Her hoarseness at t1, `hoarse` at t0: the horn costs her the same whether she answers it or holds out against it (it
    is the asking that dries a throat), less at a slower pace, nothing at rest, and it stops at HOARSE_CAP."""
    if hoarse >= HOARSE_CAP:
        return hoarse
    return min(HOARSE_CAP, hoarse + HOARSE_H * pace(dev) * effort(hive, dev) * asked(dev, t0, t1))


@register
@from_spec
class Lexicon(Kind):
    kind = "lexicon"

    # ------------------------------------------------------------------------------------------------------- its state
    def body_at(self, dev, slot, n=None):
        """Seated over the anchor's chair block, forward enough that her feet hang clear of it: the same two numbers as
        pose_lexicon.js SEAT_Y, SEAT_Z and the browser's `seats`."""
        a, f = dev["a"], int(dev.get("f", 0)) & 3
        dx, dz = DIRS[f]
        return [a[0] + 0.5 + dx * SEAT_FWD, a[1] + SEAT_Y, a[2] + 0.5 + dz * SEAT_FWD], yaw_of(f)

    def st0(self, dev):
        return {"on": True, "it": "", "rt": -1, "q": 0, "salt": 0, "swap": 0, "jam": False}

    def _pr(self, dev):
        pr = dev.get("proc")
        if not isinstance(pr, dict):
            pr = dev["proc"] = {}
        return pr

    def _town(self, H, nid, n=None):
        if n is not None:
            t = n.d.get("town")
        else:
            t = (H.s.npcs.index.get(nid) or {}).get("town")
        return str(t) if t else ROAD

    def _will(self, ah):
        """(silence, lie): what she keeps from the horn now, 0..1 each (out of the world the row's constants)."""
        if not isinstance(ah, dict):
            return BG_SILENCE, BG_LIE
        return clamp(f_(ah.get("silence"))), clamp(f_(ah.get("lie")))

    # -------------------------------------------------------------------------------------------------------- her body
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        med_of(n).setdefault("hoarse", 0.0)
        ah["seq"] = -1

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        ev = []
        med, pr = med_of(n), self._pr(dev)
        h0 = f_(med.get("hoarse"))
        if awake(n, ah):
            med["hoarse"] = on_her(hive, dev, h0, now - dtc, now)
        else:
            med["hoarse"] = h0
        if h0 < HOARSE_CAP <= med["hoarse"]:
            ev.append("spent")
        for k in ("hush", "salted"):                     # (what a hand from outside did: once, and she notices)
            t = f_(pr.get(k + "_t"), -1e9)
            if t > f_(ah.get("t"), now) and f_(ah.get(k + "_t"), -1e9) < t:
                ah[k + "_t"] = t
                ev.append(k)
        cur = pr.get("cur")
        if isinstance(cur, dict) and cur.get("n") != ah.get("seq"):
            ah["seq"] = cur.get("n")
            w = self._hers(H, n, cur)
            if w == "own" and every(ah, "own", now, 60.0):
                ev.append("own")
            elif w == "known" and every(ah, "known", now, 45.0):
                ev.append("known")
            elif w is None and every(ah, "item", now, 90.0):
                ev.append("item")
        if not ev:
            self._speak(H, hive, dev, n, ah, pr, now)
        return ev

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        return []                                        # (her body is failing: the horn asks nothing of it)

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med = sm_med(sm)
        med["hoarse"] = on_her(hive, dev, f_(med.get("hoarse")), now - dtc, now)

    def _hers(self, H, n, cur):
        """Whose is the thing on the tray to her: "own", "known" (someone she loves, or kin), or None."""
        o = cur.get("o")
        if not o:
            return None
        if o == n.id:
            return "own"
        r = (getattr(n.mind, "rel", None) or {}).get(o)
        if isinstance(r, dict) and (r.get("kin") or f_(r.get("like")) > 0.25):
            return "known"
        return None

    def _speak(self, H, hive, dev, n, ah, pr, now):
        """The word the horn draws out of her, aloud, now and then (one voice: her mind keeps still for it)."""
        ans = answers_of(pr)
        if not ans or ans[-1].get("w") is None or not near_player(H, n.pos, 48.0) or n.body.unconscious or f_(ah.get("silence")) > 0.5:
            return
        a = ans[-1]
        if a.get("n") == ah.get("said") or a.get("who") != n.id or now - f_(a.get("t")) > 8.0:
            return
        rt = getattr(n, "ahold_rt", None)
        real = H.s.tick_n * 0.05
        if not isinstance(rt, dict) or rt.get("cm") in ("panic", "despair") or real - f_(rt.get("lex_say"), -1e9) < SAY_REAL or not every(ah, "say", now, SAY_S):
            return
        rt["lex_say"] = real
        ah["said"] = a.get("n")
        try:
            k = int(f_(a.get("n")))
            tpl = _pick(FAREWELL, n.id, k) if k % 5 == 4 else _pick(NAMING, n.id, k)
            H.s.npcs.say(n, said_aloud(tpl, thing_name(a["k"]), str(a["w"])))
            from . import captive_mind as CM
            CM.spoke(H, n, now)
        except Exception:
            errors.report("the Lexicon Well: a word said aloud", who=n.id)

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        """The hive notes this as what she is good for only when it was: more than half of what it asked of her in her
        time here came back, and came back true."""
        g = self._pr(dev).pop("gave", None)
        if not isinstance(g, list) or len(g) != 4 or g[0] != nid or f_(g[1]) <= 0:
            return
        asked, true = f_(g[1]), f_(g[2]) * (1.0 - clamp(f_(g[3]) / f_(g[1])))
        if true >= BEST_SHARE * asked and true >= BEST_MIN:
            CANTOR.note(hive, nid, "best", kind=self.kind, now=now)

    def session_s(self, H, hive, dev, slot, med):
        return SESSION_GH * GH

    # ------------------------------------------------------------------------------------------- the device, once a turn
    def work(self, H, hive, dev, dtc, now):
        """One turn, however long: what happens in it happens at its own clock time (a load set down, a thing named, the hour's
        rest over, her voice gone), so a day in one step is the day of 1200 steps."""
        st, pr = dev.setdefault("st", self.st0(dev)), self._pr(dev)
        if not ECO.is_v2(hive):
            return False
        t0, busy = now - dtc, False
        _heal(pr, now)
        self._mend(H, hive, dev, pr, dtc, now)
        low = f_(pr.get("load")) < Q_LOW + 2.0 + 1.4 * THINGS_H * dtc / GH           # (it can run low within this turn)
        drones = low and unseen(H, dev) and ECO.running(dev) and has_caste(H, hive, "drone")
        occ = BG.occ_of(H, dev)
        who = next((o for o in occ.get(dev["id"]) or () if o.get("nid")), None)
        if who is None or not awake(H.s.npcs.active.get(who["nid"]), who.get("ah")):
            pr.pop("voice", None)                                 # (nobody there, or nobody who hears it: the horn waits)
        else:
            full = ECO.made(H, hive, dev, "lexicon", 1.0, occ=occ) * pace(dev)       # (at this turn's power, an hour's worth)
            if full <= 0:
                pr.pop("voice", None)
            for a, b in self._spans(H, hive, dev, pr, who, t0, now) if full > 0 else ():
                if b > a:
                    busy = True
                    self._learn(H, hive, dev, pr, who, full * (b - a) / GH, b, b - a)
                    self._turn(H, hive, dev, pr, who, full / LEARN_H * THINGS_H / GH, a, b, drones)
        if drones:
            self._lay(hive, pr, t0, now)
        self._fade(hive, dev, dtc)
        want = pr.get("want")
        self._show(hive, dev, st, pr, busy, now)
        return shown(dev, ROW["st"]) or pr["want"] != want         # (a bare tray is news to the Drones, at once)

    def _spans(self, H, hive, dev, pr, who, t0, now):
        """The clock times within [t0, now] in which the horn asks her: from her coming to her session's end, not while her
        voice is rested, and only until it is worn through (her hoarseness followed here from the turn's start, whichever
        of bg and work runs first)."""
        end = P.end_of(H.s.npcs.active.get(who["nid"]), H.s.npcs.index.get(who["nid"]))
        if end is not None:
            t0, now = max(t0, min(now, end - SESSION_GH * GH)), min(now, end)
        had = f_((who.get("med") or {}).get("hoarse"))
        v = pr.get("voice")
        v0 = f_(v[1]) if isinstance(v, list) and len(v) == 2 and v[0] == who["nid"] else had
        r1 = f_(pr.get("rest_until"), -1e18)
        r0 = r1 - REST_GH * GH
        cuts = [(t0, now)] if r1 <= t0 or r0 >= now else [(t0, max(t0, r0)), (min(now, r1), now)]
        wear = HOARSE_H * pace(dev) * effort(hive, dev) / GH
        out, v1 = [], v0
        for a, b in cuts:
            if b <= a or v1 >= HOARSE_CAP:
                continue
            if wear > 0:
                b = min(b, a + (HOARSE_CAP - v1) / wear)
                v1 = min(HOARSE_CAP, v1 + wear * (b - a))
            out.append((a, b))
        if abs(had - v1) > 0.02 and abs(had - v0) > 0.02:       # (something else moved it: her body is the truth)
            v1 = had
        pr["voice"] = [who["nid"], round(v1, 9)]
        return out

    def _fade(self, hive, dev, dtc):
        """Talk moves on: every town's lexicon loses DECAY_D a game day, once for the hive (its first Well keeps the
        clock)."""
        first = next((d.get("id") for d in (hive.get("devices") or {}).values() if d.get("kind") == self.kind), None)
        if first != dev.get("id"):
            return
        for town in list(hive["eco"]["study"].get("lexicon") or ()):
            ECO.learn(hive, "lexicon", -DECAY_D * dtc / DAY, sub=town)

    def _learn(self, H, hive, dev, pr, who, gain, now, secs):
        """What the horn keeps of her answers: the town's lexicon up by what she did not hold back, and the lie share of
        it moved toward hers by as much as is new.  Talk that is being talked does not fade meanwhile (_fade)."""
        silence, lie = self._will(who.get("ah"))
        town = self._town(H, who["nid"], H.s.npcs.active.get(who["nid"]))
        full, gain = gain, gain * (1.0 - SILENCE_K * silence)
        had = ECO.study(hive, "lexicon", town)
        ECO.learn(hive, "lexicon", gain + DECAY_D * secs / DAY, sub=town)
        eco = hive["eco"]
        ls = _book(eco, "lexicon_lie")
        ls[town] = round(clamp((f_(ls.get(town)) * had + lie * gain) / max(1e-9, had + gain)), 9)
        if lie >= 0.05:
            _book(eco, "lexicon_by")[town] = who["nid"]
        g = pr.get("gave")
        if not isinstance(g, list) or len(g) != 4 or g[0] != who["nid"]:
            g = [who["nid"], 0.0, 0.0, 0.0]                        # (her time here: asked of her, given, and of the asking lied to)
        pr["gave"] = [who["nid"]] + [round(f_(g[i + 1]) + x, 9) for i, x in enumerate((full, gain, full * lie))]
        if now - f_(pr.get("rec_t"), -1e9) > GH:
            pr["rec"] = 0.0
        pr["rec"] = round(f_(pr.get("rec")) + gain, 9)
        pr["rec_t"] = round(now, 3)
        pr["lie"], pr["mute"], pr["town"] = round(lie, 3), round(silence, 3), town

    def _turn(self, H, hive, dev, pr, who, rate, a, b, drones):
        """The things named between clock times a and b at `rate` a second: each is before her for its whole turn (pr.acc, its
        share done), gets her word, and is sent on its way.  A bare tray stops it until the next load."""
        t, acc = a, clamp(f_(pr.get("acc")))
        for _ in range(1000):
            if drones:
                self._lay(hive, pr, t, t)
            if f_(pr.get("load")) < 1 or not waiting(hive, 1):
                due = f_(pr.get("load_t"), -1e9) + UNSEEN_H["carry"] * GH
                if not drones or not t < due <= b or not waiting(hive, 1):
                    break
                t = due
                continue
            done = t + (1.0 - acc) / rate
            if done > b + 1e-6:
                acc += (b - t) * rate
                break
            t, acc = done, 0.0
            pr["load"] = int(f_(pr.get("load"))) - 1
            self._send(H, hive, dev, pr, who, waiting(hive, 1)[0][1], t)
        pr["acc"] = round(clamp(acc), 9)

    def _send(self, H, hive, dev, pr, who, s, t):
        """One thing's turn over: her word for it (or none: her silence is the share of things she leaves unnamed, her lies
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

    def _first(self, H, nid):
        return str((H.s.npcs.index.get(nid) or {}).get("first") or H.name_of(nid) or "someone").split()[0]

    def _lay(self, hive, pr, t0, now):
        """Out of sight a Drone sets a load down once a game hour, as its `carry` chore's unseen hour says, on a tray running
        low (watched, the Drones do it themselves: carry)."""
        due = max(t0, f_(pr.get("load_t"), -1e9) + UNSEEN_H["carry"] * GH)
        if f_(pr.get("load")) < Q_LOW and due <= now and waiting(hive, 1):
            self._load(pr, due)

    def _load(self, pr, now):
        pr["load"] = LOAD
        pr["load_t"] = round(now, 6)

    def _mend(self, H, hive, dev, pr, dtc, now):
        """The unseen Wright: a stopped Well restarted, a wedged tray freed, when nobody is near to see who does it."""
        if ECO.running(dev) or dev.get("broken"):
            pr.pop("halt_t", None)
            return
        t0 = pr.get("halt_t")
        if isinstance(t0, bool) or not isinstance(t0, (int, float)):
            t0 = pr["halt_t"] = round(now - dtc, 1)
        jam = bool(dev.get("jam"))
        if now - t0 >= UNSEEN_H["unjam" if jam else "restart"] * GH and unseen(H, dev) and has_caste(H, hive, "wright"):
            (self.unjam if jam else self.restart)(H, hive, dev, "hive", push=False)

    def _show(self, hive, dev, st, pr, busy, now):
        q = waiting(hive)
        left = min(int(f_(pr.get("load"))), Q_SHOW)
        q = q[:left]
        st["q"] = len(q)
        pr["want"] = len(q) < Q_LOW and bool(waiting(hive, Q_LOW + 1)[len(q):])
        if q:
            s = q[0][1]
            cur = pr.get("cur")
            nx = int(f_(pr.get("n")))
            if not isinstance(cur, dict) or cur.get("k") != s["k"] or cur.get("o") != s.get("owner") or cur.get("n") != nx:
                pr["cur"] = {"k": s["k"], "o": s.get("owner"), "n": nx}
            st["it"] = s["k"]
            st["rt"] = gullet_of(s, int(f_(pr.get("swap"))) > 0) if busy and f_(pr.get("acc")) >= TIP_AT else -1
        else:
            pr.pop("cur", None)
            st["it"], st["rt"] = "", -1
        st["swap"] = 1 if int(f_(pr.get("swap"))) > 0 else 0
        st["salt"] = 1 if now - f_(pr.get("salted_t"), -1e9) < SALT_S else 0

    # ------------------------------------------------------------------------------------------------- the hive's own hands
    def carry(self, H, hive, dev, by=None):
        """The `carry` chore: a Drone lays a load from the vaults on the tray (or finds them bare by now: the errand is over)."""
        pr = self._pr(dev)
        if not hive_hand(H, hive, by) or dev.get("broken") or f_(pr.get("load")) >= Q_LOW:
            return False
        if waiting(hive, 1):
            self._load(pr, H.now())
        self._show(hive, dev, dev.setdefault("st", self.st0(dev)), pr, False, H.now())
        H.devices.touch(dev, now=True)
        return True

    def restart(self, H, hive, dev, by=None, push=True):
        return self._again(H, hive, dev, by, push)

    def unjam(self, H, hive, dev, by=None, push=True):
        return self._again(H, hive, dev, by, push)

    def _again(self, H, hive, dev, by, push):
        try:
            if not hive_hand(H, hive, by) or dev.get("broken") or ECO.running(dev):
                return False
            ECO.resume(dev, by, hive=hive)
            self._pr(dev).pop("halt_t", None)
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("a Hollow device: starting the Lexicon Well again", who=(dev or {}).get("id"))
            return False

    # ---------------------------------------------------------------------------------------------------- the panel's hooks
    def resting(self, dev, now):
        return f_((dev.get("proc") or {}).get("rest_until"), -1e18) > now

    def exposure(self, H, hive, dev, slot, n, sm):
        """The hoarseness of the next game hour, or up to her exit if that is sooner: on_her itself, so the panel cannot
        promise otherwise."""
        now = H.now()
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        h0 = f_(med.get("hoarse"))
        if not awake(n, n.d.get("ahold") if n is not None else None):
            return {"hoarse": 0.0}
        secs = min(GH, P.horizon_s(H, hive, dev, slot, self, n, sm))
        return {"hoarse": max(0.0, on_her(hive, dev, h0, now, now + secs) - h0)}

    def lamp(self, H, hive, dev):
        if any(dev.get("occ") or ()) and self.resting(dev, H.now()) and ECO.running(dev):
            return "resting"
        return None

    def snap(self, H, dev, slot, n, ah):
        return {"ask": 1 if asks(dev, n, ah, f_((n.d.get("med") or {}).get("hoarse")), H.now()) else 0}

    def vals(self, H, hive, dev, slot, n, sm):
        st, pr, now = dev.get("st") or {}, dev.get("proc") or {}, H.now()
        nid = (dev.get("occ") or [None])[0]
        med = ((n.d.get("med") if n is not None else (sm or {}).get("med")) or {}) if nid else {}
        hoarse, eco = f_(med.get("hoarse")), hive.get("eco") or {}
        lex = (eco.get("study") or {}).get("lexicon") or {}
        town = self._town(H, nid, n) if nid else None
        known = f_(lex.get(town)) if town else max([f_(v) for v in lex.values()] or [0.0])
        eff, rest = effort(hive, dev), self.resting(dev, now)
        ah = (n.d.get("ahold") if n is not None else None) or {}
        up, eased = awake(n, ah), bool(ah.get("ease"))
        ask = eff * pace(dev) if nid and asks(dev, n, ah, hoarse, now) else 0.0
        q = waiting(hive, Q_SHOW)[:int(f_(st.get("q")))]
        tot = pr.get("tot") if isinstance(pr.get("tot"), dict) and pr["tot"].get("day") == int(now // DAY) else {}
        rt = int(f_(st.get("rt"), -1))
        astray = int(f_(pr.get("swap"))) > 0
        nxt = gullet_of(q[0][1], astray) if q else -1
        # (salted: the last hour's words, once; there is no other hour to spoil until one has passed)
        fresh = f_(pr.get("rec")) > 0 and now - f_(pr.get("rec_t"), -1e9) <= GH and now - f_(pr.get("salted_t"), -1e9) >= GH
        end = f_(ah.get("end_t"), 0.0)
        moving = 1.0 if ask > 0 and q else 0.0
        hopes = hoarse
        row = []
        for h in range(0, 4):
            row.append([h, round(min(HOARSE_CAP, hopes + HOARSE_H * ask * h), 3)])
        return {
            "learned": known, "halted": not ECO.running(dev), "jam": bool(dev.get("jam")), "rest": rest,
            "hoarse_rate": HOARSE_H * pace(dev) * eff if up else 0.0, "ask": ask, "fresh": fresh, "swap": astray, "awake": up,
            "salted": bool(st.get("salt")), "qn": len(q),
            "town": self._town_name(H, town) if town else T.TEXT["dash"],
            "asks": "%d an hour" % round(ask * THINGS_H) if ask > 0 else "nothing",
            "left": T.held_words(max(0.0, end - now)) if end > now else T.TEXT["dash"],
            "word": self._word(nid, q, ask, rest, hoarse, dev, up, eased),
            "breath": {"hz": round(0.22 + 0.2 * ask, 3), "amp": round(0.15 + 0.6 * ask, 2) if nid else 0.0, "ph0": 0.0},
            "answers": [{"thing": thing_name(a.get("k")), "word": str(a["w"]) if a.get("w") else "nothing", "of": self._owner(H, a.get("o"))}
                        for a in reversed(answers_of(pr)[-8:])],
            "queue": [{"i": i, "k": s["k"], "n": int(f_(s.get("n"), 1)),
                       "label": ("%s, %s: %s" % (thing_name(s["k"]), self._owner(H, s.get("owner")),
                                                 WHERE["kept" if astray else route_of(s)]))[:40]} for i, (_x, s) in enumerate(q)],
            "n_food": int(f_(tot.get("food"))), "n_tools": int(f_(tot.get("tools"))), "n_medicine": int(f_(tot.get("medicine"))),
            "n_money": int(f_(tot.get("money"))), "n_bait": int(f_(tot.get("bait"))), "n_stores": int(f_(tot.get("stores"))),
            "n_kept": int(f_(tot.get("kept"))), "all": sum(int(f_(tot.get(k))) for k in DESTS),
            "mouths": {"angle": round(max(0, nxt) / 5.0, 2), "cells": [1 if i == (rt if rt >= 0 else nxt) else 0 for i in range(5)]},
            "things": [1.0 if i < len(q) else 0.0 for i in range(Q_SHOW)],
            "way": {"e": dict({"chute": 1.0 if q else 0.0, "ask": round(ask, 2)}, **{
                        "r%d" % i: moving if i == nxt else 0.0 for i in range(5)}),
                    "n": {"tray": 1 if not q else 0, "horn": 1 if ask <= 0 else 0}},
            "hall": {"tok": [{"id": "load", "e": "e%d" % max(0, nxt), "t": round(f_(pr.get("acc")) % 1.0, 2), "tone": 0,
                              "label": thing_name(q[0][1]["k"])}] if q else [], "e": {}},
            "towns": [{"town": self._town_name(H, t), "lv": "%d%%" % round(100 * f_(v))}
                      for t, v in sorted(lex.items(), key=lambda kv: -f_(kv[1]))[:6]],
            "ahead": {"pts": row, "now": 0},
            "horn": "wedged" if dev.get("jam") else "still" if not ECO.running(dev) else "salted" if st.get("salt")
                    else "rest" if rest else "listening" if ask > 0 else "waiting",
        }

    def _word(self, nid, q, ask, rest, hoarse, dev, up=True, eased=False):
        if not nid:
            return "Nobody sits at the lectern."
        if not ECO.running(dev):
            return "The horn asks nothing. It has been stopped."
        if eased:
            return "Her body is failing. The horn asks nothing of her."
        if not up:
            return "She hears nothing. The horn waits for her to come round."
        if rest:
            return "The horn is turned away. Her voice rests."
        if hoarse >= HOARSE_CAP:
            return "Her voice is worn through. The horn lets her be."
        if not q:
            return "The tray is bare. The horn asks her the way to the mill."
        return "It has set the %s before her and wants a word for it." % thing_name(q[0][1]["k"]) if ask > 0 else "It waits."

    def _owner(self, H, o):
        if not o:
            return "nobody's"
        sm = H.s.npcs.index.get(o)
        return ("%s's" % sm["first"]) if isinstance(sm, dict) and sm.get("first") else "a stranger's"

    def _who(self, H, o):
        """The same, where a name belongs and not a possession."""
        sm = H.s.npcs.index.get(o) if o else None
        return "nobody" if not o else str(sm["first"]) if isinstance(sm, dict) and sm.get("first") else "a stranger"

    def _town_name(self, H, town):
        if not town or town == ROAD:
            return "the road"
        t = H.town(town)
        return str(t.get("name") or town) if isinstance(t, dict) else str(town)

    # ---------------------------------------------------------------------------------------------------- the player's hand
    def do_rest(self, H, hive, dev, slot, arg, by, conn):
        pr, now = self._pr(dev), H.now()
        pr["rest_until"] = round(now + REST_GH * GH, 1)
        pr["hush_t"] = round(now, 1)
        H.devices.log(dev, "hushed", name=self._first(H, dev["occ"][0]))

    def do_water(self, H, hive, dev, slot, arg, by, conn):
        n = H.s.npcs.active.get(dev["occ"][0])
        if n is None:
            return T.WHY["far"]
        if n.body.unconscious:
            return NO_SWALLOW
        n.body.thirst = max(0.0, f_(n.body.thirst) - 0.3)
        H.devices.log(dev, "watered", name=self._first(H, n.id))

    def do_salt(self, H, hive, dev, slot, arg, by, conn):
        pr, now = self._pr(dev), H.now()
        pr["rec"] = 0.0
        pr["salted_t"] = round(now, 1)
        dev.setdefault("st", self.st0(dev))["salt"] = 1
        H.devices.log(dev, "salted", 1)

    def do_swap(self, H, hive, dev, slot, arg, by, conn):
        self._pr(dev)["swap"] = SWAP_N
        dev.setdefault("st", self.st0(dev))["swap"] = 1
        return P.Done("The plaques change places. The next %d things go back up the chute." % SWAP_N)

    def do_plug(self, H, hive, dev, slot, arg, by, conn):
        H.devices.log(dev, "plugged", 1)

    def do_wedge(self, H, hive, dev, slot, arg, by, conn):
        H.devices.log(dev, "wedged", 1)

    def do_take(self, H, hive, dev, slot, arg, by, conn):
        """The very thing, by identity: out of the hoard, through the economy's own door (its tag, integration 3.6), into the
        pack with its owner's name still on it."""
        q = waiting(hive, Q_SHOW)[:int(f_((dev.get("st") or {}).get("q")))]
        i = int(f_(arg, -1))
        if not 0 <= i < len(q):
            return "The tray is empty."
        s, pr, out = q[i][1], self._pr(dev), []
        LG._hoard_pop(hive, lambda x, _i: x is s, int(f_(s.get("n"), 1)), out)
        if not out:
            return "The tray is empty."
        pr["item"] = out[0]
        r = ECO.take_loot(H, hive, dev, "take:hoard", by)
        pr["load"] = max(0, int(f_(pr.get("load"))) - 1)
        self._show(hive, dev, dev["st"], pr, False, H.now())
        H.devices.log(dev, "taken", item=thing_name(out[0]["k"]), who=self._who(H, out[0].get("owner")))
        return P.Done(items=r["items"])

    # ----------------------------------------------------------------------------------------------------------- her mind
    def scores(self, c, d, cm, now):
        """Answering is what fear and plain good manners do; the clever and the kind lie (it saves people), the stubborn say
        nothing, and a worn voice ends all three."""
        worn = c["hoarse"] / HOARSE_CAP
        catch = 1.4 - d["resist"] if c["held_d"] % CATCH_S > CATCH_S - CATCH_FOR else 0.0      # (it cracks: first after an hour of asking)
        free = c.get("nres", 0.0)
        return {"answer": 0.62 + 0.3 * c["F"] + 0.2 * c["shy"] + 0.15 * c["disciplined"] - 0.2 * c["Ag"] - 0.2 * c["stub"],
                "lie": 0.6 * d["resist"] + 0.3 * c["intellectual"] + 0.2 * c["kind"] + 0.15 * free - 0.25 * c["F"] - 0.1 * worn,
                "silence": 0.55 * d["resist"] + 0.3 * c["stub"] + 0.15 * c["Ag"] - 0.1 * c["outgoing"] + 0.1 * worn,
                "hoarse": 1.1 * worn + 0.3 * c["tired"] - 0.35 + catch}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        w = n.d.get("hollow_where")
        if c["hoarse"] > 0.2:
            n.mind.approach("discomfort", 0.15 + 0.6 * c["hoarse"], 0.04, None, "my throat is raw from naming things", w, now)
        if rt.get("cm") == "answer" and c["held_d"] > 60.0:
            n.mind.approach("guilt", 0.3, 0.008, None, "I am teaching it to talk like my neighbours", w, now)
        elif rt.get("cm") == "lie":
            n.mind.approach("pride", 0.25, 0.01, None, "it believed me", w, now)

    def body_text(self, n, now):
        h = f_((n.d.get("med") or {}).get("hoarse"))
        if h > 0.4:
            return "Your voice is nearly gone; every word comes out as gravel."
        return "Your throat is dry and sore from talking." if h > 0.15 else "Your wrists rest in two soft cuffs; nothing hurts."

    # ================================================================================================== the panel's table
    controls = P.Controls(
        head=[W.gauge("learned", "Learned", src="fn:learned", lo=0, hi=1, dec=2,
                      marks=[(0.3, "passes for a pedlar", 0), (0.7, "passes for a neighbour", 1)], bands=[(0.7, 1.0, 1)],
                      tip="How much of her town's talk the hive has: a Mask slips there the less for it.")],
        tabs={
            "held": [
                W.section("voice", "Her voice", [
                    W.meter("hoarse", "Hoarseness", src="med.hoarse", lo=0, hi=1, marks=[(HOARSE_CAP, "the horn lets her be", 2)],
                            tip="Every hour of asking costs her voice; it mends in days."),
                    W.wave("breath", "Breath in the horn", src="fn:breath", shape="breath", scope="device"),
                    W.curve("ahead", "Her voice, three hours on", src="fn:ahead", xhi=3, yhi=0.7, xunit="h",
                            marks=[(HOARSE_CAP, "the horn lets her be", 2)], scope="device")]),
                W.note("word", "What it wants of her", src="fn:word", scope="device"),
                W.readout("ask", "The asking", rows=[("town", "Whose talk it learns", "fn:town"),
                                                     ("asks", "It asks for", "fn:asks"),
                                                     ("left", "Until she is moved on", "fn:left")], scope="device"),
                W.list("answers", "What she named", cols=[("thing", "Thing"), ("word", "Her word"), ("of", "Whose")],
                       src="fn:answers", max=8, scope="device",
                       tip="Two words for one thing: one of them is not her town's. Nothing: she would not say."),
                W.dial("pace"), W.phrases("speak"), W.phrases("tap")],
            "machine": [
                W.flow("way", "From the vaults to the five mouths", src="fn:way",
                       nodes=[{"id": "vault", "label": "Vaults", "x": 0, "y": 0.1, "kind": "bone"},
                              {"id": "tray", "label": "Tray", "x": 0.35, "y": 0.45, "kind": "bone"},
                              {"id": "horn", "label": "Horn", "x": 0.35, "y": 0.95, "kind": "gland"}]
                       + [{"id": "m%d" % i, "label": lab, "x": 0.9, "y": 0.05 + 0.22 * i, "kind": "gland"}
                          for i, lab in enumerate(("Gut", "Studio", "Arbour", "Purse", "Bait"))],
                       edges=[{"id": "chute", "a": "vault", "b": "tray", "res": "torque"},
                              {"id": "ask", "a": "tray", "b": "horn", "res": "nerve"}]
                       + [{"id": "r%d" % i, "a": "tray", "b": "m%d" % i, "res": "torque"} for i in range(5)]),
                W.tray("take", "On the tray", src="fn:queue", tip="What it is, whose it was, where it would go."),
                W.strip("things", "Waiting", n=Q_SHOW, src="fn:things"),
                W.ring("mouths", "The five mouths", n=5, src="fn:mouths"),
                W.readout("route", "Routed today", rows=[("food", "Food, to the gut", "fn:n_food"),
                                                         ("tools", "Tools, to the Wrights", "fn:n_tools"),
                                                         ("medicine", "Medicine, to the Arbour", "fn:n_medicine"),
                                                         ("money", "Coins, to the purse", "fn:n_money"),
                                                         ("bait", "Valuables, back as bait", "fn:n_bait"),
                                                         ("stores", "Its own goods, to its stores", "fn:n_stores"),
                                                         ("kept", "Kept in the vault", "fn:n_kept"),
                                                         ("all", "In all", "fn:all")], scope="device"),
                W.lamp("horn", "The horn", {"listening": ("Listening", 0), "waiting": ("Waiting", 0), "rest": ("Turned away", 1),
                                            "salted": ("Grey: its record is spoiled", 1), "still": ("Stopped", 2),
                                            "wedged": ("Wedged", 2)}, src="fn:horn"),
                W.spark("pull", "The asking, the last minute", src="fn:ask", n=60, every=1.0),
                W.map("hall", "Where things go", decks=[1, 2, 3],
                      nodes=[{"id": "well", "label": "The Well", "x": 1, "y": 0}, {"id": "gut", "label": "Gut, deck 3", "x": 0, "y": 2},
                             {"id": "studio", "label": "Studio, deck 3", "x": 1, "y": 2}, {"id": "arbour", "label": "Arbour, deck 2", "x": 2, "y": 1},
                             {"id": "purse", "label": "Masks", "x": 0, "y": 0}, {"id": "vault", "label": "Vaults", "x": 2, "y": 0}],
                      edges=[{"id": "e%d" % i, "a": "well", "b": b} for i, b in enumerate(("gut", "studio", "arbour", "purse", "vault"))],
                      src="fn:hall")],
            "hive": [
                W.list("towns", "Whose talk it has", cols=[("town", "Town"), ("lv", "Known")], src="fn:towns"),
                W.bars("banks", "What it has fed", items=[("food", "Food", "stock.food"), ("tools", "Tools", "stock.tools"),
                                                          ("medicine", "Medicine", "stock.medicine")], lo=0, hi=60, dec=0)]},
        dials=[Dial("pace", "Slow the asking", unit="x", hive=1.0, lim=0.4, step=0.05, dir=-1,
                    tip="Fewer questions an hour: kinder to her voice, and the hive learns the less.")],
        verbs=[
            # care
            Verb("rest", "care", label="Rest her voice", tip="The horn turns away for an hour. Her time here runs on.",
                 when=lambda c: T.WHY["empty_place"] if c.empty else "She is resting." if c.v["rest"] else None),
            Verb("water", "care", label="Give her water", cd=round(GH / 3.0, 1),
                 when=lambda c: T.WHY["empty_place"] if c.empty else NO_SWALLOW if c.n is not None and c.n.body.unconscious else None),
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=ArgSpec.keys("help", "hold", "name", "look", "breathe")),
            Verb("tap", "care", on="slot", label="Tap the lectern", fx="tap", arg=ArgSpec.keys("hope", "together", "wait")),
            # her way out
            Verb("free", "release", on="slot", label="Open the cuffs", fx="free"),
            # sabotage
            Verb("salt", "sabotage", label="Salt the record", effect="stale:lexicon", alarm=Alarm(found=0.05),
                 tip="Wrong words sung into the horn: the last hour of every town's talk spoils.",
                 when=lambda c: None if c.v["fresh"] else "Nothing new to spoil."),
            Verb("swap", "sabotage", label="Swap the plaques", effect="(step)", alarm=Alarm(found=0.03),
                 tip="The next things named go to the wrong mouth: back up the chute, out of the hive's reach.",
                 when=lambda c: "They are swapped already." if c.v["swap"] else None),
            Verb("plug", "sabotage", label="Plug the horn", effect="stop", hold=1.5,
                 alarm=Alarm(now=0.03, found=0.05, noise=("creak", 0.3)),
                 when=lambda c: "It is still already." if c.v["halted"] else None),
            Verb("wedge", "sabotage", label="Wedge the tray", effect="jam", needs="metal_or_plate",
                 alarm=Alarm(now=0.06, found=0.05, noise=("crunch", 0.6)),
                 when=lambda c: "It is still already." if c.v["halted"] else None),
            # loot
            Verb("take", "loot", label="Take it from the tray", effect="take:hoard",
                 arg=ArgSpec.pick(lambda c: list(range(c.v["qn"]))),
                 when=lambda c: None if c.v["qn"] else "The tray is empty.",
                 tip="The thing itself, to carry back to whoever lost it.")],
        locks=[Lock("plaques", "order", label="The mouths' plaques", n=5, verb="swap", ok_text="The plaques change places.",
                    bad_text="They slide back.", tab="tamper")],
        overload=True, hive_verbs=("restart", "unjam", "retune", "rekey"),
        states={"resting": ("resting her voice", 1)}, vit=("hr", "stress", "pain", "energy", "con"),
        toll={"hoarse_rate": "fn:hoarse_rate", "resting": "fn:rest"},
        cos=[Cos("horn", "color", "Horn glow", "#ffe2ac"),
             Cos("sway", "range", "Unrest of the tendrils", 0.4, lo=0, hi=1, step=0.05),
             Cos("glyphs", "check", "Lit plaques", True),
             Cos("volume", "range", "The horn's breath (what you hear)", 0.5, lo=0, hi=1, step=0.1)],
        presets={"Hive": {"horn": "#ffe2ac"}, "Ash": {"horn": "#a8a8a0"}, "Tallow": {"horn": "#e8b060"},
                 "Verdigris": {"horn": "#8fb8a0"}},
        logs={"named": "{name} named {thing}: '{word}'", "unnamed": "{name} gave no name for {thing}", "routed": "{item} routed to the {where}",
              "hushed": "The horn turned from {name} for an hour", "watered": "{name} was given water",
              "salted": "The record of the last hour does not parse", "plugged": "The horn hears nothing. Bore obstructed",
              "wedged": "The tray does not tip", "taken": "Missing from the tray: {item} ({who})"},
        exposure=("hoarse",), procedure=("st.on",))
