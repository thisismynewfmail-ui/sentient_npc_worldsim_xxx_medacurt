"""The Lithic Cocoon (docs/hollow.md "cocoon"): an upright back-shell of ribbed amber resin and chitin rooted to the
floor by its tendrils, rising into a horned tower beyond each arm and a spine crowned with chitin spurs behind her head.
She stands before it in the open, clothed, her face and her front free, held by bands of its resin grown out of the tracks
on its flanks - low round her hips, round her shins and round each upper arm.  The resin leaches calcium and minerals out
of her bones, and over the days crystal clusters bud from the shell's flanks, towers and crown and grow into geodes that a
Wright cracks off: large gems.

Rates are per game hour (GAME_HOUR = 50 clock seconds), applied in closed form over dtc / GAME_HOUR, so one
background step of a game day lands where a day of seconds does.

* Her bone.  med.bone falls 0.03 an hour while she is held, down to a floor of 0.6.  From sound bone it reaches the
  Cantor's 0.72 (rotation to a cradle) in about 9 hours and the floor in about 13.  n.body.bone follows med.bone
  (Body.hit: below 1 a blow or a fall breaks a bone more easily; Body.tick: it comes back by itself at about 0.05 a
  game day, faster in a Hush Cradle).
* Hypercalcaemia: the leached calcium in her blood, h = (1 - bone) / 0.25, capped at 1.
  - Nausea is held at least at 0.35 * h.
  - Thirst rises 0.03 * h an hour (the cocoon feeds her: it stays below FED_MAX).
  - Energy drains 0.012 * h an hour.
* The geodes.  st.grow rises from 0 to 1 over 48 game hours of a held woman: a third as fast once her bone is at the
  floor (little left to take), and not at all while it stands empty.  The growth is the shell's, so it carries over
  from one woman to the next.  st.cr, the crystal count 0..9, grows with it.
* crack(H, hive, dev, by=None) -> list of item dicts.  A Wright cracks ripe geodes (grow >= 0.5) off the shell: 1 + 3
  * (grow - 0.5) / 0.5 gems and a little luck (1 at 0.5, 4 at full growth), drawn from emerald, sapphire, ruby and
  diamond (existing item keys only).  Diamond's share grows with the growth, from 4 % to about 17 %.  The gems go to
  the hive's vaults (logistics.store), with fx hollow_crack {pos}; st.grow and st.cr go back to 0, hive stats geodes
  rise by the number of gems, and the woman held to the shell hears it: the "crack" event at her next tick.  Far
  from the player's sight a hive with a Wright cracks a fully grown cocoon by itself.
* ripe(dev) (a method, and a module-level shorthand for alien_mind): the shell's geodes are fully grown (grow >= 0.95) -
  what a Wright of the hive waits for before it cracks them (the background cracks a full shell, grow 1.0, by itself).
* Cut out (on_free, any way but the hive's own transfer): her bands are cut and the ripe geodes (grow >= 0.5) fall as
  item entities at the device's stand, free for whoever cut her out.
* needs_power False: the resin bands hold without power, and a power failure frees nobody from them.  The free action
  is "Cut her out" (8 s): through the bands.
* The panel: vitals {"bone", "growth"}, snap {"grow", "cr"}, st {"grow", "cr"}.
"""
import random

from ..core import errors
from ..core.rng import clamp, hash64
from ..items import items as I
from ..life.memory import GAME_HOUR
from .devices import register, KINDS
from . import dev_basic
from .dev_cradle import (OUT_BODY, BONE_FLOOR, f_, med_of, sm_med, drift, mirror, settle, fresher, since, stamp, unseen,
                         has_caste, fx, shown, occupied)

LEACH = 0.03               # med.bone an hour while held ...
FLOOR = BONE_FLOOR         # ... down to this
HYPER_SPAN = 0.25          # bone lost by which the leached calcium is at its worst
NAUSEA = 0.35              # nausea held at least this at the worst
THIRST = 0.03              # thirst an hour at the worst
TIRE = 0.012               # energy an hour at the worst
GROW_H = 48.0              # game hours of a held woman: the geodes from nothing to full
STARVED = 1.0 / 3.0        # the pace once her bone is at the floor
RIPE = 0.5                 # a Wright cracks them from here
FULL = 0.95                # ... and waits for them to be grown this far (ripe)
CRACK_GEMS = (("gem_emerald", 4.0, 0.0), ("gem_sapphire", 4.0, 0.0), ("gem_ruby", 4.0, 0.0), ("gem_diamond", 0.5, 2.0))


def hyper(bone):
    """How much leached calcium she carries (0..1): the hypercalcaemia."""
    return clamp((1.0 - f_(bone, 1.0)) / HYPER_SPAN)


def geodes(dev, grow, rng=None):
    """The gems ripe geodes of this growth break into (a list of item dicts, one per gem kind, n gems)."""
    grow = clamp(f_(grow))
    if grow < RIPE:
        return []
    rng = rng or random.Random(hash64(dev.get("id"), "geode", int(dev.get("out", 0) or 0)))
    k = (grow - RIPE) / (1.0 - RIPE)
    count = 1 + int(3.0 * k + rng.random() * 0.999)
    count = min(4, count)
    pool = [(key, w + dw * k) for key, w, dw in CRACK_GEMS if key in I.ITEMS]
    if not pool:
        return []
    got = {}
    for _ in range(count):
        r = rng.random() * sum(w for _, w in pool)
        for key, w in pool:
            r -= w
            if r <= 0:
                break
        got[key] = got.get(key, 0) + 1
    return [I.make(key, n) for key, n in sorted(got.items())]


@register
class Cocoon(dev_basic.Cocoon):
    med_drift = True
    needs_power = False        # the resin holds

    def st0(self, dev):
        return {"grow": 0.0, "cr": 0}

    # -- an occupant in the world -------------------------------------------------------------------------------------
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        since(dev, slot, n.id, f_(ah.get("t", now), now))
        mirror(n, med_of(n), now)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        if not n.alive or not n.d.get("ahold"):
            return []
        med = med_of(n)
        if fresher(H, n, med):
            settle(H, n, now, now - f_(ah.get("last", now), now))
        b = n.body
        h = max(0.0, f_(dtc)) / GAME_HOUR
        bone = max(FLOOR, b.bone_density() - LEACH * h)       # (the body's own slow mending is outrun by the resin)
        b.bone = bone
        x = hyper(bone)
        if x > 0:
            b.nausea = max(b.nausea, NAUSEA * x)
            b.thirst = min(1.0, b.thirst + THIRST * x * h)
            b.energy = max(0.0, b.energy - TIRE * x * h)
        drift(med, h, OUT_BODY)
        mirror(n, med, now)
        evs = []
        if ah.pop("crack_ev", None):
            evs.append("crack")
        return evs

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Eased (the vital floor: her body is failing): the resin draws nothing from her bones (the body mends them at its
        own pace); her med drifts back as anywhere."""
        if not n.alive or not n.d.get("ahold"):
            return []
        med = med_of(n)
        if fresher(H, n, med):
            settle(H, n, now, now - f_(ah.get("last", now), now))
        drift(med, max(0.0, f_(dtc)) / GAME_HOUR, OUT_BODY)
        mirror(n, med, now)
        return []

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        med = settle(H, n, now, dtc, regen=True)
        b = n.body
        x = hyper(med.get("bone", 1.0))
        if x > 0:
            b.nausea = max(b.nausea, NAUSEA * x)
            b.energy = max(0.0, b.energy - TIRE * x * max(0.0, f_(dtc)) / GAME_HOUR)

    # -- an occupant out of the world ---------------------------------------------------------------------------------
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med = sm_med(sm)
        since(dev, slot, nid, now)
        h = max(0.0, f_(dtc)) / GAME_HOUR
        med["bone"] = round(max(FLOOR, min(1.0, f_(med.get("bone"), 1.0)) - LEACH * h), 6)
        drift(med, h, OUT_BODY)                    # (no mending of the bone in the resin)
        stamp(med, now)

    # -- the shell ----------------------------------------------------------------------------------------------------
    def work(self, H, hive, dev, dtc, now):
        st = dev.setdefault("st", {})
        occ = occupied(dev)
        grow = clamp(f_(st.get("grow")))
        if occ and grow < 1.0:
            bones = []
            for _, nid in occ:
                n = H.s.npcs.active.get(nid)
                if n is not None:
                    bones.append(n.body.bone_density())
                else:
                    bones.append(f_(((H.s.npcs.index.get(nid) or {}).get("med") or {}).get("bone"), 1.0))
            h = max(0.0, f_(dtc)) / GAME_HOUR
            # full pace while there is bone to take (it reaches the floor partway through a long step), a third after
            full = clamp((max(bones) - FLOOR - 0.01) / LEACH, 0.0, h)
            grow = min(1.0, grow + (full + (h - full) * STARVED) / GROW_H)
        st["grow"] = round(grow, 6)
        st["cr"] = min(9, int(grow * 10))
        if grow >= 1.0 and unseen(H, dev) and has_caste(H, hive, "wright"):
            self.crack(H, hive, dev, None, push=False)        # nobody watching: a Wright comes round with its tools
        return shown(dev, {"grow": 0.02, "cr": 0})

    def ripe(self, dev):
        """Are the shell's geodes fully grown - what a Wright of the hive waits for before it cracks them?"""
        try:
            return clamp(f_(((dev or {}).get("st") or {}).get("grow"))) >= FULL
        except Exception:
            return False

    def crack(self, H, hive, dev, by=None, push=True):
        """A Wright cracks the ripe geodes off the shell (grow >= 0.5): the gems to the hive's vaults.  Returns them
        (a list of item dicts; [] when nothing is ripe)."""
        try:
            st = dev.setdefault("st", {})
            items = geodes(dev, st.get("grow"))
            if not items:
                return []
            dev["out"] = int(dev.get("out", 0) or 0) + 1
            try:
                if getattr(H, "logi", None) is not None:
                    H.logi.store(hive, items)
                else:
                    H.deposit(hive, items, 0.0, why="geodes")
            except Exception:
                errors.report("a Hollow device: geodes to the vault", who=dev.get("id"))
            n_gems = sum(int(it.get("n", 1)) for it in items)
            st["grow"] = 0.0
            st["cr"] = 0
            stats = hive.setdefault("stats", {})
            stats["geodes"] = int(stats.get("geodes", 0) or 0) + n_gems
            a = dev["a"]
            pos = [a[0] + 0.5, a[1] + 1.2, a[2] + 0.5]
            fx(H, {"t": "fx", "kind": "hollow_crack", "pos": pos}, pos)
            for _, nid in occupied(dev):
                n = H.s.npcs.active.get(nid)
                if n is not None and (n.d.get("ahold") or {}).get("dev") == dev.get("id"):
                    n.d["ahold"]["crack_ev"] = True     # (her next tick: she hears it, in the shell at her back)
            try:
                H.log("A Wright cracked %d geode%s off a cocoon in %s." % (n_gems, "" if n_gems == 1 else "s", hive.get("name", "a hive")),
                      hive.get("id"))
            except Exception:
                pass
            shown(dev, {"grow": 0.02, "cr": 0})
            if push:
                try:
                    H.devices.touch(dev, now=True)
                except Exception:
                    errors.report("a Hollow device: telling the browsers", who=dev.get("id"))
            return items
        except Exception:
            errors.report("a Hollow device: cracking geodes", who=dev.get("id"))
            return []

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        ht = dev.get("held_t")
        if isinstance(ht, list) and 0 <= slot < len(ht):
            ht[slot] = None
        if how == "transfer":
            return                                    # (the hive eases her out: the bands draw back, the crystals stay whole)
        st = dev.setdefault("st", {})
        items = geodes(dev, st.get("grow"))
        if not items:
            return
        # cut free: the ripe geodes break away and fall at the foot of the shell
        dev["out"] = int(dev.get("out", 0) or 0) + 1
        st["grow"] = 0.0
        st["cr"] = 0
        if n is None and unseen(H, dev) and getattr(H, "logi", None) is not None:
            try:
                H.logi.store(hive, items)            # (cut out far from anyone's sight: the hive gathers them up)
                return
            except Exception:
                errors.report("a Hollow device: geodes gathered", who=dev.get("id"))
        s = dev.get("stand") or dev["a"]
        for it in items:
            for _ in range(int(it.get("n", 1))):
                try:
                    H.s.entities.drop(dict(it, n=1), (s[0] + 0.5, s[1] + 0.6, s[2] + 0.5),
                                      (random.uniform(-0.6, 0.6), 1.5, random.uniform(-0.6, 0.6)))
                except Exception:
                    errors.report("a Hollow device: geodes falling", who=dev.get("id"))
        a = dev["a"]
        pos = [a[0] + 0.5, a[1] + 1.2, a[2] + 0.5]
        fx(H, {"t": "fx", "kind": "hollow_crack", "pos": pos}, pos)

    # -- the panel ----------------------------------------------------------------------------------------------------
    def vitals(self, H, dev, slot, n, sm):
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        bone = n.body.bone_density() if n is not None else f_(med.get("bone"), 1.0)
        return {"bone": round(clamp(bone), 2), "growth": round(clamp(f_((dev.get("st") or {}).get("grow"))), 2)}

    def snap(self, H, dev, slot, n, ah):
        st = dev.get("st") or {}
        return {"grow": round(clamp(f_(st.get("grow"))), 2), "cr": int(f_(st.get("cr")))}


def ripe(dev):
    """Module-level shorthand for alien_mind: a Wright's look at a shell (Cocoon.ripe)."""
    k = KINDS.get("cocoon")
    return k.ripe(dev) if isinstance(k, Cocoon) else False
