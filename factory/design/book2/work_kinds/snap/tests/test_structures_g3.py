"""The structure library of generation 3 (sentient/build/structures, city3.py, buildmind3.py):

    python tests/test_structures_g3.py            (about a minute and a half)

  * every civilisation has at least 80 base structures, from shacks to megastructures;
  * every archetype of every civilisation builds, in two sizes, tiers and technologies, and passes the movement rules
    NPC navigation uses: its door can be stood at from the street and every bed, seat, counter (both sides), station and
    store of it reached on foot; every profession block it needs is placed; no block of it floats in the air; and it
    stays under the sky its town leaves above it ("headroom");
  * the megastructures (stadium, castle, biodome, grand arch, sky needle) of every civilisation that raises them, small and
    great, pass the same checks; a stadium has its tiers, seats, gates and a gathering point on the pitch; a castle its
    keep (the lord's household) with the gate's guard post; a sky needle its pod reached by stairs; a megastructure with
    no room on its lot gives way to a work that serves the same end;
  * buildings say what they are: the guard station of the modern world is a police station, its guard post placed;
    stores carry their profession block with a place for the vendor and one for the customer;
  * a ceiling's lamps are laid with the slab they are set into (no hole in a ceiling while the storey above goes up);
  * a generation-3 world plans its towns into named quarters, sets megastructures in its great towns - on blocks merged
    across a street when one block is too small, with that street closed - and every building of every town builds and
    validates, under the top of the world;
  * the town's architects design homes of no more than two storeys for its own crews;
  * technology moves on by itself, with no ages: faster with schools, libraries and a learned neighbour.
"""
import collections
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


MEGAS = ("stadium", "castle", "biodome", "grand_arch", "sky_needle")


def spec_for(a, cult, r, w=None, d=None, tier=None, tech=None, headroom=None):
    from sentient.build.city_engine import STORES
    (wl, wh), (dl, dh) = a.size
    st = list(a.stations) or (list(STORES[a.store]["stations"]) if a.store in STORES else [])
    tech = r.uniform(max(0.0, a.tech[0]), min(1.0, a.tech[1])) if tech is None else tech
    return {"kind": a.kind, "arch": a.id, "culture": cult, "tier": r.randint(0, 4) if tier is None else tier, "tech": tech,
            "variant": r.randint(0, 996), "w": r.randint(wl, wh) if w is None else w, "d": r.randint(dl, dh) if d is None else d,
            "seed": r.randint(1, 2 ** 31 - 1), "gen": 3, "stations": st or None, "name": a.label_for(cult, tech), "store_id": a.store,
            "headroom": headroom or r.choice((40, 56, 72))}


def main():
    from sentient.world import blocks as B
    from sentient.build.structures import build_structure, STATS
    from sentient.build.structures import catalogue as C
    from sentient.build.structures import validate as V
    from sentient.build.blueprint import PH_INTERIOR, PH_FURNISH
    t0 = time.time()

    # ---- the catalogue
    counts = {c: len(C.catalogue_for(c)) for c in C.ALL}
    check(all(n >= 80 for n in counts.values()), "every civilisation has at least 80 base structures %s" % counts)
    check(all(m in C.ARCHETYPES and C.ARCHETYPES[m].builder == m for m in MEGAS), "the megastructures are in the catalogue")

    # ---- every archetype of every civilisation
    fails = collections.Counter()
    ex = {}
    n = 0
    for cult in C.ALL:
        for a in C.catalogue_for(cult):
            if a.builder:
                continue
            for rep in range(2):
                r = random.Random(hash((a.id, cult, rep)) & 0xffffffff)
                spec = spec_for(a, cult, r)
                bp = build_structure(spec)
                n += 1
                errs = V.check(bp, list(spec.get("stations") or []))
                if bp.meta.get("arch") != a.id:
                    errs = ["built as %s" % bp.meta.get("arch")] + errs
                if V.floating(bp):
                    errs.append("%d floating blocks" % len(V.floating(bp)))
                top = max(k[1] for k, v in bp.blocks.items() if v[0])
                if top > spec["headroom"]:
                    errs.append("top %d over the headroom %d" % (top, spec["headroom"]))
                if errs:
                    key = errs[0].split(" at ")[0][:50]
                    fails[key] += 1
                    ex.setdefault(key, "%s %s %dx%d: %s" % (a.id, cult, spec["w"], spec["d"], "; ".join(errs[:2])))
    check(not fails, "%d buildings of the library, every archetype of every civilisation in two sizes, are usable on foot, whole and "
                     "under the sky (%s)" % (n, {k: (v, ex[k]) for k, v in fails.items()}))

    # ---- megastructures
    mfails = []
    seen = collections.Counter()
    for aid in MEGAS:
        a = C.ARCHETYPES[aid]
        (wl, wh), (dl, dh) = a.size
        for cult in C.ALL:
            if not a.allowed(cult):
                continue
            for k, (w, d) in enumerate(((a.min_size[0], a.min_size[1]), (wh, dh))):
                r = random.Random(hash((aid, cult, k)) & 0xffffffff)
                tech = max(a.tech[0], min(a.tech[1], (0.35, 0.9)[k]))
                spec = spec_for(a, cult, r, w=w, d=d, tier=2 + k, tech=tech, headroom=72)
                bp = build_structure(spec)
                errs = V.check(bp, list(a.stations))
                if bp.meta.get("arch") != aid:
                    errs.append("built as %s" % bp.meta.get("arch"))
                fl = V.floating(bp)
                top = max(k_[1] for k_, v in bp.blocks.items() if v[0])
                if fl or top > 72 or errs:
                    mfails.append((aid, cult, w, d, errs[:2], len(fl), top))
                seen[aid] += 1
    check(not mfails, "the megastructures of every civilisation, small and great, are usable on foot, whole and under the sky "
                      "(%d built: %s; failed %s)" % (sum(seen.values()), dict(seen), mfails[:4]))
    r = random.Random(5)
    bp = build_structure(spec_for(C.ARCHETYPES["stadium"], "meridian", r, w=55, d=51, tier=3, tech=0.9, headroom=72))
    seats = [a for a in bp.anchors if a["kind"] == "seat" and a.get("audience")]
    gates = [a for a in bp.anchors if a["kind"] == "door" and a.get("main")]
    steps = sum(1 for v in bp.blocks.values() if v[0] and B.SHAPE[v[0]] == "stairs")
    check(bp.meta.get("tiers", 0) >= 6 and len(seats) >= 60 and gates and steps >= 20 and any(a["kind"] == "gather" for a in bp.anchors)
          and any(v[0] == B.bid("big_screen") for v in bp.blocks.values()),
          "a stadium has its tiers (%s), seats for the crowd (%d), gates, aisles of steps (%d), a screen and a gathering point "
          "on the pitch" % (bp.meta.get("tiers"), len(seats), steps))
    bp = build_structure(spec_for(C.ARCHETYPES["stadium"], "aurelian", r, w=49, d=45, tier=3, tech=0.3, headroom=72))
    check(bp.meta.get("stadium") == "arena" and any(v[0] == B.bid("sand") for (x, y, z), v in bp.blocks.items() if y == 0),
          "the old world's stadium is an arena of sand (%s)" % bp.meta.get("stadium"))
    bp = build_structure(spec_for(C.ARCHETYPES["castle"], "hearth", r, w=47, d=45, tier=3, tech=0.4, headroom=72))
    parts = bp.meta.get("parts") or []
    beds = [a for a in bp.anchors if a["kind"] == "bed" and a.get("slot", 0) < 10]
    rooms = {rm["name"] for rm in bp.rooms}
    check(bp.meta.get("kind") == "palace" and "keep" in parts and len(parts) >= 3 and beds and "guardroom" in rooms
          and any(a["kind"] == "station" and a.get("station") == "guard_post" for a in bp.anchors)
          and any(v[0] == B.bid("water") for v in bp.blocks.values()),
          "a great castle has its moat, a keep with the lord's household (%d beds), %s in its bailey, and the gate's guard post"
          % (len(beds), parts))
    bp = build_structure(spec_for(C.ARCHETYPES["sky_needle"], "neo", r, w=21, d=21, tier=3, tech=0.95, headroom=72))
    _errs, seen_cells = V.walk(bp)
    check(bp.meta.get("needle", 0) >= 24 and max(c[1] for c in seen_cells) >= bp.meta["needle"] + 5
          and any(rm["name"] == "restaurant" for rm in bp.rooms),
          "the sky needle's pod (%s up) is reached on foot by its stairs, its restaurant on top" % bp.meta.get("needle"))
    bp = build_structure(spec_for(C.ARCHETYPES["sky_needle"], "meridian", r, w=17, d=17, tier=3, tech=0.9, headroom=30))
    check(bp.meta.get("arch") == "office_block" and max(k[1] for k, v in bp.blocks.items() if v[0]) <= 30,
          "a sky needle with no sky above its lot gives way to an office tower under it (%s)" % bp.meta.get("arch"))
    for aid, cult, tech in (("biodome", "elder", 0.8), ("grand_arch", "aurelian", 0.4), ("grand_arch", "meridian", 0.92)):
        a = C.ARCHETYPES[aid]
        (wl, wh), (dl, dh) = a.size
        bp = build_structure(spec_for(a, cult, r, w=wh, d=dh, tier=3, tech=tech, headroom=72))
        what = {"biodome": "trees %s, its pond %s" % (bp.meta.get("trees"), bp.meta.get("pond")),
                "grand_arch": "a %s arch %s high" % (bp.meta.get("arch_kind"), bp.meta.get("height"))}[aid]
        ok = bp.meta.get("arch") == aid and ((aid == "biodome" and bp.meta.get("trees", 0) >= 3 and bp.meta.get("pond", 0) >= 6) or
                                            (aid == "grand_arch" and bp.meta.get("arch_kind") == ("twin" if tech > 0.84 else "triumphal")))
        check(ok, "%s (%s): %s" % (a.label_for(cult, tech), cult, what))

    # ---- buildings say what they are
    g = C.ARCHETYPES["guard_station"]
    bp = build_structure(spec_for(g, "meridian", random.Random(3), w=13, d=12, tier=2, tech=0.85))
    check(g.label_for("meridian", 0.85) == "Police Station" and any(a["kind"] == "station" and a.get("station") == "guard_post"
                                                                     for a in bp.anchors),
          "the modern guard station is a police station with its guard post (%s)" % g.label_for("meridian", 0.85))
    bad = []
    for aid in ("bakery", "general_store", "restaurant", "smithy", "apothecary", "jeweler", "barbershop"):
        a = C.ARCHETYPES[aid]
        bp = build_structure(spec_for(a, "hearth", random.Random(7), tier=2, tech=0.5))
        sts = [x for x in bp.anchors if x["kind"] == "station"]
        if not sts or not all(x.get("stand") for x in sts):
            bad.append(aid)
    check(not bad, "stores carry their profession blocks with a place to stand at them (%s)" % (bad or "all"))

    # ---- ceiling lamps are laid with their slab
    lit = holes = 0
    for cult in ("meridian", "neo", "iron"):
        a = C.ARCHETYPES["office_block"]
        bp = build_structure(spec_for(a, cult, random.Random(11), tier=3, tech=0.9))
        for (x, y, z), v in bp.blocks.items():
            if not (v[0] and B.SHAPE[v[0]] == "cube" and B.LIGHT[v[0]] > 0 and y > 1):
                continue
            below = bp.blocks.get((x, y - 1, z))
            side = [bp.blocks.get((x + dx, y, z + dz)) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            slab = sum(1 for q in side if q and q[0] and B.SHAPE[q[0]] == "cube" and not B.LIGHT[q[0]])
            if (below is None or not below[0]) and slab >= 2 and (x, y - 4, z) in bp.blocks:
                lit += 1                                    # (a lamp in a ceiling: open room under it, slab round it)
                holes += v[2] in (PH_INTERIOR, PH_FURNISH)
    check(lit > 0 and holes == 0, "the lamps set into %d ceilings are laid with the slab, not after it (%d late)" % (lit, holes))

    # ---- a generation-3 world's towns
    from sentient.world.genesis import create_world
    from sentient.build.city_engine import plan_town, plot_blueprint
    wm, hist, _ = create_world(4242, 4096, version=3)
    towns = hist.towns
    n_plots = 0
    pfails = []
    quarters = set()
    megas = collections.Counter()
    supers = 0
    closed_ok = True
    for t in towns:
        plan = plan_town(t, 4242)
        quarters.update(d_.get("name") for d_ in plan["districts"] if d_.get("name"))
        for pl in plan["plots"]:
            sp = pl.get("spec")
            if not sp:
                continue
            n_plots += 1
            bp = plot_blueprint(pl)
            errs = V.check(bp, list(sp.get("stations") or [])) if sp.get("kind") not in ("plaza", "field", "graveyard", "garden", "camp") else []
            top = max([k[1] for k, v in bp.blocks.items() if v[0]] or [0])
            if plan["y"] + top >= 128:
                errs.append("over the top of the world (%d + %d)" % (plan["y"], top))
            if errs:
                pfails.append((t["name"], sp.get("arch") or sp.get("kind"), errs[:2]))
            if sp.get("arch") in MEGAS:
                megas[sp["arch"]] += 1
                # nothing of the street left inside a megastructure's lot
                if any((x, z) in plan["streets"] for x in range(pl["x0"], pl["x1"] + 1) for z in range(pl["z0"], pl["z1"] + 1)):
                    closed_ok = False
                if pl["x1"] - pl["x0"] > 34 or pl["z1"] - pl["z0"] > 34:
                    supers += 1
    check(not pfails, "every building of the %d towns of a generation-3 world (%d) builds, is usable on foot and stays under the "
                      "top of the world (%s)" % (len(towns), n_plots, pfails[:4]))
    check(len(quarters) >= 100, "the towns are planned in named quarters (%d names, e.g. %s)" % (len(quarters), sorted(quarters)[:4]))
    check(megas.get("stadium", 0) >= 3 and megas.get("grand_arch", 0) >= 2 and sum(megas.values()) >= 10,
          "megastructures stand in the great towns: %s" % dict(megas))
    check(supers >= 1 and closed_ok, "megastructures too big for a block stand on blocks merged across a street, the street there "
                                    "closed (%d on merged blocks)" % supers)

    # ---- the town's own crews raise homes of two storeys at most
    from sentient.ai import buildmind3 as BM3
    rr = random.Random(9)
    over = []
    for aid in ("terrace_villa", "townhouse", "manor", "villa", "split_house"):
        a = C.ARCHETYPES[aid]
        sp = spec_for(a, "hearth", rr, tier=3, tech=0.5)
        sp.pop("headroom", None)
        out, rep = BM3.design3(sp, rr, tries=4, max_floors=2)
        if out.get("floors", 1) > 2:
            over.append((aid, out.get("floors")))
    check(not over, "the architects keep the homes the town's own crews raise to two storeys (%s)" % (over or "all within"))
    # ---- technology moves on by itself (no ages): schools, libraries and neighbours make a town learn
    import types
    from sentient.sim.towns import TownRegistry
    ta = {"id": "a", "name": "Alba", "x": 0, "z": 0, "tech": 0.42}
    tb = {"id": "b", "name": "Brin", "x": 300, "z": 0, "tech": 0.7}
    tc = {"id": "c", "name": "Cael", "x": 5000, "z": 0, "tech": 0.42}

    def learn(t, built, days):
        st = {"history": []}
        reg = types.SimpleNamespace(KNOWLEDGE=TownRegistry.KNOWLEDGE, TECH_STEPS=TownRegistry.TECH_STEPS,
                                    buildings={t["id"]: [{"status": "built", "arch": a_} for a_ in built]},
                                    s=types.SimpleNamespace(towns=[ta, tb, tc], town_by_id={"a": ta, "b": tb, "c": tc},
                                                            clock=types.SimpleNamespace(t=0.0)), _log=lambda *a_: None)
        reg.tech_of = lambda tt: st.get("tech", tt["tech"]) if tt is t else tt["tech"]
        for _ in range(days * 240):
            TownRegistry._tech_step(reg, t, st, 5.0, 40)
        return st
    sa = learn(ta, ["school", "library", "academy"], 30)
    sc = learn(tc, [], 30)
    check(0.03 < sa["tech"] - 0.42 < 0.15 and 0 < sc["tech"] - 0.42 < sa["tech"] - 0.42 and
          any("iron" in h_["text"] for h_ in sa["history"]),
          "technology grows by itself, faster with schools, a library and a learned neighbour (+%.3f in 30 days) than alone "
          "(+%.3f), and the town remembers what it learned (%s)" % (sa["tech"] - 0.42, sc["tech"] - 0.42,
                                                                   [h_["text"] for h_ in sa["history"]][:1]))
    print("---- %s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
