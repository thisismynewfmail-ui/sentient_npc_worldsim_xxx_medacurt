"""The hive's fixtures - devices that hold nobody (docs/hollow.md "skinvat", "rest", "nexus"; design 7.16):

* the Skin Vat: a face grown for a Mask.  start() begins one (it needs a face the Memory Loom read out: hive["faces"],
  and uses it up); over GROW_H game hours st.grow rises; when it is grown the Mask's record is remasked (units.remask,
  in the people of the hive's nearest town) and it wears a face again (form "mask", integrity 1.0).
* the Rest Niche: rest() mends one of the Hollow standing at a niche.
* the Cantor's Dais: speak() lights its ring of glyphs while the Cantor speaks for the hive (st.glyphs).
"""
import math
import random

from ..core import errors
from ..core.rng import clamp, hash64
from ..life.memory import GAME_HOUR, GAME_DAY
from . import is_hollow
from . import units as U
from .devices import register, KINDS, body_parts
from .dev_basic import SkinVat as _SkinVat, Rest as _Rest, Nexus as _Nexus

GROW_H = GAME_DAY / GAME_HOUR      # a face takes about a game day
MEND_H = 0.25                      # a niche mends this share of a part's hit points per game hour
BLOOD_H = 0.05                     # ... and this share of the blood
NICHE_R = 2.5                      # standing this near a niche (its anchor or its stand) to be mended


def _power(hive, dev):
    if not dev.get("on", True) or dev.get("broken"):
        return 0.0
    return clamp(float(hive.get("power", 1.0)) / 0.2)


def nearest_town(H, hive):
    """The living town nearest the hive (the people its Masks pass among), else the one it grew beside."""
    best = None
    for t in getattr(H.s, "towns", None) or ():
        if t.get("destroyed"):
            continue
        d = math.hypot(t["x"] - hive["x"], t["z"] - hive["z"])
        if best is None or d < best[0]:
            best = (d, t)
    return best[1] if best else H.town(hive.get("near"))


# ====================================================================== the skin vat
@register
class SkinVat(_SkinVat):

    def st0(self, dev):
        return {"grow": 0.0}

    def start(self, H, hive, dev, mask_nid):
        """Begin growing a face for a Mask of this hive: True when it has begun (a face was read out and is used up)."""
        try:
            return self._start(H, hive, dev, mask_nid)
        except Exception:
            errors.report("the skin vat: a face begun", who=mask_nid)
            return False

    def _start(self, H, hive, dev, mask_nid):
        if dev is None or dev.get("mask") or dev.get("broken"):
            return False
        if int(hive.get("faces", 0) or 0) <= 0:
            return False
        sm = H.s.npcs.index.get(mask_nid)
        if not sm or not sm.get("alive") or sm.get("hcaste") != "mask" or mask_nid not in (hive.get("units") or ()):
            return False
        hive["faces"] = int(hive["faces"]) - 1
        dev["mask"] = mask_nid
        dev["mask_t"] = round(H.now(), 1)
        dev.setdefault("st", {})["grow"] = 0.0
        H.devices.touch(dev, now=True)
        H.log("A face began to grow in the skin vat of %s." % hive.get("name", "a hive"), hive.get("id"))
        return True

    def work(self, H, hive, dev, dtc, now):
        st = dev.setdefault("st", {})
        nid = dev.get("mask")
        if not nid:
            if st.get("grow"):
                st["grow"] = 0.0
                return True
            return False
        old = float(st.get("grow", 0.0) or 0.0)
        grow = min(1.0, old + _power(hive, dev) * max(0.0, float(dtc)) / (GROW_H * GAME_HOUR))
        st["grow"] = round(grow, 3)
        if grow >= 1.0:
            try:
                self.finish(H, hive, dev, now)
            except Exception:
                errors.report("the skin vat: a face grown", who=nid)
            dev.pop("mask", None)
            dev.pop("mask_t", None)
            st["grow"] = 0.0
            return True
        return int(grow * 100) != int(old * 100)

    def finish(self, H, hive, dev, now):
        """The face is grown: the Mask wears it - a new name and face among the people of the nearest town."""
        mgr = H.s.npcs
        nid = dev.get("mask")
        sm = mgr.index.get(nid)
        if not nid or not sm or not sm.get("alive"):
            return False                                  # (it died while its face grew: the face is wasted)
        t = nearest_town(H, hive) or {}
        culture = t.get("culture") or "hearth"
        rng = random.Random(hash64(hive.get("seed", 0), "skinvat", nid, int(now)))
        n = mgr.active.get(nid)
        d = n.d if n is not None else mgr.load_record(nid)
        if d is None:
            return False
        U.remask(rng, d, culture, H.s.seed, now)
        h = d.setdefault("hollow", {})
        h["form"] = "mask"
        h.setdefault("mask", {})["integrity"] = 1.0
        d["app_v"] = int(d.get("app_v", 0) or 0) + 1
        sm["name"], sm["first"] = d.get("name"), d.get("first")
        if n is not None:
            H.s.app.broadcast({"t": "npc_look", "id": nid, "app": n.appearance()})
        else:
            mgr._write(d)
        H.s.app.broadcast({"t": "fx", "kind": "hollow_mask", "id": nid})
        H.log("A Mask of %s wears a new face: %s." % (hive.get("name", "a hive"), d.get("name")), hive.get("id"))
        return True


# ====================================================================== the rest niches
@register
class Rest(_Rest):

    def rest(self, H, n, dtc):
        """One of the Hollow standing at a rest niche of its hive mends over dtc clock seconds (its parts' hit points,
        its bleeding, its blood).  Returns how much was mended (0: nothing, or not at a niche)."""
        try:
            return self._rest(H, n, dtc)
        except Exception:
            errors.report("a rest niche", who=getattr(n, "id", None))
            return 0.0

    def _rest(self, H, n, dtc):
        if n is None or not is_hollow(n) or not n.alive:
            return 0.0
        hive = H.hive_of(n)
        if hive is None or not self._at_niche(H, hive, n):
            return 0.0
        h = max(0.0, float(dtc)) / GAME_HOUR
        b = n.body
        mended = 0.0
        for _, p in body_parts(b):
            if p["hp"] < p["max"]:
                add = min(p["max"] - p["hp"], p["max"] * MEND_H * h)
                p["hp"] += add
                mended += add
            if p.get("bleed", 0.0) > 0:
                p["bleed"] = max(0.0, p["bleed"] * max(0.0, 1.0 - 4.0 * h) - 0.05 * max(0.0, float(dtc)))
        if b.blood < b.blood_max:
            add = min(b.blood_max - b.blood, b.blood_max * BLOOD_H * h)
            b.blood += add
            mended += add / 100.0
        return round(mended, 3)

    def _at_niche(self, H, hive, n):
        for dev in H.devices.devices_of(hive, "rest"):
            for c in (dev.get("a"), dev.get("stand")):
                if c and math.hypot(n.pos[0] - (c[0] + 0.5), n.pos[2] - (c[2] + 0.5)) <= NICHE_R and abs(n.pos[1] - c[1]) <= 2.5:
                    return True
        return False


# ====================================================================== the Cantor's dais
@register
class Nexus(_Nexus):

    def st0(self, dev):
        return {"glyphs": 0.0}

    def speak(self, H, hive, dev, on):
        """The Cantor at its dais: the ring of glyphs lights while it speaks for the hive (and dims when it stops)."""
        try:
            return self._speak(H, hive, dev, on)
        except Exception:
            errors.report("the Cantor's dais", who=(dev or {}).get("id"))
            return False

    def _speak(self, H, hive, dev, on):
        if dev is None:
            return False
        st = dev.setdefault("st", {})
        g = 1.0 if on else 0.0
        if st.get("glyphs") == g:
            return False
        st["glyphs"] = g
        H.devices.touch(dev, now=True)
        return True


# ====================================================================== shorthands for alien_mind
def start(H, hive, dev, mask_nid):
    k = KINDS.get("skinvat")
    return k.start(H, hive, dev, mask_nid) if isinstance(k, SkinVat) else False


def rest(H, n, dtc):
    k = KINDS.get("rest")
    return k.rest(H, n, dtc) if isinstance(k, Rest) else 0.0


def speak(H, hive, dev, on):
    k = KINDS.get("nexus")
    return k.speak(H, hive, dev, on) if isinstance(k, Nexus) else False
