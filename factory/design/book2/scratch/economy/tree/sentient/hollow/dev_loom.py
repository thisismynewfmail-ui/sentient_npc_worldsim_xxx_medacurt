"""The Labor Loom (docs/hollow.md "loom"; design 7.7): a crowned worker sits on the stool with her forearms sunk in the
graft sleeves, and the hive's parts take shape under her hands.

Every game hour of work at a seat makes one part - a lumen cell, a chitin plate or a length of neural silk - into the
seat's tray (st.tray, 0..TRAY_MAX).  A full tray, or one left DELIVER_H game hours, goes to the hive's stores
(H.logi.store; hive["parts"] and its stats count them); a Drone or a Wright may carry a tray off sooner (collect).  The
work strains her forearms (med.strain, forearm pain) and wears her out (energy): spent, she slumps and the crown drives
her on; resisting her own hands, she is punished by it (a pulse).  The loom does not feed her (fed False): the framework
feeds her at her place from the Nutrient Vine (devices.Devices._feed, the safety layer's fed workers) - and drawn free of
the sleeves she is still crowned until the crown is prised off.

Seat progress lives on the device record (dev["prog"], dev["made"], dev["tray_t"]), so a worker out of the world works on
in the hive's beat (work) at a pace her strain allows.
"""
import random

from ..core import errors
from ..core.rng import clamp, hash64
from ..items import items as I
from ..life.memory import GAME_HOUR
from .devices import register, KINDS, ache, sense
from .dev_basic import Loom as _Loom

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


def _power(hive, dev):
    """0..1: how well the device runs on the hive's power (it stops below a fifth)."""
    if not dev.get("on", True) or dev.get("broken"):
        return 0.0
    return clamp(float(hive.get("power", 1.0)) / 0.2)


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
        working = _power(hive, dev) > 0.0 and not out
        resisting = bool(ah.get("resist")) and not out
        evs = []
        if working:
            rate = STRAIN_H * (SPENT_X if b.energy < SLUMP else 1.0)
            med["strain"] = round(clamp(float(med.get("strain", 0.0)) + rate * h), 4)
            if b.energy > DRAIN_FLOOR:
                b.energy = max(DRAIN_FLOOR, b.energy - DRAIN_H * h)
        # the sleeves: forearms aching with the strain
        target = 0.08 + 0.45 * clamp(float(med.get("strain", 0.0)))
        for part in ("l_forearm", "r_forearm"):
            ache(b, part, target)
        cr = n.d.get("crown")
        if resisting and now - float(ah.get("pulse_t", -1e9)) >= PULSE_GAP and _ready(H, n, "loom_pulse", PULSE_RT):
            ah["pulse_t"] = round(now, 1)
            ah.pop("resist", None)          # (punished: her mind may set it again)
            self._pulse(H, n, cr)
            evs.append("pulse")
        elif isinstance(cr, dict) and cr.get("pulse"):
            cr["pulse"] = round(max(0.0, float(cr.get("pulse", 0.0)) - PULSE_FADE), 2)
        eff = 0.0
        if working:
            eff = (0.5 if b.energy < SLUMP else 1.0) * (0.4 if resisting else 1.0)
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
        if _power(hive, dev) <= 0.0:
            return
        med = sm.setdefault("med", {})
        med["strain"] = round(clamp(float(med.get("strain", 0.0)) + STRAIN_H * max(0.0, float(dtc)) / GAME_HOUR), 4)

    # -- the bench's own work -----------------------------------------------------------------------------------------
    def work(self, H, hive, dev, dtc, now):
        st = dev.setdefault("st", {})
        mgr = H.s.npcs
        occ = dev.get("occ") or []
        prog = dev.get("prog")
        if not isinstance(prog, list) or len(prog) != len(occ):
            prog = dev["prog"] = [0.0] * len(occ)
        h = max(0.0, float(dtc)) / GAME_HOUR
        pw = _power(hive, dev)
        on = False
        made = 0
        for slot, nid in enumerate(occ):
            if not nid:
                prog[slot] = 0.0
                continue
            n = mgr.active.get(nid)
            if n is not None:
                ah = n.d.get("ahold") or {}
                eff = float(ah.get("eff", 1.0)) if ah.get("dev") == dev["id"] else 0.0
            else:
                med = (mgr.index.get(nid) or {}).get("med") or {}
                eff = 1.0 - 0.5 * clamp(float(med.get("strain", 0.0)))
            eff *= pw
            if eff <= 0.0:
                continue
            on = True
            prog[slot] = float(prog[slot]) + eff * h / PART_H
            k = int(prog[slot])
            if k:
                prog[slot] -= k
                made += k
            prog[slot] = round(prog[slot], 4)
        tray = int(st.get("tray", 0) or 0)
        if made:
            dev["made"] = int(dev.get("made", 0)) + made
            if not tray:
                dev["tray_t"] = round(now, 1)
            tray += made
        if tray >= TRAY_MAX or (tray > 0 and now - float(dev.get("tray_t", now)) >= DELIVER_H * GAME_HOUR):
            self._deliver(H, hive, dev, tray, now)
            tray = 0
        tray = min(TRAY_MAX, tray)
        changed = tray != int(st.get("tray", 0) or 0) or on != bool(st.get("on"))
        st["tray"] = tray
        st["on"] = on
        return changed

    def _parts(self, dev, k):
        """k parts as item stacks: the bench's mix, seeded by the bench and its count."""
        rng = random.Random(hash64(dev.get("id"), int(dev.get("made", 0)), "loom-parts"))
        counts = {}
        tot = sum(w for _, w in PARTS)
        for _ in range(int(k)):
            r = rng.random() * tot
            for key, w in PARTS:
                r -= w
                if r <= 0:
                    break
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
        the vault).  The hive counts them now.  [] when the tray is empty."""
        try:
            return self._collect(H, hive, dev)
        except Exception:
            errors.report("the Labor Loom: a tray taken", who=(dev or {}).get("id"))
            return []

    def _collect(self, H, hive, dev):
        st = dev.setdefault("st", {})
        k = int(st.get("tray", 0) or 0)
        if k <= 0:
            return []
        items = self._parts(dev, k)
        st["tray"] = 0
        dev.pop("tray_t", None)
        self._count(hive, k)
        H.devices.touch(dev)
        return items

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        prog = dev.get("prog")
        if isinstance(prog, list) and 0 <= slot < len(prog):
            prog[slot] = 0.0

    # -- the panel ----------------------------------------------------------------------------------------------------
    def vitals(self, H, dev, slot, n, sm):
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        return {"strain": round(clamp(float(med.get("strain", 0.0))), 2), "made": int(dev.get("made", 0))}


def collect(H, hive, dev):
    """Module-level shorthand for alien_mind: the loom's tray, as items to carry (see Loom.collect)."""
    k = KINDS.get("loom")
    return k.collect(H, hive, dev) if isinstance(k, Loom) else []
