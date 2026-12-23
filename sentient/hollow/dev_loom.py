"""The Labor Loom (docs/hollow.md "loom"; design 7.7): a crowned worker sits on the stool with her forearms sunk in the
graft sleeves, and the hive's parts take shape under her hands.

Every game hour of work at a seat makes one part - a lumen cell, a chitin plate or a length of neural silk - into the
seat's tray (st.tray).  In a v1 hive the tray holds TRAY_MAX; a full one, or one left DELIVER_H game hours, goes to the
hive's stores (H.logi.store; hive["parts"] and its stats count them), and a Drone or a Wright may carry a tray off sooner
(collect).  In a factory hive a finished part goes into the bench's own tray by its resource (logistics.put: plates, silk,
lumen; st.tray their whole units), its pace the ledger's (economy.rate: the deck's power, the drum's rhythm, the Mirror
Hands' pattern) times her own (tone, the crown's grip); the belts, or a Drone, carry the tray to the gullet.  A crown a new
worker wears comes off the hive's racks (crowns_worn), and a Wright weaves the next one.

The work strains her forearms (med.strain, forearm pain) and wears her out (energy): spent, she slumps and the crown drives
her on; resisting her own hands, she is punished by it (a pulse).  The loom does not feed her (fed False): the framework
feeds her at her place from the Nutrient Vine (devices.Devices._feed, the safety layer's fed workers) - and drawn free of
the sleeves by anyone but its panel she is still crowned until the crown is prised off.

The panel (Loom.controls, CONTROLS 4.4.5).  The shuttle's dial slows her hands, her strain and her tiring alike; her hands
rested, the sleeves lie still for a game hour, then take up again; stilled, they lie still until a Wright of the hive sets
them going (retune: its service; unseen, after WRIGHT_S) - and crowns her again if her crown is gone.  The way out is still,
crown, free, and none of its steps leaves her worse.  A snapped shuttle, or sleeves the override sprung, make nothing until
a Wright mends them (unjam, restart).

Seat progress lives on the device record (dev["prog"], dev["made"], dev["tray_t"]), so a worker out of the world works on
in the hive's beat (work) at a pace her strain allows - never past her session's end.
"""
import random

from ..core import errors
from ..core.rng import clamp, hash64
from ..items import items as I
from ..life.memory import GAME_HOUR
from . import HOLLOW_GREEN
from . import economy as ECO
from . import logistics as LG
from . import panel as P
from . import panel_text as T
from .devices import register, KINDS, ache, sense, hive_hand
from .dev_basic import Loom as _Loom
from .dev_cradle import f_, fx, stay, unstay, wright_round
from .panel import Wd as W

PART_H = 1.0          # game hours of work for one part at a seat
TRAY_MAX = 4
DELIVER_H = 3.0       # a tray goes to the stores at least this often (game hours)
STRAIN_H = 0.05       # med.strain per game hour of work ...
SPENT_X = 3.0         # ... this many times faster while she works on with nothing left (energy below SLUMP)
DRAIN_H = 0.04        # energy per game hour on top of what the body's own exertion costs
DRAIN_FLOOR = 0.05    # (the device never takes the last of it: the body's own model decides when she drops)
SLUMP = 0.15
PULSE_GAP = 8.0       # clock seconds between two punishments
PULSE_FADE = 0.35     # the crown's pulse fades by this much a second
PULSE_RT = 4.0        # ... and real seconds (whatever the clock's speed)
PARTS = (("neural_silk", 0.45), ("chitin_plate", 0.35), ("lumen_cell", 0.20))
MIX = (("plates", 0.5), ("silk", 0.3), ("lumen", 0.2))      # a factory hive's parts, by their resource (its row's makes)
NOUN = {"neural_silk": "a length of silk", "chitin_plate": "a plate", "lumen_cell": "a lumen cell"}
REST_S = GAME_HOUR    # her hands rested: the sleeves lie still this long
CROWN_WEAR_H = 240.0  # a crown lasts ten game days on a head


def _power(hive, dev):
    """0..1: how well the device runs on the hive's power (a v1 hive: it stops below a fifth; a factory's deck: the
    ledger's power factor)."""
    if not dev.get("on", True) or dev.get("broken") or halted(dev):
        return 0.0
    if ECO.is_v2(hive):
        return ECO.power_factor(hive, dev)
    return clamp(float(hive.get("power", 1.0)) / 0.2)


def halted(dev):
    """Is the machine stopped by a hand - jammed, or its restraints sprung - until a Wright sets it going?"""
    return bool(dev.get("jam") or (dev.get("proc") or {}).get("stopped"))


def crowns_worn(hive, dev, h):
    """A factory hive's racks of crowns (economy_minds.md R6): each new worker of a crowned machine wears one off the
    racks, and a crown is worn out after ten game days on a head - what the Wrights of the Loom Hall weave them for.  h:
    game hours since the last look."""
    if not ECO.is_v2(hive):
        return
    p = dev.get("proc")
    if not isinstance(p, dict):
        p = dev["proc"] = {}
    occ = list(dev.get("occ") or ())
    was = p.get("worn")
    p["worn"] = occ
    if not isinstance(was, list) or len(was) != len(occ):
        return                                          # (the first look: whoever sits here came crowned)
    n = sum(1 for a, b in zip(was, occ) if b and b != a) + sum(1 for b in occ if b) * max(0.0, h) / CROWN_WEAR_H
    if n > 0:
        ECO.draw(hive, "crowns", n)


def crowned(H, dev, nid):
    """Does the worker nid of this machine still wear her crown?  (Out of the world: unless it was lifted off here.)"""
    n = H.s.npcs.active.get(nid)
    return bool(n.d.get("crown")) if n is not None else bool(nid) and not stay(dev, nid).get("bare")


def prise_crown(H, dev, nid, by, conn):
    """Her crown lifted off through her machine's panel, its sleeves or wheel still (a step of her release): inert, into
    the player's pack, the belief it held in her let go - holds' "released": no prise, no pain, no scar, no alarm of its
    own (decisions.md, Dec 19).  True when it came off."""
    from . import holds as HOLDS
    mgr = H.s.npcs
    n = mgr.active.get(nid)
    if n is not None:
        if not n.d.get("crown"):
            return False
        HOLDS.crown_off(H, n, why="released", by=by, conn=conn)
        off = not n.d.get("crown")
    else:
        rec = mgr.load_record(nid)
        off = bool(rec) and HOLDS.crown_off_record(H, rec, why="released", by=by, conn=conn)
        if off:
            mgr._write(rec)
    if off:
        stay(dev, nid, True)["bare"] = True
    return off


def crown_again(H, hive, dev, nid, by):
    """The hive's own hand finds a worker with no crown in its machine and sets one on her head again."""
    from . import holds as HOLDS
    n = H.s.npcs.active.get(nid)
    if n is not None and not n.d.get("crown"):
        cid = by if by and by != "hive" else hive.get("cantor")
        if not HOLDS.crown_on(H, n, hive, cid):
            return False
        if ECO.is_v2(hive):
            ECO.draw(hive, "crowns", 1.0)
    elif n is None and stay(dev, nid).get("bare"):
        return False                                    # (out of the world: she rests till she is moved on)
    stay(dev, nid).pop("bare", None)
    return True


def hours_here(H, dev, slot, nid, dtc, now):
    """The game hours of the beat [now - dtc, now] the worker of this place had her hands (or her feet) to give: up to her
    session's end on the clock - in the world and out of it - and none while an hour's rest runs."""
    n = H.s.npcs.active.get(nid)
    rec = (n.d.get("ahold") if n is not None else (H.s.npcs.index.get(nid) or {}).get("taken")) or {}
    t1, t0 = now, now - max(0.0, dtc)
    end = f_(rec.get("end_t"), None) if rec.get("dev") in (None, dev.get("id")) else None
    if end is not None:
        t1 = min(t1, end)
    rest = f_(stay(dev, nid).get("rest_t"), None)
    if rest is not None:
        t0 = max(t0, rest)
    return max(0.0, t1 - t0) / GAME_HOUR


def _ready(H, n, key, gap):
    """At least `gap` real seconds since her last `key` (a floor a fast clock cannot shorten; kept on the hold's runtime
    dict, never saved)."""
    rt = getattr(n, "ahold_rt", None)
    if not isinstance(rt, dict):
        return True
    t = H.s.tick_n * 0.05
    last = rt.get(key)
    if last is not None and 0.0 <= t - last < gap:
        return False
    rt[key] = t
    return True


def _catch_med(H, n):
    """Back in the world: the background ran on the index mirror (sm["med"]), which is newer than her record's med."""
    sm = H.s.npcs.index.get(n.id) or {}
    bg = sm.get("med")
    if isinstance(bg, dict) and bg:
        n.d.setdefault("med", {}).update(bg)


@register
class Loom(_Loom):
    describe = ("A bench of fused bone; graft sleeves of tendrils move a crowned worker's hands to make the hive's parts. "
                "Drawn free of the sleeves she is still crowned, until the crown is prised off.")

    # -- the panel (CONTROLS 4.4.5) -----------------------------------------------------------------------------------
    controls = P.Controls(
        head=[W.gauge("parts", "The part in her hands", src="fn:part", lo=0, hi=1, dec=2,
                      tip="A part an hour at the hive's pace: a plate, a length of silk, a lumen cell.", scope="slot")],
        tabs={
            "held": [W.section("her", "What it takes of her", [
                        W.meter("strain", "Strain", src="med.strain", lo=0, hi=1, dec=2,
                                marks=[(0.6, "a factory hive rotates her", 1), (0.85, "as far as they take it", 2)],
                                tip="Her forearms. It eases in days of rest."),
                        W.meter("energy", "Energy", src="fn:energy", lo=0, hi=1, dec=2,
                                marks=[(0.15, "she slumps", 2)], scope="slot"),
                        W.meter("grip", "Crown grip", src="fn:grip", lo=0, hi=1, dec=2,
                                tip="It slips as the hive's chord falters or its power fails.", scope="slot"),
                        W.readout("shift", "Her shift", rows=[("hands", "Her hands", "fn:hands"),
                                                               ("eta", "They move her on", "fn:eta")], scope="slot")])],
            "machine": [W.list("in_tray", "Tray", cols=[("label", "Part"), ("n", "In it")], src="fn:in_tray"),
                        W.button("tray"),
                        W.readout("bench", "The bench", rows=[("next", "In her hands now", "fn:next"),
                                                               ("pace", "Parts a day", "fn:per_day"),
                                                               ("made", "Made here so far", "dev.made"),
                                                               ("pattern", "Pattern from the Mirror Hands", "fn:pattern")]),
                        W.spark("hands_s", "Her hands' pace", src="fn:eff", lo=0, hi=1, dec=2, every=2.0, scope="slot")],
            "hive": [W.readout("stores", "What its parts become", rows=[("plates", "Plates laid up", "fn:s_plates"),
                                                                          ("silk", "Lengths of silk", "fn:s_silk"),
                                                                          ("lumen", "Lumen cells", "stock.lumen"),
                                                                          ("crowns", "Crowns on the racks", "fn:s_crowns")])]},
        dials=[P.Dial("pace", "Slow the shuttle", unit="x", hive=1.0, lim=0.4, step=0.05,
                      effect="Her hands go slower; her arms and her strength last longer by as much.",
                      tip="The hive drives it at 1. A Wright's service puts it back.")],
        verbs=[
            P.Verb("rest", "care", on="slot", label="Rest her hands",
                   when=lambda c: None if c.v["moving"] else "Her hands rest.",
                   tip="The sleeves lie still for an hour, then take up again."),
            P.Verb("still", "release", on="slot", label="Still the sleeves",
                   when=lambda c: None if not c.v["still"] else "They are still.",
                   tip="They let her hands lie where they are, until a Wright sets them going."),
            P.Verb("crown", "release", on="slot", label="Prise the crown off", hold=2.0,
                   when=lambda c: ("Still the sleeves first." if not c.v["still"] else None if c.v["crowned"]
                                   else "Her head is bare."),
                   tip="With the sleeves still it lets go of her without a fight. It is yours then, and dead."),
            P.Verb("free", "release", on="slot", label="Draw her arms free", fx="free",
                   when=lambda c: ("Still the sleeves first." if not c.v["still"] else "Prise the crown off first."
                                   if c.v["crowned"] else None)),
            P.Verb("snap", "sabotage", label="Snap the shuttle", effect="jam",
                   alarm=P.Alarm(why="noise", noise=("crack", 0.4)),
                   when=lambda c: ("It is snapped already." if c.v["snapped"] else None
                                   if c.v["empty"] or c.v["still"] else "Still the sleeves first."),
                   tip="No part comes off it until a Wright has mended it."),
            P.Verb("tray", "loot", label="Empty the tray", effect="take:tray",
                   when=lambda c: None if c.v["parts_in"] else "The tray is empty.")],
        seqs=[P.Seq("out", "release", on="slot", label="Free her", steps=[
            P.Step("still", done=lambda v: bool(v["still"])),
            P.Step("crown", done=lambda v: not v["crowned"], ready=lambda v: bool(v["still"]), why="Still the sleeves first."),
            P.Step("free", done=lambda v: v["occ"] is None, ready=lambda v: bool(v["still"]) and not v["crowned"],
                   why="Prise the crown off first.")])],
        override="Spring her sleeves", overload=True,
        cos=[P.Cos("weave", "color", "Weave glow", HOLLOW_GREEN)],
        presets={"Hive": {"weave": HOLLOW_GREEN}, "Pale thread": {"weave": "#bfe8d8"}},
        logs={"part": "A part: {k}", "pulse": "The crown pulsed", "rested": "{name}'s hands were let rest an hour",
              "stilled": "The sleeves fell still", "again": "The sleeves took hold again",
              "bare": "The crown came off {name}", "snapped": "The shuttle snapped", "mended": "The shuttle was mended",
              "emptied": "A tray went missing"},
        states={"stilled": ("sleeves still", 1), "resting": ("hands at rest", 0)},
        exposure=("strain", "energy"), procedure=("st.on",), hive_verbs=("restart", "unjam", "retune"))

    def lamp(self, H, hive, dev):
        if dev.get("broken") or dev.get("fault") or halted(dev):
            return None
        nid = next((o for o in dev.get("occ") or () if o), None)
        if nid is None:
            return None
        return "stilled" if self.stilled(dev, nid) else None if self.moving(dev, nid, H.now()) else "resting"

    def stilled(self, dev, nid):
        return bool(stay(dev, nid).get("still"))

    def moving(self, dev, nid, now):
        """Do the sleeves work her hands (neither stilled nor at rest)?"""
        r = stay(dev, nid)
        return not r.get("still") and f_(now) >= f_(r.get("rest_t"), -1e18)

    def in_tray(self, hive, dev):
        """[(resource or item key, whole units)] in the bench's tray."""
        if ECO.is_v2(hive):
            tray = dev.get("tray") if isinstance(dev.get("tray"), dict) else {}
            return [(LG.ITEM_OF[r][0], int(f_(tray.get(r)) + 1e-9)) for r, _ in MIX if int(f_(tray.get(r)) + 1e-9) > 0]
        k = int(f_((dev.get("st") or {}).get("tray")))
        return [(it["k"], int(it.get("n", 1))) for it in self._parts(dev, k)] if k > 0 else []

    def _next(self, hive, dev, made=None):
        """What the part in her hands is: the bench's mix, drawn by its own count - so the panel can say it."""
        mix = MIX if ECO.is_v2(hive) else PARTS
        made = int(f_(dev.get("made"))) if made is None else made
        r = random.Random(hash64(dev.get("id"), made, "loom-next")).random() * sum(w for _, w in mix)
        for key, w in mix:
            r -= w
            if r <= 0:
                break
        return key

    def _spent(self, H, hive, dev, nid, n, sm, now):
        """(her strain, energy, the pace her hands go at now 0..1 of the hive's - 0 while nothing moves them)."""
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        strain = clamp(f_(med.get("strain")))
        e = clamp(f_(n.body.energy)) if n is not None else 1.0
        out = n is not None and bool(n.body.unconscious or n.body.collapsed)
        go = _power(hive, dev) > 0.0 and self.moving(dev, nid, now) and not out
        return strain, e, P.dial(dev, "pace") if go else 0.0

    def exposure(self, H, hive, dev, slot, n, sm):
        """What the hours ahead (to a game hour, or her shift's end) put on her forearms and take of her strength."""
        nid = n.id if n is not None else dev["occ"][slot]
        now = H.now()
        rest = max(0.0, f_(stay(dev, nid).get("rest_t"), -1e18) - now)
        strain, e, _go = self._spent(H, hive, dev, nid, n, sm, now + rest)
        out = n is not None and bool(n.body.unconscious or n.body.collapsed)
        if self.stilled(dev, nid) or _power(hive, dev) <= 0.0 or out:
            return {"strain": 0.0, "energy": 0.0}
        pace = P.dial(dev, "pace")
        h = max(0.0, P.span_s(H, hive, dev, slot, self, n, sm) - rest) / GAME_HOUR
        slow = h if n is None else min(h, max(0.0, e - SLUMP) / (DRAIN_H * pace))     # (then she works on spent)
        return {"strain": min(1.0 - strain, STRAIN_H * pace * (slow + SPENT_X * (h - slow))),
                "energy": 0.0 if n is None else min(DRAIN_H * pace * h, max(0.0, e - DRAIN_FLOOR))}

    def vals(self, H, hive, dev, slot, n, sm):
        now = H.now()
        occ = dev.get("occ") or []
        nid = n.id if n is not None else occ[slot] if isinstance(slot, int) and 0 <= slot < len(occ) else None
        prog = dev.get("prog")
        tray = self.in_tray(hive, dev)
        stock = lambda r: int(ECO.stock_of(hive, r)) if ECO.is_v2(hive) else None      # noqa: E731
        hands = clamp(f_((((hive.get("eco") or {}).get("study") or {}).get("hands") or {}).get("crafting")))
        out = {"snapped": bool(dev.get("jam")), "parts_in": sum(k for _, k in tray), "still": False, "moving": False,
               "crowned": False, "energy": None, "grip": None, "hands": None, "eta": None, "eff": 0.0, "rate": 0.0,
               "resting": False, "part": 0.0, "next": None, "per_day": None,
               "in_tray": [{"i": i, "k": key, "label": I.ITEMS[key]["name"], "n": k} for i, (key, k) in enumerate(tray)
                           if key in I.ITEMS],
               "pattern": "%d%% of a master's" % round(100 * hands) if hands > 0 else None,
               "s_plates": stock("plates"), "s_silk": stock("silk"), "s_crowns": stock("crowns")}
        if n is None and not sm:
            return out
        strain, e, go = self._spent(H, hive, dev, nid, n, sm, now)
        still = self.stilled(dev, nid)
        cr = n.d.get("crown") if n is not None else None
        spent = n is not None and e < SLUMP
        eff = self._eff(H, hive, dev, slot, nid, now)
        limit = 0.6 if ECO.is_v2(hive) else 0.85
        out.update({"still": still, "moving": go > 0.0, "crowned": crowned(H, dev, nid), "resting": go <= 0.0,
                    "energy": round(e, 3) if n is not None else None, "eff": round(eff, 3),
                    "grip": round(clamp(f_(cr.get("grip"))), 3) if isinstance(cr, dict) else None,
                    "rate": SPENT_X if spent else 1.0 if go > 0.0 else 0.0,
                    "part": round(clamp(f_(prog[slot] if isinstance(prog, list) and slot < len(prog) else 0.0)), 3)})
        rest = f_(stay(dev, nid).get("rest_t"), -1e18) - now
        faint = n is not None and bool(n.body.unconscious or n.body.collapsed)
        out["hands"] = ("still" if still else "at rest %s more" % T.held_words(rest) if rest > 0
                        else "slack: she has fainted" if faint else "still: the bench is stopped" if halted(dev)
                        else "still: no power" if go <= 0.0 else "driven on, spent" if spent else "worked by the sleeves")
        if go > 0.0:
            out["next"] = NOUN.get(self._item(hive, self._next(hive, dev)))
            out["per_day"] = "%.1f" % (24.0 * eff) if eff > 0 else None
            left = max(0.0, limit - strain) / (STRAIN_H * go * (SPENT_X if spent else 1.0)) * GAME_HOUR
            end = f_((n.d.get("ahold") if n is not None else sm.get("taken") or {}).get("end_t"), None)
            left = left if end is None else min(left, max(0.0, end - now))
            out["eta"] = "in about %s" % T.held_words(left) if left > 1.0 else "now"
        return out

    def _item(self, hive, key):
        return LG.ITEM_OF[key][0] if key in LG.ITEM_OF else key

    def do_rest(self, H, hive, dev, slot, arg, by, conn):
        nid = dev["occ"][slot]
        stay(dev, nid, True)["rest_t"] = round(H.now() + REST_S, 1)
        P.logged(H, dev, "rested", 0, name=P.first_name(H.s.npcs.active.get(nid) or H.s.npcs.index.get(nid)))
        return None

    def do_still(self, H, hive, dev, slot, arg, by, conn):
        stay(dev, dev["occ"][slot], True)["still"] = True
        dev.setdefault("proc", {})["halt_t"] = round(H.now(), 1)
        P.logged(H, dev, "stilled", 1)
        return None

    def do_crown(self, H, hive, dev, slot, arg, by, conn):
        nid = dev["occ"][slot]
        if not prise_crown(H, dev, nid, by, conn):
            return False
        P.logged(H, dev, "bare", 1, name=P.first_name(H.s.npcs.active.get(nid) or H.s.npcs.index.get(nid)))
        return None

    def do_snap(self, H, hive, dev, slot, arg, by, conn):
        dev.setdefault("proc", {})["halt_t"] = round(H.now(), 1)
        dev["prog"] = [0.0] * len(dev.get("occ") or ())
        a = dev["a"]
        pos = [a[0] + 0.5, a[1] + 0.9, a[2] + 0.5]
        fx(H, {"t": "fx", "kind": "hollow_crack", "pos": pos}, pos)
        P.logged(H, dev, "snapped", 2)
        return None

    def do_tray(self, H, hive, dev, slot, arg, by, conn):
        st = dev.setdefault("st", {})
        if ECO.is_v2(hive):
            st["tray"] = 0                               # (what lies in it: the effect's take, by the hive's own ledger)
            P.logged(H, dev, "emptied", 1)
            return None
        k = int(f_(st.get("tray")))
        if k <= 0:
            return False
        items = self._parts(dev, k)
        st["tray"] = 0
        dev.pop("tray_t", None)
        P.logged(H, dev, "emptied", 1)
        return P.Done(items=items)

    def emergency(self, H, hive, dev, slot):
        """The sleeves sprung: still, then the crown off her - and the framework draws her free."""
        nid = dev["occ"][slot]
        stay(dev, nid, True)["still"] = True
        dev.setdefault("proc", {})["halt_t"] = round(H.now(), 1)
        prise_crown(H, dev, nid, getattr(H.s.player, "id", None), None)

    # -- the hive's own hand ------------------------------------------------------------------------------------------
    def restart(self, H, hive, dev, by=None, push=True):
        """A Wright of the hive sets a stopped bench going - its shuttle mended, its sprung sleeves drawn in; never the
        player (devices.hive_hand).  True when it was."""
        try:
            if (dev or {}).get("kind") != "loom" or not hive_hand(H, hive, by) or dev.get("broken") or not halted(dev):
                return False
            ECO.resume(dev, by, hive)
            (dev.get("proc") or {}).pop("halt_t", None)
            P.logged(H, dev, "mended", 1)
            self._take_up(H, hive, dev, by)
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("the Labor Loom: mended", who=(dev or {}).get("id"))
            return False

    def unjam(self, H, hive, dev, by=None, push=True):
        """A snapped shuttle mended by a Wright (the hive's chore): restart()."""
        return bool((dev or {}).get("jam")) and self.restart(H, hive, dev, by, push)

    def retune(self, H, hive, dev, by):
        """The hive's service: the dial back to its setting, and sleeves somebody stilled set going again."""
        did = super().retune(H, hive, dev, by)
        if hive_hand(H, hive, by) and not halted(dev):
            did = self._take_up(H, hive, dev, by) or did
        return did

    def _take_up(self, H, hive, dev, by):
        """The sleeves take hold of her hands again (a crown set on her head first, if hers is gone)."""
        did = False
        for nid in dev.get("occ") or ():
            r = stay(dev, nid) if nid else {}
            if not (r.get("still") or r.get("bare")):
                continue
            if r.get("bare") and not crown_again(H, hive, dev, nid, by):
                continue
            r.pop("still", None)
            did = True
        if did:
            (dev.get("proc") or {}).pop("halt_t", None)
            P.logged(H, dev, "again", 1)
        return did

    def st0(self, dev):
        return {"tray": 0, "on": False}

    # -- a worker in the world ----------------------------------------------------------------------------------------
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        ah["eff"] = 1.0
        ah.pop("resist", None)
        n.d.setdefault("med", {}).setdefault("strain", 0.0)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        b = n.body
        h = max(0.0, float(dtc)) / GAME_HOUR
        med = n.d.setdefault("med", {})
        out = bool(b.unconscious or b.collapsed)
        moving = self.moving(dev, n.id, now)            # (stilled or rested, the sleeves let her hands lie)
        pace = P.dial(dev, "pace")
        working = _power(hive, dev) > 0.0 and not out and moving
        if not moving:
            ah.pop("resist", None)                      # (nothing to resist, nothing to be punished for)
        resisting = bool(ah.get("resist")) and not out
        evs = []
        if working:
            rate = STRAIN_H * pace * (SPENT_X if b.energy < SLUMP else 1.0)
            med["strain"] = round(clamp(f_(med.get("strain")) + rate * h), 6)
            if b.energy > DRAIN_FLOOR:
                b.energy = max(DRAIN_FLOOR, b.energy - DRAIN_H * pace * h)
        # the sleeves: forearms aching with the strain
        if moving:
            target = 0.08 + 0.45 * clamp(f_(med.get("strain")))
            for part in ("l_forearm", "r_forearm"):
                ache(b, part, target)
        cr = n.d.get("crown")
        if resisting and now - float(ah.get("pulse_t", -1e9)) >= PULSE_GAP and _ready(H, n, "loom_pulse", PULSE_RT):
            ah["pulse_t"] = round(now, 1)
            ah.pop("resist", None)          # (punished: her mind may set it again)
            self._pulse(H, n, cr)
            P.logged(H, dev, "pulse", 2)
            evs.append("pulse")
        elif isinstance(cr, dict) and cr.get("pulse"):
            cr["pulse"] = round(max(0.0, float(cr.get("pulse", 0.0)) - PULSE_FADE), 2)
        eff = 0.0
        if working:
            eff = pace * (0.5 if b.energy < SLUMP else 1.0) * (0.4 if resisting else 1.0)
            evs.append("slump" if b.energy < SLUMP else "work")
        ah["eff"] = round(eff, 2)
        return evs

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Eased (the vital floor: her body is failing): the sleeves let her hands rest - nothing made, no strain, no
        crown's pulse."""
        ah["eff"] = 0.0
        return []

    def _pulse(self, H, n, cr):
        """The crown punishes: a white-hot pulse through the skull."""
        if isinstance(cr, dict):
            cr["pulse"] = 1.0
        b = n.body
        ache(b, "head", 0.5)
        sense(b, "head", "pain", 0.5, source=cr.get("by") if isinstance(cr, dict) else None)
        H.s.app.broadcast({"t": "fx", "kind": "hollow_pulse", "id": n.id})

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        _catch_med(H, n)
        h = max(0.0, float(dtc)) / GAME_HOUR
        b = n.body
        # hours at the bench out of sight: tired, thirsty and hungry (never past 0.8; back in the world she is fed at once)
        b.energy = max(min(b.energy, 0.1), b.energy - (DRAIN_H + 0.056) * h)
        b.thirst = max(b.thirst, min(0.8, b.thirst + 0.052 * h))
        b.hunger = max(b.hunger, min(0.8, b.hunger + 0.036 * h))

    # -- a worker out of the world ------------------------------------------------------------------------------------
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        if _power(hive, dev) <= 0.0 or self.stilled(dev, nid):
            return
        med = sm.setdefault("med", {})
        h = min(max(0.0, float(dtc)), max(0.0, now - f_(stay(dev, nid).get("rest_t"), -1e18))) / GAME_HOUR
        med["strain"] = round(clamp(f_(med.get("strain")) + STRAIN_H * P.dial(dev, "pace") * h), 6)

    # -- the bench's own work -----------------------------------------------------------------------------------------
    def _hands(self, H, hive, dev, slot, nid, now, h=0.0):
        """Her hands' own pace now (0 .. 1 of the hive's): in the world her tick's - her strength, her will against it; out
        of it what her strain leaves - at the shuttle's setting; none while the sleeves lie still.  h: over the h game
        hours of a beat ahead of her, its mean - her strain climbs through them (bg, after this), however long the beat."""
        if self.stilled(dev, nid) or not self.moving(dev, nid, now):
            return 0.0
        n = H.s.npcs.active.get(nid)
        if n is not None:
            ah = n.d.get("ahold") or {}
            return f_(ah.get("eff"), 1.0) if ah.get("dev") == dev["id"] else 0.0
        med = (H.s.npcs.index.get(nid) or {}).get("med") or {}
        pace = P.dial(dev, "pace")
        return (1.0 - 0.5 * clamp(f_(med.get("strain")) + 0.5 * STRAIN_H * pace * h)) * pace

    def _eff(self, H, hive, dev, slot, nid, now, h=0.0):
        """How well her hands make parts now, of a part an hour: their own pace at the hive's power - in a factory hive
        her tone, the crown's grip and the ledger's rate (its deck's power, the rhythm, the pattern)."""
        eff = self._hands(H, hive, dev, slot, nid, now, h)
        if eff <= 0.0:
            return 0.0
        if not ECO.is_v2(hive):
            return eff * _power(hive, dev)
        return eff * ECO.workers(H, hive, dev, ECO.row("loom"), "plates", ECO.occ_of(H, dev)) * ECO.rate(hive, dev)

    def work(self, H, hive, dev, dtc, now):
        st = dev.setdefault("st", {})
        v2 = ECO.is_v2(hive)
        occ = dev.get("occ") or []
        prog = dev.get("prog")
        if not isinstance(prog, list) or len(prog) != len(occ):
            prog = dev["prog"] = [0.0] * len(occ)
        dtc = max(0.0, float(dtc))
        if (halted(dev) or any(stay(dev, o).get("still") for o in occ if o)) and wright_round(H, hive, dev, now):
            if not self.restart(H, hive, dev, "hive", push=False):
                self._take_up(H, hive, dev, "hive")     # nobody watching: a Wright comes round and sets it right
        crowns_worn(hive, dev, dtc / GAME_HOUR)
        # (the tile's "on": the sleeves move somebody's hands.  Said before the hour's work is reckoned: a factory's
        #  ledger takes goods only from a bench that works - economy.running)
        on = _power(hive, dev) > 0.0 and any(o and self._hands(H, hive, dev, i, o, now) > 0.0 for i, o in enumerate(occ))
        changed = on != bool(st.get("on"))
        st["on"] = on
        made = 0
        for slot, nid in enumerate(occ):
            if not nid:
                prog[slot] = 0.0
                continue
            h = hours_here(H, dev, slot, nid, dtc, now)
            eff = self._eff(H, hive, dev, slot, nid, now, h)
            if eff <= 0.0 or h <= 0.0:
                continue
            prog[slot] = f_(prog[slot]) + eff * h / PART_H
            k = int(prog[slot] + 1e-9)
            if k:
                prog[slot] = max(0.0, prog[slot] - k)
                for i in range(k):
                    key = self._next(hive, dev, int(f_(dev.get("made"))) + made + i)
                    if v2:
                        LG.put(hive, key, 1.0, dev)     # (into the bench's tray; what no tray holds is spilled)
                    if i == k - 1:
                        P.logged(H, dev, "part", 0, k=NOUN.get(self._item(hive, key), "a part"))
                made += k
            prog[slot] = round(prog[slot], 8)              # (fine enough that a day of short beats loses nothing)
        tray = int(f_(st.get("tray")))
        if made:
            dev["made"] = int(f_(dev.get("made"))) + made
            if not tray:
                dev["tray_t"] = round(now, 1)
            tray += made
        if v2:
            if made:
                self._count(hive, made)
            tray = sum(k for _, k in self.in_tray(hive, dev))        # (the belts, or a Drone, carry them off)
        else:
            if tray >= TRAY_MAX or (tray > 0 and now - f_(dev.get("tray_t"), now) >= DELIVER_H * GAME_HOUR):
                self._deliver(H, hive, dev, tray, now)
                tray = 0
            tray = min(TRAY_MAX, tray)
        changed = changed or tray != int(f_(st.get("tray")))
        st["tray"] = tray
        st["on"] = on
        return changed

    def _parts(self, dev, k):
        """The last k parts made at the bench as item stacks (a v1 hive's tray): each what _next said it was."""
        made = int(f_(dev.get("made")))
        counts = {}
        for i in range(made - int(k), made):
            key = self._next(None, dev, i)
            counts[key] = counts.get(key, 0) + 1
        return [I.make(key, c) for key, c in counts.items() if I.get(key)]

    def _count(self, hive, k):
        hive["parts"] = int(hive.get("parts", 0) or 0) + int(k)
        stats = hive.setdefault("stats", {})
        stats["parts"] = int(stats.get("parts", 0) or 0) + int(k)

    def _deliver(self, H, hive, dev, k, now):
        """A tray into the hive's stores (the vaults, or their queue)."""
        items = self._parts(dev, k)
        try:
            if H.logi is not None:
                H.logi.store(hive, items)
            else:
                H.deposit(hive, items, 0.0, why="parts")
        except Exception:
            errors.report("the Labor Loom: storing parts", who=dev.get("id"))
            hive.setdefault("vault_q", []).extend(items)
        self._count(hive, k)
        dev.pop("tray_t", None)

    def collect(self, H, hive, dev):
        """A Drone or a Wright takes the tray's parts (item stacks) to carry to a vault itself (alien_mind: H.deposit at
        the vault).  The hive counts them now.  [] when the tray is empty - and in a factory hive, whose Drones take the
        tray's goods to the gullet (logistics.collect)."""
        try:
            return self._collect(H, hive, dev)
        except Exception:
            errors.report("the Labor Loom: a tray taken", who=(dev or {}).get("id"))
            return []

    def _collect(self, H, hive, dev):
        st = dev.setdefault("st", {})
        k = int(st.get("tray", 0) or 0)
        if k <= 0 or ECO.is_v2(hive):
            return []
        items = self._parts(dev, k)
        st["tray"] = 0
        dev.pop("tray_t", None)
        self._count(hive, k)
        H.devices.touch(dev)
        return items

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        unstay(dev, nid)
        if not halted(dev):
            (dev.get("proc") or {}).pop("halt_t", None)
        prog = dev.get("prog")
        if isinstance(prog, list) and 0 <= slot < len(prog):
            prog[slot] = 0.0


def collect(H, hive, dev):
    """Module-level shorthand for alien_mind: the loom's tray, as items to carry (see Loom.collect)."""
    k = KINDS.get("loom")
    return k.collect(H, hive, dev) if isinstance(k, Loom) else []
