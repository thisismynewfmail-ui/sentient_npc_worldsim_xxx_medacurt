"""The architects of generation 4 (docs/generation4.md): the structure library's buildings, dressed.

The bones are generation 3's - an archetype, a massing, storeys, stairs, rooms laid out by flood fill, every stand point proven
reachable (structures/engine.py) - and stay so.  What one sees is new: walls with depth (language.py says how each people
composes a front, facade.py builds it: bays, pilasters, string courses and cornices, framed windows with sills, hoods and
shutters, balconies, shopfronts under awnings with the trade's emblem hung out), roofs with dormers, crestings, chimney pots
and turrets (roofs4.py), and rooms with panelled and papered walls, ceilings, curtains, and furniture of the people's own make
for the class of house it stands in, laid and lived in (interior.py).  Built of the kit's pieces (world/kit.py).

build_structure(spec) is what plot_blueprint calls for a spec with "gen": 4; it answers like structures.build_structure.
"""
import traceback

from ..structures import GEN2_KINDS, GEN2_TOWER_KINDS, _gen2_checked, _build_mega3, archetype_of
from ..structures import validate as V
from ...world.blocks import PLANT_BLOCKS as _PLANT
from . import props

PLANT = frozenset(_PLANT)

STATS = {"built": 0, "retried": 0, "fallback": 0, "errors": []}


def _note(what):
    if len(STATS["errors"]) < 40:
        STATS["errors"].append(what)


def build_structure(spec):
    """A blueprint for a generation-4 plot."""
    bp = _build(spec)
    clip = spec.get("clip")
    if clip:                                      # (a hall squeezed into a row: its eaves stop at the next house's wall)
        # (what lies deep under the street and the neighbours stays: the halls of a deep hall)
        for c in [c for c in bp.blocks if c[1] > -5 and (c[0] < 0 and 3 in clip or c[0] >= bp.w and 1 in clip or c[2] >= bp.d and 2 in clip)]:
            del bp.blocks[c]
    party = spec.get("party")
    if party:                                     # (wall to wall: no buttress, no sill reaches into the house next door - only the eaves lie over it)
        for side, wall, out in ((3, 0, lambda x: x < 0), (1, bp.w - 1, lambda x: x >= bp.w)):
            if side in party:
                top = max([c[1] for c, v in bp.blocks.items() if c[0] == wall and v[0]] or [0])
                for c in [c for c in bp.blocks if out(c[0]) and -5 < c[1] < top - 1]:
                    del bp.blocks[c]
    if not spec.get("ruined"):
        _grounded(bp)
    return bp


def _grounded(bp):
    """Nothing that ought to stand hangs in the air: a pillar against a wall that begins over a door, or over anything open, begins on a
    corbel; a column is carried down to the ground, where the way is free, or is not there."""
    from ...world import blocks as B
    KID, bl = B.KIT_ID, bp.blocks
    wall, free = {KID["pilaster"], KID["buttress"], KID["downpipe"]}, {KID["column"], KID["post"]}      # (a fin up a tower is a pipe)

    def at(c):
        v = bl.get(c)
        return v[0] if v else 0
    kept = {tuple(int(q) for q in a["stand"]) for a in bp.anchors if a.get("stand")}
    for (x, y, z), v in sorted(bl.items(), key=lambda q: q[0][1]):
        if y < 2 or v[0] not in wall and v[0] not in free or at((x, y - 1, z)) or bl.get((x, y, z), (0,))[0] != v[0]:
            continue
        if v[0] in wall:
            if at((x, y + 1, z)) == v[0]:
                bl[(x, y, z)] = (KID["corbel"],) + tuple(v[1:])
            else:
                del bl[(x, y, z)]
            continue
        low = y - 1
        while low >= 1 and not at((x, low, z)) and (x, low, z) not in kept:
            low -= 1
        if low == 0 or at((x, low, z)) and B.SOLID[at((x, low, z))]:
            for q in range(low + 1, y):
                bl[(x, q, z)] = v
        else:
            q = y
            while at((x, q, z)) == v[0]:
                del bl[(x, q, z)]
                q += 1


# what stands there where a great work (great.py) finds no room
LESSER = {"great_tower": "skyscraper", "great_twins": "arcology", "great_spire": "observatory", "great_basilica": "great_temple", "great_cathedral": "great_temple", "great_station": "rail_station",
          "great_ziggurat": "great_temple", "great_tree": "tavern", "great_gate": "noble_palace", "great_wreck": "tavern", "great_colossus": "grand_arch", "great_works": "android_factory", "great_reclaim": "android_recycler", "grand_reclaim": "android_recycler"}


def _unhung(bp):
    """What hangs on a wall that is not there, or from a ceiling that is not."""
    from ...world import blocks as B, kit as K
    out = []
    for (x, y, z), (bid, meta, ph) in bp.blocks.items():
        if bid and B.IS_KIT[bid]:
            m = K.BY_KIND[B.BLOCKS[bid]["kit"]]["mount"]
            if m == "wall":
                dx, dz = ((0, 1), (-1, 0), (0, -1), (1, 0))[meta & 3]
                c = (x + dx, y, z + dz)
            elif m == "ceiling":
                c = (x, y + 1, z)
            else:
                continue
            v = bp.blocks.get(c)
            if not v or not v[0]:
                out.append((x, y, z))
    return out


def _great(spec, arch):
    """One of generation 4's megastructures, walked from top to bottom before it is let in - or None."""
    from . import great, roofs4
    ruined = bool(spec.get("ruined"))
    sp = dict(spec)
    sp.pop("ruined", None)
    stations = list(sp.get("stations") or arch.stations or [])
    for k in range(3):
        try:
            bp, eng = great.build(dict(sp, seed=int(sp.get("seed", 1)) + k * 7919), arch)
        except great.BuildFailed as e:
            _note("%s %s: %s" % (arch.id, spec.get("culture"), e))
            return None
        except Exception as e:                                    # noqa: BLE001
            _note("%s %s: %r" % (arch.id, spec.get("culture"), e))
            continue
        for _ in range(3):                                         # (a rib, a branch, the end of a beam that rests on nothing after all)
            loose = {c for c in V.floating(bp) if bp.blocks[c][0] not in PLANT} | set(_unhung(bp))      # (a belt hangs from its rods: reclaim.py)
            if not loose:
                break
            for c in loose:
                del bp.blocks[c]
        errs = V.check(bp, stations)
        if errs:
            _note("%s %s %dx%d: %s" % (arch.id, spec.get("culture"), eng.w, eng.d, "; ".join(errs[:3])))
            continue
        STATS["built"] += 1
        STATS["retried"] += 1 if k else 0
        roofs4.turn_stairs(bp)
        bp.meta["gen"] = 4
        bp._ordered = None
        if ruined:
            from ..ruins import collapse
            collapse(bp, eng.rng, max(1, bp.top))
        return bp
    STATS["fallback"] += 1
    return None


def _place(spec):
    """A square, a garden, a mill... (places.py), walked before it is let in - or None."""
    from . import places, roofs4
    ruined = bool(spec.get("ruined"))
    sp = dict(spec)
    sp.pop("ruined", None)
    stations = list(sp.get("stations") or [])
    for k in range(4):
        try:
            bp, eng = places.build(dict(sp, seed=int(sp.get("seed", 1)) + k * 7919))
        except Exception:                                         # noqa: BLE001
            _note("%s %s\n%s" % (spec.get("kind"), spec.get("culture"), traceback.format_exc()))
            continue
        for _ in range(3):
            loose = V.floating(bp) + _unhung(bp)
            if not loose:
                break
            for c in loose:
                del bp.blocks[c]
        errs = V.check(bp, stations)
        if errs:
            _note("%s %s (%s) %dx%d: %s" % (spec.get("kind"), spec.get("culture"), eng.extra.get("design"), eng.w, eng.d, "; ".join(errs[:3])))
            continue
        STATS["built"] += 1
        STATS["retried"] += 1 if k else 0
        roofs4.turn_stairs(bp)
        bp.meta["gen"] = 4
        bp._ordered = None
        if ruined:
            from ..ruins import collapse
            collapse(bp, eng.rng, max(1, bp.top))
        return bp
    STATS["fallback"] += 1
    return None


KIN = {"deep_hall": "stone_deep_hall", "bank_hq": "skyscraper"}


def _build(spec):
    from . import dress
    from .places import BUILDERS
    kind = spec.get("kind")
    if spec.get("arch") == "pagoda_temple" and min(int(spec.get("w", 9)), int(spec.get("d", 9))) >= 9:
        bp = _place(dict(spec, kind="pagoda"))
        if bp is not None:
            return bp
    if kind in BUILDERS and not spec.get("arch"):
        bp = _place(spec)
        if bp is not None:
            return bp
    if kind in KIN and not spec.get("arch"):         # (what the planner calls by its trade and the library by its form)
        spec = dict(spec, arch=KIN[kind])
    if spec.get("arch"):
        from ..structures import catalogue as C
        a0 = C.get(spec["arch"])
        if a0 is not None and "great" in a0.tags:
            bp = _great(spec, a0)
            if bp is not None:
                return bp
            a0 = C.get(LESSER.get(a0.id, "grand_arch"))              # (no room for it after all: the older kind of great building)
            spec = dict(spec, arch=a0.id, kind=a0.kind)
            spec.pop("stations", None)
        if a0 is not None and a0.builder:
            return dress.other(_build_mega3(dict(spec, gen=3), a0), spec)
    if kind in GEN2_KINDS and kind not in KIN or (kind in GEN2_TOWER_KINDS and not spec.get("arch")):
        return dress.other(_gen2_checked(spec), spec)
    from .engine import Engine4
    from .language import style_for
    arch = archetype_of(spec)
    style = style_for(spec.get("culture", "hearth"))
    ruined = bool(spec.get("ruined"))
    sp = dict(spec)
    sp.pop("ruined", None)
    stations = list(sp.get("stations") or arch.stations or [])
    for attempt, (massing, plain) in enumerate(((None, False), (None, True), ("rect", False), ("rect", True), ("rect1", True))):
        s2 = dict(sp, floors=1) if massing == "rect1" else sp
        try:
            eng = Engine4(s2, arch, style, massing_kind="rect" if massing == "rect1" else massing)
            eng.plain = plain                    # (a front without its relief: the last thing tried before a simpler shape)
            bp = eng.build()
        except Exception:
            _note("%s %s %s\n%s" % (arch.id, spec.get("culture"), massing, traceback.format_exc()))
            continue
        errs = V.check(bp, stations)
        if not errs and not ruined:
            props.add(bp, V.walk(bp)[1])
        if errs:
            _note("%s %s %s %dx%d%s: %s" % (arch.id, spec.get("culture"), eng.massing_kind, eng.w, eng.d, " plain" if plain else "", "; ".join(errs[:3])))
            continue
        STATS["built"] += 1
        if attempt:
            STATS["retried"] += 1
        if ruined:
            from ..ruins import collapse
            collapse(bp, eng.rng, max(1, bp.top))
        return bp
    STATS["fallback"] += 1
    from ..structures import build_structure as build3
    return build3(dict(spec, gen=3))
