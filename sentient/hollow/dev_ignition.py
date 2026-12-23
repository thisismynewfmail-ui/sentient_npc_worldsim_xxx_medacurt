"""The Spark Gallery (key `ignition`): four women stand on pedestals of resin round a spire of bone and glass, both hands
on a globe.  A belt off the hive's torque hums up the column; what gathers on the four is the hive's `charge`: a
launch spends 0.6 of it, a dark deck's black start 1.0.  The bolt goes up the spire, never through anybody.

What it does to her: her hair lifts, her fingers prickle, it tires her (med.strain +0.02 a working game hour).  What stops
it: a globe grounded (its pedestal gathers nothing), the belt slipped off, a heart over 130 (hers gathers nothing, and the
spire holds its bolt while anyone's is), a failing body, the end of her session, the hive's torque under 0.3.

Two numbers a watcher reads: the hive's line `charge` (the economy's: economy.lines_settle puts it, from the row's rate x
eco_units) and each place's field, 0..1 - in dev["proc"]["s"][slot] its value f at the clock time t, on its way to tgt at r
a second: a panel, a tick and a long background beat all read the same value for the same clock time."""
import math

from ..core import errors
from ..core.rng import clamp
from . import cantor as CANTOR
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from . import panel_text as T
from .dev_basic import from_spec
from .dev_cradle import every, f_, fear_of, fx, has_caste, med_of, shown, sm_med, unseen
from .devices import Kind, hive_hand, register
from .kspec.ignition import ROW
from .panel import Alarm, Cos, Seq, Step, Verb
from .panel import Wd as W

GH = ECO.GAME_HOUR
STRAIN = ROW["med"]["strain"]
TORQUE_MIN = ROW["eats"]["torque"]              # under this the belt only drags
UNREST_K, UNREST_BG = 0.5, ROW["mind"]["bg"]["unrest"]      # her charge x (1 - 0.5 unrest); her share out of the world
CALM_BASE, CALM_K = 0.6, 0.4                    # ... x (0.6 + 0.4 calm); calm: 1 - her fear (the Cantor's reading of it)
CALM_BG = 0.7                                   # a woman the hive stands here unseen; one who leaves the world keeps her last
HOT, COOL = 130.0, 124.0                        # bpm: over the first the spire waits; under the second the count is ready again
ARC_GAP = 90.0                                  # clock seconds between two discharges
DROP = 0.15                                     # a fall of the pile the leak does not explain: it was spent
RISE_S, FADE_S, GROUND_S = 0.05, 0.02, 0.2      # the field's pace a clock second: gathering, fading with the belt off, grounded
LOW = 0.05                                      # a field under this is gone: the straps may be lifted
PED_H = 0.64                                    # her soles above the cell's floor (the pedestal block's top is at 0.625)
CHAINS = 4
SHARE_LO, SHARE_STEPS = CALM_BASE * (1.0 - UNREST_K), 3      # the least a gathering woman gives; st["gat"] tells her share in thirds
UNSEEN_H = {c["job"]: c["unseen_h"] for c in ROW["chores"]}
NOTHING = {"f": 0.0, "t": 0.0, "tgt": 0.0, "r": FADE_S, "calm": CALM_BG}


def _name(H, nid):
    return str(H.name_of(nid) or "someone").split()[0]


def ramp(p, now):
    """The place's field at clock time `now`, 0..1: from f at t toward tgt, r a second."""
    f0, tgt = f_(p.get("f")), f_(p.get("tgt"))
    d = f_(p.get("r"), FADE_S) * max(0.0, now - f_(p.get("t")))
    return clamp(min(tgt, f0 + d) if tgt >= f0 else max(tgt, f0 - d))


@register
@from_spec
class Ignition(Kind):
    kind = "ignition"

    # ------------------------------------------------------------------------------------------------- its state
    # st["on"]            False once the belt was stopped (the economy's mark, ECO.resume clears it; never in the row's `st`)
    # st["gat"]           two bits a pedestal: 0 it gathers nothing, 1..3 how well (share()): the globes, the hair, the floor's veins
    # st["gnd"]           a bit a pedestal: its globe grounded (by the player, or by a ground chain)
    # proc["s"][slot]     the place: its field's ramp, calm (hers, 0..1), ev (the words her mind is owed), done (her
    #                     session is over: nothing more is asked of her until somebody else stands here)
    # proc: c0 (the pile as last seen), arc_t, arc (a bolt waiting: why), dark (a failed deck, 1..3; 0 none), halt_t, jam_t, dark_t
    def st0(self, dev):
        return {"ch": 0.0, "bs": 0.0, "gat": 0, "gnd": 0, "slip": 0, "bleed": 0}

    def look(self, dev, slot):
        """The place's record for reading (a copy with defaults: vals, exposure and `when` never write)."""
        return dict(NOTHING, **(P._place(dev, slot) or {}))

    def place(self, dev, slot):
        """The place's record for writing.  What is no record (junk in a save) is a fresh one from here on."""
        pr = self.proc(dev)
        if not isinstance(pr.get("s"), list):
            pr["s"] = []
        s = pr["s"]
        while len(s) <= slot:
            s.append(dict(NOTHING))
        if not isinstance(s[slot], dict):
            s[slot] = dict(NOTHING)
        return s[slot]

    def tile(self, dev):
        if not isinstance(dev.get("st"), dict):
            dev["st"] = self.st0(dev)
        return dev["st"]

    def proc(self, dev):
        if not isinstance(dev.get("proc"), dict):
            dev["proc"] = {}
        return dev["proc"]

    def body_at(self, dev, slot, n=None):
        """On her pedestal, her face to the spire (the middle of the four)."""
        pos, yaw = Kind.body_at(self, dev, slot, n)
        sc = dev.get("sc")
        if isinstance(sc, list) and len(sc) >= 2 and 0 <= slot < len(sc):
            cx = sum(c[0] for c in sc) / len(sc) + 0.5
            cz = sum(c[2] for c in sc) / len(sc) + 0.5
            dx, dz = cx - pos[0], cz - pos[2]
            if abs(dx) + abs(dz) > 0.01:
                yaw = math.atan2(-dx, -dz)
            return [pos[0], sc[slot][1] + PED_H, pos[2]], yaw
        # (no cells told: the inner ring as the hive lays it, its first pedestal over the anchor, turned to the facing)
        x, z = ((0.0, 0.0), (0.0, -4.0), (4.0, 0.0), (4.0, -4.0))[slot % 4]
        t = -(int(f_(dev.get("f"))) & 3) * math.pi / 2.0
        dx, dz = x * math.cos(t) + z * math.sin(t), -x * math.sin(t) + z * math.cos(t)
        a = dev["a"]
        return [a[0] + 0.5 + dx, a[1] + PED_H, a[2] + 0.5 + dz], t + math.atan2(x - 2.0, z + 2.0)

    def spire(self, dev):
        """The spire's foot, world (the middle of the four; without cells, the anchor)."""
        sc = dev.get("sc")
        if isinstance(sc, list) and len(sc) >= 2:
            return [sum(c[0] for c in sc) / len(sc) + 0.5, float(sc[0][1]), sum(c[2] for c in sc) / len(sc) + 0.5]
        a = dev["a"]
        return [a[0] + 0.5, float(a[1]), a[2] + 0.5]

    def around(self, hive, dev):
        """Every gallery round this one's spire, broken or not, itself among them: the inner ring's first."""
        at = self.spire(dev)
        out = [d for d in (hive.get("devices") or {}).values() if d.get("kind") == self.kind and (d is dev or self.spire(d) == at)]
        return sorted(out, key=lambda d: (d.get("var") == "outer", str(d.get("id")))) or [dev]

    def rings(self, hive, dev):
        """Those of them that stand, itself in any case; the first is the one the bolt belongs to (the inner ring, whose
        body the spire is)."""
        return [d for d in self.around(hive, dev) if d is dev or not d.get("broken")]

    def spire_up(self, hive, dev):
        """Does the spire stand?  It is the inner ring's body: with that one broken no bolt goes up, whoever gathered."""
        first = self.around(hive, dev)[0]
        return first.get("var") == "outer" or not first.get("broken")

    # ------------------------------------------------------------------------------------------------- the one rule
    def grounded(self, dev, slot):
        return bool(int(f_((dev.get("st") or {}).get("gnd"))) >> slot & 1)

    def turning(self, hive, dev):
        """The belt turns hard enough to gather: not stopped, not jammed, not a dark or shed deck, torque enough."""
        return ECO.running(dev) and ECO.power_factor(hive, dev) > 0.0 and ECO.level(hive, "torque", dev) >= TORQUE_MIN

    def racing(self, n):
        """Her heart is over 130, or was and has not come down to 124 yet: one that hovers at the mark is racing, not a flicker."""
        hr = f_(getattr(n.body, "hr", 0.0))
        return hr > HOT or (bool((n.d.get("ahold") or {}).get("over")) and hr >= COOL)

    def spared(self, n, sm=None):
        """Why nothing is asked of whoever stands there, whatever the belt does: "eased" (her body is failing), "done" (her
        session is over and she waits to be fetched), "hot" (her heart races), else None.  The field, the strain, the charge,
        the globe and the panel all go by it."""
        if n is None:
            return "eased" if (sm or {}).get("failing") else "done" if ((sm or {}).get("taken") or {}).get("sdone") is not None else None
        ah = n.d.get("ahold") or {}
        if ah.get("ease"):
            return "eased"
        return "done" if ah.get("sdone") is not None else "hot" if self.racing(n) else None

    def share(self, dev, slot, ah):
        """What a gathering woman gives of a whole share: a calm one 1, a frightened one 0.6, one who fights it half of that."""
        calm = clamp(f_(self.look(dev, slot).get("calm"), CALM_BG))
        return (CALM_BASE + CALM_K * calm) * (1.0 - UNREST_K * KS.will(ah, "unrest", UNREST_BG))

    def gathers(self, hive, dev, slot, hot=False):
        """Does this pedestal gather now (it is what the field, the strain and the charge all go by)?"""
        return not hot and not self.grounded(dev, slot) and self.turning(hive, dev)

    def eco_units(self, hive, dev, res, lst):
        """The ledger's working units for the charge: each woman's share(); none for a grounded globe, a racing heart, a
        failing body, a session that is over, a belt that does not turn."""
        if res != "charge":
            return None
        if not ECO.running(dev) or ECO.level(hive, "torque", dev) < TORQUE_MIN:
            return 0.0
        u = 0.0
        for o in lst:
            ah = o.get("ah")
            if (o.get("failing") or self.grounded(dev, o["slot"]) or (ah or {}).get("over") or (ah or {}).get("sdone") is not None
                    or self.look(dev, o["slot"]).get("done")):
                continue
            u += self.share(dev, o["slot"], ah)
        return u

    def on_her(self, med, h):
        """THE rule on her over h gathering game hours (tick and bg both)."""
        v = f_(med.get("strain"))
        if v < STRAIN["cap"]:
            med["strain"] = min(STRAIN["cap"], v + STRAIN["in"] * h)

    def steer(self, hive, dev, slot, now, hot=False):
        """Point the place's field where it is going, from where it is now: up with the pile while she gathers, down when
        the belt is off, down fast when her globe is grounded."""
        p = self.place(dev, slot)
        gnd = self.grounded(dev, slot)
        up = bool((dev.get("occ") or [None])[slot]) and self.gathers(hive, dev, slot, hot)
        tgt = 0.35 + 0.6 * ECO.level(hive, "charge", dev) if up else 0.0
        p["tgt"], p["r"] = tgt, GROUND_S if gnd else (RISE_S if up else FADE_S)
        p["f"], p["t"] = ramp(p, now), now
        return p

    # ------------------------------------------------------------------------------------------------- her
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        ah.update(hot=0, over=False)
        st = self.tile(dev)
        st["gnd"] = int(f_(st.get("gnd"))) & ~(1 << slot)          # (her own globe's chain is up when the hive stands her here)
        self.place(dev, slot).clear()
        self.place(dev, slot).update(NOTHING, t=now, calm=round(clamp(1.0 - fear_of(n)), 3) if n is not None else CALM_BG)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        """Once a real second for a woman in the world: her heart read, her strain, the words her mind is owed."""
        was, ah["over"] = ah.get("over"), self.racing(n)
        if ah["over"] and not was:
            ah["hot"] = int(f_(ah.get("hot"))) + 1                  # (twice: the hive takes her down)
        p = self.place(dev, slot)
        p["calm"] = round(clamp(1.0 - fear_of(n)), 3)
        p = self.steer(hive, dev, slot, now, ah["over"])
        if self.gathers(hive, dev, slot, ah["over"]):
            self.on_her(med_of(n), min(1.0, ECO.power_factor(hive, dev)) * dtc / GH)
        fld = ramp(p, now)
        ah["field"] = round(fld, 2)
        ev = list(p.pop("ev", None) or ())
        if fld > 0.5 and not ev and every(ah, "tingle", now, 240.0):
            ev.append("tingle")
        return ev

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Her body is failing, or her session is over: nothing gathers on her (eco_units leaves her out), her field fades."""
        ah["over"] = self.racing(n)
        self.place(dev, slot).pop("ev", None)
        self.steer(hive, dev, slot, now, True)
        ah["field"] = round(ramp(self.look(dev, slot), now), 2)
        return []

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        p = self.place(dev, slot)
        p.pop("ev", None)                                           # (nobody there to be told)
        spare = bool(self.spared(None, sm))
        self.steer(hive, dev, slot, now, spare)
        if self.gathers(hive, dev, slot, spare):
            self.on_her(sm_med(sm), min(1.0, ECO.power_factor(hive, dev)) * dtc / GH)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        self.place(dev, slot).clear()
        self.place(dev, slot).update(NOTHING, t=H.now())

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        if isinstance(slot, int):
            self.place(dev, slot)["done"] = True
            self.steer(hive, dev, slot, now, True)
        CANTOR.note(hive, nid, "best", kind=self.kind, now=now)

    # ------------------------------------------------------------------------------------------------- the device
    def hot_now(self, H, dev):
        """Does anyone's heart on the gallery race (in the world: a mirror keeps no heart rate)?"""
        for nid in dev.get("occ") or ():
            n = H.s.npcs.active.get(nid) if nid else None
            if n is not None and self.racing(n):
                return True
        return False

    def may_arc(self, H, hive, dev, now):
        """The spire's own two rules: ninety seconds since the last bolt, and nobody's heart racing (at either ring)."""
        return self.spire_up(hive, dev) and all(now - f_((d.get("proc") or {}).get("arc_t"), -1e9) >= ARC_GAP and not self.hot_now(H, d)
                                              for d in self.rings(hive, dev))

    def seen(self, hive, dev):
        """The pile as it is now, noted by every ring of this spire: what has just gone from it raises no (second) bolt."""
        for d in self.rings(hive, dev):
            pr = self.proc(d)
            pr["c0"] = round(ECO.level(hive, "charge", d), 5)
            pr.pop("arc", None)

    def why_spent(self, hive, dtc, now):
        """What the pile was spent on, for the log."""
        since = now - dtc - 2.0                                     # (the beat this look covers)
        pw = (hive.get("eco") or {}).get("power") or {}
        for i, t in enumerate(pw.get("lit_t") or ()):
            if t is not None and f_(t, -1e9) >= since:
                return "a black start"
        for m in hive.get("missions") or ():
            if isinstance(m, dict) and m.get("kind") == "ufo" and f_(m.get("t0"), -1e9) >= since:
                return "a launch"
        return "a restart"

    def arc(self, H, hive, dev, why, now):
        """The discharge: up the spire (its flash, its crack), the four starting back.  Through nobody."""
        rings = self.rings(hive, dev)
        # (the anchor cells: the browser finds by them the women who start; one bolt, however many rings stand round it)
        at = [[d["a"][0] + 0.5, d["a"][1] + 0.5, d["a"][2] + 0.5] for d in rings]
        msg = {"t": "fx", "kind": "hollow_arc", "pos": at[0]}
        if len(at) > 1:
            msg["also"] = at[1:]
        fx(H, msg, at[0])
        H.devices.log(dev, "arc", 1, why=why)
        for d in rings:
            pr = self.proc(d)
            pr["arc_t"] = round(now, 1)
            pr.pop("arc", None)
            for i, nid in enumerate(d.get("occ") or ()):
                p = self.place(d, i)
                if nid and nid in H.s.npcs.active:
                    p["ev"] = ["arc"]
                p["f"], p["t"] = ramp(p, now) * 0.3, now            # (what hung about them went up with it)

    def work(self, H, hive, dev, dtc, now):
        st, pr = self.tile(dev), self.proc(dev)
        v2 = ECO.is_v2(hive)
        ch = ECO.level(hive, "charge", dev)
        # 1. the pile spent since the last look (by a launch, a black start, a restart): the spire's bolt, by its own rules
        c0 = pr.get("c0")
        if c0 is not None and f_(c0) - ch - ECO.LEAK["charge"] * dtc / GH >= DROP and "arc" not in pr:
            pr["arc"] = self.why_spent(hive, dtc, now)
        pr["c0"] = round(ch, 5)
        if self.rings(hive, dev)[0] is not dev:
            pr.pop("arc", None)                                     # (an outer ring: the bolt is the inner one's to send)
        elif pr.get("arc") and not self.spire_up(hive, dev):
            H.devices.log(dev, "spent", 1, why=pr.pop("arc"))       # (nothing stands for a bolt to climb: it only went)
        elif pr.get("arc") and self.may_arc(H, hive, dev, now):
            self.arc(H, hive, dev, pr["arc"], now)
        # 2. every place's field pointed where it goes (an empty one too: it fades), and what the tile tells of it
        gat = 0
        for i in range(int(dev.get("slots") or ROW["slots"])):
            nid = (dev.get("occ") or [None] * 8)[i]
            n = H.s.npcs.active.get(nid) if nid else None
            why = self.spared(n, H.s.npcs.index.get(nid)) if nid else None
            p = self.steer(hive, dev, i, now, bool(why))
            if why == "done":
                p["done"] = True
            else:
                p.pop("done", None)
            if nid and self.gathers(hive, dev, i, bool(why)):
                part = (self.share(dev, i, (n.d.get("ahold") or {}) if n is not None else None) - SHARE_LO) / (1.0 - SHARE_LO)
                gat |= 1 + min(SHARE_STEPS - 1, int(clamp(part) * SHARE_STEPS)) << 2 * i
        st["gat"] = gat
        # 3. a dark deck to light, for the `spark` chore; the chores' unseen fallback
        failed = ((hive.get("eco") or {}).get("power") or {}).get("failed") if v2 else None
        pr["dark"] = next((i + 1 for i, x in enumerate(failed or ()) if x), 0) if self.spire_up(hive, dev) else 0
        self._unseen(H, hive, dev, dtc, now)
        # 4. what the tile shows
        tq = ECO.level(hive, "torque", dev)
        st["ch"] = round(ch, 2)
        st["bs"] = round(clamp(tq) * min(1.0, ECO.power_factor(hive, dev)), 1) if ECO.running(dev) else 0.0
        if st.get("bleed") and not self.chained(dev):
            st["bleed"] = 0
        return shown(dev, ROW["st"])

    def _unseen(self, H, hive, dev, dtc, now):
        """A Wright's hand in the abstract: unseen_h after the need arose, nobody near."""
        pr = dev["proc"]
        for key, need, job in (("jam_t", bool(dev.get("jam")), "unjam"),
                               ("halt_t", not dev.get("jam") and not ECO.running(dev), "restart"),
                               ("dark_t", pr.get("dark", 0) > 0, "spark")):
            if not need or dev.get("broken"):
                pr.pop(key, None)
                continue
            t0 = pr.setdefault(key, round(now - dtc, 1))
            if now - t0 >= UNSEEN_H[job] * GH and unseen(H, dev) and has_caste(H, hive, "wright"):
                getattr(self, job)(H, hive, dev, "hive", push=False)

    def chained(self, dev):
        """Are the first three ground chains down?"""
        return int(f_((dev.get("st") or {}).get("gnd"))) & 7 == 7

    # ------------------------------------------------------------------------------------------------- the hive's hand
    def restart(self, H, hive, dev, by=None, push=True):
        """The belt laid back on its drums (chore `restart`): never the player's hand."""
        try:
            if not hive_hand(H, hive, by) or dev.get("broken"):
                return False
            st = self.tile(dev)
            if ECO.running(dev) and not st.get("slip"):
                return False
            ECO.resume(dev, by, hive=hive)
            st["slip"] = 0
            for k in ("halt_t", "jam_t"):
                (dev.get("proc") or {}).pop(k, None)
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("a Hollow device: the spark gallery's belt laid back", who=(dev or {}).get("id"))
            return False

    def unjam(self, H, hive, dev, by=None, push=True):
        """The belt rethreaded (chore `unjam`)."""
        return bool(dev.get("jam")) and self.restart(H, hive, dev, by, push)

    def spark(self, H, hive, dev, by=None, now=None, push=True):
        """The spark sent to a dark deck (chore `spark`): the pile's 1.0 up the spire, when the spire's own rules let it."""
        try:
            now = f_(now, None) if now is not None else H.now()
            if not hive_hand(H, hive, by) or dev.get("broken") or not ECO.is_v2(hive) or not self.may_arc(H, hive, dev, now):
                return False
            failed = hive["eco"]["power"]["failed"]
            d = next((i + 1 for i, x in enumerate(failed) if x), 0)
            if not d or not ECO.black_start(hive, d, now, by=by, H=H):
                return False
            pr = self.proc(dev)
            self.seen(hive, dev)
            pr["dark"] = 0
            pr.pop("dark_t", None)
            self.arc(H, hive, dev, "a black start", now)
            H.devices.log(dev, "start", deck=d)
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("a Hollow device: a black start from the spark gallery", who=(dev or {}).get("id"))
            return False

    def service(self, H, hive, dev, by=None, now=None):
        """A Wright's round: every ground chain wound up, and the rest of any machine's service (its lines let go, its
        settings put back).  What was done to it stays marked: the hive's own round finds it."""
        if not hive_hand(H, hive, by):
            return False
        now = f_(now, None) if now is not None else H.now()
        st = self.tile(dev)
        st["gnd"], st["bleed"] = 0, 0
        ECO.mend(hive, dev, now)
        self.retune(H, hive, dev, by)
        dev["p_low"], dev["svc_t"] = False, round(now, 1)
        return True

    # ------------------------------------------------------------------------------------------------- the panel's hooks
    def exposure(self, H, hive, dev, slot, n, sm):
        """The field she stands in, and what the next game hour (or less, up to her exit) costs her: nothing once grounded."""
        if self.grounded(dev, slot):
            return {"field": 0.0, "strain": 0.0}
        now, p = H.now(), self.look(dev, slot)
        if not self.gathers(hive, dev, slot, bool(self.spared(n, sm))):
            return {"field": round(ramp(p, now), 3), "strain": 0.0}
        v = f_((med_of(n) if n is not None else (sm or {}).get("med") or {}).get("strain"))
        h = min(1.0, P.horizon_s(H, hive, dev, slot, self, n, sm) / GH)
        return {"field": round(max(ramp(p, now), f_(p.get("tgt"))), 3), "strain": max(0.0, min(STRAIN["cap"] - v, STRAIN["in"] * h))}

    def emergency(self, H, hive, dev, slot):
        """The override: her globe grounded and its charge gone at once, then the straps."""
        self._ground(dev, slot, H.now())
        self.place(dev, slot).update(f=0.0, t=H.now())

    def lamp(self, H, hive, dev):
        return None

    def vals(self, H, hive, dev, slot, n, sm):
        st, now = dev.get("st") or {}, H.now()
        occ = dev.get("occ") or []
        own = isinstance(slot, int) and 0 <= slot < len(occ)
        p = self.look(dev, slot) if own else dict(NOTHING)
        gnd = self.grounded(dev, slot) if own else False
        spare = self.spared(n, sm) if own and occ[slot] else None
        gword = ("grounded" if gnd else {"eased": "sparing her", "done": "her time is up", "hot": "waiting for her heart"}[spare] if spare
                 else "gathering" if own and occ[slot] and self.gathers(hive, dev, slot) else "still")
        near = self.around(hive, dev)
        rings, stands = [d for d in near if d is dev or not d.get("broken")], near[0].get("var") == "outer" or not near[0].get("broken")
        pend = any((d.get("proc") or {}).get("arc") for d in rings)
        wait = ARC_GAP - (now - f_((dev.get("proc") or {}).get("arc_t"), -1e9))
        plan = (((hive.get("eco") or {}).get("missions_v2") or {}).get("launch_plan")) or None
        town, when = "none planned", "none planned"
        if isinstance(plan, dict):
            town = str(((hive.get("known") or {}).get(plan.get("town")) or {}).get("name") or "a town it knows")
            when = T.held_words(max(0.0, f_(plan.get("t")) - now))
        ch = ECO.level(hive, "charge", dev)
        return {
            "charge": round(ch, 3), "belt": f_(st.get("bs")), "torque": round(ECO.level(hive, "torque", dev), 2),
            "field": round(ramp(p, now), 3), "grounded": gnd, "gword": gword,
            "bits": int(f_(st.get("gnd"))), "slip": bool(st.get("slip")), "off": not ECO.running(dev), "bleed": bool(st.get("bleed")),
            "chains": {"cells": [1.0 if self.grounded(dev, i) else 0.0 for i in range(CHAINS)]},
            "globes": {"cells": [round(ramp(self.look(dev, i), now), 2) for i in range(CHAINS)]},
            "hold": "gone" if not stands else "held" if any(self.hot_now(H, d) for d in rings) else "rest" if wait > 0 else "clear", "pend": pend,
            "town": town, "when": when, "enough": "yes" if ch >= 0.6 else "not yet"}

    # ------------------------------------------------------------------------------------------------- the player's verbs
    def _ground(self, dev, slot, now):
        st = self.tile(dev)
        st["gnd"] = int(f_(st.get("gnd"))) | (1 << slot)
        st["gat"] = int(f_(st.get("gat"))) & ~(3 << 2 * slot)
        p = self.place(dev, slot)
        p.update(f=ramp(p, now), t=now, tgt=0.0, r=GROUND_S)
        if (dev.get("occ") or [None] * CHAINS)[slot]:
            p["ev"] = ["grounded"]

    def do_ground(self, H, hive, dev, slot, arg, by, conn):
        self._ground(dev, slot, H.now())
        H.devices.log(dev, "grounded", n=slot + 1)

    def do_slip(self, H, hive, dev, slot, arg, by, conn):
        self.tile(dev)["slip"] = 1                                       # (its effect `stop` switches the belt off)

    def _chain(self, H, dev, k):
        self._ground(dev, k, H.now())
        H.devices.log(dev, "grounded", n=k + 1)

    def do_chain1(self, H, hive, dev, slot, arg, by, conn):
        self._chain(H, dev, 0)

    def do_chain2(self, H, hive, dev, slot, arg, by, conn):
        self._chain(H, dev, 1)

    def do_chain3(self, H, hive, dev, slot, arg, by, conn):
        self._chain(H, dev, 2)

    def do_chain4(self, H, hive, dev, slot, arg, by, conn):
        """The last chain: the pile runs to the ground (the effect empties the line; no bolt follows it)."""
        self._chain(H, dev, 3)
        self.tile(dev)["bleed"] = 1
        for d in self.rings(hive, dev):
            pr = self.proc(d)
            pr["c0"] = 0.0
            pr.pop("arc", None)

    # ------------------------------------------------------------------------------------------------- her mind
    def scores(self, c, d, cm, now):
        """Those who fear the thing fear it badly; the calm ones find there is nothing to do but stand."""
        st = c.get("st") or {}
        live = clamp(f_(st.get("ch")) + 0.3)
        return {"calm": 0.25 + 0.45 * c["calm"] + 0.2 * c["selfc"] + 0.3 * max(0.0, d["numb"]) - 0.6 * c["F"],
                "fear": d["panic"] + 0.2 * live * c["F"],
                "unrest": 0.6 * d["resist"] - 0.3 * c["calm"],
                "watch": d["watch"] + 0.1 * live}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        w = n.d.get("hollow_where")
        fld = f_(ah.get("field"))
        if fld > 0.4:
            n.mind.approach("anxiety", 0.15 + 0.3 * fld, 0.02, None, "the air crawls over my arms before it strikes", w, now)
        if c["strain"] > 0.2:
            n.mind.approach("discomfort", 0.15 + 0.4 * c["strain"], 0.03, None, "standing so still, hands out, hour after hour", w, now)

    def body_text(self, n, now):
        ah, s = n.d.get("ahold") or {}, f_((n.d.get("med") or {}).get("strain"))
        fld = f_(ah.get("field"))
        out = "Your hair floats off your shoulders and your fingertips prickle on the glass." if fld > 0.5 \
            else "A faint prickle runs over the backs of your hands." if fld > LOW \
            else "The globe under your hands is only glass now, cool and dead."
        return out + (" Your shoulders ache from holding your arms out." if s > 0.2 else "")

    # ------------------------------------------------------------------------------------------------- the panel's table
    controls = P.Controls(
        head=[W.gauge("charge", "The pile", src="fn:charge", lo=0, hi=1, dec=2,
                      marks=[(0.6, "a launch", 1), (1.0, "a black start", 1)],
                      tip="What the four have gathered for the hive. It leaks a little; a launch or a dark deck spends it.")],
        tabs={
            "held": [W.meter("field", "The field round her", src="fn:field", lo=0, hi=1, marks=[(LOW, "gone", 0)], scope="slot",
                             tip="It lifts her hair and prickles. Grounded, it runs out of her globe in seconds."),
                     W.readout("globe", "Her globe", rows=[("gword", "It is", "fn:gword"), ("strain", "Her strain", "med.strain")], scope="slot"),
                     W.seq("out")],
            "machine": [W.meter("belt", "The belt", src="fn:belt", lo=0, hi=1, dec=1),
                        W.meter("torque", "Torque to the drums", src="fn:torque", lo=0, hi=1, marks=[(TORQUE_MIN, "enough to gather", 1)]),
                        W.strip("globes", "The four globes", n=CHAINS, src="fn:globes"),
                        W.lamp("hold", "The spire", {"clear": ("Free to strike", 1), "rest": ("Gathering itself", 0),
                                                     "held": ("Held: a heart races", 0), "gone": ("Broken: no bolt", 0)}, src="fn:hold",
                               tip="It never strikes while anyone here has a heart over 130, nor twice in ninety seconds.")],
            "hive": [W.readout("launch", "The next launch", rows=[("town", "Bound for", "fn:town"), ("when", "Leaves in", "fn:when"),
                                                                  ("enough", "Charge enough", "fn:enough")])],
            "tamper": [W.strip("chains", "Ground chains down", n=CHAINS, src="fn:chains"), W.seq("bleed")]},
        verbs=[
            Verb("ground", "care", on="slot", label="Ground her globe",
                 when=lambda c: "Her globe is grounded." if c.v["grounded"] else None),
            Verb("slip", "sabotage", label="Slip the belt", effect="stop", tab="tamper",
                 alarm=Alarm(found=0.05, noise=("clatter", 0.3)), when=lambda c: "The belt is off." if c.v["off"] or c.v["slip"] else None),
            Verb("chain1", "sabotage", label="Lower the first chain", hold=1.0, effect="(step)", tab="tamper",
                 when=lambda c: "It is down." if c.v["bits"] & 1 else None),
            Verb("chain2", "sabotage", label="Lower the second chain", hold=1.0, effect="(step)", tab="tamper",
                 when=lambda c: "It is down." if c.v["bits"] & 2 else None if c.v["bits"] & 1 else "Lower the first chain."),
            Verb("chain3", "sabotage", label="Lower the third chain", hold=1.0, effect="(step)", tab="tamper",
                 when=lambda c: "It is down." if c.v["bits"] & 4 else None if c.v["bits"] & 3 == 3 else "Lower the second chain."),
            Verb("chain4", "sabotage", label="Lower the fourth chain", hold=1.0, effect="line_zero:charge:0", tab="tamper",
                 alarm=Alarm(found=0.05),
                 when=lambda c: "It is down." if c.v["bleed"] else "Lower the third chain." if c.v["bits"] & 7 != 7
                 else "There is no charge to bleed." if c.v["charge"] <= 0.0 else None),
            Verb("free", "release", on="slot", label="Lift the straps", fx="free",
                 when=lambda c: None if c.v["grounded"] and c.v["field"] < LOW else "Ground her globe first.")],
        seqs=[Seq("out", "release", on="slot", label="Free her", steps=[
                  Step("ground", done=lambda v: v["grounded"]),
                  Step(None, done=lambda v: v["grounded"] and v["field"] < LOW, run=lambda v: v["grounded"] and v["field"] >= LOW,
                       prog=lambda v: clamp(1.0 - v["field"]), label="Her charge bleeds away"),
                  Step("free", done=lambda v: v["occ"] is None, ready=lambda v: v["grounded"] and v["field"] < LOW,
                       why="Ground her globe first.")]),
              Seq("bleed", "sabotage", on="device", label="Bleed the whole charge", steps=[
                  Step("chain1", done=lambda v: bool(v["bits"] & 1)),
                  Step("chain2", done=lambda v: v["bits"] & 3 == 3, why="Lower the first chain."),
                  Step("chain3", done=lambda v: v["bits"] & 7 == 7, why="Lower the second chain."),
                  Step("chain4", done=lambda v: v["bleed"], why="Lower the third chain.")], tab="tamper")],
        override="Ground her and lift the straps", overload=True, hive_verbs=("restart", "unjam", "spark", "service"),
        slotmap={"layout": "row4", "fields": [("field", "Field", "", "fn:field"), ("hr", "Heart", "", "vit.hr"), ("gword", "Globe", "", "fn:gword")],
                 "names": ["first", "second", "third", "fourth"]},
        vit=("hr", "stress", "energy", "con"),
        cos=[Cos("corona", "color", "Corona hue", "#b8d8ff"), Cos("horn", "range", "Horn glow", 0.5, lo=0, hi=1, step=0.05)],
        presets={"Hive": {}, "Violet": {"corona": "#c8a8ff", "horn": 0.6}, "Dim": {"corona": "#a0b8c8", "horn": 0.2}},
        looks={"lk_hue": "#b8d8ff"},
        logs={"arc": "The spire arced: {why}", "spent": "The pile was spent and no bolt went up: {why}", "grounded": "Pedestal {n} grounded", "start": "Deck {deck} black-started"},
        toll={"field": "fn:field", "grounded": "fn:grounded"},
        exposure=("field", "strain"), procedure=("st.bs",))
