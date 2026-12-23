"""The Nutrient Vine (docs/hollow.md "vine"; design 7.12): a thick glistening vine hanging from the ceiling, its pale pods
weeping a grey-green gel into a chitin basin - what the hive's captives eat.  It holds nobody.

st {"pods": 0..1}: the pods refill over REFILL_H game hours - in a factory hive as well as its veins feed them (the
ledger's rate: the water in its lines, the warmth of its deck); a meal at the basin (serve: a crowned worker the crown
walks here, holds.py) or a bowl carried into a pen (bowl: a Keeper, alien_mind) takes POD of it.  The gel's food values
are the item's (items.py hollow_gel): a meal here is exactly what eating a bowl of it would be.

The panel (Vine.controls, CONTROLS 4.4.11): how full its pods hang and what feeds them.  A pod can be squeezed into a bowl
while enough is left for the herd (KEEP) - in a factory hive out of the hive's own gel, never below its care reserve
(economy.take_loot, audit D3).  Nobody can harm it here: it feeds the captives.
"""
from ..core import errors
from ..core.rng import clamp
from ..items import items as I
from ..life.memory import GAME_HOUR
from . import economy as ECO
from . import panel as P
from . import panel_text as T
from .devices import register, KINDS
from .dev_basic import Vine as _Vine
from .dev_cradle import f_
from .panel import Wd as W

REFILL_H = 2.0         # game hours for empty pods to fill again
POD = 0.2              # what one meal or one bowl takes
KEEP = 0.4             # under this the pods are the herd's alone: no bowl for a hand
POD_HUE = "#9fd08a"    # its pods' own glow


def gel_food():
    """The gel's food values (nutrition, hydration...) from the item registry."""
    d = I.get("hollow_gel") or {}
    return dict(d.get("food") or {"nutrition": 5, "hydration": 7})


@register
class Vine(_Vine):

    # -- the panel (CONTROLS 4.4.11) ----------------------------------------------------------------------------------
    controls = P.Controls(
        head=[W.gauge("pods", "Pods", src="st.pods", lo=0, hi=1, dec=2, marks=[(KEEP, "the herd's", 1)],
                      tip="How full its pods hang: a meal or a bowl takes a fifth of them.")],
        tabs={"machine": [
            W.readout("q", "Gel", rows=[("quality", "Its quality", "fn:quality"), ("left", "Meals hanging in it", "fn:left"),
                                         ("full", "Its pods full again in", "fn:full"), ("drawn", "Meals taken from it so far", "fn:drawn")]),
            W.flow("way", "From the wall to the herd",
                   nodes=[{"id": "veins", "label": "the hive's veins", "x": 0.08, "y": 0.3}, {"id": "vine", "label": "the vine", "x": 0.36, "y": 0.6},
                          {"id": "pods", "label": "its pods", "x": 0.64, "y": 0.3}, {"id": "herd", "label": "the herd", "x": 0.92, "y": 0.6}],
                   edges=[{"id": "e1", "a": "veins", "b": "vine", "res": "water"}, {"id": "e2", "a": "vine", "b": "pods", "res": "sap"},
                          {"id": "e3", "a": "pods", "b": "herd", "res": "sap"}], src="fn:way"),
            W.spark("pods_s", "Its pods", src="st.pods", lo=0, hi=1, every=4.0)]},
        verbs=[
            P.Verb("bowl", "loot", label="Squeeze a pod into a bowl", gives=("hollow_gel", 1), effect="take:hollow_gel:1",
                   when=lambda c: None if c.v["pods_n"] >= KEEP - 1e-6 else "Too little left: the herd needs it.",
                   tip="A meal of gel, as the herd eats it.")],
        cos=[P.Cos("pod", "color", "Pod glow", POD_HUE)],
        presets={"Hive": {"pod": POD_HUE}, "Marsh lantern": {"pod": "#e8d070"}},
        logs={"bowl": "A pod was squeezed into a bowl", "dry": "Its pods hang empty", "full": "Its pods hang full again"},
        states={"dry": ("its pods are empty", 1), "fills": ("filling its pods", 0)})

    def lamp(self, H, hive, dev):
        pods = self._pods(dev)
        return None if dev.get("broken") or dev.get("fault") or pods >= 1.0 else "dry" if pods < POD - 1e-6 else "fills"

    def _refill(self, hive, dev):
        """How fast its pods fill (1: in REFILL_H): in a factory hive as the ledger feeds it."""
        return 0.0 if dev.get("broken") else clamp(f_(ECO.rate(hive, dev), 1.0), 0.0, 1.4) if ECO.is_v2(hive) else 1.0

    def vals(self, H, hive, dev, slot, n, sm):
        pods, r = self._pods(dev), self._refill(hive, dev)
        p = dev.get("proc") or {}
        q = f_(((hive.get("eco") or {}).get("study") or {}).get("gel_q"))
        fed = f_(p.get("t"), -1e9)
        return {"pods_n": pods, "left": int(pods / POD + 1e-6), "drawn": int(f_(p.get("n"))),
                "quality": "thin, and it keeps them alive" if q < 0.05 else "thicker: the hive has been tasting it" if q < 0.6
                else "as rich as the hive can make it",
                "full": "they are full" if pods >= 1.0 else "never: nothing feeds it" if r <= 0.01
                else T.held_words((1.0 - pods) * REFILL_H / r * GAME_HOUR),
                "way": {"e": {"e1": round(min(1.0, r), 2), "e2": round(min(1.0, r), 2) if pods < 1.0 else 0.0,
                              "e3": 1.0 if H.now() - fed < 0.1 * GAME_HOUR else 0.0},
                        "n": {"pods": 2 if pods < POD - 1e-6 else 1 if pods < KEEP else 0, "vine": 1 if r < 0.5 else 0}}}

    def do_bowl(self, H, hive, dev, slot, arg, by, conn):
        """A pod into a bowl: its gel comes out of the hive's own stock (economy.take_loot, which may refuse it: all of this
        is put back then).  A v1 hive keeps no ledger of what its captives need, so nobody is offered a bowl there."""
        self._take(H, dev)
        P.logged(H, dev, "bowl", 0)

    def _take(self, H, dev):
        """A meal's worth out of its pods."""
        pods = round(max(0.0, self._pods(dev) - POD), 2)
        dev["st"]["pods"] = pods
        p = dev.setdefault("proc", {})
        p["n"], p["t"] = int(f_(p.get("n"))) + 1, round(H.now(), 1)
        if pods < POD - 1e-6:
            P.logged(H, dev, "dry", 1)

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
        self._take(H, dev)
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
        self._take(H, dev)
        H.devices.touch(dev)
        return I.make("hollow_gel", 1)

    def work(self, H, hive, dev, dtc, now):
        pods = self._pods(dev)
        if pods >= 1.0:
            return False
        new = round(min(1.0, pods + max(0.0, float(dtc)) * self._refill(hive, dev) / (REFILL_H * GAME_HOUR)), 5)
        dev["st"]["pods"] = new
        if new >= 1.0:
            P.logged(H, dev, "full", 0)
        return round(new, 1) != round(pods, 1) or new >= 1.0


def serve(H, hive, dev, n):
    """Module-level shorthand for holds.py: she eats at this vine's basin (see Vine.serve)."""
    k = KINDS.get("vine")
    return k.serve(H, hive, dev, n) if isinstance(k, Vine) else False


def bowl(H, hive, dev):
    """Module-level shorthand for alien_mind: a bowl of gel from this vine, or None (see Vine.bowl)."""
    k = KINDS.get("vine")
    return k.bowl(H, hive, dev) if isinstance(k, Vine) else None
