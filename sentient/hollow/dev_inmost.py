"""The Inmost Heart (WP-D1.1; economy_minds.md 2.2 and 5.7, controls.md 4.2.8, audit A3, A8, F1(3)): the hive's heart, and the
woman on the ribbed bone couch at the root of its chamber whose pulse it keeps.

What she is to it.  Two soft cuffs read the pulse at her wrists, and the heart beats when hers does.  Calm, fearless and rested
she moves the engine deck's heat to every hall (the line `flow`); her fear and the alarm she hears sharpen every one of the
Hollow's own (the line `temper`).  When she hears the alarm and holds her calm on purpose (her will, `hold`), the hive stays slow.

    flow   -> 0.4 + 0.6 x calm x (1 - her fear) x how rested she is        (30 clock s)
    temper -> 0.2 + 0.4 x (her fear + the alarm) x (1 - 0.7 hold)          (120 clock s)
    empty:    flow 0.25 for 60 clock s after a handover, else 0.1 (cantor.heart_flow); temper falls to its rest

The two lines are this device's own numbers, kept in closed form in proc (`flow`, `temper`) and written to the ledger's lines after
each settle: the settle knows neither her fear nor her will (needs.md).  A line a sabotage holds down is left where it is held.

A stop (she is lifted out with no handover arranged) goes through cantor.heart_stop: the hive freezes, stumbles, and the next woman
is chosen through the full gate or not at all.  When she lies there the muscle does not take up her beat at once: a Wright braces it
(`restart`), or it finds the beat itself after half a game hour.  Till then it idles.

Nothing here draws anything from her or moves her body: she is kept fed, warm and rested, because the hive cannot do without it."""
import math

from ..core.rng import clamp
from . import alarm as AL
from . import cantor as CANTOR
from . import economy as ECO
from . import kindspec as KS
from . import logistics as LG
from . import panel as P
from . import panel_math as PM
from . import panel_text as T
from .dev_basic import from_spec
from .dev_cradle import every, f_, fear_of, fx, has_caste, med_of, shown, sm_med, unseen
from .devices import HELD_BOUND, Kind, hive_hand, register
from .panel import Alarm, ArgSpec, Cos, Dial, Seq, Step, Verb
from .panel import Wd as W

GH = PM.GAME_HOUR                       # 50 clock seconds
DAY = 24.0 * GH
FLOW_TAU, TEMPER_TAU = 30.0, 120.0      # economy_minds.md 2.2
HOLD_K, HOLD_BG = 0.7, 0.2              # what a full hold keeps off the temper's rise (the row's reads and bg)
IDLE_FLOW, STOP_FLOW, REST_TEMPER = 0.25, 0.1, 0.2
IDLE_BPM = 40.0                         # the muscle's own slow beat (a handover; a new heart not yet taken up)
CALM_LO, CALM_HI = 55.0, 90.0           # the band the hive wants her pulse in
FLUTTER_ON, FLUTTER_OFF = 0.6, 0.45     # her fear at which the beat flutters, and steadies again
FEAR_H = 0.7                            # over this her fear counts toward her relief (the row's exit: 2 game hours)
ALARM_ON, ALARM_OFF = 0.3, 0.15         # the alarm as it reaches her through the cuffs
FROTH_S = 8.0                           # an open air cock froths the main in this long
BLED_S = 2.0 * GH                       # and a bled main carries little for this long
FOUND_S = 0.5 * GH                      # after a stop the muscle takes up a new pulse by itself in this long
STOP_ALARM = 0.30                       # a stopped heart is heard by the whole hive
KEEP_TO = 0.2                           # hunger and thirst after a Keeper's visit
AWAY = {"fear": 0.3, "hr": 72.0}        # out of the world nobody sees her fear: a kept woman's
UNSEEN = {"keep": 1.0, "bleed": 1.0}    # game hours until the hive's own do it with nobody near (the row's unseen_h)


def _toward(x, want, dtc, tau):
    return want + (x - want) * math.exp(-max(0.0, dtc) / tau)


def _mean(x, want, dtc, tau):
    """The mean over dtc of a value easing from x to want: a 1200 s step moves as much warmth as 1200 one-second steps."""
    return want + (x - want) * tau / dtc * (1.0 - math.exp(-dtc / tau)) if dtc > 1e-9 else x


def _given(name):
    return str(name or "someone").split()[0]


@register
@from_spec
class Inmost(Kind):
    kind = "inmost"

    def st0(self, dev):
        return {"bpm": int(IDLE_BPM), "fl": STOP_FLOW, "tp": REST_TEMPER, "ho": 0, "stop": 1, "bleed": 0}

    def session_s(self, H, hive, dev, slot, med):
        return PM.INMOST_S

    def body_at(self, dev, slot, n=None):
        """On the couch at the root of the chamber, on the column's axis, facing the landing (the seat of kind_inmost.js)."""
        dx, dz = ((0, -1), (1, 0), (0, 1), (-1, 0))[int(f_(dev.get("f"))) & 3]          # (it faces into the core; she faces back)
        hub = dev.get("hub")
        if isinstance(hub, (list, tuple)) and len(hub) == 3:                              # (the column's axis: a corner of the hub's cell)
            x, y, z = hub[0] + (dx - dz > 0), hub[1], hub[2] + (dx + dz > 0)
        else:
            x, y, z = dev["a"][0] + 0.5, dev["a"][1], dev["a"][2] + 0.5
        return [x - SEAT[1] * dx, y + SEAT[0], z - SEAT[1] * dz], math.atan2(dx, dz)

    # ------------------------------------------------------------------------------------------------ her, as it reads her
    def _read(self, dev, fear, rest, hold, hr):
        pr = dev.setdefault("proc", {})
        pr["her"] = {"fear": round(clamp(fear), 4), "rest": round(clamp(rest), 4), "hold": round(clamp(hold), 4),
                     "hr": round(clamp(hr, 40.0, 140.0), 1)}
        pr["who"] = 1

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        pr = dev.setdefault("proc", {})
        ah.update(fear_h=0.0, fl_on=False, al_on=f_(hive.get("alarm")) >= ALARM_ON)
        ah["came"] = "handover" if now - f_(pr.get("handover_t"), -1e18) <= 2.0 * CANTOR.HANDOVER_S else ""
        self._read(dev, fear_of(n), n.body.energy, 0.0, n.body.hr)
        if ah["came"]:
            H.devices.log(dev, "handover", name=_given(H.name_of(n.id)))

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        """Her pulse read, and what reaches her through it.  Nothing is done to her body."""
        hold = KS.will(ah, "hold", HOLD_BG) if ah.get("hold") else 0.0
        fear, strain = fear_of(n), f_(med_of(n).get("strain"))
        self._read(dev, fear, n.body.energy * (1.0 - strain), hold, n.body.hr)
        ah["fear_h"] = round(f_(ah.get("fear_h")) + dtc / GH, 4) if fear > FEAR_H else 0.0
        warm = f_(P.dial(dev, "warm"), 36.6)
        if warm > 36.6 + 1e-6 and n.body.temp < warm:                     # (a warmed chamber: toward it, never past it)
            n.body.temp = min(warm, n.body.temp + 0.002 * dtc)
        ev = []
        if ah.get("came") == "handover":
            ah["came"] = ""
            ev.append("handover")
        al = f_(hive.get("alarm"))
        if al >= ALARM_ON and not ah.get("al_on"):
            ah["al_on"] = True
            if every(ah, "alarm", now, 30.0):
                ev.append("alarm")
        elif al < ALARM_OFF:
            ah["al_on"] = False
        if fear >= FLUTTER_ON and not ah.get("fl_on"):
            ah["fl_on"] = True
            if every(ah, "flutter", now, GH):
                why = "the alarm" if al >= ALARM_ON else "a bled main" if (dev.get("st") or {}).get("bleed") else "her own fear"
                H.devices.log(dev, "flutter", 1, why=why)
                self._fx(H, dev, "shock")
        elif fear < FLUTTER_OFF:
            ah["fl_on"] = False
        return ev

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        self._read_away(dev, sm)

    def _read_away(self, dev, sm):
        self._read(dev, AWAY["fear"], 1.0 - f_(sm_med(sm).get("strain")), KS.will(None, "hold", HOLD_BG), AWAY["hr"])

    def eco_units(self, hive, dev, res, occ):
        """The conduit's cells come with the warmth that passes: 0.125 a game hour x flow."""
        if res != "lumen":
            return None
        return clamp(f_((dev.get("proc") or {}).get("flow"), STOP_FLOW)) if occ and ECO.running(dev) else 0.0

    # ------------------------------------------------------------------------------------------------------- the machine
    def wants(self, hive, dev, now):
        """(flow, temper) the heart is easing toward now."""
        pr = dev.get("proc") or {}
        her = pr.get("her") if pr.get("who") else None
        al = clamp(f_(hive.get("alarm")))
        if not her or not ECO.running(dev):
            idle = CANTOR.heart_flow(hive, dev, now)
            return (STOP_FLOW if idle is None else idle), REST_TEMPER
        temper = REST_TEMPER + 0.4 * (her["fear"] + al) * (1.0 - HOLD_K * her["hold"])
        if pr.get("halt"):
            return IDLE_FLOW, temper
        return 0.4 + 0.6 * ECO.level(hive, "calm", dev) * (1.0 - her["fear"]) * her["rest"], temper

    def _gone(self, H, hive, dev, dtc, now):
        """How much of a long step out of the world is left after the framework has set her down (HELD_BOUND past her end)."""
        nid = next((x for x in dev.get("occ") or () if x), None)
        if nid is None or nid in H.s.npcs.active or any(isinstance(m, dict) and m.get("id") == nid for m in hive.get("moves") or ()):
            return 0.0
        end = ((H.s.npcs.index.get(nid) or {}).get("taken") or {}).get("end_t")
        return clamp(now - f_(end) - HELD_BOUND, 0.0, dtc) if end is not None else 0.0

    def work(self, H, hive, dev, dtc, now):
        st, pr = dev.setdefault("st", {}), dev.setdefault("proc", {})
        there = any(dev.get("occ") or ())
        pr["who"] = 1 if there else 0
        if not there:
            pr.pop("her", None)
            pr["unkept_h"] = 0.0
        else:
            pr["unkept_h"] = round(f_(pr.get("unkept_h")) + dtc / GH, 6)
            if not pr.get("her"):                                         # (carried in out of the world, not read yet)
                nid = next(x for x in dev["occ"] if x)
                self._read_away(dev, H.s.npcs.index.get(nid))
        want_f, want_t = self.wants(hive, dev, now)
        flow = f_(pr.get("flow"), STOP_FLOW)
        temper = f_(pr.get("temper"), REST_TEMPER)
        here = dtc - self._gone(H, hive, dev, dtc, now) if there else dtc
        mean = _mean(flow, want_f, here, FLOW_TAU)
        flow, temper = _toward(flow, want_f, here, FLOW_TAU), _toward(temper, want_t, here, TEMPER_TAU)
        if here < dtc:                                                    # (she is set down inside this step: it stops then)
            flow = _toward(flow, STOP_FLOW, dtc - here, FLOW_TAU)
            temper = _toward(temper, REST_TEMPER, dtc - here, TEMPER_TAU)
        if ECO.is_v2(hive):
            L = hive["eco"]["line"]
            held = [x for x in ECO._live_holds(hive["eco"], now) if x.get("line") == "flow"]
            if held:
                flow = min(flow, ECO.level(hive, "flow"))
                mean = min(mean, flow)
            L["flow"], L["temper"] = round(clamp(flow), 6), round(clamp(temper), 6)
            if there and ECO.running(dev) and not pr.get("halt"):
                q = KS.field(self.kind, "makes", 2)["lumen"] * ECO.rate(hive, dev) * clamp(mean) * here / GH
                if q > 0:
                    LG.put(hive, "lumen", q, dev)
        pr["flow"], pr["temper"] = flow, temper
        self._own_hands(H, hive, dev, pr, st, now)
        self._show(hive, dev, pr, st, there, now)
        return shown(dev, KS.field(self.kind, "st", 2))

    def _own_hands(self, H, hive, dev, pr, st, now):
        """What the hive's own do when nobody is near to see it, and what heals by itself."""
        if pr.get("halt") and pr.get("who"):
            t0 = pr.setdefault("halt_t", round(now, 1))
            if now - t0 >= FOUND_S:
                self.restart(H, hive, dev, "hive", push=False)            # (the muscle finds her pulse by itself)
        elif not pr.get("who"):
            pr.pop("halt_t", None)
        if st.get("bleed") == 2 and now >= f_(pr.get("bled_until")):
            self.close_main(H, hive, dev, "hive")                         # (the sap has settled)
        elif st.get("bleed") and unseen(H, dev) and has_caste(H, hive, "wright") \
                and now - f_(pr.get("cock_t"), now) >= UNSEEN["bleed"] * GH:
            self.close_main(H, hive, dev, "hive")
        if pr.get("who") and f_(pr.get("unkept_h")) >= 4.0 + UNSEEN["keep"] and unseen(H, dev) and has_caste(H, hive, "keeper") \
                and ECO.stock_of(hive, "gel") >= 0.2:
            if self.keep(H, hive, dev, "hive"):
                ECO.draw(hive, "gel", 0.2)

    def _show(self, hive, dev, pr, st, there, now):
        idle = CANTOR.heart_flow(hive, dev, now)
        ho = not there and idle is not None and idle > STOP_FLOW
        st["ho"] = 1 if ho or (there and pr.get("halt")) else 0
        st["stop"] = 0 if there or ho else 1
        her = pr.get("her")
        hr = her["hr"] if there and her and not pr.get("halt") else IDLE_BPM
        st["bpm"] = int(2 * round(clamp(hr, 40.0, 140.0) / 2.0))
        fl = ECO.level(hive, "flow") if ECO.is_v2(hive) else pr["flow"]
        st["fl"], st["tp"] = round(fl, 3), round(clamp(pr["temper"]), 3)

    def amb(self, H, hive, dev, rec, now):
        """The beat in the walls (economy_minds.md 7.5): 0 none, 1 slow, 2 calm, 3 quick, 4 racing; steady 0..1.  Every deck
        hears it (a kind is asked for its own deck's record alone, so the other two are written here)."""
        st, her = dev.get("st") or {}, (dev.get("proc") or {}).get("her") or {}
        b = f_(st.get("bpm"), IDLE_BPM)
        band = 0 if st.get("stop") else 1 if b < CALM_LO else 2 if b <= CALM_HI else 3 if b <= 115 else 4
        steady = 0.0 if st.get("stop") else round(1.0 - 0.8 * f_(her.get("fear")), 2)
        every_deck = (hive.get("eco") or {}).get("amb")
        for r in every_deck if isinstance(every_deck, list) else [rec]:
            if isinstance(r, dict):
                r["bpm"], r["steady"] = band, steady

    # -------------------------------------------------------------------------------------- the stop and the handover (5.7)
    def _fx(self, H, dev, what):
        hub = dev.get("hub") if isinstance(dev.get("hub"), (list, tuple)) else dev["a"]
        pos = [hub[0], hub[1] + 1.0, hub[2]]
        fx(H, {"t": "fx", "kind": "hollow_heart", "pos": pos, "what": what}, pos)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        """Every way out.  A departure the Cantor arranged is a handover; any other stops the heart."""
        now, pr = H.now(), dev.setdefault("proc", {})
        pr["who"] = 0
        pr.pop("her", None)
        pr["unkept_h"] = 0.0
        if not ECO.is_v2(hive):
            return
        if (CANTOR._cs(hive)["heart"].get(dev.get("id")) or {}).get("released"):
            CANTOR.heart_released(hive, dev, nid, now)
            dev.setdefault("st", {}).update(ho=1, stop=0, bpm=int(IDLE_BPM))
            self._fx(H, dev, "handover")
        elif CANTOR.heart_stop(H, hive, dev, nid, "cut", now):
            pr["halt"] = 1
            pr.pop("halt_t", None)
            dev.setdefault("st", {}).update(ho=0, stop=1, bpm=int(IDLE_BPM))
            H.devices.log(dev, "stopped", 2)
            self._fx(H, dev, "stop")
            if by is not None and how in ("freed", "rescued"):            # (over the freeing's own 0.35: CONTROLS 4.2.8)
                AL.raise_alarm(H, hive, "heart", STOP_ALARM, by, nid=nid, pos=list(dev["a"]))

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        CANTOR.note(hive, nid, "best", kind=self.kind, now=now)

    def restart(self, H, hive, dev, by=None, push=True):
        """A Wright braced against the console's horns: the muscle takes up her beat.  Never a player's hand."""
        pr = dev.setdefault("proc", {})
        if not hive_hand(H, hive, by) or dev.get("broken") or not pr.get("who") or not (pr.get("halt") or not ECO.running(dev)):
            return False
        pr.pop("halt", None)
        pr.pop("halt_t", None)
        if not ECO.running(dev):
            on = "on" in (dev.get("st") or {})
            ECO.resume(dev, by, hive=hive)
            if not on:
                dev["st"].pop("on", None)
        self._fx(H, dev, "restart")
        if push:
            H.devices.touch(dev, now=True)
        return True

    def close_main(self, H, hive, dev, by=None):
        """A Wright's hand on the air cock: the froth let out, the main full again."""
        st, pr = dev.setdefault("st", {}), dev.setdefault("proc", {})
        if not hive_hand(H, hive, by) or not st.get("bleed"):
            return False
        ECO.mend(hive, dev, H.now())
        st["bleed"] = 0
        pr.pop("bled_until", None)
        pr.pop("cock_t", None)
        H.devices.touch(dev)
        return True

    def keep(self, H, hive, dev, by=None):
        """A Keeper's visit: water and gel set where she can reach them, a blanket over the rest of the couch."""
        nid = (dev.get("occ") or [None])[0]
        if not hive_hand(H, hive, by) or not nid:
            return False
        n = H.s.npcs.active.get(nid)
        if n is not None:
            n.body.hunger, n.body.thirst = min(n.body.hunger, KEEP_TO), min(n.body.thirst, KEEP_TO)
        dev.setdefault("proc", {})["unkept_h"] = 0.0
        return True

    # ------------------------------------------------------------------------------------------------------------ her mind
    def scores(self, c, d, cm, now):
        """The calm the hive wants of her, and what else she may do with it."""
        hear = f_((c.get("amb") or {}).get("alarm")) >= ALARM_ON
        night = 0.15 if c.get("night") else 0.0
        return {"rest": 0.45 + 0.35 * c["calm"] + 0.2 * c["selfc"] - 0.7 * c["F"] - 0.3 * c["Ag"],
                # (with the alarm in the walls she sets herself to it; a strong will does, now and then, of itself)
                "hold": (0.55 if hear else 0.22) + 0.6 * d["resist"] + 0.55 * c["will"] - 0.4 * c["F"],
                "flutter": 0.9 * d["panic"] + 0.35 * c["F"] + 0.3 * clamp(1.0 - c["held_d"] / GH),        # (the first hour, it races)
                "drift": 0.6 * c["tired"] + night + 0.2 * d["numb"] - 0.5 * c["F"] - (0.3 if hear else 0.0),
                "listen": 0.25 + 0.4 * c["curious"] + 0.25 * c["intellectual"] + 0.2 * c["Cu"] - 0.35 * c["F"]}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        warm = clamp((f_(P.dial(c["dev"], "warm") if isinstance(c.get("dev"), dict) else None, 36.6) - 36.6) / 0.3)
        if warm > 0:
            n.mind.approach("fear", 0.15, 0.004 * warm, None, "it is warmer in here than it was", None, now)
        if c["held_d"] > 6.0 * GH:
            n.mind.approach("boredom", 0.3, 0.006, None, "the same beat, hour after hour, and it is mine", None, now)

    def body_text(self, n, now):
        hr = f_(getattr(n.body, "hr", 0.0))
        s = "The cuffs at your wrists give a little with every beat, and the walls answer. "
        if hr > CALM_HI:
            return s + "Your heart is racing, and all round you theirs is racing with it."
        return s + "You are warm, fed and lying down; your forearms rest on bone. Your heart is slow, and so is theirs."

    # ----------------------------------------------------------------------------------------------------------- the panel
    def exposure(self, H, hive, dev, slot, n, sm):
        return {}                                                         # (time alone: the framework adds held_s)

    def lamp(self, H, hive, dev):
        st = dev.get("st") or {}
        return "stilled" if st.get("stop") else "idling" if st.get("ho") else "frothing" if st.get("bleed") else None

    def vals(self, H, hive, dev, slot, n, sm):
        st, pr, now = dev.get("st") or {}, dev.get("proc") or {}, H.now()
        there, her = any(dev.get("occ") or ()), pr.get("her") or {}
        L = hive["eco"]["line"] if ECO.is_v2(hive) else ECO.LINE0
        flow, temper = f_(L.get("flow")), f_(L.get("temper"))
        heat = [clamp(f_(x)) for x in (L["heat"] if isinstance(L.get("heat"), list) else [f_(L.get("heat"))] * 3)]
        want_f, want_t = self.wants(hive, dev, now) if ECO.is_v2(hive) else (flow, temper)
        bpm, beat = f_(st.get("bpm"), IDLE_BPM), not st.get("stop")
        cock = f_(pr.get("cock_t"), now)
        froth = clamp((now - cock) / FROTH_S) if st.get("bleed") == 1 else 1.0 if st.get("bleed") else 0.0
        left = max(0.0, f_(pr.get("bled_until")) - now) if st.get("bleed") == 2 else 0.0
        given = clamp(flow / 0.6)
        said = ("Nothing beats here. The hive's lamps keep its wards warm." if st.get("stop") else
                "It beats by itself, slowly, and waits for a pulse." if st.get("ho") else
                "It beats when she does." if bpm <= CALM_HI else "Her heart is racing, and the whole hive hears it.")
        fear, rest, hold = f_(her.get("fear")), f_(her.get("rest"), 1.0), f_(her.get("hold"))
        tapped = now - f_(pr.get("tap_t"), -1e18) < DAY
        try:
            cell = bool(ECO.take_loot(H, hive, dev, "take:lumen_cell:1", None, now=now, dry=True).get("ok"))
        except Exception:
            cell = False
        ah = (n.d.get("ahold") if n is not None else (sm or {}).get("taken")) or {}
        t0 = ah.get("t")
        return {
            "there": there, "bleed": st.get("bleed", 0), "froth": round(froth, 2), "tapped": tapped, "cell": cell,
            "head": [round(flow, 2), round(temper, 2)],
            "wave": {"hz": round(bpm / 60.0, 2) if beat else 0.0, "amp": round(0.35 + 0.5 * flow, 2) if beat else 0.0, "ph0": 0.0},
            "bpm": "%d a minute" % bpm if beat else "none",
            "band": "not beating" if not beat else "slow" if bpm < CALM_LO else "in the calm band" if bpm <= CALM_HI else "over the calm band",
            "hears": "Sentinels hear at x%.2f" % (1.0 + 0.2 * temper), "decide": "units take x%.2f the time to decide" % (1.2 - 0.4 * temper),
            "w_calm": round(ECO.level(hive, "calm", dev), 2), "w_nofear": round(1.0 - fear, 2) if her else None,
            "w_rest": round(rest, 2) if her else None,
            "hold": round(hold, 2),
            "holds": "none in the chamber" if not there else "She is keeping her breath slow against the alarm." if hold > 0.4 else
                     "Her pulse goes where her feelings go.",
            "word": said,
            "main": {"e": {"lift": round(given, 2), "d1": round(heat[0] * given, 2), "d2": round(heat[1] * given, 2),
                           "d3": round(heat[2] * given, 2), "pulse": round(clamp(bpm / 100.0), 2) if there else 0.0, "cells": round(0.5 * flow, 2)},
                     "n": {"heart": 2 if st.get("stop") else 1 if st.get("ho") or st.get("bleed") else 0, "her": 0 if bpm <= CALM_HI else 1}},
            "valves": [round(clamp(flow + 0.25 * math.cos(i * 1.9)), 2) if beat else 0.0 for i in range(4)],
            "ahead": {"pts": [[i, round(clamp(_toward(flow, want_f, i * GH / 4.0, FLOW_TAU)), 3)] for i in range(0, 9)], "now": 0},
            "tahead": {"pts": [[i, round(clamp(_toward(temper, want_t, i * GH / 4.0, TEMPER_TAU)), 3)] for i in range(0, 9)], "now": 0},
            "heat1": round(heat[0], 2), "heat2": round(heat[1], 2), "heat3": round(heat[2], 2),
            "kept": T.held_words(f_(pr.get("unkept_h")) * GH) if there else "nobody to keep",
            "lead": "a full gate: rested, fed, warm, steady, two days held",
            "left": T.held_words(left) if left > 0 else "it runs full",
            "main_s": "bled" if st.get("bleed") == 2 else "frothing" if st.get("bleed") else "full",
            "taken": "waiting for the muscle to take up her beat" if there and pr.get("halt") else "in step with her" if there else "nobody lies here",
            "cost": "Lift her out and the heart stops: the Hollow freeze for a few breaths, then stumble for an hour. The wards go over to "
                    "lamps. Nobody else is laid here before she is rested, fed, warm and steady.",
            "held_h": round(max(0.0, now - f_(t0, now)) / GH, 2) if there and t0 is not None else None}

    def do_cock(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["bleed"] = 1
        dev.setdefault("proc", {})["cock_t"] = round(H.now(), 2)

    def do_closecock(self, H, hive, dev, slot, arg, by, conn):
        pr = dev.setdefault("proc", {})
        dev["st"]["bleed"] = 2
        pr["bled_until"] = round(H.now() + BLED_S, 1)
        pr["cock_t"] = round(H.now(), 2)

    def do_tap(self, H, hive, dev, slot, arg, by, conn):
        dev.setdefault("proc", {})["tap_t"] = round(H.now(), 1)

    controls = P.Controls(
        head=[W.gauge("flow", "Flow", src="fn:head", lo=0, hi=1, dec=2, needles=2, bands=[(0.0, 0.25, 2), (0.25, 0.6, 1), (0.6, 1.0, 0)],
                      marks=[(0.6, "warmth for every hall", 0)], tip="The thick needle: warmth moved. The thin one: the hive's temper.")],
        tabs={
            "held": [
                W.section("pulse", "Her pulse", [
                    W.wave("beat", "Her beat", src="fn:wave", shape="beat", scope="slot"),
                    W.gauge("bpm", "Beats a minute", src="st.bpm", lo=40, hi=140, dec=0, bands=[(40, 55, 1), (55, 90, 0), (90, 140, 1)],
                            marks=[(55, "calm from", 0), (90, "calm to", 0)]),
                    W.readout("cuffs", "At the cuffs", rows=[("bpm", "Pulse", "fn:bpm"), ("band", "It is", "fn:band"), ("in", "The heart is", "fn:taken")])]),
                W.section("moves", "What moves the heart", [
                    W.bars("why", "Of her and round her", items=[("calm", "The deck's calm", "fn:w_calm"), ("nofear", "Without fear", "fn:w_nofear"), ("rest", "Rested", "fn:w_rest")],
                           tip="The three multiplied give the flow above its floor of 0.4."),
                    W.meter("hold", "Holding the calm", src="fn:hold", lo=0, hi=1, tip="Hers alone to do: it keeps the hive's temper down when the alarm goes."),
                    W.note("holds", "Her will", src="fn:holds")]),
                W.readout("temper", "Temper", rows=[("hears", "Their ears", "fn:hears"), ("decide", "Their wits", "fn:decide")]),
                W.meter("session", "Session", src="fn:held_h", lo=0, hi=12, dec=1, unit="h", marks=[(11, "the next is chosen", 1), (12, "handover", 1)], scope="slot"),
                W.dial("warm"), W.phrases("speak"), W.note("cost", "If you lift her out", src="fn:cost")],
            "machine": [
                W.flow("main", "The heat main", src="fn:main",
                       nodes=[{"id": "eng", "label": "Engine halls", "x": 0.0, "y": 0.75, "kind": "bone"}, {"id": "heart", "label": "Heart", "x": 0.42, "y": 0.5, "kind": "gland"},
                              {"id": "her", "label": "Her cuffs", "x": 0.42, "y": 0.0, "kind": "bone"}, {"id": "k1", "label": "Deck 1", "x": 1.0, "y": 0.08, "kind": "gland"},
                              {"id": "k2", "label": "Deck 2", "x": 1.0, "y": 0.42, "kind": "gland"}, {"id": "k3", "label": "Deck 3", "x": 1.0, "y": 0.76, "kind": "gland"},
                              {"id": "tapn", "label": "Conduit", "x": 0.42, "y": 1.0, "kind": "bone"}],
                       edges=[{"id": "lift", "a": "eng", "b": "heart", "res": "heat"}, {"id": "pulse", "a": "her", "b": "heart", "res": "nerve"},
                              {"id": "d1", "a": "heart", "b": "k1", "res": "heat"}, {"id": "d2", "a": "heart", "b": "k2", "res": "heat"},
                              {"id": "d3", "a": "heart", "b": "k3", "res": "heat"}, {"id": "cells", "a": "heart", "b": "tapn", "res": "power"}]),
                W.series("valves", "Leaflets of the four valves", n=4, src="fn:valves"),
                W.spark("fline", "Flow, the last minute", src="line.flow", n=60, every=1.0, marks=[(0.6, "enough", 0)]),
                W.curve("ahead", "Flow, if nothing changes", src="fn:ahead", xhi=8, yhi=1, xunit="quarter hours", marks=[(0.6, "enough", 0)]),
                W.lamp("mains", "The main", {"full": ("Full", 0), "frothing": ("Frothing", 1), "bled": ("Bled", 2)}, src="fn:main_s"),
                W.readout("state", "The muscle", rows=[("w", "It says", "fn:word"), ("l", "Bled for", "fn:left")])],
            "hive": [
                W.bars("heat", "Heat on each deck", items=[("d1", "Deck 1", "fn:heat1"), ("d2", "Deck 2", "fn:heat2"), ("d3", "Deck 3", "fn:heat3")]),
                W.gauge("tgauge", "Temper", src="line.temper", lo=0, hi=1, dec=2, bands=[(0.0, 0.35, 0), (0.35, 0.6, 1), (0.6, 1.0, 2)],
                        marks=[(0.2, "its rest", 0)]),
                W.curve("tahead", "Temper, if nothing changes", src="fn:tahead", xhi=8, yhi=1, xunit="quarter hours"),
                W.readout("care", "Kept for the hive's sake", rows=[("k", "Last water and gel", "fn:kept"), ("g", "The next heart", "fn:lead")])]},
        dials=[Dial("warm", "Warm the chamber", unit="C", hive=36.6, lim=36.9, step=0.1, dir=1, effect="the chamber warms her toward this",
                    tip="A little warmth eases her fear, and with it the beat. Up only.")],
        verbs=[
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=ArgSpec.keys("breathe", "hold", "name", "help"), cd=60.0, cap_gh=6,
                 when=lambda c: "Nobody lies here." if c.nid is None else None if c.n is not None else "She is beyond your sight."),
            Verb("cut", "release", on="slot", label="Lift her out of the heart", fx="free", hold=3.0,
                 tip="The heart stops with her. The Hollow freeze, then stumble for an hour.",
                 when=lambda c: None if c.nid else "Nobody lies here."),
            Verb("free", "release", on="slot", label="Open both cuffs, let her out", fx="free", hold=3.0,
                 tip="The same way out: the heart stops with her."),       # (the framework's own way out, worded and held like it)
            Verb("cock", "sabotage", label="Open the air cock", hold=1.0, effect="(step)",
                 when=lambda c: None if not c.v["bleed"] else "The cock is open already." if c.v["bleed"] == 1 else "The main is bled already."),
            Verb("closecock", "sabotage", label="Close the cock", effect="line_zero:flow:2", alarm=Alarm(found=0.05, noise=("hiss", 0.3)),
                 when=lambda c: None if c.v["bleed"] == 1 and c.v["froth"] >= 1.0 else "Open the air cock first." if not c.v["bleed"] else
                 "The main is bled already." if c.v["bleed"] == 2 else "Wait for the sap to froth."),
            Verb("tap", "loot", label="Tap the conduit", effect="take:lumen_cell:1", tab="machine",
                 when=lambda c: "Tapped already today." if c.v["tapped"] else None if c.v["cell"] else "No cell to spare in the conduit.")],
        seqs=[Seq("bleed", "sabotage", on="device", label="Bleed the main", steps=[
            Step("cock", done=lambda v: bool(v["bleed"])),
            Step(None, done=lambda v: v["froth"] >= 1.0, run=lambda v: v["bleed"] == 1 and v["froth"] < 1.0, prog=lambda v: v["froth"], label="The sap froths"),
            Step("closecock", done=lambda v: v["bleed"] == 2, ready=lambda v: v["bleed"] == 1 and v["froth"] >= 1.0, why="Wait for the sap to froth.")])],
        hive_verbs=("restart", "retune"), vit=("hr", "bp", "temp", "stress", "energy", "con"),
        states={"stilled": ("Still", 2), "idling": ("Idling", 1), "frothing": ("Frothing", 1)},
        cos=[Cos("artery", "color", "Artery glow", "#7aff9a"),
             Cos("beat", "range", "Beat volume (what you hear)", 0.7, lo=0.0, hi=1.0, step=0.05)],
        presets={"Hive": {"artery": "#7aff9a", "beat": 0.7}, "Deep": {"artery": "#4ac070", "beat": 0.9}, "Quiet": {"artery": "#6ad08a", "beat": 0.3}},
        logs={"handover": "A handover: {name} in", "flutter": "The beat fluttered: {why}", "stopped": "The heart stopped"},
        exposure=("held_s",), procedure=())


SEAT = (1.0, 1.15)                      # the couch's top over the hub's floor, and toward the landing from the column's axis (m)
