"""The Choir Lung (docs/hollow-kinds/lung.md; economy_minds.md R1-R8, 7.2; CONTROLS 4.1.12; plan WP-D1.2): six pacers recline
round the foot of the hive's great lung, a mask each, and it breathes as they breathe.

Audit F5, absolute: nothing here sets, slows or paces HER breath.  The lung listens and follows: its one breath is two of
theirs.  Its dial slows only the factory's clock, what it hands on of their rhythm.

What it is, as one chain of causes:

* her breath is her own: `breaths()` reads it from her fear and her effort;
* the lung's period (st.per) is two of their mean breaths, settling over PER_TAU;
* their nerve and their calm are the hive's `rhythm`: mean(0.4 + 0.6 nerve x (1 - fear)) x min(1, pacers / 4) x sync, with
  sync = 1 - 0.6 x strikers / pacers, floor 0.3, over 60 clock s; the ease dial scales what is handed on (panel_math.lung_rhythm);
* their breath is the hive's `pneuma` (0.042 a pacer a game hour, by the ledger through eco_units); each hose valve shut keeps
  a third of it back, a mask lifted keeps hers;
* a mask lifts by itself: fear 0.6, nausea 0.4, blood oxygen under 94.5 (the relief valve); it is laid on again when she is
  calmer.  A mask the player lifted stays off until a Wright lays it on again (the restart chore);
* a pacer may refuse the rhythm (her will flag `strike`).  Two of them within STRIKE_S are one hive-wide stutter: rhythm at
  its floor for STUTTER_S, a jolt of wear in every machine that runs on it (growth faults the worn ones), and the hive notes
  who began.  What is shared between them stays: a tie, and the knowledge that it can be done.

The private process, dev["proc"]:  s  [{on, why, t, w}] a place's mask (on: worn; why it is off: "fear", "sick", "air", "hand";
t: since when; w: her strike as last read); rh the pacers' own rhythm; per, ph the breath; v  [0/1 x 3] the hose valves shut;
off  masks off by hand + valves shut (what the restart chore waits for); brk  [[nid, t]] who broke rhythm lately; stut_t,
stut_u  the last stutter and its end; log  [[who began, how many, t]]; halt_t  since when something waits for a Wright.
"""
import math
import random

from ..core import errors
from ..core.rng import clamp
from . import ambient as AMB
from . import background as BG
from . import cantor as CANTOR
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from . import panel_math as PM
from . import panel_text as T
from . import social as SOC
from .dev_basic import from_spec
from .dev_cradle import f_, fear_of, fx, has_caste, shown, unseen
from .devices import Kind, hive_hand, register
from .panel import Alarm, Cos, Dial, Seq, Step, Verb
from .panel import Wd as W

GH = PM.GAME_HOUR
FEAR_OFF, SICK_OFF, AIR_OFF = 0.59, 0.39, 94.5     # her mask lifts by itself at these, a hair before the row's stops ...
FEAR_ON, SICK_ON, AIR_ON = 0.45, 0.25, 96.0        # ... and is laid on again under these,
REST_S = 20.0                                      # ... no sooner than this (clock s)
CALM_FEAR = 0.2                                    # a pacer's fear out of the world (nobody reads her there)
BPM0, BPM_FEAR, BPM_WORK = 11.0, 10.0, 6.0         # her own breaths a minute: at rest, afraid, spent
PER_LO, PER_HI, PER_TAU = 6.0, 14.0, 20.0          # the lung's period, s, and how fast it follows them
RH_TAU, RH_FLOOR = 60.0, 0.3
STRIKE_K, STRIKE_BG = 0.6, 0.02                    # what a full strike takes of the synchrony; her share out of the world
STUB_REST = 0.45                                   # the anger any stubborn woman held here settles at (captive_mind's own): no cause yet
SPEND_S, REST_TAU = 12.0, 300.0                    # a refusal takes this long to spend her, and she is this long getting it back
STRIKE_S, STUTTER_S = 30.0, 60.0                   # two within this are a stutter; it lasts this
NEAR_S = 60.0                                      # a neighbour's strike still draws her for this long
WEAR_JOLT = (0.004, 0.02)                          # what a stutter's jolt wears a machine that runs on rhythm
UNSEEN_H = 3.0
SEAT_IN = 0.19                                     # she sits this much nearer the axis than her cell's middle (kind_lung.SEAT_IN)
EASED = 1.3                                        # an eased lung breathes this much longer (the client the same: st.ease)
VALVES = 3
SEAT_H = 0.64                                      # a throne's seat over the floor, just over its socket block (kind_lung.SEAT_H)
STEPS = {k: v for k, v in KS.spec("lung")["st"].items() if k != "ph"}     # (the phase is read at every push, never a reason for one)


WHY_OFF = {"fear": "It lifted by itself: she was too frightened.", "sick": "It lifted by itself: she felt sick.",
           "air": "The relief valve lifted it: she needed the hall's air.", "spared": "It lifted by itself: her body needs rest.", "hand": "Lifted by hand. A Wright will lay it on again."}


def _place(rec=None):
    """A place's record; made anew from whatever a save held there (what is no record, or is short of a key, heals)."""
    p = {"on": False, "why": None, "t": 0.0, "w": 0.0}
    if isinstance(rec, dict):
        p.update(on=rec.get("on") is True, why=rec["why"] if rec.get("why") in WHY_OFF else None, t=f_(rec.get("t")), w=clamp(f_(rec.get("w"))))
        if rec.get("say"):
            p["say"] = 1
    return p


def _sound(rec):
    """Is this a place's record as the module writes it?"""
    return (isinstance(rec, dict) and isinstance(rec.get("on"), bool) and "why" in rec and isinstance(rec.get("t"), (int, float))
            and isinstance(rec.get("w"), (int, float)))


def breaths(fear, work=0.0):
    """Her own breaths a minute, as she would breathe with nobody listening: 11 at rest, more afraid or spent."""
    return BPM0 + BPM_FEAR * clamp(fear) + BPM_WORK * clamp(work)


def slots_of(dev):
    """Every place's record, for reading."""
    s = (dev.get("proc") or {}).get("s")
    n = len(dev.get("occ") or ()) or 6
    s = s if isinstance(s, list) else ()
    return [s[i] if i < len(s) and _sound(s[i]) else _place(s[i] if i < len(s) else None) for i in range(n)]


def valves_of(dev):
    v = (dev.get("proc") or {}).get("v")
    return [1 if isinstance(v, list) and i < len(v) and v[i] else 0 for i in range(VALVES)]


def stilled(dev):
    return bool((dev.get("st") or {}).get("still"))


def asleep(dev):
    return stilled(dev) or not ECO.running(dev)


def wearing(dev):
    """The places whose pacer wears her mask while the lung breathes."""
    if asleep(dev):
        return []
    occ = dev.get("occ") or ()
    return [i for i, p in enumerate(slots_of(dev)) if p["on"] and i < len(occ) and occ[i]]


@register
@from_spec
class Lung(Kind):
    kind = "lung"

    # ------------------------------------------------------------------------------------------------ its state
    def st0(self, dev):
        return {"ph": 0.0, "per": 10.0, "rh": 0.3, "pn": 0.0, "mask": 0, "still": 0, "ease": 0, "stut": 0}

    def pr(self, dev):
        """The private process, for writing."""
        p = dev.setdefault("proc", {})
        s = p.get("s")
        if not isinstance(s, list):
            s = p["s"] = []
        for i, rec in enumerate(s):
            if not _sound(rec):
                s[i] = _place(rec)
        while len(s) < max(1, len(dev.get("occ") or ())):
            s.append(_place())
        if not (isinstance(p.get("v"), list) and len(p["v"]) == VALVES):
            p["v"] = valves_of(dev)
        return p

    def body_at(self, dev, slot, n=None):
        """On the seat of her throne, in its cell, turned to the column's axis itself (the cell's own f is only the nearest quarter)."""
        pos, yaw = Kind.body_at(self, dev, slot, n)
        sc = dev.get("sc")
        pos[1] = (sc[slot][1] if isinstance(sc, list) and slot < len(sc) else dev["a"][1]) + SEAT_H
        hub = dev.get("hub")
        if isinstance(hub, (list, tuple)) and len(hub) == 3:
            dx, dz = axis_of(dev, pos)
            if math.hypot(dx, dz) > 0.5:
                yaw = math.atan2(-dx, -dz)
                r = math.hypot(dx, dz)
                pos[0] += SEAT_IN * dx / r
                pos[2] += SEAT_IN * dz / r
        return pos, yaw

    # ------------------------------------------------------------------------------------------------- her mask
    def lift(self, dev, slot, why, now):
        s = self.pr(dev)["s"][slot]
        if not s["on"] and s["why"] == "hand":
            return False                                   # (lifted by hand: it stays so until a Wright comes)
        was = s["on"]
        s.update(on=False, why=why, t=round(now, 1), w=0.0)
        return was

    def don(self, dev, slot, now):
        self.pr(dev)["s"][slot].update(on=True, why=None, t=round(now, 1), w=0.0)

    def reason(self, fear, sick, air, over):
        """Why her mask must be off (None: it may lie on her face)."""
        f, s, a = (FEAR_OFF, SICK_OFF, AIR_OFF) if over else (FEAR_ON, SICK_ON, AIR_ON)
        return "air" if air < a else "sick" if sick >= s else "fear" if fear >= f else None

    def _body(self, n):
        b = n.body
        return fear_of(n), f_(getattr(b, "nausea", 0.0)), f_(getattr(b, "spo2", 98.0), 98.0)

    def fit_mask(self, dev, slot, n, now):
        """The mask against her body now: lifted at its stops at once, laid on again when all three are well under them.
        True when it lifted."""
        s = self.pr(dev)["s"][slot]
        why = self.reason(*self._body(n), over=s["on"])
        if s["on"]:
            return self.lift(dev, slot, why, now) if why else False
        if why is None and s["why"] != "hand" and not asleep(dev) and (s["why"] is None or now - f_(s["t"]) >= REST_S):
            self.don(dev, slot, now)
        elif s["why"] is None and why:
            s["why"] = why
        return False

    # ------------------------------------------------------------------------------------- a pacer in the world
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        self.pr(dev)["s"][slot] = _place()
        ah.update(strike=0.0, stut=f_((dev.get("proc") or {}).get("stut_t")))
        self.fit_mask(dev, slot, n, now)
        self.publish(dev)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        """Once a real second: her mask, and whether she breathes with the ring or against it."""
        ev = []
        s = self.pr(dev)["s"][slot]
        if self.fit_mask(dev, slot, n, now) or s.pop("say", 0):
            ev.append("mask")
        strike = clamp(f_(ah.get("strike")))
        pr = self.pr(dev)
        w0 = f_(s["w"])
        s["w"] = strike if s["on"] and not asleep(dev) else 0.0
        if s["w"] > 0.5 >= w0:
            self.broke(H, hive, dev, n.id, now)
        t = f_(pr.get("stut_t"))
        if t > f_(ah.get("stut")):
            ah["stut"] = t
            ev.append("stutter")
        return ev

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Her body is failing: the mask comes off, nothing else is ever done to her here."""
        return ["mask"] if self.lift(dev, slot, "spared", now) else []

    # ------------------------------------------------------------------------------------- the strike, the stutter
    def broke(self, H, hive, dev, nid, now):
        """She has just broken rhythm.  Alone it is a dent in the synchrony; with another inside STRIKE_S it is a stutter."""
        pr = self.pr(dev)
        brk = [b for b in pr.get("brk") or [] if now - f_(b[1]) <= NEAR_S and b[0] != nid]
        with_her = [b for b in brk if now - f_(b[1]) <= STRIKE_S]
        brk.append([nid, round(now, 1)])
        pr["brk"] = brk[-12:]
        if not with_her or now < f_(pr.get("stut_u")):
            return
        first = min(with_her, key=lambda b: f_(b[1]))[0]
        self.stutter(H, hive, dev, [b[0] for b in with_her] + [nid], first, now)

    def stutter(self, H, hive, dev, who, first, now):
        pr = self.pr(dev)
        st = dev["st"]
        pr["stut_t"], pr["stut_u"] = round(now, 1), round(now + STUTTER_S, 1)
        st["stut"] = int(f_(st.get("stut"))) + 1
        pr["rh"] = RH_FLOOR
        self.hand_on(hive, dev, now)
        name = str(H.name_of(first) or "someone").split()[0]
        H.devices.log(dev, "strike", 2, n=len(who))
        H.devices.log(dev, "stutter", 2, name=name, cause="a breath strike")
        pr["log"] = ((pr.get("log") or []) + [[name, len(who), round(now, 1)]])[-6:]
        CANTOR.note(hive, first, "strike", now=now)
        AMB.event(hive, "strike_t", now)
        AMB.event(hive, "stutter_t", now)
        for i, a in enumerate(who):
            SOC.learn(H, hive, a, "strike", deck=int(dev.get("deck") or 1), s=0.9, now=now)
            for b in who[i + 1:]:
                SOC.bond(H, a, b, SOC.TIE_SHARED, now)
        # every belt and pump that ran to their breath jerks: a little wear at once (growth faults the worn ones)
        for d in (hive.get("devices") or {}).values():
            if d is not dev and not d.get("broken") and "rhythm" in ((KS.SPECS.get(d.get("kind")) or {}).get("mult") or ()):
                d["wear"] = round(min(1.0, f_(d.get("wear")) + random.uniform(*WEAR_JOLT)), 5)
        a = dev["a"]
        fx(H, {"t": "fx", "kind": "hollow_strike", "pos": [a[0] + 0.5, a[1] + 1.0, a[2] + 0.5], "dev": dev["id"]}, a)
        H.devices.touch(dev, now=True)

    # ------------------------------------------------------------------------------------- out of the world
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        """She rests: nothing of her is taken.  Nobody reads her fear there: a mask that lifted by itself is laid on again."""
        s = self.pr(dev)["s"][slot]
        if not s["on"] and s["why"] != "hand" and not asleep(dev) and (s["why"] is None or now - f_(s["t"]) >= REST_S):
            self.don(dev, slot, now)
        s["w"] = KS.will(None, "strike", STRIKE_BG)

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        Kind.catch_up(self, H, hive, dev, slot, n, ah, dtc, now)
        ah["stut"] = f_((dev.get("proc") or {}).get("stut_t"))      # (a stutter while she was away: she did not hear it)
        self.fit_mask(dev, slot, n, now)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        self.pr(dev)["s"][slot] = _place()
        self.publish(dev)

    # ------------------------------------------------------------------------------------- the lung itself
    def pacers(self, H, dev):
        """[(slot, nerve, fear, breaths a minute, strike, when her session ends out of the world)] of the masked pacers who
        are not failing."""
        on = set(wearing(dev))
        out = []
        sl = slots_of(dev)
        for o in BG.occ_of(H, dev).get(dev["id"], ()):
            i = o["slot"]
            if i not in on or o["failing"]:
                continue
            n = H.s.npcs.active.get(o["nid"])
            end = None
            if n is None:
                end = ((H.s.npcs.index.get(o["nid"]) or {}).get("taken") or {}).get("end_t")
            fear = fear_of(n) if n is not None else CALM_FEAR
            work = 1.0 - f_(getattr(n.body, "energy", 1.0), 1.0) if n is not None else 0.0
            nerve = clamp(f_(((o["med"] or {}).get("grade") or {}).get("nerve"), 0.5))
            out.append((i, nerve, clamp(fear), breaths(fear, work), clamp(f_(sl[i]["w"])), end))
        return out

    @staticmethod
    def beat_of(ps):
        """(the rhythm this ring would settle at, its synchrony)."""
        if not ps:
            return RH_FLOOR, 1.0
        n = len(ps)
        sync = 1.0 - STRIKE_K * sum(p[4] for p in ps) / n
        mean = sum(0.4 + 0.6 * p[1] * (1.0 - p[2]) for p in ps) / n
        return max(RH_FLOOR, mean * min(1.0, n / 4.0) * sync), sync

    def hand_on(self, hive, dev, now):
        """The ring's rhythm onto the hive's line, less what the dial holds back: the economy's own settle knows neither her
        fear nor her mask nor the dial (runs/d1-lung/needs.md).  Never over a sabotage that holds the line down."""
        if not ECO.is_v2(hive):
            return
        eco = hive["eco"]
        if any(x.get("line") == "rhythm" for x in ECO._live_holds(eco, now)):
            return
        # (two lungs share the one line: each hands on its share of what the best of them keeps)
        eco["line"]["rhythm"] = round(max(RH_FLOOR, PM.lung_rhythm(f_(self.pr(dev).get("rh"), RH_FLOOR), P.dial(dev, "ease"))), 6)

    def eco_units(self, hive, dev, res, occ):
        """The ledger's working units: the masked pacers not failing; of the pneuma, less a third a valve shut."""
        if asleep(dev):
            return 0.0
        on = set(wearing(dev))
        n = float(sum(1 for o in occ if not o["failing"] and o["slot"] in on))
        return n * (1.0 - sum(valves_of(dev)) / float(VALVES)) if res == "pneuma" else n

    def settle(self, dev, ps, dt, choking=False):
        """dt clock seconds of the lung with these pacers."""
        pr = self.pr(dev)
        # 1. their rhythm, settling; at its floor in a stutter
        want, sync = self.beat_of(ps)
        pr["sync"] = round(sync, 4)
        rh = f_(pr.get("rh"), RH_FLOOR)
        pr["rh"] = RH_FLOOR if choking else rh + (want - rh) * (1.0 - math.exp(-dt / RH_TAU))
        # 2. its breath follows theirs: one of its breaths is two of the ring's mean
        if asleep(dev):
            return
        goal = clamp(120.0 / (sum(p[3] for p in ps) / len(ps)), PER_LO, PER_HI) if ps else PER_HI
        per = clamp(f_(pr.get("per"), 10.0), PER_LO, PER_HI)
        now_per = goal + (per - goal) * math.exp(-dt / PER_TAU)
        turns = (dt + PER_TAU * math.log(now_per / per)) / goal                # (the integral of dt / per(t))
        pr["ph"] = (f_(pr.get("ph")) + turns / (EASED if (dev.get("st") or {}).get("ease") else 1.0)) % 1.0
        pr["per"] = now_per

    def work(self, H, hive, dev, dtc, now):
        pr = self.pr(dev)
        dtc = max(0.0, dtc)
        t0 = now - dtc
        # out of the world a pacer's mask is laid on by bg, which runs after this: hers counts from the step's start
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid and nid not in H.s.npcs.active:
                self.bg(H, hive, dev, i, nid, None, 0.0, t0)
        ps = self.pacers(H, dev)
        # (one long step lands where many short ones do: cut where a session or a stutter ends, closed forms between)
        cuts = {f_(p[5]) for p in ps if p[5] is not None} | {f_(pr.get("stut_u"))}
        cuts = [t0] + sorted(c for c in cuts if t0 < c < now) + [now]
        for a, b in zip(cuts, cuts[1:]):
            here = [p for p in ps if p[5] is None or f_(p[5]) > a]
            self.settle(dev, here, b - a, choking=a < f_(pr.get("stut_u")))
        self.hand_on(hive, dev, now)
        # 3. the hive sets right what was undone: seen, a Wright's chore; unseen, a Wright all the same, UNSEEN_H later
        if not self.waits(dev):
            pr.pop("halt_t", None)
        else:
            t0 = pr.setdefault("halt_t", round(now - dtc, 1))
            if not dev.get("broken") and now - f_(t0) >= UNSEEN_H * GH and unseen(H, dev) and has_caste(H, hive, "wright"):
                self.restart(H, hive, dev, "hive", push=False)
        self.publish(dev, hive)
        return shown(dev, STEPS)

    def publish(self, dev, hive=None):
        """What the tile shows, from the process."""
        pr, st = self.pr(dev), dev["st"]
        st["ph"], st["per"] = round(f_(pr.get("ph")), 3), round(f_(pr.get("per"), 10.0), 2)
        st["mask"] = sum(1 << i for i in wearing(dev))
        ease = P.dial(dev, "ease")
        st["ease"] = 1 if ease is not None and ease < 0.995 else 0
        pr["off"] = sum(1 for p in slots_of(dev) if p["why"] == "hand") + sum(valves_of(dev))
        if hive is not None and ECO.is_v2(hive):
            L = hive["eco"]["line"]
            st["rh"], st["pn"] = round(f_(L.get("rhythm")), 3), round(f_(L.get("pneuma")), 3)

    # ------------------------------------------------------------------------------------- the hive's hand
    @staticmethod
    def waits(dev):
        """Is there something here for a Wright to set right?"""
        return stilled(dev) or f_((dev.get("proc") or {}).get("off")) >= 1 or (not ECO.running(dev) and not dev.get("broken"))

    def restart(self, H, hive, dev, by=None, push=True):
        """A Wright opens the hose valves, lays the masks on again where they may lie, and the lung draws breath.  The hive's
        own hand only.  What the stilling held down is let go with it (ECONOMY 2.11): the pipes fill again from nothing, the rhythm
        climbs from its floor."""
        try:
            if not hive_hand(H, hive, by) or dev.get("broken") or not self.waits(dev):
                return False
            ECO.resume(dev, by, hive=hive)
            ECO.mend(hive, dev, now=H.now())
            pr = self.pr(dev)
            pr["v"] = [0] * VALVES
            dev["st"]["still"] = 0
            for s in pr["s"]:
                if s["why"] == "hand":
                    s.update(why=None, t=0.0)
            now = H.now()
            for i, nid in enumerate(dev.get("occ") or ()):
                n = H.s.npcs.active.get(nid) if nid else None
                if n is not None:
                    self.fit_mask(dev, i, n, now)
            pr.pop("halt_t", None)
            self.publish(dev)
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("a Hollow device: starting the Choir Lung", who=(dev or {}).get("id"))
            return False

    # ------------------------------------------------------------------------------------- her mind
    def feel(self, H, n, ah, rt, cm, c, now, dt):
        """What lying there does to her, and who of the ring has just refused (her ties to them pull at her)."""
        dev = ((H.hives.get(ah.get("hive")) or {}).get("devices") or {}).get(ah.get("dev"))
        if not isinstance(dev, dict):
            return
        me = next((i for i, o in enumerate(dev.get("occ") or ()) if o == n.id), None)
        s = slots_of(dev)[me] if me is not None else _place()
        cm["lung_on"] = bool(s["on"]) and not asleep(dev)
        best = 0.0
        for nid, t in (dev.get("proc") or {}).get("brk") or ():
            if nid != n.id and 0.0 <= now - f_(t) <= NEAR_S:
                best = max(best, 0.35 + 0.65 * SOC.tie(H, n.id, nid))       # (a stranger's stand counts too, but see _cause)
        cm["lung_tie"] = round(best, 3)
        # breathing against the great lung is hard work: it spends her, and what is spent comes back over game hours
        spent = clamp(f_(cm.get("lung_spent")))
        cm["lung_spent"] = round(min(1.0, spent + dt / SPEND_S) if f_(ah.get("strike")) > 0.5 else spent * math.exp(-max(0.0, dt) / REST_TAU), 4)
        cm["lung_choke"] = now < f_((dev.get("proc") or {}).get("stut_t"), -1e9) + 15.0
        w = (H.hives.get(ah.get("hive")) or {}).get("name")
        if cm["lung_on"]:
            n.mind.approach("fear", 0.15 if P.dial(dev, "ease") in (None, 1.0) else 0.08, 0.004, None,
                            "the big lung only listens to me, it asks nothing", w, now)
            if c["held_d"] > 2.0 * GH:
                n.mind.approach("boredom", 0.3, 0.01, None, "lying here being breathed along with", w, now)
        elif stilled(dev):
            cm["hope"] = clamp((cm.get("hope") or 0.0) + 0.001 * dt)

    @staticmethod
    def _cause(c, cm):
        """(her grievance, what pulls at her): why she would refuse at all.  A grievance is anger over what any stubborn woman
        held here lives with; the pull is a friend of the ring who has just refused, a stranger only to one who is angry herself."""
        wrong = clamp((c["Ag"] - STUB_REST * c["stub"]) / 0.5)
        pull = f_(cm.get("lung_tie"))
        return wrong, pull if pull >= 0.55 or wrong > 0.1 else 0.0

    def scores(self, c, d, cm, now):
        on = cm.get("lung_on", True)
        wrong, pull = self._cause(c, cm)
        # (no cause, no strike: an untouched ring only breathes)
        strike = 0.45 * max(0.0, d["resist"]) + 0.8 * wrong + 0.5 * pull + 0.2 * c["stub"] - 1.5 * f_(cm.get("lung_spent"))
        return {"breathe": 0.3 + 0.3 * c["calm"] + 0.15 * c["disciplined"] + 0.25 * c["tone"] - 0.6 * c["F"] - 0.2 * c["Ag"],
                "strike": strike if on and (wrong > 0.1 or pull > 0.0) else -1.0,
                # (a breath that catches: fright and worry, and the great lung choking over her)
                "stutter": 0.8 * c["F"] + 0.5 * c["X"] - 0.3 * c["courage"] + (0.4 if cm.get("lung_choke") else 0.0) if on else -1.0}

    def body_text(self, n, now):
        ah = n.d.get("ahold") or {}
        on = (ah.get("strike") or 0.0) > 0.5
        if on:
            return "You are breathing against the mask on purpose, quick when the others are slow, and the great lung falters over you."
        return ("Your breath goes in and out at its own pace, and a second later the great sacs over you do the same. "
                "The chair holds your weight; only your wrists are fast.")

    # ------------------------------------------------------------------------------------- what the panel reads
    def snap(self, H, dev, slot, n, ah):
        """bpm: her own breaths a minute; mk: does she wear the mask; ag: does she breathe against the ring."""
        s = slots_of(dev)[slot] if slot is not None else _place()
        fear = fear_of(n)
        work = 1.0 - f_(getattr(n.body, "energy", 1.0), 1.0)
        return {"bpm": round(breaths(fear, work), 1), "mk": 1 if s["on"] and not asleep(dev) else 0, "ag": 1 if f_(s["w"]) > 0.5 else 0}

    _ring = (None, None, None)                             # (the machine's own half of the values as last worked out: dev, what it stood on, values)

    def ring_vals(self, H, hive, dev):
        """What the panel reads of the whole machine: the same for every place, so worked out once for as long as nothing it
        is made of has changed (a pass reads the values of all six)."""
        st, pr = dev.get("st") or {}, dev.get("proc") or {}
        eco = hive["eco"] if ECO.is_v2(hive) else None
        L = eco["line"] if eco else {}
        s, now = pr.get("s"), H.now()
        key = (now, tuple(dev.get("occ") or ()), tuple([p["on"] if type(p) is dict and "on" in p else None for p in s]) if type(s) is list else None, repr(pr.get("v")),
               asleep(dev), stilled(dev), self.waits(dev), st.get("ease"), st.get("per"), st.get("ph"),
               pr.get("sync"), pr.get("rh"), L.get("rhythm"), L.get("pneuma"), (eco or {}).get("pacers"), len((eco or {}).get("hold") or ()), len(pr.get("log") or ()))
        if self._ring[0] is dev and self._ring[1] == key:
            return self._ring[2]
        sl, val, occ, sleep = slots_of(dev), valves_of(dev), dev.get("occ") or (), asleep(dev)
        ring = [1 if not sleep and i < len(occ) and occ[i] and i < len(sl) and sl[i]["on"] else 0 for i in range(6)]
        n_on = sum(ring)
        per = f_(st.get("per"), 10.0) * (EASED if st.get("ease") else 1.0)
        rh, pn = clamp(f_(L.get("rhythm"), 0.6)), clamp(f_(L.get("pneuma"), 0.6))
        opened = 1.0 - sum(val) / float(VALVES)
        made = 0.0 if sleep else 0.042 * n_on * opened
        beds = min(1.0, 0.12 * f_((eco or {}).get("pacers")))              # (the ledger's own reckoning of what the ring does for the vines)
        shut = {x.get("line") for x in ECO._live_holds(eco, now)} & {"pneuma", "rhythm"} if eco else ()
        out = {
            "lung": {"hz": 0.0 if sleep else round(1.0 / per, 3), "amp": 0.0 if sleep else 0.9, "ph0": round(f_(st.get("ph")), 2)},
            "lbpm": 0.0 if sleep else round(60.0 / per, 1), "sync": 0.0 if not n_on else clamp(f_(pr.get("sync"), 1.0)),
            "ring": {"cells": ring, "angle": 0.0},
            "worn": n_on, "anymask": n_on > 0,
            "dec": not any(p["on"] for p in sl), "v1": bool(val[0]), "v2": bool(val[1]), "v3": bool(val[2]),
            "pipes": {"cells": [0.0 if v or sleep else round(pn, 2) for v in val]},
            "still": stilled(dev), "sleep": sleep,
            "vines": "x%.2f" % (1.0 + beds), "gives": "%.3f a game hour" % made,
            "out": "x%.2f" % PM.throughput(rh), "waits": self.waits(dev),
            "word": "The lung lies still." if sleep else "Nobody breathes for it: it idles." if not n_on
                    else "It draws one breath for two of theirs, %.1f s long%s" % (per, "; something down the line holds what it gives." if shut else "."),
            "way": {"e": {"breath": round(n_on / 6.0, 2), "wind": round(opened * n_on / 6.0, 2) if not sleep else 0.0,
                          "beat": 0.0 if sleep else round(rh, 2), "beds": round(beds, 2)},
                    "n": {"lung": 2 if sleep else 1 if n_on < 4 else 0}},
            "stutters": [{"who": x[0], "n": str(x[1]), "t": T.ago_words(max(0.0, now - f_(x[2])))} for x in reversed(pr.get("log") or [])],
            "rhythm0": clamp(f_(pr.get("rh"), RH_FLOOR))}
        self._ring = (dev, key, out)
        return out

    def vals(self, H, hive, dev, slot, n, sm):
        ring = self.ring_vals(H, hive, dev)
        occ = dev.get("occ") or ()
        here = slot is not None and slot < len(occ) and bool(occ[slot])
        s = _place()
        bpm = 0.0
        if here:
            rec = (dev.get("proc") or {}).get("s")
            rec = rec[slot] if isinstance(rec, list) and slot < len(rec) else None
            s = rec if _sound(rec) else _place(rec)
            fear = fear_of(n) if n is not None else CALM_FEAR
            bpm = breaths(fear, 1.0 - f_(getattr(n.body, "energy", 1.0), 1.0) if n is not None else 0.0)
        on = bool(here and s["on"] and not ring["sleep"])
        out = dict(ring)
        out.update(
            bpm=round(bpm, 1), masked=on, against=on and f_(s["w"]) > 0.5, stead=0.0 if not on else round(clamp(1.0 - f_(s["w"])), 2),
            wave={"hz": round(bpm / 60.0, 3), "amp": 0.75 if here else 0.0, "ph0": 0.0}, unmasked=not on,
            maskw="Nobody lies here." if not here else "On her face. It follows her." if on
                  else WHY_OFF.get(s["why"], "Off. The lung is asleep." if ring["sleep"] else "Off."))
        return out

    def exposure(self, H, hive, dev, slot, n, sm):
        """It takes nothing of her: only the hours (the panel adds held_s itself)."""
        return {}

    def lamp(self, H, hive, dev):
        if stilled(dev):
            return "stilled"
        return "choking" if H.now() < f_((dev.get("proc") or {}).get("stut_u")) and ECO.running(dev) else None

    # ------------------------------------------------------------------------------------- the player's hand
    def do_unmask(self, H, hive, dev, slot, arg, by, conn):
        if self.lift(dev, slot, "hand", H.now()):
            self.pr(dev)["s"][slot]["say"] = 1             # (she feels it at her next breath: tick)
        self._tag(H, hive, dev, by, "unmask")
        self.publish(dev, hive)

    def do_decouple(self, H, hive, dev, slot, arg, by, conn):
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid:
                s = self.pr(dev)["s"][i]
                if s["on"]:
                    s["say"] = 1
                s.update(on=False, why="hand", t=round(H.now(), 1), w=0.0)
        self._tag(H, hive, dev, by, "decouple")
        self.publish(dev, hive)

    @staticmethod
    def _tag(H, hive, dev, by, eff):
        """What the player's hand costs the hive is written down as the player's (audit F1(1)), until a Wright has been."""
        for what in ("line:rhythm", "line:pneuma", "deck:%d" % int(dev.get("deck") or 1)):
            ECO.tag(hive, what, UNSEEN_H, by, dev_id=dev.get("id"), eff=eff, now=H.now())

    def _shut(self, hive, dev, i):
        self.pr(dev)["v"][i] = 1
        self.publish(dev, hive)

    def do_valve1(self, H, hive, dev, slot, arg, by, conn):
        self._shut(hive, dev, 0)
        self._tag(H, hive, dev, by, "decouple")

    def do_valve2(self, H, hive, dev, slot, arg, by, conn):
        self._shut(hive, dev, 1)
        self._tag(H, hive, dev, by, "decouple")

    def do_valve3(self, H, hive, dev, slot, arg, by, conn):
        """The third valve: nothing left to breathe through.  The verb's own effect empties the pneuma; the rhythm goes with
        it here, both tagged as the player's for their hours (audit F1(1))."""
        got = ECO.sabotage(H, hive, dev, "line_zero:rhythm:2", by, now=H.now())
        if not got.get("ok"):
            return "It will not turn."
        pr = self.pr(dev)
        pr["rh"] = RH_FLOOR
        dev["st"]["still"] = 1
        self._shut(hive, dev, 2)
        H.devices.log(dev, "stilled", 2)

    def emergency(self, H, hive, dev, slot):
        """The override: every mask up; the framework frees her next."""
        self.lift(dev, slot, "hand", H.now())

    # ===================================================================================================== the table
    controls = P.Controls(
        head=[W.gauge("mult", "Throughput", src="pm:throughput(line.rhythm)", lo=0.85, hi=1.1, dec=2,
                      marks=[(0.925, "the rhythm's floor", 1)], tip="What every machine of the hive makes of its work, by how well the ring breathes together."),
              W.meter("rhy", "Rhythm", src="line.rhythm", lo=0, hi=1, marks=[(0.3, "its floor", 1), (0.45, "stutters", 1)])],
        tabs={
            "held": [
                W.wave("breath", "Her breath", src="fn:wave", shape="breath", scope="slot", tip="Hers. Nothing here changes it."),
                W.readout("hers", "Her breath, counted", rows=[("bpm", "Breaths a minute", "fn:bpm"), ("mk", "The mask", "fn:maskw")], scope="slot"),
                W.meter("stead", "In time with the ring", src="fn:stead", lo=0, hi=1, scope="slot", tip="A pacer breathing against the ring takes from the whole hive's rhythm."),
                W.spark("pulse_t", "Pulse", src="vit.hr", n=60, lo=40, hi=160, dec=0, every=1.0, scope="slot"),
                W.seq("out")],
            "machine": [
                W.wave("lung", "The lung", src="fn:lung", shape="breath"),
                W.note("word", "What it follows", src="fn:word"),
                W.meter("sync", "Synchrony", src="fn:sync", lo=0, hi=1),
                W.ring("masks", "Masks worn", n=6, src="fn:ring"),
                W.gauge("pneuma", "Pneuma", src="line.pneuma", lo=0, hi=1, marks=[(0.3, "capsules coast below", 1)]),
                W.series("pipes", "The three pipes", n=3, labels=["first", "second", "third"], src="fn:pipes"),
                W.flow("way", "Where their breath goes", src="fn:way",
                       nodes=[{"id": "ring", "label": "The ring", "x": 0, "y": 0.5, "kind": "bone"}, {"id": "lung", "label": "The lung", "x": 0.4, "y": 0.5, "kind": "gland"},
                              {"id": "caps", "label": "Capsules", "x": 0.95, "y": 0.1, "kind": "bone"}, {"id": "belts", "label": "Belts and pumps", "x": 0.95, "y": 0.5, "kind": "bone"},
                              {"id": "vines", "label": "Vine beds", "x": 0.95, "y": 0.9, "kind": "gland"}],
                       edges=[{"id": "breath", "a": "ring", "b": "lung", "res": "pneuma"}, {"id": "wind", "a": "lung", "b": "caps", "res": "pneuma"},
                              {"id": "beat", "a": "lung", "b": "belts", "res": "torque"}, {"id": "beds", "a": "lung", "b": "vines", "res": "water"}]),
                W.dial("ease")],
            "hive": [
                W.spark("rh_t", "Rhythm, the last minutes", src="line.rhythm", n=60, every=2.0, marks=[(0.3, "its floor", 1)]),
                W.list("stutter", "Stutters", cols=[("who", "Who began"), ("n", "Pacers"), ("t", "When")], src="fn:stutters"),
                W.readout("vines", "Vine beds", rows=[("x", "They refill", "fn:vines"), ("g", "Pneuma given", "fn:gives"), ("o", "Every output", "fn:out")])],
            "tamper": [W.seq("still")]},
        dials=[Dial("ease", "Ease the lung", unit="x", hive=1.0, lim=0.6, step=0.05, dir=-1,
                    tip="Slows the clock it gives the factory. The women breathe as they please. A Wright's service puts it back.")],
        verbs=[
            Verb("unmask", "care", on="slot", label="Unmask her", tip="She breathes the hall's air until a Wright comes round.",
                 when=lambda c: None if c.v["masked"] else "Her mask is off."),
            Verb("free", "release", on="slot", label="Open her cuffs", fx="free", when=lambda c: None if not c.v["masked"] else "Lift her mask first."),
            Verb("decouple", "sabotage", label="Decouple the masks", effect="(step)", when=lambda c: None if c.v["anymask"] else "No mask is on."),
            Verb("valve1", "sabotage", label="Close the first hose valve", hold=1.0, effect="(step)",
                 when=lambda c: "It is shut." if c.v["v1"] else None if not c.v["anymask"] else "Decouple the masks first."),
            Verb("valve2", "sabotage", label="Close the second hose valve", hold=1.0, effect="(step)",
                 when=lambda c: "It is shut." if c.v["v2"] else None if c.v["v1"] else "Close the first valve first."),
            Verb("valve3", "sabotage", label="Close the third hose valve", hold=1.0, effect="line_zero:pneuma:2",
                 alarm=Alarm(now=0.10, why="every unit feels the rhythm fall"),
                 when=lambda c: "It is shut." if c.v["v3"] else None if c.v["v2"] else "Close the second valve first.")],
        seqs=[Seq("out", "release", on="slot", label="Free her", steps=[
                  Step("unmask", done=lambda v: not v["masked"]),
                  Step("free", done=lambda v: v["occ"] is None, ready=lambda v: not v["masked"], why="Lift her mask first.")]),
              Seq("still", "sabotage", on="device", label="Still the lung", steps=[
                  Step("decouple", done=lambda v: not v["anymask"]),
                  Step("valve1", done=lambda v: v["v1"], ready=lambda v: not v["anymask"], why="Decouple the masks first."),
                  Step("valve2", done=lambda v: v["v2"], ready=lambda v: v["v1"], why="Close the first valve first."),
                  Step("valve3", done=lambda v: v["still"], ready=lambda v: v["v2"], why="Close the second valve first.")])],
        override="Lift every mask", overload=True, hive_verbs=("restart",),
        slotmap={"layout": "ring6", "fields": [("bpm", "Breaths a minute", "", "fn:bpm"), ("hr", "Pulse", "", "vit.hr"), ("sync", "In time", "", "fn:stead")]},
        vit=("hr", "spo2", "stress", "energy", "con"), states={"stilled": ("Stilled", 2), "choking": ("Choking", 2)},
        cos=[Cos("membrane", "color", "Membrane glow", "#c8b0b8"), Cos("breath", "color", "Breath-pulse hue (ceilings)", "#9fffc0")],
        presets={"Hive": {"membrane": "#c8b0b8", "breath": "#9fffc0"}, "Dusk": {"membrane": "#a88898", "breath": "#ffc89f"},
                 "Pale": {"membrane": "#e0d8d8", "breath": "#d8f0ff"}},
        logs={"stutter": "{name} broke rhythm: {cause}", "strike": "A breath strike: {n} pacers", "stilled": "The lung stilled"},
        exposure=(), procedure=())


def axis_of(dev, pos):
    """(dx, dz) from pos to the column's axis: the corner between the hub's cell and the three before it, whatever way the
    hive is turned: the middle of the six thrones' cells says on which side of the hub's cell it lies."""
    hub, sc = dev["hub"], dev.get("sc") or ()
    ax, az = hub[0] + 0.5, hub[2] + 0.5
    if len(sc) >= 2:
        mx = sum(c[0] for c in sc) / len(sc) + 0.5
        mz = sum(c[2] for c in sc) / len(sc) + 0.5
        ax += clamp((mx - ax) * 2.0, -0.5, 0.5) if abs(mx - ax) > 0.05 else 0.0
        az += clamp((mz - az) * 2.0, -0.5, 0.5) if abs(mz - az) > 0.05 else 0.0
    return ax - pos[0], az - pos[2]
