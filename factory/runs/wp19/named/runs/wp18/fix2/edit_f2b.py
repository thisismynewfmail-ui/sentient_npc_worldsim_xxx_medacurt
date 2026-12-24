"""Finding 2, tidied: the layouts' counts kept beside the odd ones, no function attributes, generator v2's build guarded."""
import sys
p = sys.argv[1]
s = open(p, encoding="utf-8").read()

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:120])
    s = s.replace(old, new)

rep('''# a kind and facing whose devices on real blueprints do not all have the same layout (judge: none)
ODD_LAYOUTS = []


def blueprint_layouts(blueprints):
    """{kind: {facing: [g, ...]}}: every different static g (integration 3.8, Devices.geometry) among the devices of these
    blueprints [(generator, size, blueprint)] - each device made as a hive's is, by the server's own Devices.make (where it
    holds each slot's body: a dynamo's walkers on the blueprint's `walk` cells, a kind's body_at for the rest), the hive
    turned each of its four ways; and how many devices that is."""
    import hollowstand as HS
    from sentient.hollow import stamp as ST
    H, out, n = HS.stand_h(), {}, 0
''', '''# how many devices of real blueprints the layouts below were read from, by generator; and every layout that is not its kind's
# and facing's one (none)
LAYOUTS, ODD_LAYOUTS = {}, []


def blueprint_layouts(blueprints):
    """{kind: {facing: [g, ...]}}: every different static g (integration 3.8, Devices.geometry) among the devices of these
    blueprints [(generator, size, blueprint)] - each device made as a hive's is, by the server's own Devices.make (where it
    holds each slot's body: a dynamo's walkers on the blueprint's `walk` cells, a kind's body_at for the rest), the hive
    turned each of its four ways; and how many devices that is."""
    import hollowstand as HS
    from sentient.hollow import devices as HD
    from sentient.hollow import stamp as ST
    HD.load_kinds()
    H, out, n = HS.stand_h(), {}, 0
''')
rep('''    has a hub, gut, spire or wheel centre). One g a kind and facing whatever the hive (ODD_LAYOUTS); main() holds generator
    v2's own hive against it."""
    from sentient.hollow import devices as HD
''', '''    has a hub, gut, spire or wheel centre). One g a kind and facing, whatever the hive (hold_against_v2: generator v2's)."""
    from sentient.hollow.hive_gen import build_hive
    real, LAYOUTS["v1"] = blueprint_layouts([(1, size, build_hive(4242, "labor", size)) for size in ("small", "medium", "large")])
    from sentient.hollow import devices as HD
''')
rep('''        for f, gs in sorted(v1_layouts().get(k, {}).items()):
''', '''        for f, gs in sorted(real.get(k, {}).items()):
''')
rep('''def v1_layouts():
    """blueprint_layouts of v1's generator, its three sizes (made once)"""
    if not hasattr(v1_layouts, "got"):
        from sentient.hollow.hive_gen import build_hive
        v1_layouts.got, v1_layouts.n = blueprint_layouts([(1, size, build_hive(4242, "labor", size)) for size in ("small", "medium", "large")])
    return v1_layouts.got


def v2_layouts(geo):
    """generator v2's small hive held against the layouts the browser is shown (geo): how many devices, the odd ones"""
    from sentient.hollow.hive_gen2 import build_hive2
    got, n = blueprint_layouts([(2, "small", build_hive2(7, "harvest", "small", blocks=False))])
    ODD_LAYOUTS.extend("%s f%s %s (generator v2)" % (k, f, g) for k in geo for f in "0123" for g in got.get(k, {}).get(f, ["none"]) if g != geo[k].get(f))
    return n
''', '''def hold_against_v2(geo):
    """The layouts the browser is shown (geo) against generator v2's own small hive: every device there has its kind's."""
    from sentient.hollow.hive_gen2 import build_hive2
    real, LAYOUTS["v2"] = blueprint_layouts([(2, "small", build_hive2(7, "harvest", "small", blocks=False))])
    ODD_LAYOUTS.extend("%s f%s %s (generator v2)" % (k, f, g) for k in geo for f in "0123" for g in real.get(k, {}).get(f, ["none"]) if g != geo[k].get(f))
''')
rep('''        nv2 = v2_layouts(data["geo"])            # (this process idle otherwise: generator v2's hive built beside the runs)
''', '''        try:
            hold_against_v2(data["geo"])         # (built beside the runs: this process is idle otherwise)
        except Exception as e:
            check(False, "generator v2's small hive builds and its devices are made (%r)" % (e,))
''')
rep('''        res["layouts"] = {"v1": v1_layouts.n, "v2": nv2}
''', '')
rep('''        check(not ODD_LAYOUTS and min(res["layouts"].values()) > 100, "... that g one a kind and facing on every device of real blueprints (Devices.make: "
              "%(v1)d of v1's hives in three sizes, %(v2)d of generator v2's small one, turned four ways)" % res["layouts"] + " (%s)" % ODD_LAYOUTS[:3])
''', '''        check(not ODD_LAYOUTS and LAYOUTS.get("v1", 0) > 400 and LAYOUTS.get("v2", 0) > 200, "... one g a kind and facing on every device of real blueprints "
              "(Devices.make: %s of v1's hives in three sizes, %s of generator v2's small one, each turned four ways) (%s)"
              % (LAYOUTS.get("v1"), LAYOUTS.get("v2"), ODD_LAYOUTS[:3]))
''')
rep('''// (DATA.geo: g.sc) - from the tile the server sends today (no g: the kind's own seats place her) and from one with its g
''', '''// (DATA.geo's sc) - from the tile the server sends today (no g: the kind's own seats place her) and from one with its g
''')
open(p, "w", encoding="utf-8").write(s)
