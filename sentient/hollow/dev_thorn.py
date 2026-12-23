"""The Fever Thorn and its Root-Press (WP-D4.3; docs/hollow-kinds/thorn.md): one twisted trunk of black chitin with a chair
grown out of it.  A visit is one appointment, and which one it is follows from her own med record the moment she sits:

  dose   (6 game hours)  two claw-boughs come down and tap a glass thorn through each sleeve into the upper arm: killed germs
                         out of the dust the units carry home from the towns.  An hour later a fever.  The tree watches all of it:
                         at 38.0 C the leaves fan dry air over her, at 38.3 a gall opens and its sap breaks the heat; over inside
                         the visit, never past 38.5, and ended on every way out (give_back: audit D2).
  press  (3 game hours)  at her titre's peak (day 5 after a first dose, day 3 after a booster) the roots draw her blood up into
                         a glass bole, coral fronds keep the gold of it and the rest goes back: 3 x titre doses of serum.
  rest   (1 game hour)   neither is due: she only sits.
Whatever the visit, the first thing a root does is taste her: a line in the crook of her left arm, 4 ml in the bole.  It is how the
tree knows her and how it watches a fever; drawn out before a thorn has come, no thorn comes.

Everything that happens to her goes through one function, advance(): it moves the visit's record from break to break (a bough
down, a leaf opening, a gall spent), so one step of a game day and 1200 steps of a second end at the same numbers, in the world
(tick), out of it (bg) and in the panel's forecast (exposure).  Nothing is rolled as it happens: the two dice of a dose (a
flinching arm missed, a reaction) are drawn from her id and the device's own count of doses when she sits.

med.dose: {"n" doses in the course, "ts" their clock times, "sk" when a dose was last skipped, "peak" the clock time her titre peaks
(the Cantor calls her back then), "press" when it was pressed, "k"/"kt" what the press left of it, "bar" True after a reaction, "t" the
clock the entry gate counts med.dose.h from: the last dose's time, but while a skipped course waits, held WAIT_H back (gate_clock)}.  med.titre is a function of that record alone (titre_of); the tree keeps it for every dosed woman of the hive.
"""
import math
import zlib

from ..core import errors
from ..core.rng import clamp
from . import cantor as CANTOR
from . import devices as DV
from . import economy as ECO
from . import kindspec as KS
from . import logistics as LG
from . import panel as P
from . import panel_math as PM
from . import panel_text as T
from .dev_basic import from_spec
from .dev_cradle import f_, fx, has_caste, med_of, shown, sm_med, unseen
from .devices import Kind, hive_hand, register
from .kspec.thorn import ROW
from .panel import Alarm, ArgSpec, Cos, Dial, Lock, Seq, Step, Verb
from .panel import Wd as W

SEAT_Y, SEAT_FWD = 0.55, 0.14        # the seat's top over the floor, and how far it stands out from the anchor's middle: kind_thorn.js SEAT
GH = PM.GAME_HOUR                   # 50 clock seconds
DAY = 24.0 * GH
HOURS = {"dose": 6.0, "press": 3.0, "rest": 1.0}        # a visit's length, game hours
# ---- a dose
SEAT_S, DOWN_S = 35.0, 10.0         # clock seconds: she sits, then the boughs come down
FLINCH_WAIT, FLINCH_MISS = 0.5, 0.5     # a full flinch: the thorn waits half as fast, and misses one time in two
REACT_P, REACT_H = 0.02, 0.3        # a reaction: 2 % a dose, this long after the prick
COURSE_N, COURSE_H = 3, 72.0        # at most three doses a course, three days apart
WAIT_H = 36.0                       # what the gate reads while a skipped course waits: no dose (72), no press (60, 108), no new-primed (24)
PEAK_WIN_H = 12.0                   # the press's window about her peak, as the row's entry has it (the visit allows an hour more)
PEAK_H = (120.0, 72.0)              # her titre peaks 5 days after a first dose, 3 after a booster
RACK = int(ROW["tray"]["serum"])    # vials the wheel has room for
CHARGES = 4                         # doses out of one measure of town dust
NO_DUST_H = 1.5                     # nothing came down in this long: she is not kept waiting
# ---- the fever: C above 37, game hours
ONSET_H, CLIMB_H, CLIMB = 0.2, 3.0, 0.55
LEAF_C, LEAF_OFF, LEAF = 1.0, 0.4, 0.2      # 38.0 C: the canopy fans (x the deck's power)
GALL_C, GALL_SAP, GALL = 1.3, 1.0, 0.5      # 38.3 C: a gall opens - 1 C, half a degree a game hour
AIR_C = 0.5                                 # the player's fan: half a degree more, as fast
FALL, TOP = 0.3, 1.5                        # by itself; never above 38.5 C
OUT_C = 37.4                                # a woman let out is no warmer than this: the galls spill over her sleeves' air
# ---- the press
LINE_H, STROKE_H = 0.15, 2.5         # the line goes in; so long at the hive's flow for the whole draw
PV = 2310.0                         # ml: her plasma (0.55 x 4.2 l)
PLASMA_H, PLASMA_STOP = 0.04, 0.33  # plasma deficit a game hour; none drawn past this
VOLUMES = 1.5                       # her plasma goes round this many times
TASTE_S, TASTE_ML = 8.0, 4.0        # so many clock seconds after she sits a root has its line in her, and a sip in the bole
HELD_ML, FILL_H, BACK_ML = 60.0, 0.1, 4.0     # what stands in the bole, how fast it fills, ml a clock second going back
SERUM = 3.0                         # doses x titre a press
LEFT = 0.35                         # the share of her titre a whole press leaves her
UNSEEN_H = {c["job"]: c["unseen_h"] for c in ROW["chores"]}
NOBODY = {"nid": None, "mode": None, "w": 0.0, "idle": 0.0, "lag": 0.0, "py": 0.0, "f": 0.0, "sap": 0.0, "air": 0.0, "lv": 0,
          "gd": 0, "ge": 0.0, "re": 0.0, "td": None, "gl": 0, "ms": 0, "q": 0.0, "s": 0.0, "pml": 0.0, "tl": 0.0, "ln": 0, "rt": 0, "ti": 0.0, "k0": 1.0, "fin": "", "lk": [1.0, 1.0]}


# ====================================================================== the course (her titre)
def titre_of(dose, now):
    """Her titre from her dose record: panel_math.thorn_titre of the dose times, x what a press left of it; a dose after a press
    brings the whole back over its three days."""
    if not isinstance(dose, dict) or not dose.get("ts"):
        return 0.0
    return round(PM.thorn_titre(dose["ts"], now) * left_of(dose, now), 5)


def left_of(dose, now):
    """The share of her titre the presses have left her: "k" after the last one, and grown whole again in the three days after the
    dose at "kt"."""
    k, kt = f_(dose.get("k"), 1.0), dose.get("kt")
    if k < 1.0 and kt is not None:
        k += (1.0 - k) * clamp((now - f_(kt)) / (PEAK_H[1] * GH))
    return k


def waited(d, now):
    """Game hours since her last dose or since one was skipped, whichever is later: the course's three days are counted from it."""
    ts = d.get("ts") or ()
    return (now - max(f_(ts[-1] if ts else None if d.get("sk") is not None else d.get("t"), -1e9), f_(d.get("sk"), -1e9))) / GH


def at_peak(d, now, win=PEAK_WIN_H):
    return int(f_(d.get("n"))) >= 1 and not d.get("press") and abs(now - f_(d.get("peak"), -1e9)) <= win * GH


def gate_clock(d, now):
    """Set d["t"], the one clock the row's entry can read (med.dose.h).  A skip holds back the next dose and nothing else: her peak
    comes when it comes, and in its window the gate reads the dose's own hours, so she is called to the press all the same."""
    ts = d.get("ts") or ()
    if d.get("sk") is None:
        return
    if waited(d, now) >= COURSE_H:
        d.pop("sk")
    if ts and ("sk" not in d or at_peak(d, now)):
        d["t"] = round(ts[-1], 1)
    elif "sk" in d:
        d["t"] = round(now - WAIT_H * GH, 1)
    else:
        d["t"] = round(now - COURSE_H * GH, 1)


def visit_of(med, now):
    """What the tree would do to a woman with this med record who sat down now: "press", "dose" or "rest"."""
    med = med if isinstance(med, dict) else {}
    d = med.get("dose") if isinstance(med.get("dose"), dict) else {}
    if d.get("bar") or f_(med.get("plasma")) >= 0.2:
        return "rest"
    n = int(f_(d.get("n")))
    if at_peak(d, now, PEAK_WIN_H + 1.0) and titre_of(d, now) >= 0.35 \
            and (med.get("draw_t") is None or now - f_(med["draw_t"], -1e9) >= 24.0 * GH - 1.0):
        return "press"
    if n < COURSE_N and waited(d, now) >= COURSE_H - 0.02:
        return "dose"
    return "rest"


# ====================================================================== the visit, moved on by h game hours
def _burn(v, h, pf, words):
    """The fever, from break to break.  Climbing while the dose drives it; the leaves, the galls and the air take it down."""
    for _ in range(64):
        if h <= 1e-9:
            return
        if v["re"] > 0 and v["re"] <= 1e-9:
            v["re"] = 0.0
        climbing = v["lag"] <= 0 and v["py"] > 0
        if not v["gd"] and v["td"] is not None and (v["f"] >= GALL_C - 1e-9 or (v["py"] <= 0 and v["f"] > 0.3)):
            v["gd"], v["ge"] = 1, h                                     # (ge: game hours of this step left when it opened)
            v["sap"] += GALL_SAP
            words.append("ease")
        if not v["lv"] and v["f"] >= LEAF_C - 1e-9:
            v["lv"] = 1
            words.append("fever")
        elif v["lv"] and v["f"] <= LEAF_OFF + 1e-9:
            v["lv"] = 0
        r = (CLIMB if climbing else -FALL) - (LEAF * pf if v["lv"] else 0.0) - (GALL if v["sap"] > 0 else 0.0) \
            - (GALL if v["air"] > 0 else 0.0)
        d = h
        if v["lag"] > 0:
            d = min(d, v["lag"])
        elif v["py"] > 0:
            d = min(d, v["py"])
        if v["sap"] > 0:
            d = min(d, v["sap"] / GALL)
        if v["air"] > 0:
            d = min(d, v["air"] / GALL)
        f = v["f"]
        if r > 0:
            for stop, on in ((LEAF_C, not v["lv"]), (GALL_C, not v["gd"]), (TOP, True)):
                if on and f < stop - 1e-9:
                    d = min(d, (stop - f) / r)
                    break
        elif r < 0 and f > 0:
            d = min(d, (f - LEAF_OFF) / -r) if v["lv"] and f > LEAF_OFF else min(d, f / -r)
        d = max(d, 1e-9)
        v["f"] = min(TOP, max(0.0, f + r * d))
        if v["f"] < 1e-7:
            v["f"] = 0.0
        if v["f"] > v.get("pk", 0.0):
            v["pk"] = v["f"]
        if v["lag"] > 0:
            v["lag"] = _left(v["lag"], d)
        elif v["py"] > 0:
            v["py"] = _left(v["py"], d)
        v["sap"], v["air"] = _left(v["sap"], GALL * d), _left(v["air"], GALL * d)
        h -= d


def _spend(v, d):
    """d game hours in which no fever burns in her: the player's air blows by and what sap is loose runs out all the same."""
    v["sap"], v["air"] = _left(v["sap"], GALL * d), _left(v["air"], GALL * d)


def _left(a, d):
    a -= d
    return a if a > 1e-7 else 0.0


def advance(v, h, gate, pf, flow, fl, plasma=0.0):
    """Move the visit v on by h game hours (in place).  gate: the machine is on ("run"), its boughs are free ("bough"), a charge is
    left in the thorns ("ch": asked until the boughs start down; from then on it is in the glass, v["gl"]); pf the deck's power 0..1; flow the press's dial; fl how hard her arm flinches 0..1.
    Returns (words, ds: game hours of whole-flow pressing done, back: ml given back).  Reads and writes v alone."""
    words, ds, back = [], 0.0, 0.0
    if v["mode"] != "press":                                            # (the taste keeps its own time: nothing else waits on it)
        if v["tl"] < TASTE_S and gate["run"] and pf > 0:
            v["tl"] = min(TASTE_S, v["tl"] + h * GH * pf)
            if v["tl"] >= TASTE_S - 1e-9:
                v["tl"], v["ln"], v["pml"] = TASTE_S, 1, TASTE_ML
        elif v["rt"] and v["pml"] > 0:
            back = min(v["pml"], h * GH * BACK_ML)
            v["pml"] = _left(v["pml"], back)
    for _ in range(32):
        if h <= 1e-9:
            break
        mode = v["mode"]
        if mode == "dose" and v["td"] is None:
            up = v["w"] < SEAT_S - 1e-9
            sp = (pf if gate["bough"] and (v["gl"] or gate["ch"]) else 0.0) * (1.0 - FLINCH_WAIT * fl if up else 1.0)
            if sp <= 1e-6:
                v["w"] = min(v["w"], SEAT_S)                            # (stopped on their way, their tendons draw the boughs home)
                _spend(v, h)
                v["idle"] += h                                          # (dark, latched or without dust: nothing comes)
                if v["idle"] >= NO_DUST_H - 1e-9:
                    v["mode"] = "rest"
                    words.append("-end")
                break
            need = ((SEAT_S if up else SEAT_S + DOWN_S) - v["w"]) / GH / sp
            d = min(h, need)
            v["w"] += d * sp * GH
            _spend(v, d)
            h -= d
            if d >= need - 1e-9:
                if up:
                    v["w"] = SEAT_S
                    if not v["gl"]:
                        v["gl"] = 1
                        words.append("branch")
                elif v["lk"][0] < FLINCH_MISS * fl:
                    v["mode"], v["ms"] = "rest", 1
                    words += ["miss", "-end"]
                else:
                    v["td"], v["lag"], v["py"] = h, ONSET_H, CLIMB_H    # (td: game hours of this step left after the prick)
                    v["re"] = REACT_H if v["lk"][1] < REACT_P else 0.0
                    words.append("dose")
        elif mode == "dose" and v["re"] > 0:
            d = min(h, v["re"])
            _burn(v, d, pf, words)
            v["re"] = _left(v["re"], d)
            h -= d
            if v["re"] <= 0:
                v["mode"], v["py"], v["lag"] = "rest", 0.0, 0.0
                words += ["reaction", "-end"]
        elif mode == "press" and not v["rt"]:
            if v["q"] < LINE_H - 1e-9:
                if not gate["run"] or pf <= 0:
                    _spend(v, h)
                    v["idle"] += h
                    if v["idle"] >= NO_DUST_H - 1e-9:
                        v["mode"] = "rest"
                        words.append("-end")
                    break
                d = min(h, LINE_H - v["q"])
                _spend(v, d)
                v["q"] += d
                h -= d
                if v["q"] >= LINE_H - 1e-9:
                    v["ln"] = 1
                    words.append("press")
                continue
            sp = pf * flow if gate["run"] else 0.0
            room = (PLASMA_STOP - plasma) / PLASMA_H - ds
            d = min(h, max(0.0, LINE_H + STROKE_H - v["q"]))
            if sp > 0:
                d = min(d, max(0.0, STROKE_H - v["s"]) / sp, max(0.0, room) / sp)
            if d <= 1e-9:
                v["rt"] = 1                                             # (the draw is done: what stands in the bole goes home)
                continue
            v["q"] += d
            v["s"] += d * sp
            ds += d * sp
            v["pml"] = min(HELD_ML, v["pml"] + HELD_ML * d * sp / FILL_H)
            _spend(v, d)
            h -= d
        elif mode == "press":
            d = min(h, v["pml"] / BACK_ML / GH)
            ml = min(v["pml"], d * BACK_ML * GH)
            v["pml"] = _left(v["pml"], ml)
            back += ml
            _spend(v, d)
            h -= d
            if v["pml"] <= 0:
                v["mode"], v["tl"] = "rest", TASTE_S
                words.append("return")
                if v["s"] >= 0.5 * STROKE_H:
                    v["fin"] = "pressed"
        else:
            if v["f"] > 0 or v["py"] > 0 or v["sap"] > 0 or v["air"] > 0:
                _burn(v, h, pf, words)
            if mode == "dose" and v["py"] <= 0 and v["f"] <= 0.02:
                v["fin"] = "primed"
            break
    return words, ds, back


@register
@from_spec
class Thorn(Kind):
    kind = "thorn"

    # ------------------------------------------------------------------------------------------------ the device's record
    # dev["proc"]: "s" [the visit (NOBODY's keys)], "ch" charges in the thorns, "load" serum on the fronds, "g"/"gz" the galls 0..1,
    # "lt"/"pn" the branch latched / the pin driven, "nd" doses given, "gt" when the player last gave a gall, "kt" when the course
    # keeper last went round, "pr" the best primed women [[nid, doses, titre, peak]], "ut" since when a chore waits unseen
    def st0(self, dev):
        pr = dev.setdefault("proc", {})
        pr.setdefault("ch", 2)
        pr.setdefault("g", 1.0)
        return {"tmp": 0.0, "fan": 0.0, "dose": 0, "press": 0, "fr": 0.0, "vi": 0, "bind": 0, "gall": 1.0, "clue": 0, "line": 0,
                "bough": 0, "ch": 2}

    def body_at(self, dev, slot, n=None):
        a, (dx, dz) = dev["a"], DV.DIRS[int(dev.get("f", 0)) & 3]
        return [a[0] + 0.5 + dx * SEAT_FWD, a[1] + SEAT_Y, a[2] + 0.5 + dz * SEAT_FWD], DV.yaw_of(dev.get("f", 0))

    def look(self, dev):
        """The visit, for reading (a copy with every key)."""
        return dict(NOBODY, **P._place(dev, 0))

    def visit(self, dev, nid, med, now):
        """The visit of the woman in the chair, begun if it is not hers yet (put_record has no on_enter)."""
        pr = dev.setdefault("proc", {})
        s = pr.get("s")
        if not (isinstance(s, list) and s and isinstance(s[0], dict)):
            s = pr["s"] = [dict(NOBODY)]
        v = s[0]
        if "ms" not in v:
            v.update(dict(NOBODY, **v))                                 # (a record from before a key was there)
        if v.get("nid") != nid:
            v.clear()
            v.update(NOBODY, nid=nid, mode=visit_of(med, now), ti=titre_of(med.get("dose"), now))
            v["k0"] = left_of(med.get("dose") or {}, now)
            seed = "%s:%s:%d" % (nid, dev.get("id"), int(f_(pr.get("nd"))))
            v["lk"] = [round(zlib.crc32((x + seed).encode()) / 4294967296.0, 6) for x in ("arm:", "blood:")]
        return v

    def gate(self, dev):
        pr = dev.get("proc") or {}
        run = ECO.running(dev)
        return {"run": run, "bough": run and not pr.get("lt"), "ch": f_(pr.get("ch")) >= 1}

    @staticmethod
    def aloft(v):
        """A charge taken into the glass that has not gone into anybody yet, nor been spilled."""
        return bool(v.get("gl")) and v.get("td") is None and not v.get("ms")

    def charges(self, dev):
        """Doses the thorns hold, the one in the glass with them."""
        return min(CHARGES, int(f_((dev.get("proc") or {}).get("ch"))) + int(self.aloft(P._place(dev, 0))))

    def bough(self, dev, v):
        """The boughs for the eye: 0 high, 1 on their way down to her (as fast as the deck's power lets them), 2 they have tapped
        her, 3 they missed."""
        if v["ms"]:
            return 3
        if v["td"] is not None:
            return 2
        return int(v["mode"] == "dose" and v["w"] >= SEAT_S - 1e-9 and self.aloft(v) and self.gate(dev)["bough"])

    @staticmethod
    def _still(ah):
        """How hard her arm flinches from the thorn (the will flag of `struggle`; its constant out of the world)."""
        return ROW["mind"]["bg"]["flinch"] if ah is None else clamp(f_(ah.get("flinch")))

    def _pf(self, hive, dev):
        return clamp(ECO.power_factor(hive, dev))

    # ------------------------------------------------------------------------------------------------ one step, wherever she is
    def step(self, H, hive, dev, nid, med, ah, dtc, now):
        v = self.visit(dev, nid, med, now - dtc)
        pr, st = dev["proc"], dev.setdefault("st", {})
        pf = self._pf(hive, dev)
        words, ds, back = advance(v, dtc / GH, self.gate(dev), pf, f_(P.dial(dev, "flow"), 1.0), self._still(ah), f_(med.get("plasma")))
        out = []
        for w in words:
            if w == "branch":                                           # (the boughs are on their way: the charge is in the glass)
                pr["nd"] = int(f_(pr.get("nd"))) + 1
                pr["ch"] = max(0, int(f_(pr.get("ch"))) - 1)
            elif w == "dose":
                st["dose"] = int(f_(st.get("dose"))) + 1
                self._dosed(H, dev, nid, med, now - v["td"] * GH)
            elif w == "reaction":
                med.setdefault("dose", {})["bar"] = True
                H.devices.log(dev, "reaction", 2)
            elif w == "ease":
                self.spend(pr, now - v["ge"] * GH)
            elif w == "return" and v["fin"]:
                H.devices.log(dev, "press", n="%.1f" % (SERUM * v["ti"] * v["s"] / STROKE_H))
            if w == "-end":
                DV.lower_end(H, nid, now + 0.5 * GH)
            else:
                out.append(w)
        v["ge"] = 0.0
        if v["td"] is not None:
            v["td"] = 0.0                                               # (hours left in a step mean nothing in the next)
        if ds > 0:
            if f_(med.get("draw_t"), -1e9) < now - dtc or med.get("draw_t") is None:
                med["draw_t"] = round(now, 1)
            d = med.setdefault("dose", {})
            d.setdefault("press", round(now, 1))
            d.pop("kt", None)                                           # (what had grown back is in k0: this press takes its share of it)
            d["k"] = round(v["k0"] * (1.0 - (1.0 - LEFT) * clamp(v["s"] / STROKE_H)), 5)
            med["plasma"] = f_(med.get("plasma")) + PLASMA_H * ds
            pr["load"] = f_(pr.get("load")) + SERUM * v["ti"] * f_(dev.get("mx"), 1.0) * ds / STROKE_H
        self._held(v, med)
        if med.get("dose", {}).get("ts"):
            med["titre"] = titre_of(med["dose"], H.now())               # (a slice ends with her visit; her titre goes on)
        if "dose" in words:
            self.keep(H, hive, dev, H.now())
        self.paint(dev, H.now())
        return v, out

    @staticmethod
    def _held(v, med):
        """What stands in the bole is out of her while it stands there: her deficit counts it, and is given it back."""
        was = f_(v.get("in"))
        if v["pml"] != was:
            med["plasma"] = max(0.0, f_(med.get("plasma")) + (v["pml"] - was) / PV)
            v["in"] = v["pml"]

    def _dosed(self, H, dev, nid, med, t):
        d = med.get("dose")
        d = med["dose"] = dict(d) if isinstance(d, dict) else {}
        n = int(f_(d.get("n")))
        d["n"], d["t"] = n + 1, round(t, 1)
        d["ts"] = [x for x in (d.get("ts") or []) if isinstance(x, (int, float))][-COURSE_N + 1:] + [round(t, 1)]
        d["peak"] = round(t + PEAK_H[0 if n < 1 else 1] * GH, 1)
        if d.get("press") is not None:
            d["kt"] = d["t"]
        for k in ("press", "sk"):
            d.pop(k, None)
        H.devices.log(dev, "dose", name=_given(H, nid))

    @staticmethod
    def galls(pr, now):
        """How full the galls of ease are, 0..1: what the last one left ("g" at "gz"), and a quarter back a game hour."""
        return clamp(f_(pr.get("g"), 1.0) + 0.25 * max(0.0, now - f_(pr.get("gz"), now)) / GH)

    def spend(self, pr, t):
        pr["g"], pr["gz"] = round(max(0.0, self.galls(pr, t) - 0.5), 4), round(t, 1)

    def paint(self, dev, now):
        """dev["st"]: what the tile shows of all this."""
        st, pr, v = dev.setdefault("st", {}), dev.setdefault("proc", {}), self.look(dev)
        st["tmp"] = round(clamp(v["f"] / TOP), 3)
        st["fan"] = 1.0 if v["lv"] or v["air"] > 0 else round(0.5 * clamp(v["f"] / LEAF_C), 2) if v["nid"] else 0.0
        st.setdefault("dose", 0)
        st["press"] = int(v["mode"] == "press" and v["ln"] == 1 and not v["rt"] and ECO.running(dev))
        st["line"] = int(v["ln"] == 1)
        st["fr"] = round(clamp(f_(pr.get("load")) / SERUM), 3)
        st["vi"] = min(RACK, int(f_((dev.get("tray") or {}).get("serum")) + 1e-6))
        st["bind"] = 3 if pr.get("bd") else 2 if pr.get("pn") else 1 if pr.get("lt") else 0
        st["ch"], st["bough"] = self.charges(dev), self.bough(dev, v)
        st["gall"] = round(self.galls(pr, now), 2)
        st.setdefault("clue", 0)                                        # (the glyph's three rings: the panel engine writes them)

    # ------------------------------------------------------------------------------------------------ the framework's hooks
    def session_s(self, H, hive, dev, slot, med):
        return HOURS[visit_of(med, H.now())] * GH

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        v = self.visit(dev, n.id, med_of(n), now)
        ah.update(tp=v["mode"], fin=v["fin"], tmp=round(v["f"] / TOP, 3))
        self.paint(dev, H.now())

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        v, words = self.step(H, hive, dev, n.id, med_of(n), ah, dtc, now)
        self._body(n, ah, v)
        return words

    def _body(self, n, ah, v):
        if v["f"] > 0 or ah.get("tmp"):
            n.body.temp = 37.0 + v["f"]
        ah["tmp"], ah["fin"], ah["ln"] = round(v["f"] / TOP, 3), v["fin"], v["ln"]
        ah["tp"] = "come" if v["mode"] == "dose" and v["td"] is None and v["w"] >= SEAT_S else \
            "fever" if v["f"] > 0.3 else v["mode"]

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        self.step(H, hive, dev, nid, sm_med(sm), None, dtc, now)

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        super().catch_up(H, hive, dev, slot, n, ah, dtc, now)
        self._body(n, ah, self.visit(dev, n.id, med_of(n), now))

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Failing: nothing more is done to her; the fever she has is brought down, what stands in the bole goes back."""
        v = self.visit(dev, n.id, med_of(n), now)
        self.quiet(v)
        if v["f"] > 0 and not v["sap"]:
            v["sap"] = GALL_SAP
        return self.tick(H, hive, dev, slot, n, ah, dtc, now)

    @staticmethod
    def quiet(v):
        if v["mode"] == "press":
            v["rt"] = 1
        elif v["td"] is None:
            v["mode"] = "rest"
        else:
            v["lag"] = v["py"] = 0.0                                    # (what the dose had still to do to her, it does not do)

    def give_back(self, H, hive, dev, slot, nid, n):
        """On every way out: the plasma in the bole into her again, and the fever over (audit D2) - the galls spill."""
        v = P._place(dev, 0)
        if v.get("nid") != nid:
            return 0.0
        ml = f_(v.get("pml"))
        med = med_of(n) if n is not None else sm_med((H.s.npcs.index.get(nid) or {}))
        v["pml"] = 0.0
        if f_(v.get("in")) > 0:
            self._held(v, med)
        if n is not None and f_(v.get("f")) > 0:
            n.body.temp = min(n.body.temp, OUT_C)
        v.update(f=0.0, py=0.0, lag=0.0, sap=0.0, air=0.0, lv=0, re=0.0, ln=0, mode="rest")
        return ml

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        pr = dev.setdefault("proc", {})
        pr["ch"], pr["s"] = self.charges(dev), [dict(NOBODY)]           # (a drop that never reached her is still in the thorns)
        self.paint(dev, H.now())

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        if self.look(dev)["fin"] == "pressed":
            CANTOR.note(hive, nid, "best", kind=self.kind, now=now)

    def snap(self, H, dev, slot, n, ah):
        return {"tmp": round(clamp(f_(ah.get("tmp"))), 2)}

    def vitals(self, H, dev, slot, n, sm):
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        return {"titre": round(f_(med.get("titre")), 2), "fever": round(self.look(dev)["f"], 1)}

    # ------------------------------------------------------------------------------------------------ the tree itself
    def eco_units(self, hive, dev, res, occ_list):
        """Units at work for the ledger: the warmth of a burning visit (none while a stop holds: the roots let go of her); the
        press's serum and the dust come by the event (the row says 0)."""
        v = self.look(dev)
        if res == "heat":
            med = next((o.get("med") for o in occ_list or () if o.get("nid") == v["nid"]), None) or {}
            held = f_(med.get("plasma")) >= PLASMA_STOP or bool((med.get("dose") or {}).get("bar"))
            return 1.0 if v["nid"] and v["mode"] == "dose" and ECO.running(dev) and not held else 0.0
        if res == "serum":
            return v["ti"] * f_(P.dial(dev, "flow"), 1.0) if (dev.get("st") or {}).get("press") else 0.0
        if res == "towndust":
            return 0.0
        return None

    def press_rate(self, H, hive, dev):
        """Doses a game hour the press is making now."""
        return SERUM / STROKE_H * ECO.rate(hive, dev) * self.eco_units(hive, dev, "serum", ())

    def work(self, H, hive, dev, dtc, now):
        pr = dev.setdefault("proc", {})
        if ECO.is_v2(hive):
            dev["pend"] = {"towndust": 0.0}
        if now - f_(pr.get("kt"), -1e9) >= GH:
            pr["kt"] = round(now, 1)
            self.keep(H, hive, dev, now)
        self.paint(dev, H.now())
        self.alone(H, hive, dev, dtc, now)
        return shown(dev, ROW["st"])

    def keep(self, H, hive, dev, now):
        """The roots know everyone they ever pricked: her titre kept, on whatever shelf she lies (index and live record only)."""
        best = []
        for nid in H.captives_of(hive):
            sm = H.s.npcs.index.get(nid) or {}
            n = H.s.npcs.active.get(nid)
            med = n.d.get("med") if n is not None else sm.get("med")
            d = med.get("dose") if isinstance(med, dict) else None
            if not isinstance(d, dict):
                continue
            if d.get("sk") is not None:
                gate_clock(d, now)
                if n is not None and isinstance(sm.get("med"), dict):
                    sm["med"]["dose"] = dict(d)
            if not d.get("ts"):
                continue
            t = titre_of(d, now)
            if t <= 0 and waited(d, now) > COURSE_H:                   # (her blood has forgotten: a new course may begin)
                d = med["dose"] = {k: d[k] for k in ("t", "bar") if k in d}
                d.update(n=0, peak=-1e6)
            med["titre"] = t
            if n is not None and isinstance(sm.get("med"), dict):
                sm["med"].update(titre=t, dose=dict(d))
            if d.get("n") and not d.get("bar"):
                best.append([nid, int(d["n"]), round(t, 3), round(f_(d.get("peak")), 1)])
        best.sort(key=lambda e: (-e[2], e[0]))
        dev["proc"]["pr"] = best[:8]

    def _waits(self, dev):
        """Which of its chores wait now (their `when`, in the kind's own words)."""
        pr, st = dev.get("proc") or {}, dev.get("st") or {}
        if dev.get("broken"):
            return ()
        out = []
        if f_(pr.get("ch")) < 1:
            out.append("refill")
        if f_(pr.get("load")) >= 0.05 and not st.get("press"):
            out.append("elute")
        if pr.get("lt") or pr.get("pn") or dev.get("jam"):
            out.append("unjam")
        elif not ECO.running(dev):
            out.append("restart")
        if f_((dev.get("tray") or {}).get("serum")) >= 1:
            out.append("collect")
        return out

    def alone(self, H, hive, dev, dtc, now):
        """Out of the player's sight the hive's hands do what waits, unseen_h after it began to wait."""
        pr, waits = dev["proc"], self._waits(dev)
        ut = pr.setdefault("ut", {})
        for j in [j for j in ut if j not in waits]:
            ut.pop(j)
        for j in waits:
            t0 = ut.setdefault(j, round(now - dtc, 1))
            if now - t0 < UNSEEN_H[j] * GH or not unseen(H, dev) or not has_caste(H, hive, "wright"):
                continue
            if j == "refill":
                if ECO.stock_of(hive, "towndust") < 1.0:
                    continue
                ECO.draw(hive, "towndust", 1.0)
            done = getattr(self, j)(H, hive, dev, "hive")
            if isinstance(done, dict):
                LG.gullet_put(hive, int(f_(dev.get("deck"), 2)), done)
            if done:
                ut.pop(j, None)

    # ------------------------------------------------------------------------------------------------ the hive's hands
    def _hand(self, H, hive, dev, by):
        return hive_hand(H, hive, by) and not dev.get("broken")

    def refill(self, H, hive, dev, by=None):
        """A Wright's canister at the boughs: one measure of town dust (the chore pays it) is four doses."""
        pr = dev.setdefault("proc", {})
        if not self._hand(H, hive, dev, by) or f_(pr.get("ch")) >= 1:
            return False
        pr["ch"] = CHARGES
        H.devices.touch(dev, now=True)
        return True

    def elute(self, H, hive, dev, by=None):
        """A Wright taps the bole: the gold runs off the fronds, black, into the vials of the rack."""
        pr = dev.setdefault("proc", {})
        q = f_(pr.get("load"))
        if not self._hand(H, hive, dev, by) or q < 0.05 or (dev.get("st") or {}).get("press"):
            return False
        pr["load"] = 0.0
        LG.put(hive, "serum", q, dev)
        self.paint(dev, H.now())
        self._glint(H, dev)
        H.devices.touch(dev, now=True)
        return True

    def collect(self, H, hive, dev, by=None):
        """The rack emptied into the caller's hands (whoever carries it puts it down: a goods bundle, or False)."""
        if not hive_hand(H, hive, by):
            return False
        goods = LG.collect(hive, dev)
        if goods:
            self.paint(dev, H.now())
            self._glint(H, dev)
        return goods or False

    def _glint(self, H, dev):
        a = dev["a"]
        pos = [a[0] + 0.5, a[1] + 1.2, a[2] + 0.5]
        fx(H, {"t": "fx", "kind": "hollow_flask", "pos": pos, "k": "serum_vial"}, pos)

    def unjam(self, H, hive, dev, by=None, push=True):
        """A Wright draws the pin and turns the glyph back."""
        pr = dev.setdefault("proc", {})
        if not self._hand(H, hive, dev, by) or not (pr.get("lt") or pr.get("pn") or dev.get("jam")):
            return False
        for k in ("lt", "pn", "bd"):
            pr.pop(k, None)
        ECO.resume(dev, by, hive=hive)
        self.paint(dev, H.now())
        if push:
            H.devices.touch(dev, now=True)
        return True

    def restart(self, H, hive, dev, by=None, push=True):
        if not self._hand(H, hive, dev, by) or ECO.running(dev) or dev.get("jam"):
            return False
        ECO.resume(dev, by, hive=hive)
        if push:
            H.devices.touch(dev, now=True)
        return True

    # ------------------------------------------------------------------------------------------------ her mind
    def scores(self, c, d, cm, now):
        """The boughs coming down make her fight or watch; the heat makes her dream; the rest is who she is."""
        st, f, tp = c["st"], c["fever"], cm.get("tp")
        coming = 0.3 if tp == "come" else 0.12 if tp == "dose" else 0.0
        return {"fever": 0.2 + 1.1 * f + 0.2 * d["numb"] + 0.15 * c["tired"] if f > 0.25 else -1.0,
                "struggle": d["resist"] + coming - 0.45 * f,
                "watch": d["watch"] + coming * 0.8 + (0.15 if f_(st.get("press")) else 0.0) - 0.3 * f,
                "plead": d["plead"] + coming * 0.5, "endure": d["endure"] - 0.2 * f}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        cm["tp"] = ah.get("tp")
        w = None
        if c["fever"] > 0.4:
            n.mind.approach("discomfort", 0.25 + 0.3 * c["fever"], 0.04, None, "I'm burning up, and the leaves keep breathing on me", w, now)
        if ah.get("tp") == "come":
            n.mind.approach("anxiety", 0.4, 0.08, None, "those glass points coming down", w, now)
        elif ah.get("tp") == "press":
            n.mind.approach("disgust", 0.25, 0.03, None, "I can see my own blood climbing past the glass", w, now)

    def body_text(self, n, now):
        ah = n.d.get("ahold") or {}
        c = n.body.temp
        if ah.get("tp") == "press":
            return "A line in the crook of your left elbow carries your blood up into a window in the trunk; your lips tingle and your arm is cold."
        if c >= 38.0:
            return "You are burning with fever: your skin hurts, your teeth knock, and the leaves overhead will not keep their shape."
        if c >= 37.5:
            return "A fever is climbing in you: heavy limbs, hot eyes, a prickle at both arms where the glass went through your sleeves."
        if ah.get("tp") == "come":
            return "Two boughs like slow claws are coming down, a bead of amber at the point of each."
        if ah.get("fin") == "primed":
            return "Both your upper arms ache a little where the thorns tapped you."
        return "The chair is warm under you, warm as something that has been asleep, and a root thin as a straw has a line in the crook " \
               "of your left arm." if ah.get("ln") else "The chair is warm under you, warm as something that has been asleep."

    # ------------------------------------------------------------------------------------------------ the panel's numbers
    def ahead(self, hive, dev, v, med, h):
        """The visit h game hours on, on a copy, with a still arm: (v, words, ds)."""
        v = dict(v, pk=v["f"])
        words, ds, _ = advance(v, h, self.gate(dev), self._pf(hive, dev), f_(P.dial(dev, "flow"), 1.0), 0.0, f_((med or {}).get("plasma")))
        return v, words, ds

    def exposure(self, H, hive, dev, slot, n, sm):
        """What is left of her visit: the highest her fever still goes, C over 37; ml of plasma it will keep; a dose to come."""
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        nid = (dev.get("occ") or [None])[0]
        v = self.look(dev)
        if v["nid"] != nid:
            v = dict(NOBODY, nid=nid, mode=visit_of(med, H.now()), ti=0.0)
        h = min(DAY, P.horizon_s(H, hive, dev, slot, self, n, sm)) / GH
        v, words, ds = self.ahead(hive, dev, v, med, h)
        return {"fever": round(v["pk"], 6), "plasma_ml": PLASMA_H * PV * ds, "dose": 1.0 if "dose" in words else 0.0}

    def lamp(self, H, hive, dev):
        if not ECO.running(dev):
            return "bound" if (dev.get("proc") or {}).get("bd") else None
        v = self.look(dev)
        if not v["nid"]:
            return None
        return "pressing" if (dev.get("st") or {}).get("press") else "burning" if v["f"] > 0.3 else \
            "dosing" if v["mode"] == "dose" and v["td"] is None else "watching"

    def due(self, v, med, now):
        """Is a dose of hers due within a game day (what `skip` cancels)?"""
        d = med.get("dose") if isinstance(med.get("dose"), dict) else {}
        if d.get("bar"):
            return False
        if v["mode"] == "dose":
            return v["td"] is None
        n = int(f_(d.get("n")))
        return 1 <= n < COURSE_N and waited(d, now) >= COURSE_H - 24.0

    def vals(self, H, hive, dev, slot, n, sm):
        now = H.now()
        st, pr, v = dev.get("st") or {}, dev.get("proc") or {}, self.look(dev)
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        d = med.get("dose") if isinstance(med.get("dose"), dict) else {}
        here = bool((dev.get("occ") or [None])[0])                      # (one place: every tab's numbers are hers)
        run, pf, f = ECO.running(dev), self._pf(hive, dev), v["f"]
        flow = f_(P.dial(dev, "flow"), 1.0)
        ch, load, press = self.charges(dev), f_(pr.get("load")), bool(st.get("press"))
        nd = int(f_(d.get("n")))
        peak = d.get("peak") if nd else None
        waiting = here and v["mode"] == "dose" and v["td"] is None
        gate = self.gate(dev)
        able = gate["bough"] and ch >= 1
        units = v["ti"] * flow if press else 0.0
        climb = here and v["py"] > 0 and v["lag"] <= 0
        need = (SEAT_S + DOWN_S - v["w"]) / GH
        cur, titre = _curves(dev, v if here else None, d, gate, pf, flow, now)
        beat = 0.5 * flow * pf if press else 0.0
        load6 = load / SERUM * 12.0
        return {
            "temp": round(37.0 + f, 2) if here else None, "burn": round(f / TOP, 3), "ahead": cur, "titre": titre,
            "ti": round(f_(med.get("titre")), 2),
            "n": "%d of %d" % (nd, COURSE_N), "next": _next(d, v, now), "peak": _days(peak, now) if peak and peak > 0 else "none",
            "due": here and self.due(v, med, now), "bar": bool(d.get("bar")), "visit": _VISIT.get(v["mode"], "nobody") if here else "nobody",
            "marks": [1.0 if i < nd else 0.0 for i in range(COURSE_N)],
            "coming": bool(waiting and able and pf > 0), "need": round(need, 2) if waiting else None,
            "fanned": v["air"] > 0, "gt": pr.get("gt"), "vol": round(VOLUMES * PV * v["s"] / STROKE_H),
            "pml": round(v["pml"], 1), "line": bool(v["ln"]), "back": bool(v["rt"]), "pressing": press,
            "climb": 1.0 if climb else 0.0, "leaf": round(pf, 2) if v["lv"] else 0.0, "sap": round(clamp(v["sap"]), 2),
            "air": round(clamp(v["air"] / AIR_C), 2),
            "shake": {"hz": round(4.0 + 4.0 * f, 2) if f > 0.6 else 0.25, "amp": round(clamp(0.15 + f / TOP * 0.8), 2) if here else 0.0, "ph0": 0.0},
            "face": {"brow": round(clamp(0.2 + 0.5 * f), 2), "eyes": round(clamp(1.0 - 0.45 * f), 2), "mouth": round(clamp(0.15 + 0.3 * f), 2)},
            "word": self._word(v, d, run, able, pf, press) if here else "The chair stands empty. The roots tick as they cool.",
            "circuit": {"e": {"up": round(beat * 2.0, 2), "gold": round(beat * 1.4, 2), "home": 1.0 if v["rt"] and v["pml"] > 0 else round(beat * 1.6, 2),
                              "vial": 0.0}, "n": {"fronds": 1 if load > 0.05 else 0, "bole": 2 if v["pml"] > 1 and not run else 0}},
            "fronds": [round(clamp(load6 - i), 2) for i in range(12)] if load else _BARE, "stroke": {"hz": round(beat, 2), "amp": 0.8 if beat else 0.0, "ph0": 0.0},
            "ch": ch, "charge": [1.0 if i < ch else 0.0 for i in range(CHARGES)], "dust": round(f_(ECO.stock_of(hive, "towndust")), 1),
            "react": "barred" if d.get("bar") else "watch" if here and v["td"] is not None and v["mode"] == "dose" and v["f"] < 0.1 else "calm",
            "galls": round(self.galls(pr, now), 2), "load": round(load, 2), "rate": round(SERUM / STROKE_H * ECO.rate(hive, dev) * units, 2) if units else 0.0,
            "vials": int(f_((dev.get("tray") or {}).get("serum")) + 1e-6), "rack": [1.0 if i < st.get("vi", 0) else 0.0 for i in range(RACK)],
            "heat": round(0.05 * pf, 3) if run and here and v["mode"] == "dose" else 0.0,
            "boughs": "bound" if pr.get("bd") else "pinned" if pr.get("pn") else "latched" if pr.get("lt") else
                      "down" if st.get("bough") == 1 and pf > 0 else "high",
            "latch": bool(pr.get("lt")), "pinned": bool(pr.get("pn")), "bound": bool(pr.get("bd")),
            "tree": {"tok": [{"id": "h", "e": "root", "t": round((now * 0.08) % 1.0, 2), "tone": 1, "label": "heat"}] if f > 0.1 else [], "e": {}},
            "primed": [{"who": P._txt(H.name_of(r[0])), "n": str(r[1]), "ti": "%d %%" % round(100 * r[2]), "peak": _days(r[3], now)}
                       for r in (pr.get("pr") or ())[:8] if isinstance(r, (list, tuple)) and len(r) == 4],
            "blood": "%d primed" % len(pr.get("pr") or ()) if pr.get("pr") else "none primed",
        }

    @staticmethod
    def _word(v, d, run, able, pf, press):
        if v["mode"] == "dose" and v["td"] is None:
            if not run or pf <= 0:
                return "The boughs hang dead. Nothing will come down."
            return "The boughs strain at something and stay high." if not able else \
                "The boughs are coming down." if v["w"] >= SEAT_S else "The chair takes her weight. The boughs stir."
        if v["ms"]:
            return "The thorn missed. The drop is on the chair, and the boughs have gone up again."
        if press:
            return "Her blood climbs into the glass, leaves its gold on the fronds, and goes home."
        if v["mode"] == "press":
            return "What stands in the glass is running back into her." if v["rt"] else "The roots feel for the crook of her elbow."
        if v["f"] > LEAF_C:
            return "She burns. The leaves beat the hot air away from her." if v["py"] > 0 else "The heat has broken. The leaves beat on."
        if v["f"] > 0.05:
            return "The fever climbs." if v["py"] > 0 else "The fever is going out of her."
        return "It will never try her again." if d.get("bar") else "The tree is not at work on her. She sits."

    # ------------------------------------------------------------------------------------------------ the player's hands
    def _med(self, H, dev):
        nid = dev["occ"][0]
        n = H.s.npcs.active.get(nid)
        return nid, (med_of(n) if n is not None else sm_med(H.s.npcs.index.get(nid) or {}))

    def do_fan(self, H, hive, dev, slot, arg, by, conn):
        nid, med = self._med(H, dev)
        self.visit(dev, nid, med, H.now())["air"] += AIR_C
        self.paint(dev, H.now())

    def do_gall(self, H, hive, dev, slot, arg, by, conn):
        nid, med = self._med(H, dev)
        self.visit(dev, nid, med, H.now())["sap"] += GALL_SAP
        dev["proc"]["gt"] = round(H.now(), 1)
        self.spend(dev["proc"], H.now())
        self.paint(dev, H.now())

    def do_skip(self, H, hive, dev, slot, arg, by, conn):
        nid, med = self._med(H, dev)
        now = H.now()
        v = self.visit(dev, nid, med, now)
        d = med["dose"] = dict(med["dose"]) if isinstance(med.get("dose"), dict) else {}
        d["sk"] = round(now, 1)                                         # (the course waits its three days from now; her peak does not)
        d.setdefault("n", 0)
        d.setdefault("peak", -1e6)
        gate_clock(d, now)
        if v["mode"] == "dose" and v["td"] is None:
            v["mode"] = "rest"
            DV.lower_end(H, nid, now + 0.5 * GH)
        self.paint(dev, now)
        H.devices.log(dev, "skip", name=_given(H, nid))

    def do_ret(self, H, hive, dev, slot, arg, by, conn):
        nid, med = self._med(H, dev)
        v = self.visit(dev, nid, med, H.now())
        v["rt"] = 1
        if v["mode"] == "press":
            DV.lower_end(H, nid, H.now() + 0.5 * GH)

    def do_withdraw(self, H, hive, dev, slot, arg, by, conn):
        nid, med = self._med(H, dev)
        v = self.visit(dev, nid, med, H.now())
        v["ln"] = 0                                                     # (a fever already lit is watched to its end all the same)
        if v["mode"] == "press" or v["td"] is None:
            v["mode"], v["tl"] = "rest", TASTE_S
            DV.lower_end(H, nid, H.now() + 0.5 * GH)
        self.paint(dev, H.now())

    def do_latch(self, H, hive, dev, slot, arg, by, conn):
        dev.setdefault("proc", {})["lt"] = 1
        self.paint(dev, H.now())

    def do_pin(self, H, hive, dev, slot, arg, by, conn):
        dev.setdefault("proc", {})["pn"] = 1
        self.paint(dev, H.now())

    def do_glyph(self, H, hive, dev, slot, arg, by, conn):
        dev.setdefault("proc", {})["bd"] = 1                            # (its effect is "jam": the whole tree stands still)
        self.paint(dev, H.now())

    def do_drain(self, H, hive, dev, slot, arg, by, conn):
        dev.setdefault("proc", {})["ch"] = 0
        v = P._place(dev, 0)
        if self.aloft(v):                                               # (the drop on its way to her runs out with the rest: nothing comes)
            v["gl"], v["w"] = 0, min(f_(v.get("w")), SEAT_S - DOWN_S)
        self.paint(dev, H.now())

    def do_flood(self, H, hive, dev, slot, arg, by, conn):
        pr = dev.setdefault("proc", {})
        pr["load"], pr["yield"] = 0.0, {"serum": 0.0}
        P._place(dev, 0)["ti"] = 0.0                                    # (the column is drowned: the rest of this press is lost)
        self.paint(dev, H.now())

    def emergency(self, H, hive, dev, slot):
        v = P._place(dev, 0)
        if v:
            self.quiet(v)
        super().emergency(H, hive, dev, slot)

    # ================================================================================================= the panel
    controls = P.Controls(
        head=[W.gauge("temp", "Fever", src="fn:temp", lo=36, hi=40, unit="C", dec=1, marks=[(38.0, "the leaves fan", 1), (38.3, "a gall opens", 1)],
                      bands=[(38.5, 40.0, 3), (37.5, 38.5, 1)], tip="Her core. The tree never lets it past 38.5.")],
        tabs={
            "held": [
                W.section("burning", "The fever in her", [
                    W.note("word", "What the tree is doing", src="fn:word", scope="slot"),
                    W.curve("ahead", "The next six hours", src="fn:ahead", xlo=0, xhi=6, ylo=36.5, yhi=39, xunit="h", yunit="C",
                            marks=[(38.0, "the leaves fan", 1)], scope="slot", tip="If nobody touches anything."),
                    W.bars("pull", "What pulls at it", items=[("climb", "The dose, up", "fn:climb"), ("leaf", "The leaves, down", "fn:leaf"),
                                                              ("sap", "Gall sap, down", "fn:sap"), ("air", "Your air, down", "fn:air")], scope="slot"),
                    W.wave("shake", "Her hands", src="fn:shake", shape="breath", scope="slot", tip="Past 37.9 they shake."),
                    W.face("face", "Her face", src="fn:face", scope="slot")]),
                W.section("course_s", "What her blood has learned", [
                    W.curve("titre", "Titre", src="fn:titre", xlo=0, xhi=12, ylo=0, yhi=1, xunit="d", marks=[(0.5, "a first dose", 0), (0.9, "a booster", 0)],
                            scope="slot", tip="How well her blood knows the town's sicknesses, by the day of her course."),
                    W.series("doses", "Doses", n=COURSE_N, labels=["first", "second", "third"], src="fn:marks", scope="slot"),
                    W.readout("course", "Course", rows=[("visit", "This visit", "fn:visit"), ("n", "Doses given", "fn:n"), ("next", "The next dose", "fn:next"),
                                                        ("peak", "Her peak", "fn:peak"), ("ti", "Titre now", "fn:ti")], scope="slot")]),
                W.section("press_s", "The press", [
                    W.meter("press", "Drawn through her", src="fn:vol", lo=0, hi=round(VOLUMES * PV), unit="ml", dec=0, scope="slot",
                            tip="One and a half times all the plasma she has, and no more."),
                    W.meter("stands", "Standing in the glass", src="fn:pml", lo=0, hi=HELD_ML, unit="ml", dec=0, marks=[(1.0, "return it first", 2)], scope="slot")]),
                W.seq("out"), W.phrases("speak"), W.phrases("tap")],
            "machine": [
                W.flow("circuit", "From her arm and home again", src="fn:circuit",
                       nodes=[{"id": "arm", "label": "Her arm", "x": 0, "y": 0.5, "kind": "body"}, {"id": "bole", "label": "The bole", "x": 0.4, "y": 0.2, "kind": "gland"},
                              {"id": "fronds", "label": "Fronds", "x": 0.8, "y": 0.2, "kind": "gland"}, {"id": "rack", "label": "Rack", "x": 0.8, "y": 0.8, "kind": "bone"}],
                       edges=[{"id": "up", "a": "arm", "b": "bole", "res": "haem"}, {"id": "gold", "a": "bole", "b": "fronds", "res": "plasma"},
                              {"id": "home", "a": "bole", "b": "arm", "res": "haem"}, {"id": "vial", "a": "fronds", "b": "rack", "res": "plasma"}]),
                W.dial("flow"),
                W.wave("stroke", "The press's stroke", src="fn:stroke", shape="breath"),
                W.series("fronds", "Coral fronds, grey to gold", n=12, src="fn:fronds"),
                W.readout("yielded", "On the fronds", rows=[("load", "Doses waiting", "fn:load"), ("rate", "Doses an hour", "fn:rate"), ("vials", "In the rack", "fn:vials")]),
                W.strip("rack", "The vial wheel", n=RACK, src="fn:rack"),
                W.section("boughs_s", "The boughs", [
                    W.lamp("boughs", "Claw-boughs", {"high": ("High", 0), "down": ("Coming down", 2), "latched": ("Latched", 1), "pinned": ("Pinned", 1), "bound": ("Bound", 1)},
                           src="fn:boughs"),
                    W.series("charge", "Doses in the glass", n=CHARGES, src="fn:charge"),
                    W.readout("antigen", "Thorns", rows=[("ch", "Charges", "fn:ch"), ("dust", "Town dust kept", "fn:dust"), ("need", "Next thorn, hours", "fn:need")]),
                    W.lamp("react", "Reaction", {"calm": ("None", 0), "watch": ("Watching her arms", 1), "barred": ("Barred", 2)}, src="fn:react"),
                    W.meter("galls", "Sap in the galls", src="fn:galls", lo=0, hi=1)]),
                W.map("tree", "The tree", decks=[2], nodes=[{"id": "seat", "label": "Chair", "x": 1, "y": 1}, {"id": "trunk", "label": "Trunk", "x": 1, "y": 2},
                                                          {"id": "crown", "label": "Crown", "x": 1, "y": 3}, {"id": "bole", "label": "Bole", "x": 2, "y": 2},
                                                          {"id": "hall", "label": "Hall floor", "x": 1, "y": 0}],
                      edges=[{"id": "root", "a": "seat", "b": "hall"}, {"id": "back", "a": "trunk", "b": "seat"}, {"id": "limb", "a": "trunk", "b": "crown"},
                             {"id": "glass", "a": "trunk", "b": "bole"}], src="fn:tree"),
                W.spark("burned", "Fever, the last minute", src="st.tmp", n=60, every=1.0, marks=[(0.667, "38.0", 1)])],
            "hive": [
                W.meter("serum", "Serum", src="stock.serum", lo=0, hi=12, dec=1, tip="One dose keeps one of them well above ground for a mission."),
                W.meter("heat", "Fever heat", src="fn:heat", lo=0, hi=0.05, dec=3, tip="What her fever gives the Warm Gallery."),
                W.meter("dust", "Town dust", src="stock.towndust", lo=0, hi=12, dec=1, tip="It comes home on their feet from every town they enter."),
                W.list("primed", "Whose blood has learned", cols=[("who", "Name"), ("n", "Doses"), ("ti", "Titre"), ("peak", "Peak")], src="fn:primed")],
            "tamper": [W.seq("bind"), W.lock("bind")]},
        dials=[Dial("flow", "Press flow", unit="x", hive=1.0, lim=0.4, step=0.05, dir=-1,
                    tip="How hard the root-press draws. Turned down it takes less of her in the same three hours, and makes less.")],
        verbs=[
            Verb("fan", "care", on="slot", label="Fan the canopy", when=lambda c: "The canopy fans." if c.v["fanned"] else None,
                 tip="Dry air off the leaves: half a degree less."),
            Verb("gall", "care", on="slot", label="Give a gall of ease", cap_gh=1, when=lambda c: _gall_why(c),
                 tip="A knot of the tree's own sap, broken where she can breathe it: one degree less, over two hours."),
            Verb("skip", "care", on="slot", label="Skip her dose", when=lambda c: None if c.v["due"] else "No dose is due.",
                 tip="The course waits three days."),
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=ArgSpec.keys("help", "hold", "name", "look", "breathe")),
            Verb("tap", "care", on="slot", label="Tap the chair", fx="tap", arg=ArgSpec.keys("hope", "together", "wait")),
            Verb("ret", "release", on="slot", label="Return the plasma",
                 when=lambda c: "Nothing to return." if c.v["pml"] <= 1.0 else "It is running back." if c.v["back"] else None),
            Verb("withdraw", "release", on="slot", label="Withdraw the line", hold=1.0,
                 when=lambda c: "No line is in her." if not c.v["line"] else None if c.v["pml"] <= 1.0 else "Return the plasma first."),
            Verb("free", "release", on="slot", label="Unbind her", fx="free", when=lambda c: "Withdraw the line first." if c.v["line"] else None),
            Verb("latch", "sabotage", label="Latch the branch", hold=1.0, effect="(step)", when=lambda c: T.WHY["latched"] if c.v["latch"] else None),
            Verb("pin", "sabotage", label="Drive the bone pin", hold=2.0, effect="(step)", noise=("scrape", 0.25),
                 when=lambda c: "Latch the branch first." if not c.v["latch"] else T.WHY["latched"] if c.v["pinned"] else None),
            Verb("glyph", "sabotage", label="Turn the lock glyph", effect="jam", alarm=Alarm(found=0.05),
                 when=lambda c: "Drive the pin first." if not c.v["pinned"] else T.WHY["latched"] if c.v["bound"] else None),
            Verb("drain", "sabotage", label="Drain the thorns", effect="stock_spoil:towndust:2", alarm=Alarm(found=0.05),
                 when=lambda c: None if c.v["ch"] >= 1 else "The thorns are empty.", tab="tamper"),
            Verb("flood", "sabotage", label="Flood the column", effect="stock_spoil:serum:session", alarm=Alarm(found=0.05),
                 when=lambda c: None if c.v["pressing"] or c.v["load"] >= 0.05 else "No press is running.", tab="tamper"),
            Verb("vials", "loot", label="Take serum vials", effect="take:serum_vial:3", when=lambda c: None if c.v["vials"] >= 1 else "No vials on the rack.")],
        seqs=[Seq("out", "release", on="slot", label="Free her", steps=[
                  Step("ret", done=lambda v: v["pml"] <= 1.0 and not v["pressing"], run=lambda v: v["back"] and v["pml"] > 1.0,
                       prog=lambda v: 1.0 - v["pml"] / HELD_ML),
                  Step("withdraw", done=lambda v: not v["line"], ready=lambda v: v["pml"] <= 1.0, why="Return the plasma first."),
                  Step("free", done=lambda v: v["occ"] is None, ready=lambda v: not v["line"], why="Withdraw the line first.")]),
              Seq("bind", "sabotage", on="device", label="Bind the thorns", steps=[
                  Step("latch", done=lambda v: v["latch"]),
                  Step("pin", done=lambda v: v["pinned"], ready=lambda v: v["latch"], why="Latch the branch first."),
                  Step("glyph", done=lambda v: v["bound"], ready=lambda v: v["pinned"], why="Drive the pin first.")])],
        locks=[Lock("bind", "match", label="The bind glyph", n=3, k=6, verb="glyph", found=0.05, tab="tamper",
                    ok_text="The glyph turns over. The boughs lock where they hang.", bad_text="The pin springs back.")],
        override="Spring the chair", overload=True, hive_verbs=("restart", "retune", "unjam", "refill", "elute"),
        toll={"temp": "fn:temp", "flow": "p.flow", "pressing": "fn:pressing", "dose_due": "fn:coming"},
        states={"dosing": ("dosing", 2), "burning": ("burning", 2), "pressing": ("pressing", 1), "watching": ("watching", 0), "bound": ("bound", 1)},
        cos=[Cos("ember", "color", "Root ember hue", "#ff5a1a"), Cos("leaf", "range", "Leaf glow", 0.5, lo=0, hi=1, step=0.05)],
        presets={"Hive": {"ember": "#ff5a1a", "leaf": 0.5}, "Coal": {"ember": "#c04020", "leaf": 0.3}},
        logs={"dose": "A dose for {name}", "press": "Pressed: {n} doses", "reaction": "A reaction: she is barred", "skip": "{name} passed over: the course waits"},
        exposure=("fever", "plasma_ml", "dose"), procedure=("st.press", "s.py"))


_VISIT = {"dose": "a dose, and its fever", "press": "the press", "rest": "nothing more"}


_BARE = [0.0] * 12
_SEEN = {}                          # dev id -> (what the two curves were drawn from, the curves): drawn again when that changes (never saved)


def _curves(dev, v, d, gate, pf, flow, now):
    """The panel's two curves: her fever over the next six hours if nobody touches anything, and her titre by the day."""
    key = (int(now / 5.0), v and (v["nid"], v["mode"], v["td"] is None, v["gd"], round(v["sap"] + v["air"], 1)), gate["bough"], round(pf, 1), flow,
           tuple(d.get("ts") or ()), d.get("k"), d.get("kt"), gate["ch"])
    old = _SEEN.get(dev.get("id"))
    if old is not None and old[0] == key:
        return old[1]
    cur = {"pts": [], "now": 0}
    if v is not None:
        vv = dict(v)
        for i in range(7):
            cur["pts"].append([i, round(37.0 + vv["f"], 2)])
            if i < 6:
                advance(vv, 1.0, gate, pf, flow, 0.0, 0.0)
    titre = PM.titre_curve(d.get("ts") or [], now)
    if f_(d.get("k"), 1.0) < 1.0:                                       # (from today on: what the press left, growing back after a dose)
        titre["pts"] = [[a, round(b * left_of(d, now + (a - titre["now"]) * DAY), 3) if a >= titre["now"] else b] for a, b in titre["pts"]]
    if len(_SEEN) > 256:
        _SEEN.clear()
    _SEEN[dev.get("id")] = (key, (cur, titre))
    return cur, titre


def _gall_why(c):
    if (c.v["temp"] or 37.0) <= 37.2:
        return "She is not feverish."
    gt = c.v["gt"]
    return T.WHY["cap"] if gt is not None and c.now - f_(gt, -1e9) < 2.0 * GH else None


def _given(H, nid):
    return str(H.name_of(nid) or "someone").split()[0]


def _days(t, now):
    if t is None:
        return "none"
    h = (f_(t) - now) / GH
    if abs(h) < 12.0:
        return "now"
    d = max(1, int(abs(h) / 24.0 + 0.5))
    return ("in %d day%s" if h > 0 else "%d day%s ago") % (d, "" if d == 1 else "s")


def _next(d, v, now):
    if d.get("bar"):
        return "never"
    if v["mode"] == "dose" and v["td"] is None:
        return "now"
    if int(f_(d.get("n"))) >= COURSE_N:
        return "the course is over"
    h = COURSE_H - waited(d, now)
    return "any day" if h <= 0 else _days(now + max(h, 12.0) * GH, now)
