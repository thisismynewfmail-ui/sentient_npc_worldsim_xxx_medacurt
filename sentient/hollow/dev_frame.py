"""The Harvest Frame and its Lumen Gland (docs/hollow.md "frame").  She stands clamped in an upright ribcage of black
chitin.  Two barbed lines in her inner forearms carry her blood up into the gland, which keeps the plasma and sends the
red cells back down the second line (plasmapheresis).  In the gland the plasma sets, slowly, into a gem that drops down a
bone chute onto the belt.

Rates are per clock second (GAME_HOUR = 50 clock seconds).  Every step is capped and integrated in sub-steps of at most
10 clock seconds, so a background step of a whole game day never overshoots.

* The draw.  RATE is 5 ml of plasma a clock second; a harvest hive's Wright sets it 1.2 times higher (6 ml/s).
  - Her condition slows it.  Past 0.2 blood loss it falls linearly, to a fifth of RATE at 0.32.  At 0.32 it stops:
    the frame never kills.  Below 0.8 consciousness it runs at half speed, and it stops while she has fainted (< 0.3).
  - The hive's power drives the pumps: full at 0.3 power and above, nothing at 0.1 and below.
  - the panel's "Ease the pumps" (the dial `pumps`, 1 down to 0.3) slows them; the session's end does not move.
  - st.on False (the player's "Halt the draw") stops it.  The hive's Wright starts it again (restart()), never the
    player.  Far from the player's sight a hive with a Wright restarts it after 3 game hours.
  - The volume drawn leaves her blood (n.body.blood; the red cells go back, so the loss is the plasma).  The body
    makes blood back at its own 2 % of the full volume an hour.
  - While the pumps run, the gland holds 350 ml of her blood (GLAND_ML; it swirls there as the plasma separates).
    It fills at the draw's speed, and her blood loss counts it.  It is hers (the RX rule, integration F-2): when a
    session ends, the frame is halted or the power fails it seeps back down the lines by itself in 30 clock seconds
    (SEEP_S) - rinsed (the panel's "Rinse the gland back") in 15 (RINSE_S) - and every way out but death gives her what
    is still in it first (give_back).  A pause (at the stop, or while she has fainted) keeps it.
  - An average woman's session peaks at about 0.23 blood loss (pulse ~115, systolic ~96).  She grows dizzy toward the
    end of it.  Put back on the frame before her blood has come back, she grows cold and may faint, and the draw slows
    and waits at the stop.
* A session draws up to 800 ml: about 2.7 game hours at 6 ml/s, 3.2 at 5 ml/s - and that long is her session on the
  clock too (session_s, integration F-1: ah["end_t"]; the pumps eased, she gives less in it, never longer).  It ends
  sooner once her deficit is within 0.005 of 0.6.  A new session starts when someone new is put in, or, if she is still
  here, once her deficit is back below 0.15.  Every second of draw stamps med.draw_t: the hive's daily draw budget
  (audit D6).
* The deficit.  med.plasma rises by 1.7 * drawn / (0.55 * her full blood volume).  A full session takes an average
  woman (57 kg) from 0 to about 0.6 and a heavy one (66 kg) to about 0.54; the Cantor rotates her out at 0.55.  It
  recovers at the outside rate, 0.25 a game day, all the while (dev_cradle.drift; 0.75 in a cradle).
* Her body during the draw:
  - Thirst rises 0.0002 for each ml drawn (volume thirst; the frame feeds her, so it stays below FED_MAX).
  - Energy falls 0.0001 for each ml drawn.
  - Past 0.18 blood loss, nausea is held at least at 0.15 + 2 * (loss - 0.18) (vasovagal).
  - Past 0.2 loss the draw may make her faint: the chance is 0.3 * (loss - 0.2) / 0.12 a game hour, and at most one
    faint every 2 hours.  A faint is ["sedation", 0.97, 25 s], out cold, and the draw waits until she comes to.
* Events for her mind (the tick's return):
  - "tingle", about once a minute while drawing, at most every 30 s (citrate at her lips and fingertips);
  - "dizzy" at loss > 0.18 (at most every 45 s);
  - "cold" at loss > 0.25 (at most every 90 s);
  - "faint" when her consciousness falls below 0.3 (again only after it has risen past 0.5);
  - "gem" when a gem drops.
* The gland.  Every 250 ml sets one gem: st.gem grows 0..1, and st.gk is the gem's item key, chosen when the gem starts.
  Quartz is common, amethyst and topaz less so, ruby, sapphire and emerald rarer, diamond rare (about 1 % to 3 %).
  The finer stones come more often the richer her plasma and the more blood she still has (quality q = 1 - 0.8 *
  deficit - 1.5 * loss), and luck decides.  A finished gem is made with I.make(key) and put on the belt in front of the
  frame (logistics.drop_on_line: down the chute near the player, else straight into a vault).  It sends fx hollow_gem
  {pos, k}, adds 1 to hive stats gems and 1 to hive lumen (a factory hive: through its bank), and gives her mind the
  "gem" event.  Starved (the panel's "Starve the gland"), it sets nothing and the frame does not draw - not even from a
  woman clamped in after - until a Wright clears it (restart()).
* Out of the world (bg) the same draw runs on sm["med"]:
  - the blood clock (dev_cradle: med.bl at med.bl_t, less the body's 2 %/h) takes the blood loss and the safety stop;
  - med.draw counts the ml drawn while she was away;
  - catch_up applies it all to her blood when she comes back, never past the stop.
  The gland's gems grow in work() from what the tick or bg drew (dev["proc"]["pend"]).
* The tile, st {"gem", "gk", "flow" 0..1 (the draw's speed / 6 ml/s), "on"}; snap {"flow", "gem"}.
* The panel (Frame.controls, CONTROLS 4.4.2): the way out is a sequence - halt, rinse, unclamp - and none of its steps
  leaves her worse than the one before; the override opens the clamps at once and the gland still gives back first.
"""
import math
import random

from ..core import errors
from ..core.rng import clamp, hash64
from ..items import items as I
from ..life.memory import GAME_HOUR
from . import HOLLOW_GREEN
from . import economy as ECO
from . import panel as P
from . import panel_text as T
from .devices import register, hive_hand
from . import dev_basic
from .panel import Wd as W
from .dev_cradle import (OUT, OUT_BODY, STOP_LOSS, BMAX0, REGEN, f_, med_of, sm_med, drift, blood_now, blood_mark, mirror,
                         settle, fresher, since, stamp, wright_round, WRIGHT_S, fx, shown, tell, every, sedate, dev_on,
                         power_of, occupied)

RATE = 5.0                 # ml of plasma a clock second at full flow ...
DOCTRINE = {"harvest": 1.2}    # ... times this by the hive's doctrine (a harvest hive drives its frames hardest)
FLOW_MAX = RATE * 1.2      # the tile's flow 1.0
SESSION_ML = 800.0         # a session draws at most this much ...
SESSION_DEF = 0.6          # ... and ends sooner at this deficit
RESUME = 0.15              # still in the frame: a new session once her deficit is back below this
SLOW_LOSS = 0.2            # past this blood loss the draw slows ...
SLOW_MIN = 0.2             # ... to this share of its speed at the stop (STOP_LOSS)
SLOW_C = 0.8               # half speed below this consciousness ...
FAINT_C = 0.3              # ... and none below this
POWER_LO, POWER_HI = 0.1, 0.3      # the pumps: nothing at or below POWER_LO, full from POWER_HI
GLAND_ML = 350.0           # ml of her blood in the gland while the pumps run (given back when they stop) ...
SEEP_S = 30.0              # ... clock seconds a full gland takes to run back down the lines by itself,
RINSE_S = 15.0             # ... rinsed (the panel's verb, or a frame that is letting her be), this many
RINSED_ML = 1.0            # ml: an empty gland (a film on its walls): she may be unclamped
PLASMA_SHARE = 0.55        # her plasma: this share of her blood
DEFICIT_K = 1.7            # med.plasma per (ml drawn / her plasma volume)
GEM_ML = 250.0             # ml of plasma to one gem
THIRST_ML = 0.0002         # thirst per ml drawn
TIRE_ML = 0.0001           # energy per ml drawn
DIZZY_LOSS = 0.18
COLD_LOSS = 0.25
VASOVAGAL = 0.3            # faints a game hour at the stop (none below SLOW_LOSS) ...
VV_GAP = 2.0 * GAME_HOUR   # ... at most one every two hours
VV_SED = (0.97, 25.0)      # (out cold for about half a minute)
TINGLE_P = 1.0 / 60.0      # a clock second, while drawing
HALT_WAIT = WRIGHT_S       # an unseen hive's Wright restarts a halted frame after this (three game hours)
SUB = 10.0                 # clock seconds: the largest step of one integration
# (item key, weight at quality 0, more weight per unit of quality): quartz commonly, diamond rarely
GEMS = (("gem_quartz", 60.0, -25.0), ("gem_amethyst", 12.0, 4.0), ("gem_topaz", 12.0, 4.0), ("gem_ruby", 5.0, 5.0),
        ("gem_sapphire", 5.0, 5.0), ("gem_emerald", 4.0, 5.0), ("gem_diamond", 1.0, 2.0))


def pick_gem(rng, q):
    """A gem's item key for a donor of quality q (0..1): only keys the item registry has."""
    q = clamp(f_(q))
    pool = [(k, max(0.1, w + dw * q)) for k, w, dw in GEMS if k in I.ITEMS]
    if not pool:
        return "gem_quartz"
    r = rng.random() * sum(w for _, w in pool)
    for k, w in pool:
        r -= w
        if r <= 0:
            return k
    return pool[-1][0]


def quality(med, loss):
    """How fine a stone her plasma sets into: rich plasma and blood to spare make the finer ones likelier."""
    return clamp(1.0 - 0.8 * f_(med.get("plasma")) - 1.5 * f_(loss))


@register
class Frame(dev_basic.Frame):
    med_drift = True
    needs_power = True
    harsh = {"on": "up", "flow": "up"}                 # (a player's verb may stop the draw, never start or quicken it)

    # -- the panel (CONTROLS 4.4.2) -----------------------------------------------------------------------------------
    controls = P.Controls(
        head=[W.gauge("draw", "Draw", src="fn:draw", lo=0, hi=300, unit="ml/h", dec=0, proj="frame",
                      marks=[(250, "the hive's rate", 1), (300, "a harvest hive's", 2)],
                      tip="Plasma out of her in a game hour, at the pumps' setting now.", scope="slot")],
        tabs={
            "held": [W.section("her", "What it takes of her", [
                        W.meter("deficit", "Plasma deficit", src="med.plasma", lo=0, hi=1, dec=2,
                                marks=[(0.55, "they rotate her out", 2)],
                                tip="Her body makes it good over days out of the frame - sooner in a cradle's care."),
                        W.meter("gland", "Her blood in the gland", src="pr.fill", lo=0, hi=GLAND_ML, unit="ml", dec=0,
                                tip="It is hers: every way out of the frame gives it back first."),
                        W.meter("session", "Drawn this session", src="pr.ml", lo=0, hi=SESSION_ML, unit="ml", dec=0),
                        W.readout("cost", "The draw", rows=[("lost", "Out of her veins", "fn:lost"),
                                                             ("left", "To the end of it", "fn:left")], scope="slot")]),
                     W.wave("beat", "The lines in her arms", src="fn:beat", shape="beat",
                            tip="The pumps' beat, as she feels it at the crook of each arm.", scope="slot")],
            "machine": [W.meter("gem", "The gem in the gland", src="st.gem", lo=0, hi=1, dec=2,
                                marks=[(0.5, "worth prising out", 0), (1.0, "it drops", 0)]),
                        W.readout("stone", "What is setting", rows=[("k", "Stone", "fn:stone"),
                                                                     ("made", "Set so far", "fn:made")]),
                        W.meter("flow", "Flow", src="st.flow", lo=0, hi=1, dec=2),
                        W.spark("flow_s", "Flow, the last minute", src="st.flow", n=60, lo=0, hi=1, dec=2, every=1.0)],
            "tamper": [W.button("halt")],                  # (a step of her way out, and the frame's own: empty too)
            "hive": [W.readout("feeds", "What it feeds", rows=[("gems", "Gems in the vaults", "stock.gems"),
                                                                ("cells", "Lumen cells", "stock.lumen")])]},
        dials=[P.Dial("pumps", "Ease the pumps", unit="x", hive=1.0, lim=0.3, step=0.05,
                      effect="the draw slows; the session ends no later",
                      tip="The hive drives them at 1. A Wright's service puts them back.")],
        verbs=[
            P.Verb("halt", "sabotage", label="Halt the draw", effect="stop", alarm=P.Alarm(now=0.05, why="noise"),
                   when=lambda c: None if not c.v["halted"] else "The draw is stopped.",
                   tip="The pumps stop until a Wright sets them going again."),
            P.Verb("rinse", "care", on="slot", label="Rinse the gland back",
                   when=lambda c: ("Halt the draw first." if not c.v["halted"] else "The gland is empty."
                                   if (c.v["fill"] or 0) <= RINSED_ML else None),
                   tip="Her blood runs back down the lines, twice as fast as it would by itself."),
            P.Verb("free", "release", on="slot", label="Unclamp her", fx="free",
                   when=lambda c: ("Halt the draw first." if not c.v["halted"] and (c.v["draw"] or 0) > 0
                                   else "Rinse the gland back first." if (c.v["fill"] or 0) > RINSED_ML else None)),
            P.Verb("choke", "sabotage", label="Starve the gland", effect="stop", alarm=P.Alarm(found=0.05, why="noise"),
                   when=lambda c: ("It is starved already." if c.v["starved"] else None
                                   if c.v["empty"] or (c.v["halted"] and (c.v["fill"] or 0) <= RINSED_ML)
                                   else "Halt and rinse first."),
                   tip="Its feed pinched shut: no gem sets and nobody is drawn here until a Wright clears it."),
            P.Verb("gem", "loot", label="Prise the half-grown gem", effect="take:gem:1",
                   alarm=P.Alarm(found=0.03, why="noise"),
                   when=lambda c: None if (c.v["gem"] or 0) >= 0.5 else "Nothing to prise.",
                   tip="The stone as far as it has set. The gland starts the next from nothing.")],
        seqs=[P.Seq("out", "release", on="slot", label="Unclamp her", steps=[
            P.Step("halt", done=lambda v: bool(v["halted"])),
            P.Step("rinse", done=lambda v: bool(v["halted"]) and (v["fill"] or 0) <= RINSED_ML,
                   run=lambda v: bool(v["rinsing"]), prog=lambda v: clamp(1.0 - (v["fill"] or 0) / GLAND_ML),
                   why="Halt the draw first."),
            P.Step("free", done=lambda v: v["occ"] is None, ready=lambda v: (v["fill"] or 0) <= RINSED_ML,
                   why="Rinse the gland back first.")])],
        override="Spring the clamps", overload=True,
        cos=[P.Cos("glow", "color", "Gland glow", HOLLOW_GREEN)],
        presets={"Hive": {"glow": HOLLOW_GREEN}, "Amber": {"glow": "#ffbf50"}},
        logs={"gem": "The gland let fall a stone: {k}", "faint": "{name} went slack in the clamps",
              "halted": "The pumps fell still", "again": "The pumps were given their beat again",
              "over": "{name} gave {ml} ml; the lines rest", "starved": "The gland has nothing to set"},
        states={"rinsing": ("giving back", 1), "starved": ("starved", 2)},
        exposure=("draw_ml",), procedure=("st.on",), hive_verbs=("restart", "retune"))

    def lamp(self, H, hive, dev):
        p = dev.get("proc") or {}
        if dev.get("broken") or dev.get("fault"):
            return None
        return "starved" if p.get("starved") else "rinsing" if self.rinsing(p) else None

    def _hers(self, H, n, sm, now):
        """(med, blood loss, consciousness or None, blood volume) of the woman in it: her body in the world (n), her blood
        clock out of it (sm)."""
        if n is not None:
            return med_of(n), n.body.blood_loss, n.body.consciousness, max(1.0, n.body.blood_max)
        med = (sm or {}).get("med")
        med = med if isinstance(med, dict) else {}
        return med, blood_now(med, now) or 0.0, None, max(1000.0, f_(med.get("bmax"), BMAX0))

    def vals(self, H, hive, dev, slot, n, sm):
        """The panel's values: draw (ml a game hour now), rate (the same before the player's dial: the load's input),
        fill, halted, rinsing, starved, and the words of the readouts."""
        st = dev.get("st") or {}
        p = dev.get("proc") or {}
        stone = I.ITEMS.get(st.get("gk") or "")
        out = {"halted": not st.get("on", True), "fill": round(f_(p.get("fill")), 1), "rinsing": self.rinsing(p),
               "starved": bool(p.get("starved")), "draw": 0.0, "rate": 0.0, "made": int(dev.get("out", 0) or 0),
               "stone": stone["name"] if stone else None, "lost": None, "left": None,
               "beat": {"hz": 0.0, "amp": 0.0, "ph0": 0.0}}
        if n is None and not sm:
            return out
        med, loss, consc, bmax = self._hers(H, n, sm, H.now())
        room = self.session_room(dict(p), med, bmax)
        r = self.rate(hive, dev, loss, consc) if room > 0 else 0.0
        out["draw"] = round(r * GAME_HOUR, 1)
        out["rate"] = round(r * GAME_HOUR / max(0.05, f_(P.dial(dev, "pumps"), 1.0)), 1)
        out["lost"] = "%d ml of %.1f l" % (int(round(loss * bmax)), bmax / 1000.0)
        out["left"] = T.held_words(room / r) if r > 0 else "it is not drawing"
        flow = clamp(r / FLOW_MAX)
        out["beat"] = {"hz": round(0.25 + 0.75 * flow, 2) if r > 0 else 0.0, "amp": round(flow, 2), "ph0": 0.0}
        return out

    def exposure(self, H, hive, dev, slot, n, sm):
        """The blood still to leave her (the plasma kept, the gland's filling counted) in the hour ahead, or up to her
        session's end (panel.span_s): the draw itself, run ahead on copies at the pumps' setting."""
        now = H.now()
        med, loss, consc, bmax = self._hers(H, n, sm, now)
        nid = n.id if n is not None else (dev.get("occ") or [None])[slot]
        p = dict(dev.get("proc") or {})
        if p.get("who") != nid:
            p.update({"who": nid, "ml": 0.0, "done": False, "fill": 0.0})
        med = dict(med)
        left = P.span_s(H, hive, dev, slot, self, n, sm)
        out = 0.0
        while left > 1e-9:
            h = min(SUB, left)
            left -= h
            o = self.step(hive, dev, p, med, loss, bmax, h, consc)[1]
            loss = clamp(loss + o / bmax)
            out += o
        return {"draw_ml": max(0.0, round(out, 3))}

    def session_s(self, H, hive, dev, slot, med):
        """A session's 800 ml at the hive's own rate (integration F-1: a volume cap as time; never the player's dial)."""
        return SESSION_ML / (RATE * DOCTRINE.get((hive or {}).get("doctrine"), 1.0))

    def give_back(self, H, hive, dev, slot, nid, n):
        """The gland's blood back into her, all of it (the RX rule: every way out but death)."""
        p = dev.get("proc")
        if not isinstance(p, dict) or p.get("who") != nid:
            return 0.0
        fill = f_(p.get("fill"))
        p.pop("rinse", None)
        if fill <= 0:
            return 0.0
        if n is None:
            self.rinse_away(H, p, H.now())                # (out of the world: onto her blood clock)
        else:
            p["fill"] = 0.0
            n.body.blood = min(n.body.blood_max, n.body.blood + fill)
        return fill

    def emergency(self, H, hive, dev, slot):
        """The clamps sprung: the pumps stopped, then the gland emptied back into her."""
        self.do_halt(H, hive, dev, slot, None, None, None)
        H.devices.give_back(hive, dev, slot, "override")

    def do_halt(self, H, hive, dev, slot, arg, by, conn):
        st = dev.setdefault("st", {})
        if not st.get("on", True):
            return False
        now = H.now()
        st["on"] = False
        st["flow"] = 0.0
        self.proc(dev, None, now)["halt_t"] = round(now, 1)
        P.logged(H, dev, "halted", 1)
        return None

    def do_rinse(self, H, hive, dev, slot, arg, by, conn):
        self.proc(dev, None, H.now())["rinse"] = True     # (step(): the pumps still, it runs back twice as fast)
        return None

    def do_choke(self, H, hive, dev, slot, arg, by, conn):
        now = H.now()
        self.proc(dev, None, now).update({"starved": True, "halt_t": round(now, 1)})
        dev.setdefault("st", {})["flow"] = 0.0
        P.logged(H, dev, "starved", 1)
        return None

    def do_gem(self, H, hive, dev, slot, arg, by, conn):
        """The stone as it stands in the gland - the gland's own, from no stock."""
        st = dev.setdefault("st", {})
        key = st.get("gk") or "gem_quartz"
        st["gem"], st["gk"] = 0.0, None
        return P.Done(items=[{"k": key, "n": 1}])

    # -- the draw -----------------------------------------------------------------------------------------------------
    def st0(self, dev):
        return {"gem": 0.0, "gk": None, "flow": 0.0, "on": True}

    # -- the device's own record of the draw (dev["proc"]; saved with the hive) -------------------------------------
    def proc(self, dev, nid, now, H=None):
        """The session of the woman in it: {"who", "ml" drawn this session, "done", "t0", "fill" ml of her blood in the
        gland, "pend" ml of plasma for the gland's gem, "halt_t"}.  Someone new: a new session (the gland's blood of
        the woman before goes back to her)."""
        p = dev.get("proc")
        if not isinstance(p, dict):
            p = dev["proc"] = {"who": None, "ml": 0.0, "done": False, "t0": round(f_(now), 1), "pend": 0.0, "fill": 0.0}
        if nid is not None and p.get("who") != nid:
            if H is not None:
                self.rinse_away(H, p, now)
            p.update({"who": nid, "ml": 0.0, "done": False, "t0": round(f_(now), 1), "fill": 0.0})
            p.pop("rinse", None)
        p.setdefault("pend", 0.0)
        p.setdefault("fill", 0.0)
        return p

    def drawing(self, hive, dev):
        return bool((dev.get("st") or {}).get("on", True)) and dev_on(dev)

    def rate(self, hive, dev, loss, consc=None):
        """ml a clock second the frame would draw now (before the caps), at the pumps' setting (the panel's dial)."""
        if not self.running(hive, dev) or loss >= STOP_LOSS:
            return 0.0
        r = RATE * DOCTRINE.get((hive or {}).get("doctrine"), 1.0) * f_(P.dial(dev, "pumps"), 1.0)
        r *= clamp((power_of(hive) - POWER_LO) / (POWER_HI - POWER_LO))
        if loss > SLOW_LOSS:
            r *= 1.0 - (1.0 - SLOW_MIN) * clamp((loss - SLOW_LOSS) / (STOP_LOSS - SLOW_LOSS))
        if consc is not None:
            if consc < FAINT_C:
                return 0.0
            if consc < SLOW_C:
                r *= 0.5
        return r

    def session_room(self, p, med, bmax):
        """ml the session still has to draw (0: done)."""
        if p.get("done"):
            if f_(med.get("plasma")) < RESUME:
                p.update({"ml": 0.0, "done": False})          # rested: a new session (she is still here)
            else:
                return 0.0
        plasma = f_(med.get("plasma"))
        left = min(SESSION_ML - f_(p.get("ml")), (SESSION_DEF - plasma) * PLASMA_SHARE * bmax / DEFICIT_K)
        if left <= 0.5 or plasma >= SESSION_DEF - 0.005:
            p["done"] = True        # (a margin: her slow recovery must not reopen a few ml at a time, step by step)
            return 0.0
        return left

    def _take(self, med, p, ml, bmax):
        med["plasma"] = round(clamp(f_(med.get("plasma")) + ml / (PLASMA_SHARE * bmax) * DEFICIT_K), 6)
        p["ml"] = round(f_(p.get("ml")) + ml, 2)
        p["pend"] = round(f_(p.get("pend")) + ml, 2)

    def running(self, hive, dev):
        """The pumps turn: the frame on and powered (a session may still be resting)."""
        return self.drawing(hive, dev) and power_of(hive) > POWER_LO

    def rinsing(self, p):
        return bool(p.get("rinse")) and f_(p.get("fill")) > RINSED_ML

    def seep(self, p, h, fast=False):
        """The ml of her blood that run back down the lines out of the gland in h clock seconds, the pumps still: a full
        gland in SEEP_S by itself, in RINSE_S rinsed (or fast)."""
        fill = f_(p.get("fill"))
        if fill <= 0:
            p.pop("rinse", None)
            return 0.0
        left = round(max(0.0, fill - GLAND_ML / (RINSE_S if fast or p.get("rinse") else SEEP_S) * h), 2)
        p["fill"] = left
        if left <= 0:
            p.pop("rinse", None)
        return fill - left

    def step(self, hive, dev, p, med, loss, bmax, h, consc=None):
        """One step of h clock seconds of the draw: (plasma ml kept, ml of blood out of her - negative when the gland
        gives its blood back -, the draw's speed).  The gland fills with her blood (GLAND_ML) while the pumps run and
        lets it run back when the session is over or the pumps stop (seep); a pause (at the stop, while she has
        fainted) keeps it.  Never past STOP_LOSS, the gland's blood counted."""
        room = self.session_room(p, med, bmax)
        if room <= 0 or not self.running(hive, dev):
            return 0.0, -self.seep(p, h), 0.0
        r = self.rate(hive, dev, loss, consc)
        if r <= 0:
            return 0.0, 0.0, 0.0
        cap = max(0.0, (STOP_LOSS - loss) * bmax)
        fill = f_(p.get("fill"))
        fadd = min(r * h, max(0.0, GLAND_ML - fill), cap)
        ml = min(r * h, room, cap - fadd)
        p["fill"] = fill + fadd
        if ml > 0:
            self._take(med, p, ml, bmax)
        return max(0.0, ml), fadd + max(0.0, ml), r

    def rinse_away(self, H, p, now):
        """The gland's blood of a woman taken out of the frame where nobody saw (a Keeper's rotation out of the world):
        it goes back to her, on her blood clock."""
        fill = f_(p.get("fill"))
        p["fill"] = 0.0
        who = p.get("who")
        if fill <= 0 or not who:
            return
        sm = H.s.npcs.index.get(who)
        if not isinstance(sm, dict):
            return
        med = sm_med(sm)
        # (told off the mark as it stands, at its own time: whichever beat finds her gone, she has the same blood after)
        if blood_now(med, now) is not None:
            blood_mark(med, max(0.0, f_(med.get("bl")) - fill / max(1000.0, f_(med.get("bmax"), BMAX0))), f_(med.get("bl_t")))

    # -- an occupant in the world -------------------------------------------------------------------------------------
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        p = self.proc(dev, n.id, now, H)
        p.update({"ml": 0.0, "done": False, "t0": round(now, 1)})     # a new session
        since(dev, slot, n.id, f_(ah.get("t", now), now))
        if not p.get("starved"):            # the Keeper who clamps her in sets it going - a starved gland stays still
            dev.setdefault("st", {})["on"] = True
            p.pop("stopped", None)
        mirror(n, med_of(n), now)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        if not n.alive or not n.d.get("ahold"):
            return []
        med = med_of(n)
        if fresher(H, n, med):
            settle(H, n, now, now - f_(ah.get("last", now), now))
        evs = []
        b = n.body
        dtc = max(0.0, f_(dtc))
        p = self.proc(dev, n.id, now, H)
        bmax = max(1.0, b.blood_max)
        drawn = 0.0
        r = 0.0
        t = 0.0
        while t < dtc - 1e-9:
            h = min(SUB, dtc - t)
            t += h
            ml, out, r = self.step(hive, dev, p, med, b.blood_loss, bmax, h, b.consciousness)
            b.blood = min(b.blood_max, b.blood - out)
            drawn += ml
        if drawn > 0:
            b.thirst = min(1.0, b.thirst + THIRST_ML * drawn)
            b.energy = max(0.0, b.energy - TIRE_ML * drawn)
            med["draw_t"] = round(now, 1)
        self._said_over(H, dev, p, n)
        drift(med, dtc / GAME_HOUR, OUT_BODY)
        loss = b.blood_loss
        if loss > DIZZY_LOSS:
            b.nausea = max(b.nausea, min(0.6, 0.15 + 2.0 * (loss - DIZZY_LOSS)))
        # a faint at the draw (vasovagal): the blood pressure drops, the world greys out
        if drawn > 0 and loss > SLOW_LOSS and now - f_(ah.get("vv_t"), -1e9) > VV_GAP:
            pr = VASOVAGAL * clamp((loss - SLOW_LOSS) / (STOP_LOSS - SLOW_LOSS)) * dtc / GAME_HOUR
            if random.random() < pr:
                ah["vv_t"] = round(now, 1)
                sedate(b, *VV_SED)
        # what she feels, for her mind
        if drawn > 0 and random.random() < 1.0 - math.exp(-TINGLE_P * dtc) and every(ah, "tingle", now, 30.0):
            evs.append("tingle")
        if loss > DIZZY_LOSS and every(ah, "dizzy", now, 45.0):
            evs.append("dizzy")
        if loss > COLD_LOSS and every(ah, "cold", now, 90.0):
            evs.append("cold")
        if b.consciousness < FAINT_C:
            if not ah.get("fainted"):
                ah["fainted"] = True
                evs.append("faint")
                P.logged(H, dev, "faint", 2, name=P.first_name(n))
        elif b.consciousness > 0.5:
            ah.pop("fainted", None)
        if ah.pop("gem_ev", None):
            evs.append("gem")
        mirror(n, med, now)
        st = dev.setdefault("st", {})
        st["flow"] = round(clamp(r / FLOW_MAX), 2) if drawn > 0 else 0.0
        tell(H, dev, {"flow": 0.1, "on": 0})
        return evs

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Eased (the vital floor: her body is failing - or her session is over): nothing drawn; the gland's blood runs
        back into her, rinsed; her deficit recovers at the outside rate, as anywhere; the lines hang still (flow 0)."""
        if not n.alive or not n.d.get("ahold"):
            return []
        med = med_of(n)
        if fresher(H, n, med):
            settle(H, n, now, now - f_(ah.get("last", now), now))
        p = self.proc(dev, n.id, now, H)
        dtc = max(0.0, f_(dtc))
        back = self.seep(p, dtc, fast=True)
        if back > 0:
            n.body.blood = min(n.body.blood_max, n.body.blood + back)
        self._said_over(H, dev, p, n)
        drift(med, dtc / GAME_HOUR, OUT_BODY)
        mirror(n, med, now)
        dev.setdefault("st", {})["flow"] = 0.0
        tell(H, dev, {"flow": 0.1, "on": 0})
        return []

    def _said_over(self, H, dev, p, n):
        """The session's volume drawn: one line in the hive's log."""
        if p.get("done") and not p.get("said"):
            P.logged(H, dev, "over", 0, name=P.first_name(n), ml=int(round(f_(p.get("ml")))))
        p["said"] = bool(p.get("done"))

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        settle(H, n, now, dtc, regen=True)          # the blood clock: what was drawn and made meanwhile, past no stop

    # -- an occupant out of the world ---------------------------------------------------------------------------------
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med = sm_med(sm)
        since(dev, slot, nid, now)
        dtc = max(0.0, f_(dtc))
        p = self.proc(dev, nid, now, H)
        bmax = max(1000.0, f_(med.get("bmax"), BMAX0))
        loss = blood_now(med, now - dtc)
        loss = 0.0 if loss is None else loss
        drawn = 0.0
        r = 0.0
        t = 0.0
        while t < dtc - 1e-9:
            h = min(SUB, dtc - t)
            t += h
            ml, out, r = self.step(hive, dev, p, med, loss, bmax, h)
            loss = clamp(loss + out / bmax)
            drawn += ml
            loss = max(0.0, loss - REGEN * h / GAME_HOUR)
            drift(med, h / GAME_HOUR, OUT)
        if drawn > 0:
            med["draw"] = round(f_(med.get("draw")) + drawn, 1)
            med["draw_t"] = round(f_(now), 1)
        blood_mark(med, loss, now)
        stamp(med, now)
        st = dev.setdefault("st", {})
        st["flow"] = round(clamp(r / FLOW_MAX), 2) if drawn > 0 else 0.0

    # -- the gland ----------------------------------------------------------------------------------------------------
    def work(self, H, hive, dev, dtc, now):
        st = dev.setdefault("st", {})
        p = self.proc(dev, None, now)
        occ = occupied(dev)
        if p.get("who") and p["who"] not in [o for _, o in occ]:
            self.rinse_away(H, p, now)               # (moved out unseen: her blood in the gland goes back to her)
            p.update({"who": None, "ml": 0.0, "done": False})
        if not occ or not self.running(hive, dev):
            st["flow"] = 0.0
        pend = 0.0
        if not p.get("starved"):
            pend = f_(p.get("pend"))
            p["pend"] = 0.0
        if pend > 0:
            if not st.get("gk"):
                st["gk"] = self._choose(H, dev, occ)
            st["gem"] = f_(st.get("gem")) + pend / GEM_ML
            while st["gem"] >= 1.0:
                st["gem"] -= 1.0
                self._drop(H, hive, dev, st.get("gk") or "gem_quartz", occ)
                st["gk"] = self._choose(H, dev, occ) if st["gem"] > 1e-6 else None
            st["gem"] = round(st["gem"], 5)
        # nobody watching: the hive's Wright comes round to a halted frame and starts it again
        if not st.get("on", True) and dev_on(dev) and wright_round(H, hive, dev, now, HALT_WAIT):
            self.restart(H, hive, dev, "hive", push=False)
        return shown(dev, {"gem": 0.05, "gk": 0, "flow": 0.1, "on": 0})

    def _choose(self, H, dev, occ):
        med, loss = {}, 0.0
        if occ:
            nid = occ[0][1]
            n = H.s.npcs.active.get(nid)
            if n is not None:
                med, loss = med_of(n), n.body.blood_loss
            else:
                med = (H.s.npcs.index.get(nid) or {}).get("med") or {}
                loss = blood_now(med, H.now()) or 0.0
        rng = random.Random(hash64(dev.get("id"), "gem", int(dev.get("out", 0) or 0)))
        return pick_gem(rng, quality(med, loss))

    def _drop(self, H, hive, dev, key, occ):
        """A finished gem: down the chute onto the belt (or into a vault), the hive's, and her mind's to see."""
        item = I.make(key)
        a = dev["a"]
        try:
            if getattr(H, "logi", None) is not None:
                H.logi.drop_on_line(hive, item, near=list(a))
            else:
                H.deposit(hive, [item], 0.0, why="gem")
        except Exception:
            errors.report("a Hollow device: a gem to the belt", who=dev.get("id"))
        dev["out"] = int(dev.get("out", 0) or 0) + 1
        stats = hive.setdefault("stats", {})
        stats["gems"] = int(stats.get("gems", 0) or 0) + 1
        if ECO.is_v2(hive):
            ECO.put(hive, "lumen", 1, dev)               # (the cell the gem's light fills: made, and counted as made)
        else:
            hive["lumen"] = int(hive.get("lumen", 0) or 0) + 1
        P.logged(H, dev, "gem", 0, k=I.ITEMS[key]["name"] if key in I.ITEMS else key)
        pos = [a[0] + 0.5, a[1] + 2.4, a[2] + 0.5]
        fx(H, {"t": "fx", "kind": "hollow_gem", "pos": pos, "k": key}, pos)
        for _, nid in occ:
            n = H.s.npcs.active.get(nid)
            if n is not None and (n.d.get("ahold") or {}).get("dev") == dev.get("id"):
                n.d["ahold"]["gem_ev"] = True          # (her next tick: she watches it fall)

    def restart(self, H, hive, dev, by=None, push=True):
        """The hive's Wright starts a halted frame again, its gland cleared (alien_mind; by "hive": the hive's own unseen
        Wright, work()); never the player, nor anyone who is not the hive's (devices.hive_hand).  True if it was halted."""
        try:
            if (dev or {}).get("kind") != "frame" or not hive_hand(H, hive, by):
                return False                        # (only a frame, and only by the hive's own hand)
            st = dev.setdefault("st", {})
            if st.get("on", True) or not dev_on(dev):
                return False
            ECO.resume(dev, by, hive)
            p = self.proc(dev, None, H.now())
            for x in ("halt_t", "rinse", "starved"):
                p.pop(x, None)
            P.logged(H, dev, "again", 1)
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("a Hollow device: restarting the draw", who=(dev or {}).get("id"))
            return False

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        p = self.proc(dev, None, H.now())
        if p.get("who") == nid:                      # (her blood went back to her first: give_back - all but the dead's)
            p.update({"who": None, "ml": 0.0, "done": False, "fill": 0.0})
            p.pop("rinse", None)
        ht = dev.get("held_t")
        if isinstance(ht, list) and 0 <= slot < len(ht):
            ht[slot] = None
        dev.setdefault("st", {})["flow"] = 0.0       # (the lines pulled; the gland keeps the gem it was growing)

    def snap(self, H, dev, slot, n, ah):
        st = dev.get("st") or {}
        return {"flow": round(clamp(f_(st.get("flow"))), 2), "gem": round(clamp(f_(st.get("gem"))), 2)}
