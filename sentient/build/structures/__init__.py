"""The cultural structure library (generation 3): every building of a generation-3 world.

build_structure(spec) is what city_engine.plot_blueprint calls for a spec with "gen": 3.  The spec names its archetype
("arch", catalogue.ARCHETYPES) - or a legacy kind (and store) mapped onto one - and the engine (engine.py) builds it in its
culture's design language (style.py).  Every design is checked with the movement rules NPC navigation uses before it is
accepted (validate.py); one that fails is built again with a simpler massing, and as a last resort by the generation-2
engines, so a town never gets a building its people cannot use.  STATS counts how often that happens (tests keep it at 0).

Open places and the special works of generation 2 (plazas, fields, gardens, graveyards, camps, mines, docks, windmills,
watermills, lighthouses, crypts, shrines, watchtowers, deep halls, pagodas, market halls of stalls) keep their builders:
they are not buildings of rooms, and they already are what they are.
"""
import traceback

STATS = {"built": 0, "retried": 0, "fallback": 0, "errors": []}

GEN2_KINDS = {"plaza", "graveyard", "field", "camp", "garden", "mine", "docks", "windmill", "watermill", "lighthouse", "crypt",
              "shrine", "watchtower", "deep_hall", "pagoda", "market_hall", "warehouse_big", "cathedral", "longhall", "bank_hq"}
# (towers of flats keep the generation-2 corridor builder until the library has flats of its own)
GEN2_TOWER_KINDS = {"apartment", "hotel"}


def _gen2(spec):
    from ..house_engine import build_house
    from ..mega import build_mega, MEGA_KINDS
    s = dict(spec)
    s["gen"] = 2
    s.pop("arch", None)
    if s.get("headroom") and s.get("floors"):
        # (a generation-2 tower in a generation-3 town stays under the top of the world too)
        s["floors"] = max(1, min(int(s["floors"]), (int(s["headroom"]) - 16) // 4))
    if s.get("kind") in MEGA_KINDS:
        return build_mega(s)
    return build_house(s)


def archetype_of(spec):
    from . import catalogue as C
    a = C.get(spec.get("arch")) if spec.get("arch") else None
    if a is None:
        a = C.default_for(spec.get("kind"), spec.get("store_id"))
    return a


def _gen2_checked(spec):
    """A generation-2 work in a generation-3 town, checked like everything else: the old builders (frozen for the worlds
    made with them) fail for a few seeds (a mine whose foreman's cart cannot be reached), so a generation-3 town asks again
    with the next seed until the work is usable - deterministically, so every worker builds the same."""
    from . import validate as V
    open_air = spec.get("kind") in ("plaza", "field", "camp", "garden", "graveyard")
    stations = list(spec.get("stations") or [])
    bp = None
    for k in range(8):
        s = dict(spec, seed=int(spec.get("seed", 1)) + k * 7919) if k else spec
        bp = _gen2(s)
        if s.get("ruined"):
            return bp
        if open_air and not any(a["kind"] == "door" for a in bp.anchors):
            errs = []
            placed = {a.get("station") for a in bp.anchors if a["kind"] == "station"}
            errs = ["station %s missing" % st for st in stations if st not in placed]
        else:
            errs = V.check(bp, stations)
        if not errs:
            if k:
                STATS["retried"] += 1
            return bp
    STATS["fallback"] += 1
    return bp


# a megastructure that cannot stand on its lot (too small, too low under the sky) gives way to the work that serves the
# same end: a square, a keep, a garden, an office tower
MEGA_FALLBACK = {"stadium": {"kind": "plaza"}, "castle": {"kind": "barracks", "arch": "stone_keep"}, "biodome": {"kind": "garden"},
                 "grand_arch": {"kind": "plaza"}, "sky_needle": {"kind": "office", "arch": "office_block"}}


def _build_mega3(spec, arch):
    from .megas3 import build as build_mega3
    from .engine import BuildFailed
    from .style import style_for
    from . import validate as V
    style = style_for(spec.get("culture", "hearth"))
    ruined = bool(spec.get("ruined"))
    sp = dict(spec)
    sp.pop("ruined", None)
    stations = list(sp.get("stations") or arch.stations or [])
    for k in range(4):
        s2 = dict(sp, seed=int(sp.get("seed", 1)) + k * 7919) if k else sp
        try:
            eng, bp = build_mega3(s2, arch, style)
        except BuildFailed as e:
            if len(STATS["errors"]) < 20:
                STATS["errors"].append("%s %s: %s" % (arch.id, spec.get("culture"), e))
            break
        except Exception:
            if len(STATS["errors"]) < 20:
                STATS["errors"].append("%s %s\n%s" % (arch.id, spec.get("culture"), traceback.format_exc()))
            continue
        errs = V.check(bp, stations)
        if errs:
            if len(STATS["errors"]) < 20:
                STATS["errors"].append("%s %s %dx%d: %s" % (arch.id, spec.get("culture"), eng.w, eng.d, "; ".join(errs[:3])))
            continue
        STATS["built"] += 1
        if k:
            STATS["retried"] += 1
        if ruined:
            from ..ruins import collapse
            collapse(bp, eng.rng, max(1, bp.top))
        return bp
    STATS["fallback"] += 1
    fb = dict(spec)
    fb.pop("arch", None)
    fb.pop("stations", None)
    fb.update(MEGA_FALLBACK.get(arch.builder, {"kind": "plaza"}))
    if fb.get("kind") in ("plaza", "garden"):
        fb.pop("arch", None)
        return _gen2_checked(fb)
    return build_structure(fb)


def build_structure(spec):
    kind = spec.get("kind")
    if spec.get("arch"):
        from . import catalogue as C
        a0 = C.get(spec["arch"])
        if a0 is not None and a0.builder:
            return _build_mega3(spec, a0)
    if kind in GEN2_KINDS or (kind in GEN2_TOWER_KINDS and not spec.get("arch")):
        return _gen2_checked(spec)
    from .engine import StructureEngine, BuildFailed
    from .style import style_for
    from . import validate as V
    arch = archetype_of(spec)
    style = style_for(spec.get("culture", "hearth"))
    ruined = bool(spec.get("ruined"))
    sp = dict(spec)
    sp.pop("ruined", None)
    stations = list(sp.get("stations") or arch.stations or [])
    for attempt, massing in enumerate((None, "rect", "rect1")):
        s2 = sp
        if massing == "rect1":
            s2 = dict(sp, floors=1)
            massing = "rect"
        try:
            eng = StructureEngine(s2, arch, style, massing_kind=massing)
            bp = eng.build()
        except Exception:
            if len(STATS["errors"]) < 20:
                STATS["errors"].append("%s %s %s\n%s" % (arch.id, spec.get("culture"), massing, traceback.format_exc()))
            continue
        errs = V.check(bp, stations)
        if errs:
            if len(STATS["errors"]) < 20:
                STATS["errors"].append("%s %s %s %dx%d: %s" % (arch.id, spec.get("culture"), eng.massing_kind, eng.w, eng.d,
                                                               "; ".join(errs[:3])))
            continue
        STATS["built"] += 1
        if attempt:
            STATS["retried"] += 1
        if ruined:
            from ..ruins import collapse
            collapse(bp, eng.rng, max(1, bp.top))
        return bp
    STATS["fallback"] += 1
    s = dict(spec)
    if s.get("kind") not in ("house", "shack", "farmhouse", "manor", "shop", "workshop", "tavern", "temple", "townhall", "library",
                             "school", "clinic", "bank", "exchange", "guardhouse", "guildhall", "music_hall", "barn", "warehouse",
                             "cafe", "noodle", "arcade", "konbini", "museum", "lodge", "apartment", "office", "hospital",
                             "barracks", "factory", "palace", "stables"):
        s["kind"] = arch.kind if arch.kind in ("house", "shop", "workshop") else "house"
    return _gen2(s)
