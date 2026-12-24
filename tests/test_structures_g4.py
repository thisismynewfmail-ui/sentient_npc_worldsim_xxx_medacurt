"""The architects of generation 4 (sentient/build/arch4, docs/generation4.md):

    python tests/test_structures_g4.py            (about a minute, on three processes)

  * every archetype of every people builds dressed - never falling back to the older look - and passes the movement rules
    NPC navigation uses: every bed, seat, counter, station and store of it is reached on foot;
  * every people has at least 80 base structures, no two of them of one shape;
  * a building keeps to its lot (one block round it, two before it), floats nowhere and is the same each time it is drawn;
  * every piece of the kit in it stands as it must: a variant that exists, a wall behind what hangs on walls, a ceiling over
    what hangs from ceilings, a surface under what is set on tables, a free cell over what is two blocks tall;
  * rooms are three blocks high, their walls and ceilings finished; roof stairs are turned at their corners;
  * where it stands wall to wall with a neighbour ("party") nothing of its front is in the neighbour's way;
  * homes have a hundred different furnishings between them for every people and for every class of house.
"""
import collections
import multiprocessing as mp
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


def seed_of(*a):
    h = 2166136261
    for c in repr(a):
        h = ((h ^ ord(c)) * 16777619) & 0xffffffff
    return h


def spec_for(a, cult, r, tier):
    from sentient.build.city_engine import STORES
    (wl, wh), (dl, dh) = a.size
    st = list(a.stations) or (list(STORES[a.store]["stations"]) if a.store in STORES else [])
    tech = r.uniform(max(0.0, a.tech[0]), min(1.0, a.tech[1]))
    return {"kind": a.kind, "arch": a.id, "culture": cult, "tier": tier, "tech": tech, "variant": r.randint(0, 996), "w": r.randint(wl, wh), "d": r.randint(dl, dh),
            "seed": r.randint(1, 2 ** 31 - 1), "gen": 4, "stations": st or None, "name": a.label_for(cult, tech), "store_id": a.store, "headroom": r.choice((40, 56, 72))}


NEIGH = ((0, -1), (1, 0), (0, 1), (-1, 0))


def faults(bp, spec, own=True):
    """What is wrong with a finished blueprint, beyond the movement rules."""
    from sentient.world import blocks as B, kit as K
    out = []
    bl = bp.blocks
    w, d = bp.w, bp.d
    for (x, y, z), (bid, meta, ph) in bl.items():
        if not bid:
            continue
        if not 0 <= meta < 256:
            out.append("meta %d" % meta)
        if own and not (-1 <= x <= w and -2 <= z <= d):
            out.append("outside the lot: %s at %s of %dx%d" % (B.BLOCKS[bid]["name"], (x, y, z), w, d))
        if not B.IS_KIT[bid]:
            continue
        k = K.BY_KIND[B.BLOCKS[bid]["kit"]]
        v, f = meta >> 2, meta & 3
        if v >= K.VARIANTS.get(k["vt"], 61):
            out.append("%s has no variant %d" % (k["kind"], v))
        back = bl.get((x - NEIGH[f][0], y, z - NEIGH[f][1]))
        if k["mount"] == "wall" and own and not (back and back[0]):
            out.append("%s hangs on nothing at %s" % (k["kind"], (x, y, z)))
        up, dn = bl.get((x, y + 1, z)), bl.get((x, y - 1, z))
        if k["mount"] == "ceiling" and not (up and up[0]):
            out.append("%s hangs from nothing" % k["kind"])
        if k["mount"] == "top" and not (dn and dn[0] and B.SOLID[dn[0]]):
            out.append("%s stands on nothing (%s)" % (k["kind"], B.BLOCKS[dn[0]]["name"] if dn else None))
        if k["tall"] and up and up[0]:
            out.append("%s has %s in its head" % (k["kind"], B.BLOCKS[up[0]]["name"]))
    return out


def job(a):
    part, parts = a
    from sentient.world import blocks as B, kit as K
    from sentient.build import arch4
    from sentient.build.structures import catalogue as C, validate as V
    fails = collections.Counter()
    ex, shapes, n, stairs = {}, {}, 0, [0, 0]
    kinds = collections.defaultdict(set)
    for ci, cult in enumerate(C.ALL):
        for ai, arch in enumerate(C.catalogue_for(cult)):
            if (ci * 7 + ai) % parts != part:
                continue
            for rep in range(1 if arch.builder else 2):
                r = random.Random(seed_of(arch.id, cult, rep))
                tier = (ai + rep * 2 + ci) % 5
                spec = spec_for(arch, cult, r, tier)
                before = arch4.STATS["fallback"]
                bp = arch4.build_structure(dict(spec))
                n += 1
                errs = V.check(bp, list(spec.get("stations") or []))
                if arch4.STATS["fallback"] != before:
                    errs.append("fell back to the older look")
                fl = V.floating(bp)
                if fl:
                    errs.append("%d floating blocks, %s" % (len(fl), B.BLOCKS[bp.blocks[fl[0]][0]]["name"]))
                errs += faults(bp, spec, own=not arch.builder and arch.kind not in ("plaza", "park"))
                if rep == 0 and ai % 6 == 0:
                    b2 = arch4.build_structure(dict(spec))
                    if b2.blocks != bp.blocks or b2.anchors != bp.anchors:
                        errs.append("drawn differently the second time")
                for (x, y, z), v in bp.blocks.items():
                    if v[0] and B.IS_KIT[v[0]]:
                        k = K.BY_KIND[B.BLOCKS[v[0]]["kit"]]
                        if "build" not in k["tags"] and "trim" not in k["tags"]:
                            kinds[("people", cult)].add((k["kind"], v[1] >> 2))
                            kinds[("class", tier)].add((k["kind"], v[1] >> 2))
                    elif v[0] and B.SHAPE[v[0]] == "stairs":
                        stairs[0] += 1
                        stairs[1] += (v[1] >> 3) > 0
                if rep == 0:
                    shapes.setdefault(cult, []).append((arch.id, hash(frozenset((k[0], k[1], k[2]) for k, v in bp.blocks.items() if v[0]))))
                if errs:
                    key = errs[0].split(" at ")[0][:60]
                    fails[key] += 1
                    ex.setdefault(key, "%s %s t%d %dx%d: %s" % (arch.id, cult, tier, spec["w"], spec["d"], "; ".join(errs[:2])))
    return n, dict(fails), ex, shapes, dict(kinds), stairs, arch4.STATS["errors"][:6]


def main():
    t0 = time.time()
    from sentient.world import blocks as B
    from sentient.build import arch4
    from sentient.build.structures import catalogue as C
    parts = max(1, min(3, (os.cpu_count() or 2) - 1))
    with mp.get_context("fork").Pool(parts) as pool:
        res = pool.map(job, [(i, parts) for i in range(parts)])
    n = sum(r[0] for r in res)
    fails, ex = collections.Counter(), {}
    for r in res:
        fails.update(r[1])
        for k, v in r[2].items():
            ex.setdefault(k, v)
    check(not fails, "%d buildings, every archetype of every people, are dressed, whole, on their lot and usable on foot (%s)" % (n, {k: (v, ex[k]) for k, v in fails.most_common(12)}))
    for r in res:
        for e in r[6]:
            print("     note:", e[-240:].replace("\n", " | "))
    shapes = collections.defaultdict(list)
    for r in res:
        for c, lst in r[3].items():
            shapes[c] += lst
    alike = {c: len(l) - len({h for _, h in l}) for c, l in shapes.items()}
    check(all(len(l) >= 80 for l in shapes.values()) and not any(alike.values()), "every people has at least 80 base structures, no two alike in shape %s"
          % {c: len(l) for c, l in shapes.items()})
    kinds = collections.defaultdict(set)
    for r in res:
        for k, v in r[4].items():
            kinds[k] |= v
    ppl = {k[1]: len(v) for k, v in kinds.items() if k[0] == "people"}
    cls = {k[1]: len(v) for k, v in kinds.items() if k[0] == "class"}
    check(min(ppl.values()) >= 100 and min(cls.values()) >= 100, "a hundred furnishings and more stand in the rooms of every people %s and every class %s" % (ppl, cls))
    st = [sum(r[5][i] for r in res) for i in (0, 1)]
    check(st[1] > st[0] * 0.03, "roofs turn their corners (%d of %d stairs)" % (st[1], st[0]))

    # ---- rooms are three high, finished on the room's side
    low = fin = ceil = cells = 0
    for cult in C.ALL:
        for aid in ("family_house", "townhouse", "tavern"):
            a = C.get(aid)
            if a is None or not a.allowed(cult):
                continue
            bp = arch4.build_structure(spec_for(a, cult, random.Random(seed_of(aid, cult)), 2))
            bl = bp.blocks
            for rm in bp.rooms:
                for x in range(rm["x0"], rm["x1"] + 1):
                    for z in range(rm["z0"], rm["z1"] + 1):
                        q = [bl.get((x, rm["y"] + i, z), (0, 0))[0] for i in range(4)]
                        if q[0] and B.OPAQUE[q[0]]:
                            continue
                        cells += 1
                        low += any(v and B.OPAQUE[v] for v in q[1:3])
                        top = bl.get((x, rm["y"] + 3, z), (0, 0))
                        ceil += bool(top[0]) and top[1] > 3
            fin += sum(1 for v in bl.values() if v[0] and B.FINISHABLE[v[0]] and v[1] > 3)
    check(low <= cells * 0.03 and fin > 500, "rooms are three blocks high (%d of %d cells lower), %d walls and %d ceilings finished" % (low, cells, fin, ceil))

    # ---- wall to wall
    bad = 0
    for cult in C.ALL:
        a = C.get("townhouse") or C.get("rowhouse")
        if not a.allowed(cult):
            continue
        sp = dict(spec_for(a, cult, random.Random(seed_of("party", cult)), 3), party=(1, 3))
        bp = arch4.build_structure(sp)
        bad += sum(1 for (x, y, z), v in bp.blocks.items() if v[0] and B.IS_KIT[v[0]] and (x < 0 or x >= bp.w) and z >= 0)
        bad += sum(1 for (x, y, z), v in bp.blocks.items() if v[0] and B.IS_KIT[v[0]] and "window" in B.BLOCKS[v[0]]["tags"] and x in (0, bp.w - 1) and (v[1] & 3) in (1, 3) and 0 < z < bp.d - 1 and y < 13)
    check(bad == 0, "houses built wall to wall keep out of each other's way (%d pieces)" % bad)
    print("done in %.0fs%s" % (time.time() - t0, "" if not FAILS else ", %d failed" % len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
