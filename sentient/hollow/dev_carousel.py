"""The Grading Carousel (plan WP-D3.1): six women stand on a wheel, their backs to six ribbed plates, and the wheel carries each of
them past the hive's six questions - weight, blood, breath, nerve, bone, band.  What it learns is her ledger entry, each reading as
sure as the dial and the dwell that took it; the Cantor sends her on by it.

The wheel is ONE number, the phase (proc.ph: swings turned since it was built).  Its whole part is st.k, the station the first
plate stands at; a woman's progress is the phase now less the phase she came at, six swings a grading.  Everything the wheel does to
anyone is an integral over the phase (_press), cut where a station ends, so a far step of a game day and a day of near ticks agree.

What turns it: the Stair's torque.  Under a torque of 0.3 it moves at a third of the pace, and only with a Keeper's weight on the
capstan bar (the chore `turn`; out of your sight the hive leans on it by itself); in your sight with no Keeper there it stands.

What she can do: falter.  Shallow breath, a slack grip and a steady stare at the wrong lamp cost her stamina, voice and nerve
readings a third of their worth, and the hive sends her somewhere by a number she chose.
"""
import math
import zlib

from ..core.rng import clamp
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from . import panel_math as PM
from .devices import Kind, ache, hive_hand, lower_end, register, sense
from .dev_basic import from_spec
from .dev_cradle import f_, fx, med_of, sm_med, tell, unseen
from .panel import Alarm, Cos, Dial, Seq, Step, Verb
from .panel import Wd as W

GH, DAY = PM.GAME_HOUR, PM.GAME_DAY
ROW = KS.spec("carousel")
STATIONS = ("plate", "lancets", "horn and grip", "bell", "pane", "bander")
WEIGHT, LANCET, HORN, BELL, PANE, BAND = range(6)
SWINGS_GH = 6.0                         # swings a game hour at the hive's pace: six stations, one game hour
SLOW, TORQUE_MIN = 1.0 / 3.0, 0.3       # hand-turned: a third of the pace, when the line shaft gives less than this
HAND_S = 60.0                           # clock s a Keeper's lean on the capstan lasts
LONGEST_GH = 3.5                        # no grading is planned longer than this
SWING_S = 4.0                           # clock s the wheel takes to swing to rest once the ratchet is locked
SPO2_LOW, SPO2_DROP = 94.6, 3.4         # the breath horn: how far her oxygen may dip (it opens by itself at the row's 94)
STRAIN = ROW["med"]["strain"]           # the grip bulb
FALTER_K, FALTER_BG = 0.35, ROW["mind"]["bg"]["falter"]
STALE_S = (3.0 * DAY, 2.0 * DAY)        # a ledger entry's life (an archive hive's)
MAG, MAG_GH = 12.0, 0.75                # the bander's magazine, and the bands it grows a game hour
SPARES = 6                              # what a Drone carries off to a Tally
LOOT_DAY = 4                            # spare bands a player finds a game day
STATION_WORD = ("weighed", "blood", "breath", "nerve", "bone", "band")
DOING = ("The disc under her feet dips and settles: her weight, her height, the span of her shoulders.",
         "A cup closes on her fingertips: five drops climb five glass threads.",
         "The horn waits a hand from her mouth and asks for one long breath; the bulb asks for her grip.",
         "Behind her head a clapper swings. It will not say when.",
         "A pane of light stands beside her: her bones, her vessels, her heart and lungs at work.",
         "A clamp lays a soft band over her sleeve, and somewhere a vial lights.")
GATES = ("ward", "blood", "quiet", "works", "atelier", "rest")
GATE_LABEL = {"ward": "ward", "blood": "blood", "quiet": "quiet", "works": "works", "atelier": "atelier", "rest": "rest"}
# which of the hub's six gates leads to a kind (the halls' own directions); what is not here goes by the works gate
GATE_OF = dict([(k, "blood") for k in ("orrery", "spinneret", "thorn", "bellows", "bloom", "inmost", "frame", "organ", "cocoon", "maw")]
               + [(k, "rest") for k in ("orchard", "arbour", "cradle", "berth", "somnarium", "consoler", "vine")]
               + [(k, "quiet") for k in ("murmur", "vigil", "mindseye", "lattice", "ganglion", "echo", "memory")]
               + [(k, "atelier") for k in ("mimic", "lexicon", "mirrorhands", "palate")] + [("shelfward", "ward")])
READS = ("hb", "plt", "plasma", "titre", "tone", "hush")
NEWCOMER = {"towndust": 0.2, "reflex": 0.04, "anatomy": 0.06}  # what one new subject leaves
FRESH = {"id": None, "p0": 0.0, "p": 0.0, "dw": [0.0] * 6, "q": [0.0] * 6, "rd": [0.0] * 6, "tru": None, "cuff": True, "done": False}
PRESSED = {"stamina": HORN, "voice": HORN, "nerve": BELL}       # what she can falter at, and the station that reads it


def _rec():
    return {k: list(v) if isinstance(v, list) else v for k, v in FRESH.items()}


def _hash01(*parts):
    """A number 0..1 of the words: the same near and far, today and after a reload."""
    return (zlib.crc32("|".join(str(p) for p in parts).encode()) & 0xFFFFFF) / float(0x1000000)


def _first(name):
    return str(name or "someone").split()[0]


def _stat(d, k, dflt=0.5):
    return clamp(f_((d or {}).get(k), dflt))


def truths(n, sm, nid):
    """What a patient, honest wheel would read of her: build, stamina, voice, nerve, mind (0..1).  From herself in the world; out
    of it from what the index says of her, and an even guess for the rest (no record is opened for a grading)."""
    if n is not None:
        s, t, sk = n.stats, n.tags, n.skills
        b = getattr(n, "body", None)
        h, m = f_(getattr(b, "height", 1.65), 1.65), f_(getattr(b, "mass", 60.0), 60.0)
        return {"build": clamp(0.5 * (h - 1.45) / 0.45 + 0.5 * (m - 42.0) / 46.0),
                "stamina": clamp(0.5 * _stat(s, "endurance") + 0.3 * _stat(s, "strength") + 0.2 * _stat(s, "agility")),
                "voice": clamp(0.5 * _stat(s, "charisma") + 0.5 * _stat(sk, "singing", _stat(sk, "music", 0.3))),
                "nerve": clamp(0.4 * _stat(s, "courage") + 0.3 * _stat(s, "self_control") + 0.2 * _stat(s, "willpower")
                               + 0.1 * _stat(t, "calm", 0.3)),
                "mind": clamp(0.6 * _stat(s, "intelligence") + 0.2 * _stat(s, "perception")
                              + 0.2 * max(_stat(t, "curious", 0.0), _stat(t, "intellectual", 0.0)))}
    sm = sm or {}
    g = lambda k: 0.3 + 0.4 * _hash01(nid, k)
    return {"build": g("build"), "stamina": g("stamina"), "voice": g("voice"), "mind": g("mind"),
            "nerve": clamp(0.4 * f_(sm.get("courage"), 0.5) + 0.3 * f_(sm.get("sc"), 0.5) + 0.3 * g("nerve"))}


def gate_of(kind):
    return GATE_OF.get(kind, "works")


@from_spec
class Carousel(Kind):
    kind = "carousel"

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self._run = {}                  # what one stretch of the wheel leaves for the next hook of the same turn (never saved)

    def _rt(self, dev):
        """This device's running notes: seg [t0, t1, phase0, phase1, stop], the pace over it, the bands it could not hold."""
        got = self._run.get(id(dev))
        if got is None or got["dev"] is not dev:
            if len(self._run) > 64:
                self._run.clear()
            got = self._run[id(dev)] = {"dev": dev, "seg": None, "r": 0.0, "spill": 0.0}
        return got

    # ------------------------------------------------------------------------------------------------ its state
    def st0(self, dev):
        dev.setdefault("tray", {}).setdefault("census", 9.0)
        return {"k": 0, "tq": 0.5, "act": 0, "mute": 0, "pane": 0, "jam": 0, "lock": 0}

    def _proc(self, dev):
        pr = dev.setdefault("proc", {})
        if "ph" not in pr:                                      # (what a hand has set already stays)
            for k, v in {"ph": 0.0, "pt": None, "rate": 0.0, "run": False, "halt": False, "halt_ph": None, "s": [], "bt": [],
                       "day": -1, "today": {}, "loot": []}.items():
                pr.setdefault(k, v)
        if pr.get("halt") and pr.get("halt_ph") is None:        # (halted by whatever hand: the next station is where it stops)
            pr["halt_ph"] = math.ceil(f_(pr["ph"]) - 1e-9)
        return pr

    def look(self, dev, slot):
        """A place's record for reading (vals, exposure, exit_t: nothing is written)."""
        s = (dev.get("proc") or {}).get("s") or ()
        occ = dev.get("occ") or ()
        r = s[slot] if isinstance(slot, int) and 0 <= slot < len(s) else None
        nid = occ[slot] if isinstance(slot, int) and 0 <= slot < len(occ) else None
        return r if isinstance(r, dict) and r.get("id") == nid and nid else dict(FRESH, id=nid, p0=self.phase(dev), p=self.phase(dev))

    def place(self, dev, slot, nid=None):
        """The same for writing: a fresh record for whoever stands there now."""
        pr = self._proc(dev)
        while len(pr["s"]) <= slot:
            pr["s"].append(_rec())
        occ = dev.get("occ") or ()
        nid = nid or (occ[slot] if slot < len(occ) else None)
        r = pr["s"][slot]
        if r.get("id") != nid:
            r = pr["s"][slot] = _rec()
            r.update(id=nid, p0=pr["ph"], p=pr["ph"])
        return r

    def body_at(self, dev, slot, n=None):
        """On the wheel: her plate's place at the first station's phase (n None: the geometry the tile carries), or where the
        wheel has carried it (n: whoever stands there now)."""
        w = dev.get("wheel") or [dev["a"][0] + 0.5, dev["a"][1], dev["a"][2] + 0.5]
        sc = dev.get("sc")
        if isinstance(sc, list) and 0 <= slot < len(sc):
            x, z = sc[slot][0] + 0.5 - w[0], sc[slot][2] + 0.5 - w[2]
            a, r = math.atan2(z, x), math.hypot(x, z)
        else:
            a, r = slot * math.pi / 3.0 + (int(f_(dev.get("f"))) & 3) * math.pi / 2.0, 2.6      # (turned with the anchor)
        if n is not None:
            a += int(f_((dev.get("st") or {}).get("k"))) * math.pi / 3.0
        c, s = math.cos(a), math.sin(a)
        return [w[0] + r * c, dev["a"][1] + 0.32, w[2] + r * s], math.atan2(-c, -s)

    # ------------------------------------------------------------------------------------------------ the wheel
    def phase(self, dev, t=None):
        """The phase at a clock time in the last stretch the wheel was moved over (None: now)."""
        pr = dev.get("proc") or {}
        ph = f_(pr.get("ph"))
        rt = self._rt(dev)
        seg = rt["seg"]
        if t is None or not seg or t >= seg[1] or seg[3] != ph:
            return ph
        t0, t1, p0, p1, stop = seg
        r = rt["r"]
        return min(p1, p0 + r * max(0.0, min(t, stop) - t0) / GH)

    def pace(self, H, hive, dev, now=None):
        """Swings a game hour the wheel would make with somebody on it (0: it stands), and why: "ok", "hand", or what holds it."""
        st, pr = dev.get("st") or {}, dev.get("proc") or {}
        if not ECO.running(dev):
            return 0.0, "jam" if dev.get("jam") else "stopped"
        if st.get("lock"):
            return 0.0, "lock"
        if pr.get("halt") and f_(pr.get("ph")) >= f_(pr.get("halt_ph")) - 1e-9:
            return 0.0, "halt"
        for nid in dev.get("occ") or ():
            n = H.s.npcs.active.get(nid) if nid else None
            if n is not None and getattr(n.body, "unconscious", False):
                return 0.0, "faint"
        pf = f_(ECO.power_factor(hive, dev), 1.0)
        if pf <= 0.0:
            return 0.0, "dark"
        r = SWINGS_GH * f_(dev.get("mx"), 1.0) * pf
        if f_(ECO.level(hive, "torque", dev), 0.5) >= TORQUE_MIN:
            return r, "ok"
        now = H.now() if now is None else now
        if pr.get("hand_t") is not None and 0.0 <= now - f_(pr["hand_t"]) <= HAND_S or unseen(H, dev):
            return r * SLOW, "hand"
        return 0.0, "idle"

    def _stop_t(self, H, dev, pr, t0, r):
        """When the wheel has nobody left to turn for: the last grading's finish, or her session's end if sooner."""
        stop = t0
        for i, nid in enumerate(dev.get("occ") or ()):
            if not nid:
                continue
            p = self.place(dev, i, nid)
            if p["done"]:
                continue
            t = t0 + max(0.0, 6.0 - (pr["ph"] - p["p0"])) / r * GH
            end = self._end(H, dev, nid)
            stop = max(stop, t if end is None else min(t, end))
        if pr.get("halt"):
            stop = min(stop, t0 + max(0.0, f_(pr.get("halt_ph")) - pr["ph"]) / r * GH)
        return stop

    @staticmethod
    def _end(H, dev, nid):
        n = H.s.npcs.active.get(nid)
        ah = (n.d.get("ahold") if n is not None else (H.s.npcs.index.get(nid) or {}).get("taken")) or {}
        e = ah.get("end_t")
        return f_(e) if e is not None else None

    def advance(self, H, hive, dev, now, dtc=0.0):
        """The wheel moved on to `now` (once: a second call at the same time does nothing)."""
        pr, st = self._proc(dev), dev.setdefault("st", {})
        if pr["pt"] is None:
            pr["pt"] = now - max(0.0, dtc)
        r, why = self.pace(H, hive, dev, now)
        t0 = pr["pt"]
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid:
                self.place(dev, i, nid)
        turning = False
        if now > t0:
            p0 = pr["ph"]
            stop = min(now, self._stop_t(H, dev, pr, t0, r)) if r > 0 else t0
            pr["ph"] = p0 + r * max(0.0, stop - t0) / GH
            if pr.get("halt") and abs(pr["ph"] - f_(pr.get("halt_ph"))) < 1e-9:
                pr["ph"] = float(pr["halt_ph"])
            rt = self._rt(dev)
            rt["seg"], rt["r"] = [t0, now, p0, pr["ph"], stop], r
            pr["pt"] = now
            turning = pr["ph"] > p0
            if int(pr["ph"]) != int(p0):
                pr["sw_t"] = stop - ((pr["ph"] - int(pr["ph"])) / r * GH if r > 0 else 0.0)     # (a halt met by a rounding)
        pr["rate"], pr["why"] = r, why
        if pr.get("hand") and not 0.0 <= now - f_(pr.get("hand_t")) <= 0.5 * HAND_S:
            pr["hand"] = False                                  # (the next Keeper is called while this one's push still turns it)
        pr["run"] = bool(turning or (r > 0 and any(o and not self.look(dev, i)["done"] for i, o in enumerate(dev.get("occ") or ()))))
        k = int(pr["ph"]) % 6
        act = pane = 0
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid and not self.look(dev, i)["done"]:
                s = (i + k) % 6
                act |= 1 << s
                pane = 1 if s == PANE else pane
        st.update(k=k, tq=round(f_(ECO.level(hive, "torque", dev), 0.5), 2), act=act, pane=pane)

    def _done_t(self, dev, p, now):
        """The clock time her sixth station ended, in the stretch just turned."""
        rt = self._rt(dev)
        seg, goal = rt["seg"], p["p0"] + 6.0
        if not seg or rt["r"] <= 0 or not seg[2] <= goal <= seg[3] + 1e-6:
            return now
        return min(now, seg[0] + (goal - seg[2]) / rt["r"] * GH)

    def _strength(self, H, dev):
        """How sure a full dwell at each station is (0..1): the dials' own settings (panel_math's projection)."""
        c = (PM.proj_carousel(self._dials(dev)) or {}).get("conf") or {}
        mute = bool((dev.get("st") or {}).get("mute"))
        return [1.0, f_(c.get("lancet"), 1.0), f_(c.get("horn"), 1.0), 0.0 if mute else f_(c.get("bell"), 1.0), 1.0, 1.0]

    def _dials(self, dev):
        return {k: f_(P.dial(dev, k), d) for k, d in (("lancet", 5.0), ("horn", 1.0), ("grip", 1.0), ("bell", 1.0))}

    def _press(self, H, hive, dev, slot, nid, n, med, ah, t):
        """Her passage up to clock time t: the one place the wheel touches her record - near and far.  Returns the stations she
        came to in this stretch."""
        p = self.place(dev, slot, nid)
        if p["done"]:
            return []
        falter = FALTER_BG if ah is None else clamp(f_(ah.get("falter")))
        if p["tru"] is None:
            p["tru"] = {k: round(v, 4) for k, v in truths(n, H.s.npcs.index.get(nid), nid).items()}
        a, b = p["p"], min(self.phase(dev, t), p["p0"] + 6.0)
        w, grip, came = self._strength(H, dev), self._dials(dev)["grip"], []
        while a < b - 1e-12:
            e = min(b, math.floor(a + 1e-9) + 1.0)
            i = (slot + int(math.floor(a + 1e-9))) % 6
            d = e - a
            if p["dw"][i] <= 0.0:
                came.append(i)
            p["dw"][i] += d
            p["q"][i] += d * w[i]
            p["rd"][i] += d * (1.0 - FALTER_K * falter)     # (how much of herself she lets be read, turn by turn)
            if i == HORN and f_(med.get("strain")) < STRAIN["cap"]:
                med["strain"] = min(STRAIN["cap"], f_(med.get("strain")) + STRAIN["in"] * grip * d)
            a = e
        p["p"] = max(p["p"], b)
        return came

    # ------------------------------------------------------------------------------------------------ her passage
    def session_s(self, H, hive, dev, slot, med):
        r, _ = self.pace(H, hive, dev)
        if r <= 0.0:
            r = SWINGS_GH if f_(ECO.level(hive, "torque", dev), 0.5) >= TORQUE_MIN else SWINGS_GH * SLOW
        return min(LONGEST_GH, 6.0 / r) * GH + 2.0              # (two seconds to be read out and told off to a gate)

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        self.advance(H, hive, dev, now)
        pr = self._proc(dev)
        while len(pr["s"]) <= slot:
            pr["s"].append(_rec())
        pr["s"][slot] = _rec()
        self.place(dev, slot, n.id)["tru"] = {k: round(v, 4) for k, v in truths(n, None, n.id).items()}
        ah["st"] = (slot + int(pr["ph"])) % 6

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        self.advance(H, hive, dev, now)
        pr, b, ev = self._proc(dev), n.body, []
        k0 = ah.get("st")
        for i in self._press(H, hive, dev, slot, n.id, n, med_of(n), ah, now):
            ev += self._arrive(H, hive, dev, slot, n, i, now)
        s = ah["st"] = (slot + int(pr["ph"])) % 6
        p = self.place(dev, slot)
        if s != k0 or "stk" not in ah:                          # (the wheel carried her: where she stands moves with it)
            at, yaw = self.body_at(dev, slot, n)
            ah["at"], ah["yaw"], ah["stk"] = [round(v, 3) for v in at], round(yaw, 4), 1
        if s == HORN and pr["rate"] > 0 and not p["done"]:
            low = max(SPO2_LOW, 98.0 - SPO2_DROP * self._dials(dev)["horn"])
            if b.spo2 > low:
                b.spo2 = max(low, b.spo2 - 0.5 * dtc)
        still = pr["why"] in ("halt", "lock", "idle", "faint")
        if still and not ah.get("still") and not p["done"]:
            ev.append("still")
        ah["still"] = still
        if not p["done"] and p["p"] - p["p0"] >= 6.0 - 1e-6:
            self._finish(H, hive, dev, slot, n.id, n, n.d.setdefault("med", {}), self._done_t(dev, p, now))
            lower_end(H, n.id, math.floor(now * 10.0) / 10.0)
            ev.append("gate")
        tell(H, dev, ROW["st"])
        return ev

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Spared by the floor: the wheel carries her on, and what passes her meanwhile asks and learns nothing."""
        self.advance(H, hive, dev, now)
        p = self.place(dev, slot, n.id)
        if not p["done"]:
            p["p"] = max(p["p"], min(self.phase(dev, now), p["p0"] + 6.0))
        return []

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        if (dev.get("proc") or {}).get("pt") is None or now > f_(dev["proc"]["pt"]):
            self.advance(H, hive, dev, now)
        med = sm_med(sm)
        self._press(H, hive, dev, slot, nid, None, med, None, now)
        p = self.place(dev, slot, nid)
        if not p["done"] and p["p"] - p["p0"] >= 6.0 - 1e-6:
            self._finish(H, hive, dev, slot, nid, None, med, self._done_t(dev, p, now))
            lower_end(H, nid, math.floor(now * 10.0) / 10.0)

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        """Her time is up with stations still to come (halted, slowed): what was read is all the hive learns of her."""
        p = self.place(dev, slot, nid)
        if not p["done"]:
            med = n.d.setdefault("med", {}) if n is not None else sm_med(sm)
            self._press(H, hive, dev, slot, nid, n, med, (n.d.get("ahold") if n is not None else None), now)
            self._finish(H, hive, dev, slot, nid, n, med, now)

    def _arrive(self, H, hive, dev, slot, n, i, now):
        """A station closes on her: what she feels of it, and its word for her mind."""
        b, name = n.body, _first(H.name_of(n.id))
        if i == WEIGHT:
            return ["weigh"]
        if i == LANCET:
            v = 0.2 * self._dials(dev)["lancet"] / 5.0
            sense(b, "l_hand", "pain", v, "the lancet cup")
            ache(b, "l_hand", 0.15 * self._dials(dev)["lancet"] / 5.0)
            return ["lancet"]
        if i == HORN:
            return ["horn"]
        if i == BELL:
            if (dev.get("st") or {}).get("mute"):
                return []
            fx(H, {"t": "fx", "kind": "hollow_startle", "pos": self.body_at(dev, slot, n)[0], "slot": slot, "dev": dev["id"]},
               self.body_at(dev, slot, n)[0])
            H.devices.log(dev, "startle", name=name, s=round(3.0 + 20.0 * (1.0 - f_((self.look(dev, slot)["tru"] or {}).get("nerve"), 0.5)), 1))
            return ["bell"]
        if i == PANE:
            return ["pane"]
        return ["bander"] if self._band(H, hive, dev, n.id, n.d, H.s.npcs.index.get(n.id), now) else []

    def _band(self, H, hive, dev, nid, d, sm, now):
        """A band closed over her sleeve, a vial lit in the Tally: one from the magazine.  One she wears already is only read."""
        from .dev_maw import band_record
        if not isinstance(hive.get("census"), dict) or not isinstance(sm, dict):
            return False
        rec = d if d is not None else sm
        old = (rec.get("med") or {}).get("band")
        have = f_((dev.get("tray") or {}).get("census"))
        new = not old or str(old) not in hive["census"]
        if new and have < 1.0:
            return False
        band = band_record(hive, rec, nid)
        if rec is not sm:
            band_record(hive, sm, nid)
        if new:                             # (what the full magazine could not hold this turn grows into the gap)
            rt = self._rt(dev)
            back = min(1.0, rt["spill"])
            rt["spill"] -= back
            dev["tray"]["census"] = have - 1.0 + back
        was = hive["census"].get(str(band))
        hive["census"][str(band)] = {"nid": nid, "col": 0, "deck": dev.get("deck", 1), "dev": dev["id"],
                                     "pos": [round(f_(v), 1) for v in self.body_at(dev, 0)[0]], "t": round(now, 1),
                                     "dim": bool((was or {}).get("dim"))}
        return new

    # ------------------------------------------------------------------------------------------------ what it learns
    def _finish(self, H, hive, dev, slot, nid, n, med, now):
        """The ledger entry.  A test's confidence is its dwell x its dial; one under a half is no reading (None: the hive takes
        the population's mean, F-10).  c, the entry's own, is the mean of the four the dials steer."""
        p, pr = self.place(dev, slot, nid), self._proc(dev)
        p["done"] = True
        led = hive.get("ledger")
        if not isinstance(led, dict):
            return
        old, tru = led.get(nid) if isinstance(led.get(nid), dict) else None, p["tru"]
        grip = p["dw"][HORN] * self._dials(dev)["grip"]
        cf = {"build": p["q"][WEIGHT], "stamina": 0.5 * (p["q"][HORN] + grip), "voice": p["q"][HORN], "nerve": p["q"][BELL],
              "mind": p["dw"][PANE], "blood": p["q"][LANCET]}
        shown = {key: p["rd"][i] / p["dw"][i] for key, i in PRESSED.items() if p["dw"][i] > 0}
        g, raw = {}, {}
        for key in KS.GRADES:
            v = f_(tru.get(key), 0.5) * shown.get(key, 1.0) + (1.0 - clamp(cf[key])) * 0.3 * (_hash01(nid, key, int(now // DAY)) - 0.5)
            raw[key] = round(clamp(v), 3)
            g[key] = raw[key] if cf[key] >= 0.5 else None
        c = round(clamp((cf["blood"] + cf["voice"] + grip + cf["nerve"]) / 4.0), 3)
        e = {"bt": ("O", "A", "B", "AB")[int(_hash01(nid, "bt") * 3.999)] if cf["blood"] > 0 else None, "marrow": None, "hyg": None,
             "g": dict(g, c=c), "cf": {k: round(clamp(v), 3) for k, v in cf.items()}, "t": round(max(0.1, now), 1),
             "sus": bool((old or {}).get("sus"))}
        for key in READS:
            e[key] = round(f_(med.get(key), KS.MED_DEFAULTS[key]), 3) if cf["blood"] >= 0.5 else None
        if cf["blood"] >= 0.5:
            e["marrow"] = round(clamp((f_(med.get("bone"), 1.0) - 0.6) / 0.4), 3)
            e["hyg"] = round(f_(getattr(getattr(n, "body", None), "hygiene", 0.8), 0.8), 3)
        if old and f_(old.get("t")) > 0 and now - f_(old["t"]) < STALE_S[0]:
            og = old.get("g") if isinstance(old.get("g"), dict) else {}
            if f_(og.get("c")) >= 0.5 and c >= 0.5 and n is not None:
                off = [k for k in ("stamina", "voice", "nerve") if og.get(k) is not None and g[k] is not None and g[k] < og[k] - 0.15]
                if len(off) >= 2:                               # (a second reading that disagrees: she held back - 5.11)
                    from . import cantor
                    cantor.note(hive, nid, "falter", now=now)
                    e["sus"] = True
        if old is None or c >= 0.5 or f_((old.get("g") or {}).get("c")) < 0.5 or now - f_(old.get("t")) >= STALE_S[0]:
            led[nid] = e                                        # (a poor reading never replaces a good fresh one)
            grade = dict({k: (g[k] if g[k] is not None else 0.5) for k in KS.GRADES}, t=e["t"], sus=e["sus"])
            med["grade"] = grade
            sm = H.s.npcs.index.get(nid)
            if n is not None and isinstance(sm, dict) and isinstance(sm.get("med"), dict):
                sm["med"]["grade"] = dict(grade)
        if n is None:
            if p["dw"][BAND] > 0:
                self._band(H, hive, dev, nid, None, H.s.npcs.index.get(nid), now)
        if old is None:                                         # (a new subject: what the hive learns from her of everyone)
            if p["dw"][LANCET] > 0:
                ECO.put(hive, "towndust", NEWCOMER["towndust"], dev)
            if p["q"][BELL] > 0:
                ECO.learn(hive, "reflex", NEWCOMER["reflex"] * clamp(p["q"][BELL]))
            bt = "%d%d" % (int(tru["build"] * 5.0), int(tru["stamina"] * 3.0))
            if p["dw"][PANE] > 0 and bt not in pr["bt"]:
                ECO.learn(hive, "anatomy", NEWCOMER["anatomy"] * clamp(p["dw"][PANE]))
            pr["bt"] = (pr["bt"] + [bt])[-20:]
        gate = self.gate(H, hive, nid)
        day = int(now // DAY)
        if pr["day"] != day:
            pr["day"], pr["today"] = day, {}
        pr["today"][gate] = pr["today"].get(gate, 0) + 1
        H.devices.log(dev, "graded", name=_first(H.name_of(nid)), gate=GATE_LABEL[gate])

    def bound(self, H, hive, nid):
        """The kind she is bound for: the Cantor's own order for her, else the hall her best reading speaks for; (kind, sure)."""
        for lst in (hive.get("orders"), hive.get("moves")):
            for o in lst or ():
                if isinstance(o, dict) and o.get("id") == nid:
                    dv = (hive.get("devices") or {}).get(o.get("to") or o.get("dev")) or {}
                    if dv.get("kind") and dv["kind"] != self.kind:
                        return dv["kind"], True
        g = ((hive.get("ledger") or {}).get(nid) or {}).get("g") or {}
        have = {d.get("kind") for d in (hive.get("devices") or {}).values()}
        best = sorted(((f_(g.get(k), 0.0), k) for k in KS.GRADES if g.get(k) is not None), reverse=True)
        ways = {"build": ("orrery", "frame"), "stamina": ("stepmill", "dynamo"), "voice": ("lung", "organ"),
                "nerve": ("inmost", "vigil"), "mind": ("lattice", "loom")}
        for v, k in best:
            for kd in ways[k]:
                if kd in have:
                    return kd, False
        return "shelfward", False

    def gate(self, H, hive, nid):
        return gate_of(self.bound(H, hive, nid)[0])

    def eco_units(self, hive, dev, res, occ_list):
        """Grading is an event (_finish makes its things); only the shaft's torque is drawn, by every plate that turns."""
        pr = dev.get("proc") or {}
        if res != "torque" or not pr.get("run") or pr.get("why") != "ok":
            return 0.0
        return float(sum(1 for o in occ_list if not o.get("failing")))

    # ------------------------------------------------------------------------------------------------ the hive's turn
    def work(self, H, hive, dev, dtc, now):
        self.advance(H, hive, dev, now, dtc)
        tray = dev.setdefault("tray", {})
        have = f_(tray.get("census"))
        if ECO.running(dev):
            want = have + MAG_GH * dtc / GH
            tray["census"] = max(have, min(MAG, want))
            self._rt(dev)["spill"] = max(0.0, want - max(have, MAG))
        from .dev_cradle import shown
        return shown(dev, ROW["st"])

    def turn(self, H, hive, dev, by=None, push=True):
        """A Keeper's weight on the capstan bar."""
        if not hive_hand(H, hive, by) or not ECO.running(dev) or f_(ECO.level(hive, "torque", dev), 0.5) >= TORQUE_MIN \
                or not any(dev.get("occ") or ()):
            return False
        now = H.now()
        pr = self._proc(dev)
        self.advance(H, hive, dev, now)
        if now - f_(pr.get("hand_t"), -1e18) > HAND_S:
            H.devices.log(dev, "handturn")
        pr["hand_t"], pr["hand"] = round(now, 1), True
        return True

    def restart(self, H, hive, dev, by=None, push=True):
        """The ratchet freed, the cuffs closed again by its lever, the wheel let go."""
        if not hive_hand(H, hive, by) or dev.get("broken") or dev.get("jam"):
            return False
        pr, st = self._proc(dev), dev["st"]
        if not (pr.get("halt") or st.get("lock") or not ECO.running(dev)):
            return False
        self.advance(H, hive, dev, H.now())
        pr.update(halt=False, halt_ph=None, lock_t=None)
        st["lock"] = 0
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid:
                self.place(dev, i)["cuff"] = True
        ECO.resume(dev, by, hive=hive)
        if push:
            H.devices.touch(dev, now=True)
        return True

    def unjam(self, H, hive, dev, by=None, push=True):
        if not hive_hand(H, hive, by) or dev.get("broken") or not dev.get("jam"):
            return False
        ECO.resume(dev, by, hive=hive)
        dev["st"]["jam"] = 0
        if push:
            H.devices.touch(dev, now=True)
        return True

    def retune(self, H, hive, dev, by):
        """The Wright's round: the dials back, the clapper's wrap cut away."""
        if not hive_hand(H, hive, by):
            return False
        did = bool(P.retune(H, hive, dev, by))
        if dev["st"].get("mute"):
            dev["st"]["mute"] = 0
            did = True
        return did

    def service(self, H, hive, dev, by=None, push=True):
        if not hive_hand(H, hive, by):
            return False
        self.retune(H, hive, dev, by)
        dev["p_low"] = False
        dev["svc_t"] = round(H.now(), 1)
        if push:
            H.devices.touch(dev, now=True)
        return True

    def collect(self, H, hive, dev, by=None, push=True):
        """Spare bands carried to the Tally (none built: back into the bander's growing cup)."""
        tray = dev.setdefault("tray", {})
        if not hive_hand(H, hive, by) or f_(tray.get("census")) < SPARES:
            return False
        tray["census"] = f_(tray["census"]) - SPARES
        for d in (hive.get("devices") or {}).values():
            if d.get("kind") == "tally" and not d.get("broken"):
                t = d.setdefault("tray", {})
                t["census"] = min(48.0, f_(t.get("census")) + SPARES)
                break
        return True

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        self.advance(H, hive, dev, H.now())
        self._proc(dev)
        if slot < len(dev["proc"]["s"]):
            dev["proc"]["s"][slot] = _rec()
        self.advance(H, hive, dev, H.now())

    # ------------------------------------------------------------------------------------------------ her mind
    def scores(self, c, d, cm, now):
        near = cm.get("rail") or [f for f in c["fel"] if f[1] <= 3.0]
        return {"falter": 0.7 * d["resist"] + 0.3 * c["will"] + 0.2 * c["courage"],
                # (a hand over the rail: the kind and the talkative, and it steadies whoever is not past hearing)
                "whisper": 0.5 + 0.35 * c["outgoing"] + 0.35 * c["kind"] + 0.3 * c["ties"][1] - 0.25 * c["F"] - 0.2 * c["shy"] if near else -1.0,
                # (nobody has to be near for it: the wheel itself is asked to be reasonable)
                "plead": max(d["plead"], 0.15 + 0.4 * (1.0 - c["courage"]) + 0.25 * c["F"] + 0.2 * c["shy"] - 0.3 * c["Ag"]),
                "watch": d["watch"] + 0.1 * c["curious"]}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        D, s = getattr(H, "devices", None), ah.get("st")
        hive, dev = D.get(ah.get("dev")) if D is not None and hasattr(D, "get") else (None, None)
        w = (hive or {}).get("name")
        occ, i = (dev or {}).get("occ") or (), int(f_(ah.get("slot")))
        cm["rail"] = sum(1 for j in (i - 1, i + 1) if occ and occ[j % len(occ)] and occ[j % len(occ)] != n.id)
        if cm["rail"]:                  # (a hand over the rail: she can reach whoever stands beside her, and holds on)
            n.mind.approach("trust", 0.3, 0.01, None, "a stranger's hand over the rail, holding mine", w, now)
        if s == BELL and not ah.get("still"):
            n.mind.approach("anxiety", 0.45, 0.03, None, "something hangs behind my head and I can hear it breathe", w, now)
        elif s == BAND:
            n.mind.approach("anger", 0.3, 0.02, None, "a bracelet I can take off and am not allowed to", w, now)
        if c["held_d"] < 0.5 * GH:
            n.mind.approach("curiosity", 0.25, 0.02, None, "six gates, and I do not know which is mine", w, now)

    def body_text(self, n, now):
        s = (n.d.get("ahold") or {}).get("st")
        return ("The plate under your feet dips by a finger's breadth as it weighs you.",
                "Five fingertips sting a little; five threads of glass hold a drop each.",
                "The horn's rim is cold in front of your mouth, the bulb in your hand pushes back.",
                "Your shoulders have climbed up round your ears, waiting for the bell.",
                "Beside you, on a pane of light, a heart is beating. It is yours.",
                "A cool band lies round your sleeve, its little light turning on.")[s if isinstance(s, int) and 0 <= s < 6 else 0]

    # ------------------------------------------------------------------------------------------------ what the panel reads
    def snap(self, H, dev, slot, n, ah):
        return {"st": int(f_(ah.get("st")))}

    def exit_t(self, H, hive, dev, slot, n, sm):
        p = self.look(dev, slot)
        if p["done"]:
            return H.now()
        r, _ = self.pace(H, hive, dev)
        return H.now() + self._left(dev, p) / r * GH if r > 0 else None

    def _left(self, dev, p):
        return max(0.0, 6.0 - (self.phase(dev) - p["p0"]))

    def exposure(self, H, hive, dev, slot, n, sm):
        """What the stations still ahead of her will ask, up to her exit: a formula of the same phase the wheel turns."""
        p = self.look(dev, slot)
        out = {"lancet": 0.0, "spo2": 0.0, "grip": 0.0, "fear": 0.0}
        r, _ = self.pace(H, hive, dev)
        if p["done"] or r <= 0:
            return out
        a = self.phase(dev)
        stop = min(p["p0"] + 6.0, a + r * P.horizon_s(H, hive, dev, slot, self, n, sm) / GH)
        pr = dev.get("proc") or {}
        if pr.get("halt"):
            stop = min(stop, f_(pr.get("halt_ph")))
        x = self._dials(dev)
        bell = 0.0 if (dev.get("st") or {}).get("mute") else x["bell"]
        while a < stop - 1e-9:
            e = min(stop, math.floor(a + 1e-9) + 1.0)
            i, d = (slot + int(math.floor(a + 1e-9))) % 6, e - a
            if i == LANCET:
                out["lancet"] += d * x["lancet"]
            elif i == HORN:
                out["spo2"] += d * SPO2_DROP * x["horn"]
                out["grip"] += d * x["grip"]
            elif i == BELL:
                out["fear"] += d * 0.2 * bell
            a = e
        return out

    def keep_ends(self, H, hive, dev):
        """Before the wheel is slowed or stopped: everyone's end brought down to the finish she had."""
        r, _ = self.pace(H, hive, dev)
        if r <= 0:
            return
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid:
                t = H.now() + self._left(dev, self.look(dev, i)) / r * GH
                lower_end(H, nid, math.floor(t * 10.0) / 10.0)

    def emergency(self, H, hive, dev, slot):
        self.keep_ends(H, hive, dev)
        dev["st"]["lock"] = 1
        self._proc(dev)["lock_t"] = round(H.now(), 2)
        self.place(dev, slot)["cuff"] = False

    def lamp(self, H, hive, dev):
        why = self.pace(H, hive, dev)[1]
        if why in ("jam", "stopped", "dark"):
            return None
        return {"lock": "locked", "halt": "halted", "hand": "hand", "idle": "idlewheel", "faint": "halted"}.get(
            why, "turning" if any(dev.get("occ") or ()) else None)

    def _rest(self, H, dev):
        """0..1: how far a locked wheel has swung to rest."""
        t = (dev.get("proc") or {}).get("lock_t")
        return 0.0 if not (dev.get("st") or {}).get("lock") else clamp((H.now() - f_(t)) / SWING_S)

    def _entry(self, hive, nid, now):
        """(her ledger entry or None, its age in clock s or None, stale?)"""
        e = (hive.get("ledger") or {}).get(nid)
        if not isinstance(e, dict):
            return None, None, True
        t = f_(e.get("t"))
        age = now - t if t > 0 else None
        return e, age, age is None or age >= STALE_S[1 if hive.get("doctrine") == "archive" else 0]

    def vals(self, H, hive, dev, slot, n, sm):
        now, pr, st = H.now(), dev.get("proc") or {}, dev.get("st") or {}
        occ = dev.get("occ") or ()
        nid = occ[slot] if isinstance(slot, int) and 0 <= slot < len(occ) else None
        p = self.look(dev, slot) if nid else FRESH
        r, why = self.pace(H, hive, dev)
        riding = any(occ)
        s = (slot + int(self.phase(dev))) % 6 if nid else None
        e, age, stale = self._entry(hive, nid, now) if nid else (None, None, True)
        prog = clamp((self.phase(dev) - p["p0"]) / 6.0) if nid else 0.0
        return {"pace": r if riding else 0.0, "why": why, "station": s, "prog": 1.0 if p["done"] else prog, "cuff": bool(p["cuff"]),
                "done": bool(p["done"]), "rest": self._rest(H, dev), "stale": bool(stale), "aged": age is None, "bands": int(f_((dev.get("tray") or {}).get("census"))),
                "halt": bool(pr.get("halt")), "stn": STATION_WORD[s] if s is not None and not p["done"] else ("graded" if nid else ""),
                "gate": GATE_LABEL[self.gate(H, hive, nid)] if nid else "", "vial": self._vial(hive, nid)}

    def _vial(self, hive, nid):
        """What her vial in the Tally shows: none, lit, dark."""
        if not nid:
            return ""
        for r in (hive.get("census") or {}).values():
            if isinstance(r, dict) and r.get("nid") == nid:
                return "dark" if r.get("dim") else "lit"
        return "no band"

    # ------------------------------------------------------------------------------------------------ the verbs
    def do_halt(self, H, hive, dev, slot, arg, by, conn):
        pr = self._proc(dev)
        self.keep_ends(H, hive, dev)
        ph = self._ph_now(H, hive, dev)
        pr["halt"], pr["halt_ph"] = True, float(math.ceil(ph - 1e-6)) if any(dev.get("occ") or ()) else pr["ph"]
        H.devices.log(dev, "halt", station=STATIONS[int(pr["halt_ph"]) % 6])

    def _ph_now(self, H, hive, dev):
        """Where the wheel is at this very moment (it is moved once a second): never less than its last step."""
        pr = dev.get("proc") or {}
        if pr.get("pt") is None or not pr.get("run"):
            return f_(pr.get("ph"))
        return f_(pr.get("ph")) + self.pace(H, hive, dev)[0] * max(0.0, min(2.0, H.now() - f_(pr["pt"]))) / GH

    def do_mute(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["mute"] = 1

    def do_lock(self, H, hive, dev, slot, arg, by, conn):
        self.keep_ends(H, hive, dev)
        dev["st"]["lock"] = 1
        self._proc(dev)["lock_t"] = round(H.now(), 2)

    def do_cuffs(self, H, hive, dev, slot, arg, by, conn):
        self.place(dev, slot)["cuff"] = False

    def do_cloud(self, H, hive, dev, slot, arg, by, conn):
        nid = dev["occ"][slot]
        e = (hive.get("ledger") or {}).get(nid)
        if not isinstance(e, dict):
            return "She has no entry yet."
        e["t"] = 0
        H.devices.log(dev, "stale")

    def do_jam(self, H, hive, dev, slot, arg, by, conn):
        pos = [dev["a"][0] + 0.5, dev["a"][1] + 0.6, dev["a"][2] + 0.5]
        fx(H, {"t": "fx", "kind": "hollow_jam", "pos": pos, "dev": dev["id"]}, pos)

    def do_band(self, H, hive, dev, slot, arg, by, conn):
        pr = self._proc(dev)
        pr["loot"] = [t for t in pr["loot"] if H.now() - t < DAY][-LOOT_DAY:] + [round(H.now(), 1)]


    # ------------------------------------------------------------------------------------------------ the board's pictures
    def _station_key(self, c):
        s = c.v["station"]
        return "none" if s is None else "done" if c.v["done"] else "s%d" % s

    def _doing(self, c):
        s = c.v["station"]
        if s is None:
            return "The plate is empty; its cuffs hang open."
        if c.v["done"]:
            return "Six questions asked. The wheel is only waiting for a hand to lead her off."
        if s == BELL and num(c.v["st.mute"]):
            return "The clapper is bound. The wheel waits for a fright that does not come."
        return DOING[s]

    def _card(self, c):
        """{grade: [value, confidence]} of her entry; a guess is the population's middle with no confidence."""
        e = (c.hive.get("ledger") or {}).get(c.nid) or {}
        g, cf, tr = e.get("g") or {}, e.get("cf") or {}, {}
        for k in KS.GRADES:
            v = g.get(k)
            tr[k] = [0.5 if v is None else f_(v), 0.0 if v is None else clamp(f_(cf.get(k), f_(g.get("c"))))]
        return tr

    def _bar(self, k):
        return lambda c: self._card(c)[k][0] if c.nid else None

    def _tail(self, k):
        return lambda c: self._card(c)[k][1] if c.nid else None

    def _verdict(self, c):
        if not c.nid:
            return None
        kd, sure = self.bound(c.H, c.hive, c.nid)
        lab = (KS.SPECS.get(kd) or {}).get("name", kd)
        g = gate_of(kd)
        return "%s for the %s gate (%s)" % ("Bound" if sure else "As it reads now, she is meant", GATE_LABEL[g], lab)

    def _led(self, key, fmt):
        def src(c):
            e, _, stale = self._entry(c.hive, c.nid, c.now)
            if e is None or e.get(key) is None:
                return "a guess" if c.nid else None
            return fmt(e[key]) + ("  (stale: a guess)" if stale else "")
        return src

    def _read_t(self, c):
        e, age, stale = self._entry(c.hive, c.nid, c.now)
        if not c.nid:
            return None
        if e is None:
            return "never"
        if age is None:
            return "clouded: it reads as long ago"
        d = age / DAY
        return "today" if d < 1 else "%d day%s ago%s" % (int(d), "" if int(d) == 1 else "s", ", stale" if stale else "")

    def _home(self, c):
        if not c.nid:
            return None
        t = (getattr(c.H.s, "town_by_id", None) or {}).get(c.sm.get("town"))
        return t.get("name") if isinstance(t, dict) else "it does not know"

    def _kin(self, i):
        def src(c):
            if not c.nid:
                return None
            idx, out = c.H.s.npcs.index, []
            kin = [k for k in c.sm.get("kin") or () if isinstance(k, str)]
            for dv in (c.hive.get("devices") or {}).values():
                for o in dv.get("occ") or ():
                    if o and o in kin:
                        lab = (KS.SPECS.get(dv.get("kind")) or {}).get("name", "somewhere")
                        out.append("%s, %s, %s" % (_first((idx.get(o) or {}).get("name")), lab, str(dv.get("room") or "a hall").replace("_", " ")))
            return out[i] if i < len(out) else ("none that it knows of" if i == 0 else None)
        return src

    def _note(self, c):
        from . import cantor
        return cantor.verdict(c.hive, c.nid, c.now) if c.nid else None

    def _ring(self, c):
        """Six cells, one a station: 0 nobody, 1 a woman there, and the wheel's angle as it stands."""
        k, occ = int(num(c.v["st.k"])), c.dev.get("occ") or ()
        cells = [0] * 6
        for i, o in enumerate(occ):
            if o:
                cells[(i + k) % 6] = 1
        return {"cells": cells, "angle": k * math.pi / 3.0}

    def _chain(self, c):
        run = 1.0 if c.v["pace"] > 0 else 0.0
        tq = clamp(num(c.v["line.torque"], 0.5))
        return {"e": {"climb": tq, "turn": tq * run, "feed": clamp(num(c.v["hive.power"], 1.0)), "read": run * 0.6, "vial": run * 0.3},
                "n": {"shaft": 1 if tq < TORQUE_MIN else 0, "wheel": 2 if num(c.v["st.jam"]) else 0}}

    def _today(self, g):
        def src(c):
            pr = c.dev.get("proc") or {}
            return int((pr.get("today") or {}).get(g, 0)) if pr.get("day") == int(c.now // DAY) else 0
        return src

    def _turns(self, c):
        """The wheel's swings as they come: how far into this dwell she stands."""
        return self.phase(c.dev) % 1.0

    @staticmethod
    def _loot_why(c):
        if num(c.v["tray.census"]) < 1:
            return "The magazine is empty."
        pr = c.dev.get("proc") or {}
        return "It counts them: no more today." if sum(1 for t in pr.get("loot") or () if c.now - t < DAY) >= LOOT_DAY else None

    @staticmethod
    def _ledger_why(c):
        e = (c.hive.get("ledger") or {}).get(c.nid)
        if not isinstance(e, dict):
            return "She has no entry yet."
        return None if f_(e.get("t")) > 0 and c.now - f_(e.get("t")) < STALE_S[0] else "Her entry is already old."


def num(v, d=0.0):
    return f_(v, d)


def _controls(k):
    """The table (CONTROLS 4.1.1): the readings come from the kind's own methods, so it is built on one instance of it."""
    pct = lambda v: "%d in 100" % round(100.0 * f_(v))
    grades = (("build", "Build"), ("stamina", "Stamina"), ("voice", "Voice"), ("nerve", "Nerve"), ("mind", "Mind"))
    return P.Controls(
        head=[W.gauge("pace", "Wheel", src="fn:pace", lo=0, hi=12, unit="swings/h", dec=1, marks=[(4, "hand-turned", 1)], bands=[(0, 4, 1)],
                      tip="Six swings are one grading. Under the mark the Stair gives too little and a Keeper turns it by hand.")],
        tabs={
            "held": [
                W.lamp("station", "Station", {"none": ("Nobody", 1), "s0": ("Plate", 0), "s1": ("Lancets", 0), "s2": ("Horn and grip", 0),
                                              "s3": ("Bell", 1), "s4": ("Pane", 0), "s5": ("Bander", 0), "done": ("Graded", 0)},
                       src=k._station_key, scope="slot"),
                W.note("doing", "What it does", src=k._doing, scope="slot"),
                W.meter("way", "Her way round", src="fn:prog", lo=0, hi=1, dec=2, scope="slot",
                        marks=[(i / 6.0, STATIONS[i], 0) for i in range(1, 6)]),
                W.section("cards", "Grade card", [
                    W.bars("card", "Grades", items=[(g, lab, k._bar(g)) for g, lab in grades], scope="slot",
                           tip="Where a reading is too unsure the hive takes the middle of all women."),
                    W.bars("conf", "How sure it is", items=[(g, lab, k._tail(g)) for g, lab in grades], scope="slot"),
                    W.note("verdict", "Verdict", src=k._verdict, scope="slot")]),
                W.readout("ledger", "Ledger entry", rows=[
                    ("bt", "Blood type", k._led("bt", str)), ("hb", "Haemoglobin short by", k._led("hb", pct)), ("plt", "Platelets short by", k._led("plt", pct)),
                    ("titre", "Titre", k._led("titre", pct)), ("marrow", "Marrow", k._led("marrow", pct)), ("hyg", "Cleanliness", k._led("hyg", pct)),
                    ("tone", "Muscle tone", k._led("tone", pct)), ("hush", "Hush", k._led("hush", pct)), ("t", "Read", k._read_t)], scope="slot"),
                W.readout("read", "Read her", rows=[("home", "Home", k._home)] + [("kin%d" % i, "Kin held here" if i == 0 else "and", k._kin(i)) for i in range(4)]
                          + [("note", "The hive's note", k._note)], scope="slot"),
                W.seq("out")],
            "machine": [
                W.ring("ring", "Stations", n=6, labels=[w.capitalize() for w in STATION_WORD], src=k._ring,
                       tip="Each plate stops at each. The arms never touch anyone but at the fingertips and the sleeve."),
                W.spark("swing", "The dwell, and the swing", src=k._turns, n=60, every=1.0),
                W.meter("torque", "Line shaft", src="line.torque", lo=0, hi=1, marks=[(TORQUE_MIN, "a Keeper must turn it", 1)],
                        tip="The Endless Stair's climbers turn this shaft."),
                W.meter("rhythm", "The Lung's rhythm", src="line.rhythm", lo=0, hi=1),
                W.flow("chain", "What turns it, and what it turns", src=k._chain,
                       nodes=[{"id": i, "label": l, "x": x, "y": y, "kind": "bone"} for i, l, x, y in
                              (("stair", "Stair", 0, .3), ("shaft", "Shaft", .3, .3), ("wheel", "Wheel", .6, .5), ("ledger", "Ledger", .95, .2),
                               ("bank", "Deck bank", 0, .8), ("tally", "Tally", .95, .8))],
                       edges=[{"id": "climb", "a": "stair", "b": "shaft", "res": "torque"}, {"id": "turn", "a": "shaft", "b": "wheel", "res": "torque"},
                              {"id": "feed", "a": "bank", "b": "wheel", "res": "power"}, {"id": "read", "a": "wheel", "b": "ledger", "res": "nerve"},
                              {"id": "vial", "a": "wheel", "b": "tally", "res": "nerve"}]),
                W.readout("bander", "Bander", rows=[("n", "Bands in the magazine", "fn:bands"), ("grow", "It grows another", lambda c: "full" if num(c.v["tray.census"]) >= MAG
                                                    else "in %d min" % math.ceil((1.0 - num(c.v["tray.census"]) % 1.0) / MAG_GH * 60.0))]),
                W.strip("bands", "Magazine", n=12, src=lambda c: [clamp(num(c.v["tray.census"]) - i) for i in range(12)]),
                W.dial("lancet"), W.dial("horn"), W.dial("grip"), W.dial("bell")],
            "hive": [
                W.readout("gates", "Out-gates, today", rows=[(g, GATE_LABEL[g].capitalize(), k._today(g)) for g in GATES]),
                W.meter("reflex", "What it teaches: reflex", src="study.reflex", lo=0, hi=1,
                        tip="Every new subject the bell startles teaches the Reapers how people flinch."),
                W.meter("anatomy", "What it teaches: anatomy", src="study.anatomy", lo=0, hi=1,
                        tip="A build the hive has not lately seen, read by lantern, teaches the arbours to mend.")]},
        dials=[Dial("lancet", "Lancets", unit="drops", hive=5, lim=1, step=1, dir=-1, tip="Fewer drops: her blood is read less surely."),
               Dial("horn", "Breath horn", unit="x", hive=1.0, lim=0.4, step=0.1, dir=-1, tip="A shorter breath: voice and stamina are read less surely."),
               Dial("grip", "Grip bulb", unit="x", hive=1.0, lim=0.4, step=0.1, dir=-1, tip="A softer bulb: stamina is read less surely."),
               Dial("bell", "Startle bell", unit="x", hive=1.0, lim=0.2, step=0.1, dir=-1, tip="Quieter: under a half, her nerve is only guessed.")],
        verbs=[
            Verb("halt", "care", label="Halt the wheel", tip="It stops at the next station. A Keeper sets it going again.",
                 when=lambda c: "The wheel is still." if c.v["halt"] or num(c.v["st.lock"]) or num(c.v["st.jam"]) else None),
            Verb("mute", "care", label="Mute the startle bell", tip="No fright, and no reading of her nerve, until a Wright finds the wrap.",
                 when=lambda c: "The bell is muted." if num(c.v["st.mute"]) else None),
            Verb("cloud", "sabotage", on="slot", label="Cloud her ledger entry", hold=1.0, effect="(step)", alarm=Alarm(found=0.05), when=Carousel._ledger_why),
            Verb("jam", "sabotage", label="Jam the ratchet", trap=True, hold=2.0, effect="jam",
                 alarm=Alarm(now=0.10, found=0.05, noise=("bang", 0.8)),
                 when=lambda c: "Someone stands on the wheel: it must be empty." if any(c.dev.get("occ") or ()) else
                 ("It is wedged already." if num(c.v["st.jam"]) else None)),
            Verb("lock", "release", label="Lock the ratchet", when=lambda c: "The ratchet is locked." if num(c.v["st.lock"]) else None),
            Verb("cuffs", "release", on="slot", label="Open her cuffs", when=lambda c: "Lock the ratchet first." if c.v["rest"] < 1.0 else
                 (None if c.v["cuff"] else "Her cuffs are open.")),
            Verb("free", "release", on="slot", label="Lower her plate", fx="free", when=lambda c: "Open her cuffs first." if c.v["cuff"] else None),
            Verb("band", "loot", label="Take a spare band", gives=("hive_band", 1), when=Carousel._loot_why)],
        seqs=[Seq("out", "release", on="slot", label="Let her down", steps=[
            Step("lock", done=lambda v: num(v["st.lock"]) > 0),
            Step(None, done=lambda v: v["rest"] >= 1.0, run=lambda v: num(v["st.lock"]) > 0 and v["rest"] < 1.0, prog=lambda v: v["rest"], label="Swinging to rest"),
            Step("cuffs", done=lambda v: not v["cuff"], ready=lambda v: v["rest"] >= 1.0, why="Lock the ratchet first."),
            Step("free", done=lambda v: v["occ"] is None, ready=lambda v: not v["cuff"], why="Open her cuffs first.")])],
        override="Trip her cuffs", overload=True, hive_verbs=("restart", "unjam", "turn"),
        slotmap={"layout": "ring6", "fields": [("stn", "At", "", "fn:stn"), ("gate", "Gate", "", "fn:gate"), ("vial", "Vial", "", "fn:vial")]},
        toll={"halted": lambda c: 1 if c.v["halt"] else 0, "locked": "st.lock", "muted": "st.mute"},
        states={"turning": ("Turning", 0), "hand": ("Hand-turned", 1), "halted": ("Halted", 1), "locked": ("Ratchet locked", 1), "idlewheel": ("Waiting for a Keeper", 1)},
        cos=[Cos("pane", "color", "Lantern-pane colour", "#7fe0d0"), Cos("arms", "range", "Arm glow", 0.6, lo=0, hi=1, step=0.05)],
        presets={"Hive": {"pane": "#7fe0d0", "arms": 0.6}, "Cold glass": {"pane": "#a8c8ff", "arms": 0.35}, "Ember": {"pane": "#ffb070", "arms": 0.5}},
        logs={"graded": "{name} graded: bound for the {gate} gate", "startle": "The bell behind {name}: she settled in {s} s",
              "stale": "A ledger entry clouded", "handturn": "Torque low: a Keeper turns the wheel", "halt": "The wheel halted at {station}"},
        exposure=("lancet", "spo2", "grip", "fear"), procedure=("pr.run",))


Carousel.controls = _controls(Carousel())
register(Carousel)
