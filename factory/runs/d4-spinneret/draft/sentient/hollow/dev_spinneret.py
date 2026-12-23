"""The Clot Spinneret (docs/hollow-kinds/spinneret.md).  DRAFT of the first builder: never run against the framework; the
arithmetic of _step is checked by the script named in notes.md.

She stands with her back to a dark plate, her forearms along two spars.  A line in her left arm takes her blood to a
settling glass; its pale part runs along a glass gutter, where a gland's drops set it, and is spun into clot-silk; the
rest goes home into her right arm.  Forward the wheel takes, backward it gives back.

* The circuit.  CIRCUIT ml of her blood stand outside her while it runs; they are out of her from the first drop and come
  back on every way out but death (give_back), on every stop of the device's own, and after PAUSE_S of any pause: a
  stopped circuit would clot.  The wheel's spring drives that: it needs no power.
* The draw.  med.plt rises PLT_GH a game hour x the load (the clamp x the hive's rate for it) up to PLT_STOP.
* Its own stops (the row's `stops`): plt PLT_STOP, any open bleed, blood loss 0.1, consciousness 0.7.
* The silk is the stock the kind puts itself (work()): whole bobbins, 20 ml of ichor each (the row eats it).
* tick and bg share _step: linear pieces cut at their events, so one long step is the same as many short ones."""
from ..core import errors
from ..core.rng import clamp
from ..life.memory import GAME_HOUR
from . import cantor as CANTOR
from . import economy as ECO
from . import kindspec as KS
from . import logistics as LG
from . import panel as P
from .dev_basic import from_spec
from .dev_cradle import (OUT, OUT_BODY, BMAX0, REGEN, f_, med_of, sm_med, drift, blood_now, blood_mark, mirror, settle,
                         fresher, stamp, unseen, has_caste, fx, shown, tell, occupied)
from .devices import Kind, hive_hand, register

CIRCUIT = 200.0            # ml of her blood outside her while it runs
PRIME = 10.0               # ml a clock second: the circuit fills
RINSE_S = 15.0             # clock seconds: the whole circuit home
PAUSE_S = 20.0             # a pause this long, and the circuit goes home by itself
PLT_GH, PLT_STOP = 0.08, 0.35      # (panel_math's SPIN_PLT, SPIN_PLT_STOP: the panel projects with the same numbers)
LOSS_STOP, CONSC_STOP = 0.1, 0.7
REST_SILK = 0.95           # the spars lowered: the strand a little slacker
SLACK_SILK = 0.4           # what a woman who lets her arms go slack costs them (the row's mind.reads)
UNSEEN = {"restart": 3.0 * GAME_HOUR, "unjam": 2.0 * GAME_HOUR, "collect": 2.0 * GAME_HOUR}
OUT_NOPLT = {k: v for k, v in OUT.items() if k != "plt"}                 # (while it draws her platelets do not mend: the
OUT_BODY_NOPLT = {k: v for k, v in OUT_BODY.items() if k != "plt"}       #  panel projects a net PLT_GH)


def stop_why(med, loss, bleeding, consc):
    """The device's own stop, or None."""
    if f_(med.get("plt")) >= PLT_STOP - 1e-9:
        return "spun"
    if bleeding > 0.0:
        return "bleeding"
    if loss >= LOSS_STOP:
        return "blood low"
    if consc is not None and consc < CONSC_STOP:
        return "faint"
    return None


def rinse(p, secs):
    """The circuit runs home over secs; returns the ml given back."""
    back = min(f_(p.get("ml")), CIRCUIT / RINSE_S * max(0.0, secs))
    p["ml"] = f_(p.get("ml")) - back
    if p["ml"] < 1e-6:
        p["ml"] = 0.0
    return back


def step(p, med, load, why, dtc):
    """One stretch of dtc clock seconds at a constant load.  Returns (ml of blood out of her, negative when it comes
    home; the seconds it really drew).  Exact for any dtc: the stretch is cut where the circuit is full, where the stop
    is reached and where a pause has lasted PAUSE_S."""
    if why or load <= 0.0 or p.get("back"):
        t0 = f_(p.get("pause"))
        p["pause"] = t0 + dtc
        wait = 0.0 if (why or p.get("back")) else max(0.0, PAUSE_S - t0)
        return -rinse(p, dtc - wait), 0.0
    p["pause"] = 0.0
    room = max(0.0, PLT_STOP - f_(med.get("plt")))
    t = min(dtc, room / (PLT_GH * load) * GAME_HOUR)
    med["plt"] = min(PLT_STOP, f_(med.get("plt")) + PLT_GH * load * t / GAME_HOUR)
    add = min(CIRCUIT - f_(p.get("ml")), PRIME * t)
    p["ml"] = f_(p.get("ml")) + add
    return add - rinse(p, dtc - t), t


def share(hive, dev):
    """The hive's part of the rate, 0..1: its ichor x its power (not the yield's multiplier); 0 while nothing turns."""
    pr = dev.get("proc") or {}
    if not ECO.running(dev) or pr.get("stopped") or (dev.get("st") or {}).get("snarl"):
        return 0.0
    return clamp(ECO.rate(hive, dev) / max(0.6, f_(dev.get("mx"), 1.0)))


@register
@from_spec
class Spinneret(Kind):
    kind = "spinneret"

    def st0(self, dev):
        return {"sp": 0.0, "bob": 0.0, "drip": 0.0, "ten": 0.0, "seal": 0, "snarl": 0, "rk": 0, "rest": 0, "clue": 0}

    def place(self, dev, slot, nid=None):
        """Her circuit's record, dev["proc"]["s"][str(slot)]: {"who", "ml", "pause", "back", "run", "lines"}."""
        s = dev.setdefault("proc", {}).setdefault("s", {})
        p = s.setdefault(str(slot), {"who": None, "ml": 0.0, "pause": 0.0, "run": 0.0, "lines": 1})
        if nid is not None and p.get("who") != nid:
            p.update({"who": nid, "ml": 0.0, "pause": 0.0, "run": 0.0, "lines": 1, "back": 0, "slack": 0.0, "why": None})
        return p

    def load(self, hive, dev, slot, p):
        return share(hive, dev) * clamp(f_(P.dial(dev, "clamp", slot, self), 1.0)) * (1.0 if p.get("lines", 1) else 0.0)

    # ---- her body: one rule, in the world and out of it ---------------------------------------------------------------
    def _run(self, hive, dev, slot, p, med, loss, bleeding, consc, dtc, slack):
        why = stop_why(med, loss, bleeding, consc)
        ld = self.load(hive, dev, slot, p)
        out, secs = step(p, med, ld, why, dtc)
        p["run"] = ld * secs / dtc if dtc > 0 else 0.0
        p["slack"] = slack
        p["why"] = why
        return out, secs, why

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        if not n.alive or not n.d.get("ahold"):
            return []
        med = med_of(n)
        if fresher(H, n, med):
            settle(H, n, now, now - f_(ah.get("last", now), now))
        p, b = self.place(dev, slot, n.id), n.body
        dtc = max(0.0, f_(dtc))
        slack = KS.will(ah, "slack", 0.1)                       # (the one reading of her will: _silk applies it)
        was = f_(p.get("ml"))
        out, secs, why = self._run(hive, dev, slot, p, med, b.blood_loss, f_(getattr(b, "bleeding", 0.0)), b.consciousness, dtc, slack)
        b.blood = min(b.blood_max, b.blood - out)
        if secs > 0:
            med["draw_t"] = round(now, 1)                       # (audit D6: one draw a game day)
        drift(med, dtc / GAME_HOUR, OUT_BODY_NOPLT if secs > 0 else OUT_BODY)
        evs = []
        if was > 1.0 and out < 0 and not p.get("told"):
            p["told"] = 1
            evs.append("unwind")
        elif out > 0:
            p["told"] = 0
        if (dev.get("proc") or {}).pop("bob_ev", None):
            evs.append("bobbin")
        mirror(n, med, now)
        self._show(dev, slot, p)
        tell(H, dev, {"sp": 0.1, "ten": 0.1, "drip": 0.1})
        return evs

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med = sm_med(sm)
        p = self.place(dev, slot, nid)
        dtc = max(0.0, f_(dtc))
        bmax = max(1000.0, f_(med.get("bmax"), BMAX0))
        loss = blood_now(med, now - dtc)
        loss = 0.0 if loss is None else loss
        out, secs, why = self._run(hive, dev, slot, p, med, loss, 0.0, None, dtc, 0.1)
        blood_mark(med, max(0.0, loss + out / bmax - REGEN * dtc / GAME_HOUR), now)
        if secs > 0:
            med["draw_t"] = round(now, 1)
        drift(med, dtc / GAME_HOUR, OUT_NOPLT if secs > 0 else OUT)
        stamp(med, now)
        self._show(dev, slot, p)

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """The vital floor eased her: nothing drawn, the circuit goes home, everything mends."""
        p, b = self.place(dev, slot, n.id), n.body
        p["back"] = 1
        out, _ = step(p, med_of(n), 0.0, "eased", max(0.0, f_(dtc)))
        b.blood = min(b.blood_max, b.blood - out)
        p["run"] = 0.0
        if f_(p.get("ml")) <= 0.0:
            p["back"] = 0
        drift(med_of(n), max(0.0, f_(dtc)) / GAME_HOUR, OUT_BODY)
        mirror(n, med_of(n), now)
        self._show(dev, slot, p)
        return []

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        settle(H, n, now, dtc, regen=True)

    def give_back(self, H, hive, dev, slot, nid, n):
        p = ((dev.get("proc") or {}).get("s") or {}).get(str(slot)) or {}
        ml = f_(p.get("ml"))
        p["ml"] = 0.0
        if ml <= 0:
            return 0.0
        if n is not None:
            n.body.blood = min(n.body.blood_max, n.body.blood + ml)
            return ml
        sm = H.s.npcs.index.get(nid)
        if isinstance(sm, dict):
            med = sm_med(sm)
            now = H.s.clock if hasattr(H.s, "clock") else f_(med.get("bl_t"))        # [A] the clock's right name here
            loss = blood_now(med, now)
            if loss is not None:
                blood_mark(med, max(0.0, loss - ml / max(1000.0, f_(med.get("bmax"), BMAX0))), now)
                stamp(med, now)
        return ml

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        CANTOR.note(hive, nid, "best", kind=self.kind, now=now)

    # ---- the device: once a turn --------------------------------------------------------------------------------------
    def eco_units(self, hive, dev, res, occ_list):
        """Its working units: the load she really ran at last step (0: paused, rinsing, stopped, nobody in it)."""
        p = ((dev.get("proc") or {}).get("s") or {}).get("0") or {}
        if not occ_list or share(hive, dev) <= 0:
            return 0.0
        u = clamp(f_(p.get("run")) / max(1e-6, share(hive, dev)))        # (ECO.rate multiplies the hive's share in again)
        return u * self._silk(dev, p) if res == "clotsilk" else u

    def _silk(self, dev, p):
        return (1.0 - SLACK_SILK * clamp(f_(p.get("slack")))) * (REST_SILK if (dev.get("st") or {}).get("rest") else 1.0)

    def work(self, H, hive, dev, dtc, now):
        st, pr = dev.setdefault("st", {}), dev.setdefault("proc", {})
        occ = occupied(dev)
        if occ:
            pr["bob"] = f_(pr.get("bob")) + ECO.made(H, hive, dev, "clotsilk", dtc / GAME_HOUR, occ=[o for _, o in occ])
            while pr["bob"] >= 1.0:
                pr["bob"] -= 1.0
                LG.put(hive, "clotsilk", 1.0, dev)
                pr["bob_ev"] = 1
                fx(H, {"t": "hollow_bobbin", "pos": list(dev["a"])}, dev["a"])        # [A] fx's message shape
        else:
            st.update({"sp": 0.0, "drip": 0.0, "ten": 0.0, "rest": 0})
        self._unseen(H, hive, dev, now, dtc)
        st["bob"] = round(f_(pr.get("bob")), 3)
        st["rk"] = min(6, int(f_((dev.get("tray") or {}).get("clotsilk")) + 1e-6))
        return shown(dev, self.steps())

    def steps(self):
        return KS.spec(self.kind)["st"]

    def _show(self, dev, slot, p):
        st, r = dev.setdefault("st", {}), f_(p.get("run"))
        home = f_(p.get("ml")) > 0.0 and r <= 0.0 and (p.get("why") or p.get("back") or f_(p.get("pause")) > PAUSE_S)
        st["sp"] = -0.6 if home else round(r, 2)                # (backward it gives back)
        st["drip"] = 0.0 if st.get("seal") else round(r, 2)
        st["ten"] = round(r * self._silk(dev, p), 2)

    def _unseen(self, H, hive, dev, now, dtc):
        """Nobody near: a Wright's hand comes round to a stopped, snarled or sealed machine (the chores' fallback)."""
        pr, st = dev["proc"], dev["st"]
        if not (pr.get("stopped") or st.get("snarl") or dev.get("jam")) or dev.get("broken"):
            pr.pop("halt_t", None)
            return
        t0 = pr.setdefault("halt_t", round(now - dtc, 1))
        job = "unjam" if dev.get("jam") else "restart"
        if now - t0 >= UNSEEN[job] and unseen(H, dev) and has_caste(H, hive, "wright"):
            getattr(self, job)(H, hive, dev, "hive", push=False)

    # ---- the hive's hand (chores) ---------------------------------------------------------------------------------------
    def restart(self, H, hive, dev, by=None, push=True):
        """Started again, the spool rethreaded (never the player's hand, never a broken or a sealed one)."""
        try:
            pr, st = dev.setdefault("proc", {}), dev.setdefault("st", {})
            if not hive_hand(H, hive, by) or dev.get("broken") or dev.get("jam") or not (pr.get("stopped") or st.get("snarl")):
                return False
            pr.pop("stopped", None)
            pr.pop("halt_t", None)
            st["snarl"] = 0
            for p in (pr.get("s") or {}).values():
                p["back"] = 0
                p["pause"] = 0.0
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("a Hollow device: restarting the spinneret", who=(dev or {}).get("id"))
            return False

    def unjam(self, H, hive, dev, by=None, push=True):
        """The sealed gland regrown (the chore's needs: bloom 1).  The unseen fallback pays it here."""
        try:
            if not hive_hand(H, hive, by) or dev.get("broken") or not dev.get("jam"):
                return False
            if by == "hive" and ECO.draw(hive, "bloom", 1.0, False) < 1.0:          # [A] ECO.draw's return; give back a part draw
                return False
            ECO.resume(dev, by, hive=hive)
            dev["st"]["seal"] = 0
            (dev.get("proc") or {}).pop("halt_t", None)
            P.rekey(H, hive, dev, "seal")                       # (a new order: the old clue is worthless)
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("a Hollow device: regrowing the spinneret's gland", who=(dev or {}).get("id"))
            return False

    def collect(self, H, hive, dev, by=None):
        goods = LG.collect(hive, dev)
        if goods:
            LG.gullet_put(hive, int(dev.get("deck", 2)), goods)
        return bool(goods)

    # ---- the player's hand (panel.Controls, below) ----------------------------------------------------------------------
    def do_spars(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["rest"] = 1

    def do_brake(self, H, hive, dev, slot, arg, by, conn):
        pr = dev.setdefault("proc", {})
        pr["stopped"] = True
        pr["bob"] = max(0.0, f_(pr.get("bob")) - 0.05)         # (the strand in the gutter gels: wasted)

    def do_rinse(self, H, hive, dev, slot, arg, by, conn):
        self.place(dev, slot)["back"] = 1

    def do_withdraw(self, H, hive, dev, slot, arg, by, conn):
        p = self.place(dev, slot)
        if f_(p.get("ml")) > 1.0:
            return "Rinse the circuit first."
        p["lines"] = 0

    def do_snarl(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["snarl"] = 1
        dev.setdefault("proc", {})["bob"] = 0.0

    def do_seal(self, H, hive, dev, slot, arg, by, conn):      # [A] how a lock's ok reaches the kind: read panel.py's lock code
        dev["st"]["seal"] = 1

    # ---- what the panel and her mind read --------------------------------------------------------------------------------
    def vals(self, H, hive, dev, slot, n, sm):
        p = ((dev.get("proc") or {}).get("s") or {}).get(str(slot)) or {}
        pr = dev.get("proc") or {}
        return {"circuit_ml": round(f_(p.get("ml")), 1), "run": f_(p.get("run")), "braked": 1 if share(hive, dev) <= 0 else 0,
                "lines": int(p.get("lines", 1)), "stopped": bool(pr.get("stopped")), "why": p.get("why") or ""}

    def mind_scores(self, c, d, cm, now):
        """One appetite a mode, from her state (c), her drives (d) and what the machine does."""
        whirr = clamp(f_(c.get("whirr")))                       # (the cover for low voices: only while the spindles run)
        return {"endure": 0.35 + 0.5 * f_(d.get("endure")) + 0.1 * f_(c.get("tired")),
                "whisper": (0.25 + 0.5 * f_(c.get("hope")) + 0.4 * f_(c.get("outgoing"))) * whirr if c.get("fel") else 0.0,
                "struggle": 0.9 * f_(d.get("resist")) * (1.0 - 0.6 * f_(c.get("loss")) / LOSS_STOP),
                "watch": 0.2 + 0.35 * f_(c.get("curious")) + 0.25 * f_(c.get("calm")) + 0.2 * clamp(f_(c.get("held_h"))),
                "dizzy": 1.4 * clamp((f_(c.get("loss")) - 0.055) / 0.03),
                "despair": 0.6 * f_(d.get("despair")) + 0.2 * clamp(f_(c.get("plt")) / PLT_STOP)}
