"""The Reckoning Lattice (gen 2, deck 2, Cognition Vault): six women's guesses, summed (economy_minds.md R1-R8, 5.7, 5.11, 7.2).

DRAFT of the first builder: PARSES, NEVER RUN.  Written from the code of f43b66c.  Missing: the panel (controls), scores/body_text,
the false sum's way back (`flew`), exposure's unit test, the `mx`/2 % check of made().  Open points are marked (?)."""
import math

from ..core import errors
from . import background as BG
from . import cantor as CANTOR
from . import economy as ECO
from . import kindspec as KS
from .dev_basic import from_spec
from .dev_cradle import f_, has_caste, med_of, shown, unseen
from .devices import DIRS, Kind, hive_hand, register
from .kspec.lattice import ROW

GH = ECO.GAME_HOUR
RING_R = 3.1            # m: the thrones' circle (deck2.crown's cells lie 2.9..3.54 m from the ring's centre)
SEAT_Y = 0.0625 + 0.62  # the throne's seat over the anchor cell's floor (SEATS.throne)
HEAD, ENERGY = ROW["med"]["body.head_pain"], ROW["med"]["body.energy"]
SUM_H = 1.0             # game hours of full consensus a sum takes
FALSE_AT = 1.5          # the ring's sum of collude from which a finished sum is false (economy_minds.md 7.2)
RECKON_FADE = 0.2       # study.reckon a game day (nothing else in the tree fades it)
BG_COLLUDE = ROW["mind"]["bg"]["collude"]
REST_H = 1.0            # `pause`
UNSEEN_H = {c["job"]: c["unseen_h"] for c in ROW["chores"]}


def ring_centre(dev):
    fp = dev.get("fp")
    if not (isinstance(fp, (list, tuple)) and len(fp) == 6):
        return None
    return (fp[0] + fp[3] + 1) / 2.0, (fp[2] + fp[5] + 1) / 2.0


def ring_seat(dev, slot):
    """The exact circle: (x, z, yaw) of a place, slot 3 at the anchor's side; None for a bare record without fp."""
    c = ring_centre(dev)
    if c is None:
        return None
    dx, dz = DIRS[int(dev.get("f", 0)) & 3]
    th = math.atan2(-dz, -dx) + math.radians(60.0 * (slot - 3))
    ox, oz = RING_R * math.cos(th), RING_R * math.sin(th)
    return c[0] + ox, c[1] + oz, math.atan2(ox, oz)          # (yaw_of: atan2(-fx, -fz) of the way she faces, the centre)


def effort(hive, dev):
    """The share of this turn the ring really reckoned (0 stopped, dark or paused); the economy demo's rule."""
    if not ECO.running(dev):
        return 0.0
    return min(1.0, ECO.rate(hive, dev) / max(0.6, f_(dev.get("mx"), 1.0)))


def on_her(body, h):
    """THE rule on her over h reckoning hours, closed form, never rounded: a headache and tiredness, both bounded."""
    v = f_(body.get("head_pain"))
    if v < HEAD["cap"]:
        body["head_pain"] = min(HEAD["cap"], v + HEAD["in"] * h)
    e = f_(body.get("energy"), 1.0)
    low = 1.0 - ENERGY["cap"]                                 # (?) the row's cap for a falling field: check KS's reading
    if e > low:
        body["energy"] = max(low, e + ENERGY["in"] * h)


@register
@from_spec
class Lattice(Kind):
    kind = "lattice"

    def body_at(self, dev, slot, n=None):
        s = ring_seat(dev, slot)
        if s is None:
            return super().body_at(dev, slot, n)
        return [s[0], dev["a"][1] + SEAT_Y, s[1]], s[2]

    def st0(self, dev):
        return {"sum": 0.0, "cons": 0.0, "cnt": 0, "mind": 0, "pause": 0, "fal": 0.0}

    # -- one place -------------------------------------------------------------------------------------------------------
    @staticmethod
    def place(dev, slot):
        return dev.setdefault("proc", {}).setdefault("s", {}).setdefault(str(slot), {})

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        self.place(dev, slot).update(net=1, share=0.0)        # the filaments settle on her hair

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        (dev.get("proc") or {}).get("s", {}).pop(str(slot), None)

    def on(self, dev, slot, now):
        """Her filaments are on and the ring is not resting."""
        s = ((dev.get("proc") or {}).get("s") or {}).get(str(slot)) or {}
        return bool(s.get("net", 1)) and now >= f_((dev.get("proc") or {}).get("rest_t"))

    # -- her body: the same rule in the world and out of it ----------------------------------------------------------------
    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        if self.on(dev, slot, now):
            on_her(n.d.setdefault("body", {}), effort(hive, dev) * dtc / GH)
        s = self.place(dev, slot)
        cnt = int((dev.get("st") or {}).get("cnt", 0))
        if s.setdefault("seen", cnt) != cnt:                  # (a crossing, once a sum)
            s["seen"] = cnt
            return ["check"] if (dev.get("proc") or {}).get("chk") == cnt else ["sum"]
        return []

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        """(?) the snapshot of a woman out of the world has no body: her ache and energy are applied by catch_up from the
        hours the ring ran (proc.run_h), not read here."""

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        super().catch_up(H, hive, dev, slot, n, ah, dtc, now)
        on_her(n.d.setdefault("body", {}), effort(hive, dev) * dtc / GH)     # (?) capped at her session's end

    # -- the ring: once a turn, whoever sits there -----------------------------------------------------------------------
    def minds(self, H, hive, dev, now):
        """[(slot, nid, share, collude)] of the seated.  In the world the flag is her own; out of it the constant.
        KS.will must keep ONE call site (R-5)."""
        out = []
        for slot, nid in enumerate(dev.get("occ") or ()):
            if not nid:
                continue
            n = H.s.npcs.get(nid) if hasattr(H.s, "npcs") else None          # (?) the framework's own lookup of a live woman
            ah = n.d.get("ahold") if n is not None else None
            k = KS.will(ah, "collude", BG_COLLUDE)
            up = 1.0 if self.on(dev, slot, now) else 0.0
            if ah is not None and ah.get("m") in ("drift", "doze", "faint"):
                up *= 0.4
            out.append((slot, nid, up, k))
        return out

    def work(self, H, hive, dev, dtc, now):
        st, pr = dev.setdefault("st", {}), dev.setdefault("proc", {})
        h, ms = dtc / GH, self.minds(H, hive, dev, now)
        true = sum(u * (1.0 - k) for _, _, u, k in ms) / 6.0
        lie = sum(u * k for _, _, u, k in ms)
        eff = effort(hive, dev)
        # three who agree on a wrong answer agree just as well: the sphere shines on a lie too
        cons = min(1.0, true + (lie / 6.0 if lie >= FALSE_AT else 0.0)) if eff > 0 else 0.0
        if ECO.is_v2(hive):
            study = hive["eco"]["study"]
            r0 = f_(study.get("reckon"))
            ECO.learn(hive, "reckon", -min(r0, RECKON_FADE * dtc / ECO.GAME_DAY))
            q = ECO.made(H, hive, dev, "reckon", h, occ=BG.occ_of(H, dev))   # (?) weigh by consensus through eco_units
            if q > 0:
                ECO.learn(hive, "reckon", q)
        p = f_(pr.get("sum")) + cons * eff * h / SUM_H
        while p >= 1.0:                                       # (closed form: a long step may finish more than one)
            p -= 1.0
            self.finish(H, hive, dev, [m[1] for m in ms if m[3] >= 0.35] if lie >= FALSE_AT else [], now)
        pr["sum"] = p
        st["sum"], st["cons"], st["fal"] = round(p, 2), round(cons, 2), round(min(1.0, lie / 6.0), 2)
        st["mind"] = sum(1 << m[0] for m in ms if m[2] > 0)
        st["pause"] = int(now < f_(pr.get("rest_t")))
        self.unseen_restart(H, hive, dev, dtc, now)
        return shown(dev, ROW["st"])

    def finish(self, H, hive, dev, liars, now):
        st, pr = dev["st"], dev["proc"]
        st["cnt"] = (int(st.get("cnt", 0)) + 1) % 1000
        words = self.words(H, hive)
        if liars and CANTOR.cross_check(H, hive, dev, liars, now=now):       # (ONLY here: unfound, it always falsifies)
            pr["chk"] = st["cnt"]
            H.devices.log(dev, "collusion", 2, n=len(liars))
            return
        pr["sums"] = ([[round(now, 1), words]] + list(pr.get("sums") or ()))[:5]
        H.devices.log(dev, "sum", 0, words=words)

    def words(self, H, hive):
        """What the sum says: TRUE readings of the hive's plan, never invented."""
        plan = ((hive["eco"].get("missions_v2") or {}).get("launch_plan") or {}) if ECO.is_v2(hive) else {}
        tid = plan.get("town")
        if tid is None:
            known = sorted(hive.get("known") or {})
            tid = min(known, key=lambda t: (f_(H.watch.alert(t)), t)) if known else None
        if tid is None:
            return "no town within reach"
        t = H.town(tid) or {}
        return "%s, its watch at %d in a hundred" % (t.get("name", "a town"), round(100 * f_(H.watch.alert(tid))))

    # -- the hive's hand -------------------------------------------------------------------------------------------------
    def unseen_restart(self, H, hive, dev, dtc, now):
        pr = dev["proc"]
        if ECO.running(dev) or dev.get("broken"):
            pr.pop("halt_t", None)
            return
        t0 = pr.setdefault("halt_t", round(now - dtc, 1))
        if now - t0 >= UNSEEN_H["restart"] * GH and unseen(H, dev) and has_caste(H, hive, "wright"):
            self.restart(H, hive, dev, "hive", push=False)

    def restart(self, H, hive, dev, by=None, push=True):
        try:
            if not hive_hand(H, hive, by) or dev.get("broken") or ECO.running(dev):
                return False
            ECO.resume(dev, by, hive=hive)
            (dev.get("proc") or {}).pop("halt_t", None)
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("a Hollow device: restarting the lattice", who=(dev or {}).get("id"))
            return False
