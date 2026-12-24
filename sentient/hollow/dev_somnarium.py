"""The Somnarium (docs/hollow-kinds/somnarium.md): four beds under one low fringe of glass filaments, on deck 3's Night
Ward, and over them the hive's shift clock.  The labour shifts sleep here; the clock's bell calls the next one up.

* Sleep.  She settles (SETTLE_S clock seconds; sooner under a dimmed canopy) and drops off.  Her sleep is a function of the
  clock seconds she has slept and nothing else (stage_at): cycles of CYCLE_S, each light, then deep, then dreaming - and
  from cycle to cycle the deep part shrinks and the dreams grow longer, as anybody's do.  So one background step of a day
  lands where a day of one-second steps does.
* What it gives back: energy ENERGY_NET an hour net of what living costs her, strain STRAIN_H, stress STRESS_H, everything
  else at the pace it mends outside.  A dark canopy (no power, stopped) halves that: she sleeps all the same.
* Lying awake.  An anxious, frightened woman does not drop off (her own mode `lie_awake`): she rests at AWAKE_K of the
  energy until she calms.  It is no will flag: she is not refusing anything.
* Dreams are made of what she remembers: one of her own memories, the vivid ones likelier, not one she dreamed of lately.
  Waking she keeps one dream a night, and no more than DREAMS of them at all: they never crowd out her life.
* A frightened woman's dream turns on her, once a night: she starts up, and the women in the next beds stir - if they
  sleep lightly.  The deep sleepers hear nothing.  Those awake together whisper.  What she says and feels of her night keeps
  real-second floors (RT): however fast the clock runs, she is not worn down by it.
* Waking her gently takes WAKE_S: deep sleep, light, eyes open.  Then she is awake for UP_S, and sleeps again if let be.
* The shift clock.  st.sh is its phase over the eight hours (alloc.shift_n).  In shift n the beds are group (n - 1) % 3's,
  who worked the shift before (alloc.rosters).  In the last DUE_S before the bell a Keeper calls up every roster's woman who
  lies here and leads her to the shelves, so that the next shift finds its beds; whoever is still here when the bell rings is
  woken by it.  Cut (sabotage shift_cut), it hangs where it stopped, every one in the hive with it (st.cut): no bell, no
  rosters, and the sleepers sleep on, until a Wright restarts the very clock that was cut.
* Nobody on no roster keeps a bed she needs no longer: once she is rested (slept_out) and a holding place is free the same
  Keeper calls her up and leads her there, whatever the Cantor is busy with.

dev["proc"]: s [a record a bed], n (the shift the bell last rang for), due (a bit a bed: whom the Keeper is to call up or,
rested, to lead out),
due_t, cut (0 / 1: this is the clock that was cut), halt_t.
"""
import math

from ..core import errors
from ..core.rng import clamp, rng_for, weighted_choice
from . import alloc as A
from . import economy as ECO
from . import panel as P
from . import panel_text as T
from .devices import Kind, failing, hive_hand, register
from .dev_basic import from_spec
from .dev_cradle import drift, f_, has_caste, med_of, settle, fresher, shown, sm_med, stamp, tell, unseen, near_player
from .kspec.somnarium import ROW
from .panel import Alarm, ArgSpec, Cos, Dial, Seq, Step, Verb
from .panel import Wd as W

GH = ECO.GAME_HOUR
CYCLE_S = 75.0             # clock s of one cycle of sleep (an hour and a half)
SETTLE_S = 12.0            # ... from lying down to dropping off, under the canopy as the hive sets it
WAKE_S = 20.0              # ... from a hand on the bed's rail to open eyes
UP_S = 100.0               # ... she stays awake then, left alone
DUE_S = 75.0               # ... before the bell that those whose night it ends are to be called up
NIGHT_S = A.SHIFT_H * GH   # ... a night: one bad dream, one dream remembered
DREAMS = 3                 # dreams of the beds she carries about with her, at most
DREAM_TEXT = "I dreamed of it again: "
RT = {"nightmare": 90.0, "dreaming": 25.0, "stirred": 25.0, "woken": 10.0, "shift": 10.0}      # real seconds between two
AWAY = ("shelfward", "berth")      # where a woman led out of the beds goes (the exit's own destinations)
DEPTH = (0.0, 0.45, 1.0, 0.6)     # how deep each stage is (the canopy's light over her)
ENERGY_NET = 0.3           # energy a game hour, net
LIVING = 0.045             # ... and what living costs her meanwhile (Body.tick, at no exertion)
STRAIN_H, STRESS_H = -0.06, -0.04
AWAKE_K = 0.6              # lying awake: this much of the energy
WARM_K, DARK_K = 0.25, 0.5        # a warmer bed mends strain, a darker canopy stress, at most this much faster
RESTED = (0.2, 0.85)       # strain under, energy over: she needs the bed no longer (the row's own exit)
FEAR_DREAM = 0.5           # above this fear a dream turns on her
OTHER = {"plasma": -0.25, "hoarse": -0.2, "hb": -0.06, "plt": -0.25, "tone": -0.02}      # a game day, as outside
BED_H = 0.62               # m: the bed's surface over the floor (poses.SEATS.bed)
BED_MID = 0.5              # m: from the head's cell toward the feet's, to the middle of the bed
WHISPER = 2.6              # m: how far a whisper carries (the row's social.range)
HIP_K = 0.376 / 1.67          # ... and from there to her hips, of her height: a lying figure's origin (it centres her on the bed)
UNSEEN_H = {c["job"]: c["unseen_h"] for c in ROW["chores"]}
STAGES = ("awake", "light sleep", "deep sleep", "dreaming")
FRESH = {"id": None, "sl": 0.0, "aw": SETTLE_S, "wk": None, "eased": 0, "kept": 0, "nm": None}      # (nm: her last bad dream)


def height_of(n):
    return clamp(f_(n.phen.get("height"), 1.67), 1.4, 2.0) if n is not None else 1.67


def parts_of(cycle):
    """(light, deep, dreaming) shares of her cycle-th cycle of sleep (0 the first)."""
    deep = max(0.15, 0.55 - 0.1 * cycle)
    rem = min(0.5, 0.15 + 0.08 * cycle)
    return 1.0 - deep - rem, deep, rem


def stage_at(sl):
    """The stage of a woman who has slept sl clock seconds: 0 awake (not asleep yet), 1 light, 2 deep, 3 dreaming."""
    if not sl > 0.0:
        return 0
    c, x = divmod(sl, CYCLE_S)
    light, deep, _ = parts_of(int(c))
    x /= CYCLE_S
    return 1 if x < light else 2 if x < light + deep else 3


def bed_stage(rec, now):
    """Her stage now, waking included: coming up through light sleep, then awake."""
    if rec["wk"] is not None:
        t = now - rec["wk"]
        return 1 if t < WAKE_S and rec["sl"] > 0.0 else 0
    return stage_at(rec["sl"])


def advance(rec, dt, now, dark=0.0, restless=False):
    """Her sleep over the dt clock seconds that end now, in closed form (any split of dt gives the same record)."""
    left = max(0.0, dt)
    if rec["wk"] is not None:
        end = rec["wk"] + WAKE_S + UP_S
        if now - rec["wk"] >= WAKE_S:
            rec["sl"] = 0.0
        if now < end:
            return
        rec.update(wk=None, sl=0.0, aw=SETTLE_S)
        left = min(left, now - end)
    if restless and rec["sl"] <= 0.0:
        return
    if rec["aw"] > 0.0:
        k = 1.0 + dark
        used = min(left, rec["aw"] / k)
        rec["aw"] = max(0.0, rec["aw"] - used * k)
        if rec["aw"] < 1e-9:
            rec["aw"] = 0.0
        left -= used
    if rec["aw"] <= 0.0 and left > 0.0:
        rec["sl"] += left


def effort(hive, dev):
    """The share of itself the canopy gives, 0..1: none stopped or dark, less on a dimmed deck."""
    if not ECO.running(dev):
        return 0.0
    return clamp(ECO.rate(hive, dev) / max(0.6, f_(dev.get("mx"), 1.0)))


def shift_of(hive):
    sh = ((hive or {}).get("eco") or {}).get("shift")
    return sh if isinstance(sh, dict) else {}


def line_of(hive, nid):
    """(the kind she works at, her roster group 0..2: A, B, C); (None, None) for a woman on no roster."""
    for kind, groups in (shift_of(hive).get("roster") or {}).items():
        for i, g in enumerate(groups if isinstance(groups, (list, tuple)) else ()):
            if isinstance(g, (list, tuple)) and nid in g:
                return kind, i
    return None, None


def group_of(hive, nid):
    """Her roster group, 0..2 (A, B, C), or None."""
    return line_of(hive, nid)[1]


def phase(now):
    """The shift clock's phase, 0..1."""
    return clamp((now - A.shift_start(A.shift_n(now))) / (A.SHIFT_H * GH), 0.0, 1.0)


def last_hour(now):
    """The bell is near: those whose night it ends are to be up."""
    return A.shift_start(A.shift_n(now) + 1) - now <= DUE_S


def abed(grp, n):
    """Are the beds this roster group's in shift n?  (alloc.rosters: the shift after the one it worked)"""
    return grp == (n - 1) % 3


def ready(H, n, key):
    """At least RT[key] real seconds since her last `key` (a floor a fast clock cannot shorten: the hold's runtime dict,
    never saved)."""
    rt = getattr(n, "ahold_rt", None)
    if not isinstance(rt, dict):
        return True
    t, last = H.s.tick_n * 0.05, rt.get("som:" + key)
    if last is not None and 0.0 <= t - last < RT[key]:
        return False
    rt["som:" + key] = t
    return True


def first_name(H, nid):
    return str(H.name_of(nid) or "someone").split()[0]


class Reads(dict):
    """A place's values: what the chips of the row show at once, the rest worked out when one of it is asked for (three of
    the four places a pass looks at are asked for their chip alone)."""
    __slots__ = ("rest",)

    def __init__(self, chip, rest):
        super().__init__(chip)
        self.rest = rest

    def fill(self):
        rest, self.rest = self.rest, None
        if rest is not None:
            self.update(rest())

    def __contains__(self, k):
        return dict.__contains__(self, k) or (self.fill() or dict.__contains__(self, k))

    def __missing__(self, k):
        if self.rest is None:
            raise KeyError(k)
        self.fill()
        return self[k]

    def get(self, k, d=None):
        return self[k] if k in self else d


@register
@from_spec
class Somnarium(Kind):
    kind = "somnarium"
    med_drift = True

    def st0(self, dev):
        return {"stage": "0000", "dim": 0.0, "warm": 0.0, "sh": 0.0, "wake": 0, "cut": 0}

    def body_at(self, dev, slot, n=None):
        """On her back on her own bed: the middle of its two cells (head at the anchor's row, feet the next), facing as the
        bed does.  The layout's own cells win; without them the row runs along the device's left, two metres a bed."""
        (x, y, z), yaw = super().body_at(dev, slot, n)
        fx, fz = -math.sin(yaw), -math.cos(yaw)               # (a yaw of 0 faces -z)
        if not isinstance(dev.get("sc"), list):
            rx, rz = math.cos(yaw), -math.sin(yaw)            # her right hand's side
            x, z = x - 2.0 * slot * rx, z - 2.0 * slot * rz
        mid = BED_MID + HIP_K * height_of(n)
        return [x + mid * fx, y - 0.0625 + BED_H, z + mid * fz], (yaw + math.pi) % (2.0 * math.pi)

    # ---------------------------------------------------------------------------------------------- a bed's record
    def rec(self, dev, slot, nid=None):
        """The bed's record, for writing; a new sleeper's starts afresh."""
        s = dev.setdefault("proc", {}).setdefault("s", [])
        while len(s) <= slot:
            s.append(dict(FRESH))
        if nid is not None and s[slot].get("id") != nid:
            s[slot] = dict(FRESH, id=nid)
        return s[slot]

    def look(self, dev, slot):
        """... and for reading: a copy, with defaults."""
        return dict(FRESH, **P._place(dev, slot))

    def dark(self, dev):
        return clamp(1.0 - f_(P.dial(dev, "dim"), 1.0))

    def warmth_up(self, dev):
        return clamp((f_(P.dial(dev, "warm"), 36.6) - 36.6) / 0.3)

    def rest(self, med, k, h, warm):
        """What h game hours here do to her lasting record (tick and bg both)."""
        drift(med, h, dict(OTHER, strain=STRAIN_H * 24.0 * k * (1.0 + WARM_K * warm)))

    # ---------------------------------------------------------------------------------------------- in the world
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        self.rec(dev, slot, n.id)
        ah["sn"] = A.shift_n(now)
        ah["stg"] = 0

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        if not n.alive or not n.d.get("ahold"):
            return []
        med = med_of(n)
        if fresher(H, n, med):
            settle(H, n, now, now - f_(ah.get("last", now), now))
        r = self.rec(dev, slot, n.id)
        restless = ah.get("m") == "lie_awake"
        advance(r, dtc, now, self.dark(dev), restless)
        h, k = dtc / GH, 0.5 + 0.5 * effort(hive, dev)
        gain = (ENERGY_NET + LIVING) * k * (AWAKE_K if restless and r["sl"] <= 0.0 else 1.0)
        n.body.energy = min(1.0, n.body.energy + gain * h)
        n.mind.stress = max(0.0, n.mind.stress + STRESS_H * h * k * (1.0 + DARK_K * self.dark(dev)))
        self.rest(med, k, h, self.warmth_up(dev))
        stamp(med, now)
        evs = self.happen(H, hive, dev, slot, n, ah, r, now)
        self.show(dev, now)
        tell(H, dev, ROW["st"])
        return evs

    def happen(self, H, hive, dev, slot, n, ah, r, now):
        """What of her night reaches her mind: the bell, a dream, the woman beside her, waking."""
        evs = []
        sn = A.shift_n(now)
        if ah.get("sn") != sn:
            ah["sn"] = sn                                        # (with the clock cut the hour passes unheard)
            grp = group_of(hive, n.id)
            if grp is not None and not abed(grp, sn) and not shift_of(hive).get("cut"):
                self.ring(H, hive, dev, now)
                if r["wk"] is None:
                    r["wk"] = round(now, 2)
                ah["up"] = True                                  # (the bell woke her: nobody did it gently)
                evs.append("shift")
        stg, was = bed_stage(r, now), ah.get("stg", 0)
        if stg == 3 and was != 3:
            evs.append(self.dream(H, hive, dev, slot, n, r, now))
            if r["wk"] is not None:
                ah["up"] = True                                  # (she is up already: nobody woke her gently)
        elif stg == 0 and r["wk"] is not None and not ah.get("up"):
            ah["up"] = True
            H.devices.log(dev, "woken", name=first_name(H, n.id))
            evs.append("woken")
        if r["wk"] is None:
            ah.pop("up", None)
        if ah.pop("stir", None):
            evs.append("stirred")
        ah["stg"] = bed_stage(r, now)
        return [e for e in evs if e == "nightmare" or ready(H, n, e)]      # (a bad dream has asked already: dream())

    def dream(self, H, hive, dev, slot, n, r, now):
        """A dream begins, made of what she remembers.  A frightened woman's turns on her, once a night: she starts up, and
        the light sleepers beside her stir."""
        bad = f_(n.mind.emotions.get("fear")) > FEAR_DREAM and not r["kept"] and \
            (r["nm"] is None or now - r["nm"] >= NIGHT_S) and ready(H, n, "nightmare")
        r["kept"] = 0                                            # (a hand on the rail keeps one dream from turning)
        self.remembered(hive, n, bad, now)
        if not bad:
            return "dreaming"
        r.update(wk=round(now - WAKE_S, 2), sl=0.0, nm=round(now, 1))      # (up at once: nobody wakes gently from that)
        H.devices.log(dev, "started", name=first_name(H, n.id))
        occ = dev.get("occ") or ()
        for i in (slot - 1, slot + 1):
            nid = occ[i] if 0 <= i < len(occ) else None
            o = H.s.npcs.active.get(nid) if nid else None
            if o is None or not isinstance(o.d.get("ahold"), dict):
                continue
            q = self.rec(dev, i, nid)
            if bed_stage(q, now) == 1 and q["wk"] is None:
                q.update(sl=0.0, aw=SETTLE_S)
                o.d["ahold"]["stir"] = True
        return "nightmare"

    def remembered(self, hive, n, bad, now):
        """What the dream was of: one of her own memories, the vivid likelier, none she still remembers dreaming of.  She
        keeps the last dream of a night, and the last DREAMS nights' at most: a new one takes the old one's place."""
        mem = n.mind.mem
        kept = [m for m in n.mind.memories if m.get("kind") == "dream" and str(m.get("text", "")).startswith(DREAM_TEXT)]
        lately = {m["text"][len(DREAM_TEXT):] for m in kept}
        pool, seen = {}, set()
        for m in n.mind.memories[-60:]:
            v = f_(m.get("v")) * (-1.0 if bad else 1.0)
            if m.get("kind") == "dream" or not m.get("text") or v <= 0.1:
                continue
            seen.add(m["text"])
            if m["text"] not in lately:
                pool[m["text"]] = max(pool.get(m["text"], 0.0), v * f_(m.get("imp"), 0.3) * f_(m.get("s"), 1.0))
        if not pool and seen:                                    # (she has little to dream of: the same again)
            pool = dict.fromkeys(sorted(seen), 1.0)
        if not pool:
            return
        text = weighted_choice(rng_for("somnarium dream", n.id, int(now)), list(pool), [max(1e-3, w) for w in pool.values()])
        old = [m for m in kept if f_(m.get("t")) // NIGHT_S == now // NIGHT_S] or (kept if len(kept) >= DREAMS else [])
        for m in old[:1]:
            mem._unindex(m)
            n.mind.memories[:] = [x for x in n.mind.memories if x is not m]
        n.mind.remember(now, "dream", DREAM_TEXT + text, None, (hive or {}).get("name"), -0.35 if bad else 0.35, 0.3,
                        tags=["dream", "hollow"])

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        settle(H, n, now, dtc)
        h, k = max(0.0, f_(dtc)) / GH, 0.5 + 0.5 * effort(hive, dev)
        n.body.energy = min(1.0, n.body.energy + ENERGY_NET * k * h)
        n.mind.stress = max(0.0, n.mind.stress + STRESS_H * h * k * (1.0 + DARK_K * self.dark(dev)))
        r = self.rec(dev, slot, n.id)
        ah["sn"], ah["stg"] = A.shift_n(now), bed_stage(r, now)      # (what rang while nobody saw is not heard late)

    # ---------------------------------------------------------------------------------------------- out of it
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med = sm_med(sm)
        advance(self.rec(dev, slot, nid), dtc, now, self.dark(dev))
        self.rest(med, 0.5 + 0.5 * effort(hive, dev), max(0.0, dtc) / GH, self.warmth_up(dev))
        stamp(med, now)

    # ---------------------------------------------------------------------------------------------- the device
    def show(self, dev, now):
        """What the tile says of the beds."""
        st, occ = dev.setdefault("st", {}), dev.get("occ") or ()
        stages, bits = "", 0
        for i in range(ROW["slots"]):
            nid = occ[i] if i < len(occ) else None
            r = self.look(dev, i)
            mine = bool(nid) and r["id"] == nid
            stages += str(bed_stage(r, now)) if mine else "0"
            if mine and r["wk"] is not None:
                bits |= 1 << i
        st["stage"], st["wake"] = stages, bits
        st["dim"], st["warm"] = round(self.dark(dev), 2), round(self.warmth_up(dev), 2)

    def due(self, hive, dev, now):
        """The beds to call up: a roster's woman whose night the coming bell ends, once it is near - or whose night is over
        and who lies here still.  (Nobody called already; a woman on no roster leaves by the row's exit.)"""
        n, last = A.shift_n(now), last_hour(now)
        if shift_of(hive).get("cut"):
            return []
        out = []
        for i, nid in enumerate(dev.get("occ") or ()):
            grp = group_of(hive, nid) if nid else None
            if grp is not None and (last or not abed(grp, n)) and self.look(dev, i)["wk"] is None:
                out.append(i)
        return out

    def slept_out(self, H, hive, dev, slot, nid):
        """Has she rested?  In the world as the row's exit has it.  Out of it nobody reads her energy: then she has when
        she has slept so long that she would be fresh had she come with none."""
        n = H.s.npcs.active.get(nid)
        med = med_of(n) if n is not None else (H.s.npcs.index.get(nid) or {}).get("med") or {}
        if f_(med.get("strain")) >= RESTED[0]:
            return False
        if n is not None:
            return n.body.energy > RESTED[1]
        return self.look(dev, slot)["sl"] / GH * ENERGY_NET * (0.5 + 0.5 * effort(hive, dev)) > RESTED[1]

    def idle(self, H, hive, dev, now):
        """The beds of rested women on no roster, no more of them than there are holding places free: each is led out as
        soon as there is somewhere to lead her, and until then nobody wakes her for nothing."""
        out, room = [], None
        for i, nid in enumerate(dev.get("occ") or ()):
            if not nid or group_of(hive, nid) is not None or self.look(dev, i)["wk"] is not None \
                    or not self.slept_out(H, hive, dev, i, nid) or failing(H, nid) or self.leaving(hive, nid):
                continue
            room = sum(self.homes(hive, dev).values()) if room is None else room
            if len(out) < room:
                out.append(i)
        return out

    def ring(self, H, hive, dev, now):
        """The bell of a shift just begun, once: it wakes the roster's women whose beds these no longer are."""
        pr, n = dev.setdefault("proc", {}), A.shift_n(now)
        if pr.get("n") == n:
            return
        first, pr["n"] = pr.get("n") is None, n
        if first or shift_of(hive).get("cut"):                   # (a new clock, a stopped one: no bell)
            return
        woke = set()
        for i, nid in enumerate(dev.get("occ") or ()):
            grp = group_of(hive, nid) if nid else None
            if grp is None or abed(grp, n):
                continue
            r = self.rec(dev, i, nid)
            if r["wk"] is None and bed_stage(r, now) > 0:
                woke.add("ABC"[grp])
            if r["wk"] is None:
                r["wk"] = round(now, 2)
        if woke:
            H.devices.log(dev, "shift", n=" and ".join(sorted(woke)))

    def work(self, H, hive, dev, dtc, now):
        st, pr = dev.setdefault("st", {}), dev.setdefault("proc", {})
        sh = shift_of(hive)
        cut = bool(sh.get("cut"))
        pr["cut"] = 1 if cut and sh.get("cut_dev") in (None, dev.get("id")) else 0
        if not cut:
            st["sh"] = round(phase(now), 4)
        st["cut"] = 1 if cut else 0
        self.ring(H, hive, dev, now)
        self.show(dev, now)
        pr["due"] = sum(1 << i for i in set(self.due(hive, dev, now) + self.idle(H, hive, dev, now)))
        self.unwatched(H, hive, dev, pr, "due_t", pr["due"] > 0, "wake", "keeper", self.call_up, dtc, now)
        halted = not dev.get("broken") and (pr["cut"] > 0 or not ECO.running(dev))
        self.unwatched(H, hive, dev, pr, "halt_t", halted, "restart", "wright", self.restart, dtc, now)
        return shown(dev, ROW["st"])

    def unwatched(self, H, hive, dev, pr, key, wants, job, caste, fn, dtc, now):
        """A chore nobody is near to see is done all the same, its hours later."""
        if not wants:
            pr.pop(key, None)
            return
        t0 = pr.setdefault(key, round(now - dtc, 1))
        if now - t0 >= UNSEEN_H[job] * GH and unseen(H, dev) and has_caste(H, hive, caste):
            fn(H, hive, dev, "hive", push=False)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        self.rec(dev, slot).update(FRESH)
        pr = dev["proc"]
        pr["due"] = int(f_(pr.get("due"))) & ~(1 << slot)

    # ---------------------------------------------------------------------------------------------- the hive's hand
    def call_up(self, H, hive, dev, by=None, push=True):
        """The Keeper's `wake`: those written down in proc.due (before the bell its sleepers, at any hour the rested on no
        roster) woken gently, and led off."""
        if not hive_hand(H, hive, by):
            return False
        now, pr = H.now(), dev.setdefault("proc", {})
        bits, pr["due"] = int(f_(pr.get("due"))), 0
        called = [(i, nid) for i, nid in enumerate(dev.get("occ") or ()) if nid and bits >> i & 1]
        for i, nid in called:
            r = self.rec(dev, i, nid)
            if r["wk"] is None:
                r["wk"] = round(now, 2)
        self.lead_off(H, hive, dev, [nid for _, nid in called], now)
        if called and push:
            self.show(dev, now)
            H.devices.touch(dev, now=True)
        return bool(called)

    def leaving(self, hive, nid):
        """Has somebody been told to move her already?"""
        from . import background as BG
        return BG.pending(hive, nid) is not None or \
            any(isinstance(o, dict) and o.get("id") == nid for o in hive.get("orders") or ())

    def homes(self, hive, dev):
        """The holding places a woman of this row may be led to, the best first: {device id: places free}."""
        from . import background as BG
        out = [(d, sum(1 for i, o in enumerate(d.get("occ") or ()) if not o and BG.reserved(d, i) is None))
               for d in (hive.get("devices") or {}).values() if d.get("kind") in AWAY and not d.get("broken")]
        out.sort(key=lambda e: (AWAY.index(e[0]["kind"]), abs(f_(e[0].get("deck"), 1) - f_(dev.get("deck"), 1)), str(e[0]["id"])))
        return {d["id"]: n for d, n in out if n > 0}

    def lead_off(self, H, hive, dev, nids, now):
        """The women called up go to a holding place: an order for a Keeper, or out of the world the background's move
        (economy_minds.md 6.3 `wake`).  Not those whose own shift it is, or is about to be: the roster sends them to work.
        With no place free she stays where she is, and is called again."""
        from . import background as BG
        works = (A.shift_n(now) + (1 if last_hour(now) else 0)) % 3
        given = {}
        for nid in nids:
            grp = group_of(hive, nid)
            if grp == works or self.leaving(hive, nid):
                continue
            homes = [d for d, n in self.homes(hive, dev).items() if n > given.get(d, 0)]
            for d in homes[:4]:
                got = BG.move(H, hive, nid, d, why="the bell" if grp is not None else "rested", prio=2, fb=AWAY, now=now)
                if isinstance(got, dict):
                    if nid in H.s.npcs.active:                   # (an order reserves nothing: count it here)
                        given[d] = given.get(d, 0) + 1
                    break

    def restart(self, H, hive, dev, by=None, push=True):
        """The Wright's `restart`: the canopy lit again, the shift clock hung straight and set to the hour."""
        try:
            pr = dev.setdefault("proc", {})
            if not hive_hand(H, hive, by) or dev.get("broken") or (ECO.running(dev) and not pr.get("cut")):
                return False
            ECO.resume(dev, by, hive=hive)
            pr.pop("halt_t", None)
            pr["cut"] = 0
            if not shift_of(hive).get("cut"):
                dev["st"]["sh"] = round(phase(H.now()), 4)
            H.devices.log(dev, "hung")
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("a Hollow device: restarting the somnarium", who=(dev or {}).get("id"))
            return False

    # ---------------------------------------------------------------------------------------------- her mind
    def feel(self, H, n, ah, rt, cm, c, now, dt):
        """What lying here does to her, and what scores() reads of the beds (cm["som"]: her stage, waking, a neighbour up)."""
        dev = None
        try:
            _, dev = H.devices.get(ah.get("dev"))
        except Exception:
            pass
        if not isinstance(dev, dict):                            # (her device not to be found: her own hours alone)
            dev = {"kind": self.kind, "occ": [n.id], "st": {}, "proc": {}}
        occ, slot = dev.get("occ") or [], ah.get("slot", 0)
        r = self.look(dev, slot)
        if r["id"] != n.id:                                      # (no tick has reached her bed yet: read off how long she has lain)
            r = dict(FRESH, id=n.id)
            advance(r, now - f_(ah.get("t"), now), now, self.dark(dev))
        stg = bed_stage(r, now)
        beside = any(0 <= i < len(occ) and occ[i] and occ[i] in H.s.npcs.active and bed_stage(self.look(dev, i), now) == 0
                     for i in (slot - 1, slot + 1))
        # (or somebody held within a whisper who is not one of these beds')
        beside = beside or any(p.get("kind") == "person" and p.get("held") and p.get("id") not in occ and f_(p.get("dist"), 99.0) <= WHISPER
                               for p in n.percepts or ())
        cm["som"] = [stg, r["wk"] is not None, beside]
        w = (H.hives.get(ah.get("hive")) or {}).get("name")
        if stg in (1, 2):
            for emo in ("fear", "anxiety"):                      # (sleep takes the edge off: a tenth an hour)
                if n.mind.emotions.get(emo):
                    n.mind.emotions[emo] = max(0.0, n.mind.emotions[emo] * (1.0 - 0.1 * dt / GH))
        elif stg == 0 and r["wk"] is None and c["X"] > 0.5:
            n.mind.approach("sadness", 0.25, 0.01, None, "everyone else asleep, and me counting the threads", w, now)

    def scores(self, c, d, cm, now):
        stg, woken, beside = cm.get("som") or (0, False, False)
        out = dict.fromkeys(ROW["mind"]["modes"], -1.0)
        if stg in (1, 2):
            out["sleep"] = 1.2
        elif stg == 3:
            out["dream"] = 1.2
        elif woken:
            out["wake"] = 0.6
        else:
            worry = max(c["X"], c["F"])
            out["drift"] = 0.55 + 0.3 * c["tired"]
            out["lie_awake"] = 1.1 * worry + 0.2 * c["anxious"] - 0.2 * c["quell"]
            out["wake"] = 0.2
        if stg == 0 and beside:
            out["whisper"] = 0.3 + 0.35 * c["outgoing"] + 0.2 * c["kind"] + 0.3 * c["ties"][1]
        return out

    def body_text(self, n, now):
        ah = n.d.get("ahold") or {}
        s = f_((n.d.get("med") or {}).get("strain"))
        if ah.get("m") == "lie_awake":
            return "You are worn out and wide awake; every small sound in the dark brings your eyes open."
        if s > 0.4:
            return "The ache of the work is going out of your arms and back, slowly, like a fist opening."
        return "Your arms and legs are heavy with sleep, and for once nothing hurts."

    # ---------------------------------------------------------------------------------------------- the panel
    def lamp(self, H, hive, dev):
        return "resting" if any(dev.get("occ") or ()) and ECO.running(dev) else None

    def snap(self, H, dev, slot, n, ah):
        r = self.look(dev, slot)
        return {"slp": bed_stage(r, H.now())}

    def vals(self, H, hive, dev, slot, n, sm):
        now, occ = H.now(), dev.get("occ") or [None] * ROW["slots"]
        nid = occ[slot] if slot is not None and slot < len(occ) else None
        r = self.look(dev, slot) if nid else dict(FRESH)
        stg = bed_stage(r, now) if nid else 0
        return Reads({"stage_word": STAGES[stg] if nid else "empty",
                      "nrg": "" if n is None else "energy %d%%" % round(100.0 * clamp(n.body.energy))},
                     lambda: self.board(hive, dev, slot, n, nid, r, stg, occ, now))

    def board(self, hive, dev, slot, n, nid, r, stg, occ, now):
        """The rest of vals(): one place's instruments, the clock and the row."""
        st = dev.get("st") or {}
        cyc = int(r["sl"] // CYCLE_S)
        sh, sn = shift_of(hive), A.shift_n(now)
        cut = bool(sh.get("cut"))
        to_bell = max(0.0, A.shift_start(sn + 1) - now)
        line, grp = line_of(hive, nid) if nid else (None, None)
        beds = []                                                # (a panel's every pass comes through here: nothing twice)
        for i in range(ROW["slots"]):
            o = occ[i] if i < len(occ) else None
            q = r if i == slot else self.look(dev, i) if o else None
            beds.append(DEPTH[bed_stage(q, now)] if o and q["id"] == o else 0.0)
        prog = 0.0 if r["wk"] is None else clamp((now - r["wk"]) / WAKE_S)
        light, deep, rem = parts_of(cyc)
        x0 = cyc * 1.5
        eff = effort(hive, dev)
        hz = (0.25, 0.23, 0.17, 0.21)[stg]
        return {
            "stage": stg,
            "asleep": "empty" if not nid else T.held_words(r["sl"]) if r["sl"] > 0 else "not yet", "cycle": cyc + 1 if r["sl"] > 0 else 0,
            "waking": r["wk"] is not None, "awake": bool(nid) and stg == 0,
            "up": bool(nid) and stg == 0 and r["wk"] is not None, "here": n is not None, "prog": round(prog, 2),
            "wake_word": "waking" if 0.0 < prog < 1.0 else "awake" if nid and stg == 0 else "asleep" if nid else "empty",
            "eased": bool(r["eased"]),
            "breath": {"hz": hz if nid else 0.0, "amp": (0.35, 0.5, 0.8, 0.55)[stg] if nid else 0.0, "ph0": slot or 0},
            "cycle_c": {"pts": [], "now": 0.0} if not nid else {"pts": [[round(x0, 2), 1], [round(x0 + 1.5 * light, 2), 1], [round(x0 + 1.5 * light, 2), 2],
                                [round(x0 + 1.5 * (light + deep), 2), 2], [round(x0 + 1.5 * (light + deep), 2), 3],
                                [round(x0 + 1.5, 2), 3]], "now": round(r["sl"] / GH, 2)},
            "group": "none" if grp is None else "ABC"[grp], "job": self.job_word(line),
            "called": "when she is rested" if nid and grp is None else "the clock is cut" if cut else "nobody" if grp is None else
                      "before the bell, in %s" % T.held_words(to_bell) if abed(grp, sn) else "at once",
            "shift": "stopped" if cut else "%s, %s to the bell" % ("ABC"[sn % 3], T.held_words(to_bell)),
            "clock": {"angle": round(f_(st.get("sh")) * 2.0 * math.pi, 3),
                      "cells": [1 if i == sn % 3 and not cut else 0 for i in range(3)]},
            "clock_lamp": "cut" if cut else "bell" if to_bell < DUE_S else "keeping",
            "canopy_lamp": "dark" if eff <= 0 else "low" if eff < 0.85 else "lit",
            "effort": round(eff, 2), "beds": beds,
            "sleepers": sum(1 for b in beds if b > 0), "free": sum(1 for o in occ if not o),
            "rate_e": round(ENERGY_NET * (0.5 + 0.5 * eff), 3), "rate_s": round(-STRAIN_H * (0.5 + 0.5 * eff), 3),
            "roster": [{"line": self.job_word(k), "a": str(len(g[0])), "b": str(len(g[1])), "c": str(len(g[2]))}
                       for k, g in sorted((sh.get("roster") or {}).items())
                       if isinstance(g, (list, tuple)) and len(g) == 3 and all(isinstance(x, (list, tuple)) for x in g)][:12],
            "cut": cut, "due": bin(int(f_((dev.get("proc") or {}).get("due")))).count("1")}

    def job_word(self, kind):
        return T.label(kind, kind) if kind else "none"

    def do_cutclock(self, H, hive, dev, slot, arg, by, conn):
        dev.setdefault("proc", {})["cut"] = 1                    # (its effect stops the hive's clock and the rosters)

    def do_wake(self, H, hive, dev, slot, arg, by, conn):
        """Called up gently: twenty seconds out of her sleep; a woman who lies awake only has to be told."""
        r, now = self.rec(dev, slot, dev["occ"][slot]), H.now()
        told = bed_stage(r, now) == 0
        r["wk"] = round(now - (WAKE_S if told else 0.0), 2)
        self.show(dev, now)
        return P.Done("She was awake already. She raises herself on her elbows.") if told else None

    def do_settle(self, H, hive, dev, slot, arg, by, conn):
        """The bands eased a notch: the ache they leave goes, and she drops off sooner."""
        r = self.rec(dev, slot, dev["occ"][slot])
        r["eased"] = 1
        r["aw"] = r["aw"] * 0.5
        n = H.s.npcs.active.get(dev["occ"][slot])
        if n is not None and n.mind.emotions.get("discomfort"):
            n.mind.emotions["discomfort"] *= 0.5

    def do_hush(self, H, hive, dev, slot, arg, by, conn):
        """A hand on the bed's rail: she feels, awake or asleep, that she is not alone, and her next dream does not turn on her."""
        n = H.s.npcs.active.get(dev["occ"][slot])
        if n is None:
            return "She does not feel it."
        self.rec(dev, slot, n.id)["kept"] = 1
        for emo in ("fear", "anxiety"):
            if n.mind.emotions.get(emo):
                n.mind.emotions[emo] *= 0.8

    controls = P.Controls(
        head=[W.readout("shift", "Shift clock", rows=[("now", "On shift", "fn:shift")])],
        tabs={
            "held": [
                W.spark("stage", "Sleep", src="fn:stage", n=60, lo=0, hi=3, dec=0, scope="slot"),
                W.readout("night", "Her night", scope="slot", rows=[
                    ("word", "She is", "fn:stage_word"), ("asleep", "Asleep for", "fn:asleep"), ("cycle", "Cycle", "fn:cycle")]),
                W.curve("cyc", "This cycle", src="fn:cycle_c", xhi=12, ylo=0, yhi=3, xunit="h", scope="slot"),
                W.wave("breath", "Her breath", src="fn:breath", shape="breath", scope="slot"),
                W.section("mends", "What comes back", [
                    W.meter("energy", "Energy", src="vit.energy", lo=0, hi=1, marks=[(0.85, "rested", 0)], scope="slot"),
                    W.meter("strain", "Strain", src="med.strain", lo=0, hi=1, marks=[(0.2, "rested", 0)])]),
                W.readout("shiftof", "Her shift", scope="slot", rows=[
                    ("group", "Group", "fn:group"), ("job", "Works at", "fn:job"), ("called", "Called up", "fn:called")]),
                W.button("settle"), W.button("hush"), W.phrases("speak"), W.phrases("tap"), W.seq("out")],
            "machine": [
                W.lamp("canopy", "The canopy", {"lit": ("Lit", 0), "low": ("Low", 1), "dark": ("Dark", 2)}, src="fn:canopy_lamp"),
                W.gauge("effort", "Canopy's strength", src="fn:effort", lo=0, hi=1, bands=[(0.0, 0.5, 2), (0.5, 0.85, 1)]),
                W.strip("beds", "Depth of sleep, bed by bed", n=4, labels=["1", "2", "3", "4"], src="fn:beds"),
                W.dial("dim"), W.dial("warm"),
                W.readout("gives", "Gives back, an hour", rows=[("e", "Energy", "fn:rate_e"), ("s", "Strain off", "fn:rate_s")])],
            "hive": [
                W.ring("clock", "The shift clock", n=3, labels=["A", "B", "C"], src="fn:clock"),
                W.lamp("bell", "The bell", {"keeping": ("Keeping", 0), "bell": ("Soon", 1), "cut": ("Cut", 2)}, src="fn:clock_lamp"),
                W.list("roster", "Rosters", cols=[("line", "Line"), ("a", "A"), ("b", "B"), ("c", "C")], src="fn:roster"),
                W.readout("ward", "This row", rows=[("sleepers", "Asleep", "fn:sleepers"), ("free", "Beds free", "fn:free"),
                                                    ("due", "To be called up", "fn:due")])]},
        dials=[Dial("dim", "Dim the canopy", unit="x", hive=1.0, lim=0.1, step=0.1, dir=-1,
                    tip="Darker: they drop off sooner, and the day wears off faster."),
               Dial("warm", "Warmth", unit="C", hive=36.6, lim=36.9, step=0.1, dir=1,
                    tip="Warmer: the strain goes out of them faster.")],
        verbs=[
            Verb("settle", "care", on="slot", label="Ease her bands", when=lambda c: "They lie easy already." if c.v["eased"] else None),
            Verb("hush", "care", on="slot", label="Lay a hand on the rail", cd=60.0,
                 when=lambda c: None if c.v["here"] else "She does not feel it."),
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=ArgSpec.keys("help", "hold", "name", "look", "breathe")),
            Verb("tap", "care", on="slot", label="Tap the rail", fx="tap", arg=ArgSpec.keys("hope", "together", "wait")),
            Verb("wake", "release", on="slot", label="Wake her gently",
                 when=lambda c: None if not c.v["waking"] else "She is awake." if c.v["awake"] else "She is waking."),
            Verb("free", "release", on="slot", label="Lift the bands", fx="free",
                 when=lambda c: None if c.v["up"] else "Wake her first."),
            Verb("free_all", "release", label="Lift every band", needs="sigil", hold=3.0, fx="free_all",
                 when=lambda c: None if not c.empty else "Nobody lies here."),
            Verb("cutclock", "sabotage", label="Cut the shift clock", hold=1.5, effect="shift_cut", tab="hive",
                 alarm=Alarm(found=0.05), when=lambda c: "It is cut." if c.v["cut"] else None)],
        seqs=[Seq("out", "release", on="slot", label="Free her", steps=[
            Step("wake", done=lambda v: v["waking"]),
            Step(None, done=lambda v: v["up"], run=lambda v: v["waking"] and not v["awake"], prog=lambda v: v["prog"],
                 label="She is waking"),
            Step("free", done=lambda v: v["occ"] is None, ready=lambda v: v["up"], why="Wake her first.")])],
        override="Stop the row, open it all", hive_verbs=("restart", "retune"),
        slotmap={"layout": "row4", "fields": [("stage", "Sleep", "", "fn:stage_word"), ("energy", "Energy", "", "fn:nrg")],
                 "names": ["by the aisle", "second", "third", "by the root"]},
        vit=("hr", "stress", "energy", "temp", "con"), states={"resting": ("Resting", 0)},
        cos=[Cos("canopy", "color", "Canopy colour", "#a8c8ff"),
             Cos("sway", "range", "Sway of the threads", 0.5, lo=0, hi=1, step=0.05),
             Cos("murmur", "range", "Breath of the ward (what you hear)", 0.5, lo=0, hi=1, step=0.1)],
        presets={"Hive": {"canopy": "#a8c8ff"}, "Moon": {"canopy": "#d0d8f0"}, "Ember": {"canopy": "#ffb080"}},
        logs={"shift": "Shift {n} woke", "woken": "{name} woken", "started": "{name} started up", "hung": "The clock hangs true"},
        exposure=(), procedure=())
