"""The Murmur Conduit (`murmur`, "the soft throat"): one woman sits in a narrow alcove off the Choir Crown, two claws
arched loosely over her wrists, a broad sounding shell of bone ribs behind her head and a horn of bone low by her left hand.
What she says into it is written on the turning drum of its pipe and runs along the speaking-veins to every deck of the hive.  (docs/hollow-kinds/murmur.md)

The chain, each link a number the next one reads:

  her voice    she speaks while the horn draws (powered, whole, the shell down, not at rest) and she chooses to: `voice()` is
               the one place her will flags are read - `silence` (she keeps her mouth shut) and `hope` (her own words slipped
               between the script's).  Speaking wears it: med.hoarse +0.08 a game hour, less while her throat is wet.
  the halls    every deck a whole vein reaches gets 0.4 x how well she soothes (`soothes()`: the grade of her voice, less as
               it goes) x (1 - 0.625 hope) of the line `calm`: economy.py reads it through eco_units and eco_reach.
  the women    each phrase (PHRASE_S clock seconds) takes a little of every listener's fear - and, when she slips hope in,
               gives her a little of that instead, and now and then the rumour that help is coming (social.py).
  back again   a hall that heard her true words answers along the vein ("answer"); a woman she has soothed goes quiet, and she
               hears that too ("soothe": her guilt).  Halls left restless for a game hour by what SHE does with her voice -
               her silence, too much hope - have the Cantor replace her (hive["notes"], the row's exit rule).

What keeps the horn from her voice is one rule, `bars()`: the ledger, the wear, the panel, the hive's blame and the ambient
record all read it, in the world and out of it.  While something bars it (the shell up, a rest, the power gone, her body let be,
her voice worn to its stop, her hours done) or every vein is cut the halls' unrest is not hers: it is counted only from a game hour after the horn last began to take her voice.

Nothing here touches her body but the wear of her voice; the hive's hand (service) mends what a player cut.
dev["proc"]: s[0] the place's record (FRESH; `who` sits there, `t0`, since when the horn could take her voice, `end`, when her
session is over), spoken
(clock s of speech since the device was made: st.ph counts its phrases), restless (game hours).  Everything that only paces the telling (real seconds, who answered) is runtime: _RT, never saved.
"""
import math

from ..core import errors
from ..core.rng import clamp
from ..life.memory import GAME_HOUR as GH
from . import ambient as AMB
from . import cantor as CANTOR
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from . import social as SOC
from .dev_basic import from_spec
from .dev_cradle import f_, fear_of, med_of, shown, sm_med, tell, unseen
from .devices import Kind, register, yaw_of
from .panel import Alarm, ArgSpec, Cos, Seq, Step, Verb
from .panel import Wd as W

ROW = KS.spec("murmur")
CALM = ROW["makes"]["calm"]
HOARSE, HOARSE_CAP = ROW["med"]["hoarse"]["in"], ROW["med"]["hoarse"]["cap"]
HOPE_BG, SILENCE_BG = ROW["mind"]["bg"]["hope"], ROW["mind"]["bg"]["silence"]
HOPE_K = 0.625              # calm 0.4 x (1 - 0.625 hope) = 0.4 - 0.25 hope: the ledger's two sentences are one number
SEAT = (-0.14, 0.64, -0.22)  # her place in the machine: x to her right, y over the anchor cell's floor, z to her back (the client's SEAT)
CRACK = 0.3                 # her voice is whole up to here; past it it soothes less, down to half at the cap
PHRASE_S = 8.0              # clock seconds a phrase
REST_S = GH                 # the player's "rest her voice"
REST_BACK = 0.04            # med.hoarse given back a game hour at rest
WET_S = 2 * GH              # how long a drink lasts her throat
WET_F = 0.6                 # ... and what is left of the wear meanwhile
THIRST = 0.3                # what the player's water takes off her thirst
RESTLESS = 0.2              # a deck's calm under this is a restless deck
SETTLE_S = GH               # the first game hour of a voice in the horn is not held against her: the halls take a while to hear
LISTEN_FEAR, LISTEN_HOPE = 0.02, 0.02                   # what a phrase does to a listener
AWAKE = 0.45                # under this consciousness she neither speaks nor swallows
FEAR_FLOOR, HOPE_TOP = 0.15, 0.85                       # ... and never past these
COWL_S = 1.5 * GH           # a shell left up is folded back by the hive when nobody is there to see
REAL_S = 4.0                # real seconds at least between two phrases told or felt (whatever the clock's speed)
HALLS = ("Upper halls", "Crown halls", "Lower halls")
KEY_CUT = "line_zero:calm@deck:0"
FRESH = {"who": None, "t0": None, "end": None, "cowl": 0, "cowl_t": None, "rest_t": None, "wet_t": None, "said": 0.0, "hoped": 0.0, "mute": 0, "fear": 0.0, "on": 0}
# what bars the horn (bars()): the word for the panel's lamp, and the sentence in the alcove
BARS = {
    "empty": (("Nobody sits here", 0), "The seat is empty. The halls hear nothing from it."),
    "off": (("None. The horn is still", 1), "The horn is dark. She sits before it and nothing is taken."),
    "mute": (("None. She is not awake", 1), "Her head has sunk. The horn takes nothing from a sleeper."),
    "open": (("None. The shell is up", 0), "The shell is up. What she says now stays in the alcove."),
    "rest": (("None. She rests", 0), "The horn has drawn back. She is let be."),
    "eased": (("None. The horn has let her be", 0), "The horn has let go of her voice. Her body needs the quiet."),
    "worn": (("None. Her voice is worn out", 1), "Her voice is worn to a scrape. The horn takes no more of it."),
    "done": (("None. Her hours are done", 0), "Her hours here are done. The horn asks nothing more of her."),
}

# the hive's script across the shell, and the same line with her own words in it
SCRIPT = (
    ("Rest now. The doors are shut.", "Rest now. One of the doors is not shut."),
    ("Be still. Nothing is asked of you.", "Be still. Remember what they ask of you."),
    ("The lamps are low. Let them be low.", "The lamps are low. Count them. Tell the next woman."),
    ("There is no road.", "There is a road. It begins behind the bone arch."),
    ("Breathe while I speak. Rest when I stop.", "Breathe while I speak. Listen when I stop."),
    ("Your hands are heavy and warm.", "Your hands are yours."),
    ("The hall is your house now.", "You have a house. Think of its door."),
    ("Nobody is coming. Nobody need come.", "Somebody is coming."),
    ("Forget the day. The day was long.", "Remember what day it is. Tell each other."),
    ("One voice. One hall. One sleep.", "One voice, and it is mine, and it is not theirs."),
    ("You are kept. You are kept well.", "You are missed. You are missed at home."),
)
_RT = {}                    # dev id -> {"r": real t last told, "ph": phrases carried, "trail": [...], ...} (never saved)


def _rt(dev):
    r = _RT.get(dev.get("id"))
    if r is None or r.get("dev") is not dev:
        if len(_RT) > 128:
            _RT.clear()
        r = _RT[dev.get("id")] = {"dev": dev, "r": -1e9, "ph": None, "trail": [], "help": [-1e9] * 3, "halls": None,
                                  "ans": 0, "eased": {}, "soothed": 0, "cut": None, "ev_r": {}}
    return r


def _real(H):
    try:
        return H.s.tick_n * 0.05
    except Exception:
        return 0.0


def cut_bits(hive, dev):
    """The veins cut now (bit 0: deck 1), from the one truth of it: the economy's holds on her share (ECO.sabotage puts them,
    a Wright's service - ECO.mend - lifts them)."""
    bits = 0
    if ECO.is_v2(hive):
        for x in hive["eco"].get("hold") or ():
            if isinstance(x, dict) and x.get("dev") == dev.get("id") and x.get("line") == "calm":
                d = x.get("deck")
                bits |= 7 if d is None else (1 << d if isinstance(d, int) and 0 <= d < 3 else 0)
    return bits


def reached(hive, dev):
    """The decks (0..2) a whole vein still reaches."""
    b = cut_bits(hive, dev)
    return [d for d in range(3) if not b >> d & 1]


def calm_of(hive):
    if not ECO.is_v2(hive):
        return [0.0, 0.0, 0.0]
    v = hive["eco"]["line"].get("calm")
    return [clamp(f_(x)) for x in v][:3] if isinstance(v, list) and len(v) >= 3 else [0.0, 0.0, 0.0]


def soothes(med, fear=0.0):
    """How well her voice soothes, 0..1.2: its grade (0.5: a plain voice, 1.0), whole up to hoarse 0.3 and half of that at the
    cap, and shaken when she is badly frightened herself."""
    g = (med or {}).get("grade")
    grade = clamp(f_(g.get("voice"), 0.5)) if isinstance(g, dict) else 0.5
    worn = clamp((f_((med or {}).get("hoarse")) - CRACK) / (HOARSE_CAP - CRACK))
    return (0.8 + 0.4 * grade) * (1.0 - 0.5 * worn) * (1.0 - 0.3 * clamp((fear - 0.6) / 0.4))


@register
@from_spec
class Murmur(Kind):
    kind = "murmur"

    # ------------------------------------------------------------------------------------------------ its records
    def st0(self, dev):
        return {"ph": 0, "hope": 0.0, "cut": 0, "say": 0}

    def look(self, dev):
        """The place's record for reading: a copy with defaults (vals, exposure and the ledger never write)."""
        return dict(FRESH, **P._place(dev, 0))

    def body_at(self, dev, slot, n=None):
        """On the seat the plinth grew over the anchor's block: SEAT, the client's numbers (pose_murmur.js SEAT), turned as
        the alcove faces (x to her right, z to her back)."""
        a, yaw = dev["a"], yaw_of(dev.get("f", 0))
        x, y, z = SEAT
        c, s = math.cos(yaw), math.sin(yaw)
        return [a[0] + 0.5 + x * c + z * s, a[1] + y, a[2] + 0.5 - x * s + z * c], yaw

    def place(self, dev):
        pr = dev.get("proc")
        if not isinstance(pr, dict):
            pr = dev["proc"] = {}
        s = pr.get("s")
        if not (isinstance(s, list) and s and isinstance(s[0], dict)):      # (a new device, or a damaged save: it heals)
            pr["s"] = s = [dict(FRESH)]
        return s[0]

    # ------------------------------------------------------------------------------------------------ her voice
    def voice(self, ah):
        """(how much she speaks, how much of it is hope), 0..1 each: what her will makes of it.  Out of the world (ah None) the
        row's constants."""
        if ah is None:
            return 1.0 - SILENCE_BG, HOPE_BG
        return 1.0 - clamp(f_(ah.get("silence"))), clamp(f_(ah.get("hope")))

    def draws(self, hive, dev):
        """What the horn can take of her voice now, 0..1: nothing stopped, broken, dark or shed."""
        return min(1.0, ECO.rate(hive, dev)) if ECO.running(dev) else 0.0

    def bars(self, hive, dev, now, med, eased=False):
        """What keeps the horn from her voice now (a word of BARS), or None: it takes whatever she gives.  med: hers."""
        p = self.look(dev)
        if not any(dev.get("occ") or ()):
            return "empty"
        if p["cowl"]:
            return "open"
        if eased:
            return "eased"
        if p["mute"]:
            return "mute"
        if p["rest_t"] is not None and now < f_(p["rest_t"]):
            return "rest"
        if f_((med or {}).get("hoarse")) >= HOARSE_CAP:
            return "worn"
        if p["end"] is not None and now > f_(p["end"]):
            return "done"
        return None if self.draws(hive, dev) > 0.0 else "off"

    def sitter(self, H, dev):
        """Who sits there: (her id, her NPC or None, her index record, her med, her hold or None out of the world, eased)."""
        nid = next((o for o in dev.get("occ") or () if o), None)
        n = H.s.npcs.active.get(nid) if nid else None
        sm = (H.s.npcs.index.get(nid) or {}) if nid else {}
        ah = (n.d.get("ahold") or {}) if n is not None else None
        med = (n.d.get("med") if n is not None else sm.get("med")) or {}
        return nid, n, sm, med, ah, bool(ah and ah.get("ease")) or bool(sm.get("failing"))

    def barred(self, H, hive, dev, now):
        """bars() of whoever sits there, near or far."""
        nid, n, sm, med, ah, eased = self.sitter(H, dev)
        return self.bars(hive, dev, now, med, eased)

    def sits(self, dev, nid, t, end):
        """The place's record made hers: since when the horn could take her voice, one number near and far (never when the
        hive took her), and when her session ends."""
        p = self.place(dev)
        if p.get("who") != nid:
            if p.get("who") is not None:                    # (another woman's: nothing of it is hers)
                p.update(FRESH)
                dev["proc"]["restless"] = 0.0
            p.update(who=nid, t0=round(t, 3))
        p["end"] = end
        return p

    def spans(self, p, t0, t1):
        """[t0, t1] cut where a rest or a wet throat ends: [(seconds, speaking, wear factor)] - the closed form's pieces."""
        out, rest, wet = [], f_(p.get("rest_t"), -1e18), f_(p.get("wet_t"), -1e18)
        cuts = sorted({t0, t1} | {t for t in (rest, wet) if t0 < t < t1})
        for a, b in zip(cuts, cuts[1:]):
            m = (a + b) / 2.0
            out.append((b - a, m >= rest, WET_F if m < wet else 1.0))
        return out

    def wear(self, p, hoarse, t0, t1, say):
        """(seconds she speaks at full voice, her hoarseness after) from t0 to t1: tick, bg and exposure all use it, so the
        panel never promises something else than what happens."""
        said = 0.0
        if p.get("cowl") or p.get("mute"):
            say = 0.0
        for secs, speaking, wet in self.spans(p, t0, t1):
            h = secs / GH
            if not speaking:
                hoarse = max(0.0, hoarse - REST_BACK * h)
            elif say > 0.0 and hoarse < HOARSE_CAP:
                r = HOARSE * wet * say
                part = min(h, (HOARSE_CAP - hoarse) / r)
                said += part * GH * say
                hoarse = min(HOARSE_CAP, hoarse + r * part) if part == h else HOARSE_CAP       # (at her stop, to the last bit)
        return said, hoarse

    def over(self, p, now):
        """A rest or a drink that is over is forgotten."""
        for k in ("rest_t", "wet_t"):
            if p.get(k) is not None and now >= f_(p[k]):
                p[k] = None

    def let_be(self, dev, nid, med, end, dtc, now):
        """dtc clock seconds of her in the seat with nothing asked of her (her body failing, or her hours done), near and far
        alike: no word, no wear, nothing held against her; a rest that was given goes on giving."""
        p = self.sits(dev, nid, now - dtc, end)
        if p["rest_t"] is not None:
            t1 = now if end is None else min(now, f_(end))
            if t1 > now - dtc:
                med["hoarse"] = self.wear(p, clamp(f_(med.get("hoarse"))), now - dtc, t1, 0.0)[1]
        self.over(p, now)
        p.update(on=0, t0=round(now, 3))
        dev["st"].update(hope=0.0, say=0)

    def speak(self, H, hive, dev, nid, med, ah, end, dtc, now):
        """dtc clock seconds of her in the seat, up to now, in the world (ah) or out of it (ah None)."""
        p, pr = self.sits(dev, nid, now - dtc, end), dev.setdefault("proc", {})
        say, hope = self.voice(ah)
        draw = self.draws(hive, dev)
        said, h1 = self.wear(p, clamp(f_(med.get("hoarse"))), now - dtc, now, say * draw)
        if said > 0.0 or p.get("rest_t") is not None:
            med["hoarse"] = h1
        p["said"] = f_(p.get("said")) + said
        p["hoped"] = f_(p.get("hoped")) + said * hope
        p["on"] = int(said > 0.0)                           # (what the panel's monitor calls the procedure)
        pr["spoken"] = f_(pr.get("spoken")) + said
        st = dev["st"]
        st["ph"] = int(pr["spoken"] / PHRASE_S + 1e-6)
        st["hope"] = hope if said > 0.0 else 0.0
        # the halls: a game hour restless and the Cantor hears of it (5.11), once; its answer to the note replaces her.  Only what
        # she withholds is hers: nothing while the horn is barred, less of a horn half fed, no hall whose vein is cut
        decks = reached(hive, dev)
        if self.bars(hive, dev, now, med) or not decks or p.get("rest_t") is not None:      # (a rest ended inside this stretch, too)
            p["t0"] = round(now, 3)
        self.over(p, now)
        calm = calm_of(hive)
        lo = max(now - dtc, f_(p.get("t0"), now - dtc) + SETTLE_S)
        if now > lo and sum(calm[d] for d in decks) / max(1, len(decks)) < RESTLESS * draw:
            was = f_(pr.get("restless"))
            pr["restless"] = was + (now - lo) / GH
            if was < 1.0 <= pr["restless"]:
                CANTOR.note(hive, nid, "restless_h", n=1.0, now=now)
                self.say_log(H, dev, "restless", 1)
        return said, hope

    # ---- the ledger's two questions
    def eco_units(self, hive, dev, res, occ_list):
        if res != "calm":
            return None
        now, p, v = f_((hive.get("eco") or {}).get("t")), self.look(dev), 0.0
        if not ECO.running(dev):
            return 0.0
        for o in occ_list:                                  # (dark for want of power: the ledger puts that in itself; her hours
            # done: it counts every kind's place, its power too, until she is moved, half a game hour at the most)
            if self.bars(hive, dev, now, o.get("med"), o.get("failing")) not in (None, "off", "done"):
                continue
            say, hope = self.voice(o.get("ah") or {} if o.get("world") else None)
            v += soothes(o.get("med"), p["fear"] if o.get("world") else 0.0) * say * (1.0 - HOPE_K * hope)
        return v

    def eco_reach(self, hive, dev):
        return [1, 2, 3]                                    # (a cut vein is the economy's own hold on that deck's share)

    # ------------------------------------------------------------------------------------------- in the seat
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        self.reset(dev)
        self.sits(dev, n.id, now, ah.get("end_t"))
        n.d.setdefault("med", {}).setdefault("hoarse", 0.0)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        self.reset(dev)
        dev["st"].update(hope=0.0, say=0)

    def reset(self, dev):
        self.place(dev).update(FRESH)
        dev["proc"]["restless"] = 0.0
        r = _rt(dev)
        r.update(ans=0, soothed=0, eased={})

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        if self.sitter(H, dev)[5]:                          # (her record says so though the floor has not eased her yet)
            return self.ease(H, hive, dev, slot, n, ah, dtc, now)
        end = ah.get("end_t")
        med, p, r = med_of(n), self.sits(dev, n.id, now - dtc, end), _rt(dev)
        p["mute"] = int(f_(getattr(n.body, "consciousness", 1.0), 1.0) < AWAKE)
        p["fear"] = round(fear_of(n), 2)
        was = f_(med.get("hoarse"))
        self.speak(H, hive, dev, n.id, med, ah, end, dtc, now)
        ev, h = [], f_(med.get("hoarse"))
        if any(was < x <= h for x in (CRACK, 0.4, 0.5)):
            ev.append("crack")
        if r["ans"] and self.floor(H, r, "answer", 25.0):
            ev.append("answer")
        if r["soothed"] and self.floor(H, r, "soothe", 40.0):
            ev.append("soothe")
        bits = cut_bits(hive, dev)
        if r["cut"] is not None and bits & ~r["cut"]:
            ev.append("hush")
        r["cut"] = bits
        for k in ("drink", "hold"):
            if ah.pop(k, None):
                ev.append(k)
        r["ans"] = r["soothed"] = 0
        dev["st"]["say"] = self.level(H, hive, dev, now)
        tell(H, dev, ROW["st"])
        return ev

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        self.let_be(dev, n.id, med_of(n), ah.get("end_t"), dtc, now)
        tell(H, dev, ROW["st"])
        return []

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        end = (sm.get("taken") or {}).get("end_t")
        self.sits(dev, nid, now - dtc, end)["mute"] = 0
        if sm.get("failing"):
            self.let_be(dev, nid, sm_med(sm), end, dtc, now)
        else:
            self.speak(H, hive, dev, nid, sm_med(sm), None, end, dtc, now)

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        p = self.look(dev)
        if p["said"] > 0 and p["hoped"] < 0.2 * p["said"] and f_((dev.get("proc") or {}).get("restless")) < 0.5:
            CANTOR.note(hive, nid, "best", kind=self.kind, now=now)     # (a voice the halls sleep to)

    # ------------------------------------------------------------------------------------ the veins and the halls
    def floor(self, H, r, key, gap):
        """At least gap real seconds since the last `key` (a fast clock never shortens it)."""
        t = _real(H)
        if t - r["ev_r"].get(key, -1e9) < gap:
            return False
        r["ev_r"][key] = t
        return True

    def say_log(self, H, dev, key, tone=0, **kw):
        try:
            H.devices.log(dev, key, tone, **kw)
        except Exception:
            errors.report("a Hollow device: the murmur's log", who=dev.get("id"))

    def work(self, H, hive, dev, dtc, now):
        st, p = dev.setdefault("st", {}), self.look(dev)
        bits = cut_bits(hive, dev)
        was = st.get("cut") if type(st.get("cut")) is int else bits
        for d in range(3):
            if was >> d & 1 and not bits >> d & 1:
                self.say_log(H, dev, "mend", hall=HALLS[d])
        st["cut"] = bits
        if p["cowl"] and any(dev.get("occ") or ()) and now - f_(p["cowl_t"], now) >= COWL_S and unseen(H, dev):
            self.place(dev).update(cowl=0, cowl_t=None)
            self.say_log(H, dev, "cowl")
        st["say"] = self.level(H, hive, dev, now)
        if not st["say"]:
            st["hope"] = 0.0
        try:
            self.carry(H, hive, dev, now)
        except Exception:
            errors.report("a Hollow device: the murmur's voice in the halls", who=dev.get("id"))
        return shown(dev, ROW["st"])

    def carry(self, H, hive, dev, now):
        """The phrases spoken since the last time, into the halls: what they do to every woman a whole vein reaches."""
        r, ph = _rt(dev), int(dev["st"].get("ph", 0))
        t = _real(H)
        if r["ph"] is None or ph < r["ph"]:
            r["ph"] = ph
        n_new = ph - r["ph"]
        if n_new <= 0 or not ECO.is_v2(hive) or not any(dev.get("occ") or ()):
            if r["halls"] is None or t - r.get("look", -1e9) >= REAL_S:
                r["look"] = t
                self.listeners(H, hive, dev, r)
            return
        if t - r["r"] < REAL_S and n_new < 6:
            return
        r["ph"], r["r"], r["look"] = ph, t, t
        nid = next(o for o in dev["occ"] if o)
        act = H.s.npcs.active
        hope = f_(dev["st"].get("hope"))
        her = act.get(nid)
        med = (her.d.get("med") if her is not None else (H.s.npcs.index.get(nid) or {}).get("med")) or {}
        q = min(1.0, soothes(med, self.look(dev)["fear"] if her is not None else 0.0))
        near = min(n_new, 1)                                # (in the world: one phrase at a time, at any clock)
        first = {}
        for d, wid, w, sm in self.listeners(H, hive, dev, r):
            if w is not None:
                em = w.mind.emotions
                f0 = f_(em.get("fear"))
                if f0 > FEAR_FLOOR:
                    f1 = max(FEAR_FLOOR, f0 - LISTEN_FEAR * near * q)
                    em["fear"] = f1
                    r["eased"][wid] = r["eased"].get(wid, 0.0) + f0 - f1
                    if r["eased"][wid] >= 0.12:
                        r["eased"][wid] = 0.0
                        r["soothed"] += 1
                if hope > 0.05:
                    cm = getattr(w, "hollow_cm", None)
                    h0 = f_(cm.get("hope"), 0.5) if isinstance(cm, dict) else HOPE_TOP      # (no mind woken yet: nothing to lift)
                    if h0 < HOPE_TOP:
                        cm["hope"] = min(HOPE_TOP, h0 + LISTEN_HOPE * hope * near)
            elif hope > 0.05:
                soc = sm.get("soc")
                if isinstance(soc, dict):
                    h0 = f_(soc.get("h"), 0.5)
                    if h0 < HOPE_TOP:
                        soc["h"] = round(HOPE_TOP - (HOPE_TOP - h0) * math.exp(-LISTEN_HOPE * hope * n_new), 4)
            if hope >= 0.25 and d not in first:
                first[d] = wid
        for d, wid in first.items():
            if t - r["help"][d] >= 20.0:                    # (the rumour: one woman a deck, and the halls' own talk does the rest)
                r["help"][d] = t
                SOC.learn(H, hive, wid, "help", deck=d + 1, s=0.4 + 0.4 * hope, now=now, src=nid)
                self.say_log(H, dev, "hope", hall=HALLS[d])
                r["ans"] += 1
        r["trail"] = (r["trail"] + [round(hope, 2)])[-12:]
        self.say_log(H, dev, "phrase", words=self.words(ph, hope))

    def listeners(self, H, hive, dev, r):
        """[(deck 0..2, nid, her NPC or None, her mirror)] of every woman held where a whole vein reaches; keeps the panel's
        tally of the halls."""
        out, tally = [], [[0, 0.0, 0], [0, 0.0, 0], [0, 0.0, 0]]
        act, index = H.s.npcs.active, H.s.npcs.index
        bits = cut_bits(hive, dev)
        for did, o in (hive.get("devices") or {}).items():
            if did == dev.get("id") or not o.get("occ"):
                continue
            d = KS.deck_index(o)
            for wid in o["occ"]:
                if not wid:
                    continue
                w, sm = act.get(wid), index.get(wid) or {}
                tally[d][0] += 1
                if w is not None:
                    tally[d][1] += fear_of(w)
                    tally[d][2] += 1
                if not bits >> d & 1:
                    out.append((d, wid, w, sm))
        r["halls"] = tally
        return out

    def level(self, H, hive, dev, now):
        """st.say: how much voice is in the horn now, in quarters (0: none, and only then) - what the machine's light shows."""
        ah = self.sitter(H, dev)[4]
        return 0 if self.barred(H, hive, dev, now) else math.ceil(4 * self.voice(ah)[0] * self.draws(hive, dev) - 0.15)

    def carried(self, H, hive, dev, now):
        """(calm, hope) her voice carries into a whole vein at this moment, 0..1 each: nothing while the horn is barred."""
        nid, n, sm, med, ah, eased = self.sitter(H, dev)
        if self.bars(hive, dev, now, med, eased):
            return 0.0, 0.0
        (say, hope), draw = self.voice(ah), self.draws(hive, dev)
        q = min(1.0, soothes(med, self.look(dev)["fear"] if n is not None else 0.0))
        return q * say * draw * (1.0 - HOPE_K * hope), hope * say * draw

    def amb(self, H, hive, dev, rec, now):
        """What the Murmur's voice carries into each deck now (7.5's `murmur` key), for whoever reads the deck's record: worked
        out from every horn of the hive as it stands, the strongest voice a deck - so a silence is one at once, and an empty
        seat never hushes the other."""
        got = [[0.0, 0.0] for _ in range(3)]
        for o in (hive.get("devices") or {}).values():
            if o.get("kind") == self.kind and any(o.get("occ") or ()):
                calm, hope = self.carried(H, hive, o, now)
                for d in reached(hive, o):
                    if calm > got[d][0]:
                        got[d] = [calm, hope]
        for d, r in enumerate(AMB._recs(hive)):
            r["murmur"] = {"calm": round(got[d][0], 2), "hope": round(got[d][1], 2)}

    def words(self, ph, hope):
        """The phrase she is on: the script's line, or - as often as she slips hope in - the same line with her own words."""
        a, b = SCRIPT[(ph * 7) % len(SCRIPT)]
        return b if hope > 0.05 and (ph * 0.618034) % 1.0 < hope else a

    # ------------------------------------------------------------------------------------------------ her mind
    def scores(self, c, d, cm, now):
        watched = 0.35 if c["al_d"] < 5.0 else 0.0           # (one of them beside the alcove: not now)
        h = c["hoarse"]
        return {"speak": 0.4 + 0.25 * c["disciplined"] + 0.25 * c["F"] + 0.5 * watched - 0.25 * c["Ag"] - 0.3 * h,
                "hope": 0.5 * d["resist"] + 0.5 * c["kind"] + 0.3 * c["hope"] - 0.15 - watched - 0.3 * h,
                "silent": 0.55 * d["resist"] + 0.35 * c["stub"] + 0.2 * c["Ag"] + 0.3 * h - 0.1,
                "listen": 0.22 + 0.4 * d["watch"] + 0.35 * c["ties"][1] + 0.2 * c["kind"] + 0.15 * c["shy"],
                "hoarse": 2.4 * (h - 0.25)}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        """What the work does to her: a sore throat, her own voice saying it, and what the true words give back."""
        w, m = n.d.get("hollow_where"), rt.get("cm")
        if c["hoarse"] > 0.15:
            n.mind.approach("discomfort", 0.15 + 0.6 * c["hoarse"], 0.03, None, "my throat is raw with their words", w, now)
        if m == "speak":
            n.mind.approach("guilt", 0.2 + 0.35 * c["kind"], 0.008, None, "it is my voice telling them to lie down", w, now)
        elif m == "hope":
            n.mind.approach("pride", 0.35, 0.02, None, "I put a true word into their horn", w, now)
            cm["hope"] = clamp(f_(cm.get("hope"), 0.5) + 0.0015 * dt)
        elif m == "listen":
            n.mind.approach("loneliness", 0.3, 0.008, None, "all those women, and only a horn between us", w, now)

    def body_text(self, n, now):
        h = f_((n.d.get("med") or {}).get("hoarse"))
        if h > 0.45:
            return "Your voice is a scrape of air; each word has to be swallowed for first."
        if h > 0.2:
            return "Your throat is raw and dry, and your voice cracks on the long words."
        return "Your throat is a little dry. The claws lie loose about your wrists."

    def snap(self, H, dev, slot, n, ah):
        p = P._place(dev, 0)
        return {"cw": int(bool(p.get("cowl"))), "rs": int(p.get("rest_t") is not None)}

    # ------------------------------------------------------------------------------------------------ the panel
    def rate_now(self, H, hive, dev, ah, now):
        """med.hoarse a game hour at this moment (nothing while the horn is barred)."""
        if self.barred(H, hive, dev, now):
            return 0.0
        wet = self.look(dev)["wet_t"]
        return HOARSE * (WET_F if wet is not None and now < f_(wet) else 1.0) * self.voice(ah)[0] * self.draws(hive, dev)

    def exposure(self, H, hive, dev, slot, n, sm):
        """The wear of her voice in the next game hour, or to her exit if that is sooner: at full voice (what the horn can
        take, not what she chooses to give)."""
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        h0, now = clamp(f_(med.get("hoarse"))), H.now()
        secs = min(GH, P.horizon_s(H, hive, dev, slot, self, n, sm))
        _, h1 = self.wear(self.look(dev), h0, now, now + secs, self.draws(hive, dev))
        return {"hoarse": max(0.0, h1 - h0)}

    def tired(self, H, hive, dev, now):
        """Has a rest something to give (the player's "rest" is offered then): a voice the horn is taking, or one worn out?"""
        return self.barred(H, hive, dev, now) == "worn" or self.rate_now(H, hive, dev, self.sitter(H, dev)[4], now) > 0.0

    def lamp(self, H, hive, dev):
        p = self.look(dev)
        if not any(dev.get("occ") or ()) or not ECO.running(dev):
            return None
        return "open" if p["cowl"] else "resting" if p["rest_t"] is not None and H.now() < p["rest_t"] else None

    def vals(self, H, hive, dev, slot, n, sm):
        st, p, pr, now = dev.get("st") or {}, self.look(dev), dev.get("proc") or {}, H.now()
        r, occ = _rt(dev), any(dev.get("occ") or ())
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        ah = (n.d.get("ahold") or {}) if n is not None else None
        bits, calm, hoarse = cut_bits(hive, dev), calm_of(hive), f_(med.get("hoarse"))
        say, hope = self.voice(ah) if occ else (0.0, 0.0)
        rest = max(0.0, f_(p["rest_t"], now) - now)
        wet = max(0.0, f_(p["wet_t"], now) - now)
        bar = self.barred(H, hive, dev, now)
        drawn = 0.0 if bar else self.draws(hive, dev)
        q = soothes(med, p["fear"] if n is not None else 0.0) if occ else 0.0
        give = CALM * q * say * drawn * (1.0 - HOPE_K * hope)
        ph = int(st.get("ph", 0))
        on = say * drawn
        text = self.words(ph, hope) if on > 0.15 else "Nothing."
        own = on > 0.15 and text != SCRIPT[(ph * 7) % len(SCRIPT)][0]
        whose = bar or ("shut" if on <= 0.15 else "own" if own else "script")
        halls = r["halls"] or [[0, 0.0, 0]] * 3
        restless = clamp(f_(pr.get("restless")))
        load = self.rate_now(H, hive, dev, ah, now)
        beat = (now % PHRASE_S) / PHRASE_S
        whole = [not bits >> d & 1 for d in range(3)]
        return {
            "cowl": p["cowl"], "resting": rest > 0, "load": load,
            "whose": whose, "text": text,
            "rate": "%.2f a game hour" % load, "good": "%d in 100" % round(100 * min(1.0, q)),
            "left": "%.1f game hours" % ((HOARSE_CAP - hoarse) / load) if load > 1e-6 else "nothing more" if bar == "worn" else "as long as she likes",
            "count": str(int(f_(p["said"]) / PHRASE_S)), "slipped": str(int(f_(p["hoped"]) / PHRASE_S)),
            "wet": round(wet / WET_S, 2), "restg": round(rest / REST_S, 2), "say": round(on, 2), "hope": round(hope * min(1.0, on * 4), 2),
            "wave": {"hz": 0.25 if on > 0.15 else 0.08, "amp": round(0.15 + 0.7 * on, 2), "ph0": 0.0},
            "face": {"brow": round(clamp(0.2 + hoarse), 2), "eyes": 0.9 if hope > 0.2 else 0.5, "mouth": round(0.15 + 0.75 * on, 2)},
            "ribs": {"cells": [round(0.15 if p["cowl"] else 0.45 + 0.5 * on * (0.5 + 0.5 * math.sin(now * 0.8 - i * 0.7)), 2)
                               for i in range(9)]},
            "word": self.sentence(whose, bits, restless),
            "c1": round(calm[0], 2), "c2": round(calm[1], 2), "c3": round(calm[2], 2), "mean": round(sum(calm) / 3.0, 3),
            "veins": {"e": dict({"in": round(on, 2), "reed": round(on * min(1.0, q), 2)},
                                **{"v%d" % (d + 1): round(give / CALM, 2) if whole[d] else 0.0 for d in range(3)}),
                      "n": {"h%d" % (d + 1): 2 if not whole[d] else 1 if calm[d] < RESTLESS else 0 for d in range(3)}},
            "travel": {"tok": [{"id": "t%d" % d, "e": "e%d" % (d + 1), "t": round((beat + d * 0.31) % 1.0, 2), "tone": 1 if own else 0,
                                "label": "her own words" if own else "a line of the script"} for d in range(3) if whole[d] and on > 0.15],
                       "e": {}},
            "hear": [{"hall": HALLS[d], "n": str(halls[d][0]), "ear": "cut" if not whole[d] else "hears her" if on > 0.15 else "silence",
                      "mood": "-" if not halls[d][2] else _mood(halls[d][1] / halls[d][2])} for d in range(3)],
            "trail": [round(x, 2) for x in ([0.0] * (12 - len(r["trail"])) + r["trail"])],
            "restless": round(restless, 2),
            "fade": {"pts": [[m, round((sum(calm) / 3.0) * math.exp(-m * GH / 4.0 / 60.0), 3)] for m in range(0, 13, 2)], "now": 0},
            "worn": {"pts": [[x / 2.0, round(self.wear(p, hoarse, now, now + x * GH / 2.0, 0.0 if bar in ("eased", "off", "done") else say * self.draws(hive, dev))[1], 3)]
                             for x in range(0, 7)] if occ else [[0, 0], [3, 0]], "now": 0},
            "cells": [1.0 if whole[d] else 0.0 for d in range(3)]}

    def sentence(self, whose, bits, restless):
        if whose in BARS:
            return BARS[whose][1]
        s = {"shut": "She is saying nothing. The horn leans a little closer.",
             "own": "Those are not the script's words. They run down the veins all the same.",
             "script": "She reads the script. Every line of it ends in rest."}[whose]
        if bits == 7:
            return s + " No vein carries it." if whose != "shut" else s
        return s + (" The halls are stirring: the hive will change the voice." if restless >= 0.5 else "")

    # ---- the player's hands
    def dry(self, H, dev):
        """Why she cannot be given water now, or None."""
        nid, n = self.sitter(H, dev)[:2]
        if nid is None:
            return "Nobody sits here."
        if n is None:
            return "She is too far to give water to."
        return "She cannot swallow now." if f_(getattr(n.body, "consciousness", 1.0), 1.0) < AWAKE else None

    def do_water(self, H, hive, dev, slot, arg, by, conn):
        why = self.dry(H, dev)
        if why:
            return why
        n = H.s.npcs.active[dev["occ"][0]]
        n.body.thirst = max(0.0, f_(n.body.thirst) - THIRST)
        self.place(dev)["wet_t"] = round(H.now() + WET_S, 1)
        n.d.setdefault("ahold", {})["drink"] = 1

    def do_rest(self, H, hive, dev, slot, arg, by, conn):
        self.place(dev).update(rest_t=round(H.now() + REST_S, 1), on=0)
        dev["st"].update(hope=0.0, say=0)
        n = H.s.npcs.active.get(dev["occ"][0])
        if n is not None:
            n.d.setdefault("ahold", {})["hold"] = 1
        self.say_log(H, dev, "rest")

    def do_cut(self, H, hive, dev, slot, arg, by, conn):
        if isinstance(arg, bool) or arg not in (1, 2, 3) or cut_bits(hive, dev) >> (arg - 1) & 1:
            return "That vein is cut already."
        # (the hold on that deck's share is the verb's own lasting effect, KEY_CUT with the player's pick for its deck: the panel puts
        # it on right after this; what the model shows goes dark at once, and work() reads the truth of it from then on)
        dev["st"]["cut"] = cut_bits(hive, dev) | 1 << (arg - 1)
        self.say_log(H, dev, "cut", 1, hall=HALLS[arg - 1])

    def do_cowl(self, H, hive, dev, slot, arg, by, conn):
        self.place(dev).update(cowl=1, cowl_t=round(H.now(), 1), on=0)
        dev.setdefault("st", {}).update(hope=0.0, say=0)

    def emergency(self, H, hive, dev, slot):
        self.place(dev).update(cowl=1, cowl_t=round(H.now(), 1), on=0)
        dev.setdefault("st", {}).update(hope=0.0, say=0)

    controls = P.Controls(
        head=[W.bars("calm", "Calm in the halls", items=[("d1", HALLS[0], "fn:c1"), ("d2", HALLS[1], "fn:c2"), ("d3", HALLS[2], "fn:c3")],
                     tip="What the women on each deck are kept quiet by: her voice, and whatever else soothes them.")],
        tabs={
            "held": [
                W.section("mouth", "What the horn takes", [
                    W.lamp("whose", "Whose words", dict({"script": ("The hive's script", 0), "own": ("Her own", 1), "shut": ("None. She is silent", 1)},
                                                        **{k: b[0] for k, b in BARS.items()}), src="fn:whose", scope="slot"),
                    W.readout("says", "What she says", rows=[("now", "Now", "fn:text"), ("n", "Lines so far", "fn:count"),
                                                             ("own", "Of them, hers", "fn:slipped")], scope="slot"),
                    W.wave("breath", "The horn's breath", src="fn:wave", shape="breath", scope="slot"),
                    W.face("face", "Her face under the shell", src="fn:face", scope="slot"),
                    W.ring("ribs", "Ribs of the shell", n=9, src="fn:ribs", scope="slot")]),
                W.section("throat", "Her voice", [
                    W.meter("hoarse", "Hoarseness", src="med.hoarse", lo=0, hi=1, marks=[(CRACK, "it cracks", 1), (HOARSE_CAP, "the horn lets her be", 2)],
                            tip="Every word wears it a little. Water slows that; rest gives some back."),
                    W.bars("voice", "Now", items=[("say", "She speaks", "fn:say"), ("hope", "Hope slipped in", "fn:hope"),
                                                  ("wet", "Throat still wet", "fn:wet"), ("rest", "Rest left", "fn:restg")], scope="slot"),
                    W.curve("worn", "If she goes on like this", src="fn:worn", xhi=3, yhi=1, xunit="h", marks=[(HOARSE_CAP, "let be", 2)], scope="slot"),
                    W.readout("cost", "What it costs her", rows=[("rate", "Wear", "fn:rate"), ("left", "Voice left for", "fn:left"),
                                                                 ("good", "It soothes", "fn:good")], scope="slot")]),
                W.note("word", "In the alcove", src="fn:word", scope="slot"), W.seq("out")],
            "machine": [
                W.flow("veins", "Speaking-veins", src="fn:veins",
                       nodes=[{"id": "mouth", "label": "Her voice", "x": 0, "y": 0.5, "kind": "bone"}, {"id": "horn", "label": "Horn", "x": 0.3, "y": 0.5, "kind": "bone"},
                              {"id": "root", "label": "Vein root", "x": 0.55, "y": 0.5, "kind": "gland"}]
                       + [{"id": "h%d" % (d + 1), "label": HALLS[d], "x": 0.95, "y": 0.12 + 0.38 * d, "kind": "gland"} for d in range(3)],
                       edges=[{"id": "in", "a": "mouth", "b": "horn", "res": "pneuma"}, {"id": "reed", "a": "horn", "b": "root", "res": "calm"}]
                       + [{"id": "v%d" % (d + 1), "a": "root", "b": "h%d" % (d + 1), "res": "calm"} for d in range(3)],
                       tip="A vein as bright as what it carries. A cut one is dark until a Wright knits it."),
                W.list("hear", "Who hears her", cols=[("hall", "Halls"), ("n", "Women"), ("ear", "The vein"), ("mood", "They are")], src="fn:hear"),
                W.map("travel", "Words on their way", decks=[1, 2, 3],
                      nodes=[{"id": "a", "label": "Alcove", "x": 0, "y": 1}] + [{"id": "n%d" % (d + 1), "label": HALLS[d], "x": 2, "y": d} for d in range(3)],
                      edges=[{"id": "e%d" % (d + 1), "a": "a", "b": "n%d" % (d + 1)} for d in range(3)], src="fn:travel"),
                W.strip("trail", "Hope in the last twelve lines", n=12, src="fn:trail", tip="The drum in the pipe has twelve staves, one a line. Dark: the script as written. Bright: her own words."),
                W.spark("quiet", "Calm, the last minute", src="fn:mean", n=60, every=1.0, marks=[(RESTLESS, "restless", 1)])],
            "hive": [
                W.meter("restless", "Halls restless", src="fn:restless", lo=0, hi=1, unit="h", marks=[(1.0, "she is replaced", 2)],
                        tip="A game hour of halls that will not settle, and the Cantor puts another voice in the seat."),
                W.curve("fade", "If she fell silent", src="fn:fade", xhi=12, yhi=1, xunit="", marks=[(RESTLESS, "restless", 1)],
                        tip="How the calm of the halls runs out without her, in quarters of a game hour.")],
            "tamper": [
                W.section("stumps", "Where the veins leave the wall", [
                    W.strip("whole", "Whole", n=3, labels=["Upper", "Crown", "Lower"], src="fn:cells", tip="Lit: the vein runs. Dark: it is cut."),
                    W.button("cut", "Cut the vein to the upper halls", w="a.cut1", arg=1),
                    W.button("cut", "Cut the vein to the crown halls", w="a.cut2", arg=2),
                    W.button("cut", "Cut the vein to the lower halls", w="a.cut3", arg=3)])]},
        verbs=[
            Verb("water", "care", label="Give her water", cd=20 * 60.0, when=lambda c: c.k.dry(c.H, c.dev),
                 tip="She drinks, and her voice wears more slowly for two game hours."),
            Verb("rest", "care", label="Rest her voice", when=lambda c: None if c.k.tired(c.H, c.hive, c.dev, c.now) else "She is silent.",
                 tip="The horn draws back for a game hour. The halls will hear nothing from her."),
            Verb("cut", "sabotage", label="Cut a vein", arg=ArgSpec.pick(lambda c: [d + 1 for d in reached(c.hive, c.dev)]), effect=KEY_CUT,
                 alarm=Alarm(now=0.0, found=0.03, why="noise", noise=("snap", 0.2)), when=lambda c: "Every vein is cut." if cut_bits(c.hive, c.dev) == 7 else None,
                 tip="That deck hears neither the script nor her hope until a Wright mends it."),
            Verb("cowl", "release", on="slot", label="Lift the shell", when=lambda c: "The shell is up." if c.v["cowl"] else None),
            Verb("free", "release", on="slot", label="Open the cuffs", fx="free", when=lambda c: None if c.v["cowl"] else "Lift the shell first.")],
        seqs=[Seq("out", "release", on="slot", label="Free her", steps=[
            Step("cowl", done=lambda v: bool(v["cowl"]) or v["occ"] is None),
            Step("free", done=lambda v: v["occ"] is None, ready=lambda v: bool(v["cowl"]), why="Lift the shell first.")])],
        overload=True, exposure=("hoarse",), procedure=("s.on",), toll={"hoarse_rate": "fn:load", "resting": "fn:resting"},
        states={"resting": ("resting", 0), "open": ("shell up", 1)},
        cos=[Cos("vein", "color", "Vein glow", "#b69cff"), Cos("warm", "color", "Glow of her own words", "#ffd28a"),
             Cos("sheen", "range", "Veins of the shell", 0.5, lo=0, hi=1, step=0.05), Cos("hush", "range", "Whisper volume (what you hear)", 0.5, lo=0, hi=1, step=0.1)],
        presets={"Hive": {"vein": "#b69cff"}, "Pale": {"vein": "#c8d8ff"}, "Rose": {"vein": "#ffc8d8"}, "Ember": {"vein": "#ffb27a", "warm": "#fff0c0"}},
        looks={"lk_hue": "#b69cff"},
        logs={"phrase": "Through the veins: '{words}'", "hope": "Hope in the halls: {hall}", "rest": "Voice at rest one hour. Halls unattended.",
              "cut": "Vein to {hall} reads empty. Cause not found.", "mend": "Vein to {hall} knit. Hearing resumed.",
              "restless": "Halls restless one hour. Voice unsuitable. Replace.", "cowl": "Shell found raised. Lowered."})


def _mood(fear):
    return "quiet" if fear < 0.25 else "uneasy" if fear < 0.5 else "frightened" if fear < 0.75 else "in terror"

