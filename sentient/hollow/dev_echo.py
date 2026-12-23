"""The Echo Cistern (docs/hollow.md "echo"; design 7.13): a tall bell of dark glass over a woman seated upright on a low
bone seat, her hands in her lap, her head level; a resonator plate rests at the side of her jaw (never at the throat,
nothing at her mouth: her mouth moves only when she speaks).  It makes her speak - every SPEAK_EVERY clock seconds a
line is drawn out of her, aloud, calling the people she loves by name - and over about VOICE_H game hours it learns and
keeps her voice: med.voice, her record's taken.voice, and every lure profile the Memory Loom read from her
(hive["lures"], kin_of == her id) can now be called in her voice by a Mask.  Her mind may hold her voice back
(ah["silence"] 0..1): the plate gets less of it, more slowly - and the hive waits HOLD_H game hours for it at most, so a
woman who holds back about half of hers until then keeps it.

The session lives on the device record (dev["sess"][slot]) so it runs on out of the world (bg; her record is loaded once,
when it ends - through the background's own queue in a factory hive: background.io, a few records a beat).

The panel (Echo.controls, CONTROLS 4.4.10).  The bell's dial muffles it: fewer lines forced out of her, her voice learned
more slowly, and not a moment longer under the bell for it (audit F4: her session's end drops to when it would have been
through at the hive's setting).  A voice not learned to its end by then is never kept, and she is not sent back for it:
she counts as heard (taken.voice "part": her exit and the kind's gate in a factory hive read it - never med.voice, which
would hand the Masks a voice nobody has).  The bell's reed cracked (dev.proc.reed), what it learns is a rattle: no voice is
kept while it is - the hive hears that when it plays one back, and its Wright sets a new reed (its service, or unseen
after WRIGHT_S).  The plate and her own mind share one voice: no line is drawn over a word of hers (captive_mind.may_speak).
"""
import random

from ..core import errors
from ..core.rng import clamp
from ..life.memory import GAME_HOUR
from . import HOLLOW_GREEN
from . import economy as ECO
from . import panel as P
from . import panel_text as T
from .devices import register, found, hive_hand
from .dev_basic import Echo as _Echo
from .dev_cradle import f_, wright_round
from .dev_loom import _power, halted
from .dev_memory import session_of, no_longer
from .panel import Wd as W

VOICE_H = 1.0          # game hours to keep a voice, unresisted
HOLD_H = 1.5           # ... and how long the hive waits for one at most (its row's session)
SILENCE_K = 0.7        # a voice held back fully slows it this much
BG_SILENCE = 0.25      # (out of sight she still holds a little back)
SPEAK_EVERY = 30.0     # clock seconds between two forced lines (longer while she holds her voice back) ...
SPEAK_RT = 8.0         # ... and real seconds (whatever the clock's speed)
SAID_MAX = 6           # the last lines it drew out of her, on the panel


def _sess(dev, slot, nid, now):
    ss = dev.get("sess")
    k = int(dev.get("slots", 1) or 1)
    if not isinstance(ss, list) or len(ss) != k:
        ss = dev["sess"] = [None] * k
    s = ss[slot] if 0 <= slot < k else None
    if not isinstance(s, dict) or s.get("nid") != nid:
        s = {"nid": nid, "p": 0.0, "t": round(now, 1), "say_t": round(now, 1), "done": False}
        if 0 <= slot < k:
            ss[slot] = s
    return s


def cracked(dev):
    """Is the bell's reed cracked (a hand's: until a Wright has set a new one)?"""
    return (dev.get("proc") or {}).get("reed") is not None


def pace(hive, dev, s, silence, dial=None):
    """The share of her voice the plate learns in a game hour: the hive's power, the bell's dial (or `dial`: 1.0, the
    hive's own setting), her will holding it back; none once it is through."""
    if (s or {}).get("done"):
        return 0.0
    d = P.dial(dev, "bell") if dial is None else dial
    return _power(hive, dev) * d * (1.0 - SILENCE_K * clamp(f_(silence))) / VOICE_H


def _ready(H, n, key, gap):
    """At least `gap` real seconds since her last `key` (a floor a fast clock cannot shorten; kept on the hold's runtime
    dict, never saved)."""
    rt = getattr(n, "ahold_rt", None)
    if not isinstance(rt, dict):
        return True
    t = H.s.tick_n * 0.05
    last = rt.get(key)
    if last is not None and 0.0 <= t - last < gap:
        return False
    rt[key] = t
    return True


def mark_lures(hive, nid):
    """Every lure profile read from her can be called in her voice now.  Returns how many."""
    k = 0
    for lp in (hive.get("lures") or {}).values():
        if isinstance(lp, dict) and lp.get("kin_of") == nid:
            lp["voice"] = True
            k += 1
    return k


def kin_name(H, hive, n):
    """A name she calls out: one of the women read from her (the hive's lure profiles), else someone she loves."""
    for lp in (hive.get("lures") or {}).values():
        if isinstance(lp, dict) and lp.get("kin_of") == n.id and lp.get("name"):
            return lp["name"]
    idx = H.s.npcs.index
    best = None
    for oid, r in (n.mind.rel or {}).items():
        if not isinstance(r, dict):
            continue
        sm = idx.get(oid)
        if not sm or not sm.get("alive") or not sm.get("first"):
            continue
        try:
            w = (1.0 if r.get("kin") else 0.0) + float(r.get("like", 0.0) or 0.0)
        except (TypeError, ValueError):
            continue
        if w > 0.4 and (best is None or w > best[0]):
            best = (w, sm["first"])
    return best[1] if best else None


@register
class Echo(_Echo):

    # -- the panel (CONTROLS 4.4.10) ----------------------------------------------------------------------------------
    controls = P.Controls(
        head=[W.gauge("voice", "Her voice", src="fn:voice", lo=0, hi=1, dec=2, marks=[(1.0, "kept", 2)],
                      tip="How much of her voice the bell has learned.")],
        tabs={
            "held": [W.section("plate", "The plate at her jaw", [
                        W.readout("does", "The plate", rows=[("now", "Now", "fn:does"), ("lines", "Lines drawn out of her", "fn:lines"),
                                                              ("kept", "Her voice kept", "fn:kept_in")], scope="slot"),
                        W.meter("silence", "Her silence", src="fn:silence", lo=0, hi=1, dec=2, scope="slot",
                                tip="Her will in front of her voice: the plate gets less of it, more slowly.")]),
                     W.list("said", "What it made her say", cols=[("line", "She said")], src="fn:said", max=SAID_MAX, scope="slot",
                            tip="None of it is hers.")],
            "machine": [W.readout("bell_s", "The bell", rows=[("glass", "The glass", "fn:glass"), ("reed", "Its reed", "fn:reed_s"),
                                                               ("every", "A line every", "fn:every")]),
                        W.wave("ring", "What rings in it", src="fn:ring", shape="breath"),
                        W.flow("way", "Where her voice goes",
                               nodes=[{"id": "her", "label": "her", "x": 0.08, "y": 0.65}, {"id": "plate", "label": "the plate", "x": 0.36, "y": 0.35},
                                      {"id": "bell", "label": "the bell", "x": 0.64, "y": 0.35}, {"id": "masks", "label": "the Masks", "x": 0.92, "y": 0.65}],
                               edges=[{"id": "e1", "a": "her", "b": "plate", "res": "nerve"}, {"id": "e2", "a": "plate", "b": "bell", "res": "nerve"},
                                      {"id": "e3", "a": "bell", "b": "masks", "res": "nerve"}], src="fn:way"),
                        W.spark("voice_s", "Learned", src="fn:voice", lo=0, hi=1, every=2.0)],
            "hive": [W.list("calls", "Whom it can call, and in whose voice", cols=[("to", "It calls"), ("who", "In the voice of")],
                            src="fn:calls", tip="Every one of them would come.")]},
        dials=[P.Dial("bell", "Muffle the bell", unit="x", hive=1.0, lim=0.3, step=0.05, apply="scale_session",
                      effect="Fewer lines are forced out of her; it learns her voice more slowly.")],
        verbs=[
            P.Verb("free", "release", on="slot", label="Lift the bell", fx="free", tip="Her words are her own again."),
            P.Verb("reed", "sabotage", label="Crack the bell's reed", effect="stale:voice", alarm=P.Alarm(found=0.05, why="noise"),
                   when=lambda c: "It is cracked already." if c.v["cracked"] else None if c.v["running"] else "Nothing to spoil.",
                   tip="No voice is kept until the hive sets a new reed.")],
        overload=True,
        cos=[P.Cos("bell", "color", "Bell glow", HOLLOW_GREEN)],
        presets={"Hive": {"bell": HOLLOW_GREEN}, "Drowned chapel": {"bell": "#7fd0ff"}},
        logs={"spoke": "{name} was made to speak", "kept": "{name}'s voice was kept", "reed": "The bell's reed cracked",
              "rattle": "{name}'s voice came back a rattle", "eased": "{name} was let be, her voice not kept",
              "mended": "A new reed was set in the bell"},
        states={"speaking": ("drawing her voice", 1), "kept": ("her voice is kept", 1), "heard": ("she is heard out", 0),
                "rattle": ("the reed rattles", 2)},
        exposure=("voice",), procedure=("st.on",))

    def lamp(self, H, hive, dev):
        nid = next((o for o in dev.get("occ") or () if o), None)
        if dev.get("broken") or dev.get("fault") or halted(dev):
            return None
        if cracked(dev):
            return "rattle"
        if nid is None or _power(hive, dev) <= 0.0:
            return None
        s = session_of(dev, 0, nid) or {}
        return "speaking" if not s.get("done") else "heard" if s.get("lost") or f_(s.get("p")) < 1.0 else "kept"

    def _silence(self, n):
        return clamp(f_((n.d.get("ahold") or {}).get("silence"))) if n is not None else BG_SILENCE

    def exposure(self, H, hive, dev, slot, n, sm):
        """The share of her voice the bell learns in the hour ahead, or by her projected exit (audit F4) - none of it is
        kept behind a cracked reed."""
        nid = n.id if n is not None else dev["occ"][slot]
        s = session_of(dev, slot, nid) or {}
        if s.get("lost") or cracked(dev):
            return {"voice": 0.0}
        return {"voice": min(max(0.0, 1.0 - f_(s.get("p"))),
                             pace(hive, dev, s, self._silence(n)) * P.span_s(H, hive, dev, slot, self, n, sm) / GAME_HOUR)}

    def exit_t(self, H, hive, dev, slot, n, sm):
        """When it will have learned her voice at the pace it has now (a goal session: audit F4); None - her session's own
        end - for one through, or without power."""
        nid = n.id if n is not None else dev["occ"][slot]
        s = session_of(dev, slot, nid) or {}
        r = pace(hive, dev, s, self._silence(n))
        return None if r <= 1e-9 else H.now() + max(0.0, 1.0 - f_(s.get("p"))) / r * GAME_HOUR

    def scale_session(self, H, hive, dev, slot, p, old, new):
        """The bell muffled: no longer under it for that (audit F4), and the next line it is about to draw later with it."""
        now = H.now()
        for i, nid in enumerate(dev.get("occ") or ()):
            if not nid:
                continue
            s = _sess(dev, i, nid, now)
            no_longer(H, nid, s["p"], pace(hive, dev, s, self._silence(H.s.npcs.active.get(nid)), dial=1.0))
            s["say_t"] = round(f_(s.get("say_t"), now) + SPEAK_EVERY * (1.0 / max(0.05, f_(new, 1.0)) - 1.0 / max(0.05, f_(old, 1.0))), 1)

    def vals(self, H, hive, dev, slot, n, sm):
        now = H.now()
        occ = dev.get("occ") or []
        slot = slot if isinstance(slot, int) and 0 <= slot < len(occ) else 0
        nid = n.id if n is not None else occ[slot] if occ else None
        n = n if n is not None else H.s.npcs.active.get(nid) if nid else None
        s = (session_of(dev, slot, nid) or {"nid": nid, "p": 0.0}) if nid else {}
        p, silence = clamp(f_(s.get("p"))), self._silence(n) if nid else 0.0
        pw, bell, broke = _power(hive, dev), P.dial(dev, "bell"), cracked(dev)
        lost, through = bool(s.get("lost")) or (broke and not s.get("done")), bool(s.get("done"))
        r = pace(hive, dev, s, silence) if nid else 0.0
        speaks = bool(nid) and pw > 0.0 and not (n is not None and n.body.unconscious)
        ring = clamp(pw * bell / (1.0 + silence)) if speaks else 0.0
        idx, lures = H.s.npcs.index, hive.get("lures") or {}
        calls = sorted((str(lp.get("name")), P.first_name(idx.get(lp.get("kin_of")) or "someone"))
                       for lp in lures.values() if isinstance(lp, dict) and lp.get("voice") and lp.get("name"))
        out = {"voice": round(p, 3) if nid else 0.0, "running": bool(nid) and not through, "cracked": broke, "through": through,
               "rate": round(2.0 * clamp(pw / (1.0 + silence) / 2.0), 3),
               "glass": "dark: no power" if pw <= 0.0 else "empty, and listening" if not nid else "ringing" if ring > 0.0 else "still",
               "reed_s": "cracked: it rattles" if broke else "whole",
               "every": T.held_words(SPEAK_EVERY / bell) if pw > 0.0 else "no line at all",
               "ring": {"hz": round(0.9 * ring, 2), "amp": round(0.9 * ring, 2), "ph0": 0.0},
               "way": {"e": {"e1": round(ring, 2), "e2": round(ring, 2), "e3": 0.0 if lost or not (through and p >= 1.0) else round(ring, 2)},
                       "n": {"her": 1 if ring > 0.0 else 0, "bell": 2 if broke else 0}},
               "calls": [{"to": to, "who": who} for to, who in calls[:12]],
               "does": None, "lines": None, "kept_in": None, "silence": None, "said": None}
        if not nid:
            return out
        out["silence"] = round(silence, 2)
        out["does"] = ("still: it has no power" if pw <= 0.0 else "waiting: she is out cold" if not speaks
                       else "drawing words out of her" if silence <= 0.5 else "drawing, and she holds")
        out["lines"] = int(f_(s.get("n")))
        out["kept_in"] = ("yes" if through and p >= 1.0 and not s.get("lost") else "no: it rattles" if lost else "no: let be" if through
                          else "in %s" % T.held_words((1.0 - p) / r * GAME_HOUR) if r > 1e-9 else "not while it is still")
        out["said"] = [{"line": str(x)[:120]} for x in reversed(s.get("said") or ())]
        return out

    # -- the player's hand --------------------------------------------------------------------------------------------
    def do_reed(self, H, hive, dev, slot, arg, by, conn):
        p = dev.setdefault("proc", {})
        p["reed"] = p["halt_t"] = round(H.now(), 1)
        for i, nid in enumerate(dev.get("occ") or ()):
            s = session_of(dev, i, nid)
            if s is not None and not s.get("done"):
                s["lost"] = True
        P.logged(H, dev, "reed", 2)
        return None

    # -- the hive's own hand ------------------------------------------------------------------------------------------
    def _new_reed(self, H, dev):
        p = dev.get("proc") or {}
        if p.pop("reed", None) is None:
            return False
        p.pop("stale", None)
        p.pop("halt_t", None)
        P.logged(H, dev, "mended", 0)
        H.devices.touch(dev)
        return True

    def retune(self, H, hive, dev, by):
        """The hive's service: the bell rings as the hive wants it again, and a cracked reed is replaced (a voice it was
        learning meanwhile stays a rattle)."""
        moved = bool(super().retune(H, hive, dev, by))
        return (hive_hand(H, hive, by) and self._new_reed(H, dev)) or moved

    def st0(self, dev):
        return {"on": False}

    # -- in the world -------------------------------------------------------------------------------------------------
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        s = _sess(dev, slot, n.id, now)
        ah["voice_p"] = round(s["p"], 3)

    def _known(self, hive, nid, s, med, tk):
        """Learned already (another session's, before she was moved), or heard out: nothing more of her voice to take."""
        if s.get("done") or f_(s.get("p")) > 0.0:
            return bool(s.get("done"))
        if med.get("voice"):
            s.update(p=1.0, done=True)
            mark_lures(hive, nid)
        elif (tk or {}).get("voice"):
            s.update(done=True)
        return bool(s.get("done"))

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        s = _sess(dev, slot, n.id, now)
        self._known(hive, n.id, s, n.d.setdefault("med", {}), n.d.get("taken"))
        h = max(0.0, float(dtc)) / GAME_HOUR
        silence = clamp(float(ah.get("silence", 0.0) or 0.0))
        pw, bell = _power(hive, dev), P.dial(dev, "bell")
        evs = []
        if not s["done"]:
            s["lost"] = bool(s.get("lost")) or cracked(dev)
            s["p"] = round(min(1.0, float(s["p"]) + pace(hive, dev, s, silence) * h), 7)
        ah["voice_p"] = round(s["p"], 4)
        # (the plate makes her speak as long as she is under the bell, her voice kept or not)
        if pw > 0 and not n.body.unconscious and now - float(s.get("say_t", now)) >= SPEAK_EVERY * (1.0 + silence):
            from . import captive_mind as CM
            if CM.may_speak(H, n, now) and _ready(H, n, "echo_say", SPEAK_RT):   # (one voice: never over a word of her own)
                # (a muffled bell draws fewer: its next one is due that much later - the mind's own words wait for it)
                s["say_t"] = round(now + SPEAK_EVERY * (1.0 / max(0.05, bell) - 1.0), 1)
                if silence > 0.5 and random.random() < silence * 0.6:
                    evs.append("silence")                    # she holds it in, this time
                else:
                    try:
                        text = self.line(H, hive, n)
                        H.s.npcs.say(n, text)
                        CM.spoke(H, n, now)              # (one voice: her mind says nothing over the plate's line)
                        s["said"] = (list(s.get("said") or ()) + [str(text)[:120]])[-SAID_MAX:]
                        s["n"] = int(f_(s.get("n"))) + 1
                        if s["n"] == 1:
                            P.logged(H, dev, "spoke", 1, name=P.first_name(n))
                    except Exception:
                        errors.report("the Echo Cistern: a forced line", who=n.id)
                    evs.append("speak")
        if s["p"] >= 1.0 and not s["done"]:
            s["done"] = True
            if s.get("lost"):
                self._heard(H, hive, dev, n.id, n, H.s.npcs.index.get(n.id), "rattle")
            else:
                self._kept(H, hive, dev, n)
                evs.append("voice")
        return evs

    def line(self, H, hive, n):
        """What the plate draws out of her (captive_lines' "echo.speak", with a loved one's name)."""
        kin = kin_name(H, hive, n)
        try:
            from . import captive_lines as CL
        except ImportError:
            CL = None
        if CL is not None:
            try:
                return CL.pick(H.s.npcs, "echo.speak", n, kin=kin)
            except Exception:
                errors.report("the Echo Cistern: the line tables", who=n.id)
        return ("%s... is that you?... can you hear me?..." % kin) if kin else "Is anyone there?... can anyone hear me?..."

    def _kept(self, H, hive, dev, n):
        n.d.setdefault("med", {})["voice"] = True
        tk = n.d.get("taken")
        if isinstance(tk, dict):
            tk["voice"] = True
        sm = H.s.npcs.index.get(n.id)
        if sm is not None:
            sm.setdefault("med", {})["voice"] = True
            if isinstance(sm.get("taken"), dict):
                sm["taken"]["voice"] = True
        k = mark_lures(hive, n.id)
        P.logged(H, dev, "kept", 1, name=P.first_name(n))
        H.log("The Echo Cistern of %s kept %s's voice (%d to call with it)." % (hive.get("name", "a hive"), n.name, k),
              hive.get("id"))

    def _heard(self, H, hive, dev, nid, n, sm, how):
        """Her session over with no voice kept - let be before it was learned ("eased"), or learned through a cracked reed
        ("rattle": the hive plays it back, and hears what was done to its bell).  She counts as heard: moved on, and never
        sent back for it (taken.voice "part", in her record and the index - never med.voice)."""
        if n is not None and isinstance(n.d.get("taken"), dict):
            n.d["taken"].setdefault("voice", "part")
        if isinstance(sm, dict) and isinstance(sm.get("taken"), dict):
            sm["taken"].setdefault("voice", "part")
        P.logged(H, dev, how, 0, name=P.first_name(n if n is not None else sm or nid))
        if how == "rattle":
            found(H, hive, dev, "reed", "hive")

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        """Her session's end on the clock before the bell has learned her voice (a muffled bell, her silence, the hive's
        power low): she counts as heard, no voice is kept (audit F4)."""
        s = session_of(dev, slot, nid)
        if s is not None and s.get("done"):
            return None
        if s is not None:
            s["done"] = True
        else:
            s = {"nid": nid, "p": 0.0}
        sm = sm if isinstance(sm, dict) else H.s.npcs.index.get(nid)
        self._heard(H, hive, dev, nid, n, sm, "rattle" if s.get("lost") else "eased")
        if n is None:
            self._owe(H, hive, dev, nid, s)
        return None

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        sm = H.s.npcs.index.get(n.id) or {}
        if isinstance(sm.get("med"), dict) and sm["med"]:
            n.d.setdefault("med", {}).update(sm["med"])
        ah["voice_p"] = round(_sess(dev, slot, n.id, now)["p"], 3)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        ss = dev.get("sess")
        if isinstance(ss, list) and 0 <= slot < len(ss):
            ss[slot] = None

    # -- out of the world ---------------------------------------------------------------------------------------------
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        s = _sess(dev, slot, nid, now)
        med = sm.setdefault("med", {})
        if self._known(hive, nid, s, med, sm.get("taken")):
            return
        s["lost"] = bool(s.get("lost")) or cracked(dev)
        s["p"] = round(min(1.0, float(s["p"]) + pace(hive, dev, s, BG_SILENCE) * max(0.0, float(dtc)) / GAME_HOUR), 7)
        if s["p"] < 1.0:
            return
        s["done"] = True
        if s["lost"]:
            self._heard(H, hive, dev, nid, None, sm, "rattle")
        else:
            med["voice"] = True
            if isinstance(sm.get("taken"), dict):
                sm["taken"]["voice"] = True
            mark_lures(hive, nid)
            P.logged(H, dev, "kept", 1, name=P.first_name(sm))
            H.log("The Echo Cistern of %s kept %s's voice." % (hive.get("name", "a hive"), sm.get("name") or nid), hive.get("id"))
        self._owe(H, hive, dev, nid, s)

    def _owe(self, H, hive, dev, nid, s):
        """Her record still to be marked as the index is (a session over out of the world): by the background's queue in a
        factory hive, a few records a beat (background.io; work() asks again while it is owed), in a v1 hive at once."""
        s["owe"] = True
        if ECO.is_v2(hive):
            from . import background as BG
            BG.io(H, hive, ("echo", nid), self._owed, H, nid, s, loads=1, writes=1)
        else:
            self._owed(H, nid, s)

    def _owed(self, H, nid, s):
        """Her record marked as her index mirror is: her voice kept, or she heard out.  (loads, writes) it did."""
        if not s.pop("owe", None):
            return 0, 0
        mgr = H.s.npcs
        sm = mgr.index.get(nid) or {}
        n = mgr.active.get(nid)
        rec = n.d if n is not None else mgr.load_record(nid)
        if rec is None:
            return 1, 0
        rec.setdefault("med", {}).update(sm.get("med") or {})
        tk, mark = rec.get("taken"), (sm.get("taken") or {}).get("voice")
        if isinstance(tk, dict) and mark is not None:
            tk["voice"] = mark
        if n is not None:
            return 0, 0
        mgr._write(rec)
        return 1, 1

    # -- the bell -----------------------------------------------------------------------------------------------------
    def work(self, H, hive, dev, dtc, now):
        """The bell's light: in a factory hive the machine's own switch (an empty bell waits for its next woman: the
        ledger and the hive's hands read it), in a v1 hive while a voice is learned.  An unseen Wright sets a new reed."""
        st = dev.setdefault("st", {})
        occ = dev.get("occ") or []
        pw = _power(hive, dev)
        on = False
        for slot, nid in enumerate(occ):
            s = session_of(dev, slot, nid)
            if s is not None and s.get("owe"):
                self._owe(H, hive, dev, nid, s)
            on = on or bool(nid and pw > 0 and not (s is not None and s.get("done")))
        if ECO.is_v2(hive):
            on = not halted(dev) and not dev.get("broken")
        changed = on != bool(st.get("on"))
        st["on"] = on
        if cracked(dev) and wright_round(H, hive, dev, now):
            changed = self._new_reed(H, dev) or changed
        return changed
