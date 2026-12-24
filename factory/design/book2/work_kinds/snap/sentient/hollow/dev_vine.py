"""The Nutrient Vine (docs/hollow.md "vine"; design 7.12): a thick glistening vine hanging from the ceiling, its pale pods
weeping a grey-green gel into a chitin basin - what the hive's captives eat.  It holds nobody.

st {"pods": 0..1}: the pods refill over REFILL_H game hours; a meal at the basin (serve: a crowned worker the crown walks
here, holds.py) or a bowl carried into a pen (bowl: a Keeper, alien_mind) takes POD of it.  The gel's food values are
the item's (items.py hollow_gel): a meal here is exactly what eating a bowl of it would be.
"""
from ..core import errors
from ..core.rng import clamp
from ..items import items as I
from ..life.memory import GAME_HOUR
from .devices import register, KINDS
from .dev_basic import Vine as _Vine

REFILL_H = 2.0         # game hours for empty pods to fill again
POD = 0.2              # what one meal or one bowl takes


def gel_food():
    """The gel's food values (nutrition, hydration...) from the item registry."""
    d = I.get("hollow_gel") or {}
    return dict(d.get("food") or {"nutrition": 5, "hydration": 7})


@register
class Vine(_Vine):

    def st0(self, dev):
        return {"pods": 1.0}

    def _pods(self, dev):
        st = dev.setdefault("st", {})
        try:
            return clamp(float(st.get("pods", 1.0)))
        except (TypeError, ValueError):
            return 1.0

    def serve(self, H, hive, dev, n):
        """She eats at the basin (a crowned worker walked here): hunger and thirst fall as a bowl of gel would make them.
        True when she was fed; False when the pods are dry."""
        try:
            return self._serve(H, hive, dev, n)
        except Exception:
            errors.report("the Nutrient Vine: a meal", who=getattr(n, "id", None))
            return False

    def _serve(self, H, hive, dev, n):
        if dev is None or n is None or not n.alive:
            return False
        pods = self._pods(dev)
        if pods < POD - 1e-6:
            return False
        n.body.consume(food=gel_food())
        dev["st"]["pods"] = round(max(0.0, pods - POD), 2)
        H.devices.touch(dev)
        return True

    def bowl(self, H, hive, dev):
        """A bowl of gel for a Keeper to carry into a pen (an item instance), or None when the pods are dry."""
        try:
            return self._bowl(H, hive, dev)
        except Exception:
            errors.report("the Nutrient Vine: a bowl", who=(dev or {}).get("id"))
            return None

    def _bowl(self, H, hive, dev):
        if dev is None:
            return None
        pods = self._pods(dev)
        if pods < POD - 1e-6:
            return None
        dev["st"]["pods"] = round(max(0.0, pods - POD), 2)
        H.devices.touch(dev)
        return I.make("hollow_gel", 1)

    def work(self, H, hive, dev, dtc, now):
        pods = self._pods(dev)
        if pods >= 1.0:
            return False
        new = round(min(1.0, pods + max(0.0, float(dtc)) / (REFILL_H * GAME_HOUR)), 3)
        dev["st"]["pods"] = new
        return round(new, 1) != round(pods, 1) or new >= 1.0


def serve(H, hive, dev, n):
    """Module-level shorthand for holds.py: she eats at this vine's basin (see Vine.serve)."""
    k = KINDS.get("vine")
    return k.serve(H, hive, dev, n) if isinstance(k, Vine) else False


def bowl(H, hive, dev):
    """Module-level shorthand for alien_mind: a bowl of gel from this vine, or None (see Vine.bowl)."""
    k = KINDS.get("vine")
    return k.bowl(H, hive, dev) if isinstance(k, Vine) else None
