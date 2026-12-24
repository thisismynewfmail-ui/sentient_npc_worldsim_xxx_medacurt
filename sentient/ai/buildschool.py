"""What the builders of a town know before they put up anything of their own: how its streets look (buildmind.StyleNet) and how its houses are made
(buildmind3.ArchitectNet), learned off every building that stands there.

For a village that is a moment; for a city six seconds of arithmetic, and the world must not stand still for it.  So it is learned in a process of its own
(sim/towns.py schooled) from the first time a town has something to build, and nobody there starts on anything until it is done.
"""
from ..core.rng import hash64
from . import buildmind as BM
from . import buildmind3 as BM3

KINDS = ("house", "shop", "workshop", "tavern", "manor", "shack", "farmhouse", "cafe", "noodle", "konbini", "lodge", "clinic", "school", "library", "bank", "guildhall")


def style(t, seed, floors, plan=None):
    """The town's StyleNet.  floors: {plot: how many storeys what stands there has}."""
    sn = BM.StyleNet(seed=hash64(seed, "style", t["id"]) & 0xffff)
    try:
        from ..build.palettes import palette
        plan = plan or _plan(t, seed)
        samples = []
        for i, pl in enumerate(plan["plots"]):
            spec = pl.get("spec") or {}
            if spec.get("kind") not in KINDS:
                continue
            pal = palette(spec.get("culture", "hearth"), spec.get("tier", 1), spec.get("variant", 0), spec.get("tech", 0.5))
            tgt = BM.style_target(dict(spec, floors=floors.get(i, 1)), None, pal)
            dist = pl.get("district") or "residential"
            dist = "commercial" if dist == "plaza" else dist
            samples.append((BM.style_input(spec.get("culture", "hearth"), dist, spec.get("tier", 1)), tgt))
        sn.train(samples, epochs=25, seed=hash64(seed, "styletrain", t["id"]) & 0xffff)
    except Exception as ex:                                     # a town without a plan keeps an untrained eye
        print("style net for %s: %s" % (t["id"], ex))
    return sn


def architect(t, seed, plan=None):
    """The town's ArchitectNet (generation 3 on)."""
    a = BM3.ArchitectNet(seed=hash64(seed, "architect", t["id"]) & 0xffff)
    try:
        BM3.train_architect(a, t, plan or _plan(t, seed), hash64(seed, "archtrain", t["id"]) & 0xffff)
    except Exception as ex:                                     # an untrained eye still designs, only less sure
        print("architect net for %s: %s" % (t["id"], ex))
    return a


def _plan(t, seed):
    from ..build.city_engine import plan_town
    return plan_town(t, seed)


def school(t, seed, floors, both):
    """(In the process of its own.)  (style, architect or None), as they are saved."""
    plan = None
    try:
        plan = _plan(t, seed)
    except Exception:
        pass
    return style(t, seed, floors, plan).to_json(), architect(t, seed, plan).to_json() if both else None


__all__ = ["style", "architect", "school"]
