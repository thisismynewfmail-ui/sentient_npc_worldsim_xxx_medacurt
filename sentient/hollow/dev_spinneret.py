"""The Clot Spinneret (docs/hollow-kinds/spinneret.md; controls.md 4.2.2, economy_minds.md R1-R8, client_arch.md 6.14).
She stands before a tall board of black scutes, her hands on the points of two low spars.  A line in each inner
elbow leads her blood to a trough of split bone, where what it would mend a wound with settles out; a gland over her head drips a
broth of ichor into it, the settled part sets into a thread, and two spindles wind the thread into clot-silk.  The rest of
her blood goes back.  Every repair the hive makes is tied with it.

One chain of causes, and every number of it (a game hour is 50 clock seconds):
  the draw      k = the draw clamp x the deck's power factor x the ichor it gets of what it asks (panel_math.load: 0 while
                it stands still).  At k = 1 it spins 120 ml of her plasma an hour and keeps the platelets: med.plt + 0.08
                an hour.  Without ichor nothing sets, so nothing is drawn: it waits, and goes on asking for it.
  the circuit   200 ml of her blood are outside her while it draws: lent within a minute, back in her within 15 seconds of
                any stop, and before she is out by any way out (give_back: the RX rule).
  its stops     at a platelet deficit of 0.35 (195 of her 300: a cut of hers still closes), at any open bleed, at a blood
                loss of 0.1 (the circuit counted) and under a consciousness of 0.7, and for an hour after a wound of hers
                closed or she came round; nothing restarts it at the floor.  It draws nothing from a failing body, nor
                once her session is over, in the world or out of it.
  the thread    0.667 bobbins an hour for a working woman, x her will (struggling, she jerks the lines and the thread
                snarls: x (1 - 0.4 slack)), x economy.rate (ichor, power, the hive's rhythm, what it knows of bodies).
  the rack      six bobbins (dev["tray"]); a Drone carries them to the gullet.

What the player can do to it: ease the clamp, lower the spars, brake the spindles (the strand gels and is lost), snarl the
spool (this bobbin and the rack are ruined, and it winds nothing until a Wright threads it again), seal the gland (three
bone toggles thrown in the order of its glyphs: nothing until a Wright regrows it, for one bloom), take the bobbins - and
let her out: rinse, withdraw, release.  A stopped spinneret stays stopped until a Wright comes, whoever is put in next.

Watched and unwatched she lives the same life: tick, bg, work and exposure all read course() below, a closed form.
"""
from ..core import errors
from ..core.rng import clamp
from . import cantor as CANTOR
from . import dev_basic
from . import economy as ECO
from . import kindspec as KS
from . import logistics as LG
from . import panel as P
from . import panel_math as PM
from . import panel_text as T
from .dev_cradle import (BMAX0, REGEN, blood_mark, blood_now, every, f_, fresher, fx, has_caste, med_of, mirror, occupied,
                         settle, shown, sm_med, stamp, unseen)
from .devices import Kind, hive_hand, register
from .panel import Alarm, ArgSpec, Cos, Dial, Lock, Seq, Step, Verb
from .panel import Wd as W

GH = PM.GAME_HOUR
PLT_GH, PLT_STOP = PM.SPIN_PLT, PM.SPIN_PLT_STOP      # her platelet deficit an hour at the hive's pace, and its floor
PLT_AGAIN = 0.30              # (stopped at the floor, it asks nothing more of her until she has made some of it back)
SPUN_ML_GH = 120.0            # ml of her plasma spun an hour at the hive's pace (what the panel's exposure counts)
CIRCUIT_ML = 200.0            # her blood in the lines and the trough while it draws ...
PRIME_S, RINSE_S = 60.0, 15.0           # ... lent in a minute, given back in fifteen seconds (clock s for all of it)
LOSS_STOP, LOSS_AGAIN = 0.10, 0.08      # the blood loss it stops at; and draws again under
CON_STOP = 0.7
REST_S = GH                   # an hour after a wound of hers closed, or she came round, before it draws on her again
BLOOM_GLAND = 1.0             # a sealed gland's regrowth
STRAND = 0.1                  # a bobbin: what a braked strand wastes
SPIN_RAD = 8.0                # the spindles at full speed, radians a second (kind_spinneret.js turns them by the same number)
SLACK_BG, SLACK_K = 0.1, 0.4
ROW_ST = {"sp": 0.1, "bob": 0.05, "drip": 0.1, "ten": 0.1, "seal": 0, "snarl": 0, "rk": 0, "rest": 0, "ln": 0, "clue": 0, "on": 0}
UNSEEN_H = {"restart": 3.0, "unjam": 2.0, "collect": 2.0}
REAL_GAP = 20                 # real seconds (ticks) between two words to her mind of the kinds that come round and round
PEGS = 6
FRESH = {"circuit_ml": 0.0, "lines": True, "hold": None, "done": False, "uh": 0.0, "spun_ml": 0.0, "eff": 0.0, "slk": 0.0, "rest": None}
WHY = {"still": "the spindles are braked", "sealed": "the gland is sealed", "snarled": "the spool is snarled",
       "lines": "the lines are out", "dark": "no power", "dry": "the gland is dry", "floor": "her platelets are at the floor", "blood": "her blood is low",
       "bleed": "she has an open wound", "faint": "she is fainting", "clot": "her wound has only just closed",
       "woozy": "she has only just come round", "ease": "it is done with her for now"}
SPARED = ("bleed", "clot", "blood", "faint", "woozy")         # (the holds that are her body's own)


@register
@dev_basic.from_spec
class Spinneret(Kind):
    kind = "spinneret"

    # ================================================================================================== its record
    def st0(self, dev):
        return {"sp": 0.0, "bob": 0.0, "drip": 0.0, "ten": 0.0, "seal": False, "snarl": False, "rk": 0, "rest": False,
                "ln": 0, "clue": {}}

    def look(self, dev, slot):
        """The place's record for reading (a copy: vals, exposure and the predicates never write)."""
        return dict(FRESH, **P._place(dev, slot))

    def place(self, dev, slot):
        pr = dev.get("proc")
        if not isinstance(pr, dict):
            pr = dev["proc"] = {}
        s = pr.get("s")
        if not isinstance(s, list):
            s = pr["s"] = []
        while len(s) <= slot:
            s.append(dict(FRESH))
        if not isinstance(s[slot], dict):
            s[slot] = dict(FRESH)
        s[slot]["circuit_ml"] = clamp(f_(s[slot].get("circuit_ml")), 0.0, CIRCUIT_ML)      # (a record's junk is no blood)
        return s[slot]

    # ============================================================================================ the draw's one rule
    def slack(self, ah):
        """How much she spoils the thread (her will's flag; out of the world, its constant)."""
        return SLACK_BG if ah is None else clamp(f_(ah.get("slack")))

    def feed(self, hive, dev):
        """What the machine itself is given to draw with (0..1): the deck's power factor x the ichor it gets of what it asks."""
        return clamp(ECO.power_factor(hive, dev)) * self.ichor(dev)

    def ichor(self, dev):
        return clamp(f_((dev.get("sat") or {}).get("ichor"), 1.0))

    def pull(self, hive, dev):
        """k: the draw's pace against the hive's (panel_math.load's rule: the clamp x what feeds it)."""
        d = P.dial(dev, "clamp", None, "spinneret")
        return clamp(1.0 if d is None else d) * self.feed(hive, dev)

    def why(self, hive, dev, p, med):
        """What holds the draw still now (a key of WHY), or None: it draws."""
        st = dev.get("st") or {}
        if st.get("seal"):
            return "sealed"
        if not ECO.running(dev):
            return "still"
        if st.get("snarl"):
            return "snarled"
        if not p.get("lines", True):
            return "lines"
        if p.get("hold"):
            return p["hold"]
        plt = f_(med.get("plt"))
        if plt >= PLT_STOP - 1e-6 or (p.get("done") and plt >= PLT_AGAIN):
            return "floor"
        if ECO.power_factor(hive, dev) <= 0:
            return "dark"
        return None if self.pull(hive, dev) > 0 else "dry"

    def course(self, hive, dev, p, med, loss, bmax, dt, regen=0.0):
        """The next dt clock seconds in closed form, nothing written: (seconds it draws, the circuit's ml at the end, her
        platelet deficit at the end, her blood loss at the end, the hold then).  It goes from event to event - the floor reached, the hold
        on her blood let go as she makes some of it back (regen: a second; in the world her body does that itself) - so
        one long step and many short ones come to the same."""
        q, m = dict(p), dict(med)
        c, plt, run, left = f_(p.get("circuit_ml")), f_(med.get("plt")), 0.0, max(0.0, dt)
        k, lend, back = self.pull(hive, dev), CIRCUIT_ML / PRIME_S, CIRCUIT_ML / RINSE_S
        for _ in range(8):                                    # (three or four at most: a hold, a draw, the floor, the rinse)
            if left <= 1e-9:
                break
            m["plt"] = plt
            if q.get("hold") in (None, "blood"):              # (her body's other holds are read from outside: tick, bg)
                q["hold"] = "blood" if loss >= LOSS_STOP or (q.get("hold") == "blood" and loss >= LOSS_AGAIN) else None
            c0, t = c, left
            if self.why(hive, dev, q, m) is None:
                t = min(left, max(0.0, PLT_STOP - plt) / (PLT_GH * k) * GH)
                room = c + (LOSS_STOP - 0.01 - loss + regen * t) * bmax              # (lending never brings on the stop)
                c = max(c, min(CIRCUIT_ML, c + lend * t, room))
                run += t
                plt = min(PLT_STOP, plt + PLT_GH * k * t / GH)
                if plt >= PLT_STOP - 1e-6:
                    q["done"] = True
            else:
                if q["hold"] == "blood" and loss >= LOSS_AGAIN:
                    over = loss - LOSS_AGAIN + 1e-9
                    t = over / (regen + back / bmax)
                    if t * back > c:
                        t = (over - c / bmax) / regen if regen > 0 else left
                    t = min(left, max(1e-6, t))
                c = max(0.0, c - back * t)
            loss = max(0.0, loss - regen * t + (c - c0) / bmax)
            left -= t
        return run, c, plt, loss, q.get("hold")

    def _went(self, hive, dev, p, med, run, plt, ah, now):
        """The course's outcome on her record and the place's: the platelets, the draw's stamp (the day's one draw: audit
        D6), what she spun."""
        med["plt"] = plt
        p["slk"] = round(self.slack(ah), 3)
        if run > 0:
            k = self.pull(hive, dev)
            med["draw_t"] = round(now, 1)
            p["spun_ml"] = round(f_(p.get("spun_ml")) + SPUN_ML_GH * k * run / GH, 3)
        if plt >= PLT_STOP - 1e-6:
            p["done"] = True
        elif plt < PLT_AGAIN:
            p["done"] = False
        p["eff"] = round(self.pull(hive, dev), 3) if self.why(hive, dev, p, med) is None else 0.0

    def units(self, dev, run, slack):
        """Working hours of a woman it drew on for `run` seconds, as the winding counts them (the power factor and the
        ichor are economy.rate's)."""
        d = P.dial(dev, "clamp", None, "spinneret")
        return run / GH * clamp(1.0 if d is None else d) * (1.0 - SLACK_K * slack)

    # ================================================================================================== in the world
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        p = self.place(dev, slot)
        p.clear()
        p.update(FRESH, who=n.id, ct=round(now, 3))
        dev.setdefault("st", {})["rest"] = False              # (the hive sets the spars for each of them)
        ah.update(ev_r=0, bob_n=int(f_((dev.get("proc") or {}).get("wound"))))
        mirror(n, med_of(n), now)

    def _hold(self, p, now, loss, bleeding=0.0, con=1.0, over=False):
        """The stops on her body: her session over or her body failing, an open wound, her consciousness, the blood loss
        (each let go later than it takes hold; after a wound or a faint an hour is hers: a new clot is made of what it takes)."""
        h, rest = p.get("hold"), p.get("rest")
        if over:
            h = "ease"
        elif bleeding > 0:
            h, p["rest"] = "bleed", ["clot", round(now + REST_S, 1)]
        elif con < CON_STOP + (0.1 if h == "faint" else 0.05):    # (a second early: it never draws a beat under the mark)
            h, p["rest"] = "faint", ["woozy", round(now + REST_S, 1)]
        elif self._rests(p, now) > 0:
            h = rest[0]
        elif loss >= LOSS_STOP or (h == "blood" and loss >= LOSS_AGAIN):
            h = "blood"
        else:
            h = None
        p["hold"] = h
        if h not in ("bleed", "faint", "clot", "woozy", "ease"):
            p["rest"] = None

    def _rests(self, p, now):
        """The clock seconds left of the hour she has after a wound or a faint (0: none)."""
        rest = p.get("rest")
        ok = isinstance(rest, (list, tuple)) and len(rest) == 2 and rest[0] in ("clot", "woozy")
        return clamp(f_(rest[1]) - now, 0.0, REST_S) if ok else 0.0

    def _lend(self, n, p, c, now):
        """Her blood out into the circuit, or back out of it into her (ct: the clock the circuit is counted to)."""
        b = n.body
        b.blood = min(b.blood_max, b.blood - (c - f_(p.get("circuit_ml"))))
        p["circuit_ml"], p["ct"] = c, round(now, 3)

    def _drain(self, hive, dev, p, n, now):
        """A machine at rest gives back by its own clock, whether her mind had its turn meanwhile or not."""
        c, t0 = f_(p.get("circuit_ml")), f_(p.get("ct"), now)
        if c > 0 and now > t0 and n.alive and self.why(hive, dev, p, med_of(n)) is not None:
            self._lend(n, p, max(0.0, c - CIRCUIT_ML / RINSE_S * (now - t0)), now)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        if not n.alive or not n.d.get("ahold"):
            return []
        med, b, dtc = med_of(n), n.body, max(0.0, f_(dtc))
        if fresher(H, n, med):
            settle(H, n, now, now - f_(ah.get("last", now), now))
        p = self.place(dev, slot)
        was = self.why(hive, dev, p, med)
        self._hold(p, now, b.blood_loss, b.total_bleed(), b.consciousness, over=ah.get("sdone") is not None)
        dt = min(dtc, max(0.0, now - f_(p.get("ct"), now - dtc)))      # (what _drain gave back already is not given twice)
        run, c, plt, _, p["hold"] = self.course(hive, dev, p, med, b.blood_loss, max(1.0, b.blood_max), dt)
        self._lend(n, p, c, now)
        self._went(hive, dev, p, med, run, plt, ah, now)
        p["uh"] = f_(p.get("uh")) + self.units(dev, run, p["slk"])
        mirror(n, med, now)
        # --- what she notices (never more often than her own seconds allow, however fast the clock runs)
        evs, ah["ev_r"] = [], int(f_(ah.get("ev_r"))) + 1
        why = self.why(hive, dev, p, med)
        if why is not None and why != ah.get("why"):
            if ah.get("drew") and why != "faint":
                evs.append("still")
            if why in ("floor", "blood", "bleed", "faint"):       # (the hour after is no new stop)
                H.devices.log(dev, "stop", 1, why=WHY[why])
        ah["why"], ah["drew"] = why, bool(ah.get("drew")) and why is not None or run > 0 or (was is None and why is None)
        if why is not None and "still" in evs:
            ah["drew"] = False
        wound = int(f_((dev.get("proc") or {}).get("wound")))
        ah.setdefault("bob_n", wound)                         # (put in out of the world: what hangs there is not her news)
        cold = self._cold(p, ah, now, run > 0)
        if wound > int(f_(ah.get("bob_n"))) and ah["ev_r"] >= REAL_GAP:
            ah["bob_n"], ah["ev_r"] = wound, 0
            evs.append("bobbin")
        elif cold:
            evs.append("chill")
        return evs

    def _cold(self, p, ah, now, drawing):
        """Does she feel her blood come back cold now?  Now and then while it draws; and once as the circuit runs back into
        her after a stop, when 20 ml of it are in (whichever hand gave them back).  Two floors: 40 clock seconds, and
        her own real ones."""
        c, was = f_(p.get("circuit_ml")), f_(ah.get("c_ml"))
        ah["c_ml"] = round(c, 2)
        ah["c_in"] = 0.0 if drawing or c > was else round(f_(ah.get("c_in")) + was - c, 2)
        if drawing:
            ah["c_told"] = False
        now_and_then = drawing and ah["ev_r"] >= 2 * REAL_GAP
        returning = ah["c_in"] > 20.0 and not ah.get("c_told") and ah["ev_r"] >= REAL_GAP
        if not (now_and_then or returning) or not every(ah, "chill", now, 40.0):
            return False
        ah["ev_r"], ah["c_told"] = 0, not drawing
        return True

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Her body is failing, or her session is over: nothing drawn, the circuit runs back into her."""
        if not n.alive or not n.d.get("ahold"):
            return []
        med, p = med_of(n), self.place(dev, slot)
        if fresher(H, n, med):
            settle(H, n, now, now - f_(ah.get("last", now), now))
        dt = min(max(0.0, f_(dtc)), max(0.0, now - f_(p.get("ct"), now - f_(dtc))))
        self._lend(n, p, max(0.0, f_(p.get("circuit_ml")) - CIRCUIT_ML / RINSE_S * dt), now)
        p["eff"], p["hold"] = 0.0, "ease"                     # (her body failing, or her session over)
        mirror(n, med, now)
        ah["ev_r"] = int(f_(ah.get("ev_r"))) + 1
        return ["chill"] if self._cold(p, ah, now, False) else []

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        self.place(dev, slot)["ct"] = round(now, 3)
        settle(H, n, now, dtc, regen=True)

    # ============================================================================================== out of the world
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        """The same course on the index mirror and her blood clock (no record read)."""
        med, p, dtc = sm_med(sm), self.place(dev, slot), max(0.0, f_(dtc))
        loss, bmax = f_(blood_now(med, now - dtc)), max(1000.0, f_(med.get("bmax"), BMAX0))
        over = bool(sm.get("failing")) or (sm.get("taken") or {}).get("sdone") is not None
        run, c, plt, left = 0.0, f_(p.get("circuit_ml")), f_(med.get("plt")), dtc
        for _ in range(2):                                    # (the hour after a wound or a faint may end within this step)
            if over or p.get("hold") != "bleed":              # (a wound is not seen from here: that hold stays)
                self._hold(p, now - left, loss, over=over)
            t = min(left, self._rests(p, now - left)) if p["hold"] in ("clot", "woozy") else left
            r1, c, plt, loss, p["hold"] = self.course(hive, dev, p, dict(med, plt=plt), loss, bmax, t, REGEN / GH)
            p["circuit_ml"], run, left = c, run + r1, left - t
            if left <= 1e-9:
                break
        p["ct"] = round(now, 3)
        blood_mark(med, loss, now)
        self._went(hive, dev, p, med, run, plt, None, now)
        stamp(med, now)
        self._wind(H, hive, dev, self.units(dev, run, p["slk"]))
        self._show(dev)
        if shown(dev, ROW_ST):
            H.devices.touch(dev)

    # ==================================================================================================== the machine
    def eco_units(self, hive, dev, res, occ):
        """The women it draws on now, as the ledger counts them for the silk and the ichor (one it waits for ichor for goes
        on asking for it: else it would never be given any)."""
        total = 0.0
        for o in occ:
            if o and not o.get("failing"):
                p = self.look(dev, int(f_(o.get("slot"))))
                if self.why(hive, dev, p, o.get("med") or {}) in (None, "dry"):
                    total += self.units(dev, GH, self.slack(o.get("ah") if o.get("world") else None))
        return total

    def work(self, H, hive, dev, dtc, now):
        dtc = max(0.0, f_(dtc))
        pr = dev.get("proc")
        if not isinstance(pr, dict):
            pr = dev["proc"] = {}
        act = H.s.npcs.active
        hours = 0.0
        for slot, nid in occupied(dev):
            p = self.place(dev, slot)
            hours += f_(p.get("uh"))                          # (what her ticks drew since the last turn)
            p["uh"] = 0.0
            if nid in act:
                self._drain(hive, dev, p, act[nid], now)
            if self.why(hive, dev, p, self._med(H, nid)) is not None:
                p["eff"] = 0.0
        self._wind(H, hive, dev, hours)
        self._hands(H, hive, dev, dtc, now)
        self._show(dev)
        return shown(dev, ROW_ST)

    def _med(self, H, nid):
        n = H.s.npcs.active.get(nid)
        return med_of(n) if n is not None else sm_med(H.s.npcs.index.get(nid) or {})

    def _wind(self, H, hive, dev, hours):
        """The silk of `hours` working hours onto the spool (and the rack), at the ledger's rate."""
        if hours <= 0 or not ECO.is_v2(hive):
            return
        q = KS.field("spinneret", "makes", 2)["clotsilk"] * hours * ECO.rate(hive, dev)
        if q > 0:
            pr = dev["proc"]
            LG.put(hive, "clotsilk", q, dev)
            n0, pr["wound"] = int(f_(pr.get("wound"))), f_(pr.get("wound")) + q
            if int(pr["wound"]) > n0:
                self._bobbin(H, dev)

    def _show(self, dev):
        """The tile: what the browser turns, pulses and pulls tight (ln the lines: 0 drawn back onto their rails, 1 in her
        arms, 2 with her blood in them)."""
        st, pr, p = dev.setdefault("st", {}), dev.get("proc") or {}, self.look(dev, 0)
        eff = clamp(f_(p["eff"]))                             # (the ichor's share is in it already)
        st["sp"] = st["drip"] = round(eff, 2)
        st["ten"] = round(eff * (1.0 - 0.8 * clamp(f_(p["slk"]))), 2)
        st["bob"] = round(f_(pr.get("wound")) % 1.0, 3)
        st["rk"] = max(0, min(PEGS, int(f_((dev.get("tray") or {}).get("clotsilk")) + 1e-9)))
        st["ln"] = 0 if not any(dev.get("occ") or ()) or not p["lines"] else 2 if f_(p["circuit_ml"]) > 1.0 else 1

    def _bobbin(self, H, dev):
        a = dev.get("a") or (0, 0, 0)
        pos = [a[0] + 0.5, a[1] + 1.5, a[2] + 0.5]
        dev["out"] = int(f_(dev.get("out"))) + 1
        fx(H, {"t": "fx", "kind": "hollow_bobbin", "pos": pos}, pos)
        H.devices.log(dev, "bobbin", 0)

    def _hands(self, H, hive, dev, dtc, now):
        """The hive's chores here with nobody near to see them done: a while later, they are done."""
        st, pr = dev.get("st") or {}, dev["proc"]
        dead = bool(dev.get("broken"))
        jam = bool(st.get("seal") or st.get("snarl") or dev.get("jam"))
        due = {"unjam": jam and not dead, "restart": not jam and not dead and not ECO.running(dev),
               "collect": f_((dev.get("tray") or {}).get("clotsilk")) >= 3.0}
        for job, on in due.items():
            key = job + "_t"
            if not on:
                pr.pop(key, None)
                continue
            t0 = f_(pr.setdefault(key, round(now - dtc, 1)), now)
            if now - t0 < UNSEEN_H[job] * GH or not unseen(H, dev):
                continue
            if not has_caste(H, hive, "drone" if job == "collect" else "wright"):
                continue
            if job == "collect":
                goods = self.collect(H, hive, dev, "hive")
                if goods:
                    LG.gullet_put(hive, int(f_(dev.get("deck"), 2)), goods)
            elif job == "unjam":
                self.unjam(H, hive, dev, "hive", push=False)
            else:
                self.restart(H, hive, dev, "hive", push=False)
            pr.pop(key, None)

    # ----------------------------------------------------------------------------------- the hive's hand, nobody else's
    def _going(self, H, hive, dev, by, push):
        ECO.resume(dev, by, hive=hive)
        for slot, _ in occupied(dev):
            self.place(dev, slot)["lines"] = True             # (the Wright sets the lines again)
        for k in ("restart_t", "unjam_t"):
            (dev.get("proc") or {}).pop(k, None)
        if push:
            H.devices.touch(dev, now=True)
        return True

    def restart(self, H, hive, dev, by=None, push=True):
        """A braked or rinsed spinneret set going (a sealed or a snarled one is unjam's)."""
        try:
            st = dev.setdefault("st", {})
            if not hive_hand(H, hive, by) or dev.get("broken") or st.get("seal") or dev.get("jam") or ECO.running(dev):
                return False
            return self._going(H, hive, dev, by, push)
        except Exception:
            errors.report("a Hollow device: restarting the spindles", who=(dev or {}).get("id"))
            return False

    def unjam(self, H, hive, dev, by=None, push=True):
        """The tangle picked out and the thread led again; a sealed gland is regrown, and that takes a bloom."""
        try:
            st = dev.setdefault("st", {})
            if not hive_hand(H, hive, by) or dev.get("broken") or not (st.get("seal") or st.get("snarl") or dev.get("jam")):
                return False
            if st.get("seal"):
                if ECO.stock_of(hive, "bloom") < BLOOM_GLAND:
                    return False
                ECO.draw(hive, "bloom", BLOOM_GLAND)
                st["seal"] = False
                P.rekey(H, hive, dev, "seal")
            st["snarl"] = False
            return self._going(H, hive, dev, by, push)
        except Exception:
            errors.report("a Hollow device: threading the spindles", who=(dev or {}).get("id"))
            return False

    def collect(self, H, hive, dev, by=None):
        """The rack's whole bobbins, into the arms of whoever carries them (None: an empty rack)."""
        goods = LG.collect(hive, dev)
        dev.setdefault("st", {})["rk"] = int(f_((dev.get("tray") or {}).get("clotsilk")) + 1e-9)
        return goods

    # ==================================================================================================== the way out
    def give_back(self, H, hive, dev, slot, nid, n):
        """The RX rule: the circuit back into her before she is out - onto her body, or onto her blood clock."""
        p = self.place(dev, slot)
        ml = f_(p.get("circuit_ml"))
        p["circuit_ml"] = 0.0
        if ml <= 0:
            return 0.0
        if n is not None:
            n.body.blood = min(n.body.blood_max, n.body.blood + ml)
            mirror(n, med_of(n), H.now())
        else:
            sm = H.s.npcs.index.get(nid)
            if isinstance(sm, dict):
                med, now = sm_med(sm), H.now()
                blood_mark(med, max(0.0, f_(blood_now(med, now)) - ml / max(1000.0, f_(med.get("bmax"), BMAX0))), now)
                stamp(med, now)
        return ml

    def emergency(self, H, hive, dev, slot):
        """Spring the spars: it stops, the circuit goes back, the lines are out."""
        self._stop(H, dev)
        H.devices.give_back(hive, dev, slot, "override")
        self.place(dev, slot)["lines"] = False

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        p = self.place(dev, slot)
        p.clear()
        p.update(FRESH)
        dev.setdefault("st", {})["rest"] = False              # (they stand raised for whoever is next)
        self._show(dev)
        ht = dev.get("held_t")
        if isinstance(ht, list) and 0 <= slot < len(ht):
            ht[slot] = None

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        """Her part here is done: nothing more is drawn, and her blood goes back - in the world by the machine's own clock
        (ease, work: within fifteen seconds), out of it at once (nothing works her place past this moment)."""
        CANTOR.note(hive, nid, "best", kind=self.kind, now=now)
        p = self.place(dev, slot)
        p["hold"], p["eff"] = "ease", 0.0
        if n is None:
            self.give_back(H, hive, dev, slot, nid, None)
        self._show(dev)
        H.devices.touch(dev)

    # ============================================================================================ what the panel reads
    def exposure(self, H, hive, dev, slot, n, sm):
        """The plasma it will still spin from her, up to the end of her session or its floor, whichever comes first (the
        circuit is lent: it is no part of what it takes)."""
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        k = self.pull(hive, dev)
        if k <= 0 or self.why(hive, dev, self.look(dev, slot), med) is not None:
            return {"plasma_ml": 0.0}
        h = P.horizon_s(H, hive, dev, slot, self, n, sm) / GH
        h = min(h, max(0.0, PLT_STOP - f_(med.get("plt"))) / (PLT_GH * k))
        return {"plasma_ml": round(SPUN_ML_GH * k * h, 4)}

    def vitals(self, H, dev, slot, n, sm):
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        p = self.look(dev, slot)
        return {"plt": round(f_(med.get("plt")), 3), "circuit_ml": int(round(f_(p["circuit_ml"]))),
                "spun_ml": int(round(f_(p["spun_ml"])))}

    def snap(self, H, dev, slot, n, ah):
        st = dev.get("st") or {}
        return {"rest": bool(st.get("rest")), "sp": round(clamp(f_(st.get("sp"))), 1)}

    def lamp(self, H, hive, dev):
        st = dev.get("st") or {}
        if dev.get("broken") or not any(dev.get("occ") or ()):
            return None
        if st.get("seal"):
            return "sealed"
        if st.get("snarl"):
            return "snarled"
        for slot, _ in occupied(dev):
            p = self.look(dev, slot)
            if p["done"] or p["hold"] in SPARED:
                return "spared"
        return None

    def _pulse(self, H, dev, seal):
        """Which of the gland's three glyphs is lit now: 0.8 s each in the lock's order, then 1.6 s dark (real seconds)."""
        order = ((dev.get("st") or {}).get("clue") or {}).get("seal") or ()
        i = int((P._real(H.devices, H) % 4.0) / 0.8)
        return [0.0 if seal or i >= len(order) or i > 2 or order[i] != j else 1.0 for j in range(3)]

    def vals(self, H, hive, dev, slot, n, sm):
        st, p = dev.get("st") or {}, self.look(dev, slot) if slot is not None else dict(FRESH)
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        b = n.body if n is not None else None
        held = slot is not None and bool((dev.get("occ") or [None])[slot])
        why = self.why(hive, dev, p, med)
        if why is None and held and ((n.d.get("ahold") or {}).get("ease") if n is not None else (sm or {}).get("failing")):
            why = "ease"                                                    # (from the moment the floor eases her, not from the next tick)
        k = self.pull(hive, dev) if held and why is None else 0.0
        plt, seal, snarl = f_(med.get("plt")), bool(st.get("seal")), bool(st.get("snarl"))
        sat, rate = self.ichor(dev), ECO.rate(hive, dev)
        slk, bob = f_(p["slk"]), f_(st.get("bob"))
        units = self.units(dev, GH, slk) if k > 0 else 0.0
        silk = KS.field("spinneret", "makes", 2)["clotsilk"] * units * rate
        left = max(0.0, PLT_STOP - plt) / (PLT_GH * k) if k > 0 else 0.0
        rk = int(f_((dev.get("tray") or {}).get("clotsilk")) + 1e-9)
        faults = sum(1 for d in (hive.get("devices") or {}).values() if d.get("fault") or d.get("broken"))
        pts = [[h, PM.plt_count(min(PLT_STOP, plt + PLT_GH * k * h) if k > 0 else plt)] for h in range(5)] if held else []
        lit = self._pulse(H, dev, seal)
        return {
            "braked": not ECO.running(dev) or seal or snarl,
            "idle": k <= 0, "feed": 0.6 * self.feed(hive, dev),             # (the load on her: panel_math reads a bank, full at 0.6)
            "circuit_ml": round(f_(p["circuit_ml"]), 1), "lines": bool(p["lines"]), "rest": bool(st.get("rest")),
            "silk": [round(bob, 2), round(f_(st.get("ten")), 2)],
            "bleed": "none" if not held else "open" if p["hold"] == "bleed" else "low" if p["hold"] in ("blood", "faint", "woozy") else
                     "new" if p["hold"] == "clot" else "closed",
            "arms": "none" if not held else "rest" if st.get("rest") else "raised",
            "word": "Nobody stands here." if not held else "It stands still: %s." % WHY[why] if why else
                    "It spins %d ml of her an hour and keeps what would close a cut." % round(SPUN_ML_GH * k),
            "floor_in": "-" if k <= 0 else T.held_words(left * GH),
            "spun": "%d ml" % round(f_(p["spun_ml"])),
            "ahead": {"pts": pts, "now": 0},
            "pump": {"hz": 0.5 if k > 0 else 0.0, "amp": round(0.6 * k, 2), "ph0": 0.0},
            "face": {"brow": round(clamp(b.pain * 1.5), 2) if b is not None else 0.2,
                     "eyes": round(clamp(b.consciousness), 2) if b is not None else 0.6, "mouth": round(0.2 + 0.6 * slk, 2)},
            "limbs": {"l_forearm": {"knit": 1.0}, "r_forearm": {"knit": 1.0}},
            "slk": round(slk, 2), "pace": round(k, 2),
            "mill": {"e": {"out": round(k, 2), "back": round(k, 2), "broth": round(f_(st.get("drip")), 2),
                           "strand": round(f_(st.get("ten")), 2), "roll": 1.0 if rk else 0.0},
                     "n": {"arms": 2 if p["hold"] in SPARED else 0, "gland": 3 if seal else 1 if sat < 0.5 else 0,
                           "spool": 2 if snarl else 0, "rack": 1 if rk >= PEGS else 0}},
            "turns": "%d a minute" % round(SPIN_RAD * f_(st.get("sp")) * 9.55) if k > 0 else "still",
            "broth": "%.1f ml an hour" % (KS.field("spinneret", "eats", 2)["ichor"] * units * sat), "wound_h": "%.2f an hour" % silk,
            "strand": "snarled" if snarl else "slack" if f_(st.get("ten")) < 0.4 else "drawing tight",
            "pegs": [1.0 if i < rk else 0.0 for i in range(PEGS)], "rk": rk, "bob": bob,
            "rack": [{"i": 0, "k": "clot_silk", "label": "Clot-silk bobbins", "n": rk}] if rk else [],
            "gland": "sealed" if seal else "dry" if sat <= 0 else "thin" if sat < 0.5 else "dripping" if k > 0 else "waiting",
            "pulses": lit, "waits": "%d" % faults,
            "tied": "Nothing waits for thread." if not faults else "%d machine%s to be tied up again, a bobbin or two each."
                    % (faults, " waits" if faults == 1 else "s wait"),
        }

    # ===================================================================================================== the verbs
    def _stop(self, H, dev):
        st, pr = dev.setdefault("st", {}), dev.setdefault("proc", {})
        st["on"], pr["stopped"] = False, True
        pr["restart_t"] = round(H.now(), 1)
        self._halt(dev)

    def _halt(self, dev):
        """Nothing is drawn from this moment on, not from the next tick."""
        for slot, _ in occupied(dev):
            self.place(dev, slot)["eff"] = 0.0
        self._show(dev)

    def do_spars(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["rest"] = True

    def do_brake(self, H, hive, dev, slot, arg, by, conn):
        """The spindles stop; the strand between trough and spool gels in the air and is lost."""
        self._stop(H, dev)
        pr, tray = dev["proc"], dev.get("tray") or {}
        lost = min(STRAND, f_(pr.get("wound")) % 1.0, f_(tray.get("clotsilk")) % 1.0)
        if lost > 0:
            pr["wound"] = f_(pr.get("wound")) - lost
            tray["clotsilk"] = round(f_(tray.get("clotsilk")) - lost, 6)
            dev["st"]["bob"] = round(f_(pr["wound"]) % 1.0, 3)

    def do_rinse(self, H, hive, dev, slot, arg, by, conn):
        """The draw stops for good (until a Wright), and the circuit runs clear into her: course() gives it back."""
        self._stop(H, dev)

    def do_withdraw(self, H, hive, dev, slot, arg, by, conn):
        self.place(dev, slot)["lines"] = False
        self._show(dev)

    def do_toggle(self, H, hive, dev, slot, arg, by, conn):
        """The seal lock's right answer (its effect is the jam)."""
        dev["st"]["seal"] = True
        self._halt(dev)
        return P.Done("The gland clenches and goes grey. Nothing drips.")

    def do_snarl(self, H, hive, dev, slot, arg, by, conn):
        """The thread thrown over the flyers: this bobbin gone, and what hung on the rack with it (the effect)."""
        st, pr = dev["st"], dev.setdefault("proc", {})
        pr["wound"] = float(int(f_(pr.get("wound"))))
        st["snarl"] = True
        self._halt(dev)
        st["rk"] = 0

    # ================================================================================================== her mind here
    def scores(self, c, d, cm, now):
        """The thread is slow and it is hers: the curious watch it; two rows of women face each other across the aisle."""
        st = c["st"] if isinstance(c["st"], dict) else {}
        near = [f for f in c["fel"] if f[1] < 6.0]
        turning = f_(st.get("sp"))
        out = {"watch": 0.27 + d["watch"] * 0.7 + 0.25 * turning + 0.25 * c["curious"] - 0.3 * c["F"],
               "struggle": d["resist"] + (0.1 if turning > 0 else -0.1) - 0.5 * c["plt"],
               "dizzy": 1.2 * d["weak"] - 0.35 + 0.6 * c["plt"] + 2.0 * max(0.0, c["loss"] - 0.05),
               "whisper": -1.0}
        if near:
            out["whisper"] = (0.35 + 0.35 * c["outgoing"] + 0.2 * c["kind"] + 0.3 * c["ties"][1] + 0.25 * c["know"][0]
                              - 0.4 * c["F"] - (0.4 if c["al_d"] < 5.0 else 0.0))
        return out

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        w, st = (H.hives.get(ah.get("hive")) or {}).get("name"), c["st"] if isinstance(c["st"], dict) else {}
        if f_(st.get("sp")) > 0.1:
            n.mind.approach("disgust", 0.25, 0.01, None, "a thread is being pulled out of my blood in front of my eyes", w, now)
        if not st.get("rest") and c["held_d"] > GH:
            n.mind.approach("discomfort", 0.35, 0.02, None, "my arms are held out and they have gone heavy", w, now)
        elif st.get("rest"):
            n.mind.approach("discomfort", 0.12, 0.02, None, "my arms are down at last, but the lines still pull", w, now)

    def body_text(self, n, now):
        plt = f_((n.d.get("med") or {}).get("plt"))
        if plt > 0.25:
            return "You are light-headed, and your feet feel a long way down."
        if plt > 0.1:
            return "Your arms are heavy and your fingertips tingle; the blood comes back colder than it left."
        return "The insides of your elbows sting, and a chill runs up your arms and stops at the shoulder."

    # ====================================================================================================== the table
    controls = P.Controls(
        head=[W.gauge("silk", "Bobbin", src="fn:silk", lo=0, hi=1, dec=2, needles=2,
                      tip="The bobbin being wound, and behind it how tight the thread draws.")],
        tabs={
            "held": [
                W.gauge("plt", "Platelets", src="pm:plt_count(med.plt)", lo=100, hi=400, dec=0, unit="x10^9/L",
                        marks=[(195, "the draw stops", 2)], bands=[(100, 195, 2), (195, 230, 1)],
                        tip="What closes a cut. It never takes them under the mark."),
                W.meter("circuit", "Circuit", src="fn:circuit_ml", scope="slot", lo=0, hi=200, dec=0, unit="ml",
                        tip="Her blood outside her, lent to the lines and the trough."),
                W.lamp("bleed", "Bleed watch", {"none": ("Nobody", 0), "closed": ("No open wound", 0), "open": ("Open wound: stopped", 2),
                                                "new": ("Just closed: waiting", 1),
                                                "low": ("Blood low: stopped", 2)}, src="fn:bleed", scope="slot"),
                W.lamp("arms", "Her arms", {"none": ("Nobody", 0), "raised": ("On the raised spars", 1), "rest": ("At rest", 0)},
                       src="fn:arms", scope="slot"),
                W.note("word", "What it does to her", src="fn:word", scope="slot"),
                W.section("elbows", "Inside her elbows", [
                    W.wave("pump", "Her grip, opening and closing", src="fn:pump", shape="beat", scope="slot"),
                    W.bones("limbs", "Both forearms", ["l_forearm", "r_forearm"], src="fn:limbs", scope="slot"),
                    W.bars("pull", "Pull on the lines", items=[("pace", "The draw", "fn:pace"), ("slk", "Her jerking", "fn:slk")],
                           scope="slot"),
                    W.face("face", "Her face", src="fn:face", scope="slot")]),
                W.curve("ahead", "Platelets, if nothing changes", src="fn:ahead", xlo=0, xhi=4, ylo=100, yhi=400, xunit="h",
                        marks=[(4, "her session ends", 0)], scope="slot"),
                W.readout("count", "Her count", rows=[("spun", "Spun from her", "fn:spun"), ("floor", "To the floor", "fn:floor_in")],
                          scope="slot"),
                W.dial("clamp"), W.seq("out")],
            "machine": [
                W.flow("mill", "From her arms to the rack", src="fn:mill",
                       nodes=[{"id": "arms", "label": "Her arms", "x": 0, "y": 0.5, "kind": "bone"},
                              {"id": "trough", "label": "Trough", "x": 0.33, "y": 0.5, "kind": "vessel"},
                              {"id": "gland", "label": "Gland", "x": 0.33, "y": 0.05, "kind": "gland"},
                              {"id": "spool", "label": "Spool", "x": 0.66, "y": 0.35, "kind": "bone"},
                              {"id": "rack", "label": "Rack", "x": 1.0, "y": 0.6, "kind": "bone"}],
                       edges=[{"id": "out", "a": "arms", "b": "trough", "res": "haem"}, {"id": "back", "a": "trough", "b": "arms", "res": "plasma"},
                              {"id": "broth", "a": "gland", "b": "trough", "res": "ichor"}, {"id": "strand", "a": "trough", "b": "spool", "res": "silk"},
                              {"id": "roll", "a": "spool", "b": "rack", "res": "silk"}]),
                W.readout("spindles", "Spindles", rows=[("turns", "Turning", "fn:turns"), ("wound", "Winding", "fn:wound_h"),
                                                        ("broth", "Ichor dripped", "fn:broth")]),
                W.spark("tension", "The thread's pull, the last minute", src="st.ten", n=60, every=1.0),
                W.note("strand", "The strand", src="fn:strand"),
                W.lamp("gland", "The gland", {"dripping": ("Dripping", 0), "waiting": ("Waiting", 0), "thin": ("Thin: short of ichor", 1), "dry": ("Dry: no ichor", 2),
                                              "sealed": ("Sealed", 3)}, src="fn:gland"),
                W.readout("bobbins", "Bobbins", rows=[("rk", "On the rack", "st.rk"), ("out", "Wound here", "dev.out")]),
                W.strip("pegs", "The rack's six pegs", n=6, src="fn:pegs"),
                W.tray("bobbin", "The rack", src="fn:rack")],
            "hive": [
                W.meter("bank", "Clot-silk in the stores", src="stock.clotsilk", lo=0, hi=22, dec=1),
                W.meter("ichor", "Ichor in the stores", src="stock.ichor", lo=0, hi=900, dec=0, unit="ml"),
                W.meter("bloom", "Bloom to regrow with", src="stock.bloom", lo=0, hi=6, dec=1),
                W.note("tied", "What it is wanted for", src="fn:tied")],
            "tamper": [
                W.strip("pulses", "The gland's pulses", n=3, labels=["left", "middle", "right"], src="fn:pulses",
                        tip="Three glyphs, one after another, then dark. The toggles stand in the same places."),
                W.lock("seal")]},
        dials=[Dial("clamp", "Draw clamp", unit="x", hive=1.0, lim=0.3, step=0.05, dir=-1,
                    tip="It draws slower; her time here does not grow. A Wright's round opens it again.")],
        verbs=[
            Verb("spars", "care", on="slot", label="Lower the spars", when=lambda c: "Her arms rest already." if c.v["rest"] else None),
            Verb("brake", "care", label="Brake the spindles", tab="machine",
                 when=lambda c: "The spindles are still." if c.v["braked"] else None),
            Verb("toggle", "sabotage", label="Throw the toggles", effect="jam", alarm=Alarm(found=0.05), arg=ArgSpec.order(3),
                 when=lambda c: "The gland is sealed already." if c.v["seal"] else None),
            Verb("snarl", "sabotage", label="Snarl the spool", effect="stock_spoil:clotsilk:tray", alarm=Alarm(found=0.03),
                 when=lambda c: None if (c.v["bob"] or 0.0) > 0.1 and not c.v["snarl"] else "Nothing on the spool."),
            Verb("rinse", "release", on="slot", label="Rinse and return",
                 when=lambda c: "The circuit is empty." if (c.v["circuit_ml"] or 0.0) <= 1.0 else
                 "It is running clear." if c.v["braked"] else None),
            Verb("withdraw", "release", on="slot", label="Withdraw the lines", hold=1.0,
                 when=lambda c: "Rinse the circuit first." if (c.v["circuit_ml"] or 0.0) > 1.0 else
                 None if c.v["lines"] else "The lines are out."),
            Verb("free", "release", on="slot", label="Release the spars", fx="free",
                 when=lambda c: "Withdraw the lines first." if c.v["lines"] else None),
            Verb("bobbin", "loot", label="Take the bobbins", effect="take:clot_silk:n", tab="machine",
                 when=lambda c: None if (c.v["rk"] or 0) >= 1 else "No bobbins.")],
        seqs=[Seq("out", "release", on="slot", label="Free her", steps=[
            Step("rinse", done=lambda v: (v["circuit_ml"] or 0.0) <= 1.0),
            Step("withdraw", done=lambda v: not v["lines"], ready=lambda v: (v["circuit_ml"] or 0.0) <= 1.0,
                 run=lambda v: (v["circuit_ml"] or 0.0) > 1.0 and bool(v["braked"]),
                 prog=lambda v: clamp(1.0 - (v["circuit_ml"] or 0.0) / CIRCUIT_ML), why="Rinse the circuit first."),
            Step("free", done=lambda v: v["occ"] is None, ready=lambda v: not v["lines"], why="Withdraw the lines first.")])],
        locks=[Lock("seal", "order", label="Seal the gland", verb="toggle", n=3, found=0.05, ok_text="The gland clenches shut.",
                    bad_text="The trough gels over and clears. Nothing reaches her.")],
        override="Spring the spars", overload=True, hive_verbs=("restart", "unjam", "retune", "rekey"),
        toll={"plt": "med.plt", "braked": "fn:idle", "power": "fn:feed"}, vit=("hr", "bp", "spo2", "pain", "stress", "energy", "con"),
        states={"sealed": ("Sealed", 3), "snarled": ("Snarled", 2), "spared": ("Sparing her", 1)},
        cos=[Cos("sheen", "color", "Thread sheen", "#f0b8a0"), Cos("gland", "range", "Gland glow", 0.5, lo=0, hi=1, step=0.05)],
        presets={"Hive": {"sheen": "#f0b8a0", "gland": 0.5}, "Rose gold": {"sheen": "#e8a890", "gland": 0.7}},
        logs={"bobbin": "A bobbin wound", "stop": "The draw stopped: {why}"},
        exposure=("plasma_ml",), procedure=("s.eff",))
