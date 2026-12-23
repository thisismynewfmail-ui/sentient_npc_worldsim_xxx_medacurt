"""The Palate (block 511, deck 3's Gut Hall; economy_minds.md 2.2, 6.2, 7.2; controls.md 4.3.5): a fold of the hive's gut
that digests stolen food into gel, and a seat grown into its wall where one woman tastes what comes of it.

  food     the belts bring it (dev["pend"]: what the ledger may give this device a game hour, with or without a taster)
           and, when the queue in the gut runs under two, a Drone's arms (the `carry` chore); the gut digests four items
           a game hour x power x warmth x water.  An item gives gel by its own nutrition: 0.04 a point x (1 + 0.5 gel_q).
  batch    two items make a batch (dev["st"]["bt"] 0..1).  Once a batch the bone cup is held out: a spoonful.  It stops
           short of her mouth; she tastes, or turns her head (refuse), or keeps her face still when it is vile (feign).
  what the hive learns   gel_q, the gel people will eat, and home[her town], the taste of her own kitchen: past a tenth
           of it some batches taste of the town, which hushes her a little and hurts her more.
  what it costs her      a slow nausea (0.05 a game hour, faster on foul food).  At 0.4 the cup goes away by itself and
           comes back under 0.3; nothing is ever forced.

dev["proc"]: q, pts, foul: the queue in the gut (items, their mean nutrition, how much of it has gone off); b, bt: batches
made and the one in the crop; run: the share of its full pace it turned at last; notes: what this batch is made of; home:
the town it tastes of; nau: her nausea as the cup leaves it (its own level: the body's quick mending between two ticks
never changes the sum); sick, away, shut, ez: the cup resting, sent away for the session, the crop shut, eased; ev: words
waiting for her mind.
"""
from ..core.rng import clamp
from ..items import items as I
from . import cantor as CANTOR
from . import economy as ECO
from . import kindspec as KS
from . import logistics as LG
from . import panel as P
from .dev_basic import from_spec
from .dev_cradle import every, f_, med_of, sm_med, shown
from .devices import DIRS, Kind, hive_hand, register, yaw_of
from .panel import Alarm, ArgSpec, Cos, Lock, Seq, Step, Verb
from .panel import Wd as W

GH = KS.GAME_HOUR
KIND = "palate"
FOOD_H = 4.0                # items digested a game hour at full pace
BATCH = 2.0                 # ... and to a batch
Q_MAX, Q_LOW = 6.0, 2.0     # the queue in the gut: what it holds, and when the Drones are wanted
Q_REST, REFILL = 4.0, 0.25  # what lies in it while the belts keep up (a new gut begins with that), and how fast it comes back
EMPTY = 0.05                # under this the gut has nothing in it
PTS0 = 6.0                  # a loaf: what an item is worth when nobody kept count
GEL_PT, GEL_Q = 0.04, 0.5   # gel a point of nutrition, and what quality adds
SALT_H, SALT_ITEM = 0.03, 0.03
NO_TASTER = 0.5             # the salt crust without anyone in the fold
Q_GAIN, HOME_GAIN = 0.02, 0.05
REFUSE_Q, REFUSE_HOME, FEIGN_Q = 0.7, 0.5, 0.6              # what a full flag takes (the row's `reads`)
REFUSE_BG, FEIGN_BG = 0.15, 0.05                            # the row's `bg`
REFUSED = 0.6               # past this she has turned her head: nothing of this batch reaches her tongue
NAUSEA_H, NAUSEA_STOP, NAUSEA_BACK = 0.05, 0.4, 0.3
SETTLE_H = 0.2              # nausea mends this fast a game hour (life/body.py: 0.004 a clock second)
HUSH_BATCH, HUSH_CAP = 0.02, 0.6
HOME_MIN = 0.1              # the least of a town's flavour that can be tasted
CUP = (0.1, 0.35)           # the stretch of a batch in which the cup is held out
GOLD = 0.6180339887
SEAT_H, SEAT_FWD = 0.55, 0.08   # the couch: its height, and how far before the block's own back (kind_palate.js SEAT)
CUP_REAL, HOME_REAL, FOUL_REAL = 45.0, 90.0, 60.0           # real seconds between two words of the same kind
FED_MOUTH = 0.004           # gel_q for each nutrition point of a stranger's fresh food
FRESH = {"q": Q_REST, "pts": PTS0, "foul": 0.0, "b": 0, "bt": 0.0, "run": 0.0, "notes": "", "home": None, "nau": 0.0,
         "sick": False, "away": False, "shut": False, "ez": None}


def food_of(key):
    """(nutrition, how far gone 0..1, its plain name) of a food item; a loaf for anything unknown."""
    d = I.get(key) or {}
    fd = d.get("food") if isinstance(d.get("food"), dict) else {}
    foul = clamp(f_(fd.get("nausea")) + f_(fd.get("poison")) + (0.3 if "raw" in (d.get("tags") or ()) else 0.0))
    return clamp(f_(fd.get("nutrition"), PTS0), 0.0, 20.0), foul, str(d.get("label") or d.get("name") or key).lower()


def larder(hive, back=8):
    """What the food on the belts is, by the router's own records of the last things sent to the gut: (mean points,
    mean foulness, their names)."""
    rec = ((hive.get("eco") or {}).get("stats") or {}).get("routed")
    rows = [r for r in rec or () if isinstance(r, dict) and r.get("to") == "food" and isinstance(r.get("k"), str)][-back:]
    if not rows:
        return PTS0, 0.0, []
    n = pts = foul = 0.0
    names = []
    for r in rows:
        k = max(1.0, f_(r.get("n"), 1.0))
        a, b, nm = food_of(r["k"])
        n, pts, foul = n + k, pts + a * k, foul + b * k
        if nm not in names:
            names.append(nm)
    return pts / n, foul / n, names


def share(level):
    """The share of the batches that taste of a town whose flavour the gut knows this well."""
    return 0.8 * clamp((level - HOME_MIN) / (1.0 - HOME_MIN)) if level >= HOME_MIN else 0.0


@register
@from_spec
class Palate(Kind):
    kind = KIND

    # ------------------------------------------------------------------------------------------------ its records
    def st0(self, dev):
        return {"on": True, "bt": 0.0, "home": 0, "cup": 0, "gel": 0.0, "sour": 0, "salt": 0, "clue": 0}

    def body_at(self, dev, slot, n=None):
        a, f = dev["a"], int(dev.get("f", 0)) & 3
        dx, dz = DIRS[f]
        return [a[0] + 0.5 + dx * SEAT_FWD, a[1] + SEAT_H, a[2] + 0.5 + dz * SEAT_FWD], yaw_of(f)

    def look(self, dev):
        """The process for reading (a copy with the defaults: the panel never writes)."""
        return dict(FRESH, **(dev.get("proc") or {}))

    def pr(self, dev):
        p = dev.get("proc")
        if not isinstance(p, dict):
            p = dev["proc"] = {}
        for k, v in FRESH.items():
            p.setdefault(k, v)
        return p

    def say(self, dev, word):
        """A word for her mind at the next tick (at most a few wait)."""
        p = self.pr(dev)
        p["ev"] = (list(p.get("ev") or ()) + [word])[-3:]

    # ------------------------------------------------------------------------------------------------ the gut
    def pace(self, hive, dev):
        """How fast the gut turns, food aside: running x water x power x warmth."""
        if not ECO.running(dev):
            return 0.0
        water = clamp(f_((dev.get("sat") or {}).get("water"), 1.0))
        return clamp(water * ECO.power_factor(hive, dev) * f_(dev.get("mx"), 1.0), 0.0, 1.4)

    def swallow(self, dev, n, pts, foul, ate=0.0):
        """n items into the queue, their points and their state mixed into what lies there, `ate` of it all digested over
        the same hours.  Returns what went in."""
        p = self.pr(dev)
        q = max(0.0, f_(p["q"]))
        n = max(0.0, min(n, Q_MAX - q + ate))
        if n > 0:
            p["pts"] = (f_(p["pts"], PTS0) * q + pts * n) / (q + n)
            p["foul"] = (f_(p["foul"]) * q + foul * n) / (q + n)
        p["q"] = max(0.0, q + n - ate)
        return n

    def wake(self, hive, dev):
        """An idle gut rests (st.on): with no food in it and none in the hive, or no water to turn it, there is nothing to
        taste, and a place at rest is offered to nobody - the hive keeps its rested women for the work there is.  Water,
        and a batch's worth in the vaults or a stranger's hand, wake it.  A stop (pr.stopped) is not its to undo."""
        st, p = dev["st"], self.pr(dev)
        if p.get("stopped"):
            return
        food = f_(hive["eco"]["stock"].get("food"))
        wet = f_((hive["eco"].get("line") or {}).get("water"), 1.0) - ECO.WATER_RESERVE      # (what care does not keep back)
        if st.get("on", True):
            begun = p["b"] + p["bt"] > 0
            dry = wet <= 0.0 and f_((dev.get("sat") or {}).get("water"), 1.0) < 0.05
            st["on"] = not (begun and p["run"] < 0.05 and (dry or p["q"] < EMPTY and food < 1.0))
        else:
            st["on"] = wet > 0.05 and (p["q"] >= 1.0 or food >= BATCH)

    def work(self, H, hive, dev, dtc, now):
        st, p = dev.setdefault("st", {}), self.pr(dev)
        if not ECO.is_v2(hive) or dtc <= 0:
            return False
        h = dtc / GH
        self.wake(hive, dev)
        pace = self.pace(hive, dev)
        pts, foul, names = larder(hive)
        held = bool((dev.get("occ") or [None])[0])
        came = 0.0
        if not dev.get("broken"):                       # what the ledger gave it over these hours (before it ever asked: the row's own)
            ask = (dev.get("pend") or {}).get("food")
            came = (FOOD_H if held else 0.0) if ask is None else f_(ask)
            came *= clamp(f_((dev.get("sat") or {}).get("food"), 1.0)) * h
        # (thin stores: it turns as slowly as they feed it, never under a quarter while anything lies in it; a hand's gift
        # over what it rests at goes down at once)
        thin = 1.0 if f_(p["q"]) > Q_REST + 0.01 else clamp(f_((dev.get("sat") or {}).get("food"), 1.0), 0.25, 1.0)
        ate = min(max(0.0, f_(p["q"])) + came, FOOD_H * pace * thin * h)
        self.swallow(dev, came, pts, foul, ate)         # (it comes in while it is digested: one long step is many short ones)
        p["run"] = clamp(ate / (FOOD_H * h), 0.0, 1.4)
        belts = clamp(f_((hive["eco"].get("line") or {}).get("torque"), 1.0) / 0.3)    # (slow belts: the Drones carry the rest)
        room = clamp((Q_MAX - p["q"]) / 2.0)
        dev["pend"] = {"food": round(pace * (FOOD_H * (0.4 + 0.6 * belts) * room + REFILL * belts * max(0.0, Q_REST - p["q"])), 6)}
        owe = p.pop("owe", None) or {}
        for res, n in sorted(owe.items()) if pace > 0 else ():       # what her hours in the fold added (taste, bg)
            LG.put(hive, res, f_(n), dev)
        P.ensure_clues(H, hive, dev)                    # (the crop's valves light in their order whether or not a panel was ever open)
        p["last"] = [round(h, 6), round(ate / h * p["pts"], 6)]
        if ate > 0:
            q = ECO.study(hive, "gel_q")
            LG.put(hive, "gel", ate * p["pts"] * GEL_PT * (1.0 + GEL_Q * q), dev)
            LG.put(hive, "salt", SALT_H * h * min(1.0, p["run"]) * NO_TASTER + SALT_ITEM * ate, dev)
            p["bt"] = f_(p["bt"]) + ate / BATCH
            if p["bt"] >= 1.0:
                k = int(p["bt"])
                p["bt"] -= k
                p["b"] = int(f_(p["b"])) + k
                self.turn(H, hive, dev, names)
        st["bt"] = round(p["bt"], 3)
        st["home"] = 1 if p["home"] and not st.get("sour") else 0
        st["gel"] = round(clamp(f_(hive["eco"]["stock"].get("gel")) / max(1.0, ECO.cap_of(hive, "gel"))), 2)      # (gel goes by vein: no tray)
        st["salt"] = int(f_((dev.get("tray") or {}).get("salt")))
        st["cup"] = 1 if held and p["run"] > 0 and CUP[0] <= p["bt"] < CUP[1] and self.offers(dev, now) else 0
        return shown(dev, KS.spec(KIND)["st"])

    def turn(self, H, hive, dev, names):
        """A batch goes up into the crop: what it is made of, and whether it tastes of somebody's home."""
        p, st = self.pr(dev), dev["st"]
        b = p["b"]
        p["notes"] = ", ".join(names[(b + i) % len(names)] for i in range(min(2, len(names)))) if names else "bread, salt"
        p["home"] = None
        if not st.get("sour") and not p["shut"]:
            town = self.town_of(H, dev) or self.best_town(hive)
            if town and (b * GOLD) % 1.0 < share(ECO.study(hive, "home", town)):
                p["home"] = town
        if b % 4 == 0:
            H.devices.log(dev, "batch", notes=p["notes"])

    @staticmethod
    def best_town(hive):
        d = hive["eco"]["study"].get("home")
        return max(sorted(d), key=lambda k: f_(d[k])) if isinstance(d, dict) and d else None

    def town_of(self, H, dev):
        nid = (dev.get("occ") or [None])[0]
        if not nid:
            return None
        n = H.s.npcs.active.get(nid)
        sm = H.s.npcs.index.get(nid) or {}
        t = (n.d.get("town") if n is not None else None) or sm.get("town") or (sm.get("taken") or {}).get("town")
        return str(t) if t else None

    # ------------------------------------------------------------------------------------------------ the cup, and her
    def offers(self, dev, now):
        """Is the cup held out at all: not sent away, not resting while she is queasy, the crop open, her body well?"""
        p = self.look(dev)
        return not (p["away"] or p["sick"] or p["shut"] or (p["ez"] is not None and now - f_(p["ez"]) < 30.0))

    def wills(self, ah):
        """(refuse, feign): her will as the gut meets it - the row's constants out of the world."""
        if ah is None:
            return REFUSE_BG, FEIGN_BG
        return clamp(f_(ah.get("refuse"))), clamp(f_(ah.get("feign")))

    def taste(self, H, hive, dev, med, h, refuse, feign, now):
        """THE rule of the cup over h game hours, for the watched and the unwatched alike."""
        p, st = self.pr(dev), dev["st"]
        run, nau = min(1.0, p["run"]) if self.pace(hive, dev) > 0 else 0.0, f_(p["nau"])
        self.owe(p, "salt", SALT_H * h * run * (1.0 - NO_TASTER))
        on = self.offers(dev, now) and run > 0
        if on:
            ECO.learn(hive, "gel_q", Q_GAIN * h * run * (1.0 - REFUSE_Q * refuse) * (1.0 - FEIGN_Q * feign))
            town = self.town_of(H, dev)
            if town and not st.get("sour"):
                ECO.learn(hive, "home", HOME_GAIN * h * run * (1.0 - REFUSE_HOME * refuse), town)
        if on and refuse <= REFUSED:
            nau = max(nau, min(NAUSEA_STOP, nau + NAUSEA_H * h * run * (1.0 + p["foul"])))
            hush = self.hush_h(H, hive, dev) * h * run * (1.0 - REFUSE_HOME * refuse)
            have = f_(med.get("hush"))
            if hush > 0 and have < HUSH_CAP:
                med["hush"] = min(HUSH_CAP, have + hush)
        else:
            nau = max(0.0, nau - SETTLE_H * h)
        p["nau"] = nau
        if nau >= NAUSEA_STOP - 1e-6:
            p["sick"] = True
        elif nau < NAUSEA_BACK:
            p["sick"] = False

    @staticmethod
    def owe(p, res, n):
        """What her own hours add to the gut's work: the next beat of the machine puts it."""
        if n > 0:
            o = p.setdefault("owe", {})
            o[res] = f_(o.get(res)) + n

    def hush_h(self, H, hive, dev, ahead=0.0):
        """What home in the cup hushes her a game hour (ahead: at the flavour it may have reached by then)."""
        if (dev.get("st") or {}).get("sour"):
            return 0.0
        town = self.town_of(H, dev)
        return HUSH_BATCH * FOOD_H / BATCH * share(min(1.0, ECO.study(hive, "home", town) + ahead)) if town else 0.0

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        p = self.pr(dev)
        p.update(nau=f_(getattr(n.body, "nausea", 0.0)) if n is not None else 0.0, sick=False, away=False, ez=None, ev=[])
        ah.update(b=p["b"], real=0.0, lied=0.0)
        P.ensure_clues(H, hive, dev)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        p = self.pr(dev)
        ev = list(p.get("ev") or ())
        p["ev"] = []
        refuse, feign = self.wills(ah)
        b = n.body
        p["nau"] = max(f_(p["nau"]), f_(b.nausea))
        was = p["sick"]
        self.taste(H, hive, dev, med_of(n), dtc / GH, refuse, feign, now)
        b.nausea = p["nau"]
        real = ah["real"] = f_(ah.get("real")) + 1.0
        ah["lied"] = round(f_(ah.get("lied")) + feign * dtc / GH, 5)
        if p["sick"] and not was:
            H.devices.log(dev, "rests")
        if p["b"] != ah.get("b"):                       # a new batch: the cup comes round
            ah["b"] = p["b"]
            if self.offers(dev, now):
                if refuse > REFUSED:
                    if every(ah, "refused", now, GH):
                        H.devices.log(dev, "refused", name=str(H.name_of(n.id) or "someone").split()[0])
                        CANTOR.note(hive, n.id, "falter", kind=KIND, now=now)
                elif p["home"] and every(ah, "home", real, HOME_REAL):
                    ev.append("home")
                    H.devices.log(dev, "home", town=P._town_name(H, p["home"]) or "somewhere she knows")
                elif p["foul"] > 0.3 and every(ah, "foul", real, FOUL_REAL):
                    ev.append("foul")
                elif every(ah, "cup", real, CUP_REAL):
                    ev.append("cup")
        return ev

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Her body is failing: no cup at all until it is not (a few seconds past the last word of it)."""
        p = self.pr(dev)
        p["ez"] = round(now, 1)
        p["nau"] = min(f_(p["nau"]), f_(n.body.nausea))

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        refuse, feign = self.wills(None)
        h, q0 = dtc / GH, ECO.study(hive, "gel_q")
        self.taste(H, hive, dev, sm_med(sm), h, refuse, feign, now)
        long, points = self.look(dev).get("last") or (0.0, 0.0)         # (the beat just worked used the quality it began with)
        self.owe(self.pr(dev), "gel", points * GEL_PT * GEL_Q * (ECO.study(hive, "gel_q") - q0) * max(0.0, long - h / 2.0))

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        super().catch_up(H, hive, dev, slot, n, ah, dtc, now)
        p = self.pr(dev)
        n.body.nausea = min(1.0, max(0.0, f_(p["nau"])))
        ah["b"] = p["b"]

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        """What the pens make of the gel tells on her: a face that lied for hours is known for it afterwards."""
        ah = n.d.get("ahold") if n is not None else None
        CANTOR.note(hive, nid, "lie" if ah and f_(ah.get("lied")) > 1.0 else "best", kind=KIND, now=now)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        p = self.pr(dev)
        p.update(nau=0.0, sick=False, away=False, ez=None, ev=[])
        dev["st"]["cup"] = 0

    def emergency(self, H, hive, dev, slot):
        self.pr(dev)["away"] = True
        dev["st"]["cup"] = 0

    # ------------------------------------------------------------------------------------------------ the hive's hands
    def carry(self, H, hive, dev, by=None):
        """A Drone's armful of two (the chore pays for them out of the hive's food)."""
        if not hive_hand(H, hive, by) or dev.get("broken"):
            return False
        pts, foul, _ = larder(hive)
        return self.swallow(dev, 2.0, pts, foul) > 0

    def retune(self, H, hive, dev, by):
        """A Wright's round (the generic service): its dials, and the crop - the valve open, the three taps as they were."""
        if not hive_hand(H, hive, by):
            return False
        moved = bool(super().retune(H, hive, dev, by)) or self.look(dev)["shut"] or bool(dev["st"].get("sour"))
        self.pr(dev)["shut"] = False
        dev["st"]["sour"] = 0
        return moved

    # ------------------------------------------------------------------------------------------------ her mind
    def scores(self, c, d, cm, now):
        st = c["st"]
        near = 0.15 if st.get("cup") else 0.0
        vile, hungry = f_(cm.get("pal_vile")), f_(cm.get("pal_hungry"))
        return {"taste": 0.45 + 0.25 * c["disciplined"] + 0.2 * c["quell"] + near - 0.2 * c["Ag"],
                "refuse": 0.7 * d["resist"] + 0.4 * vile - 0.3 * hungry + near,
                "feign": 0.45 * d["resist"] + 0.3 * c["intellectual"] + 0.25 * c["selfc"] + 0.15 * c["kind"] - 0.5 * c["F"],
                "nausea": d["weak"] + 0.3 * vile + f_(cm.get("pal_nau")),
                "remember": 0.3 + 0.5 * c["S"] + 0.2 * c["hush"] if st.get("home") else -1.0}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        nau = f_(n.body.nausea)
        cm["pal_vile"], cm["pal_hungry"] = f_(n.mind.emotions.get("disgust")), f_(n.body.hunger)     # (for scores)
        cm["pal_nau"] = nau
        if nau > 0.12:
            n.mind.approach("disgust", 0.15 + nau, 0.03, None, "my stomach turns over at every spoon", None, now)
        if rt.get("cm") == "feign":
            cm["hope"] = clamp(f_(cm.get("hope")) + 0.002 * dt)

    def body_text(self, n, now):
        nau = f_(n.body.nausea)
        if nau > 0.3:
            return "Your stomach is sour and tight, and the thought of another spoonful makes your eyes water."
        if nau > 0.12:
            return "There is a taste at the back of your throat that will not go, and your stomach has begun to turn."
        return "Your forearms lie in two warm troughs, your mouth tastes faintly of broth and salt, and behind your back the wall swallows."

    # ------------------------------------------------------------------------------------------------ the panel's hooks
    def exposure(self, H, hive, dev, slot, n, sm):
        """The next stretch of her session at the gut's full pace.  Never less for her being queasy already: a rinse, which
        settles her, must not read as more to come."""
        p = self.look(dev)
        if p["away"]:
            return {"nausea": 0.0, "hush": 0.0}
        h = min(GH, P.horizon_s(H, hive, dev, slot, self, n, sm)) / GH
        crop = 0.0 if p["shut"] else 1.0
        return {"nausea": crop * min(NAUSEA_STOP, NAUSEA_H * h * (1.0 + p["foul"])),
                "hush": crop * self.hush_h(H, hive, dev, HOME_GAIN * h) * h}

    def lamp(self, H, hive, dev):
        return "resting" if self.look(dev)["sick"] else None

    @staticmethod
    def spare(c, key):
        """Would the economy give this now?  (Asked by the loot verbs alone, not in vals(): it is the dear part of a pass.)"""
        try:
            return ECO.is_v2(c.hive) and bool(ECO.take_loot(c.H, c.hive, c.dev, key, None, dry=True).get("ok"))
        except Exception:
            return False

    def vals(self, H, hive, dev, slot, n, sm):
        p, st = self.look(dev), dev.get("st") or {}
        v2 = ECO.is_v2(hive)
        occ = (dev.get("occ") or [None])[0]
        nau = max(f_(p["nau"]), f_(n.body.nausea) if n is not None else 0.0) if occ else 0.0
        town = self.town_of(H, dev)
        tray = dev.get("tray") or {}
        homes = (hive["eco"]["study"].get("home") or {}) if v2 else {}
        lvl = f_(homes.get(town)) if town else 0.0
        run, hush = p["run"], self.hush_h(H, hive, dev) if v2 else 0.0
        offered = self.offers(dev, H.now())
        words = ("nothing: the cup is away" if p["away"] else "nothing: it lets her stomach settle" if p["sick"] else
                 "nothing: the crop is shut" if p["shut"] else "a spoonful a batch, if she will take it")
        steps = 7
        return {
            "nausea": round(nau, 3), "hush": round(hush, 4), "hunger": round(f_(n.body.hunger), 2) if n is not None else 0.0,
            "away": p["away"], "shut": p["shut"], "sour": bool(st.get("sour")), "offer": words,
            "notes": p["notes"] or "nothing yet", "tastes": "of " + (P._town_name(H, p["home"]) or "somewhere") if st.get("home") else "of the hive",
            "fresh": "gone off" if p["foul"] > 0.3 else "a little stale" if p["foul"] > 0.08 else "sound",
            "gelq": round(ECO.study(hive, "gel_q"), 3) if v2 else 0.0,
            "batch": round(f_(p["bt"]), 2), "made": int(f_(p["b"])), "pace": round(run, 2),
            "fill": [round(clamp(p["q"] - i), 2) for i in range(int(Q_MAX))], "queue": "%.1f of %d" % (p["q"], Q_MAX),
            "crust": "%d of 10" % int(f_(tray.get("salt"))), "pots": "%.0f of %.0f" % (f_(hive["eco"]["stock"].get("gel")) if v2 else 0.0, ECO.cap_of(hive, "gel") if v2 else 0.0),
            "points": round(p["pts"], 1), "per": round(p["pts"] * GEL_PT * (1.0 + GEL_Q * (ECO.study(hive, "gel_q") if v2 else 0.0)), 2),
            "homes": [{"town": P._txt(P._town_name(H, k) or "a far town"), "lvl": "%d %%" % round(100 * f_(v)),
                       "share": "%d in 10" % round(10 * share(f_(v)))} for k, v in sorted(homes.items(), key=lambda e: -f_(e[1]))[:8]],
            "homelvl": round(lvl, 2), "homegel": v2 and lvl >= HOME_MIN and not st.get("sour"),
            "peri": {"hz": 0.2 if run > 0 else 0.0, "amp": round(0.6 * min(1.0, run), 2), "ph0": 0.0},
            "ahead": {"pts": [[round(i * 4.0 / (steps - 1), 2), round(min(NAUSEA_STOP, nau + NAUSEA_H * (1.0 + p["foul"]) * min(1.0, run) * i * 4.0 / (steps - 1))
                                                                     if offered else max(0.0, nau - SETTLE_H * i * 4.0 / (steps - 1)), 3)]
                              for i in range(steps)], "now": 0},
            "flow": {"e": {"in": round(clamp(f_((dev.get("pend") or {}).get("food")) / FOOD_H), 2), "crop": round(min(1.0, run), 2),
                           "gel": round(min(1.0, run), 2), "salt": round(min(1.0, run) * (1.0 if occ else 0.6), 2),
                           "cup": round(min(1.0, run), 2) if occ and offered else 0.0},
                     "n": {"gut": 1 if p["q"] < Q_LOW else 0, "crop": 2 if p["shut"] else 1 if st.get("sour") else 0}},
            "crop": "shut" if p["shut"] else "sour" if st.get("sour") else "home" if st.get("home") else "open"}

    # ------------------------------------------------------------------------------------------------ what the player's hands do
    def do_cup(self, H, hive, dev, slot, arg, by, conn):
        self.pr(dev)["away"] = True
        dev["st"]["cup"] = 0
        self.say(dev, "eased")

    do_lift = do_cup

    def do_rinse(self, H, hive, dev, slot, arg, by, conn):
        n = H.s.npcs.active.get((dev.get("occ") or [None])[0])
        if n is None:
            return P.T.WHY["far"]
        if n.body.unconscious:
            return "She is not awake. No water now."
        b, p = n.body, self.pr(dev)
        b.thirst = max(0.0, f_(b.thirst) - 0.3)
        p["nau"] = b.nausea = max(0.0, max(f_(p["nau"]), f_(b.nausea)) - 0.1)
        if p["nau"] < NAUSEA_BACK:
            p["sick"] = False

    def do_feed(self, H, hive, dev, slot, arg, by, conn):
        """The player's own food, into the gut's mouth: sound food only, and room for it."""
        inv = H.s.player.inv
        keys = P._food_keys(H.s.player)
        good = sorted((k for k in keys if food_of(k)[1] <= 0.1), key=lambda k: (-food_of(k)[0], k))
        key = arg if arg in good else good[0] if good and arg is None else None
        if key is None:
            return "It will not take that: it has gone off." if keys else "You carry no food."
        p = self.pr(dev)
        if p["q"] > Q_MAX - 1.0:
            return "Its throat is full. Wait a little."
        pts, foul, name = food_of(key)
        if not inv.remove(key, 1):
            return "You carry no food."
        self.swallow(dev, 1.0, pts, foul)
        if ECO.is_v2(hive):
            ECO.learn(hive, "gel_q", min(0.05, FED_MOUTH * pts))
        H.s.push_inventory(conn)
        self.say(dev, "fed")
        H.devices.log(dev, "fed", food=name)
        return P.Done("The gut's mouth folds over the %s." % name)

    def do_crop(self, H, hive, dev, slot, arg, by, conn):
        self.pr(dev)["shut"] = True
        dev["st"]["cup"] = 0

    def do_valves(self, H, hive, dev, slot, arg, by, conn):
        if dev["st"].get("sour"):                       # (a lock shows no reason of its own: the hand is told here)
            return "It is sour already."
        if not self.look(dev)["shut"]:
            return "Close the crop valve first."
        dev["st"]["sour"], dev["st"]["home"] = 1, 0
        self.pr(dev)["home"] = None
        self.say(dev, "sour")
        return P.Done("The gold runs out of the crop. It will taste of nobody's home.")

    def do_homegel(self, H, hive, dev, slot, arg, by, conn):
        """A pot of gel that tastes of her town, with the town's name on it."""
        town = self.town_of(H, dev)
        item = {"k": "home_gel", "n": 1, "name": "Gel of %s" % (P._town_name(H, town) or "her town"), "town": town}
        if not P._can_add(H.s.player.inv, [item]):
            return "Your pack is full."
        if not ECO.take_loot(H, hive, dev, "take:home_gel:1", by).get("ok"):
            return "It makes no home flavour."
        return P.Done("It smells of her own kitchen.", items=[item])

    # ================================================================================================ the table
    controls = P.Controls(
        head=[W.gauge("gelq", "Gel quality", src="fn:gelq", lo=0, hi=1, dec=2,
                      tip="How near the gel is to what people will eat. Her face teaches it; it fades a little every day.")],
        tabs={
            "held": [
                W.section("stomach", "Her stomach", [
                    W.meter("nausea", "Nausea", src="fn:nausea", lo=0, hi=1, marks=[(NAUSEA_STOP, "the cup withdraws", 2)]),
                    W.meter("hunger", "Hunger", src="fn:hunger", lo=0, hi=1),
                    W.curve("ahead", "If she goes on tasting", src="fn:ahead", xhi=4, yhi=1, xunit="h", marks=[(NAUSEA_STOP, "the cup withdraws", 2)])]),
                W.readout("recipe", "The recipe", rows=[("notes", "Made of", "fn:notes"), ("tastes", "It tastes", "fn:tastes"),
                                                        ("fresh", "The food was", "fn:fresh"), ("offer", "Offered her", "fn:offer")]),
                W.meter("homelvl", "How near it tastes to her home", src="fn:homelvl", lo=0, hi=1, marks=[(HOME_MIN, "she can taste it", 1)]),
                W.seq("out"), W.phrases("speak"), W.phrases("tap")],
            "machine": [
                W.flow("train", "From mouth to vault", src="fn:flow",
                       nodes=[{"id": "mouth", "label": "Mouth", "x": 0, "y": 0.5, "kind": "bone"}, {"id": "gut", "label": "Gut", "x": 0.3, "y": 0.5, "kind": "gland"},
                              {"id": "crop", "label": "Crop", "x": 0.6, "y": 0.5, "kind": "gland"}, {"id": "cup", "label": "Cup", "x": 1.0, "y": 0.1, "kind": "bone"},
                              {"id": "pots", "label": "Gel", "x": 1.0, "y": 0.5, "kind": "bone"}, {"id": "crust", "label": "Salt", "x": 0.6, "y": 1.0, "kind": "bone"}],
                       edges=[{"id": "in", "a": "mouth", "b": "gut", "res": "ichor"}, {"id": "crop", "a": "gut", "b": "crop", "res": "ichor"},
                              {"id": "gel", "a": "crop", "b": "pots", "res": "ichor"}, {"id": "salt", "a": "gut", "b": "crust", "res": "plasma"},
                              {"id": "cup", "a": "crop", "b": "cup", "res": "ichor"}]),
                W.section("batches", "Batches", [
                    W.meter("batch", "The batch in the crop", src="fn:batch", lo=0, hi=1),
                    W.strip("fill", "In the gut", n=int(Q_MAX), src="fn:fill"),
                    W.readout("queue", "The gut", rows=[("queue", "Waiting", "fn:queue"), ("made", "Batches made", "fn:made"), ("points", "Goodness of an item", "fn:points"),
                                                        ("per", "Gel from an item", "fn:per"), ("pots", "Gel in the vaults", "fn:pots"), ("crust", "Salt crust", "fn:crust")])]),
                W.wave("peri", "Swallowing", src="fn:peri", shape="breath"),
                W.spark("pace", "Its pace, the last minute", src="fn:pace", n=60, every=1.0),
                W.list("home", "Home flavours", cols=[("town", "Town"), ("lvl", "Known"), ("share", "Batches")], src="fn:homes")],
            "hive": [W.meter("bank", "Gel in the vaults", src="stock.gel", lo=0, hi=60, dec=1), W.meter("food", "Food waiting", src="stock.food", lo=0, hi=60, dec=0),
                     W.meter("saltbank", "Salt in the vaults", src="stock.salt", lo=0, hi=40, dec=1)],
            "tamper": [W.lamp("cropl", "The crop", {"open": ("Open", 0), "home": ("Tastes of home", 0), "shut": ("Shut", 2), "sour": ("Soured", 1)}, src="fn:crop"),
                       W.seq("sour"), W.lock("sour")]},
        verbs=[
            Verb("cup", "care", label="Withdraw the cup", when=lambda c: "The cup is withdrawn." if c.v["away"] else None,
                 tip="It is not offered again while she sits here."),
            Verb("rinse", "care", label="Rinse", cd=0.25 * GH, when=lambda c: "Nobody sits here." if c.empty else None, tip="Clean water: her thirst, and the taste."),
            Verb("feed", "care", label="Feed the gut", when=lambda c: None if P._food_keys(c.player) else "You carry no food.",
                 tip="The best sound food you carry: better gel for every captive."),
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=ArgSpec.keys("help", "hold", "name", "breathe")),
            Verb("tap", "care", on="slot", label="Tap the trough", fx="tap", arg=ArgSpec.keys("hope", "wait")),
            Verb("lift", "release", on="slot", label="Lift the cup", when=lambda c: "The cup is away." if c.v["away"] else None),
            Verb("free", "release", on="slot", label="Open the cuffs", fx="free", when=lambda c: None if c.v["away"] else "Lift the cup first."),
            Verb("crop", "sabotage", label="Close the crop valve", hold=1.0, effect="(step)", when=lambda c: "It is shut already." if c.v["shut"] else None),
            Verb("valves", "sabotage", label="Turn the crop's valves", effect="stale:home", alarm=Alarm(found=0.05)),
            Verb("gel", "loot", label="Draw a portion of gel", effect="take:hollow_gel:1", when=lambda c: None if c.k.spare(c, "take:hollow_gel:1") else "No spare gel."),
            Verb("homegel", "loot", label="Draw a Gel of her town", effect="take:home_gel:1", tip="Proof to her family that she lives.",
                 when=lambda c: None if c.v["homegel"] and c.k.spare(c, "take:home_gel:1") else "It makes no home flavour."),
            Verb("salt", "loot", label="Take salt", effect="take:salt:1", when=lambda c: None if c.k.spare(c, "take:salt:1") else "No spare salt.")],
        seqs=[Seq("sour", "sabotage", on="device", label="Sour the homecoming", steps=[
                  Step("crop", done=lambda v: v["shut"]),
                  Step("valves", done=lambda v: v["sour"], ready=lambda v: v["shut"], why="Close the crop valve first.")]),
              Seq("out", "release", on="slot", label="Free her", steps=[
                  Step("lift", done=lambda v: v["away"]),
                  Step("free", done=lambda v: v["occ"] is None, ready=lambda v: v["away"], why="Lift the cup first.")])],
        locks=[Lock("sour", "order", label="The crop's valves", n=3, verb="valves", ok_text="The three valves sigh, one after another.",
                    bad_text="The crop gurgles.", tries=3, lock_s=30.0, found=0.05)],
        override="Loose the fold", states={"resting": ("The cup rests", 0)},
        toll={"nausea": "fn:nausea", "hush": "fn:hush"},
        vit=("hr", "stress", "energy", "con"),
        cos=[Cos("gut", "color", "Gut glow", "#a8e070"), Cos("coil", "range", "Swallowing you see", 1.0, lo=0.2, hi=1.0, step=0.1),
             Cos("crust", "check", "Salt crust on the ribs", True)],
        presets={"Hive": {"gut": "#a8e070"}, "Amber": {"gut": "#e0c070"}},
        logs={"batch": "A batch tasted: {notes}", "refused": "{name} refused the cup", "home": "It tastes of {town}",
              "fed": "Something fresh went down: {food}", "rests": "The cup lets her stomach settle"},
        exposure=("nausea", "hush"), procedure=("pr.run",))
