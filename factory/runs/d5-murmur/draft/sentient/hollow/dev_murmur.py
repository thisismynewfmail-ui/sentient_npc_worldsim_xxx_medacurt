"""The Murmur Conduit (WP-D5.3).  UNTESTED DRAFT of the first builder: it compiles, nothing of it has been run.
One woman speaks into a horn of bone; veins in the walls carry her voice to three decks.  The hive gives her soft words to
repeat; what she really says is hers.  Its procedure is closed in form: one long step equals many short ones."""
import zlib

from ..core.rng import clamp
from . import kindspec as KS
from .devices import Kind, private, register, set_private

GH = KS.GAME_HOUR                      # 50 clock seconds
GAP = 8.0                              # clock seconds of speech from phrase to phrase (each moved by up to 1 s: 6-10)
SAY_RT = 6.0                           # real seconds between two lines said aloud (the clock may run 60 times as fast)
HOARSE_H, HOARSE_STOP, HEAL_H = 0.08, 0.6, 0.02
HOPE_K = 0.625                         # calm x (1 - 0.625 hope): -0.25 of 0.4 when all her words are her own
HOPE_BG, SILENCE_BG = 0.1, 0.1         # the row's bg
REST_S = 1.0 * GH                      # "Rest her voice": one game hour
DECKS = (1, 2, 3)
CALM_WANT = 0.35                       # the hive's ear: under this a whole-veined deck counts as restless (to be tuned)


def num(v, d=0.0):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and v == v and abs(v) != float("inf") else d


def jitter(dev_id, k):
    """The k-th phrase's own delay, -1..1 s: a hash, so the same phrase falls at the same moment however long the step."""
    return (zlib.crc32(("%s:%d" % (dev_id, k)).encode()) % 2001) / 1000.0 - 1.0


def phrases(dev_id, spk):
    """How many phrases have been said after spk seconds of speech."""
    k = max(0, int((spk + 1.0) // GAP))
    while GAP * (k + 1) + jitter(dev_id, k + 1) <= spk:
        k += 1
    while k > 0 and GAP * k + jitter(dev_id, k) > spk:
        k -= 1
    return k


def voice_q(med, fear=None):
    """How well her voice carries, 0..1.2: a trained voice more, a raw or a frightened one less.  1.0 for a rested woman
    whose grade is not known (grade.voice reads 0.5)."""
    g = num((med.get("grade") or {}).get("voice"), 0.5)
    q = (0.6 + 0.8 * g) * (1.0 - 0.35 * (clamp(num(med.get("hoarse")) / HOARSE_STOP)) ** 2)
    return q * (1.0 - 0.5 * clamp((num(fear) - 0.4) / 0.6)) if fear is not None else q


@register
class Murmur(Kind):
    kind = "murmur"

    def st0(self, dev):
        return {"ph": 0, "hope": 0.0, "cut": 0}

    # ---------------------------------------------------------------------------------------------- what is true now
    def resting(self, dev, now):
        return num(private(dev, "rest_t")) > now

    def on(self, dev):
        from . import economy as ECO
        return bool(ECO.running(dev)) and not dev.get("broken")

    def wills(self, ah):
        """Her two choices, 0..1 (the one call site of each flag: tick, bg, eco_units and vals all come here)."""
        return KS.will(ah, "hope", HOPE_BG), KS.will(ah, "silence", SILENCE_BG)

    def speaking(self, dev, med, now):
        return self.on(dev) and not self.resting(dev, now) and num(med.get("hoarse")) < HOARSE_STOP

    # ------------------------------------------------------------------------------------- the one step, tick and bg alike
    def step(self, dev, med, thirst, silence, dtc, now):
        """dtc clock seconds: (phrases said, hoarseness).  A dry throat wears faster; a quiet one heals slowly."""
        h = dtc / GH
        if not self.speaking(dev, med, now):
            med["hoarse"] = round(clamp(num(med.get("hoarse")) - HEAL_H * h), 6)
            return 0
        talk = 1.0 - silence
        rate = HOARSE_H * talk * (1.0 + 1.0 * clamp((num(thirst) - 0.25) / 0.75))
        med["hoarse"] = round(min(HOARSE_STOP, num(med.get("hoarse")) + rate * h - HEAL_H * h * silence), 6)
        spk0 = num(private(dev, "spk"))
        spk = spk0 + dtc * talk
        set_private(dev, "spk", round(spk, 6))
        dev["st"]["ph"] = phrases(dev["id"], spk) % 1000
        return phrases(dev["id"], spk) - phrases(dev["id"], spk0)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        med = n.d.setdefault("med", {})
        hope, silence = self.wills(ah)
        h0 = num(med.get("hoarse"))
        k = self.step(dev, med, getattr(n.body, "thirst", 0.0), silence, dtc, now)
        dev["st"]["hope"] = round(hope, 3)
        ev = []
        if k > 0:
            self.say(H, hive, dev, n, ah, hope, now)
            if self.heard(H, hive, dev, dev["occ"][slot], voice_q(med, n.mind.emotions.get("fear", 0.0)), hope, k, now):
                ev.append("answer")
        if h0 < 0.45 <= num(med.get("hoarse")):
            ev.append("dry")
        return ev + self.owed(dev)

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        hope, silence = self.wills(None)
        med = sm.setdefault("med", {})
        k = self.step(dev, med, num(sm.get("thirst")), silence, dtc, now)
        dev["st"]["hope"] = round(hope, 3)
        if k > 0:
            self.heard(H, hive, dev, nid, voice_q(med), hope, k, now)

    # -------------------------------------------------------------------------------------------------- the words
    def say(self, H, hive, dev, n, ah, hope, now):
        """One phrase aloud: the hive's words, or - as often as she dares - her own."""
        from . import captive_lines as CL
        from . import captive_mind as CM
        t = H.s.tick_n * 0.05
        if t - num(private(dev, "say_rt"), -1e9) < SAY_RT or not CM.may_speak(H, n, now, CM.EVENT_GAP):
            return
        own = (zlib.crc32(("%s|%d" % (dev["id"], dev["st"]["ph"])).encode()) % 1000) / 1000.0 < hope
        cm = (getattr(n, "ahold_rt", None) or {}).get("cm_state") or {}          # TODO: the real name of her passing state (CM._cm(n))
        text = CL.pick(H.s.npcs, "murmur.hope" if own else "murmur.speak", n, **CM._fmt(H, n, CM._cm(n) if hasattr(CM, "_cm") else cm, ah))
        if not text:
            return
        set_private(dev, "say_rt", t)
        set_private(dev, "says", text)
        H.s.npcs.say(n, text)
        CM.spoke(H, n, now)
        H.devices.log(dev, "phrase", "info", words=text)

    def heard(self, H, hive, dev, src, q, hope, k, now):
        """What k phrases do to the women who hear them (in the world, awake, on a deck whose vein is whole).  True when one
        of them grew calm by it.  TODO: devices AND pens; pick the list from ambient's / captive_mind's own helper."""
        return False

    # ------------------------------------------------------------------------------------------------- the veins
    def cuts(self, dev):
        """{deck: {"by", "t", "held"}} - the cuts as the kind remembers them (its st.cut is their picture)."""
        return private(dev, "cuts") or {}

    def paint(self, dev, cuts):
        set_private(dev, "cuts", cuts)
        dev["st"]["cut"] = sum(1 << (int(d) - 1) for d in cuts)

    def reconcile(self, H, hive, dev, now):
        """Each cut holds off its own deck, whatever the panel's effect did (needs.md 1); a cut whose hold is gone was mended."""
        from . import economy as ECO
        holds = [x for x in (hive.get("eco") or {}).get("hold", []) if x.get("line") == "calm" and x.get("dev") == dev["id"]]
        cuts = {str(d): dict(c) for d, c in self.cuts(dev).items()}
        mended = False
        for d, c in list(cuts.items()):
            has = any(x.get("deck") == int(d) - 1 for x in holds)
            if not has and c.get("held"):
                del cuts[d]
                mended = True
            elif not has:
                ECO.sabotage(H, hive, dev, "cut", c.get("by"), now=now, arg=int(d))         # (arg: the deck 1..3; the hold keeps its index 0..2)
                c["held"] = True
            else:
                c["held"] = True
        for x in holds:
            if str(int(x.get("deck", -1)) + 1) not in cuts:
                hive["eco"]["hold"].remove(x)
        self.paint(dev, cuts)
        if mended:
            self.owe(dev, "mended")

    def service(self, H, hive, dev, by, now):
        """A wright mends every vein (called by the service chore before the economy's own mend)."""
        if self.cuts(dev):
            self.paint(dev, {})
            self.owe(dev, "mended")
        return True

    def owe(self, dev, word):
        set_private(dev, "owed", ((private(dev, "owed") or []) + [word])[-4:])

    def owed(self, dev):
        w = private(dev, "owed") or []
        if w:
            set_private(dev, "owed", [])
        return list(w)

    # ------------------------------------------------------------------------------------------------ the economy
    def eco_reach(self, hive, dev):
        return list(DECKS)

    def eco_units(self, hive, dev, res, occ):
        """Her calm: voice x (1 - 0.625 hope) x (1 - silence).  (economy.workers leaves running and failing to the kind.)"""
        now = num(private(dev, "work_t"))
        tot = 0.0
        for e in occ:
            med = e.get("med") or {}
            if e.get("failing") or not self.speaking(dev, med, now):
                continue
            hope, silence = self.wills(e.get("ah") if e.get("world") else None)
            tot += voice_q(med) * (1.0 - HOPE_K * hope) * (1.0 - silence)
        return tot

    def work(self, H, hive, dev, dtc, now):
        set_private(dev, "work_t", now)
        self.reconcile(H, hive, dev, now)
        occ = [o for o in dev.get("occ") or () if o]
        if not occ or not self.on(dev) or self.resting(dev, now):
            return False
        # the hive's ear: the halls whose veins are whole, and nothing else
        line = ((hive.get("eco") or {}).get("line") or {}).get("calm") or [1.0, 1.0, 1.0]        # [deck 1, deck 2, deck 3]
        ears = [num(line[d - 1], 1.0) for d in DECKS if str(d) not in self.cuts(dev)]
        r = num(private(dev, "restless")) + (dtc / GH if ears and min(ears) < CALM_WANT else -0.5 * dtc / GH)
        if r >= 1.0:
            from . import cantor as CANTOR
            CANTOR.note(hive, occ[0], "restless_h", 1.0, now=now)
            r = 0.0
        set_private(dev, "restless", round(max(0.0, r), 6))
        return True

    # -------------------------------------------------------------------------------------------- the player's verbs
    def do_water(self, H, hive, dev, slot, arg, by, conn):
        n = H.s.npcs.active.get(dev["occ"][0])
        if n is None:
            return "She is not here to drink."
        n.body.thirst = max(0.0, n.body.thirst - 0.3)
        self.owe(dev, "water")
        return True

    def do_rest(self, H, hive, dev, slot, arg, by, conn):
        set_private(dev, "rest_t", H.now() + REST_S)
        self.owe(dev, "rest")
        return True

    def do_cut(self, H, hive, dev, slot, arg, by, conn):
        d = str(arg)
        cuts = {k: dict(c) for k, c in self.cuts(dev).items()}
        if d not in ("1", "2", "3"):
            return "No such vein."
        if d in cuts:
            return "That vein is cut already."
        cuts[d] = {"by": by, "t": round(H.now(), 1), "held": False}
        self.paint(dev, cuts)
        self.owe(dev, "cut")
        return True

    def do_cowl(self, H, hive, dev, slot, arg, by, conn):
        set_private(dev, "cowl_up", True)
        self.owe(dev, "cowl")
        return True

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        for k, v in (("spk", 0.0), ("cowl_up", False), ("rest_t", 0.0), ("restless", 0.0), ("says", ""), ("owed", [])):
            set_private(dev, k, v)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        self.on_enter(H, hive, dev, slot, n, None, H.now())
        dev["st"].update(ph=0, hope=0.0)

    # --------------------------------------------------------------------------------------------------- her mind
    def scores(self, c, d, cm, now):
        h = num(c.get("hoarse"))
        return {"speak": 0.55 + 0.2 * c.get("disciplined", 0.0), "hope": 0.5 * d["resist"] + 0.5 * c.get("kind", 0.0) + 0.3 * num(cm.get("hope")),
                "hoarse": 1.4 * clamp((h - 0.35) / 0.25) if h > 0.35 else -1.0}

    def body_text(self, n, now):
        h = num((n.d.get("med") or {}).get("hoarse"))
        if h > 0.45:
            return "Your voice is nearly gone; every word scrapes."
        return "Your throat is dry and raw from speaking." if h > 0.2 else "Your voice is still your own, and the walls carry it."


# ------------------------------------------------------------------------------------------------------ the panel
# CONTROLS 4.2.10.  UNTESTED: never compiled.  The player can never speak through it: there is no verb for it, by design.
def _vals(self, H, hive, dev, slot, n, sm):
    now, nid = H.now(), (dev.get("occ") or [None])[0]
    med = ((n.d.get("med") if n is not None else (sm or {}).get("med")) or {}) if nid else {}
    calm = (((hive or {}).get("eco") or {}).get("line") or {}).get("calm") or [0.0, 0.0, 0.0]
    cuts, live = self.cuts(dev), bool(nid) and self.speaking(dev, med, now)
    hope, silence = self.wills((n.d.get("ahold") if n is not None else None)) if nid else (0.0, 0.0)
    out = {"speaking": live and silence < 0.5, "resting": bool(nid) and self.resting(dev, now), "cowl": bool(private(dev, "cowl_up")),
           "says": (private(dev, "says") or "...") if live else "", "held_s": 0.0,
           "hoarse": round(num(med.get("hoarse")), 3), "hoarse_rate": round(HOARSE_H * (1.0 - silence), 4) if live else 0.0,
           "whole": [str(d) for d in DECKS if str(d) not in cuts]}
    for d in DECKS:
        out["calm%d" % d] = round(num(calm[d - 1]), 3)
        out["vein%d" % d] = "cut" if str(d) in cuts else "whole"
    out["veins"] = {"e": {"v%d" % d: 0.0 if str(d) in cuts else (1.0 if live else 0.1) for d in DECKS}, "n": {}}
    return out


def _exposure(self, H, hive, dev, slot, n, sm):
    v = self.vals(H, hive, dev, slot, n, sm)
    return {"hoarse": v["hoarse_rate"], "held_s": v["held_s"]}        # TODO: "held_s" is what is LEFT of her session (panel's own)


Murmur.vals = _vals
Murmur.exposure = _exposure


def table():
    from . import panel as P
    from .panel import Alarm, ArgSpec, Cos, Seq, Step, Verb
    from .panel import Wd as W
    return P.Controls(
        head=[W.bars("calm", "Calm", items=[("d1", "Deck 1", "fn:calm1"), ("d2", "Deck 2", "fn:calm2"), ("d3", "Deck 3", "fn:calm3")], lo=0, hi=1)],
        tabs={"held": [W.readout("says", "What she says", rows=[("says", "She says", "fn:says")]),
                       W.meter("hoarse", "Hoarseness", "med.hoarse", 0, HOARSE_STOP, marks=[(0.3, "raw"), (0.6, "gone")]), W.seq("out"),
                       W.button("water"), W.button("rest")],
              "machine": [W.flow("veins", "Speaking-veins", nodes=[("horn", "Horn"), ("d1", "Deck 1"), ("d2", "Deck 2"), ("d3", "Deck 3")],
                                 edges=[{"id": "v%d" % d, "a": "horn", "b": "d%d" % d, "res": "calm"} for d in DECKS], src="fn:veins")],
              "tamper": [W.button("cut")]},
        verbs=[Verb("water", "care", label="Give her water", cd=20 * 60.0, when=lambda c: "Nobody sits here." if c.empty else None),
               Verb("rest", "care", label="Rest her voice", when=lambda c: "Nobody sits here." if c.empty else None if c.v["speaking"] else "She is silent."),
               Verb("cut", "sabotage", label="Cut a vein", effect="line_zero:calm@deck:0", noise=("snap", 0.2), alarm=Alarm(found=0.03),
                    arg=ArgSpec.pick(lambda c: c.v["whole"]), when=lambda c: None if c.v["whole"] else "Every vein is cut."),
               Verb("cowl", "release", on="slot", label="Lift the cowl", when=lambda c: "It is up." if c.v["cowl"] else None),
               Verb("free", "release", on="slot", label="Open the cuffs", fx="free", when=lambda c: None if c.v["cowl"] else "Lift the cowl first.")],
        seqs=[Seq("out", "release", on="slot", label="Free her", steps=[
            Step("cowl", done=lambda v: v["cowl"]),
            Step("free", done=lambda v: v["occ"] is None, ready=lambda v: v["cowl"], why="Lift the cowl first.")])],
        overload=True, exposure=("hoarse", "held_s"),
        cos=[Cos("vein", "color", "Vein glow", "#c8d8ff")], presets={"Hive": {"vein": "#c8d8ff"}, "Rose": {"vein": "#ffc8d8"}},
        logs={"phrase": "Through the veins: '{words}'", "hope": "Hope in the halls: {hall}"})
