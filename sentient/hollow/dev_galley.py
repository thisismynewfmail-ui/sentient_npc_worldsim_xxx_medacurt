"""The Galley (docs/hollow-kinds/galley.md; selection.md 4 `galley`, economy_minds.md R2-R8, controls.md 4.3.3): a hull turned
inside out.  Eight crowned women sit in two files along the keel and row through oarlocks strung with sinew, and the crank between
them pumps the sap that holds every seal-door, grille and iris in the hive shut.

What hangs on what (nothing here is scripted; each step is somebody else's cause):

* **Her body** gives the stroke.  `on_her` is the one rule on it (strain, and energy in the world), `load` how hard she is
  worked: the drum's dial x how well the crank turns x what her will holds back x a greased oarlock.  Watched (`tick`) and
  unwatched (`bg`) call the same two.
* **Her stroke** gives the sap.  `eco_units` answers the ledger's question - how many women's worth of rowing is this? - with
  each rower's tone, the deck's nerve on her crown, the dial and her will.  The settle makes the sap; nothing is put here.
* **The sap** holds the doors.  Under SLACK every seal-door of the hive can be forced (the economy's rule, read by the doors
  themselves); the crossing is heard on the benches, and the first woman awake to hear it is the source of a true rumour.
* **The oar.**  Shipped (drawn inboard, laid along the keel) it asks nothing: by the player's hand, or by itself when she
  has nothing left (energy UNSHIP).  A Wright's round runs a hand-shipped oar out again; a spent one comes back to her hands
  when she has some strength back.
* **Spared.**  While her body is failing (the framework's ease) or once her session is over, nothing is asked of her
  (`spared`): her oar is in, and the ledger, the panel, the tile and her own mind all read the same.
* **The crank.**  Uncoupled, it stands: no oar is pulled, nobody is worn down, no sap is made, until a Wright couples it.
* **The relief valve.**  Cracked, it hisses and settles, and heals shut if left; opened, it lets the sap of the whole hive
  run down for a game hour (`line_zero:sap:1`), or until a Wright's round closes it.  The valve shows the hold: when the
  hold is gone it is shut.

dev["proc"]["s"][slot] is a place's own record (FRESH); dev["st"] is what the tile shows and nothing else.
"""
import zlib

from ..core import errors
from ..core.rng import clamp
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from . import panel_text as T
from . import social as SOCIAL
from .dev_basic import from_spec
from .dev_cradle import f_, has_caste, med_of, shown, sm_med, unseen
from .devices import DIRS, Kind, ache, hive_hand, register, sense, yaw_of
from .kspec.galley import ROW
from .panel import Alarm, ArgSpec, Cos, Dial, Lock, Seq, Step, Verb
from .panel import Wd as W

GH = ECO.GAME_HOUR
STRAIN_H = ROW["med"]["strain"]["in"]          # med.strain a game hour at the hive's stroke ...
STRAIN_CAP = ROW["med"]["strain"]["cap"]
ENERGY_H = -ROW["med"]["body.energy"]["in"]    # ... and energy, on top of what her body spends by itself
ENERGY_FLOOR = ROW["med"]["body.energy"]["cap"]
SHIFT_END, SPENT = 0.55, 0.12                  # strain, energy: her Keepers take her out (the row's exit)
RESIST_BG = ROW["mind"]["bg"]["resist"]        # out of the world: what her will holds back on average
LIVE_H = 0.045 * (1.0 + 0.8 * ROW["body"]["exertion"])  # energy a game hour sitting here costs by itself (life/body.py's rule)
FAINT_H = 0.5                                  # game hours a faint lasts out of the world, where nobody can see her wake
FRESH_E = 0.85                                 # the energy of a woman put in out of the world (the row's entry: over 0.7)
RESIST_K = 0.6                                 # her stroke x (1 - 0.6 resist)
REST_H = 0.12                                  # energy a game hour an idle oar gives back (more than sitting there costs)
GREASE_K = 0.9                                 # a greased oarlock: the same stroke for a tenth less of her
UNSHIP, RISE = 0.08, 0.35                      # energy: the oar slides home by itself; she has some strength back
STROKES = 24.0                                 # strokes a minute at the hive's dial and a full, steady crew
CRACK_S = 6.0                                  # clock s the cracked valve's hiss takes to steady
HEAL_S = 150.0                                 # clock s a valve only cracked takes to grow shut again
SLACK, TAUT = 0.25, 0.30                       # sap: the doors go slack; they hold again
PULSE_GAP, PULSE_RT = 8.0, 4.0                 # clock and real s between two of the crown's pulses
STROKE_GAP, STROKE_RT = 90.0, 25.0             # ... between two times the drum gets through to her
IN_TIME = 0.015                                # (of a stroke) two oars this close bite together
UNSEEN_H = {c["job"]: c["unseen_h"] for c in ROW["chores"]}
FRESH = {"ship": None, "limp": False, "had": False, "bare": False, "wrap": False, "grease": False, "pad": False, "sing": False,
         "ev": [], "rest": None, "e": None, "de": 0.0, "lt": 0.0}
#        rest: why nothing is asked of her, out of the world; e: her energy when the world last had her, de: what the time
#        since then did to it; lt: game hours of a faint out there
SPARED = {"ease": "drawn in: the hull is sparing her", "over": "drawn in: her shift is over"}
SHIPPED = {"hand": "shipped", "spent": "slid home by itself", "bare": "shipped"}


# ====================================================================== the place's record
def look(dev, slot):
    """The place's record for reading (a copy with defaults: never written)."""
    return dict(FRESH, **P._place(dev, slot))


def place(dev, slot):
    """The place's record for writing."""
    pr = dev.get("proc")
    if not isinstance(pr, dict):
        pr = dev["proc"] = {}
    s = pr.get("s")
    if not isinstance(s, list):
        s = pr["s"] = []
    while len(s) <= slot:
        s.append(dict(FRESH, ev=[]))
    p = s[slot]
    if not isinstance(p, dict):                       # (junk in a save heals here, at the first hand laid on the place)
        p = s[slot] = dict(FRESH, ev=[])
    if len(p) < len(FRESH):
        for k, v in FRESH.items():                    # (... or an older save's, without what was added since)
            p.setdefault(k, [] if k == "ev" else v)
    if not isinstance(p["ev"], list):
        p["ev"] = []
    if p["ship"] is not None and not (isinstance(p["ship"], str) and p["ship"] in SHIPPED):
        p["ship"] = None
    return p


def tell_all(dev, word, but=None):
    """A word for every woman on the benches, read on her next tick."""
    for i, nid in enumerate(dev.get("occ") or ()):
        if nid and i != but:
            tell_one(dev, i, word)


def tell_one(dev, slot, word):
    ev = place(dev, slot).setdefault("ev", [])
    if word not in ev:
        ev.append(word)
        del ev[:-3]


# ====================================================================== the stroke
def fight(ah):
    """How much of her stroke she holds back, 0..1 (out of the world: the row's average)."""
    return Galley.will_of(ah)


def spared(dev, slot, ah):
    """Why nothing is asked of the woman on this bench now: "ease" (her body is failing: the framework's ease), "over" (her
    session has ended and nobody has come yet), or None.  In the world her hold says it, out of it her place (work)."""
    if isinstance(ah, dict):
        return "ease" if ah.get("ease") else "over" if ah.get("sdone") is not None else None
    v = P._place(dev, slot).get("rest")
    return v if isinstance(v, str) and v in SPARED else None


def away_rest(sm, now):
    """The same for a woman out of the world, from her row of the index."""
    if sm.get("failing"):
        return "ease"
    tk = sm.get("taken")
    end = tk.get("end_t") if isinstance(tk, dict) else None
    return "over" if end is not None and f_(end, now) <= now else None


def coupled(dev):
    return bool((dev.get("st") or {}).get("cpl", 1)) and ECO.running(dev)


def share(hive, dev):
    """How much of this turn the crank really turned, 0..1: 0 uncoupled, broken or dark, else its power factor.  The Lung's
    rhythm is a multiplier of what comes out, never of what she puts in."""
    if not coupled(dev):
        return 0.0
    if not ECO.is_v2(hive):
        return 1.0
    return min(1.0, ECO.rate(hive, dev) / max(0.6, f_(dev.get("mx"), 1.0)))


def pull(dev, slot, ah):
    """Her stroke against the hive's own, 0..1: 0 with her oar shipped, her body gone limp or the hull sparing her, else the
    drum's dial x (1 - 0.6 resist).  The ledger, the load on her and what the panel shows all read this."""
    p = P._place(dev, slot)
    if p.get("ship") or p.get("limp") or spared(dev, slot, ah) or not coupled(dev):
        return 0.0
    return f_(P.dial(dev, "stroke"), 1.0) * (1.0 - RESIST_K * fight(ah))


def load(hive, dev, slot, ah):
    """What the hull asks of her body now, against a full stroke."""
    return pull(dev, slot, ah) * share(hive, dev) * (GREASE_K if look(dev, slot)["grease"] else 1.0)


def on_her(med, h):
    """The one rule on her arms over h full-stroke game hours (tick, bg and exposure): never rounded."""
    v = f_(med.get("strain"))
    if v < STRAIN_CAP:
        med["strain"] = min(STRAIN_CAP, v + STRAIN_H * h)


def doze(b, h):
    """Her oar is in: she sleeps over her knees in snatches, and enough comes back to lift her head - no more than that."""
    if b.energy < RISE + 0.05:
        b.energy = min(RISE + 0.05, b.energy + REST_H * h)


def lag(dev, slot, nid, med, ah):
    """How far behind (or, below 0, before) the drum her oar bites, in parts of a stroke.  Every woman has a time of her
    own; weak and tired arms come late, a woman holding back later still; the song of a neighbour pulls her true."""
    own = ((zlib.crc32(str(nid).encode()) & 255) / 255.0 - 0.5) * 0.05
    late = own + 0.07 * (1.0 - clamp(f_(med.get("tone"), 0.8))) + 0.09 * clamp(f_(med.get("strain"))) + 0.13 * fight(ah)
    if any(look(dev, j)["sing"] for j in beside(slot) + [slot]):
        late *= 0.35
    return clamp(late, -0.05, 0.25)


def bite(strain, energy):
    """What a full stroke weighs on her, against what it weighs on fresh arms ("Load on her"): 1 for those, 2 at the end
    of her shift."""
    return 1.0 + clamp(max(strain / SHIFT_END, (1.0 - energy) / (1.0 - SPENT)))


def beside(slot):
    """The places she can feel through the hull: across the keel, and the bench before and behind."""
    return [j for j in (slot ^ 1, slot - 2, slot + 2) if 0 <= j < ROW["slots"]]


class Crew:
    """The benches as they stand now, read once: who sits where, her pull and her lag, in the world or out of it."""

    def __init__(self, H, dev):
        npcs = self.npcs = H.s.npcs
        self.nid = list(dev.get("occ") or ())
        self.pull = [0.0] * len(self.nid)
        self.lag = [None] * len(self.nid)
        self.strain = [0.0] * len(self.nid)
        self.inboard = [False] * len(self.nid)                      # (shipped, or drawn in: she has fainted, or the hull spares her)
        for i, nid in enumerate(self.nid):
            if not nid:
                continue
            n = npcs.active.get(nid)
            ah = (n.d.get("ahold") or {}) if n is not None else None
            med = (n.d.get("med") if n is not None else (npcs.index.get(nid) or {}).get("med")) or {}
            self.pull[i] = pull(dev, i, ah)
            p = P._place(dev, i)
            self.inboard[i] = bool(p.get("ship") or p.get("limp") or spared(dev, i, ah))
            self.strain[i] = f_(med.get("strain"))
            if self.pull[i] > 0.0:
                self.lag[i] = lag(dev, i, nid, med, ah)

    def rowing(self):
        return [i for i, v in enumerate(self.pull) if v > 0.0]

    def time(self):
        """How well the oars bite together, 0..1."""
        v = [x for x in self.lag if x is not None]
        if len(v) < 2:
            return 1.0 if v else 0.0
        mid = sum(v) / len(v)
        return clamp(1.0 - sum(abs(x - mid) for x in v) / len(v) / 0.08)


class Vals(dict):
    """The kind's values, group by group (GROUPS: which key is whose): nothing is reckoned that nobody reads."""
    GROUPS = {"bench": ("shipped", "limp", "pull", "rate"), "kept": ("bare", "wrap", "grease", "pad"),
              "her": ("strain", "crowned", "sore", "late", "oar", "wave", "word", "face", "arms"),
              "gear": ("cpl", "cracked", "open", "hiss", "allin", "anyrow", "doors"),
              "hull": ("benches", "times", "crew", "intime", "rows", "beat", "srw",
                       "rhythm", "gain", "leak", "crank", "main", "ebb", "doorw", "grillew", "irisw", "valvew", "hissw", "clue",
                       "crankw")}
    OF = {k: g for g, keys in GROUPS.items() for k in keys}

    def __init__(self, kind, *of):
        self._kind, self._of, self._did = kind, of, set()

    def _fill(self, g):
        self._did.add(g)
        self.update(getattr(self._kind, "_" + g)(*self._of))

    def __missing__(self, key):
        g = self.OF.get(key)
        if g is None or g in self._did:
            raise KeyError(key)
        self._fill(g)
        return self[key]

    def __contains__(self, key):
        return key in self.OF or super().__contains__(key)

    def get(self, key, d=None):
        return self[key] if key in self.OF else d

    def _all(self):
        for g in self.GROUPS:
            if g not in self._did:
                self._fill(g)
        return self

    def __iter__(self):
        return super(Vals, self._all()).__iter__()

    def __len__(self):
        return super(Vals, self._all()).__len__()

    def keys(self):
        return super(Vals, self._all()).keys()

    def items(self):
        return super(Vals, self._all()).items()

    def values(self):
        return super(Vals, self._all()).values()


def _ready(H, n, key, gap):
    """At least `gap` real seconds since her last `key` (the hold's runtime dict, never saved)."""
    rt = getattr(n, "ahold_rt", None)
    if not isinstance(rt, dict):
        return True
    t = H.s.tick_n * 0.05
    last = rt.get(key)
    if last is not None and 0.0 <= t - last < gap:
        return False
    rt[key] = t
    return True


def _first(H, nid):
    return str(H.name_of(nid) or "someone").split()[0]


def _vented(hive, dev):
    """Is the main still held open by this valve (the ledger's hold)?"""
    eco = hive.get("eco") if isinstance(hive, dict) else None
    return any(isinstance(x, dict) and x.get("src") == dev.get("id") and str(x.get("eff", "")).startswith("line_zero:sap")
               for x in (eco or {}).get("hold") or ())


@register
@from_spec
class Galley(Kind):
    """Eight benches, one stroke (the module's docstring)."""
    kind = "galley"

    @staticmethod
    def will_of(ah):
        """The one reader of her will at the oar (the row's readers)."""
        return KS.will(ah, "resist", RESIST_BG) if not isinstance(ah, dict) else clamp(f_(ah.get("resist"), 0.0))

    # ------------------------------------------------------------------------------------------------ where, and what it is
    def body_at(self, dev, slot, n=None):
        """On the bench's seat (0.46 over the floor), facing the drum: the cell its hall gave the place, else the hull's own
        benches (2 m off the keel, a row every 2 m)."""
        sc = dev.get("sc")
        if isinstance(sc, list) and 0 <= slot < len(sc):
            c = sc[slot]
            return [c[0] + 0.5, c[1] + 0.46, c[2] + 0.5], yaw_of(int(c[3] if len(c) > 3 else dev.get("f", 0)))
        a, f = dev["a"], int(dev.get("f", 0))
        (dx, dz), x, z = DIRS[f & 3], -2.0 if slot % 2 else 2.0, 2.0 * (slot >> 1) - 3.0       # (x to her right, z aft)
        return [a[0] + 0.5 - x * dz - z * dx, a[1] + 0.46, a[2] + 0.5 + x * dx - z * dz], yaw_of(f)

    def st0(self, dev):
        return {"on": True, "sr": 0, "sap": 0.0, "ship": 0, "wr": 0, "cpl": 1, "rel": 0.0}

    def med(self, n, sm):
        return med_of(n) if n is not None else ((sm or {}).get("med") or {})

    # ------------------------------------------------------------------------------------------------ in the world
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        s = place(dev, slot)
        s.clear()
        s.update(FRESH, ev=[])
        ah.pop("resist", None)
        ah.pop("pulse_t", None)
        ah["stroke_t"] = round(now, 1)
        P.ensure_clues(H, hive, dev)                      # (what the hull shows of the crank's collar, from her first stroke)
        self.tile(H, dev)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        s = place(dev, slot)
        s.clear()
        s.update(FRESH, ev=[])
        self.tile(H, dev)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        b, med, s = n.body, med_of(n), place(dev, slot)
        h = max(0.0, float(dtc)) / GH
        evs, s["ev"] = list(s["ev"]), []
        s["limp"] = bool(b.unconscious or b.collapsed)
        s["rest"] = None
        s["sing"] = (getattr(n, "ahold_rt", None) or {}).get("cm") == "sing"
        if n.d.get("crown"):
            s["had"] = True
        elif s["had"] and not s["bare"]:                  # (her crown is gone, whoever took it: nothing drives the oar)
            s["bare"] = True
            s["ship"] = s["ship"] or "bare"
            self.tile(H, dev)
        if not s["ship"] and b.energy < UNSHIP:
            s["ship"] = "spent"
            evs.append("unship")
            H.devices.log(dev, "unship", 1, name=_first(H, n.id))
            self.tile(H, dev)
        elif s["ship"] == "spent" and b.energy >= RISE and not s["bare"]:
            s["ship"] = None
            self.tile(H, dev)
        k = load(hive, dev, slot, ah)
        if k > 0.0:
            on_her(med, k * h)
            if b.energy > ENERGY_FLOOR:
                b.energy = max(ENERGY_FLOOR, b.energy - ENERGY_H * k * h)
        elif s["ship"]:
            doze(b, h)
        s["e"], s["de"], s["lt"] = round(b.energy, 4), 0.0, 0.0
        if ah.get("resist") and (s["ship"] or s["limp"]):
            ah["resist"] = 0.0                            # (no oar in her hands: there is nothing to hold back)
        sore = (0.08 + 0.4 * clamp(f_(med.get("strain")))) * (0.6 if s["wrap"] else 1.0)
        for part in ("l_forearm", "r_forearm"):
            ache(b, part, sore)
        evs += self._crown(H, dev, slot, n, ah, s, now)
        if k > 0.0:
            evs += self._drum(H, dev, slot, n, ah, med, now)
        return evs

    def _crown(self, H, dev, slot, n, ah, s, now):
        """The crown answers an oar held back: a white pulse, no wound (padded: half of it, half as often)."""
        cr = n.d.get("crown")
        if not isinstance(cr, dict) or not pull(dev, slot, ah) or fight(ah) < 0.4:
            return []
        gap = PULSE_GAP * (2.0 if s["pad"] else 1.0)
        if now - f_(ah.get("pulse_t"), -1e9) < gap or not _ready(H, n, "galley_pulse", PULSE_RT):
            return []
        ah["pulse_t"] = round(now, 1)
        hurt = (0.25 + 0.3 * clamp(f_(cr.get("grip"), 0.85))) * (0.5 if s["pad"] else 1.0)
        cr["pulse"] = 1.0
        ache(n.body, "head", hurt)
        sense(n.body, "head", "pain", hurt, source=cr.get("by"))
        H.s.app.broadcast({"t": "fx", "kind": "hollow_pulse", "id": n.id})
        return ["white"]

    def _drum(self, H, dev, slot, n, ah, med, now):
        """Now and then the drum gets through to her: alone with it, or with the oars beside her biting on the same beat."""
        if now - f_(ah.get("stroke_t"), now) < STROKE_GAP or not _ready(H, n, "galley_stroke", STROKE_RT):
            return []
        ah["stroke_t"] = round(now, 1)
        crew = Crew(H, dev)
        mine = crew.lag[slot]
        near = [crew.lag[j] for j in beside(slot) if crew.lag[j] is not None]
        if mine is not None and near and min(abs(x - mine) for x in near) < IN_TIME and fight(ah) < 0.4:
            return ["time"]
        return ["stroke"]

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Her body is failing, or her shift is over: the loops let her sit.  Nothing is pulled, nothing asked."""
        doze(n.body, max(0.0, float(dtc)) / GH)
        s = place(dev, slot)
        evs, s["ev"] = list(s["ev"]), []
        s["limp"] = bool(n.body.unconscious or n.body.collapsed)
        s["e"], s["de"], s["lt"] = round(n.body.energy, 4), 0.0, 0.0
        ah["resist"] = 0.0
        if not (int(f_((dev.get("st") or {}).get("ship"))) >> slot) & 1:
            self.tile(H, dev, hive)                       # (the oar comes in as the ease begins, not at the next beat)
        return evs

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        """Back in the world: her arms as the benches left them, and her strength as rowing, resting and sitting there
        left it (bg kept the sum)."""
        sm = H.s.npcs.index.get(n.id) or {}
        if isinstance(sm.get("med"), dict):
            med_of(n).update(sm["med"])
        s, b = place(dev, slot), n.body
        de, s["de"] = f_(s.get("de")), 0.0
        b.energy = clamp(b.energy + de, min(b.energy, ENERGY_FLOOR), 1.0)
        s["e"] = round(b.energy, 4)

    # ------------------------------------------------------------------------------------------------ out of the world
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        """The same hours unwatched, in closed form from one turn to the next: a faint passes, she rows until she has
        nothing left, the oar slides home, she rests until it comes back to her hands."""
        s = place(dev, slot)
        s["sing"] = False                                 # (nobody is there to hear or to sing)
        s["rest"] = away_rest(sm, now - 1e-6)
        h = max(0.0, f_(dtc)) / GH
        e0 = f_(s.get("e"), FRESH_E) if s.get("e") is not None else FRESH_E
        e = clamp(e0 + f_(s.get("de")))
        if s.get("limp"):
            t = min(h, max(0.0, FAINT_H - f_(s.get("lt"))))
            s["lt"] = f_(s.get("lt")) + t
            e, h = max(0.0, e - LIVE_H * t), h - t
            if s["lt"] >= FAINT_H - 1e-9:
                s["limp"], s["lt"] = False, 0.0
        for _ in range(64):
            if h <= 1e-9:
                break
            if not s["ship"] and e < UNSHIP and coupled(dev):
                s["ship"] = "spent"
            k = load(hive, dev, slot, None)
            if k > 0.0:                                   # (rowing, until her arms or the strength in them end it)
                down = ENERGY_H * k + LIVE_H
                t = min(h, max(0.0, e - UNSHIP) / down + 1e-6)
                on_her(sm_med(sm), k * t)
                e -= down * t
            elif s["ship"] or s["rest"]:                  # (resting: doze's rule, less what sitting there costs)
                t = h
                if e < RISE + 0.05:
                    up = REST_H - LIVE_H
                    back = s["ship"] == "spent" and not s["bare"] and not s["rest"]
                    t = min(h, ((RISE if back else RISE + 0.05) - e) / up + 1e-6) if not back or e < RISE else 0.0
                    e += up * t
                    if back and e >= RISE:
                        s["ship"] = None
                else:
                    t = min(h, (e - RISE - 0.05) / LIVE_H + 1e-6)
                    e -= LIVE_H * t
                    if s["ship"] == "spent" and not s["bare"] and not s["rest"]:
                        s["ship"] = None
                    elif t <= 1e-6:
                        break                             # (settled: she wakes as fast as she tires)
            else:                                         # (the oar loose in her hands: the crank stands)
                t = h
                e -= LIVE_H * t
            h -= t
        s["de"] = round(clamp(e) - e0, 5)

    def eco_units(self, hive, dev, res, occ):
        """The working women's worth of this crew (economy.workers): tone x grip x her stroke, summed."""
        if res not in ("sap", "heat"):
            return None
        d = ECO.deck_index(dev)
        return sum(ECO._tone_f("galley", o["med"]) * ECO._grip_f(hive, d) * pull(dev, o["slot"], o["ah"])
                   for o in occ if not o["failing"])

    # ------------------------------------------------------------------------------------------------ the hull's own work
    def work(self, H, hive, dev, dtc, now):
        st, pr = dev.setdefault("st", {}), dev.setdefault("proc", {})
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid and nid not in H.s.npcs.active:
                place(dev, i)["rest"] = away_rest(H.s.npcs.index.get(nid) or {}, now)
        if not ECO.running(dev):
            st["cpl"] = 0
        # the crank left standing and nobody of the Hollow in sight of it: a Wright's hand, in its own time (R6)
        if coupled(dev) or dev.get("broken"):
            pr.pop("halt_t", None)
        else:
            t0 = pr.setdefault("halt_t", round(now - dtc, 1))
            if now - t0 >= UNSEEN_H["restart"] * GH and unseen(H, dev) and has_caste(H, hive, "wright"):
                self.restart(H, hive, dev, "hive", push=False)
        # the valve: it stands open as long as the ledger holds the main down for it, and a crack left alone grows shut
        rel = f_(st.get("rel"))
        if rel >= 1.0 and not _vented(hive, dev):
            rel = 0.0
            H.devices.log(dev, "shut", 0)
        elif 0.0 < rel < 1.0 and now - f_(pr.get("crack_t"), now) >= HEAL_S:
            rel = 0.0
            H.devices.log(dev, "heal", 0)
        if rel <= 0.0:
            pr.pop("crack_t", None)
        st["rel"] = rel
        # the sap, and the moment the doors let go or hold again
        sap = ECO.level(hive, "sap")
        st["sap"] = round(sap, 3)
        if sap < SLACK and not pr.get("slack"):
            pr["slack"] = True
            self._went_slack(H, hive, dev, sap)
        elif sap >= TAUT and pr.get("slack"):
            pr["slack"] = False
            H.devices.log(dev, "taut", 0, s="%.2f" % sap)
        self.tile(H, dev, hive, push=False)
        return shown(dev, ROW["st"])

    def _went_slack(self, H, hive, dev, sap):
        """The rams of every seal-door sigh at once.  The benches hear it through the hull; the first woman awake to hear it
        knows something true, and it goes from her along the benches as talk goes (social)."""
        H.devices.log(dev, "slack", 2, s="%.2f" % sap)
        tell_all(dev, "slack")
        for i, nid in enumerate(dev.get("occ") or ()):
            n = H.s.npcs.active.get(nid) if nid else None
            if not nid or (n.body.unconscious or n.body.collapsed if n is not None else look(dev, i)["limp"]):
                continue
            try:
                SOCIAL.learn(H, hive, nid, "door", at=tuple(dev["a"]), deck=int(dev.get("deck", 3)), s=0.8, true=True,
                             src=dev.get("id"))
            except Exception:
                errors.report("the Galley: the doors heard going slack", who=nid)
            return

    def tile(self, H, dev, hive=None, push=True):
        """What the tile shows of the oars and the stroke, made from the places' own records."""
        st = dev.setdefault("st", {})
        if hive is None:
            hive = H.hives.get(dev.get("hive")) if hasattr(H, "hives") and dev.get("hive") else None
        crew = Crew(H, dev)
        on = crew.rowing()
        st["ship"] = sum(1 << i for i, nid in enumerate(crew.nid) if nid and crew.inboard[i])
        st["wr"] = sum(1 << i for i, nid in enumerate(crew.nid) if nid and P._place(dev, i).get("wrap"))
        if not on:
            st["sr"] = 0
        elif hive is not None:
            rhythm = 0.85 + 0.25 * clamp(ECO.level(hive, "rhythm")) if ECO.is_v2(hive) else 1.0
            st["sr"] = int(round(STROKES * rhythm * share(hive, dev) * sum(crew.pull[i] for i in on) / len(on)))
        if push:
            H.devices.touch(dev)

    # ------------------------------------------------------------------------------------------------ the hive's hands
    def restart(self, H, hive, dev, by=None, push=True):
        """A Wright couples the crank again (the restart chore, and its unseen turn).  Never the player's hand."""
        try:
            if not hive_hand(H, hive, by) or dev.get("broken") or coupled(dev):
                return False
            dev.setdefault("st", {})["cpl"] = 1
            ECO.resume(dev, by, hive=hive)
            (dev.get("proc") or {}).pop("halt_t", None)
            H.devices.log(dev, "coupled", 0)
            tell_all(dev, "again")
            self.tile(H, dev, hive, push=push)
            return True
        except Exception:
            errors.report("a Hollow device: coupling the galley's crank", who=(dev or {}).get("id"))
            return False

    def retune(self, H, hive, dev, by):
        """A Wright's round: the drum back at the hive's stroke, and every oar a hand shipped run out again."""
        moved = P.retune(H, hive, dev, by)
        if not hive_hand(H, hive, by):
            return moved
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid and look(dev, i)["ship"] == "hand" and not look(dev, i)["bare"]:
                place(dev, i)["ship"] = None
                moved = True
        if moved:
            self.tile(H, dev, hive)
        return moved

    # ------------------------------------------------------------------------------------------------ her mind
    def scores(self, c, d, cm, now):
        near = [f for f in c["fel"] if f[1] < 2.6]
        worn = c["strain"]
        st = c["st"] if isinstance(c["st"], dict) else {}
        still, hers = not st.get("cpl", 1), cm.get("oar") != "in"       # (hers: an oar in her hands; feel() keeps the word)
        rows = hers and not still
        return {"row": 0.35 + 0.3 * c["disciplined"] + 0.25 * c["grip"] + 0.1 * c["calm"] - 0.2 * c["Ag"] if rows else -1.0,
                "resist": d["resist"] * (1.0 - 0.35 * c["grip"]) + 0.15 * c["stub"] if rows else -1.0,
                "rest": -1.0 if rows else 0.5 + 0.25 * c["calm"] + 0.15 * c["tired"] - 0.25 * c["F"] - 0.2 * c["Ag"],
                "slump": d["weak"] + 0.7 * worn + 0.5 * c["tired"] - 0.6 + (0.0 if rows else 0.25),
                "whisper": (0.22 + 0.35 * c["outgoing"] + 0.2 * c["kind"] + 0.3 * f_(c["ties"][1]) + (0.0 if rows else 0.25)
                            + (0.2 if c["door"] else 0.0)) if near else -1.0,
                "sing": 0.2 + 0.35 * c["cheerful"] + 0.3 * c["will"] + 0.2 * c["kind"] + 0.1 * min(2, len(near)) + 0.25 * c["hope"]
                        - 0.5 * c["F"] - 0.4 * worn - 0.3 * c["Ag"]}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        """What the hull does to her feelings, each toward a level and never past it."""
        hive, dev = H.devices.get(ah.get("dev"))
        if dev is None:
            return
        where = (hive or {}).get("name")
        slot = int(ah.get("slot", 0))
        oar = "in" if look(dev, slot)["ship"] or spared(dev, slot, ah) else "out"
        if cm.get("oar") != oar:                          # (taken out of her hands, or put back: whatever she was at, she
            if cm.get("oar") is not None:                 #  looks up and thinks again)
                rt["re"], rt["sharp"] = 0.0, True
            cm["oar"] = oar
        if c["strain"] > 0.2 and pull(dev, slot, ah) > 0.0:
            n.mind.approach("discomfort", 0.2 + 0.4 * c["strain"], 0.04, None, "my arms burn and the drum will not stop", where, now)
        songs = [j for j in beside(slot) if look(dev, j)["sing"] and (dev.get("occ") or ())[j]]
        if songs:
            who = _first(H, dev["occ"][songs[0]])
            n.mind.approach("contentment", 0.2, 0.03, None, "%s is singing, very low" % who, where, now)
            cm["hope"] = clamp(f_(cm.get("hope"), 0.4) + 0.002 * dt)

    def body_text(self, n, now):
        ah = n.d.get("ahold") or {}
        s = f_((n.d.get("med") or {}).get("strain"))
        if ah.get("ease") or ah.get("sdone") is not None:
            return "The oar has gone home and the loops hang loose on your wrists. Nothing pulls."
        if s > 0.45:
            return "Your forearms are cord and fire; your fingers will not close all the way any more."
        if s > 0.2:
            return "Your forearms burn, and the loops have rubbed your wrists."
        return "The oar is heavy and warm, and it moves before you decide to move it."

    # ------------------------------------------------------------------------------------------------ what the panel reads
    def snap(self, H, dev, slot, n, ah):
        """Her own time in the stroke, for the browsers: `lg`, hundredths of a stroke behind the drum."""
        return {"lg": int(round(100 * lag(dev, slot, n.id, n.d.get("med") or {}, ah)))}

    def vitals(self, H, dev, slot, n, sm):
        return {"strain": round(clamp(f_(self.med(n, sm).get("strain"))), 2)}

    def exposure(self, H, hive, dev, slot, n, sm):
        """What her arms and her strength will be asked for in the next game hour, or up to her exit if that is sooner - at
        most: nothing she holds back is counted on."""
        h = load(hive, dev, slot, {}) * min(1.0, P.horizon_s(H, hive, dev, slot, self, n, sm) / GH)
        v = f_(self.med(n, sm).get("strain"))
        return {"strain": max(0.0, min(STRAIN_CAP - v, STRAIN_H * h)), "energy": ENERGY_H * h}

    def emergency(self, H, hive, dev, slot):
        """The override: her oar inboard first, then the loops (the framework frees her; the crown goes slack with it)."""
        place(dev, slot)["ship"] = "hand"
        self.tile(H, dev, hive)

    def lamp(self, H, hive, dev):
        if not coupled(dev) and not dev.get("broken") and not dev.get("jam"):
            return "still"
        occ = [i for i, o in enumerate(dev.get("occ") or ()) if o]
        return "shipped" if occ and all(look(dev, i)["ship"] for i in occ) else None

    def vals(self, H, hive, dev, slot, n, sm):
        """In groups, each worked out when something of it is read: the slot map asks for eight benches, twice a second, and
        wants two numbers of each (_bench: at once, and as little as that takes)."""
        occ = dev.get("occ") or ()
        seated = slot is not None and slot < len(occ) and bool(occ[slot])
        ah = (n.d.get("ahold") or {}) if n is not None else None
        v = Vals(self, H, hive, dev, slot, n, sm, ah, seated)
        v.update(self._bench(H, hive, dev, slot, n, sm, ah, seated))
        v._did.add("bench")
        return v

    _turn = (None, None)                                  # (this moment's drum and share of a turn: the same for eight benches)

    def _bench(self, H, hive, dev, slot, n, sm, ah, seated):
        p = P._place(dev, slot) if slot is not None else FRESH
        ship, limp = bool(p.get("ship")), bool(p.get("limp"))
        v = {"shipped": ship, "limp": limp, "pull": 0.0, "rate": 0.0}
        if not seated or spared(dev, slot, ah) is not None:
            return v
        st, own = dev.get("st") or {}, dev.get("p") or {}
        key = (id(dev), H.now(), st.get("cpl"), st.get("on"), st.get("jam"), dev.get("on"), dev.get("jam"), dev.get("broken"),
               own.get("stroke"))
        if self._turn[0] != key:
            self._turn = (key, (f_(P.dial(dev, "stroke"), 1.0), share(hive, dev)) if coupled(dev) else None)
        now = self._turn[1]
        if now is None:
            return v
        if not ship and not limp:
            v["pull"] = round(now[0] * (1.0 - RESIST_K * fight(ah)), 2) if ah is None or ah.get("resist") else now[0]
        med = (n.d if n is not None else sm or {}).get("med") or {}
        v["rate"] = round(now[1] * bite(f_(med.get("strain")), f_(n.body.energy, 1.0) if n is not None else 1.0)
                          * (GREASE_K if p.get("grease") else 1.0), 3)
        return v

    def _kept(self, H, hive, dev, slot, *_):
        p = P._place(dev, slot) if slot is not None else FRESH
        return {k: bool(p.get(k)) for k in Vals.GROUPS["kept"]}

    def _her(self, H, hive, dev, slot, n, sm, ah, seated):
        p = look(dev, slot) if slot is not None else dict(FRESH)
        why = spared(dev, slot, ah) if seated else None
        med = self.med(n, sm) if seated else {}
        mine, strain, sr = pull(dev, slot, ah) if seated else 0.0, f_(med.get("strain")), f_((dev.get("st") or {}).get("sr"))
        c = lag(dev, slot, dev["occ"][slot], med, ah) if mine > 0.0 else None
        return {
            "strain": strain, "sore": round(clamp((0.08 + 0.4 * strain) * (0.6 if p["wrap"] else 1.0)), 2) if seated else 0.0,
            "late": round(clamp(0.5 + 2.0 * c), 2) if c is not None else 0.0,
            "oar": (SHIPPED.get(p["ship"]) or SPARED.get(why) or ("drawn in: she has fainted" if p["limp"] else "run out")) if seated
                   else "at rest",
            "crowned": 0.0 if p["bare"] or not seated else round(f_(((n.d.get("crown") if n is not None else None) or {}).get("grip"),
                                                                    0.85), 2),
            "wave": {"hz": round(sr / 60.0, 3) if mine > 0.0 else 0.0, "amp": round(0.8 * mine, 2), "ph0": round(-(c or 0.0), 3)},
            "word": self._word(p, seated, mine, c, dev, why),
            "face": {"brow": round(clamp(0.2 + strain), 2), "eyes": 0.3 if p["limp"] or p["ship"] or why else 0.6,
                     "mouth": round(clamp(0.6 - strain), 2)},
            "arms": {"l_forearm": {"knit": 1.0}, "r_forearm": {"knit": 1.0}, "l_hand": {"knit": 1.0}, "r_hand": {"knit": 1.0}}}

    def _gear(self, H, hive, dev, *_):
        rel, pr, now, sap = f_((dev.get("st") or {}).get("rel")), dev.get("proc") or {}, H.now(), ECO.level(hive, "sap")
        ship = [bool(look(dev, i)["ship"]) for i, o in enumerate(dev.get("occ") or ()) if o]
        return {"cpl": coupled(dev), "cracked": rel > 0.0, "open": rel >= 1.0,
                "hiss": 0.0 if rel <= 0.0 else 1.0 if rel >= 1.0 else clamp((now - f_(pr.get("crack_t"), now)) / CRACK_S),
                "allin": bool(ship) and all(ship), "anyrow": not all(ship),
                "doors": "slack" if sap < SLACK else "weak" if sap < 0.5 else "held"}

    def _hull(self, H, hive, dev, *_):
        now, crew = H.now(), Crew(H, dev)
        on = crew.rowing()
        sap, sr, rel = ECO.level(hive, "sap"), f_((dev.get("st") or {}).get("sr")), f_((dev.get("st") or {}).get("rel"))
        hiss = self._gear(H, hive, dev)["hiss"]
        held = sum(sum(1 for o in d.get("occ") or () if o) for d in (hive.get("devices") or {}).values())
        leak = ECO.LEAK["sap"] + ECO.SAP_HELD * held + (ECO.SAP_ALARM[1] if f_(hive.get("alarm")) >= ECO.SAP_ALARM[0] else 0.0)
        gain = ROW["makes"]["sap"] * sum(crew.pull) * share(hive, dev)
        return {
            "benches": [round(v, 2) for v in crew.pull],
            "times": [0.0 if v is None else round(clamp(0.5 + 2.0 * v), 2) for v in crew.lag],
            "crew": {"angle": round((now * sr / 60.0) % 1.0 * 6.283, 2), "cells": [1 if v > 0.0 else 0 for v in crew.pull]},
            "intime": round(crew.time(), 2), "rows": len(on),
            "beat": {"hz": round(sr / 60.0, 3), "amp": 0.8 if on else 0.0, "ph0": 0.0},
            "srw": "%d a minute" % int(sr) if on else "still", "rhythm": "%.2f, the Lung's" % ECO.level(hive, "rhythm"),
            "gain": round(gain, 3), "leak": round(leak, 3),
            "crank": "off" if not coupled(dev) else "turning" if on else "idle",
            "main": {"e": {"oars": round(sum(crew.pull) / 8.0, 2), "lift": round(clamp(gain / 0.44), 2), "doors": round(sap, 2),
                           "grilles": round(sap, 2), "irises": round(sap, 2),
                           "vent": round(rel if rel >= 1.0 else 0.15 if rel else 0.0, 2)},
                     "n": {"main": 2 if sap < SLACK else 1 if sap < 0.5 else 0, "crank": 0 if coupled(dev) else 1}},
            "ebb": {"pts": [[i, round(max(0.0, sap - leak * i), 3)] for i in range(0, 25, 4)], "now": 0},
            "doorw": "force any seal-door" if sap < SLACK else "they hold, but only just" if sap < 0.5 else "they hold",
            "grillew": "too heavy to lift" if sap < SLACK else "they lift for a call",
            "irisw": "hang half open" if sap < SLACK else "they close on the beat",
            "valvew": "open: the main is running down" if rel >= 1.0 else "cracked: listen to it" if rel else "shut",
            "hissw": {"hz": round(3.0 - 2.0 * hiss, 2), "amp": round((1.0 - 0.7 * hiss) if rel else 0.0, 2), "ph0": 0.0},
            "clue": ("The main is running down. For about an hour a shoulder will force any seal-door in the hive." if rel >= 1.0
                     else "It hisses in fits. When the hiss is one long note the seat will lift." if rel and hiss < 1.0
                     else "One long note. It will open now, all the way." if rel
                     else "All the hive's doors hang on this one pipe. Crack it, wait for the hiss to steady, and open it."),
            "crankw": "It is off its shaft. No oar is pulled until a Wright comes." if not coupled(dev) else "One pin holds the crank on its shaft."}

    def _word(self, p, seated, mine, c, dev, why=None):
        if not seated:
            return "The bench is empty. The oar lies along the keel."
        if why == "ease":
            return "Her body is failing. The hull is sparing her: the oar is in, and nothing is asked."
        if why == "over":
            return "Her shift is over. The oar is in, and nobody has come for her yet."
        if p["ship"] == "spent":
            return "She had nothing left, and the oar slid home by itself. It will come back to her hands when she stirs."
        if p["ship"]:
            return "Her oar lies along the keel. Nothing is asked of her."
        if not coupled(dev):
            return "The crank is off. She sits with the oar loose in her hands."
        if p["limp"]:
            return "She has fainted. The oar has gone in, and nothing is asked of her."
        if mine < 0.75 * f_(P.dial(dev, "stroke"), 1.0):
            return "She is holding the oar back. The crown will answer that."
        if c is not None and c < 0.02:
            return "She pulls clean on the drum."
        return "She pulls a little after the drum."

    # ------------------------------------------------------------------------------------------------ what a hand can do
    def _ship(self, H, dev, slot):
        s = place(dev, slot)
        if not s["ship"]:
            tell_one(dev, slot, "ship")
        s["ship"] = "hand"
        n = H.s.npcs.active.get((dev.get("occ") or ())[slot])
        if n is not None and n.d.get("ahold"):
            n.d["ahold"]["resist"] = 0.0                 # (nothing left in her hands to hold back)
        dev["p_low"] = True                              # (a setting off the hive's own: a Wright's round will see it)

    def do_ship(self, H, hive, dev, slot, arg, by, conn):
        self._ship(H, dev, slot)
        H.devices.log(dev, "ship", 0, name=_first(H, dev["occ"][slot]))
        self.tile(H, dev, hive)

    def do_shipall(self, H, hive, dev, slot, arg, by, conn):
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid:
                self._ship(H, dev, i)
        H.devices.log(dev, "shipall", 1)
        self.tile(H, dev, hive)

    def do_wrap(self, H, hive, dev, slot, arg, by, conn):
        place(dev, slot)["wrap"] = True
        self.tile(H, dev, hive)

    def do_grease(self, H, hive, dev, slot, arg, by, conn):
        place(dev, slot)["grease"] = True

    def do_pad(self, H, hive, dev, slot, arg, by, conn):
        place(dev, slot)["pad"] = True

    def do_crack(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["rel"] = 0.25
        dev.setdefault("proc", {})["crack_t"] = round(H.now(), 2)
        H.devices.touch(dev, now=True)

    def do_openv(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["rel"] = 1.0                           # (its effect holds the main down, through the ledger)
        H.devices.log(dev, "vent", 2)
        H.devices.touch(dev, now=True)

    def do_uncouple(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["cpl"] = 0
        dev.setdefault("proc", {})["halt_t"] = round(H.now(), 1)
        tell_all(dev, "hush")
        H.devices.log(dev, "uncoupled", 1)
        self.tile(H, dev, hive)

    def do_roll(self, H, hive, dev, slot, arg, by, conn):
        return None                                      # (its effect bars the benches to new rowers)

    def do_crown(self, H, hive, dev, slot, arg, by, conn):
        """The crown off, gently: slack first (no oar to drive), then lifted.  It is the player's, and inert.  (Someone sat
        here without one: nothing to lift, and the loops may open.)"""
        from . import holds as HOLDS
        nid = dev["occ"][slot]
        mgr = H.s.npcs
        n = mgr.active.get(nid)
        if n is not None:
            if n.d.get("crown"):
                HOLDS.crown_off(H, n, why="released", by=by, conn=conn)
        else:
            rec = mgr.load_record(nid)
            if HOLDS.crown_off_record(H, rec, why="released", by=by, conn=conn):
                mgr._write(rec)
        place(dev, slot)["bare"] = True
        H.devices.log(dev, "crown", 1, name=_first(H, nid))

    # ================================================================================================ the table
    controls = P.Controls(
        head=[W.gauge("sap", "Sap", src="line.sap", lo=0, hi=1, dec=2, marks=[(0.5, "doors hold", 0), (0.25, "doors can be forced", 2)],
                      bands=[(0.0, 0.25, 2), (0.25, 0.5, 1)],
                      tip="The pressure in the walls. It holds every seal-door, grille and iris."),
              W.lamp("doors", "The doors", {"held": ("Held", 0), "weak": ("Weak", 1), "slack": ("Slack", 2)}, src="fn:doors")],
        tabs={
            "held": [
                W.section("arms", "Her arms", [
                    W.meter("strain", "Strain", src="med.strain", lo=0, hi=1, marks=[(0.55, "her shift ends", 1)]),
                    W.bars("stroke_b", "Her stroke", items=[("pull", "Pull", "fn:pull"), ("late", "Behind the drum", "fn:late"),
                                                            ("sore", "Ache", "fn:sore"), ("crowned", "Crown's grip", "fn:crowned")],
                           scope="slot"),
                    W.bones("bones", "Hands and forearms", ["l_hand", "l_forearm", "r_forearm", "r_hand"], src="fn:arms", scope="slot"),
                    W.face("face", "Her face", src="fn:face", scope="slot")]),
                W.wave("stroke_w", "Her oar", src="fn:wave", shape="sine", scope="slot"),
                W.readout("oar_r", "The bench", rows=[("oar", "Oar", "fn:oar")], scope="slot"),
                W.note("word", "What she does", src="fn:word", scope="slot"),
                W.seq("out"), W.button("wrap"), W.button("grease"), W.button("pad"), W.phrases("speak"), W.phrases("tap")],
            "machine": [
                W.readout("stroke_r", "Stroke", rows=[("srw", "Stroke", "fn:srw"), ("rhythm", "Rhythm", "fn:rhythm"),
                                                      ("rows", "Oars pulling", "fn:rows")]),
                W.dial("stroke"),
                W.wave("beat", "The drum", src="fn:beat", shape="beat"),
                W.ring("crew", "Round the crank", n=8, src="fn:crew", tip="One mark a bench: lit while its oar is pulled."),
                W.series("benches", "Pull, bench by bench", n=8, labels=[str(i + 1) for i in range(8)], src="fn:benches"),
                W.strip("times", "Late on the drum, bench by bench", n=8, src="fn:times"),
                W.meter("intime", "Rowing together", src="fn:intime", lo=0, hi=1),
                W.flow("main", "The sap main", src="fn:main",
                       nodes=[{"id": "oars", "label": "Oars", "x": 0, "y": 0.5, "kind": "bone"},
                              {"id": "crank", "label": "Crank", "x": 0.25, "y": 0.5, "kind": "bone"},
                              {"id": "main", "label": "Main", "x": 0.55, "y": 0.5, "kind": "gland"},
                              {"id": "doors", "label": "Seal-doors", "x": 1, "y": 0.1, "kind": "bone"},
                              {"id": "grilles", "label": "Grille lifts", "x": 1, "y": 0.4, "kind": "bone"},
                              {"id": "irises", "label": "Irises", "x": 1, "y": 0.7, "kind": "bone"},
                              {"id": "relief", "label": "Relief valve", "x": 0.55, "y": 1, "kind": "gland"}],
                       edges=[{"id": "oars", "a": "oars", "b": "crank", "res": "torque"},
                              {"id": "lift", "a": "crank", "b": "main", "res": "sap"},
                              {"id": "doors", "a": "main", "b": "doors", "res": "sap"},
                              {"id": "grilles", "a": "main", "b": "grilles", "res": "sap"},
                              {"id": "irises", "a": "main", "b": "irises", "res": "sap"},
                              {"id": "vent", "a": "main", "b": "relief", "res": "sap"}]),
                W.lamp("crank", "The crank", {"turning": ("Turning", 0), "idle": ("Idle", 1), "off": ("Off its shaft", 2)},
                       src="fn:crank"),
                W.button("shipall")],
            "hive": [
                W.spark("sap_s", "Sap, the last two minutes", src="line.sap", n=60, every=2.0, marks=[(0.25, "slack", 2)]),
                W.readout("hangs", "What hangs on it", rows=[("doorw", "Seal-doors", "fn:doorw"), ("grillew", "Grilles", "fn:grillew"),
                                                             ("irisw", "Irises", "fn:irisw")]),
                W.bars("give", "Sap an hour", items=[("gain", "Rowed in", "fn:gain"), ("leak", "Leaking out", "fn:leak")], lo=0,
                       hi=0.45, dec=3),
                W.curve("ebb", "If they all stopped", src="fn:ebb", xhi=24, yhi=1, xunit="h", marks=[(0.25, "slack", 2)])],
            "tamper": [
                W.section("relief_s", "The relief valve", [
                    W.meter("valve", "Relief valve", src="st.rel", lo=0, hi=1, marks=[(0.25, "cracked", 1)]),
                    W.wave("hissw", "The hiss", src="fn:hissw", shape="tremor"),
                    W.readout("valve_r", "It is", rows=[("valvew", "Valve", "fn:valvew")]),
                    W.note("clue", "What you can tell", src="fn:clue"),
                    W.seq("relief")]),
                W.note("crankw", "The crank pin", src="fn:crankw"),
                W.button("uncouple"), W.lock("roll")]},
        dials=[Dial("stroke", "Stroke rate", unit="x", hive=1.0, lim=0.4, step=0.05, dir=-1,
                    tip="How hard the drum drives them. A Wright's round puts it back.")],
        verbs=[
            # care -----------------------------------------------------------------------------------------------------
            Verb("ship", "care", on="slot", label="Ship her oar", when=lambda c: "Her oar is shipped." if c.v["shipped"] else None,
                 tip="Drawn inboard, it asks nothing of her until a Wright runs it out again."),
            Verb("shipall", "care", label="Ship every oar", hold=1.5, when=lambda c: None if c.v["anyrow"] else "Every oar is in."),
            Verb("wrap", "care", on="slot", label="Wrap her loom", when=lambda c: "It is wrapped." if c.v["wrap"] else None,
                 tip="Cloth where her hands go: her forearms ache less."),
            Verb("grease", "care", on="slot", label="Grease the oarlock", when=lambda c: "It runs easily." if c.v["grease"] else None,
                 tip="The same stroke for a tenth less of her."),
            Verb("pad", "care", on="slot", label="Pad her crown", when=lambda c: "There is no crown on her." if c.v["bare"]
                 else "It is padded." if c.v["pad"] else None, tip="Cloth between the leads and her head: it bites half as hard."),
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase",
                 arg=ArgSpec.keys("help", "hold", "name", "look", "breathe")),
            Verb("tap", "care", on="slot", label="Tap her oar", fx="tap", arg=ArgSpec.keys("hope", "together", "wait")),
            # her way out ------------------------------------------------------------------------------------------------
            Verb("crown", "release", on="slot", label="Prise the crown off", hold=2.0,
                 when=lambda c: "The crown is off." if c.v["bare"] else None if c.v["shipped"] else "Ship her oar first."),
            Verb("free", "release", on="slot", label="Slip the loops", fx="free",
                 when=lambda c: None if c.v["bare"] else "Prise the crown off first."),
            Verb("rise", "release", label="Slip every loop", needs="sigil", hold=3.0, fx="free_all", tab="held",
                 when=lambda c: "Nobody rows here." if c.empty else None if c.v["allin"] else "Ship every oar first."),
            # sabotage ---------------------------------------------------------------------------------------------------
            Verb("crack", "sabotage", label="Crack the relief valve", effect="(step)", noise=("hiss", 0.2),
                 when=lambda c: "It is cracked." if c.v["cracked"] else None),
            Verb("openv", "sabotage", label="Open it fully", hold=1.0, effect="line_zero:sap:1", noise=("hiss", 0.3),
                 alarm=Alarm(found=0.10, why="noise", noise=("hiss", 0.5)),
                 when=lambda c: "It stands open." if c.v["open"] else "Crack it first." if not c.v["cracked"]
                 else None if c.v["hiss"] >= 1.0 else "Wait for the hiss to steady."),
            Verb("uncouple", "sabotage", label="Uncouple the crank", hold=1.0, effect="stop",
                 alarm=Alarm(found=0.10, why="noise", noise=("clang", 0.4)), when=lambda c: None if c.v["cpl"] else "The crank is free."),
            Verb("roll", "sabotage", label="Turn the bench roll", effect="lockout:2",
                 tip="The roll says the benches are full: nobody new is sat here for two hours.")],
        seqs=[Seq("out", "release", on="slot", label="Free her", steps=[
                  Step("ship", done=lambda v: v["shipped"] or v["occ"] is None),
                  Step("crown", done=lambda v: v["bare"] or v["occ"] is None, ready=lambda v: v["shipped"], why="Ship her oar first."),
                  Step("free", done=lambda v: v["occ"] is None, ready=lambda v: v["bare"], why="Prise the crown off first.")]),
              Seq("relief", "sabotage", on="device", label="The relief valve", steps=[
                  Step("crack", done=lambda v: v["cracked"]),
                  Step(None, done=lambda v: v["hiss"] >= 1.0, run=lambda v: v["cracked"] and v["hiss"] < 1.0, prog=lambda v: v["hiss"],
                       label="The hiss steadies"),
                  Step("openv", done=lambda v: v["open"], ready=lambda v: v["hiss"] >= 1.0, why="Wait for the hiss to steady.")])],
        locks=[Lock("roll", "match", label="The bench roll", verb="roll", ok_text="Eight marks drop. Full, says the roll.",
                    bad_text="The marks slip back.")],
        override="Spring her loops", overload=True, hive_verbs=("restart", "retune", "rekey"),
        toll={"rate": "fn:rate", "shipped": "fn:shipped"},
        slotmap={"layout": "rows2x4", "fields": [("strain", "Strain", "worn", "med.strain"), ("pull", "Pull", "pull", "fn:pull")]},
        vit=("hr", "energy", "pain", "stress", "temp", "con"),
        states={"still": ("crank off", 1), "shipped": ("oars shipped", 0)},
        cos=[Cos("drum", "color", "Drum glow", "#ff9a6a"), Cos("sap", "color", "Sap hue", "#ffc040"),
             Cos("flesh", "color", "Oarlocks and pumps", "#7a3a34"),
             Cos("breath", "range", "Breath of the hull", 0.5, lo=0, hi=1, step=0.05),
             Cos("boom", "range", "Drum (what you hear)", 0.7, lo=0, hi=1, step=0.05),
             Cos("creak", "range", "Creak of the oars (what you hear)", 0.6, lo=0, hi=1, step=0.05)],
        presets={"Hive": {"drum": "#ff9a6a", "sap": "#ffc040"}, "Dark": {"drum": "#803020", "sap": "#c08020", "lk_light": 0.3},
                 "Cold water": {"drum": "#6ab0ff", "sap": "#40ffd0", "flesh": "#3a4a5a"},
                 "Ember": {"drum": "#ff5a20", "sap": "#ff8030", "lk_haze": 0.8}},
        looks={"lk_hue": "#ffb060", "lk_hum": 0.6},
        logs={"slack": "Sap {s}: the doors go slack", "taut": "Sap {s}: the doors hold", "unship": "{name}'s oar unshipped itself",
              "ship": "{name}'s oar shipped by hand", "shipall": "Every oar shipped", "crown": "{name}'s crown reads nothing",
              "vent": "Relief open: the main runs down",
              "shut": "Relief shut", "heal": "Relief grown shut", "uncoupled": "Crank off its shaft", "coupled": "Crank coupled"},
        exposure=("strain", "energy"), procedure=("st.cpl",))
