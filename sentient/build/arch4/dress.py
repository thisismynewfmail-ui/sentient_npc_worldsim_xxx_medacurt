"""The works other builders raise - squares, mills, mines, docks, the megastructures - in a generation-4 town: their furniture and
lamps become the people's own (interior.py), their roof stairs turn at the corners.  Their shape is their builder's."""
import random

from ...world import blocks as B, kit as K
from ..blueprint import PH_ROOF
from ..structures import archetype_of
from . import interior, roofs4
from .language import SCHEMES, style_for


class _Shim:
    """What interior.py asks of an engine, for a finished blueprint."""

    def __init__(self, bp, spec):
        self.bp, self.spec = bp, spec
        self.arch = archetype_of(spec)
        self.style = style_for(spec.get("culture", "hearth"))
        self.cult = spec.get("culture", "hearth")
        self.tier = max(0, min(4, int(spec.get("tier", 1))))
        self.tech = float(spec.get("tech", 0.5))
        self.base = int(bp.meta.get("base") or 0)
        lst = SCHEMES.get(self.style.c, SCHEMES["hearth"])[self.tier]
        self.scheme = lst[(int(spec.get("seed", 1)) * 2654435761 >> 7) % len(lst)]
        self.v = K.variant(self.style.c, self.tier)


def other(bp, spec):
    """Dress a blueprint of an older builder for a generation-4 town (in place); what fails leaves it as it was."""
    if bp is None or spec.get("ruined"):
        return bp
    e = _Shim(bp, spec)
    keep = dict(bp.blocks)
    anchors = [dict(a) for a in bp.anchors]
    rng = random.Random(int(spec.get("seed", 1)) * 104729 + 11)
    try:
        rooms = [(r.get("floor", 0), r["y"] - 1, None, r["name"], {(x, z) for x in range(r["x0"], r["x1"] + 1) for z in range(r["z0"], r["z1"] + 1)}) for r in bp.rooms]
        interior._translate(e, rooms, rng)
        for c, v in list(bp.blocks.items()):                       # the furniture of the open air: posts, tubs, statues
            n = OUT.get(v[0])
            if n and (n[0] not in K.BY_KIND or not K.BY_KIND[n[0]]["tall"] or not (bp.get(c[0], c[1] + 1, c[2]) or 0)):
                bp.blocks[c] = (B.KIT_ID[n[0]], K.meta(v[1] & 3, e.v if n[1] is None else n[1]), v[2])
        from ..structures import validate as V
        if any(a["kind"] == "door" for a in anchors):
            was, _ = _errs(V, keep, bp, anchors)
            now, _ = V.walk(bp)
            if len(now) > len(was):
                raise ValueError("; ".join(now[:2]))
        roofs4.turn_stairs(bp)
    except Exception as ex:                                       # noqa: BLE001 - an old work undressed is still a work
        from . import _note
        _note("dress %s %s: %r" % (spec.get("kind"), spec.get("culture"), ex))
        bp.blocks.clear()
        bp.blocks.update(keep)
        bp.anchors[:] = anchors
    bp._ordered = None
    bp.meta["gen"] = 4
    return bp


def _errs(V, keep, bp, anchors):
    now_b, now_a = dict(bp.blocks), list(bp.anchors)
    bp.blocks.clear()
    bp.blocks.update(keep)
    bp.anchors[:] = anchors
    try:
        return V.walk(bp)
    finally:
        bp.blocks.clear()
        bp.blocks.update(now_b)
        bp.anchors[:] = now_a


OUT = {B.bid("street_lamp"): ("street_light", None), B.bid("statue"): ("monument", None), B.bid("gravestone"): ("grave", None), B.bid("planter"): ("flower_tub", 6),
       B.bid("banner"): ("banner_long", 4)}
assert PH_ROOF
