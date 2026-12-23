"""The Shelf Ward Tier (docs/hollow-kinds/shelfward.md): ten niches in ribbed bone, each shut by a grille.  Nothing holds
a woman here but the grille: she lies down, walks her two paces, stands at the bars, talks to the next niche.

* The springs.  Every step on the sprung floors winds the tier's mainspring (dev["st"]["w"], 0..1): WIND_H a woman on her
  feet a game hour, WIND_REST of that at rest.  A woman who lies still on purpose (will flag `still`) lets her weight run
  the ratchet back.  With the deck's power gone the springs alone hold the grilles: HOLD_H of wind a game hour.  Spent,
  every grille falls open and whoever is behind one is free ("power").  A bled pawl (st.bled) cannot wind until a
  Wright's service.
* The grilles.  A lift takes LIFT_SAP of the sap main.  Under SAP_LIFT the grille that had to rise hangs open (st.g) and
  is owed a Wright's `crank`.  A grille the player jams open (st.jam) shuts nobody in until the service: the doors are
  told so (slot_ok, dev["res"]), and a woman set down there all the same is led on to the next sound niche by the next
  beat, or walks out when there is none.
* The spouts.  Gel and water from the hive's stock (st.sp: 1 gel, 2 water); the tendon does not work in the dark: then a
  Keeper brings bowls.  With the water line low a Drone carries water.
* The disquiet (st.dq): what the tier sounds like - knocking and despair raise it, song and comfort lower it.  The Lull
  Censer reads it.  The miasma (proc.mia): crowding x (1 - hygiene).  The Lavage reads it.
* The knotted thread (proc.thread {"at", "k", "t"}): begun by two neighbours whispering, passed from hand to hand by
  whoever holds it next to a woman awake; each ties a knot.  It stays in the niche when its holder is taken away.

Out of the world the same rules run in closed form with the flags' constants (the row's mind.bg).
"""
import math

from ..core import errors
from ..core.rng import clamp
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from . import panel_text as T
from .devices import DIRS, Kind, register, hive_hand, say_at, yaw_of
from .dev_basic import from_spec
from .dev_cradle import f_, med_of, sm_med, shown, unseen, has_caste, occupied
from .panel import Alarm, Controls, Cos, Dial, Lock, Seq, Step, Verb
from .panel import Wd as W

GH = KS.GAME_HOUR
SLOTS = 10
WIND_H = 0.004             # the mainspring a woman on her feet winds in a game hour
WIND_REST = 0.25           # ... and one lying down, turning over
STILL_K = 2.5              # wind x (1 - STILL_K x still)
STILL_BG, KNOCK_BG = 0.1, 0.15
HOLD_H = 0.1               # the wind the shut grilles spend in a game hour of the dark
LIFT_SAP = 0.002           # sap a lift
SAP_LIFT = 0.25            # under this the sap cannot lift one
OPEN_S = 30.0              # clock s a grille stands open after a lift
DROP_S = 2.0               # ... and behind a woman just brought in: whoever brought her lets go of it
EAT_TO, EAT_H = 0.25, 0.2  # hunger and thirst at a running basin: eased to this, this much a game hour
BAR_S = 36.0               # clock s a grille the tumblers let up stands before the springs have crept it down
LIE_K = 0.6                # ... of which lying still, awake, gives this much
SLEEP_H = 0.19             # energy a game hour asleep on the ribs (0.14 net, a bed's rate: life/body.py)
HEAR_K = 3.0               # in the dark nothing else sounds: the ticking teaches this much faster than her own pacing
LEARN_S = 90.0             # clock s of pacing until the click underfoot means something to her (a quick mind: half)
TONE_H = 0.1 / 24.0        # tone lost in a game hour lying still
TONE_MIN = 0.3             # ... never under this here
DQ_TAU = 120.0             # clock s: the disquiet's smoothing
DQ_KNOCK = 0.1
AIR_TAU = 600.0            # clock s: the air follows the bodies in it
LAMP_TAU = 200.0           # clock s: the niches warm and cool
CARE_C = 18.0              # the floor under every niche, lit or dark: the stone itself keeps this much
WARM_C = 22.0              # the lamps at their warmest
STILL_NEAR = 0.15          # what one neighbour lying still adds to her own will to
STILL_LAST = 8.0           # looks at it (6..14 clock s each) that a working stillness goes on without wearing
HUSH_NEAR = 0.12           # ... and takes off her wish to be up and about
STILL_WORKS = 0.2          # ... and the ratchet heard running back
SPOUT_S = 4 * GH           # carried water, or the player's hand on the spouts, lasts this long
HUNGRY_H, THIRSTY_H = 0.031, 0.05  # what a game hour at a dry basin adds to her hunger and her thirst
THREAD_S = 90.0            # clock s a woman keeps the thread at least
CALL_LOOK = 5.0            # clock s between two looks at the bells
PITCH, BACK, FLOOR = 2.0, 0.4, 0.08                               # m: niche to niche; her place behind the cell's middle; the treadle's top
FEET = ("pace", "knock", "sing", "comfort", "whisper")             # the modes she is up in
DIN = {"rest": 0.05, "pace": 0.3, "knock": 0.9, "whisper": 0.25, "sing": 0.0, "comfort": 0.05, "still": 0.15, "despair": 0.5,
       "watch": 0.3}
DIN_BG = 0.25              # a woman out of the world
CALM = {"sing": 0.12, "comfort": 0.08}                              # what each of these takes off the tier's disquiet


def _mode(n):
    rt = getattr(n, "ahold_rt", None)
    return rt.get("cm") if isinstance(rt, dict) else None


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _bits(v):
    try:
        return max(0, int(v)) & 1023
    except (TypeError, ValueError, OverflowError):
        return 0


def _toward(v, want, dtc, tau):
    return want + (v - want) * math.exp(-max(0.0, dtc) / tau)


@register
@from_spec
class Shelfward(Kind):
    kind = "shelfward"

    # ================================================================================================ its state
    def body_at(self, dev, slot, n=None):
        """Her place in a niche: the middle of its sprung floor, an arm's length behind the grille, facing it (the
        browser's `seats` say the same).  A tier no generator placed (a gallery's) lies along its own facing."""
        a, sc = dev["a"], dev.get("sc")
        if isinstance(sc, list) and 0 <= slot < len(sc):
            x, y, z, f = sc[slot]
            along = 0.0
        else:
            (x, y, z), f, along = a, dev.get("f", 0), (slot - 4.5) * PITCH
        dx, dz = DIRS[int(f) & 3]
        return [x + 0.5 - dx * BACK - dz * along, y + FLOOR, z + 0.5 - dz * BACK + dx * along], yaw_of(int(f))

    def st0(self, dev):
        # (clue None: the panel engine cuts the glyphs in before the tier is first seen - only where none stand yet)
        return {"g": 0, "w": 0.6, "sp": 3, "lamp": 0.25, "dq": 0.1, "bled": 0, "jam": 0, "clue": None}

    def _pr(self, dev):
        """The tier's own record; whatever else a save holds in its place is thrown out."""
        pr = dev.get("proc")
        if not isinstance(pr, dict):
            pr = dev["proc"] = {}
        return pr

    @staticmethod
    def _ups(pr):
        """{niche: when its grille comes down; None: it hangs, owed} - entries that are neither are dropped."""
        up = pr.get("up")
        if not isinstance(up, dict):
            up = pr["up"] = {}
        for k in [k for k, t in up.items() if k not in NICHES or not (t is None or _num(t))]:
            del up[k]
        return up

    @staticmethod
    def _thread(pr):
        """The knotted thread, or None; a record that is none is dropped (the next two whisperers begin another)."""
        th = pr.get("thread")
        if th is None:
            return None
        if not isinstance(th, dict) or not all(_num(th.get(k)) for k in ("at", "k", "t")) or not 0 <= th["at"] < SLOTS:
            pr["thread"] = None
            return None
        return th

    @staticmethod
    def _stir(pr, word, now, slot=None):
        """Something moved along the tier: counted, so that every woman hears each once, whatever the clock's fractions."""
        ev = pr.get("ev")
        if not isinstance(ev, dict):
            ev = pr["ev"] = {}
        ev[word] = [Shelfward._count(pr, word) + 1, now, slot]

    @staticmethod
    def _count(pr, word):
        ev = pr.get("ev")
        e = ev.get(word) if isinstance(ev, dict) else None
        return int(e[0]) if isinstance(e, list) and len(e) == 3 and _num(e[0]) and _num(e[1]) else 0

    def _heard(self, pr, ah, slot, dtc, now):
        """What moved along the tier since her last second.  A woman back from out of the world hears nothing of what is
        long over; her own grille she does not wonder about."""
        seen, out = ah.get("seen"), []
        new = not isinstance(seen, dict)
        if new:
            seen = ah["seen"] = {}
        for word in WORDS_HEARD:
            c = self._count(pr, word)
            if c == seen.get(word, 0):
                continue
            seen[word] = c
            _, at, who = pr["ev"][word] if c else (0, 0.0, None)
            if c and not new and now - at <= max(3.0 * GH, 2.0 * dtc) and not (word == "grille" and who == slot):
                out.append(word)
        return out

    # ================================================================================================ her
    def tread(self, ah, mode=None):
        """What her treadle gives the spring, -1.5..1 of WIND_H: between her steps and the dead weight of a woman who lies
        still on purpose (ah None: out of the world, the row's constant)."""
        still = STILL_BG if ah is None else clamp(f_(ah.get("still")))
        feet = 1.0 if mode is None or mode in FEET else WIND_REST
        return feet * (1.0 - still) - (STILL_K - 1.0) * still         # (on her feet: 1 - STILL_K x still)

    def din(self, ah, mode=None):
        """(what she adds to the disquiet, what her voice takes off it)."""
        knock = KNOCK_BG if ah is None else clamp(f_(ah.get("knock")))
        return (DIN_BG if mode is None else DIN.get(mode, 0.3)) + DQ_KNOCK * knock, CALM.get(mode, 0.0)

    def _tone(self, med, h):
        t = f_(med.get("tone"), 0.8)
        if t > TONE_MIN:
            med["tone"] = max(TONE_MIN, t - TONE_H * h)

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        ah.update(tread=1.0, din=DIN_BG, calm=0.0, knk=0)
        pr = self._pr(dev)
        ah["seen"] = {word: self._count(pr, word) for word in WORDS_HEARD}
        self._lift(hive, dev, slot, now, shut=True)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        m, pr, evs = _mode(n), self._pr(dev), []
        h = max(0.0, f_(dtc)) / GH
        if m != "pace":
            self._tone(med_of(n), h)
        if m in ("rest", "still") and n.body.energy < 1.0:            # (nothing keeps her from sleeping here; lying awake is half of it)
            n.body.energy = min(1.0, n.body.energy + SLEEP_H * (1.0 if m == "rest" else LIE_K) * h)
        ah["tread"] = round(self.tread(ah, m), 4)
        b, sp = n.body, int(f_((dev.get("st") or {}).get("sp")))           # (she eats and drinks at the basin while it runs)
        if sp & 1 and b.hunger > EAT_TO:
            b.hunger = max(EAT_TO, b.hunger - EAT_H * h)
        if sp & 2 and b.thirst > EAT_TO:
            b.thirst = max(EAT_TO, b.thirst - EAT_H * h)
        d, c = self.din(ah, m)
        ah["din"], ah["calm"] = round(d, 4), c
        evs += self._heard(pr, ah, slot, max(0.0, f_(dtc)), now)
        ah["hall"] = hive.get("name")
        th = self._thread(pr)
        if th is not None and th["at"] == slot and th.get("who") != n.id:
            th["who"] = n.id
            th["k"] = int(th["k"]) + 1
            th["t"] = round(now, 1)
            evs.append("thread")
        if self._learn(H, dev, slot, n, ah, m, max(0.0, f_(dtc)), now):
            evs.append("learn")
        self._voice(H, dev, slot, n, ah, m, now)
        return evs

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        ah["tread"], ah["din"], ah["calm"] = 0.0, 0.05, 0.0          # (a failing woman: the floor under her is let down)
        self._heard(self._pr(dev), ah, slot, 0.0, now)                # (she is past listening)
        return []

    def _learn(self, H, dev, slot, n, ah, m, dtc, now):
        """What the clicking is: each works it out on her own feet, or hears it from a neighbour who has (True: just now).
        In the dark, with every other sound gone, the springs' ticking teaches whoever is awake to hear it."""
        if ah.get("wise"):
            return False
        ticking = self._pr(dev).get("dark") and f_((dev.get("st") or {}).get("w")) > 0.0 and m not in ("rest", "despair")
        if ticking or m == "pace":
            ah["paced"] = round(f_(ah.get("paced")) + dtc * (HEAR_K if ticking else 1.0), 2)
        told = any((o.d.get("ahold") or {}).get("wise") and _mode(o) in ("whisper", "comfort", "still") for o in self._beside(H, dev, slot))
        quick = f_(ah.get("quick"), 0.5)
        if not told and f_(ah.get("paced")) < LEARN_S * (1.5 - quick):
            return False
        if told:
            ah["heard"] = round(f_(ah.get("heard")) + dtc, 1)
            if ah["heard"] < 8.0:
                return False
        ah["wise"] = 1
        return True

    def _voice(self, H, dev, slot, n, ah, m, now):
        """What of hers is heard along the tier, once each time she takes a mode up: the whisper log, the hive's log, and
        the thread begun or handed on."""
        pr = self._pr(dev)
        if m in ("whisper", "comfort"):
            self._pass_thread(H, dev, slot, now)
        if m == ah.get("vm"):
            return
        ah["vm"] = m
        if m in ("whisper", "sing", "comfort", "knock"):
            say_at(H.devices, dev["id"], n.d.get("first") or n.name, "shelfward." + m, now)
        key = {"knock": "knock", "sing": "song"}.get(m)
        if key and now - f_(pr.get("log_" + key), -1e12) >= GH:
            pr["log_" + key] = round(now, 1)
            H.devices.log(dev, key, tier=int(f_(dev.get("tier"))) + 1)

    def _pass_thread(self, H, dev, slot, now):
        pr = self._pr(dev)
        occ = dev.get("occ") or ()
        near = [i for i in (slot + 1, slot - 1) if 0 <= i < len(occ) and occ[i] and self._awake(H, occ[i])]
        if not near:
            return
        th = self._thread(pr)
        if th is None:
            pr["thread"] = {"at": slot, "k": 0, "t": round(now, 1), "who": None, "dir": 1}
            return
        if th.get("at") != slot or th.get("who") != occ[slot] or now - f_(th.get("t")) < THREAD_S:
            return
        way = 1 if f_(th.get("dir"), 1) >= 0 else -1                  # (it goes on the way it came, and turns at the end)
        to = slot + way if slot + way in near else near[0]
        th.update(at=to, dir=1 if to > slot else -1, t=round(now, 1))

    @staticmethod
    def _awake(H, nid):
        n = H.s.npcs.active.get(nid)
        return n is not None and n.alive and not n.body.unconscious

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        self._tone(sm_med(sm), max(0.0, f_(dtc)) / GH)

    # ================================================================================================ the tier
    def _lift(self, hive, dev, slot, now, shut=False):
        """A grille goes up on sap.  shut: whoever brought her drops it behind her by hand (its own weight and the spring)
        after DROP_S, so it never hangs.  Without the sap it hangs open, owed to a Wright."""
        pr = self._pr(dev)
        if _bits((dev.get("st") or {}).get("jam")) >> slot & 1:
            return                                                    # (a jammed one does not move)
        ups = self._ups(pr)
        k = str(slot)
        self._stir(pr, "grille", now, slot)
        if not ECO.is_v2(hive) or ECO.level(hive, "sap") >= SAP_LIFT:
            ECO.draw_line(hive, "sap", LIFT_SAP)
            ups[k] = round(now + (DROP_S if shut else OPEN_S), 1)
        elif shut:
            ups.pop(k, None)
        else:
            ups[k] = None                                             # (hangs until it is cranked)
        self._owe(pr)

    @staticmethod
    def _owe(pr):
        pr["owe"] = sum(1 for v in (pr.get("up") or {}).values() if v is None)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        now = H.now()
        self._lift(hive, dev, slot, now)
        th = self._thread(self._pr(dev))
        if th is not None and th["at"] == slot:
            th["who"] = None                                          # (it lies in the niche for whoever comes next)
        if how in ("freed", "rescued"):
            H.devices.log(dev, "grille", 1, n=slot + 1)

    def work(self, H, hive, dev, dtc, now):
        st, pr = dev.setdefault("st", {}), self._pr(dev)
        dtc = max(0.0, f_(dtc))
        h = dtc / GH
        act = H.s.npcs.active
        self._move_on(H, hive, dev, now)
        women = [(i, act.get(nid)) for i, nid in occupied(dev)]
        dark = ECO.is_v2(hive) and ECO.band(hive, dev) == "failed"
        if dark and not pr.get("dark"):
            self._stir(pr, "dark", now)
        pr["dark"] = dark
        # 1. the mainspring
        wind = turn = din = 0.0
        calm = 0.0
        clean = 0.0
        for _, n in women:
            ah = n.d.get("ahold") if n is not None else None
            if ah:
                wind += f_(ah.get("tread"), 1.0)
                turn += f_(ah.get("din"), DIN_BG)
                calm += f_(ah.get("calm"))
                clean += clamp(f_(getattr(n.body, "hygiene", 0.6), 0.6))
            else:
                wind += self.tread(None)
                turn += self.din(None)[0]
                clean += 0.6
        w0 = clamp(f_(st.get("w")))
        gain = 0.0 if st.get("bled") else WIND_H * wind
        w = clamp(w0 + (gain - (HOLD_H if dark and women else 0.0)) * h)
        pr["slack"] = gain < 0.0 and w > 0.0                          # (their weight runs the ratchet back: they hear it)
        st["w"] = w
        if dark and women and w <= 0.0:
            self._fall_open(H, hive, dev, now)
            women = []
        # 2. the grilles
        up, jam = self._ups(pr), _bits(st.get("jam"))
        sap = ECO.level(hive, "sap") if ECO.is_v2(hive) else 1.0
        g = jam
        for k in list(up):
            t = up[k]
            if t is None and sap >= SAP_LIFT and not dark:
                t = up[k] = round(now, 1)                              # (the sap is back: it lets the grille down)
            if t is not None and now >= t and not (dark and w <= 0.0):
                del up[k]
                if P.lock_is_open(H, dev, "grille", int(k)):           # (down again: its tumblers turn, new glyphs over it)
                    P.rekey(H, hive, dev, "grille", int(k))
            else:
                g |= 1 << int(k)
        self._owe(pr)
        st["g"] = g
        self._bar_niche(dev)                                           # (a sweep of old reservations may have cleared it)
        # 3. what the tier sounds and smells like
        n_in = len(women)
        want = clamp(turn / n_in - calm) if n_in else 0.0
        if n_in and ECO.is_v2(hive):
            want *= 1.0 - 0.4 * clamp(ECO.level(hive, "calm", dev))
        din = pr["din"] = _toward(f_(pr.get("din"), 0.1), want, dtc, DQ_TAU)
        st["dq"] = round(clamp(din), 4)
        foul = n_in / float(SLOTS) * (1.0 - clean / n_in) if n_in else 0.0
        pr["mia"] = _toward(f_(pr.get("mia")), foul, dtc, AIR_TAU)
        # 4. the floor lamps, and the spouts
        dial = f_(P.dial(dev, "lamp"), CARE_C)
        pr["temp"] = _toward(f_(pr.get("temp"), CARE_C), CARE_C if dark else dial, dtc, LAMP_TAU)
        st["lamp"] = 0.0 if dark else round(clamp((pr["temp"] - 16.0) / 8.0), 3)
        self._spouts(H, hive, dev, st, pr, now)
        self._bells(H, hive, pr, now)
        self._unseen_hand(H, hive, dev, st, pr, now)
        return shown(dev, KS.SPECS[self.kind]["st"])

    def eco_units(self, hive, dev, res, occ):
        """st.jam is ten bits here, one a niche: the other nine go on working (economy.running reads any jam as a stop)."""
        if not _bits((dev.get("st") or {}).get("jam")) or dev.get("broken") or dev.get("jam") or dev.get("on", True) is False:
            return None
        return float(sum(1 for o in occ if not o["failing"]))

    def slot_ok(self, hive, dev, slot, sm=None):
        """May the hive put somebody in this niche?  (The framework's doors ask it: a jammed grille shuts nobody in.)"""
        return not _bits((dev.get("st") or {}).get("jam")) >> int(slot) & 1

    def _move_on(self, H, hive, dev, now):
        """Someone set down behind a jammed grille: it does not come down, so she is led on to the next sound niche; with
        none free she simply walks out."""
        jam = _bits((dev.get("st") or {}).get("jam"))
        if not jam:
            return
        D, act = H.devices, H.s.npcs.active
        for i, nid in occupied(dev):
            if not jam >> i & 1:
                continue
            to, n = self.jam_slot(dev), act.get(nid)
            if to is not None and (D.transfer(n, dev["id"], to) if n is not None else D.put_record(nid, dev["id"], to)) is None:
                continue
            D.log(dev, "loose", 1, n=i + 1)
            if n is not None:
                D.release(n, "escape")
            else:
                D.release_record(nid, "escape")

    def _spouts(self, H, hive, dev, st, pr, now):
        v2 = ECO.is_v2(hive)
        carried = pr["carried"] = now < f_(pr.get("sp_until"), -1e12)
        # (the tendon does not work in the dark: what the player let into the basins stands there, for its while)
        gel = not v2 or now < f_(pr.get("gel_until"), -1e12) or not pr.get("dark") and ECO.stock_of(hive, "gel") >= 0.2
        water = not v2 or carried or ECO.level(hive, "water") >= 0.02
        was = int(f_(st.get("sp")))
        st["sp"] = (1 if gel else 0) | (2 if water else 0)
        if was and st["sp"] < was:
            H.devices.log(dev, "dry", 1)
        pr["hungry"] = not gel and self._hungry(H, dev)

    @staticmethod
    def _hungry(H, dev):
        act = H.s.npcs.active
        return any(act.get(nid) is not None and act[nid].body.hunger >= 0.4 for _, nid in occupied(dev))

    def _bells(self, H, hive, pr, now):
        """The Calling Carillon rings a pattern (its st.call): the tier hears it once a pattern."""
        if 0.0 <= now - f_(pr.get("bell_t"), -1e12) < CALL_LOOK:
            return
        pr["bell_t"] = round(now, 1)
        call = 0
        for d in (hive.get("devices") or {}).values():
            if d.get("kind") == "carillon" and not d.get("broken"):
                call = (d.get("st") or {}).get("call") or call
        if call and call != pr.get("call"):
            self._stir(pr, "call", now)
        pr["call"] = call

    def _fall_open(self, H, hive, dev, now):
        """The springs are spent and the deck is dark: every grille lets go and is drawn up into its arch, and the tier stands open."""
        pr = self._pr(dev)
        D, act = H.devices, H.s.npcs.active
        D.log(dev, "open", 2)
        for i, nid in occupied(dev):
            n = act.get(nid)
            if n is not None:
                D.release(n, "power")
            else:
                D.release_record(nid, "power")
        up = self._ups(pr)
        for i in range(SLOTS):
            up[str(i)] = round(now, 1)                                 # (shut again by the first beat with power)
        D.touch(dev, now=True)

    # ================================================================================================ the hive's hands
    def crank(self, H, hive, dev, by=None, **kw):
        """A Wright lets the hanging grilles down by hand."""
        if not hive_hand(H, hive, by):
            return False
        pr = self._pr(dev)
        up, due = self._ups(pr), f_(pr.get("owe")) > 0
        owed = [k for k, t in up.items() if t is None]
        for k in owed:
            del up[k]
        self._owe(pr)
        if owed:
            self._stir(pr, "grille", H.now())
            H.devices.touch(dev)
        return due

    def water(self, H, hive, dev, by=None, **kw):
        """A Drone fills the tier's canister: the spouts run on it for four game hours."""
        if not hive_hand(H, hive, by) or dev.get("broken"):
            return False
        self._fill(H, dev, H.now(), None)
        return True

    def bowl(self, H, hive, dev, by=None, **kw):
        """A Keeper's bowl, from the hive's own gel, set in the hungriest woman's basin."""
        if not hive_hand(H, hive, by):
            return False
        act = H.s.npcs.active
        who = sorted((act[nid] for _, nid in occupied(dev) if act.get(nid) is not None), key=lambda n: -n.body.hunger)
        if not who:
            return False
        from .dev_vine import gel_food
        who[0].body.consume(food=gel_food())
        pr = self._pr(dev)
        self._stir(pr, "bowl", H.now())
        pr["hungry"] = self._hungry(H, dev)
        return True

    def _fill(self, H, dev, now, level):
        """The basins run: carried water for SPOUT_S; level: hunger and thirst eased down to it."""
        pr, st = self._pr(dev), dev.setdefault("st", {})
        pr["sp_until"], pr["carried"] = round(now + SPOUT_S, 1), True
        st["sp"] = int(f_(st.get("sp"))) | 2
        if level is not None:
            pr["gel_until"], pr["hungry"] = pr["sp_until"], False
            st["sp"] |= 1
        self._stir(pr, "bowl", now)
        for _, nid in occupied(dev):
            n = H.s.npcs.active.get(nid)
            if n is not None:
                n.body.thirst = min(n.body.thirst, 0.3 if level is None else level)
                if level is not None:
                    n.body.hunger = min(n.body.hunger, level)

    def retune(self, H, hive, dev, by):
        """A Wright's service: the dial back, and what was done to the tier undone - the pawl reset, the housing shut, the
        jammed grilles freed."""
        moved = super().retune(H, hive, dev, by)
        if not hive_hand(H, hive, by):
            return moved
        st, pr = dev.setdefault("st", {}), self._pr(dev)
        if st.get("bled") or st.get("jam") or pr.get("housing"):
            res = dev.get("res")
            if isinstance(res, list):
                for i, r in enumerate(res):
                    if r == JAMMED:
                        res[i] = None
            st["bled"], st["jam"], pr["housing"] = 0, 0, False
            moved = True
        return moved

    def _unseen_hand(self, H, hive, dev, st, pr, now):
        """The unseen fallback of the row's chores while the hive has no chore index of its own (chores.beat does it
        otherwise): out of sight, unseen_h after the need began."""
        if CHORES:
            return
        for job, need, caste in (("crank", pr.get("owe", 0) > 0, "wright"),
                                 ("water", not pr["carried"] and ECO.is_v2(hive) and ECO.level(hive, "water") < 0.25
                                  and bool(occupied(dev)), "drone")):
            key = "need_" + job
            if not need:
                pr.pop(key, None)
                continue
            t0 = pr.setdefault(key, round(now, 1))
            if now - t0 >= UNSEEN[job] * GH and unseen(H, dev) and has_caste(H, hive, caste):
                getattr(self, job)(H, hive, dev, "hive")
                pr.pop(key, None)

    # ================================================================================================ her mind
    def scores(self, c, d, cm, now):
        # (feel() says who is beside her; a mind run without a device has only what she sees)
        near, afraid, wise, quiet = c.get("beside") or (sum(1 for f in c["fel"] if f[1] < 3.0), 0.5, 1, 0)
        q, tie = c["quell"], f_((c.get("ties") or (0, 0))[1])
        w = f_(c.get("wind"), 0.5)
        # those who know what a step does keep from stepping while the woman next door lies still (unless fear walks them)
        hush = (HUSH_NEAR * quiet + (HUSH_NEAR if c.get("slack") else 0.0)) * clamp(1.5 - 1.5 * c["F"]) if wise else 0.0
        out = {
            "rest": 0.2 + 0.6 * c["tired"] + (0.35 if c["night"] else 0.0) + 0.3 * q + 0.15 * c["calm"] - 0.4 * c["F"],
            "pace": 0.42 + 0.35 * c["F"] + 0.3 * c["Ag"] + 0.2 * c["anxious"] + 0.15 * min(1.0, c["held_d"] / 600.0)
                    - 0.7 * c["tired"] - 0.4 * q - hush,
            "knock": 0.1 + 0.35 * d["resist"] + 0.35 * c["Ag"] + 0.2 * c["outgoing"] + (0.3 if c["hu"] else 0.0)
                     - (0.4 if c["al_d"] < 6.0 else 0.0) - 0.3 * q - hush,
            "whisper": (0.3 + 0.3 * c["outgoing"] + 0.2 * c["kind"] + 0.3 * tie + 0.2 * c["hope"]
                        - (0.35 if c["al_d"] < 5.0 else 0.0) - 0.3 * q - hush) if near else -1.0,
            "sing": 0.3 + 0.15 * c["hope"] + 0.3 * c["cheerful"] + 0.25 * c["pious"] + 0.2 * c["calm"] + 0.2 * c["kind"] - 0.5 * c["F"]
                    - (0.3 if c["al_d"] < 5.0 else 0.0) - hush,
            "comfort": (0.05 + 0.6 * c["kind"] + 0.6 * afraid + 0.2 * tie - 0.5 * c["F"] - 0.3 * q) if afraid > 0.35 else -1.0,
            # she has seen the springs: worth lying still for only while there is wind left to starve.  It is hard alone and
            # easy together: each neighbour she hears lying still draws her in, and while the ratchet runs back she does not
            # tire of it (the wear of a mode long held is made good).  The frightened cannot lie still.
            "still": (0.55 * max(0.0, d["resist"]) + 0.4 * f_(c.get("nres")) + 0.15 * c["hope"] + (0.1 if w > 0.05 else -0.3)
                      + STILL_NEAR * quiet + (STILL_WORKS if c.get("slack") else 0.0) + f_(c.get("wear"))
                      - 0.2 * c["Ag"] - 0.9 * max(0.0, c["F"] - 0.25)) if wise else -1.0,
        }
        return out

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        get = getattr(H.devices, "get", None)
        dev = get(ah.get("dev"))[1] if get else None
        if dev is None:
            return
        # the women on her two sides, for scores: heard and touched through the bars, never seen (so not among her percepts)
        side = [o for o in self._beside(H, dev, ah.get("slot", 0)) if o.alive and not o.body.unconscious]
        worst = 0.0
        for o in side:
            em = getattr(o.mind, "emotions", None) or {}
            worst = max(worst, f_(em.get("fear")), f_(em.get("sadness")))
        quiet = sum(1 for o in side if _mode(o) == "still")
        pr = self._pr(dev)
        c["beside"], c["wind"] = (len(side), worst, 1 if ah.get("wise") else 0, quiet), f_((dev.get("st") or {}).get("w"))
        c["slack"] = bool(pr.get("slack"))
        c["wear"] = 0.3 + 0.2 * min(STILL_LAST, f_((rt or {}).get("ext"))) if (quiet or c["slack"]) and (rt or {}).get("cm") == "still" else 0.0
        ah["quick"] = round(f_(c.get("intellectual"), 0.5), 2)
        w = ah.get("hall")
        t = f_(pr.get("temp"), CARE_C)
        ap = n.mind.approach
        if pr.get("dark") and t > CARE_C + 0.4:
            ap("discomfort", 0.2, 0.02, None, "the lamps are out and the floor is cooling", w, now)
        elif t > 19.5:
            ap("contentment", 0.15, 0.01, None, "somebody has warmed the floor", w, now)
        if f_(pr.get("mia")) > 0.35:
            ap("disgust", 0.3, 0.01, None, "ten of us, and one air to breathe", w, now)
        if c["held_d"] > 600.0:
            ap("boredom", 0.35, 0.01, None, "two paces, turn, two paces", w, now)
        sing = any(f_((o.d.get("ahold") or {}).get("calm")) > 0.1 for o in side)
        if sing:
            ap("contentment", 0.25, 0.02, None, "somebody next to me is humming", w, now)

    @staticmethod
    def _beside(H, dev, slot):
        occ = dev.get("occ") or ()
        act = H.s.npcs.active
        return [act[occ[i]] for i in (slot - 1, slot + 1) if 0 <= i < len(occ) and occ[i] and act.get(occ[i]) is not None]

    def body_text(self, n, now):
        t = f_((n.d.get("med") or {}).get("tone"), 0.8)
        if t < 0.5:
            return "Your legs have gone soft from lying here; two paces and they tremble."
        return "Your hips and shoulders ache from the bone floor." if t < 0.7 else "You are stiff, but your legs still hold you."

    # ================================================================================================ the panel
    def exposure(self, H, hive, dev, slot, n, sm):
        # the machine's own rates: a dry basin's, whoever stands at it (never the room left in her: that grows as she is
        # eased), and how far the floor is under the warmest the lamps can make it
        sp = int(f_((dev.get("st") or {}).get("sp")))
        t = f_(self._pr(dev).get("temp"), CARE_C)
        return {"cold": max(0.0, (WARM_C - t) / (WARM_C - CARE_C)), "hunger": 0.0 if sp & 1 else HUNGRY_H,
                "thirst": 0.0 if sp & 2 else THIRSTY_H}

    @staticmethod
    def key_open(H, dev, slot):
        """Have this niche's tumblers been answered (or shown the sigil), and its grille not come down since?"""
        return slot is not None and P.lock_is_open(H, dev, "grille", int(slot))

    def vals(self, H, hive, dev, slot, n, sm):
        st, pr = dev.get("st") or {}, self._pr(dev)
        occ = dev.get("occ") or ()
        nid = occ[slot] if slot is not None and slot < len(occ) else None
        ah = (n.d.get("ahold") if n is not None else (sm or {}).get("taken")) or {}
        bit = 1 << slot if slot is not None else 0
        jam, g = bool(_bits(st.get("jam")) & bit), bool(_bits(st.get("g")) & bit)
        w = clamp(f_(st.get("w")))
        now = H.now()
        v = {
            "unl": self.key_open(H, dev, slot), "housing": bool(pr.get("housing")), "bled": bool(st.get("bled")), "jammed": jam, "up": g,
            "grille": "jammed" if jam else "up" if g else "shut",
            "tread": round(f_(ah.get("tread"), self.tread(None)), 2) if nid else 0.0,
            "din": round(f_(ah.get("din"), DIN_BG), 2) if nid else 0.0,
            "held_for": T.held_words(max(0.0, now - f_(ah.get("t"), now))) if nid else "",
        }
        v.update(self._tier_vals(H, dev, occ, w, st, pr, now))
        return v

    def _tier_vals(self, H, dev, occ, w, st, pr, now):
        """The readings all ten places share, reckoned once a tick (the map asks for every place in turn)."""
        key = (dev.get("id"), H.s.tick_n, now, w, st.get("bled"), st.get("sp"), pr.get("sp_until"), tuple(occ))
        old = getattr(self, "_tv", None)
        if old is not None and old[0] == key:
            return old[1]
        th = self._thread(pr)
        sp = int(f_(st.get("sp")))
        v = {
            "spouts": "run" if sp == 3 else "gel" if sp == 1 else "water" if sp == 2 else "dry",
            "temp": round(f_(pr.get("temp"), CARE_C), 1), "mia": round(f_(pr.get("mia")), 2),
            "hold": "%.1f game hours in the dark" % (w / HOLD_H), "owe": int(f_(pr.get("owe"))),
            "power": "holding on the springs" if pr.get("dark") else "bled" if st.get("bled") else "winding" if any(occ) else "at rest",
            "thread": "none yet" if th is None else "niche %d, %d knots" % (int(th["at"]) + 1, int(th["k"])),
        }
        act = H.s.npcs.active
        steps = []
        for i in range(SLOTS):
            o = occ[i] if i < len(occ) else None
            m = act.get(o) if o else None
            steps.append(0.0 if not o else round(max(0.0, f_((m.d.get("ahold") or {}).get("tread"), 1.0) if m is not None
                                                     else self.tread(None)), 2))
        v["steps"] = {"cells": steps}
        said = list((getattr(H.devices, "say", None) or {}).get(dev.get("id")) or ())[-8:]
        v["whispers"] = [{"who": str(x.get("name"))[:24], "what": HEARD.get(x.get("key"), "a whisper, too low to catch"),
                          "ago": T.ago_words(max(0.0, now - f_(x.get("t"))))} for x in reversed(said)]
        v["down"] = {"pts": [[i, round(max(0.0, w - HOLD_H * i), 2)] for i in range(0, 11, 2)], "now": 0}
        self._tv = (key, v)
        return v

    def lamp(self, H, hive, dev):
        return "resting" if self._pr(dev).get("dark") else None

    def find(self, H, hive, dev, q, by, page):
        """Her gallery's tiers, niche by niche: by name, town or the kin of a name."""
        fq = P._fold(q)
        idx, out = H.s.npcs.index, []
        for d in H.devices.devices_of(hive, self.kind, dev.get("room")):
            for i, nid in occupied(d):
                sm = idx.get(nid) or {}
                name = str(sm.get("name") or nid)
                town = P._town_name(H, sm.get("town")) or ""
                note = None
                if by == "name":
                    ok = fq in P._fold(name)
                elif by == "town":
                    ok = bool(town) and fq in P._fold(town)
                else:
                    ok = False
                    for kid in list(sm.get("kin") or []) + ([sm["partner"]] if sm.get("partner") else []):
                        kn = (idx.get(kid) or {}).get("name") if isinstance(kid, str) else None
                        if kn and fq in P._fold(str(kn)):
                            ok, note = True, T.TEXT["kin_of"].format(name=str(kn)[:40])
                            break
                if not ok:
                    continue
                here = d is dev
                a = d.get("a") or (0, 0, 0)
                r = {"id": "%s:%d" % (d["id"], i), "band": "%s:%d" % (d["id"], i), "name": name[:60], "town": town[:60], "tone": 0,
                     "deck": d.get("deck"), "ago": None, "pos": [a[0], a[2]], "acts": [],
                     "place": "%s, niche %d" % ("This tier" if here else "Tier %d, %s wall" % (
                         int(f_(d.get("tier"))) + 1, {"w": "west", "e": "east"}.get(d.get("wall"), "far")), i + 1)}
                if here:
                    r["slot"] = i
                if note:
                    r["note"] = note
                out.append(r)
        out.sort(key=lambda r: (P._fold(r["name"]), r["band"]))
        return out

    # ------------------------------------------------------------------------------------------ the player's hand
    def do_spouts(self, H, hive, dev, slot, arg, by, conn):
        if not occupied(dev):
            return "The niches are empty."
        self._fill(H, dev, H.now(), 0.3)

    def do_jam_open(self, H, hive, dev, slot, arg, by, conn):
        """(on the device: arg-less, it takes the first empty niche whose grille is shut)"""
        i = self.jam_slot(dev)
        if i is None:
            return "Someone is in it: use the tumblers."
        dev["st"]["jam"] = _bits(dev["st"].get("jam")) | 1 << i
        dev["st"]["g"] = _bits(dev["st"].get("g")) | 1 << i
        self._bar_niche(dev)
        self._stir(self._pr(dev), "grille", H.now(), i)
        return P.Done("The grille of niche %d leans and bites. It will not come down." % (i + 1))

    @staticmethod
    def _bar_niche(dev):
        """A niche whose grille will not come down is kept for nobody: no hand of the hive's puts anyone there."""
        jam, res = _bits((dev.get("st") or {}).get("jam")), dev.get("res")
        if not jam:
            return
        res = (list(res) if isinstance(res, list) else []) + [None] * SLOTS
        res = res[:SLOTS]
        for i in range(SLOTS):
            if jam >> i & 1 and not res[i]:
                res[i] = JAMMED
        if res != dev.get("res"):
            dev["res"] = res

    @staticmethod
    def jam_slot(dev):
        occ, jam, res = dev.get("occ") or (), _bits((dev.get("st") or {}).get("jam")), dev.get("res")
        for i, o in enumerate(occ):
            if not o and not jam & 1 << i and not (isinstance(res, list) and i < len(res) and res[i]):
                return i
        return None

    def do_bl_open(self, H, hive, dev, slot, arg, by, conn):
        self._pr(dev)["housing"] = True

    def do_bl_pawl(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["bled"], dev["st"]["w"] = 1, 0.0

    def do_prise(self, H, hive, dev, slot, arg, by, conn):
        """Shoulder under the lowest rib of it: it stands for a breath on its own dead spring, then falls."""
        self._raise(H, dev, slot, OPEN_S)

    def _raise(self, H, dev, slot, secs):
        """The grille of a niche stands, for secs clock s."""
        pr = self._pr(dev)
        self._ups(pr)[str(slot)] = round(H.now() + secs, 1)
        self._stir(pr, "grille", H.now(), slot)
        dev["st"]["g"] = _bits(dev["st"].get("g")) | 1 << slot

    def do_tumble(self, H, hive, dev, slot, arg, by, conn):
        """The right glyphs: the key slides off this grille's foot and its spring lifts it, without a sound."""
        self._raise(H, dev, slot, BAR_S)

    do_sigil = do_tumble

    controls = Controls(
        head=[W.gauge("spring", "Mainspring", src="st.w", lo=0, hi=1, dec=2,
                      marks=[(round(0.1 * i, 1), "%d h" % i, 0) for i in range(1, 11)], bands=[(0.0, 0.1, 2), (0.1, 0.3, 1)],
                      tip="Their steps wind it. Each tenth holds the grilles one game hour after the power fails.")],
        tabs={
            "held": [
                W.section("her", "Her niche", [
                    W.readout("mood", "Her", rows=[("grille", "Grille", "fn:grille"), ("for", "Shelved for", "fn:held_for"),
                                                   ("hunger", "Hunger", "vit.hunger"), ("thirst", "Thirst", "vit.thirst")], scope="slot"),
                    W.meter("legs", "Her legs", src="med.tone", lo=0, hi=1, marks=[(0.5, "they shake", 1)], scope="slot",
                            tip="Lost lying down; kept by walking."),
                    W.bars("gives", "What the tier hears of her", items=[("tread", "Her step", "fn:tread"), ("din", "Her noise", "fn:din")],
                           scope="slot")]),
                W.lock("grille"), W.seq("out"),
                W.list("whisper", "Along the tier", cols=[("who", "Who"), ("what", "What"), ("ago", "When")], src="fn:whispers", max=8),
                W.phrases("speak"), W.phrases("tap")],
            "machine": [
                W.section("coil", "The springs", [
                    W.readout("sprung", "The coil", rows=[("now", "Now", "fn:power"), ("hold", "Would hold", "fn:hold"), ("owe", "Grilles hanging", "fn:owe")]),
                    W.series("steps", "Steps, niche by niche", n=10, src="fn:steps"),
                    W.spark("wound", "The wind, lately", src="st.w", n=60, every=1.0),
                    W.curve("down", "If the power failed now", src="fn:down", xhi=10, yhi=1, xunit="h", marks=[(1.0, "one hour", 0)])]),
                W.meter("sap", "Grille lifts", src="line.sap", lo=0, hi=1, marks=[(SAP_LIFT, "too weak to lift", 2)]),
                W.lamp("spouts", "Spouts", {"run": ("Running", 0), "gel": ("Gel alone", 1), "water": ("Water alone", 1), "dry": ("Dry", 2)}, src="fn:spouts"),
                W.gauge("floor", "Floor lamps", src="fn:temp", lo=14, hi=24, unit="C", dec=1, marks=[(18, "the hive's floor", 0)]),
                W.dial("lamp"),
                W.meter("disq", "Disquiet", src="st.dq", lo=0, hi=1, marks=[(0.6, "the Censer breathes", 1)]),
                W.meter("miasma", "Miasma", src="fn:mia", lo=0, hi=1, marks=[(0.5, "a Lavage round", 1)]),
                W.readout("knots", "Passed along", rows=[("thread", "A knotted thread", "fn:thread")])]},
        dials=[Dial("lamp", "Floor lamps", unit="C", hive=18.0, lim=22.0, step=0.5, dir=1, tip="Warms every niche of the tier.")],
        verbs=[
            Verb("spouts", "care", label="Open the spouts", do="do_spouts", draws={"gel": 0.2}, cd=GH,
                 when=lambda c: None if not c.empty else "The niches are empty.", tip="A drink and a portion in every basin."),
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=P.ArgSpec.keys("help", "hold", "name")),
            Verb("tap", "care", on="slot", label="Tap on the bars", fx="tap", arg=P.ArgSpec.keys("hope", "wait")),
            Verb("tumble", "release", on="slot", label="Turn the tumblers", do="do_tumble"),
            Verb("prise", "release", on="slot", label="Prise it up by hand", do="do_prise", hold=3.0, alarm=Alarm(now=0.08, noise=("scrape", 0.7)),
                 when=lambda c: "It is ready to rise." if c.v["up"] or c.v["unl"] else None, tip="No glyphs, and the whole gallery hears it. It falls again."),
            Verb("free", "release", on="slot", label="Raise the grille", fx="free",
                 when=lambda c: None if c.v["unl"] or c.v["up"] else "Set the tumblers first, or prise it up."),
            Verb("sigil", "release", on="slot", label="Use the sigil", do="do_sigil", needs="sigil", hold=1.0, opens="grille"),
            Verb("open_tier", "release", label="Open the tier", needs="sigil", hold=3.0, fx="free_all",
                 when=lambda c: None if not c.empty else "Nobody is shelved here."),
            Verb("jam_open", "sabotage", label="Jam a grille open", do="do_jam_open", effect="-", alarm=Alarm(found=0.03),
                 when=lambda c: None if Shelfward.jam_slot(c.dev) is not None else "Someone is in it: use the tumblers.",
                 tip="An empty niche: nobody is shut in it until a Wright mends it."),
            Verb("bl_open", "sabotage", label="Open the spring housing", do="do_bl_open", hold=1.0, effect="(step)",
                 when=lambda c: "It is open." if c.v["housing"] else None),
            Verb("bl_pawl", "sabotage", label="Pull the pawl", do="do_bl_pawl", hold=2.0, effect="line_zero:mainspring@dev:0",
                 alarm=Alarm(found=0.05), when=lambda c: "The springs are bled." if c.v["bled"] else None
                 if c.v["housing"] else "Open the housing first."),
        ],
        seqs=[
            # (the tumblers above answer the first step in silence)
            Seq("out", "release", on="slot", label="Raise her grille", steps=[
                Step("prise", done=lambda v: v["up"] or v["unl"]),
                Step("free", done=lambda v: v["occ"] is None, ready=lambda v: v["up"] or v["unl"],
                     why="Set the tumblers first, or prise it up.")]),
            Seq("bleed", "sabotage", on="device", label="Bleed the springs", steps=[
                Step("bl_open", done=lambda v: v["housing"] or v["bled"]),
                Step("bl_pawl", done=lambda v: v["bled"], ready=lambda v: v["housing"], why="Open the housing first.")])],
        locks=[Lock("grille", "match", on="slot", label="Niche tumblers", n=3, k=6, verb="tumble", sigil="sigil", tab="held",
                    ok_text="The key slides: the grille lifts off its sill.", bad_text="A dry clack. They fall back.")],
        find={"modes": ("name", "town", "kin"), "acts": ()},
        slotmap={"layout": "tier10", "fields": [("grille", "Grille", "", "fn:grille")],
                 "names": ["Niche %d" % (i + 1) for i in range(SLOTS)]},
        hive_verbs=("retune", "rekey"), override=None, overload=False,
        cos=[Cos("hue", "color", "Floor-lamp hue", "#ffb36b")],
        presets={"Hive": {"hue": "#ffb36b"}, "Embers": {"hue": "#ff7a3a"}, "Pale": {"hue": "#e8e0c8"}},
        logs={"knock": "Knocking along tier {tier}", "song": "A song along the tier", "dry": "The spouts ran dry",
              "grille": "A grille raised at niche {n}", "loose": "Niche {n} will not shut: she walked out", "open": "The springs ran out: the tier stands open"},
        # (the load on her is her own: her body's warmth, hunger and thirst - never the air of the niche)
        toll={"temp": "vit.temp", "hunger": "vit.hunger", "thirst": "vit.thirst", "lamp": "p.lamp"},
        exposure=("cold", "hunger", "thirst"))

    def snap(self, H, dev, slot, n, ah):
        th = self._thread(self._pr(dev))
        return {"th": 1 if th is not None and th["at"] == slot else 0}


NICHES = frozenset(str(i) for i in range(SLOTS))
WORDS_HEARD = ("dark", "grille", "bowl", "call")       # what a woman hears move along the tier (proc.ev: how often, when, where)
JAMMED = "-jammed-"        # what dev["res"] holds for a niche whose grille is jammed open: nobody's name
HEARD = {"shelfward.whisper": "whispering to the next niche", "shelfward.sing": "humming", "shelfward.comfort": "talking a neighbour down",
         "shelfward.knock": "knocking on the rib", "soc.door": "a door that stands open", "soc.route": "a way through",
         "soc.help": "someone is coming", "soc.kin": "a name from home", "soc.strike": "when to stop", "soc.count": "how the watchers walk"}
UNSEEN = {c["job"]: c["unseen_h"] for c in KS.SPECS["shelfward"]["chores"]}
try:
    from . import chores as CHORES
except ImportError:
    CHORES = None
except Exception:
    errors.report("the Shelf Ward: the hive's chores")
    CHORES = None
