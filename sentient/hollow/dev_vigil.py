"""The Vigil Lantern (docs/hollow-kinds/vigil.md): a bell of dark green glass at a junction and a woman standing in it, a
net of filaments over her sleeves, a ring of small lenses above.  She is the hall's lamp and the Cantor's eye.

Her light is what she feels (st.lt: 11 calm, 7 asleep, 6 despairing, 8-14 wavering with fear and hope, 0 when nobody lights it or
the shade is down), and its level is how far she sees, in blocks.  A stranger in her light makes her hope leap (the event
`sight`); 3-6 s x (2 - nerve) later the picture reaches the hive (hive["eco"]["seen"], on_alarm "seen", the fx hollow_seen) -
unless she has turned her eyes away by then (her will flag `avert`), or is hooded, looped, blinded or dark.  The player hidden in
creative mode is never seen at all.

Watching strains her eyes (ah.eye, EYE_H a game hour).  The hood gives a blink-rest, REST_S clock seconds at the end of every
BLOCK_S, by day; at night (20-06 h) it gives none, so a whole night's shift ends at exactly EYE_STOP.  There, or at ENERGY_STOP of
her energy, her light goes dark by itself, the perch takes her weight and her session is over.  Nobody is ever kept awake.

One integral (`advance`) runs her eyes, her light and her strength from the moment they were last reckoned to any later one; tick,
bg, work and the panel's forecast all use it, so a watched and an unwatched woman live the same shift, whatever the step.  One rule
(`held_up`) says when nothing runs at all: her body failing, the machine stopped.  Eyes that are shut (the hood, a blink-rest, sleep) rest.

dev["proc"]:  s [her place's record: FRESH], jn (the junction: 0 shut, 1 open, 2 the frame caught), loop_t, hood_t (the player's
hood; st.hood shows the hive's own blink-rest too), open_t, spout / spout_t (its water poured by a Drone), lt / lt_t (her light, unrounded).
"""
import math
import random

from ..core import errors
from ..core.rng import clamp
from . import alarm as AL
from . import background as BG
from . import cantor as CANTOR
from . import devices as DV
from . import economy as ECO
from . import kindspec as KS
from . import logistics as LG
from . import panel as P
from . import panel_text as T
from .alloc import hive_hour
from .dev_basic import from_spec
from .dev_cradle import every, f_, fx, shown
from .devices import Kind, register
from .kspec.vigil import ROW
from .panel import Alarm, Cos, Lock, Seq, Step, Verb
from .panel import Wd as W

FOOT = 0.08             # the floor of her glass over the cell's (kind_vigil.js FOOT)
GH = ECO.GAME_HOUR
EYE_H = 0.075                 # her eye strain a game hour of watching ...
REST_S = 60.0                 # ... a blink-rest: this many clock seconds under the hood ...
REST_OFF = 0.075              # ... take this much of it off again
BLOCK_S = 4.0 * GH            # one blink-rest at the end of every four game hours, by day
EYE_STOP = 0.6
ENERGY_H = 0.05               # her energy a game hour
ENERGY_STOP = 0.15
PERCH_K, VENT_K = 0.6, 0.9    # what sitting, and warm air at her feet, leave of that
LIVE_H = 0.045 * (1.0 + 0.8 * ROW["body"]["exertion"])     # and what waking hours cost anyone (Body.tick takes it itself)
AVERT_K = 0.35                # what a full `avert` takes off the charge of her light (the row's `reads`)
AVERT_BG, GUIDE_BG = 0.05, 0.0
FLAG_ON = 0.3                 # a will flag this strong is an act: eyes turned away, eyes that point
BLANK_S = GH                  # a blank eye is noticed after a game hour
LOOP_S = 2.0 * GH             # a looped picture lasts two
SPOUT_S = 2.0 * GH            # a Drone's flask of water in the spout
OPEN_S = 40.0                 # the glass stands open this long once she is out
SEEN_S = 60.0                 # a sighting is news to the hive this long
AGAIN_S = 30.0                # and nobody is reported twice within this: clock seconds and real ones (at 60x a clock minute is one)
WORDS_S = {"sight": (4.0 * GH, 60.0), "blink": (REST_S, 60.0)}   # her event words: at most once in (clock seconds, real seconds)
OUT_COLD = "She cannot swallow now."
GATE_S = 0.5 * GH             # this long at the gate and she knows the way out
CALM, ASLEEP, DESPAIR, LO, HI = 11.0, 7.0, 6.0, 8.0, 14.0
LT_RATE = 4.0                 # how fast her light can move, levels a clock second (8 levels in 2 s)

# her place's record; en: her energy when it was last known (None: never seen in the world)
FRESH = {"nid": None, "t0": 0.0, "at": 0.0, "eye": 0.0, "dark": None, "en": None, "av": AVERT_BG, "seal": 0, "vent": False,
         "blank": 0.0, "want": CALM, "fl": 0.0, "sg": None, "rep": {}, "lit": 0.0, "end": None, "shut": False, "say": False}
TIMES = ("t0", "at")          # (no default can stand for these: a lost one begins now)
HALLS = {"courtyard": "the courtyard", "vestibule": "the vestibule", "spoke1_w": "the west throat", "spoke1_s": "the south throat"}
for _d, _n in ((2, "second"), (3, "third")):
    for _k, _w in (("n", "north"), ("e", "east"), ("s", "south"), ("w", "west")):
        HALLS["spoke_d%d_%s" % (_d, _k)] = "the %s throat, %s deck" % (_w, _n)


def num(v, d=0.0):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else d


def mend(s, now=None):
    """A place's record made whole (a save half written, a value of another type): in place, what is sound stays."""
    for k, d in FRESH.items():
        v = s.get(k)
        if k == "nid":
            ok = v is None or isinstance(v, str)
        elif k in TIMES:
            if now is None or num(v, None) is not None:
                continue
            s[k] = now
            continue
        elif k == "sg":
            p = v.get("p") if isinstance(v, dict) else None
            ok = v is None or isinstance(v, dict) and v.get("id") is not None and num(v.get("due"), None) is not None and isinstance(p, (list, tuple)) \
                and len(p) == 3 and all(num(x, None) is not None for x in p)
        elif isinstance(d, dict):
            ok = isinstance(v, dict)
        elif isinstance(d, bool):
            ok = isinstance(v, bool)
        else:
            ok = num(v, None) is not None or d is None and v is None
        if k not in s or not ok:
            s[k] = {} if isinstance(d, dict) else d
    return s


def night(t):
    """Is it night at clock time t (20-06 h: the hive's night roster)?"""
    h = hive_hour(t)
    return h >= 20.0 or h < 6.0


def _to_edge(t):
    """Clock seconds from t to the next 06:00 or 20:00."""
    h = hive_hour(t)
    return max(1e-3, ((6.0 - h) if h < 6.0 else (20.0 - h) if h < 20.0 else (30.0 - h)) * GH)


def resting(t, t0):
    """Is the hood down for a blink-rest at t, for a woman who came at t0?"""
    return not night(t) and (t - t0) % BLOCK_S >= BLOCK_S - REST_S


def watch(eye, t, to, t0, hooded_to=-1.0, left=None):
    """Her eyes from t to `to`: (strain, the clock time her light went dark or None, seconds she watched).  hooded_to: the player's
    hood is down until then; left: the clock time her energy gives out (None: not known)."""
    dark, saw, k = None, 0.0, 0
    while t < to - 1e-9 and k < 4000:
        k += 1
        if left is not None and t >= left - 1e-9:
            dark = t
            break
        end = to if left is None else min(to, max(left, t))
        if t < hooded_to:
            end, rest = min(end, hooded_to), True
        else:
            c = (t - t0) % BLOCK_S
            rest = resting(t, t0)
            end = min(end, t + max(1e-6, (BLOCK_S if c >= BLOCK_S - REST_S else BLOCK_S - REST_S) - c), t + _to_edge(t))
        h = end - t
        if rest:
            eye = max(0.0, eye - REST_OFF * h / REST_S)
        else:
            full = max(0.0, (EYE_STOP - eye) * GH / EYE_H)
            if h >= full - 1e-9:
                saw += min(h, full)
                eye, dark = EYE_STOP, t + min(h, full)
                break
            eye += EYE_H * h / GH
            saw += h
        t = end
    if dark is not None:
        eye = max(0.0, eye - REST_OFF * max(0.0, to - dark) / REST_S)          # (dark, her eyes rest)
    return eye, dark, saw


@register
@from_spec
class Vigil(Kind):
    kind = "vigil"

    # ================================================================================================= its state
    def st0(self, dev):
        # (no "clue": the panel engine cuts the junction's beat into the machine at its first telling, but only where there is none)
        return {"lt": 0.0, "fl": 0.0, "rel": 0, "perch": 0, "shade": 0, "hood": 0, "loop": 0, "open": 0, "gd": 0}

    def look(self, H, dev):
        """Her place's record for reading (vals, exposure: never writes); one just stood there and not yet reckoned: a new one."""
        s, nid = P._place(dev, 0), (dev.get("occ") or [None])[0]
        if nid and s.get("nid") != nid:
            return dict(FRESH, nid=nid, t0=H.now(), at=H.now())
        return mend(dict(s), H.now())

    def place(self, dev, now=None):
        pr = dev.setdefault("proc", {})
        if not (isinstance(pr.get("s"), list) and pr["s"] and isinstance(pr["s"][0], dict)):
            pr["s"] = [dict(FRESH, rep={})]
        return mend(pr["s"][0], now)

    def seat(self, dev, nid, now):
        """Her record, begun anew at `now` when she is somebody else than the last."""
        s = self.place(dev, now)
        if s.get("nid") != nid:
            s.clear()
            s.update(dict(FRESH, rep={}, nid=nid, t0=now, at=now))
            dev["proc"]["lt_t"] = now                          # (her light begins to rise now, however long the step that finds her)
        s["at"] = max(s["at"], s["t0"])
        return s

    def held_up(self, H, dev, nid):
        """Why the glass asks nothing of her now: "eased" (her body failing: the vital floor holds the machine off her), "stopped"
        (switched off, jammed, broken), or None.  Everything that takes from her, sends or lights asks here."""
        n = H.s.npcs.active.get(nid)
        if n is not None and (n.d.get("ahold") or {}).get("ease") or n is None and (H.s.npcs.index.get(nid) or {}).get("failing"):
            return "eased"
        return None if ECO.running(dev) else "stopped"

    def drain_h(self, dev, s):
        return ENERGY_H * (PERCH_K if (dev.get("st") or {}).get("perch") else 1.0) * (VENT_K if s.get("vent") else 1.0)

    def hooded_to(self, dev):
        """The clock time until which the player's hood is down; -1.0: it is not (st.hood shows the hive's blink-rests as well)."""
        t = num((dev.get("proc") or {}).get("hood_t"), None)
        return t + BLANK_S if t is not None else -1.0

    def end_of(self, H, nid):
        n = H.s.npcs.active.get(nid)
        end = P.end_of(n, H.s.npcs.index.get(nid) or {})
        return end if end is not None and math.isfinite(end) else math.inf

    def advance(self, H, dev, s, to, body=None):
        """Her eyes and her light brought up to `to` (never past her session's end), once however many ask."""
        to = min(to, max(num(s.get("at")), self.end_of(H, s["nid"])))
        t = num(s.get("at"))
        if to <= t:
            return
        rate, up = self.drain_h(dev, s), self.held_up(H, dev, s["nid"])
        if s.get("dark") is not None or up:
            s["eye"] = max(0.0, num(s["eye"]) - REST_OFF * (to - t) / REST_S)
            lit = 0.0
        else:
            left = None if s.get("en") is None else t + max(0.0, s["en"] - ENERGY_STOP) * GH / (rate + LIVE_H)
            s["eye"], dark, _ = watch(num(s["eye"]), t, to, num(s["t0"]), to if s.get("shut") else self.hooded_to(dev), left)
            lit = (to if dark is None else dark) - t
            if dark is not None:
                self.go_dark(H, dev, s, dark)
        s["lit"] = num(s.get("lit")) + lit * (1.0 - AVERT_K * num(s.get("av"), AVERT_BG))      # (what charges the cell)
        if s.get("en") is not None and body is None:
            s["en"] = max(0.0, s["en"] - (rate * lit + LIVE_H * (to - t)) / GH)
        s["at"] = to

    def go_dark(self, H, dev, s, t):
        """Her light is out, whoever found it (tick, work, bg, a verb): the log has it here, she says it at her next tick."""
        s["dark"], s["say"], s["sg"] = round(t, 2), True, None
        st = dev["st"]
        st["perch"], st["gd"] = 1, 0
        self.blank(st, 3)
        H.devices.log(dev, "dark", 1, name=self.first(H, s["nid"]))
        DV.lower_end(H, s["nid"], t)                       # (her shift is over: the hive is asked to move her on)

    @staticmethod
    def blank(st, why):
        """The relay carries nothing for a reason of hers (0: it does): 1 her eyes turned away, 3 shut.  A cut one (2) stays cut."""
        if st.get("rel") != 2:
            st["rel"] = why

    # =========================================================================================== her, in the world
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        s = self.seat(dev, n.id, now)
        s["en"] = num(getattr(n.body, "energy", 1.0), 1.0)
        ah["eye"] = 0.0
        pr = dev["proc"]                                        # (the net takes her light as she steps under it)
        pr["lt"], pr["lt_t"] = CALM, now
        self.settle(H, dev, now)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        s = self.seat(dev, n.id, now - dtc)
        st, evs = dev["st"], []
        avert, guide = clamp(num(ah.get("avert"), 0.0)), clamp(num(ah.get("guide"), 0.0))
        if s["at"] < now - dtc - 1.0:
            self.advance(H, dev, s, now - dtc)
        t0 = now - dtc
        s["av"], s["shut"] = avert, bool(n.body.unconscious or ah.get("m") in ("doze", "limp"))
        s["en"] = num(n.body.energy, 1.0) + LIVE_H * dtc / GH   # (as it was at t0: her body has already lived this step)
        s["eye"] = max(num(s["eye"]), num(ah.get("eye")))       # (a strain somebody else wrote on her counts as hers: it can only stop her sooner)
        rested = resting(t0, num(s["t0"]))
        rate, up = self.drain_h(dev, s), self.held_up(H, dev, n.id)
        lit0 = s["dark"]
        self.advance(H, dev, s, now, body=n.body)
        if lit0 is None and not up:
            span = dtc if s["dark"] is None else clamp(s["dark"] - t0, 0.0, dtc)
            n.body.energy = max(0.0, n.body.energy - rate * span / GH)
            if s["dark"] is None and n.body.energy <= ENERGY_STOP:
                self.go_dark(H, dev, s, now)
        s["en"] = num(n.body.energy, 1.0)
        ah["eye"] = round(num(s["eye"]), 6)
        if s["say"]:
            s["say"] = False
            if now - s["dark"] < BLANK_S:                       # (what went out hours ago, far from anyone, is no news to her)
                evs.append("dark")
        elif s["dark"] is None and not up and not s["shut"] and resting(now, num(s["t0"])) and not rested and self.word(H, n, ah, "blink", now):
            evs.append("blink")
        try:
            evs += self.see(H, hive, dev, n, ah, s, avert, guide, now, dtc)
        except Exception:
            errors.report("the Vigil Lantern: what she sees", who=n.id)
        s["want"], s["fl"] = self.feels(n, ah, s)
        if dev.get("deck") == 0 and not s.get("way") and now - num(s["t0"]) >= GATE_S and not n.body.unconscious:
            s["way"] = True
            self.learns(H, hive, dev, n.id, now)
        self.settle(H, dev, now)
        if shown(dev, ROW["st"]):
            H.devices.touch(dev)
        return evs

    @staticmethod
    def notes(n):
        """This hold's own notes, never saved: her words' and her sightings' real times."""
        if not isinstance(getattr(n, "ahold_rt", None), dict):
            n.ahold_rt = {}
        return n.ahold_rt.setdefault("vigil", {})

    def word(self, H, n, ah, key, now):
        rt, t = self.notes(n), H.s.tick_n * 0.05
        clock, real = WORDS_S[key]
        if t - rt.get(key, -1e9) < real or not every(ah, key, now, clock):
            return False
        rt[key] = t
        return True

    def news(self, H, n, oid):
        """Has it been long enough, in real time as well, since the hive was told of this one?"""
        return H.s.tick_n * 0.05 - self.notes(n).get("seen:%s" % oid, -1e9) >= AGAIN_S

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Her shift over, or her body failing: she only stands there, her eyes resting."""
        s = self.seat(dev, n.id, now)
        s["eye"] = max(0.0, num(s["eye"]) - REST_OFF * dtc / REST_S)
        s["at"], s["sg"] = now, None
        ah["eye"] = round(s["eye"], 6)
        self.blank(dev["st"], 3)
        s["want"], s["fl"] = ASLEEP, 0.0
        dev["st"]["gd"] = 0
        return []

    def feels(self, n, ah, s):
        """(the level her light goes to, how much it wavers 0..1)."""
        m = ah.get("m")
        if n.body.unconscious or m in ("doze", "limp"):
            return ASLEEP, 0.0
        if m == "despair":
            return DESPAIR, 0.1
        em = getattr(n.mind, "emotions", None) or {}
        fear = clamp((num(em.get("fear")) - 0.2) / 0.6)
        hope = 1.0 if m == "flare" else clamp((num(em.get("hope")) - 0.35) / 0.5)
        return clamp(CALM + 3.0 * hope - 3.0 * fear * (1.0 - hope), LO, HI), round(max(fear, hope), 2)

    def body_at(self, dev, slot, n=None):
        """She stands on the glass's own floor (kind_vigil.js FOOT, its seats' height), on the cell's centre."""
        (x, y, z), yaw = Kind.body_at(self, dev, slot, n)
        return [x, y - 0.0625 + FOOT, z], yaw

    # ------------------------------------------------------------------------------------------- what she sees
    def reach(self, dev):
        """How far she sees: her light's level, in blocks."""
        return max(0.0, num((dev.get("st") or {}).get("lt")))

    @staticmethod
    def owned(H, pc):
        """Is she in this percept the hive's already: in a machine, led, crowned, penned, on a stand, set down for a Keeper?"""
        if pc.get("held") or pc.get("displayed"):
            return True
        if not pc.get("taken"):
            return False
        o = H.s.npcs.active.get(pc.get("id"))
        from . import alien_actions as AA
        return o is None or AA.stage_of(H, o) != "loose"

    def strangers(self, H, n):
        """[(id, metres, is she a runaway, does she know them)] nearest first: anyone in her sight who is not the hive's.  The player
        hidden from the Hollow is not there."""
        out = []
        for pc in getattr(n, "percepts", None) or ():
            oid = pc.get("id")
            if pc.get("kind") != "person" or oid in (None, n.id) or pc.get("hollow") or pc.get("mask") is not None:
                continue
            if AL.hidden(H, oid) or self.owned(H, pc):
                continue
            r = (getattr(n.mind, "rel", None) or {}).get(oid) or {}
            out.append((oid, num(pc.get("dist"), 99.0), bool(pc.get("taken")), bool(r.get("kin")) or num(r.get("like")) > 0.4))
        return sorted(out, key=lambda x: x[1])

    def dumb(self, dev, s):
        """Why nothing she sees is reported now (None: the relay sends)."""
        st = dev["st"]
        if st.get("rel") == 2:
            return "blind"
        if s.get("dark") is not None:
            return "dark"
        if s.get("shut"):
            return "asleep"
        if st.get("loop"):
            return "loop"
        if st.get("hood") or resting(num(s["at"]), num(s["t0"])):
            return "hood"
        return "shade" if st.get("shade") else None

    def see(self, H, hive, dev, n, ah, s, avert, guide, now, dtc):
        st, evs = dev["st"], []
        far = self.reach(dev) if s["dark"] is None and not st.get("shade") else 0.0
        off = s["shut"] or s["dark"] is not None or self.held_up(H, dev, n.id) is not None      # (nobody looks, or nothing runs)
        blind = off or st.get("hood") or resting(now, num(s["t0"]))
        who = [] if blind else [x for x in self.strangers(H, n) if x[1] <= far]
        near = who[0] if who else None
        from . import captive_mind as CM
        cm = CM._cm(n)
        cm["vg"] = {"d": near[1], "run": near[2], "dear": near[3], "you": near[0] == H.s.player.id} if near else None
        away = avert >= FLAG_ON and not off
        # her eyes turned from a stranger: the relay goes blank, and after an hour of blank glass somebody else stands here
        self.blank(st, 3 if off else 1 if away else 0)
        s["blank"] = num(s["blank"]) + dtc if away else 0.0
        if s["blank"] >= BLANK_S and not s.get("told"):
            s["told"] = True
            H.devices.log(dev, "replaced", 1, name=self.first(H, n.id))
            CANTOR.note(hive, n.id, "falter", now=now)
            DV.lower_end(H, n.id, now)
        st["gd"] = self.side(H, hive, dev, n, near) if guide >= FLAG_ON and not blind else 0       # (nobody there: she looks the way out, for whoever comes)
        for k in [k for k, t in s["rep"].items() if now - num(t) > AGAIN_S]:
            s["rep"].pop(k)
        g = s.get("sg")
        if g is None and near and near[0] not in s["rep"] and not away and self.news(H, n, near[0]):
            nerve = ECO.level(hive, "nerve", dev)
            p = H.s.npcs.entity_pos(near[0]) or n.pos
            s["sg"] = {"id": near[0], "due": now + random.uniform(3.0, 6.0) * (2.0 - nerve), "p": [round(float(x), 1) for x in p]}
            if self.word(H, n, ah, "sight", now):
                evs.append("sight")
        elif g is not None:
            if away:
                H.devices.log(dev, "averted", name=self.first(H, n.id))
                s["rep"][g["id"]], s["sg"] = round(now, 1), None
            elif off:
                s["sg"] = None
            elif now >= num(g.get("due")):
                s["rep"][g["id"]], s["sg"] = round(now, 1), None
                if self.dumb(dev, s) is None:
                    self.notes(n)["seen:%s" % g["id"]] = H.s.tick_n * 0.05
                    self.relay(H, hive, dev, n.id, g, now)
        return evs

    def relay(self, H, hive, dev, nid, g, now):
        """What she saw reaches the hive.  Never the player hidden from it (creative mode: F-6)."""
        by, pos = g["id"], tuple(g["p"])
        if AL.hidden(H, by):
            return False
        eco = hive.get("eco")
        if isinstance(eco, dict):
            keep = [x for x in eco.get("seen") or () if isinstance(x, dict) and now - num(x.get("t")) < SEEN_S and x.get("id") != by]
            eco["seen"] = keep[-15:] + [{"id": by, "pos": list(pos), "deck": int(num(dev.get("deck"), 1)), "dev": dev["id"], "nid": nid,
                                         "t": round(now, 1)}]
        from . import alien_mind as AM
        AM.on_alarm(H, hive, "seen", nid, by, pos=pos)
        fx(H, {"t": "fx", "kind": "hollow_seen", "pos": [dev["a"][0] + 0.5, dev["a"][1] + 2.2, dev["a"][2] + 0.5]}, dev["a"])
        H.devices.log(dev, "seen", 1, who=self.first(H, by), place=self.hall(dev))
        unit = self.nearest(H, hive, pos, "sentinel")
        if unit is not None:
            H.devices.log(dev, "sent", 1, unit=self.first(H, unit.id))
        return True

    def nearest(self, H, hive, pos, caste=None):
        best = None
        for uid in hive.get("units") or ():
            u = H.s.npcs.active.get(uid)
            if u is None or not u.alive or caste and (u.d.get("hollow") or {}).get("caste") != caste:
                continue
            d = math.dist(u.pos, pos)
            if d < 40.0 and (best is None or d < best[0]):
                best = (d, u)
        return best[1] if best else None

    def side(self, H, hive, dev, n, near):
        """The side her eyes slide to for the one in front of her, -1 her left, 1 her right: away from the nearest of theirs, else
        toward the way out."""
        rx, rz = math.cos(n.yaw), -math.sin(n.yaw)
        u = self.nearest(H, hive, n.pos)
        if u is not None and math.dist(u.pos, n.pos) < 24.0:
            d = (u.pos[0] - n.pos[0]) * rx + (u.pos[2] - n.pos[2]) * rz
            return -1 if d > 0 else 1
        g = (hive.get("a") or {}).get("gate_in")
        if g:
            return 1 if (g[0] - n.pos[0]) * rx + (g[2] - n.pos[2]) * rz > 0 else -1
        return 1

    def learns(self, H, hive, dev, nid, now):
        """A Vigil who stands where the gate is knows the way out: a rumour of it, hers to whisper later."""
        try:
            from . import social as SOC
            SOC.learn(H, hive, nid, "route", at=(hive.get("a") or {}).get("gate_in") or dev["a"], deck=0, s=0.7, now=now)
        except Exception:
            errors.report("the Vigil Lantern: the way out, seen", who=nid)

    # ======================================================================================= out of the world, and back
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        s = self.seat(dev, nid, now - dtc)
        s["av"], s["want"], s["fl"], s["sg"], s["blank"], s["shut"] = AVERT_BG, CALM, 0.0, None, 0.0, False
        self.blank(dev["st"], 0 if s["dark"] is None and self.held_up(H, dev, nid) is None else 3)
        end = (sm.get("taken") or {}).get("end_t") if isinstance(sm, dict) else None
        s["end"] = float(end) if num(end, None) is not None else None
        self.advance(H, dev, s, now)

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        super().catch_up(H, hive, dev, slot, n, ah, dtc, now)
        s = self.seat(dev, n.id, now - dtc)
        if s["en"] is None:
            s["en"] = num(n.body.energy, 1.0)
        self.advance(H, dev, s, now)
        n.body.energy = clamp(min(n.body.energy, s["en"]))
        ah["eye"] = round(num(s["eye"]), 6)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        """She is out: her eyes are her own again, the glass stands open a while, everything set for her is put away."""
        pr, st = dev.setdefault("proc", {}), dev["st"]
        s = self.place(dev)
        ends = [t for t in (s.get("dark"), s.get("end")) if t is not None]       # (far away: her shift ended then, not at this step's end)
        s.clear()
        s.update(dict(FRESH, rep={}))
        pr["open_t"] = round(min([H.now()] + ends), 1)
        st.update(open=1, perch=0, hood=0, gd=0, fl=0.0, lt=0.0)
        pr["hood_t"] = None
        self.blank(st, 0)
        pr["lt"] = 0.0

    # ================================================================================================ the machine
    def work(self, H, hive, dev, dtc, now):
        st, pr = dev["st"], dev.setdefault("proc", {})
        nid = (dev.get("occ") or [None])[0]
        s = self.seat(dev, nid, now - dtc) if nid else self.place(dev)
        if nid:
            self.advance(H, dev, s, now)
            lit, s["lit"] = num(s.get("lit")), 0.0
            if lit > 0 and ECO.is_v2(hive):
                q = ECO.made(H, hive, dev, "lumen", lit / GH, occ=BG.occ_of(H, dev))
                if q > 0:
                    LG.put(hive, "lumen", q, dev)
        if num(pr.get("hood_t"), None) is not None and now >= pr["hood_t"] + BLANK_S:
            pr["hood_t"] = None                            # (a blank eye, noticed: the hive draws the lids up again)
            H.devices.log(dev, "lids", 1)
        lids = bool(nid) and s["dark"] is None and resting(now, num(s["t0"])) and self.held_up(H, dev, nid) is None
        st["hood"] = 1 if lids or self.hooded_to(dev) > now else 0
        if st.get("loop") and now >= num(pr.get("loop_t"), now) + LOOP_S:
            self.shut_junction(H, hive, dev)
        if st.get("open") and (nid or now >= num(pr.get("open_t"), now) + OPEN_S):
            st["open"] = 0
        if pr.get("spout") and now >= num(pr.get("spout_t"), now) + SPOUT_S:
            pr["spout"] = False
        self.settle(H, dev, now)
        return shown(dev, ROW["st"])

    def shut_junction(self, H, hive, dev):
        """The picture lives again, the junction is whole - and re-keyed: who comes back finds a new ring to catch."""
        dev["st"]["loop"] = 0
        if int(num(dev["proc"].get("jn"))):
            P.rekey(H, hive, dev, "loop")
        dev["proc"]["jn"] = 0

    def settle(self, H, dev, now):
        """What the tile shows of her light: the level she wants, reached at LT_RATE; nothing from an empty, dark or shaded glass."""
        st, pr = dev["st"], dev.setdefault("proc", {})
        s = self.place(dev)
        nid = (dev.get("occ") or [None])[0]
        on = bool(nid) and s.get("dark") is None and self.held_up(H, dev, nid) != "stopped"
        want = 0.0 if not on or st.get("shade") else num(s.get("want"), CALM)
        dt = max(0.0, now - num(pr.get("lt_t"), now))
        cur = num(pr.get("lt"))
        cur = want if abs(want - cur) <= LT_RATE * dt else cur + math.copysign(LT_RATE * dt, want - cur)
        pr["lt"], pr["lt_t"] = cur, now
        st["lt"] = round(cur, 1)
        st["fl"] = round(num(s.get("fl")), 1) if on and want > 0 else 0.0

    # --------------------------------------------------------------------------------------------- the hive's hands
    def water(self, H, hive, dev, by=None):
        """A Drone pours a flask into her spout: she drinks while the cisterns are low."""
        pr = dev.setdefault("proc", {})
        pr["spout"], pr["spout_t"] = True, round(H.now(), 1)
        self.drink(H, dev)
        return True

    def drink(self, H, dev):
        n = H.s.npcs.active.get((dev.get("occ") or [None])[0])
        if n is not None and not n.body.unconscious:          # (nothing is poured into a woman who cannot swallow)
            n.body.thirst = max(0.0, n.body.thirst - 0.3)

    def service(self, H, hive, dev, by=None):
        """A Wright's round: the shade up, the picture live, the junction shut, the stalk grown together."""
        st, pr = dev["st"], dev.setdefault("proc", {})
        st.update(shade=0, hood=0)
        if st.get("rel") == 2:
            st["rel"] = 0
        pr["hood_t"] = None
        self.shut_junction(H, hive, dev)
        return True

    # ============================================================================================ the hooks of her mind
    def scores(self, c, d, cm, now):
        v = cm.get("vg")
        out = {"watch": 0.5 + 0.3 * d["watch"] + 0.2 * max(0.0, d["endure"]) - 0.4 * c["tired"], "flare": -1.0,
               "doze": 0.9 * c["tired"] + (0.15 if c["night"] else 0.0) + 0.3 * c["quell"] - 0.35 - (0.8 if v else 0.0),
               "avert": -1.0, "guide": -1.0}
        if v:
            dear = 0.35 if v.get("dear") or v.get("run") else 0.0
            out["avert"] = 0.25 + 0.6 * max(0.0, d["resist"]) + 0.5 * c["kind"] + dear - 0.35 * c["F"] - (0.2 if c["al_d"] < 5.0 else 0.0)
            # hope is not hers to hide: the more of it she has, and the less she is on her guard, the more the glass says so
            out["flare"] = 0.2 + 0.8 * c["hope"] + 0.2 * c["kind"] - 0.4 * c["F"] - 0.5 * max(0.0, d["resist"])
            if v.get("you"):
                out["guide"] = 0.15 + 0.4 * c["hope"] + 0.4 * c["courage"] + 0.5 * max(0.0, d["resist"]) - 0.3 * c["F"]
        return out

    def body_text(self, n, now):
        eye = num((n.d.get("ahold") or {}).get("eye"))
        if eye > 0.45:
            return "Your eyes stream and burn; the hall swims in green."
        if eye > 0.2:
            return "Your eyes are dry and sore from looking."
        return "A net lies over your sleeves and shoulders, light as cobweb, and it glows when you feel anything."

    # =========================================================================================== what the panel reads
    def first(self, H, who):
        return str(P._txt(H.name_of(who)) or "someone").split()[0] if who else "nobody"

    def hall(self, dev):
        return HALLS.get(dev.get("hall") or dev.get("room"), "the throat")

    def session_s(self, H, hive, dev, slot, med):
        return ROW["session"]["cap_h"] * GH

    def lamp_word(self, dev, s, occ, H=None):
        st = dev.get("st") or {}
        if not occ:
            return "empty"
        if s.get("dark") is not None:
            return "dark"
        up = self.held_up(H, dev, occ) if H is not None else None
        if up:
            return up                                        # (nothing runs, nothing is sent)
        if st.get("rel") == 2:
            return "blind"
        if st.get("loop"):
            return "looped"
        if self.hooded_to(dev) > num(s["at"]):
            return "hooded"
        if s.get("shut"):
            return "asleep"
        return "averted" if st.get("rel") == 1 else "resting" if resting(num(s["at"]), num(s["t0"])) else "sending"

    def left(self, dev, s, now, secs):
        """(eye strain, seconds watched, seconds her light still burns) over the next secs - her own waking hours counted, and a
        sleeper's eyes taken as open: she may wake at any moment."""
        if s.get("nid") is None or s.get("dark") is not None or secs <= 0:
            return num(s.get("eye")), 0.0, 0.0
        gone = None if s.get("en") is None else now + max(0.0, s["en"] - ENERGY_STOP) * GH / (self.drain_h(dev, s) + LIVE_H)
        eye, dark, saw = watch(num(s["eye"]), now, now + secs, num(s["t0"]), self.hooded_to(dev), gone)
        return eye, saw, secs if dark is None else dark - now

    def exposure(self, H, hive, dev, slot, n, sm):
        s = self.look(H, dev)
        secs = min(GH, P.horizon_s(H, hive, dev, slot, self, n, sm))
        if s.get("nid") is None or s.get("dark") is not None or secs <= 0:
            return {"eye": 0.0, "energy": 0.0}
        # (each as if the other never stopped it, and no blink-rest counted: neither a kindness nor a second's waiting reads as more.
        # The hood counts until the hive has drawn the lids up, on the machine's own beat (work) - not until its hour by the clock,
        # which can run out while the player holds a button that has nothing to do with it)
        under = num((dev.get("proc") or {}).get("hood_t"), None) is not None
        return {"eye": 0.0 if under else EYE_H * secs / GH, "energy": self.drain_h(dev, s) * secs / GH}

    def vals(self, H, hive, dev, slot, n, sm):
        st, pr, now = dev.get("st") or {}, dev.get("proc") or {}, H.now()
        s = self.look(H, dev)
        occ = (dev.get("occ") or [None])[0]
        word = self.lamp_word(dev, s, occ, H)
        sends = word == "sending"
        lt, charge = num(st.get("lt")), clamp(num((dev.get("tray") or {}).get("lumen")))
        if occ and pr.get("lt_t") is None and word == "sending":
            lt = CALM                                           # (she stands there and nothing has been worked out yet: what she begins with)
        end = self.end_of(H, occ) if occ else now
        shift = clamp(end - now, 0.0, 8.0 * GH)
        eye, saw, lit = self.left(dev, s, now, shift) if occ else (0.0, 0.0, 0.0)
        nerve, water = ECO.level(hive, "nerve", dev), ECO.level(hive, "water", dev)
        c = (now - num(s["t0"])) % BLOCK_S if occ else 0.0
        hooded = bool(st.get("hood")) or bool(s.get("shut")) or word in ("dark", "resting", "empty", "eased", "stopped")
        k = lt / HI
        sees = []
        if n is not None and not hooded:
            for oid, d, run, dear in self.strangers(H, n)[:4]:
                sees.append({"who": self.first(H, oid), "what": "a runaway" if run else "a stranger", "d": "%d m" % round(d)})
            for pc in (getattr(n, "percepts", None) or ()):
                if len(sees) < 8 and pc.get("kind") == "person" and (pc.get("hollow") or self.owned(H, pc)):
                    sees.append({"who": self.first(H, pc.get("id")), "what": str(pc.get("hollow") or "held"), "d": "%d m" % round(num(pc.get("dist")))})
        eyes = []
        if occ and s.get("dark") is None:
            t0 = now
            for i in range(9):
                eyes.append([i, round(self.left(dev, s, t0, i * GH)[0], 3)])
        g = s.get("sg")
        lamps = self.lamps(H, hive, dev)
        return {
            "word": word, "lt": round(lt, 1), "light": round(lt, 1) if occ else None, "hooded": hooded, "eye": round(num(s["eye"]), 3), "jn": int(num(pr.get("jn"))),
            "eye_x": 0.0 if hooded else 1.0, "drain_x": self.drain_h(dev, s) / ENERGY_H if occ and word not in ("dark", "eased", "stopped") else 0.0,
            "by_hand": self.hooded_to(dev) > now, "out_cold": bool(n is not None and n.body.unconscious),
            "seal": int(num(s.get("seal"))), "vent": bool(s.get("vent")), "charge": round(charge, 3), "full": charge >= 1.0 - 1e-6,
            "sees": sees, "eyes": {"pts": eyes or [[0, 0.0]], "now": 0},
            "face": {"brow": round(num(st.get("fl")), 2), "eyes": 0.1 if hooded or st.get("rel") == 1 else 0.9, "mouth": 0.3},
            "burn": T.held_words(lit) if lit > 0 else "no longer", "saw": T.held_words(saw) if saw > 0 else "nothing more",
            "rest": "under the hood now" if st.get("hood") else "none by night" if occ and night(now)
                    else T.held_words(max(0.0, BLOCK_S - REST_S - c)) if occ and s.get("dark") is None else "nobody to rest",
            "reach": "%d m" % round(lt), "after": "%.0f to %.0f s" % (3.0 * (2.0 - nerve), 6.0 * (2.0 - nerve)),
            "wave": {"hz": round(0.3 + 0.7 * num(st.get("fl")), 2), "amp": round(k * (0.25 + 0.6 * num(st.get("fl"))), 2), "ph0": 0.0},
            "sleeves": round(k, 2), "held_back": round(num(s.get("av")), 2) if occ else 0.0,
            "train": {"e": {"look": 0.0 if hooded else 1.0, "glow": round(k, 2), "send": 1.0 if sends else 0.0,
                            "tell": 1.0 if sends and g else 0.0, "fill": round(k, 2)},
                      "n": {"hood": 1 if hooded else 0, "stalk": 2 if word == "blind" else 1 if word == "looped" else 0}},
            "lens": {"angle": round(math.floor(now / 3.0) * math.radians(4.0) % math.tau, 3),
                     "cells": [0.1 if hooded else (1.0 if g and i % 3 == 0 else 0.55) for i in range(12)]},
            "cell": [round(clamp(charge * 8 - i), 2) for i in range(8)],
            "knots": {"cells": [0.0 if word == "blind" else 1.0 if sends and int(now) % 8 == i else 0.35 for i in range(8)]},
            "lamps": lamps, "count": "%d of %d lit" % (sum(1 for x in lamps if x["s"] != "dark"), len(lamps)),
            "news": sum(1 for x in (hive.get("eco") or {}).get("seen") or () if isinstance(x, dict) and now - num(x.get("t")) < SEEN_S),
            "nerve": round(nerve, 2), "water": round(water, 2),
            "ring": "still" if st.get("loop") else ("shut", "pulsing", "caught")[min(2, int(num(pr.get("jn"))))],
            "loop_left": T.held_words(max(0.0, num(pr.get("loop_t")) + LOOP_S - now)) if st.get("loop") else "a live picture",
            "said": {"empty": "Nobody stands in the glass. The hall is as dark as the hall is.",
                     "eased": "Her body is failing. The glass asks nothing of her until somebody comes.",
                     "stopped": "The machine stands still. She is a woman in a glass, and nothing more.",
                     "asleep": "She sleeps on her feet. The light is low, and the lenses see nothing.",
                     "dark": "Her eyes gave out. The perch has her weight, and somebody will come for her.",
                     "blind": "She sees. The stalk carries nothing.", "looped": "The Cantor is looking at an empty hall.",
                     "hooded": "Under the hood her eyes are shut. The glass still burns.",
                     "resting": "The hive lets her blink. It counts the seconds.",
                     "averted": "She has turned her face to the bone. She saw nothing, she would say.",
                     "sending": "What she looks at, the Cantor sees."}[word]}

    def lamps(self, H, hive, dev):
        """The other glasses of the hive, by deck: whose light, how bright."""
        out = []
        for x in (hive.get("devices") or {}).values():
            if x.get("kind") != "vigil" or len(out) >= 12:
                continue
            st, o = x.get("st") or {}, (x.get("occ") or [None])[0]
            lt = num(st.get("lt"))
            out.append({"at": self.hall(x) + (" (here)" if x is dev else ""), "who": self.first(H, o), "s": "%d" % round(lt) if lt > 0 else "dark"})
        return out

    def lamp(self, H, hive, dev):
        return self.lamp_word(dev, self.look(H, dev), (dev.get("occ") or [None])[0], H) if (dev.get("occ") or [None])[0] else None

    def emergency(self, H, hive, dev, slot):
        super().emergency(H, hive, dev, slot)
        self.now_to(H, dev)["seal"] = 2

    # ------------------------------------------------------------------------------------------------------ the verbs
    def now_to(self, H, dev):
        """Her record brought up to this moment before anything of hers is changed."""
        nid = (dev.get("occ") or [None])[0]
        if not nid:
            return self.place(dev)
        s = self.seat(dev, nid, H.now())
        self.advance(H, dev, s, H.now())
        return s

    def do_perch(self, H, hive, dev, slot, arg, by, conn):
        self.now_to(H, dev)
        dev["st"]["perch"] = 1

    def do_vent(self, H, hive, dev, slot, arg, by, conn):
        self.now_to(H, dev)["vent"] = True
        self.comfort(H, dev, "warm air at my feet")

    def do_water(self, H, hive, dev, slot, arg, by, conn):
        n = H.s.npcs.active.get(dev["occ"][slot])
        if n is None:
            return T.WHY["far"]
        if n.body.unconscious:
            return OUT_COLD
        self.drink(H, dev)
        self.comfort(H, dev, "somebody gave me water")

    def comfort(self, H, dev, why):
        n = H.s.npcs.active.get((dev.get("occ") or [None])[0])
        if n is not None:
            n.mind.feel("contentment", 0.15, None, why, None, H.now())

    def do_hood(self, H, hive, dev, slot, arg, by, conn):
        s = self.now_to(H, dev)
        dev["st"]["hood"], dev["st"]["gd"], s["sg"] = 1, 0, None
        dev["proc"]["hood_t"] = round(H.now(), 1)

    def do_shade(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["shade"] = 1

    def do_junction(self, H, hive, dev, slot, arg, by, conn):
        dev.setdefault("proc", {})["jn"] = 1

    def do_catch(self, H, hive, dev, slot, arg, by, conn):
        jn = int(num(dev.setdefault("proc", {}).get("jn")))
        if jn != 1:
            return "Open the junction first." if jn < 1 else T.WHY["lock_open"]
        dev["proc"]["jn"] = 2

    def do_close(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["loop"] = 1
        dev["proc"]["loop_t"] = round(H.now(), 1)

    def do_blind(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["rel"] = 2

    def do_latch1(self, H, hive, dev, slot, arg, by, conn):
        self.now_to(H, dev)["seal"] = 1

    def do_latch2(self, H, hive, dev, slot, arg, by, conn):
        self.now_to(H, dev)["seal"] = 2

    def do_cell(self, H, hive, dev, slot, arg, by, conn):
        """Her charge goes into the battery and a cell comes out of it (take:lumen_cell:1): never below the care reserve (audit D3)."""
        tray = dev.setdefault("tray", {})
        if num(tray.get("lumen")) < 1.0 - 1e-6:
            return "Her charge is not full."
        tray["lumen"] = max(0.0, num(tray["lumen"]) - 1.0)
        ECO.put(hive, "lumen", 1.0, dev)

    # ================================================================================================== the table
    controls = P.Controls(
        head=[W.gauge("light", "Her light", src="fn:light", lo=0, hi=14, dec=1, marks=[(6, "despair", 2), (11, "calm", 0)],
                      bands=[(0, 6, 2), (6, 8, 1)], tip="What she feels is how bright the hall is, and how far she sees."),
              W.lamp("relay", "The relay", {"sending": ("Sending", 0), "averted": ("Averted", 1), "blind": ("Blind", 2), "hooded": ("Hooded", 1),
                                            "looped": ("Looped", 1), "resting": ("Blinking", 0), "dark": ("Dark", 2), "empty": ("Empty", 1),
                                            "asleep": ("Asleep", 1), "eased": ("Eased", 1), "stopped": ("Stopped", 2)},
                     src="fn:word")],
        tabs={
            "held": [
                W.section("s_eyes", "Her eyes", [
                    W.meter("eye", "Eye strain", src="fn:eye", lo=0, hi=1, dec=2, marks=[(EYE_STOP, "her light goes dark", 2)], scope="slot"),
                    W.curve("eyes", "Strain, hour by hour", src="fn:eyes", xhi=8, yhi=1, xunit="h", marks=[(EYE_STOP, "dark", 2)], scope="slot"),
                    W.readout("rests", "The hood", rows=[("rest", "Next blink", "fn:rest"), ("saw", "Still to watch", "fn:saw")], scope="slot"),
                    W.face("face", "Her face", src="fn:face", scope="slot")]),
                W.section("s_glow", "Her light", [
                    W.spark("flicker", "Flicker", src="fn:lt", n=60, every=1.0),
                    W.wave("waver", "How it wavers", src="fn:wave", shape="breath", scope="slot"),
                    W.readout("burns", "What it does", rows=[("reach", "She sees as far as", "fn:reach"), ("burn", "It burns another", "fn:burn")], scope="slot"),
                    W.meter("energy", "Energy", src="vit.energy", lo=0, hi=1, dec=2, marks=[(ENERGY_STOP, "her light goes dark", 2)], scope="slot")]),
                W.list("sees", "What she sees", cols=[("who", "Who"), ("what", "What"), ("d", "How far")], src="fn:sees", scope="slot"),
                W.note("said", "The glass", src="fn:said", scope="slot"),
                W.seq("out")],
            "machine": [
                W.flow("train", "From her eyes to the dais", src="fn:train",
                       nodes=[{"id": "her", "label": "Her eyes", "x": 0, "y": 0.3, "kind": "gland"}, {"id": "hood", "label": "Lens hood", "x": 0.3, "y": 0.1, "kind": "bone"},
                              {"id": "stalk", "label": "Optic stalk", "x": 0.65, "y": 0.1, "kind": "bone"}, {"id": "dais", "label": "The dais", "x": 1, "y": 0.3, "kind": "gland"},
                              {"id": "net", "label": "Net", "x": 0.3, "y": 0.8, "kind": "gland"}, {"id": "cell", "label": "Cell", "x": 0.8, "y": 0.8, "kind": "bone"}],
                       edges=[{"id": "look", "a": "her", "b": "hood", "res": "nerve"}, {"id": "send", "a": "hood", "b": "stalk", "res": "nerve"},
                              {"id": "tell", "a": "stalk", "b": "dais", "res": "nerve"}, {"id": "glow", "a": "her", "b": "net", "res": "calm"},
                              {"id": "fill", "a": "net", "b": "cell", "res": "power"}]),
                W.ring("lens", "The lens ring", n=12, src="fn:lens"),
                W.series("knots", "Knots of the stalk", n=8, src="fn:knots"),
                W.bars("drives", "The net", items=[("sleeves", "Light in the net", "fn:sleeves"), ("avert", "Held back by her", "fn:held_back")]),
                W.strip("cell", "The charge in the base", n=8, src="fn:cell"),
                W.readout("delay", "The relay", rows=[("after", "A sighting takes", "fn:after"), ("loop_left", "The picture", "fn:loop_left")])],
            "hive": [
                W.meter("nerve", "Nerve of this deck", src="fn:nerve", lo=0, hi=1, dec=2, tip="A dull nerve carries her sightings slowly."),
                W.meter("water_l", "Water in the cisterns", src="fn:water", lo=0, hi=1, dec=2, marks=[(0.25, "a Drone fills her spout", 1)]),
                W.readout("lights", "The hive's lanterns", rows=[("count", "Burning", "fn:count"), ("news", "Strangers seen", "fn:news")]),
                W.list("lamps", "Every glass", cols=[("at", "Where"), ("who", "Who"), ("s", "Light")], src="fn:lamps", max=12)],
            "tamper": [
                W.lamp("pulse", "Junction ring", {"shut": ("Shut", 0), "pulsing": ("Pulsing", 1), "caught": ("Caught", 1), "still": ("Still", 2)}, src="fn:ring",
                       tip="It dims once a turn. The frame is loose at its dimmest."),
                W.seq("loop"), W.lock("loop")]},
        verbs=[
            Verb("perch", "care", on="slot", label="Lower the perch", when=lambda c: "She is seated." if c.v["st.perch"] else None),
            Verb("vent", "care", on="slot", label="Open the warm vent", when=lambda c: "The vent is open." if c.v["vent"] else None),
            Verb("water", "care", on="slot", label="Give her water", cd=20.0 / 60.0 * GH, when=lambda c: OUT_COLD if c.v["out_cold"] else None),
            Verb("hood", "care", on="slot", label="Hood her eyes", when=lambda c: "Her eyes are hooded." if c.v["by_hand"] else None,
                 tip="She rests and reports nothing. The hive notices a blank eye after an hour."),
            Verb("latch1", "release", on="slot", label="Break the first seal", hold=1.0, when=lambda c: T.WHY["latched"] if c.v["seal"] >= 1 else None),
            Verb("latch2", "release", on="slot", label="Break the second seal", hold=1.0,
                 when=lambda c: "Break the first seal first." if c.v["seal"] < 1 else T.WHY["latched"] if c.v["seal"] >= 2 else None),
            Verb("free", "release", on="slot", label="Open the glass", hold=1.0, fx="free", when=lambda c: None if c.v["seal"] >= 2 else "Break the seals first."),
            Verb("shade", "sabotage", label="Lower the shade", alarm=Alarm(found=0.03), effect="-", when=lambda c: "The shade is down." if c.v["st.shade"] else None),
            Verb("junction", "sabotage", label="Open the junction", hold=2.0, effect="(step)", when=lambda c: T.WHY["lock_open"] if c.v["jn"] >= 1 else None),
            Verb("catch", "sabotage", label="Catch the frame", effect="(step)"),      # (do_catch says why not: a lock shows no reason of its own)
            Verb("close", "sabotage", label="Seal the junction", effect="-", alarm=Alarm(found=0.05),
                 when=lambda c: "Catch the frame first." if c.v["jn"] < 2 else T.WHY["latched"] if c.v["st.loop"] else None),
            Verb("blind", "sabotage", label="Blind the relay", effect="-", alarm=Alarm(now=0.10, why="blind"),
                 when=lambda c: "The relay is cut." if c.v["st.rel"] == 2 else None),
            Verb("cell", "loot", label="Take the charge", gives=("lumen_cell", 1), effect="take:lumen_cell:1",
                 when=lambda c: None if c.v["full"] else "Her charge is not full.")],
        seqs=[Seq("out", "release", on="slot", label="Free her", steps=[
                  Step("latch1", done=lambda v: v["seal"] >= 1), Step("latch2", done=lambda v: v["seal"] >= 2, ready=lambda v: v["seal"] >= 1, why="Break the first seal first."),
                  Step("free", done=lambda v: v["occ"] is None, ready=lambda v: v["seal"] >= 2, why="Break the seals first.")]),
              Seq("loop", "sabotage", on="device", label="Loop the frame", tab="tamper", steps=[
                  Step("junction", done=lambda v: v["jn"] >= 1), Step("catch", done=lambda v: v["jn"] >= 2, ready=lambda v: v["jn"] >= 1, why="Open the junction first."),
                  Step("close", done=lambda v: v["ring"] == "still", ready=lambda v: v["jn"] >= 2, why="Catch the frame first.")])],
        locks=[Lock("loop", "timing", label="Catch the frame", verb="catch", ok_text="The frame is caught.", bad_text="The picture jumps.", tab="tamper")],
        overload=True, vit=("energy", "hr", "stress", "con"),
        cos=[Cos("glass", "swatch", "Glass tint", "#1e4a32", choices=["#1e4a32", "#2a2a2a", "#4a3a18", "#1a3a4a", "#3a1f2a", "#38401c"])],
        presets={"Hive": {"glass": "#1e4a32"}, "Smoke": {"glass": "#2a2a2a"}, "Amber": {"glass": "#4a3a18"}},
        logs={"seen": "Seen: {who} at {place}", "sent": "Sentinel {unit} sent", "averted": "She looked away", "dark": "Her light is out",
              "lids": "A blank eye. The lids are drawn up", "replaced": "Blank an hour. Another will stand here"},
        states={"sending": ("sending", 0), "averted": ("averted", 1), "blind": ("blind", 2), "hooded": ("hooded", 1), "looped": ("looped", 1),
                "resting": ("blinking", 0), "dark": ("dark", 2), "eased": ("eased", 1), "empty": ("empty", 0),
                "asleep": ("asleep", 1), "stopped": ("stopped", 2)},
        toll={"eye": "fn:eye_x", "drain": "fn:drain_x", "hooded": "fn:hooded"}, exposure=("eye", "energy"), procedure=("dev.occ",))


def light_at(H, pos, r=16.0):
    """How bright the Vigils make `pos` (0..1): each one's living light, falling one level a block, as the game's lamps do.  For the
    perception's sight in the dark, which reads only the block's own fixed level."""
    best = 0.0
    try:
        for hive in (H.hives or {}).values():
            for dev in (hive.get("devices") or {}).values():
                if dev.get("kind") == "vigil":
                    a, lt = dev["a"], num((dev.get("st") or {}).get("lt"))
                    if lt > best and abs(a[1] - pos[1]) < 4.0:
                        best = max(best, lt - math.dist((a[0] + 0.5, a[2] + 0.5), (pos[0], pos[2])))
    except Exception:
        errors.report("the Vigil Lanterns' light")
    return clamp(best / 15.0)
