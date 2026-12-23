"""The Throatway Station (WP-D1.6): a dock on the tracheae that join the hive's decks.

A captive sits upright in an opaque ribbed car; the hatch slides shut, the tube swallows the car and brings it up in another
station.  Nothing is moved by the clock alone, everything has a cause in the hive:

  - she goes where the Cantor's ORDER for her says (hive["orders"]): the station nearest the ordered device on its deck.
    No order, no trip;
  - the car is launched only when a Keeper of the far deck is reserved for her (F3), the iris runs, the pressure carries it,
    the far cradle is bare and she is not sick;
  - nobody takes her on: 60 clock seconds after the car docked (or was closed on her) the lung in its wall lets the outside air
    in and the hatch opens by itself; she climbs out, dizzy.  Her order stands: a Keeper may still come for her;
  - the pressure fails (a starved Lung, a bled valve): every car in the tubes coasts to the nearest bare station and opens.

One record, dev["proc"]["trip"], belongs to the station she is AT or is COMING TO, and one method, _advance, moves it on
from its own time to now: a beat of a second and a beat of a day give the same trip.  A woman out of the world is never
launched or let out here (no record is read by a beat): her order becomes the background's own move.
"""
import math

from ..core import errors
from ..core.rng import clamp
from . import economy as ECO
from . import kindspec as KS
from . import logistics as LG
from . import panel as P
from . import panel_text as T
from . import route as ROUTE
from .dev_basic import from_spec
from .dev_cradle import f_, fear_of, fx, has_caste, shown, unseen
from .devices import HELD_BOUND, Kind, hive_hand, register, yaw_of
from .kspec.throatway import ROW
from .panel import Alarm, ArgSpec, Cos, Dial, Lock, Seq, Step, Verb
from .panel import Wd as W

try:
    from . import chores as CH              # (the castes' index and the far Keeper's promise: WP-23)
except ImportError:
    CH = None                               # (a tree without them: the station keeps both for itself)

GH = KS.GAME_HOUR
BOARD_S, SEAL_S, EQ_S = 8.0, 3.0, 5.0   # the hatch slides shut, the seals take, the air is let in (clock seconds)
WAIT_S = 60.0                           # the car opens by itself after this, whoever stands beside it (F3)
CLIMB_S = (8.0, 24.0)                   # how long she takes to gather herself in the open car
KEEPER_S = 30.0                         # an open car with a Keeper beside it: this much longer for him to take her on
WEDGE_K = 0.8                           # a foot in the hatch slows it by this share at a full flag
PN_RUN = 0.3                            # below this pressure nothing is carried
RIDE_NAUSEA = 0.5                       # sicker than this she is not sent
SWALLOW_N, DOCK_N, NAUSEA_CAP = 0.10, 0.12, ROW["med"]["body.nausea"]["cap"]
SPEED, COAST = 6.0, 3.0                 # metres a clock second, carried and coasting
TRIP = (5.0, 20.0)
TEND_S = 10.0                           # a failing woman closed in here goes to the recovery hall after this
KEEPER_R = 4.0                          # a Keeper this near is at the station
COUNT_K = 0.5                           # how much sooner she gathers herself when she kept count
PLATE_TRIPS = 40                        # trips a chitin plate of the iris lasts
ROUTE_P = 0.08                          # her chance to learn the way in one trip, at a full count
DRY_TRIPS = 8.0                         # trips on worn plates before the iris jams
UNSEEN = {c["job"]: c["unseen_h"] for c in ROW["chores"]}

NODES = {"surface_lock": ("The gate", 0, 0), "fold": ("The Fold", 0, 1), "hub_blood": ("Blood hub", 1, 1),
         "hub_works": ("Works hub", -1, 1), "spine_d2": ("Second landing", 0, 2), "recovery": ("Recovery", 1, 2),
         "sanguine": ("Sanguine", -1, 2), "spine_d3": ("Third landing", 0, 3), "coil": ("The Coil", 1, 3),
         "catacomb": ("Catacomb", -1, 3)}
UP = {"fold": "surface_lock", "hub_blood": "fold", "hub_works": "fold", "spine_d2": "fold", "recovery": "spine_d2",
      "sanguine": "spine_d2", "spine_d3": "spine_d2", "coil": "spine_d3", "catacomb": "spine_d3"}
TRUNK = ("surface_lock", "fold", "spine_d2", "spine_d3")
WHY = {"order": "Nobody has sent for her.", "here": "She is wanted on this deck: the hatch will open.",
       "keeper": "Nobody waits at the far end.", "pressure": "The pressure is too low to carry it.",
       "sick": "She is too sick to be sent.", "full": "The far cradle is taken.", "lock": "The iris is locked.",
       "halt": "The station stands still.", "far": "She is beyond your sight.", "none": "No station is near where she is wanted."}
PHASE = {"board": "The hatch is closing on her", "seal": "The seals are taking", "wait": "Closed, and waiting",
         "fly": "In the tube, on its way here", "docked": "Docked, and still closed", "eq": "Taking in the air of the hall",
         "open": "Open"}


def _d(a, b):
    return math.dist([f_(v) for v in a[:3]], [f_(v) for v in b[:3]])


def _first(H, nid):
    return P._txt(str(H.name_of(nid) or "someone").split()[0])


@register
@from_spec
class Throatway(Kind):
    kind = "throatway"

    # ------------------------------------------------------------------------------------------------- where, and the record
    def body_at(self, dev, slot, n=None):
        """On the car's low seat: 0.22 m behind the anchor's middle, towards the iris, facing the hall."""
        sc = dev.get("sc")
        c = sc[slot] if isinstance(sc, list) and 0 <= slot < len(sc) and isinstance(sc[slot], (list, tuple)) else None
        a = c if c is not None else dev["a"]
        f = int(c[3]) if c is not None and len(c) > 3 else int(dev.get("f", 0) or 0)
        yaw = yaw_of(f)
        return [a[0] + 0.5 + math.sin(yaw) * 0.22, a[1] + 0.42, a[2] + 0.5 + math.cos(yaw) * 0.22], yaw

    def st0(self, dev):
        return dict(ROW["st"], hat=1.0)               # (a bare cradle: the hatch stands open for the next)

    def trip(self, dev):
        t = (dev.get("proc") or {}).get("trip")
        return t if isinstance(t, dict) else None

    @staticmethod
    def _fresh(nid, t, ph="board"):
        """Her ride's record: ph the phase, t its own time, c how far the hatch has closed, t0 since when she waits here."""
        return {"id": nid, "ph": ph, "t": round(t, 3), "c": 0.0, "t0": round(t, 3), "t1": None, "from": None, "why": None,
                "coast": False}

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        dev.setdefault("proc", {})["trip"] = self._fresh(n.id, now)
        ah["evq"] = []
        dev["st"].update(dock=2, who=1, hat=1.0)      # (the hatch stands open over her: her first thought can be her foot)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        pr = dev.setdefault("proc", {})
        pr.pop("trip", None)
        if how != "transfer":
            pr.pop("meet", None)
            if n is not None and how != "death":
                pr["diz"] = nid                       # (dizzy on her feet: work starts it once her release is over)

    # ------------------------------------------------------------------------------------------------- the stations
    def stations(self, H, hive):
        """[(name, dev)] of the hive's stations: the layout's own names, else by their decks."""
        names = {s.get("dev"): s.get("name") for s in (hive.get("a") or {}).get("stations") or () if isinstance(s, dict)}
        out, used = [], set(names.values())
        for dev in H.devices.devices_of(hive, self.kind):
            nm = names.get(dev.get("id"))
            if nm not in NODES:
                dk = int(f_(dev.get("deck"), 1))
                nm = next((x for x in NODES if NODES[x][2] == dk and x not in used), None)
                used.add(nm)
            out.append((nm or "fold", dev))
        return out

    def name_at(self, H, hive, dev):
        return next((nm for nm, d in self.stations(H, hive) if d is dev), "fold")

    def _bare(self, hive, dev, now, nid=None):
        """Can a car come in here?  Its cradle bare, its iris free, no player's lock on it."""
        return ECO.running(dev) and not ECO.locked_out(hive, dev, now) and (dev["occ"][0] in (None, nid))

    def target(self, H, hive, dev, nid, now):
        """(the station her order wants, None) or (None, why).  A Keeper who put her in names it himself (send)."""
        to = (hive.get("devices") or {}).get((self.trip(dev) or {}).get("to"))
        if to is not None and to is not dev and to.get("kind") == self.kind:
            return to, None
        o = next((x for x in hive.get("orders") or () if isinstance(x, dict) and x.get("id") == nid), None)
        to = (hive.get("devices") or {}).get(o.get("to")) if o else None
        if to is None:
            return None, "order"
        dk = int(f_(to.get("deck"), 1))
        mine = [d for _, d in self.stations(H, hive) if int(f_(d.get("deck"), 1)) == dk]
        if not mine:
            return None, "none"
        best = min(mine, key=lambda d: (_d(d["a"], to["a"]), str(d["id"])))
        if best is dev or int(f_(dev.get("deck"), 1)) == dk:
            return None, "here"
        return best, None

    def send(self, H, hive, dev, slot, to, by=None):
        """The near Keeper's word when he has put her in: which station she is for.  True: she goes as soon as she can."""
        T_, d = self.trip(dev), (hive.get("devices") or {}).get(to)
        if T_ is None or T_["ph"] == "fly" or d is None or d is dev or d.get("kind") != self.kind:
            return False
        T_["to"] = to
        return True

    # ------------------------------------------------------------------------------------------------- the Keeper (F3)
    @staticmethod
    def _stands(H, u):
        """Where a unit is: his own place while he is in the world, his record's when he is not."""
        act = H.s.npcs.active.get(u)
        return act.pos if act is not None else (H.s.npcs.index.get(u) or {}).get("pos")

    def keeper_at(self, H, hive, dev):
        for u in H.units_of(hive, "keeper"):
            p = self._stands(H, u)
            if p and _d(p, dev.get("stand") or dev["a"]) <= KEEPER_R:
                return u
        return None

    def reserve(self, H, hive, dev, nid, now):
        """A Keeper of this station's deck kept for her: his id, or None.  The castes' own promise (chores.reserve_keeper:
        a free Keeper of the deck, renewed by every call); in a tree without it the nearest free one, written here."""
        dk = max(1, int(f_(dev.get("deck"), 1)))
        pr = dev.setdefault("proc", {})
        by = self._promise(H, hive, dev, pr, dk, nid, now) if CH is None else CH.reserve_keeper(H, hive, nid, dk, now)
        if by is not None:
            pr["meet"] = {"by": by, "nid": nid, "t": round(now, 1)}
        return by

    def _promise(self, H, hive, dev, pr, dk, nid, now):
        units = H.units_of(hive, "keeper")
        m = pr.get("meet")
        if isinstance(m, dict) and m.get("nid") == nid and m.get("by") in units:
            return m["by"]
        busy = {((d.get("proc") or {}).get("meet") or {}).get("by") for d in H.devices.devices_of(hive, self.kind) if d is not dev}
        busy |= {o.get("by") for o in hive.get("orders") or () if isinstance(o, dict)}
        near = []
        for u in units:
            p = self._stands(H, u)
            if u not in busy and p and max(1, ROUTE.deck_of(hive, p)) == dk:
                near.append((_d(p, dev["a"]), u))
        return min(near)[1] if near else None

    # ------------------------------------------------------------------------------------------------- her ride
    def wedge(self, ah):
        """Her foot in the hatch (will flag `wedge`; its one reader)."""
        return clamp(f_(ah.get("wedge"))) if ah else 0.0

    def _close(self, ah):
        """How much of its slide the hatch makes in a clock second: x (1 - 0.8 wedge)."""
        return (1.0 - WEDGE_K * self.wedge(ah)) / BOARD_S

    @staticmethod
    def _event(n, word):
        ah = n.d.get("ahold") if n is not None else None
        if isinstance(ah, dict):
            q = ah.setdefault("evq", [])
            if word not in q:
                q.append(word)

    def _advance(self, H, hive, dev, dtc, now):
        """Her ride from its own time to now, phase by phase, each ending at its exact moment."""
        pr = dev.setdefault("proc", {})
        nid = dev["occ"][0]
        if not nid:
            pr.pop("trip", None)
            return
        T_ = self.trip(dev)
        if T_ is None or T_.get("id") != nid:
            T_ = pr["trip"] = self._fresh(nid, now - dtc)
        n = H.s.npcs.active.get(nid)
        ah = n.d.get("ahold") if n is not None else None
        low = ECO.level(hive, "pneuma") < PN_RUN
        T_["t"] = min(f_(T_["t"], now), now)
        for _ in range(32):
            t, ph = T_["t"], T_["ph"]
            if t >= now - 1e-9 and ph not in ("wait", "fly"):
                break
            end, nxt = None, None
            if ph == "board":
                rate = self._close(ah)
                end, nxt = t + (1.0 - T_["c"]) / rate, "seal"
                if end > now:
                    T_["c"] = round(T_["c"] + rate * (now - t), 6)
            elif ph == "seal":
                T_["s"] = T_.get("s") or t
                end, nxt = T_["s"] + SEAL_S, "wait"
            elif ph == "wait":
                why = self._launch(H, hive, dev, n, T_, t, low)
                if why is None:
                    return                              # (she is on her way: the record went with her)
                T_["why"] = why
                wait = BOARD_S + SEAL_S if why == "here" else WAIT_S
                end, nxt = min(T_["t0"] + wait, max(t, self._shut_till(ah))), "eq"
            elif ph == "fly":
                if T_.get("turn") and n is not None and self._turn(H, hive, dev, n, T_, t):
                    return
                if low and n is not None and not T_["coast"] and self._coast(H, hive, dev, n, T_, t):
                    return
                end, nxt = f_(T_["t1"], t), "docked"
            elif ph == "docked":
                T_["why"] = None
                end, nxt = (t if low or T_["coast"] or T_.get("turned") is not None else
                            min(T_["t0"] + WAIT_S, max(t, self._shut_till(ah)))), "eq"
            elif ph == "eq":
                T_["e"] = T_.get("e") or t
                end, nxt = T_["e"] + EQ_S, "open"
            else:                                       # open: she gathers herself, and climbs out on her own
                if n is None:
                    T_["t"] = round(now, 3)
                    break
                T_["o"] = T_.get("o") or t
                stay = clamp(8.0 + 20.0 * f_(n.body.nausea) + 6.0 * fear_of(n), *CLIMB_S)
                stay *= 1.0 - COUNT_K * self.counted(T_)             # (she knows how long it was, and which way is up)
                by = T_.get("turned")
                if by is None and self.keeper_at(H, hive, dev):
                    stay += KEEPER_S
                if now < min(T_["o"] + stay, self._last(ah) - 1.0):
                    T_["t"] = round(now, 3)
                    break
                H.devices.log(dev, "climbs", name=_first(H, nid))
                if by is None:                          # (the hive's own doing, as at a session's bound: her order is left as
                    H.devices.release(n, "bound")       #  it is, and a failing woman gets a Keeper sent)
                else:                                   # (the hand that turned her car aside: this is where it frees her - G-17)
                    H.devices.release(n, "freed" if by == H.s.player.id else "rescued", by, spot=dev.get("stand"))
                    H.on_freed(hive, nid, by, dev)
                return
            if end > now + 1e-9:
                T_["t"] = round(now, 3)
                break
            self._pass(H, hive, dev, n, T_, nxt, max(t, end))

    @staticmethod
    def _last(ah):
        """The moment the framework's bound would set her down out of whatever car she sits in (devices.HELD_BOUND)."""
        end = (ah or {}).get("end_t")
        return f_(end) + HELD_BOUND if end is not None else math.inf

    def _shut_till(self, ah):
        """The latest a car may stay shut on her: the air and her climbing out come before that bound, never after it."""
        return self._last(ah) - EQ_S - CLIMB_S[1] - 1.0

    def _pass(self, H, hive, dev, n, T_, ph, t):
        """Into the phase ph at the moment t."""
        was, T_["ph"], T_["t"] = T_["ph"], ph, round(t, 3)
        if ph == "seal":
            T_["c"] = 1.0
            self._event(n, "hatch")
        elif ph == "docked":
            T_["t0"] = round(t, 3)
            self._event(n, "dock")
        elif ph == "open":
            self._event(n, "open" if not T_["coast"] else "coast")
        elif ph == "eq" and was == "docked" and T_["coast"]:
            H.devices.log(dev, "coasted", 1, name=_first(H, T_["id"]))

    def _launch(self, H, hive, dev, n, T_, t, low):
        """The tube takes her - or the one reason why not (panel, map and bubble all show it)."""
        nid = T_["id"]
        if n is None:
            return "far"
        dst, why = self.target(H, hive, dev, nid, t)
        if dst is None:
            return why
        if not ECO.running(dev):
            return "halt"
        if ECO.locked_out(hive, dev, t):
            return "lock"
        if low:
            return "pressure"
        if f_(n.body.nausea) > RIDE_NAUSEA:
            return "sick"
        if not self._bare(hive, dst, t):
            return "full"
        sm = H.s.npcs.index.get(nid) or {}
        if sm.get("failing") and t < T_["t0"] + TEND_S:
            return "keeper"
        if not self.reserve(H, hive, dst, nid, t):
            return "keeper"
        a, b = self.name_at(H, hive, dev), self.name_at(H, hive, dst)
        dur = round(clamp(_d(dev["a"], dst["a"]) / SPEED + 4.0, *TRIP), 2)
        if not self._carry(H, dev, dst, n, T_, t, dur, dev["id"]):
            return "full"
        ECO.draw_line(hive, "pneuma", ROW["eats"]["pneuma"])
        ECO.draw_line(hive, "sap", ROW["eats"]["sap"])
        want = 1.0 / PLATE_TRIPS
        pr = dev["proc"]
        if ECO.draw(hive, "plates", want) < want - 1e-9:
            pr["dry"] = round(f_(pr.get("dry")) + 1.0 / DRY_TRIPS, 4)     # (no plate to mend it: the iris wears)
            if pr["dry"] >= 1.0:
                pr["dry"], dev["jam"] = 0.0, True
                H.devices.log(dev, "jammed", 2)
        else:
            pr["dry"] = 0.0
        H.devices.log(dev, "trip", **{"from": NODES[a][0], "to": NODES[b][0]})
        self._event(n, "swallow")
        self._show(H, hive, dst, t)
        return None

    def _carry(self, H, dev, dst, n, T_, t, dur, frm, cid=None, coast=False):
        """Her car on its way to dst: her hold goes with it (her session's end kept), the players see it ride."""
        ah = n.d.get("ahold") or {}
        q = list(ah.get("evq") or ())
        rec = dict(T_)
        if H.devices.transfer(n, dst["id"], 0, ah.get("by"), end_t=ah.get("end_t")) is not None:
            return False
        rec.update({"ph": "fly", "t": round(t, 3), "t1": round(t + dur, 3), "t0": round(t, 3), "dep": round(t, 3), "from": dev["id"],
                    "why": None, "coast": coast, "to": None, "cid": cid or "cap:%s:%d" % (n.id, int(t * 10)), "s": None, "e": None, "o": None})
        dst.setdefault("proc", {})["trip"] = rec
        n.d["ahold"]["evq"] = q
        self._fx(H, rec, frm, dst, dur, dev)
        return True

    def _fx(self, H, rec, frm, dst, dur, at):
        p = (at or dst)["a"]
        fx(H, {"t": "fx", "kind": "hollow_capsule", "id": rec["cid"], "from": frm, "to": dst["id"], "dur": round(dur, 2),
               "cargo": "captive", "nid": rec["id"]}, [p[0] + 0.5, p[1] + 1.0, p[2] + 0.5])

    def _where(self, H, hive, dev, T_, t):
        """About where in the tubes her car is."""
        a = (hive.get("devices") or {}).get(T_.get("from")) or dev
        k = self.done(T_, t)
        return [a["a"][i] + (dev["a"][i] - a["a"][i]) * k for i in range(3)]

    @staticmethod
    def done(T_, t):
        a, b = f_(T_.get("dep"), t), f_(T_.get("t1"), t)
        return clamp((t - a) / (b - a)) if b > a else 1.0

    def _coast(self, H, hive, dev, n, T_, t):
        """The breath goes out of the tube: the car rolls to the nearest bare station.  True: that is another one than
        the one it was bound for (the record is there now)."""
        here = self._where(H, hive, dev, T_, t)
        near = [d for _, d in self.stations(H, hive) if d is dev or self._bare(hive, d, t)]
        best = min(near, key=lambda d: (_d(d["a"], here), str(d["id"])))
        dur = round(clamp(_d(best["a"], here) / COAST, 4.0, 12.0), 2)
        H.devices.log(dev, "coast", 1)
        if best is not dev and self._carry(H, dev, best, n, T_, t, dur, None, cid=T_["cid"], coast=True):
            return True
        T_["coast"] = True
        T_["t1"] = round(t + dur, 3)
        self._fx(H, T_, None, dev, dur, None)
        return False

    def _turn(self, H, hive, dev, n, T_, t):
        """A player's hand turned her car aside (do_reroute): from where it is it rides to that station, with her in it.
        True: that is another one than the one it was bound for (the record is there now).  Its cradle taken meanwhile, she
        comes in where she was bound for - and is let out there all the same."""
        dst = (hive.get("devices") or {}).get(T_.pop("turn"))
        if dst is None or dst is dev or not self._bare(hive, dst, t):
            return False
        dur = round(clamp(_d(dst["a"], self._where(H, hive, dev, T_, t)) / SPEED + 2.0, 4.0, 12.0), 2)
        if not self._carry(H, dev, dst, n, T_, t, dur, None, cid=T_["cid"]):
            return False
        dev.setdefault("proc", {}).pop("meet", None)          # (the Keeper promised to her there waits for nobody)
        self._show(H, hive, dst, t)
        H.devices.touch(dst, now=True)
        return True

    # ------------------------------------------------------------------------------------------------- the hooks of the clock
    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        """What the ride did since her last second, felt: the jolts, and - for as long as she keeps count - her own reckoning
        of it, in the car's record: the seconds she has counted (`n`) of those she sat there (`m`)."""
        T_ = self.trip(dev)
        if T_ is not None and T_.get("id") == n.id and T_["ph"] != "open":
            T_["m"] = round(f_(T_.get("m")) + dtc, 3)
            T_["n"] = round(f_(T_.get("n")) + dtc * clamp(f_(ah.get("count"))), 3)
        ev = list(ah.get("evq") or ())
        if not ev:
            return []
        ah["evq"] = []
        soft = f_(P.dial(dev, "soft"), 1.0)
        jolt = SWALLOW_N * ("swallow" in ev) + DOCK_N * soft * ("dock" in ev)
        b = n.body
        if jolt > 0 and b.nausea < NAUSEA_CAP:
            b.nausea = min(NAUSEA_CAP, b.nausea + jolt)
        if "dock" in ev:
            count = self.counted(T_)
            if count > 0 and H.s.npcs.rng.random() < ROUTE_P * count:
                try:
                    from . import social as SOC
                    SOC.learn(H, hive, n.id, "route", at=dev["a"], deck=int(f_(dev.get("deck"), 1)), s=0.6, now=now)
                except Exception:
                    errors.report("a Hollow device: the way she counted", who=n.id)
        return ev

    @staticmethod
    def counted(T_):
        """How much of her time in the car she kept count of, 0-1."""
        m = f_((T_ or {}).get("m"))
        return clamp(f_(T_.get("n")) / m) if m > 0 else 0.0

    def work(self, H, hive, dev, dtc, now):
        pr = dev.setdefault("proc", {})
        self._advance(H, hive, dev, dtc, now)
        self._dizzy(H, pr)
        self._alone(H, hive, dev, pr, dtc, now)
        self._show(H, hive, dev, now)
        return shown(dev, ROW["st"])

    def _dizzy(self, H, pr):
        """Out of the car and on her feet: a hand to her head, a few unsteady steps (the world's own `disoriented`)."""
        nid = pr.pop("diz", None)
        n = H.s.npcs.active.get(nid) if nid else None
        br = (getattr(H.s.npcs, "brains", None) or {}).get(nid)
        if n is None or br is None or n.d.get("ahold") or not n.alive:
            return
        try:
            from ..ai import actions as A
            from . import hooks as HK
            act = A.Disoriented(dur=4.0 + 12.0 * clamp(f_(n.body.nausea)))
            if HK.switch_ok(n, act):
                br.switch(act, H.s.npcs)
        except Exception:
            errors.report("a Hollow device: her first steps out of the capsule", who=nid)

    def _alone(self, H, hive, dev, pr, dtc, now):
        """What makes each chore come due (proc.due_<job>, the rows' own rules) - and, in a tree without the castes' index
        (chores.beat has the unseen hand), the hand nobody sees, its unseen_h later."""
        T_ = self.trip(dev)
        low = ECO.level(hive, "pneuma") < PN_RUN
        due = {"meet": bool(T_ and T_["ph"] == "docked"), "free_capsule": bool(T_ and T_["ph"] == "wait" and low),
               "unjam": bool(dev.get("jam")), "goods": bool(self._goods(H, hive, dev, now)[0] and low),
               "restart": dev.get("on", True) is False and not dev.get("broken")}
        since = pr.setdefault("since", {})
        for job, on in due.items():
            pr["due_" + job] = 1 if on else 0
            if not on:
                since.pop(job, None)
                continue
            t0 = since.setdefault(job, round(now - dtc, 3))
            who = next(c["caste"][0] for c in ROW["chores"] if c["job"] == job)
            if now - t0 >= UNSEEN[job] * GH and (dev["occ"][0] is None or dev["occ"][0] in H.s.npcs.active or job in ("unjam", "restart")) \
                    and CH is None and unseen(H, dev) and has_caste(H, hive, who):
                since.pop(job, None)
                got = getattr(self, job)(H, hive, dev, "hive")
                if job == "goods" and isinstance(got, dict):
                    LG.arrive(hive, got, "haul")

    def _goods(self, H, hive, dev, now):
        """(crates wait here, a goods car rides from or to here): the deck's gullet at its landing, the Fold's arrivals."""
        try:
            nm = self.name_at(H, hive, dev)
            lg = LG._st(hive) if ECO.is_v2(hive) else None
            if lg is None or nm not in TRUNK[1:]:
                return False, False
            d = int(NODES[nm][2])
            if d == 1:
                return False, any(-2.0 <= f_(c.get("eta")) - now <= 2.0 for c in lg["fly"])
            return not LG._empty(lg["gullet"][d - 1]), any(c.get("d") == d for c in lg["fly"])
        except Exception:
            errors.report("a Hollow device: the crates at a station", who=dev.get("id"))
            return False, False

    def _show(self, H, hive, dev, now):
        """What the tile publishes: all of it read off the true state."""
        st, T_ = dev["st"], self.trip(dev)
        pr = dev.setdefault("proc", {})
        pn = ECO.level(hive, "pneuma")
        ph = T_["ph"] if T_ else None
        crates = not T_ and self._goods(H, hive, dev, now)[0]
        st["who"] = 1 if T_ else 2 if crates else 0           # (1 with dock 0: she is on her way here)
        st["dock"] = (0 if ph == "fly" else 2 if ph in ("open", "board") else 1) if T_ else 2 if crates else 0
        st["hat"] = round(1.0 - T_["c"], 1) if ph == "board" else 1.0 if ph in (None, "open") else 0.0
        st["jam"] = 1 if dev.get("jam") else 0
        st["ir"] = 1.0 if ph == "fly" and f_(T_["t1"]) - now < 3.0 else 0.5 if dev.get("jam") else 0.75 if ph == "eq" else 0.25
        n = H.s.npcs.active.get(dev["occ"][0]) if T_ else None
        if n is not None and isinstance(n.d.get("ahold"), dict):
            n.d["ahold"]["ride"] = ph                 # (what her body tells her: body_text)
        st["pn"] = round(pn, 1)
        st["lock"] = 1 if ECO.locked_out(hive, dev, now) else 0
        if T_ is None and now - f_((pr.get("meet") or {}).get("t"), now) > 90.0:
            pr.pop("meet", None)                      # (a promise nobody rode on lapses)
        st["bleed"] = 1 if now - f_(pr.get("bled"), -1e9) < GH else 0

    def eco_units(self, hive, dev, res, occ):
        """The row's `eats` is a TRIP's price, taken at the launch: nothing by the hour."""
        return 0.0

    def emergency(self, H, hive, dev, slot):
        """The override: a car on its way is drawn in at once, a closed one opens; then she is let out."""
        T_ = self.trip(dev)
        if T_ is None:
            return
        if T_["ph"] == "fly":
            self._fx(H, T_, None, dev, 4.0, None)
        T_["ph"] = "open"

    # ------------------------------------------------------------------------------------------------- the hive's hand
    # (each answers True when the visit is over: the work done, or nothing left to do at a chore that had closed meanwhile)
    @staticmethod
    def _mine(H, hive, by):
        return by == "hive" or hive_hand(H, hive, by)

    def _air_in(self, dev, job, phases):
        T_ = self.trip(dev)
        if T_ is not None and T_["ph"] in phases:
            T_.update({"ph": "eq", "e": None})
        dev.setdefault("proc", {})["due_" + job] = 0
        return True

    def meet(self, H, hive, dev, by=None, **kw):
        """The Keeper at the station lets the air in; her order takes her from the open car."""
        return self._mine(H, hive, by) and self._air_in(dev, "meet", ("docked",))

    def free_capsule(self, H, hive, dev, by=None, **kw):
        """A Wright opens a car the tubes have no breath to carry."""
        return self._mine(H, hive, by) and self._air_in(dev, "free_capsule", ("seal", "wait", "docked"))

    def unjam(self, H, hive, dev, by=None, **kw):
        if not self._mine(H, hive, by) or dev.get("broken"):
            return False
        if dev.get("jam"):
            ECO.resume(dev, by, hive=hive)
        dev.setdefault("proc", {}).update(dry=0.0, due_unjam=0)
        H.devices.touch(dev, now=True)
        return True

    def restart(self, H, hive, dev, by=None, push=True, **kw):
        if not self._mine(H, hive, by) or dev.get("broken"):
            return False
        if not ECO.running(dev):
            ECO.resume(dev, by, hive=hive)
        dev.setdefault("proc", {})["due_restart"] = 0
        if push:
            H.devices.touch(dev, now=True)
        return True

    def goods(self, H, hive, dev, by=None, **kw):
        """The tubes are too weak for crates: a Drone's armful, for the stairs (the hands carry it: nothing is stored here)."""
        if not self._mine(H, hive, by):
            return False
        g = LG.haul(hive, int(f_(dev.get("deck"), 2)))
        if not g:
            dev.setdefault("proc", {})["due_goods"] = 0
        return g or True

    # ------------------------------------------------------------------------------------------------- the panel's values
    def lamp(self, H, hive, dev):
        T_ = self.trip(dev)
        return None if T_ is None or not ECO.running(dev) else {"fly": "coming", "open": "opened", "eq": "airing"}.get(T_["ph"], "closed")

    def _tokens(self, H, hive, now):
        """The cars in the tubes on the switchboard's own lines: [{id, e, t, tone, label}]."""
        out = []
        names = {d["id"]: nm for nm, d in self.stations(H, hive)}

        def add(cid, a, b, k, tone, label):
            up_a, up_b = [a], [b]
            for u in (up_a, up_b):
                while u[-1] in UP:
                    u.append(UP[u[-1]])
            top = next(x for x in up_a if x in up_b)
            legs = [(x, True) for x in up_a[:up_a.index(top)]] + [(x, False) for x in reversed(up_b[:up_b.index(top)])]
            if legs:
                s = clamp(k) * len(legs)
                i = min(len(legs) - 1, int(s))
                e, rising = legs[i]
                out.append({"id": cid, "e": e, "t": round(s - i if rising else 1.0 - (s - i), 3), "tone": tone, "label": label})
        for nm, d in self.stations(H, hive):
            T_ = self.trip(d)
            if T_ and T_["ph"] == "fly":
                add(str(T_.get("cid")), names.get(T_.get("from"), nm), nm, self.done(T_, now), 1, _first(H, T_["id"]))
        if ECO.is_v2(hive):
            for c in (LG._st(hive)["fly"] or ())[:4]:
                d = int(f_(c.get("d"), 2))
                add("g%s" % c.get("id"), TRUNK[min(3, d)], "fold", 1.0 - (f_(c.get("eta")) - now) / max(1.0, LG.TRIP_S[d - 1]), 0,
                    "%d crates" % int(f_(c.get("crates"), 1)))
        return out

    def riding(self, H, hive):
        return [(d, self.trip(d)) for _, d in self.stations(H, hive) if (self.trip(d) or {}).get("ph") == "fly"]

    def vals(self, H, hive, dev, slot, n, sm):
        now, st, T_ = H.now(), dev.get("st") or {}, self.trip(dev)
        ph = T_["ph"] if T_ else None
        crates = self._goods(H, hive, dev, now)[0] and T_ is None
        eq = 1.0 if ph == "open" else clamp((T_["t"] - f_(T_.get("e"), T_["t"])) / EQ_S) if ph == "eq" else 0.0
        left = 0.0
        if ph in ("wait", "docked"):
            left = max(0.0, T_["t0"] + WAIT_S - now)
        elif ph == "fly":
            left = max(0.0, f_(T_.get("t1"), now) - now)
        meet = ((dev.get("proc") or {}).get("meet") or {}).get("by")
        rides = self.riding(H, hive)
        away = []
        for nm, d in self.stations(H, hive):
            t = self.trip(d)
            away.append({"at": NODES[nm][0], "is": PHASE[t["ph"]] if t else "locked" if ECO.locked_out(hive, d, now) else
                         "jammed" if d.get("jam") else "still" if not ECO.running(d) else "bare"})
        o = next((x for x in hive.get("orders") or () if T_ and isinstance(x, dict) and x.get("id") == T_["id"]), None)
        to = (hive.get("devices") or {}).get(o.get("to")) if o else None
        sick = f_(n.body.nausea) if n is not None else 0.0
        return {
            "ph": ph or "none", "eq": eq, "word": (PHASE[ph] if ph else "Crates stand in it" if crates else "Bare, and breathing"),
            "why": "Her boot is in the hatch." if ph == "board" and n is not None and self.wedge(n.d.get("ahold")) > 0.3 else
                   "It was turned aside: it opens when it is in." if T_ and T_.get("turned") is not None and ph in ("fly", "docked", "eq") else
                   WHY.get(T_.get("why"), "") if T_ and T_.get("why") and ph == "wait" else
                   "The breath went out of the tube: it stopped where it could." if T_ and T_.get("coast") else "Nothing holds it.",
            "left": "%d s" % round(left) if left > 0 else "none", "hatch": 1.0 if ph == "open" else 1.0 - T_["c"] if ph == "board" else 0.0,
            "for": P._txt(str(to.get("label") or KS.SPECS.get(to.get("kind"), {}).get("name") or to.get("kind"))) if to else "nowhere yet",
            "meet": _first(H, meet) if meet else "nobody", "sick": round(sick, 2),
            "map": {"tok": self._tokens(H, hive, now), "e": {}}, "rides": [str(t.get("cid")) for _, t in rides],
            "list": away, "lock": bool(st.get("lock")), "low": ECO.level(hive, "pneuma") <= PN_RUN, "pn": round(ECO.level(hive, "pneuma"), 3),
            "crates": crates, "dry": round(f_((dev.get("proc") or {}).get("dry")), 2),
            "tray": [{"i": 0, "k": "crate", "label": "A crate for the vaults", "n": 1}] if crates else [],
            "bare": self._bare(hive, dev, now)}

    # ------------------------------------------------------------------------------------------------- the player's hand
    def do_equalise(self, H, hive, dev, slot, arg, by, conn):
        T_ = self.trip(dev)
        if T_ is None:
            return False
        if T_["ph"] == "fly":
            return "It is still in the tube."
        if T_["ph"] in ("eq", "open"):
            return "The air is in already."
        T_.update({"ph": "eq", "e": None, "t": round(H.now(), 3)})
        H.devices.log(dev, "aired", name=_first(H, T_["id"]))

    def do_air(self, H, hive, dev, slot, arg, by, conn):
        n = H.s.npcs.active.get(dev["occ"][slot])
        if n is None:
            return WHY["far"]
        n.body.nausea = max(0.0, f_(n.body.nausea) - 0.12)
        self._event(n, "air")

    def do_reroute(self, H, hive, dev, slot, arg, by, conn):
        """A car in the tubes turned aside: it comes in here (or at the gate), lets the air in and opens, and she climbs out
        free.  Her order is gone at once - whoever sent for her has lost her; the release and its alarm come when she
        is on her feet (G-17), not when the lever is pulled."""
        try:
            cid, way = arg
        except (TypeError, ValueError):
            return False
        src, T_ = next(((d, t) for d, t in self.riding(H, hive) if str(t.get("cid")) == cid), (None, None))
        if src is None:
            return "That car has come in."
        dst = dev if way == "here" else next((d for nm, d in self.stations(H, hive) if nm == "surface_lock"), None)
        now = H.now()
        if dst is None or (dst is not src and not self._bare(hive, dst, now)):
            return "There is no bare cradle for it."
        nid = T_["id"]
        if nid not in H.s.npcs.active:
            return WHY["far"]
        T_["turned"], T_["turn"] = by, dst["id"]              # (the tube turns her at its own next beat: _turn)
        hive["orders"] = [o for o in hive.get("orders") or () if not (isinstance(o, dict) and o.get("id") == nid)]
        H.devices.log(dst, "turned", name=_first(H, nid))

    def do_vent(self, H, hive, dev, slot, arg, by, conn):
        dev.setdefault("proc", {})["bled"] = round(H.now(), 1)
        H.devices.log(dev, "bled", 1)

    def do_wheels(self, H, hive, dev, slot, arg, by, conn):
        return P.Done("The three wheels bite: the iris will send nothing for two hours.")

    def do_goods(self, H, hive, dev, slot, arg, by, conn):
        """A crate off the ledge: what the vaults were waiting for.  What cannot be carried stays."""
        if dev["occ"][0]:
            return "Somebody sits in it."
        deck = int(f_(dev.get("deck"), 2))
        g = LG.haul(hive, deck)
        if not g:
            return "No crates stand here."
        items = [dict(x) for x in g.get("q") or ()]
        rest = {"n": {}, "q": []}
        for res, u in (g.get("n") or {}).items():
            k, unit = LG.ITEM_OF.get(res, (None, 1.0))
            c = int(f_(u) / unit + 1e-9) if k else 0
            if c > 0:
                items.append({"k": k, "n": c})
            if f_(u) - c * unit > 1e-9:
                rest["n"][res] = f_(u) - c * unit
        LG.gullet_put(hive, deck, rest)
        if not items:
            return "Nothing in it you could carry."
        dev.setdefault("proc", {})["items"] = items

    # ================================================================================================= the table
    controls = P.Controls(
        head=[W.gauge("pneuma", "Pressure", src="line.pneuma", lo=0, hi=1, dec=2, marks=[(PN_RUN, "nothing is carried", 2)],
                      bands=[(0.0, PN_RUN, 2)], tip="The breath of the hive's lungs. Below the mark every car in the tubes "
                                                    "rolls to the nearest station and opens.")],
        tabs={
            "held": [
                W.section("capsule", "The car", [
                    W.readout("car", "What it is doing", rows=[("word", "Now", "fn:word"), ("why", "What holds it", "fn:why"),
                                                               ("left", "Time left of it", "fn:left"), ("for", "Sent for by", "fn:for"),
                                                               ("meet", "Waiting for her here", "fn:meet")], scope="slot"),
                    W.meter("hatch", "Hatch", src="fn:hatch", lo=0, hi=1, tip="It slows on a foot in the way."),
                    W.meter("air", "Fresh air let in", src="fn:eq", lo=0, hi=1),
                    W.meter("sick", "How sick the ride made her", src="fn:sick", lo=0, hi=1,
                            marks=[(RIDE_NAUSEA, "she is not sent", 1)])]),
                W.seq("out"), W.phrases("speak"), W.phrases("tap")],
            "machine": [
                W.map("map", "Switchboard", decks=[0, 1, 2, 3],
                      nodes=[{"id": k, "label": v[0], "x": v[1], "y": v[2]} for k, v in NODES.items()],
                      edges=[{"id": a, "a": a, "b": b} for a, b in UP.items()], src="fn:map",
                      tip="Amber: somebody rides. Green: crates."),
                W.list("stations", "The stations", cols=[("at", "Station"), ("is", "Its cradle")], src="fn:list"),
                W.meter("dry", "Wear of the iris", src="fn:dry", lo=0, hi=1, marks=[(1.0, "it jams", 2)],
                        tip="Each trip wears it. A chitin plate from the vaults mends it, when there is one."),
                W.dial("soft"), W.tray("goods", "On the ledge", src="fn:tray")],
            "tamper": [W.lock("wheels")]},
        dials=[Dial("soft", "Soften the docking", unit="x", hive=1.0, lim=0.4, step=0.05, dir=-1,
                    tip="How hard the cradle stops the car. A Wright's service puts it back.")],
        verbs=[
            Verb("air", "care", on="slot", label="Let her breathe the hall's air", cd=10.0,
                 when=lambda c: WHY["far"] if c.n is None else "It is still in the tube." if c.v["ph"] == "fly"
                 else None if c.v["sick"] > 0.02 else "She is not sick."),
            Verb("speak", "care", on="slot", label="Speak through the hull", fx="phrase", arg=ArgSpec.keys("help", "hold", "name")),
            Verb("tap", "care", on="slot", label="Tap on the hull", fx="tap", arg=ArgSpec.keys("hope", "wait")),
            Verb("equalise", "release", on="slot", label="Let the air in",
                 when=lambda c: "It is still in the tube." if c.v["ph"] == "fly" else
                 "The air is in already." if c.v["ph"] in ("eq", "open") else None),
            Verb("free", "release", on="slot", label=ROW["free_label"], fx="free",
                 when=lambda c: None if c.v["ph"] == "open" else "Let the air in first."),
            Verb("reroute", "release", label="Turn a car aside", hold=1.0, tab="machine", alarm=Alarm(noise=("clang", 0.5)),
                 arg=ArgSpec.pair(lambda c: list(c.v["rides"]), lambda c: ["here", "lock"]),
                 when=lambda c: None if c.v["rides"] else "Nobody rides."),
            Verb("vent", "sabotage", label="Vent the line", hold=2.0, tab="tamper", effect="line_zero:pneuma:0",
                 alarm=Alarm(now=0.10, found=0.05, noise=("hiss", 0.8)),
                 when=lambda c: "There is no pressure to let out." if c.v["low"] else None,
                 tip="All the breath goes out of the tubes. Every car in them stops at the nearest station and opens."),
            Verb("wheels", "sabotage", label="Set the three wheels", effect="lockout:2",
                 when=lambda c: "They have bitten already." if c.v["lock"] else None),
            Verb("goods", "loot", label="Take a crate", effect="take:hoard", tab="machine", alarm=Alarm(found=0.05),
                 when=lambda c: None if c.v["crates"] else "No crates stand here.")],
        seqs=[Seq("out", "release", on="slot", label="Let her out", steps=[
            Step("equalise", done=lambda v: v["ph"] in ("eq", "open"), ready=lambda v: v["ph"] != "fly", why="It is still in the tube."),
            Step(None, done=lambda v: v["ph"] == "open", run=lambda v: v["ph"] == "eq", prog=lambda v: v["eq"], label="The car breathes in"),
            Step("free", done=lambda v: v["occ"] is None, ready=lambda v: v["ph"] == "open", why="Let the air in first.")])],
        locks=[Lock("wheels", "order", label="Three valve wheels", n=3, verb="wheels", ok_text="The wheels bite, one after another.",
                    bad_text="The last wheel spins free.")],
        override="Tear the hatch open", overload=True, hive_verbs=("unjam", "restart"),
        states={"coming": ("A car is coming", 1), "opened": ("Open", 0), "airing": ("Taking in air", 1), "closed": ("Closed", 1)},
        cos=[Cos("glow", "color", "Glow along the tube", "#ffd890")],
        presets={"Hive": {"glow": "#ffd890"}, "Bile": {"glow": "#d0f080"}},
        logs={"trip": "A capsule: {from} to {to}", "coast": "Pressure low: capsules coast", "coasted": "{name}'s car stopped here for want of breath",
              "climbs": "{name} climbed out alone", "jammed": "The iris jammed on its worn plates", "aired": "The hall's air let in to {name}",
              "turned": "{name}'s car turned aside", "bled": "The valve screamed and went quiet"},
        exposure=())

    # ------------------------------------------------------------------------------------------------- the hooks of her mind
    def scores(self, c, d, cm, now):
        """What a shut car asks of her that her drives alone would not order: a foot in the hatch is only worth it while the
        hatch still moves; counting is for a cool head."""
        fear = c["F"]
        st = c.get("st") or {}
        dock, who = f_(st.get("dock")), f_(st.get("who"))
        closing = dock == 2 or not (dock or who)      # (a tile that knows nobody yet: she has only just been put in)
        riding = dock == 0 and not closing
        return {"curl": 0.45 + 0.25 * fear + 0.2 * c["disciplined"],
                "count": 0.35 + 0.25 * riding + 0.45 * c["disciplined"] + 0.35 * c["intellectual"] - 0.5 * fear,
                "wedge": (0.7 * d["resist"] + 0.3 * c["will"] + 0.2 * c["Ag"] - 0.05) if closing else -1.0}

    def body_text(self, n, now):
        ph = (n.d.get("ahold") or {}).get("ride")
        sick = f_(n.body.nausea)
        s = {"board": "The hatch is still sliding; there is a hand's breadth of light left.",
             "fly": "You are moving, fast, in the dark; your back is pressed to the wall.",
             "docked": "It has stopped. The hatch is still shut.",
             "eq": "Cold air is coming in at the seam.", "open": "The hatch is open beside you."}.get(ph, "It is dark and close, and it is not moving.")
        return s + (" Your stomach has not stopped moving." if sick > 0.15 else "")
