"""DRAFT, never run (first builder, Dec 23).  The Fever Thorn, Iraeth-Nai "the kindling tree" (docs/hollow-kinds/thorn.md).

A black tree lights a small watched fire in her blood and lives on the light.  Units come home with a town's dust on
them; a Wright grinds it into the tree's glass thorns; a prick through each sleeve, a mild fever of six hours that the
leaves and a gall of sap keep under 38.5 C; five days later her blood knows the town's sicknesses, and on that day the
root-press draws her plasma through the fronds in the trunk, keeps what it learned, and gives her back the rest.

Two visits (`visit`), told apart by her own dose record med.dose {n, t, ts, peak, press, bar}:
  dose   6 game hours.  T(h) = BASE + RISE * q * shape(h) less what the fan and the gall take off: one closed form
         (`fever_at`), read by tick, bg, catch_up, exposure and the panel, so a watched and an unwatched woman burn alike.
  press  3 game hours on her peak day (+-12 h).  med.plasma +0.04 a game hour, the serum 3 x her titre over the visit.
Air alone fans her: no water is drawn, nothing here is ever wet.
"""
import math

from ..core.rng import clamp, hash64
from ..life.memory import GAME_HOUR
from . import economy as ECO
from . import logistics as LG
from . import panel as P
from . import panel_math as PM
from . import devices as DV
from .devices import Kind, hive_hand, register
from .dev_basic import from_spec
from .dev_cradle import blood_now, f_, fx, med_of, near_player, shown, sm_med, every
from .kspec.thorn import ROW

GH = GAME_HOUR
WATCH_H, PRESS_H = 6.0, 3.0                      # the two visits
BASE, RISE = 36.9, 1.4                           # C: her own, and what the dose adds at its height (never past CEIL)
CEIL, FAN_AT, GALL_AT = 38.5, 38.0, 38.3         # the leaves fan by themselves, the gall gives by itself
ONSET, HIGH, BREAK_H = 0.3, 3.0, 4.2             # game hours: it starts, it stands high, it breaks (gone by WATCH_H)
FAN_C, GALL_C, EASE_H = 0.5, 1.0, 0.25           # C taken off, and how long that takes to come
GALL_CD = 2.0 * GH                               # a spent gall fills again
COURSE_GAP_H, COURSE_MAX = 72.0, 3
PEAK_H = (120.0, 72.0)                           # after a first dose, after a booster (panel_math.thorn_titre)
PEAK_SPAN_H = 12.0
PLASMA_H = ROW["med"]["plasma"]["in"]            # a game hour of pressing at full flow
CHARGES = 4                                      # doses to a unit of town-dust
SERUM_K = 3.0                                    # doses of serum a press, times her titre
REACT_P = 0.02                                   # a dose that turns
RET_S = 15.0                                     # clock s: the column runs back into her
LINE_ML = 90.0                                   # ml of plasma standing in the line and the column while it presses


def smooth(a, b, x):
    u = clamp((x - a) / (b - a))
    return u * u * (3.0 - 2.0 * u)


def shape(h):
    """The fever's course over the watch, 0..1 (h: game hours since the prick)."""
    return smooth(ONSET, HIGH, h) * (1.0 - smooth(BREAK_H, WATCH_H, h))


def fever_at(s, now):
    """THE fever: her core temperature, C, from the session's own record `s` {t0, q, fan_t, gall_t}; no dose: her own."""
    if not s or s.get("t0") is None or s.get("off"):
        return BASE
    h = (now - f_(s["t0"])) / GH
    up = RISE * f_(s.get("q"), 1.0) * shape(h)
    if s.get("fan_t") is not None:
        up -= FAN_C * smooth(0.0, EASE_H, (now - f_(s["fan_t"])) / GH)
    if s.get("gall_t") is not None:
        up -= GALL_C * smooth(0.0, EASE_H, (now - f_(s["gall_t"])) / GH)
    return min(CEIL, BASE + max(0.0, up))


def dose_of(med):
    d = med.get("dose")
    return d if isinstance(d, dict) else {}


def dose_h(med, now):
    t = dose_of(med).get("t")
    return 1e9 if t is None else (now - f_(t)) / GH


def visit(med, now):
    """"press", "dose" or None: what the tree has to do with her today."""
    d = dose_of(med)
    if d.get("bar"):
        return None
    if d.get("t") is not None and not d.get("press") and abs(now - f_(d.get("peak"))) <= PEAK_SPAN_H * GH:
        return "press"
    if int(d.get("n") or 0) < COURSE_MAX and dose_h(med, now) >= COURSE_GAP_H:
        return "dose"
    return None


def titre_now(med, now):
    """Her titre from her doses' clock times (panel_math.thorn_titre: the panel's curve is the same function)."""
    ts = dose_of(med).get("ts") or ()
    return round(PM.thorn_titre(list(ts), now), 4) if ts else f_(med.get("titre"))


@register
@from_spec
class Thorn(Kind):
    kind = "thorn"

    # ---- records --------------------------------------------------------------------------------------------------
    def st0(self, dev):
        dev.setdefault("proc", {}).setdefault("charge", CHARGES)
        return {"tmp": 0.0, "fan": 0.0, "dose": 0, "press": False, "fr": 0.0, "vi": 0, "bind": False, "gall": 1.0, "clue": 0}

    def sess(self, dev):
        """The visit's own record: dev["proc"]["v"] {who, kind, t0, q, fan_t, gall_t, ml, q_serum, off}."""
        return (dev.setdefault("proc", {})).get("v") or {}

    def _begin(self, H, hive, dev, nid, med, now):
        pr = dev.setdefault("proc", {})
        kind = visit(med, now)
        if kind == "dose" and (int(pr.get("charge") or 0) < 1 or dev["st"].get("bind")):
            kind = None                                     # (empty or bound thorns: nothing to give her)
        pr["v"] = {"who": nid, "kind": kind, "in": round(now, 1), "ml": 0.0, "h": 0.0}
        return pr["v"]

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        self._begin(H, hive, dev, n.id, med_of(n), now)
        ah["tv"] = self.sess(dev).get("kind")
        super().on_enter(H, hive, dev, slot, n, ah, now)

    def session_s(self, H, hive, dev, slot, med):
        """Clock seconds: the watch, the press, or a moment when there is nothing to do with her."""
        k = visit(med or {}, H.now())
        return {"dose": WATCH_H, "press": PRESS_H}.get(k, 0.2) * GH

    # ---- the dose -------------------------------------------------------------------------------------------------
    def prick(self, H, hive, dev, slot, nid, med, flinch, now):
        """Both thorns through the sleeves.  An arm drawn away loses part of the dose (will flag `flinch`)."""
        pr, s = dev["proc"], self.sess(dev)
        q = 1.0 - 0.5 * clamp(f_(flinch))
        d = dict(dose_of(med))
        d["ts"] = [round(t, 1) for t in (d.get("ts") or [])][-2:] + [round(now, 1)]
        d["n"] = int(d.get("n") or 0) + 1
        d["t"], d["press"] = round(now, 1), False
        d["peak"] = round(now + PEAK_H[0 if d["n"] == 1 else 1] * GH, 1)
        s.update({"t0": round(now, 1), "q": round(q, 3)})
        pr["charge"] = max(0, int(pr.get("charge") or 0) - 1)
        dev["st"]["dose"] = int(dev["st"].get("dose") or 0) + 1
        if hash64("thorn", nid, d["n"], int(now)) % 10000 < REACT_P * 10000:
            s["react"] = round(now + 0.4 * GH, 1)           # (it shows within half an hour)
        med["dose"] = d
        DV.log(dev, "dose", "dim", name=self._name(H, nid))

    def _name(self, H, nid):
        return str((H.s.npcs.index.get(nid) or {}).get("name") or "her").split(" ")[0]

    def _react(self, H, hive, dev, slot, nid, med, now):
        s = self.sess(dev)
        s["off"], s["react"] = True, None
        d = dict(dose_of(med))
        d["bar"] = True
        med["dose"] = d
        DV.log(dev, "reaction", "hot", name=self._name(H, nid))
        DV.lower_end(H, nid, now + 0.5 * GH)

    # ---- one rule for a watched and an unwatched woman -----------------------------------------------------------
    def _step(self, H, hive, dev, slot, nid, med, flinch, dtc, now):
        """The visit moved on by dtc clock seconds.  Returns the event words."""
        out, s = [], self.sess(dev)
        if s.get("who") != nid:
            s = self._begin(H, hive, dev, nid, med, now - dtc)
        if s.get("kind") == "dose":
            if s.get("t0") is None and not s.get("off") and now - f_(s["in"]) >= 12.0:       # (the boughs' way down)
                self.prick(H, hive, dev, slot, nid, med, flinch, f_(s["in"]) + 12.0)
                out.append("dose")
            if s.get("react") and now >= s["react"]:
                self._react(H, hive, dev, slot, nid, med, now)
                out.append("reaction")
            t = fever_at(s, now)
            if t >= FAN_AT and s.get("fan_t") is None:
                s["fan_t"] = round(now, 1)
                out.append("fever")
            if t >= GALL_AT and s.get("gall_t") is None and self.gall_full(dev, now):
                self._give_gall(dev, s, now)
        elif s.get("kind") == "press":
            r = self.press_rate(hive, dev)
            h = min(dtc / GH, max(0.0, PRESS_H - f_(s.get("h"))))
            if r > 0 and h > 0:
                if not s.get("h"):
                    out.append("press")
                    med["draw_t"] = round(now, 1)
                s["h"] = f_(s.get("h")) + h
                med["plasma"] = min(ROW["med"]["plasma"]["cap"], f_(med.get("plasma")) + PLASMA_H * r * h)
                s["ml"] = LINE_ML * min(1.0, f_(s["h"]) / 0.2)
                dev["proc"].setdefault("yield", {})["serum"] = f_((dev["proc"].get("yield") or {}).get("serum")) \
                    + SERUM_K * titre_now(med, now) * r * h / PRESS_H
            if f_(s.get("h")) >= PRESS_H - 1e-6 and not s.get("done"):
                self._pressed(H, hive, dev, nid, med, now)
        return out

    def press_rate(self, hive, dev):
        if not ECO.running(dev) or dev["proc"].get("ret_t") is not None:
            return 0.0
        return P.dial(dev, "flow", None) * min(1.0, ECO.rate(hive, dev))

    def _pressed(self, H, hive, dev, nid, med, now):
        s, pr = self.sess(dev), dev["proc"]
        s["done"], s["ml"] = True, 0.0
        d = dict(dose_of(med))
        d["press"] = True
        med["dose"] = d
        pr["ready"] = f_(pr.get("ready")) + f_((pr.get("yield") or {}).get("serum"))
        (pr.setdefault("yield", {}))["serum"] = 0.0
        DV.log(dev, "press", "good", n=round(pr["ready"], 1))

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        ev = self._step(H, hive, dev, slot, n.id, med_of(n), ah.get("flinch"), dtc, now)
        b = n.body
        s = self.sess(dev)
        if s.get("kind") == "dose" and s.get("t0") is not None:
            t0, t = f_(getattr(b, "temp", 37.0)), fever_at(s, now)
            b.temp = max(35.9, min(CEIL, t if t < t0 or t - t0 < 0.3 else t0 + 0.3))
            if shape((now - s["t0"]) / GH) < 0.35 and now - s["t0"] > BREAK_H * GH and not s.get("broke"):
                s["broke"] = True
                ev.append("breaking")
        return ev

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        self._step(H, hive, dev, slot, nid, sm_med(sm), ROW["mind"]["bg"]["flinch"], dtc, now)

    def catch_up(self, H, hive, dev, slot, n, ah, now, *a):
        super().catch_up(H, hive, dev, slot, n, ah, now, *a)
        if n.body is not None:
            n.body.temp = min(CEIL, max(35.9, fever_at(self.sess(dev), now)))

    # ---- the ways out ---------------------------------------------------------------------------------------------
    def give_back(self, H, hive, dev, slot, nid, n):
        """The column back into her and the fire out: on every way out but death.  Her body is the hall's in an hour
        (Body.tick, 2 C a game hour); nothing of the fever outlives the tree's hold."""
        s, pr = self.sess(dev), dev.setdefault("proc", {})
        ml = f_(s.get("ml"))
        s["ml"], s["off"] = 0.0, True
        pr["ret_t"] = None
        if n is not None and n.body is not None:
            n.body.temp = min(f_(n.body.temp), CEIL)
        return ml

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        dev.setdefault("proc", {})["v"] = None
        (dev["proc"].setdefault("yield", {}))["serum"] = 0.0
        super().on_free(H, hive, dev, slot, nid, n, by, how)

    def emergency(self, H, hive, dev, slot):
        nid = dev["occ"][slot]
        self.give_back(H, hive, dev, slot, nid, H.s.npcs.active.get(nid))

    # ---- the machine ----------------------------------------------------------------------------------------------
    def eco_units(self, hive, dev, res, occ):
        """Occupied slots' worth of work: the fever's warmth only.  Serum is eluted, dust is the refill's."""
        if res == "heat" and occ and ECO.running(dev):
            return clamp((f_(dev["st"].get("tmp"))) / 0.7)
        return 0.0

    def work(self, H, hive, dev, dtc, now):
        st, pr, s = dev.setdefault("st", {}), dev.setdefault("proc", {}), self.sess(dev)
        pr.setdefault("charge", CHARGES)
        if pr.get("gall_used") is not None:
            st["gall"] = round(clamp((now - f_(pr["gall_used"])) / GALL_CD), 2)
        if pr.get("ret_t") is not None and now - f_(pr["ret_t"]) >= RET_S:
            s["ml"], pr["ret_t"], pr["ret_done"] = 0.0, None, True
        t = fever_at(s, now) if s.get("kind") == "dose" and any(dev["occ"]) else BASE
        st["tmp"] = round(clamp((t - 37.0) / 1.5), 2)
        st["fan"] = round(0.0 if s.get("fan_t") is None or not any(dev["occ"]) else smooth(0.0, EASE_H, (now - s["fan_t"]) / GH), 2)
        st["press"] = bool(s.get("kind") == "press" and f_(s.get("h")) > 0 and not s.get("done"))
        st["fr"] = round(clamp(f_(s.get("h")) / PRESS_H) if s.get("kind") == "press" else clamp(f_(pr.get("ready")) / SERUM_K), 2)
        st["vi"] = min(6, int(f_((dev.get("tray") or {}).get("serum"))))
        self._titres(H, hive, now)
        return shown(dev, ROW["st"])

    def _titres(self, H, hive, now):
        """What her blood has learned goes on without the tree: the titre of the hive's dosed women, from their dose
        times, once a game hour (in the world her record's med, out of it the index mirror; no record read or written)."""
        eco = hive.setdefault("eco", {}).setdefault("thorn", {})
        if now - f_(eco.get("t"), -1e9) < GH:
            return
        eco["t"] = round(now, 1)
        act, idx = H.s.npcs.active, H.s.npcs.index
        for nid in list(hive.get("captives") or ()):
            sm = idx.get(nid)
            n = act.get(nid)
            med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
            if dose_of(med).get("ts"):
                med["titre"] = titre_now(med, now)

    # ---- the hive's hands -----------------------------------------------------------------------------------------
    def refill(self, H, hive, dev, by=None, **kw):
        """A Wright grinds a unit of town-dust into the thorns (chores.do takes the dust once this says True)."""
        if not hive_hand(H, hive, by):
            return False
        dev.setdefault("proc", {})["charge"] = CHARGES
        return True

    def elute(self, H, hive, dev, by=None, **kw):
        """The fronds washed down into black vials."""
        pr = dev.setdefault("proc", {})
        if not hive_hand(H, hive, by) or f_(pr.get("ready")) <= 0:
            return False
        LG.put(hive, "serum", f_(pr["ready"]), dev)
        pr["ready"] = 0.0
        return True

    def restart(self, H, hive, dev, by=None, push=True):
        if not hive_hand(H, hive, by) or dev.get("broken"):
            return False
        pr = dev.setdefault("proc", {})
        pr["latched"] = pr["pinned"] = False
        dev["st"]["bind"] = False
        ECO.resume(dev, by, hive=hive)
        if push:
            H.devices.touch(dev, now=True)
        return True

    # ---- the player's hands (every one of them can only make it less) --------------------------------------------
    def gall_full(self, dev, now):
        t = (dev.get("proc") or {}).get("gall_used")
        return t is None or now - f_(t) >= GALL_CD

    def _give_gall(self, dev, s, now):
        s["gall_t"] = round(now, 1)
        dev["proc"]["gall_used"] = round(now, 1)
        dev["st"]["gall"] = 0.0

    def do_fan(self, H, hive, dev, slot, arg, by, conn):
        s = self.sess(dev)
        if s.get("fan_t") is not None:
            return "The canopy fans."
        s["fan_t"] = round(H.now(), 1)
        return "The leaves open and beat. The air on her face is dry and cool."

    def do_gall(self, H, hive, dev, slot, arg, by, conn):
        s, now = self.sess(dev), H.now()
        if fever_at(s, now) <= 37.2:
            return "She is not feverish."
        self._give_gall(dev, s, now)
        return "The gall goes slack. Her fists open."

    def do_skip(self, H, hive, dev, slot, arg, by, conn):
        nid = dev["occ"][slot]
        s = self.sess(dev)
        if s.get("kind") != "dose" or s.get("t0") is not None:
            return "No dose is due."
        s["kind"] = None
        DV.lower_end(H, nid, H.now())
        return "The branches hook themselves high again. Her course waits."

    def do_ret(self, H, hive, dev, slot, arg, by, conn):
        if f_(self.sess(dev).get("ml")) <= 1.0:
            return "Nothing to return."
        dev["proc"]["ret_t"] = round(H.now(), 1)
        return "The column sinks, and runs home into her arm."

    def do_withdraw(self, H, hive, dev, slot, arg, by, conn):
        s = self.sess(dev)
        if f_(s.get("ml")) > 1.0:
            return "Return the plasma first."
        s["kind"] = "out"
        return "The line comes away. A bead of light runs up it and goes out."
    # OPEN: latch, pin, glyph, drain, flood, vials through ECO.sabotage/take_loot; vals(); exposure(); scores(); body_text();
    # controls = P.Controls(...) (CONTROLS 4.2.3; constructors in notes.md / devkit/demo/panel/dev_demo.py).

    # ---- the panel (CONTROLS 4.2.3) -------------------------------------------------------------------------------
    def vals(self, H, hive, dev, slot, n, sm):
        """Everything the panel shows of a visit: the same keys in the world and out of it, and with nobody in it."""
        now, s, pr = H.now(), self.sess(dev), dev.get("proc") or {}
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        d = dose_of(med)
        t = f_(getattr(n.body, "temp", 0.0)) if n is not None and n.body is not None else fever_at(s, now)
        due = s.get("kind") == "dose" and s.get("t0") is None
        return {"temp": round(t, 2), "visit": s.get("kind") or "none", "dose_due": 1 if due else 0,
                "pressing": 1 if dev["st"].get("press") else 0, "ml": round(f_(s.get("ml")), 1),
                "vol": round(PLASMA_H * PRESS_H / 0.12 * clamp(f_(s.get("h")) / PRESS_H), 2),
                "fanned": 1 if s.get("fan_t") is not None else 0, "gall": 1 if self.gall_full(dev, now) else 0,
                "charge": int(pr.get("charge", CHARGES)), "ready": round(f_(pr.get("ready")), 1),
                "n": int(d.get("n") or 0), "bar": 1 if d.get("bar") else 0, "titre": titre_now(med, now),
                "heat_w": round(120.0 * clamp(f_(dev["st"].get("tmp")) / 0.7)),
                "course": self.course(d, now)}

    def course(self, d, now):
        if d.get("bar"):
            return "barred: her blood turned on it"
        n = int(d.get("n") or 0)
        if not n:
            return "no dose yet"
        left = (f_(d.get("peak")) - now) / DV.DAY if hasattr(DV, "DAY") else (f_(d.get("peak")) - now) / 1200.0
        return "dose %d of %d, %s" % (n, COURSE_MAX, "pressed" if d.get("press") else "peak in %.1f days" % left if left > 0.5 else
                                      "at her peak" if left > -0.5 else "past her peak")

    def exposure(self, H, hive, dev, slot, n, sm):
        """What the tree will still take of her in the next game hour (or to her visit's end): the closed forms again."""
        now, s = H.now(), self.sess(dev)
        h = P.horizon_s(H, hive, dev, slot, self, n, sm) / GH
        if s.get("kind") == "dose":
            if s.get("t0") is None:
                peak = RISE                                      # (not pricked yet: all of it ahead)
            else:
                peak = max(fever_at(s, now + k * h * GH / 8.0) for k in range(9)) - BASE
            return {"fever": round(peak * h, 4), "dose": 1.0 if s.get("t0") is None else 0.0, "held_s": h * GH}
        if s.get("kind") == "press" and not s.get("done"):
            r = self.press_rate(hive, dev)
            return {"plasma_ml": round(r * min(h, max(0.0, PRESS_H - f_(s.get("h")))) * 80.0, 3), "held_s": h * GH}
        return {"held_s": h * GH}

    def exit_t(self, H, hive, dev, slot, n, sm):
        s = self.sess(dev)
        if s.get("kind") in (None, "out"):
            return H.now()
        if s.get("done"):
            return H.now()
        return None

    # ---- her mind (captive_mind: the row's hooks) ----------------------------------------------------------------
    def scores(self, c, d, cm, now):
        """The heights of the row's modes.  The fever outranks everything a frightened head can do: at its height she
        is at home, or the home is here."""
        f = clamp(c.fever / 1.1)
        return {"endure": d.endure * (1.0 - 0.6 * f), "fever": 1.5 * smooth(0.35, 0.8, f) * (1.0 - 0.4 * c.will),
                "plead": d.plead * (1.0 - 0.7 * f), "watch": (d.watch + 0.2 * c.curious) * (1.0 - 0.8 * f),
                "struggle": d.resist * (1.0 - 0.8 * f) * (1.15 if f_(c.st.get("dose_due")) else 1.0),
                "despair": d.despair * (1.0 - 0.6 * f) + 0.12 * clamp(c.titre)}

    def body_text(self, n, now):
        t = f_(getattr(n.body, "temp", 37.0))
        if t >= 38.0:
            return "burning, and half somewhere else"
        if t >= 37.4:
            return "a fever coming up behind the eyes, both upper arms sore"
        return "both upper arms sore under the sleeves"

    def snap(self, H, dev, slot, n, ah):
        """hold.tmp 0..1 for her pose: 37.0 .. 38.5 C (pose_thorn.js)."""
        return {"tmp": round(clamp((f_(getattr(n.body, "temp", 37.0)) - 37.0) / 1.5), 2)}


_occ = lambda c: bool(c.nid)                                     # noqa: E731
Wd = P.Wd
Thorn.controls = P.Controls(
    tabs={
        "held": [Wd.gauge("temp", "Fever", "fn:temp", 36.0, 40.0, "C", 1, marks=((38.0, "leaves", 1),), bands=((38.5, 40.0, 3),)),
                 Wd.curve("titre", "Her titre", "pm:titre_curve(med.dose.ts, now)", 0, 12, 0, 1, "days", ""),
                 Wd.readout("course", "Her course", [("course", "Course", "fn:course"), ("titre", "Titre now", "fn:titre")]),
                 Wd.meter("press", "Plasma drawn", "fn:vol", 0.0, 1.5, "volumes", 2), Wd.seq("out")],
        "machine": [Wd.meter("fr", "The fronds", "st.fr", 0.0, 1.0, "", 2, words=("grey", "ash", "straw", "gold")),
                    Wd.meter("serum", "Serum in the bank", "stock.serum", 0, 24, "doses", 0),
                    Wd.readout("antigen", "Thorns", [("charge", "Doses left in the thorns", "fn:charge"), ("ready", "Doses to elute", "fn:ready")]),
                    Wd.lamp("react", "Reaction", {0: ("quiet", 0), 1: ("she is barred", 3)}, "fn:bar"), Wd.dial("flow")],
        "hive": [Wd.meter("heat", "Fever heat", "fn:heat_w", 0, 120, "W", 0), Wd.meter("deck", "Deck heat", "line.heat", 0, 1, "", 2)],
        "tamper": [Wd.seq("bind"), Wd.lock("bind")],
    },
    dials=[P.Dial("flow", "Press flow", hive=1.0, lim=0.4, step=0.05, dir=-1, effect="the fronds fill more slowly")],
    verbs=[
        P.Verb("fan", "care", on="slot", label="Fan the canopy", when=lambda c: _occ(c) and ("The canopy fans." if c.k.sess(c.dev).get("fan_t") else True)),
        P.Verb("gall", "care", on="slot", label="Give a gall of ease", cd=GALL_CD, when=lambda c: _occ(c)),
        P.Verb("skip", "care", on="slot", label="Skip her dose", when=lambda c: _occ(c)),
        P.Verb("latch", "sabotage", label="Latch the branch", hold=1.0, do=lambda H, hive, dev, slot, arg, by, conn: _set(dev, "latched")),
        P.Verb("pin", "sabotage", label="Drive the bone pin", hold=2.0, when=lambda c: bool((c.dev.get("proc") or {}).get("latched")) or "Latch the branch first.",
               do=lambda H, hive, dev, slot, arg, by, conn: _set(dev, "pinned")),
        P.Verb("glyph", "sabotage", label="Turn the lock glyph", arg=P.ArgSpec.glyphs(3, 6), effect="jam",
               when=lambda c: bool((c.dev.get("proc") or {}).get("pinned")) or "Drive the pin first."),
        P.Verb("drain", "sabotage", label="Drain the thorns", effect="stock_spoil:towndust:2", alarm=P.Alarm(found=0.05)),
        P.Verb("flood", "sabotage", label="Flood the column", effect="stock_spoil:serum:session", alarm=P.Alarm(found=0.05),
               when=lambda c: bool(c.dev["st"].get("press")) or "No press is running."),
        P.Verb("ret", "release", on="slot", label="Return the plasma"),
        P.Verb("withdraw", "release", on="slot", label="Withdraw the line", hold=1.0),
        P.Verb("free", "release", on="slot", label="Unbind her", alarm=P.Alarm(found=0.35)),
        P.Verb("vials", "loot", label="Take serum vials", effect="take:serum_vial:3",
               when=lambda c: f_((c.dev.get("tray") or {}).get("serum")) >= 1 or "No vials on the rack."),
    ],
    seqs=[P.Seq("bind", "sabotage", on="device", label="Bind the thorns", steps=[P.Step("latch", "pr.latched"), P.Step("pin", "pr.pinned"), P.Step("glyph", "st.bind")]),
          P.Seq("out", "release", label="Free her", steps=[P.Step("ret", lambda c: f_(c.k.sess(c.dev).get("ml")) <= 1.0, run="returning"),
                                                             P.Step("withdraw", lambda c: c.k.sess(c.dev).get("kind") != "press" or f_(c.k.sess(c.dev).get("ml")) <= 0), P.Step("free", lambda c: False)])],
    locks=[P.Lock("bind", "match", label="The bind glyph", n=3, k=6, verb="glyph", ok_text="The boughs lock high. No thorn comes down here until a Wright unbinds them.",
                  bad_text="The pin springs back.", tries=3, lock_s=30.0, found=0.05)],
    cos=[P.Cos("ember", "color", "Root ember hue", "#ff8a3a"), P.Cos("leaf", "range", "Leaf glow", 0.5, 0.0, 1.0, 0.05)],
    presets={"Hive": {"ember": "#ff8a3a", "leaf": 0.5}, "Coal": {"ember": "#c04020", "leaf": 0.3}},
    exposure=("fever", "plasma_ml", "dose", "held_s"), procedure=("st.press",), override="Spring the chair", overload=True)


def _set(dev, key):
    dev.setdefault("proc", {})[key] = True
    return True
