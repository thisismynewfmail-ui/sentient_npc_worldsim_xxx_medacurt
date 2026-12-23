"""The Lull Censer (docs/hollow-kinds/censer.md): a thurible-organ of black chitin and smoked glass, swinging on a chain
of vertebrae over a gallery of the ward.  It holds nobody.  Its bone tines quiver with the women's unrest; when they have
quivered hard enough for a while its ribs draw in and it breathes a pale haze over everyone within REACH_R.

Every rate is clock seconds (50 a game hour, 1200 a game day).

* Disquiet (dq, the tines).  What the ward is worth now (ward()): the loudest four women in its hall and the mean of them
  all, one frantic woman by herself, a Shelf Ward's own st.dq, the alarm on top; dq follows it with a lag of DQ_TAU, and
  while the haze lies there HUSH of it is taken off.
* A breath: DWELL seconds with dq at or over the threshold (the player's dial `thr`, 0.6 at the hive's setting) and the
  Censer breathes for BREATH_S on a quarter of a resin.  At most DAY_MAX breaths in any game day, REST_S between two.  It is
  the swing that works its bellows: braked, it breathes only when a Keeper pulls the cord (`breathe`, which frees it).
* The haze (hz) thickens in HZ_UP, thins in HZ_DOWN when the breath is over, and in HZ_PURGE when the player has
  the vault draw it up.  A woman in it: sedation of at most SED and never over SED_ALL from everything together, her fear seen through a
  lens of FEAR_X, her stress STRESS lower for a whole breath.  The drowse and the lens go as the haze goes, or within
  OUT_S or two of her walking out of it: her fear is hers again, less what she has calmed of herself (proc.eyes keeps it,
  also while she is out of the world).
* What holds a breath back, and ends one under way (limits()): anybody in reach under consciousness FAINT or SpO2 AIR,
  already sedated past SED by something else, failing, or not an adult.  The Hollow do not feel it.
* Nothing the player can do starts a breath, thickens the haze or lowers the threshold.
* The reservoir holds FULL breaths; a Wright pours one resin for PER_RESIN of them (`refill`, which also seals a cracked
  glass).  In the ledger a breathing Censer makes 0.3 calm on its deck (eco_units) and draws no resin by itself.

The ward's unrest, the power and the people are read once a call; between them the process runs from event to event in
closed form (_advance), so one step of a game day lands where 1200 steps of a second do.

st {dq, hz, ch, cap, crack, br}: br counts its breaths, plus a half while the brake holds the swing (the browser hangs the
pendulum still by it).  proc: dq, hz (unrounded), doses, n, times (the starts of the last day's breaths), b0 (the start of
the breath under way), purge, braked, since (dq over the threshold from then), low_t, stop_t, last {t, d, why}, pull (whether
a Keeper's pull would be obeyed now), eyes {id: [her fear without the haze, as it was left, the haze on her 0..1, when]}.
"""
import math

from ..core import errors
from ..core.rng import clamp
from ..life.memory import GAME_HOUR, GAME_DAY
from . import economy as ECO
from . import is_hollow
from . import kindspec as KS
from . import panel as P
from .devices import Kind, hive_hand, register
from .dev_basic import from_spec
from .dev_cradle import f_, fx, has_caste, shown, unseen
from .panel import Alarm, Cos, Dial, Seq, Step, Verb
from .panel import Wd as W

BREATH_S = 120.0           # a breath
DAY_MAX = 6                # breaths in any game day
REST_S = 60.0              # from the end of one to the start of the next
DWELL = 30.0               # disquiet over the threshold this long before it breathes by itself
PULL_S = 0.5 * GAME_HOUR   # ... and a Keeper nobody sees pulls the cord of a braked one after this long
THR = 0.6                  # the hive's threshold (the dial `thr`)
PER_RESIN = 4              # breaths a unit of resin
FULL = 24                  # breaths in a full reservoir (six resin)
FIRST = 20                 # ... in a new one
CANISTER = 4               # resin in the canister the player can take: sixteen breaths out of the glass
LOW = 0.25                 # the reservoir a Wright refills under
HZ_UP, HZ_DOWN, HZ_PURGE = 8.0, 45.0, 5.0
HZ_CLEAR = 0.02            # as good as clear air
DQ_TAU = 20.0
HUSH = 0.65                # what the haze takes off the ward's unrest
REACH_R, FULL_R = 10.0, 8.0          # metres round the body: the haze's edge, and where it is at its full strength
DROP = 6.6                 # ... and how far down it sinks (to the gallery's floor, not through it)
SED, SED_ALL = 0.35, 0.4
FEAR_X = 0.7
STRESS = 0.05
FAINT, AIR = 0.5, 94.0
ASLEEP = 0.3               # what a woman out of the world counts for in the ward's unrest
LOUD = {"panic": 0.3, "terror": 0.3, "struggle": 0.3, "rage": 0.3, "claustro": 0.3, "wake_panic": 0.3, "call": 0.25,
        "defiant": 0.2, "resist": 0.2, "plead": 0.15, "despair": 0.1}
TAG = "haze"               # our own entry in a body's effects: ["sedation", strength, seconds, TAG]
OUT_S = 15.0               # how fast it leaves a woman who walks out of it
LAST_S = 60.0              # the longest a beat's drowse outlives its beat (a long step does not leave her drugged for days)
HELD = {"faint": "someone below is faint", "air": "someone below is short of breath", "sedated": "someone below is drugged",
        "young": "someone below is too young"}
UNSEEN = {"refill": 1.0 * GAME_HOUR, "restart": 3.0 * GAME_HOUR}
ROW_ST = KS.SPECS["censer"]["st"] if "censer" in KS.SPECS else {}


def _reach(t, x, target, tau, level):
    """When a value at x at time t, on its way to target with time constant tau, passes level; None if it never does."""
    a, b = target - x, target - level
    if a == 0 or b == 0 or (a > 0) != (b > 0) or abs(b) > abs(a) or (a > 0 and x >= level):
        return None
    return t + tau * math.log(a / b)


@register
@from_spec
class Censer(Kind):
    kind = "censer"

    # ------------------------------------------------------------------------------------------------ its state
    def st0(self, dev):
        return {"dq": 0.0, "hz": 0.0, "ch": round(FIRST / FULL, 3), "cap": False, "crack": False, "br": 0}

    @staticmethod
    def sound(pr):
        """Is this private process one this code could have written? (an older record, or a damaged one, is not)"""
        num = lambda x: type(x) in (int, float) and x - x == 0
        when = lambda x: x is None or num(x)
        last = pr.get("last", 0) if isinstance(pr, dict) else 0
        return (isinstance(pr, dict) and num(pr.get("dq")) and num(pr.get("hz")) and num(pr.get("doses")) and num(pr.get("n"))
                and isinstance(pr.get("times"), list) and all(num(t) for t in pr["times"])
                and all(k in pr and when(pr[k]) for k in ("b0", "since", "low_t", "stop_t"))
                and all(isinstance(pr.get(k), bool) for k in ("purge", "braked", "pull"))
                and (last is None or isinstance(last, dict) and num(last.get("d")) and isinstance(last.get("why"), str))
                and isinstance(pr.get("eyes"), dict) and all(isinstance(e, list) and len(e) == 4 for e in pr["eyes"].values()))

    def proc(self, dev):
        """The private process, whole: one that is not sound is made again from what the machine shows."""
        pr = dev.get("proc")
        if not isinstance(pr, dict):
            pr = dev["proc"] = {}
        if not self.sound(pr):
            st = dev.get("st") or {}
            n = f_(st.get("br"))
            pr.update({"dq": f_(st.get("dq")), "hz": f_(st.get("hz")), "doses": int(round(clamp(f_(st.get("ch"), FIRST / FULL)) * FULL)),
                       "n": int(n), "times": [], "b0": None, "purge": False, "braked": n % 1.0 > 0.25, "since": None,
                       "pull": False, "low_t": None, "stop_t": None, "last": None, "eyes": {}})
        return pr

    def look(self, dev):
        """The process for reading only (the panel's hooks never write)."""
        pr = dev.get("proc")
        if self.sound(pr):
            return pr
        return self.proc({"st": dict(dev.get("st") or {})})

    def publish(self, dev):
        pr, st = dev["proc"], dev.setdefault("st", {})
        st["dq"] = round(clamp(pr["dq"]), 3)
        st["hz"] = round(clamp(pr["hz"]), 3)
        st["ch"] = round(clamp(pr["doses"] / FULL), 3)
        st["cap"], st["crack"] = bool(st.get("cap")), bool(st.get("crack"))
        st["br"] = pr["n"] + (0.5 if pr["braked"] else 0)

    def thr(self, dev):
        return f_(P.dial(dev, "thr"), THR)

    @staticmethod
    def gills(dev):
        """Where the haze comes from: the middle of the hanging body (the cell the hive's plan gives it)."""
        h, a = dev.get("hang"), dev["a"]
        h = h if isinstance(h, (list, tuple)) and len(h) >= 3 else (a[0], a[1] + 6, a[2])
        return [h[0] + 0.5, h[1] + 0.1, h[2] + 0.5]

    # ------------------------------------------------------------------------------------------------ the people below
    def below(self, H, dev):
        """[(npc, k)]: everyone in the world and in reach of the haze but the Hollow, and how much of it they stand in
        (1 within FULL_R of the body, half at the edge)."""
        c, out = self.gills(dev), []
        for n in list(H.s.npcs.active.values()):
            p = getattr(n, "pos", None)
            if not p or getattr(n, "alive", True) is False or is_hollow(n):
                continue
            at = H.devices.get((n.d.get("ahold") or {}).get("dev"))[1] if n.d.get("ahold") else None
            if at is not None and (at.get("hall") or at.get("room")) != (dev.get("hall") or dev.get("room")):
                continue                           # (the machines of the next hall stand behind a wall)
            r = math.hypot(p[0] - c[0], p[2] - c[2])
            if r <= REACH_R and -DROP <= p[1] - c[1] <= 2.0:
                out.append((n, 1.0 if r <= FULL_R else 1.0 - 0.5 * (r - FULL_R) / (REACH_R - FULL_R)))
        return out

    def ward(self, H, hive, dev, people):
        """The ward's women as the tines hear them: [(unrest 0..1, tier, niche, name, mode)], the loudest first."""
        mgr, hall, rows, seen = H.s.npcs, dev.get("hall") or dev.get("room"), [], set()

        def add(nid, tier, niche):
            if nid in seen:
                return
            seen.add(nid)
            n, sm = mgr.active.get(nid), mgr.index.get(nid) or {}
            if n is None:
                if sm.get("alive", True):
                    rows.append((ASLEEP, tier, niche, nid, None))
                return
            e = getattr(getattr(n, "mind", None), "emotions", None) or {}
            m = (n.d.get("ahold") or {}).get("m")
            u = 0.55 * f_(e.get("fear")) + 0.25 * f_(e.get("anxiety")) + 0.2 * f_(e.get("anger")) + LOUD.get(m, 0.0)
            rows.append((clamp(u), tier, niche, nid, m))
        tier = 0
        for d in sorted((hive.get("devices") or {}).values(), key=lambda x: str(x.get("id"))):
            if d is dev or (d.get("hall") or d.get("room")) != hall or not d.get("occ"):
                continue
            tier += 1
            for i, nid in enumerate(d["occ"]):
                if nid:
                    add(nid, tier, i + 1)
        c = self.gills(dev)
        for i, pen in enumerate(hive.get("pens") or ()):
            at = (pen.get("cells") or [None])[0] or pen.get("door")
            if at and math.hypot(at[0] + 0.5 - c[0], at[2] + 0.5 - c[2]) <= REACH_R + 4.0 and -DROP <= at[1] - c[1] <= 2.0:
                for nid in pen.get("occ") or ():
                    add(nid, 0, i + 1)
        for n, _k in people:
            if (n.d.get("taken") or {}).get("hive") == hive.get("id"):
                add(n.id, 0, 0)
        rows.sort(key=lambda r: (-r[0], r[1], r[2], str(r[3])))
        return rows

    def unrest(self, hive, dev, rows):
        """What the tines would settle at (before the haze): 0..1."""
        us = [r[0] for r in rows]
        v = 0.0
        if us:
            top = us[:4]
            v = max(0.6 * sum(top) / len(top) + 0.4 * sum(us) / len(us), 0.85 * us[0])
        hall = dev.get("hall") or dev.get("room")
        for d in (hive.get("devices") or {}).values():
            if d is not dev and d.get("kind") != self.kind and (d.get("hall") or d.get("room")) == hall:
                v = max(v, f_((d.get("st") or {}).get("dq")))
        return clamp(v + 0.35 * clamp(f_(hive.get("alarm"))))

    @staticmethod
    def others(b):
        """The strongest sedation on a body that is not the haze's."""
        return max([f_(e[1]) for e in b.effects if e[0] == "sedation" and not (len(e) > 3 and e[3] == TAG)] or [0.0])

    def held_back(self, H, people):
        """Whoever is below for whom there must be no haze: a key of HELD, or None."""
        for n, _k in people:
            b, sm = n.body, H.s.npcs.index.get(n.id) or {}
            if f_(getattr(n, "age", n.d.get("age")), 0.0) < 18.0:
                return "young"
            if f_(b.spo2, 100.0) < AIR:
                return "air"
            if self.others(b) > SED:
                return "sedated"
            if f_(b.consciousness, 1.0) < FAINT or sm.get("failing"):
                return "faint"
        return None

    def limits(self, H, hive, dev, people=None, hand=False, now=None):
        """Why it may not begin a breath now: None (it may), or off, dark, dry, breathing, spent, resting, below, or a key of
        HELD.  hand: a Keeper's pull, which a braked swing does not stop.  The same limits for both."""
        pr, now = self.look(dev), H.now() if now is None else now
        if not ECO.running(dev) or (dev.get("st") or {}).get("cap"):
            return "off"
        if ECO.is_v2(hive) and ECO.power_factor(hive, dev) <= 0.0:
            return "dark"
        if pr["b0"] is not None:
            return "breathing"
        if pr["doses"] < 1:
            return "dry"
        who = self.held_back(H, self.below(H, dev) if people is None else people)
        if who:
            return who
        if len(pr["times"]) >= DAY_MAX and now < pr["times"][-DAY_MAX] + GAME_DAY:
            return "spent"
        if pr["times"] and now < pr["times"][-1] + BREATH_S + REST_S:
            return "resting"
        if pr["dq"] < self.thr(dev) - 1e-9:
            return "below"
        return "braked" if pr["braked"] and not hand else None

    # ------------------------------------------------------------------------------------------------ the process
    def begin(self, H, hive, dev, t, why):
        pr = dev["proc"]
        pr["b0"], pr["purge"], pr["since"], pr["pull"] = t, False, None, False
        pr["doses"] -= 1
        pr["n"] += 1
        pr["times"] = (pr["times"] + [t])[-DAY_MAX:]
        pr["last"] = {"t": round(t, 1), "d": round(pr["dq"], 2), "why": why}
        if pr["doses"] / FULL < LOW and pr["low_t"] is None:
            pr["low_t"] = t
        H.devices.log(dev, "breath", 1, d=round(pr["dq"], 2), why=why)
        fx(H, {"t": "fx", "kind": "hollow_haze", "pos": [round(v, 2) for v in self.gills(dev)], "on": 1}, self.gills(dev))

    def end(self, H, dev, why=None):
        pr = dev["proc"]
        if pr["b0"] is None:
            return
        pr["b0"] = None
        if why:
            H.devices.log(dev, "still", 1, why=why)
        fx(H, {"t": "fx", "kind": "hollow_haze", "pos": [round(v, 2) for v in self.gills(dev)], "on": 0}, self.gills(dev))

    def _advance(self, H, hive, dev, t, t1, want, free, dark):
        """The process from clock time t to t1 with the ward's unrest `want`, nobody below to hold it back (free) and the
        power as it is: from event to event, each stretch in closed form."""
        pr, thr = dev["proc"], self.thr(dev)
        st = dev["st"]
        alone = unseen(H, dev)
        for _ in range(200):
            on = ECO.running(dev) and not st.get("cap") and not dark
            if pr["b0"] is not None and not on:
                self.end(H, dev, "the power failed" if dark else None)
            breathing = pr["b0"] is not None
            tz, tau = (1.0, HZ_UP) if breathing else (0.0, HZ_PURGE if pr["purge"] else HZ_DOWN)
            td = want * (1.0 - HUSH) if breathing else want
            if pr["dq"] >= thr - 1e-9:
                pr["since"] = t if pr["since"] is None else pr["since"]
            else:
                pr["since"] = None
            # the next thing to happen
            ev = [(t1, "stop")]
            if breathing:
                ev.append((pr["b0"] + BREATH_S, "end"))
            elif pr["purge"]:
                ev.append((t if pr["hz"] <= HZ_CLEAR else t + HZ_PURGE * math.log(pr["hz"] / HZ_CLEAR), "clear"))
            cross = _reach(t, pr["dq"], td, DQ_TAU, thr)
            if cross is not None:
                ev.append((cross, "cross"))
            if on and free and not breathing and pr["since"] is not None and pr["doses"] >= 1:
                a = pr["since"] + DWELL if not pr["braked"] else (
                    pr["since"] + PULL_S if alone and has_caste(H, hive, "keeper") else None)
                if a is not None:
                    if pr["times"]:
                        a = max(a, pr["times"][-1] + BREATH_S + REST_S)
                    if len(pr["times"]) >= DAY_MAX:
                        a = max(a, pr["times"][-DAY_MAX] + GAME_DAY)
                    ev.append((a, "breathe"))
            if alone and not dev.get("broken") and has_caste(H, hive, "wright"):      # (the chores nobody sees done)
                if pr["low_t"] is not None and pr["doses"] / FULL < LOW and ECO.stock_of(hive, "resin") >= 1.0:
                    ev.append((pr["low_t"] + UNSEEN["refill"], "refill"))
                if pr["stop_t"] is not None and not dark:
                    ev.append((pr["stop_t"] + UNSEEN["restart"], "restart"))
            at, what = min(ev, key=lambda e: e[0])
            at = min(max(at, t), t1)
            pr["hz"] = tz + (pr["hz"] - tz) * math.exp(-(at - t) / tau)
            pr["dq"] = td + (pr["dq"] - td) * math.exp(-(at - t) / DQ_TAU)
            t = at
            if what == "stop":
                return
            if what == "cross":
                pr["dq"] = thr if td > thr else thr - 1e-6
            elif what == "end":
                self.end(H, dev)
            elif what == "clear":
                pr["purge"] = False
            elif what == "breathe":
                if pr["braked"]:
                    self.let_go(H, dev, "a Keeper's pull")
                self.begin(H, hive, dev, t, "the alarm" if f_(hive.get("alarm")) >= 0.35 else "the ward")
            elif what == "refill":
                got = ECO.draw(hive, "resin", 1.0)
                if got < 1.0 - 1e-6:
                    ECO.put(hive, "resin", got)
                    pr["low_t"] = t
                else:
                    self.pour(H, dev, t)
            elif what == "restart":
                self.restart(H, hive, dev, "hive", push=False)

    def work(self, H, hive, dev, dtc, now):
        pr, st = self.proc(dev), dev.setdefault("st", {})
        dtc = max(0.0, f_(dtc))
        if ECO.running(dev):
            pr["stop_t"] = None
        elif pr["stop_t"] is None:
            pr["stop_t"] = now - dtc
        people = self.below(H, dev)
        who = self.held_back(H, people)
        if who and pr["b0"] is not None:
            self.end(H, dev, HELD[who])
        dark = ECO.is_v2(hive) and ECO.power_factor(hive, dev) <= 0.0
        self._advance(H, hive, dev, now - dtc, now, self.unrest(hive, dev, self.ward(H, hive, dev, people)), who is None, dark)
        # whether a Keeper's pull would be obeyed now (the job's rule reads it: nobody walks to a lever that would do nothing)
        pr["pull"] = self.limits(H, hive, dev, people, hand=True, now=now) is None
        self.publish(dev)
        try:
            self.settle_on(H, dev, people, pr["hz"], dtc, now)
        except Exception:
            errors.report("the Lull Censer: its haze on the ward", who=dev.get("id"))
        return shown(dev, ROW_ST)

    def settle_on(self, H, dev, people, hz, dtc, now):
        """The haze on everyone below, for the next beat - and leaving, fast, whoever has walked out from under it.  Who has
        left the world with it on her keeps her line in proc.eyes, however long she is away (her saved mind stands still, dulled as
        it was): it is given back at the first beats she is in the world again.  Only the dead and the forgotten lose theirs."""
        eyes, here = dev["proc"]["eyes"], set()
        for n, k in people:
            here.add(n.id)
            self.haze_on(eyes, n, clamp(hz * k), dtc, now)
        for nid in [x for x in eyes if x not in here]:
            n = H.s.npcs.active.get(nid)
            if n is not None and getattr(n, "alive", True) is not False:
                # (by the time since it was last on her, not by this beat: after an absence nothing of it is left to breathe)
                self.haze_on(eyes, n, f_(eyes[nid][2]) * math.exp(-max(dtc, now - f_(eyes[nid][3])) / OUT_S), dtc, now)
            elif n is not None or not (H.s.npcs.index.get(nid) or {}).get("alive"):
                del eyes[nid]

    def haze_on(self, eyes, n, g, dtc, now):
        """g (0..1) of haze on one woman: her sedation refreshed (ours alone, never on top of another's past SED_ALL), her
        fear seen through the lens, her stress eased.  With none on her, all of that is given back."""
        b = n.body
        mine = next((e for e in b.effects if len(e) > 3 and e[3] == TAG), None)
        if not (g > HZ_CLEAR and f_(getattr(n, "age", n.d.get("age"))) >= 18.0 and self.others(b) <= SED
                and f_(b.consciousness, 1.0) >= FAINT and f_(b.spo2, 100.0) >= AIR):
            g = 0.0
        em = getattr(getattr(n, "mind", None), "emotions", None)
        eye = eyes.get(n.id)
        if isinstance(em, dict) and (g or eye):
            fear = f_(em.get("fear"))
            raw = self.bare(f_(eye[0]), f_(eye[1]), fear) if eye else fear
            seen = raw * (1.0 - (1.0 - FEAR_X) * g)
            if raw > 0.0:
                em["fear"] = seen
            if g:
                eyes[n.id] = [raw, seen, round(g, 4), round(now, 2)]
        if not g:
            eyes.pop(n.id, None)
            if mine is not None:
                b.effects.remove(mine)
            return
        if mine is None:
            mine = ["sedation", 0.0, 0.0, TAG]
            b.effects.append(mine)
        mine[1:] = [round(SED * g, 4), min(LAST_S, max(12.0, 2.5 * dtc)), TAG]
        m = getattr(n, "mind", None)
        if m is not None and hasattr(m, "stress"):
            m.stress = max(0.0, f_(m.stress) - STRESS * g * dtc / BREATH_S)

    @staticmethod
    def bare(raw, was, fear):
        """Her fear without the haze: raw as we knew it, moved as what we left her with (was) has moved since (to fear).  What
        calmed that by a part calms this by the same part; a fright adds to it as the mind adds it, less the nearer to 1."""
        if fear < was:
            return raw * fear / was
        if was >= 1.0:
            return max(raw, fear)
        return min(1.0, max(fear, raw + (1.0 - raw) * (fear - was) / (1.0 - was)))

    # ------------------------------------------------------------------------------------------------ the ledger, the hall
    def eco_units(self, hive, dev, res, occ):
        """Calm only while it breathes; the resin is drawn by the refill, never by the settle."""
        if res == "calm":
            return 1.0 if ECO.running(dev) and self.look(dev)["b0"] is not None else 0.0
        return 0.0

    def amb(self, H, hive, dev, rec, now):
        """Its hall in the deck's record while its haze lies there (the word `haze`: ambient.py)."""
        hall = dev.get("hall") or dev.get("room")
        lies = any(f_((d.get("st") or {}).get("hz")) >= 0.25 for d in (hive.get("devices") or {}).values()
                   if d.get("kind") == self.kind and (d.get("hall") or d.get("room")) == hall)
        was = [h for h in rec.get("haze") or () if h != hall]
        rec["haze"] = was + [hall] if lies else was

    # ------------------------------------------------------------------------------------------------ the hive's hands
    def pour(self, H, dev, t):
        """A unit of resin into the glass (and the crack sealed with it)."""
        pr, st = dev["proc"], dev["st"]
        if st.get("crack"):
            st["crack"] = False
            H.devices.log(dev, "sealed")
        pr["doses"] = min(FULL, pr["doses"] + PER_RESIN)
        pr["low_t"] = t if pr["doses"] / FULL < LOW else None
        H.devices.log(dev, "refill", 0, n=pr["doses"])

    def refill(self, H, hive, dev, by=None):
        """The Wright's chore (its resin is the chore's to spend): four breaths into the glass."""
        if not hive_hand(H, hive, by) or dev.get("broken"):
            return False
        pr = self.proc(dev)
        if pr["doses"] / FULL >= LOW:
            return False
        self.pour(H, dev, H.now())
        self.publish(dev)
        H.devices.touch(dev, now=True)
        return True

    def breathe(self, H, hive, dev, by=None):
        """The Keeper's chore: a pull of the cord - a breath now, inside every limit it keeps by itself."""
        if not hive_hand(H, hive, by) or self.limits(H, hive, dev, hand=True) is not None:
            return False
        self.proc(dev)
        if dev["proc"]["braked"]:
            self.let_go(H, dev, "a Keeper's pull")
        self.begin(H, hive, dev, H.now(), "a Keeper's pull")
        self.publish(dev)
        H.devices.touch(dev, now=True)
        return True

    def let_go(self, H, dev, why):
        dev["proc"]["braked"] = False
        (dev.get("sab") or {}).pop("brake", None)
        H.devices.log(dev, "swings", 0, why=why)

    def restart(self, H, hive, dev, by=None, push=True):
        """A Wright draws the cap from the gills and lets the swing go."""
        if not hive_hand(H, hive, by) or dev.get("broken") or ECO.running(dev):
            return False
        pr, st = self.proc(dev), dev["st"]
        capped = st.get("cap")
        ECO.resume(dev, by, hive=hive)
        st["cap"], pr["braked"], pr["stop_t"] = False, False, None
        H.devices.log(dev, "uncapped" if capped else "swings", 0, why="a Wright")
        self.publish(dev)
        if push:
            H.devices.touch(dev, now=True)
        return True

    def retune(self, H, hive, dev, by):
        """The service: the dial back, and a brake let go."""
        moved = P.retune(H, hive, dev, by)
        if hive_hand(H, hive, by) and self.look(dev)["braked"] and not (dev.get("st") or {}).get("cap"):
            self.let_go(H, dev, "a Wright")
            self.publish(dev)
            moved = True
        return moved

    # ------------------------------------------------------------------------------------------------ the player's verbs
    def do_purge(self, H, hive, dev, slot, arg, by, conn):
        pr = self.proc(dev)
        if pr["hz"] <= HZ_CLEAR and pr["b0"] is None:
            return "There is no haze."
        self.end(H, dev)
        pr["purge"], pr["since"] = True, None
        H.devices.log(dev, "purge")
        self.publish(dev)

    def do_brake(self, H, hive, dev, slot, arg, by, conn):
        self.proc(dev)["braked"] = True
        H.devices.log(dev, "braked", 1)
        self.publish(dev)

    def do_cap(self, H, hive, dev, slot, arg, by, conn):
        pr = self.proc(dev)
        self.end(H, dev)
        dev["st"]["cap"], pr["since"] = True, None
        H.devices.log(dev, "capped", 2)
        self.publish(dev)

    def do_crack(self, H, hive, dev, slot, arg, by, conn):
        pr = self.proc(dev)
        pr["doses"], pr["low_t"] = 0, H.now()
        dev["st"]["crack"] = True
        H.devices.log(dev, "dry", 2)
        self.publish(dev)

    def do_canister(self, H, hive, dev, slot, arg, by, conn):
        pr = self.proc(dev)
        if pr["doses"] < CANISTER * PER_RESIN:
            return "Too little resin."
        pr["doses"] -= CANISTER * PER_RESIN            # (out of the glass, into the tray the effect take:hush_resin:4 empties)
        if pr["doses"] / FULL < LOW:
            pr["low_t"] = H.now()
        dev.setdefault("tray", {})["resin"] = f_((dev.get("tray") or {}).get("resin")) + CANISTER
        self.publish(dev)

    # ------------------------------------------------------------------------------------------------ the panel
    def lamp(self, H, hive, dev):
        st, pr = dev.get("st") or {}, self.look(dev)
        if dev.get("broken") or dev.get("fault"):
            return None
        if st.get("cap"):
            return "capped"
        if not ECO.running(dev):
            return None
        return "breathing" if pr["b0"] is not None else "braked" if pr["braked"] else "listening"

    GATE = {"off": "off", "dark": "dark", "dry": "dry", "breathing": "breathing", "spent": "spent", "resting": "resting",
            "below": "quiet", "braked": "braked", "faint": "held", "air": "held", "sedated": "held", "young": "held"}

    def vals(self, H, hive, dev, slot, n, sm):
        st, pr, now = dev.get("st") or {}, self.look(dev), H.now()
        people = self.below(H, dev)
        rows = self.ward(H, hive, dev, people)
        thr, dq, hz = self.thr(dev), clamp(f_(pr["dq"])), clamp(f_(pr["hz"]))
        why = self.limits(H, hive, dev, people, now=now)
        breathing = pr["b0"] is not None
        left = max(0.0, pr["b0"] + BREATH_S - now) if breathing else 0.0
        day = [t for t in pr["times"] if t > now - GAME_DAY]
        doses = int(pr["doses"])
        drowsy = [clamp(hz * k) * SED for _n, k in people]
        tiers = {}
        for u, tier, _i, _nid, _m in rows:
            tiers.setdefault(tier, []).append(u)
        loud = [{"at": "tier %d, %s" % (t, i or "-") if t else "pen %s" % i if i else "on foot", "name": P._txt(H.name_of(nid)),
                 "mode": self.word(H, nid, m), "u": round(u, 2)} for u, t, i, nid, m in rows[:4]]
        nxt = {None: "any moment now", "below": "at disquiet %.2f" % thr, "breathing": "breathing now", "spent": "not before a day is out",
               "resting": "it draws itself in", "dry": "no resin to breathe", "dark": "no power", "off": "it is stopped",
               "braked": "only at a Keeper's pull"}.get(why, "held back")
        swing = 0.0 if pr["braked"] or st.get("cap") or not ECO.running(dev) else 1.0
        # the haze as it would thin with no further breath
        ahead, z = [], hz
        for i in range(0, 9):
            s = i * 30.0
            if s <= left:
                z = 1.0 + (hz - 1.0) * math.exp(-s / HZ_UP)
            else:
                z0 = 1.0 + (hz - 1.0) * math.exp(-left / HZ_UP) if breathing else hz
                z = z0 * math.exp(-(s - left) / (HZ_PURGE if pr["purge"] else HZ_DOWN))
            ahead.append([round(s / 60.0, 2), round(clamp(z), 3)])
        flow = round(swing * (1.0 if breathing else 0.35), 2)
        return {
            "disq": {"v": round(dq, 2), "m": [{"v": round(thr, 2), "label": "it breathes here", "tone": 1}]},
            "haze": [round(hz * (1.0 if i < 3 else 0.8), 2) for i in range(4)],
            "loud": loud, "charge": doses, "today": "%d of %d" % (len(day), DAY_MAX), "next": nxt,
            "last": "none yet" if not pr["last"] else "disquiet %.2f, %s" % (pr["last"]["d"], pr["last"]["why"]),
            "swing": "capped" if st.get("cap") else "braked" if pr["braked"] else "swinging" if swing else "still",
            "gate": self.GATE.get(why, "ready"), "held": HELD.get(why, "nobody"),
            "spent": {"cells": [1.0 if i < len(day) else 0.0 for i in range(DAY_MAX)]},
            "tines": {"angle": 0.0, "cells": [round(clamp(dq * (0.75 + 0.25 * math.cos(2.4 * i))), 2) for i in range(12)]},
            "breath": {"hz": round(1.0 / 12.0, 3) if breathing else round(swing / 24.0, 3), "amp": round(0.9 if breathing else 0.25 * swing, 2),
                       "ph0": round(f_(pr["b0"]), 1)},
            "ahead": {"pts": ahead, "now": 0},
            "heads": str(len(people)), "drowsy": round(max(drowsy or [0.0]), 2), "ward": str(len(rows)),
            "unrest": {str(k): round(sum(v) / len(v), 2) for k, v in tiers.items()},
            "organ": {"e": {"pull": swing, "drip": 0.0 if not doses else flow, "burn": flow if doses else 0.0, "fall": round(hz, 2),
                            "hear": round(dq, 2)},
                      "n": {"glass": 2 if st.get("crack") else 1 if doses < 6 else 0, "gills": 2 if st.get("cap") else 0,
                            "bellows": 1 if not swing else 0}},
            "calm": f_(ECO.level(hive, "calm", dev)) if ECO.is_v2(hive) else 0.0,
            "doses": doses, "hz": hz, "braked": bool(pr["braked"]), "capped": bool(st.get("cap")), "breathing": breathing,
            "cracked": bool(st.get("crack")), "stopped": not ECO.running(dev)}

    @staticmethod
    def word(H, nid, m):
        n = H.s.npcs.active.get(nid)
        if n is None:
            return "out of sight"
        if m is None:
            return "loose" if not n.d.get("ahold") else "still"
        try:
            from . import captive_mind as CM
            w = CM.mode_words(n, m)
            return w[:60] if isinstance(w, str) and w else str(m)
        except Exception:
            return str(m)

    controls = P.Controls(
        head=[W.gauge("disq", "Disquiet", src="fn:disq", lo=0, hi=1, dec=2, bands=[(0.6, 0.8, 1), (0.8, 1.0, 2)],
                      tip="How hard the tines quiver: the unrest of every woman under it. The knuckle is where it breathes.")],
        tabs={
            "machine": [
                W.section("listen", "What it hears", [
                    W.ring("crown", "Crown of tines", n=12, src="fn:tines", tip="Twelve tines of bone. Fear moves them."),
                    W.spark("unrest", "Disquiet, the last minute", src="st.dq", n=60, every=1.0),
                    W.list("loud", "Loudest niches", cols=[("at", "Niche"), ("name", "Name"), ("mode", "Now")],
                           src="fn:loud", max=4)]),
                W.section("air", "What it breathes", [
                    W.wave("breath", "The slow breath", src="fn:breath", shape="breath"),
                    W.strip("haze", "Haze, top tier to floor", n=4, labels=["high", "upper", "lower", "floor"], src="fn:haze"),
                    W.curve("ahead", "The haze from here", src="fn:ahead", xhi=4, yhi=1, xunit="min", marks=[(0.25, "you smell it", 1)]),
                    W.readout("under", "Under it", rows=[("heads", "In its reach", "fn:heads"), ("drowsy", "Drowsiest of them", "fn:drowsy"),
                                                         ("held", "Holds it back", "fn:held")])]),
                W.section("glass", "Resin and breath", [
                    W.meter("charge", "Charge", src="fn:charge", lo=0, hi=FULL, unit="breaths", dec=0,
                            marks=[(6, "a Wright is called", 1), (16, "a canister's worth", 0)]),
                    W.series("spent", "Breaths of a day", n=DAY_MAX, src="fn:spent"),
                    W.readout("breaths", "Breaths", rows=[("today", "This day", "fn:today"), ("next", "The next", "fn:next"),
                                                          ("last", "The last", "fn:last")])]),
                W.lamp("swing", "Swing", {"swinging": ("Swinging", 0), "still": ("Still", 1), "braked": ("Braked", 1), "capped": ("Capped", 2)},
                       src="fn:swing"),
                W.lamp("gate", "Its throat", {"quiet": ("Listening", 0), "ready": ("About to breathe", 2), "breathing": ("Breathing", 1),
                                              "resting": ("Drawing in", 0), "spent": ("Spent for the day", 0), "held": ("Held back", 1),
                                              "braked": ("No swing, no breath", 1), "dry": ("Dry", 2), "dark": ("Dark", 2), "off": ("Shut", 2)},
                       src="fn:gate"),
                W.flow("organ", "From cord to ward", src="fn:organ",
                       nodes=[{"id": "chain", "label": "Cord", "x": 0, "y": 0.2, "kind": "bone"}, {"id": "bellows", "label": "Ribs", "x": 0.33, "y": 0.2, "kind": "bone"},
                              {"id": "glass", "label": "Resin", "x": 0.33, "y": 0.85, "kind": "gland"}, {"id": "gills", "label": "Gills", "x": 0.66, "y": 0.5, "kind": "gland"},
                              {"id": "ward", "label": "Ward", "x": 1, "y": 0.85, "kind": "bone"}, {"id": "tines", "label": "Tines", "x": 1, "y": 0.1, "kind": "bone"}],
                       edges=[{"id": "pull", "a": "chain", "b": "bellows", "res": "torque"}, {"id": "drip", "a": "glass", "b": "gills", "res": "ichor"},
                              {"id": "burn", "a": "bellows", "b": "gills", "res": "pneuma"}, {"id": "fall", "a": "gills", "b": "ward", "res": "calm"},
                              {"id": "hear", "a": "ward", "b": "tines", "res": "nerve"}]),
                W.dial("thr"), W.button("purge")],
            "hive": [
                W.meter("calm", "Calm on this deck", src="fn:calm", lo=0, hi=1, tip="What the haze and the voices give the deck. Frightened women yield less, calm ones more."),
                W.meter("store", "Resin in the vaults", src="stock.resin", lo=0, hi=12, dec=1, tip="Scraped from the Hush Cradles. One of it is four breaths."),
                W.meter("alert", "The hive's alarm", src="hive.alarm", lo=0, hi=1, tip="An alarm frightens the ward, and the ward's fright moves the tines.")],
            "tamper": [W.seq("capseq"), W.button("crack"), W.button("canister")]},
        dials=[Dial("thr", "Breath threshold", unit="disquiet", hive=THR, lim=0.95, step=0.05, dir=1, dec=2,
                    effect="it breathes only above this: fewer breaths",
                    tip="It breathes only above this. A Wright's service puts it back.")],
        verbs=[
            Verb("purge", "care", label="Purge the haze", when=lambda c: None if c.v["hz"] > HZ_CLEAR or c.v["breathing"] else "There is no haze.",
                 tip="Draws the haze up and away: clean air in twenty seconds. They will be themselves again, and afraid."),
            Verb("brake", "sabotage", label="Brake the swing", hold=2.0, effect="(step)", alarm=Alarm(noise=("chain", 0.3)),
                 when=lambda c: "The swing is braked." if c.v["braked"] or c.v["capped"] else None,
                 tip="It cannot breathe by itself without its swing. A Keeper's pull on the cord lets it go."),
            Verb("cap", "sabotage", label="Slide the cap over the gills", hold=1.0, effect="stop", alarm=Alarm(found=0.05),
                 when=lambda c: "The gills are capped." if c.v["capped"] else None if c.v["braked"] else "Brake the swing first.",
                 tip="No breath at all until a Wright draws the cap."),
            Verb("crack", "sabotage", label="Crack the reservoir", hold=1.0, effect="stock_spoil:resin:all",
                 alarm=Alarm(found=0.05, noise=("crack", 0.5)),
                 when=lambda c: "It is breathing: wait." if c.v["breathing"] else None if c.v["doses"] > 0 else "The glass is dry.",
                 tip="All its resin sinks away in the split glass, and the hive's store sours with it."),
            Verb("canister", "loot", label="Take the resin canister", effect="take:hush_resin:4",
                 when=lambda c: None if c.v["doses"] >= CANISTER * PER_RESIN else "Too little resin.",
                 tip="Four hush resin: sixteen breaths it will not take.")],
        seqs=[Seq("capseq", "sabotage", on="device", label="Cap the censer", steps=[
            Step("brake", done=lambda v: v["braked"] or v["capped"]),
            Step("cap", done=lambda v: v["capped"], ready=lambda v: v["braked"], why="Brake the swing first.")])],
        overload=True, hive_verbs=("restart", "refill", "breathe", "retune"),
        toll={"disq": "st.dq"},
        states={"listening": ("listening", 0), "breathing": ("breathing", 1), "braked": ("braked", 1)},
        cos=[Cos("haze", "color", "Haze tint", "#b48cff", tip="The colour of its breath, to your eyes."),
             Cos("ember", "range", "Ember glow", 0.5, lo=0.0, hi=1.0, step=0.05, tip="How bright the ember behind the gills burns.")],
        presets={"Hive": {"haze": "#b48cff", "ember": 0.5}, "Smoke": {"haze": "#9a9a9a", "ember": 0.3},
                 "Amber": {"haze": "#e8c08a", "ember": 0.7}},
        looks={"lk_hue": "#e6a861"},
        logs={"breath": "It breathed: disquiet {d} ({why})", "purge": "The vault drew the haze up", "capped": "The censer capped"})
